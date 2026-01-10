# backendnew/app/routes/query.py

import logging
import json
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Optional, AsyncGenerator

from backendnew.app.services.rag_engine import RAGEngine
from backendnew.app.cache import query_cache
from backendnew.app.training_collector import training_collector
from backendnew.app.services.conversation_manager import conversation_manager

logger = logging.getLogger(__name__)
router = APIRouter()
engine = RAGEngine()


class QueryPayload(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    use_cache: Optional[bool] = True
    user_id: Optional[str] = "default"
    session_id: Optional[str] = None  # NEW: Conversation session ID
    include_conversation_context: Optional[bool] = False  # NEW: Use conversation history


class StreamQueryPayload(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    user_id: Optional[str] = "default"
    session_id: Optional[str] = None
    include_conversation_context: Optional[bool] = False



@router.post("/", tags=["Query"])
def query_rag(payload: QueryPayload):
    try:
        # Handle conversation context
        conversation_context = None
        if payload.session_id and payload.include_conversation_context:
            conversation_context = conversation_manager.get_conversation_context(
                payload.session_id, max_messages=10
            )
            if conversation_context:
                logger.info(f"Using conversation context from session {payload.session_id}")
        
        # Add user message to conversation if session exists
        if payload.session_id:
            conversation_manager.add_user_message(
                payload.session_id, 
                payload.question,
                metadata={"endpoint": "query"}
            )
        
        # Check cache first
        cache_key = payload.question
        if conversation_context:
            # Include conversation context in cache key
            cache_key = f"{payload.question}|{conversation_context}"
        
        if payload.use_cache:
            cached = query_cache.get(cache_key)
            if cached:
                cached["cached"] = True
                # Add assistant response to conversation
                if payload.session_id:
                    conversation_manager.add_assistant_message(
                        payload.session_id,
                        cached.get("answer", ""),
                        metadata={"cached": True}
                    )
                return cached
        
        # Cache miss or cache disabled
        # Enhance question with conversation context if available
        enhanced_question = payload.question
        if conversation_context:
            enhanced_question = f"Previous conversation:\n{conversation_context}\n\nCurrent question: {payload.question}"
        
        result = engine.query(enhanced_question)
        result["cached"] = False
        result["session_id"] = payload.session_id
        
        # Add assistant response to conversation
        if payload.session_id:
            conversation_manager.add_assistant_message(
                payload.session_id,
                result.get("answer", ""),
                metadata={
                    "cached": False,
                    "retrieved_chunks": len(result.get("retrieved_context", []))
                }
            )
        
        # Log interaction for training
        try:
            training_collector.log_interaction(
                question=payload.question,
                answer=result.get("answer", ""),
                context=result.get("retrieved_context", []),
                metadata={
                    "status": result.get("status"),
                    "session_id": payload.session_id,
                    "had_conversation_context": conversation_context is not None
                },
                user_id=payload.user_id
            )
        except Exception as e:
            logger.warning(f"Failed to log training data: {e}")
        
        # Store in cache
        if payload.use_cache:
            query_cache.set(cache_key, result)
        
        return result
    except Exception as e:
        logger.error(f"Query error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cache/stats", tags=["Query"])
def get_cache_stats():
    return query_cache.stats()


@router.post("/cache/clear", tags=["Query"])
def clear_cache():
    query_cache.clear()
    return {"status": "ok", "message": "Cache cleared"}


# ===================================================================
# STREAMING QUERY ENDPOINT
# ===================================================================

async def stream_query_response(question: str, session_id: Optional[str], user_id: str) -> AsyncGenerator[str, None]:
    """Stream query response using Server-Sent Events (SSE)"""
    try:
        # Send initial status
        yield f"data: {json.dumps({'type': 'status', 'message': 'Processing query...'})}\n\n"
        
        # Get conversation context if session exists
        conversation_context = None
        if session_id:
            conversation_context = conversation_manager.get_conversation_context(session_id, max_messages=10)
            if conversation_context:
                yield f"data: {json.dumps({'type': 'status', 'message': 'Using conversation context'})}\n\n"
        
        # Add user message to conversation
        if session_id:
            conversation_manager.add_user_message(session_id, question)
        
        # Enhance question with context
        enhanced_question = question
        if conversation_context:
            enhanced_question = f"Previous conversation:\n{conversation_context}\n\nCurrent question: {question}"
        
        # Perform RAG query
        yield f"data: {json.dumps({'type': 'status', 'message': 'Retrieving relevant context...'})}\n\n"
        result = engine.query(enhanced_question)
        
        # Stream retrieved context
        yield f"data: {json.dumps({'type': 'context', 'data': result.get('retrieved_context', [])})}\n\n"
        
        # Stream answer (simulate streaming by splitting into chunks)
        answer = result.get("answer", "")
        words = answer.split()
        chunk_size = 5  # Words per chunk
        
        for i in range(0, len(words), chunk_size):
            chunk = " ".join(words[i:i+chunk_size])
            if i + chunk_size < len(words):
                chunk += " "
            yield f"data: {json.dumps({'type': 'answer_chunk', 'data': chunk})}\n\n"
        
        # Add assistant response to conversation
        if session_id:
            conversation_manager.add_assistant_message(session_id, answer)
        
        # Log training data
        try:
            training_collector.log_interaction(
                question=question,
                answer=answer,
                context=result.get("retrieved_context", []),
                metadata={
                    "status": result.get("status"),
                    "session_id": session_id,
                    "streamed": True
                },
                user_id=user_id
            )
        except Exception as e:
            logger.warning(f"Failed to log training data: {e}")
        
        # Send completion
        yield f"data: {json.dumps({'type': 'complete', 'metadata': {'status': result.get('status')}})}\n\n"
        
    except Exception as e:
        logger.error(f"Streaming error: {e}")
        yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"


@router.post("/stream", tags=["Query"])
async def query_rag_stream(payload: StreamQueryPayload):
    """Stream query response in real-time using Server-Sent Events"""
    return StreamingResponse(
        stream_query_response(
            question=payload.question,
            session_id=payload.session_id,
            user_id=payload.user_id
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


# ===================================================================
# CONVERSATION MANAGEMENT ENDPOINTS
# ===================================================================

@router.post("/conversations/create", tags=["Conversations"])
def create_conversation(user_id: str = "default"):
    """Create a new conversation session"""
    session_id = conversation_manager.create_session(user_id)
    return {
        "status": "ok",
        "session_id": session_id,
        "user_id": user_id
    }


@router.get("/conversations/{session_id}", tags=["Conversations"])
def get_conversation(session_id: str):
    """Get conversation details including message history"""
    conv = conversation_manager.get_session(session_id)
    if not conv:
        raise HTTPException(status_code=404, detail="Session not found or expired")
    return conv.to_dict()


@router.delete("/conversations/{session_id}", tags=["Conversations"])
def delete_conversation(session_id: str):
    """Delete a conversation session"""
    success = conversation_manager.delete_session(session_id)
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"status": "ok", "message": "Session deleted"}


@router.get("/conversations/user/{user_id}", tags=["Conversations"])
def list_user_conversations(user_id: str):
    """List all active conversations for a user"""
    sessions = conversation_manager.list_user_sessions(user_id)
    return {
        "user_id": user_id,
        "active_sessions": len(sessions),
        "sessions": sessions
    }


@router.get("/conversations/stats", tags=["Conversations"])
def get_conversation_stats():
    """Get conversation system statistics"""
    return conversation_manager.stats()

