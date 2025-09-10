import requests
import os

# Option 1: Set your key as an environment variable
SAFE_BROWSING_API_KEY = os.getenv("SAFE_BROWSING_API_KEY")

# Option 2 (TEMP for testing): paste your key here directly
SAFE_BROWSING_API_KEY = "AIzaSyDeJRFVD1T60yTYOKKBF82I9oRYOl6ED58"

def check_google_safe_browsing(url: str) -> dict:
    if not SAFE_BROWSING_API_KEY:
        return {
            "is_safe": None,
            "reason": "❌ API key missing",
            "details": []
        }

    api_url = f"https://safebrowsing.googleapis.com/v4/threatMatches:find?key={SAFE_BROWSING_API_KEY}"

    payload = {
        "client": {
            "clientId": "scam-detector-app",
            "clientVersion": "1.0"
        },
        "threatInfo": {
            "threatTypes": ["MALWARE", "SOCIAL_ENGINEERING", "UNWANTED_SOFTWARE"],
            "platformTypes": ["ANY_PLATFORM"],
            "threatEntryTypes": ["URL"],
            "threatEntries": [{"url": url}]
        }
    }

    try:
        response = requests.post(api_url, json=payload)
        data = response.json()

        if "matches" in data:
            return {
                "is_safe": False,
                "reason": "⚠️ Flagged by Google Safe Browsing",
                "details": data["matches"]
            }
        else:
            return {
                "is_safe": True,
                "reason": "✅ Safe according to Google Safe Browsing",
                "details": []
            }

    except Exception as e:
        return {
            "is_safe": None,
            "reason": f"❌ API error: {str(e)}",
            "details": []
        }
