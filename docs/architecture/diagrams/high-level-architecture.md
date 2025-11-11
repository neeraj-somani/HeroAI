# High-Level System Architecture

## Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        User[User Browser]
        Frontend[Next.js Frontend<br/>Vercel]
    end

    subgraph "API Layer"
        Backend[FastAPI Backend<br/>Docker/VPS]
        API[API Endpoints<br/>REST]
    end

    subgraph "Data Layer"
        Supabase[(Supabase PostgreSQL<br/>Database)]
        Qdrant[(Qdrant Vector Store<br/>Embeddings)]
        FileStorage[Local File Storage<br/>User Data]
    end

    subgraph "Cache Layer"
        LLMCache[(SQLite Cache<br/>LLM Responses)]
        EmbedCache[LocalFileStore<br/>Embeddings Cache]
        TransCache[File Cache<br/>Transcriptions]
    end

    subgraph "External Services"
        OpenAI[OpenAI API<br/>GPT-4o-mini, Whisper, Embeddings]
        Tavily[Tavily API<br/>Research]
    end

    subgraph "AI Agents"
        Supervisor[Supervisor Agent<br/>LangGraph]
        PrepWorkflow[Preparation Workflow]
        EvalWorkflow[Evaluation Workflow]
        FollowupWorkflow[Follow-up Workflow]
    end

    User -->|HTTPS| Frontend
    Frontend -->|API Calls| Backend
    Backend -->|Queries| Supabase
    Backend -->|Vector Search| Qdrant
    Backend -->|Read/Write| FileStorage
    Backend -->|Check/Store| LLMCache
    Backend -->|Check/Store| EmbedCache
    Backend -->|Check/Store| TransCache
    Backend -->|LLM Calls| OpenAI
    Backend -->|Research| Tavily
    Backend -->|Orchestrates| Supervisor
    Supervisor -->|Coordinates| PrepWorkflow
    Supervisor -->|Coordinates| EvalWorkflow
    Supervisor -->|Coordinates| FollowupWorkflow
    EvalWorkflow -->|Uses| Qdrant
    PrepWorkflow -->|Uses| Tavily
    FollowupWorkflow -->|Uses| Qdrant

    style Frontend fill:#61dafb
    style Backend fill:#009688
    style Supabase fill:#3ecf8e
    style Qdrant fill:#00a8ff
    style OpenAI fill:#10a37f
    style Tavily fill:#ff6b6b
    style Supervisor fill:#ffd93d
```

## Component Descriptions

### Client Layer
- **Next.js Frontend**: React-based frontend with App Router, SSR, deployed on Vercel
- **User Browser**: End users accessing the application

### API Layer
- **FastAPI Backend**: Python backend with REST API endpoints
- **API Endpoints**: Authentication, sessions, questions, answers, evaluations, etc.

### Data Layer
- **Supabase PostgreSQL**: Main database for users, sessions, questions, answers, evaluations
- **Qdrant Vector Store**: Vector database for embeddings and semantic search
- **Local File Storage**: User-generated files (audio, text answers)

### Cache Layer
- **SQLite Cache**: LLM response caching to reduce API costs
- **LocalFileStore**: Embedding cache to reduce API costs
- **File Cache**: Transcription cache to reduce API costs

### External Services
- **OpenAI API**: GPT-4o-mini (evaluation), Whisper (transcription), Embeddings (RAG)
- **Tavily API**: Research API for current industry knowledge

### AI Agents
- **Supervisor Agent**: Coordinates all workflows using LangGraph
- **Preparation Workflow**: Tavily research → Question prep → Supervisor
- **Evaluation Workflow**: RAG → Multi-metric analysis → Validation
- **Follow-up Workflow**: Context analysis → RAG → Question generation

## Data Flow

1. **User Request**: User interacts with Next.js frontend
2. **API Call**: Frontend makes API call to FastAPI backend
3. **Authentication**: Backend validates JWT token
4. **Data Retrieval**: Backend queries Supabase database
5. **AI Processing**: Backend uses AI agents for evaluation/question generation
6. **Vector Search**: RAG workflows query Qdrant for similar past answers
7. **External APIs**: Backend calls OpenAI/Tavily APIs (with caching)
8. **Response**: Backend returns response to frontend
9. **Display**: Frontend displays results to user

## Key Features

- **Multi-layer Architecture**: Clear separation of concerns
- **Caching Strategy**: Multi-level caching to reduce costs and latency
- **AI Agent Orchestration**: LangGraph-based multi-agent system
- **Scalable Design**: Horizontal scaling support
- **Security**: Authentication, RLS, guardrails, rate limiting

