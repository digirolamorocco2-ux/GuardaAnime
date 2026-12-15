#!/usr/bin/env bash
set -euo pipefail
repo="$1"; tmp="$2"; commit="$3"
bash "$repo/scripts/verify-live88.sh" "$repo" "$tmp" "$commit"
source "$repo/scripts/fetch-live83.sh"
for file in refine.css player.js search.json; do
  fetch "/play89/$file" "$tmp/m89-$file"
  cmp "$tmp/m89-$file" "public/play89/$file"
done
for marker in 'id="fantasmagorie-89"' 'class="play89-favourites"' 'https://www.raiplay.it/programmi/topogigio' 'https://www.inter.it/it/inter-tv/canale/femminile'; do
  grep -Fq "$marker" "$tmp/live-catalogue.html"
done
python3 "$repo/play74/media-http.py" https://play.digirolamorocco.com --public public --files fantasmagorie-89.webm
echo "PASS M89 exact public assets, legal catalogue additions and actual byte ranges"
