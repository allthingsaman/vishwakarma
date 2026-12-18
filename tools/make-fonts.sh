#!/usr/bin/env bash
# Makes the site's two font files from Anek Devanagari (Ek Type, SIL Open Font License 1.1, fonts/OFL.txt).
#   fonts/anek-latin.woff2       English: weights 400-800, widths 75-100 (condensed headings, normal text)
#   fonts/anek-hindi.woff2       Hindi: only the letters in tools/hindi-text.txt, weights 500-800, width 82
# The Hindi file keeps every joined-letter shape those letters can make, so words like विश्वकर्मा set
# correctly. When a page needs new Hindi words, add them to tools/hindi-text.txt and run this again.
# Needs: curl and uv (it runs fontTools 4.61.1 without installing anything).
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
base=https://fonts.gstatic.com/s/anekdevanagari/v17
curl -fsS -o "$work/latin.woff2" "$base/jVyS7nP0CGrUsxB-QiRgw0NlLaVH8S3t.woff2"
curl -fsS -o "$work/deva.woff2"  "$base/jVyS7nP0CGrUsxB-QiRgw0NlLaVH8C3tQRw.woff2"
ft() { uv run -q --with fonttools==4.61.1 --with brotli -- "$@"; }
ft fonttools varLib.instancer "$work/latin.woff2" wght=400:800 wdth=75:100 -o "$work/latin.ttf" -q
ft fonttools varLib.instancer "$work/deva.woff2" wght=500:800 wdth=82 -o "$work/deva.ttf" -q
ft pyftsubset "$work/latin.ttf" --layout-features='*' --flavor=woff2 --output-file=fonts/anek-latin.woff2 \
  --unicodes="U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2190-2193,U+2212,U+2215,U+FEFF,U+FFFD"
ft pyftsubset "$work/deva.ttf" --layout-features='*' --flavor=woff2 --output-file=fonts/anek-hindi.woff2 \
  --text-file=tools/hindi-text.txt
ls -l fonts/*.woff2
