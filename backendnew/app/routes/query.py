# backendnew/app/routes/query.py

import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

from backendnew.app.services.rag_engine import RAGEngine
from backendnew.app.cache import query_cache
from backendnew.app.training_collector import training_collector

logger = logging.getLogger(__name__)
router = APIRouter()
engine = RAGEngine()


class QueryPayload(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    use_cache: Optional[bool] = True
    user_id: Optional[str] = "default"  # NEW: User identification


@router.post("/", tags=["Query"])
def query_rag(payload: QueryPayload):
    try:
        # Check cache first
        if payload.use_cache:
            cached = query_cache.get(payload.question)
            if cached:
                cached["cached"] = True
                return cached
        
        # Cache miss or cache disabled
        result = engine.query(payload.question)
        result["cached"] = False
        
        # Log interaction for training
        try:
            training_collector.log_interaction(
                question=payload.question,
                answer=result.get("answer", ""),
                context=result.get("retrieved_context", []),
                metadata={"status": result.get("status")},
                user_id=payload.user_id  # NEW: Pass user_id
            )
        except Exception as e:
            logger.warning(f"Failed to log training data: {e}")
        
        # Store in cache
        if payload.use_cache:
            query_cache.set(payload.question, result)
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cache/stats", tags=["Query"])
def get_cache_stats():
    return query_cache.stats()


@router.post("/cache/clear", tags=["Query"])
def clear_cache():
    query_cache.clear()
    return {"status": "ok", "message": "Cache cleared"}
