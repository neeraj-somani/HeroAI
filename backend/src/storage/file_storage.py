"""File storage utilities for saving user answers."""
from pathlib import Path
from datetime import datetime
from typing import Optional
from uuid import UUID
import logging

logger = logging.getLogger(__name__)

# Get project root (go up from backend/src/storage to project root)
# This file is at: backend/src/storage/file_storage.py
# Project root is: backend/../ (one level up from backend)
_PROJECT_ROOT = Path(__file__).parent.parent.parent.parent.resolve()
BASE_DATA_DIR = _PROJECT_ROOT / "data" / "users"


def ensure_user_directory(user_id: UUID) -> Path:
    """
    Ensure user directory exists and return the path.
    
    Args:
        user_id: User UUID
        
    Returns:
        Path to user's data directory
        
    Raises:
        OSError: If directory creation fails
    """
    user_dir = BASE_DATA_DIR / str(user_id)
    user_dir.mkdir(parents=True, exist_ok=True)
    return user_dir


def save_text_answer(user_id: UUID, answer_text: str) -> str:
    """
    Save text answer to filesystem.
    
    Saves to: ./data/users/{userId}/text/{timestamp}.txt
    
    Args:
        user_id: User UUID
        answer_text: Text content to save
        
    Returns:
        File path where answer was saved (relative to project root)
        
    Raises:
        OSError: If file write fails
    """
    try:
        logger.debug(f"Project root: {_PROJECT_ROOT}")
        logger.debug(f"Base data dir: {BASE_DATA_DIR}")
        
        # Ensure user directory exists
        user_dir = ensure_user_directory(user_id)
        logger.debug(f"User directory: {user_dir}")
        
        # Create text subdirectory
        text_dir = user_dir / "text"
        text_dir.mkdir(parents=True, exist_ok=True)
        logger.debug(f"Text directory: {text_dir}")
        
        # Generate filename with ISO format timestamp
        timestamp = datetime.utcnow().isoformat().replace(":", "-").replace(".", "-")
        filename = f"{timestamp}.txt"
        file_path = text_dir / filename
        logger.debug(f"File path: {file_path}")
        
        # Write answer text to file
        file_path.write_text(answer_text, encoding="utf-8")
        logger.debug(f"File written successfully")
        
        # Return relative path as string (relative to project root for database storage)
        relative_path = str(file_path.relative_to(_PROJECT_ROOT))
        
        logger.info(
            f"Saved text answer for user {user_id} to {relative_path} (absolute: {file_path})"
        )
        
        return relative_path
        
    except Exception as e:
        logger.error(f"Error saving text answer for user {user_id}: {e}", exc_info=True)
        raise OSError(f"Failed to save text answer: {str(e)}")


def read_text_answer(file_path: str) -> str:
    """
    Read text answer from filesystem.
    
    Args:
        file_path: Relative or absolute path to the text file
        
    Returns:
        Text content of the file
        
    Raises:
        OSError: If file read fails
        FileNotFoundError: If file doesn't exist
    """
    try:
        path = Path(file_path)
        
        # If relative path, resolve from project root
        if not path.is_absolute():
            path = _PROJECT_ROOT / path
        
        if not path.exists():
            raise FileNotFoundError(f"Answer file not found: {file_path}")
        
        return path.read_text(encoding="utf-8")
        
    except FileNotFoundError:
        raise
    except Exception as e:
        logger.error(f"Error reading text answer from {file_path}: {e}")
        raise OSError(f"Failed to read text answer: {str(e)}")


def get_user_text_answers_dir(user_id: UUID) -> Path:
    """
    Get the text answers directory for a user.
    
    Args:
        user_id: User UUID
        
    Returns:
        Path to user's text answers directory
    """
    user_dir = ensure_user_directory(user_id)
    return user_dir / "text"


def save_audio_answer(user_id: UUID, audio_data: bytes, file_extension: str = "mp3") -> str:
    """
    Save audio answer to filesystem.
    
    Saves to: ./data/users/{userId}/audio/{timestamp}.{extension}
    
    Args:
        user_id: User UUID
        audio_data: Binary audio data
        file_extension: Audio file extension (default: "mp3")
        
    Returns:
        File path where audio was saved (relative to project root)
        
    Raises:
        OSError: If file write fails
        ValueError: If file extension is invalid
    """
    try:
        # Validate file extension
        allowed_extensions = {"mp3", "wav", "ogg", "webm", "m4a"}
        if file_extension.lower() not in allowed_extensions:
            raise ValueError(
                f"Invalid audio file extension: {file_extension}. "
                f"Allowed extensions: {', '.join(allowed_extensions)}"
            )
        
        logger.debug(f"Project root: {_PROJECT_ROOT}")
        logger.debug(f"Base data dir: {BASE_DATA_DIR}")
        
        # Ensure user directory exists
        user_dir = ensure_user_directory(user_id)
        logger.debug(f"User directory: {user_dir}")
        
        # Create audio subdirectory
        audio_dir = user_dir / "audio"
        audio_dir.mkdir(parents=True, exist_ok=True)
        logger.debug(f"Audio directory: {audio_dir}")
        
        # Generate filename with ISO format timestamp
        timestamp = datetime.utcnow().isoformat().replace(":", "-").replace(".", "-")
        filename = f"{timestamp}.{file_extension.lower()}"
        file_path = audio_dir / filename
        logger.debug(f"File path: {file_path}")
        
        # Write audio data to file
        file_path.write_bytes(audio_data)
        logger.debug(f"Audio file written successfully")
        
        # Return relative path as string (relative to project root for database storage)
        relative_path = str(file_path.relative_to(_PROJECT_ROOT))
        
        logger.info(
            f"Saved audio answer for user {user_id} to {relative_path} "
            f"(absolute: {file_path}, size: {len(audio_data)} bytes)"
        )
        
        return relative_path
        
    except ValueError:
        raise
    except Exception as e:
        logger.error(f"Error saving audio answer for user {user_id}: {e}", exc_info=True)
        raise OSError(f"Failed to save audio answer: {str(e)}")


def read_audio_answer(file_path: str) -> bytes:
    """
    Read audio answer from filesystem.
    
    Args:
        file_path: Relative or absolute path to the audio file
        
    Returns:
        Binary audio data
        
    Raises:
        OSError: If file read fails
        FileNotFoundError: If file doesn't exist
    """
    try:
        path = Path(file_path)
        
        # If relative path, resolve from project root
        if not path.is_absolute():
            path = _PROJECT_ROOT / path
        
        if not path.exists():
            raise FileNotFoundError(f"Audio file not found: {file_path}")
        
        return path.read_bytes()
        
    except FileNotFoundError:
        raise
    except Exception as e:
        logger.error(f"Error reading audio answer from {file_path}: {e}")
        raise OSError(f"Failed to read audio answer: {str(e)}")


def get_user_audio_answers_dir(user_id: UUID) -> Path:
    """
    Get the audio answers directory for a user.
    
    Args:
        user_id: User UUID
        
    Returns:
        Path to user's audio answers directory
    """
    user_dir = ensure_user_directory(user_id)
    return user_dir / "audio"
