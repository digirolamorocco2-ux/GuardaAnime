#!/usr/bin/env bash
set -euo pipefail
# No deployment from a local shell, a preview, or an unverified checkout.
# GA_STAGE reconstructs the exact tree and exits before any API operation.
if [[ -z "${GA_STAGE:-}" ]]; then
  [[ "${WORKERS_CI:-}" == 1 && "${WORKERS_CI_BRANCH:-}" == main ]] || {
    echo "Production deployment is restricted to the existing Cloudflare main build."; exit 1;
  }
  [[ "${WORKERS_CI_COMMIT_SHA:-}" =~ ^[0-9a-f]{40}$ ]] &&
    [[ "$(git rev-parse HEAD)" == "$WORKERS_CI_COMMIT_SHA" ]] || {
      echo "Cloudflare checkout SHA mismatch; aborting."; exit 1;
    }
  [[ -z "${GA_BASE:-}" ]] || { echo "Production must use the verified RC12 release."; exit 1; }
  echo "PASS exact Cloudflare production checkout $WORKERS_CI_COMMIT_SHA"
fi
tmp="$(mktemp -d)"
repo="$(pwd)"
trap 'rm -rf "$tmp"' EXIT
if [ -n "${GA_BASE:-}" ]; then cp "$GA_BASE" "$tmp/release.zip"; else curl --fail --location --retry 3 https://github.com/digirolamorocco2-ux/GuardaAnime/releases/download/RC12/GuardaAnime_RC12_Smart_Filters.zip -o "$tmp/release.zip"; fi
echo "69f65c173eccca8afdc3c4da07d3a25f2a1b3246514385e0fe65dab8534ded94  $tmp/release.zip" | sha256sum -c -
unzip -tq "$tmp/release.zip"
unzip -q "$tmp/release.zip" -d "$tmp/source"
config="$(find "$tmp/source" -name wrangler.toml -type f -print -quit)"
test -n "$config"
cd "$(dirname "$config")"
test -f worker.mjs
test -f public/index.html
test -s public/catalog-2026-27.json.gz
for patch in rc13/apply.py rc14/apply.py rc14/sections.py rc15/apply.py; do
  python3 "$repo/$patch" public/index.html
done
python3 "$repo/rc17/apply.py" public
python3 "$repo/rc18/apply.py" public
python3 "$repo/rc19/apply.py" public
python3 "$repo/rc19/structure.py" public
python3 "$repo/rc19/search.py" public
python3 "$repo/rc19/polish.py" public
python3 "$repo/rc20/apply.py" public
python3 "$repo/rc21/apply.py" public
python3 "$repo/rc22/apply.py" public
python3 "$repo/rc24/build_data.py" public
python3 "$repo/rc24/apply.py" public
python3 "$repo/rc26/performance.py" public
python3 "$repo/rc27/apply.py" public
python3 "$repo/rc27/cineteca.py" public
python3 "$repo/play75/install.py" public
python3 "$repo/play76/install.py" public
python3 "$repo/play77/install.py" public
python3 "$repo/rc30/install.py" .
python3 "$repo/play55/install.py" .
python3 "$repo/preferences58/install.py" .
python3 "$repo/play73/install.py" .
python3 "$repo/play78/install.py" public
node --check public/play78/refine.js
python3 "$repo/play78/static-test.py" public
grep -q 'ga17home' public/index.html
node --check play73-entry.mjs
node --check public/play73/editorial.js
python3 "$repo/play73/check-config.py" .
python3 "$repo/play73/test_install.py" .
node --test "$repo/play74/media-range.test.mjs" "$repo/play75/search.test.cjs"
node --check public/play75/search.js
node --check public/play76/carousel.js
python3 "$repo/play76/static-test.py" public
python3 "$repo/play77/static-test.py" public
node --check public/play77/player.js
node --check public/local-video/controls.js
node --check public/spazio27/video.js
# Preserve all previous static assertions before expanding the local catalogue.
python3 "$repo/play79/install.py" public
python3 "$repo/play79/worker-install.py" .
node --check worker.mjs
python3 "$repo/play73/check-config.py" .
node --check public/play79/refine.js
python3 "$repo/play79/static-test.py" public
python3 "$repo/play80/install.py" public
python3 "$repo/play80/static-test.py" public
python3 "$repo/play81/install.py" public
python3 "$repo/play81/static-test.py" public
node --check worker.mjs
node --check public/spazio27/evening.js
python3 "$repo/play73/check-config.py" .
if [ -n "${GA_STAGE:-}" ]; then
  cp -r . "$GA_STAGE"
  exit 0
fi
# Native Workers Builds already supplies the configured authentication.
# Do not read, print, copy or rotate its credential. Read-only access is a gate.
export WRANGLER_SEND_METRICS=false
npm install --prefix "$tmp/play-cli" --no-audit --no-fund --save-exact wrangler@4.102.0
wrangler="$tmp/play-cli/node_modules/.bin/wrangler"
"$wrangler" deploy --dry-run --outdir "$tmp/play-bundle" --name guardaanime --keep-vars
echo "PASS bundle dry-run; no upload"
"$wrangler" deployments list --name guardaanime --json > "$tmp/play-deployments.json"
python3 - "$tmp/play-deployments.json" <<'PYJSON'
import json, sys
data = json.load(open(sys.argv[1]))
if isinstance(data, dict):
    data = data.get("deployments", data.get("result", []))
assert isinstance(data, list) and data, "No existing deployment history; refuse to publish"
print("PASS native credential authorized to read existing guardaanime deployments")
PYJSON
# GitHub has already checked browser regressions on this exact release; repeat
# the static/config and dry-run gates above on the native build before upload.
"$wrangler" deploy --name guardaanime --keep-vars
for attempt in 1 2 3 4 5; do
  if curl --fail --silent --show-error --max-time 20 -H 'Cache-Control: no-cache' "https://play.digirolamorocco.com/?release=$WORKERS_CI_COMMIT_SHA" -o "$tmp/live.html" &&
    grep -q 'data-dr-play="true"' "$tmp/live.html" &&
    grep -q '/play73/editorial.css' "$tmp/live.html" &&
    curl --fail --silent --show-error --max-time 20 "https://play.digirolamorocco.com/play73/editorial.css?release=$WORKERS_CI_COMMIT_SHA" -o "$tmp/live.css" &&
    cmp "$tmp/live.css" public/play73/editorial.css; then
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
    echo "PASS production M81 six additional official animation links"; exit 0
  fi
  sleep 5
done
echo "Production post-check failed; inspect deployment and previous version before any retry."
exit 1

