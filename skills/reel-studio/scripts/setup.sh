#!/usr/bin/env bash
# One-time session setup for reel-studio (idempotent). Run from anywhere: bash skills/reel-studio/scripts/setup.sh
set -e
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
pip install -q --root-user-action=ignore scenedetect opencv-python-headless "rembg[cpu]" 2>/dev/null \
  || pip install -q scenedetect opencv-python-headless "rembg[cpu]"
pip install -q --root-user-action=ignore mediapipe 2>/dev/null || true                       # mocap.py (rule 5.9)
command -v apt-get >/dev/null && (apt-get install -y -q libegl1 libgles2 >/dev/null 2>&1 || (apt-get update -q >/dev/null 2>&1 && apt-get install -y -q libegl1 libgles2 >/dev/null 2>&1)) || true
mkdir -p ~/.claude/instagram && cp "$ROOT/skills/instagram-agent/voice.md" ~/.claude/instagram/voice.md
echo "reel-studio setup ok"
