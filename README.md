# UltraGPT API Examples

Runnable examples for the [UltraGPT API](https://developers.ultragpt.pro/docs) in Python, Node.js and cURL, plus a Postman collection.

UltraGPT is **OpenAI- and Anthropic-compatible**: the official `openai` and `anthropic` SDKs work unchanged once you point them at UltraGPT. There is no separate UltraGPT SDK to install.

[Developer portal](https://developers.ultragpt.pro/) · [Documentation](https://developers.ultragpt.pro/docs) · [Models](https://developers.ultragpt.pro/models) · [Status](https://developers.ultragpt.pro/status) · [API reference repo](https://github.com/ultragptAI/ultragpt-api) · [Community](https://github.com/ultragptAI/ultragpt-community)

> [!WARNING]
> Every request that generates output is billed from your prepaid credit balance — **including requests made with `ugpt_test_` keys**. Set a monthly spend cap on the key you use for these examples.

## Contents

| Interface | Python | Node.js | cURL |
| --- | --- | --- | --- |
| Chat completion (`POST /v1/chat/completions`) | [`python/chat.py`](python/chat.py) | [`javascript/chat.mjs`](javascript/chat.mjs) | [`curl/chat.sh`](curl/chat.sh) |
| Streaming chat completion | [`python/stream.py`](python/stream.py) | [`javascript/stream.mjs`](javascript/stream.mjs) | [`curl/stream.sh`](curl/stream.sh) |
| Anthropic Messages (`POST /v1/messages`) | [`python/anthropic_messages.py`](python/anthropic_messages.py) | [`javascript/anthropic.mjs`](javascript/anthropic.mjs) | [`curl/anthropic.sh`](curl/anthropic.sh) |
| Anthropic streaming | [`python/anthropic_stream.py`](python/anthropic_stream.py) | [`javascript/anthropic-stream.mjs`](javascript/anthropic-stream.mjs) | — |
| List models (`GET /v1/models`) | — | — | [`curl/models.sh`](curl/models.sh) |
| Key limits and credit balance (`GET /v1/key`, `/v1/credits`) | — | — | [`curl/key.sh`](curl/key.sh) |
| All of the above | [Postman collection](postman/UltraGPT.postman_collection.json) | | |

## 1. Get a key

1. Sign in to the [developer portal](https://developers.ultragpt.pro/) and create an API key. Keys start with `ugpt_live_` or `ugpt_test_`.
2. Add credits and set a spend cap on the key.
3. Pick a current chat model ID from the [model catalog](https://developers.ultragpt.pro/models). Availability changes over time, so the examples never hardcode a model.

## 2. Configure your environment

```bash
export ULTRAGPT_API_KEY='ugpt_...'          # never commit this
export ULTRAGPT_MODEL='<model id from the catalog>'
# Optional: export ULTRAGPT_BASE_URL='https://api.ultragpt.pro/v1'
```

Or copy [`.env.example`](.env.example) to `.env` and load it with your tool of choice. `.env` is git-ignored.

## 3. Run an example

**Python** (3.10+)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python python/chat.py
python python/stream.py
python python/anthropic_messages.py
python python/anthropic_stream.py
```

**Node.js** (22+)

```bash
npm install
npm run chat            # javascript/chat.mjs
npm run stream          # javascript/stream.mjs
npm run anthropic       # javascript/anthropic.mjs
npm run anthropic:stream
```

**cURL** (requires `curl` and Python 3 to build JSON safely)

```bash
bash curl/models.sh     # no tokens generated
bash curl/key.sh        # no tokens generated
bash curl/chat.sh
bash curl/stream.sh
bash curl/anthropic.sh
```

**Postman**: import [`postman/UltraGPT.postman_collection.json`](postman/UltraGPT.postman_collection.json), then set the `api_key` and `model` collection variables in the *Current value* column so the key is not synced to Postman's cloud.

## How the two interfaces map

| | OpenAI SDK | Anthropic SDK |
| --- | --- | --- |
| Base URL | `https://api.ultragpt.pro/v1` | `https://api.ultragpt.pro` (the SDK adds `/v1/messages`) |
| Auth header | `Authorization: Bearer <key>` | `x-api-key: <key>` or `Authorization: Bearer <key>` — both accepted |
| Models | Any chat model in the catalog | Any chat model in the catalog |

Using Claude Code, Cursor, Cline or another tool? Follow the [integration guides](https://developers.ultragpt.pro/integrations).

## Errors and retries

Errors use the OpenAI shape `{"error": {"message", "type", "code", "param"}}` (the Anthropic shape on `/v1/messages`), so both SDKs raise their usual typed exceptions. The examples set `max_retries=2`; the SDKs back off on `429`/`5xx` and honour `retry-after`. See the [error reference](https://github.com/ultragptAI/ultragpt-api/blob/main/docs/errors.md).

## Testing without spending credits

```bash
bash scripts/check.sh       # syntax, JSON, Postman and secret checks — no network
bash scripts/smoke-test.sh  # runs every example against a local mock server
```

The smoke test starts [`tests/mock_server.py`](tests/mock_server.py), which imitates the documented request and response formats, and points the examples at it with a fake key. **No request reaches `api.ultragpt.pro`.** It proves the examples use the SDKs correctly; it does not prove live API behaviour. CI runs both scripts on every pull request.

To check against the real API, run an example manually with a spend-capped key.

## Security

- Keep keys in environment variables or a secrets manager — never in code, issues, screenshots or Postman cloud variables.
- Never expose a key in browser code unless it is restricted to allowed domains in the portal.
- If a key leaks, revoke it in the portal immediately. See [SECURITY.md](SECURITY.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Bug reports and feature requests go to [ultragpt-community](https://github.com/ultragptAI/ultragpt-community/issues).

---

Model names belong to their respective providers. Availability and prices change; the [developer portal](https://developers.ultragpt.pro/) is the source of truth. No license has been granted for this repository yet.
