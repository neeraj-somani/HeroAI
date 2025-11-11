"""Batch processing service for generating embeddings for existing interview data."""
from uuid import UUID
from typing import Optional, Dict, List
from datetime import datetime
from supabase import Client
from src.database.crud import CRUDOperations
from src.services.embedding_service import store_qa_embedding
from src.services.user_settings_service import get_user_openai_api_key
from src.shared.exceptions import ValidationError
import logging
import time

logger = logging.getLogger(__name__)

# Batch processing state (in-memory, could be moved to database for persistence)
_batch_processing_state: Dict[str, Dict] = {}


class BatchEmbeddingProcessor:
    """Service for batch processing interview Q&A pairs into embeddings."""
    
    def __init__(self, client: Optional[Client] = None):
        """
        Initialize batch processor.
        
        Args:
            client: Optional Supabase client
        """
        self.crud = CRUDOperations(client)
        self.client = client or self.crud.client
    
    def get_all_qa_pairs(self, user_id: Optional[UUID] = None) -> List[Dict]:
        """
        Get all Q&A pairs from the database.
        
        Args:
            user_id: Optional user ID to filter by
            
        Returns:
            List of Q&A pairs with question, answer, and session info
        """
        try:
            # Query to get all answers with their questions and sessions
            query = self.client.table("answers").select(
                "id, question_id, user_id, answer_text, transcription_text, created_at, "
                "questions(id, session_id, question_text, technology, difficulty, position), "
                "interview_sessions(id, user_id, position, technology, difficulty)"
            )
            
            if user_id:
                query = query.eq("user_id", str(user_id))
            
            result = query.execute()
            
            qa_pairs = []
            for answer_data in result.data:
                question_data = answer_data.get("questions")
                session_data = answer_data.get("interview_sessions")
                
                if not question_data or not session_data:
                    continue
                
                # Get answer text (prefer transcription_text if available)
                answer_text = answer_data.get("transcription_text") or answer_data.get("answer_text")
                if not answer_text:
                    continue  # Skip answers without text
                
                qa_pairs.append({
                    "answer_id": UUID(answer_data["id"]),
                    "question_id": UUID(question_data["id"]),
                    "session_id": UUID(session_data["id"]),
                    "user_id": UUID(answer_data["user_id"]),
                    "question_text": question_data["question_text"],
                    "answer_text": answer_text,
                    "technology": question_data.get("technology") or session_data.get("technology"),
                    "difficulty": question_data.get("difficulty") or session_data.get("difficulty"),
                    "position": question_data.get("position") or session_data.get("position"),
                })
            
            return qa_pairs
            
        except Exception as e:
            logger.error(f"Error getting Q&A pairs: {e}")
            return []
    
    def process_batch(
        self,
        user_id: UUID,
        job_id: Optional[str] = None,
        batch_size: int = 10,
        rate_limit_delay: float = 0.1,
        resume_from: int = 0,
    ) -> Dict:
        """
        Process Q&A pairs in batches to generate embeddings.
        
        Args:
            user_id: User ID to process embeddings for
            batch_size: Number of Q&A pairs to process per batch
            rate_limit_delay: Delay between batches (seconds)
            resume_from: Index to resume from (for error recovery)
            
        Returns:
            Dict with processing status and statistics
        """
        if not job_id:
            job_id = f"batch_{user_id}_{int(time.time())}"
        
        try:
            # Get user's OpenAI API key
            openai_api_key = get_user_openai_api_key(user_id, self.client)
            if not openai_api_key:
                raise ValidationError("OpenAI API key not found for user")
            
            # Get all Q&A pairs for user
            qa_pairs = self.get_all_qa_pairs(user_id=user_id)
            total_pairs = len(qa_pairs)
            
            if total_pairs == 0:
                return {
                    "job_id": job_id,
                    "status": "completed",
                    "total_pairs": 0,
                    "processed": 0,
                    "failed": 0,
                    "percentage": 100.0,
                    "message": "No Q&A pairs found to process",
                }
            
            # Initialize state
            _batch_processing_state[job_id] = {
                "status": "processing",
                "total_pairs": total_pairs,
                "processed": resume_from,
                "failed": 0,
                "started_at": datetime.utcnow().isoformat(),
                "last_updated": datetime.utcnow().isoformat(),
            }
            
            # Process in batches
            processed = resume_from
            failed = 0
            
            for i in range(resume_from, total_pairs, batch_size):
                batch = qa_pairs[i:min(i + batch_size, total_pairs)]
                
                for qa_pair in batch:
                    try:
                        success = store_qa_embedding(
                            question_id=qa_pair["question_id"],
                            answer_id=qa_pair["answer_id"],
                            session_id=qa_pair["session_id"],
                            user_id=qa_pair["user_id"],
                            question_text=qa_pair["question_text"],
                            answer_text=qa_pair["answer_text"],
                            openai_api_key=openai_api_key,
                            technology=qa_pair.get("technology"),
                            difficulty=qa_pair.get("difficulty"),
                            position=qa_pair.get("position"),
                        )
                        
                        if success:
                            processed += 1
                        else:
                            failed += 1
                            logger.warning(
                                f"Failed to process Q&A pair "
                                f"(question_id={qa_pair['question_id']}, answer_id={qa_pair['answer_id']})"
                            )
                    except Exception as e:
                        failed += 1
                        logger.error(f"Error processing Q&A pair: {e}")
                
                # Update state
                percentage = (processed / total_pairs) * 100.0
                _batch_processing_state[job_id].update({
                    "processed": processed,
                    "failed": failed,
                    "percentage": percentage,
                    "last_updated": datetime.utcnow().isoformat(),
                })
                
                # Rate limiting
                if i + batch_size < total_pairs:
                    time.sleep(rate_limit_delay)
            
            # Mark as completed
            _batch_processing_state[job_id].update({
                "status": "completed",
                "completed_at": datetime.utcnow().isoformat(),
            })
            
            return {
                "job_id": job_id,
                "status": "completed",
                "total_pairs": total_pairs,
                "processed": processed,
                "failed": failed,
                "percentage": 100.0,
                "message": f"Processed {processed} Q&A pairs successfully, {failed} failed",
            }
            
        except Exception as e:
            logger.error(f"Batch processing error: {e}")
            if job_id in _batch_processing_state:
                _batch_processing_state[job_id].update({
                    "status": "failed",
                    "error": str(e),
                    "last_updated": datetime.utcnow().isoformat(),
                })
            
            raise
    
    def get_batch_status(self, job_id: str) -> Optional[Dict]:
        """
        Get batch processing status.
        
        Args:
            job_id: Job ID
            
        Returns:
            Status dict or None if job not found
        """
        return _batch_processing_state.get(job_id)


def get_batch_status(job_id: str) -> Optional[Dict]:
    """
    Get batch processing status by job ID.
    
    Args:
        job_id: Job ID
        
    Returns:
        Status dict or None if job not found
    """
    return _batch_processing_state.get(job_id)

