"""
Conversation manager for handling chat sessions and message history.
"""

from typing import List, Dict, Optional
from datetime import datetime
from pydantic import BaseModel
import json


class Message(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = None
    language: Optional[str] = None

    def __init__(self, **data):
        if 'timestamp' not in data or data['timestamp'] is None:
            data['timestamp'] = datetime.now()
        super().__init__(**data)


class ConversationSession(BaseModel):
    session_id: str
    user_id: str
    agent_type: str  # "pitch_coach" or "matchmaker"
    messages: List[Message] = []
    context: Dict = {}  # Store conversation context
    created_at: datetime = None
    last_updated: datetime = None

    def __init__(self, **data):
        if 'created_at' not in data or data['created_at'] is None:
            data['created_at'] = datetime.now()
        if 'last_updated' not in data or data['last_updated'] is None:
            data['last_updated'] = datetime.now()
        super().__init__(**data)

    def add_message(self, role: str, content: str, language: Optional[str] = None):
        """Add a message to the conversation."""
        message = Message(role=role, content=content, language=language)
        self.messages.append(message)
        self.last_updated = datetime.now()

    def get_conversation_history(self, limit: Optional[int] = None) -> List[Dict]:
        """Get conversation history in OpenAI format."""
        messages = self.messages[-limit:] if limit else self.messages
        return [{"role": msg.role, "content": msg.content} for msg in messages]

    def update_context(self, key: str, value):
        """Update conversation context."""
        self.context[key] = value
        self.last_updated = datetime.now()

    def get_context(self, key: str, default=None):
        """Get value from conversation context."""
        return self.context.get(key, default)


class ConversationManager:
    def __init__(self):
        self.sessions: Dict[str, ConversationSession] = {}

    def create_session(self, session_id: str, user_id: str, agent_type: str) -> ConversationSession:
        """Create a new conversation session."""
        session = ConversationSession(
            session_id=session_id,
            user_id=user_id,
            agent_type=agent_type
        )
        self.sessions[session_id] = session
        return session

    def get_session(self, session_id: str) -> Optional[ConversationSession]:
        """Get an existing session."""
        return self.sessions.get(session_id)

    def get_or_create_session(
        self,
        session_id: str,
        user_id: str,
        agent_type: str
    ) -> ConversationSession:
        """Get existing session or create a new one."""
        session = self.get_session(session_id)
        if not session:
            session = self.create_session(session_id, user_id, agent_type)
        return session

    def delete_session(self, session_id: str) -> bool:
        """Delete a session."""
        if session_id in self.sessions:
            del self.sessions[session_id]
            return True
        return False

    def get_user_sessions(self, user_id: str) -> List[ConversationSession]:
        """Get all sessions for a user."""
        return [
            session for session in self.sessions.values()
            if session.user_id == user_id
        ]

    def clear_old_sessions(self, hours: int = 24):
        """Clear sessions older than specified hours."""
        from datetime import timedelta
        cutoff_time = datetime.now() - timedelta(hours=hours)

        sessions_to_delete = [
            session_id for session_id, session in self.sessions.items()
            if session.last_updated < cutoff_time
        ]

        for session_id in sessions_to_delete:
            del self.sessions[session_id]

        return len(sessions_to_delete)


# Global conversation manager instance
conversation_manager = ConversationManager()
