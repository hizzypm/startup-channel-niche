#!/usr/bin/env bash
# One-time install. Safe to run again.
set -euo pipefail
cd "$(dirname "$0")/.."
for c in ffmpeg ffprobe node; do command -v $c >/dev/null || { echo "Missing $c. Mac: brew install ffmpeg node | Ubuntu: apt install ffmpeg nodejs npm"; exit 1; }; done
npm install --silent --no-fund --no-audit
if command -v uv >/dev/null; then [ -d .venv ] || uv venv -q --python 3.12 .venv; uv pip install -q --python .venv/bin/python -r requirements.txt
else python3 -m venv .venv; .venv/bin/pip install -q -r requirements.txt; fi
node scripts/render.mjs --probe || { echo "No Chrome found, installing Chromium"; npx --yes playwright-core install chromium; node scripts/render.mjs --probe; }
[ "$(uname)" = Linux ] && ! fc-list 2>/dev/null | grep -qi emoji && echo "Note: install fonts-noto-color-emoji so emoji icons appear."
echo "Ready."
