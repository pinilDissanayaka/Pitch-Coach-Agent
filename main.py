from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
import logging
from pathlib import Path

from models import (
    PitchRequest,
    PitchResponse,
    MatchRequest,
    MatchResponse,
    EntrepreneurProfile,
    BusinessCategory
)
from chat_models import (
    ChatRequest,
    ChatResponse,
    SessionInfo,
    SessionListResponse,
    ConversationHistoryResponse,
    MessageResponse,
    PitchSummaryRequest,
    MatchingRequest,
    MatchingResponse,
    ClearSessionRequest,
    SessionStatusResponse
)
from pitch_coach_agent import PitchCoachAgent
from matchmaker_agent import MatchmakerAgent
from conversational_pitch_coach import ConversationalPitchCoach
from conversational_matchmaker import ConversationalMatchmaker
from conversation_manager import conversation_manager
from translator import translator_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Validate API key
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY not found in environment variables. Please check your .env file.")

# Initialize FastAPI app
app = FastAPI(
    title="Pitch Coach & Matchmaker API",
    description="AI-powered pitch analysis and investor matching for entrepreneurs",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this based on your needs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agents
pitch_coach = PitchCoachAgent(api_key=OPENAI_API_KEY)
matchmaker = MatchmakerAgent(api_key=OPENAI_API_KEY)

# Initialize conversational agents
conversational_pitch_coach = ConversationalPitchCoach(api_key=OPENAI_API_KEY)
conversational_matchmaker = ConversationalMatchmaker(api_key=OPENAI_API_KEY)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Pitch Coach & Matchmaker API",
        "version": "2.0.0",
        "features": [
            "Conversational AI agents",
            "Multi-language support (Sinhala, Tamil, English)",
            "Pitch analysis and refinement",
            "Investor matching"
        ],
        "endpoints": {
            "chat": "/api/chat",
            "chat_history": "/api/chat/history/{session_id}",
            "generate_summary": "/api/chat/pitch/summary",
            "find_matches": "/api/chat/match/find",
            "pitch_analysis": "/api/pitch/analyze",
            "investor_matching": "/api/match/find",
            "audio_download": "/api/audio/{filename}",
            "health_check": "/health"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "openai_configured": bool(OPENAI_API_KEY)
    }


@app.post("/api/pitch/analyze", response_model=PitchResponse)
async def analyze_pitch(request: PitchRequest):
    """
    Analyze a pitch: detect language, translate, summarize, and generate audio.

    **Parameters:**
    - text: The pitch text in Sinhala, Tamil, or English
    - user_id: Optional user identifier
    - business_category: Optional business category
    - district: Optional district location

    **Returns:**
    - Original and translated text
    - Structured summary (purpose, amount & use, timeline & outcome)
    - Audio file path
    """
    try:
        logger.info(f"Processing pitch for user: {request.user_id or 'anonymous'}")

        # Process the pitch
        response = pitch_coach.process_pitch(
            text=request.text,
            user_id=request.user_id
        )

        return response

    except Exception as e:
        logger.error(f"Error in analyze_pitch: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process pitch: {str(e)}"
        )


@app.post("/api/match/find", response_model=MatchResponse)
async def find_investor_matches(request: MatchRequest):
    """
    Find matching investors for an entrepreneur.

    **Parameters:**
    - entrepreneur_profile: Profile with pitch, category, location, amount, etc.
    - available_investors: Optional list of investor profiles (uses sample data if not provided)

    **Returns:**
    - List of matched investors with scores and reasons
    - Match factors for each investor
    """
    try:
        logger.info(f"Finding matches for entrepreneur: {request.entrepreneur_profile.user_id}")

        # Find matches
        response = matchmaker.find_matches(
            entrepreneur=request.entrepreneur_profile,
            investors=request.available_investors or []
        )

        return response

    except Exception as e:
        logger.error(f"Error in find_investor_matches: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to find matches: {str(e)}"
        )


@app.get("/api/audio/{filename}")
async def download_audio(filename: str):
    """
    Download generated audio file.

    **Parameters:**
    - filename: Name of the audio file

    **Returns:**
    - Audio file (MP3)
    """
    try:
        audio_path = Path("audio_output") / filename

        if not audio_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Audio file not found"
            )

        return FileResponse(
            path=str(audio_path),
            media_type="audio/mpeg",
            filename=filename
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading audio: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to download audio: {str(e)}"
        )


@app.post("/api/pitch/quick-analyze")
async def quick_analyze(text: str, user_id: str = None):
    """
    Quick pitch analysis endpoint (simplified).

    **Parameters:**
    - text: The pitch text
    - user_id: Optional user ID

    **Returns:**
    - Simplified response with summary
    """
    try:
        request = PitchRequest(text=text, user_id=user_id)
        response = pitch_coach.process_pitch(text=request.text, user_id=request.user_id)

        return {
            "success": response.success,
            "detected_language": response.detected_language,
            "summary": {
                "purpose": response.summary.purpose,
                "amount_and_use": response.summary.amount_and_use,
                "timeline_and_outcome": response.summary.timeline_and_outcome
            },
            "audio_available": response.audio_url is not None
        }

    except Exception as e:
        logger.error(f"Error in quick_analyze: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze pitch: {str(e)}"
        )


# ============================================
# CONVERSATIONAL CHAT ENDPOINTS
# ============================================

@app.post("/api/chat", response_model=ChatResponse)
async def chat_with_agent(request: ChatRequest):
    """
    Chat with AI agents (Pitch Coach or Matchmaker).

    **Parameters:**
    - session_id: Unique session identifier
    - user_id: User identifier
    - message: User's message in any language (Sinhala, Tamil, English)
    - agent_type: "pitch_coach" or "matchmaker"

    **Returns:**
    - Agent's response in the detected language
    - Session information
    """
    try:
        # Detect language
        detected_lang, english_message, original_message = translator_service.detect_and_translate(
            request.message
        )

        # Get or create session
        session = conversation_manager.get_or_create_session(
            session_id=request.session_id,
            user_id=request.user_id,
            agent_type=request.agent_type
        )

        # Route to appropriate agent
        if request.agent_type == "pitch_coach":
            response_text = conversational_pitch_coach.chat(
                session=session,
                user_message=request.message,
                detected_language=detected_lang
            )
            has_complete_info = conversational_pitch_coach.is_pitch_complete(session)

        elif request.agent_type == "matchmaker":
            response_text = conversational_matchmaker.chat(
                session=session,
                user_message=request.message,
                detected_language=detected_lang
            )
            has_complete_info = conversational_matchmaker.has_enough_info(session)

        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid agent_type. Must be 'pitch_coach' or 'matchmaker'"
            )

        return ChatResponse(
            session_id=request.session_id,
            response=response_text,
            detected_language=translator_service.get_language_name(detected_lang),
            original_message=request.message,
            has_complete_info=has_complete_info,
            success=True,
            message="Chat successful"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in chat: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chat failed: {str(e)}"
        )


@app.get("/api/chat/history/{session_id}", response_model=ConversationHistoryResponse)
async def get_conversation_history(session_id: str):
    """
    Get conversation history for a session.

    **Parameters:**
    - session_id: Session identifier

    **Returns:**
    - Complete conversation history with messages and context
    """
    try:
        session = conversation_manager.get_session(session_id)

        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )

        messages = [
            MessageResponse(
                role=msg.role,
                content=msg.content,
                timestamp=msg.timestamp.isoformat(),
                language=msg.language
            )
            for msg in session.messages
        ]

        return ConversationHistoryResponse(
            session_id=session.session_id,
            user_id=session.user_id,
            agent_type=session.agent_type,
            messages=messages,
            context=session.context
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting history: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get history: {str(e)}"
        )


@app.get("/api/chat/sessions/{user_id}", response_model=SessionListResponse)
async def get_user_sessions(user_id: str):
    """
    Get all sessions for a user.

    **Parameters:**
    - user_id: User identifier

    **Returns:**
    - List of all user sessions
    """
    try:
        sessions = conversation_manager.get_user_sessions(user_id)

        session_info_list = [
            SessionInfo(
                session_id=s.session_id,
                user_id=s.user_id,
                agent_type=s.agent_type,
                message_count=len(s.messages),
                created_at=s.created_at.isoformat(),
                last_updated=s.last_updated.isoformat(),
                has_complete_info=len(s.context) > 0
            )
            for s in sessions
        ]

        return SessionListResponse(
            sessions=session_info_list,
            total_count=len(session_info_list)
        )

    except Exception as e:
        logger.error(f"Error getting sessions: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get sessions: {str(e)}"
        )


@app.post("/api/chat/pitch/summary")
async def generate_pitch_summary(request: PitchSummaryRequest):
    """
    Generate pitch summary from conversation.

    **Parameters:**
    - session_id: Session ID

    **Returns:**
    - Structured pitch summary if enough information is available
    """
    try:
        session = conversation_manager.get_session(request.session_id)

        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )

        if session.agent_type != "pitch_coach":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This endpoint only works with pitch_coach sessions"
            )

        summary = conversational_pitch_coach.generate_summary(session)

        if not summary:
            return {
                "success": False,
                "message": "Not enough information to generate summary. Continue the conversation.",
                "summary": None
            }

        return {
            "success": True,
            "message": "Summary generated successfully",
            "summary": summary.dict()
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating summary: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate summary: {str(e)}"
        )


@app.post("/api/chat/match/find", response_model=MatchingResponse)
async def find_matches_from_chat(request: MatchingRequest):
    """
    Find investor matches based on conversation.

    **Parameters:**
    - session_id: Session ID

    **Returns:**
    - List of matching investors with explanations
    """
    try:
        session = conversation_manager.get_session(request.session_id)

        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )

        if session.agent_type != "matchmaker":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This endpoint only works with matchmaker sessions"
            )

        # Find matches
        match_results = conversational_matchmaker.find_matches_from_conversation(session)

        if not match_results or not match_results.get("success"):
            return MatchingResponse(
                session_id=request.session_id,
                matches=[],
                explanation="Not enough information to find matches. Continue the conversation.",
                success=False,
                message="Need more information"
            )

        # Generate explanation
        explanation = conversational_matchmaker.explain_matches(
            session, match_results["matches"]
        )

        return MatchingResponse(
            session_id=request.session_id,
            matches=match_results["matches"],
            explanation=explanation,
            success=True,
            message=f"Found {len(match_results['matches'])} matches"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error finding matches: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to find matches: {str(e)}"
        )


@app.delete("/api/chat/session/{session_id}", response_model=SessionStatusResponse)
async def clear_session(session_id: str):
    """
    Clear/delete a conversation session.

    **Parameters:**
    - session_id: Session ID to clear

    **Returns:**
    - Status of deletion
    """
    try:
        success = conversation_manager.delete_session(session_id)

        if success:
            return SessionStatusResponse(
                session_id=session_id,
                exists=False,
                message="Session deleted successfully"
            )
        else:
            return SessionStatusResponse(
                session_id=session_id,
                exists=False,
                message="Session not found"
            )

    except Exception as e:
        logger.error(f"Error clearing session: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to clear session: {str(e)}"
        )


# Exception handler for general errors
@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "message": "An internal error occurred",
            "detail": str(exc)
        }
    )


if __name__ == "__main__":
    import uvicorn

    # Run the server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
