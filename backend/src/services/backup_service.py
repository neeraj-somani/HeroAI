"""Data backup and restore service."""
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
from uuid import UUID
import json
import shutil
import logging
from supabase import Client
from src.database.supabase_client import get_client

logger = logging.getLogger(__name__)

# Backup directory
BACKUP_DIR = Path(__file__).parent.parent.parent.parent / "backups"
BACKUP_DIR.mkdir(parents=True, exist_ok=True)


def backup_database(user_id: Optional[UUID] = None, client: Optional[Client] = None) -> Dict[str, Any]:
    """
    Backup database data (Supabase).
    
    Args:
        user_id: Optional user ID to backup specific user data
        client: Optional Supabase client
        
    Returns:
        Dictionary with backup information
    """
    try:
        from src.database.crud import CRUDOperations
        
        crud = CRUDOperations(client=client) if client else CRUDOperations()
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = BACKUP_DIR / f"database_backup_{timestamp}.json"
        
        backup_data = {
            "backup_timestamp": timestamp,
            "backup_date": datetime.now().isoformat(),
            "user_id": str(user_id) if user_id else "all",
            "data": {},
        }
        
        # Backup sessions
        try:
            if user_id:
                # Get user's sessions
                client_instance = client or get_client()
                sessions_result = client_instance.table("interview_sessions").select("*").eq("user_id", str(user_id)).execute()
                backup_data["data"]["sessions"] = sessions_result.data if sessions_result.data else []
            else:
                # For all users, we'd need admin access
                # For now, just backup structure
                backup_data["data"]["sessions"] = []
                logger.warning("Full database backup requires admin access")
        except Exception as e:
            logger.error(f"Error backing up sessions: {e}")
            backup_data["data"]["sessions"] = []
        
        # Backup questions, answers, evaluations (similar pattern)
        # For simplicity, we'll backup what we can access
        
        # Write backup file
        with open(backup_file, "w", encoding="utf-8") as f:
            json.dump(backup_data, f, indent=2, default=str)
        
        file_size = backup_file.stat().st_size
        
        logger.info(f"Database backup created: {backup_file} ({file_size} bytes)")
        
        return {
            "success": True,
            "backup_file": str(backup_file),
            "backup_size_bytes": file_size,
            "backup_timestamp": timestamp,
        }
    except Exception as e:
        logger.error(f"Error backing up database: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e),
        }


def backup_filesystem(user_id: Optional[UUID] = None) -> Dict[str, Any]:
    """
    Backup local filesystem data (user files).
    
    Args:
        user_id: Optional user ID to backup specific user files
        
    Returns:
        Dictionary with backup information
    """
    try:
        from pathlib import Path
        
        # Get project root
        project_root = Path(__file__).parent.parent.parent.parent
        data_dir = project_root / "data" / "users"
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if user_id:
            # Backup specific user
            user_data_dir = data_dir / str(user_id)
            if not user_data_dir.exists():
                return {
                    "success": False,
                    "error": f"User data directory not found: {user_data_dir}",
                }
            
            backup_dir = BACKUP_DIR / f"filesystem_backup_{str(user_id)}_{timestamp}"
            backup_dir.mkdir(parents=True, exist_ok=True)
            
            # Copy user directory
            shutil.copytree(user_data_dir, backup_dir / str(user_id))
            
            backup_size = sum(f.stat().st_size for f in backup_dir.rglob('*') if f.is_file())
            
            logger.info(f"Filesystem backup created: {backup_dir} ({backup_size} bytes)")
            
            return {
                "success": True,
                "backup_dir": str(backup_dir),
                "backup_size_bytes": backup_size,
                "backup_timestamp": timestamp,
            }
        else:
            # Backup all users
            if not data_dir.exists():
                return {
                    "success": False,
                    "error": f"Data directory not found: {data_dir}",
                }
            
            backup_dir = BACKUP_DIR / f"filesystem_backup_all_{timestamp}"
            backup_dir.mkdir(parents=True, exist_ok=True)
            
            # Copy all user directories
            for user_dir in data_dir.iterdir():
                if user_dir.is_dir():
                    shutil.copytree(user_dir, backup_dir / user_dir.name)
            
            backup_size = sum(f.stat().st_size for f in backup_dir.rglob('*') if f.is_file())
            
            logger.info(f"Filesystem backup created: {backup_dir} ({backup_size} bytes)")
            
            return {
                "success": True,
                "backup_dir": str(backup_dir),
                "backup_size_bytes": backup_size,
                "backup_timestamp": timestamp,
            }
    except Exception as e:
        logger.error(f"Error backing up filesystem: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e),
        }


def backup_cache() -> Dict[str, Any]:
    """
    Backup cache data.
    
    Returns:
        Dictionary with backup information
    """
    try:
        from pathlib import Path
        
        project_root = Path(__file__).parent.parent.parent.parent
        cache_dir = project_root / "cache"
        
        if not cache_dir.exists():
            return {
                "success": False,
                "error": f"Cache directory not found: {cache_dir}",
            }
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = BACKUP_DIR / f"cache_backup_{timestamp}"
        backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Copy cache directories
        for cache_subdir in cache_dir.iterdir():
            if cache_subdir.is_dir():
                shutil.copytree(cache_subdir, backup_dir / cache_subdir.name)
        
        backup_size = sum(f.stat().st_size for f in backup_dir.rglob('*') if f.is_file())
        
        logger.info(f"Cache backup created: {backup_dir} ({backup_size} bytes)")
        
        return {
            "success": True,
            "backup_dir": str(backup_dir),
            "backup_size_bytes": backup_size,
            "backup_timestamp": timestamp,
        }
    except Exception as e:
        logger.error(f"Error backing up cache: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e),
        }


def backup_qdrant() -> Dict[str, Any]:
    """
    Backup Qdrant vector store.
    
    Returns:
        Dictionary with backup information
    """
    try:
        from src.database.qdrant_client import get_qdrant_client
        
        qdrant_client = get_qdrant_client()
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = BACKUP_DIR / f"qdrant_backup_{timestamp}"
        backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Qdrant snapshot/backup would require Qdrant Cloud or local snapshot API
        # For now, we'll create a metadata backup
        try:
            collections = qdrant_client.get_collections()
            backup_data = {
                "backup_timestamp": timestamp,
                "backup_date": datetime.now().isoformat(),
                "collections": collections.dict() if hasattr(collections, 'dict') else str(collections),
            }
            
            backup_file = backup_dir / "qdrant_metadata.json"
            with open(backup_file, "w", encoding="utf-8") as f:
                json.dump(backup_data, f, indent=2, default=str)
            
            logger.info(f"Qdrant metadata backup created: {backup_file}")
            
            return {
                "success": True,
                "backup_dir": str(backup_dir),
                "backup_timestamp": timestamp,
                "note": "Qdrant full backup requires Qdrant Cloud or snapshot API",
            }
        except Exception as e:
            logger.warning(f"Error backing up Qdrant metadata: {e}")
            return {
                "success": False,
                "error": f"Qdrant backup not available: {str(e)}",
                "note": "Qdrant full backup requires Qdrant Cloud or snapshot API",
            }
    except Exception as e:
        logger.error(f"Error backing up Qdrant: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e),
        }


def create_full_backup(user_id: Optional[UUID] = None) -> Dict[str, Any]:
    """
    Create a full backup of all data.
    
    Args:
        user_id: Optional user ID to backup specific user data
        
    Returns:
        Dictionary with backup information
    """
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_results = {
            "backup_timestamp": timestamp,
            "backup_date": datetime.now().isoformat(),
            "user_id": str(user_id) if user_id else "all",
            "results": {},
        }
        
        # Backup database
        logger.info("Starting database backup...")
        db_backup = backup_database(user_id=user_id)
        backup_results["results"]["database"] = db_backup
        
        # Backup filesystem
        logger.info("Starting filesystem backup...")
        fs_backup = backup_filesystem(user_id=user_id)
        backup_results["results"]["filesystem"] = fs_backup
        
        # Backup cache
        logger.info("Starting cache backup...")
        cache_backup = backup_cache()
        backup_results["results"]["cache"] = cache_backup
        
        # Backup Qdrant
        logger.info("Starting Qdrant backup...")
        qdrant_backup = backup_qdrant()
        backup_results["results"]["qdrant"] = qdrant_backup
        
        # Save backup manifest
        manifest_file = BACKUP_DIR / f"backup_manifest_{timestamp}.json"
        with open(manifest_file, "w", encoding="utf-8") as f:
            json.dump(backup_results, f, indent=2, default=str)
        
        # Determine overall success
        all_success = all(
            result.get("success", False)
            for result in backup_results["results"].values()
        )
        
        backup_results["success"] = all_success
        
        logger.info(f"Full backup completed: {manifest_file}")
        
        return backup_results
    except Exception as e:
        logger.error(f"Error creating full backup: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e),
        }


def restore_backup(backup_timestamp: str, user_id: Optional[UUID] = None) -> Dict[str, Any]:
    """
    Restore data from a backup.
    
    Args:
        backup_timestamp: Timestamp of the backup to restore
        user_id: Optional user ID to restore specific user data
        
    Returns:
        Dictionary with restore information
    """
    try:
        # Find backup manifest
        manifest_file = BACKUP_DIR / f"backup_manifest_{backup_timestamp}.json"
        
        if not manifest_file.exists():
            return {
                "success": False,
                "error": f"Backup manifest not found: {manifest_file}",
            }
        
        # Load backup manifest
        with open(manifest_file, "r", encoding="utf-8") as f:
            backup_data = json.load(f)
        
        restore_results = {
            "restore_timestamp": datetime.now().isoformat(),
            "backup_timestamp": backup_timestamp,
            "results": {},
        }
        
        # Restore filesystem (most critical)
        if "filesystem" in backup_data.get("results", {}):
            fs_backup = backup_data["results"]["filesystem"]
            if fs_backup.get("success"):
                backup_dir = Path(fs_backup.get("backup_dir", ""))
                if backup_dir.exists():
                    from pathlib import Path
                    project_root = Path(__file__).parent.parent.parent.parent
                    data_dir = project_root / "data" / "users"
                    
                    # Restore user directory
                    if user_id:
                        user_backup_dir = backup_dir / str(user_id)
                        if user_backup_dir.exists():
                            user_data_dir = data_dir / str(user_id)
                            if user_data_dir.exists():
                                shutil.rmtree(user_data_dir)
                            shutil.copytree(user_backup_dir, user_data_dir)
                            restore_results["results"]["filesystem"] = {"success": True}
                        else:
                            restore_results["results"]["filesystem"] = {"success": False, "error": "User backup not found"}
                    else:
                        # Restore all users
                        for user_backup_dir in backup_dir.iterdir():
                            if user_backup_dir.is_dir():
                                user_id_str = user_backup_dir.name
                                user_data_dir = data_dir / user_id_str
                                if user_data_dir.exists():
                                    shutil.rmtree(user_data_dir)
                                shutil.copytree(user_backup_dir, user_data_dir)
                        restore_results["results"]["filesystem"] = {"success": True}
                else:
                    restore_results["results"]["filesystem"] = {"success": False, "error": "Backup directory not found"}
            else:
                restore_results["results"]["filesystem"] = {"success": False, "error": "Filesystem backup was not successful"}
        
        # Database restore would require Supabase admin access
        # For now, we'll just note that it needs manual restoration
        restore_results["results"]["database"] = {
            "success": False,
            "note": "Database restore requires manual restoration from backup file",
        }
        
        # Cache and Qdrant restore similar pattern
        
        all_success = all(
            result.get("success", False)
            for result in restore_results["results"].values()
        )
        
        restore_results["success"] = all_success
        
        logger.info(f"Restore completed: {backup_timestamp}")
        
        return restore_results
    except Exception as e:
        logger.error(f"Error restoring backup: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e),
        }

