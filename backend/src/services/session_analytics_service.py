"""Session analytics service for overall scores, reports, and replay."""
from typing import Dict, Any, Optional, List
from uuid import UUID
from datetime import datetime, timedelta
from supabase import Client
from src.database.supabase_client import get_client
from src.database.crud import CRUDOperations
import logging

logger = logging.getLogger(__name__)


def calculate_overall_interview_score(session_id: UUID, client: Optional[Client] = None) -> Dict[str, Any]:
    """
    Calculate overall interview score for a session.
    
    Args:
        session_id: Session UUID
        client: Optional Supabase client
        
    Returns:
        Dictionary with overall score and breakdown
    """
    try:
        crud = CRUDOperations(client=client) if client else CRUDOperations()
        
        # Get session state
        session_state = crud.get_session_state(session_id)
        
        # Get all evaluations
        evaluations = []
        for q_data in session_state.get("questions", []):
            evaluation = q_data.get("evaluation")
            if evaluation:
                evaluations.append(evaluation)
        
        if not evaluations:
            return {
                "overall_score": 0.0,
                "confidence_avg": 0.0,
                "completeness_avg": 0.0,
                "technical_depth_avg": 0.0,
                "communication_avg": 0.0,
                "total_evaluations": 0,
            }
        
        # Calculate averages
        confidence_scores = [e.get("confidence_score", 0.0) for e in evaluations]
        completeness_scores = [e.get("completeness_score", 0.0) for e in evaluations]
        technical_depth_scores = [e.get("technical_depth_score", 0.0) for e in evaluations]
        communication_scores = [e.get("communication_score", 0.0) for e in evaluations]
        
        confidence_avg = sum(confidence_scores) / len(confidence_scores)
        completeness_avg = sum(completeness_scores) / len(completeness_scores)
        technical_depth_avg = sum(technical_depth_scores) / len(technical_depth_scores)
        communication_avg = sum(communication_scores) / len(communication_scores)
        
        # Overall score is average of all metrics
        overall_score = (confidence_avg + completeness_avg + technical_depth_avg + communication_avg) / 4.0
        
        return {
            "overall_score": round(overall_score, 2),
            "confidence_avg": round(confidence_avg, 2),
            "completeness_avg": round(completeness_avg, 2),
            "technical_depth_avg": round(technical_depth_avg, 2),
            "communication_avg": round(communication_avg, 2),
            "total_evaluations": len(evaluations),
            "score_breakdown": {
                "confidence": {
                    "average": round(confidence_avg, 2),
                    "min": round(min(confidence_scores), 2),
                    "max": round(max(confidence_scores), 2),
                },
                "completeness": {
                    "average": round(completeness_avg, 2),
                    "min": round(min(completeness_scores), 2),
                    "max": round(max(completeness_scores), 2),
                },
                "technical_depth": {
                    "average": round(technical_depth_avg, 2),
                    "min": round(min(technical_depth_scores), 2),
                    "max": round(max(technical_depth_scores), 2),
                },
                "communication": {
                    "average": round(communication_avg, 2),
                    "min": round(min(communication_scores), 2),
                    "max": round(max(communication_scores), 2),
                },
            },
        }
    except Exception as e:
        logger.error(f"Error calculating overall score: {e}", exc_info=True)
        return {
            "overall_score": 0.0,
            "error": str(e),
        }


def generate_session_report(session_id: UUID, client: Optional[Client] = None) -> Dict[str, Any]:
    """
    Generate comprehensive end-of-session report.
    
    Args:
        session_id: Session UUID
        client: Optional Supabase client
        
    Returns:
        Dictionary with comprehensive session report
    """
    try:
        crud = CRUDOperations(client=client) if client else CRUDOperations()
        
        # Get session
        session = crud.get_session(session_id)
        
        # Get session state
        session_state = crud.get_session_state(session_id)
        
        # Calculate overall score
        overall_score_data = calculate_overall_interview_score(session_id, client)
        
        # Calculate duration
        duration_seconds = None
        if session.created_at and session.updated_at:
            if isinstance(session.created_at, str):
                created = datetime.fromisoformat(session.created_at.replace('Z', '+00:00'))
            else:
                created = session.created_at
            if isinstance(session.updated_at, str):
                updated = datetime.fromisoformat(session.updated_at.replace('Z', '+00:00'))
            else:
                updated = session.updated_at
            duration_seconds = (updated - created).total_seconds()
        
        # Analyze questions and answers
        questions_data = session_state.get("questions", [])
        answered_count = sum(1 for q in questions_data if q.get("answer"))
        evaluated_count = sum(1 for q in questions_data if q.get("evaluation"))
        
        # Identify strengths and weaknesses across all evaluations
        all_strengths = []
        all_weaknesses = []
        all_suggestions = []
        
        for q_data in questions_data:
            evaluation = q_data.get("evaluation")
            if evaluation:
                all_strengths.extend(evaluation.get("strengths", []))
                all_weaknesses.extend(evaluation.get("weaknesses", []))
                all_suggestions.extend(evaluation.get("suggestions", []))
        
        # Get most common themes
        from collections import Counter
        strength_themes = Counter([s.lower()[:50] for s in all_strengths]).most_common(3)
        weakness_themes = Counter([w.lower()[:50] for w in all_weaknesses]).most_common(3)
        
        report = {
            "session_id": str(session_id),
            "session_info": {
                "position": session.position,
                "technology": session.technology,
                "difficulty": session.difficulty,
                "status": session.status,
                "created_at": session.created_at.isoformat() if hasattr(session.created_at, 'isoformat') else str(session.created_at),
                "updated_at": session.updated_at.isoformat() if hasattr(session.updated_at, 'isoformat') else str(session.updated_at),
                "duration_seconds": round(duration_seconds, 2) if duration_seconds else None,
                "duration_minutes": round(duration_seconds / 60, 2) if duration_seconds else None,
            },
            "overall_performance": overall_score_data,
            "statistics": {
                "total_questions": len(questions_data),
                "answered_questions": answered_count,
                "evaluated_questions": evaluated_count,
                "completion_rate": round((answered_count / len(questions_data) * 100) if questions_data else 0, 2),
            },
            "key_insights": {
                "top_strengths": [s[0] for s in strength_themes],
                "top_weaknesses": [w[0] for w in weakness_themes],
                "common_suggestions": list(set(all_suggestions[:5])),  # Top 5 unique suggestions
            },
            "detailed_breakdown": {
                "questions": [
                    {
                        "question_id": str(q_data.get("question", {}).get("id", "")),
                        "question_text": q_data.get("question", {}).get("question_text", ""),
                        "answered": bool(q_data.get("answer")),
                        "evaluated": bool(q_data.get("evaluation")),
                        "scores": q_data.get("evaluation", {}).get("confidence_score") if q_data.get("evaluation") else None,
                    }
                    for q_data in questions_data
                ],
            },
        }
        
        return report
    except Exception as e:
        logger.error(f"Error generating session report: {e}", exc_info=True)
        return {
            "error": str(e),
            "session_id": str(session_id),
        }


def get_session_replay(session_id: UUID, client: Optional[Client] = None) -> Dict[str, Any]:
    """
    Get session replay data for reconstructing the interview.
    
    Args:
        session_id: Session UUID
        client: Optional Supabase client
        
    Returns:
        Dictionary with session replay data
    """
    try:
        crud = CRUDOperations(client=client) if client else CRUDOperations()
        
        # Get session
        session = crud.get_session(session_id)
        
        # Get session state
        session_state = crud.get_session_state(session_id)
        
        # Build replay timeline
        replay_data = {
            "session_id": str(session_id),
            "session_info": {
                "position": session.position,
                "technology": session.technology,
                "difficulty": session.difficulty,
                "created_at": session.created_at.isoformat() if hasattr(session.created_at, 'isoformat') else str(session.created_at),
            },
            "timeline": [],
        }
        
        questions_data = session_state.get("questions", [])
        for idx, q_data in enumerate(questions_data, 1):
            question = q_data.get("question", {})
            answer = q_data.get("answer", {})
            evaluation = q_data.get("evaluation", {})
            
            timeline_item = {
                "step": idx,
                "question": {
                    "id": str(question.get("id", "")),
                    "text": question.get("question_text", ""),
                    "technology": question.get("technology", ""),
                    "difficulty": question.get("difficulty", ""),
                    "created_at": question.get("created_at", ""),
                },
                "answer": {
                    "id": str(answer.get("id", "")) if answer else None,
                    "text": answer.get("answer_text", "") if answer else None,
                    "created_at": answer.get("created_at", "") if answer else None,
                } if answer else None,
                "evaluation": {
                    "id": str(evaluation.get("id", "")) if evaluation else None,
                    "confidence_score": evaluation.get("confidence_score") if evaluation else None,
                    "completeness_score": evaluation.get("completeness_score") if evaluation else None,
                    "technical_depth_score": evaluation.get("technical_depth_score") if evaluation else None,
                    "communication_score": evaluation.get("communication_score") if evaluation else None,
                    "strengths": evaluation.get("strengths", []) if evaluation else [],
                    "weaknesses": evaluation.get("weaknesses", []) if evaluation else [],
                    "suggestions": evaluation.get("suggestions", []) if evaluation else [],
                    "created_at": evaluation.get("created_at", "") if evaluation else None,
                } if evaluation else None,
            }
            
            replay_data["timeline"].append(timeline_item)
        
        return replay_data
    except Exception as e:
        logger.error(f"Error getting session replay: {e}", exc_info=True)
        return {
            "error": str(e),
            "session_id": str(session_id),
        }


def export_session_transcript(session_id: UUID, format: str = "text", client: Optional[Client] = None) -> str:
    """
    Export session transcript in specified format.
    
    Args:
        session_id: Session UUID
        format: Export format ("text", "markdown", "json")
        client: Optional Supabase client
        
    Returns:
        Exported transcript as string
    """
    try:
        replay_data = get_session_replay(session_id, client)
        
        if format == "text":
            transcript = f"Interview Session Transcript\n"
            transcript += f"Session ID: {replay_data['session_id']}\n"
            transcript += f"Position: {replay_data['session_info']['position']}\n"
            transcript += f"Technology: {replay_data['session_info']['technology']}\n"
            transcript += f"Difficulty: {replay_data['session_info']['difficulty']}\n"
            transcript += f"Date: {replay_data['session_info']['created_at']}\n"
            transcript += f"\n{'='*60}\n\n"
            
            for item in replay_data.get("timeline", []):
                transcript += f"Question {item['step']}:\n"
                transcript += f"{item['question']['text']}\n\n"
                
                if item.get("answer"):
                    transcript += f"Answer:\n{item['answer']['text']}\n\n"
                else:
                    transcript += "Answer: (Not answered)\n\n"
                
                if item.get("evaluation"):
                    eval_data = item["evaluation"]
                    transcript += f"Evaluation:\n"
                    transcript += f"  Confidence: {eval_data.get('confidence_score', 'N/A')}/10\n"
                    transcript += f"  Completeness: {eval_data.get('completeness_score', 'N/A')}/10\n"
                    transcript += f"  Technical Depth: {eval_data.get('technical_depth_score', 'N/A')}/10\n"
                    transcript += f"  Communication: {eval_data.get('communication_score', 'N/A')}/10\n"
                    transcript += f"  Strengths: {', '.join(eval_data.get('strengths', []))}\n"
                    transcript += f"  Weaknesses: {', '.join(eval_data.get('weaknesses', []))}\n"
                    transcript += f"  Suggestions: {', '.join(eval_data.get('suggestions', []))}\n\n"
                else:
                    transcript += "Evaluation: (Not evaluated)\n\n"
                
                transcript += f"{'-'*60}\n\n"
            
            return transcript
        
        elif format == "markdown":
            transcript = f"# Interview Session Transcript\n\n"
            transcript += f"**Session ID:** {replay_data['session_id']}\n"
            transcript += f"**Position:** {replay_data['session_info']['position']}\n"
            transcript += f"**Technology:** {replay_data['session_info']['technology']}\n"
            transcript += f"**Difficulty:** {replay_data['session_info']['difficulty']}\n"
            transcript += f"**Date:** {replay_data['session_info']['created_at']}\n\n"
            
            for item in replay_data.get("timeline", []):
                transcript += f"## Question {item['step']}\n\n"
                transcript += f"{item['question']['text']}\n\n"
                
                if item.get("answer"):
                    transcript += f"### Answer\n\n{item['answer']['text']}\n\n"
                else:
                    transcript += f"### Answer\n\n*(Not answered)*\n\n"
                
                if item.get("evaluation"):
                    eval_data = item["evaluation"]
                    transcript += f"### Evaluation\n\n"
                    transcript += f"- **Confidence:** {eval_data.get('confidence_score', 'N/A')}/10\n"
                    transcript += f"- **Completeness:** {eval_data.get('completeness_score', 'N/A')}/10\n"
                    transcript += f"- **Technical Depth:** {eval_data.get('technical_depth_score', 'N/A')}/10\n"
                    transcript += f"- **Communication:** {eval_data.get('communication_score', 'N/A')}/10\n"
                    transcript += f"- **Strengths:** {', '.join(eval_data.get('strengths', []))}\n"
                    transcript += f"- **Weaknesses:** {', '.join(eval_data.get('weaknesses', []))}\n"
                    transcript += f"- **Suggestions:** {', '.join(eval_data.get('suggestions', []))}\n\n"
                else:
                    transcript += f"### Evaluation\n\n*(Not evaluated)*\n\n"
                
                transcript += "---\n\n"
            
            return transcript
        
        elif format == "json":
            import json
            return json.dumps(replay_data, indent=2, default=str)
        
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    except Exception as e:
        logger.error(f"Error exporting transcript: {e}", exc_info=True)
        return f"Error exporting transcript: {str(e)}"

