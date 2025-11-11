"""Cache management API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel
from src.shared.auth import get_current_user, security
from src.shared.caching import get_cache_stats, clear_cache
from src.shared.guardrails import get_guardrails_stats
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class CacheStatsResponse(BaseModel):
    """Response model for cache statistics."""
    cache: dict
    guardrails: dict


@router.get("/stats", response_model=CacheStatsResponse)
async def get_cache_statistics(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Get cache and guardrails statistics.
    
    Returns:
        Cache and guardrails performance metrics
    """
    try:
        cache_stats = get_cache_stats()
        guardrails_stats = get_guardrails_stats()
        
        return CacheStatsResponse(
            cache=cache_stats,
            guardrails=guardrails_stats,
        )
    except Exception as e:
        logger.error(f"Error getting cache statistics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve cache statistics",
        )


@router.delete("")
async def clear_cache_endpoint(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Clear the LLM cache database.
    
    Note: This is a destructive operation. Use with caution.
    
    Returns:
        Success message
    """
    try:
        success = clear_cache()
        if success:
            return {"message": "Cache cleared successfully"}
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to clear cache",
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error clearing cache: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to clear cache",
        )

