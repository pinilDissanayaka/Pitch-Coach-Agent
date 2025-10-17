"""
Pydantic models for chat endpoints.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ChatRequest(BaseModel):
    session_id: str = Field(..., description="Unique session identifier")
    user_id: str = Field(..., description="User identifier")
    message: str = Field(..., description="User's message")
    agent_type: str = Field(..., description="Agent type: 'pitch_coach' or 'matchmaker'")

    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "session_123",
                "user_id": "user_456",
                "message": "මට කෘෂිකාර්මික ව්‍යාපාරයක් සඳහා මුදලක් අවශ්‍යයි",
                "agent_type": "pitch_coach"
            }
        }


class MessageResponse(BaseModel):
    role: str
    content: str
    timestamp: str
    language: Optional[str] = None


class ChatResponse(BaseModel):
    session_id: str
    response: str
    detected_language: str
    original_message: str
    has_complete_info: bool = False
    success: bool = True
    message: str = "Chat processed successfully"


class SessionInfo(BaseModel):
    session_id: str
    user_id: str
    agent_type: str
    message_count: int
    created_at: str
    last_updated: str
    has_complete_info: bool = False


class SessionListResponse(BaseModel):
    sessions: List[SessionInfo]
    total_count: int


class ConversationHistoryResponse(BaseModel):
    session_id: str
    user_id: str
    agent_type: str
    messages: List[MessageResponse]
    context: dict = {}


class PitchSummaryRequest(BaseModel):
    session_id: str = Field(..., description="Session ID to generate summary from")


class MatchingRequest(BaseModel):
    session_id: str = Field(..., description="Session ID to find matches from")


class MatchingResponse(BaseModel):
    session_id: str
    matches: List[dict]
    explanation: str
    success: bool = True
    message: str = "Matching completed successfully"


class ClearSessionRequest(BaseModel):
    session_id: str = Field(..., description="Session ID to clear")


class SessionStatusResponse(BaseModel):
    session_id: str
    exists: bool
    message: str
