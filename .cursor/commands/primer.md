# Prime Context for the AI Coding Assistant (catch it up to speed on the project when starting a new conversation)

## Initial Reading Order

1. **Read `optimized-project-plan.md`** - Understand the full project scope and phases
2. **Read `CURSOR.md`** - Get development instructions and project structure
3. **Read `README.md`** (if exists) - Project overview and setup
4. **Read key backend files:**
   - `backend/src/main.py` - FastAPI application entry
   - `backend/src/api/` - API routes
   - `backend/src/agents/` - LangGraph agents
   - `backend/src/database/` - Supabase integration
   - `backend/src/services/` - Business logic
   - `backend/src/storage/` - File storage utilities
5. **Read key frontend files:**
   - `frontend/src/app/` - Next.js pages
   - `frontend/src/components/` - React components
   - `frontend/src/lib/` - Utilities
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

## What to Explain Back

After reading the files, explain:
- Project structure (backend/frontend separation)
- Project purpose and goals (interview practice assistant)
- Current phase and what's being built
- Key files and their purposes
- Important dependencies (FastAPI, Next.js, Supabase, Qdrant, LangGraph)
- Important configuration files (.env structure)
- Testing approach (phase-specific requirements)
- File storage patterns (local filesystem with Windows path handling)