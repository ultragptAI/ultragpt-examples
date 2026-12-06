#!/usr/bin/env bash
# Run every example against the offline mock server (tests/mock_server.py).
# No real key is used and no request reaches api.ultragpt.pro, so nothing is billed.
#
# Requires: Python deps (pip install -r requirements.txt) and, for the Node.js
# examples, `npm install`. Node examples are skipped if node_modules is missing.
set -euo pipefail
cd "$(dirname "$0")/.."

PY="${PYTHON:-python3}"
PORT="${MOCK_PORT:-$(( 20000 + RANDOM % 20000 ))}"

"$PY" tests/mock_server.py "$PORT" &
MOCK_PID=$!
trap 'kill "$MOCK_PID" 2>/dev/null || true' EXIT

for _ in $(seq 1 50); do
  curl --silent --output /dev/null "http://127.0.0.1:$PORT/" && break
  sleep 0.1
done

# Deliberately overwrite anything from the caller's environment: never use a real key here.
export ULTRAGPT_API_KEY="ugpt_test_mock_key"
export ULTRAGPT_MODEL="mock-model"
export ULTRAGPT_BASE_URL="http://127.0.0.1:$PORT/v1"
EXPECT="Hello from the UltraGPT mock server."

pass=0; fail=0; skip=0
# run_contains NAME NEEDLE CMD...: pass if CMD succeeds and its output contains NEEDLE.
run_contains() {
  local name="$1" needle="$2"; shift 2
  local out line
  if out="$("$@" 2>&1)" && grep -qF "$needle" <<<"$out"; then
    echo "PASS  $name"; pass=$((pass + 1))
  else
    echo "FAIL  $name"
    while IFS= read -r line; do echo "      $line"; done <<<"$out"
    fail=$((fail + 1))
  fi
}
run() { local name="$1"; shift; run_contains "$name" "$EXPECT" "$@"; }

run "python/chat.py"               "$PY" python/chat.py
run "python/stream.py"             "$PY" python/stream.py
run "python/anthropic_messages.py" "$PY" python/anthropic_messages.py
run "python/anthropic_stream.py"   "$PY" python/anthropic_stream.py

if [[ -d node_modules/openai && -d node_modules/@anthropic-ai/sdk ]]; then
  run "javascript/chat.mjs"             node javascript/chat.mjs
  run "javascript/stream.mjs"           node javascript/stream.mjs
  run "javascript/anthropic.mjs"        node javascript/anthropic.mjs
  run "javascript/anthropic-stream.mjs" node javascript/anthropic-stream.mjs
else
  echo "SKIP  javascript/* (run npm install first)"; skip=$((skip + 4))
fi

run          "curl/chat.sh"      bash curl/chat.sh
run_contains "curl/stream.sh"    "data: [DONE]" bash curl/stream.sh
run          "curl/anthropic.sh" bash curl/anthropic.sh
run_contains "curl/models.sh"    '"mock-model"' bash curl/models.sh
run_contains "curl/key.sh"       '"usage_daily"' bash curl/key.sh

echo "--- $pass passed, $fail failed, $skip skipped"
[[ "$fail" -eq 0 ]]
