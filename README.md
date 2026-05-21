# Mimo-Pulse

Daily crypto + tech/AI analysis briefing powered by Xiaomi MiMo.

## What it does

1. Fetches latest news from RSS feeds (crypto + tech/AI)
2. Summarizes with MiMo LLM (`mimo-v2-flash`, fallback `mimo-v2.5`)
3. Delivers concise analysis briefing to Telegram or saves locally

## Setup

```bash
# Set your MiMo API key
echo 'MIMO_API_KEY=your_key_here' > .env

# Test
python3 main.py --json    # raw news (no API key needed)
python3 main.py            # full briefing (needs API key)
```

## Usage

```bash
python3 main.py              # Print + save to output/
python3 main.py --save       # Save to output/ only
python3 main.py --json       # Raw news JSON (no MiMo call)
python3 main.py --cron       # Cron mode: summary text only
```

## Sources

**Crypto:** CoinDesk, Cointelegraph, The Block, Decrypt
**Tech/AI:** TechCrunch, The Verge, Hacker News, Ars Technica

Edit `config/sources.json` to add/remove sources.

## Config

`config/settings.json`:
- `model` / `fallback_model`: MiMo models to use
- `max_items_per_category`: articles per category
- `max_age_hours`: skip older articles
- `language`: output language (id/en/zh)

## Cron

Runs daily at 08:00 WIB (00:00 UTC) via Hermes cron, delivered to Telegram.
