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
        metrics_data = metrics.get_stats()
        
        # Get conversation stats
        conv_stats = conversation_manager.stats()
        
        # Get training stats
        training_stats = training_collector.stats()
        
        # Calculate additional analytics from metrics
        total_ingests = metrics_data.get("documents_ingested", 0)
        total_queries = metrics_data.get("queries_processed", 0)
        
        # Calculate average query time (simplified estimate)
        total_requests = metrics_data.get("requests_total", 0)
        uptime = metrics_data.get("uptime_seconds", 1)
        avg_query_time = uptime / total_requests if total_requests > 0 else 0
        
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
                "total_requests": metrics_data.get("requests_total", 0),
                "success_rate": round(
                    metrics_data.get("requests_success", 0) / max(metrics_data.get("requests_total", 1), 1) * 100,
                    2
                )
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
        # Simplified source analytics based on available metrics
        metrics_data = metrics.get_stats()
        
        return {
            "status": "ok",
            "total_documents_ingested": metrics_data.get("documents_ingested", 0),
            "total_chunks_stored": metrics_data.get("total_chunks_stored", 0),
            "note": "Detailed source breakdown requires request history tracking"
        }
    
    except Exception as e:
        logger.error(f"Source analytics error: {e}")
        return {"status": "error", "message": str(e)}


@router.get("/performance/trends", tags=["Analytics"])
def get_performance_trends(hours: int = 24):
    """Get performance trends over time"""
    try:
        metrics_data = metrics.get_stats()
        
        # Simplified trends based on current metrics
        uptime_hours = metrics_data.get("uptime_seconds", 0) / 3600
        
        return {
            "status": "ok",
            "time_range_hours": hours,
            "current_metrics": {
                "uptime_hours": round(uptime_hours, 2),
                "total_requests": metrics_data.get("requests_total", 0),
                "success_rate": round(
                    metrics_data.get("requests_success", 0) / max(metrics_data.get("requests_total", 1), 1) * 100,
                    2
                ),
                "queries_processed": metrics_data.get("queries_processed", 0),
                "documents_ingested": metrics_data.get("documents_ingested", 0)
            },
            "note": "Detailed time-series trends require request history tracking"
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
