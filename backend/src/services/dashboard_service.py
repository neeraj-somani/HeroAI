"""Dashboard metrics calculation service."""
from uuid import UUID
from typing import Optional, Dict, List
from datetime import datetime, timedelta
from supabase import Client
from src.database.crud import CRUDOperations
import logging

logger = logging.getLogger(__name__)


class DashboardService:
    """Service for calculating dashboard metrics and analytics."""
    
    def __init__(self, client: Optional[Client] = None):
        """
        Initialize dashboard service.
        
        Args:
            client: Optional Supabase client
        """
        self.crud = CRUDOperations(client)
        self.client = client or self.crud.client
    
    def get_total_interviews(
        self,
        user_id: UUID,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        technology: Optional[str] = None,
        position: Optional[str] = None,
    ) -> int:
        """
        Get total number of interview sessions (active and completed).
        Only counts sessions that have at least one question (actual interviews).
        
        Args:
            user_id: User UUID
            start_date: Optional start date filter
            end_date: Optional end date filter
            technology: Optional technology filter
            position: Optional position filter
            
        Returns:
            Total number of interview sessions with questions
        """
        try:
            # Build base query for sessions
            session_query = self.client.table("interview_sessions").select("id").eq("user_id", str(user_id))
            
            # Apply filters
            if start_date:
                session_query = session_query.gte("created_at", start_date.isoformat())
            if end_date:
                session_query = session_query.lte("created_at", end_date.isoformat())
            if technology:
                session_query = session_query.eq("technology", technology)
            if position:
                session_query = session_query.eq("position", position)
            
            # Get all matching sessions
            sessions_result = session_query.execute()
            
            if not sessions_result.data:
                return 0
            
            session_ids = [s["id"] for s in sessions_result.data]
            
            # Count distinct sessions that have at least one question (actual interviews)
            # This ensures we only count sessions where questions were generated
            questions_result = (
                self.client.table("questions")
                .select("session_id")
                .in_("session_id", session_ids)
                .execute()
            )
            
            if questions_result.data:
                # Count unique session IDs that have questions
                unique_sessions = set(q["session_id"] for q in questions_result.data)
                return len(unique_sessions)
            
            return 0
            
        except Exception as e:
            logger.error(f"Error getting total interviews: {e}")
            return 0
    
    def get_average_scores(
        self,
        user_id: UUID,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        technology: Optional[str] = None,
        position: Optional[str] = None,
    ) -> Dict[str, float]:
        """
        Get average scores across all metrics.
        
        Args:
            user_id: User UUID
            start_date: Optional start date filter
            end_date: Optional end date filter
            technology: Optional technology filter
            position: Optional position filter
            
        Returns:
            Dictionary with average scores for each metric
        """
        try:
            # Get all evaluations for user's answers
            # First, get all user's answers
            answers_query = self.client.table("answers").select("id").eq("user_id", str(user_id))
            answers_result = answers_query.execute()
            
            if not answers_result.data:
                return {
                    "confidence": 0.0,
                    "completeness": 0.0,
                    "technical_depth": 0.0,
                    "communication": 0.0,
                }
            
            answer_ids = [a["id"] for a in answers_result.data]
            
            # Get evaluations for these answers
            eval_query = self.client.table("evaluations").select("*").in_("answer_id", answer_ids)
            
            # Apply date filter through sessions
            if start_date or end_date or technology or position:
                # Get session IDs that match filters
                session_query = self.client.table("interview_sessions").select("id").eq("user_id", str(user_id))
                if start_date:
                    session_query = session_query.gte("created_at", start_date.isoformat())
                if end_date:
                    session_query = session_query.lte("created_at", end_date.isoformat())
                if technology:
                    session_query = session_query.eq("technology", technology)
                if position:
                    session_query = session_query.eq("position", position)
                
                sessions_result = session_query.execute()
                session_ids = [s["id"] for s in sessions_result.data] if sessions_result.data else []
                
                # Get questions for these sessions
                if session_ids:
                    questions_query = self.client.table("questions").select("id").in_("session_id", session_ids)
                    questions_result = questions_query.execute()
                    question_ids = [q["id"] for q in questions_result.data] if questions_result.data else []
                    
                    # Get answers for these questions
                    if question_ids:
                        filtered_answers_query = self.client.table("answers").select("id").in_("question_id", question_ids)
                        filtered_answers_result = filtered_answers_query.execute()
                        filtered_answer_ids = [a["id"] for a in filtered_answers_result.data] if filtered_answers_result.data else []
                        eval_query = eval_query.in_("answer_id", filtered_answer_ids)
                    else:
                        return {
                            "confidence": 0.0,
                            "completeness": 0.0,
                            "technical_depth": 0.0,
                            "communication": 0.0,
                        }
                else:
                    return {
                        "confidence": 0.0,
                        "completeness": 0.0,
                        "technical_depth": 0.0,
                        "communication": 0.0,
                    }
            
            eval_result = eval_query.execute()
            
            if not eval_result.data:
                return {
                    "confidence": 0.0,
                    "completeness": 0.0,
                    "technical_depth": 0.0,
                    "communication": 0.0,
                }
            
            # Calculate averages
            total = len(eval_result.data)
            avg_confidence = sum(e["confidence_score"] for e in eval_result.data) / total
            avg_completeness = sum(e["completeness_score"] for e in eval_result.data) / total
            avg_technical_depth = sum(e["technical_depth_score"] for e in eval_result.data) / total
            avg_communication = sum(e["communication_score"] for e in eval_result.data) / total
            
            return {
                "confidence": round(avg_confidence, 2),
                "completeness": round(avg_completeness, 2),
                "technical_depth": round(avg_technical_depth, 2),
                "communication": round(avg_communication, 2),
            }
            
        except Exception as e:
            logger.error(f"Error getting average scores: {e}")
            return {
                "confidence": 0.0,
                "completeness": 0.0,
                "technical_depth": 0.0,
                "communication": 0.0,
            }
    
    def get_score_trends(
        self,
        user_id: UUID,
        days: int = 30,
        technology: Optional[str] = None,
        position: Optional[str] = None,
    ) -> List[Dict]:
        """
        Get score trends over time.
        
        Args:
            user_id: User UUID
            days: Number of days to look back
            technology: Optional technology filter
            position: Optional position filter
            
        Returns:
            List of dictionaries with date and average scores
        """
        try:
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days)
            
            # Get all sessions in date range
            session_query = self.client.table("interview_sessions").select("id, created_at").eq("user_id", str(user_id)).eq("status", "completed").gte("created_at", start_date.isoformat()).lte("created_at", end_date.isoformat())
            
            if technology:
                session_query = session_query.eq("technology", technology)
            if position:
                session_query = session_query.eq("position", position)
            
            sessions_result = session_query.execute()
            
            if not sessions_result.data:
                return []
            
            # Group by date and calculate daily averages
            daily_scores: Dict[str, List[float]] = {}
            
            for session in sessions_result.data:
                session_id = session["id"]
                session_date = session["created_at"][:10]  # Get date part
                
                # Get questions for this session
                questions_result = self.client.table("questions").select("id").eq("session_id", str(session_id)).execute()
                question_ids = [q["id"] for q in questions_result.data] if questions_result.data else []
                
                if not question_ids:
                    continue
                
                # Get answers for these questions
                answers_result = self.client.table("answers").select("id").in_("question_id", question_ids).execute()
                answer_ids = [a["id"] for a in answers_result.data] if answers_result.data else []
                
                if not answer_ids:
                    continue
                
                # Get evaluations
                eval_result = self.client.table("evaluations").select("*").in_("answer_id", answer_ids).execute()
                
                if eval_result.data:
                    for eval_data in eval_result.data:
                        if session_date not in daily_scores:
                            daily_scores[session_date] = []
                        # Average of all 4 metrics
                        avg_score = (
                            eval_data["confidence_score"] +
                            eval_data["completeness_score"] +
                            eval_data["technical_depth_score"] +
                            eval_data["communication_score"]
                        ) / 4
                        daily_scores[session_date].append(avg_score)
            
            # Calculate daily averages
            trends = []
            for date_str, scores in sorted(daily_scores.items()):
                trends.append({
                    "date": date_str,
                    "average_score": round(sum(scores) / len(scores), 2),
                })
            
            return trends
            
        except Exception as e:
            logger.error(f"Error getting score trends: {e}")
            return []
    
    def get_technology_breakdown(
        self,
        user_id: UUID,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> List[Dict]:
        """
        Get interview count and average scores by technology.
        
        Args:
            user_id: User UUID
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            List of dictionaries with technology, count, and average scores
        """
        try:
            session_query = self.client.table("interview_sessions").select("id, technology").eq("user_id", str(user_id)).eq("status", "completed")
            
            if start_date:
                session_query = session_query.gte("created_at", start_date.isoformat())
            if end_date:
                session_query = session_query.lte("created_at", end_date.isoformat())
            
            sessions_result = session_query.execute()
            
            if not sessions_result.data:
                return []
            
            # Group by technology
            tech_data: Dict[str, Dict] = {}
            
            for session in sessions_result.data:
                tech = session["technology"]
                if tech not in tech_data:
                    tech_data[tech] = {
                        "technology": tech,
                        "count": 0,
                        "scores": [],
                    }
                tech_data[tech]["count"] += 1
                
                # Get average score for this session
                session_id = session["id"]
                questions_result = self.client.table("questions").select("id").eq("session_id", str(session_id)).execute()
                question_ids = [q["id"] for q in questions_result.data] if questions_result.data else []
                
                if question_ids:
                    answers_result = self.client.table("answers").select("id").in_("question_id", question_ids).execute()
                    answer_ids = [a["id"] for a in answers_result.data] if answers_result.data else []
                    
                    if answer_ids:
                        eval_result = self.client.table("evaluations").select("*").in_("answer_id", answer_ids).execute()
                        if eval_result.data:
                            for eval_data in eval_result.data:
                                avg_score = (
                                    eval_data["confidence_score"] +
                                    eval_data["completeness_score"] +
                                    eval_data["technical_depth_score"] +
                                    eval_data["communication_score"]
                                ) / 4
                                tech_data[tech]["scores"].append(avg_score)
            
            # Format results
            breakdown = []
            for tech, data in tech_data.items():
                avg_score = sum(data["scores"]) / len(data["scores"]) if data["scores"] else 0.0
                breakdown.append({
                    "technology": tech,
                    "count": data["count"],
                    "average_score": round(avg_score, 2),
                })
            
            return sorted(breakdown, key=lambda x: x["count"], reverse=True)
            
        except Exception as e:
            logger.error(f"Error getting technology breakdown: {e}")
            return []
    
    def get_weak_areas(
        self,
        user_id: UUID,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 5,
    ) -> List[Dict]:
        """
        Identify weak areas based on lowest average scores.
        
        Args:
            user_id: User UUID
            start_date: Optional start date filter
            end_date: Optional end date filter
            limit: Maximum number of weak areas to return
            
        Returns:
            List of dictionaries with metric name and average score
        """
        try:
            avg_scores = self.get_average_scores(user_id, start_date, end_date)
            
            weak_areas = [
                {"metric": "Confidence", "score": avg_scores["confidence"]},
                {"metric": "Completeness", "score": avg_scores["completeness"]},
                {"metric": "Technical Depth", "score": avg_scores["technical_depth"]},
                {"metric": "Communication", "score": avg_scores["communication"]},
            ]
            
            # Sort by score (lowest first)
            weak_areas.sort(key=lambda x: x["score"])
            
            return weak_areas[:limit]
            
        except Exception as e:
            logger.error(f"Error getting weak areas: {e}")
            return []
    
    def get_average_session_duration(
        self,
        user_id: UUID,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> float:
        """
        Get average session duration in minutes.
        
        Args:
            user_id: User UUID
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            Average session duration in minutes
        """
        try:
            session_query = self.client.table("interview_sessions").select("created_at, updated_at").eq("user_id", str(user_id)).eq("status", "completed")
            
            if start_date:
                session_query = session_query.gte("created_at", start_date.isoformat())
            if end_date:
                session_query = session_query.lte("created_at", end_date.isoformat())
            
            sessions_result = session_query.execute()
            
            if not sessions_result.data:
                return 0.0
            
            durations = []
            for session in sessions_result.data:
                created = datetime.fromisoformat(session["created_at"].replace("Z", "+00:00"))
                updated = datetime.fromisoformat(session["updated_at"].replace("Z", "+00:00"))
                duration = (updated - created).total_seconds() / 60  # Convert to minutes
                durations.append(duration)
            
            return round(sum(durations) / len(durations), 2) if durations else 0.0
            
        except Exception as e:
            logger.error(f"Error getting average session duration: {e}")
            return 0.0

