#!/usr/bin/env python3
"""MiMo API integration for news summarization."""

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

SETTINGS_FILE = Path(__file__).parent / "config" / "settings.json"

MIMO_BASE_URL = "https://api.xiaomimimo.com/v1/chat/completions"


def get_api_key() -> str:
    """Get MiMo API key from env."""
    key = os.environ.get("MIMO_API_KEY")
    if not key:
        # Try .env file
        env_file = Path(__file__).parent / ".env"
        if env_file.exists():
            for line in env_file.read_text().splitlines():
                if line.startswith("MIMO_API_KEY="):
                    key = line.split("=", 1)[1].strip().strip('"').strip("'")
                    break
    if not key:
        print("[ERROR] MIMO_API_KEY not set. Set in env or create .env file.", file=sys.stderr)
        sys.exit(1)
    return key


def load_settings() -> dict:
    with open(SETTINGS_FILE) as f:
        return json.load(f)


def build_prompt(news_data: dict[str, list[dict]], settings: dict) -> str:
    """Build the summarization prompt from news data."""
    language = settings.get("language", "id")
    tone = settings.get("tone", "concise, technical")

    lang_map = {
        "id": "Bahasa Indonesia",
        "en": "English",
        "zh": "Chinese",
    }
    lang_name = lang_map.get(language, "English")

    sections = []
    for category, items in news_data.items():
        if not items:
            continue

        cat_label = {
            "crypto": "Crypto & Web3",
            "tech": "Tech & AI",
        }.get(category, category.upper())

        section_lines = [f"\n## {cat_label}"]
        for item in items:
            source = item.get("source", "Unknown")
            title = item["title"]
            summary = item.get("summary", "")
            line = f"- **[{source}]** {title}"
            if summary:
                line += f"\n  {summary}"
            section_lines.append(line)

        sections.append("\n".join(section_lines))

    news_text = "\n".join(sections)

    prompt = f"""You are the editor of **Mimo-Pulse**, a daily crypto & tech analysis briefing.

Summarize the following news into a concise, high-signal analysis.

Language: {lang_name}
Tone: {tone}

Format:
- Header: `**Mimo-Pulse** — {datetime.now(timezone.utc).strftime("%d %B %Y")}`
- Group by category (Crypto, Tech/AI)
- For each category, pick the 3-5 most significant stories
- Each story: 1-2 sentence analysis + source in backticks
- End with **Key Takeaways**: 2-3 bullet points with actionable insight
- Use Telegram markdown: **bold**, *italic*, `code`
- No emoji. No hype. Direct and analytical.

News data:
{news_text}
"""
    return prompt


def call_mimo(prompt: str, api_key: str, settings: dict) -> str:
    """Call MiMo API for summarization."""
    model = settings.get("model", "mimo-v2-flash")
    fallback = settings.get("fallback_model", "mimo-v2.5")

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "You are a concise news briefing writer. No emoji. No filler. Direct tone."
            },
            {
                "role": "user",
                "content": prompt,
            }
        ],
        "temperature": 0.3,
        "max_tokens": 1500,
    }

    for m in [model, fallback]:
        payload["model"] = m
        try:
            resp = requests.post(
                MIMO_BASE_URL,
                headers=headers,
                json=payload,
                timeout=30,
            )
            if resp.status_code == 200:
                data = resp.json()
                return data["choices"][0]["message"]["content"]
            else:
                print(f"[WARN] MiMo API ({m}) returned {resp.status_code}: {resp.text[:200]}", file=sys.stderr)
        except Exception as e:
            print(f"[WARN] MiMo API ({m}) error: {e}", file=sys.stderr)

    return "[ERROR] All MiMo models failed. Check API key and network."


def summarize(news_data: dict[str, list[dict]]) -> str:
    """Full pipeline: build prompt → call MiMo → return summary."""
    settings = load_settings()
    api_key = get_api_key()
    prompt = build_prompt(news_data, settings)
    return call_mimo(prompt, api_key, settings)
