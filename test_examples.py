"""
Example test scripts to demonstrate API usage.
Run the server first: python main.py
"""

import requests
import json

BASE_URL = "http://localhost:8000"


def test_health_check():
    """Test health check endpoint."""
    print("\n=== Health Check ===")
    response = requests.get(f"{BASE_URL}/health")
    print(json.dumps(response.json(), indent=2))


def test_pitch_analysis_sinhala():
    """Test pitch analysis with Sinhala text."""
    print("\n=== Pitch Analysis (Sinhala) ===")

    payload = {
        "text": "මම කෘෂිකාර්මික ව්‍යාපාරයක් සඳහා රුපියල් ලක්ෂ 5ක් අවශ්‍යයි. "
                "මම කාබනික එළවළු වගා කිරීමට අදහස් කරමි. මාස 6ක් ඇතුළත මට ලාභ ලැබෙනු ඇත.",
        "user_id": "user_sinhala_001",
        "business_category": "agriculture",
        "district": "Hambantota"
    }

    response = requests.post(f"{BASE_URL}/api/pitch/analyze", json=payload)
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))


def test_pitch_analysis_tamil():
    """Test pitch analysis with Tamil text."""
    print("\n=== Pitch Analysis (Tamil) ===")

    payload = {
        "text": "மண்பாண்ட வியாபாரத்திற்கு 3 இலட்சம் ரூபாய் தேவை. "
                "பாரம்பரிய கைவினை பொருட்களை உற்பத்தி செய்ய திட்டமிட்டுள்ளேன்.",
        "user_id": "user_tamil_001",
        "business_category": "crafts",
        "district": "Jaffna"
    }

    response = requests.post(f"{BASE_URL}/api/pitch/analyze", json=payload)
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))


def test_pitch_analysis_english():
    """Test pitch analysis with English text."""
    print("\n=== Pitch Analysis (English) ===")

    payload = {
        "text": "I need 1 million rupees to start a food delivery service in Colombo. "
                "I plan to hire 5 delivery riders and launch within 3 months. "
                "Expected to break even in 6 months with projected monthly revenue of 500,000 LKR.",
        "user_id": "user_english_001",
        "business_category": "services",
        "district": "Colombo"
    }

    response = requests.post(f"{BASE_URL}/api/pitch/analyze", json=payload)
    print(json.dumps(response.json(), indent=2))


def test_investor_matching():
    """Test investor matching."""
    print("\n=== Investor Matching ===")

    payload = {
        "entrepreneur_profile": {
            "user_id": "entrepreneur_001",
            "pitch_text": "Starting organic vegetable farm with modern irrigation",
            "business_category": "agriculture",
            "district": "Hambantota",
            "requested_amount": 500000,
            "has_image": True,
            "has_audio": True,
            "completeness_score": 90.0
        }
    }

    response = requests.post(f"{BASE_URL}/api/match/find", json=payload)
    result = response.json()

    print(f"Found {len(result['matches'])} matches:")
    for match in result['matches']:
        print(f"\n  Investor: {match['investor_name']}")
        print(f"  Score: {match['match_score']}")
        print(f"  Reason: {match['reason']}")
        print(f"  Factors: {', '.join(match['matching_factors'])}")


def test_quick_analysis():
    """Test quick analysis endpoint."""
    print("\n=== Quick Analysis ===")

    params = {
        "text": "Technology startup needs 2 million for app development",
        "user_id": "quick_test_001"
    }

    response = requests.post(f"{BASE_URL}/api/pitch/quick-analyze", params=params)
    print(json.dumps(response.json(), indent=2))


def test_complete_workflow():
    """Test complete workflow: analyze pitch then find matches."""
    print("\n=== Complete Workflow ===")

    # Step 1: Analyze pitch
    print("\n1. Analyzing pitch...")
    pitch_payload = {
        "text": "ආහාර සැකසුම් ව්‍යාපාරයක් සඳහා මට රුපියල් මිලියන 2ක් අවශ්‍යයි. "
                "මම කොළඹ දිස්ත්‍රික්කයේ කෙටි ආහාර නිෂ්පාදන කර්මාන්ත ශාලාවක් ආරම්භ කිරීමට අදහස් කරමි.",
        "user_id": "workflow_test_001",
        "business_category": "food",
        "district": "Colombo"
    }

    pitch_response = requests.post(f"{BASE_URL}/api/pitch/analyze", json=pitch_payload)
    pitch_result = pitch_response.json()

    print(f"Detected Language: {pitch_result['detected_language']}")
    print(f"Summary Purpose: {pitch_result['summary']['purpose']}")

    # Step 2: Find matches
    print("\n2. Finding investor matches...")
    match_payload = {
        "entrepreneur_profile": {
            "user_id": "workflow_test_001",
            "pitch_text": pitch_result['english_translation'],
            "business_category": "food",
            "district": "Colombo",
            "requested_amount": 2000000,
            "has_image": True,
            "has_audio": True,
            "completeness_score": 95.0
        }
    }

    match_response = requests.post(f"{BASE_URL}/api/match/find", json=match_payload)
    match_result = match_response.json()

    print(f"\nTop Match: {match_result['matches'][0]['investor_name']}")
    print(f"Score: {match_result['matches'][0]['match_score']}")
    print(f"Reason: {match_result['matches'][0]['reason']}")


if __name__ == "__main__":
    print("=" * 60)
    print("Pitch Coach & Matchmaker API - Test Examples")
    print("=" * 60)
    print("\nMake sure the server is running on http://localhost:8000")
    print("Start with: python main.py")

    try:
        # Run tests
        test_health_check()
        test_pitch_analysis_sinhala()
        test_pitch_analysis_tamil()
        test_pitch_analysis_english()
        test_investor_matching()
        test_quick_analysis()
        test_complete_workflow()

        print("\n" + "=" * 60)
        print("All tests completed!")
        print("=" * 60)

    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to the server.")
        print("Please make sure the server is running: python main.py")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
