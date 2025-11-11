"""Embedding generation and storage service with caching."""
from uuid import UUID
from pathlib import Path
from typing import Optional, List
from langchain_openai import OpenAIEmbeddings
from langchain.embeddings.cache import CacheBackedEmbeddings
from langchain.storage import LocalFileStore
from qdrant_client.models import PointStruct
from src.database.qdrant_client import get_qdrant_client, COLLECTION_NAME, VECTOR_SIZE
from src.services.user_settings_service import get_user_openai_api_key
from supabase import Client
import logging
import hashlib
import json

logger = logging.getLogger(__name__)

# Cache directory for embeddings
CACHE_DIR = Path("./cache/embeddings")
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def get_embedding_model(openai_api_key: str) -> CacheBackedEmbeddings:
    """
    Get embedding model with caching enabled.
    
    Args:
        openai_api_key: OpenAI API key
        
    Returns:
        CacheBackedEmbeddings: Cached embedding model
    """
    # Create underlying embeddings model
    underlying_embeddings = OpenAIEmbeddings(
        model="text-embedding-3-small",
        openai_api_key=openai_api_key,
    )
    
    # Create local file store for caching
    store = LocalFileStore(str(CACHE_DIR))
    
    # Create cached embeddings
    cached_embeddings = CacheBackedEmbeddings(
        underlying_embeddings=underlying_embeddings,
        document_embedding_cache=store,
    )
    
    return cached_embeddings


def generate_embedding(text: str, openai_api_key: str) -> List[float]:
    """
    Generate embedding for a text string.
    
    Args:
        text: Text to embed
        openai_api_key: OpenAI API key
        
    Returns:
        List[float]: Embedding vector
    """
    embeddings_model = get_embedding_model(openai_api_key)
    embedding = embeddings_model.embed_query(text)
    return embedding


def chunk_text(text: str, min_chunk_size: int = 400, max_chunk_size: int = 1000) -> List[str]:
    """
    Chunk text using hybrid chunking strategy (400-1000 chars).
    Tries to split on sentence boundaries when possible.
    
    Args:
        text: Text to chunk
        min_chunk_size: Minimum chunk size in characters
        max_chunk_size: Maximum chunk size in characters
        
    Returns:
        List[str]: List of text chunks
    """
    if len(text) <= max_chunk_size:
        return [text]
    
    chunks = []
    current_chunk = ""
    
    # Split by sentences first (period, exclamation, question mark)
    sentences = []
    current_sentence = ""
    
    for char in text:
        current_sentence += char
        if char in ['.', '!', '?']:
            sentences.append(current_sentence.strip())
            current_sentence = ""
    
    # Add remaining text as a sentence
    if current_sentence.strip():
        sentences.append(current_sentence.strip())
    
    # Build chunks from sentences
    for sentence in sentences:
        # If adding this sentence would exceed max_chunk_size, save current chunk
        if current_chunk and len(current_chunk) + len(sentence) + 1 > max_chunk_size:
            if len(current_chunk) >= min_chunk_size:
                chunks.append(current_chunk)
                current_chunk = sentence
            else:
                # Current chunk is too small, add sentence anyway
                current_chunk += " " + sentence
        else:
            if current_chunk:
                current_chunk += " " + sentence
            else:
                current_chunk = sentence
    
    # Add final chunk
    if current_chunk:
        chunks.append(current_chunk)
    
    # Fallback: if chunking failed, split by max_chunk_size
    if not chunks:
        for i in range(0, len(text), max_chunk_size):
            chunks.append(text[i:i + max_chunk_size])
    
    return chunks


def store_qa_embedding(
    question_id: UUID,
    answer_id: UUID,
    session_id: UUID,
    user_id: UUID,
    question_text: str,
    answer_text: str,
    openai_api_key: str,
    technology: Optional[str] = None,
    difficulty: Optional[str] = None,
    position: Optional[str] = None,
) -> bool:
    """
    Generate and store embeddings for a Q&A pair in Qdrant.
    
    Args:
        question_id: Question UUID
        answer_id: Answer UUID
        session_id: Session UUID
        user_id: User UUID
        question_text: Question text
        answer_text: Answer text
        openai_api_key: OpenAI API key
        technology: Technology tag (optional)
        difficulty: Difficulty level (optional)
        position: Position type (optional)
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        client = get_qdrant_client()
        
        # Combine question and answer for embedding
        qa_text = f"Question: {question_text}\nAnswer: {answer_text}"
        
        # Chunk the text if needed
        chunks = chunk_text(qa_text)
        
        # Generate embeddings for each chunk
        embeddings_model = get_embedding_model(openai_api_key)
        points = []
        
        for idx, chunk in enumerate(chunks):
            # Generate embedding
            embedding = embeddings_model.embed_query(chunk)
            
            # Create point ID from question_id, answer_id, and chunk index
            point_id = int(hashlib.md5(
                f"{question_id}_{answer_id}_{idx}".encode()
            ).hexdigest()[:15], 16)
            
            # Create metadata
            metadata = {
                "question_id": str(question_id),
                "answer_id": str(answer_id),
                "session_id": str(session_id),
                "user_id": str(user_id),
                "chunk_index": idx,
                "total_chunks": len(chunks),
                "chunk_text": chunk,
                "question_text": question_text,
                "answer_text": answer_text,
            }
            
            # Add optional metadata
            if technology:
                metadata["technology"] = technology
            if difficulty:
                metadata["difficulty"] = difficulty
            if position:
                metadata["position"] = position
            
            # Create point
            point = PointStruct(
                id=point_id,
                vector=embedding,
                payload=metadata,
            )
            points.append(point)
        
        # Upsert points to Qdrant
        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points,
        )
        
        logger.info(
            f"Stored {len(points)} embedding points for Q&A pair "
            f"(question_id={question_id}, answer_id={answer_id})"
        )
        return True
        
    except Exception as e:
        logger.error(f"Failed to store Q&A embedding: {e}")
        return False


def search_similar_qa(
    query_text: str,
    user_id: UUID,
    openai_api_key: str,
    limit: int = 5,
    technology: Optional[str] = None,
    difficulty: Optional[str] = None,
) -> List[dict]:
    """
    Search for similar Q&A pairs in Qdrant.
    
    Args:
        query_text: Query text to search for
        user_id: User UUID (to filter results)
        openai_api_key: OpenAI API key
        limit: Maximum number of results
        technology: Optional technology filter
        difficulty: Optional difficulty filter
        
    Returns:
        List[dict]: List of similar Q&A pairs with scores
    """
    try:
        client = get_qdrant_client()
        
        # Generate query embedding
        embedding = generate_embedding(query_text, openai_api_key)
        
        # Build filter for Qdrant search
        from qdrant_client.models import Filter, FieldCondition, MatchValue
        
        filter_conditions = [
            FieldCondition(key="user_id", match=MatchValue(value=str(user_id)))
        ]
        
        if technology:
            filter_conditions.append(
                FieldCondition(key="technology", match=MatchValue(value=technology))
            )
        
        if difficulty:
            filter_conditions.append(
                FieldCondition(key="difficulty", match=MatchValue(value=difficulty))
            )
        
        search_filter = Filter(must=filter_conditions) if filter_conditions else None
        
        results = client.search(
            collection_name=COLLECTION_NAME,
            query_vector=embedding,
            limit=limit,
            query_filter=search_filter,
        )
        
        # Format results
        formatted_results = []
        for result in results:
            formatted_results.append({
                "score": result.score,
                "question_id": result.payload.get("question_id"),
                "answer_id": result.payload.get("answer_id"),
                "session_id": result.payload.get("session_id"),
                "question_text": result.payload.get("question_text"),
                "answer_text": result.payload.get("answer_text"),
                "chunk_text": result.payload.get("chunk_text"),
                "technology": result.payload.get("technology"),
                "difficulty": result.payload.get("difficulty"),
                "position": result.payload.get("position"),
            })
        
        return formatted_results
        
    except Exception as e:
        logger.error(f"Failed to search similar Q&A: {e}")
        return []

