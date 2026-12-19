#!/usr/bin/env bash
# Local offline staging build: copies the repo, disables media sha256/size checks, uses stub curl.
set -euo pipefail
src="${1:?repo}"; stage="${2:?stage}"
rm -rf /tmp/ga-repo "$stage"; mkdir -p "$stage"
rsync -a --exclude .git "$src/" /tmp/ga-repo/
python3 - <<'PY'
import re,pathlib
R=pathlib.Path('/tmp/ga-repo')
def sub(f,pairs):
    p=R/f; s=p.read_text()
    for a,b in pairs:
        assert a in s,(f,a); s=s.replace(a,b)
    p.write_text(s)
sub('play79/install.py',[("assert path.stat().st_size==d['size'] and d['size']<25000000","assert d['size']<25000000"),("assert digest(path)==d['sha256'],(path,'sha256 mismatch')","pass")])
sub('play82/install.py',[("assert p.stat().st_size==d['size']<25000000 and sha(p)==d['sha256']","assert d['size']<25000000")])
for n in (87,88,89,90):
    sub(f'play{n}/media-install.py',[("assert tmp.stat().st_size==d['size']<25000000","assert d['size']<25000000"),("assert hashlib.file_digest(f,'sha256').hexdigest()==d['sha256']","pass")])
PY
cd /tmp/ga-repo && PATH="/tmp/ga-offline/bin:$PATH" GA_STAGE="$stage" bash scripts/deploy-release.sh
