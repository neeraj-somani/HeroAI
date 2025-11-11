# HeroAI - AI Interview Assistant

An intelligent interview preparation platform that provides personalized feedback, context-aware question generation, and comprehensive analytics using AI agents and RAG (Retrieval-Augmented Generation).

## 🚀 Features

### Core Features
- **AI-Powered Evaluation**: Get detailed feedback on your interview answers with 4-metric scoring (Confidence, Completeness, Technical Depth, Communication)
- **Personalized Questions**: Context-aware question generation based on your interview history using RAG
- **Audio Support**: Record audio answers with automatic transcription using OpenAI Whisper API
- **RAG-Enhanced Feedback**: Personalized feedback based on your past interview performance using vector similarity search
- **Comprehensive Dashboard**: Track your progress with detailed analytics, charts, and visualizations
- **Multi-Agent System**: Advanced AI agents orchestrated with LangGraph for question generation, evaluation, and follow-ups

### Advanced Features
- **Session Management**: Enhanced session tracking with navigation, resume functionality, and auto-save
- **Vector Store**: Qdrant-based embedding storage for semantic search and RAG
- **Caching System**: LLM response caching and embedding caching to reduce API costs
- **Guardrails**: Input/output validation with PII detection, profanity filtering, and factuality checks
- **Session Analytics**: Overall interview scores, comprehensive reports, session replay, and transcript export
- **Data Backup & Restore**: Full backup and restore functionality for database, filesystem, cache, and vector store
- **Rate Limiting**: Production-ready rate limiting for API security
- **Guardrails Monitoring**: Comprehensive monitoring and statistics for validation and violations

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.11+** (Current: Python 3.13.5 ✅)
- **Node.js 18+** (Current: v22.17.0 ✅)
- **Docker Desktop** (Current: Docker 28.3.0 ✅)
- **uv** (Python package manager) - [Installation Guide](https://github.com/astral-sh/uv)
- **Supabase Account** (Free tier) - [Sign up here](https://supabase.com)

## 🏗️ Project Structure

```
HeroAI/
├── backend/                      # FastAPI backend
│   ├── src/
│   │   ├── api/                  # API routes
│   │   │   ├── answers.py       # Answer submission endpoints
│   │   │   ├── auth.py          # Authentication endpoints
│   │   │   ├── backup.py        # Backup/restore endpoints
│   │   │   ├── cache.py         # Cache management endpoints
│   │   │   ├── dashboard.py     # Dashboard analytics endpoints
│   │   │   ├── database.py      # Database health check
│   │   │   ├── embeddings.py    # Embedding generation and search
│   │   │   ├── evaluations.py   # Evaluation endpoints
│   │   │   ├── guardrails.py    # Guardrails monitoring
│   │   │   ├── health.py         # Health check endpoints
│   │   │   ├── questions.py     # Question generation
│   │   │   ├── sessions.py      # Session management
│   │   │   ├── settings.py      # User settings (API keys)
│   │   │   ├── session_analytics.py  # Session analytics
│   │   │   └── transcriptions.py     # Transcription endpoints
│   │   ├── agents/              # AI agents
│   │   │   ├── evaluation_agent.py      # Evaluation agent
│   │   │   ├── question_generation_agent.py  # Question generation agent
│   │   │   ├── supervisor_agent.py     # Supervisor agent
│   │   │   └── workflows/        # LangGraph workflows
│   │   │       ├── preparation_workflow.py
│   │   │       ├── enhanced_evaluation_workflow.py
│   │   │       └── followup_workflow.py
│   │   ├── database/            # Database models and connections
│   │   │   ├── auth_models.py   # Authentication models
│   │   │   ├── crud.py          # CRUD operations
│   │   │   ├── models.py        # Pydantic models
│   │   │   ├── qdrant_client.py # Qdrant connection
│   │   │   ├── schema.sql       # Database schema
│   │   │   └── supabase_client.py  # Supabase client
│   │   ├── services/            # Business logic services
│   │   │   ├── api_key_validator.py
│   │   │   ├── backup_service.py
│   │   │   ├── batch_embedding_service.py
│   │   │   ├── dashboard_service.py
│   │   │   ├── embedding_service.py
│   │   │   ├── question_bank.py
│   │   │   ├── rag_service.py
│   │   │   ├── session_analytics_service.py
│   │   │   ├── transcription_service.py
│   │   │   └── user_settings_service.py
│   │   ├── storage/             # File storage utilities
│   │   │   └── file_storage.py
│   │   ├── shared/              # Shared utilities
│   │   │   ├── auth.py
│   │   │   ├── caching.py
│   │   │   ├── exceptions.py
│   │   │   ├── guardrails.py
│   │   │   ├── logging_config.py
│   │   │   └── settings.py
│   │   └── main.py              # FastAPI application entry point
│   ├── tests/                   # Backend tests
│   ├── pyproject.toml           # Python dependencies
│   └── uv.lock                  # Dependency lock file
├── frontend/                     # Next.js frontend
│   └── src/
│       ├── app/                 # Next.js app router pages
│       │   ├── dashboard/       # Dashboard page
│       │   ├── interview/       # Interview page
│       │   ├── login/           # Login/signup page
│       │   ├── settings/        # Settings page
│       │   ├── layout.tsx       # Root layout
│       │   └── page.tsx         # Home page
│       ├── components/          # React components
│       │   ├── AnswerInput.tsx
│       │   ├── AudioPlayback.tsx
│       │   ├── AudioRecorder.tsx
│       │   ├── FeedbackDisplay.tsx
│       │   ├── Layout.tsx
│       │   ├── ProtectedRoute.tsx
│       │   ├── QuestionDisplay.tsx
│       │   ├── QuestionSelector.tsx
│       │   ├── SessionCompletionModal.tsx
│       │   ├── SessionProgress.tsx
│       │   └── TranscriptionDisplay.tsx
│       ├── contexts/            # React contexts
│       │   └── AuthContext.tsx
│       └── lib/                 # Frontend utilities
│           ├── api.ts           # API client
│           ├── auth.ts          # Auth utilities
│           └── supabase.ts      # Supabase client
├── data/                        # User-generated data
│   └── users/                   # User-specific data storage
│       └── {userId}/
│           ├── audio/          # Audio answers
│           └── text/           # Text answers
├── cache/                       # Cache directories
│   ├── llm_cache/              # LLM response cache (SQLite)
│   ├── embeddings/             # Embedding cache
│   └── transcriptions/        # Transcription cache
├── backups/                     # Backup storage
├── docs/                        # Phase completion reports
│   ├── PHASE1_COMPLETE.md
│   ├── PHASE2_COMPLETE.md
│   └── ... (all 15 phases)
├── docker-compose.yml           # Qdrant Docker configuration
└── README.md                    # This file
```

## 🛠️ Setup Instructions

### 1. Clone and Navigate to Project

```bash
cd HeroAI
```

### 2. Set Up Qdrant (Vector Database)

Start Qdrant using Docker Compose:

```bash
docker-compose up -d
```

Verify Qdrant is running:

```bash
curl http://localhost:6333/health
```

You should see a response indicating Qdrant is healthy. You can also access the Qdrant dashboard at `http://localhost:6333/dashboard`.

### 3. Set Up Supabase

1. Create a free account at [Supabase](https://supabase.com)
2. Create a new project
3. Note down your:
   - Project URL
   - Anon/Public Key
   - Service Role Key
   - Database Connection String

4. **Run the database schema**:
   - Open your Supabase project dashboard
   - Go to SQL Editor
   - Copy and paste the contents of `backend/src/database/schema.sql`
   - Execute the SQL to create all tables, indexes, and policies

### 4. Backend Setup

```bash
cd backend

# Install dependencies and create virtual environment using uv
uv sync

# Verify virtual environment and dependencies
uv run python -c "import dotenv; print('Dependencies OK')"

# Create .env file (copy from .env.example if it exists)
# Edit .env and add your Supabase credentials and API keys
```

**Required environment variables in `backend/.env`:**
```env
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key
DATABASE_URL=your_database_connection_string
QDRANT_URL=http://localhost:6333
```

**Optional (for system operations):**
```env
OPENAI_API_KEY=your_openai_key  # Users provide their own in settings
TAVILY_API_KEY=your_tavily_key  # Users provide their own in settings
```

### 5. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Create .env.local file (copy from .env.example if it exists)
# Edit .env.local and add your Supabase credentials
```

**Required environment variables in `frontend/.env.local`:**
```env
NEXT_PUBLIC_SUPABASE_URL=your_supabase_url
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_supabase_anon_key
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 6. Create Required Directories

The following directories should already be created, but if not:

```bash
# Windows PowerShell
New-Item -ItemType Directory -Force -Path data\users, cache\llm_cache, cache\embeddings, cache\transcriptions, logs, backups
```

## 🚦 Running the Application

### Start Qdrant (if not already running)

```bash
docker-compose up -d
```

### Start Backend

```bash
cd backend
uv run uvicorn src.main:app --reload --port 8000
```

Backend will be available at:
- **API**: `http://localhost:8000`
- **API Documentation**: `http://localhost:8000/docs`
- **Health Check**: `http://localhost:8000/api/health`

### Start Frontend

```bash
cd frontend
npm run dev
```

Frontend will be available at: `http://localhost:3000`

## 🎯 Getting Started

1. **Sign Up**: Create a new account at `http://localhost:3000/login`
2. **Configure API Keys**: Go to Settings and add your OpenAI and Tavily API keys
3. **Start Interview**: Navigate to the Interview page and create a new session
4. **Generate Questions**: Select position, technology, and difficulty to generate questions
5. **Submit Answers**: Answer questions using text or audio recording
6. **View Feedback**: Get AI-powered evaluation with personalized feedback
7. **Track Progress**: View your analytics and progress on the Dashboard

## 📡 API Endpoints Overview

### Authentication
- `POST /api/auth/signup` - User registration
- `POST /api/auth/signin` - User login
- `POST /api/auth/signout` - User logout
- `GET /api/auth/me` - Get current user

### Sessions
- `POST /api/sessions` - Create new interview session
- `GET /api/sessions` - List user's sessions
- `GET /api/sessions/{session_id}` - Get session by ID
- `GET /api/sessions/{session_id}/state` - Get complete session state
- `PUT /api/sessions/{session_id}` - Update session
- `POST /api/sessions/{session_id}/complete` - Complete session

### Questions
- `POST /api/questions/generate` - Generate question (static or dynamic)
- `GET /api/questions/technologies` - Get available technologies
- `GET /api/questions/difficulties` - Get available difficulty levels
- `GET /api/questions/count` - Get question count

### Answers
- `POST /api/answers` - Submit text answer
- `POST /api/answers/audio` - Submit audio answer
- `GET /api/answers/{answer_id}` - Get answer by ID

### Evaluations
- `POST /api/evaluations` - Create evaluation for answer
- `GET /api/evaluations/{evaluation_id}` - Get evaluation by ID
- `GET /api/evaluations/answer/{answer_id}` - Get evaluation by answer ID

### Transcriptions
- `POST /api/transcriptions` - Transcribe audio file
- `POST /api/transcriptions/validate` - Validate transcription quality

### Dashboard
- `GET /api/dashboard/metrics` - Get comprehensive dashboard metrics
- `GET /api/dashboard/trends` - Get score trends over time
- `GET /api/dashboard/breakdown` - Get breakdown by technology

### Embeddings
- `GET /api/embeddings/health` - Verify Qdrant connection
- `POST /api/embeddings/batch` - Start batch processing
- `GET /api/embeddings/batch/status/{job_id}` - Get batch status
- `POST /api/embeddings/search` - Search similar Q&A pairs

### Session Analytics
- `GET /api/sessions/{session_id}/overall-score` - Get overall interview score
- `GET /api/sessions/{session_id}/report` - Get comprehensive session report
- `GET /api/sessions/{session_id}/replay` - Get session replay data
- `GET /api/sessions/{session_id}/export` - Export session transcript

### Backup & Restore
- `POST /api/backup/database` - Backup database
- `POST /api/backup/filesystem` - Backup filesystem
- `POST /api/backup/full` - Create full backup
- `POST /api/backup/restore/{backup_timestamp}` - Restore from backup

### Cache & Guardrails
- `GET /api/cache/stats` - Get cache and guardrails statistics
- `DELETE /api/cache` - Clear cache database
- `GET /api/guardrails/stats` - Get guardrails statistics

### Settings
- `GET /api/settings` - Get user settings
- `PUT /api/settings` - Update user settings (API keys)

For detailed API documentation, visit `http://localhost:8000/docs` when the backend is running.

## 🧪 Testing

### Backend Tests

```bash
cd backend
uv run pytest
```

Run specific test types:
```bash
uv run pytest backend/tests/ -m unit      # Unit tests
uv run pytest backend/tests/ -m integration  # Integration tests
```

### Frontend Tests

```bash
cd frontend
npm test
```

### Linting and Type Checking

**Backend:**
```bash
cd backend
uv run ruff check src/          # Linting
uv run ruff check --fix src/    # Auto-fix
uv run mypy src/                # Type checking
```

**Frontend:**
```bash
cd frontend
npm run lint                    # ESLint
npm run type-check              # TypeScript type checking
```

## 📝 Environment Variables

### Backend (.env)

**Required:**
- `SUPABASE_URL` - Your Supabase project URL
- `SUPABASE_KEY` - Your Supabase anon key
- `SUPABASE_SERVICE_ROLE_KEY` - Your Supabase service role key
- `DATABASE_URL` - Your Supabase database connection string

**Optional:**
- `OPENAI_API_KEY` - For system operations (users provide their own in settings)
- `TAVILY_API_KEY` - For system operations (users provide their own in settings)
- `QDRANT_URL` - Default: `http://localhost:6333`
- `LANGSMITH_API_KEY` - For observability (optional)

### Frontend (.env.local)

**Required:**
- `NEXT_PUBLIC_SUPABASE_URL` - Your Supabase project URL
- `NEXT_PUBLIC_SUPABASE_ANON_KEY` - Your Supabase anon key
- `NEXT_PUBLIC_API_URL` - Backend API URL (default: `http://localhost:8000`)

## 🏛️ Architecture

### Backend Architecture
- **FastAPI**: Modern, fast web framework for building APIs
- **LangChain**: LLM framework for AI agent development
- **LangGraph**: Multi-agent orchestration and workflow management
- **Supabase**: PostgreSQL database with Row Level Security (RLS)
- **Qdrant**: Vector database for embeddings and semantic search
- **SQLite**: LLM response caching

### Frontend Architecture
- **Next.js 15**: React framework with App Router
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first CSS framework
- **Recharts**: Chart library for analytics visualizations
- **Supabase JS**: Client for authentication and database

### Key Design Patterns
- **Multi-Agent System**: Supervisor agent coordinates preparation, evaluation, and follow-up workflows
- **RAG (Retrieval-Augmented Generation)**: Personalized feedback using vector similarity search
- **Caching Strategy**: Multi-level caching (LLM responses, embeddings, transcriptions)
- **Guardrails**: Multi-layer validation (input, output, factuality)
- **Row Level Security**: User data isolation at database level

## 🔐 Security Notes

- **API Keys**: Users provide their own OpenAI and Tavily API keys through the settings page
- **Environment Variables**: Never commit `.env` files to version control
- **Row Level Security**: Supabase RLS policies ensure users can only access their own data
- **JWT Validation**: All protected routes validate JWT tokens
- **Rate Limiting**: API endpoints are rate-limited for security
- **Guardrails**: Input validation prevents PII leakage and profanity
- **Data Isolation**: User data is isolated at database and filesystem levels

## 📊 Features in Detail

### Evaluation System
- **4-Metric Scoring**: Confidence, Completeness, Technical Depth, Communication (0-10 scale)
- **Structured Feedback**: Strengths, Weaknesses, and Suggestions
- **Context-Aware**: Uses session history and RAG for personalized feedback
- **Output Validation**: Guardrails ensure feedback quality and factuality

### Question Generation
- **Static Question Bank**: 180+ pre-defined questions across 6 technologies
- **Dynamic Generation**: AI-powered question generation with Tavily research
- **RAG-Enhanced**: Personalized difficulty based on past performance
- **Technology Support**: Python, JavaScript, React, Node.js, SQL, System Design

### Session Management
- **Navigation**: Previous/Next question navigation
- **Resume**: Automatic session resume on page refresh
- **Auto-Save**: Periodic and event-based session state saving
- **Progress Tracking**: Real-time duration and progress indicators
- **Completion Flow**: Professional completion modal with statistics

### Dashboard & Analytics
- **Metrics**: Total interviews, average scores, session duration
- **Charts**: Line charts, radar charts, bar charts, pie charts
- **Filtering**: Date range, technology, position filters
- **Export**: CSV export functionality
- **Trends**: Score trends over time

### Audio Features
- **Recording**: Browser MediaRecorder API integration
- **Transcription**: OpenAI Whisper API with caching
- **Playback**: Audio playback with progress controls
- **Format Support**: MP3, WAV, OGG, WebM, M4A

### Vector Store & Embeddings
- **Qdrant Integration**: Vector similarity search
- **Embedding Caching**: Reduces API costs
- **Batch Processing**: Process existing Q&A pairs
- **Semantic Search**: Find similar past interview answers

### Backup & Restore
- **Full Backup**: Database, filesystem, cache, and vector store
- **Incremental**: User-specific and full backups
- **Restore**: Complete data restoration from backups
- **Verification**: Backup integrity checks

## 🐛 Troubleshooting

### Qdrant Connection Issues

- Ensure Docker Desktop is running
- Check if Qdrant container is running: `docker ps`
- Verify port 6333 is not in use: `netstat -an | findstr 6333` (Windows)
- Check Qdrant logs: `docker logs hero-ai-qdrant`
- Restart Qdrant: `docker-compose restart qdrant`

### Windows-Specific Issues

- Use PowerShell for all commands
- Ensure file paths use `pathlib` in Python code (handles Windows paths automatically)
- Check file permissions if you encounter write errors
- Long path handling: Windows 260 char limit considerations are handled by `pathlib`
- Use forward slashes in code; `pathlib` handles Windows conversion

### Database Connection Issues

- Verify Supabase credentials in `.env`
- Check Supabase project is active
- Ensure database connection string is correct
- Verify database schema has been run (see Setup Step 3)
- Check RLS policies are enabled

### API Key Issues

- Ensure API keys are configured in Settings page
- Verify API keys are valid and have sufficient credits
- Check API key format (OpenAI keys start with `sk-`, Tavily keys are alphanumeric)
- Test API keys directly with API providers

### Frontend Build Issues

- Clear Next.js cache: `rm -rf .next` (or `Remove-Item -Recurse -Force .next` on Windows)
- Reinstall dependencies: `rm -rf node_modules && npm install`
- Check TypeScript errors: `npm run type-check`

### Backend Import Issues

- Ensure virtual environment is activated: `uv run python ...`
- Reinstall dependencies: `uv sync`
- Check Python version: `python --version` (should be 3.11+)

### Cache Issues

- Clear LLM cache: `DELETE /api/cache`
- Clear embedding cache: Delete `cache/embeddings/` directory
- Clear transcription cache: Delete `cache/transcriptions/` directory

## 📚 Documentation

- [Implementation Plan](./PRPs/requests/implementation-plan.md) - Detailed 15-phase implementation plan
- [Phase Completion Reports](./docs/) - Completion reports for all 15 phases
- [AI Documentation](./PRPs/ai_docs/) - Tool guide, logging guide, testing guide
- [Examples](./PRPs/examples/) - Code examples and patterns
- [CURSOR.md](./CURSOR.md) - Development instructions and guidelines

## 🚀 Development Workflow

### Backend Development

```bash
cd backend

# Start development server with auto-reload
uv run uvicorn src.main:app --reload --port 8000

# Run tests
uv run pytest

# Lint and type check
uv run ruff check src/
uv run mypy src/
```

### Frontend Development

```bash
cd frontend

# Start development server
npm run dev

# Run tests
npm test

# Type check
npm run type-check

# Lint
npm run lint
```

### Adding New Features

1. Create feature branch
2. Implement feature with tests
3. Ensure all tests pass
4. Run linters and type checkers
5. Update documentation
6. Create pull request

## 🤝 Contributing

This project follows a phased implementation approach. All 15 phases are complete. For contributing:

1. Review the [Implementation Plan](./PRPs/requests/implementation-plan.md)
2. Check existing phase completion reports in `docs/`
3. Follow the development guidelines in [CURSOR.md](./CURSOR.md)
4. Ensure all tests pass before submitting PR
5. Update documentation as needed

## 📈 Project Status

**All 15 phases are complete!** ✅

- ✅ Phase 1: Project Setup & Infrastructure
- ✅ Phase 2: Backend Foundation
- ✅ Phase 3: Authentication & Frontend Foundation
- ✅ Phase 4: Basic Question Generation
- ✅ Phase 5: Text Answer Input & File Storage
- ✅ Phase 6: Basic Evaluation Agent
- ✅ Phase 7: Caching & Guardrails
- ✅ Phase 8: Audio Recording & Storage
- ✅ Phase 9: Audio Transcription Integration
- ✅ Phase 10: Enhanced Evaluation & Guardrails
- ✅ Phase 11: Enhanced Session Management
- ✅ Phase 12: Vector Store & Embeddings
- ✅ Phase 13: RAG & Question Generation Agent
- ✅ Phase 14: Dashboard & Analytics
- ✅ Phase 15: Multi-Agent System & Production Readiness

The application is **production-ready** with comprehensive features, testing, and documentation.

## 📄 License

[Add your license here]

## 🆘 Support

For issues and questions:
- Check the [Troubleshooting](#-troubleshooting) section
- Review phase completion reports in `docs/`
- Check the [Implementation Plan](./PRPs/requests/implementation-plan.md)
- Create an issue in the repository

---

**Built with ❤️ using FastAPI, Next.js, LangChain, and LangGraph**
