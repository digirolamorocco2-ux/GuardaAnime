#!/usr/bin/env bash
# Run as a separate strict shell, so every failed probe exits the attempt.
# This script only makes read-only HTTP requests. It never deploys.
set -euo pipefail
repo="$1"
tmp="$2"
commit="$3"
mkdir -p "$tmp"
source "$repo/scripts/fetch-live83.sh"
[[ "$commit" =~ ^[0-9a-f]{40}$ ]]
# Cloudflare static HTML paths are extensionless in production. Never accept a 3xx empty response.

fetch "/" "$tmp/live.html"
grep -q 'data-dr-play="true"' "$tmp/live.html"
grep -q '/play73/editorial.css' "$tmp/live.html"
fetch "/play73/editorial.css" "$tmp/live.css"
cmp "$tmp/live.css" public/play73/editorial.css
fetch "/play82/refine.css" "$tmp/live-82.css"
cmp "$tmp/live-82.css" public/play82/refine.css
fetch "/local-video/catalogo" "$tmp/live-82-catalogue.html"
grep -q 'id="animation82"' "$tmp/live-82-catalogue.html"
echo "PASS production HTML and exact editorial CSS"
python3 "$repo/play74/media-http.py" https://play.digirolamorocco.com
echo "PASS production public media range checks"
fetch "/play75/search.js" "$tmp/live-search.js"
cmp "$tmp/live-search.js" public/play75/search.js
fetch "/anime/" "$tmp/live-search.html"
grep -q "/play75/search.js" "$tmp/live-search.html"
echo "PASS production exact search JS and catalogue HTML"
fetch "/play76/carousel.js" "$tmp/live-carousel.js"
cmp "$tmp/live-carousel.js" public/play76/carousel.js
grep -q 'data-play76-featured="true"' "$tmp/live.html"
grep -q 'id="featured76Data"' "$tmp/live-search.html"
fetch "/local-video/spring" "$tmp/live-credits.html"
grep -q 'id="crediti-play"' "$tmp/live-credits.html"
fetch "/local-video/catalogo" "$tmp/live-catalogue.html"
grep -q 'https://studio.blender.org/projects/agent-327/' "$tmp/live-catalogue.html"
echo "PASS production exact carousel JS, synchronized heroes and credit anchors"
fetch "/play77/player.js" "$tmp/live-player.js"
cmp "$tmp/live-player.js" public/play77/player.js
fetch "/play77/player.css" "$tmp/live-player.css"
cmp "$tmp/live-player.css" public/play77/player.css
grep -q 'data-play77-player="true"' "$tmp/live-credits.html"
echo "PASS production exact accessible player"
fetch "/play78/refine.js" "$tmp/live-refine.js"
cmp "$tmp/live-refine.js" public/play78/refine.js
fetch "/play78/refine.css" "$tmp/live-refine.css"
cmp "$tmp/live-refine.css" public/play78/refine.css
grep -q 'id="official78"' "$tmp/live-catalogue.html"
echo "PASS production exact refined navigation, player and official titles"
fetch "/play79/refine.js" "$tmp/live-79.js"
cmp "$tmp/live-79.js" public/play79/refine.js
fetch "/play79/refine.css" "$tmp/live-79.css"
cmp "$tmp/live-79.css" public/play79/refine.css
fetch "/local-video/manifest.json" "$tmp/live-79-manifest.json"
cmp "$tmp/live-79-manifest.json" public/local-video/manifest.json
grep -q 'id="official79"' "$tmp/live-catalogue.html"
for title in monkaa planet-earth; do
  fetch "/local-video/$title" "$tmp/live-79-$title.html"
  grep -q "/play79/refine.js" "$tmp/live-79-$title.html"
  grep -q 'id="crediti-play"' "$tmp/live-79-$title.html"
done
python3 "$repo/play74/media-http.py" https://play.digirolamorocco.com --public public --files monkaa.webm planet-earth.webm
echo "PASS production exact M79 assets, manifest and new local media ranges"
fetch "/play80/refine.css" "$tmp/live-80.css"
cmp "$tmp/live-80.css" public/play80/refine.css
grep -q 'id="animation80"' "$tmp/live-catalogue.html"
if grep -Eq 'sprite-fright\.html|cosmos\.html|neighbours_voisins|the-cat-came-back' "$tmp/live-catalogue.html"; then exit 1; fi
echo "PASS production M80 animation selection and withdrawn catalogue links"
fetch "/play81/refine.css" "$tmp/live-81.css"
cmp "$tmp/live-81.css" public/play81/refine.css
grep -q 'id="animation81"' "$tmp/live-catalogue.html"

echo "PASS production M81 six additional official animation links"
# Check exact M82 local manifest, credits and bounded media bytes.
grep -q 'id="animation82"' "$tmp/live-catalogue.html"
fetch "/local-video/humorous-phases" "$tmp/live-82-film.html"
grep -q 'data-slug="humorous-phases"' "$tmp/live-82-film.html"
grep -q 'https://creativecommons.org/publicdomain/mark/1.0/' "$tmp/live-82-film.html"
python3 "$repo/play74/media-http.py" https://play.digirolamorocco.com --public public --files humorous-phases.webm
echo "PASS production M82 exact new edition, rights/source credits and media"

fetch "/play83/refine.css" "$tmp/live-83.css"
cmp "$tmp/live-83.css" public/play83/refine.css
fetch "/play83/refine.js" "$tmp/live-83.js"
cmp "$tmp/live-83.js" public/play83/refine.js
grep -q 'id="animation83"' "$tmp/live-catalogue.html"
grep -q 'class="play83Skip"' "$tmp/live.html"
grep -q 'class="play83Skip"' "$tmp/live-82-film.html"
grep -q 'https://www.nfb.ca/film/boy_snow_goose/' "$tmp/live-catalogue.html"
echo "PASS production M83 keyboard access, exact assets and official catalogue"
# M86: validate the exact new stylesheet, real canonical paths and video sitemap.
fetch /play86/refine.css "$tmp/live-86.css"
cmp "$tmp/live-86.css" public/play86/refine.css
fetch /sitemap-play-videos.xml "$tmp/live-86-sitemap.xml"
cmp "$tmp/live-86-sitemap.xml" public/sitemap-play-videos.xml
fetch /sitemap.xml "$tmp/live-86-index.xml"
grep -q 'https://play.digirolamorocco.com/sitemap-play-videos.xml' "$tmp/live-86-index.xml"
grep -q 'class="play86Intro"' "$tmp/live.html"
grep -q '<meta property="og:type" content="website">' "$tmp/live.html"
grep -q '<link rel="canonical" href="https://play.digirolamorocco.com/local-video/humorous-phases">' "$tmp/live-82-film.html"
echo "PASS M86 exact public SEO assets, indexed video sitemap, canonical film, homepage metadata"

grep -q 'id="official86"' "$tmp/live-catalogue.html"
grep -q 'https://www.youtube.com/watch?v=LYvO8eaWJNc' "$tmp/live-catalogue.html"
grep -q 'https://orange.blender.org/download/' "$tmp/live-catalogue.html"
echo "PASS M86 official licensed external sources and archives"
fetch /play87/refine.css "$tmp/live-87.css"
cmp "$tmp/live-87.css" public/play87/refine.css
fetch /play87/refine.js "$tmp/live-87.js"
cmp "$tmp/live-87.js" public/play87/refine.js
fetch /play87/search.json "$tmp/live-87.json"
cmp "$tmp/live-87.json" public/play87/search.json
grep -q 'id="play87-search"' "$tmp/live-catalogue.html"
grep -q 'id="family87"' "$tmp/live-catalogue.html"
grep -q 'class="play87-discover"' "$tmp/live.html"
echo "PASS M87 exact search index, navigation, logo and player assets"
grep -q 'id="sport87"' "$tmp/live-catalogue.html"
grep -q 'data-video-id="k6NFICckV3g"' "$tmp/live-catalogue.html"
grep -q 'data-video-id="8UThxV3IHh4"' "$tmp/live-catalogue.html"
grep -q 'https://www.inter.it/it/inter-24-7' "$tmp/live-catalogue.html"
echo "PASS official football links and user-activated embedded player configuration"
grep -q 'id="football-87"' "$tmp/live-catalogue.html"
grep -q 'id="gameplay-87"' "$tmp/live-catalogue.html"
python3 "$repo/play74/media-http.py" https://play.digirolamorocco.com --public public --files football-87.webm gameplay-87.webm
echo "PASS new local CC clip byte ranges, including exact first/suffix bytes"
