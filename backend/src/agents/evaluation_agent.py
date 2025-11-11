"""Evaluation agent for assessing interview answers."""
from typing import TypedDict, Optional
from uuid import UUID
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from src.shared.caching import (
    setup_llm_cache,
    get_cache,
    generate_cache_key,
    record_cache_hit,
    record_cache_miss,
    record_cache_set,
)
from src.shared.guardrails import get_validator, GuardrailsValidationError
import logging

logger = logging.getLogger(__name__)

# Initialize cache on module load
_cache_initialized = False
if not _cache_initialized:
    setup_llm_cache()
    _cache_initialized = True


class EvaluationScores(BaseModel):
    """Structured evaluation scores."""
    confidence_score: float = Field(ge=0.0, le=10.0, description="Confidence score (0-10)")
    completeness_score: float = Field(ge=0.0, le=10.0, description="Completeness score (0-10)")
    technical_depth_score: float = Field(ge=0.0, le=10.0, description="Technical depth score (0-10)")
    communication_score: float = Field(ge=0.0, le=10.0, description="Communication score (0-10)")
    strengths: list[str] = Field(default_factory=list, description="List of strengths")
    weaknesses: list[str] = Field(default_factory=list, description="List of weaknesses")
    suggestions: list[str] = Field(default_factory=list, description="List of suggestions")


class EvaluationAgent:
    """Agent for evaluating interview answers."""
    
    def __init__(self, openai_api_key: str):
        """
        Initialize evaluation agent.
        
        Args:
            openai_api_key: OpenAI API key for the user
        """
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.3,
            api_key=openai_api_key,
        )
        self.parser = JsonOutputParser(pydantic_object=EvaluationScores)
        
        # Get the JSON schema format instructions
        format_instructions = self.parser.get_format_instructions()
        
        # Evaluation prompt template (will be enhanced with history if provided)
        self.base_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert technical interviewer evaluating a candidate's answer to an interview question.

Your task is to evaluate the answer based on 4 key metrics (each scored 0-10):
1. **Confidence** (confidence_score): How confidently and clearly the candidate presents their answer
2. **Completeness** (completeness_score): How well the answer addresses all aspects of the question
3. **Technical Depth** (technical_depth_score): The depth of technical knowledge and understanding demonstrated
4. **Communication** (communication_score): How effectively the candidate communicates their thoughts

You must return a JSON object with the following exact structure:
- confidence_score: float (0-10)
- completeness_score: float (0-10)
- technical_depth_score: float (0-10)
- communication_score: float (0-10)
- strengths: array of strings (positive aspects of the answer)
- weaknesses: array of strings (areas that need improvement)
- suggestions: array of strings (actionable recommendations for improvement)

Be constructive and specific in your feedback. Focus on helping the candidate improve.

IMPORTANT: Return ONLY valid JSON. Do not include any markdown formatting, code blocks, or explanatory text. The response must be parseable JSON.

{format_instructions}"""),
        ]).partial(format_instructions=self.parser.get_format_instructions())
    
    def evaluate(
        self,
        question_text: str,
        answer_text: str,
        technology: str,
        difficulty: str,
        position: str,
        session_history: Optional[list[dict]] = None,
        rag_context: Optional[str] = None,
    ) -> EvaluationScores:
        """
        Evaluate an answer to an interview question.
        
        Uses caching to avoid redundant API calls for identical question/answer pairs.
        Can use session history and RAG context for personalized evaluation.
        
        Args:
            question_text: The interview question
            answer_text: The candidate's answer
            technology: Technology being tested
            difficulty: Difficulty level
            position: Job position
            session_history: Optional list of previous Q&A pairs for context
            rag_context: Optional RAG context from past interview history for personalized feedback
            
        Returns:
            Evaluation scores and feedback
        """
        try:
            # Generate cache key for this evaluation request
            cache_key = generate_cache_key(question_text, answer_text, technology, difficulty, position)
            logger.debug(f"Cache key for evaluation: {cache_key[:16]}...")
            
            # Check cache first (LangChain's cache is automatically checked by the LLM)
            # The cache is checked automatically when we invoke the chain
            # We'll track cache hits/misses manually by checking if we get a cached response
            
            # Build prompt with optional session history and RAG context
            context_parts = []
            
            # Add RAG context (past interview history) if available
            if rag_context:
                context_parts.append(rag_context)
            
            # Add session history if available
            if session_history and len(session_history) > 0:
                # Include context from previous answers
                history_context = "\n\n=== Previous Answers in This Session ===\n"
                for i, item in enumerate(session_history[-3:], 1):  # Last 3 answers
                    history_context += f"\n{i}. Question: {item.get('question', 'N/A')}\n"
                    history_context += f"   Answer: {item.get('answer', 'N/A')[:200]}...\n"
                    if item.get('evaluation'):
                        eval_data = item['evaluation']
                        history_context += f"   Previous scores: Confidence={eval_data.get('confidence_score', 'N/A')}, "
                        history_context += f"Completeness={eval_data.get('completeness_score', 'N/A')}, "
                        history_context += f"Technical Depth={eval_data.get('technical_depth_score', 'N/A')}, "
                        history_context += f"Communication={eval_data.get('communication_score', 'N/A')}\n"
                context_parts.append(history_context)
            
            # Build the human message
            context_section = "\n".join(context_parts) if context_parts else ""
            
            if context_section:
                human_message = f"""Question: {question_text}

Technology: {technology}
Difficulty: {difficulty}
Position: {position}

{context_section}

Current Answer: {answer_text}

Evaluate this answer considering the candidate's performance history. Provide personalized feedback that references patterns in their past answers when relevant. Return ONLY valid JSON matching the required structure."""
            else:
                human_message = f"""Question: {question_text}

Technology: {technology}
Difficulty: {difficulty}
Position: {position}

Answer: {answer_text}

Evaluate this answer and return ONLY valid JSON matching the required structure."""
            
            # Create the chain
            prompt = self.base_prompt + [("human", human_message)]
            chain = prompt | self.llm
            
            # Run evaluation (cache is checked automatically)
            response = chain.invoke({})
            
            # Note: TrackingSQLiteCache automatically tracks hits/misses
            # The cache lookup happens automatically in the chain.invoke() call
            # Cache hits and misses are tracked by the TrackingSQLiteCache wrapper
            
            # Log the raw response for debugging
            logger.debug(f"Raw LLM response: {response.content}")
            
            # Clean up the response (remove markdown code blocks if present)
            content = response.content.strip()
            if content.startswith("```json"):
                content = content[7:]  # Remove ```json
            elif content.startswith("```"):
                content = content[3:]  # Remove ```
            if content.endswith("```"):
                content = content[:-3]  # Remove closing ```
            content = content.strip()
            
            # Parse the JSON response
            try:
                result = self.parser.parse(content)
            except Exception as parse_error:
                logger.error(f"JSON parsing error: {parse_error}")
                logger.error(f"Cleaned response content: {content}")
                raise ValueError(f"Failed to parse evaluation response: {str(parse_error)}")
            
            # Validate and return as EvaluationScores
            evaluation = EvaluationScores(**result)
            
            # Validate feedback structure using guardrails
            try:
                validator = get_validator()
                feedback_validation = validator.validate_feedback_structure(
                    strengths=evaluation.strengths,
                    weaknesses=evaluation.weaknesses,
                    suggestions=evaluation.suggestions,
                )
                if not feedback_validation.get("valid", True):
                    logger.warning(f"Feedback validation warnings: {feedback_validation.get('violations', [])}")
            except GuardrailsValidationError as e:
                logger.warning(f"Feedback validation failed: {e}, but continuing with evaluation")
            except Exception as e:
                logger.warning(f"Error during feedback validation: {e}, but continuing with evaluation")
            
            logger.info(
                f"Evaluation completed - Confidence: {evaluation.confidence_score}, "
                f"Completeness: {evaluation.completeness_score}, "
                f"Technical Depth: {evaluation.technical_depth_score}, "
                f"Communication: {evaluation.communication_score}"
            )
            
            return evaluation
            
        except ValueError:
            # Re-raise ValueError as-is
            raise
        except Exception as e:
            logger.error(f"Error evaluating answer: {e}", exc_info=True)
            raise ValueError(f"Failed to evaluate answer: {str(e)}")

