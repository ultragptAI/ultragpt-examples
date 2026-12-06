"""Message through the Anthropic-compatible endpoint (POST /v1/messages).

The official Anthropic SDK works unchanged: point base_url at
https://api.ultragpt.pro (the SDK adds /v1/messages) and pass your UltraGPT key.
UltraGPT accepts the key as either `x-api-key` or `Authorization: Bearer`, so every
SDK version works. Any chat model in the catalog can be used, not only Anthropic
models.
"""

import anthropic

from _config import anthropic_base_url, require_env


def main() -> None:
    client = anthropic.Anthropic(
        base_url=anthropic_base_url(),
        api_key=require_env("ULTRAGPT_API_KEY"),
        timeout=60,
        max_retries=2,
    )
    message = client.messages.create(
        model=require_env("ULTRAGPT_MODEL"),
        max_tokens=256,
        system="You are a concise assistant.",
        messages=[{"role": "user", "content": "Say hello in one sentence."}],
    )
    for block in message.content:
        if block.type == "text":
            print(block.text)


if __name__ == "__main__":
    main()
