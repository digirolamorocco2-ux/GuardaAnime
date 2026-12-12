#!/usr/bin/env bash
set -euo pipefail
tmp="$(mktemp -d)"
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
if [ -f package-lock.json ]; then npm ci; elif [ -f package.json ]; then npm install; fi
npx wrangler deploy

# Trigger initial RC12 production build.
