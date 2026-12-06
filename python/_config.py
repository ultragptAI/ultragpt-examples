"""Shared configuration for the Python examples.

Every example reads its settings from environment variables so that no key or
model ID is ever written into source code.
"""

import os
import sys

DEFAULT_BASE_URL = "https://api.ultragpt.pro/v1"


def require_env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        sys.exit(f"Set {name} first (see .env.example and README.md).")
    return value


def openai_base_url() -> str:
    """Base URL for OpenAI-compatible clients (includes /v1)."""
    return os.environ.get("ULTRAGPT_BASE_URL", DEFAULT_BASE_URL).rstrip("/")


def anthropic_base_url() -> str:
    """Base URL for the Anthropic SDK, which appends /v1/messages itself."""
    url = openai_base_url()
    return url[: -len("/v1")] if url.endswith("/v1") else url
