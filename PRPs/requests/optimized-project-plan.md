# Optimized AI Interview Assistant - Local Development Plan

## Project Overview
Multi-agent AI system for interview practice with text/audio input, comprehensive evaluation, and personalized RAG-based feedback. Built with FastAPI backend, Next.js frontend, Supabase for data/auth, and LangGraph for agent orchestration. **Optimized for local Windows development.**

## Technology Stack
- **Backend**: Python, FastAPI, LangChain, LangGraph, LangSmith
- **Frontend**: Next.js, React.js
- **Database**: Supabase (cloud free tier for development) or local PostgreSQL
- **Vector Store**: Qdrant (local Docker instance)
- **Package Manager**: uv
- **Development**: Local Windows machine
- **Transcription**: OpenAI Whisper API (or AssemblyAI for better accuracy)
- **Search**: Tavily API for interview question research
- **Caching**: SQLiteCache (LLM), LocalFileStore (embeddings), InMemoryCache (optional)
- **Guardrails**: Guardrails AI (input/output validation, PII protection, factuality checking)

## Architecture Recommendations

### Storage Strategy (Local Development)
- **Audio/Text Files**: Local filesystem with organized folder structure
  - Structure: `./data/users/{userId}/audio/{timestamp}.mp3` and `./data/users/{userId}/text/{timestamp}.txt`
  - Benefits: Simple, no cloud dependencies, easy to backup, works offline
  - Windows path handling: Use `pathlib` for cross-platform compatibility
- **Vector Store**: Qdrant local Docker instance (recommended) or in-memory for initial development
  - Local Qdrant: Run via Docker Desktop on Windows for persistence
  - Docker command: `docker run -p 6333:6333 -v qdrant_storage:/qdrant/storage qdrant/qdrant`
  - In-memory: Fine for Phase 1-2, migrate to Docker Qdrant in Phase 3

### Agent Architecture
- **Evaluation Agent**: Single agent with specialized prompts for different metrics
- **Question Generation Agent**: Uses Tavily + RAG for context-aware questions
- **RAG Agent**: Personalized feedback using user's interview history
- **Supervisor Agent**: Coordinates workflows (Phase 5)

---

## Phase 1: MVP Foundation (Weeks 1-2)
**Goal**: Basic interview practice with text input and simple feedback

### Local Development Setup
- Install prerequisites: Python 3.11+, Node.js 18+, Docker Desktop (for Qdrant)
- Set up Supabase account (free tier) or configure local PostgreSQL
- Initialize FastAPI project with uv package manager
- Set up project structure (separate modules for agents, database, API routes)
- Create local data directories: `./data/users/` for file storage
- Configure environment variables (.env file) and settings management
- Basic health check endpoint

### Database Schema (Supabase)
- `users` table (extends Supabase Auth users)
- `interview_sessions` table (session_id, user_id, position, technology, difficulty, created_at)
- `questions` table (question_id, session_id, question_text, question_type, order_index)
- `answers` table (answer_id, question_id, answer_text, answer_type, file_path, created_at)
- `evaluations` table (evaluation_id, answer_id, scores_json, feedback_text, created_at)

### Authentication
- Supabase Auth integration (sign up/sign in)
- Protected API routes with JWT validation
- User settings page for API key management (OpenAI, Tavily)

### Frontend Setup
- Next.js project initialization
- Supabase client configuration
- Basic routing (home, login, dashboard, interview)
- Simple UI with left panel for position/technology/difficulty selection

### Core Features
- Text input for answers
- Save text answers to local filesystem: `./data/users/{userId}/text/{timestamp}.txt`
- Basic question generation (static questions by technology/difficulty)
- Simple evaluation agent (single agent with scoring on 4 metrics)
- Display feedback on screen
- Save all data to Supabase

### Caching Implementation
- LLM response caching for evaluation agent (SQLite cache for persistent storage)
  - Cache evaluation results for identical answer/question pairs
  - Reduce API costs and improve response times
  - Cache directory: `./cache/llm_cache.db`
- Basic caching configuration in evaluation agent
- Cache invalidation strategy for updated evaluation criteria

### Guardrails Implementation
- Input validation guardrails for user answers
  - PII protection (detect and redact sensitive information: email, phone, SSN, credit card)
  - Profanity filtering (block inappropriate content)
  - Basic topic validation (ensure answers are interview-related)
- Guardrails integration in evaluation agent workflow
- Input validation before processing user answers
- Error handling for validation failures (log and reject invalid inputs)

### Testing & Validation
- Unit tests for API endpoints (health check, authentication, question generation, evaluation)
- Integration tests for database operations (CRUD for sessions, questions, answers, evaluations)
- Frontend component tests (login, interview UI, feedback display)
- End-to-end test: Complete interview flow from login to feedback display
- File storage validation: Verify text files saved correctly to `./data/users/{userId}/text/` with proper paths
- Authentication flow testing: Sign up, sign in, JWT validation, protected route access
- API key management validation: User settings page correctly stores and retrieves API keys
- Cross-browser testing: Verify UI works on Chrome, Edge, Firefox
- Database schema validation: Verify all tables created correctly with proper relationships
- Caching tests: Verify LLM cache stores and retrieves evaluation results correctly
- Guardrails tests: Verify input validation blocks PII, profanity, and off-topic content
- Cache hit/miss rate validation: Verify caching reduces API calls

**Deliverable**: Working interview practice with text input and basic feedback running locally

---

## Phase 2: Audio Support & Enhanced Evaluation (Weeks 3-4)
**Goal**: Add audio input and improve feedback quality

### Audio Features
- Audio recording component (React)
- Save audio files to local filesystem: `./data/users/{userId}/audio/{timestamp}.mp3`
- OpenAI Whisper API integration for transcription
- Display transcribed text alongside audio playback
- Organize files with proper timestamp naming (ISO format)
- Windows file path handling with pathlib

### Enhanced Evaluation
- Detailed scoring breakdown (confidence, completeness, technical depth, communication)
- Structured feedback format (strengths, weaknesses, suggestions)
- Score storage in evaluations table

### Caching Enhancements
- Transcription result caching (cache Whisper API responses for identical audio)
  - Cache directory: `./cache/transcriptions/`
  - Hash-based cache keys using audio file content
- Enhanced LLM caching for evaluation agent
  - Cache evaluation results with context (question + answer + metrics)
  - Cache TTL management for stale results
- Cache statistics and monitoring (track cache hit rates)

### Interview Flow
- Previous/Next question navigation buttons
- Session state management
- Question-answer history tracking

### Guardrails Enhancements
- Audio transcription validation guardrails
  - Validate transcribed text for PII before storage
  - Profanity filtering on transcribed content
  - Content length validation (prevent extremely long/short answers)
- Enhanced input validation for audio answers
  - Validate transcription quality before evaluation
  - Block empty or invalid transcriptions
- Output validation for evaluation feedback
  - Ensure feedback doesn't contain sensitive information
  - Validate feedback structure (strengths, weaknesses, suggestions)

### Testing & Validation
- Audio recording tests: Verify recording starts/stops, saves to correct location
- File storage validation: Audio files saved to `./data/users/{userId}/audio/` with ISO timestamp naming
- Transcription accuracy tests: Validate Whisper API integration and transcription quality
- Windows path handling tests: Verify pathlib correctly handles Windows file paths
- Enhanced evaluation scoring tests: Validate all 4 metrics (confidence, completeness, technical depth, communication) are calculated correctly
- Structured feedback format validation: Verify feedback contains strengths, weaknesses, and suggestions
- Session state management tests: Previous/Next navigation, question history tracking
- Audio playback tests: Verify audio files can be played back correctly
- File organization validation: Verify timestamp naming and folder structure
- Error handling tests: Invalid audio formats, API failures, network issues
- Transcription caching tests: Verify identical audio files use cached transcriptions
- Guardrails validation tests: Verify transcription validation blocks PII and profanity
- Cache performance tests: Verify caching reduces API calls and improves response times

**Deliverable**: Full audio support with transcription and detailed evaluation

---

## Phase 3: RAG & Personalized Questions (Weeks 5-6)
**Goal**: Context-aware question generation and personalized feedback

### Vector Store Setup
- Set up Qdrant locally via Docker Desktop
  - Docker command: `docker run -d -p 6333:6333 -p 6334:6334 -v qdrant_storage:/qdrant/storage --name qdrant qdrant/qdrant`
  - Verify connection: `http://localhost:6333/dashboard`
- Or use in-memory Qdrant for development (data persists during session)
- Embedding model configuration (OpenAI text-embedding-3-small)
- Chunking strategy: Hybrid chunking (min: 400 chars, max: 1000 chars)
- Local Qdrant connection configuration

### RAG Implementation
- Store user interview history as embeddings
- RAG agent for personalized feedback using previous answers
- Context retrieval from user's past interviews
- Load embeddings from local Q&A pairs

### Caching for RAG & Embeddings
- Embedding caching for Q&A pairs (cache-backed embeddings)
  - Cache directory: `./cache/embeddings/`
  - Use CacheBackedEmbeddings with LocalFileStore
  - Cache embeddings by content hash to avoid duplicate API calls
  - Batch embedding operations for efficiency
- LLM response caching for RAG queries
  - Cache RAG retrieval results for similar queries
  - Cache personalized feedback generation
- Question generation caching
  - Cache Tavily API responses for similar position/technology queries
  - Cache generated questions to reduce API costs
- Cache management and cleanup
  - Implement cache size limits
  - Cache expiration policies

### Question Generation Agent
- Tavily API integration for interview question research
- Context-aware follow-up question generation
- Uses position, technology, difficulty, and previous answers
- LangGraph workflow for question generation

### Guardrails for RAG & Question Generation
- Input validation for question generation requests
  - Topic restriction (ensure questions are interview-related)
  - Validate position and technology parameters
  - Prevent malicious or off-topic question requests
- Output validation for RAG responses
  - Factuality checking for personalized feedback (LlmRagEvaluator)
  - Hallucination detection in RAG-generated content
  - Ensure feedback is grounded in user's actual interview history
- Output validation for generated questions
  - Validate question quality and relevance
  - Ensure questions match requested difficulty level
  - Topic validation (questions stay within interview domain)
- Guardrails integration in LangGraph workflows
  - Input guards before question generation
  - Output guards after RAG retrieval
  - Validation nodes in agent workflows

### Data Ingestion
- Store all Q&A pairs as vector embeddings
- Flexible architecture for adding future data sources
- Batch processing for existing interview history

### Testing & Validation
- Vector store connection tests: Verify Qdrant Docker instance connectivity and health
- Embedding generation tests: Validate embeddings created correctly for Q&A pairs
- Vector storage tests: Verify embeddings stored and retrievable from Qdrant
- RAG retrieval accuracy tests: Validate context retrieval returns relevant past interview data
- Personalized feedback validation: Verify feedback incorporates user's interview history
- Question generation relevance tests: Validate questions match position, technology, difficulty
- Tavily API integration tests: Verify API calls succeed and return relevant interview questions
- LangGraph workflow tests: Validate question generation workflow executes correctly
- Chunking strategy validation: Verify hybrid chunking (400-1000 chars) works as expected
- Batch processing tests: Validate existing interview history can be processed and embedded
- Similarity search tests: Verify vector similarity search returns relevant results
- Embedding cache tests: Verify embeddings are cached and reused for identical content
- RAG factuality tests: Verify factuality guard detects hallucinations in RAG responses
- Question generation guardrails tests: Verify topic restriction and quality validation work correctly
- Cache performance tests: Verify caching significantly reduces API calls and costs

**Deliverable**: Intelligent question generation and personalized feedback

---

## Phase 4: Dashboard & Analytics (Weeks 7-8)
**Goal**: Comprehensive metrics and progress tracking

### Dashboard Database Schema
- `dashboard_metrics` table (user_id, metric_type, metric_value, date)
- Aggregated views for performance metrics

### Metrics to Display
- Total interviews completed
- Interviews by technology (pie/bar chart)
- Average scores over time (line chart)
- Score breakdown by metric (radar chart)
- Performance trends (time series)
- Weak areas identification
- Improvement trajectory
- Most practiced technologies
- Average session duration

### Dashboard UI
- Dedicated dashboard page
- Interactive charts (Recharts or Chart.js)
- Filter by date range, technology, position
- Export reports functionality (PDF/CSV)

### Caching for Dashboard
- Dashboard metrics caching
  - Cache aggregated metrics queries (reduce database load)
  - Cache chart data for frequently accessed date ranges
  - Cache TTL: 5-15 minutes (balance freshness vs performance)
- Client-side caching for dashboard data
  - Cache dashboard data in browser for faster subsequent loads
  - Implement cache invalidation on new interview sessions

### Testing & Validation
- Metrics calculation accuracy tests: Verify all metrics (total interviews, averages, trends) calculated correctly
- Database aggregation tests: Validate SQL queries for dashboard metrics return correct data
- Chart rendering tests: Verify all chart types (pie, bar, line, radar) render correctly with data
- Data filtering tests: Validate date range, technology, and position filters work correctly
- Export functionality tests: Verify PDF and CSV exports contain correct data and format properly
- Performance tests: Validate dashboard loads quickly even with large datasets
- Empty state handling: Verify dashboard handles users with no interview history gracefully
- Real-time data updates: Validate dashboard reflects new interview sessions immediately
- Cross-browser chart compatibility: Verify charts render correctly across browsers
- Data accuracy validation: Compare dashboard metrics with raw database queries
- Dashboard caching tests: Verify metrics cache reduces database load and improves load times
- Cache invalidation tests: Verify dashboard cache updates when new data is available

**Deliverable**: Comprehensive analytics dashboard

---

## Phase 5: Multi-Agent System & Advanced Features (Weeks 9-10)
**Goal**: Full multi-agent orchestration and local production readiness

### LangGraph Workflows
- **Preparation Workflow**: Company research agent + question preparation agent + supervisor
- **Evaluation Workflow**: Enhanced evaluation agent with multi-metric analysis
- **Follow-up Workflow**: Context-aware follow-up question generation
- Supervisor agent for workflow coordination

### Comprehensive Caching Strategy
- Multi-level caching architecture
  - LLM response caching (SQLite) for all agent interactions
  - Embedding caching (LocalFileStore) for all vector operations
  - API response caching (Tavily, Whisper) with appropriate TTLs
  - Database query caching for frequently accessed data
- Cache warming strategies
  - Pre-cache common evaluation patterns
  - Pre-cache popular technology/position combinations
- Cache monitoring and analytics
  - Track cache hit/miss rates
  - Monitor cache size and performance
  - Cache cleanup and optimization utilities
- Cache configuration management
  - Environment-based cache settings (dev vs production)
  - Cache size limits and eviction policies
  - Cache persistence across application restarts

### Advanced Features
- Overall interview score calculation
- Comprehensive end-of-session report generation
- Session replay functionality
- Export interview transcripts
- Local file management utilities

### Comprehensive Guardrails System
- Multi-layer guardrails for all agents
  - Input validation guards (PII, profanity, topic restriction, jailbreak detection)
  - Output validation guards (factuality, hallucination detection, content quality)
  - Agent-specific guard configurations
- Guardrails integration in all LangGraph workflows
  - Guardrails nodes in agent state graphs
  - Validation at workflow entry and exit points
  - Error handling and fallback strategies for validation failures
- Advanced security guardrails
  - Jailbreak detection for all user inputs
  - Competitor check (optional, for enterprise use)
  - Enhanced PII detection and redaction
- Guardrails monitoring and logging
  - Track validation failures and patterns
  - Log guardrails events for security auditing
  - Alert on suspicious input patterns
- Guardrails configuration management
  - Environment-based guard configurations
  - Per-user or per-session guard customization
  - Guardrails testing and validation utilities

### Local Production Readiness
- Error handling and logging (LangSmith integration)
- Rate limiting and API security
- Performance optimization
- Local environment configuration
- Data backup strategy for local files (scripts for backing up `./data` folder)
- Documentation for local setup and running
- Windows-specific considerations (path handling, service setup if needed)
- Cache management and optimization
  - Cache cleanup scripts
  - Cache size monitoring
  - Cache performance tuning
- Guardrails production configuration
  - Production guardrails settings (strict mode)
  - Guardrails monitoring dashboard
  - Guardrails incident response procedures

### Testing & Validation
- LangGraph workflow tests: Validate all workflows (Preparation, Evaluation, Follow-up) execute correctly
- Multi-agent coordination tests: Verify supervisor agent coordinates workflows properly
- End-to-end system tests: Complete interview session with all agents working together
- Overall interview score validation: Verify score calculation logic is correct
- Report generation tests: Validate end-of-session reports contain all required information
- Session replay functionality tests: Verify users can replay past interviews correctly
- Export transcript tests: Validate interview transcripts export with correct formatting
- Error handling and logging tests: Verify errors are caught, logged to LangSmith, and handled gracefully
- Rate limiting tests: Validate API rate limits work correctly
- Performance optimization validation: Verify system handles concurrent users and large datasets
- Backup and recovery tests: Validate data backup scripts work correctly for `./data` folder
- Windows-specific tests: Verify path handling, file operations work correctly on Windows
- Load testing: Validate system performance under typical usage scenarios
- Security validation: Verify API security measures (JWT validation, input sanitization) work correctly
- Documentation validation: Verify setup and running documentation is accurate and complete
- Comprehensive caching tests: Verify all caching layers work correctly and improve performance
- Guardrails integration tests: Verify all guardrails are active and functioning in production mode
- Cache performance tests: Validate caching reduces API costs and improves response times significantly
- Guardrails security tests: Verify guardrails block malicious inputs, PII, and inappropriate content
- Cache and guardrails monitoring tests: Verify monitoring and logging systems work correctly

**Deliverable**: Fully functional multi-agent interview assistant running locally

---

## Recommendations & Optimizations

### Removed/Simplified
- ❌ **Cloud deployment**: Focus on local development setup
- ❌ **Cloud storage**: Using local filesystem (can migrate to Supabase Storage later if needed)
- ❌ **Multiple separate agents initially**: Start with single evaluation agent, expand in Phase 5
- ❌ **Company research in MVP**: Focus on role/tech/difficulty first (can add later)

### Added/Improved
- ✅ **Local filesystem storage**: Organized folder structure for Windows development
- ✅ **Local Qdrant setup**: Docker-based persistent vector store for local development
- ✅ **Structured database schema**: Clear separation of concerns
- ✅ **Phased agent development**: Build complexity gradually
- ✅ **Comprehensive metrics**: Beyond basic counts to actionable insights
- ✅ **Local development setup**: Complete instructions for Windows environment
- ✅ **File path handling**: Windows-compatible path management
- ✅ **Caching strategy**: Multi-level caching for LLM, embeddings, and API responses to reduce costs
- ✅ **Guardrails integration**: Production-safe input/output validation and security measures

### Architecture Principles
- Modular design for easy feature addition
- Flexible data source integration (prepare for future sources)
- Scalable storage and database design
- Clean separation: API routes, business logic, agents, data access
- Local-first approach with easy migration path to cloud if needed

### Alternative Considerations
- **Transcription**: Consider AssemblyAI for better accuracy and faster processing
- **Vector Store**: Can use in-memory Qdrant for development, migrate to Docker Qdrant when persistence needed
- **Database**: Use Supabase cloud (free tier) for development or local PostgreSQL via Docker
- **File Storage**: Local filesystem is fine for development; can migrate to cloud storage later if needed
- **Backup**: Implement simple backup scripts for `./data` folder

---

## Local Setup Instructions

### Prerequisites
1. Python 3.11+ installed
2. Node.js 18+ installed
3. Docker Desktop installed and running
4. Supabase account (free tier) or local PostgreSQL setup
5. API keys: OpenAI, Tavily (store in .env file)
6. Guardrails AI API key (optional, for advanced guardrails features)

### Initial Setup
1. Clone/create project directory
2. Initialize backend: `uv init` in backend folder
3. Initialize frontend: `npx create-next-app@latest frontend`
4. Set up Supabase project (cloud or local)
5. Create `./data/users/` directory structure
6. Start Qdrant: `docker run -d -p 6333:6333 -v qdrant_storage:/qdrant/storage --name qdrant qdrant/qdrant`
7. Configure .env files for both backend and frontend

---

## Success Metrics
- Phase 1: User can complete an interview session with text input locally
- Phase 2: Audio recording and transcription working smoothly on Windows
- Phase 3: Questions feel personalized and relevant
- Phase 4: Users can track their progress over time
- Phase 5: System handles complex multi-agent workflows reliably on local machine

