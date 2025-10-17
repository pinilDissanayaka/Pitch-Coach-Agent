# Pitch Coach & Matchmaker API

AI-powered pitch analysis and investor matching system for entrepreneurs, supporting Sinhala, Tamil, and English languages.

## Features

### Pitch Coach Agent
- Automatic language detection (Sinhala, Tamil, English)
- Translation to English
- AI-powered pitch summarization:
  - Purpose
  - Amount & Use
  - Timeline & Outcome
- Text-to-speech audio generation

### AI Matchmaker Agent
- Intelligent investor matching based on:
  - District/location proximity
  - Business category alignment
  - Investment range compatibility
  - Profile completeness score
- AI-generated match reasons
- Ranked match results

## Setup

### Prerequisites
- Python 3.8+
- OpenAI API key

### Installation

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create a `.env` file:
```bash
cp .env.example .env
```

4. Add your OpenAI API key to `.env`:
```
OPENAI_API_KEY=your_actual_api_key_here
```

### Running the Server

```bash
python main.py
```

Or using uvicorn directly:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: `http://localhost:8000`

API documentation (Swagger): `http://localhost:8000/docs`

## API Endpoints

### 1. Analyze Pitch
**POST** `/api/pitch/analyze`

Analyzes a pitch text in any supported language.

**Request Body:**
```json
{
  "text": "මම කෘෂිකාර්මික ව්‍යාපාරයක් සඳහා රුපියල් ලක්ෂ 5ක් අවශ්‍යයි",
  "user_id": "user123",
  "business_category": "agriculture",
  "district": "Hambantota"
}
```

**Response:**
```json
{
  "original_text": "මම කෘෂිකාර්මික ව්‍යාපාරයක් සඳහා රුපියල් ලක්ෂ 5ක් අවශ්‍යයි",
  "detected_language": "Sinhala",
  "english_translation": "I need 500,000 rupees for agricultural business",
  "summary": {
    "purpose": "Starting an agricultural business venture",
    "amount_and_use": "500,000 LKR needed for initial setup and operations",
    "timeline_and_outcome": "Plans to establish sustainable farming operations",
    "original_language": "English"
  },
  "audio_url": "audio_output/pitch_user123_xxxxx.mp3",
  "success": true,
  "message": "Pitch processed successfully"
}
```

### 2. Find Investor Matches
**POST** `/api/match/find`

Finds matching investors for an entrepreneur.

**Request Body:**
```json
{
  "entrepreneur_profile": {
    "user_id": "user123",
    "pitch_text": "Starting organic vegetable farm",
    "business_category": "agriculture",
    "district": "Hambantota",
    "requested_amount": 500000,
    "has_image": true,
    "has_audio": true,
    "completeness_score": 90.0
  }
}
```

**Response:**
```json
{
  "entrepreneur_id": "user123",
  "matches": [
    {
      "investor_id": "inv002",
      "investor_name": "Southern Growth Fund",
      "match_score": 80.0,
      "reason": "Perfect match for agriculture in Hambantota with complete pitch materials",
      "matching_factors": [
        "Category match: agriculture",
        "Location match: Hambantota",
        "Amount fits budget: 500,000 LKR",
        "Complete profile with image and audio"
      ]
    }
  ],
  "success": true,
  "message": "Found 1 matching investors"
}
```

### 3. Download Audio
**GET** `/api/audio/{filename}`

Downloads generated pitch audio file.

### 4. Quick Analysis
**POST** `/api/pitch/quick-analyze?text=your_pitch&user_id=user123`

Simplified endpoint for quick pitch analysis.

## Usage Examples

### Python Example
```python
import requests

# Analyze pitch
response = requests.post(
    "http://localhost:8000/api/pitch/analyze",
    json={
        "text": "ආහාර ව්‍යාපාරයක් සඳහා මට රුපියල් ලක්ෂ 10ක් අවශ්‍යයි",
        "user_id": "entrepreneur001",
        "business_category": "food",
        "district": "Colombo"
    }
)
print(response.json())

# Find matches
response = requests.post(
    "http://localhost:8000/api/match/find",
    json={
        "entrepreneur_profile": {
            "user_id": "entrepreneur001",
            "pitch_text": "Starting a food business",
            "business_category": "food",
            "district": "Colombo",
            "requested_amount": 1000000,
            "has_image": True,
            "has_audio": True,
            "completeness_score": 85.0
        }
    }
)
print(response.json())
```

### cURL Examples

**Analyze Pitch:**
```bash
curl -X POST "http://localhost:8000/api/pitch/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "மண்பாண்ட வியாபாரத்திற்கு 3 இலட்சம் ரூபாய் தேவை",
    "user_id": "user456",
    "business_category": "crafts",
    "district": "Jaffna"
  }'
```

**Find Matches:**
```bash
curl -X POST "http://localhost:8000/api/match/find" \
  -H "Content-Type: application/json" \
  -d '{
    "entrepreneur_profile": {
      "user_id": "user456",
      "pitch_text": "Traditional pottery business",
      "business_category": "crafts",
      "district": "Jaffna",
      "requested_amount": 300000,
      "has_image": true,
      "has_audio": false,
      "completeness_score": 70.0
    }
  }'
```

## Business Categories

Supported categories:
- `agriculture`
- `crafts`
- `food`
- `technology`
- `retail`
- `services`
- `manufacturing`
- `other`

## Project Structure

```
.
├── main.py                 # FastAPI application
├── models.py              # Pydantic models
├── pitch_coach_agent.py   # Pitch analysis agent
├── matchmaker_agent.py    # Investor matching agent
├── translator.py          # Translation utilities
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── .gitignore            # Git ignore rules
└── audio_output/         # Generated audio files (created automatically)
```

## Configuration

All sensitive configuration is stored in `.env`:

```
OPENAI_API_KEY=your_openai_api_key_here
```

## Technologies Used

- **FastAPI**: Modern web framework for building APIs
- **OpenAI API**: GPT-4 for analysis, TTS for audio generation
- **Google Translate**: Language detection and translation
- **Pydantic**: Data validation and serialization
- **Uvicorn**: ASGI server

## Features in Detail

### Language Support
The system automatically detects and translates:
- Sinhala (සිංහල)
- Tamil (தமிழ்)
- English

### Match Scoring Algorithm
Investors are scored based on:
1. **Business Category Match** (30 points)
2. **District/Location Match** (25 points)
3. **Investment Amount Range** (25 points)
4. **Profile Completeness** (20 points)

Total score: 0-100

### Audio Generation
Uses OpenAI's TTS (Text-to-Speech) model to create natural-sounding audio summaries of pitches.

## Error Handling

The API includes comprehensive error handling:
- Invalid requests return 400 status codes
- Missing resources return 404 status codes
- Server errors return 500 status codes with details

## Development

To run in development mode with auto-reload:

```bash
uvicorn main:app --reload
```

## Testing

Access the interactive API documentation at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## License

MIT License

## Support

For issues or questions, please create an issue in the repository.
# Pitch-Coach-Agent
