"""Guardrails monitoring API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from src.api.auth import get_current_user
from src.shared.guardrails import get_guardrails_stats, get_validator
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

router = APIRouter()
security = HTTPBearer()


class GuardrailsStatsResponse(BaseModel):
    """Response model for guardrails statistics."""
    validations: int
    violations: int
    violation_rate_percent: float
    pii_detections: int
    profanity_detections: int
    toxic_detections: int


@router.get("/stats", response_model=GuardrailsStatsResponse)
async def get_guardrails_stats_endpoint(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Get guardrails statistics.
    
    Returns:
        Guardrails statistics including validation counts, violation rates, and detection counts
    """
    try:
        stats = get_guardrails_stats()
        
        return GuardrailsStatsResponse(
            validations=stats["validations"],
            violations=stats["violations"],
            violation_rate_percent=stats["violation_rate_percent"],
            pii_detections=stats["pii_detections"],
            profanity_detections=stats["profanity_detections"],
            toxic_detections=stats["toxic_detections"],
        )
    except Exception as e:
        logger.error(f"Error getting guardrails stats: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving guardrails statistics: {str(e)}",
        )

