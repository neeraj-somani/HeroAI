"""Dashboard analytics API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel
from uuid import UUID
from typing import Optional, List
from datetime import datetime, timedelta
from src.shared.auth import get_current_user, security
from src.database.supabase_client import get_supabase_client_with_token
from src.services.dashboard_service import DashboardService
from src.shared.caching import get_cache, set_cache, generate_cache_key
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

# Cache TTL for dashboard metrics (10 minutes)
CACHE_TTL = 600


class DashboardMetricsResponse(BaseModel):
    """Response model for dashboard metrics."""
    total_interviews: int
    average_scores: dict
    average_session_duration_minutes: float
    weak_areas: List[dict]
    most_practiced_technologies: List[dict]


class ScoreTrend(BaseModel):
    """Model for score trend data point."""
    date: str
    average_score: float


class DashboardTrendsResponse(BaseModel):
    """Response model for dashboard trends."""
    trends: List[ScoreTrend]


class TechnologyBreakdown(BaseModel):
    """Model for technology breakdown."""
    technology: str
    count: int
    average_score: float


class DashboardBreakdownResponse(BaseModel):
    """Response model for dashboard breakdown."""
    breakdown: List[TechnologyBreakdown]


@router.get("/metrics", response_model=DashboardMetricsResponse)
async def get_dashboard_metrics(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
    start_date: Optional[str] = Query(None, description="Start date filter (ISO format)"),
    end_date: Optional[str] = Query(None, description="End date filter (ISO format)"),
    technology: Optional[str] = Query(None, description="Technology filter"),
    position: Optional[str] = Query(None, description="Position filter"),
):
    """
    Get comprehensive dashboard metrics.
    
    Returns:
        Dashboard metrics including total interviews, average scores, session duration, weak areas, and most practiced technologies
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create Supabase client with user token
        client = get_supabase_client_with_token(token)
        service = DashboardService(client)
        
        # Parse date filters
        start_dt = datetime.fromisoformat(start_date.replace("Z", "+00:00")) if start_date else None
        end_dt = datetime.fromisoformat(end_date.replace("Z", "+00:00")) if end_date else None
        
        # Check cache
        cache_key = generate_cache_key(
            "dashboard_metrics",
            str(user_id),
            start_date or "",
            end_date or "",
            technology or "",
            position or "",
        )
        cached_data = get_cache(cache_key)
        if cached_data:
            logger.debug("Returning cached dashboard metrics")
            return DashboardMetricsResponse(**cached_data)
        
        # Calculate metrics
        total_interviews = service.get_total_interviews(
            user_id=user_id,
            start_date=start_dt,
            end_date=end_dt,
            technology=technology,
            position=position,
        )
        
        average_scores = service.get_average_scores(
            user_id=user_id,
            start_date=start_dt,
            end_date=end_dt,
            technology=technology,
            position=position,
        )
        
        average_session_duration = service.get_average_session_duration(
            user_id=user_id,
            start_date=start_dt,
            end_date=end_dt,
        )
        
        weak_areas = service.get_weak_areas(
            user_id=user_id,
            start_date=start_dt,
            end_date=end_dt,
        )
        
        most_practiced_technologies = service.get_technology_breakdown(
            user_id=user_id,
            start_date=start_dt,
            end_date=end_dt,
        )
        
        response_data = {
            "total_interviews": total_interviews,
            "average_scores": average_scores,
            "average_session_duration_minutes": average_session_duration,
            "weak_areas": weak_areas,
            "most_practiced_technologies": most_practiced_technologies,
        }
        
        # Cache the result
        set_cache(cache_key, response_data, ttl=CACHE_TTL)
        
        return DashboardMetricsResponse(**response_data)
        
    except Exception as e:
        logger.error(f"Error getting dashboard metrics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve dashboard metrics: {str(e)}",
        )


@router.get("/trends", response_model=DashboardTrendsResponse)
async def get_dashboard_trends(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
    days: int = Query(30, ge=1, le=365, description="Number of days to look back"),
    technology: Optional[str] = Query(None, description="Technology filter"),
    position: Optional[str] = Query(None, description="Position filter"),
):
    """
    Get score trends over time.
    
    Returns:
        Score trends data for the specified time period
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create Supabase client with user token
        client = get_supabase_client_with_token(token)
        service = DashboardService(client)
        
        # Check cache
        cache_key = generate_cache_key(
            "dashboard_trends",
            str(user_id),
            str(days),
            technology or "",
            position or "",
        )
        cached_data = get_cache(cache_key)
        if cached_data:
            logger.debug("Returning cached dashboard trends")
            return DashboardTrendsResponse(**cached_data)
        
        # Get trends
        trends_data = service.get_score_trends(
            user_id=user_id,
            days=days,
            technology=technology,
            position=position,
        )
        
        response_data = {
            "trends": [ScoreTrend(**t) for t in trends_data],
        }
        
        # Cache the result
        set_cache(cache_key, response_data, ttl=CACHE_TTL)
        
        return DashboardTrendsResponse(**response_data)
        
    except Exception as e:
        logger.error(f"Error getting dashboard trends: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve dashboard trends: {str(e)}",
        )


@router.get("/breakdown", response_model=DashboardBreakdownResponse)
async def get_dashboard_breakdown(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
    start_date: Optional[str] = Query(None, description="Start date filter (ISO format)"),
    end_date: Optional[str] = Query(None, description="End date filter (ISO format)"),
):
    """
    Get breakdown by technology.
    
    Returns:
        Technology breakdown with interview counts and average scores
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create Supabase client with user token
        client = get_supabase_client_with_token(token)
        service = DashboardService(client)
        
        # Parse date filters
        start_dt = datetime.fromisoformat(start_date.replace("Z", "+00:00")) if start_date else None
        end_dt = datetime.fromisoformat(end_date.replace("Z", "+00:00")) if end_date else None
        
        # Check cache
        cache_key = generate_cache_key(
            "dashboard_breakdown",
            str(user_id),
            start_date or "",
            end_date or "",
        )
        cached_data = get_cache(cache_key)
        if cached_data:
            logger.debug("Returning cached dashboard breakdown")
            return DashboardBreakdownResponse(**cached_data)
        
        # Get breakdown
        breakdown_data = service.get_technology_breakdown(
            user_id=user_id,
            start_date=start_dt,
            end_date=end_dt,
        )
        
        response_data = {
            "breakdown": [TechnologyBreakdown(**b) for b in breakdown_data],
        }
        
        # Cache the result
        set_cache(cache_key, response_data, ttl=CACHE_TTL)
        
        return DashboardBreakdownResponse(**response_data)
        
    except Exception as e:
        logger.error(f"Error getting dashboard breakdown: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve dashboard breakdown: {str(e)}",
        )

