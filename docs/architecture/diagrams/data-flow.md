# Data Flow Diagram

## Diagram

```mermaid
flowchart TD
    subgraph "External Entities"
        User[User]
        OpenAIAPI[OpenAI API]
        TavilyAPI[Tavily API]
    end

    subgraph "Processes"
        Frontend[Frontend Process<br/>Next.js]
        AuthProcess[Authentication Process<br/>Supabase Auth]
        QuestionProcess[Question Generation Process]
        AnswerProcess[Answer Processing]
        EvalProcess[Evaluation Process]
        RAGProcess[RAG Retrieval Process]
        EmbedProcess[Embedding Generation Process]
        TransProcess[Transcription Process]
    end

    subgraph "Data Stores"
        UserDB[(User Database<br/>Supabase)]
        SessionDB[(Session Database<br/>Supabase)]
        QuestionDB[(Question Database<br/>Supabase)]
        AnswerDB[(Answer Database<br/>Supabase)]
        EvalDB[(Evaluation Database<br/>Supabase)]
        VectorDB[(Vector Store<br/>Qdrant)]
        FileStore[File Storage<br/>Local Filesystem]
        LLMCache[(LLM Cache<br/>SQLite)]
        EmbedCache[(Embedding Cache<br/>LocalFileStore)]
        TransCache[(Transcription Cache<br/>Files)]
    end

    User -->|1. Login Request| Frontend
    Frontend -->|2. Auth Request| AuthProcess
    AuthProcess -->|3. Validate Credentials| UserDB
    UserDB -->|4. User Data| AuthProcess
    AuthProcess -->|5. JWT Token| Frontend
    Frontend -->|6. Store Token| User

    User -->|7. Generate Question| Frontend
    Frontend -->|8. Question Request| QuestionProcess
    QuestionProcess -->|9. Check Cache| QuestionDB
    QuestionDB -->|10. Question Data| QuestionProcess
    alt Static Question
        QuestionProcess -->|11. Return Question| Frontend
    else Dynamic Question
        QuestionProcess -->|12. Research Request| TavilyAPI
        TavilyAPI -->|13. Research Results| QuestionProcess
        QuestionProcess -->|14. RAG Query| RAGProcess
        RAGProcess -->|15. Vector Search| VectorDB
        VectorDB -->|16. Similar Answers| RAGProcess
        RAGProcess -->|17. RAG Context| QuestionProcess
        QuestionProcess -->|18. Generate Request| OpenAIAPI
        OpenAIAPI -->|19. Generated Question| QuestionProcess
        QuestionProcess -->|20. Save Question| QuestionDB
        QuestionProcess -->|21. Return Question| Frontend
    end
    Frontend -->|22. Display Question| User

    User -->|23. Submit Answer| Frontend
    Frontend -->|24. Answer Data| AnswerProcess
    AnswerProcess -->|25. Validate Input| AnswerProcess
    AnswerProcess -->|26. Save Answer| AnswerDB
    AnswerProcess -->|27. Save File| FileStore
    AnswerDB -->|28. Answer Saved| AnswerProcess
    AnswerProcess -->|29. Trigger Evaluation| EvalProcess

    EvalProcess -->|30. RAG Query| RAGProcess
    RAGProcess -->|31. Vector Search| VectorDB
    VectorDB -->|32. Similar Answers| RAGProcess
    RAGProcess -->|33. RAG Context| EvalProcess
    EvalProcess -->|34. Check Cache| LLMCache
    alt Cache Hit
        LLMCache -->|35. Cached Evaluation| EvalProcess
    else Cache Miss
        EvalProcess -->|36. Evaluation Request| OpenAIAPI
        OpenAIAPI -->|37. Evaluation Response| EvalProcess
        EvalProcess -->|38. Store in Cache| LLMCache
    end
    EvalProcess -->|39. Save Evaluation| EvalDB
    EvalProcess -->|40. Generate Embedding| EmbedProcess
    EmbedProcess -->|41. Check Cache| EmbedCache
    alt Cache Hit
        EmbedCache -->|42. Cached Embedding| EmbedProcess
    else Cache Miss
        EmbedProcess -->|43. Embedding Request| OpenAIAPI
        OpenAIAPI -->|44. Embedding Vector| EmbedProcess
        EmbedProcess -->|45. Store in Cache| EmbedCache
    end
    EmbedProcess -->|46. Store Embedding| VectorDB
    EvalDB -->|47. Evaluation Saved| EvalProcess
    EvalProcess -->|48. Return Evaluation| Frontend
    Frontend -->|49. Display Feedback| User

    User -->|50. Record Audio| Frontend
    Frontend -->|51. Audio File| TransProcess
    TransProcess -->|52. Check Cache| TransCache
    alt Cache Hit
        TransCache -->|53. Cached Transcription| TransProcess
    else Cache Miss
        TransProcess -->|54. Transcribe Request| OpenAIAPI
        OpenAIAPI -->|55. Transcription Text| TransProcess
        TransProcess -->|56. Store in Cache| TransCache
    end
    TransProcess -->|57. Save Transcription| AnswerDB
    TransProcess -->|58. Return Transcription| Frontend
    Frontend -->|59. Display Transcription| User
```

## Data Flow Descriptions

### Authentication Flow
1. User submits login credentials
2. Frontend sends auth request to Supabase Auth
3. Auth process validates credentials against user database
4. JWT token generated and returned
5. Token stored in frontend (localStorage/sessionStorage)

### Question Generation Flow
1. User requests question generation
2. Process checks for existing questions in database
3. For dynamic questions:
   - Research via Tavily API
   - RAG retrieval from vector store
   - LLM generation with context
4. Question saved to database
5. Question returned to user

### Answer Submission Flow
1. User submits answer (text or audio)
2. Input validation (guardrails)
3. Answer saved to database and file storage
4. Evaluation triggered automatically

### Evaluation Flow
1. RAG context retrieved from vector store
2. LLM cache checked
3. If cache miss, evaluation generated via OpenAI API
4. Evaluation cached for future use
5. Embedding generated for answer (with caching)
6. Embedding stored in vector store
7. Evaluation saved to database
8. Feedback returned to user

### Audio Transcription Flow
1. User records audio
2. Audio file uploaded
3. Transcription cache checked
4. If cache miss, Whisper API called
5. Transcription cached
6. Transcription saved with answer
7. Transcription returned to user

## Data Stores

### Databases (Supabase PostgreSQL)
- **User Database**: User accounts, authentication data
- **Session Database**: Interview sessions, session state
- **Question Database**: Questions (static and generated)
- **Answer Database**: User answers (text and audio)
- **Evaluation Database**: Evaluation results, scores, feedback

### Vector Store (Qdrant)
- **Embeddings**: Question-answer pair embeddings
- **Metadata**: User ID, session ID, technology, difficulty
- **Semantic Search**: Similarity search for RAG

### File Storage (Local Filesystem)
- **Audio Files**: User-recorded audio answers
- **Text Files**: User text answers (backup)

### Caches
- **LLM Cache**: Cached LLM responses (SQLite)
- **Embedding Cache**: Cached embeddings (LocalFileStore)
- **Transcription Cache**: Cached transcriptions (files)

## Key Features

- **Data Isolation**: User data isolated via RLS
- **Caching Strategy**: Multi-level caching reduces API costs
- **RAG Integration**: Vector store used for personalized feedback
- **Error Handling**: Graceful error handling at each step
- **Security**: Authentication and validation at each process

