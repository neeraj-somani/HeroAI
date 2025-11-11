# Component Interaction Diagram

## Diagram

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant B as Backend API
    participant A as Auth Service
    participant D as Database
    participant V as Vector Store
    participant S as Supervisor Agent
    participant E as Evaluation Agent
    participant Q as Question Agent
    participant O as OpenAI
    participant T as Tavily

    Note over U,T: Question Generation Flow
    U->>F: Select position/technology/difficulty
    F->>B: POST /api/questions/generate
    B->>A: Validate JWT token
    A-->>B: User authenticated
    B->>S: Generate question (dynamic)
    S->>T: Research topic
    T-->>S: Research results
    S->>V: Retrieve similar past questions (RAG)
    V-->>S: Similar questions
    S->>Q: Generate question
    Q->>O: LLM call (with research + RAG context)
    O-->>Q: Generated question
    Q-->>S: Question text
    S-->>B: Question
    B->>D: Save question to database
    D-->>B: Question saved
    B-->>F: Return question
    F-->>U: Display question

    Note over U,T: Answer Submission & Evaluation Flow
    U->>F: Submit answer (text/audio)
    F->>B: POST /api/answers
    B->>A: Validate JWT token
    A-->>B: User authenticated
    B->>B: Validate input (guardrails)
    B->>D: Save answer to database
    B->>B: Save answer to file storage
    D-->>B: Answer saved
    B-->>F: Answer saved confirmation
    F->>B: POST /api/evaluations
    B->>S: Evaluate answer
    S->>V: Retrieve similar past answers (RAG)
    V-->>S: Similar answers
    S->>E: Evaluate with RAG context
    E->>B: Check LLM cache
    alt Cache Hit
        B-->>E: Cached evaluation
    else Cache Miss
        E->>O: LLM call (with RAG context)
        O-->>E: Evaluation response
        E->>B: Store in cache
    end
    E-->>S: Evaluation results
    S-->>B: Evaluation
    B->>D: Save evaluation to database
    D-->>B: Evaluation saved
    B-->>F: Return evaluation
    F-->>U: Display feedback

    Note over U,T: Audio Transcription Flow
    U->>F: Record audio
    F->>B: POST /api/answers/audio
    B->>A: Validate JWT token
    A-->>B: User authenticated
    B->>B: Check transcription cache
    alt Cache Hit
        B-->>F: Cached transcription
    else Cache Miss
        B->>O: Transcribe audio (Whisper)
        O-->>B: Transcription text
        B->>B: Store in cache
    end
    B->>D: Save answer with transcription
    B->>B: Save audio file
    D-->>B: Answer saved
    B-->>F: Return transcription
    F-->>U: Display transcription
```

## Component Descriptions

### User
- End user interacting with the application

### Frontend (Next.js)
- React-based UI
- Handles user interactions
- Makes API calls to backend

### Backend API (FastAPI)
- REST API endpoints
- Request routing and validation
- Business logic orchestration

### Auth Service (Supabase Auth)
- JWT token validation
- User authentication
- Session management

### Database (Supabase PostgreSQL)
- Data persistence
- User data, sessions, questions, answers, evaluations
- Row Level Security (RLS)

### Vector Store (Qdrant)
- Embedding storage
- Semantic search
- RAG context retrieval

### Supervisor Agent
- Coordinates all AI workflows
- LangGraph-based orchestration
- Workflow state management

### Evaluation Agent
- Answer evaluation
- 4-metric scoring
- Structured feedback generation

### Question Agent
- Question generation
- Dynamic question creation
- Context-aware questions

### OpenAI
- LLM API (GPT-4o-mini)
- Whisper API (transcription)
- Embeddings API

### Tavily
- Research API
- Current industry knowledge
- Question research

## Interaction Patterns

### 1. Question Generation Flow
1. User selects parameters (position, technology, difficulty)
2. Frontend requests question generation
3. Backend validates authentication
4. Supervisor Agent coordinates workflow
5. Tavily research + RAG retrieval + LLM generation
6. Question saved to database
7. Question returned to user

### 2. Answer Submission & Evaluation Flow
1. User submits answer
2. Backend validates input (guardrails)
3. Answer saved to database and file storage
4. Evaluation triggered
5. RAG context retrieved
6. LLM cache checked
7. Evaluation generated (with RAG context)
8. Evaluation saved to database
9. Feedback displayed to user

### 3. Audio Transcription Flow
1. User records audio
2. Audio uploaded to backend
3. Transcription cache checked
4. If cache miss, Whisper API called
5. Transcription cached
6. Answer saved with transcription
7. Transcription displayed to user

## Key Features

- **Sequential Processing**: Clear request/response flows
- **Caching Integration**: Cache checks at multiple points
- **Error Handling**: Graceful error handling throughout
- **Authentication**: JWT validation on all protected endpoints
- **AI Agent Coordination**: Supervisor Agent orchestrates workflows

