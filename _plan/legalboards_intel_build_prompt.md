# Build Prompt: Legalboards Daily Legal Intelligence System

## Project Overview

Build a locally-run Python script that executes once daily via cron. It searches for legal industry content across web sources and Reddit, uses the Gemini API to filter and categorize results, and writes structured rows to a Google Sheet.

This is a **capture-only system**. No content is generated, no editorial decisions are made. A human reviews the sheet and decides what to do with the results.

---

## Tech Stack

- **Language:** Python 3.10+
- **Scheduler:** cron (macOS/Linux) — the script itself has no internal scheduler
- **AI:** Google Gemini API (`gemini-2.0-flash`) for filtering and categorization
- **Web Search:** Gemini API with Google Search grounding enabled (built-in, no extra API needed)
- **Reddit:** PRAW (Python Reddit API Wrapper) using Reddit's official API
- **Google Sheets:** `gspread` + `google-auth` libraries
- **Environment:** Local machine, credentials stored in `.env` file
- **Dependencies managed via:** `requirements.txt`

---

## Important: Two Different Google Auth Flows

This project uses Google APIs in two distinct ways. Do not confuse them:

| Purpose | Auth Method | Credential |
|---|---|---|
| Gemini AI + Google Search grounding | Gemini API key | `GEMINI_API_KEY` in `.env` |
| Google Sheets read/write | Service Account JSON | `GOOGLE_SERVICE_ACCOUNT_JSON` path in `.env` |

These are completely separate. The Gemini API key does not grant Sheets access, and the Service Account does not grant Gemini access.

---

## Project Structure

```
legalboards-intel/
├── main.py                  # Entry point — orchestrates the full daily run
├── config.py                # Loads .env vars, defines constants
├── sources/
│   ├── web_search.py        # Gemini API web search with Google Search grounding
│   └── reddit.py            # Reddit API pulls via PRAW
├── processing/
│   └── filter.py            # Gemini API relevance filtering + categorization
├── output/
│   └── sheets.py            # Google Sheets write logic
├── prompts/
│   └── system_context.md    # The Legalboards context document (attached separately)
├── logs/                    # Created at runtime
├── .env                     # API keys (never committed)
├── .env.example             # Template showing required keys
├── requirements.txt
└── README.md
```

---

## Environment Variables (.env)

```
GEMINI_API_KEY=your_gemini_api_key_here
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
REDDIT_USER_AGENT=legalboards-intel-bot/1.0
GOOGLE_SERVICE_ACCOUNT_JSON=path/to/service_account.json
GOOGLE_SHEET_ID=your_google_sheet_id
```

---

## Step 1 — Web Search Module (`sources/web_search.py`)

Use the Gemini API with **Google Search grounding** enabled. This allows Gemini to search the live web natively — no external search API required.

**Model:** `gemini-2.0-flash`
**Grounding tool:** `google_search` (built into the Gemini SDK)

### Search Queries to Run

Run ALL of the following queries. Each is tagged with its category for downstream use.

```python
WEB_SEARCH_QUERIES = [
    # Category: Legal Workflow Trends
    {"query": "legal case management law firms 2025", "category": "Legal Workflow Trends"},
    {"query": "legal project management software trends", "category": "Legal Workflow Trends"},
    {"query": "law firm matter management", "category": "Legal Workflow Trends"},
    {"query": "legal operations law firm efficiency", "category": "Legal Workflow Trends"},
    {"query": "law firm workflow problems", "category": "Legal Workflow Trends"},

    # Category: Legal AI & Technology Adoption
    {"query": "legal AI law firm adoption 2025", "category": "Legal AI & Tech"},
    {"query": "legal technology law firm software", "category": "Legal AI & Tech"},
    {"query": "law firm automation tools", "category": "Legal AI & Tech"},
    {"query": "AI paralegal tools law firm", "category": "Legal AI & Tech"},
    {"query": "legal tech news this week", "category": "Legal AI & Tech"},

    # Category: Office Manager & Paralegal Topics
    {"query": "paralegal productivity challenges law firm", "category": "Office Manager & Paralegal Topics"},
    {"query": "law firm office manager tools software", "category": "Office Manager & Paralegal Topics"},
    {"query": "paralegal workflow management", "category": "Office Manager & Paralegal Topics"},
    {"query": "law office operations staff challenges", "category": "Office Manager & Paralegal Topics"},

    # Category: Clio Ecosystem
    {"query": "Clio Manage update news", "category": "Clio Ecosystem"},
    {"query": "Clio law firm integration partner", "category": "Clio Ecosystem"},
    {"query": "Clio legal software announcement", "category": "Clio Ecosystem"},
    {"query": "Clio app marketplace legal tech", "category": "Clio Ecosystem"},

    # Category: Legalboards Mentions
    {"query": "Legalboards law firm workflow", "category": "Legalboards Mentions"},
    {"query": "Legalboards review legal software", "category": "Legalboards Mentions"},
    {"query": "Legalboards Clio integration", "category": "Legalboards Mentions"},
]
```

### Gemini API Call for Web Search

```python
import google.generativeai as genai
import json
import re

genai.configure(api_key=GEMINI_API_KEY)

SEARCH_SYSTEM_PROMPT = """You are a legal industry research assistant for Legalboards,
a visual workflow management platform for law firms.

Your task: search the web using the provided query and return up to 5 relevant results.

Return ONLY a valid JSON array. No explanation, no preamble, no markdown, no backticks.

Each item in the array must have exactly these fields:
{
  "title": "Article or post title",
  "url": "Direct URL to the content",
  "source": "Publication or website name",
  "published_date": "Date string if visible, else null",
  "summary": "2-3 sentence neutral summary of what the content says",
  "relevance_note": "1 sentence on why this matters for Legalboards"
}

Filter OUT and do not include:
- Court case summaries with no law firm operational angle
- Academic or bar association theory with no practice implications
- Content from legalboards.com itself
- Generic SEO articles with no real substance
- Anything not about law firm operations, legal technology, or legal industry trends

If fewer than 5 results are worth including, return only the ones that qualify.
If nothing is relevant, return an empty array: []

Return ONLY valid JSON. Nothing else."""


def run_web_search(query: str, category: str) -> list[dict]:
    model = genai.GenerativeModel(
        model_name="gemini-2.0-flash",
        tools="google_search",        # Enable Google Search grounding
        system_instruction=SEARCH_SYSTEM_PROMPT
    )

    try:
        response = model.generate_content(query)
        raw_text = response.text.strip()

        # Strip markdown code fences if Gemini adds them despite instructions
        raw_text = re.sub(r"^```(?:json)?\s*", "", raw_text)
        raw_text = re.sub(r"\s*```$", "", raw_text)

        results = json.loads(raw_text)

        # Ensure it's a list
        if not isinstance(results, list):
            results = []

        # Tag each result with its category
        for r in results:
            r["category"] = category

        return results

    except json.JSONDecodeError as e:
        log_parse_error(query, raw_text, str(e))
        return []
    except Exception as e:
        print(f"[ERROR] Web search failed for '{query}': {e}")
        return []
```

### Deduplication

After collecting all web search results across all queries, deduplicate by URL. Use a `seen_urls` set maintained in `main.py` across the full run.

---

## Step 2 — Reddit Module (`sources/reddit.py`)

Use PRAW to pull posts from the last 24 hours. Pull broadly — do not keyword filter inside Reddit. Let Gemini filter for relevance in the next step.

### Subreddits & Settings

```python
import praw
from datetime import datetime, timedelta, timezone

SUBREDDITS = [
    {"name": "paralegal",   "category": "Office Manager & Paralegal Topics"},
    {"name": "Lawyertalk",  "category": "Legal Workflow Trends"},
    {"name": "LawFirm",     "category": "Legal Workflow Trends"},
    {"name": "legaltech",   "category": "Legal AI & Tech"},
    {"name": "LegalAdvice", "category": "Office Manager & Paralegal Topics"},  # pain signals only
]

POST_LIMIT = 50        # Posts to fetch per subreddit before time filtering
MIN_SCORE = 2          # Skip posts with very low engagement
LOOKBACK_HOURS = 24    # Only posts from the last 24 hours
```

### Pull Logic

```python
def get_reddit_posts(reddit_client) -> list[dict]:
    cutoff = datetime.now(timezone.utc) - timedelta(hours=LOOKBACK_HOURS)
    all_posts = []

    for sub_config in SUBREDDITS:
        try:
            subreddit = reddit_client.subreddit(sub_config["name"])

            for post in subreddit.new(limit=POST_LIMIT):
                post_time = datetime.fromtimestamp(post.created_utc, tz=timezone.utc)

                if post_time < cutoff:
                    continue
                if post.score < MIN_SCORE:
                    continue

                all_posts.append({
                    "title": post.title,
                    "body": post.selftext[:1000] if post.selftext else "",
                    "url": f"https://reddit.com{post.permalink}",
                    "source": f"r/{sub_config['name']}",
                    "published_date": post_time.strftime("%Y-%m-%d"),
                    "score": post.score,
                    "category_hint": sub_config["category"],
                })

        except Exception as e:
            print(f"[ERROR] Failed to pull r/{sub_config['name']}: {e}")
            continue

        time.sleep(1)  # Brief pause between subreddits

    return all_posts
```

---

## Step 3 — Reddit Filtering Module (`processing/filter.py`)

After pulling Reddit posts, send them to Gemini in batches for relevance filtering and categorization. Do not filter inline — collect all posts first, then batch.

### Batch Filter via Gemini

```python
import google.generativeai as genai
import json
import re

REDDIT_FILTER_SYSTEM_PROMPT = """You are a content filter for Legalboards, a visual workflow 
management platform for law firms. Legalboards serves paralegals and office managers in 
5-50 staff law firms in the US and Canada.

You will receive a numbered list of Reddit posts. Decide which are relevant to capture.

RELEVANT — include if the post relates to any of:
- Law firm workflow, case management, or matter tracking
- Paralegal or office manager daily challenges, tools, or software discussions
- Legal technology or practice management software (including Clio, MyCase, etc.)
- Productivity, burnout, or operations in law firms
- Any mention of Legalboards

NOT RELEVANT — exclude if the post is:
- A client asking for legal advice on a personal situation
- A court case or legal outcome discussion with no operational angle
- Pure career venting with no tool, workflow, or operational signal
- Unrelated to law firm operations entirely

Return ONLY a valid JSON array containing only the relevant posts.
No preamble, no explanation, no markdown, no backticks.

Each item must have exactly these fields:
{
  "post_number": 1,
  "summary": "2-3 sentence neutral summary of what the post says",
  "relevance_note": "1 sentence on why this is relevant to Legalboards",
  "category": "one of: Legal Workflow Trends / Legal AI & Tech / Office Manager & Paralegal Topics / Clio Ecosystem / Legalboards Mentions"
}

If none are relevant, return: []
Return ONLY valid JSON. Nothing else."""


def filter_reddit_posts(posts: list[dict]) -> list[dict]:
    model = genai.GenerativeModel(
        model_name="gemini-2.0-flash",
        system_instruction=REDDIT_FILTER_SYSTEM_PROMPT
    )

    BATCH_SIZE = 10
    relevant_posts = []

    for i in range(0, len(posts), BATCH_SIZE):
        batch = posts[i:i + BATCH_SIZE]

        posts_text = "\n\n".join([
            f"POST {j+1}:\nTitle: {p['title']}\nSubreddit: {p['source']}\nBody: {p['body']}"
            for j, p in enumerate(batch)
        ])

        try:
            response = model.generate_content(
                f"Filter these Reddit posts:\n\n{posts_text}"
            )
            raw_text = response.text.strip()

            # Strip markdown fences if present
            raw_text = re.sub(r"^```(?:json)?\s*", "", raw_text)
            raw_text = re.sub(r"\s*```$", "", raw_text)

            filtered = json.loads(raw_text)

            if not isinstance(filtered, list):
                continue

            for item in filtered:
                idx = item.get("post_number", 0) - 1
                if 0 <= idx < len(batch):
                    original = batch[idx]
                    relevant_posts.append({
                        "title": original["title"],
                        "url": original["url"],
                        "source": original["source"],
                        "published_date": original["published_date"],
                        "summary": item.get("summary", ""),
                        "relevance_note": item.get("relevance_note", ""),
                        "category": item.get("category", original["category_hint"]),
                    })

        except json.JSONDecodeError as e:
            log_parse_error(f"reddit_batch_{i//BATCH_SIZE + 1}", raw_text, str(e))
            continue
        except Exception as e:
            print(f"[ERROR] Reddit filter batch {i//BATCH_SIZE + 1} failed: {e}")
            continue

        time.sleep(1)

    return relevant_posts
```

---

## Step 4 — Google Sheets Output (`output/sheets.py`)

Use a Google Service Account for authentication. The sheet must already exist and be shared with the service account email before running.

### Sheet Structure

Write to a tab named `Intelligence Feed`. If the tab does not exist, create it with headers.

**Columns (in order):**

| Column | Header |
|---|---|
| A | Date Captured |
| B | Published Date |
| C | Title |
| D | Source |
| E | URL |
| F | Category |
| G | Signal Type |
| H | Summary |
| I | Relevance Notes |
| J | Reviewed |

### Write Logic

```python
import gspread
from google.oauth2.service_account import Credentials
from datetime import date, datetime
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
    creds = Credentials.from_service_account_file(service_account_path, scopes=SCOPES)
    client = gspread.authorize(creds)
    spreadsheet = client.open_by_key(sheet_id)

    try:
        sheet = spreadsheet.worksheet("Intelligence Feed")
    except gspread.WorksheetNotFound:
        sheet = spreadsheet.add_worksheet("Intelligence Feed", rows=2000, cols=10)
        sheet.append_row(SHEET_HEADERS)

    return sheet


def write_results(sheet, results: list[dict], signal_type: str):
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

    # Write with retry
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
            fallback_path = f"logs/failed_writes_{date.today().isoformat()}.json"
            with open(fallback_path, "a") as f:
                json.dump({"signal_type": signal_type, "rows": rows}, f)
                f.write("\n")
            print(f"[ERROR] Sheet write failed twice. Saved to {fallback_path}")
```

---

## Step 5 — Error Logging Helper (`processing/logger.py`)

```python
import os
from datetime import datetime

LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)


def log_parse_error(query: str, raw_text: str, error: str):
    log_path = os.path.join(LOG_DIR, "parse_errors.log")
    with open(log_path, "a") as f:
        f.write(f"\n{'='*60}\n")
        f.write(f"Time: {datetime.utcnow().isoformat()}\n")
        f.write(f"Query: {query}\n")
        f.write(f"Error: {error}\n")
        f.write(f"Raw response:\n{raw_text}\n")
```

Import `log_parse_error` from this module in both `web_search.py` and `filter.py`.

---

## Step 6 — Main Orchestrator (`main.py`)

```python
import json
import time
import os
from datetime import date

import praw
import google.generativeai as genai

from config import (
    GEMINI_API_KEY,
    REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USER_AGENT,
    GOOGLE_SERVICE_ACCOUNT_JSON, GOOGLE_SHEET_ID
)
from sources.web_search import run_web_search, WEB_SEARCH_QUERIES
from sources.reddit import get_reddit_posts
from processing.filter import filter_reddit_posts
from output.sheets import get_sheet, write_results

os.makedirs("logs", exist_ok=True)

def main():
    print(f"=== Legalboards Intel Run — {date.today().isoformat()} ===")

    # Init Gemini
    genai.configure(api_key=GEMINI_API_KEY)

    # Init Reddit
    reddit = praw.Reddit(
        client_id=REDDIT_CLIENT_ID,
        client_secret=REDDIT_CLIENT_SECRET,
        user_agent=REDDIT_USER_AGENT
    )

    # Init Google Sheet
    sheet = get_sheet(GOOGLE_SHEET_ID, GOOGLE_SERVICE_ACCOUNT_JSON)

    total_written = 0

    # --- WEB SEARCH ---
    print("\n[1/2] Running web searches...")
    web_results = []
    seen_urls = set()

    for query_config in WEB_SEARCH_QUERIES:
        print(f"  → {query_config['query']}")
        results = run_web_search(query_config["query"], query_config["category"])

        for r in results:
            if r.get("url") and r["url"] not in seen_urls:
                seen_urls.add(r["url"])
                web_results.append(r)

        time.sleep(2)  # Pause between Gemini calls

    print(f"  Found {len(web_results)} unique web results")
    write_results(sheet, web_results, signal_type="Web")
    total_written += len(web_results)

    # --- REDDIT ---
    print("\n[2/2] Pulling Reddit posts...")
    raw_posts = get_reddit_posts(reddit)
    print(f"  Pulled {len(raw_posts)} raw posts, filtering with Gemini...")
    reddit_results = filter_reddit_posts(raw_posts)
    print(f"  {len(reddit_results)} relevant posts kept")
    write_results(sheet, reddit_results, signal_type="Reddit")
    total_written += len(reddit_results)

    # Write system row if nothing was found
    if total_written == 0:
        write_results(sheet, [{
            "title": "No results found",
            "url": "",
            "source": "System",
            "published_date": date.today().isoformat(),
            "summary": "The script ran successfully but found no relevant results today.",
            "relevance_note": "",
            "category": "System",
        }], signal_type="System")

    print(f"\n=== Done. Total rows written: {total_written} ===")


if __name__ == "__main__":
    main()
```

---

## Step 7 — Config (`config.py`)

```python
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
    ("REDDIT_CLIENT_ID", REDDIT_CLIENT_ID),
    ("REDDIT_CLIENT_SECRET", REDDIT_CLIENT_SECRET),
    ("GOOGLE_SERVICE_ACCOUNT_JSON", GOOGLE_SERVICE_ACCOUNT_JSON),
    ("GOOGLE_SHEET_ID", GOOGLE_SHEET_ID),
]

for name, value in REQUIRED:
    if not value:
        raise EnvironmentError(f"Missing required environment variable: {name}")
```

---

## Step 8 — Requirements (`requirements.txt`)

```
google-generativeai>=0.8.0
praw>=7.7.0
gspread>=6.0.0
google-auth>=2.28.0
python-dotenv>=1.0.0
```

---

## Step 9 — Cron Setup

Run daily at 7:00 AM local time:

```bash
# Open crontab
crontab -e

# Add this line — adjust the path to your project
0 7 * * * /usr/bin/python3 /path/to/legalboards-intel/main.py >> /path/to/legalboards-intel/logs/daily.log 2>&1
```

Create logs directory:
```bash
mkdir -p /path/to/legalboards-intel/logs
```

---

## Setup Instructions to Include in README

### Gemini API Key
1. Go to https://aistudio.google.com/app/apikey
2. Create a new API key
3. Set as `GEMINI_API_KEY` in `.env`
4. Free tier includes generous daily quota — no billing required to start

### Google Sheets (Service Account)
1. Go to Google Cloud Console → Create or select a project
2. Enable **Google Sheets API** and **Google Drive API**
3. Go to IAM → Service Accounts → Create Service Account
4. Download the JSON key file
5. Open your target Google Sheet → Share → paste the service account email → Editor
6. Set `GOOGLE_SERVICE_ACCOUNT_JSON` to the path of the downloaded JSON
7. Set `GOOGLE_SHEET_ID` to the sheet ID from the URL: `docs.google.com/spreadsheets/d/SHEET_ID_HERE/edit`

### Reddit API
1. Go to https://www.reddit.com/prefs/apps
2. Click "Create App" → type: **script**
3. Name: `legalboards-intel`
4. Redirect URI: `http://localhost:8080`
5. Copy the **client ID** (shown under the app name) and **client secret**
6. Set both in `.env`

---

## Error Handling Requirements

Apply across all modules:

1. **API failures** — wrap every Gemini call in try/except. Log the error, skip the query, continue the run. Never crash the entire run because one query failed.

2. **JSON parse failures** — if Gemini returns malformed JSON, strip markdown fences first (see regex in web_search.py), then attempt parse. If still failing, log full raw response to `logs/parse_errors.log` and skip.

3. **Reddit failures** — wrap each subreddit pull in try/except. If one subreddit fails, log and continue to the next.

4. **Google Sheets write failures** — retry once after 5 seconds. If second attempt fails, save to `logs/failed_writes_YYYY-MM-DD.json`.

5. **Empty run detection** — if zero total rows written after both modules complete, write a system row to the sheet confirming the run happened.

---

## Key Constraints

- **Do not store full article content** — summaries only, 2-3 sentences max per result
- **Do not generate content recommendations** — capture and categorize only
- **Do not post or send anything** — read-only except for writing to Google Sheets
- **Signal Type** must always be `"Web"`, `"Reddit"`, or `"System"` — no other values
- **Reviewed column** must always be written as empty string — never pre-filled by the script
- **Gemini model** must always be `gemini-2.0-flash` — do not use pro or ultra variants
- **Google Search grounding** (`tools="google_search"`) must only be set on the web search model instance — not on the Reddit filter model instance
- **All dates in ISO format** (`YYYY-MM-DD`) — use UTC for post timestamps

---

## Testing

Test each module individually before running on cron:

```bash
# Install dependencies
pip install -r requirements.txt

# Test config
python config.py

# Test one web search query
python -c "
from config import GEMINI_API_KEY
import google.generativeai as genai
genai.configure(api_key=GEMINI_API_KEY)
from sources.web_search import run_web_search
results = run_web_search('Clio law firm update', 'Clio Ecosystem')
print(f'Got {len(results)} results')
print(results[0] if results else 'No results')
"

# Test Reddit pull
python -c "
import praw
from config import REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USER_AGENT
from sources.reddit import get_reddit_posts
reddit = praw.Reddit(client_id=REDDIT_CLIENT_ID, client_secret=REDDIT_CLIENT_SECRET, user_agent=REDDIT_USER_AGENT)
posts = get_reddit_posts(reddit)
print(f'Got {len(posts)} raw posts')
"

# Test sheet connection
python -c "
from config import GOOGLE_SERVICE_ACCOUNT_JSON, GOOGLE_SHEET_ID
from output.sheets import get_sheet
sheet = get_sheet(GOOGLE_SHEET_ID, GOOGLE_SERVICE_ACCOUNT_JSON)
print(f'Sheet connected: {sheet.title}')
"

# Full dry run
python main.py
```

---

## What Success Looks Like

After a successful daily run:
- Google Sheet has new rows appended at the bottom, never overwriting existing rows
- Each row has all 9 fields populated (Reviewed column is always blank)
- No duplicate URLs within the same day's run
- Script completes in under 5 minutes
- `logs/daily.log` shows a completion line with total row count
- No entries in `logs/parse_errors.log` (or entries are explained)
