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
if [ ! -d "$repo/catalog-output" ]; then
  python3 "$repo/rc16/import_catalog.py" "$repo/catalog-output"
fi
python3 - "$repo/catalog-output" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1])
for aid in [1,20,21,1535,5114,16498,31964,38000,40748,44511]:
    d=json.loads((p/f'{aid}.json').read_text())
    assert d['anime_id']==aid
    ids=[e['mal_id'] for e in d['episodes']]
    assert ids and ids==sorted(set(ids))
PY
if [ -d "$repo/catalog-output" ]; then
python3 - "$repo/catalog-output" public/episode-catalog <<'PY'
import json,sys
from pathlib import Path
src,dst=map(Path,sys.argv[1:])
for f in src.glob('*.json'):
    new=json.loads(f.read_text())
    target=dst/f.name
    old=json.loads(target.read_text()) if target.exists() else {'anime_id':new['anime_id'],'episodes':[]}
    rows={e['mal_id']:e for e in new['episodes']}
    for e in old['episodes']:
        rows[e['mal_id']]={**rows.get(e['mal_id'],{}),**e}
    old['episodes']=[rows[n] for n in sorted(rows)]
    old['complete']=bool(old.get('complete') or new.get('complete'))
    target.write_text(json.dumps(old,ensure_ascii=False))
PY
fi
sed -i 's/GuardaAnime 3.0 RC10/GuardaAnime 3.0 RC16/g' public/index.html
grep -q 'rc15-panel' public/index.html
test -s public/episode-catalog/21.json
test -s public/episode-catalog/2224.json
if [ -f package-lock.json ]; then npm ci; elif [ -f package.json ]; then npm install; fi
npx wrangler deploy

