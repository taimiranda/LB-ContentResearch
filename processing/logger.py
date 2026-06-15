import os
from datetime import datetime

LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)


def log_parse_error(query: str, raw_text: str, error: str):
    """Log JSON parsing failures with full context."""
    log_path = os.path.join(LOG_DIR, "parse_errors.log")
    with open(log_path, "a") as f:
        f.write(f"\n{'='*60}\n")
        f.write(f"Time: {datetime.utcnow().isoformat()}\n")
        f.write(f"Query: {query}\n")
        f.write(f"Error: {error}\n")
        f.write(f"Raw response:\n{raw_text}\n")
