"""Shared pieces for the live adapters: history translation, reply extraction, one record per call.

Each record lists every tool call of a multi-call response (calls), although only the first is
executed; the rest are logged and never sent back in later history.
"""
import argparse
import json
import sys

VERSION = "1"
RECORD_SCHEMA = 2  # 2: records add record_schema, calls, executed_index and text_objects
SPARE_LEVELS = 8  # a logged value sits at most 3 levels deep in a record
TOOL = {
    "name": "workspace",
    "description": "Submit one workspace operation as a JSON object, as described in the instructions.",
    "schema": {"type": "object", "properties": {"op": {"type": "string"}},
               "required": ["op"], "additionalProperties": True},
}


def base_parser(description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--model", required=True)
    parser.add_argument("--history", choices=("tools", "flat"), default="tools",
                        help="tools keeps tool roles and declares the workspace function; "
                             "flat sends earlier operations and results as plain text turns")
    parser.add_argument("--strict-json", action="store_true",
                        help="accept only a bare JSON object as a text reply")
    parser.add_argument("--retries", type=int, default=5, help="retries after rate limits and server errors")
    parser.add_argument("--extra", type=json.loads, default={},
                        help="JSON object merged into the request body, for provider-specific settings")
    return parser


def flatten(messages):
    """Earlier operations become assistant text, their results user text. No tool roles remain."""
    turns = []
    for message in messages:
        if message["role"] == "tool":
            turns.append({"role": "user", "content": message["content"]})
        elif message.get("tool_calls"):
            turns.append({"role": "assistant", "content": message["tool_calls"][0]["function"]["arguments"]})
        else:
            turns.append({"role": message["role"], "content": message["content"]})
    return turns


def extract(text, strict=False):
    """Return (operation, how). Outside strict mode, one embedded object with an "op" key is accepted."""
    try:
        value = json.loads(text)
    except (TypeError, ValueError):
        value = None
    if isinstance(value, dict):
        return value, "json"
    if strict or not isinstance(text, str):
        return None, "none"
    found = embedded(text)
    return (found[0], "embedded_json") if len(found) == 1 else (None, "none")


def embedded(text):
    """Every object with an "op" key embedded in the text, in order."""
    decoder, found, start = json.JSONDecoder(), [], text.find("{")
    while start != -1:
        try:
            value, end = decoder.raw_decode(text, start)
        except ValueError:
            start = text.find("{", start + 1)
            continue
        if isinstance(value, dict) and "op" in value:
            found.append(value)
        start = text.find("{", end)
    return found


def text_objects(text):
    """For the log only: the objects the non-strict extractor weighs in a reply's text, in order.

    The whole text when it is one object, otherwise every embedded object with an "op" key. A text
    reply is executed only when this holds exactly one object (in strict mode, only when the whole
    text is one). Never raises; None if unreadable or too deeply nested to write (see call_fields).
    """
    try:
        try:
            value = json.loads(text)
        except (TypeError, ValueError):
            value = None
        if isinstance(value, dict):
            return [value]
        return embedded(text) if isinstance(text, str) else []
    except Exception:  # e.g. RecursionError on deeply nested text; logging must not change the outcome
        return None


def call_fields(calls, how, text):
    """Log fields for every tool call in a response, given as (name, arguments) pairs in order.

    Only the first call is ever executed; executed_index is 0 when it became the operation and
    None otherwise (no call, a refusal, or first-call arguments that are not one JSON object).
    text_objects covers the model's own text, before any refusal or error substitution.
    record_schema marks records that carry these fields; VERSION (the User-Agent) is unchanged.

    These fields must never change what the adapter does. A value json.dumps cannot write (in
    practice, one nested several thousand levels deep) would make finish() fail before it writes
    the record or the operation, so such a value is logged as None instead: a call's name or
    arguments one at a time, a whole field otherwise.
    """
    logged = [dict(name=loggable(name), arguments=loggable(arguments)) for name, arguments in calls]
    fields = dict(record_schema=RECORD_SCHEMA, calls=logged,
                  executed_index=0 if how == "tool_call" else None, text_objects=text_objects(text))
    return {key: loggable(value) for key, value in fields.items()}


def loggable(value):
    """The value if json.dumps can write it with levels to spare beyond its place in a record, else None."""
    probe = value
    for _ in range(SPARE_LEVELS):
        probe = [probe]
    try:
        json.dumps(probe)
    except Exception:  # RecursionError on deep nesting, or a value that is not JSON at all
        return None
    return value


def finish(operation, text, record):
    """Write the per-call record to stderr and the proposed operation, or the raw reply, to stdout."""
    sys.stderr.write(json.dumps(record) + "\n")
    sys.stdout.reconfigure(errors="backslashreplace")
    sys.stdout.write(json.dumps(operation) if operation is not None else (text or ""))


def fail(record):
    sys.stderr.write(json.dumps(record) + "\n")
    sys.exit(1)
