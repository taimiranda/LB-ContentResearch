# Legalboards Daily Legal Intelligence System

A locally-run Python script that executes once daily via cron to search for legal industry content across web sources and Reddit. Uses the Gemini API to filter and categorize results, and writes structured rows to a Google Sheet.

**This is a capture-only system.** No content is generated, no editorial decisions are made. A human reviews the sheet and decides what to do with the results.

---

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Environment Variables

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Then edit `.env` with your actual API keys and IDs (see sections below).

### 3. Test the Config

```bash
python config.py
```

If this runs without error, all required environment variables are set.

### 4. Run the Script

```bash
python main.py
```

Check the sheet and `logs/daily.log` for results.

---

## Credentials Setup

### Gemini API Key

1. Go to https://aistudio.google.com/app/apikey
2. Click **Create API Key** (or use an existing one)
3. Copy the key and add it to `.env`:
   ```
   GEMINI_API_KEY=your_key_here
   ```
4. The free tier is generous — no billing required to start.

### Reddit API Credentials

1. Go to https://www.reddit.com/prefs/apps
2. Click **Create Another App**
3. Fill in:
   - **Name**: `legalboards-intel`
   - **App type**: `script`
   - **Redirect URI**: `http://localhost:8080`
4. Click **Create app**
5. Copy the **client ID** (shown under the app name) and **client secret**, and add to `.env`:
   ```
   REDDIT_CLIENT_ID=your_client_id
   REDDIT_CLIENT_SECRET=your_client_secret
   REDDIT_USER_AGENT=legalboards-intel-bot/1.0
   ```

### Google Sheets (Service Account)

**Important:** This uses a different Google auth method than Gemini. Do not confuse them.

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create or select a project
3. Enable **Google Sheets API** and **Google Drive API**
4. Go to **IAM & Admin → Service Accounts**
5. Click **Create Service Account**
6. Fill in the name (e.g., `legalboards-intel`) and click **Create and Continue**
7. Grant the service account **Editor** role (or create a custom role with Sheets + Drive permissions)
8. Click **Create Key** → JSON → **Create**
9. A JSON file downloads — save it somewhere safe (e.g., in your project folder or a credentials folder)
10. Add the path to `.env`:
    ```
    GOOGLE_SERVICE_ACCOUNT_JSON=/path/to/service_account.json
    ```
11. Copy the service account email (e.g., `legalboards-intel@project-id.iam.gserviceaccount.com`)
12. Open your target Google Sheet and **Share** it with this email, granting **Editor** access
13. Get your sheet ID from the URL: `docs.google.com/spreadsheets/d/SHEET_ID_HERE/edit`
14. Add it to `.env`:
    ```
    GOOGLE_SHEET_ID=SHEET_ID_HERE
    ```

---

## Project Structure

```
legalboards-intel/
├── main.py                    # Entry point — orchestrates the full daily run
├── config.py                  # Loads .env vars, defines constants
├── sources/
│   ├── __init__.py
│   ├── web_search.py          # Gemini API web search with Google Search grounding
│   └── reddit.py              # Reddit API pulls via PRAW
├── processing/
│   ├── __init__.py
│   ├── filter.py              # Gemini API relevance filtering + categorization
│   └── logger.py              # Error logging
├── output/
│   ├── __init__.py
│   └── sheets.py              # Google Sheets write logic
├── prompts/
│   └── system_context.md      # Legalboards context document (reference)
├── logs/                      # Created at runtime
│   ├── daily.log              # Daily run log
│   ├── parse_errors.log       # JSON parsing failures
│   └── failed_writes_*.json   # Fallback for sheet write failures
├── .env                       # API keys (never committed)
├── .env.example               # Template
├── .gitignore
├── requirements.txt
└── README.md
```

---

## How It Works

### Daily Flow

1. **Web Search** — Run 20 web queries across 5 categories using Gemini + native Google Search grounding
2. **Reddit Pull** — Collect posts from 5 subreddits from the last 24 hours
3. **Reddit Filter** — Batch-process Reddit posts through Gemini for relevance filtering and categorization
4. **Deduplicate** — Remove duplicate URLs from web results
5. **Write to Sheet** — Append all results to the "Intelligence Feed" tab in Google Sheets
6. **Log** — Record completion and any errors to `logs/daily.log`

### Search Categories

- **Legal Workflow Trends** — Law firm operations, case management, workflow adoption
- **Legal AI & Tech** — Legal technology, AI tools, software updates
- **Office Manager & Paralegal Topics** — Paralegal workflows, office operations, staffing challenges
- **Clio Ecosystem** — Clio updates, integrations, marketplace news
- **Legalboards Mentions** — Any mentions of Legalboards itself

### Error Handling

- **API failures** — Logged and skipped; the run continues
- **JSON parse failures** — Logged to `logs/parse_errors.log`; the run continues
- **Sheets write failures** — Retried once after 5 seconds; if still failing, saved locally to `logs/failed_writes_YYYY-MM-DD.json`
- **Empty runs** — A system row is written confirming the run happened with zero results

---

## Testing

### Test Config

```bash
python config.py
```

### Test One Web Search Query

```bash
python -c "
from config import GEMINI_API_KEY
import google.generativeai as genai
genai.configure(api_key=GEMINI_API_KEY)
from sources.web_search import run_web_search
results = run_web_search('Clio law firm update', 'Clio Ecosystem')
print(f'Got {len(results)} results')
if results:
    print(results[0])
"
```

### Test Reddit Pull (1 Subreddit)

```bash
python -c "
import praw
from config import REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USER_AGENT
from sources.reddit import get_reddit_posts
reddit = praw.Reddit(
    client_id=REDDIT_CLIENT_ID,
    client_secret=REDDIT_CLIENT_SECRET,
    user_agent=REDDIT_USER_AGENT
)
posts = get_reddit_posts(reddit)
print(f'Got {len(posts)} raw posts')
if posts:
    print(posts[0])
"
```

### Test Sheet Connection

```bash
python -c "
from config import GOOGLE_SERVICE_ACCOUNT_JSON, GOOGLE_SHEET_ID
from output.sheets import get_sheet
sheet = get_sheet(GOOGLE_SHEET_ID, GOOGLE_SERVICE_ACCOUNT_JSON)
print(f'Sheet connected: {sheet.title}')
print(f'All worksheets: {[ws.title for ws in sheet.worksheets()]}')
"
```

### Full Integration Test

```bash
python main.py
```

This runs the complete pipeline and writes results to your Google Sheet. Check `logs/daily.log` for details.

---

## Deployment: Cron Setup

Run the script automatically every day at 7:00 AM:

1. Open your crontab:
   ```bash
   crontab -e
   ```

2. Add this line (replace `/path/to` with your actual project path):
   ```
   0 7 * * * /usr/bin/python3 /path/to/legalboards-intel/main.py >> /path/to/legalboards-intel/logs/daily.log 2>&1
   ```

3. Save and exit.

4. To verify the entry was added:
   ```bash
   crontab -l
   ```

5. Monitor the log file:
   ```bash
   tail -f logs/daily.log
   ```

---

## Logs

- **`logs/daily.log`** — Output from each daily run (appended, never overwritten)
- **`logs/parse_errors.log`** — JSON parsing failures with raw response and error details
- **`logs/failed_writes_YYYY-MM-DD.json`** — Fallback log if Google Sheets write fails twice

---

## Troubleshooting

### "Missing required environment variable"

Check that all 6 variables are in `.env` and have non-empty values. Run `python config.py` to see which one is missing.

### "JSONDecodeError" in parse_errors.log

Gemini returned invalid JSON despite instructions. This is rare but can happen. The error is logged with the raw response so you can debug it. The run continues and will try again tomorrow.

### Sheets write fails

Check that:
1. The service account email is shared on the sheet with Editor access
2. The `GOOGLE_SERVICE_ACCOUNT_JSON` path is correct and the file exists
3. The `GOOGLE_SHEET_ID` is correct (no URL, just the ID portion)

If both attempts fail, data is saved to `logs/failed_writes_YYYY-MM-DD.json`. You can manually write these rows to the sheet or re-run the script once the issue is fixed.

### Reddit API errors

Check that your Reddit credentials are correct. If one subreddit fails, the script logs the error and moves to the next subreddit. Check `logs/daily.log` for details.

---

## What Success Looks Like

After a successful daily run:
- Google Sheet has new rows appended at the bottom (never overwriting)
- Each row has all 10 fields populated (Reviewed column is always blank)
- No duplicate URLs within the same day's run
- Script completes in under 5 minutes
- `logs/daily.log` shows a completion line with total row count
- No entries in `logs/parse_errors.log` (or entries are rare and explained)

---

## Notes

- **Credentials are local only** — `.env` is gitignored and never committed
- **Capture-only** — This system searches and categorizes only; it does not make editorial decisions
- **Human review required** — A human reviews the sheet and decides what to do with each result
- **No notifications** — The script runs silently; check the sheet or logs manually
- **Free tier compatible** — All APIs (Gemini, Reddit, Google Sheets) have generous free tiers

---

## License & Support

This project is internal to Legalboards. For issues or questions, contact the development team.
