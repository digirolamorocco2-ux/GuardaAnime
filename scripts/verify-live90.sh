#!/usr/bin/env bash
set -euo pipefail
repo="$1"; tmp="$2"; commit="$3"
bash "$repo/scripts/verify-live89.sh" "$repo" "$tmp" "$commit"
source "$repo/scripts/fetch-live83.sh"
for file in refine.css player.js search.json it.vtt en.vtt es.vtt; do
  fetch "/play90/$file" "$tmp/m90-$file"
  cmp "$tmp/m90-$file" "public/play90/$file"
done
for marker in 'id="motion-graphics-90"' 'src="/play90/it.vtt"' 'https://www.raiplay.it/programmi/ipuffi' 'https://www.inter.it/it/inter-tv/canale/under-23'; do
  grep -Fq "$marker" "$tmp/live-catalogue.html"
done
python3 "$repo/play74/media-http.py" https://play.digirolamorocco.com --public public --files motion-graphics-90.webm
echo "PASS M90 exact public assets, legal sources, captions and actual byte ranges"
