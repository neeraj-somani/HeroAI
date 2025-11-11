## Testing

**Tests mirror the source directory structure.** Every file in `backend/src/` MUST have a corresponding test file.

**Structure:**
```
backend/
  tests/
    unit/
      api/          # API endpoint tests
      agents/       # Agent tests
      services/     # Service tests
      storage/      # File storage tests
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

**Requirements:**
- **Unit tests:** Test individual components in isolation. Mark with `@pytest.mark.unit`
- **Integration tests:** Test multiple components together. Mark with `@pytest.mark.integration`
- Place integration tests in `backend/tests/integration/` when testing full application stack
- Frontend tests use React Testing Library and Jest

**Run tests:**
- Backend: `uv run pytest backend/tests/ -v`
- Frontend: `cd frontend && npm test`
- Specific types: `uv run pytest backend/tests/ -m unit` or `uv run pytest backend/tests/ -m integration`

## Phase-Specific Testing Requirements

Reference `optimized-project-plan.md` for detailed phase-specific testing requirements. Each phase includes a "Testing & Validation" section.

### Phase 1: MVP Foundation
- FastAPI endpoint testing with TestClient
- Supabase database CRUD tests
- Authentication flow tests (JWT validation)
- File storage validation tests
- Frontend component tests (React Testing Library)

### Phase 2: Audio Support & Enhanced Evaluation
- Audio recording/playback tests
- Transcription API integration tests
- Windows path handling tests
- Enhanced evaluation scoring tests
- Session state management tests

### Phase 3: RAG & Personalized Questions
- Qdrant vector store connection tests
- Embedding generation and storage tests
- RAG retrieval accuracy tests
- Tavily API integration tests
- LangGraph workflow tests
- Chunking strategy validation

### Phase 4: Dashboard & Analytics
- Dashboard metrics calculation tests
- Database aggregation query tests
- Chart rendering tests (Recharts/Chart.js)
- Export functionality tests (PDF/CSV)
- Performance tests for large datasets

### Phase 5: Multi-Agent System & Advanced Features
- Multi-agent coordination tests
- End-to-end system tests
- Error handling and logging tests (LangSmith)
- Rate limiting tests
- Load testing patterns
- Backup/recovery tests

## Testing Examples

### FastAPI Endpoint Test

```python
from fastapi.testclient import TestClient
from backend.src.main import app

client = TestClient(app)

def test_create_interview_session():
    """Test creating a new interview session."""
    response = client.post(
        "/api/sessions",
        json={
            "position": "Software Engineer",
            "technology": "Python",
            "difficulty": "medium"
        },
        headers={"Authorization": "Bearer test_token"}
    )
    assert response.status_code == 201
    assert "session_id" in response.json()
    assert response.json()["position"] == "Software Engineer"

def test_create_session_requires_auth():
    """Test that creating a session requires authentication."""
    response = client.post(
        "/api/sessions",
        json={"position": "Software Engineer", "technology": "Python"}
    )
    assert response.status_code == 401
```

### Supabase Integration Test

```python
import pytest
from backend.src.database.supabase_client import get_supabase_client

@pytest.mark.integration
def test_save_interview_session():
    """Test saving interview session to Supabase."""
    client = get_supabase_client()
    
    # Create test session
    session_data = {
        "user_id": "test_user_123",
        "position": "Software Engineer",
        "technology": "Python",
        "difficulty": "medium"
    }
    
    result = client.table("interview_sessions").insert(session_data).execute()
    
    assert result.data is not None
    assert result.data[0]["position"] == "Software Engineer"
    
    # Cleanup
    client.table("interview_sessions").delete().eq("session_id", result.data[0]["session_id"]).execute()
```

### Qdrant Vector Store Test

```python
import pytest
from qdrant_client import QdrantClient
from langchain_qdrant import QdrantVectorStore
from langchain_openai import OpenAIEmbeddings

@pytest.mark.integration
def test_vector_store_connection():
    """Test connection to Qdrant vector store."""
    client = QdrantClient("http://localhost:6333")
    collections = client.get_collections()
    assert collections.collections is not None

@pytest.mark.integration
def test_store_and_retrieve_embeddings():
    """Test storing and retrieving embeddings from Qdrant."""
    client = QdrantClient("http://localhost:6333")
    embeddings = OpenAIEmbeddings()
    
    vectorstore = QdrantVectorStore(
        client=client,
        collection_name="test_collection",
        embedding=embeddings
    )
    
    # Store document
    from langchain_core.documents import Document
    doc = Document(page_content="Test interview answer", metadata={"user_id": "test_123"})
    vectorstore.add_documents([doc])
    
    # Retrieve similar
    results = vectorstore.similarity_search("interview", k=1)
    assert len(results) > 0
    assert "interview" in results[0].page_content.lower()
```

### Frontend Component Test

```typescript
import { render, screen, fireEvent } from '@testing-library/react'
import InterviewComponent from '@/components/Interview'

test('renders interview question', () => {
  render(<InterviewComponent question="What is Python?" />)
  expect(screen.getByText('What is Python?')).toBeInTheDocument()
})

test('displays question and accepts answer', async () => {
  render(<InterviewComponent question="Test question" />)
  const input = screen.getByLabelText('Your answer')
  fireEvent.change(input, { target: { value: 'Test answer' } })
  expect(input.value).toBe('Test answer')
})

test('submits answer and shows feedback', async () => {
  const mockSubmit = jest.fn()
  render(<InterviewComponent question="Test question" onSubmit={mockSubmit} />)
  
  const input = screen.getByLabelText('Your answer')
  const submitButton = screen.getByText('Submit')
  
  fireEvent.change(input, { target: { value: 'Test answer' } })
  fireEvent.click(submitButton)
  
  expect(mockSubmit).toHaveBeenCalledWith('Test answer')
})
```

### File Storage Test

```python
from pathlib import Path
import pytest
from datetime import datetime
from backend.src.storage.file_storage import save_text_answer

def test_save_text_answer_creates_file():
    """Test that saving text answer creates file with correct path."""
    user_id = "test_user_123"
    answer_text = "This is a test answer"
    
    file_path = save_text_answer(user_id, answer_text)
    
    # Verify file exists
    assert Path(file_path).exists()
    
    # Verify path structure
    assert file_path.startswith(f"./data/users/{user_id}/text/")
    assert file_path.endswith(".txt")
    
    # Verify content
    assert Path(file_path).read_text() == answer_text
    
    # Verify timestamp in filename (ISO format)
    filename = Path(file_path).name.replace(".txt", "")
    datetime.fromisoformat(filename.replace("Z", "+00:00"))  # Should not raise

def test_windows_path_handling():
    """Test that paths work correctly on Windows."""
    from pathlib import Path
    
    user_id = "test_user_123"
    base_path = Path("./data/users") / user_id / "text"
    
    # Should work on both Windows and Unix
    assert str(base_path).replace("\\", "/") == f"./data/users/{user_id}/text"
```

### Audio Processing Test

```python
import pytest
from pathlib import Path
from backend.src.services.audio_service import transcribe_audio, save_audio_file

def test_save_audio_file():
    """Test saving audio file to correct location."""
    user_id = "test_user_123"
    audio_data = b"fake_audio_data"
    
    file_path = save_audio_file(user_id, audio_data)
    
    assert Path(file_path).exists()
    assert file_path.startswith(f"./data/users/{user_id}/audio/")
    assert file_path.endswith(".mp3")

@pytest.mark.integration
def test_transcribe_audio():
    """Test audio transcription with Whisper API."""
    audio_path = "./test_data/sample.mp3"
    
    # Skip if test file doesn't exist
    if not Path(audio_path).exists():
        pytest.skip("Test audio file not found")
    
    transcription = transcribe_audio(audio_path)
    
    assert isinstance(transcription, str)
    assert len(transcription) > 0
```

### LangGraph Agent Test

```python
import pytest
from langgraph.graph import StateGraph
from backend.src.agents.evaluation_agent import create_evaluation_agent

@pytest.mark.unit
def test_evaluation_agent_creation():
    """Test that evaluation agent is created correctly."""
    agent = create_evaluation_agent()
    assert agent is not None
    assert isinstance(agent, StateGraph)

@pytest.mark.integration
def test_evaluation_agent_workflow():
    """Test evaluation agent workflow execution."""
    agent = create_evaluation_agent()
    
    initial_state = {
        "answer_text": "Python uses dynamic typing",
        "question_text": "Explain Python's type system",
        "metrics": ["technical_depth", "completeness"]
    }
    
    result = agent.invoke(initial_state)
    
    assert "scores" in result
    assert "feedback" in result
    assert "technical_depth" in result["scores"]
```

## Test Data Management

### Fixtures

Create reusable test fixtures in `backend/tests/conftest.py`:

```python
import pytest
from fastapi.testclient import TestClient
from backend.src.main import app

@pytest.fixture
def test_client():
    """Create test client for FastAPI."""
    return TestClient(app)

@pytest.fixture
def test_user_id():
    """Return test user ID."""
    return "test_user_123"

@pytest.fixture
def test_session_data():
    """Return test session data."""
    return {
        "position": "Software Engineer",
        "technology": "Python",
        "difficulty": "medium"
    }
```

### Mock Data

Use mocks for external API calls:

```python
from unittest.mock import patch, MagicMock

@patch('backend.src.services.openai_client.OpenAI')
def test_evaluation_with_mock(mock_openai):
    """Test evaluation with mocked OpenAI API."""
    mock_response = MagicMock()
    mock_response.choices[0].message.content = '{"scores": {"confidence": 85}}'
    mock_openai.return_value.chat.completions.create.return_value = mock_response
    
    result = evaluate_answer("test answer", "test question")
    assert result["scores"]["confidence"] == 85
```

### Test Database Setup/Teardown

```python
import pytest
from backend.src.database.supabase_client import get_supabase_client

@pytest.fixture(autouse=True)
def cleanup_test_data():
    """Clean up test data after each test."""
    yield
    client = get_supabase_client()
    # Cleanup test data
    client.table("interview_sessions").delete().eq("user_id", "test_user_123").execute()
```

### Test File Storage Cleanup

```python
import pytest
from pathlib import Path
import shutil

@pytest.fixture(autouse=True)
def cleanup_test_files():
    """Clean up test files after each test."""
    yield
    test_data_dir = Path("./data/users/test_user_123")
    if test_data_dir.exists():
        shutil.rmtree(test_data_dir)
```