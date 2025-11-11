"""LLM response caching utilities using SQLite."""
from pathlib import Path
from typing import Optional, Any
from langchain_community.cache import SQLiteCache
from langchain_core.caches import BaseCache
from langchain.globals import set_llm_cache, get_llm_cache
import hashlib
import json
import logging
import sqlite3
from datetime import datetime, timedelta
from threading import Lock

logger = logging.getLogger(__name__)

# Get project root (go up from backend/src/shared to project root)
_PROJECT_ROOT = Path(__file__).parent.parent.parent.parent.resolve()
CACHE_DIR = _PROJECT_ROOT / "cache" / "llm_cache"
CACHE_DB_PATH = CACHE_DIR / "llm_cache.db"

# Cache statistics
_cache_stats = {
    "hits": 0,
    "misses": 0,
    "sets": 0,
    "total_requests": 0,
}

# Simple in-memory key-value cache with TTL
_key_value_cache: dict[str, tuple[Any, datetime]] = {}
_cache_lock = Lock()


def ensure_cache_directory() -> Path:
    """
    Ensure cache directory exists and return the path.
    
    Returns:
        Path to cache directory
        
    Raises:
        OSError: If directory creation fails
    """
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    return CACHE_DIR


class TrackingSQLiteCache(SQLiteCache):
    """SQLiteCache wrapper that tracks hits and misses."""
    
    def lookup(self, prompt: str, llm_string: str) -> Optional[Any]:
        """Look up cached response and track hit/miss."""
        result = super().lookup(prompt, llm_string)
        if result is not None:
            record_cache_hit()
            logger.debug("Cache hit")
        else:
            record_cache_miss()
            logger.debug("Cache miss")
        return result
    
    def update(self, prompt: str, llm_string: str, return_val: Any) -> None:
        """Update cache and track set operation."""
        super().update(prompt, llm_string, return_val)
        record_cache_set()
        logger.debug("Cache updated")


def setup_llm_cache(cache_path: Optional[Path] = None) -> TrackingSQLiteCache:
    """
    Set up SQLite cache for LLM responses with hit/miss tracking.
    
    Args:
        cache_path: Optional path to cache database file
        
    Returns:
        TrackingSQLiteCache instance
    """
    ensure_cache_directory()
    db_path = cache_path or CACHE_DB_PATH
    
    # Create tracking SQLite cache
    cache = TrackingSQLiteCache(database_path=str(db_path))
    set_llm_cache(cache)
    
    logger.info(f"LLM cache initialized at {db_path}")
    return cache


def get_cache(key: Optional[str] = None) -> Optional[Any]:
    """
    Get cached value by key (for key-value cache) or LLM cache instance.
    
    Args:
        key: Optional cache key string. If provided, returns cached value.
             If None, returns the LLM cache instance.
    
    Returns:
        If key is provided: Cached value if found and not expired, None otherwise
        If key is None: Current LLM cache instance or None if not set
    """
    if key is not None:
        return get_cached_value(key)
    return get_llm_cache()


def set_cache(key: str, value: Any, ttl: int = 600) -> None:
    """
    Set a cached value with TTL (for key-value cache).
    
    Args:
        key: Cache key
        value: Value to cache
        ttl: Time to live in seconds (default: 600 = 10 minutes)
    """
    set_cached_value(key, value, ttl)


def generate_cache_key(*args: str) -> str:
    """
    Generate a cache key from multiple string arguments.
    
    Args:
        *args: Variable number of string arguments to include in the cache key
        
    Returns:
        Cache key (SHA256 hash)
    """
    # Create a normalized string from all inputs
    normalized_args = [str(arg).strip().lower() for arg in args if arg]
    
    # Convert to JSON string and hash
    cache_string = json.dumps(normalized_args, sort_keys=True)
    cache_key = hashlib.sha256(cache_string.encode("utf-8")).hexdigest()
    
    return cache_key


def get_cache_stats() -> dict[str, Any]:
    """
    Get cache statistics.
    
    Returns:
        Dictionary with cache statistics
    """
    # Get cache database stats
    db_size = 0
    entry_count = 0
    
    if CACHE_DB_PATH.exists():
        try:
            # Get file size
            db_size = CACHE_DB_PATH.stat().st_size
            
            # Count entries in cache
            conn = sqlite3.connect(str(CACHE_DB_PATH))
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM langchain_cache")
            entry_count = cursor.fetchone()[0]
            conn.close()
        except Exception as e:
            logger.warning(f"Error getting cache database stats: {e}")
    
    # Calculate hit rate
    total = _cache_stats["hits"] + _cache_stats["misses"]
    hit_rate = (_cache_stats["hits"] / total * 100) if total > 0 else 0.0
    
    return {
        "hits": _cache_stats["hits"],
        "misses": _cache_stats["misses"],
        "sets": _cache_stats["sets"],
        "total_requests": _cache_stats["total_requests"],
        "hit_rate_percent": round(hit_rate, 2),
        "cache_size_bytes": db_size,
        "cache_size_mb": round(db_size / (1024 * 1024), 2),
        "entry_count": entry_count,
        "cache_path": str(CACHE_DB_PATH),
    }


def record_cache_hit():
    """Record a cache hit."""
    _cache_stats["hits"] += 1
    _cache_stats["total_requests"] += 1


def record_cache_miss():
    """Record a cache miss."""
    _cache_stats["misses"] += 1
    _cache_stats["total_requests"] += 1


def record_cache_set():
    """Record a cache set operation."""
    _cache_stats["sets"] += 1


def clear_cache_stats():
    """Clear cache statistics."""
    global _cache_stats
    _cache_stats = {
        "hits": 0,
        "misses": 0,
        "sets": 0,
        "total_requests": 0,
    }


def clear_cache() -> bool:
    """
    Clear the entire cache database.
    
    Returns:
        True if successful, False otherwise
    """
    try:
        if CACHE_DB_PATH.exists():
            CACHE_DB_PATH.unlink()
            logger.info("Cache database cleared")
            clear_cache_stats()
            return True
        return False
    except Exception as e:
        logger.error(f"Error clearing cache: {e}")
        return False


# Simple key-value cache functions for API response caching
def get_cached_value(key: str) -> Optional[Any]:
    """
    Get a cached value by key (with TTL support).
    
    Args:
        key: Cache key
        
    Returns:
        Cached value if found and not expired, None otherwise
    """
    with _cache_lock:
        if key in _key_value_cache:
            value, expiry = _key_value_cache[key]
            if datetime.now() < expiry:
                logger.debug(f"Cache hit for key: {key}")
                return value
            else:
                # Expired, remove it
                del _key_value_cache[key]
                logger.debug(f"Cache expired for key: {key}")
        return None


def set_cached_value(key: str, value: Any, ttl: int = 600) -> None:
    """
    Set a cached value with TTL.
    
    Args:
        key: Cache key
        value: Value to cache
        ttl: Time to live in seconds (default: 600 = 10 minutes)
    """
    with _cache_lock:
        expiry = datetime.now() + timedelta(seconds=ttl)
        _key_value_cache[key] = (value, expiry)
        logger.debug(f"Cached value for key: {key} (TTL: {ttl}s)")


def clear_key_value_cache() -> None:
    """Clear all key-value cache entries."""
    with _cache_lock:
        _key_value_cache.clear()
        logger.info("Key-value cache cleared")

