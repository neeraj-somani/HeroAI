"""Session analytics API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from src.api.auth import get_current_user
from src.database.supabase_client import get_client, get_supabase_client_with_token
from src.services.session_analytics_service import (
    calculate_overall_interview_score,
    generate_session_report,
    get_session_replay,
    export_session_transcript,
)
import logging

logger = logging.getLogger(__name__)

router = APIRouter()
security = HTTPBearer()


class OverallScoreResponse(BaseModel):
    """Response model for overall interview score."""
    overall_score: float
    confidence_avg: float
    completeness_avg: float
    technical_depth_avg: float
    communication_avg: float
    total_evaluations: int
    score_breakdown: dict


@router.get("/{session_id}/overall-score", response_model=OverallScoreResponse)
async def get_overall_score(
    session_id: UUID,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Get overall interview score for a session.
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create a Supabase client with the user's token for RLS
        client_with_token = get_supabase_client_with_token(token)
        
        # Verify session belongs to user
        from src.database.crud import CRUDOperations
        crud = CRUDOperations(client=client_with_token)
        session = crud.get_session(session_id)
        
        if session.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this session",
            )
        
        # Calculate overall score
        score_data = calculate_overall_interview_score(session_id, client_with_token)
        
        if "error" in score_data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=score_data["error"],
            )
        
        return OverallScoreResponse(
            overall_score=score_data["overall_score"],
            confidence_avg=score_data["confidence_avg"],
            completeness_avg=score_data["completeness_avg"],
            technical_depth_avg=score_data["technical_depth_avg"],
            communication_avg=score_data["communication_avg"],
            total_evaluations=score_data["total_evaluations"],
            score_breakdown=score_data.get("score_breakdown", {}),
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting overall score: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error calculating overall score: {str(e)}",
        )


@router.get("/{session_id}/report")
async def get_session_report_endpoint(
    session_id: UUID,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Get comprehensive end-of-session report.
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create a Supabase client with the user's token for RLS
        client_with_token = get_supabase_client_with_token(token)
        
        # Verify session belongs to user
        from src.database.crud import CRUDOperations
        crud = CRUDOperations(client=client_with_token)
        session = crud.get_session(session_id)
        
        if session.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this session",
            )
        
        # Generate report
        report = generate_session_report(session_id, client_with_token)
        
        if "error" in report:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=report["error"],
            )
        
        return report
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating session report: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating report: {str(e)}",
        )


@router.get("/{session_id}/replay")
async def get_session_replay_endpoint(
    session_id: UUID,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Get session replay data for reconstructing the interview.
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create a Supabase client with the user's token for RLS
        client_with_token = get_supabase_client_with_token(token)
        
        # Verify session belongs to user
        from src.database.crud import CRUDOperations
        crud = CRUDOperations(client=client_with_token)
        session = crud.get_session(session_id)
        
        if session.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this session",
            )
        
        # Get replay data
        replay_data = get_session_replay(session_id, client_with_token)
        
        if "error" in replay_data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=replay_data["error"],
            )
        
        return replay_data
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting session replay: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting replay: {str(e)}",
        )


@router.get("/{session_id}/export")
async def export_session_transcript_endpoint(
    session_id: UUID,
    format: str = "text",
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Export session transcript in specified format (text, markdown, or json).
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create a Supabase client with the user's token for RLS
        client_with_token = get_supabase_client_with_token(token)
        
        # Verify session belongs to user
        from src.database.crud import CRUDOperations
        crud = CRUDOperations(client=client_with_token)
        session = crud.get_session(session_id)
        
        if session.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this session",
            )
        
        # Validate format
        if format not in ["text", "markdown", "json"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Format must be 'text', 'markdown', or 'json'",
            )
        
        # Export transcript
        transcript = export_session_transcript(session_id, format=format, client=client_with_token)
        
        # Determine content type
        content_type_map = {
            "text": "text/plain",
            "markdown": "text/markdown",
            "json": "application/json",
        }
        
        # Determine file extension
        extension_map = {
            "text": "txt",
            "markdown": "md",
            "json": "json",
        }
        
        filename = f"session_{session_id}_{format}.{extension_map[format]}"
        
        return Response(
            content=transcript,
            media_type=content_type_map[format],
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error exporting transcript: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error exporting transcript: {str(e)}",
        )

