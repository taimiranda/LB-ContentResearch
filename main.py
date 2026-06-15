import json
import time
import os
from datetime import date

from config import (
    GOOGLE_SERVICE_ACCOUNT_JSON, GOOGLE_SHEET_ID
)
from sources.web_search import run_web_search, WEB_SEARCH_QUERIES
from output.sheets import get_sheet, write_results

os.makedirs("logs", exist_ok=True)


def main():
    print(f"=== Legalboards Intel Run — {date.today().isoformat()} ===")

    # Init Google Sheet
    sheet = get_sheet(GOOGLE_SHEET_ID, GOOGLE_SERVICE_ACCOUNT_JSON)

    total_written = 0

    # --- WEB SEARCH ---
    print("\n[1/1] Running web searches...")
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
    print("\n[Note] Reddit functionality is currently disabled. Only web search results are captured.")


if __name__ == "__main__":
    main()
