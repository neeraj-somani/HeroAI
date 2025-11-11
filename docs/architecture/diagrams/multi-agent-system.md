# Multi-Agent System Architecture

## Diagram

```mermaid
graph TB
    subgraph "Supervisor Agent"
        Supervisor[Supervisor Agent<br/>LangGraph StateGraph]
        StateManager[State Manager<br/>Workflow State]
    end

    subgraph "Preparation Workflow"
        PrepStart[Start Node]
        PrepResearch[Tavily Research Node]
        PrepQuestion[Question Prep Node]
        PrepSupervisor[Supervisor Review Node]
        PrepEnd[End Node]
    end

    subgraph "Enhanced Evaluation Workflow"
        EvalStart[Start Node]
        EvalRAG[RAG Retrieval Node]
        EvalAnalysis[Multi-Metric Analysis Node]
        EvalValidation[Validation Node]
        EvalEnd[End Node]
    end

    subgraph "Follow-up Workflow"
        FollowupStart[Start Node]
        FollowupContext[Context Analysis Node]
        FollowupRAG[RAG Retrieval Node]
        FollowupGenerate[Question Generation Node]
        FollowupEnd[End Node]
    end

    subgraph "External Services"
        Tavily[Tavily API]
        OpenAI[OpenAI API]
        Qdrant[Qdrant Vector Store]
        Cache[LLM Cache]
    end

    Supervisor -->|Orchestrates| PrepStart
    PrepStart -->|Research Phase| PrepResearch
    PrepResearch -->|API Call| Tavily
    Tavily -->|Research Results| PrepResearch
    PrepResearch -->|Research Data| PrepQuestion
    PrepQuestion -->|LLM Call| OpenAI
    OpenAI -->|Question Text| PrepQuestion
    PrepQuestion -->|Question| PrepSupervisor
    PrepSupervisor -->|Review| StateManager
    StateManager -->|Approved| PrepEnd
    PrepEnd -->|Question| Supervisor

    Supervisor -->|Orchestrates| EvalStart
    EvalStart -->|Retrieval Phase| EvalRAG
    EvalRAG -->|Vector Search| Qdrant
    Qdrant -->|Similar Answers| EvalRAG
    EvalRAG -->|RAG Context| EvalAnalysis
    EvalAnalysis -->|Check Cache| Cache
    alt Cache Hit
        Cache -->|Cached Result| EvalAnalysis
    else Cache Miss
        EvalAnalysis -->|LLM Call| OpenAI
        OpenAI -->|Evaluation| EvalAnalysis
        EvalAnalysis -->|Store| Cache
    end
    EvalAnalysis -->|Evaluation| EvalValidation
    EvalValidation -->|Validate Structure| EvalValidation
    EvalValidation -->|Validated| EvalEnd
    EvalEnd -->|Evaluation| Supervisor

    Supervisor -->|Orchestrates| FollowupStart
    FollowupStart -->|Analysis Phase| FollowupContext
    FollowupContext -->|Analyze Answer| FollowupContext
    FollowupContext -->|Context| FollowupRAG
    FollowupRAG -->|Vector Search| Qdrant
    Qdrant -->|Similar Questions| FollowupRAG
    FollowupRAG -->|RAG Context| FollowupGenerate
    FollowupGenerate -->|LLM Call| OpenAI
    OpenAI -->|Follow-up Question| FollowupGenerate
    FollowupGenerate -->|Question| FollowupEnd
    FollowupEnd -->|Question| Supervisor

    StateManager -->|Manages| Supervisor
    Supervisor -->|Coordinates| StateManager

    style Supervisor fill:#ffd93d
    style PrepResearch fill:#61dafb
    style PrepQuestion fill:#61dafb
    style EvalRAG fill:#009688
    style EvalAnalysis fill:#009688
    style FollowupRAG fill:#ff6b6b
    style FollowupGenerate fill:#ff6b6b
    style Tavily fill:#ff6b6b
    style OpenAI fill:#10a37f
    style Qdrant fill:#00a8ff
```

## Workflow Descriptions

### Supervisor Agent

**Purpose**: Coordinates all AI workflows using LangGraph StateGraph

**Responsibilities**:
- Workflow orchestration
- State management
- Error handling
- API key management
- Client connection management

**State Management**:
- Workflow state (preparation, evaluation, follow-up)
- Current node
- Error states
- Results

### Preparation Workflow

**Purpose**: Generate context-aware interview questions

**Flow**:
1. **Start Node**: Initialize workflow
2. **Tavily Research Node**: Research topic using Tavily API
   - Input: Position, technology, difficulty
   - Output: Research results
3. **Question Prep Node**: Prepare question using research
   - Input: Research results, RAG context
   - Output: Question text
4. **Supervisor Review Node**: Review and approve question
   - Input: Question text
   - Output: Approved question
5. **End Node**: Return question

**Features**:
- Tavily research for current industry knowledge
- RAG context for personalization
- Supervisor review for quality

### Enhanced Evaluation Workflow

**Purpose**: Evaluate answers with personalized feedback

**Flow**:
1. **Start Node**: Initialize workflow
2. **RAG Retrieval Node**: Retrieve similar past answers
   - Input: Current answer, question
   - Output: RAG context (similar past answers)
3. **Multi-Metric Analysis Node**: Analyze answer with 4 metrics
   - Input: Answer, question, RAG context
   - Output: Evaluation (scores, feedback)
   - Cache: Check LLM cache before API call
4. **Validation Node**: Validate evaluation structure
   - Input: Evaluation response
   - Output: Validated evaluation
5. **End Node**: Return evaluation

**Features**:
- RAG context for personalization
- 4-metric scoring (Confidence, Completeness, Technical Depth, Communication)
- Structured feedback (Strengths, Weaknesses, Suggestions)
- LLM caching for cost reduction
- Output validation for quality

### Follow-up Workflow

**Purpose**: Generate context-aware follow-up questions

**Flow**:
1. **Start Node**: Initialize workflow
2. **Context Analysis Node**: Analyze original answer and evaluation
   - Input: Answer, evaluation
   - Output: Context analysis
3. **RAG Retrieval Node**: Retrieve similar past questions
   - Input: Context analysis
   - Output: RAG context (similar past questions)
4. **Question Generation Node**: Generate follow-up question
   - Input: Context analysis, RAG context
   - Output: Follow-up question
5. **End Node**: Return question

**Features**:
- Context-aware question generation
- RAG to avoid duplicate questions
- Personalized difficulty
- Session context integration

## State Management

### Workflow State

```python
class WorkflowState(TypedDict):
    # Common
    user_id: str
    session_id: str
    current_node: str
    error: Optional[str]
    
    # Preparation Workflow
    position: Optional[str]
    technology: Optional[str]
    difficulty: Optional[str]
    research_results: Optional[str]
    question: Optional[str]
    
    # Evaluation Workflow
    answer_id: Optional[str]
    question_id: Optional[str]
    rag_context: Optional[str]
    evaluation: Optional[dict]
    
    # Follow-up Workflow
    original_answer: Optional[str]
    evaluation_context: Optional[str]
    followup_question: Optional[str]
```

### State Transitions

- **Preparation**: Start → Research → Prep → Review → End
- **Evaluation**: Start → RAG → Analysis → Validation → End
- **Follow-up**: Start → Context → RAG → Generate → End

## Key Features

- **LangGraph StateGraph**: State-based workflow orchestration
- **Multi-Agent Coordination**: Supervisor coordinates all workflows
- **RAG Integration**: Vector store used in all workflows
- **Caching**: LLM cache integrated in evaluation workflow
- **Error Handling**: Graceful error handling at each node
- **Validation**: Output validation in evaluation workflow

