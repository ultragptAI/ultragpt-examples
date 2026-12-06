# Contributing to ultragpt-examples

Thanks for helping improve the examples.

## Before you start

- For anything larger than a typo, [open an issue](https://github.com/ultragptAI/ultragpt-community/issues) first so we can agree on the approach.
- Verify technical claims against the [documentation](https://developers.ultragpt.pro/docs) and the [OpenAPI specification](https://developers.ultragpt.pro/openapi.json). Do not add endpoints, parameters or features that are not documented.

## Rules for examples

- Read the key and model from `ULTRAGPT_API_KEY` and `ULTRAGPT_MODEL`. Never hardcode a key or a model ID.
- Use the official `openai` or `anthropic` SDKs, or plain HTTP. Don't add third-party wrappers without discussion.
- Keep each example short, self-contained and runnable.
- Add every new example to `scripts/smoke-test.sh`, and extend `tests/mock_server.py` if it calls a new endpoint.
- CI must never make billed requests or use repository secrets.

## Before opening a pull request

```bash
pip install -r requirements.txt && npm install
bash scripts/check.sh
bash scripts/smoke-test.sh
```

Keep pull requests focused, describe how you validated the change, and redact any request data.

## Conduct and licensing

Participation is governed by the [Code of Conduct](https://github.com/ultragptAI/.github/blob/main/CODE_OF_CONDUCT.md). Contributions are subject to the repository's published license, if any. No license has been published yet, so ask the maintainers before reusing or contributing code.
