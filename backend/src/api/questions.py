"""Question generation API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from uuid import UUID
from typing import Optional
from src.shared.auth import get_current_user, security
from src.database.crud import CRUDOperations
from src.database.supabase_client import get_supabase_client_with_token
from src.database.models import (
    QuestionCreate,
    QuestionResponse,
    InterviewSessionResponse,
)
from src.services.question_bank import (
    get_available_technologies,
    get_available_difficulties,
    get_question_count,
)
from src.agents.question_generation_agent import QuestionGenerationAgent
from src.services.user_settings_service import get_user_openai_api_key, get_user_tavily_api_key
from src.services.rag_service import retrieve_relevant_history
from src.shared.exceptions import DatabaseError, NotFoundError
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class QuestionGenerateRequest(BaseModel):
    """Request model for question generation."""
    session_id: UUID = Field(..., description="Interview session ID")
    technology: str = Field(..., description="Technology name (e.g., Python, JavaScript)")
    difficulty: str = Field(
        default="medium",
        description="Difficulty level: easy, medium, or hard",
    )
    position: str = Field(
        default="Software Engineer",
        description="Job position (e.g., Software Engineer, Senior Developer)",
    )


class QuestionGenerateResponse(BaseModel):
    """Response model for question generation."""
    question: QuestionResponse
    session: InterviewSessionResponse


@router.post("/generate", response_model=QuestionGenerateResponse)
async def generate_question(
    request: QuestionGenerateRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Generate a question for an interview session using Tavily research and RAG.
    
    This endpoint:
    1. Validates the session exists and belongs to the user
    2. Generates a unique, context-aware question using Tavily research and RAG
    3. Avoids duplicate questions within the session
    4. Saves the question to the database
    5. Updates the session with the new question count
    6. Returns the question and updated session
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create a Supabase client with the user's token for RLS
        client_with_token = get_supabase_client_with_token(token)
        crud_with_token = CRUDOperations(client=client_with_token)
        
        # Verify session exists and belongs to user
        session = crud_with_token.get_session(request.session_id)
        if session.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this session",
            )
        
        # Get existing questions for this session to avoid duplicates
        existing_questions = crud_with_token.get_questions_by_session(request.session_id)
        existing_question_texts = {q.question_text.lower().strip() for q in existing_questions}
        logger.info(f"Session {request.session_id} has {len(existing_questions)} existing questions")
        
        # Generate question using Tavily research and RAG (intelligent dynamic generation)
        # Get user's API keys
        openai_api_key = get_user_openai_api_key(user_id, client_with_token)
        tavily_api_key = get_user_tavily_api_key(user_id, client_with_token)
        
        if not openai_api_key:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="OpenAI API key not configured. Please set your API key in settings.",
            )
        
        if not tavily_api_key:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Tavily API key not configured. Please set your API key in settings to enable intelligent question generation.",
            )
        
        # Initialize question generation agent
        try:
            agent = QuestionGenerationAgent(
                openai_api_key=openai_api_key,
                tavily_api_key=tavily_api_key,
            )
        except Exception as e:
            logger.error(f"Error initializing question generation agent: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to initialize question generation agent",
            )
        
        # Retrieve relevant past answers for RAG context
        past_answers = []
        try:
            past_answers = retrieve_relevant_history(
                user_id=user_id,
                question_text=f"{request.technology} {request.position} interview question",
                technology=request.technology,
                difficulty=request.difficulty,
                openai_api_key=openai_api_key,
                limit=3,
            )
            if past_answers:
                logger.info(f"Retrieved {len(past_answers)} past answers for RAG context")
        except Exception as e:
            logger.warning(f"Error retrieving RAG context: {e}, continuing without past answers")
            # Continue without RAG context - Tavily research will still provide context
        
        # Generate question with duplicate avoidance
        max_retries = 5  # Increased retries for better uniqueness
        question_text = None
        last_error = None
        
        for attempt in range(max_retries):
            try:
                # Generate question using Tavily research and RAG
                generated_question = agent.generate_question(
                    technology=request.technology,
                    difficulty=request.difficulty,
                    position=request.position,
                    user_id=str(user_id),
                    past_answers=past_answers,
                    existing_questions=list(existing_question_texts) if existing_question_texts else None,
                )
                
                question_text = generated_question.question_text
                question_text_normalized = question_text.lower().strip()
                
                # Check if this question is a duplicate
                if question_text_normalized not in existing_question_texts:
                    logger.info(f"Generated unique question using Tavily and RAG (attempt {attempt + 1}): {question_text[:50]}...")
                    break
                else:
                    logger.warning(f"Generated duplicate question (attempt {attempt + 1}/{max_retries}): {question_text[:50]}...")
                    if attempt < max_retries - 1:
                        # Add to existing questions set to avoid in next attempt
                        existing_question_texts.add(question_text_normalized)
                    else:
                        # Last attempt failed, but we'll use it anyway with a warning
                        logger.warning(f"Could not generate unique question after {max_retries} attempts, using generated question")
                        
            except ValueError as ve:
                # This is a validation/parsing error, re-raise it
                last_error = ve
                if attempt < max_retries - 1:
                    logger.warning(f"Question generation attempt {attempt + 1} failed: {ve}, retrying...")
                else:
                    raise HTTPException(
                        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        detail=f"Failed to generate question after {max_retries} attempts: {str(ve)}",
                    )
            except Exception as e:
                last_error = e
                logger.error(f"Error generating question (attempt {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    # Retry on transient errors
                    continue
                else:
                    # Final attempt failed
                    raise HTTPException(
                        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        detail=f"Failed to generate question using Tavily and RAG: {str(e)}. Please check your API keys and try again.",
                    )
        
        if not question_text:
            error_msg = str(last_error) if last_error else "Unknown error"
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to generate question after {max_retries} attempts: {error_msg}",
            )
        
        # Create question in database
        question_create = QuestionCreate(
            session_id=request.session_id,
            question_text=question_text,
            technology=request.technology,
            difficulty=request.difficulty,
            position=request.position,
        )
        
        question = crud_with_token.create_question(question_create)
        
        # Update session total_questions count
        updated_session = crud_with_token.update_session(
            session_id=request.session_id,
            total_questions=session.total_questions + 1,
        )
        
        logger.info(
            f"Generated question {question.id} for session {request.session_id} "
            f"(technology: {request.technology}, difficulty: {request.difficulty})"
        )
        
        return QuestionGenerateResponse(
            question=question,
            session=updated_session,
        )
        
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except DatabaseError as e:
        logger.error(f"Database error generating question: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate question",
        )
    except Exception as e:
        logger.error(f"Unexpected error generating question: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred",
        )


@router.get("/technologies", response_model=list[str])
async def get_technologies():
    """
    Get list of available technologies.
    
    Returns:
        List of available technology names
    """
    return get_available_technologies()


@router.get("/difficulties", response_model=list[str])
async def get_difficulties():
    """
    Get list of available difficulty levels.
    
    Returns:
        List of available difficulty levels
    """
    return get_available_difficulties()


@router.get("/count")
async def get_question_count_endpoint(
    technology: str,
    difficulty: str,
):
    """
    Get the number of questions available for a technology and difficulty.
    
    Args:
        technology: Technology name
        difficulty: Difficulty level
        
    Returns:
        Number of questions available
    """
    count = get_question_count(technology, difficulty)
    return {
        "technology": technology,
        "difficulty": difficulty,
        "count": count,
    }

