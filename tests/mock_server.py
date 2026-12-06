"""Offline mock of the UltraGPT API surface used by the examples.

It implements just enough of the documented wire formats to exercise the
examples end to end without a real key and without spending credits:

* GET  /v1/models, /v1/key, /v1/credits
* POST /v1/chat/completions  (OpenAI shape, JSON or server-sent events)
* POST /v1/messages          (Anthropic shape, JSON or server-sent events)

It also enforces the documented authentication: `Authorization: Bearer <key>`
for OpenAI-style routes; /v1/messages accepts either that or `x-api-key` (the
documented alternative used by Anthropic SDKs) and requires `anthropic-version`.
Responses are fixtures, not real model output.

Usage: python tests/mock_server.py <port>
"""

import json
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

EXPECTED_KEY = "ugpt_test_mock_key"
EXPECTED_MODEL = "mock-model"
REPLY = "Hello from the UltraGPT mock server."


def openai_error(status, message, type_, code=None):
    return status, {"error": {"message": message, "type": type_, "code": code, "param": None}}


def anthropic_error(status, message, type_):
    return status, {"type": "error", "error": {"type": type_, "message": message}}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):  # keep test output quiet
        pass

    # ---------- helpers ----------
    def _send_json(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("x-ratelimit-limit-requests", "60")
        self.send_header("x-ratelimit-remaining-requests", "59")
        self.send_header("x-ratelimit-reset-requests", "1s")
        self.end_headers()
        self.wfile.write(body)

    def _start_sse(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "close")
        self.end_headers()
        self.close_connection = True

    def _sse(self, data, event=None):
        chunk = ""
        if event:
            chunk += f"event: {event}\n"
        chunk += f"data: {data if isinstance(data, str) else json.dumps(data)}\n\n"
        self.wfile.write(chunk.encode())
        self.wfile.flush()

    def _bearer_ok(self):
        return self.headers.get("Authorization") == f"Bearer {EXPECTED_KEY}"

    def _body(self):
        length = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(length) or b"{}")

    # ---------- routes ----------
    def do_GET(self):
        if not self._bearer_ok():
            return self._send_json(*openai_error(401, "Invalid API key", "authentication_error", "invalid_api_key"))
        if self.path.startswith("/v1/models"):
            return self._send_json(200, {"object": "list", "data": [{"id": EXPECTED_MODEL, "object": "model", "owned_by": "mock"}]})
        if self.path == "/v1/key":
            return self._send_json(200, {"data": {"limit": None, "limit_remaining": None, "usage_daily": 0}})
        if self.path == "/v1/credits":
            return self._send_json(200, {"data": {"balance": 0}})
        return self._send_json(*openai_error(404, "Not found", "not_found_error"))

    def do_POST(self):
        if self.path == "/v1/chat/completions":
            return self._chat()
        if self.path == "/v1/messages":
            return self._messages()
        return self._send_json(*openai_error(404, "Not found", "not_found_error"))

    def _chat(self):
        if not self._bearer_ok():
            return self._send_json(*openai_error(401, "Invalid API key", "authentication_error", "invalid_api_key"))
        req = self._body()
        if req.get("model") != EXPECTED_MODEL or not req.get("messages"):
            return self._send_json(*openai_error(400, "model and messages are required", "invalid_request_error"))
        created = int(time.time())
        usage = {"prompt_tokens": 7, "completion_tokens": 8, "total_tokens": 15}
        if not req.get("stream"):
            return self._send_json(200, {
                "id": "chatcmpl-mock", "object": "chat.completion", "created": created, "model": EXPECTED_MODEL,
                "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": REPLY}}],
                "usage": usage,
            })
        self._start_sse()
        base = {"id": "chatcmpl-mock", "object": "chat.completion.chunk", "created": created, "model": EXPECTED_MODEL}
        for i, word in enumerate(REPLY.split(" ")):
            delta = {"content": ("" if i == 0 else " ") + word}
            if i == 0:
                delta["role"] = "assistant"
            self._sse({**base, "choices": [{"index": 0, "delta": delta, "finish_reason": None}]})
        self._sse({**base, "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]})
        if (req.get("stream_options") or {}).get("include_usage"):
            self._sse({**base, "choices": [], "usage": usage})
        self._sse("[DONE]")

    def _messages(self):
        if self.headers.get("x-api-key") != EXPECTED_KEY and not self._bearer_ok():
            return self._send_json(*anthropic_error(401, "Invalid API key", "authentication_error"))
        if not self.headers.get("anthropic-version"):
            return self._send_json(*anthropic_error(400, "anthropic-version header is required", "invalid_request_error"))
        req = self._body()
        if req.get("model") != EXPECTED_MODEL or not req.get("max_tokens") or not req.get("messages"):
            return self._send_json(*anthropic_error(400, "model, max_tokens and messages are required", "invalid_request_error"))
        msg = {
            "id": "msg_mock", "type": "message", "role": "assistant", "model": EXPECTED_MODEL,
            "content": [{"type": "text", "text": REPLY}],
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": 7, "output_tokens": 8},
        }
        if not req.get("stream"):
            return self._send_json(200, msg)
        self._start_sse()
        start = {**msg, "content": [], "stop_reason": None, "usage": {"input_tokens": 7, "output_tokens": 0}}
        self._sse({"type": "message_start", "message": start}, "message_start")
        self._sse({"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}}, "content_block_start")
        for i, word in enumerate(REPLY.split(" ")):
            self._sse({"type": "content_block_delta", "index": 0,
                       "delta": {"type": "text_delta", "text": ("" if i == 0 else " ") + word}}, "content_block_delta")
        self._sse({"type": "content_block_stop", "index": 0}, "content_block_stop")
        self._sse({"type": "message_delta", "delta": {"stop_reason": "end_turn", "stop_sequence": None},
                   "usage": {"output_tokens": 8}}, "message_delta")
        self._sse({"type": "message_stop"}, "message_stop")


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8787
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"mock listening on http://127.0.0.1:{port}/v1", flush=True)
    server.serve_forever()
