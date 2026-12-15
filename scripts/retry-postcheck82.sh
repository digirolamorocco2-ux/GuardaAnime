#!/usr/bin/env bash
# Only retries the supplied verification command. Caller must supply a read-only command.
set -euo pipefail
attempts="$1"; delay="$2"; shift 2
[[ "$attempts" =~ ^[1-5]$ && "$delay" =~ ^([0-9]|[1-2][0-9])$ && $# -gt 0 ]]
for ((attempt=1; attempt<=attempts; attempt++)); do
  if "$@"; then
    echo "PASS all production probes at attempt $attempt"
    exit 0
  fi
  echo "WARNING verification attempt $attempt/$attempts failed (no new upload)" >&2
  if ((attempt < attempts)); then sleep "$delay"; fi
done
echo "Production post-check failed; inspect live content and build logs. Do not retry deployment automatically." >&2
exit 1
