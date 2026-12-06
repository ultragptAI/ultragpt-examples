#!/usr/bin/env bash
# Anthropic-compatible message (POST /v1/messages). Sends one billed request.
set -euo pipefail
# shellcheck source=curl/_common.sh
source "$(dirname "$0")/_common.sh"
: "${ULTRAGPT_MODEL:?Set ULTRAGPT_MODEL to a chat model ID from https://developers.ultragpt.pro/models}"

json_body '{"model": os.environ["ULTRAGPT_MODEL"], "max_tokens": 256, "messages": [{"role": "user", "content": "Say hello in one sentence."}]}' |
  curl --fail-with-body --silent --show-error --max-time 60 \
    "$ULTRAGPT_BASE_URL/messages" \
    -H "x-api-key: $ULTRAGPT_API_KEY" \
    -H "anthropic-version: 2023-06-01" \
    -H "Content-Type: application/json" \
    --data-binary @-
echo
