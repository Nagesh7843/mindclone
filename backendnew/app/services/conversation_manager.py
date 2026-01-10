# backendnew/app/services/conversation_manager.py

import uuid
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from threading import Lock

logger = logging.getLogger(__name__)


@dataclass
class Message:
    """A single message in a conversation"""
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict = field(default_factory=dict)


@dataclass
class Conversation:
    """A conversation session with message history"""
    session_id: str
    user_id: str
    messages: List[Message] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    last_activity: datetime = field(default_factory=datetime.now)
    metadata: Dict = field(default_factory=dict)
    
    def add_message(self, role: str, content: str, metadata: Dict = None):
        """Add a message to the conversation"""
        msg = Message(
            role=role,
            content=content,
            metadata=metadata or {}
        )
        self.messages.append(msg)
        self.last_activity = datetime.now()
    
    def get_context(self, max_messages: int = 10) -> str:
        """Get recent conversation context as formatted string"""
        recent = self.messages[-max_messages:]
        context_parts = []
        for msg in recent:
            prefix = "User" if msg.role == "user" else "Assistant"
            context_parts.append(f"{prefix}: {msg.content}")
        return "\n".join(context_parts)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for API responses"""
        return {
            "session_id": self.session_id,
            "user_id": self.user_id,
            "message_count": len(self.messages),
            "created_at": self.created_at.isoformat(),
            "last_activity": self.last_activity.isoformat(),
            "messages": [
                {
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat(),
                    "metadata": msg.metadata
                }
                for msg in self.messages
            ]
        }


class ConversationManager:
    """Manages conversation sessions"""
    
    def __init__(self, session_timeout_minutes: int = 60):
        self.conversations: Dict[str, Conversation] = {}
        self.session_timeout = timedelta(minutes=session_timeout_minutes)
        self.lock = Lock()
        logger.info(f"ConversationManager initialized with {session_timeout_minutes}min timeout")
    
    def create_session(self, user_id: str = "default") -> str:
        """Create a new conversation session"""
        session_id = str(uuid.uuid4())
        with self.lock:
            self.conversations[session_id] = Conversation(
                session_id=session_id,
                user_id=user_id
            )
        logger.info(f"Created session {session_id} for user {user_id}")
        return session_id
    
    def get_session(self, session_id: str) -> Optional[Conversation]:
        """Get a conversation session by ID"""
        with self.lock:
            conv = self.conversations.get(session_id)
            if conv:
                # Check if session has expired
                if datetime.now() - conv.last_activity > self.session_timeout:
                    logger.info(f"Session {session_id} expired, removing")
                    del self.conversations[session_id]
                    return None
            return conv
    
    def add_user_message(self, session_id: str, content: str, metadata: Dict = None):
        """Add a user message to the conversation"""
        conv = self.get_session(session_id)
        if conv:
            conv.add_message("user", content, metadata)
            logger.debug(f"Added user message to session {session_id}")
        else:
            logger.warning(f"Session {session_id} not found")
    
    def add_assistant_message(self, session_id: str, content: str, metadata: Dict = None):
        """Add an assistant message to the conversation"""
        conv = self.get_session(session_id)
        if conv:
            conv.add_message("assistant", content, metadata)
            logger.debug(f"Added assistant message to session {session_id}")
        else:
            logger.warning(f"Session {session_id} not found")
    
    def get_conversation_context(self, session_id: str, max_messages: int = 10) -> Optional[str]:
        """Get formatted conversation context"""
        conv = self.get_session(session_id)
        if conv:
            return conv.get_context(max_messages)
        return None
    
    def list_user_sessions(self, user_id: str) -> List[Dict]:
        """List all active sessions for a user"""
        with self.lock:
            user_sessions = [
                {
                    "session_id": conv.session_id,
                    "message_count": len(conv.messages),
                    "created_at": conv.created_at.isoformat(),
                    "last_activity": conv.last_activity.isoformat()
                }
                for conv in self.conversations.values()
                if conv.user_id == user_id
            ]
        return user_sessions
    
    def delete_session(self, session_id: str) -> bool:
        """Delete a conversation session"""
        with self.lock:
            if session_id in self.conversations:
                del self.conversations[session_id]
                logger.info(f"Deleted session {session_id}")
                return True
        return False
    
    def cleanup_expired_sessions(self):
        """Remove expired sessions"""
        with self.lock:
            now = datetime.now()
            expired = [
                sid for sid, conv in self.conversations.items()
                if now - conv.last_activity > self.session_timeout
            ]
            for sid in expired:
                del self.conversations[sid]
            if expired:
                logger.info(f"Cleaned up {len(expired)} expired sessions")
    
    def stats(self) -> Dict:
        """Get conversation statistics"""
        with self.lock:
            total_sessions = len(self.conversations)
            total_messages = sum(len(conv.messages) for conv in self.conversations.values())
            users = len(set(conv.user_id for conv in self.conversations.values()))
        
        return {
            "active_sessions": total_sessions,
            "total_messages": total_messages,
            "unique_users": users,
            "session_timeout_minutes": int(self.session_timeout.total_seconds() / 60)
        }


# Global instance
conversation_manager = ConversationManager(session_timeout_minutes=60)
