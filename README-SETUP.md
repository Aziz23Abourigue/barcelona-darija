# Barça Darija — Hybrid News starter

This package preserves the Modern Barça `index.html` and adds the first stage of a hybrid news pipeline.

## What is included
- `index.html`: the approved Modern Barça homepage.
- `scripts/fetch_news.py`: fetches RSS entries and stores matching Barcelona-related items in `data/pending-news.json`.
- `.github/workflows/fetch-news.yml`: runs hourly (at minute 17) and can also be started manually from GitHub Actions.
- `data/pending-news.json`: review queue; fetched items are **not published automatically**.
- `data/articles.json`: starter data file for your own approved articles.

## Important
1. The feed URLs are starter candidates. Before enabling the workflow, verify that each publisher still serves the feed and that its terms allow this use. A failed feed is logged and does not stop the other feeds.
2. RSS summaries are stored only as short source-provided snippets. The site should link to the original publisher; do not republish full articles or photos without permission.
3. This first package collects and queues news, and the homepage reads approved entries from `data/articles.json`. It does not yet provide a secure browser-based approval dashboard. Do not put a GitHub Personal Access Token in frontend JavaScript. A secure CMS connection is a separate next step.
4. Hourly GitHub Actions schedules are best-effort, not guaranteed to run at an exact minute.
5. `index.html` is preserved as the current homepage. The current cards are design placeholders, not live articles.

## Install using the phone
Upload/replace these paths in your existing `barcelona-darija` repository, keeping the folder structure exactly:
- `index.html` (replace existing only if it is still the approved Modern Barça version)
- `.github/workflows/fetch-news.yml`
- `scripts/fetch_news.py`
- `data/pending-news.json`
- `data/articles.json`

Then open the repository's **Actions** tab and run **Fetch Barça news hourly** once using **Run workflow**. Check the workflow log and `data/pending-news.json`.

## Manual approval for now
1. Open `data/pending-news.json` in GitHub and review the title, publisher, date and source link.
2. If you approve an item, write your own Darija headline and summary in `data/articles.json`, with a unique `slug`, `category`, `published_at`, and `source_url`.
3. Commit the change. The homepage will show entries from `data/articles.json`; it does not expose the pending queue to visitors.
4. For an original article, add it to `data/articles.json` the same way, with your own text. Do not copy full source articles or use their photos without permission.

Example entry:
```json
[
  {
    "title": "عنوان المقال بالدارجة",
    "slug": "darija-article-example",
    "category": "تحليل",
    "published_at": "2026-12-20",
    "summary": "ملخص قصير من كتابتك بالدارجة المغربية.",
    "source_url": "https://example.com/original-source"
  }
]
```
