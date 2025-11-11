# File Update Suggestions for AI Interview Assistant Project

This document provides recommendations for updating existing project files to align with the `optimized-project-plan.md` before starting implementation.

---

## 1. CURSOR.md - Main Development Instructions

### Current State
- Generic project structure (`src/`)
- Basic development workflow
- Missing project-specific details

### Required Updates

#### 1.1 Project Overview Section
**Add:**
- Explicit mention of FastAPI backend and Next.js frontend
- Local Windows development focus
- Supabase for database/auth
- Qdrant for vector store
- Local filesystem storage strategy

#### 1.2 Architecture Section
**Update:**
- Replace generic `src/` structure with actual project structure:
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
    users/         # Local file storage
  ```

#### 1.3 Development Workflow Section
**Add:**
- Backend server command: `uv run uvicorn backend.src.main:app --host 0.0.0.0 --port 8000 --reload`
- Frontend dev server: `npm run dev` (in frontend directory)
- Qdrant Docker command: `docker run -d -p 6333:6333 -v qdrant_storage:/qdrant/storage --name qdrant qdrant/qdrant`
- Database migration commands (if using Supabase migrations)
- Windows-specific path handling reminders

#### 1.4 Adding Features Section
**Update:**
- Add guidance for creating FastAPI endpoints
- Add guidance for creating Next.js pages/components
- Add guidance for creating LangGraph agents
- Include file storage patterns (`./data/users/{userId}/`)
- Include vector store operations (Qdrant)

#### 1.5 New Sections to Add

**Environment Setup:**
- `.env` file structure for backend and frontend
- Required API keys (OpenAI, Tavily, Supabase)
- Local data directory creation

**Testing Requirements:**
- Reference to `PRPs/ai_docs/testing_guide.md` for comprehensive testing patterns
- Phase-specific testing requirements from project plan
- Integration test setup for FastAPI + Supabase
- Frontend component testing setup

**File Storage:**
- Windows path handling with `pathlib`
- File organization structure (`./data/users/{userId}/audio/`, `./data/users/{userId}/text/`)
- Timestamp naming conventions (ISO format)

---

## 2. PRPs/ai_docs/testing_guide.md

### Current State
- Basic testing structure
- Generic unit/integration test markers
- Missing project-specific patterns

### Required Updates

#### 2.1 Add Testing Structure for This Project
**Add:**
```
backend/
  tests/
    unit/
      api/          # API endpoint tests
      agents/       # Agent tests
      services/     # Service tests
    integration/
      api/          # Full API integration tests
      database/     # Database integration tests
      agents/       # Agent workflow tests
      storage/      # File storage tests
      vectorstore/  # Qdrant integration tests
frontend/
  __tests__/
    components/     # Component tests
    pages/         # Page tests
    lib/            # Utility tests
  e2e/              # End-to-end tests
```

#### 2.2 Add Phase-Specific Testing Requirements

**Phase 1 Testing Patterns:**
- FastAPI endpoint testing with TestClient
- Supabase database CRUD tests
- Authentication flow tests (JWT validation)
- File storage validation tests
- Frontend component tests (React Testing Library)

**Phase 2 Testing Patterns:**
- Audio recording/playback tests
- Transcription API integration tests
- Windows path handling tests
- Enhanced evaluation scoring tests
- Session state management tests

**Phase 3 Testing Patterns:**
- Qdrant vector store connection tests
- Embedding generation and storage tests
- RAG retrieval accuracy tests
- Tavily API integration tests
- LangGraph workflow tests
- Chunking strategy validation

**Phase 4 Testing Patterns:**
- Dashboard metrics calculation tests
- Database aggregation query tests
- Chart rendering tests (Recharts/Chart.js)
- Export functionality tests (PDF/CSV)
- Performance tests for large datasets

**Phase 5 Testing Patterns:**
- Multi-agent coordination tests
- End-to-end system tests
- Error handling and logging tests (LangSmith)
- Rate limiting tests
- Load testing patterns
- Backup/recovery tests

#### 2.3 Add Testing Examples

**FastAPI Endpoint Test Example:**
```python
from fastapi.testclient import TestClient
from backend.src.main import app

client = TestClient(app)

def test_create_interview_session():
    response = client.post(
        "/api/sessions",
        json={"position": "Software Engineer", "technology": "Python"},
        headers={"Authorization": "Bearer test_token"}
    )
    assert response.status_code == 201
    assert "session_id" in response.json()
```

**Supabase Integration Test Example:**
```python
import pytest
from backend.src.database.supabase_client import get_supabase_client

@pytest.mark.integration
def test_save_interview_session():
    client = get_supabase_client()
    # Test database operations
```

**Qdrant Vector Store Test Example:**
```python
@pytest.mark.integration
def test_vector_store_connection():
    from qdrant_client import QdrantClient
    client = QdrantClient("http://localhost:6333")
    assert client.get_collections().collections is not None
```

**Frontend Component Test Example:**
```typescript
import { render, screen } from '@testing-library/react'
import InterviewComponent from '@/components/Interview'

test('renders interview question', () => {
  render(<InterviewComponent question="Test question" />)
  expect(screen.getByText('Test question')).toBeInTheDocument()
})
```

#### 2.4 Add Test Data Management
- Fixtures for test users, sessions, questions
- Mock data for API responses
- Test database setup/teardown patterns
- Test file storage cleanup

---

## 3. PRPs/ai_docs/logging_guide.md

### Current State
- Comprehensive logging patterns
- Good structure for AI agent consumption

### Required Updates

#### 3.1 Add Project-Specific Examples

**Interview Session Logging:**
```python
logger.info("interview_session_created", 
    session_id=session_id, 
    user_id=user_id, 
    position=position, 
    technology=technology,
    difficulty=difficulty
)
```

**Audio Processing Logging:**
```python
logger.info("audio_file_saved",
    user_id=user_id,
    file_path=str(file_path),  # Use str() for Windows paths
    file_size_bytes=file_size,
    duration_ms=duration
)
```

**Vector Store Operations:**
```python
logger.info("embedding_stored",
    user_id=user_id,
    collection_name=collection_name,
    document_count=count,
    duration_ms=duration
)
```

**Evaluation Agent Logging:**
```python
logger.info("evaluation_completed",
    answer_id=answer_id,
    scores=scores_dict,
    duration_ms=duration,
    model_used=model_name
)
```

#### 3.2 Add Windows-Specific Considerations
- Always use `str(pathlib.Path(...))` when logging file paths
- Log Windows path separators correctly
- Include drive letters in path logs if relevant

#### 3.3 Add LangSmith Integration Notes
- How to configure LangSmith for agent tracing
- What agent operations should be traced
- Correlation IDs for multi-agent workflows

---

## 4. PRPs/ai_docs/tool_guide.md

### Current State
- Excellent comprehensive guide
- Good examples and patterns

### Required Updates

#### 4.1 Add Project-Specific Tool Examples

**Evaluation Agent Tool Example:**
```python
@agent.tool
async def evaluate_answer(
    ctx: RunContext[AgentDependencies],
    answer_text: str,
    question_text: str,
    metrics: list[str] = ["confidence", "completeness", "technical_depth", "communication"]
) -> dict:
    """Evaluate an interview answer across multiple metrics.
    
    Use this when you need to:
    - Score a user's answer to an interview question
    - Get detailed feedback on answer quality
    - Generate structured evaluation with scores and feedback
    
    Do NOT use this for:
    - Generating interview questions (use generate_question tool)
    - Transcribing audio (use transcribe_audio tool)
    - Retrieving past answers (use retrieve_user_history tool)
    
    Args:
        answer_text: The user's answer to evaluate
        question_text: The original question that was asked
        metrics: List of metrics to evaluate. Default includes all 4 core metrics.
            - "confidence": How confidently the answer was delivered
            - "completeness": How complete the answer is
            - "technical_depth": Technical accuracy and depth
            - "communication": Clarity and communication quality
    
    Returns:
        Dictionary with scores (0-100 per metric) and structured feedback.
        Format: {
            "scores": {"confidence": 85, "completeness": 70, ...},
            "feedback": {
                "strengths": [...],
                "weaknesses": [...],
                "suggestions": [...]
            }
        }
    
    Performance Notes:
        - Typical execution time: 2-5 seconds
        - Token usage: ~500-1000 tokens per evaluation
        - Uses OpenAI GPT-4 for evaluation
        - Results are cached for identical answers
    
    Examples:
        # Evaluate a technical answer
        evaluate_answer(
            answer_text="Python uses dynamic typing...",
            question_text="Explain Python's type system",
            metrics=["technical_depth", "completeness"]
        )
    """
```

**Question Generation Tool Example:**
```python
@agent.tool
async def generate_interview_question(
    ctx: RunContext[AgentDependencies],
    position: str,
    technology: str,
    difficulty: str = "medium",
    use_tavily: bool = True
) -> str:
    """Generate context-aware interview questions using Tavily research and RAG.
    
    Use this when you need to:
    - Generate a new interview question for a specific role/tech
    - Create follow-up questions based on previous answers
    - Research current interview trends for a technology
    
    Do NOT use this for:
    - Evaluating answers (use evaluate_answer tool)
    - Retrieving past questions (use retrieve_user_history tool)
    
    Args:
        position: Job position (e.g., "Software Engineer", "Data Scientist")
        technology: Technology stack (e.g., "Python", "React", "AWS")
        difficulty: Question difficulty level. Options:
            - "easy": Basic concepts, definitions
            - "medium": Practical application (DEFAULT)
            - "hard": Advanced topics, system design
        use_tavily: Whether to use Tavily API for current research.
            - True: More current, uses API credits (DEFAULT)
            - False: Uses only RAG from past interviews
    
    Returns:
        String containing the interview question.
    
    Performance Notes:
        - With Tavily: 3-8 seconds, ~200-500 tokens
        - Without Tavily: 1-3 seconds, ~100-200 tokens
        - Tavily API has rate limits (check API key limits)
    
    Examples:
        # Generate medium Python question
        generate_interview_question(
            position="Software Engineer",
            technology="Python",
            difficulty="medium"
        )
    """
```

#### 4.2 Add RAG Tool Patterns
- How to document RAG retrieval tools
- Vector store query tools
- Context retrieval tools

---

## 5. .cursor/agents/validator.md

### Current State
- Good general testing patterns
- Missing project-specific examples

### Required Updates

#### 5.1 Add FastAPI Testing Patterns

**Add section:**
```markdown
### FastAPI Endpoint Testing

For FastAPI endpoints, test:
- Request/response validation
- Authentication/authorization
- Database operations
- Error handling

Example:
```python
from fastapi.testclient import TestClient
from backend.src.main import app

client = TestClient(app)

def test_create_session_requires_auth():
    response = client.post("/api/sessions", json={...})
    assert response.status_code == 401

def test_create_session_success():
    response = client.post(
        "/api/sessions",
        json={...},
        headers={"Authorization": f"Bearer {test_token}"}
    )
    assert response.status_code == 201
```
```

#### 5.2 Add Next.js/React Testing Patterns

**Add section:**
```markdown
### React Component Testing

For Next.js/React components, test:
- Component rendering
- User interactions
- State management
- API integration (mocked)

Example:
```typescript
import { render, screen, fireEvent } from '@testing-library/react'
import InterviewPage from '@/app/interview/page'

test('displays question and accepts answer', async () => {
  render(<InterviewPage />)
  const input = screen.getByLabelText('Your answer')
  fireEvent.change(input, { target: { value: 'Test answer' } })
  expect(input.value).toBe('Test answer')
})
```
```

#### 5.3 Add File Storage Testing

**Add section:**
```markdown
### File Storage Testing

For local filesystem operations, test:
- File creation with correct paths
- Windows path handling
- Timestamp naming
- Directory structure

Example:
```python
from pathlib import Path
import pytest

def test_save_text_answer_creates_file():
    user_id = "test_user_123"
    answer_text = "Test answer"
    file_path = save_text_answer(user_id, answer_text)
    
    assert Path(file_path).exists()
    assert file_path.startswith(f"./data/users/{user_id}/text/")
    assert file_path.endswith(".txt")
    assert Path(file_path).read_text() == answer_text
```
```

#### 5.4 Add Vector Store Testing

**Add section:**
```markdown
### Qdrant Vector Store Testing

For vector store operations, test:
- Connection to Qdrant
- Embedding storage
- Similarity search
- Collection management

Example:
```python
@pytest.mark.integration
def test_store_and_retrieve_embeddings():
    # Store embedding
    vectorstore.add_documents([document])
    
    # Retrieve similar
    results = vectorstore.similarity_search("query", k=3)
    assert len(results) > 0
```
```

#### 5.5 Add Audio Processing Testing

**Add section:**
```markdown
### Audio Processing Testing

For audio features, test:
- Audio file saving
- Transcription API integration
- File format validation
- Playback functionality

Example:
```python
def test_transcribe_audio():
    audio_path = "./test_data/sample.mp3"
    transcription = transcribe_audio(audio_path)
    assert isinstance(transcription, str)
    assert len(transcription) > 0
```
```

---

## 6. .cursor/agents/codebase-analyst.md

### Current State
- Good general analysis patterns
- Could be more project-specific

### Required Updates

#### 6.1 Add Project-Specific Patterns to Look For

**Add to "Pattern Extraction" section:**
- FastAPI route patterns (decorators, dependencies)
- LangGraph agent patterns (StateGraph, ToolNode)
- Supabase query patterns
- Qdrant vector store patterns
- File storage patterns (pathlib, Windows paths)
- Audio processing patterns

**Add to "Integration Analysis" section:**
- How agents are registered and orchestrated
- How API routes connect to services
- How frontend components connect to backend
- How file storage integrates with database
- How vector store integrates with RAG agents

---

## 7. .cursor/commands/primer.md

### Current State
- Generic primer instructions
- Missing project-specific context

### Required Updates

#### 7.1 Add Project-Specific Reading Order

**Update to:**
```markdown
# Prime Context for the AI Coding Assistant

## Initial Reading Order

1. **Read `optimized-project-plan.md`** - Understand the full project scope and phases
2. **Read `CURSOR.md`** - Get development instructions and project structure
3. **Read `README.md`** (if exists) - Project overview and setup
4. **Read key backend files:**
   - `backend/src/main.py` - FastAPI application entry
   - `backend/src/api/` - API routes
   - `backend/src/agents/` - LangGraph agents
   - `backend/src/database/` - Supabase integration
5. **Read key frontend files:**
   - `frontend/src/app/` - Next.js pages
   - `frontend/src/components/` - React components
6. **Read reference guides:**
   - `PRPs/ai_docs/tool_guide.md` - Tool development patterns
   - `PRPs/ai_docs/testing_guide.md` - Testing patterns
   - `PRPs/ai_docs/logging_guide.md` - Logging patterns

## Project Context to Explain

- **Project Structure**: FastAPI backend + Next.js frontend
- **Current Phase**: [Check optimized-project-plan.md for current phase]
- **Key Technologies**: FastAPI, Next.js, Supabase, Qdrant, LangGraph
- **Storage Strategy**: Local filesystem (`./data/users/`) + Supabase database
- **Development Environment**: Local Windows machine
- **Testing Requirements**: Phase-specific tests (see testing_guide.md)
```

---

## 8. PRPs/examples/ - Example Files

### Current State
- Generic examples from other projects
- May not directly apply

### Recommendations

#### 8.1 Add Project-Specific Examples

**Create new example files:**

1. **`PRPs/examples/interview_agent_example.py`**
   - Example LangGraph agent for interview evaluation
   - Shows agent state, tools, and workflow

2. **`PRPs/examples/fastapi_endpoint_example.py`**
   - Example FastAPI endpoint with Supabase integration
   - Shows authentication, validation, error handling

3. **`PRPs/examples/qdrant_rag_example.py`**
   - Example RAG implementation with Qdrant
   - Shows embedding storage and retrieval

4. **`PRPs/examples/file_storage_example.py`**
   - Example file storage utilities
   - Shows Windows path handling, timestamp naming

5. **`PRPs/examples/frontend_component_example.tsx`**
   - Example React component for interview UI
   - Shows API integration, state management

#### 8.2 Update Existing Examples

**`PRPs/examples/backend_agent_api/agents.py`:**
- Add comments explaining how this relates to interview agents
- Note differences (this is for student loans, interview assistant is different domain)

**`PRPs/examples/backend_agent_api/rag.py`:**
- Add notes about adapting for interview history RAG
- Note chunking strategy differences (hybrid chunking for interviews)

**`PRPs/examples/docling_hybrid_chunking.py`:**
- Add notes about using this for interview Q&A pairs
- Update chunk size recommendations (400-1000 chars per plan)

---

## 9. Additional Files to Consider Creating

### 9.1 `PRPs/ai_docs/windows_development_guide.md`
**Purpose:** Windows-specific development considerations

**Content:**
- Path handling with pathlib
- Docker Desktop setup for Qdrant
- Environment variable management
- File permissions
- Common Windows development issues and solutions

### 9.2 `PRPs/ai_docs/supabase_integration_guide.md`
**Purpose:** Supabase-specific patterns

**Content:**
- Database schema patterns
- Authentication patterns
- Query patterns
- Migration patterns
- Testing with Supabase

### 9.3 `PRPs/ai_docs/langgraph_agent_patterns.md`
**Purpose:** LangGraph-specific patterns for this project

**Content:**
- Agent state management
- Tool integration patterns
- Workflow orchestration
- Supervisor agent patterns
- Error handling in agents

---

## 10. Priority Order for Updates

### High Priority (Before Phase 1)
1. **CURSOR.md** - Core development instructions
2. **PRPs/ai_docs/testing_guide.md** - Testing patterns needed from start
3. **.cursor/commands/primer.md** - Context for AI assistants

### Medium Priority (Before Phase 2)
4. **PRPs/ai_docs/logging_guide.md** - Add project-specific examples
5. **.cursor/agents/validator.md** - Add FastAPI/React testing patterns

### Lower Priority (Can be done during development)
6. **PRPs/ai_docs/tool_guide.md** - Add project-specific tool examples
7. **.cursor/agents/codebase-analyst.md** - Add project-specific patterns
8. **PRPs/examples/** - Create project-specific examples

---

## Summary

The main gaps are:
1. **Project structure** - Files reference generic `src/` but project has `backend/` and `frontend/`
2. **Technology stack** - Need FastAPI, Next.js, Supabase, Qdrant specific patterns
3. **Testing patterns** - Need comprehensive testing examples for all technologies
4. **Windows development** - Need path handling and local development considerations
5. **Phase-specific requirements** - Testing guide should reference phase requirements from plan

Most critical updates are to `CURSOR.md` and `testing_guide.md` as these will be referenced throughout development.

