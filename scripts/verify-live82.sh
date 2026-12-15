#!/usr/bin/env bash
# Run as a separate strict shell, so every failed probe exits the attempt.
# This script only makes read-only HTTP requests. It never deploys.
set -euo pipefail
repo="$1"
tmp="$2"
commit="$3"
mkdir -p "$tmp"
curl --fail --silent --show-error --max-time 20 -H 'Cache-Control: no-cache' "https://play.digirolamorocco.com/?release=$commit" -o "$tmp/live.html"
grep -q 'data-dr-play="true"' "$tmp/live.html"
grep -q '/play73/editorial.css' "$tmp/live.html"
curl --fail --silent --show-error --max-time 20 "https://play.digirolamorocco.com/play73/editorial.css?release=$commit" -o "$tmp/live.css"
cmp "$tmp/live.css" public/play73/editorial.css
curl --fail --silent --show-error --max-time 20 https://play.digirolamorocco.com/play82/refine.css -o "$tmp/live-82.css"
cmp "$tmp/live-82.css" public/play82/refine.css
curl --fail --silent --show-error --max-time 20 https://play.digirolamorocco.com/local-video/catalogo.html -o "$tmp/live-82-catalogue.html"
grep -q 'id="animation82"' "$tmp/live-82-catalogue.html"
echo "PASS production HTML and exact editorial CSS"
python3 "$repo/play74/media-http.py" https://play.digirolamorocco.com
echo "PASS production public media range checks"
curl --fail --silent --show-error --max-time 20 https://play.digirolamorocco.com/play75/search.js -o "$tmp/live-search.js"
cmp "$tmp/live-search.js" public/play75/search.js
curl --fail --silent --show-error --max-time 20 https://play.digirolamorocco.com/anime/ -o "$tmp/live-search.html"
grep -q "/play75/search.js" "$tmp/live-search.html"
echo "PASS production exact search JS and catalogue HTML"
curl --fail --silent --show-error --max-time 20 https://play.digirolamorocco.com/play76/carousel.js -o "$tmp/live-carousel.js"
cmp "$tmp/live-carousel.js" public/play76/carousel.js
grep -q 'data-play76-featured="true"' "$tmp/live.html"
grep -q 'id="featured76Data"' "$tmp/live-search.html"
curl --fail --silent --show-error --max-time 20 https://play.digirolamorocco.com/local-video/spring.html -o "$tmp/live-credits.html"
grep -q 'id="crediti-play"' "$tmp/live-credits.html"
curl --fail --silent --show-error --max-time 20 https://play.digirolamorocco.com/local-video/catalogo.html -o "$tmp/live-catalogue.html"
grep -q 'https://studio.blender.org/projects/agent-327/' "$tmp/live-catalogue.html"
echo "PASS production exact carousel JS, synchronized heroes and credit anchors"
curl --fail --silent --show-error --max-time 20 https://play.digirolamorocco.com/play77/player.js -o "$tmp/live-player.js"
cmp "$tmp/live-player.js" public/play77/player.js
curl --fail --silent --show-error --max-time 20 https://play.digirolamorocco.com/play77/player.css -o "$tmp/live-player.css"
cmp "$tmp/live-player.css" public/play77/player.css
grep -q 'data-play77-player="true"' "$tmp/live-credits.html"
echo "PASS production exact accessible player"
curl --fail --silent --show-error --max-time 20 https://play.digirolamorocco.com/play78/refine.js -o "$tmp/live-refine.js"
cmp "$tmp/live-refine.js" public/play78/refine.js
curl --fail --silent --show-error --max-time 20 https://play.digirolamorocco.com/play78/refine.css -o "$tmp/live-refine.css"
cmp "$tmp/live-refine.css" public/play78/refine.css
grep -q 'id="official78"' "$tmp/live-catalogue.html"
echo "PASS production exact refined navigation, player and official titles"
curl --fail --silent --show-error --max-time 20 https://play.digirolamorocco.com/play79/refine.js -o "$tmp/live-79.js"
cmp "$tmp/live-79.js" public/play79/refine.js
curl --fail --silent --show-error --max-time 20 https://play.digirolamorocco.com/play79/refine.css -o "$tmp/live-79.css"
cmp "$tmp/live-79.css" public/play79/refine.css
curl --fail --silent --show-error --max-time 20 https://play.digirolamorocco.com/local-video/manifest.json -o "$tmp/live-79-manifest.json"
cmp "$tmp/live-79-manifest.json" public/local-video/manifest.json
grep -q 'id="official79"' "$tmp/live-catalogue.html"
for title in monkaa planet-earth; do
  curl --fail --silent --show-error --max-time 20 "https://play.digirolamorocco.com/local-video/$title.html" -o "$tmp/live-79-$title.html"
  grep -q "/play79/refine.js" "$tmp/live-79-$title.html"
  grep -q 'id="crediti-play"' "$tmp/live-79-$title.html"
done
python3 "$repo/play74/media-http.py" https://play.digirolamorocco.com --public public --files monkaa.webm planet-earth.webm
echo "PASS production exact M79 assets, manifest and new local media ranges"
curl --fail --silent --show-error --max-time 20 https://play.digirolamorocco.com/play80/refine.css -o "$tmp/live-80.css"
cmp "$tmp/live-80.css" public/play80/refine.css
grep -q 'id="animation80"' "$tmp/live-catalogue.html"
if grep -Eq 'sprite-fright\.html|cosmos\.html|neighbours_voisins|the-cat-came-back' "$tmp/live-catalogue.html"; then exit 1; fi
echo "PASS production M80 animation selection and withdrawn catalogue links"
curl --fail --silent --show-error --max-time 20 https://play.digirolamorocco.com/play81/refine.css -o "$tmp/live-81.css"
cmp "$tmp/live-81.css" public/play81/refine.css
grep -q 'id="animation81"' "$tmp/live-catalogue.html"

echo "PASS production M81 six additional official animation links"
# Check exact new local manifest, credits and bounded media bytes.
grep -q 'id="animation82"' "$tmp/live-catalogue.html"
curl --fail --silent --show-error --max-time 20 https://play.digirolamorocco.com/local-video/humorous-phases.html -o "$tmp/live-82-film.html"
grep -q 'data-slug="humorous-phases"' "$tmp/live-82-film.html"
grep -q 'https://creativecommons.org/publicdomain/mark/1.0/' "$tmp/live-82-film.html"
python3 "$repo/play74/media-http.py" https://play.digirolamorocco.com --public public --files humorous-phases.webm
echo "PASS production M82 exact new edition, rights/source credits and media"
