#!/bin/sh
# Rebuilds fonts/barlow-condensed-latin-{600,800}.woff2 (card lettering) from the npm package @fontsource/barlow-condensed (SIL OFL 1.1).
# Needs: npm, python3 with fonttools and brotli (pip install fonttools brotli). Run from the repo root: sh tools/build_fonts.sh
set -e
ROOT=$(pwd); W=$(mktemp -d); cd "$W"; npm init -y >/dev/null; npm i @fontsource/barlow-condensed >/dev/null
F=node_modules/@fontsource/barlow-condensed/files
for w in 600 800; do
  pyftmerge $F/barlow-condensed-latin-$w-normal.woff2 $F/barlow-condensed-latin-ext-$w-normal.woff2 $F/barlow-condensed-vietnamese-$w-normal.woff2 --output-file=m$w.ttf
  pyftsubset m$w.ttf --unicodes="U+0020-007E,U+00A0-024F,U+0300-0308,U+1E00-1EFF,U+2013,U+2014,U+2018,U+2019,U+201C,U+201D,U+2022,U+2026,U+20AC" --flavor=woff2 --layout-features='kern,liga,tnum,lnum' --output-file="$ROOT/fonts/barlow-condensed-latin-$w.woff2"
done
cp node_modules/@fontsource/barlow-condensed/LICENSE "$ROOT/fonts/OFL-BarlowCondensed.txt"
