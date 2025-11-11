"""User settings API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials
from uuid import UUID
from src.database.supabase_client import get_supabase_client_with_token
from src.shared.auth import get_current_user, security
from src.database.auth_models import UserSettingsUpdate, UserSettingsResponse
from src.services.api_key_validator import APIKeyValidator
from src.shared.exceptions import ValidationError, NotFoundError
import logging
from datetime import datetime

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/settings", response_model=UserSettingsResponse)
async def get_user_settings(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
) -> UserSettingsResponse:
    """
    Get user settings (API keys).
    
    Args:
        credentials: JWT credentials
        current_user: Current authenticated user
        
    Returns:
        User settings with masked API keys
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create a Supabase client with the user's token for RLS
        client = get_supabase_client_with_token(token)
        
        # Query user_settings table
        result = client.table("user_settings").select("*").eq("user_id", str(user_id)).execute()
        
        if not result.data:
            # Return default empty settings if none exist
            return UserSettingsResponse(
                user_id=user_id,
                openai_api_key=None,
                tavily_api_key=None,
                updated_at=datetime.utcnow(),
            )
        
        settings_data = result.data[0]
        
        # Mask API keys for display (show only last 4 characters)
        openai_key = settings_data.get("openai_api_key")
        tavily_key = settings_data.get("tavily_api_key")
        
        masked_openai = f"sk-...{openai_key[-4:]}" if openai_key and len(openai_key) > 4 else None
        masked_tavily = f"...{tavily_key[-4:]}" if tavily_key and len(tavily_key) > 4 else None
        
        return UserSettingsResponse(
            user_id=user_id,
            openai_api_key=masked_openai,
            tavily_api_key=masked_tavily,
            updated_at=datetime.fromisoformat(settings_data["updated_at"].replace("Z", "+00:00")),
        )
    except Exception as e:
        logger.error(f"Error getting user settings: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve user settings",
        )


@router.put("/settings", response_model=UserSettingsResponse)
async def update_user_settings(
    settings_update: UserSettingsUpdate,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
) -> UserSettingsResponse:
    """
    Update user settings (API keys).
    
    Args:
        settings_update: Settings update data
        credentials: JWT credentials
        current_user: Current authenticated user
        
    Returns:
        Updated user settings
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create a Supabase client with the user's token for RLS
        client = get_supabase_client_with_token(token)
        
        validator = APIKeyValidator()
        
        # Validate API keys if provided
        if settings_update.openai_api_key:
            is_valid, error = validator.validate_openai_key(settings_update.openai_api_key)
            if not is_valid:
                raise ValidationError(f"OpenAI API key validation failed: {error}")
        
        if settings_update.tavily_api_key:
            # Validate Tavily API key, but don't block saving if validation fails due to network/timeout issues
            try:
                is_valid, error = validator.validate_tavily_key(settings_update.tavily_api_key)
                if not is_valid:
                    # Only reject if we got a clear authentication error
                    if error and "unauthorized" in error.lower():
                        logger.warning(f"Tavily API key validation failed for user {user_id}: {error}")
                        raise ValidationError(f"Tavily API key validation failed: {error}")
                    else:
                        # For other validation errors (format, timeout, etc.), allow saving
                        logger.info(f"Tavily API key validation returned warning for user {user_id}: {error}, but allowing save")
            except ValidationError:
                # Re-raise validation errors (auth failures)
                raise
            except Exception as validation_exception:
                # If validation itself fails (e.g., network error, timeout), log but don't block saving
                logger.warning(f"Tavily API key validation encountered an error for user {user_id}: {validation_exception}")
                # Still allow saving - the key will be validated when actually used
                logger.info(f"Allowing Tavily API key save despite validation error - will validate on use")
        
        # Prepare update data (only include non-None values)
        update_data: dict = {"updated_at": datetime.utcnow().isoformat()}
        
        if settings_update.openai_api_key is not None:
            update_data["openai_api_key"] = settings_update.openai_api_key
        if settings_update.tavily_api_key is not None:
            update_data["tavily_api_key"] = settings_update.tavily_api_key
        
        # Check if settings exist
        existing = client.table("user_settings").select("*").eq("user_id", str(user_id)).execute()
        
        if existing.data:
            # Update existing settings
            result = (
                client.table("user_settings")
                .update(update_data)
                .eq("user_id", str(user_id))
                .execute()
            )
        else:
            # Create new settings
            update_data["user_id"] = str(user_id)
            result = client.table("user_settings").insert(update_data).execute()
        
        if not result.data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update user settings",
            )
        
        settings_data = result.data[0]
        
        # Mask API keys for response
        openai_key = settings_data.get("openai_api_key")
        tavily_key = settings_data.get("tavily_api_key")
        
        masked_openai = f"sk-...{openai_key[-4:]}" if openai_key and len(openai_key) > 4 else None
        masked_tavily = f"...{tavily_key[-4:]}" if tavily_key and len(tavily_key) > 4 else None
        
        return UserSettingsResponse(
            user_id=user_id,
            openai_api_key=masked_openai,
            tavily_api_key=masked_tavily,
            updated_at=datetime.fromisoformat(settings_data["updated_at"].replace("Z", "+00:00")),
        )
    except ValidationError as ve:
        # ValidationError is already an HTTPException, just re-raise it
        logger.warning(f"Validation error updating user settings for user {user_id}: {ve.detail}")
        raise
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        logger.error(f"Error updating user settings for user {user_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update user settings: {str(e)}",
        )

