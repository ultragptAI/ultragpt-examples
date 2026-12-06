#!/usr/bin/env bash
# List the models your key can use (GET /v1/models). No tokens are generated.
set -euo pipefail
# shellcheck source=curl/_common.sh
source "$(dirname "$0")/_common.sh"

curl --fail-with-body --silent --show-error --max-time 30 \
  "$ULTRAGPT_BASE_URL/models" \
  -H "Authorization: Bearer $ULTRAGPT_API_KEY"
echo
