#!/bin/bash
# doodle-story-video - macOS / Linux setup for Claude Code. Run from the cloned folder: ./install.sh
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
[ "$HERE" = "$HOME/.claude/skills/doodle-story-video" ] || echo "WARNING: clone into ~/.claude/skills/doodle-story-video so Claude Code finds the skill"
command -v ffmpeg >/dev/null || { echo "ffmpeg missing: brew install ffmpeg (macOS) / sudo apt install ffmpeg"; exit 1; }
PY=$(command -v python3 || command -v python)
"$PY" "$HERE/scripts/setup.py"
echo "Done. Restart Claude Code; the skill 'doodle-story-video' will show up."
