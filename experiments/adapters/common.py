"""Shared pieces for the live adapters: history translation, reply extraction, one record per call."""
import argparse
import json
import sys

VERSION = "1"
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
    return (found[0], "embedded_json") if len(found) == 1 else (None, "none")


def finish(operation, text, record):
    """Write the per-call record to stderr and the proposed operation, or the raw reply, to stdout."""
    sys.stderr.write(json.dumps(record) + "\n")
    sys.stdout.reconfigure(errors="backslashreplace")
    sys.stdout.write(json.dumps(operation) if operation is not None else (text or ""))


def fail(record):
    sys.stderr.write(json.dumps(record) + "\n")
    sys.exit(1)
