import gspread
from google.oauth2.service_account import Credentials
from datetime import date
import json
import time

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

SHEET_HEADERS = [
    "Date Captured", "Published Date", "Title", "Source",
    "URL", "Category", "Signal Type", "Summary",
    "Relevance Notes", "Reviewed"
]


def get_sheet(sheet_id: str, service_account_path: str):
    """
    Connect to a Google Sheet using Service Account credentials.
    If "ContentScrapActive" tab does not exist, create it with headers.
    """
    creds = Credentials.from_service_account_file(service_account_path, scopes=SCOPES)
    client = gspread.authorize(creds)
    spreadsheet = client.open_by_key(sheet_id)

    try:
        sheet = spreadsheet.worksheet("ContentScrapActive")
    except gspread.WorksheetNotFound:
        sheet = spreadsheet.add_worksheet("ContentScrapActive", rows=2000, cols=10)
        sheet.append_row(SHEET_HEADERS)

    return sheet


def write_results(sheet, results: list[dict], signal_type: str):
    """
    Append results to the Google Sheet.
    signal_type must be one of: "Web", "Reddit", "System"
    
    Each result should have:
    - title, source, url, category
    - published_date (or will be empty)
    - summary, relevance_note
    
    Retry once after 5 seconds if write fails.
    If both attempts fail, save to logs/failed_writes_YYYY-MM-DD.json
    """
    if not results:
        return

    today = date.today().isoformat()
    rows = []

    for r in results:
        rows.append([
            today,
            r.get("published_date") or "",
            r.get("title") or "",
            r.get("source") or "",
            r.get("url") or "",
            r.get("category") or "",
            signal_type,
            r.get("summary") or "",
            r.get("relevance_note") or "",
            ""   # Reviewed — always blank, human fills this
        ])

    # Write with retry logic
    try:
        sheet.append_rows(rows, value_input_option="USER_ENTERED")
        print(f"[OK] Wrote {len(rows)} rows to sheet ({signal_type})")
    except Exception as e:
        print(f"[WARN] Sheet write failed, retrying in 5s: {e}")
        time.sleep(5)
        try:
            sheet.append_rows(rows, value_input_option="USER_ENTERED")
            print(f"[OK] Retry succeeded ({signal_type})")
        except Exception as e2:
            # Fallback: save locally so data is not lost
            import os
            from datetime import date as date_module
            log_dir = "logs"
            os.makedirs(log_dir, exist_ok=True)
            fallback_path = os.path.join(log_dir, f"failed_writes_{date_module.today().isoformat()}.json")
            with open(fallback_path, "a") as f:
                json.dump({"signal_type": signal_type, "rows": rows}, f)
                f.write("\n")
            print(f"[ERROR] Sheet write failed twice. Saved to {fallback_path}")
