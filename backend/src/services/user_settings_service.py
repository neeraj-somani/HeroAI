"""Service for retrieving user settings (API keys)."""
from uuid import UUID
from supabase import Client
from src.shared.exceptions import NotFoundError
import logging

logger = logging.getLogger(__name__)


def get_user_openai_api_key(user_id: UUID, client: Client) -> str | None:
    """
    Get user's OpenAI API key from settings.
    
    Args:
        user_id: User UUID
        client: Supabase client (with RLS token if needed)
        
    Returns:
        OpenAI API key or None if not set
        
    Raises:
        NotFoundError: If user settings not found (shouldn't happen, but handle gracefully)
    """
    try:
        result = client.table("user_settings").select("openai_api_key").eq("user_id", str(user_id)).execute()
        
        if not result.data:
            logger.warning(f"No settings found for user {user_id}")
            return None
        
        settings = result.data[0]
        api_key = settings.get("openai_api_key")
        
        if not api_key:
            logger.warning(f"OpenAI API key not set for user {user_id}")
            return None
        
        return api_key
        
    except Exception as e:
        logger.error(f"Error retrieving OpenAI API key for user {user_id}: {e}")
        return None


def get_user_tavily_api_key(user_id: UUID, client: Client) -> str | None:
    """
    Get user's Tavily API key from settings.
    
    Args:
        user_id: User UUID
        client: Supabase client (with RLS token if needed)
        
    Returns:
        Tavily API key or None if not set
        
    Raises:
        NotFoundError: If user settings not found (shouldn't happen, but handle gracefully)
    """
    try:
        result = client.table("user_settings").select("tavily_api_key").eq("user_id", str(user_id)).execute()
        
        if not result.data:
            logger.warning(f"No settings found for user {user_id}")
            return None
        
        settings = result.data[0]
        api_key = settings.get("tavily_api_key")
        
        if not api_key:
            logger.warning(f"Tavily API key not set for user {user_id}")
            return None
        
        return api_key
        
    except Exception as e:
        logger.error(f"Error retrieving Tavily API key for user {user_id}: {e}")
        return None
