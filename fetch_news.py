#!/usr/bin/env python3
"""MiMo Daily Briefing - Fetch news from RSS feeds."""

import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import feedparser

BASE_DIR = Path(__file__).parent
SOURCES_FILE = BASE_DIR / "config" / "sources.json"
SETTINGS_FILE = BASE_DIR / "config" / "settings.json"


def load_config():
    with open(SOURCES_FILE) as f:
        sources = json.load(f)
    with open(SETTINGS_FILE) as f:
        settings = json.load(f)
    return sources, settings


def fetch_feed(url: str, max_age_hours: int = 24, max_items: int = 8) -> list[dict]:
    """Fetch and parse a single RSS/Atom feed."""
    try:
        feed = feedparser.parse(url)
        if feed.bozo and not feed.entries:
            return []

        cutoff = datetime.now(timezone.utc) - timedelta(hours=max_age_hours)
        items = []

        for entry in feed.entries[:max_items * 2]:  # fetch extra to filter
            # Parse published date
            published = None
            for date_field in ("published_parsed", "updated_parsed"):
                ts = getattr(entry, date_field, None)
                if ts:
                    published = datetime(*ts[:6], tzinfo=timezone.utc)
                    break

            # Skip old entries if date available
            if published and published < cutoff:
                continue

            title = getattr(entry, "title", "").strip()
            link = getattr(entry, "link", "").strip()
            summary = getattr(entry, "summary", "").strip()

            # Clean HTML from summary
            if summary:
                import re
                summary = re.sub(r"<[^>]+>", "", summary)
                summary = summary[:300]  # truncate

            if title:
                items.append({
                    "title": title,
                    "link": link,
                    "summary": summary,
                    "published": published.isoformat() if published else None,
                })

            if len(items) >= max_items:
                break

        return items

    except Exception as e:
        print(f"[WARN] Failed to fetch {url}: {e}", file=sys.stderr)
        return []


def fetch_all(sources: dict, settings: dict) -> dict[str, list[dict]]:
    """Fetch all feeds grouped by category."""
    max_age = settings.get("max_age_hours", 24)
    max_items = settings.get("max_items_per_category", 8)
    results = {}

    for category, feeds in sources.items():
        category_items = []
        for feed_cfg in feeds:
            items = fetch_feed(feed_cfg["url"], max_age, max_items)
            # Tag with source name
            for item in items:
                item["source"] = feed_cfg["name"]
            category_items.extend(items)

        # Sort by date (newest first), limit
        category_items.sort(
            key=lambda x: x.get("published") or "1970-01-01",
            reverse=True,
        )
        results[category] = category_items[:max_items]

    return results


def main():
    sources, settings = load_config()
    news = fetch_all(sources, settings)

    total = sum(len(items) for items in news.values())
    print(f"[INFO] Fetched {total} articles across {len(news)} categories")
    return news


if __name__ == "__main__":
    result = main()
    print(json.dumps(result, indent=2, ensure_ascii=False))
