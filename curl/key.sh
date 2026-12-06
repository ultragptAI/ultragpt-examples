#!/usr/bin/env bash
# Show the calling key's limits and spend (GET /v1/key) and the credit balance
# (GET /v1/credits). Neither call generates tokens.
set -euo pipefail
# shellcheck source=curl/_common.sh
source "$(dirname "$0")/_common.sh"

for path in key credits; do
  echo "# GET /v1/$path"
  curl --fail-with-body --silent --show-error --max-time 30 \
    "$ULTRAGPT_BASE_URL/$path" \
    -H "Authorization: Bearer $ULTRAGPT_API_KEY"
  echo
done
