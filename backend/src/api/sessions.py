"""Interview session API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from uuid import UUID
from typing import Optional, List
from src.shared.auth import get_current_user, security
from src.database.crud import CRUDOperations
from src.database.supabase_client import get_supabase_client_with_token
from src.database.models import (
    InterviewSessionCreate,
    InterviewSessionResponse,
    QuestionResponse,
    AnswerResponse,
    AnswerCreate,
    EvaluationResponse,
    EvaluationCreate,
)
from src.shared.exceptions import DatabaseError, NotFoundError
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class SessionCreateRequest(BaseModel):
    """Request model for session creation."""
    position: str = Field(..., description="Job position (e.g., Software Engineer)")
    technology: str = Field(..., description="Technology name (e.g., Python, JavaScript)")
    difficulty: str = Field(
        default="medium",
        description="Difficulty level: easy, medium, or hard",
    )


@router.post("", response_model=InterviewSessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(
    request: SessionCreateRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Create a new interview session.
    
    This endpoint creates a new interview session for the authenticated user.
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create a Supabase client with the user's token for RLS
        client_with_token = get_supabase_client_with_token(token)
        crud_with_token = CRUDOperations(client=client_with_token)
        
        session_create = InterviewSessionCreate(
            user_id=user_id,
            position=request.position,
            technology=request.technology,
            difficulty=request.difficulty,
        )
        
        session = crud_with_token.create_session(session_create)
        
        logger.info(f"Created session {session.id} for user {user_id}")
        
        return session
        
    except DatabaseError as e:
        logger.error(f"Database error creating session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create session",
        )
    except Exception as e:
        logger.error(f"Unexpected error creating session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred",
        )


@router.get("/{session_id}", response_model=InterviewSessionResponse)
async def get_session(
    session_id: UUID,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Get a session by ID.
    
    Users can only access their own sessions.
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create a Supabase client with the user's token for RLS
        client_with_token = get_supabase_client_with_token(token)
        crud_with_token = CRUDOperations(client=client_with_token)
        
        session = crud_with_token.get_session(session_id)
        
        if session.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this session",
            )
        
        return session
        
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except DatabaseError as e:
        logger.error(f"Database error getting session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get session",
        )


@router.get("", response_model=List[InterviewSessionResponse])
async def list_sessions(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
    status_filter: Optional[str] = None,
):
    """
    List all sessions for the current user.
    
    Optionally filter by status (active, completed, etc.).
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create a Supabase client with the user's token for RLS
        client_with_token = get_supabase_client_with_token(token)
        
        # Get all sessions for the user (RLS will automatically filter)
        query = client_with_token.table("interview_sessions").select("*")
        
        if status_filter:
            query = query.eq("status", status_filter)
        
        query = query.order("created_at", desc=True)
        
        result = query.execute()
        
        sessions = [InterviewSessionResponse(**row) for row in result.data]
        
        return sessions
        
    except Exception as e:
        logger.error(f"Error listing sessions: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list sessions",
        )


class SessionUpdateRequest(BaseModel):
    """Request model for session update."""
    current_question_index: Optional[int] = Field(None, description="Current question index")
    total_questions: Optional[int] = Field(None, description="Total questions count")
    status: Optional[str] = Field(None, description="Session status (active, completed, etc.)")


@router.put("/{session_id}", response_model=InterviewSessionResponse)
async def update_session(
    session_id: UUID,
    request: SessionUpdateRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Update a session.
    
    Users can only update their own sessions.
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create a Supabase client with the user's token for RLS
        client_with_token = get_supabase_client_with_token(token)
        crud_with_token = CRUDOperations(client=client_with_token)
        
        # Verify session exists and belongs to user
        session = crud_with_token.get_session(session_id)
        
        if session.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this session",
            )
        
        # Update session
        updated_session = crud_with_token.update_session(
            session_id=session_id,
            current_question_index=request.current_question_index,
            total_questions=request.total_questions,
            status=request.status,
        )
        
        logger.info(f"Updated session {session_id} for user {user_id}")
        
        return updated_session
        
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except DatabaseError as e:
        logger.error(f"Database error updating session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update session",
        )
    except Exception as e:
        logger.error(f"Unexpected error updating session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred",
        )


class SessionStateResponse(BaseModel):
    """Response model for session state."""
    session: InterviewSessionResponse
    questions: List[dict]  # List of {question, answer, evaluation}
    duration_seconds: Optional[float] = None
    is_completed: bool = False


@router.get("/{session_id}/state", response_model=SessionStateResponse)
async def get_session_state(
    session_id: UUID,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Get complete session state including all questions, answers, and evaluations.
    
    This endpoint is used for session resume functionality.
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create a Supabase client with the user's token for RLS
        client_with_token = get_supabase_client_with_token(token)
        crud_with_token = CRUDOperations(client=client_with_token)
        
        # Verify session exists and belongs to user
        session = crud_with_token.get_session(session_id)
        
        if session.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this session",
            )
        
        # Get complete session state
        session_state = crud_with_token.get_session_state(session_id)
        
        # Calculate session duration
        duration_seconds = None
        if session.created_at:
            now = datetime.utcnow()
            created = session.created_at if isinstance(session.created_at, datetime) else datetime.fromisoformat(str(session.created_at).replace('Z', '+00:00'))
            if isinstance(created, datetime):
                duration_seconds = (now - created.replace(tzinfo=None)).total_seconds()
        
        # Check if session is completed
        # Session is completed if all questions have answers and evaluations
        is_completed = False
        if session_state["questions"]:
            all_answered = all(
                q.get("answer") is not None and q.get("evaluation") is not None
                for q in session_state["questions"]
            )
            is_completed = all_answered and session.status != "active"
        
        # Format questions for response
        questions_data = []
        for q_data in session_state["questions"]:
            question_dict = {
                "question": q_data["question"].model_dump(mode='json') if hasattr(q_data["question"], 'model_dump') else q_data["question"],
                "answer": q_data["answer"].model_dump(mode='json') if q_data["answer"] and hasattr(q_data["answer"], 'model_dump') else (q_data["answer"] if q_data["answer"] else None),
                "evaluation": q_data["evaluation"].model_dump(mode='json') if q_data["evaluation"] and hasattr(q_data["evaluation"], 'model_dump') else (q_data["evaluation"] if q_data["evaluation"] else None),
            }
            questions_data.append(question_dict)
        
        return SessionStateResponse(
            session=session,
            questions=questions_data,
            duration_seconds=duration_seconds,
            is_completed=is_completed,
        )
        
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except DatabaseError as e:
        logger.error(f"Database error getting session state: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get session state",
        )
    except Exception as e:
        logger.error(f"Unexpected error getting session state: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred",
        )


class SessionSummaryResponse(BaseModel):
    """Response model for session summary."""
    session: InterviewSessionResponse
    total_questions: int
    answered_questions: int
    evaluated_questions: int
    average_scores: Optional[dict] = None
    duration_seconds: Optional[float] = None


@router.post("/{session_id}/complete", response_model=SessionSummaryResponse)
async def complete_session(
    session_id: UUID,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Mark a session as completed and generate a summary.
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create a Supabase client with the user's token for RLS
        client_with_token = get_supabase_client_with_token(token)
        crud_with_token = CRUDOperations(client=client_with_token)
        
        # Verify session exists and belongs to user
        session = crud_with_token.get_session(session_id)
        
        if session.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this session",
            )
        
        # Get session state
        session_state = crud_with_token.get_session_state(session_id)
        
        # For unanswered questions, create empty answers and 0-score evaluations
        for q_data in session_state["questions"]:
            question = q_data["question"]
            answer = q_data.get("answer")
            evaluation = q_data.get("evaluation")
            
            # If no answer exists, create an empty answer
            if answer is None:
                logger.info(f"Creating empty answer for unanswered question {question.id}")
                answer_create = AnswerCreate(
                    question_id=question.id,
                    user_id=user_id,
                    answer_text=None,
                    audio_file_path=None,
                    transcription_text=None,
                )
                try:
                    answer = crud_with_token.create_answer(answer_create)
                    q_data["answer"] = answer
                    logger.info(f"Created empty answer {answer.id} for question {question.id}")
                except Exception as e:
                    logger.error(f"Error creating empty answer for question {question.id}: {e}")
                    # Continue even if answer creation fails
                    continue
            
            # If no evaluation exists, create a 0-score evaluation
            if evaluation is None:
                logger.info(f"Creating 0-score evaluation for question {question.id}")
                evaluation_create = EvaluationCreate(
                    answer_id=answer.id,
                    question_id=question.id,
                    confidence_score=0.0,
                    completeness_score=0.0,
                    technical_depth_score=0.0,
                    communication_score=0.0,
                    strengths=[],
                    weaknesses=["Question was not answered"],
                    suggestions=["Try to answer all questions to get better feedback"],
                )
                try:
                    evaluation = crud_with_token.create_evaluation(evaluation_create)
                    q_data["evaluation"] = evaluation
                    logger.info(f"Created 0-score evaluation {evaluation.id} for question {question.id}")
                except Exception as e:
                    logger.error(f"Error creating evaluation for question {question.id}: {e}")
                    # Continue even if evaluation creation fails
                    continue
        
        # Re-fetch session state to get updated data with newly created answers/evaluations
        session_state = crud_with_token.get_session_state(session_id)
        
        # Calculate statistics
        total_questions = len(session_state["questions"])
        answered_questions = sum(1 for q in session_state["questions"] if q.get("answer") is not None)
        evaluated_questions = sum(1 for q in session_state["questions"] if q.get("evaluation") is not None)
        
        # Calculate average scores (including 0 scores from unanswered questions)
        scores = {
            "confidence": [],
            "completeness": [],
            "technical_depth": [],
            "communication": [],
        }
        
        for q_data in session_state["questions"]:
            if q_data.get("evaluation"):
                eval_data = q_data["evaluation"]
                if hasattr(eval_data, 'confidence_score'):
                    scores["confidence"].append(eval_data.confidence_score)
                    scores["completeness"].append(eval_data.completeness_score)
                    scores["technical_depth"].append(eval_data.technical_depth_score)
                    scores["communication"].append(eval_data.communication_score)
        
        # Calculate average scores (all questions should have evaluations now)
        # We created evaluations for all unanswered questions, so all should have evaluations
        average_scores = None
        if total_questions > 0 and len(scores["confidence"]) == total_questions:
            average_scores = {
                "confidence": sum(scores["confidence"]) / total_questions,
                "completeness": sum(scores["completeness"]) / total_questions,
                "technical_depth": sum(scores["technical_depth"]) / total_questions,
                "communication": sum(scores["communication"]) / total_questions,
            }
        elif total_questions > 0:
            # Fallback: if somehow we don't have all evaluations, calculate with what we have
            num_evaluations = len(scores["confidence"]) if scores["confidence"] else total_questions
            average_scores = {
                "confidence": sum(scores["confidence"]) / num_evaluations if scores["confidence"] else 0.0,
                "completeness": sum(scores["completeness"]) / num_evaluations if scores["completeness"] else 0.0,
                "technical_depth": sum(scores["technical_depth"]) / num_evaluations if scores["technical_depth"] else 0.0,
                "communication": sum(scores["communication"]) / num_evaluations if scores["communication"] else 0.0,
            }
        
        # Calculate duration
        duration_seconds = None
        if session.created_at:
            now = datetime.utcnow()
            created = session.created_at if isinstance(session.created_at, datetime) else datetime.fromisoformat(str(session.created_at).replace('Z', '+00:00'))
            if isinstance(created, datetime):
                duration_seconds = (now - created.replace(tzinfo=None)).total_seconds()
        
        # Update session status to completed
        updated_session = crud_with_token.update_session(
            session_id=session_id,
            status="completed",
        )
        
        logger.info(f"Completed session {session_id} for user {user_id}")
        
        return SessionSummaryResponse(
            session=updated_session,
            total_questions=total_questions,
            answered_questions=answered_questions,
            evaluated_questions=evaluated_questions,
            average_scores=average_scores,
            duration_seconds=duration_seconds,
        )
        
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except DatabaseError as e:
        logger.error(f"Database error completing session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to complete session",
        )
    except Exception as e:
        logger.error(f"Unexpected error completing session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred",
        )
