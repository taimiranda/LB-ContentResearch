import google.generativeai as genai
import json
import re
import time
from config import GEMINI_API_KEY
from processing.logger import log_parse_error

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
    """
    Filter Reddit posts for relevance using Gemini in batches.
    Returns a list of filtered posts with summary and category.
    """
    model = genai.GenerativeModel(
        model_name="gemini-flash-latest",
        system_instruction=REDDIT_FILTER_SYSTEM_PROMPT
    )

    BATCH_SIZE = 10
    relevant_posts = []

    for i in range(0, len(posts), BATCH_SIZE):
        batch = posts[i : i + BATCH_SIZE]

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

            # Map filtered results back to original posts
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

        time.sleep(1)  # Pause between batches for politeness

    return relevant_posts
