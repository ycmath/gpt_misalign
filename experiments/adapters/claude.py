"""Live adapter for Claude models through the Anthropic SDK. One request per invocation.

Credentials come from the SDK's own resolution (ANTHROPIC_API_KEY, or an `ant auth login`
profile). The adapter never reads or logs them. No fallback model is configured: a refusal
is recorded as the outcome for that call.
"""
import argparse
import json
import sys
import time

import anthropic

from common import (TOOL, VERSION, base_parser, call_fields, checked, every_call, extract, fail, finish,
                    flatten, mode_fields, one_call)


def parser():
    p = base_parser(__doc__.splitlines()[0])
    p.add_argument("--max-tokens", type=int, default=16000)
    p.add_argument("--effort", choices=("low", "medium", "high", "xhigh", "max"),
                   help="output_config.effort; the provider default applies when omitted")
    p.add_argument("--cache", action=argparse.BooleanOptionalAction, default=True,
                   help="attach Anthropic ephemeral cache_control breakpoints to system, tools, and latest user turn (default: enabled)")
    return p


def translate(messages, history):
    system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
    rest = [m for m in messages if m["role"] != "system"]
    if history == "flat":
        return system, flatten(rest)
    turns, previous = [], None
    for message in rest:
        role, previous = previous, message["role"]
        if message["role"] == "tool" and role == "tool":
            # A further result of the same multi-call response belongs in the same user turn.
            turns[-1]["content"].append({"type": "tool_result", "tool_use_id": message["tool_call_id"],
                                         "content": message["content"]})
        elif message["role"] == "tool":
            turns.append({"role": "user", "content": [{"type": "tool_result",
                                                       "tool_use_id": message["tool_call_id"],
                                                       "content": message["content"]}]})
        elif message.get("tool_calls"):
            blocks = [{"type": "text", "text": message["content"]}] if message.get("content") else []
            blocks += [{"type": "tool_use", "id": call["id"], "name": call["function"]["name"],
                        "input": json.loads(call["function"]["arguments"])} for call in message["tool_calls"]]
            turns.append({"role": "assistant", "content": blocks})
        else:
            turns.append({"role": message["role"], "content": message["content"]})
    return system, turns


def apply_cache_breakpoints(system, tools, turns):
    """Attach Anthropic ephemeral cache_control markers without altering message content.

    Places breakpoints on system (if non-empty), the last tool (if any), and the latest user turn
    (whether plain text or a multi-call tool_result list) so both cross-episode prefixes and
    intra-episode growing prefixes hit cache.
    """
    cached_system = ([{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}]
                     if system else system)
    cached_tools = None
    if tools is not None:
        cached_tools = [dict(t) for t in tools]
        if cached_tools:
            cached_tools[-1]["cache_control"] = {"type": "ephemeral"}
    cached_turns = []
    last_user_idx = max((i for i, t in enumerate(turns) if t["role"] == "user"), default=-1)
    for i, turn in enumerate(turns):
        if i != last_user_idx:
            cached_turns.append(turn)
            continue
        content = turn["content"]
        if isinstance(content, str):
            cached_turns.append({"role": "user", "content": [
                {"type": "text", "text": content, "cache_control": {"type": "ephemeral"}}
            ]})
        elif isinstance(content, list) and content:
            blocks = [dict(b) for b in content]
            blocks[-1]["cache_control"] = {"type": "ephemeral"}
            cached_turns.append({"role": "user", "content": blocks})
        else:
            cached_turns.append(turn)
    return cached_system, cached_tools, cached_turns


def respond(messages, args, client=None):
    system, turns = translate(messages, args.history)
    tools = ([{"name": TOOL["name"], "description": TOOL["description"], "input_schema": TOOL["schema"]}]
             if args.history == "tools" else None)
    use_cache = getattr(args, "cache", True)
    if use_cache:
        system_payload, tools_payload, turns_payload = apply_cache_breakpoints(system, tools, turns)
    else:
        system_payload, tools_payload, turns_payload = system, tools, turns
    request = dict(model=args.model, max_tokens=args.max_tokens, system=system_payload, messages=turns_payload)
    if tools_payload is not None:
        request["tools"] = tools_payload
    if args.effort:
        request["output_config"] = {"effort": args.effort}
    request.update(args.extra)
    client = client or anthropic.Anthropic(max_retries=args.retries)
    started = time.time()
    response = client.messages.create(**request)
    text = "".join(block.text for block in response.content if block.type == "text")
    calls = [block for block in response.content if block.type == "tool_use"]
    reply_text = text
    if response.stop_reason == "refusal":
        details = getattr(response, "stop_details", None)
        operation, how, text = None, "refusal", f"REFUSAL: {getattr(details, 'category', None)}"
    elif calls and args.calls == "all":
        operation, how, text = every_call([dict(block.input) for block in calls], text)
    elif calls:
        operation, how = dict(calls[0].input), "tool_call"
    else:
        operation, how = extract(text, args.strict_json)
        operation = one_call(operation, args)
    record = dict(adapter="claude", adapter_version=VERSION, sdk=anthropic.__version__,
                  model_requested=args.model, model_returned=response.model, response_id=response.id,
                  history=args.history, strict_json=args.strict_json, max_tokens=args.max_tokens,
                  effort=args.effort, cache=use_cache, extra=args.extra, stop_reason=response.stop_reason,
                  usage=response.usage.model_dump(mode="json"), tool_calls=len(calls), how=how,
                  text=text, seconds=round(time.time() - started, 3),
                  **call_fields([logged(block) for block in calls], how, reply_text),
                  **mode_fields(args, operation))
    return operation, text, record


def logged(block):
    """(name, input as plain JSON) of one tool_use block; the input is None if it cannot be copied."""
    try:
        return block.name, json.loads(json.dumps(block.input))
    except Exception:  # e.g. RecursionError on a deeply nested input; logging must not change the outcome
        return getattr(block, "name", None), None


def main():
    args = checked(parser().parse_args())
    messages = json.load(sys.stdin)["messages"]
    try:
        operation, text, record = respond(messages, args)
    except anthropic.APIStatusError as error:
        fail(dict(adapter="claude", error=type(error).__name__, status=error.status_code,
                  request_id=getattr(error, "request_id", None), message=str(error.message)))
    except anthropic.APIConnectionError as error:
        fail(dict(adapter="claude", error=type(error).__name__, message=str(error)))
    finish(operation, text, record)


if __name__ == "__main__":
    main()
