# Conversational AI Agents - User Guide

## Overview

The system now includes **conversational AI agents** that can chat naturally with users in Sinhala, Tamil, and English. Instead of submitting a complete pitch at once, users can have a natural back-and-forth conversation with the AI to develop their ideas.

## Features

### Conversational Pitch Coach
- Natural conversation to help develop business pitches
- Asks clarifying questions to understand the business better
- Supports Sinhala, Tamil, and English
- Maintains conversation context across messages
- Extracts structured information automatically
- Generates pitch summaries when enough information is gathered

### Conversational Matchmaker
- Helps find investors through natural dialogue
- Understands business needs conversationally
- Asks relevant questions about business type, location, funding needs
- Provides personalized investor matches
- Explains why investors are good matches

## How It Works

### 1. Start a Conversation

Each conversation requires:
- **session_id**: Unique identifier for the conversation
- **user_id**: User identifier
- **agent_type**: Either "pitch_coach" or "matchmaker"

The system automatically:
- Detects the language you're speaking (Sinhala/Tamil/English)
- Translates messages if needed
- Responds in your language
- Maintains conversation history

### 2. Chat Naturally

You can:
- Start with vague ideas and refine them through conversation
- Switch languages mid-conversation
- Ask questions
- Provide information gradually
- Get guidance and encouragement

### 3. Get Results

Once enough information is gathered:
- **Pitch Coach**: Generate a structured pitch summary
- **Matchmaker**: Find matching investors with explanations

## API Endpoints

### Chat with Agent
**POST** `/api/chat`

Start or continue a conversation.

```json
{
  "session_id": "session_123",
  "user_id": "user_456",
  "message": "මට කෘෂිකාර්මික ව්‍යාපාරයක් සඳහා මුදලක් අවශ්‍යයි",
  "agent_type": "pitch_coach"
}
```

**Response:**
```json
{
  "session_id": "session_123",
  "response": "ඉතා සතුටුයි! කෘෂිකාර්මික ව්‍යාපාරය ගැන තවත් විස්තර කියන්න...",
  "detected_language": "Sinhala",
  "original_message": "මට කෘෂිකාර්මික ව්‍යාපාරයක් සඳහා මුදලක් අවශ්‍යයි",
  "has_complete_info": false,
  "success": true
}
```

### Get Conversation History
**GET** `/api/chat/history/{session_id}`

Retrieve full conversation history.

**Response:**
```json
{
  "session_id": "session_123",
  "user_id": "user_456",
  "agent_type": "pitch_coach",
  "messages": [
    {
      "role": "user",
      "content": "I need help with my business",
      "timestamp": "2025-01-15T10:30:00",
      "language": "en"
    },
    {
      "role": "assistant",
      "content": "I'd be happy to help! Tell me about your business idea.",
      "timestamp": "2025-01-15T10:30:05",
      "language": "en"
    }
  ],
  "context": {}
}
```

### Get User Sessions
**GET** `/api/chat/sessions/{user_id}`

Get all sessions for a user.

**Response:**
```json
{
  "sessions": [
    {
      "session_id": "session_123",
      "user_id": "user_456",
      "agent_type": "pitch_coach",
      "message_count": 8,
      "created_at": "2025-01-15T10:30:00",
      "last_updated": "2025-01-15T10:45:00",
      "has_complete_info": true
    }
  ],
  "total_count": 1
}
```

### Generate Pitch Summary
**POST** `/api/chat/pitch/summary`

Generate structured summary from pitch coach conversation.

```json
{
  "session_id": "session_123"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Summary generated successfully",
  "summary": {
    "purpose": "Start organic vegetable farm in Hambantota",
    "amount_and_use": "500,000 LKR for land preparation and seeds",
    "timeline_and_outcome": "First harvest in 3 months, sustainable income within 6 months",
    "original_language": "English"
  }
}
```

### Find Investor Matches
**POST** `/api/chat/match/find`

Find matching investors from matchmaker conversation.

```json
{
  "session_id": "session_456"
}
```

**Response:**
```json
{
  "session_id": "session_456",
  "matches": [
    {
      "investor_name": "Southern Growth Fund",
      "match_score": 85.0,
      "reason": "Perfect match for agriculture in Hambantota district",
      "factors": [
        "Category match: agriculture",
        "Location match: Hambantota",
        "Amount fits budget: 500,000 LKR"
      ]
    }
  ],
  "explanation": "Great news! I found some excellent investors who are specifically interested in agricultural ventures in your area.",
  "success": true
}
```

### Delete Session
**DELETE** `/api/chat/session/{session_id}`

Clear a conversation session.

**Response:**
```json
{
  "session_id": "session_123",
  "exists": false,
  "message": "Session deleted successfully"
}
```

## Usage Examples

### Python Example - Pitch Coach Conversation

```python
import requests
import uuid

BASE_URL = "http://localhost:8000"

# Generate unique session ID
session_id = f"session_{uuid.uuid4().hex[:8]}"
user_id = "user_001"

# Have a conversation
messages = [
    "හෙලෝ, මට ව්‍යාපාරයක් ආරම්භ කිරීමට උදව්වක් අවශ්‍යයි",  # Hello, I need help starting a business
    "කාබනික එළවළු වගා කිරීම",  # Organic vegetable farming
    "රුපියල් ලක්ෂ 5ක්",  # 500,000 rupees
    "හම්බන්තොට දිස්ත්‍රික්කයේ"  # In Hambantota district
]

for message in messages:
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
    print(f"You: {message}")
    print(f"Agent: {result['response']}\n")

# Generate summary
summary_response = requests.post(
    f"{BASE_URL}/api/chat/pitch/summary",
    json={"session_id": session_id}
)
print("Summary:", summary_response.json())
```

### Python Example - Matchmaker Conversation

```python
import requests
import uuid

BASE_URL = "http://localhost:8000"

session_id = f"session_{uuid.uuid4().hex[:8]}"
user_id = "user_002"

messages = [
    "I'm looking for investors for my business",
    "It's a food business",
    "In Colombo",
    "I need about 1 million rupees"
]

for message in messages:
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
    print(f"You: {message}")
    print(f"Agent: {result['response']}\n")

# Find matches
match_response = requests.post(
    f"{BASE_URL}/api/chat/match/find",
    json={"session_id": session_id}
)
matches = match_response.json()
print(f"Matches found: {len(matches['matches'])}")
for match in matches['matches']:
    print(f"  - {match['investor_name']}: {match['match_score']}%")
```

### cURL Example

```bash
# Start conversation
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "my_session_001",
    "user_id": "user_123",
    "message": "I want to start a technology business",
    "agent_type": "pitch_coach"
  }'

# Get conversation history
curl "http://localhost:8000/api/chat/history/my_session_001"

# Generate summary
curl -X POST "http://localhost:8000/api/chat/pitch/summary" \
  -H "Content-Type: application/json" \
  -d '{"session_id": "my_session_001"}'
```

## Conversation Flow Examples

### Pitch Coach Flow

1. **User**: "මට උදව්වක් ඕනේ" (I need help)
   **Agent**: "Sure! I'm here to help you develop your business pitch. What kind of business are you thinking about?"

2. **User**: "කෘෂිකාර්මික" (Agricultural)
   **Agent**: "Great! Agriculture is important. Can you tell me more specifically what you plan to do?"

3. **User**: "කාබනික එළවළු" (Organic vegetables)
   **Agent**: "Excellent! How much funding do you need to get started?"

4. **User**: "ලක්ෂ 5ක්" (500,000)
   **Agent**: "And where are you planning to set this up?"

5. **User**: "හම්බන්තොට" (Hambantota)
   **Agent**: "Perfect! I have enough information now. Would you like me to generate a summary?"

### Matchmaker Flow

1. **User**: "Find investors"
   **Agent**: "I'd be happy to help match you with investors! What type of business do you have?"

2. **User**: "Food business"
   **Agent**: "Interesting! What district are you located in?"

3. **User**: "Colombo"
   **Agent**: "And how much funding are you looking for?"

4. **User**: "1 million rupees"
   **Agent**: "Great! Let me find matching investors for your food business in Colombo."

## Best Practices

1. **Session Management**
   - Use unique session IDs for each conversation
   - Store session IDs to continue conversations later
   - Clean up old sessions when done

2. **Natural Conversation**
   - Users don't need to provide all information at once
   - The AI will ask clarifying questions
   - Users can provide information in any order

3. **Language Handling**
   - The system automatically detects language
   - Users can switch languages mid-conversation
   - Responses are always in the detected language

4. **Error Handling**
   - Check `has_complete_info` to know when enough info is gathered
   - Handle cases where summary/matching isn't ready yet
   - Provide feedback to users to continue the conversation

## Testing

Run the provided test suite:

```bash
python chat_examples.py
```

This will test:
- Pitch coach conversations in multiple languages
- Matchmaker conversations
- Session management
- Conversation history
- Mixed language conversations

## Integration Tips

### Frontend Integration

```javascript
// Example chat component
async function sendMessage(sessionId, userId, message, agentType) {
  const response = await fetch('http://localhost:8000/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      session_id: sessionId,
      user_id: userId,
      message: message,
      agent_type: agentType
    })
  });

  const result = await response.json();
  return result;
}

// Check if ready for summary/matching
if (result.has_complete_info) {
  // Show button to generate summary or find matches
}
```

### Mobile App Integration

```dart
// Flutter example
Future<ChatResponse> sendMessage(String message) async {
  final response = await http.post(
    Uri.parse('$baseUrl/api/chat'),
    headers: {'Content-Type': 'application/json'},
    body: jsonEncode({
      'session_id': sessionId,
      'user_id': userId,
      'message': message,
      'agent_type': 'pitch_coach',
    }),
  );

  return ChatResponse.fromJson(jsonDecode(response.body));
}
```

## Troubleshooting

**Q: Agent responds in wrong language**
- The system auto-detects language. If detection fails, it defaults to English.

**Q: Summary not generating**
- Ensure conversation has enough information (purpose, amount, location, etc.)
- Check `has_complete_info` flag in responses

**Q: Sessions not persisting**
- Sessions are stored in memory by default
- For production, implement database storage

**Q: Matches not found**
- Make sure you're using a matchmaker session
- Provide business category, location, and amount

## Next Steps

1. Integrate chat UI in your frontend
2. Add persistence layer for sessions (database)
3. Customize agent prompts for your use case
4. Add more investor profiles
5. Implement user authentication
6. Add analytics and monitoring
