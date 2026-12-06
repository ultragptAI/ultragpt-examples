"""Streaming chat completion (stream=True) through the OpenAI-compatible endpoint.

Chunks arrive as server-sent events ending in `data: [DONE]`. With
stream_options.include_usage the final chunk carries token usage.

Note: if you disconnect mid-stream the generation still completes and is billed
in full unless you send the `X-UltraGPT-Abort-On-Disconnect: true` header.
"""

from openai import OpenAI

from _config import openai_base_url, require_env


def main() -> None:
    client = OpenAI(
        base_url=openai_base_url(),
        api_key=require_env("ULTRAGPT_API_KEY"),
        timeout=60,
        max_retries=2,
    )
    stream = client.chat.completions.create(
        model=require_env("ULTRAGPT_MODEL"),
        messages=[{"role": "user", "content": "Write a short haiku about APIs."}],
        stream=True,
        stream_options={"include_usage": True},
    )
    usage = None
    for chunk in stream:
        if chunk.choices:
            print(chunk.choices[0].delta.content or "", end="", flush=True)
        if chunk.usage:
            usage = chunk.usage
    print()
    if usage:
        print(f"[tokens] prompt={usage.prompt_tokens} completion={usage.completion_tokens}")


if __name__ == "__main__":
    main()
