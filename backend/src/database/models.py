"""Database models and Pydantic schemas."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from uuid import UUID, uuid4


# ============================================================================
# Pydantic Models (API Request/Response Schemas)
# ============================================================================

class UserBase(BaseModel):
    """Base user model."""
    email: str
    full_name: Optional[str] = None


class UserCreate(UserBase):
    """User creation model."""
    password: str


class UserResponse(UserBase):
    """User response model."""
    id: UUID
    created_at: datetime
    
    class Config:
        from_attributes = True


class InterviewSessionBase(BaseModel):
    """Base interview session model."""
    user_id: UUID
    position: str
    technology: str
    difficulty: str = "medium"


class InterviewSessionCreate(InterviewSessionBase):
    """Interview session creation model."""
    pass


class InterviewSessionResponse(InterviewSessionBase):
    """Interview session response model."""
    id: UUID
    created_at: datetime
    updated_at: datetime
    status: str = "active"
    current_question_index: int = 0
    total_questions: int = 0
    
    class Config:
        from_attributes = True


class QuestionBase(BaseModel):
    """Base question model."""
    session_id: UUID
    question_text: str
    technology: str
    difficulty: str
    position: str


class QuestionCreate(QuestionBase):
    """Question creation model."""
    pass


class QuestionResponse(QuestionBase):
    """Question response model."""
    id: UUID
    created_at: datetime
    
    class Config:
        from_attributes = True


class AnswerBase(BaseModel):
    """Base answer model."""
    question_id: UUID
    user_id: UUID
    answer_text: Optional[str] = None
    audio_file_path: Optional[str] = None
    transcription_text: Optional[str] = None


class AnswerCreate(AnswerBase):
    """Answer creation model."""
    pass


class AnswerResponse(AnswerBase):
    """Answer response model."""
    id: UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class EvaluationBase(BaseModel):
    """Base evaluation model."""
    answer_id: UUID
    question_id: UUID
    confidence_score: float = Field(ge=0.0, le=10.0)
    completeness_score: float = Field(ge=0.0, le=10.0)
    technical_depth_score: float = Field(ge=0.0, le=10.0)
    communication_score: float = Field(ge=0.0, le=10.0)
    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)


class EvaluationCreate(EvaluationBase):
    """Evaluation creation model."""
    pass


class EvaluationResponse(EvaluationBase):
    """Evaluation response model."""
    id: UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ============================================================================
# Health Check Models
# ============================================================================

class HealthResponse(BaseModel):
    """Health check response model."""
    status: str
    version: str
    timestamp: datetime


class DatabaseHealthResponse(BaseModel):
    """Database health check response model."""
    status: str
    message: str
    timestamp: datetime

