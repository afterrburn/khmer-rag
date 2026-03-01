"""Fetch sample Khmer content from Khmer Wikipedia for testing.

Downloads Khmer Wikipedia articles as sample documents for the RAG system.
"""

import json
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

# Verified Khmer Wikipedia article titles (exact matches with content)
WIKI_TITLES = [
    "ព្រះរាជាណាចក្រកម្ពុជា",  # Kingdom of Cambodia
    "ភ្នំពេញ",  # Phnom Penh
    "ប្រាសាទ អង្គរវត្ត",  # Angkor Wat temple
    "ព្រះពុទ្ធសាសនា",  # Buddhism
    "បឹងទន្លេសាប",  # Tonle Sap lake
    "ក្រុងសៀមរាប",  # Siem Reap city
    "អាណាចក្រខ្មែរ",  # Khmer Empire
    "ចូលឆ្នាំខ្មែរ",  # Khmer New Year
    "ព្រះវិហារ",  # Preah Vihear
    "បន្លែ",  # Vegetables
    "ក្រុងព្រះសីហនុ",  # Sihanoukville
    "ទន្លេសាប",  # Tonle Sap river
]


HEADERS = {"User-Agent": "KhmerRAG/0.1 (sample data fetcher; contact: dev@example.com)"}


def fetch_wikipedia_article(title: str, lang: str = "km") -> str | None:
    """Fetch article text from Wikipedia API."""
    import requests

    url = f"https://{lang}.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "titles": title,
        "prop": "extracts",
        "explaintext": True,
        "format": "json",
    }
    try:
        resp = requests.get(url, params=params, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        pages = resp.json()["query"]["pages"]
        for page in pages.values():
            if "extract" in page:
                return page["extract"]
    except Exception:
        logger.exception("Failed to fetch: %s", title)
    return None


def main():
    output_dir = Path("data/documents")
    output_dir.mkdir(parents=True, exist_ok=True)

    eval_items = []
    fetched = 0

    for title in WIKI_TITLES:
        logger.info("Fetching: %s", title)
        text = fetch_wikipedia_article(title)
        if text and len(text) > 100:
            # Use a safe filename
            safe_name = title.replace("/", "_").replace(" ", "_")
            filepath = output_dir / f"{safe_name}.txt"
            filepath.write_text(text, encoding="utf-8")
            fetched += 1
            logger.info("  Saved %d chars to %s", len(text), filepath.name)

            # Generate a simple eval question from the article
            eval_items.append(
                {
                    "question": f"\u178f\u17be\u17a2\u17d2\u179c\u17b8\u1791\u17c5\u1787\u17b6 {title}?",
                    "ground_truth": text[:300],
                }
            )
        else:
            logger.warning("  Skipped (too short or not found)")

    logger.info("Fetched %d / %d articles", fetched, len(WIKI_TITLES))

    if eval_items:
        eval_dir = Path("data/eval_sets")
        eval_dir.mkdir(parents=True, exist_ok=True)
        eval_path = eval_dir / "baseline.json"
        with open(eval_path, "w") as f:
            json.dump(eval_items, f, ensure_ascii=False, indent=2)
        logger.info("Saved eval dataset with %d items to %s", len(eval_items), eval_path)


if __name__ == "__main__":
    main()
