"""Supervisor agent for coordinating multiple workflows."""
from typing import Dict, Any, Optional, List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from src.agents.workflows.preparation_workflow import run_preparation_workflow
from src.agents.workflows.enhanced_evaluation_workflow import run_enhanced_evaluation_workflow
from src.agents.workflows.followup_workflow import run_followup_workflow
from src.services.user_settings_service import get_user_openai_api_key, get_user_tavily_api_key
from supabase import Client
import logging
from uuid import UUID

logger = logging.getLogger(__name__)


class SupervisorAgent:
    """Supervisor agent that coordinates multiple workflows."""
    
    def __init__(self, openai_api_key: str, tavily_api_key: Optional[str] = None):
        """
        Initialize supervisor agent.
        
        Args:
            openai_api_key: OpenAI API key
            tavily_api_key: Optional Tavily API key for research workflows
        """
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.3,
            api_key=openai_api_key,
        )
        self.tavily_api_key = tavily_api_key
    
    def coordinate_preparation(
        self,
        position: str,
        technology: str,
        difficulty: str,
        user_id: Optional[UUID],
        company_name: Optional[str] = None,
        client: Optional[Client] = None,
    ) -> Dict[str, Any]:
        """
        Coordinate the preparation workflow.
        
        Args:
            position: Job position
            technology: Technology to test
            difficulty: Difficulty level
            user_id: Optional user ID
            company_name: Optional company name
            
        Returns:
            Dictionary with prepared question
        """
        try:
            if not self.tavily_api_key:
                tavily_key = get_user_tavily_api_key(user_id) if user_id else None
                if not tavily_key:
                    raise ValueError("Tavily API key required for preparation workflow")
            else:
                tavily_key = self.tavily_api_key
            
            result = run_preparation_workflow(
                position=position,
                technology=technology,
                difficulty=difficulty,
                user_id=user_id,
                company_name=company_name,
                client=client,
            )
            
            return result
        except Exception as e:
            logger.error(f"Error coordinating preparation: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "question": None,
            }
    
    def coordinate_evaluation(
        self,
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
        Coordinate the enhanced evaluation workflow.
        
        Args:
            question_text: Interview question
            answer_text: Candidate answer
            technology: Technology being tested
            difficulty: Difficulty level
            position: Job position
            user_id: Optional user ID
            session_history: Optional session history
            
        Returns:
            Dictionary with evaluation results
        """
        try:
            result = run_enhanced_evaluation_workflow(
                question_text=question_text,
                answer_text=answer_text,
                technology=technology,
                difficulty=difficulty,
                position=position,
                user_id=user_id,
                session_history=session_history,
                client=client,
            )
            
            return result
        except Exception as e:
            logger.error(f"Error coordinating evaluation: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "evaluation": None,
            }
    
    def coordinate_followup(
        self,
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
        Coordinate the follow-up question generation workflow.
        
        Args:
            original_question: Original interview question
            original_answer: Candidate's answer
            evaluation: Evaluation results
            technology: Technology being tested
            difficulty: Difficulty level
            position: Job position
            user_id: Optional user ID
            session_context: Optional session context
            
        Returns:
            Dictionary with follow-up question
        """
        try:
            result = run_followup_workflow(
                original_question=original_question,
                original_answer=original_answer,
                evaluation=evaluation,
                technology=technology,
                difficulty=difficulty,
                position=position,
                user_id=user_id,
                session_context=session_context,
                client=client,
            )
            
            return result
        except Exception as e:
            logger.error(f"Error coordinating follow-up: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "followup_question": None,
            }
    
    def decide_workflow(
        self,
        task_type: str,
        **kwargs,
    ) -> Dict[str, Any]:
        """
        Decide which workflow to use based on task type.
        
        Args:
            task_type: Type of task ("preparation", "evaluation", "followup")
            **kwargs: Additional arguments for the workflow
            
        Returns:
            Dictionary with workflow results
        """
        try:
            if task_type == "preparation":
                return self.coordinate_preparation(**kwargs)
            elif task_type == "evaluation":
                return self.coordinate_evaluation(**kwargs)
            elif task_type == "followup":
                return self.coordinate_followup(**kwargs)
            else:
                raise ValueError(f"Unknown task type: {task_type}")
        except Exception as e:
            logger.error(f"Error in workflow decision: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
            }


def get_supervisor_agent(user_id: Optional[UUID] = None, client: Optional[Client] = None) -> SupervisorAgent:
    """
    Get a supervisor agent instance for a user.
    
    Args:
        user_id: Optional user ID (if None, uses default API keys)
        client: Optional Supabase client
        
    Returns:
        SupervisorAgent instance
    """
    try:
        from src.database.supabase_client import get_client as get_supabase_client
        
        # Get client if not provided
        if client is None:
            client = get_supabase_client()
        
        openai_api_key = get_user_openai_api_key(user_id, client) if user_id else None
        tavily_api_key = get_user_tavily_api_key(user_id, client) if user_id else None
        
        if not openai_api_key:
            raise ValueError("OpenAI API key required for supervisor agent")
        
        return SupervisorAgent(
            openai_api_key=openai_api_key,
            tavily_api_key=tavily_api_key,
        )
    except Exception as e:
        logger.error(f"Error creating supervisor agent: {e}", exc_info=True)
        raise

