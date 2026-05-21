#!/usr/bin/env bash
# Pulse - Cron runner
# Runs main.py and outputs the briefing for Hermes cron delivery.

set -euo pipefail

PROJECT_DIR="/root/projects/pulse"
cd "$PROJECT_DIR"

# Load API key if .env exists
if [ -f .env ]; then
    export $(grep -v '^#' .env | xargs)
fi

# Run briefing in cron mode (output summary text only)
python3 main.py --cron --save 2>/dev/null
