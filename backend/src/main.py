"""FastAPI application entry point."""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from datetime import datetime
from src.shared.settings import settings
from src.shared.logging_config import setup_logging
from src.api import health, database, auth, settings as settings_api, questions, sessions, answers, evaluations, cache, transcriptions, embeddings, dashboard, guardrails, session_analytics, backup
from src.database.qdrant_client import verify_qdrant_connection, ensure_collection_exists
import logging

# Setup logging
setup_logging(log_level="INFO" if not settings.debug else "DEBUG")
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="HeroAI Backend - AI Interview Assistant API",
    debug=settings.debug,
)

# Rate limiting
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/api", tags=["health"])
app.include_router(database.router, prefix="/api", tags=["database"])
app.include_router(auth.router, prefix="/api", tags=["authentication"])
app.include_router(settings_api.router, prefix="/api", tags=["settings"])
app.include_router(sessions.router, prefix="/api/sessions", tags=["sessions"])
app.include_router(questions.router, prefix="/api/questions", tags=["questions"])
app.include_router(answers.router, prefix="/api/answers", tags=["answers"])
app.include_router(evaluations.router, prefix="/api/evaluations", tags=["evaluations"])
app.include_router(cache.router, prefix="/api/cache", tags=["cache"])
app.include_router(transcriptions.router, prefix="/api/transcriptions", tags=["transcriptions"])
app.include_router(embeddings.router, prefix="/api/embeddings", tags=["embeddings"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])
app.include_router(guardrails.router, prefix="/api/guardrails", tags=["guardrails"])
app.include_router(session_analytics.router, prefix="/api/sessions", tags=["session-analytics"])
app.include_router(backup.router, prefix="/api/backup", tags=["backup"])


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    logger.info("Starting up HeroAI Backend...")
    
    # Verify Qdrant connection and ensure collection exists
    try:
        if verify_qdrant_connection():
            logger.info("Qdrant connection verified")
            if ensure_collection_exists():
                logger.info("Qdrant collection ready")
            else:
                logger.warning("Failed to ensure Qdrant collection exists")
        else:
            logger.warning("Qdrant connection failed - embeddings will not work")
    except Exception as e:
        logger.error(f"Error initializing Qdrant: {e}")


@app.get("/")
async def root() -> dict[str, str]:
    """Root endpoint."""
    return {
        "message": "HeroAI Backend API",
        "version": settings.app_version,
        "docs": "/docs",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
    )

