"""Streaming through the Anthropic-compatible endpoint with the Anthropic SDK."""

import anthropic

from _config import anthropic_base_url, require_env


def main() -> None:
    client = anthropic.Anthropic(
        base_url=anthropic_base_url(),
        api_key=require_env("ULTRAGPT_API_KEY"),
        timeout=60,
        max_retries=2,
    )
    with client.messages.stream(
        model=require_env("ULTRAGPT_MODEL"),
        max_tokens=256,
        messages=[{"role": "user", "content": "Write a short haiku about APIs."}],
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
    print()


if __name__ == "__main__":
    main()
