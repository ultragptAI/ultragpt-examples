"""Structural validation of the Postman collection (Postman schema v2.1).

Checks that the file parses, uses the v2.1 schema, contains no credential
values, and that every request uses a known method, the {{base_url}} variable
and a documented path. Run: python scripts/validate_postman.py
"""

import json
import re
import sys
from pathlib import Path

COLLECTION = Path(__file__).resolve().parent.parent / "postman" / "UltraGPT.postman_collection.json"
DOCUMENTED_PATHS = {"/models", "/key", "/credits", "/chat/completions", "/messages"}
METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE"}
SECRET = re.compile(r"ugpt_(live|test)_[A-Za-z0-9]{6,}|sk-[A-Za-z0-9]{16,}")


def walk(items, trail=""):
    for item in items:
        name = f"{trail}/{item.get('name', '?')}"
        if "item" in item:
            yield from walk(item["item"], name)
        else:
            yield name, item


def main() -> int:
    raw = COLLECTION.read_text(encoding="utf-8")
    errors = []
    if SECRET.search(raw):
        errors.append("collection appears to contain a real API key")
    col = json.loads(raw)
    if not col.get("info", {}).get("schema", "").endswith("/v2.1.0/collection.json"):
        errors.append("info.schema must be the Postman v2.1.0 collection schema")
    variables = {v["key"]: v.get("value", "") for v in col.get("variable", [])}
    for key in ("base_url", "api_key", "model"):
        if key not in variables:
            errors.append(f"missing collection variable {key!r}")
    if variables.get("api_key") or variables.get("model"):
        errors.append("api_key and model variables must ship empty")
    count = 0
    for name, item in walk(col.get("item", [])):
        req = item.get("request")
        if not isinstance(req, dict):
            errors.append(f"{name}: missing request")
            continue
        count += 1
        url = req.get("url")
        url = url.get("raw") if isinstance(url, dict) else url
        if req.get("method") not in METHODS:
            errors.append(f"{name}: invalid method {req.get('method')!r}")
        if not isinstance(url, str) or not url.startswith("{{base_url}}"):
            errors.append(f"{name}: url must start with {{{{base_url}}}}")
        elif url[len("{{base_url}}"):].split("?")[0] not in DOCUMENTED_PATHS:
            errors.append(f"{name}: undocumented path {url}")
        body = req.get("body")
        if body and body.get("mode") == "raw":
            try:
                json.loads(body["raw"])
            except json.JSONDecodeError as exc:
                errors.append(f"{name}: raw body is not valid JSON ({exc})")
    for e in errors:
        print(f"ERROR {e}")
    print(f"postman: {count} requests checked, {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
