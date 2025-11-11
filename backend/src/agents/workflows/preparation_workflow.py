"""Preparation Workflow: Company research + question preparation + supervisor."""
from typing import TypedDict, Annotated, Optional, List, Dict, Any
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langgraph.graph.message import add_messages
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from tavily import TavilyClient
from src.services.rag_service import retrieve_relevant_history, format_rag_context
from src.services.user_settings_service import get_user_openai_api_key, get_user_tavily_api_key
from src.shared.guardrails import get_validator
from supabase import Client
import logging
from uuid import UUID

logger = logging.getLogger(__name__)


class PreparationState(TypedDict):
    """State for preparation workflow."""
    messages: Annotated[List[BaseMessage], add_messages]
    company_name: Optional[str]
    position: str
    technology: str
    difficulty: str
    user_id: Optional[UUID]
    research_results: Optional[str]
    question_prep_results: Optional[str]
    final_question: Optional[str]
    supervisor_decision: Optional[str]


def create_preparation_workflow(
    openai_api_key: str,
    tavily_api_key: str,
    user_id: Optional[UUID] = None,
) -> StateGraph:
    """
    Create a preparation workflow for interview question generation.
    
    Args:
        openai_api_key: OpenAI API key
        tavily_api_key: Tavily API key
        user_id: Optional user ID for RAG context
        
    Returns:
        Compiled StateGraph workflow
    """
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.7,
        api_key=openai_api_key,
    )
    tavily_client = TavilyClient(api_key=tavily_api_key)
    
    def research_company(state: PreparationState) -> Dict[str, Any]:
        """Research company and position using Tavily."""
        company_name = state.get("company_name")
        position = state.get("position", "")
        technology = state.get("technology", "")
        difficulty = state.get("difficulty", "medium")
        
        try:
            # Create research query
            if company_name:
                query = f"{company_name} {position} {technology} interview questions {difficulty} level"
            else:
                query = f"{position} {technology} interview questions {difficulty} level"
            
            logger.info(f"Researching: {query}")
            
            # Search using Tavily
            response = tavily_client.search(
                query=query,
                search_depth="basic",
                max_results=5,
            )
            
            # Format research results
            research_summary = f"Research Results for {technology} ({difficulty} level, {position}):\n\n"
            if response.get("results"):
                for idx, result in enumerate(response["results"][:3], 1):
                    research_summary += f"{idx}. {result.get('title', 'N/A')}\n"
                    research_summary += f"   {result.get('content', 'N/A')[:300]}...\n"
                    if result.get('url'):
                        research_summary += f"   Source: {result.get('url')}\n"
                    research_summary += "\n"
            else:
                research_summary += f"Research query: {query}\n(No detailed results available, but question should still be relevant)"
            
            logger.info("Company research completed")
            return {
                "research_results": research_summary,
                "messages": [AIMessage(content=f"Research completed: {research_summary[:200]}...")],
            }
        except Exception as e:
            logger.error(f"Error in company research: {e}")
            return {
                "research_results": f"Research unavailable. Generate question based on standard knowledge for {technology} ({difficulty} level, {position}).",
                "messages": [AIMessage(content=f"Research encountered an error: {str(e)}")],
            }
    
    def prepare_question(state: PreparationState) -> Dict[str, Any]:
        """Prepare interview question based on research and context."""
        research_results = state.get("research_results", "")
        position = state.get("position", "")
        technology = state.get("technology", "")
        difficulty = state.get("difficulty", "medium")
        user_id = state.get("user_id")
        
        try:
            # Get RAG context if user_id provided
            rag_context = ""
            if user_id:
                try:
                    past_answers = retrieve_relevant_history(
                        user_id=user_id,
                        question_text=f"{technology} {position} interview question",
                        technology=technology,
                        difficulty=difficulty,
                        openai_api_key=openai_api_key,
                        limit=3,
                    )
                    if past_answers:
                        rag_context = format_rag_context(past_answers)
                except Exception as e:
                    logger.warning(f"Error retrieving RAG context: {e}")
            
            # Build prompt for question preparation
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are an expert technical interviewer preparing interview questions.

Your task is to prepare a high-quality interview question based on:
1. Research results from current industry knowledge
2. The candidate's past interview history (if available)
3. The specified technology, difficulty, and position

Guidelines:
- Questions should be appropriate for the specified difficulty level
- Questions should be relevant to the technology and position
- Questions should be clear, specific, and testable
- Consider the candidate's past performance to personalize difficulty
- Avoid overly generic or vague questions

Return a well-formatted interview question that is ready to use."""),
                ("human", f"""Prepare an interview question with the following specifications:

Technology: {technology}
Difficulty: {difficulty}
Position: {position}

{research_results if research_results else "No research results available."}

{rag_context if rag_context else ""}

Generate a clear, specific interview question appropriate for {difficulty} difficulty level."""),
            ])
            
            # Generate question
            chain = prompt | llm
            response = chain.invoke({})
            
            question_text = response.content.strip()
            
            logger.info(f"Question prepared: {question_text[:50]}...")
            return {
                "question_prep_results": question_text,
                "messages": [AIMessage(content=f"Question prepared: {question_text}")],
            }
        except Exception as e:
            logger.error(f"Error in question preparation: {e}")
            return {
                "question_prep_results": f"Error preparing question: {str(e)}",
                "messages": [AIMessage(content=f"Question preparation failed: {str(e)}")],
            }
    
    def supervisor_review(state: PreparationState) -> Dict[str, Any]:
        """Supervisor reviews and approves the prepared question."""
        question_prep = state.get("question_prep_results", "")
        research_results = state.get("research_results", "")
        position = state.get("position", "")
        technology = state.get("technology", "")
        difficulty = state.get("difficulty", "medium")
        
        try:
            # Supervisor prompt
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are a supervisor reviewing interview question preparation.

Your task is to:
1. Review the prepared question for quality and relevance
2. Ensure it matches the specified difficulty, technology, and position
3. Approve or request improvements

Return your decision: "APPROVED" or "NEEDS_REVISION" with feedback."""),
                ("human", f"""Review the following prepared question:

Technology: {technology}
Difficulty: {difficulty}
Position: {position}

Research Context:
{research_results[:500] if research_results else "No research context"}

Prepared Question:
{question_prep}

Review this question and decide if it should be APPROVED or NEEDS_REVISION.
If APPROVED, return "APPROVED" and the final question.
If NEEDS_REVISION, return "NEEDS_REVISION" with specific feedback."""),
            ])
            
            chain = prompt | llm
            response = chain.invoke({})
            
            decision_text = response.content.strip()
            
            # Simple decision parsing
            if "APPROVED" in decision_text.upper():
                # Extract the final question if provided
                final_question = question_prep
                if "question:" in decision_text.lower():
                    parts = decision_text.split("question:", 1)
                    if len(parts) > 1:
                        final_question = parts[1].strip()
                
                logger.info("Supervisor approved question")
                return {
                    "supervisor_decision": "APPROVED",
                    "final_question": final_question,
                    "messages": [AIMessage(content=f"Supervisor approved: {final_question}")],
                }
            else:
                logger.info("Supervisor requested revision")
                return {
                    "supervisor_decision": "NEEDS_REVISION",
                    "messages": [AIMessage(content=f"Supervisor feedback: {decision_text}")],
                }
        except Exception as e:
            logger.error(f"Error in supervisor review: {e}")
            # Default to approved on error
            return {
                "supervisor_decision": "APPROVED",
                "final_question": question_prep,
                "messages": [AIMessage(content=f"Supervisor review encountered error, defaulting to approved")],
            }
    
    def should_continue(state: PreparationState) -> str:
        """Determine if workflow should continue or end."""
        decision = state.get("supervisor_decision", "")
        if decision == "APPROVED":
            return END
        elif decision == "NEEDS_REVISION":
            # Could loop back to question preparation, but for simplicity, we'll end
            return END
        else:
            # If no decision yet, continue
            if state.get("final_question"):
                return END
            return "supervisor"
    
    # Build graph
    graph = StateGraph(PreparationState)
    
    graph.add_node("research", research_company)
    graph.add_node("prepare_question", prepare_question)
    graph.add_node("supervisor", supervisor_review)
    
    graph.set_entry_point("research")
    graph.add_edge("research", "prepare_question")
    graph.add_edge("prepare_question", "supervisor")
    graph.add_conditional_edges("supervisor", should_continue, {
        END: END,
        "supervisor": "supervisor",  # Could loop, but we'll end for now
    })
    
    return graph.compile()


def run_preparation_workflow(
    position: str,
    technology: str,
    difficulty: str,
    user_id: Optional[UUID],
    company_name: Optional[str] = None,
    client: Optional[Client] = None,
) -> Dict[str, Any]:
    """
    Run the preparation workflow.
    
    Args:
        position: Job position
        technology: Technology to test
        difficulty: Difficulty level
        user_id: Optional user ID for RAG context
        company_name: Optional company name for research
        client: Optional Supabase client
        
    Returns:
        Dictionary with final question and workflow results
    """
    try:
        from src.database.supabase_client import get_client as get_supabase_client
        
        # Get client if not provided
        if client is None:
            client = get_supabase_client()
        
        # Get API keys
        openai_api_key = get_user_openai_api_key(user_id, client) if user_id else None
        tavily_api_key = get_user_tavily_api_key(user_id, client) if user_id else None
        
        if not openai_api_key or not tavily_api_key:
            raise ValueError("API keys required for preparation workflow")
        
        # Create workflow
        workflow = create_preparation_workflow(
            openai_api_key=openai_api_key,
            tavily_api_key=tavily_api_key,
            user_id=user_id,
        )
        
        # Initial state
        initial_state: PreparationState = {
            "messages": [HumanMessage(content=f"Prepare interview question for {position} {technology} {difficulty}")],
            "company_name": company_name,
            "position": position,
            "technology": technology,
            "difficulty": difficulty,
            "user_id": user_id,
            "research_results": None,
            "question_prep_results": None,
            "final_question": None,
            "supervisor_decision": None,
        }
        
        # Run workflow
        result = workflow.invoke(initial_state)
        
        return {
            "success": True,
            "question": result.get("final_question") or result.get("question_prep_results", ""),
            "research_results": result.get("research_results", ""),
            "workflow_state": result,
        }
    except Exception as e:
        logger.error(f"Error running preparation workflow: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e),
            "question": None,
        }

