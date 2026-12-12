#!/usr/bin/env bash
set -euo pipefail
tmp="$(mktemp -d)"
repo="$(pwd)"
trap 'rm -rf "$tmp"' EXIT
curl --fail --location --retry 3 'https://github.com/digirolamorocco2-ux/GuardaAnime/releases/download/RC12/GuardaAnime_RC12_Smart_Filters.zip' -o "$tmp/release.zip"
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
python3 "$repo/rc15/seed.py" .
sed -i 's/GuardaAnime 3.0 RC10/GuardaAnime 3.0 RC15/g' public/index.html
python3 "$repo/rc16/media.py" public
python3 "$repo/rc16/apply.py" public
grep -q 'ga16-shelf' public/index.html
grep -q 'rc15-panel' public/index.html
test -s public/episode-catalog/21.json
test -s public/episode-catalog/2224.json
if [ -f package-lock.json ]; then npm ci; elif [ -f package.json ]; then npm install; fi
npx wrangler deploy

