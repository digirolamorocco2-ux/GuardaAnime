#!/usr/bin/env bash
set -euo pipefail
repo="$1"; tmp="$2"; commit="$3"
bash "$repo/scripts/verify-live90.sh" "$repo" "$tmp" "$commit"
source "$repo/scripts/fetch-live83.sh"
for file in refine.css nav.js search.json; do
  fetch "/play91/$file" "$tmp/m91-$file"
  cmp "$tmp/m91-$file" "public/play91/$file"
done
for marker in 'play91-sections' 'https://www.raiplay.it/programmi/peanuts' 'https://www.raiplay.it/programmi/ilpiccoloprincipeeisuoiamici' 'https://www.raiplay.it/programmi/lupo' 'https://www.raiplay.it/programmi/giulioconiglio'; do
  grep -Fq "$marker" "$tmp/live-catalogue.html"
done
echo 'PASS M91 exact public assets and verified source links'
