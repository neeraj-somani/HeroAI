"""Transcription service for audio answers using OpenAI Whisper API."""
from pathlib import Path
from typing import Optional
from uuid import UUID
from openai import OpenAI
from src.services.user_settings_service import get_user_openai_api_key
from src.database.supabase_client import get_supabase_client_with_token
from src.storage.file_storage import read_audio_answer, _PROJECT_ROOT
from src.shared.guardrails import get_validator
import hashlib
import json
import logging

logger = logging.getLogger(__name__)

# Cache directory for transcriptions
CACHE_DIR = _PROJECT_ROOT / "cache" / "transcriptions"
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def get_cache_key(audio_data: bytes) -> str:
    """
    Generate a cache key from audio file content.
    
    Args:
        audio_data: Binary audio data
        
    Returns:
        SHA256 hash of the audio data as hex string
    """
    return hashlib.sha256(audio_data).hexdigest()


def get_cached_transcription(cache_key: str) -> Optional[str]:
    """
    Get cached transcription if it exists.
    
    Args:
        cache_key: Cache key (SHA256 hash of audio)
        
    Returns:
        Transcribed text if found in cache, None otherwise
    """
    try:
        cache_file = CACHE_DIR / f"{cache_key}.json"
        if cache_file.exists():
            with open(cache_file, "r", encoding="utf-8") as f:
                cache_data = json.load(f)
                logger.debug(f"Cache hit for transcription: {cache_key[:16]}...")
                return cache_data.get("transcription")
    except Exception as e:
        logger.warning(f"Error reading transcription cache: {e}")
    return None


def save_cached_transcription(cache_key: str, transcription: str) -> None:
    """
    Save transcription to cache.
    
    Args:
        cache_key: Cache key (SHA256 hash of audio)
        transcription: Transcribed text
    """
    try:
        cache_file = CACHE_DIR / f"{cache_key}.json"
        cache_data = {
            "transcription": transcription,
            "cache_key": cache_key,
        }
        with open(cache_file, "w", encoding="utf-8") as f:
            json.dump(cache_data, f, ensure_ascii=False)
        logger.debug(f"Cached transcription: {cache_key[:16]}...")
    except Exception as e:
        logger.warning(f"Error saving transcription cache: {e}")


def transcribe_audio(
    audio_data: bytes,
    openai_api_key: str,
    language: Optional[str] = None,
) -> str:
    """
    Transcribe audio using OpenAI Whisper API.
    
    Args:
        audio_data: Binary audio data
        openai_api_key: OpenAI API key
        language: Optional language code (e.g., 'en', 'es'). If None, auto-detects.
        
    Returns:
        Transcribed text
        
    Raises:
        ValueError: If audio data is empty
        Exception: If transcription fails
    """
    if len(audio_data) == 0:
        raise ValueError("Audio data is empty")
    
    try:
        client = OpenAI(api_key=openai_api_key)
        
        # Create a temporary file-like object for the audio
        # OpenAI client accepts file-like objects or file paths
        import io
        audio_file = io.BytesIO(audio_data)
        audio_file.name = "audio.webm"  # Set a name for the file
        
        # Call Whisper API
        transcript = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            language=language,  # None means auto-detect
            response_format="text",  # Get plain text response
        )
        
        transcription_text = transcript if isinstance(transcript, str) else str(transcript)
        
        logger.info(f"Transcription completed (length: {len(transcription_text)} chars)")
        return transcription_text.strip()
        
    except Exception as e:
        logger.error(f"Error transcribing audio with Whisper API: {e}")
        raise Exception(f"Transcription failed: {str(e)}")


def transcribe_audio_file(
    audio_file_path: str,
    openai_api_key: str,
    language: Optional[str] = None,
) -> str:
    """
    Transcribe audio file using OpenAI Whisper API.
    
    Args:
        audio_file_path: Path to audio file (relative or absolute)
        openai_api_key: OpenAI API key
        language: Optional language code (e.g., 'en', 'es'). If None, auto-detects.
        
    Returns:
        Transcribed text
        
    Raises:
        FileNotFoundError: If audio file doesn't exist
        Exception: If transcription fails
    """
    audio_data = read_audio_answer(audio_file_path)
    return transcribe_audio(audio_data, openai_api_key, language)


def transcribe_audio_with_cache(
    audio_data: bytes,
    openai_api_key: str,
    language: Optional[str] = None,
) -> tuple[str, bool]:
    """
    Transcribe audio with caching support.
    
    Checks cache first, then calls Whisper API if not cached.
    
    Args:
        audio_data: Binary audio data
        openai_api_key: OpenAI API key
        language: Optional language code (e.g., 'en', 'es'). If None, auto-detects.
        
    Returns:
        Tuple of (transcribed_text, was_cached)
        - transcribed_text: The transcribed text
        - was_cached: True if transcription was retrieved from cache, False if newly transcribed
    """
    # Generate cache key
    cache_key = get_cache_key(audio_data)
    
    # Check cache
    cached_transcription = get_cached_transcription(cache_key)
    if cached_transcription:
        logger.info(f"Using cached transcription for audio: {cache_key[:16]}...")
        return cached_transcription, True
    
    # Transcribe using Whisper API
    transcription = transcribe_audio(audio_data, openai_api_key, language)
    
    # Save to cache
    save_cached_transcription(cache_key, transcription)
    
    return transcription, False


def transcribe_audio_file_with_cache(
    audio_file_path: str,
    openai_api_key: str,
    language: Optional[str] = None,
) -> tuple[str, bool]:
    """
    Transcribe audio file with caching support.
    
    Args:
        audio_file_path: Path to audio file (relative or absolute)
        openai_api_key: OpenAI API key
        language: Optional language code (e.g., 'en', 'es'). If None, auto-detects.
        
    Returns:
        Tuple of (transcribed_text, was_cached)
        - transcribed_text: The transcribed text
        - was_cached: True if transcription was retrieved from cache, False if newly transcribed
    """
    audio_data = read_audio_answer(audio_file_path)
    return transcribe_audio_with_cache(audio_data, openai_api_key, language)


def validate_transcription_quality(transcription: str) -> tuple[bool, Optional[str]]:
    """
    Validate transcription quality (basic checks).
    
    Args:
        transcription: Transcribed text
        
    Returns:
        Tuple of (is_valid, error_message)
        - is_valid: True if transcription is valid
        - error_message: Error message if invalid, None if valid
    """
    if not transcription or not transcription.strip():
        return False, "Transcription is empty"
    
    # Check minimum length (very short transcriptions might be errors)
    if len(transcription.strip()) < 3:
        return False, "Transcription is too short (likely an error)"
    
    # Check for common error patterns
    error_patterns = [
        "error",
        "failed",
        "unable to",
    ]
    transcription_lower = transcription.lower()
    for pattern in error_patterns:
        if pattern in transcription_lower and len(transcription.strip()) < 50:
            # Only flag if it's a short transcription (long ones might legitimately contain these words)
            return False, f"Transcription may contain error indicators: {pattern}"
    
    return True, None


def validate_transcription_with_guardrails(transcription: str) -> tuple[bool, Optional[str], dict]:
    """
    Validate transcription using guardrails (comprehensive validation).
    
    Args:
        transcription: Transcribed text
        
    Returns:
        Tuple of (is_valid, error_message, validation_results)
        - is_valid: True if transcription is valid
        - error_message: Error message if invalid, None if valid
        - validation_results: Full validation results dictionary
    """
    try:
        validator = get_validator()
        validation_results = validator.validate_transcription(transcription)
        return True, None, validation_results
    except Exception as e:
        # Return validation results even if exception occurred
        return False, str(e), {"valid": False, "violations": [{"type": "ERROR", "message": str(e)}]}

