## Logging Rules

**Philosophy:** Logs are optimized for AI agent consumption. Include enough context for an LLM to understand and fix issues without human intervention.

### Required (MUST)

1. **Import shared logger:** `from backend.src.shared.logging import get_logger; logger = get_logger(__name__)`

2. **Use appropriate levels:** `debug` (diagnostics), `info` (operations), `warning` (recoverable), `error` (non-fatal), `exception` (in except blocks with stack traces)

3. **Use structured logging:** Always use keyword arguments, never string formatting
   ```python
   logger.info("user_created", user_id="123", role="admin")  # ✅
   logger.info(f"User {user_id} created")  # ❌ NO
   ```

4. **Descriptive event names:** Use `snake_case` that answers "what happened?"
   - Good: `database_connection_established`, `tool_execution_started`, `api_request_completed`
   - Bad: `connected`, `done`, `success`

5. **Use logger.exception() in except blocks:** Captures full stack trace automatically
   ```python
   try:
       result = await operation()
   except ValueError:
       logger.exception("operation_failed", expected="int", received=type(value).__name__)
       raise
   ```

6. **Include debugging context:** IDs (user_id, request_id, session_id), input values, expected vs actual, external responses, performance metrics (duration_ms)

### Recommended (SHOULD)

- Log entry/exit for complex operations with relevant metadata
- Log performance metrics for bottlenecks (timing, counts)
- Log state transitions (old_state, new_state)
- Log external system interactions (API calls, database queries, tool executions)
- Use `bind_context()` for request-scoped data (middleware handles this automatically)

### DO NOT

- **DO NOT log sensitive data:** No passwords, API keys, tokens (mask: `api_key[:8] + "..."`)
- **DO NOT use string formatting:** Always use structured kwargs
- **DO NOT spam logs in loops:** Log batch summaries instead
- **DO NOT silently catch exceptions:** Always log with `logger.exception()` or re-raise
- **DO NOT use vague event names:** Be specific about what happened

### Common Patterns

**Tool execution:**
```python
logger.info("tool_execution_started", tool=name, params=params)
try:
    result = await tool.execute(params)
    logger.info("tool_execution_completed", tool=name, duration_ms=duration)
except ToolError:
    logger.exception("tool_execution_failed", tool=name, retry_count=count)
    raise
```

**External API calls:**
```python
logger.info("api_call", provider="openai", endpoint="/v1/chat", status=200,
            duration_ms=1245.5, tokens={"prompt": 245, "completion": 128})
```

### Project-Specific Examples

**Interview Session Logging:**
```python
logger.info("interview_session_created", 
    session_id=session_id, 
    user_id=user_id, 
    position=position, 
    technology=technology,
    difficulty=difficulty
)

logger.info("interview_session_completed",
    session_id=session_id,
    user_id=user_id,
    total_questions=question_count,
    duration_ms=duration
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

logger.info("audio_transcription_started",
    user_id=user_id,
    audio_file_path=str(audio_path),
    provider="openai_whisper"
)

logger.info("audio_transcription_completed",
    user_id=user_id,
    audio_file_path=str(audio_path),
    transcription_length=len(transcription),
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

logger.info("vector_search_executed",
    user_id=user_id,
    query=query[:100],  # Truncate long queries
    results_count=len(results),
    duration_ms=duration
)
```

**Evaluation Agent Logging:**
```python
logger.info("evaluation_started",
    answer_id=answer_id,
    question_id=question_id,
    metrics=metrics
)

logger.info("evaluation_completed",
    answer_id=answer_id,
    scores=scores_dict,
    duration_ms=duration,
    model_used=model_name
)

logger.exception("evaluation_failed",
    answer_id=answer_id,
    error_type=type(e).__name__,
    retry_count=retry_count
)
```

**File Storage Logging:**
```python
logger.info("text_answer_saved",
    user_id=user_id,
    file_path=str(file_path),  # Always use str() for Windows compatibility
    file_size_bytes=len(answer_text),
    timestamp=timestamp
)

logger.info("file_storage_error",
    user_id=user_id,
    operation="save_text_answer",
    error=str(e),
    file_path=str(attempted_path)
)
```

**Database Operations:**
```python
logger.info("database_query_executed",
    table="interview_sessions",
    operation="select",
    user_id=user_id,
    row_count=len(results),
    duration_ms=duration
)

logger.exception("database_operation_failed",
    table="interview_sessions",
    operation="insert",
    user_id=user_id,
    error=str(e)
)
```

### Windows-Specific Considerations

- **Always use `str(pathlib.Path(...))` when logging file paths** - This ensures Windows paths are logged correctly
- **Log Windows path separators correctly** - pathlib handles this, but use str() when logging
- **Include drive letters in path logs if relevant** - Helps with debugging on Windows

Example:
```python
from pathlib import Path

file_path = Path("./data/users") / user_id / "text" / f"{timestamp}.txt"
logger.info("file_created", file_path=str(file_path))  # ✅ Correct
logger.info("file_created", file_path=file_path)  # ❌ May cause issues
```

### LangSmith Integration Notes

- **Configure LangSmith for agent tracing** - Set `LANGSMITH_API_KEY` in environment
- **Trace agent operations** - All LangGraph agent invocations should be traced
- **Correlation IDs for multi-agent workflows** - Use correlation IDs to link logs across agents

Example:
```python
from langsmith import traceable

@traceable(name="evaluation_agent")
async def evaluate_answer(answer_text: str, question_text: str):
    logger.info("evaluation_agent_invoked",
        correlation_id=correlation_id,
        answer_length=len(answer_text)
    )
    # Agent logic...
```

### Debugging

Logs include: `correlation_id` (links request logs), `source` (file:function:line), `duration_ms` (performance), `exc_type/exc_message` (errors). Use `grep "correlation_id=abc-123"` to trace requests.

For multi-agent workflows, use correlation IDs to trace across agents:
```bash
grep "correlation_id=abc-123" logs/*.log | grep -E "(evaluation|question_generation|evaluation)"
```