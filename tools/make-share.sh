#!/usr/bin/env bash
# Makes the share picture and the PNG icons with headless Chrome, from tools/share.html and favicon.svg:
#   media/share.png        1200 x 630, for links shared on WhatsApp, X, LinkedIn and the rest
#   favicon-32.png         32 x 32, for browsers without SVG icons
#   apple-touch-icon.png   180 x 180, on a full navy square
# Needs: Google Chrome (or Chromium) and ffmpeg.
set -euo pipefail
cd "$(dirname "$0")/.."
chrome=$(command -v google-chrome || command -v chromium || command -v chromium-browser)
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
shot() { "$chrome" --headless=new --hide-scrollbars --disable-gpu --user-data-dir="$work/profile" \
  --virtual-time-budget=3000 --window-size="$2" --screenshot="$3" "file://$PWD/tools/$1" 2>/dev/null; }
shot share.html 1200,630 media/share.png
shot icon.html 256,256 "$work/icon.png"
shot 'icon.html#pad' 256,256 "$work/icon-pad.png"
ffmpeg -loglevel error -y -i "$work/icon-pad.png" -vf "scale=180:180:flags=lanczos" apple-touch-icon.png
ffmpeg -loglevel error -y -i "$work/icon.png" -vf "scale=32:32:flags=lanczos" favicon-32.png
ls -l media/share.png apple-touch-icon.png favicon-32.png
