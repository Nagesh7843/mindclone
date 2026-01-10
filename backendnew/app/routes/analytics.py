# backendnew/app/routes/analytics.py

import logging
from fastapi import APIRouter
from datetime import datetime, timedelta
from collections import Counter
from typing import Dict, List

from backendnew.app.metrics import metrics
from backendnew.app.services.conversation_manager import conversation_manager
from backendnew.app.training_collector import training_collector

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/", tags=["Analytics"])
def get_analytics_overview():
    """Get comprehensive analytics overview"""
    try:
        # Get metrics data
        metrics_data = metrics.get_summary()
        
        # Get conversation stats
        conv_stats = conversation_manager.stats()
        
        # Get training stats
        training_stats = training_collector.stats()
        
        # Calculate additional analytics
        total_requests = metrics_data.get("requests", {})
        total_ingests = sum(1 for r in total_requests.get("history", []) if r.get("endpoint", "").startswith("/ingest"))
        total_queries = sum(1 for r in total_requests.get("history", []) if r.get("endpoint", "").startswith("/query"))
        
        # Response time analytics
        query_times = [
            r.get("duration", 0) 
            for r in total_requests.get("history", []) 
            if r.get("endpoint", "").startswith("/query")
        ]
        
        avg_query_time = sum(query_times) / len(query_times) if query_times else 0
        
        return {
            "status": "ok",
            "timestamp": datetime.now().isoformat(),
            "overview": {
                "total_ingests": total_ingests,
                "total_queries": total_queries,
                "active_conversations": conv_stats.get("active_sessions", 0),
                "training_interactions": training_stats.get("total_interactions", 0)
            },
            "performance": {
                "avg_query_time_seconds": round(avg_query_time, 3),
                "total_requests": len(total_requests.get("history", []))
            },
            "conversations": conv_stats,
            "training": training_stats,
            "system": metrics_data
        }
    
    except Exception as e:
        logger.error(f"Analytics error: {e}")
        return {"status": "error", "message": str(e)}


@router.get("/queries/popular", tags=["Analytics"])
def get_popular_queries(limit: int = 10):
    """Get most common questions"""
    try:
        # Get all training data
        stats = training_collector.stats()
        all_interactions = []
        
        # Aggregate questions from all users
        for user_id in stats.get("users", []):
            user_stats = training_collector.stats_for_user(user_id)
            if user_stats:
                all_interactions.extend(user_stats.get("sample_interactions", []))
        
        # Count question frequencies
        question_counts = Counter()
        for interaction in all_interactions:
            question = interaction.get("question", "").strip().lower()
            if question:
                question_counts[question] += 1
        
        # Get top questions
        popular = [
            {"question": q, "count": c}
            for q, c in question_counts.most_common(limit)
        ]
        
        return {
            "status": "ok",
            "popular_queries": popular,
            "total_unique_questions": len(question_counts),
            "total_questions": sum(question_counts.values())
        }
    
    except Exception as e:
        logger.error(f"Popular queries error: {e}")
        return {"status": "error", "message": str(e)}


@router.get("/sources", tags=["Analytics"])
def get_source_analytics():
    """Get analytics by data source"""
    try:
        ingests = metrics.get_summary().get("ingests", {})
        
        # Group by source
        source_stats = {}
        for ingest in ingests.get("history", []):
            source = ingest.get("source", "unknown")
            if source not in source_stats:
                source_stats[source] = {
                    "source": source,
                    "ingest_count": 0,
                    "total_chunks": 0
                }
            source_stats[source]["ingest_count"] += 1
            source_stats[source]["total_chunks"] += ingest.get("chunks_count", 0)
        
        return {
            "status": "ok",
            "sources": list(source_stats.values()),
            "total_sources": len(source_stats)
        }
    
    except Exception as e:
        logger.error(f"Source analytics error: {e}")
        return {"status": "error", "message": str(e)}


@router.get("/performance/trends", tags=["Analytics"])
def get_performance_trends(hours: int = 24):
    """Get performance trends over time"""
    try:
        metrics_data = metrics.get_summary()
        requests = metrics_data.get("requests", {}).get("history", [])
        
        # Filter recent requests
        cutoff = datetime.now() - timedelta(hours=hours)
        recent_requests = [
            r for r in requests
            if datetime.fromisoformat(r.get("timestamp", "")) > cutoff
        ] if requests else []
        
        # Calculate hourly buckets
        hourly_stats = {}
        for req in recent_requests:
            timestamp = datetime.fromisoformat(req.get("timestamp", ""))
            hour_key = timestamp.strftime("%Y-%m-%d %H:00")
            
            if hour_key not in hourly_stats:
                hourly_stats[hour_key] = {
                    "hour": hour_key,
                    "request_count": 0,
                    "avg_duration": 0,
                    "durations": []
                }
            
            hourly_stats[hour_key]["request_count"] += 1
            hourly_stats[hour_key]["durations"].append(req.get("duration", 0))
        
        # Calculate averages
        for hour_data in hourly_stats.values():
            durations = hour_data.pop("durations")
            hour_data["avg_duration"] = round(
                sum(durations) / len(durations) if durations else 0,
                3
            )
        
        return {
            "status": "ok",
            "time_range_hours": hours,
            "hourly_performance": sorted(
                hourly_stats.values(),
                key=lambda x: x["hour"]
            )
        }
    
    except Exception as e:
        logger.error(f"Performance trends error: {e}")
        return {"status": "error", "message": str(e)}


@router.get("/users", tags=["Analytics"])
def get_user_analytics():
    """Get user activity analytics"""
    try:
        # Get training data by user
        stats = training_collector.stats()
        users = stats.get("users", [])
        
        user_analytics = []
        for user_id in users:
            user_stats = training_collector.stats_for_user(user_id)
            if user_stats:
                # Get user's conversation sessions
                user_sessions = conversation_manager.list_user_sessions(user_id)
                
                user_analytics.append({
                    "user_id": user_id,
                    "total_interactions": user_stats.get("total_interactions", 0),
                    "active_sessions": len(user_sessions),
                    "last_activity": user_stats.get("last_interaction_time", "N/A")
                })
        
        return {
            "status": "ok",
            "total_users": len(users),
            "user_activity": user_analytics
        }
    
    except Exception as e:
        logger.error(f"User analytics error: {e}")
        return {"status": "error", "message": str(e)}
