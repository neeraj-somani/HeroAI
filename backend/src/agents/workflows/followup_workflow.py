"""Follow-up Workflow: Context-aware follow-up question generation."""
from typing import TypedDict, Annotated, Optional, List, Dict, Any
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langgraph.graph.message import add_messages
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from src.services.rag_service import retrieve_relevant_history
from src.shared.guardrails import get_validator
from supabase import Client
import logging
from uuid import UUID

logger = logging.getLogger(__name__)


class FollowUpQuestion(BaseModel):
    """Structured follow-up question."""
    question_text: str = Field(description="The follow-up question text")
    reasoning: str = Field(description="Why this follow-up question was generated")
    difficulty: str = Field(description="Difficulty level of the follow-up question")


class FollowUpState(TypedDict):
    """State for follow-up workflow."""
    messages: Annotated[List[BaseMessage], add_messages]
    original_question: str
    original_answer: str
    evaluation: Optional[Dict[str, Any]]
    technology: str
    difficulty: str
    position: str
    user_id: Optional[UUID]
    session_context: Optional[List[Dict]]
    rag_context: Optional[str]
    followup_question: Optional[str]
    followup_reasoning: Optional[str]


def create_followup_workflow(
    openai_api_key: str,
    user_id: Optional[UUID] = None,
) -> StateGraph:
    """
    Create a follow-up question generation workflow.
    
    Args:
        openai_api_key: OpenAI API key
        user_id: Optional user ID for RAG context
        
    Returns:
        Compiled StateGraph workflow
    """
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.7,
        api_key=openai_api_key,
    )
    parser = JsonOutputParser(pydantic_object=FollowUpQuestion)
    
    def analyze_context(state: FollowUpState) -> Dict[str, Any]:
        """Analyze the original answer and evaluation to determine follow-up direction."""
        original_answer = state.get("original_answer", "")
        evaluation = state.get("evaluation", {})
        technology = state.get("technology", "")
        difficulty = state.get("difficulty", "")
        
        try:
            # Analyze what areas need deeper exploration
            analysis_prompt = ChatPromptTemplate.from_messages([
                ("system", """You are an expert interviewer analyzing an answer to determine what follow-up question would be most valuable.

Consider:
1. Areas where the answer was strong (could explore deeper)
2. Areas where the answer was weak (could clarify or improve)
3. Technical concepts that could be expanded
4. Real-world application scenarios

Provide a brief analysis of what direction the follow-up should take."""),
                ("human", f"""Original Answer: {original_answer}

Evaluation Scores:
- Confidence: {evaluation.get('confidence_score', 'N/A')}
- Completeness: {evaluation.get('completeness_score', 'N/A')}
- Technical Depth: {evaluation.get('technical_depth_score', 'N/A')}
- Communication: {evaluation.get('communication_score', 'N/A')}

Weaknesses: {', '.join(evaluation.get('weaknesses', []))}

Analyze what follow-up question would be most valuable to ask."""),
            ])
            
            chain = analysis_prompt | llm
            response = chain.invoke({})
            
            analysis = response.content.strip()
            
            logger.info("Context analysis completed")
            return {
                "messages": [AIMessage(content=f"Analysis: {analysis[:200]}...")],
            }
        except Exception as e:
            logger.error(f"Error in context analysis: {e}")
            return {
                "messages": [AIMessage(content=f"Analysis error: {str(e)}")],
            }
    
    def retrieve_rag_context(state: FollowUpState) -> Dict[str, Any]:
        """Retrieve relevant context from past interviews."""
        original_question = state.get("original_question", "")
        technology = state.get("technology", "")
        difficulty = state.get("difficulty", "")
        user_id = state.get("user_id")
        
        try:
            if user_id:
                past_answers = retrieve_relevant_history(
                    user_id=user_id,
                    question_text=original_question,
                    technology=technology,
                    difficulty=difficulty,
                    openai_api_key=openai_api_key,
                    limit=3,
                )
                
                if past_answers:
                    rag_context = "\n\n=== Relevant Past Interview History ===\n"
                    for idx, item in enumerate(past_answers, 1):
                        rag_context += f"{idx}. Question: {item.get('question_text', 'N/A')}\n"
                        rag_context += f"   Answer: {item.get('answer_text', 'N/A')[:200]}...\n"
                    rag_context += "\nUse this history to avoid asking similar follow-ups."
                else:
                    rag_context = ""
            else:
                rag_context = ""
            
            logger.info(f"RAG context retrieved: {len(rag_context)} chars")
            return {
                "rag_context": rag_context,
                "messages": [AIMessage(content="RAG context retrieved")],
            }
        except Exception as e:
            logger.error(f"Error retrieving RAG context: {e}")
            return {
                "rag_context": "",
                "messages": [AIMessage(content=f"RAG context error: {str(e)}")],
            }
    
    def generate_followup(state: FollowUpState) -> Dict[str, Any]:
        """Generate context-aware follow-up question."""
        original_question = state.get("original_question", "")
        original_answer = state.get("original_answer", "")
        evaluation = state.get("evaluation", {})
        technology = state.get("technology", "")
        difficulty = state.get("difficulty", "")
        position = state.get("position", "")
        rag_context = state.get("rag_context", "")
        session_context = state.get("session_context", [])
        
        try:
            # Build session context
            session_info = ""
            if session_context:
                session_info = "\n\n=== Session Context ===\n"
                session_info += f"Total questions answered: {len(session_context)}\n"
                session_info += "Previous questions in this session:\n"
                for i, item in enumerate(session_context[-2:], 1):
                    session_info += f"{i}. {item.get('question', 'N/A')[:100]}...\n"
            
            # Follow-up generation prompt
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are an expert technical interviewer generating context-aware follow-up questions.

Your task is to generate a follow-up question that:
1. Builds on the original answer (either deepens strong areas or clarifies weak areas)
2. Is appropriate for the technology and difficulty level
3. Is different from questions already asked in the session
4. Provides additional value in assessing the candidate

Return a JSON object with:
- question_text: string (the follow-up question)
- reasoning: string (why this follow-up was chosen)
- difficulty: string (easy, medium, or hard)

{format_instructions}"""),
                ("human", f"""Original Question: {original_question}

Original Answer: {original_answer}

Evaluation:
- Confidence: {evaluation.get('confidence_score', 'N/A')}/10
- Completeness: {evaluation.get('completeness_score', 'N/A')}/10
- Technical Depth: {evaluation.get('technical_depth_score', 'N/A')}/10
- Communication: {evaluation.get('communication_score', 'N/A')}/10

Strengths: {', '.join(evaluation.get('strengths', []))}
Weaknesses: {', '.join(evaluation.get('weaknesses', []))}

Technology: {technology}
Position: {position}
Base Difficulty: {difficulty}

{rag_context if rag_context else ""}

{session_info if session_info else ""}

Generate a context-aware follow-up question that adds value to the interview.
Return ONLY valid JSON matching the required structure."""),
            ]).partial(format_instructions=parser.get_format_instructions())
            
            chain = prompt | llm | parser
            result = chain.invoke({})
            
            followup = FollowUpQuestion(**result)
            
            logger.info(f"Follow-up question generated: {followup.question_text[:50]}...")
            return {
                "followup_question": followup.question_text,
                "followup_reasoning": followup.reasoning,
                "messages": [AIMessage(content=f"Follow-up generated: {followup.question_text}")],
            }
        except Exception as e:
            logger.error(f"Error generating follow-up: {e}", exc_info=True)
            return {
                "followup_question": f"Error generating follow-up: {str(e)}",
                "followup_reasoning": "Error occurred",
                "messages": [AIMessage(content=f"Follow-up generation error: {str(e)}")],
            }
    
    # Build graph
    graph = StateGraph(FollowUpState)
    
    graph.add_node("analyze_context", analyze_context)
    graph.add_node("retrieve_rag", retrieve_rag_context)
    graph.add_node("generate_followup", generate_followup)
    
    graph.set_entry_point("analyze_context")
    graph.add_edge("analyze_context", "retrieve_rag")
    graph.add_edge("retrieve_rag", "generate_followup")
    graph.add_edge("generate_followup", END)
    
    return graph.compile()


def run_followup_workflow(
    original_question: str,
    original_answer: str,
    evaluation: Dict[str, Any],
    technology: str,
    difficulty: str,
    position: str,
    user_id: Optional[UUID],
    session_context: Optional[List[Dict]] = None,
    client: Optional[Client] = None,
) -> Dict[str, Any]:
    """
    Run the follow-up question generation workflow.
    
    Args:
        original_question: Original interview question
        original_answer: Candidate's answer
        evaluation: Evaluation results
        technology: Technology being tested
        difficulty: Difficulty level
        position: Job position
        user_id: Optional user ID for RAG context
        session_context: Optional session context
        client: Optional Supabase client
        
    Returns:
        Dictionary with follow-up question
    """
    try:
        from src.services.user_settings_service import get_user_openai_api_key
        from src.database.supabase_client import get_client as get_supabase_client
        
        # Get client if not provided
        if client is None:
            client = get_supabase_client()
        
        openai_api_key = get_user_openai_api_key(user_id, client) if user_id else None
        if not openai_api_key:
            raise ValueError("OpenAI API key required for follow-up workflow")
        
        # Create workflow
        workflow = create_followup_workflow(
            openai_api_key=openai_api_key,
            user_id=user_id,
        )
        
        # Initial state
        initial_state: FollowUpState = {
            "messages": [HumanMessage(content=f"Generate follow-up for {technology} question")],
            "original_question": original_question,
            "original_answer": original_answer,
            "evaluation": evaluation,
            "technology": technology,
            "difficulty": difficulty,
            "position": position,
            "user_id": user_id,
            "session_context": session_context or [],
            "rag_context": None,
            "followup_question": None,
            "followup_reasoning": None,
        }
        
        # Run workflow
        result = workflow.invoke(initial_state)
        
        return {
            "success": True,
            "followup_question": result.get("followup_question", ""),
            "followup_reasoning": result.get("followup_reasoning", ""),
            "workflow_state": result,
        }
    except Exception as e:
        logger.error(f"Error running follow-up workflow: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e),
            "followup_question": None,
        }

