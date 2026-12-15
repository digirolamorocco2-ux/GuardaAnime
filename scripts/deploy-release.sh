#!/usr/bin/env bash
set -euo pipefail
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
python3 "$repo/rc30/install.py" .
python3 "$repo/play55/install.py" .
python3 "$repo/preferences58/install.py" .
python3 "$repo/play73/install.py" .
grep -q 'ga17home' public/index.html
if [ -n "${GA_STAGE:-}" ]; then
  cp -r . "$GA_STAGE"
  exit 0
fi
npx wrangler deploy

