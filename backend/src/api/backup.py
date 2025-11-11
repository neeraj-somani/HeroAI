"""Data backup and restore API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from src.api.auth import get_current_user
from src.services.backup_service import (
    backup_database,
    backup_filesystem,
    backup_cache,
    backup_qdrant,
    create_full_backup,
    restore_backup,
)
import logging

logger = logging.getLogger(__name__)

router = APIRouter()
security = HTTPBearer()


@router.post("/database")
async def backup_database_endpoint(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Backup database data.
    """
    try:
        user_id = UUID(current_user["id"])
        
        result = backup_database(user_id=user_id)
        
        if not result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("error", "Backup failed"),
            )
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error backing up database: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error backing up database: {str(e)}",
        )


@router.post("/filesystem")
async def backup_filesystem_endpoint(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Backup local filesystem data.
    """
    try:
        user_id = UUID(current_user["id"])
        
        result = backup_filesystem(user_id=user_id)
        
        if not result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("error", "Backup failed"),
            )
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error backing up filesystem: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error backing up filesystem: {str(e)}",
        )


@router.post("/full")
async def create_full_backup_endpoint(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Create a full backup of all data (database, filesystem, cache, Qdrant).
    """
    try:
        user_id = UUID(current_user["id"])
        
        result = create_full_backup(user_id=user_id)
        
        if not result.get("success"):
            # Some backups might fail, but we still return the results
            logger.warning(f"Some backups failed: {result}")
        
        return result
    except Exception as e:
        logger.error(f"Error creating full backup: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating full backup: {str(e)}",
        )


@router.post("/restore/{backup_timestamp}")
async def restore_backup_endpoint(
    backup_timestamp: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Restore data from a backup.
    
    Args:
        backup_timestamp: Timestamp of the backup to restore (format: YYYYMMDD_HHMMSS)
    """
    try:
        user_id = UUID(current_user["id"])
        
        result = restore_backup(backup_timestamp=backup_timestamp, user_id=user_id)
        
        if not result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("error", "Restore failed"),
            )
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error restoring backup: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error restoring backup: {str(e)}",
        )

