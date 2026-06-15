import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID")
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET")
REDDIT_USER_AGENT = os.getenv("REDDIT_USER_AGENT", "legalboards-intel-bot/1.0")
GOOGLE_SERVICE_ACCOUNT_JSON = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON")
GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID")

REQUIRED = [
    ("GEMINI_API_KEY", GEMINI_API_KEY),
    ("GOOGLE_SERVICE_ACCOUNT_JSON", GOOGLE_SERVICE_ACCOUNT_JSON),
    ("GOOGLE_SHEET_ID", GOOGLE_SHEET_ID),
]

for name, value in REQUIRED:
    if not value:
        raise EnvironmentError(f"Missing required environment variable: {name}")

# Note: Reddit credentials are optional for now (Reddit functionality disabled)

if __name__ == "__main__":
    print("✓ All required environment variables are set:")
    print(f"  GEMINI_API_KEY: {'***' + GEMINI_API_KEY[-4:] if GEMINI_API_KEY else 'NOT SET'}")
    print(f"  GOOGLE_SERVICE_ACCOUNT_JSON: {GOOGLE_SERVICE_ACCOUNT_JSON}")
    print(f"  GOOGLE_SHEET_ID: {GOOGLE_SHEET_ID}")
    print(f"\n✓ Note: Reddit credentials are optional (Reddit functionality currently disabled)")
    print(f"  REDDIT_CLIENT_ID: {REDDIT_CLIENT_ID[:10] + '***' if REDDIT_CLIENT_ID else 'NOT SET (OK)'}")
