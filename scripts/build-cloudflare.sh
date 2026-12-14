#!/usr/bin/env bash
# Cloudflare Git build command: bash scripts/build-cloudflare.sh
# Deploy command (configured separately): npx wrangler deploy --config .cloudflare-stage/wrangler.toml
set -euo pipefail
cd "$(dirname "$0")/.."
stage="$(pwd)/.cloudflare-stage"
mkdir -p "$stage"
GA_STAGE="$stage" bash scripts/deploy-release.sh
test -s "$stage/public/index.html"
test -s "$stage/public/catalog-2026-27.json.gz"
test -s "$stage/wrangler.toml"
node --check "$stage/worker.mjs"
node --check "$stage/rooms.mjs"
gzip -t "$stage/public/catalog-2026-27.json.gz"
echo "Verified staging directory: $stage"
