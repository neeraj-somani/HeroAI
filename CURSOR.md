# AI Agent Development Instructions

## Project Overview

Multi-agent AI system for interview practice with text/audio input, comprehensive evaluation, and personalized RAG-based feedback. Built with FastAPI backend, Next.js frontend, Supabase for data/auth, and LangGraph for agent orchestration. **Optimized for local Windows development.**

**Technology Stack:**
- **Backend**: Python, FastAPI, LangChain, LangGraph, LangSmith
- **Frontend**: Next.js, React.js
- **Database**: Supabase (cloud free tier for development) or local PostgreSQL
- **Vector Store**: Qdrant (local Docker instance)
- **Package Manager**: uv
- **Development**: Local Windows machine
- **Transcription**: OpenAI Whisper API (or AssemblyAI for better accuracy)
- **Search**: Tavily API for interview question research 

## Core Principles

1. **TYPE SAFETY IS NON-NEGOTIABLE**
   - All functions, methods, and variables MUST have type annotations
   - Strict mypy configuration is enforced
   - No `Any` types without explicit justification

2. **KISS** (Keep It Simple, Stupid)
   - Prefer simple, readable solutions over clever abstractions. Avoid overengineering.

3. **YAGNI** (You Aren't Gonna Need It)
   - Don't build features until they're actually needed

**Architecture:**
```
backend/
  src/
    api/          # FastAPI routes
    agents/       # LangGraph agents
    database/     # Supabase integration
    services/     # Business logic
    storage/      # File storage utilities
    shared/       # Shared utilities
frontend/
  src/
    app/          # Next.js app router
    components/  # React components
    lib/          # Utilities
data/
  users/         # Local file storage (./data/users/{userId}/audio/, ./data/users/{userId}/text/)
```

Each tool/feature is a vertical slice containing simple tool.py, schemas.py, service.py.

---

## Important reference guides:

- When building tools, reference the guide: `PRPs/ai_docs/tool_guide.md`

- When implementing logging, reference the guide: `PRPs/ai_docs/logging_guide.md`

- When implementing tests, reference the guide: `PRPs/ai_docs/testing_guide.md`

---

## Documentation Style

**Use Google-style docstrings** for all functions, classes, and modules:

```python
def process_request(user_id: str, query: str) -> dict[str, Any]:
    """Process a user request and return results.

    Args:
        user_id: Unique identifier for the user.
        query: The search query string.

    Returns:
        Dictionary containing results and metadata.

    Raises:
        ValueError: If query is empty or invalid.
        ProcessingError: If processing fails after retries.
    """
```

---

## Development Workflow

**Backend server:** `uv run uvicorn backend.src.main:app --host 0.0.0.0 --port 8000 --reload`

**Frontend dev server:** `cd frontend && npm run dev`

**Qdrant Docker:** `docker run -d -p 6333:6333 -p 6334:6334 -v qdrant_storage:/qdrant/storage --name qdrant qdrant/qdrant`

**Lint/check (must pass):** `uv run ruff check backend/src/ && uv run mypy backend/src/`

**Auto-fix:** `uv run ruff check --fix backend/src/`

**Run tests:** `uv run pytest backend/tests/ -v`

**Run specific test types:** `uv run pytest backend/tests/ -m unit` or `uv run pytest backend/tests/ -m integration`

---

## Adding Features

### Backend (FastAPI)
1. Create vertical slice in `backend/src/<module>/` (api, agents, services, etc.)
2. Implement with proper logging, docstrings, and type annotations
3. **Create corresponding test file** in `backend/tests/<module>/test_<name>.py`
4. Write unit tests for the component
5. Add integration tests if the feature interacts with other components (database, vector store, etc.)
6. Verify linters pass: `uv run ruff check backend/src/ && uv run mypy backend/src/`
7. Ensure all tests pass: `uv run pytest backend/tests/`

### Frontend (Next.js)
1. Create component in `frontend/src/components/` or page in `frontend/src/app/`
2. Implement with TypeScript and proper typing
3. **Create corresponding test file** in `frontend/__tests__/components/` or `frontend/__tests__/pages/`
4. Write component/page tests using React Testing Library
5. Add E2E tests if needed in `frontend/e2e/`
6. Verify TypeScript compilation: `cd frontend && npm run type-check`
7. Ensure all tests pass: `cd frontend && npm test`

### LangGraph Agents
1. Create agent in `backend/src/agents/<name>/`
2. Define agent state, tools, and workflow
3. Implement with proper logging and error handling
4. **Create corresponding test file** in `backend/tests/agents/test_<name>.py`
5. Write unit tests for agent logic
6. Add integration tests for agent workflows
7. Reference `PRPs/ai_docs/tool_guide.md` for tool docstring patterns

### File Storage
- Use `pathlib.Path` for cross-platform path handling
- Store files in `./data/users/{userId}/audio/` or `./data/users/{userId}/text/`
- Use ISO format timestamps for file naming: `{timestamp}.mp3` or `{timestamp}.txt`
- Always use `str(path)` when logging file paths for Windows compatibility

---

## Environment Setup

### Required Environment Variables

**Backend (.env):**
```
OPENAI_API_KEY=your_key_here
TAVILY_API_KEY=your_key_here
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
LANGSMITH_API_KEY=your_langsmith_key (optional)
QDRANT_URL=http://localhost:6333
```

**Frontend (.env.local):**
```
NEXT_PUBLIC_SUPABASE_URL=your_supabase_url
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_supabase_anon_key
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Local Data Directory
Create local data directories:
```bash
mkdir -p data/users
```

### Qdrant Setup
Start Qdrant via Docker Desktop:
```bash
docker run -d -p 6333:6333 -p 6334:6334 -v qdrant_storage:/qdrant/storage --name qdrant qdrant/qdrant
```

Verify connection: `http://localhost:6333/dashboard`

## Testing Requirements

Reference `PRPs/ai_docs/testing_guide.md` for comprehensive testing patterns.

**Phase-specific testing requirements** are defined in `optimized-project-plan.md`. Each phase includes a "Testing & Validation" section with specific test requirements.

**Key testing areas:**
- FastAPI endpoint testing with TestClient
- Supabase database integration tests
- Qdrant vector store integration tests
- Frontend component tests (React Testing Library)
- LangGraph agent workflow tests
- File storage validation tests
- Windows path handling tests

## File Storage

**Windows Path Handling:**
- Always use `pathlib.Path` for cross-platform compatibility
- Convert to string when logging: `str(file_path)`
- Use forward slashes in code, pathlib handles Windows conversion

**File Organization:**
- Text answers: `./data/users/{userId}/text/{timestamp}.txt`
- Audio files: `./data/users/{userId}/audio/{timestamp}.mp3`
- Timestamp format: ISO 8601 (e.g., `2025-01-15T10:30:45.123Z`)

## AI Agent Notes

When debugging:
- Check `source` field for file/function location
- Use `correlation_id` to trace full request flow
- Look for `duration_ms` to identify bottlenecks
- Exception logs include full stack traces with local variables (dev mode)
- All context is in structured log fields—use them to understand and fix issues
- For multi-agent workflows, use correlation IDs to trace across agents