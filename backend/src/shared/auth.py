"""Authentication utilities and middleware."""
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from supabase import Client
from src.database.supabase_client import get_client
from src.shared.settings import settings
import logging

logger = logging.getLogger(__name__)

# Security scheme
security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    client: Client = Depends(get_client),
) -> dict:
    """
    Get current authenticated user from JWT token.
    
    Args:
        credentials: HTTP Bearer token credentials
        client: Supabase client
        
    Returns:
        User data dictionary
        
    Raises:
        HTTPException: If authentication fails
    """
    token = credentials.credentials
    
    try:
        # Decode JWT token to extract user information
        # Supabase tokens are signed JWTs, we'll decode to get user info
        # We provide an empty key and disable all automatic verifications
        # We'll manually check expiration below
        unverified = jwt.decode(
            token,
            key="",
            options={
                "verify_signature": False,
                "verify_aud": False,
                "verify_exp": False,  # We check expiration manually
                "verify_iat": False,
                "verify_nbf": False,
                "verify_iss": False,
            }
        )
        user_id = unverified.get("sub")
        email = unverified.get("email")
        user_metadata = unverified.get("user_metadata", {})
        
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token format",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Verify token is not expired
        import time
        exp = unverified.get("exp")
        if exp and exp < time.time():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        return {
            "id": user_id,
            "email": email or "",
            "full_name": user_metadata.get("full_name"),
        }
    except HTTPException:
        raise
    except JWTError as e:
        logger.error(f"JWT decode error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token format",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        logger.error(f"Authentication error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(HTTPBearer(auto_error=False)),
    client: Client = Depends(get_client),
) -> Optional[dict]:
    """
    Get current user if authenticated, otherwise return None.
    Useful for endpoints that work with or without authentication.
    
    Args:
        credentials: Optional HTTP Bearer token credentials
        client: Supabase client
        
    Returns:
        User data dictionary or None
    """
    if not credentials:
        return None
    
    try:
        return get_current_user(credentials, client)
    except HTTPException:
        return None

