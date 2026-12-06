#!/usr/bin/env bash
# Chat completion (POST /v1/chat/completions). Sends one billed request.
set -euo pipefail
# shellcheck source=curl/_common.sh
source "$(dirname "$0")/_common.sh"
: "${ULTRAGPT_MODEL:?Set ULTRAGPT_MODEL to a chat model ID from https://developers.ultragpt.pro/models}"

json_body '{"model": os.environ["ULTRAGPT_MODEL"], "messages": [{"role": "user", "content": "Say hello in one sentence."}]}' |
  curl --fail-with-body --silent --show-error --max-time 60 \
    "$ULTRAGPT_BASE_URL/chat/completions" \
    -H "Authorization: Bearer $ULTRAGPT_API_KEY" \
    -H "Content-Type: application/json" \
    --data-binary @-
echo
