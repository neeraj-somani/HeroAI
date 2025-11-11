"""Qdrant vector database client initialization and configuration."""
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, CollectionStatus
from src.shared.settings import settings
from typing import Optional
import logging

logger = logging.getLogger(__name__)

# Global client instance (lazy initialization)
_qdrant_client: Optional[QdrantClient] = None

# Collection name for interview Q&A embeddings
COLLECTION_NAME = "interview_qa_embeddings"

# Vector size for OpenAI text-embedding-3-small
VECTOR_SIZE = 1536


def get_qdrant_client() -> QdrantClient:
    """
    Get or create the global Qdrant client instance.
    
    Returns:
        QdrantClient: Configured Qdrant client
    """
    global _qdrant_client
    if _qdrant_client is None:
        _qdrant_client = QdrantClient(url=settings.qdrant_url)
    return _qdrant_client


def verify_qdrant_connection() -> bool:
    """
    Verify Qdrant connection and health.
    
    Returns:
        bool: True if connection is successful, False otherwise
    """
    try:
        client = get_qdrant_client()
        # Try to get collections to verify connection
        collections = client.get_collections()
        logger.info(f"Qdrant connection verified. Found {len(collections.collections)} collections.")
        return True
    except Exception as e:
        logger.error(f"Failed to verify Qdrant connection: {e}")
        return False


def ensure_collection_exists() -> bool:
    """
    Ensure the interview Q&A embeddings collection exists.
    Creates it if it doesn't exist.
    
    Returns:
        bool: True if collection exists or was created successfully, False otherwise
    """
    try:
        client = get_qdrant_client()
        
        # Check if collection exists
        collections = client.get_collections()
        collection_names = [col.name for col in collections.collections]
        
        if COLLECTION_NAME in collection_names:
            logger.info(f"Collection '{COLLECTION_NAME}' already exists.")
            return True
        
        # Create collection if it doesn't exist
        logger.info(f"Creating collection '{COLLECTION_NAME}' with vector size {VECTOR_SIZE}...")
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=VECTOR_SIZE,
                distance=Distance.COSINE,
            ),
        )
        logger.info(f"Collection '{COLLECTION_NAME}' created successfully.")
        return True
        
    except Exception as e:
        logger.error(f"Failed to ensure collection exists: {e}")
        return False


def get_collection_info() -> Optional[dict]:
    """
    Get information about the interview Q&A embeddings collection.
    
    Returns:
        dict: Collection information or None if collection doesn't exist
    """
    try:
        client = get_qdrant_client()
        collection_info = client.get_collection(COLLECTION_NAME)
        
        return {
            "name": collection_info.name,
            "vectors_count": collection_info.points_count,
            "status": collection_info.status.value if hasattr(collection_info.status, 'value') else str(collection_info.status),
            "config": {
                "vector_size": collection_info.config.params.vectors.size,
                "distance": collection_info.config.params.vectors.distance.value,
            },
        }
    except Exception as e:
        logger.error(f"Failed to get collection info: {e}")
        return None

