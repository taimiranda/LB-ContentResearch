# Legalboards Intelligence System — Testing & Deployment Guide

This guide walks through testing the system before production deployment.

**Status**: ✅ All code is complete and syntax-verified. Ready for real credential setup.

---

## Pre-Deployment Checklist

- [ ] Virtual environment created at `venv/`
- [ ] Dependencies installed in venv (`requirements.txt`)
- [ ] Real `.env` file with all 6 credential values (replace test placeholders)
- [ ] Gemini API key obtained and verified
- [ ] Reddit credentials obtained and verified
- [ ] Google Service Account JSON created and path set
- [ ] Google Sheet ID obtained and set
- [ ] Test Google Sheet created (optional but recommended)

---

## Step 1: Real Credential Setup

### 1.1 Create `.env` with Real Credentials

Replace the test placeholders in `.env` with your actual credentials:

```bash
cp .env.example .env
# Edit .env with your real credentials
```

**Required credentials:**

| Variable | Where to Get | Notes |
|---|---|---|
| `GEMINI_API_KEY` | https://aistudio.google.com/app/apikey | Free tier is generous; no billing required |
| `REDDIT_CLIENT_ID` | https://www.reddit.com/prefs/apps | Create app type "script" |
| `REDDIT_CLIENT_SECRET` | https://www.reddit.com/prefs/apps | Same as above |
| `GOOGLE_SERVICE_ACCOUNT_JSON` | Google Cloud Console | Path to downloaded JSON file |
| `GOOGLE_SHEET_ID` | Your Google Sheet URL | Just the ID part, not full URL |

### 1.2 Test Config

```bash
cd /Users/taimiranda/Documents/Projects/LegalboardsAgents/ContentSearch
source venv/bin/activate
python3 config.py
```

Expected output:
```
✓ All required environment variables are set:
  GEMINI_API_KEY: ***[last 4 chars]
  REDDIT_CLIENT_ID: test_reddi***
  REDDIT_CLIENT_SECRET: ***cret
  REDDIT_USER_AGENT: legalboards-intel-bot/1.0
  GOOGLE_SERVICE_ACCOUNT_JSON: /path/to/service_account.json
  GOOGLE_SHEET_ID: your_sheet_id
```

If this fails, check that all 6 variables are present in `.env`.

---

## Step 2: Module Isolation Tests

### 2.1 Test Web Search Module

Test the web search module with a single query:

```bash
source venv/bin/activate
python3 << 'EOF'
from config import GEMINI_API_KEY
import google.generativeai as genai
genai.configure(api_key=GEMINI_API_KEY)
from sources.web_search import run_web_search

print("Testing web search with 1 query...")
results = run_web_search("Clio law firm update", "Clio Ecosystem")
print(f"✓ Got {len(results)} results")
if results:
    print(f"  First result: {results[0]['title'][:60]}...")
    print(f"  URL: {results[0]['url']}")
    print(f"  Category: {results[0]['category']}")
EOF
```

**Expected behavior:**
- Should return 1–5 results (0 is OK if nothing is relevant)
- Each result has `title`, `url`, `source`, `summary`, `category`
- Takes 5–10 seconds (Gemini API call)
- No errors in logs/parse_errors.log

### 2.2 Test Reddit Pull

Test the Reddit module:

```bash
source venv/bin/activate
python3 << 'EOF'
import praw
from config import REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USER_AGENT
from sources.reddit import get_reddit_posts

print("Testing Reddit pull (5 subreddits)...")
reddit = praw.Reddit(
    client_id=REDDIT_CLIENT_ID,
    client_secret=REDDIT_CLIENT_SECRET,
    user_agent=REDDIT_USER_AGENT
)
posts = get_reddit_posts(reddit)
print(f"✓ Got {len(posts)} raw posts")
if posts:
    print(f"  First post: {posts[0]['title'][:60]}...")
    print(f"  Subreddit: {posts[0]['source']}")
    print(f"  Published: {posts[0]['published_date']}")
EOF
```

**Expected behavior:**
- Should return 0–50+ posts (depending on subreddit activity)
- Each post has `title`, `url`, `source`, `published_date`, `score`
- Takes 10–20 seconds (rate-limited polling)
- If a subreddit fails, it logs error and moves to next one

### 2.3 Test Reddit Filtering

Test the filtering module with a manual batch:

```bash
source venv/bin/activate
python3 << 'EOF'
from config import GEMINI_API_KEY
import google.generativeai as genai
genai.configure(api_key=GEMINI_API_KEY)
from processing.filter import filter_reddit_posts

# Create fake Reddit post objects
fake_posts = [
    {
        "title": "How to organize case workflow in law firm",
        "body": "Our firm uses Clio but we have no workflow system. Considering Legalboards.",
        "url": "https://reddit.com/r/LawFirm/comments/123",
        "source": "r/LawFirm",
        "published_date": "2026-06-14",
        "score": 5,
        "category_hint": "Legal Workflow Trends"
    },
    {
        "title": "My dog ate my homework",
        "body": "Just kidding, but seriously, help me find my lost dog in downtown.",
        "url": "https://reddit.com/r/LegalAdvice/comments/456",
        "source": "r/LegalAdvice",
        "published_date": "2026-06-14",
        "score": 2,
        "category_hint": "Office Manager & Paralegal Topics"
    }
]

print("Testing Reddit filter with 2 fake posts...")
filtered = filter_reddit_posts(fake_posts)
print(f"✓ Got {len(filtered)} relevant posts (should be 1—the first one)")
if filtered:
    print(f"  Filtered: {filtered[0]['title']}")
    print(f"  Category: {filtered[0]['category']}")
EOF
```

**Expected behavior:**
- Should return only the first post (work-related)
- Should skip the second post (not relevant to law firms)
- Each filtered post has `summary`, `relevance_note`, `category`

### 2.4 Test Google Sheets Connection

Test the Google Sheets module:

```bash
source venv/bin/activate
python3 << 'EOF'
from config import GOOGLE_SERVICE_ACCOUNT_JSON, GOOGLE_SHEET_ID
from output.sheets import get_sheet

print("Testing Google Sheets connection...")
sheet = get_sheet(GOOGLE_SHEET_ID, GOOGLE_SERVICE_ACCOUNT_JSON)
print(f"✓ Sheet connected: {sheet.title}")
print(f"  All tabs: {[ws.title for ws in sheet.worksheets()]}")

# Check if "Intelligence Feed" tab exists
try:
    feed = sheet.worksheet("Intelligence Feed")
    print(f"  ✓ 'Intelligence Feed' tab exists with {len(feed.col_values(1))} rows")
except:
    print(f"  ℹ 'Intelligence Feed' tab will be created on first write")
EOF
```

**Expected behavior:**
- Should connect without errors
- Should list all existing tabs
- If "Intelligence Feed" doesn't exist, will be created on first write

---

## Step 3: Full Integration Test (Dry Run)

Once all module tests pass, run the complete system:

```bash
source venv/bin/activate
python3 main.py
```

**Expected output:**
```
=== Legalboards Intel Run — 2026-06-14 ===

[1/2] Running web searches...
  → legal case management law firms 2025
  → legal project management software trends
  ... (20 total queries)
  Found 45 unique web results

[2/2] Pulling Reddit posts...
  Pulled 87 raw posts, filtering with Gemini...
  21 relevant posts kept

[OK] Wrote 45 rows to sheet (Web)
[OK] Wrote 21 rows to sheet (Reddit)

=== Done. Total rows written: 66 ===
```

**Check your Google Sheet:**
1. Open your Sheet in the browser
2. Look for "Intelligence Feed" tab (created if didn't exist)
3. Should see new rows appended at the bottom with:
   - Date Captured: today's date
   - Title, URL, Category, Summary, Relevance Notes
   - Signal Type: either "Web" or "Reddit"
   - Reviewed column: blank (you fill this in)

**Check logs:**
```bash
tail -20 logs/daily.log       # Daily run output
cat logs/parse_errors.log     # JSON parsing failures (if any)
ls -la logs/                  # All log files created
```

---

## Step 4: Test Google Sheet (Pre-Deployment Validation)

**Recommended: Use a test sheet first**

Before pointing the script at your production sheet:

1. Create a new test Google Sheet
2. Share it with the service account email (Editor access)
3. Update `GOOGLE_SHEET_ID` in `.env` temporarily
4. Run `python3 main.py`
5. Verify results appear correctly
6. Once validated, update `.env` to point at production sheet

This prevents polluting your production sheet with test data.

---

## Step 5: Deploy to Cron

Once you're confident the script works:

### 5.1 Add Cron Entry

```bash
crontab -e
```

Add this line (replace `/path/to` with your actual project path):

```
0 7 * * * /opt/homebrew/bin/python3 /Users/taimiranda/Documents/Projects/LegalboardsAgents/ContentSearch/main.py >> /Users/taimiranda/Documents/Projects/LegalboardsAgents/ContentSearch/logs/daily.log 2>&1
```

**Key points:**
- Time: `0 7 * * *` = 7:00 AM every day
- Python: Use full path to Python (`/opt/homebrew/bin/python3` on macOS)
- Script: Use full path to main.py
- Log: Append to daily.log

### 5.2 Verify Cron Entry

```bash
crontab -l
```

Should show your entry.

### 5.3 Test Cron Manually

```bash
/opt/homebrew/bin/python3 /Users/taimiranda/Documents/Projects/LegalboardsAgents/ContentSearch/main.py >> /Users/taimiranda/Documents/Projects/LegalboardsAgents/ContentSearch/logs/daily.log 2>&1
```

This simulates the cron execution. Check `logs/daily.log` for output.

### 5.4 Monitor First Automated Run

Tomorrow morning at 7 AM, cron will run the script. Monitor by:

```bash
tail -f logs/daily.log
```

Check your Google Sheet for new results.

---

## Troubleshooting

### Error: "Missing required environment variable"

**Cause**: One or more credentials not in `.env`

**Fix**:
```bash
python3 config.py
# See which one is missing, add it to .env
```

### Error: "JSONDecodeError" in parse_errors.log

**Cause**: Gemini returned invalid JSON (rare)

**Fix**: This is logged but does not stop the run. The script continues and will try again tomorrow.

### Error: Sheet write fails with "404 Not Found"

**Cause**: Sheet ID is incorrect, or sheet doesn't exist, or service account doesn't have access

**Fix**:
1. Verify `GOOGLE_SHEET_ID` is correct (no URL, just the ID)
2. Verify sheet exists and is shared with service account email (Editor access)
3. Check that `GOOGLE_SERVICE_ACCOUNT_JSON` path is correct

### Error: Reddit API fails "401 Unauthorized"

**Cause**: Reddit credentials are invalid or incomplete

**Fix**:
1. Verify client ID and secret from reddit.com/prefs/apps
2. Verify they're in `.env` with no spaces/typos
3. Test: `python3 config.py` should show them (masked)

### Script times out or hangs

**Cause**: Usually rate limiting or network issues

**Fix**:
1. Check that all API keys are valid
2. Reduce `WEB_SEARCH_QUERIES` count if hitting Gemini rate limits
3. Increase pause times between API calls (edit `time.sleep()` values in main.py)

### First run got 0 results

**Cause**: All web/Reddit searches were filtered out as not relevant

**Fix**: This is acceptable. Script will have written a "System" row confirming the run happened. Check `logs/daily.log` and `logs/parse_errors.log` for errors.

---

## Success Criteria

After each test, verify:

- [ ] **Config test** passes with all 6 vars showing
- [ ] **Web search test** returns 1–5 results
- [ ] **Reddit pull test** returns 0–50+ posts
- [ ] **Reddit filter test** correctly identifies relevant posts
- [ ] **Sheets test** connects without errors
- [ ] **Full integration test** completes without crashing
- [ ] **Google Sheet** has new "Intelligence Feed" tab with results
- [ ] **Logs** created at logs/daily.log with completion message
- [ ] **No unexpected errors** in logs/parse_errors.log

---

## After Deployment

Once cron is running:

1. **Monitor first week** — Check logs and sheet manually each morning
2. **Verify deduplication** — No duplicate URLs in the same day's run
3. **Check for patterns** — Are certain categories more relevant than others?
4. **Adjust if needed** — Reduce query count, adjust subreddit list, tune categories
5. **Set a reminder** — Review the sheet weekly and keep the "Reviewed" column updated

---

## Support & Notes

- This system runs **read-only** — it only reads from web and Reddit, writes to your sheet
- **No automatic actions** — results are for you to review and act on
- **Local credentials only** — `.env` is gitignored and never committed
- **Logs are your friend** — Check `logs/daily.log` and `logs/parse_errors.log` if anything seems off
- **Free tier compatible** — All APIs (Gemini, Reddit, Google Sheets) have generous free tiers

For questions or issues, check the README.md or review the source code inline comments.
