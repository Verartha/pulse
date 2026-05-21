#!/usr/bin/env python3
"""
Mimo-Pulse - Daily Crypto & Tech/AI Analysis Briefing
Powered by Xiaomi MiMo

Usage:
  python3 main.py              # Output to stdout
  python3 main.py --save       # Also save to output/
  python3 main.py --json       # Output raw news JSON (no MiMo call)
  python3 main.py --cron       # Cron mode: output summary text for delivery
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent))

from fetch_news import fetch_all, load_config
from summarize import summarize

OUTPUT_DIR = Path(__file__).parent / "output"


def main():
    parser = argparse.ArgumentParser(description="Mimo-Pulse - Daily Analysis Briefing")
    parser.add_argument("--save", action="store_true", help="Save briefing to file")
    parser.add_argument("--json", action="store_true", help="Output raw news JSON only")
    parser.add_argument("--cron", action="store_true", help="Cron mode: output summary only")
    args = parser.parse_args()

    # 1. Fetch news
    sources, settings = load_config()
    news = fetch_all(sources, settings)

    total = sum(len(items) for items in news.values())
    if total == 0:
        msg = "[WARN] No news articles fetched. Check network and RSS sources."
        print(msg, file=sys.stderr)
        if args.cron:
            print("")  # silent output = no delivery
        return

    if not args.cron:
        print(f"[INFO] Fetched {total} articles", file=sys.stderr)

    # 2. JSON mode: skip MiMo
    if args.json:
        print(json.dumps(news, indent=2, ensure_ascii=False))
        return

    # 3. Summarize with MiMo
    try:
        briefing = summarize(news)
    except SystemExit:
        # API key missing
        if args.cron:
            print("")
        return

    # 4. Output
    if args.cron:
        # Cron mode: just print the summary text (no extra formatting)
        print(briefing)
    else:
        print("\n" + "=" * 60)
        print(briefing)
        print("=" * 60)

    # 5. Save to file
    if args.save or not args.cron:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        out_file = OUTPUT_DIR / f"briefing-{date_str}.md"
        out_file.write_text(briefing)
        if not args.cron:
            print(f"\n[INFO] Saved to {out_file}", file=sys.stderr)


if __name__ == "__main__":
    main()
