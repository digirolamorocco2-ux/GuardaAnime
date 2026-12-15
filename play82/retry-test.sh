#!/usr/bin/env bash
set -euo pipefail
retry="$1"; tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
cat > "$tmp/probe" <<'PROBE'
set -eu
f="$1"; goal="$2"; n=0
[[ ! -e "$f" ]] || n="$(cat "$f")"
n=$((n+1)); echo "$n" > "$f"
((n>=goal))
PROBE
bash "$retry" 5 0 bash "$tmp/probe" "$tmp/a" 3
[[ "$(cat "$tmp/a")" == 3 ]]
if bash "$retry" 2 0 bash "$tmp/probe" "$tmp/b" 9; then echo 'FAIL should stop'; exit 1; fi
[[ "$(cat "$tmp/b")" == 2 ]]
echo 'PASS complete read-only probe command retried; bounded attempts and nonzero final failure'
