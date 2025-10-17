"""
Example scripts for testing conversational chat endpoints.
Run the server first: python main.py
"""

import requests
import json
import uuid

BASE_URL = "http://localhost:8000"


def generate_session_id():
    """Generate a unique session ID."""
    return f"session_{uuid.uuid4().hex[:8]}"


def test_pitch_coach_conversation():
    """Test conversational pitch coach in multiple languages."""
    print("\n" + "=" * 60)
    print("CONVERSATIONAL PITCH COACH TEST")
    print("=" * 60)

    session_id = generate_session_id()
    user_id = "test_user_001"

    # Conversation flow
    messages = [
        "මට ව්‍යාපාරයක් ආරම්භ කිරීමට උදව්වක් අවශ්‍යයි",  # Sinhala: I need help starting a business
        "කාබනික එළවළු වගා කිරීම",  # Sinhala: Organic vegetable farming
        "රුපියල් ලක්ෂ 5ක් පමණ",  # Sinhala: About 500,000 rupees
        "හම්බන්තොට දිස්ත්‍රික්කයේ",  # Sinhala: In Hambantota district
    ]

    print(f"\nSession ID: {session_id}")
    print(f"User ID: {user_id}\n")

    for i, message in enumerate(messages, 1):
        print(f"\n--- Message {i} ---")
        print(f"User: {message}")

        response = requests.post(
            f"{BASE_URL}/api/chat",
            json={
                "session_id": session_id,
                "user_id": user_id,
                "message": message,
                "agent_type": "pitch_coach"
            }
        )

        result = response.json()
        print(f"Agent ({result['detected_language']}): {result['response']}")
        print(f"Complete Info: {result['has_complete_info']}")

    # Get summary
    print("\n--- Generating Summary ---")
    summary_response = requests.post(
        f"{BASE_URL}/api/chat/pitch/summary",
        json={"session_id": session_id}
    )

    summary_result = summary_response.json()
    if summary_result["success"]:
        print("\nPitch Summary:")
        print(json.dumps(summary_result["summary"], indent=2))
    else:
        print(f"Summary not ready: {summary_result['message']}")


def test_matchmaker_conversation():
    """Test conversational matchmaker agent."""
    print("\n" + "=" * 60)
    print("CONVERSATIONAL MATCHMAKER TEST")
    print("=" * 60)

    session_id = generate_session_id()
    user_id = "test_user_002"

    # Conversation flow
    messages = [
        "வணக்கம், முதலீட்டாளர்களை தேடுகிறேன்",  # Tamil: Hello, looking for investors
        "பாரம்பரிய கைவினை பொருட்கள்",  # Tamil: Traditional crafts
        "யாழ்ப்பாணத்தில்",  # Tamil: In Jaffna
        "3 இலட்சம் ரூபாய்",  # Tamil: 300,000 rupees
    ]

    print(f"\nSession ID: {session_id}")
    print(f"User ID: {user_id}\n")

    for i, message in enumerate(messages, 1):
        print(f"\n--- Message {i} ---")
        print(f"User: {message}")

        response = requests.post(
            f"{BASE_URL}/api/chat",
            json={
                "session_id": session_id,
                "user_id": user_id,
                "message": message,
                "agent_type": "matchmaker"
            }
        )

        result = response.json()
        print(f"Agent ({result['detected_language']}): {result['response']}")
        print(f"Complete Info: {result['has_complete_info']}")

    # Find matches
    print("\n--- Finding Matches ---")
    match_response = requests.post(
        f"{BASE_URL}/api/chat/match/find",
        json={"session_id": session_id}
    )

    match_result = match_response.json()
    if match_result["success"]:
        print(f"\nExplanation: {match_result['explanation']}")
        print(f"\nFound {len(match_result['matches'])} matches:")
        for match in match_result['matches']:
            print(f"\n  - {match['investor_name']}")
            print(f"    Score: {match['match_score']}")
            print(f"    Reason: {match['reason']}")


def test_english_conversation():
    """Test conversation in English."""
    print("\n" + "=" * 60)
    print("ENGLISH PITCH COACH TEST")
    print("=" * 60)

    session_id = generate_session_id()
    user_id = "test_user_003"

    messages = [
        "Hi, I want to start a food delivery business",
        "In Colombo",
        "I need about 1 million rupees",
        "To buy motorcycles and hire 5 delivery riders",
        "I expect to break even in 6 months",
    ]

    print(f"\nSession ID: {session_id}")
    print(f"User ID: {user_id}\n")

    for i, message in enumerate(messages, 1):
        print(f"\n--- Message {i} ---")
        print(f"User: {message}")

        response = requests.post(
            f"{BASE_URL}/api/chat",
            json={
                "session_id": session_id,
                "user_id": user_id,
                "message": message,
                "agent_type": "pitch_coach"
            }
        )

        result = response.json()
        print(f"Agent: {result['response']}")
        print(f"Complete: {result['has_complete_info']}")


def test_conversation_history():
    """Test getting conversation history."""
    print("\n" + "=" * 60)
    print("CONVERSATION HISTORY TEST")
    print("=" * 60)

    session_id = generate_session_id()
    user_id = "test_user_004"

    # Have a short conversation
    messages = [
        "I need help with my business pitch",
        "It's a technology startup"
    ]

    for message in messages:
        requests.post(
            f"{BASE_URL}/api/chat",
            json={
                "session_id": session_id,
                "user_id": user_id,
                "message": message,
                "agent_type": "pitch_coach"
            }
        )

    # Get history
    history_response = requests.get(
        f"{BASE_URL}/api/chat/history/{session_id}"
    )

    history = history_response.json()
    print(f"\nSession: {history['session_id']}")
    print(f"User: {history['user_id']}")
    print(f"Agent Type: {history['agent_type']}")
    print(f"\nMessages ({len(history['messages'])}):")

    for msg in history['messages']:
        print(f"  [{msg['role']}]: {msg['content'][:50]}...")


def test_session_management():
    """Test session management endpoints."""
    print("\n" + "=" * 60)
    print("SESSION MANAGEMENT TEST")
    print("=" * 60)

    user_id = "test_user_005"

    # Create multiple sessions
    for i in range(3):
        session_id = generate_session_id()
        requests.post(
            f"{BASE_URL}/api/chat",
            json={
                "session_id": session_id,
                "user_id": user_id,
                "message": f"Test message {i+1}",
                "agent_type": "pitch_coach" if i % 2 == 0 else "matchmaker"
            }
        )

    # Get all user sessions
    sessions_response = requests.get(
        f"{BASE_URL}/api/chat/sessions/{user_id}"
    )

    sessions = sessions_response.json()
    print(f"\nUser: {user_id}")
    print(f"Total Sessions: {sessions['total_count']}\n")

    for session in sessions['sessions']:
        print(f"Session: {session['session_id']}")
        print(f"  Agent: {session['agent_type']}")
        print(f"  Messages: {session['message_count']}")
        print(f"  Created: {session['created_at']}")
        print()


def test_mixed_language_conversation():
    """Test conversation with mixed languages."""
    print("\n" + "=" * 60)
    print("MIXED LANGUAGE TEST")
    print("=" * 60)

    session_id = generate_session_id()
    user_id = "test_user_006"

    messages = [
        "Hello, I need help",  # English
        "මගේ ව්‍යාපාරය කෘෂිකාර්මික",  # Sinhala: My business is agriculture
        "I need 500000 rupees",  # English
        "කුරුණෑගල දිස්ත්‍රික්කයේ",  # Sinhala: In Kurunegala district
    ]

    print(f"\nSession ID: {session_id}\n")

    for i, message in enumerate(messages, 1):
        print(f"\n--- Message {i} ---")
        print(f"User: {message}")

        response = requests.post(
            f"{BASE_URL}/api/chat",
            json={
                "session_id": session_id,
                "user_id": user_id,
                "message": message,
                "agent_type": "pitch_coach"
            }
        )

        result = response.json()
        print(f"Detected: {result['detected_language']}")
        print(f"Agent: {result['response']}")


if __name__ == "__main__":
    print("=" * 60)
    print("CONVERSATIONAL AGENTS - TEST SUITE")
    print("=" * 60)
    print("\nMake sure the server is running on http://localhost:8000")

    try:
        # Check health
        health = requests.get(f"{BASE_URL}/health")
        if health.status_code == 200:
            print("✓ Server is running\n")
        else:
            print("✗ Server error\n")
            exit(1)

        # Run tests
        test_pitch_coach_conversation()
        test_matchmaker_conversation()
        test_english_conversation()
        test_conversation_history()
        test_session_management()
        test_mixed_language_conversation()

        print("\n" + "=" * 60)
        print("ALL TESTS COMPLETED!")
        print("=" * 60)

    except requests.exceptions.ConnectionError:
        print("\n✗ Error: Could not connect to the server.")
        print("Please make sure the server is running: python main.py")
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
