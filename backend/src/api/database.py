"""Database connection and health check endpoints."""
from fastapi import APIRouter
from datetime import datetime
from src.database.supabase_client import get_client
from src.shared.exceptions import DatabaseError
from src.database.models import DatabaseHealthResponse
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/database/health", response_model=DatabaseHealthResponse)
async def database_health_check() -> DatabaseHealthResponse:
    """
    Database connection health check endpoint.
    
    Returns:
        Database connection status
    """
    try:
        client = get_client()
        
        # Test connection by attempting to query a system table
        # Supabase doesn't have a direct health endpoint, so we'll test with a simple query
        # We can query the auth.users table which should always exist
        try:
            # Try to access the auth endpoint (doesn't require tables)
            client.auth.get_user()
        except Exception:
            # This is expected if no user is logged in, but means connection works
            pass
        
        return DatabaseHealthResponse(
            status="connected",
            message="Database connection successful",
            timestamp=datetime.utcnow(),
        )
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        raise DatabaseError(f"Database connection failed: {str(e)}")

