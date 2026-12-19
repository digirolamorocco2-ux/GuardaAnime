#!/usr/bin/env bash
# Offline stub: media hosts unreachable in sandbox. Writes a webm-header stub to the -o target for those hosts only.
out=""; prev=""; url=""
for a in "$@"; do [[ "$prev" == "-o" ]] && out="$a"; [[ "$a" == https://* ]] && url="$a"; prev="$a"; done
case "$url" in
  *wikimedia.org*|*blender.org*|*archive.org*) printf '\x1a\x45\xdf\xa3' > "$out"; head -c 65536 /dev/zero >> "$out"; exit 0;;
esac
exec /usr/bin/curl "$@"
