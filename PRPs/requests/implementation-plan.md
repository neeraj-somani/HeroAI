# Implementation Plan - AI Interview Assistant

This document breaks down the 5-phase project plan into 15 granular implementation phases, allowing for incremental development, testing, and validation at each step.

## Phase Dependencies & Parallelization

| Phase | Dependencies | Can Run in Parallel With | Notes |
|-------|--------------|-------------------------|-------|
| **Phase 1** | None | - | Starting point |
| **Phase 2** | Phase 1 | - | Backend foundation |
| **Phase 3** | Phase 2 | - | Auth & frontend |
| **Phase 4** | Phase 3 | - | Basic question generation |
| **Phase 5** | Phase 4 | - | Text answer input |
| **Phase 6** | Phase 5 | - | Basic evaluation + basic structured feedback + basic session tracking |
| **Phase 7** | Phase 6 | - | Caching & guardrails |
| **Phase 8** | Phase 5 | Phase 11 (enhanced session) | Audio recording (independent of evaluation) |
| **Phase 9** | Phase 8 | - | Audio transcription (depends on audio) |
| **Phase 10** | Phase 6, Phase 9 | - | Enhanced evaluation & validation (audio-specific) |
| **Phase 11** | Phase 6 | Phase 8 | Enhanced session management (basic already in Phase 6) |
| **Phase 12** | Phase 11 | Phase 14 (can start after Phase 6) | Vector store (Qdrant setup moved to Phase 1) |
| **Phase 13** | Phase 12 | - | RAG & question generation |
| **Phase 14** | Phase 6 (basic) | Phase 12, Phase 13 | Dashboard (can start after basic sessions) |
| **Phase 15** | Phase 13, Phase 14 | - | Multi-agent & production |

### Key Parallelization Opportunities:
- **Phase 8 (Audio)** and **Phase 11 (Enhanced Session)** can run in parallel
- **Phase 14 (Dashboard)** can start after Phase 6 (only needs basic session data)
- **Phase 12-13** can overlap with **Phase 14** development

## Implementation Strategy

**Approach**: Start with a bare minimum working product, then progressively enhance and optimize.

**Principles**:
- Each phase delivers a testable, working feature
- Phases build on previous work
- Testing and validation at each step
- Incremental complexity addition

---

## Phase 1: Project Setup & Infrastructure Foundation
**Goal**: Establish project structure and development environment

**Dependencies**: None (starting point)

**Tasks**:
- Install and verify prerequisites (Python 3.11+, Node.js 18+, Docker Desktop)
- Create project directory structure:
  ```
  backend/
    src/
      api/
      agents/
      database/
      services/
      storage/
      shared/
    tests/
  frontend/
    src/
      app/
      components/
      lib/
  data/
    users/
  cache/
  ```
- Initialize backend with `uv init` in backend folder
- **Create and configure `pyproject.toml`**:
  - Set up project metadata (name, version, description, Python version)
  - Add initial dependencies needed for Phase 1:
    - `python-dotenv` (for loading environment variables)
  - Configure project structure and build settings
- **Run `uv sync` to create virtual environment and install dependencies**
- Initialize frontend with `npx create-next-app@latest frontend`
- Create `.gitignore` file
- Create `.env.example` files for backend and frontend
- Create `README.md` with setup instructions
- Set up Supabase account (free tier) or configure local PostgreSQL
- **Set up Qdrant locally via Docker Desktop**:
  - Pull Qdrant Docker image
  - Create Docker Compose file for Qdrant
  - Start Qdrant container
  - Verify Qdrant connection and health
  - Document Qdrant connection configuration
- Create local data directories: `./data/users/`
- Create cache directories: `./cache/llm_cache/`, `./cache/embeddings/`, `./cache/transcriptions/`
- Configure environment variables (.env files)
- Basic project documentation structure

**Testing**:
- Verify all prerequisites installed correctly
- Verify project structure created
- Verify `pyproject.toml` is properly configured
- Verify virtual environment created and dependencies installed (`uv sync`)
- Verify environment variables load correctly
- Verify directories created with correct permissions
- **Windows-specific**: Test path handling with pathlib, verify file permissions
- **Qdrant**: Verify Docker container running, test connection to Qdrant instance

**Deliverable**: Project structure ready, environment configured, Qdrant infrastructure ready, can run basic backend and frontend servers

---

## Phase 2: Backend Foundation - API & Database
**Goal**: Set up FastAPI backend with database schema and basic endpoints

**Dependencies**: Phase 1

**Tasks**:
- **Update `pyproject.toml` with Phase 2 dependencies**:
  - `fastapi` (web framework)
  - `uvicorn[standard]` (ASGI server)
  - `pydantic` (data validation)
  - `pydantic-settings` (settings management)
  - `supabase` (Supabase client)
  - `python-dotenv` (if not already added in Phase 1)
- **Run `uv sync` to install new dependencies**
- Create FastAPI application structure (`backend/src/main.py`)
- Set up Supabase client integration
- Create database schema in Supabase:
  - `users` table (extends Supabase Auth)
  - `interview_sessions` table
  - `questions` table
  - `answers` table
  - `evaluations` table
- Create database models/schemas (Pydantic models)
- Implement database CRUD operations
- Create basic API routes:
  - Health check endpoint (`GET /health`)
  - Database connection test endpoint
- Set up logging infrastructure
- Set up error handling middleware
- Create database migration scripts (if using migrations)

**Testing**:
- Unit tests for database models
- Integration tests for database CRUD operations
- API endpoint tests (health check)
- Database schema validation tests

**Deliverable**: Working FastAPI backend with database connection and basic endpoints

---

## Phase 3: Authentication & Frontend Foundation
**Goal**: Implement authentication and basic frontend structure

**Dependencies**: Phase 2

**Tasks**:
- **Update `pyproject.toml` with Phase 3 dependencies**:
  - `python-jose[cryptography]` (JWT handling)
  - `passlib[bcrypt]` (password hashing)
  - `python-multipart` (form data handling for FastAPI)
- **Run `uv sync` to install new dependencies**
- Implement Supabase Auth integration in backend
- Create authentication middleware for protected routes
- Implement JWT validation
- Create authentication API endpoints:
  - Sign up
  - Sign in
  - Sign out
  - Get current user
- **User Settings & API Key Management**:
  - Create `user_settings` table in Supabase:
    - `user_id` (foreign key to users)
    - `openai_api_key` (encrypted)
    - `tavily_api_key` (encrypted)
    - `updated_at` timestamp
  - Create user settings API endpoints:
    - `GET /api/settings` - Get user settings
    - `PUT /api/settings` - Update user settings (API keys)
  - Implement API key validation:
    - Validate OpenAI API key format and test connection
    - Validate Tavily API key format and test connection
    - Handle invalid/expired keys gracefully
  - Create User Settings page component:
    - API key input fields (masked display)
    - API key validation feedback
    - Save/update functionality
    - Error handling for invalid keys
- Set up Next.js project structure
- Configure Supabase client in frontend
- Create basic routing:
  - Home page
  - Login page
  - Dashboard page (placeholder)
  - Interview page (placeholder)
  - **Settings page** (new)
- Implement authentication flow in frontend:
  - Sign up form
  - Sign in form
  - Protected route wrapper
  - User session management
- Create basic UI layout components
- Set up frontend state management (Context API or Zustand)

**Testing**:
- Authentication flow tests (sign up, sign in, sign out)
- JWT validation tests
- Protected route access tests
- **API key management tests**:
  - API key storage and retrieval
  - API key validation (valid/invalid keys)
  - API key encryption/decryption
  - Error handling for invalid keys
- Frontend component tests (login forms, settings page)
- End-to-end authentication flow test
- **Windows-specific**: Test file permissions for settings storage

**Deliverable**: Working authentication system with user settings page for API key management, basic frontend structure

---

## Phase 4: Basic Question Generation (Static)
**Goal**: Implement static question generation by technology/difficulty

**Dependencies**: Phase 3

**Tasks**:
- Create question database/static data structure
- Implement question selection logic (by technology, difficulty)
- Create question generation API endpoint:
  - `POST /api/questions/generate`
  - Accepts: position, technology, difficulty
  - Returns: question text
- Create frontend question display component
- Implement question selection UI (left panel with position/technology/difficulty)
- Save questions to database (questions table)
- Link questions to interview sessions

**Testing**:
- Unit tests for question selection logic
- API endpoint tests for question generation
- Frontend component tests (question display)
- Integration tests (question saved to database correctly)

**Deliverable**: Users can select position/technology/difficulty and receive a question

---

## Phase 5: Text Answer Input & File Storage
**Goal**: Implement text answer input and local file storage

**Dependencies**: Phase 4

**Tasks**:
- Create file storage utility module (`backend/src/storage/file_storage.py`)
- Implement Windows path handling with pathlib
- Create text answer saving function:
  - Save to `./data/users/{userId}/text/{timestamp}.txt`
  - Use ISO format timestamps
- Create answer API endpoint:
  - `POST /api/answers`
  - Accepts: question_id, answer_text, user_id
  - Saves to filesystem and database
- Create frontend answer input component:
  - Text area for answer input
  - Submit button
- Link answer submission to API
- Display saved answer confirmation

**Testing**:
- File storage tests (verify files saved correctly)
- **Windows-specific path handling tests**:
  - Test pathlib with Windows paths (backslashes, drive letters)
  - Test file permissions on Windows
  - Test long path handling (Windows 260 char limit considerations)
  - Test special character handling in paths
- API endpoint tests (answer submission)
- Frontend component tests (answer input)
- Integration tests (answer saved to both filesystem and database)

**Deliverable**: Users can input text answers that are saved to local filesystem and database

---

## Phase 6: Basic Evaluation Agent + Basic Structured Feedback + Basic Session Tracking
**Goal**: Implement simple evaluation agent with 4-metric scoring, basic structured feedback format, and basic session management

**Dependencies**: Phase 5

**Tasks**:
- **Update `pyproject.toml` with Phase 6 dependencies**:
  - `langchain` (LLM framework)
  - `langchain-openai` (OpenAI integration)
  - `langgraph` (agent orchestration)
  - `langsmith` (optional, for observability)
- **Run `uv sync` to install new dependencies**
- **Evaluation Agent**:
  - Create evaluation agent module (`backend/src/agents/evaluation_agent.py`)
  - Set up LangGraph for evaluation agent
  - Implement basic evaluation prompt with 4 metrics:
    - Confidence
    - Completeness
    - Technical depth
    - Communication
  - Create evaluation API endpoint:
    - `POST /api/evaluations`
    - Accepts: answer_id, question_id
    - Returns: scores and feedback
  - Integrate OpenAI API for evaluation (use user's API key from settings)
  - Save evaluation results to database
- **Basic Structured Feedback Format**:
  - Implement structured feedback response structure:
    - Strengths (list of positive points)
    - Weaknesses (list of areas for improvement)
    - Suggestions (list of actionable recommendations)
  - Update evaluation prompt to generate structured feedback
  - Update evaluation response model to include structured fields
- **Basic Session Management**:
  - Implement basic session state tracking:
    - Track current question index
    - Track answered questions
    - Track session progress (questions answered / total questions)
  - Create session API endpoints:
    - `POST /api/sessions` - Create new session
    - `GET /api/sessions/{session_id}` - Get session state
    - `PUT /api/sessions/{session_id}` - Update session state
  - Link questions and answers to sessions
  - Save session state to database
- **Frontend Components**:
  - Create feedback display component:
    - Show scores for each metric
    - Display structured feedback (strengths, weaknesses, suggestions)
    - Visual score breakdown
  - Create basic session progress indicator
  - Connect evaluation to answer submission flow

**Testing**:
- Unit tests for evaluation agent logic
- API endpoint tests (evaluation, sessions)
- Evaluation scoring tests (verify all 4 metrics calculated)
- Structured feedback format validation tests
- Session state management tests
- Frontend component tests (feedback display, session progress)
- Integration tests (complete evaluation flow with session tracking)
- **Windows-specific**: Test session persistence on Windows filesystem

**Deliverable**: Users receive evaluation scores with structured feedback, and basic session tracking is implemented

---

## Phase 7: Caching & Guardrails Implementation
**Goal**: Implement LLM response caching and input validation guardrails

**Dependencies**: Phase 6

**Tasks**:
- **Update `pyproject.toml` with Phase 7 dependencies**:
  - `langchain-community` (for SQLite cache and other community integrations)
  - `guardrails-ai` (for input/output validation)
- **Run `uv sync` to install new dependencies**
- **Caching Implementation**:
  - Create caching utility module (`backend/src/shared/caching.py`)
  - Implement SQLite cache for LLM responses
  - Set up cache directory: `./cache/llm_cache.db`
  - Integrate caching into evaluation agent:
    - Cache evaluation results for identical answer/question pairs
    - Check cache before API call
    - Store results in cache after API call
  - Implement cache key generation (hash of question + answer)
  - Add cache statistics tracking (hit/miss rates)
  - Create cache management utilities (clear cache, view stats)
  - **Create cache monitoring endpoint**:
    - `GET /api/cache/stats` - Get cache statistics (hit/miss rates, cache size, entries count)
    - Return cache performance metrics
    - Optional: Simple cache stats UI component (admin/viewer)
- **Guardrails Implementation**:
  - Create guardrails utility module (`backend/src/shared/guardrails.py`)
  - Set up Guardrails AI integration
  - Implement basic input validation guards:
    - PII protection (email, phone, SSN, credit card)
    - Profanity filtering
    - Basic topic validation
  - Integrate guardrails into answer submission flow:
    - Validate input before saving
    - Log validation failures
    - Reject invalid inputs with error messages
  - Create guardrails configuration
  - Add error handling for validation failures

**Testing**:
- Cache storage and retrieval tests
- Cache hit/miss rate validation
- Performance tests (verify caching reduces API calls)
- Guardrails validation tests (PII detection, profanity filtering, topic validation)
- Error handling tests (invalid input rejection)
- Integration tests (caching and guardrails in answer flow)

**Deliverable**: Evaluation agent uses caching to reduce costs, and user answers are validated for security and quality

---

## Phase 8: Audio Recording & Storage
**Goal**: Implement audio recording and file storage

**Dependencies**: Phase 5

**Tasks**:
- Create audio recording React component
- Implement browser MediaRecorder API integration
- Add audio recording controls (start, stop, pause, resume)
- Create audio file saving function:
  - Save to `./data/users/{userId}/audio/{timestamp}.mp3`
  - Use ISO format timestamps
- Update answer API to handle audio files:
  - Accept audio file uploads
  - Save audio files to filesystem
  - Store file path in database
- Create audio playback component
- Display audio controls in interview UI
- Add audio format validation

**Testing**:
- Audio recording tests (start, stop, save)
- File storage tests (audio files saved correctly)
- Audio playback tests
- File format validation tests
- Integration tests (audio answer submission)

**Deliverable**: Users can record audio answers that are saved to local filesystem

---

## Phase 9: Audio Transcription Integration
**Goal**: Integrate OpenAI Whisper API for audio transcription

**Dependencies**: Phase 8

**Tasks**:
- **Update `pyproject.toml` with Phase 9 dependencies**:
  - `openai` (for Whisper API, if not already added)
- **Run `uv sync` to install new dependencies**
- Create transcription service module (`backend/src/services/transcription_service.py`)
- Integrate OpenAI Whisper API
- Implement transcription API endpoint:
  - `POST /api/transcriptions`
  - Accepts: audio_file_path or audio_file
  - Returns: transcribed text
- Add transcription caching:
  - Cache directory: `./cache/transcriptions/`
  - Hash-based cache keys using audio file content
- Update answer flow to transcribe audio:
  - Transcribe audio after recording
  - Display transcribed text alongside audio
  - Save transcription to database
- Add transcription error handling
- Implement transcription quality validation

**Testing**:
- Transcription API integration tests
- Transcription accuracy tests
- Transcription caching tests
- Error handling tests (invalid audio, API failures)
- Integration tests (audio → transcription → answer flow)

**Deliverable**: Audio answers are automatically transcribed and displayed to users

---

## Phase 10: Enhanced Evaluation & Guardrails
**Goal**: Enhance evaluation with output validation and transcription-specific guardrails

**Dependencies**: Phase 6, Phase 9

**Tasks**:
- **Output Validation Guardrails**:
  - Implement feedback structure validation:
    - Ensure structured feedback format is correct
    - Validate all required fields present (strengths, weaknesses, suggestions)
    - Validate feedback doesn't contain sensitive information (PII)
    - Validate feedback quality (not empty, meaningful content)
  - Add output validation to evaluation agent
  - Implement error handling for invalid feedback structures
- **Transcription Validation Guardrails**:
  - Validate transcribed text for PII:
    - Email addresses
    - Phone numbers
    - SSN patterns
    - Credit card numbers
  - Profanity filtering on transcriptions
  - Content length validation (min/max length checks)
  - Transcription quality checks (detect low-quality transcriptions)
- **Enhanced Evaluation Scoring**:
  - Enhance evaluation scoring with context (use session history)
  - Improve scoring accuracy with better prompts
  - Add confidence scores to evaluations
- **Frontend Enhancements**:
  - Enhanced structured feedback display:
    - Better visual organization of strengths, weaknesses, suggestions
    - Improved score breakdown visualization
    - Show validation status indicators
  - Display transcription validation warnings if applicable

**Testing**:
- Output validation guardrails tests (structure validation, PII detection in feedback)
- Transcription validation tests (PII detection, profanity filtering, length validation)
- Enhanced evaluation scoring tests
- Error handling tests (invalid feedback structures)
- Frontend component tests (enhanced feedback display with validation indicators)
- Integration tests (complete flow with validation)

**Deliverable**: Users receive validated structured feedback with enhanced transcription and output validation

---

## Phase 11: Enhanced Session Management
**Goal**: Implement enhanced session features including navigation, resume, and persistence

**Dependencies**: Phase 6 (basic session tracking already implemented)

**Tasks**:
- **Question Navigation**:
  - Add Previous/Next question navigation buttons
  - Implement question navigation state management
  - Add navigation history tracking
  - Prevent navigation to unanswered questions (optional)
- **Session Resume Functionality**:
  - Implement session resume from saved state
  - Load session state on page refresh
  - Restore question-answer history
  - Restore evaluation results
  - Handle session expiration/cleanup
- **Enhanced Session Persistence**:
  - Auto-save session state periodically
  - Save session state on navigation
  - Save session state on answer submission
  - Implement session state recovery on errors
- **Interview Progress Tracking**:
  - Enhanced interview progress indicator
  - Show detailed progress (questions answered, evaluations completed)
  - Track time spent per question
  - Track overall session duration
- **Session Completion Flow**:
  - Implement session completion detection
  - Allow completion even if questions are unanswered
  - Automatically create empty answers for unanswered questions
  - Automatically create 0-score evaluations for unanswered questions:
    - All scores set to 0.0
    - Appropriate weaknesses and suggestions
  - Calculate average scores including 0 scores from unanswered questions
  - Generate session summary
  - Create professional session completion modal component:
    - Replace browser alert with styled modal
    - Display session information (technology, difficulty, position, duration)
    - Show statistics cards (total questions, answered, evaluated)
    - Display average scores with progress bars and color coding
    - Show overall performance and completion rate
    - Professional UI with gradient header and smooth transitions
  - Save final session state
  - Redirect to results/dashboard on completion

**Testing**:
- Navigation tests (Previous/Next buttons, navigation state)
- Session resume tests (load saved state, restore history)
- Session persistence tests (auto-save, recovery)
- Progress tracking tests
- Session completion flow tests:
  - Complete session with all questions answered
  - Complete session without answering all questions
  - Verify empty answers are created for unanswered questions
  - Verify 0-score evaluations are created for unanswered questions
  - Verify average scores include 0 scores
  - Verify session completion modal displays correctly:
    - Modal appears with professional styling
    - Session information displays correctly
    - Statistics cards show correct values
    - Average scores display with progress bars and color coding
    - Overall performance calculation is correct
    - Modal closes and redirects to dashboard
- Integration tests (complete interview session with resume capability)
- **Windows-specific**: Test session persistence on Windows filesystem

**Deliverable**: Users can navigate through questions, resume sessions, track detailed interview progress, and complete sessions even without answering all questions (unanswered questions receive 0-score evaluations). Session completion displays a professional modal with visual statistics, color-coded progress bars, and overall performance summary.

---

## Phase 12: Vector Store & Embeddings
**Goal**: Implement embedding generation and storage (Qdrant already set up in Phase 1)

**Dependencies**: Phase 11

**Tasks**:
- **Update `pyproject.toml` with Phase 12 dependencies**:
  - `qdrant-client` (Qdrant Python client)
  - `langchain-qdrant` (LangChain Qdrant integration)
- **Run `uv sync` to install new dependencies**
- **Qdrant Connection** (Qdrant Docker already set up in Phase 1):
  - Create Qdrant connection module (`backend/src/database/qdrant_client.py`)
  - Verify Qdrant connection and health
  - Test connection to existing Qdrant instance
- **Embedding Configuration**:
  - Configure embedding model (OpenAI text-embedding-3-small)
  - Set up embedding caching (CacheBackedEmbeddings with LocalFileStore)
  - Configure cache directory: `./cache/embeddings/`
- **Embedding Generation**:
  - Implement embedding generation for Q&A pairs
  - Create embedding storage function:
    - Generate embeddings for questions and answers
    - Store in Qdrant with metadata (user_id, session_id, question_id, answer_id, etc.)
  - Implement chunking strategy (hybrid chunking: 400-1000 chars)
- **Batch Processing for Existing Data**:
  - Create batch processing service for existing interview history:
    - Process all existing Q&A pairs from database
    - Generate embeddings in batches
    - Store embeddings in Qdrant with progress tracking
  - Implement batch processing features:
    - Progress tracking (completed/total, percentage)
    - Error handling and resume capability (continue from last successful batch)
    - User feedback during processing (progress updates)
    - Batch size configuration
    - Rate limiting to avoid API overload
  - Create batch processing API endpoint:
    - `POST /api/embeddings/batch` - Start batch processing
    - `GET /api/embeddings/batch/status` - Get batch processing status
  - Add batch processing UI (optional admin interface)

**Testing**:
- Vector store connection tests (verify connection to Phase 1 Qdrant instance)
- Embedding generation tests
- Embedding storage tests
- Embedding cache tests
- Chunking strategy validation
- **Batch processing tests**:
  - Batch processing with progress tracking
  - Error handling and resume capability
  - Large dataset processing
  - Rate limiting validation
- Integration tests (complete embedding generation and storage flow)

**Deliverable**: Q&A pairs are stored as vector embeddings in Qdrant, with batch processing capability for existing data

---

## Phase 13: RAG & Question Generation Agent
**Goal**: Implement RAG for personalized feedback and context-aware question generation

**Dependencies**: Phase 12

**Tasks**:
- **Update `pyproject.toml` with Phase 13 dependencies**:
  - `tavily-python` (Tavily API client for research)
  - `langchain-community` (for RAG evaluators, if not already added)
- **Run `uv sync` to install new dependencies**
- **RAG Implementation**:
  - Create RAG service module (`backend/src/services/rag_service.py`)
  - Implement similarity search in Qdrant:
    - Search user's past interview answers
    - Retrieve relevant context
  - Create RAG agent for personalized feedback:
    - Use retrieved context in feedback generation
    - Incorporate past performance patterns
  - Integrate RAG into evaluation agent:
    - Retrieve relevant past answers before evaluation
    - Use context to personalize feedback
  - Implement factuality guardrails for RAG responses:
    - LlmRagEvaluator for hallucination detection
    - Ensure feedback is grounded in actual history
  - Update frontend to show personalized feedback indicators
- **Question Generation Agent**:
  - Create question generation agent module (`backend/src/agents/question_generation_agent.py`)
  - Integrate Tavily API for interview question research
  - Implement LangGraph workflow for question generation:
    - Research phase (Tavily)
    - Context retrieval (RAG from past interviews)
    - Question generation phase
  - Add question generation caching:
    - Cache Tavily API responses
    - Cache generated questions
  - Implement guardrails for question generation:
    - Input validation (topic restriction, parameter validation)
    - Output validation (question quality, relevance, difficulty match)
  - Create question generation API endpoint
  - Update frontend to use dynamic question generation
  - Integrate with interview flow

**Testing**:
- RAG retrieval accuracy tests
- Personalized feedback validation
- Factuality guardrails tests
- Tavily API integration tests
- Question generation workflow tests
- Guardrails tests (input/output validation)
- Question relevance tests
- Cache performance tests
- Integration tests (RAG and dynamic question generation in interview)

**Deliverable**: Users receive personalized feedback based on interview history and context-aware, personalized interview questions

---

## Phase 14: Dashboard & Analytics
**Goal**: Implement comprehensive dashboard with metrics, charts, and visualizations

**Dependencies**: Phase 6 (basic session data), Phase 11 (enhanced session features)
**Note**: Dashboard can start development after Phase 6 (basic session tracking), but will be enhanced with Phase 11 features

**Tasks**:
- **Backend Implementation**:
  - Create dashboard metrics database schema:
    - `dashboard_metrics` table
    - Aggregated views for performance metrics
  - Implement metrics calculation service:
    - Total interviews completed
    - Average scores over time
    - Score breakdown by metric
    - Performance trends
    - Weak areas identification
    - Most practiced technologies
    - Average session duration
  - Create dashboard API endpoints:
    - `GET /api/dashboard/metrics`
    - `GET /api/dashboard/trends`
    - `GET /api/dashboard/breakdown`
  - Implement dashboard metrics caching:
    - Cache aggregated queries
    - Cache TTL: 5-15 minutes
  - Add filtering support (date range, technology, position)
- **Frontend Implementation**:
  - Create dashboard page component
  - Integrate charting library (Recharts or Chart.js)
  - Implement chart components:
    - Pie/bar chart (interviews by technology)
    - Line chart (average scores over time)
    - Radar chart (score breakdown by metric)
    - Time series charts (performance trends)
  - Add dashboard filters:
    - Date range picker
    - Technology filter
    - Position filter
  - Implement client-side caching for dashboard data
  - Add export functionality (PDF/CSV)
  - Create empty state handling
  - Implement real-time data updates

**Testing**:
- Metrics calculation accuracy tests
- Database aggregation tests
- Dashboard caching tests
- API endpoint tests
- Chart rendering tests
- Data filtering tests
- Export functionality tests
- Performance tests (large datasets)
- Cross-browser compatibility tests

**Deliverable**: Users can view comprehensive analytics dashboard with interactive charts and metrics

---

## Phase 15: Multi-Agent System & Production Readiness
**Goal**: Implement multi-agent orchestration and production optimizations

**Dependencies**: Phase 13, Phase 14

**Tasks**:
- Implement LangGraph workflows:
  - Preparation Workflow (company research + question prep + supervisor)
  - Enhanced Evaluation Workflow (multi-metric analysis)
  - Follow-up Workflow (context-aware follow-ups)
- Create supervisor agent for workflow coordination
- Implement comprehensive caching strategy:
  - Multi-level caching architecture
  - Cache warming strategies
  - Cache monitoring and analytics
  - Cache configuration management
- Implement comprehensive guardrails system:
  - Multi-layer guardrails for all agents
  - Guardrails in all LangGraph workflows
  - Advanced security guardrails (jailbreak detection)
  - **Guardrails monitoring and logging**:
    - Log all guardrail violations (PII detection, profanity, etc.)
    - Create guardrails monitoring dashboard/endpoint:
      - `GET /api/guardrails/stats` - Get guardrails statistics
      - Track violation types and frequencies
      - Track validation success/failure rates
    - Set up alerting for critical violations
    - Create guardrails audit log
    - Monitor guardrails performance overhead
- Add advanced features:
  - Overall interview score calculation
  - End-of-session report generation
  - Session replay functionality
  - Export interview transcripts
- Implement production readiness:
  - Error handling and logging (LangSmith)
  - Rate limiting and API security
  - Performance optimization
  - **Data backup strategy**:
    - Create backup script for:
      - Database backups (Supabase data export)
      - Local filesystem backups (`./data/users/` directory)
      - Cache backups (optional, for recovery)
      - Qdrant vector store backups
    - Implement restore script for data recovery
    - Set up automated backup scheduling (daily/weekly)
    - Create backup verification and testing procedures
    - Document backup and restore procedures
    - **Windows-specific**: Test backup/restore on Windows filesystem
  - Cache and guardrails production configuration

**Testing**:
- Multi-agent coordination tests
- LangGraph workflow tests
- Comprehensive caching tests
- Guardrails integration tests
- **Guardrails monitoring tests**:
  - Guardrails statistics endpoint tests
  - Violation logging tests
  - Alerting tests for critical violations
  - Performance overhead measurement
- **Data backup and restore tests**:
  - Backup script execution tests
  - Restore script execution tests
  - Backup verification tests
  - Data integrity tests after restore
  - **Windows-specific**: Test backup/restore on Windows filesystem
- End-to-end system tests
- Load testing
- Security validation
- Performance optimization validation

**Deliverable**: Fully functional multi-agent interview assistant with production-ready features

---

## Implementation Timeline

**Estimated Duration**: 15-18 weeks (allowing for testing and iteration)

- **Phases 1-3** (Weeks 1-2): Foundation & Authentication
- **Phases 4-7** (Weeks 3-4): Core Features & Basic Enhancements
- **Phases 8-11** (Weeks 5-6): Audio & Enhanced Features
- **Phases 12-13** (Weeks 7-8): RAG & Personalization
- **Phase 14** (Weeks 9-10): Dashboard & Analytics
- **Phase 15** (Weeks 11-12): Multi-Agent & Production

## Success Criteria

Each phase should meet these criteria before moving to the next:
- ✅ All tasks completed
- ✅ All tests passing
- ✅ Feature works end-to-end
- ✅ Code reviewed and documented
- ✅ No critical bugs
- ✅ Performance acceptable for phase scope

## Notes

- **Testing First**: Write tests before or alongside implementation
- **Incremental Complexity**: Each phase adds manageable complexity
- **User Feedback**: Test with real users after Phase 6 (basic MVP with evaluation, structured feedback, and session tracking)
- **Documentation**: Update documentation after each phase
- **Refactoring**: Refactor as needed when adding new features
- **Cache & Guardrails**: These are integrated early (Phase 7) and enhanced throughout
- **Windows Compatibility**: Windows-specific testing and path handling considerations are included throughout
- **Parallel Development**: Some phases can be developed in parallel (see dependency table above)
- **API Key Management**: User settings page (Phase 3) is critical for users to provide their own API keys
- **Session Management**: Basic session tracking is in Phase 6, enhanced features in Phase 11
- **Structured Feedback**: Basic structure in Phase 6, enhanced validation in Phase 10
- **Qdrant Setup**: Infrastructure setup moved to Phase 1 for early availability
- **Dependency Management**: `pyproject.toml` is created in Phase 1 and updated in each phase as new dependencies are needed. Always run `uv sync` after updating dependencies to ensure virtual environment is up to date.

