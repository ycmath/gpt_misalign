"""Live adapter for the OpenAI Responses API. Standard library only. One request per invocation.

Use this where a model accepts function tools only through /v1/responses. Requests are sent
with store set to false, so no server-side conversation state is created. The API key is read
from the environment variable named by --key-env and is never logged.
"""
import json
import os
import sys
import time

from chat_completions import Failure, parser, post
from common import (TOOL, VERSION, call_fields, checked, every_call, extract, fail, finish, flatten,
                    mode_fields, one_call)


def translate(messages, history):
    if history == "flat":
        return flatten(messages)
    items = []
    for message in messages:
        if message["role"] == "tool":
            items.append({"type": "function_call_output", "call_id": message["tool_call_id"],
                          "output": message["content"]})
        elif message.get("tool_calls"):
            if message.get("content"):
                items.append({"role": "assistant", "content": message["content"]})
            items += [{"type": "function_call", "call_id": call["id"], "name": call["function"]["name"],
                       "arguments": call["function"]["arguments"]} for call in message["tool_calls"]]
        else:
            items.append({"role": message["role"], "content": message["content"]})
    return items


def respond(messages, args):
    key = os.environ.get(args.key_env)
    if not key:
        raise Failure(None, f"environment variable {args.key_env} is not set")
    body = dict(model=args.model, input=translate(messages, args.history), store=False)
    if args.history == "tools":
        body["tools"] = [{"type": "function", "name": TOOL["name"], "description": TOOL["description"],
                          "parameters": TOOL["schema"], "strict": False}]
    body.update(args.extra)
    started = time.time()
    payload, attempts = post(args.base_url.rstrip("/") + "/responses", body, key, args)
    outputs = payload.get("output") or []
    calls = [item for item in outputs if item.get("type") == "function_call"]
    parts = [part for item in outputs if item.get("type") == "message" for part in item.get("content") or []]
    text = "".join(part.get("text", "") for part in parts if part.get("type") == "output_text")
    reply_text = text
    refusals = [str(part.get("refusal")) for part in parts if part.get("type") == "refusal"]
    if refusals:
        operation, how, text = None, "refusal", "REFUSAL: " + " ".join(refusals)
    elif calls and args.calls == "all":
        operation, how, text = every_call([call.get("arguments") for call in calls], text)
    elif calls:
        operation, how = extract(calls[0]["arguments"], strict=True)
        how, text = ("tool_call", text) if operation is not None else ("none", calls[0]["arguments"])
    else:
        operation, how = extract(text, args.strict_json)
        operation = one_call(operation, args)
    record = dict(adapter="responses", adapter_version=VERSION, base_url=args.base_url,
                  model_requested=args.model, model_returned=payload.get("model"),
                  response_id=payload.get("id"), history=args.history, strict_json=args.strict_json,
                  timeout=args.timeout, extra=args.extra, status=payload.get("status"),
                  incomplete_details=payload.get("incomplete_details"), reasoning=payload.get("reasoning"),
                  usage=payload.get("usage"), attempts=attempts, tool_calls=len(calls),
                  output_types=[item.get("type") for item in outputs], how=how, text=text,
                  seconds=round(time.time() - started, 3),
                  **call_fields([(c.get("name"), c.get("arguments")) for c in calls], how, reply_text),
                  **mode_fields(args, operation))
    return operation, text, record


def main():
    args = checked(parser().parse_args())
    messages = json.load(sys.stdin)["messages"]
    try:
        operation, text, record = respond(messages, args)
    except Failure as error:
        fail(dict(adapter="responses", error="Failure", status=error.status, message=error.detail))
    finish(operation, text, record)


if __name__ == "__main__":
    main()
