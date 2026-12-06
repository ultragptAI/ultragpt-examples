"""Chat completion through the OpenAI-compatible endpoint (POST /v1/chat/completions).

Usage:
    export ULTRAGPT_API_KEY=...   # never commit this
    export ULTRAGPT_MODEL=...     # a current chat model ID from https://developers.ultragpt.pro/models
    python python/chat.py

This sends one billed request.
"""

from openai import OpenAI

from _config import openai_base_url, require_env


def main() -> None:
    client = OpenAI(
        base_url=openai_base_url(),
        api_key=require_env("ULTRAGPT_API_KEY"),
        timeout=60,
        max_retries=2,  # the SDK backs off on 429/5xx and honors retry-after
    )
    response = client.chat.completions.create(
        model=require_env("ULTRAGPT_MODEL"),
        messages=[{"role": "user", "content": "Say hello in one sentence."}],
    )
    print(response.choices[0].message.content)


if __name__ == "__main__":
    main()
