#!/usr/bin/env bash
# Prepares a fresh session to draw and voice Hindu Mythology videos.
# The studio scripts expect /home/claude/<folder>/..., so they are copied there.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p /home/claude ~/.fonts
cp -rn "$REPO/mythology/studio/." /home/claude/
cp "$REPO/mythology/fonts/"*.ttf ~/.fonts/ && fc-cache -f >/dev/null 2>&1 || true
mkdir -p /home/claude/archanacontent
[ -e /home/claude/archanacontent/channel-engine ] || ln -s "$REPO" /home/claude/archanacontent/channel-engine
command -v rsvg-convert >/dev/null || sudo apt-get install -y -q librsvg2-bin
command -v convert >/dev/null || sudo apt-get install -y -q imagemagick
command -v ffmpeg >/dev/null || sudo apt-get install -y -q ffmpeg
pip install -q --break-system-packages kokoro-onnx soundfile numpy pillow 2>/dev/null || pip install -q kokoro-onnx soundfile numpy pillow
bash "$REPO/scripts/setup_models.sh" >/dev/null
echo "studio ready"
