"""Authentication-related Pydantic models."""
from pydantic import BaseModel, EmailStr
from uuid import UUID
from datetime import datetime


class SignUpRequest(BaseModel):
    """Sign up request model."""
    email: EmailStr
    password: str
    full_name: str | None = None


class SignInRequest(BaseModel):
    """Sign in request model."""
    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    """Authentication response model."""
    access_token: str
    refresh_token: str | None = None
    token_type: str = "bearer"
    user: "UserResponse"


class UserResponse(BaseModel):
    """User response model."""
    id: UUID
    email: str
    full_name: str | None = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class UserSettingsBase(BaseModel):
    """Base user settings model."""
    openai_api_key: str | None = None
    tavily_api_key: str | None = None


class UserSettingsCreate(UserSettingsBase):
    """User settings creation model."""
    user_id: UUID


class UserSettingsUpdate(UserSettingsBase):
    """User settings update model."""
    pass


class UserSettingsResponse(UserSettingsBase):
    """User settings response model."""
    user_id: UUID
    updated_at: datetime
    
    class Config:
        from_attributes = True

