#!/usr/bin/env bash
# One-time session setup for reel-studio (idempotent). Run from anywhere: bash skills/reel-studio/scripts/setup.sh
set -e
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
pip install -q --root-user-action=ignore scenedetect opencv-python-headless "rembg[cpu]" 2>/dev/null \
  || pip install -q scenedetect opencv-python-headless "rembg[cpu]"
mkdir -p ~/.claude/instagram && cp "$ROOT/skills/instagram-agent/voice.md" ~/.claude/instagram/voice.md
echo "reel-studio setup ok"
