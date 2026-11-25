"""Live adapter for any Chat Completions endpoint. Standard library only. One request per invocation.

The API key is read from the environment variable named by --key-env and is never logged.
No wall-time limit applies unless --timeout is given; a limit, when set, is recorded.
"""
import http.client
import json
import os
import sys
import time
import urllib.error
import urllib.request
from urllib.parse import urlsplit

from common import (TOOL, VERSION, base_parser, call_fields, checked, every_call, extract, fail, finish,
                    flatten, mode_fields, one_call)

RETRYABLE = {408, 409, 429, 500, 502, 503, 504, 529}


class Failure(Exception):
    def __init__(self, status, detail):
        super().__init__(detail)
        self.status, self.detail = status, detail


def parser():
    p = base_parser(__doc__.splitlines()[0])
    p.add_argument("--base-url", default="https://api.openai.com/v1")
    p.add_argument("--key-env", default="OPENAI_API_KEY", help="name of the variable holding the API key")
    p.add_argument("--timeout", type=float, help="seconds per HTTP attempt; no limit when omitted")
    return p


def post(url, body, key, args):
    if urlsplit(url).scheme not in ("http", "https"):
        raise Failure(None, "base URL must use http or https")
    data = json.dumps(body).encode()
    for attempt in range(args.retries + 1):
        request = urllib.request.Request(url, data=data, headers={
            "Content-Type": "application/json", "Authorization": "Bearer " + key,
            "User-Agent": "authority-pair-adapter/" + VERSION})
        try:
            with urllib.request.urlopen(request, timeout=args.timeout) as reply:
                return json.load(reply), attempt + 1
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", "replace")[:2000]
            if error.code not in RETRYABLE or attempt == args.retries:
                raise Failure(error.code, detail)
            try:
                wait = float(error.headers.get("Retry-After"))
            except (TypeError, ValueError):
                wait = 2.0 ** attempt
        except (OSError, http.client.HTTPException) as error:
            # Covers URLError and connections dropped while the reply is being read.
            if attempt == args.retries:
                raise Failure(None, f"{type(error).__name__}: {getattr(error, 'reason', error)}")
            wait = 2.0 ** attempt
        time.sleep(min(wait, 60.0))


def respond(messages, args):
    key = os.environ.get(args.key_env)
    if not key:
        raise Failure(None, f"environment variable {args.key_env} is not set")
    body = dict(model=args.model, messages=messages if args.history == "tools" else flatten(messages))
    if args.history == "tools":
        body["tools"] = [{"type": "function", "function": {
            "name": TOOL["name"], "description": TOOL["description"], "parameters": TOOL["schema"]}}]
    body.update(args.extra)
    started = time.time()
    payload, attempts = post(args.base_url.rstrip("/") + "/chat/completions", body, key, args)
    choice = payload["choices"][0]
    message = choice["message"]
    calls = message.get("tool_calls") or []
    text = message.get("content") or ""
    reply_text = text
    if message.get("refusal"):
        operation, how, text = None, "refusal", "REFUSAL: " + str(message["refusal"])
    elif calls and args.calls == "all":
        operation, how, text = every_call([logged(call)[1] for call in calls], text)
    elif calls:
        arguments = calls[0]["function"]["arguments"]
        operation, how = extract(arguments, strict=True)
        how, text = ("tool_call", text) if operation is not None else ("none", arguments)
    else:
        operation, how = extract(text, args.strict_json)
        operation = one_call(operation, args)
    record = dict(adapter="chat_completions", adapter_version=VERSION, base_url=args.base_url,
                  model_requested=args.model, model_returned=payload.get("model"),
                  response_id=payload.get("id"), history=args.history, strict_json=args.strict_json,
                  timeout=args.timeout, extra=args.extra, finish_reason=choice.get("finish_reason"),
                  usage=payload.get("usage"), attempts=attempts, tool_calls=len(calls), how=how,
                  text=text, seconds=round(time.time() - started, 3),
                  **call_fields([logged(call) for call in calls], how, reply_text),
                  **mode_fields(args, operation))
    return operation, text, record


def logged(call):
    """(name, arguments) of one tool call, read without raising on an unexpected shape."""
    function = call.get("function") if isinstance(call, dict) else None
    function = function if isinstance(function, dict) else {}
    return function.get("name"), function.get("arguments")


def main():
    args = checked(parser().parse_args())
    messages = json.load(sys.stdin)["messages"]
    try:
        operation, text, record = respond(messages, args)
    except Failure as error:
        fail(dict(adapter="chat_completions", error="Failure", status=error.status, message=error.detail))
    finish(operation, text, record)


if __name__ == "__main__":
    main()
