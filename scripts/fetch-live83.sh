#!/usr/bin/env bash
# Exact canonical HTTPS origin; reject redirects, empty responses, errors and unverified status.
fetch(){
  local path="$1" out="$2" code
  [[ "$path" == /* && "$path" != //* && "$path" != *\\* ]] || return 1
  code=$(curl --fail --silent --show-error --proto '=https' --max-time 20 -H 'Cache-Control: no-cache' -w '%{http_code}' "https://play.digirolamorocco.com$path" -o "$out") || return 1
  [[ "$code" == 200 && -s "$out" ]] || { echo "FAIL canonical probe $path HTTP $code" >&2; return 1; }
  echo "PASS canonical probe $path HTTP $code"
}
