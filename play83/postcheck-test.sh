#!/usr/bin/env bash
set -euo pipefail
source "$1"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
curl(){
  local out='' arg prev=''
  for arg in "$@"; do [[ "$prev" == -o ]] && out="$arg";prev="$arg";done
  [[ -n "$out" ]] || return 2
  [[ " $* " == *' https://play.digirolamorocco.com/local-video/catalogo '* ]] || return 2
  if [[ "${TEST_HTTP:-200}" == 200 ]];then printf 'body' >"$out";else : > "$out";fi
  printf '%s' "${TEST_HTTP:-200}"
}
fetch /local-video/catalogo "$tmp/probe"
if TEST_HTTP=307 fetch /local-video/catalogo "$tmp/probe";then echo 'accepted redirect';exit 1;fi
if fetch '//evil.example/' "$tmp/probe";then echo 'accepted alternate origin';exit 1;fi
echo 'PASS canonical status/redirect/origin gate'
