"""Question generation agent with Tavily research and RAG context."""
from typing import Optional, Dict, List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from tavily import TavilyClient
from src.services.rag_service import retrieve_relevant_history, format_rag_context
from src.services.user_settings_service import get_user_openai_api_key
from src.shared.caching import (
    setup_llm_cache,
    generate_cache_key,
)
from src.shared.guardrails import get_validator, GuardrailsValidationError
import logging
import json

logger = logging.getLogger(__name__)

# Initialize cache on module load
_cache_initialized = False
if not _cache_initialized:
    setup_llm_cache()
    _cache_initialized = True


class GeneratedQuestion(BaseModel):
    """Structured generated question."""
    question_text: str = Field(description="The interview question text")
    technology: str = Field(description="Technology being tested")
    difficulty: str = Field(description="Difficulty level (easy, medium, hard)")
    position: str = Field(description="Job position type")
    explanation: Optional[str] = Field(default=None, description="Explanation of why this question was generated")


class QuestionGenerationAgent:
    """Agent for generating context-aware interview questions."""
    
    def __init__(self, openai_api_key: str, tavily_api_key: str):
        """
        Initialize question generation agent.
        
        Args:
            openai_api_key: OpenAI API key for the user
            tavily_api_key: Tavily API key for research
        """
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.7,  # Higher temperature for creativity
            api_key=openai_api_key,
        )
        self.tavily_client = TavilyClient(api_key=tavily_api_key)
        self.parser = JsonOutputParser(pydantic_object=GeneratedQuestion)
        
        # Question generation prompt template
        self.base_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert technical interviewer generating interview questions.

Your task is to generate relevant, high-quality interview questions based on:
1. Research from current industry knowledge (via Tavily)
2. The candidate's past interview history (via RAG)
3. The specified technology, difficulty, and position

You must return a JSON object with the following exact structure:
- question_text: string (the interview question)
- technology: string (technology being tested)
- difficulty: string (easy, medium, or hard)
- position: string (job position type)
- explanation: string (optional, why this question was generated)

Guidelines:
- Questions should be appropriate for the specified difficulty level
- Questions should be relevant to the technology and position
- Use research to ensure questions are current and relevant
- Consider the candidate's past performance to personalize difficulty
- Questions should be clear, specific, and testable
- Avoid overly generic or vague questions

IMPORTANT: Return ONLY valid JSON. Do not include any markdown formatting, code blocks, or explanatory text.

{format_instructions}"""),
        ]).partial(format_instructions=self.parser.get_format_instructions())
    
    def research_topic(
        self,
        technology: str,
        position: str,
        difficulty: str,
    ) -> str:
        """
        Research topic using Tavily API.
        
        Args:
            technology: Technology to research
            position: Job position
            difficulty: Difficulty level
            
        Returns:
            Research summary string
        """
        try:
            # Create research query
            query = f"{position} {technology} interview questions {difficulty} level"
            
            logger.info(f"Researching topic: {query}")
            
            # Search using Tavily
            response = self.tavily_client.search(
                query=query,
                search_depth="basic",
                max_results=5,
            )
            
            # Format research results
            if response.get("results"):
                research_summary = f"Research Results for {technology} ({difficulty} level, {position}):\n\n"
                for idx, result in enumerate(response["results"][:3], 1):  # Top 3 results
                    research_summary += f"{idx}. {result.get('title', 'N/A')}\n"
                    research_summary += f"   {result.get('content', 'N/A')[:300]}...\n"
                    if result.get('url'):
                        research_summary += f"   Source: {result.get('url')}\n"
                    research_summary += "\n"
                
                logger.info(f"Retrieved {len(response['results'])} research results")
                return research_summary
            else:
                logger.warning("No research results found")
                return f"Research query: {query}\n(No detailed results available, but question should still be relevant to {technology} for {position} at {difficulty} level)"
                
        except Exception as e:
            logger.error(f"Error researching topic with Tavily: {e}")
            return f"Research unavailable for {technology} ({difficulty} level, {position}). Generate question based on standard knowledge."
    
    def generate_question(
        self,
        technology: str,
        difficulty: str,
        position: str,
        user_id: Optional[str] = None,
        past_answers: Optional[List[Dict]] = None,
        research_context: Optional[str] = None,
        existing_questions: Optional[List[str]] = None,
    ) -> GeneratedQuestion:
        """
        Generate an interview question using research and RAG context.
        
        Args:
            technology: Technology to test
            difficulty: Difficulty level (easy, medium, hard)
            position: Job position type
            user_id: Optional user ID for RAG context
            past_answers: Optional list of past Q&A pairs for context
            research_context: Optional pre-researched context (if None, will research)
            existing_questions: Optional list of existing question texts (normalized) to avoid duplicates
            
        Returns:
            Generated question
        """
        try:
            # Step 1: Research phase (if not provided)
            if not research_context:
                research_context = self.research_topic(technology, position, difficulty)
            
            # Step 2: RAG context (if past answers provided)
            rag_context = ""
            if past_answers:
                rag_context = format_rag_context(past_answers)
            
            # Step 3: Build prompt
            context_parts = []
            
            if research_context:
                context_parts.append(f"=== Research Context ===\n{research_context}")
            
            if rag_context:
                context_parts.append(rag_context)
            
            context_section = "\n\n".join(context_parts) if context_parts else ""
            
            # Add existing questions context to avoid duplicates
            existing_questions_section = ""
            if existing_questions:
                existing_questions_section = f"\n\nIMPORTANT: Do NOT generate any of these questions that have already been asked in this session:\n"
                for idx, existing_q in enumerate(existing_questions[:5], 1):  # Show max 5 to avoid token limit
                    existing_questions_section += f"{idx}. {existing_q}\n"
                existing_questions_section += "\nGenerate a DIFFERENT and UNIQUE question that has not been asked yet."
            
            human_message = f"""Generate an interview question with the following specifications:

Technology: {technology}
Difficulty: {difficulty}
Position: {position}

{context_section if context_section else "Generate a standard question for this technology and difficulty level."}
{existing_questions_section}

Requirements:
- Question should be appropriate for {difficulty} difficulty level
- Question should be relevant to {technology} and {position} role
- Question should be clear, specific, and testable
- If past answers are provided, consider the candidate's performance level when setting difficulty
- Question MUST be unique and different from any previously asked questions in this session

Return ONLY valid JSON matching the required structure."""
            
            # Create the chain
            prompt = self.base_prompt + [("human", human_message)]
            chain = prompt | self.llm
            
            # Generate question
            response = chain.invoke({})
            
            # Clean up the response
            content = response.content.strip()
            if content.startswith("```json"):
                content = content[7:]
            elif content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()
            
            # Parse the JSON response
            try:
                result = self.parser.parse(content)
            except Exception as parse_error:
                logger.error(f"JSON parsing error: {parse_error}")
                logger.error(f"Cleaned response content: {content}")
                raise ValueError(f"Failed to parse question generation response: {str(parse_error)}")
            
            # Validate and return
            question = GeneratedQuestion(**result)
            
            # Validate question quality using guardrails
            try:
                validator = get_validator()
                # Basic validation - ensure question is not empty and has reasonable length
                if len(question.question_text) < 10:
                    logger.warning("Generated question is too short")
                if len(question.question_text) > 500:
                    logger.warning("Generated question is very long")
            except Exception as e:
                logger.warning(f"Error during question validation: {e}, but continuing")
            
            logger.info(
                f"Generated question for {technology} ({difficulty}, {position}): "
                f"{question.question_text[:50]}..."
            )
            
            return question
            
        except ValueError:
            raise
        except Exception as e:
            logger.error(f"Error generating question: {e}", exc_info=True)
            raise ValueError(f"Failed to generate question: {str(e)}")

