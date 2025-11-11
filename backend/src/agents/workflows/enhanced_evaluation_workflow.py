"""Enhanced Evaluation Workflow: Multi-metric analysis with RAG context."""
from typing import TypedDict, Annotated, Optional, List, Dict, Any
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langgraph.graph.message import add_messages
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from src.services.rag_service import retrieve_relevant_history, format_rag_context
from src.shared.guardrails import get_validator
from supabase import Client
import logging
from uuid import UUID

logger = logging.getLogger(__name__)


class EvaluationScores(BaseModel):
    """Structured evaluation scores."""
    confidence_score: float = Field(ge=0.0, le=10.0)
    completeness_score: float = Field(ge=0.0, le=10.0)
    technical_depth_score: float = Field(ge=0.0, le=10.0)
    communication_score: float = Field(ge=0.0, le=10.0)
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)


class EnhancedEvaluationState(TypedDict):
    """State for enhanced evaluation workflow."""
    messages: Annotated[List[BaseMessage], add_messages]
    question_text: str
    answer_text: str
    technology: str
    difficulty: str
    position: str
    user_id: Optional[UUID]
    rag_context: Optional[str]
    session_history: Optional[List[Dict]]
    metric_analysis: Optional[Dict[str, Any]]
    final_evaluation: Optional[EvaluationScores]


def create_enhanced_evaluation_workflow(
    openai_api_key: str,
    user_id: Optional[UUID] = None,
) -> StateGraph:
    """
    Create an enhanced evaluation workflow with multi-metric analysis.
    
    Args:
        openai_api_key: OpenAI API key
        user_id: Optional user ID for RAG context
        
    Returns:
        Compiled StateGraph workflow
    """
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.3,
        api_key=openai_api_key,
    )
    parser = JsonOutputParser(pydantic_object=EvaluationScores)
    
    def retrieve_context(state: EnhancedEvaluationState) -> Dict[str, Any]:
        """Retrieve RAG context from past interviews."""
        question_text = state.get("question_text", "")
        technology = state.get("technology", "")
        difficulty = state.get("difficulty", "")
        user_id = state.get("user_id")
        
        try:
            if user_id:
                past_answers = retrieve_relevant_history(
                    user_id=user_id,
                    question_text=question_text,
                    technology=technology,
                    difficulty=difficulty,
                    openai_api_key=openai_api_key,
                    limit=5,
                )
                rag_context = format_rag_context(past_answers) if past_answers else ""
                logger.info(f"Retrieved {len(past_answers)} relevant past answers")
            else:
                rag_context = ""
            
            return {
                "rag_context": rag_context,
                "messages": [AIMessage(content=f"Context retrieved: {len(rag_context)} chars")],
            }
        except Exception as e:
            logger.error(f"Error retrieving context: {e}")
            return {
                "rag_context": "",
                "messages": [AIMessage(content=f"Context retrieval error: {str(e)}")],
            }
    
    def analyze_metrics(state: EnhancedEvaluationState) -> Dict[str, Any]:
        """Analyze each metric separately for detailed feedback."""
        question_text = state.get("question_text", "")
        answer_text = state.get("answer_text", "")
        technology = state.get("technology", "")
        difficulty = state.get("difficulty", "")
        position = state.get("position", "")
        rag_context = state.get("rag_context", "")
        session_history = state.get("session_history", [])
        
        try:
            # Build context from session history
            history_context = ""
            if session_history:
                history_context = "\n\n=== Previous Answers in This Session ===\n"
                for i, item in enumerate(session_history[-3:], 1):
                    history_context += f"\n{i}. Question: {item.get('question', 'N/A')}\n"
                    history_context += f"   Answer: {item.get('answer', 'N/A')[:200]}...\n"
                    if item.get('evaluation'):
                        eval_data = item['evaluation']
                        history_context += f"   Previous scores: Confidence={eval_data.get('confidence_score', 'N/A')}, "
                        history_context += f"Completeness={eval_data.get('completeness_score', 'N/A')}, "
                        history_context += f"Technical Depth={eval_data.get('technical_depth_score', 'N/A')}, "
                        history_context += f"Communication={eval_data.get('communication_score', 'N/A')}\n"
            
            # Multi-metric analysis prompt
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are an expert technical interviewer performing detailed multi-metric analysis.

Analyze the answer across 4 key metrics:
1. **Confidence** (0-10): How confidently and clearly the candidate presents their answer
2. **Completeness** (0-10): How well the answer addresses all aspects of the question
3. **Technical Depth** (0-10): The depth of technical knowledge and understanding demonstrated
4. **Communication** (0-10): How effectively the candidate communicates their thoughts

Provide detailed analysis for each metric, identifying specific strengths and areas for improvement.

Return a JSON object with:
- confidence_score: float (0-10)
- completeness_score: float (0-10)
- technical_depth_score: float (0-10)
- communication_score: float (0-10)
- strengths: array of strings (positive aspects)
- weaknesses: array of strings (areas needing improvement)
- suggestions: array of strings (actionable recommendations)

{format_instructions}"""),
                ("human", f"""Question: {question_text}

Technology: {technology}
Difficulty: {difficulty}
Position: {position}

{rag_context if rag_context else ""}

{history_context if history_context else ""}

Current Answer: {answer_text}

Perform detailed multi-metric analysis and return ONLY valid JSON matching the required structure."""),
            ]).partial(format_instructions=parser.get_format_instructions())
            
            chain = prompt | llm | parser
            result = chain.invoke({})
            
            evaluation = EvaluationScores(**result)
            
            logger.info("Multi-metric analysis completed")
            return {
                "metric_analysis": result,
                "final_evaluation": evaluation,
                "messages": [AIMessage(content=f"Analysis complete: Confidence={evaluation.confidence_score}, Completeness={evaluation.completeness_score}")],
            }
        except Exception as e:
            logger.error(f"Error in metric analysis: {e}", exc_info=True)
            # Return default evaluation on error
            default_eval = EvaluationScores(
                confidence_score=5.0,
                completeness_score=5.0,
                technical_depth_score=5.0,
                communication_score=5.0,
                strengths=["Analysis in progress"],
                weaknesses=["Error occurred during analysis"],
                suggestions=["Please try again"],
            )
            return {
                "metric_analysis": default_eval.model_dump(),
                "final_evaluation": default_eval,
                "messages": [AIMessage(content=f"Analysis error: {str(e)}")],
            }
    
    def validate_evaluation(state: EnhancedEvaluationState) -> Dict[str, Any]:
        """Validate the evaluation using guardrails."""
        final_evaluation = state.get("final_evaluation")
        
        try:
            if final_evaluation:
                validator = get_validator()
                validation = validator.validate_feedback_structure(
                    strengths=final_evaluation.strengths,
                    weaknesses=final_evaluation.weaknesses,
                    suggestions=final_evaluation.suggestions,
                )
                logger.info(f"Evaluation validation: {validation.get('valid', False)}")
            else:
                validation = {"valid": True}
            
            return {
                "messages": [AIMessage(content="Evaluation validated")],
            }
        except Exception as e:
            logger.warning(f"Validation error: {e}, but continuing")
            return {
                "messages": [AIMessage(content="Validation completed with warnings")],
            }
    
    # Build graph
    graph = StateGraph(EnhancedEvaluationState)
    
    graph.add_node("retrieve_context", retrieve_context)
    graph.add_node("analyze_metrics", analyze_metrics)
    graph.add_node("validate", validate_evaluation)
    
    graph.set_entry_point("retrieve_context")
    graph.add_edge("retrieve_context", "analyze_metrics")
    graph.add_edge("analyze_metrics", "validate")
    graph.add_edge("validate", END)
    
    return graph.compile()


def run_enhanced_evaluation_workflow(
    question_text: str,
    answer_text: str,
    technology: str,
    difficulty: str,
    position: str,
    user_id: Optional[UUID],
    session_history: Optional[List[Dict]] = None,
    client: Optional[Client] = None,
) -> Dict[str, Any]:
    """
    Run the enhanced evaluation workflow.
    
    Args:
        question_text: Interview question
        answer_text: Candidate answer
        technology: Technology being tested
        difficulty: Difficulty level
        position: Job position
        user_id: Optional user ID for RAG context
        session_history: Optional session history for context
        client: Optional Supabase client
        
    Returns:
        Dictionary with evaluation results
    """
    try:
        from src.services.user_settings_service import get_user_openai_api_key
        from src.database.supabase_client import get_client as get_supabase_client
        
        # Get client if not provided
        if client is None:
            client = get_supabase_client()
        
        openai_api_key = get_user_openai_api_key(user_id, client) if user_id else None
        if not openai_api_key:
            raise ValueError("OpenAI API key required for evaluation workflow")
        
        # Create workflow
        workflow = create_enhanced_evaluation_workflow(
            openai_api_key=openai_api_key,
            user_id=user_id,
        )
        
        # Initial state
        initial_state: EnhancedEvaluationState = {
            "messages": [HumanMessage(content=f"Evaluate answer for {technology} question")],
            "question_text": question_text,
            "answer_text": answer_text,
            "technology": technology,
            "difficulty": difficulty,
            "position": position,
            "user_id": user_id,
            "rag_context": None,
            "session_history": session_history or [],
            "metric_analysis": None,
            "final_evaluation": None,
        }
        
        # Run workflow
        result = workflow.invoke(initial_state)
        
        final_eval = result.get("final_evaluation")
        if final_eval:
            return {
                "success": True,
                "evaluation": final_eval.model_dump(),
                "workflow_state": result,
            }
        else:
            return {
                "success": False,
                "error": "No evaluation generated",
                "evaluation": None,
            }
    except Exception as e:
        logger.error(f"Error running enhanced evaluation workflow: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e),
            "evaluation": None,
        }

