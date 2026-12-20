
import json
import re
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
PENDING = ROOT / "data" / "pending-news.json"
ARTICLES = ROOT / "data" / "articles.json"

def read_json(path):
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))

def save_json(path, data):
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )

def main():
    if len(sys.argv) < 3:
        raise SystemExit("Usage: publish_news.py ID publish|reject [title] [summary] [category]")

    news_id = sys.argv[1]
    decision = sys.argv[2]

    pending = read_json(PENDING)
    articles = read_json(ARTICLES)

    item = next((x for x in pending if x.get("id") == news_id), None)
    if item is None:
        raise SystemExit("News item not found.")

    if decision == "reject":
        item["status"] = "rejected"
        save_json(PENDING, pending)
        print("News rejected.")
        return

    if decision != "publish":
        raise SystemExit("Decision must be publish or reject.")

    if len(sys.argv) < 6:
        raise SystemExit("Publishing requires title, summary and category.")

    title = sys.argv[3].strip()
    summary = sys.argv[4].strip()
    category = sys.argv[5].strip()

    if not title or not summary or not category:
        raise SystemExit("Title, summary and category cannot be empty.")

    article = {
        "title": title,
        "summary": summary,
        "category": category,
        "published_at": datetime.now(timezone.utc).date().isoformat(),
        "source_url": item.get("url", ""),
        "slug": re.sub(r"[^a-z0-9-]+", "-", news_id.lower()).strip("-")
    }

    if not any(x.get("source_url") == article["source_url"] for x in articles):
        articles.insert(0, article)

    pending.remove(item)
    save_json(PENDING, pending)
    save_json(ARTICLES, articles)
    print("Article published successfully.")

if __name__ == "__main__":
    main()
