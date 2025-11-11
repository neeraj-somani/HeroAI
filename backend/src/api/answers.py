"""Answer submission API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from uuid import UUID
from src.shared.auth import get_current_user, security
from src.database.crud import CRUDOperations
from src.database.supabase_client import get_supabase_client_with_token
from src.database.models import (
    AnswerCreate,
    AnswerResponse,
)
from src.storage.file_storage import save_text_answer, save_audio_answer, read_audio_answer
from src.shared.exceptions import DatabaseError, NotFoundError
from src.shared.guardrails import get_validator, GuardrailsValidationError
from src.services.transcription_service import transcribe_audio_with_cache
from src.services.user_settings_service import get_user_openai_api_key
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class AnswerSubmitRequest(BaseModel):
    """Request model for answer submission."""
    question_id: UUID = Field(..., description="Question ID")
    answer_text: str = Field(..., min_length=1, description="Answer text content")


class AnswerSubmitResponse(BaseModel):
    """Response model for answer submission."""
    answer: AnswerResponse
    file_path: str
    message: str


@router.post("", response_model=AnswerSubmitResponse)
async def submit_answer(
    request: AnswerSubmitRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Submit a text answer for a question.
    
    This endpoint:
    1. Validates the question exists and belongs to the user's session
    2. Saves the answer text to the local filesystem
    3. Saves the answer record to the database
    4. Returns the created answer and file path
    
    Args:
        request: Answer submission data
        credentials: JWT credentials
        current_user: Current authenticated user
        
    Returns:
        Created answer with file path
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create a Supabase client with the user's token for RLS
        client_with_token = get_supabase_client_with_token(token)
        crud_with_token = CRUDOperations(client=client_with_token)
        
        # Verify question exists (this will also check RLS)
        try:
            question = crud_with_token.get_question(request.question_id)
        except NotFoundError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Question not found",
            )
        
        # Validate answer with guardrails
        try:
            validator = get_validator()
            validation_result = validator.validate_answer(request.answer_text)
            logger.info(f"Answer validation passed for user {user_id}")
        except GuardrailsValidationError as e:
            logger.warning(f"Answer validation failed for user {user_id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Answer validation failed: {str(e)}. Please ensure your answer does not contain personal information, profanity, or inappropriate content.",
            )
        except Exception as e:
            logger.error(f"Error during guardrails validation: {e}")
            # On validation error, allow the answer but log the error
            # This ensures the system remains functional even if guardrails fail
            logger.warning("Guardrails validation error, allowing answer submission")
        
        # Save answer text to filesystem
        try:
            file_path = save_text_answer(user_id, request.answer_text)
        except OSError as e:
            logger.error(f"Error saving answer to filesystem: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save answer to filesystem",
            )
        
        # Create answer in database
        answer_create = AnswerCreate(
            question_id=request.question_id,
            user_id=user_id,
            answer_text=request.answer_text,
        )
        
        try:
            answer = crud_with_token.create_answer(answer_create)
        except DatabaseError as e:
            logger.error(f"Error creating answer in database: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save answer to database",
            )
        
        logger.info(
            f"Answer {answer.id} submitted for question {request.question_id} by user {user_id}"
        )
        
        return AnswerSubmitResponse(
            answer=answer,
            file_path=file_path,
            message="Answer saved successfully",
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error submitting answer: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred",
        )


@router.post("/audio", response_model=AnswerSubmitResponse)
async def submit_audio_answer(
    question_id: UUID = Form(..., description="Question ID"),
    audio_file: UploadFile = File(..., description="Audio file"),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Submit an audio answer for a question.
    
    This endpoint:
    1. Validates the question exists and belongs to the user's session
    2. Validates the audio file format
    3. Saves the audio file to the local filesystem
    4. Saves the answer record to the database
    5. Returns the created answer and file path
    
    Args:
        question_id: Question UUID
        audio_file: Audio file upload
        credentials: JWT credentials
        current_user: Current authenticated user
        
    Returns:
        Created answer with file path
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create a Supabase client with the user's token for RLS
        client_with_token = get_supabase_client_with_token(token)
        crud_with_token = CRUDOperations(client=client_with_token)
        
        # Verify question exists (this will also check RLS)
        try:
            question = crud_with_token.get_question(question_id)
        except NotFoundError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Question not found",
            )
        
        # Validate audio file format
        allowed_content_types = {
            "audio/mpeg", "audio/mp3", "audio/mp4", "audio/wav", 
            "audio/wave", "audio/ogg", "audio/webm", "audio/m4a"
        }
        allowed_extensions = {"mp3", "wav", "ogg", "webm", "m4a"}
        
        content_type = audio_file.content_type or ""
        file_extension = ""
        
        # Extract extension from filename
        if audio_file.filename:
            file_extension = audio_file.filename.split(".")[-1].lower()
        
        # Validate content type or extension
        if content_type not in allowed_content_types and file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Invalid audio file format. Allowed formats: "
                    f"{', '.join(allowed_extensions)}. "
                    f"Received: content_type={content_type}, extension={file_extension}"
                ),
            )
        
        # Use extension from filename, or default to mp3
        if not file_extension or file_extension not in allowed_extensions:
            file_extension = "mp3"
        
        # Read audio file data
        try:
            audio_data = await audio_file.read()
            if len(audio_data) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Audio file is empty",
                )
        except Exception as e:
            logger.error(f"Error reading audio file: {e}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to read audio file",
            )
        
        # Save audio file to filesystem
        try:
            audio_file_path = save_audio_answer(user_id, audio_data, file_extension)
        except ValueError as e:
            logger.error(f"Invalid audio file extension: {e}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e),
            )
        except OSError as e:
            logger.error(f"Error saving audio to filesystem: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save audio file to filesystem",
            )
        
        # Create answer in database (audio_file_path set, answer_text is None)
        answer_create = AnswerCreate(
            question_id=question_id,
            user_id=user_id,
            answer_text=None,
            audio_file_path=audio_file_path,
        )
        
        try:
            answer = crud_with_token.create_answer(answer_create)
        except DatabaseError as e:
            logger.error(f"Error creating answer in database: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save answer to database",
            )
        
        # Automatically transcribe audio if OpenAI API key is available
        transcription_text = None
        try:
            openai_api_key = get_user_openai_api_key(user_id, client_with_token)
            if openai_api_key:
                logger.info(f"Transcribing audio for answer {answer.id}")
                transcription_text, was_cached = transcribe_audio_with_cache(
                    audio_data,
                    openai_api_key,
                )
                
                # Update answer with transcription
                answer = crud_with_token.update_answer(
                    answer.id,
                    transcription_text=transcription_text,
                )
                logger.info(
                    f"Transcription completed for answer {answer.id} "
                    f"(length: {len(transcription_text)} chars, cached: {was_cached})"
                )
            else:
                logger.info(f"OpenAI API key not configured for user {user_id}, skipping transcription")
        except Exception as e:
            # Don't fail the answer submission if transcription fails
            logger.warning(f"Transcription failed for answer {answer.id}: {e}")
            # Answer is still saved, just without transcription
        
        logger.info(
            f"Audio answer {answer.id} submitted for question {question_id} by user {user_id} "
            f"(file: {audio_file_path}, size: {len(audio_data)} bytes, transcribed: {transcription_text is not None})"
        )
        
        return AnswerSubmitResponse(
            answer=answer,
            file_path=audio_file_path,
            message="Audio answer saved successfully" + (" and transcribed" if transcription_text else ""),
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error submitting audio answer: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred",
        )


@router.get("/{answer_id}", response_model=AnswerResponse)
async def get_answer(
    answer_id: UUID,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Get an answer by ID.
    
    Args:
        answer_id: Answer UUID
        credentials: JWT credentials
        current_user: Current authenticated user
        
    Returns:
        Answer data
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create a Supabase client with the user's token for RLS
        client_with_token = get_supabase_client_with_token(token)
        crud_with_token = CRUDOperations(client=client_with_token)
        
        # Get answer (RLS will ensure user can only access their own answers)
        try:
            answer = crud_with_token.get_answer(answer_id)
        except NotFoundError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Answer not found",
            )
        
        # Verify answer belongs to user (additional check)
        if answer.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this answer",
            )
        
        return answer
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error getting answer: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred",
        )

