"""RAG (Retrieval-Augmented Generation) service for personalized feedback."""
from uuid import UUID
from typing import Optional, List, Dict
from src.services.embedding_service import search_similar_qa
from src.services.user_settings_service import get_user_openai_api_key
from supabase import Client
import logging

logger = logging.getLogger(__name__)


def retrieve_relevant_history(
    user_id: UUID,
    question_text: str,
    technology: Optional[str],
    difficulty: Optional[str],
    openai_api_key: str,
    limit: int = 5,
) -> List[Dict]:
    """
    Retrieve relevant past interview answers using vector similarity search.
    
    Args:
        user_id: User UUID
        question_text: Current question text (used as query)
        technology: Technology filter (optional)
        difficulty: Difficulty filter (optional)
        openai_api_key: OpenAI API key for embedding generation
        limit: Maximum number of results to retrieve
        
    Returns:
        List of relevant past Q&A pairs with similarity scores
    """
    try:
        # Search for similar Q&A pairs in Qdrant
        results = search_similar_qa(
            query_text=question_text,
            user_id=user_id,
            openai_api_key=openai_api_key,
            limit=limit,
            technology=technology,
            difficulty=difficulty,
        )
        
        logger.info(f"Retrieved {len(results)} relevant past answers for user {user_id}")
        return results
        
    except Exception as e:
        logger.error(f"Error retrieving relevant history: {e}")
        return []


def format_rag_context(past_answers: List[Dict]) -> str:
    """
    Format retrieved past answers into context string for LLM.
    
    Args:
        past_answers: List of past Q&A pairs with scores
        
    Returns:
        Formatted context string
    """
    if not past_answers:
        return ""
    
    context = "\n\n=== Relevant Past Interview History ===\n"
    context += "The following are similar questions and answers from your past interviews:\n\n"
    
    for idx, item in enumerate(past_answers, 1):
        context += f"{idx}. Similarity Score: {item.get('score', 0):.2f}\n"
        context += f"   Question: {item.get('question_text', 'N/A')}\n"
        context += f"   Your Answer: {item.get('answer_text', 'N/A')[:300]}...\n"
        if item.get('technology'):
            context += f"   Technology: {item.get('technology')}\n"
        if item.get('difficulty'):
            context += f"   Difficulty: {item.get('difficulty')}\n"
        context += "\n"
    
    context += "Use this history to provide personalized feedback that references patterns in the candidate's past performance.\n"
    
    return context


def get_personalized_feedback_context(
    user_id: UUID,
    question_text: str,
    answer_text: str,
    technology: Optional[str],
    difficulty: Optional[str],
    openai_api_key: str,
    client: Client,
) -> str:
    """
    Get personalized feedback context using RAG.
    
    This function retrieves relevant past answers and formats them for use in evaluation.
    
    Args:
        user_id: User UUID
        question_text: Current question text
        answer_text: Current answer text
        technology: Technology filter (optional)
        difficulty: Difficulty filter (optional)
        openai_api_key: OpenAI API key
        client: Supabase client
        
    Returns:
        Formatted context string for personalized feedback
    """
    try:
        # Retrieve relevant past answers
        past_answers = retrieve_relevant_history(
            user_id=user_id,
            question_text=question_text,
            technology=technology,
            difficulty=difficulty,
            openai_api_key=openai_api_key,
            limit=5,
        )
        
        # Format context
        if past_answers:
            context = format_rag_context(past_answers)
            logger.info(f"Generated personalized context from {len(past_answers)} past answers")
            return context
        else:
            logger.info("No relevant past answers found for personalized feedback")
            return ""
            
    except Exception as e:
        logger.error(f"Error generating personalized feedback context: {e}")
        return ""


def validate_rag_feedback_factuality(
    feedback_text: str,
    retrieved_context: List[Dict],
    openai_api_key: str,
) -> Dict[str, any]:
    """
    Validate that RAG-generated feedback is grounded in actual history.
    
    This is a basic factuality check. In production, you might use more sophisticated
    methods like LlmRagEvaluator from langchain-community.
    
    Args:
        feedback_text: Generated feedback text
        retrieved_context: Retrieved context from RAG
        openai_api_key: OpenAI API key
        
    Returns:
        Dict with validation results:
        - valid: bool
        - grounded: bool
        - violations: list of strings
    """
    try:
        # Basic validation: check if feedback references past answers
        # In a production system, you'd use LlmRagEvaluator for more sophisticated checks
        
        if not retrieved_context:
            # No context means feedback can't be grounded in history
            return {
                "valid": True,  # Still valid, just not personalized
                "grounded": False,
                "violations": [],
            }
        
        # Check if feedback mentions patterns or past performance
        feedback_lower = feedback_text.lower()
        grounded_indicators = [
            "previous", "past", "earlier", "before", "history",
            "pattern", "consistent", "improvement", "similar",
        ]
        
        is_grounded = any(indicator in feedback_lower for indicator in grounded_indicators)
        
        violations = []
        if not is_grounded and retrieved_context:
            violations.append("Feedback does not reference past interview history")
        
        return {
            "valid": True,
            "grounded": is_grounded,
            "violations": violations,
        }
        
    except Exception as e:
        logger.error(f"Error validating RAG feedback factuality: {e}")
        return {
            "valid": True,  # Default to valid on error
            "grounded": False,
            "violations": [f"Validation error: {str(e)}"],
        }

