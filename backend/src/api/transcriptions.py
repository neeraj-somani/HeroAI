"""Transcription API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel
from uuid import UUID
from typing import Optional
from src.shared.auth import get_current_user, security
from src.database.supabase_client import get_supabase_client_with_token
from src.services.transcription_service import (
    transcribe_audio_with_cache,
    validate_transcription_quality,
)
from src.services.user_settings_service import get_user_openai_api_key
from src.storage.file_storage import read_audio_answer
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class TranscriptionRequest(BaseModel):
    """Request model for transcription."""
    audio_file_path: Optional[str] = None
    language: Optional[str] = None  # Language code (e.g., 'en', 'es')


class TranscriptionResponse(BaseModel):
    """Response model for transcription."""
    transcription: str
    language: Optional[str] = None
    cached: bool = False
    validation_warnings: Optional[list[dict]] = None


@router.post("", response_model=TranscriptionResponse)
async def transcribe_audio_file(
    audio_file: Optional[UploadFile] = File(None, description="Audio file to transcribe"),
    audio_file_path: Optional[str] = Form(None, description="Path to audio file (alternative to upload)"),
    language: Optional[str] = Form(None, description="Language code (e.g., 'en', 'es'). Auto-detects if not provided."),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Transcribe an audio file using OpenAI Whisper API.
    
    Either provide an audio_file upload or audio_file_path (relative to project root).
    Uses caching to avoid redundant API calls for identical audio files.
    
    Args:
        audio_file: Audio file upload (optional if audio_file_path provided)
        audio_file_path: Path to audio file (optional if audio_file provided)
        language: Optional language code for transcription
        credentials: JWT credentials
        current_user: Current authenticated user
        
    Returns:
        Transcribed text
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create a Supabase client with the user's token for RLS
        client_with_token = get_supabase_client_with_token(token)
        
        # Get user's OpenAI API key
        openai_api_key = get_user_openai_api_key(user_id, client_with_token)
        if not openai_api_key:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="OpenAI API key not configured. Please set your API key in settings.",
            )
        
        # Get audio data
        audio_data: bytes
        cached = False
        
        if audio_file:
            # Read from uploaded file
            audio_data = await audio_file.read()
            if len(audio_data) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Audio file is empty",
                )
        elif audio_file_path:
            # Read from file path
            try:
                audio_data = read_audio_answer(audio_file_path)
            except FileNotFoundError:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Audio file not found: {audio_file_path}",
                )
            except Exception as e:
                logger.error(f"Error reading audio file: {e}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to read audio file",
                )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Either audio_file or audio_file_path must be provided",
            )
        
        # Transcribe audio (with caching)
        try:
            transcription, cached = transcribe_audio_with_cache(
                audio_data,
                openai_api_key,
                language=language,
            )
            
        except ValueError as e:
            logger.error(f"Invalid audio data: {e}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e),
            )
        except Exception as e:
            logger.error(f"Error transcribing audio: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Transcription failed: {str(e)}",
            )
        
        # Validate transcription quality (basic check)
        is_valid, error_message = validate_transcription_quality(transcription)
        if not is_valid:
            logger.warning(f"Transcription quality validation failed: {error_message}")
            # Don't fail the request, but log the warning
        
        # Validate transcription with guardrails (comprehensive check)
        from src.services.transcription_service import validate_transcription_with_guardrails
        guardrails_valid, guardrails_error, guardrails_results = validate_transcription_with_guardrails(transcription)
        if not guardrails_valid:
            logger.warning(f"Transcription guardrails validation failed: {guardrails_error}")
            # Don't fail the request, but log the warning
            # The transcription might still be useful, but has violations
        
        # Collect validation warnings
        validation_warnings = []
        if not guardrails_valid:
            validation_warnings = guardrails_results.get("violations", [])
        
        logger.info(
            f"Transcription completed for user {user_id} "
            f"(length: {len(transcription)} chars, cached: {cached}, "
            f"warnings: {len(validation_warnings)})"
        )
        
        return TranscriptionResponse(
            transcription=transcription,
            language=language,
            cached=cached,
            validation_warnings=validation_warnings if validation_warnings else None,
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error transcribing audio: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred",
        )


@router.post("/validate", response_model=dict)
async def validate_transcription(
    transcription: str = Form(..., description="Transcription text to validate"),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Validate transcription quality.
    
    Args:
        transcription: Transcription text to validate
        credentials: JWT credentials
        current_user: Current authenticated user
        
    Returns:
        Validation result
    """
    try:
        is_valid, error_message = validate_transcription_quality(transcription)
        
        return {
            "valid": is_valid,
            "error": error_message,
        }
        
    except Exception as e:
        logger.error(f"Error validating transcription: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred",
        )

