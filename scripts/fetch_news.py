#!/usr/bin/env python3
"""Fetch Barcelona-related RSS items into a manual-review queue.
No full article text is copied; only title, source, date, link and short feed summary.
"""
import json, os, re, hashlib
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PENDING = ROOT / "data" / "pending-news.json"

# Starter feeds: BBC, ESPN, Guardian, plus a Google News query limited to FC Barcelona's
# official news domain. Check each publisher's terms before public display.
FEEDS = [
    {"name": "BBC Sport Football", "url": "https://feeds.bbci.co.uk/sport/football/rss.xml"},
    {"name": "ESPN Soccer", "url": "https://www.espn.com/espn/rss/soccer/news"},
    {"name": "The Guardian Football", "url": "https://www.theguardian.com/football/rss"},
    {"name": "Google News — FC Barcelona official site", "url": "https://news.google.com/rss/search?q=site%3Afcbarcelona.com%2Fen%2Fnews&hl=en-US&gl=US&ceid=US:en"},
]
KEYWORDS = ("barcelona", "barça", "barca", "fc barcelona", "f.c. barcelona", "lamine yamal",
            "raphinha", "pedri", "gavi", "flick", "lewandowski", "camp nou", "joan garcia")

def clean(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s or "")).strip()

def parse_date(value):
    if not value:
        return None
    try:
        dt = parsedate_to_datetime(value)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).isoformat()
    except Exception:
        return None

def local_name(tag):
    return tag.rsplit("}", 1)[-1].lower()

def get_text(node, names):
    for child in node.iter():
        if local_name(child.tag) in names and child.text:
            return clean(child.text)
    return ""

def read_feed(feed):
    req = Request(feed["url"], headers={"User-Agent": "BarcaDarijaNewsBot/1.0 (+https://aziz23abourigue.github.io/barcelona-darija/)"})
    with urlopen(req, timeout=25) as response:
        raw = response.read()
    doc = ET.fromstring(raw)
    entries = [n for n in doc.iter() if local_name(n.tag) in ("item", "entry")]
    found = []
    for entry in entries:
        title = get_text(entry, {"title"})
        link = ""
        for child in entry.iter():
            if local_name(child.tag) == "link":
                link = child.attrib.get("href") or (child.text or "").strip()
                if link:
                    break
        summary = get_text(entry, {"description", "summary", "encoded", "content"})
                date = get_text(entry, {"pubdate", "published", "updated", "date"})
        published_at = parse_date(date)
        if not published_at:
            continue

        published_dt = datetime.fromisoformat(published_at)
        if datetime.now(timezone.utc) - published_dt > timedelta(days=7):
            continue
        haystack = (title + " " + summary).lower()
        if not title or not link or not any(k in haystack for k in KEYWORDS):
            continue
        uid = hashlib.sha256((feed["name"] + "|" + link).encode()).hexdigest()[:18]
        found.append({
            "id": uid, "title": title, "source": feed["name"], "url": link,
            "published_at": published_at, "summary_original": summary[:600],
            "status": "pending", "fetched_at": datetime.now(timezone.utc).isoformat()
        })
    return found

def main():
    try:
        existing = json.loads(PENDING.read_text(encoding="utf-8"))
    except Exception:
        existing = []
    known = {x.get("id") for x in existing}
    additions, errors = [], []
    for feed in FEEDS:
        try:
            for item in read_feed(feed):
                if item["id"] not in known:
                    additions.append(item)
                    known.add(item["id"])
        except Exception as exc:
            errors.append(f'{feed["name"]}: {type(exc).__name__}: {exc}')
    # Newest first; cap the queue to keep the JSON file manageable.
    merged = sorted(additions + existing, key=lambda x: x.get("published_at", ""), reverse=True)[:500]
    PENDING.write_text(json.dumps(merged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Added {len(additions)} new item(s); queue now has {len(merged)} item(s).")
    if errors:
        print("Feed errors (workflow continues):")
        for error in errors:
            print(" - " + error)

if __name__ == "__main__":
    main()
