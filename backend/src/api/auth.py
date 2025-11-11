"""Authentication API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from supabase import Client
from src.database.supabase_client import get_client
from src.shared.auth import get_current_user
from src.database.auth_models import (
    SignUpRequest,
    SignInRequest,
    AuthResponse,
    UserResponse,
)
from src.shared.exceptions import ValidationError
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/auth/signup", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def sign_up(
    request: SignUpRequest,
    client: Client = Depends(get_client),
) -> AuthResponse:
    """
    Sign up a new user.
    
    Args:
        request: Sign up request data
        client: Supabase client
        
    Returns:
        Authentication response with tokens and user data
    """
    try:
        # Create user with Supabase Auth
        auth_response = client.auth.sign_up(
            {
                "email": request.email,
                "password": request.password,
                "options": {
                    "data": {
                        "full_name": request.full_name,
                    }
                }
            }
        )
        
        if not auth_response.user:
            raise ValidationError("Failed to create user")
        
        # Get access token
        access_token = auth_response.session.access_token if auth_response.session else ""
        refresh_token = auth_response.session.refresh_token if auth_response.session else None
        
        return AuthResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            user=UserResponse(
                id=auth_response.user.id,
                email=auth_response.user.email or "",
                full_name=auth_response.user.user_metadata.get("full_name") if auth_response.user.user_metadata else None,
                created_at=auth_response.user.created_at,
            ),
        )
    except Exception as e:
        logger.error(f"Sign up error: {e}")
        if "already registered" in str(e).lower() or "already exists" in str(e).lower():
            raise ValidationError("Email already registered")
        raise ValidationError(f"Failed to sign up: {str(e)}")


@router.post("/auth/signin", response_model=AuthResponse)
async def sign_in(
    request: SignInRequest,
    client: Client = Depends(get_client),
) -> AuthResponse:
    """
    Sign in an existing user.
    
    Args:
        request: Sign in request data
        client: Supabase client
        
    Returns:
        Authentication response with tokens and user data
    """
    try:
        # Sign in with Supabase Auth
        auth_response = client.auth.sign_in_with_password(
            {
                "email": request.email,
                "password": request.password,
            }
        )
        
        if not auth_response.user or not auth_response.session:
            raise ValidationError("Invalid email or password")
        
        return AuthResponse(
            access_token=auth_response.session.access_token,
            refresh_token=auth_response.session.refresh_token,
            token_type="bearer",
            user=UserResponse(
                id=auth_response.user.id,
                email=auth_response.user.email or "",
                full_name=auth_response.user.user_metadata.get("full_name") if auth_response.user.user_metadata else None,
                created_at=auth_response.user.created_at,
            ),
        )
    except Exception as e:
        logger.error(f"Sign in error: {e}")
        raise ValidationError("Invalid email or password")


@router.post("/auth/signout")
async def sign_out(
    client: Client = Depends(get_client),
    current_user: dict = Depends(get_current_user),
) -> dict[str, str]:
    """
    Sign out the current user.
    
    Args:
        client: Supabase client
        current_user: Current authenticated user
        
    Returns:
        Success message
    """
    try:
        client.auth.sign_out()
        return {"message": "Signed out successfully"}
    except Exception as e:
        logger.error(f"Sign out error: {e}")
        # Even if sign out fails, we can return success
        return {"message": "Signed out successfully"}


@router.get("/auth/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: dict = Depends(get_current_user),
    client: Client = Depends(get_client),
) -> UserResponse:
    """
    Get current authenticated user information.
    
    Args:
        current_user: Current authenticated user from token
        client: Supabase client
        
    Returns:
        User information
    """
    try:
        # Get fresh user data from Supabase
        user_response = client.auth.get_user()
        
        if not user_response.user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
            )
        
        return UserResponse(
            id=user_response.user.id,
            email=user_response.user.email or "",
            full_name=user_response.user.user_metadata.get("full_name") if user_response.user.user_metadata else None,
            created_at=user_response.user.created_at,
        )
    except Exception as e:
        logger.error(f"Get current user error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not retrieve user information",
        )

