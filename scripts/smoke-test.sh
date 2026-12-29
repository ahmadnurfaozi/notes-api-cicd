#!/usr/bin/env bash
# Usage: smoke-test.sh URL. Writes a note through a running API and reads it back.
set -euo pipefail

url=$1
note="smoke test $RANDOM"

curl --fail --silent --show-error --retry 20 --retry-delay 1 --retry-all-errors "$url/ready"
curl --fail --silent --show-error "$url/health"
curl --fail --silent --show-error --json "{\"text\": \"$note\"}" "$url/notes"
curl --fail --silent --show-error "$url/notes" | grep --quiet "$note"

echo "Smoke test passed: $url"