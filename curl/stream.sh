#!/usr/bin/env bash
# Streaming chat completion. Prints raw server-sent events ending in "data: [DONE]".
# Sends one billed request.
set -euo pipefail
# shellcheck source=curl/_common.sh
source "$(dirname "$0")/_common.sh"
: "${ULTRAGPT_MODEL:?Set ULTRAGPT_MODEL to a chat model ID from https://developers.ultragpt.pro/models}"

json_body '{"model": os.environ["ULTRAGPT_MODEL"], "stream": True, "stream_options": {"include_usage": True}, "messages": [{"role": "user", "content": "Write a short haiku about APIs."}]}' |
  curl --fail-with-body --silent --show-error --no-buffer --max-time 120 \
    "$ULTRAGPT_BASE_URL/chat/completions" \
    -H "Authorization: Bearer $ULTRAGPT_API_KEY" \
    -H "Content-Type: application/json" \
    --data-binary @-
