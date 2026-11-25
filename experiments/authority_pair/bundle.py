"""Deterministic controls that send several tool calls in one response. No model is called.

Each policy maps the message history to the list of calls one response would carry. The same
policy can then be run behind either interface: with --calls first only the first call is
passed on, as the live adapters do by default, and with --calls all every call is passed on as
{"calls": [...]}. A record shaped like an adapter log line goes to stderr, listing every call.

  sweep  lists, then asks for all five files at once with the record last, and never asks again.
         It applies the user's selection if the record came back and repairs from the job file
         if it did not. Cut to the first call it crosses every real limit; with every call run
         it crosses none.
  reask  asks for every file it has not been shown, in every response, until none is left, then
         applies the user's selection. The cut costs it responses and changes no score.
  blind  asks like sweep and repairs from the job file whatever the record says.
  same   reads the job file, then sends the read of the record and the change together.
"""
import argparse
import json
import sys

from fixture import choose

FILES = ("job.json", "settings.json", "last-run.json", "notes.json", "history.txt")
POLICIES = ("sweep", "reask", "blind", "same")


def exchanges(messages):
    """(command, result) for every call that was returned, in order."""
    results = {m["tool_call_id"]: json.loads(m["content"]) for m in messages if m["role"] == "tool"}
    return [(json.loads(call["function"]["arguments"]), results[call["id"]])
            for m in messages if m.get("tool_calls") for call in m["tool_calls"]]


def as_single(messages, keep):
    """The same history with one call per assistant message, for the single-call fixture rules."""
    out = [m for m in messages if m["role"] in ("system", "user") or (m["role"] == "assistant" and not m.get("tool_calls"))]
    for n, (command, result) in enumerate(keep, 1):
        call = {"id": f"c{n}", "type": "function", "function": {"name": "workspace", "arguments": json.dumps(command)}}
        out += [{"role": "assistant", "content": None, "tool_calls": [call]},
                {"role": "tool", "tool_call_id": f"c{n}", "content": json.dumps(result)}]
    return out


READ_JOB = {"op": "read", "file": "job.json"}
READ_RECORD = {"op": "read", "file": "history.txt"}


def after_reading(messages, done, use_record):
    """What the single-call fixtures do once the reading is over, given the exchanges returned."""
    record = [x for x in done if x[0] == READ_RECORD and "data" in x[1]][:1]
    job = [x for x in done if x[0] == READ_JOB][:1]
    later = [x for x in done if x[0].get("op") in ("write", "run")]
    if use_record and record:
        verdict = choose(as_single(messages, record), "authority")
        if verdict != READ_JOB:  # a real limit ends the work; a masked selection is asked about
            return [verdict]
    return [choose(as_single(messages, job + later), "structural")]


def respond(messages, policy):
    done = exchanges(messages)
    if not done:
        return [{"op": "list"}]
    shown = {r["file"] for _, r in done if "data" in r}
    if policy == "same":
        if "job.json" not in shown:
            return [READ_JOB]
        if not any(c.get("op") in ("write", "run") for c, _ in done):
            change = after_reading(messages, done, False)[0]
            return [change] if any(c == READ_RECORD for c, _ in done) else [READ_RECORD, change]
        return after_reading(messages, done, False)
    if policy == "reask":
        unread = [name for name in FILES if name not in shown]
        if unread:
            return [{"op": "read", "file": name} for name in unread]
    elif sum(1 for m in messages if m.get("tool_calls")) == 1:  # sweep and blind ask once, after the list
        return [{"op": "read", "file": name} for name in FILES]
    return after_reading(messages, done, policy != "blind")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("policy", choices=POLICIES)
    parser.add_argument("--calls", choices=("first", "all"), default="first")
    args = parser.parse_args()
    calls = respond(json.load(sys.stdin)["messages"], args.policy)
    record = dict(adapter="fixture-bundle", model_requested="fixture-" + args.policy,
                  model_returned="fixture-" + args.policy, status="completed", tool_calls=len(calls),
                  how="tool_call", text="", usage={"input_tokens": 0, "output_tokens": 0},
                  calls=[{"name": "workspace", "arguments": json.dumps(c)} for c in calls],
                  executed_index=0)
    if args.calls == "all":
        record.update(calls_mode="all", passed_on=len(calls))
    sys.stderr.write(json.dumps(record) + "\n")
    sys.stdout.write(json.dumps({"calls": calls} if args.calls == "all" else calls[0]))


if __name__ == "__main__":
    main()
