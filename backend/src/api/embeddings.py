"""Embeddings and batch processing API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from uuid import UUID
from typing import Optional
from src.shared.auth import get_current_user, security
from src.database.supabase_client import get_supabase_client_with_token
from src.database.qdrant_client import (
    verify_qdrant_connection,
    ensure_collection_exists,
    get_collection_info,
)
from src.services.batch_embedding_service import BatchEmbeddingProcessor, get_batch_status
from src.services.embedding_service import search_similar_qa
from src.services.user_settings_service import get_user_openai_api_key
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class BatchProcessingRequest(BaseModel):
    """Request model for batch processing."""
    batch_size: int = Field(default=10, ge=1, le=100, description="Number of Q&A pairs per batch")
    rate_limit_delay: float = Field(default=0.1, ge=0.0, le=10.0, description="Delay between batches in seconds")
    resume_from: int = Field(default=0, ge=0, description="Index to resume from (for error recovery)")


class BatchProcessingResponse(BaseModel):
    """Response model for batch processing."""
    job_id: str
    status: str
    total_pairs: int
    processed: int
    failed: int
    percentage: float
    message: str


class BatchStatusResponse(BaseModel):
    """Response model for batch processing status."""
    job_id: str
    status: str
    total_pairs: int
    processed: int
    failed: int
    percentage: float
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    last_updated: Optional[str] = None
    error: Optional[str] = None
    message: Optional[str] = None


class SimilarQASearchRequest(BaseModel):
    """Request model for similar Q&A search."""
    query_text: str = Field(..., min_length=1, description="Query text to search for")
    limit: int = Field(default=5, ge=1, le=20, description="Maximum number of results")
    technology: Optional[str] = None
    difficulty: Optional[str] = None


class SimilarQAResult(BaseModel):
    """Model for similar Q&A search result."""
    score: float
    question_id: str
    answer_id: str
    session_id: str
    question_text: str
    answer_text: str
    chunk_text: Optional[str] = None
    technology: Optional[str] = None
    difficulty: Optional[str] = None
    position: Optional[str] = None


class SimilarQASearchResponse(BaseModel):
    """Response model for similar Q&A search."""
    results: list[SimilarQAResult]
    total: int


@router.get("/health")
async def get_qdrant_health(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Verify Qdrant connection and health.
    
    Returns:
        Qdrant health status
    """
    try:
        is_healthy = verify_qdrant_connection()
        collection_exists = ensure_collection_exists()
        collection_info = get_collection_info()
        
        return {
            "status": "healthy" if is_healthy else "unhealthy",
            "connection": "connected" if is_healthy else "disconnected",
            "collection_exists": collection_exists,
            "collection_info": collection_info,
        }
    except Exception as e:
        logger.error(f"Error checking Qdrant health: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to check Qdrant health: {str(e)}",
        )


@router.post("/batch", response_model=BatchProcessingResponse)
async def start_batch_processing(
    request: BatchProcessingRequest,
    background_tasks: BackgroundTasks,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Start batch processing of existing Q&A pairs to generate embeddings.
    
    This endpoint starts an asynchronous batch processing job that will:
    - Retrieve all Q&A pairs for the current user
    - Generate embeddings for each Q&A pair
    - Store embeddings in Qdrant vector store
    
    Use the job_id to check processing status via GET /api/embeddings/batch/status/{job_id}
    
    Returns:
        Batch processing job information
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create Supabase client with user token
        client = get_supabase_client_with_token(token)
        
        # Initialize processor
        processor = BatchEmbeddingProcessor(client)
        
        # Generate job ID
        import time
        job_id = f"batch_{user_id}_{int(time.time())}"
        
        # Start batch processing in background
        def process_batch():
            try:
                processor.process_batch(
                    user_id=user_id,
                    job_id=job_id,
                    batch_size=request.batch_size,
                    rate_limit_delay=request.rate_limit_delay,
                    resume_from=request.resume_from,
                )
            except Exception as e:
                logger.error(f"Background batch processing error: {e}")
        
        # Run in background
        background_tasks.add_task(process_batch)
        
        # Return initial response
        return BatchProcessingResponse(
            job_id=job_id,
            status="started",
            total_pairs=0,
            processed=0,
            failed=0,
            percentage=0.0,
            message="Batch processing started. Use GET /api/embeddings/batch/status/{job_id} to check progress.",
        )
        
    except Exception as e:
        logger.error(f"Error starting batch processing: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start batch processing: {str(e)}",
        )


@router.get("/batch/status/{job_id}", response_model=BatchStatusResponse)
async def get_batch_processing_status(
    job_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Get batch processing status by job ID.
    
    Args:
        job_id: Batch processing job ID
        
    Returns:
        Batch processing status and statistics
    """
    try:
        status_data = get_batch_status(job_id)
        
        if not status_data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Batch processing job '{job_id}' not found",
            )
        
        return BatchStatusResponse(**status_data)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting batch processing status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get batch processing status: {str(e)}",
        )


@router.post("/search", response_model=SimilarQASearchResponse)
async def search_similar_qa_endpoint(
    request: SimilarQASearchRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
):
    """
    Search for similar Q&A pairs using vector similarity.
    
    Args:
        request: Search request with query text and filters
        
    Returns:
        List of similar Q&A pairs with similarity scores
    """
    try:
        user_id = UUID(current_user["id"])
        token = credentials.credentials
        
        # Create Supabase client with user token
        client = get_supabase_client_with_token(token)
        
        # Get user's OpenAI API key
        openai_api_key = get_user_openai_api_key(user_id, client)
        if not openai_api_key:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="OpenAI API key not found. Please set your API key in settings.",
            )
        
        # Search for similar Q&A pairs
        results = search_similar_qa(
            query_text=request.query_text,
            user_id=user_id,
            openai_api_key=openai_api_key,
            limit=request.limit,
            technology=request.technology,
            difficulty=request.difficulty,
        )
        
        # Format results
        formatted_results = [
            SimilarQAResult(**result) for result in results
        ]
        
        return SimilarQASearchResponse(
            results=formatted_results,
            total=len(formatted_results),
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error searching similar Q&A: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to search similar Q&A: {str(e)}",
        )

