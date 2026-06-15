import praw
from datetime import datetime, timedelta, timezone
import time

SUBREDDITS = [
    {"name": "paralegal", "category": "Office Manager & Paralegal Topics"},
    {"name": "Lawyertalk", "category": "Legal Workflow Trends"},
    {"name": "LawFirm", "category": "Legal Workflow Trends"},
    {"name": "legaltech", "category": "Legal AI & Tech"},
    {"name": "LegalAdvice", "category": "Office Manager & Paralegal Topics"},
]

POST_LIMIT = 50  # Posts to fetch per subreddit before time filtering
MIN_SCORE = 2  # Skip posts with very low engagement
LOOKBACK_HOURS = 24  # Only posts from the last 24 hours


def get_reddit_posts(reddit_client) -> list[dict]:
    """
    Pull posts from all configured subreddits from the last 24 hours.
    Returns a list of posts with basic metadata (no filtering applied yet).
    """
    cutoff = datetime.now(timezone.utc) - timedelta(hours=LOOKBACK_HOURS)
    all_posts = []

    for sub_config in SUBREDDITS:
        try:
            subreddit = reddit_client.subreddit(sub_config["name"])

            for post in subreddit.new(limit=POST_LIMIT):
                post_time = datetime.fromtimestamp(post.created_utc, tz=timezone.utc)

                # Skip posts older than cutoff
                if post_time < cutoff:
                    continue

                # Skip posts with very low engagement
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

        time.sleep(1)  # Brief pause between subreddits for politeness

    return all_posts
