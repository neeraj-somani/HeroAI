"""Database CRUD operations using Supabase."""
from typing import Optional
from uuid import UUID
from datetime import datetime
from supabase import Client
from src.database.supabase_client import get_client
from src.shared.exceptions import DatabaseError, NotFoundError
from src.database.models import (
    InterviewSessionCreate,
    InterviewSessionResponse,
    QuestionCreate,
    QuestionResponse,
    AnswerCreate,
    AnswerResponse,
    EvaluationCreate,
    EvaluationResponse,
)
import logging

logger = logging.getLogger(__name__)


class CRUDOperations:
    """CRUD operations for database tables."""
    
    def __init__(self, client: Optional[Client] = None) -> None:
        """
        Initialize CRUD operations.
        
        Args:
            client: Optional Supabase client (uses global client if not provided)
        """
        self.client = client or get_client()
    
    # ========================================================================
    # Interview Sessions
    # ========================================================================
    
    def create_session(self, session: InterviewSessionCreate) -> InterviewSessionResponse:
        """
        Create a new interview session.
        
        Args:
            session: Session creation data
            
        Returns:
            Created session
        """
        try:
            # Use mode='json' to automatically serialize UUIDs to strings
            data = session.model_dump(mode='json')
            data["status"] = "active"
            data["current_question_index"] = 0
            data["total_questions"] = 0
            
            result = self.client.table("interview_sessions").insert(data).execute()
            
            if not result.data:
                raise DatabaseError("Failed to create session")
            
            return InterviewSessionResponse(**result.data[0])
        except Exception as e:
            logger.error(f"Error creating session: {e}")
            raise DatabaseError(f"Failed to create session: {str(e)}")
    
    def get_session(self, session_id: UUID) -> InterviewSessionResponse:
        """
        Get a session by ID.
        
        Args:
            session_id: Session UUID
            
        Returns:
            Session data
        """
        try:
            result = self.client.table("interview_sessions").select("*").eq("id", str(session_id)).execute()
            
            if not result.data:
                raise NotFoundError("Session")
            
            return InterviewSessionResponse(**result.data[0])
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error getting session: {e}")
            raise DatabaseError(f"Failed to get session: {str(e)}")
    
    def update_session(
        self,
        session_id: UUID,
        current_question_index: Optional[int] = None,
        total_questions: Optional[int] = None,
        status: Optional[str] = None,
    ) -> InterviewSessionResponse:
        """
        Update a session.
        
        Args:
            session_id: Session UUID
            current_question_index: Current question index
            total_questions: Total questions count
            status: Session status
            
        Returns:
            Updated session
        """
        try:
            update_data: dict = {"updated_at": datetime.utcnow().isoformat()}
            
            if current_question_index is not None:
                update_data["current_question_index"] = current_question_index
            if total_questions is not None:
                update_data["total_questions"] = total_questions
            if status is not None:
                update_data["status"] = status
            
            result = self.client.table("interview_sessions").update(update_data).eq("id", str(session_id)).execute()
            
            if not result.data:
                raise NotFoundError("Session")
            
            return InterviewSessionResponse(**result.data[0])
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error updating session: {e}")
            raise DatabaseError(f"Failed to update session: {str(e)}")
    
    # ========================================================================
    # Questions
    # ========================================================================
    
    def create_question(self, question: QuestionCreate) -> QuestionResponse:
        """
        Create a new question.
        
        Args:
            question: Question creation data
            
        Returns:
            Created question
        """
        try:
            data = question.model_dump(mode='json')
            result = self.client.table("questions").insert(data).execute()
            
            if not result.data:
                raise DatabaseError("Failed to create question")
            
            return QuestionResponse(**result.data[0])
        except Exception as e:
            logger.error(f"Error creating question: {e}")
            raise DatabaseError(f"Failed to create question: {str(e)}")
    
    def get_question(self, question_id: UUID) -> QuestionResponse:
        """
        Get a question by ID.
        
        Args:
            question_id: Question UUID
            
        Returns:
            Question data
        """
        try:
            result = self.client.table("questions").select("*").eq("id", str(question_id)).execute()
            
            if not result.data:
                raise NotFoundError("Question")
            
            return QuestionResponse(**result.data[0])
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error getting question: {e}")
            raise DatabaseError(f"Failed to get question: {str(e)}")
    
    def get_questions_by_session(self, session_id: UUID) -> list[QuestionResponse]:
        """
        Get all questions for a session.
        
        Args:
            session_id: Session UUID
            
        Returns:
            List of questions ordered by creation time
        """
        try:
            result = self.client.table("questions").select("*").eq("session_id", str(session_id)).order("created_at", desc=False).execute()
            
            return [QuestionResponse(**q) for q in result.data]
        except Exception as e:
            logger.error(f"Error getting questions by session: {e}")
            raise DatabaseError(f"Failed to get questions: {str(e)}")
    
    # ========================================================================
    # Answers
    # ========================================================================
    
    def create_answer(self, answer: AnswerCreate) -> AnswerResponse:
        """
        Create a new answer.
        
        Args:
            answer: Answer creation data
            
        Returns:
            Created answer
        """
        try:
            data = answer.model_dump(mode='json')
            result = self.client.table("answers").insert(data).execute()
            
            if not result.data:
                raise DatabaseError("Failed to create answer")
            
            return AnswerResponse(**result.data[0])
        except Exception as e:
            logger.error(f"Error creating answer: {e}")
            raise DatabaseError(f"Failed to create answer: {str(e)}")
    
    def get_answer(self, answer_id: UUID) -> AnswerResponse:
        """
        Get an answer by ID.
        
        Args:
            answer_id: Answer UUID
            
        Returns:
            Answer data
        """
        try:
            result = self.client.table("answers").select("*").eq("id", str(answer_id)).execute()
            
            if not result.data:
                raise NotFoundError("Answer")
            
            return AnswerResponse(**result.data[0])
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error getting answer: {e}")
            raise DatabaseError(f"Failed to get answer: {str(e)}")
    
    def update_answer(
        self,
        answer_id: UUID,
        transcription_text: Optional[str] = None,
    ) -> AnswerResponse:
        """
        Update an answer (e.g., with transcription).
        
        Args:
            answer_id: Answer UUID
            transcription_text: Optional transcription text to update
            
        Returns:
            Updated answer
        """
        try:
            update_data: dict = {}
            
            if transcription_text is not None:
                update_data["transcription_text"] = transcription_text
            
            if not update_data:
                # No updates to make, just return the answer
                return self.get_answer(answer_id)
            
            result = self.client.table("answers").update(update_data).eq("id", str(answer_id)).execute()
            
            if not result.data:
                raise NotFoundError("Answer")
            
            return AnswerResponse(**result.data[0])
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error updating answer: {e}")
            raise DatabaseError(f"Failed to update answer: {str(e)}")
    
    # ========================================================================
    # Evaluations
    # ========================================================================
    
    def create_evaluation(self, evaluation: EvaluationCreate) -> EvaluationResponse:
        """
        Create a new evaluation.
        
        Args:
            evaluation: Evaluation creation data
            
        Returns:
            Created evaluation
        """
        try:
            data = evaluation.model_dump(mode='json')
            result = self.client.table("evaluations").insert(data).execute()
            
            if not result.data:
                raise DatabaseError("Failed to create evaluation")
            
            return EvaluationResponse(**result.data[0])
        except Exception as e:
            logger.error(f"Error creating evaluation: {e}")
            raise DatabaseError(f"Failed to create evaluation: {str(e)}")
    
    def get_evaluation(self, evaluation_id: UUID) -> EvaluationResponse:
        """
        Get an evaluation by ID.
        
        Args:
            evaluation_id: Evaluation UUID
            
        Returns:
            Evaluation data
        """
        try:
            result = self.client.table("evaluations").select("*").eq("id", str(evaluation_id)).execute()
            
            if not result.data:
                raise NotFoundError("Evaluation")
            
            return EvaluationResponse(**result.data[0])
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error getting evaluation: {e}")
            raise DatabaseError(f"Failed to get evaluation: {str(e)}")
    
    def get_evaluation_by_answer(self, answer_id: UUID) -> Optional[EvaluationResponse]:
        """
        Get an evaluation by answer ID.
        
        Args:
            answer_id: Answer UUID
            
        Returns:
            Evaluation data or None if not found
        """
        try:
            result = self.client.table("evaluations").select("*").eq("answer_id", str(answer_id)).execute()
            
            if not result.data:
                return None
            
            return EvaluationResponse(**result.data[0])
        except Exception as e:
            logger.error(f"Error getting evaluation by answer: {e}")
            raise DatabaseError(f"Failed to get evaluation: {str(e)}")
    
    def get_session_history(
        self,
        session_id: UUID,
        limit: int = 5,
    ) -> list[dict]:
        """
        Get recent answers and evaluations for a session (for context).
        
        Args:
            session_id: Session UUID
            limit: Maximum number of recent answers to return
            
        Returns:
            List of dictionaries with question, answer, and evaluation data
        """
        try:
            # Get questions for this session
            questions_result = self.client.table("questions").select("*").eq("session_id", str(session_id)).order("created_at", desc=False).execute()
            
            if not questions_result.data:
                return []
            
            # Get answers and evaluations for these questions
            history = []
            question_ids = [q["id"] for q in questions_result.data[:limit]]
            
            for question_data in questions_result.data[:limit]:
                question_id = question_data["id"]
                
                # Get answer for this question
                answers_result = self.client.table("answers").select("*").eq("question_id", str(question_id)).order("created_at", desc=False).limit(1).execute()
                
                if answers_result.data:
                    answer_data = answers_result.data[0]
                    
                    # Get evaluation for this answer
                    eval_result = self.client.table("evaluations").select("*").eq("answer_id", str(answer_data["id"])).execute()
                    
                    history.append({
                        "question": question_data["question_text"],
                        "answer": answer_data.get("answer_text") or answer_data.get("transcription_text") or "",
                        "evaluation": eval_result.data[0] if eval_result.data else None,
                    })
            
            return history
        except Exception as e:
            logger.error(f"Error getting session history: {e}")
            return []
    
    def get_session_state(self, session_id: UUID) -> dict:
        """
        Get complete session state including all questions, answers, and evaluations.
        
        Args:
            session_id: Session UUID
            
        Returns:
            Dictionary with session, questions, answers, and evaluations
        """
        try:
            # Get session
            session = self.get_session(session_id)
            
            # Get all questions for this session
            questions = self.get_questions_by_session(session_id)
            
            # Get answers and evaluations for each question
            session_data = {
                "session": session,
                "questions": [],
            }
            
            for question in questions:
                question_data = {
                    "question": question,
                    "answer": None,
                    "evaluation": None,
                }
                
                # Get answer for this question
                answers_result = self.client.table("answers").select("*").eq("question_id", str(question.id)).order("created_at", desc=False).limit(1).execute()
                
                if answers_result.data:
                    answer_data = answers_result.data[0]
                    question_data["answer"] = AnswerResponse(**answer_data)
                    
                    # Get evaluation for this answer
                    eval_result = self.client.table("evaluations").select("*").eq("answer_id", str(answer_data["id"])).execute()
                    
                    if eval_result.data:
                        question_data["evaluation"] = EvaluationResponse(**eval_result.data[0])
                
                session_data["questions"].append(question_data)
            
            return session_data
        except Exception as e:
            logger.error(f"Error getting session state: {e}")
            raise DatabaseError(f"Failed to get session state: {str(e)}")


# Global CRUD instance
crud = CRUDOperations()

