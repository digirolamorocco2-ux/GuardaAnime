#!/usr/bin/env bash
set -euo pipefail
repo="$1"; tmp="$2"; commit="$3"
bash "$repo/scripts/verify-live87.sh" "$repo" "$tmp" "$commit"
source "$repo/scripts/fetch-live83.sh"
for file in refine.css player.js search.json; do
  fetch "/play88/$file" "$tmp/m88-$file"
  cmp "$tmp/m88-$file" "public/play88/$file"
done
for marker in 'id="animation-88"' 'id="gameplay-88"' 'class="play88-collections"' 'https://www.raiplay.it/programmi/heidi3d' 'https://www.inter.it/it/inter-tv/category/extended-highlights'; do
  grep -Fq "$marker" "$tmp/live-catalogue.html"
done
python3 "$repo/play74/media-http.py" https://play.digirolamorocco.com --public public --files animation-88.webm gameplay-88.webm
echo "PASS M88 exact public assets, legal catalogue additions and actual byte ranges"
