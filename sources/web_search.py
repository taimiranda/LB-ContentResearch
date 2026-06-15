import json
import re
from urllib.parse import urlparse
from datetime import date, datetime, timedelta
import requests
import time
from google import genai
from google.genai import types
from config import GEMINI_API_KEY
from processing.logger import log_parse_error

WEB_SEARCH_QUERIES = [
    # Category: Legal Workflow Trends
    {"query": "legal case management law firms 2025", "category": "Legal Workflow Trends"},
    {"query": "legal project management software trends", "category": "Legal Workflow Trends"},
    {"query": "law firm matter management", "category": "Legal Workflow Trends"},
    {"query": "legal operations law firm efficiency", "category": "Legal Workflow Trends"},
    {"query": "law firm workflow problems", "category": "Legal Workflow Trends"},
    {"query": "ABA Law Practice Today workflow law firms", "category": "Legal Workflow Trends"},
    {"query": "americanbar.org law practice management recent", "category": "Legal Workflow Trends"},

    # Category: Legal AI & Technology Adoption
    {"query": "legal AI law firm adoption 2025", "category": "Legal AI & Tech"},
    {"query": "legal technology law firm software", "category": "Legal AI & Tech"},
    {"query": "law firm automation tools", "category": "Legal AI & Tech"},
    {"query": "AI paralegal tools law firm", "category": "Legal AI & Tech"},
    {"query": "legal tech news this week", "category": "Legal AI & Tech"},
    {"query": "law school legal tech center research law firms", "category": "Legal AI & Tech"},
    {"query": "university legal innovation center law firm operations", "category": "Legal AI & Tech"},

    # Category: Office Manager & Paralegal Topics
    {"query": "paralegal productivity challenges law firm", "category": "Office Manager & Paralegal Topics"},
    {"query": "law firm office manager tools software", "category": "Office Manager & Paralegal Topics"},
    {"query": "paralegal workflow management", "category": "Office Manager & Paralegal Topics"},
    {"query": "law office operations staff challenges", "category": "Office Manager & Paralegal Topics"},
    {"query": "paralegal program university workflow legal operations", "category": "Office Manager & Paralegal Topics"},

    # Category: Clio Ecosystem
    {"query": "Clio Manage update news", "category": "Clio Ecosystem"},
    {"query": "Clio law firm integration partner", "category": "Clio Ecosystem"},
    {"query": "Clio legal software announcement", "category": "Clio Ecosystem"},
    {"query": "Clio app marketplace legal tech", "category": "Clio Ecosystem"},

    # Category: Legalboards Mentions
    {"query": "Legalboards law firm workflow", "category": "Legalboards Mentions"},
    {"query": "Legalboards review legal software", "category": "Legalboards Mentions"},
    {"query": "ABA legal technology survey law firms", "category": "Legal AI & Tech"},
    {"query": "state bar association legal operations guidance", "category": "Legal Workflow Trends"},
]

SEARCH_SYSTEM_PROMPT = """You are a legal industry research assistant for Legalboards,
a visual workflow management platform for law firms.

Your task: search the web using the provided query and return up to 5 relevant results.
Only include results published within the last 14 days from today.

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
- Any result older than 14 days
- Any result with missing or unknown publication date
- Court case summaries with no law firm operational angle
- Academic or bar association theory with no practical implications for day-to-day law firm operations
- Content from legalboards.com itself
- Generic SEO articles with no real substance
- Anything not about law firm operations, legal technology, or legal industry trends
- Pure vendor product press releases with no broader market signal or operational takeaway

Prioritize source diversity across:
- Bar associations (ABA, state/provincial bars)
- Law school or university legal innovation/research centers
- Professional publications and independent legal media

If available, include at least 2 non-vendor/non-product-announcement sources in each query response.

If fewer than 5 results are worth including, return only the ones that qualify.
If nothing is relevant, return an empty array: []

Return ONLY valid JSON. Nothing else."""


_CLIENT = genai.Client(api_key=GEMINI_API_KEY)

ANNOUNCEMENT_KEYWORDS = {
    "announce",
    "announces",
    "announcement",
    "launch",
    "launches",
    "launched",
    "release",
    "releases",
    "released",
    "unveil",
    "unveils",
    "introduce",
    "introduces",
    "partnership",
    "partners with",
    "funding",
}

VENDOR_DOMAIN_HINTS = {
    "clio.com",
    "mycase.com",
    "practicepanther.com",
    "filevine.com",
    "lawpay.com",
    "everlaw.com",
    "relativity.com",
    "logikcull.com",
    "evenup.com",
    "spellbook.ai",
}

NON_VENDOR_SOURCE_HINTS = {
    "americanbar",
    "aba",
    "lawtechnologytoday",
    ".edu",
    "university",
    "state bar",
    "bar association",
    "law school",
}


def _resolve_grounding_redirect(url: str | None) -> str:
    if not url:
        return ""
    if "vertexaisearch.cloud.google.com/grounding-api-redirect/" not in url:
        return url

    try:
        resp = requests.get(
            url,
            allow_redirects=True,
            timeout=8,
            headers={"User-Agent": "LegalboardsIntel/1.0"},
        )
        return resp.url or url
    except Exception:
        return url


def _looks_like_announcement(item: dict) -> bool:
    title = (item.get("title") or "").lower()
    source = (item.get("source") or "").lower()
    url = (item.get("url") or "").lower()

    title_is_announcement = any(k in title for k in ANNOUNCEMENT_KEYWORDS)
    source_is_non_vendor = any(k in source for k in NON_VENDOR_SOURCE_HINTS)
    url_is_non_vendor = ".edu" in url or "americanbar.org" in url or "lawtechnologytoday.org" in url

    return title_is_announcement and not (source_is_non_vendor or url_is_non_vendor)


def _is_vendor_domain(url: str) -> bool:
    host = urlparse(url).netloc.lower().replace("www.", "")
    return any(host.endswith(v) for v in VENDOR_DOMAIN_HINTS)


def _is_placeholder_grounding_url(url: str) -> bool:
    host = urlparse(url).netloc.lower().replace("www.", "")
    return host == "vertexaisearch.cloud.google.com"


def _parse_published_date(value: str | None) -> date | None:
    if not value:
        return None

    text = value.strip()
    if not text:
        return None

    lower = text.lower()

    if lower == "today":
        return date.today()
    if lower == "yesterday":
        return date.today() - timedelta(days=1)

    ago_match = re.match(r"^(\d+)\s+(day|days|hour|hours|week|weeks)\s+ago$", lower)
    if ago_match:
        amount = int(ago_match.group(1))
        unit = ago_match.group(2)
        if unit in {"day", "days"}:
            return date.today() - timedelta(days=amount)
        if unit in {"hour", "hours"}:
            return date.today()
        if unit in {"week", "weeks"}:
            return date.today() - timedelta(days=amount * 7)

    iso_with_time = re.sub(r"Z$", "+00:00", text)
    try:
        return datetime.fromisoformat(iso_with_time).date()
    except ValueError:
        pass

    formats = [
        "%Y-%m-%d",
        "%Y/%m/%d",
        "%m/%d/%Y",
        "%m-%d-%Y",
        "%b %d, %Y",
        "%B %d, %Y",
        "%b %d %Y",
        "%B %d %Y",
    ]

    # Handle dates without year by assuming current year.
    month_day_formats = [
        "%b %d",
        "%B %d",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue

    for fmt in month_day_formats:
        try:
            parsed = datetime.strptime(text, fmt).date()
            return parsed.replace(year=date.today().year)
        except ValueError:
            continue

    return None


def _is_within_last_14_days(value: str | None) -> bool:
    parsed = _parse_published_date(value)
    if not parsed:
        return False

    today = date.today()
    cutoff = today - timedelta(days=14)
    return cutoff <= parsed <= today


def run_web_search(query: str, category: str) -> list[dict]:
    """
    Run a single web search query using Gemini.
    Returns a list of results tagged with the category.
    Note: Using Gemini 2.0 Flash to search for recent legal industry content.
    """
    max_attempts = 4
    for attempt in range(1, max_attempts + 1):
        try:
            response = _CLIENT.models.generate_content(
                model="gemini-2.5-flash",
                contents=query,
                config=types.GenerateContentConfig(
                    system_instruction=SEARCH_SYSTEM_PROMPT,
                    tools=[types.Tool(google_search=types.GoogleSearch())],
                    temperature=0.1,
                ),
            )
            break
        except Exception as e:
            err_text = str(e)
            lower_err = err_text.lower()
            is_retryable = (
                "503" in err_text
                or "UNAVAILABLE" in err_text
                or "429" in err_text
                or "connection reset" in lower_err
                or "timed out" in lower_err
                or "timeout" in lower_err
            )
            if is_retryable and attempt < max_attempts:
                wait_seconds = 4 * attempt
                print(f"[WARN] Transient error for '{query}' (attempt {attempt}/{max_attempts}). Retrying in {wait_seconds}s...")
                time.sleep(wait_seconds)
                continue
            print(f"[ERROR] Web search failed for '{query}': {e}")
            return []

    try:
        raw_text = (response.text or "").strip()

        if not raw_text:
            return []

        # Strip markdown code fences if Gemini adds them despite instructions
        raw_text = re.sub(r"^```(?:json)?\s*", "", raw_text)
        raw_text = re.sub(r"\s*```$", "", raw_text)

        results = json.loads(raw_text)

        # Ensure it's a list
        if not isinstance(results, list):
            results = []

        for r in results:
            r["url"] = _resolve_grounding_redirect(r.get("url"))

        # Enforce 14-day freshness even if model returns older/undated content.
        results = [r for r in results if _is_within_last_14_days(r.get("published_date"))]

        # Remove product announcement-heavy noise and vendor domains unless category is Clio ecosystem.
        filtered = []
        for r in results:
            if _looks_like_announcement(r):
                continue
            if _is_placeholder_grounding_url(r.get("url") or ""):
                continue
            if category != "Clio Ecosystem" and _is_vendor_domain(r.get("url") or ""):
                continue
            filtered.append(r)
        results = filtered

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
