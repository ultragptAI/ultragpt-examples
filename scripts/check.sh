#!/usr/bin/env bash
# Static checks for every example. Makes no network requests and needs no key.
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"

echo "== Python: compile"
"$PY" -m py_compile python/*.py tests/*.py scripts/*.py

echo "== JavaScript: syntax"
for f in javascript/*.mjs; do node --check "$f"; done

echo "== Shell: syntax"
for f in curl/*.sh scripts/*.sh; do bash -n "$f"; done
if command -v shellcheck >/dev/null; then
  shellcheck -x curl/*.sh scripts/*.sh
else
  echo "   (shellcheck not installed; skipped)"
fi

echo "== JSON"
for f in package.json postman/*.json; do "$PY" -m json.tool "$f" >/dev/null; done

echo "== Postman collection"
"$PY" scripts/validate_postman.py

echo "== No secrets"
if grep -rInE 'ugpt_(live|test)_[A-Za-z0-9]{6,}' --exclude-dir=node_modules --exclude-dir=.git \
     --exclude=mock_server.py --exclude=smoke-test.sh . ; then
  echo "Possible API key committed"; exit 1
fi
echo "All static checks passed."
