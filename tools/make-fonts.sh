#!/usr/bin/env bash
# Makes the site's font file from Anek (Ek Type, SIL Open Font License 1.1, fonts/OFL.txt): its Latin letters only,
# because the site uses Roman letters only, for a global audience (the owner's word, 18 Dec 2026).
#   fonts/anek-latin.woff2       weights 400-800, widths 75-100 (condensed headings, normal text)
# Needs: curl and uv (it runs fontTools 4.61.1 without installing anything).
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
base=https://fonts.gstatic.com/s/anekdevanagari/v17
curl -fsS -o "$work/latin.woff2" "$base/jVyS7nP0CGrUsxB-QiRgw0NlLaVH8S3t.woff2"
ft() { uv run -q --with fonttools==4.61.1 --with brotli -- "$@"; }
ft fonttools varLib.instancer "$work/latin.woff2" wght=400:800 wdth=75:100 -o "$work/latin.ttf" -q
ft pyftsubset "$work/latin.ttf" --layout-features='*' --flavor=woff2 --output-file=fonts/anek-latin.woff2 \
  --unicodes="U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2190-2193,U+2212,U+2215,U+FEFF,U+FFFD"
ls -l fonts/*.woff2
