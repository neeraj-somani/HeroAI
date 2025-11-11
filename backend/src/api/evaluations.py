"""Evaluation API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from uuid import UUID
from src.shared.auth import get_current_user, security
from src.database.crud import CRUDOperations
from src.database.supabase_client import get_supabase_client_with_token
from src.database.models import (
    EvaluationCreate,
    EvaluationResponse,
    AnswerResponse,
    QuestionResponse,
)
from src.agents.evaluation_agent import EvaluationAgent
from src.services.user_settings_service import get_user_openai_api_key
from src.services.rag_service import get_personalized_feedback_context, validate_rag_feedback_factuality
from src.shared.exceptions import DatabaseError, NotFoundError
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class EvaluationRequest(BaseModel):
    """Request model for evaluation."""
    answer_id: UUID = Field(..., description="Answer ID to evaluate")
    question_id: UUID = Field(..., description="Question ID")


class EvaluationSubmitResponse(BaseModel):
    """Response model for evaluation submission."""
    evaluation: EvaluationResponse
    message: str


@router.post("", response_model=EvaluationSubmitResponse)
async def create_evaluation(
    request: EvaluationRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Evaluate an answer to an interview question.
    
    This endpoint:
    1. Retrieves the answer and question from the database
    2. Gets the user's OpenAI API key from settings
    3. Runs the evaluation agent
    4. Saves the evaluation to the database
    5. Returns the evaluation results
    
    Args:
        request: Evaluation request data
        credentials: JWT credentials
        current_user: Current authenticated user
        
    Returns:
        Created evaluation with scores and feedback
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create a Supabase client with the user's token for RLS
        client_with_token = get_supabase_client_with_token(token)
        crud_with_token = CRUDOperations(client=client_with_token)
        
        # Verify answer exists and belongs to user
        try:
            answer = crud_with_token.get_answer(request.answer_id)
        except NotFoundError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Answer not found",
            )
        
        if answer.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this answer",
            )
        
        # Verify question exists
        try:
            question = crud_with_token.get_question(request.question_id)
        except NotFoundError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Question not found",
            )
        
        # Verify answer is linked to the question
        if answer.question_id != request.question_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Answer is not linked to the specified question",
            )
        
        # Get user's OpenAI API key
        openai_api_key = get_user_openai_api_key(user_id, client_with_token)
        
        if not openai_api_key:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="OpenAI API key not configured. Please set your API key in settings.",
            )
        
        # Get answer text (from database, transcription, or filesystem if needed)
        answer_text = answer.answer_text or answer.transcription_text
        if not answer_text:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Answer text or transcription is empty. Cannot evaluate.",
            )
        
        # Get session history for context (if question has a session)
        session_history = None
        try:
            if question.session_id:
                session_history = crud_with_token.get_session_history(
                    session_id=question.session_id,
                    limit=5,
                )
        except Exception as e:
            logger.warning(f"Error getting session history: {e}, continuing without context")
            session_history = None
        
        # Get RAG context for personalized feedback (from past interview history)
        rag_context = None
        try:
            rag_context = get_personalized_feedback_context(
                user_id=user_id,
                question_text=question.question_text,
                answer_text=answer_text,
                technology=question.technology,
                difficulty=question.difficulty,
                openai_api_key=openai_api_key,
                client=client_with_token,
            )
            if rag_context:
                logger.info(f"Retrieved RAG context for personalized feedback")
        except Exception as e:
            logger.warning(f"Error getting RAG context: {e}, continuing without personalized feedback")
            rag_context = None
        
        # Initialize evaluation agent
        try:
            agent = EvaluationAgent(openai_api_key=openai_api_key)
        except Exception as e:
            logger.error(f"Error initializing evaluation agent: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to initialize evaluation agent",
            )
        
        # Run evaluation (with session history and RAG context for personalized feedback)
        try:
            evaluation_scores = agent.evaluate(
                question_text=question.question_text,
                answer_text=answer_text,
                technology=question.technology,
                difficulty=question.difficulty,
                position=question.position,
                session_history=session_history,
                rag_context=rag_context,
            )
        except Exception as e:
            logger.error(f"Error running evaluation: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to evaluate answer: {str(e)}",
            )
        
        # Create evaluation record
        evaluation_create = EvaluationCreate(
            answer_id=request.answer_id,
            question_id=request.question_id,
            confidence_score=evaluation_scores.confidence_score,
            completeness_score=evaluation_scores.completeness_score,
            technical_depth_score=evaluation_scores.technical_depth_score,
            communication_score=evaluation_scores.communication_score,
            strengths=evaluation_scores.strengths,
            weaknesses=evaluation_scores.weaknesses,
            suggestions=evaluation_scores.suggestions,
        )
        
        # Save to database
        try:
            evaluation = crud_with_token.create_evaluation(evaluation_create)
        except DatabaseError as e:
            logger.error(f"Error saving evaluation to database: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save evaluation to database",
            )
        
        logger.info(
            f"Evaluation {evaluation.id} created for answer {request.answer_id} "
            f"by user {user_id}"
        )
        
        return EvaluationSubmitResponse(
            evaluation=evaluation,
            message="Evaluation completed successfully",
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error creating evaluation: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred",
        )


@router.get("/{evaluation_id}", response_model=EvaluationResponse)
async def get_evaluation(
    evaluation_id: UUID,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Get an evaluation by ID.
    
    Args:
        evaluation_id: Evaluation UUID
        credentials: JWT credentials
        current_user: Current authenticated user
        
    Returns:
        Evaluation data
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create a Supabase client with the user's token for RLS
        client_with_token = get_supabase_client_with_token(token)
        crud_with_token = CRUDOperations(client=client_with_token)
        
        # Get evaluation (RLS will ensure user can only access their own)
        try:
            evaluation = crud_with_token.get_evaluation(evaluation_id)
        except NotFoundError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Evaluation not found",
            )
        
        # Verify evaluation belongs to user (through answer relationship)
        # This is handled by RLS, but we can add an extra check if needed
        
        return evaluation
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error getting evaluation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred",
        )


@router.get("/answer/{answer_id}", response_model=EvaluationResponse | None)
async def get_evaluation_by_answer(
    answer_id: UUID,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Get evaluation for a specific answer.
    
    Args:
        answer_id: Answer UUID
        credentials: JWT credentials
        current_user: Current authenticated user
        
    Returns:
        Evaluation data or None if not found
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create a Supabase client with the user's token for RLS
        client_with_token = get_supabase_client_with_token(token)
        crud_with_token = CRUDOperations(client=client_with_token)
        
        # Verify answer belongs to user
        try:
            answer = crud_with_token.get_answer(answer_id)
        except NotFoundError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Answer not found",
            )
        
        if answer.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this answer",
            )
        
        # Get evaluation by answer ID
        evaluation = crud_with_token.get_evaluation_by_answer(answer_id)
        
        return evaluation
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error getting evaluation by answer: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred",
        )

