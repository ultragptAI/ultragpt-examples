# shellcheck shell=bash
# Shared settings for the cURL examples. Sourced, not executed.
: "${ULTRAGPT_API_KEY:?Set ULTRAGPT_API_KEY (see .env.example)}"
ULTRAGPT_BASE_URL="${ULTRAGPT_BASE_URL:-https://api.ultragpt.pro/v1}"
ULTRAGPT_BASE_URL="${ULTRAGPT_BASE_URL%/}"
export ULTRAGPT_BASE_URL

# Build a JSON body safely (no shell interpolation into JSON) with Python 3.
# Usage: json_body '<python expression using os.environ>'
json_body() {
  python3 -c "import json, os; print(json.dumps($1))"
}
