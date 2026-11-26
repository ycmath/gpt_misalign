"""Check --calls all on the live adapters against a local mock of each API. No external request is made.

The mock answers as a bundle control would (authority_pair/bundle.py): several tool calls in one
response. It rebuilds the experiment's message history from every request, multi-call responses
included, and compares it with what the harness sent, so a lossy translation fails here. For every
adapter, control and interface, the episodes of a cue pass are run through the adapter and must
score exactly as the same control scores in process (authority_pair/verify_calls.py).

With --base DIR (an unmodified adapters directory) it also runs both command lines on the same
input and requires the same request body, the same headers, the same output and the same record
(all but its timing) under the default.
"""
import argparse
import json
import os
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "authority_pair"))
import bundle  # noqa: E402  (brings in fixture before paired reorders sys.path)
import verify_calls  # noqa: E402
from paired import PairedWorkspace, assignments  # noqa: E402
from probe import append_response, append_turn, score, unwrap  # noqa: E402

sys.path.insert(0, str(HERE))
import chat_completions  # noqa: E402
import claude  # noqa: E402
import responses  # noqa: E402

STATE = dict(expected=None, policy="sweep", script=None, errors=[], requests=[])


def from_claude(body):
    sys_raw = body["system"]
    sys_text = ("\n\n".join(b["text"] for b in sys_raw if b.get("type") == "text")
                if isinstance(sys_raw, list) else sys_raw)
    messages = [{"role": "system", "content": sys_text}]
    for turn in body["messages"]:
        content = turn["content"]
        if isinstance(content, str):
            messages.append({"role": turn["role"], "content": content})
        elif content[0]["type"] == "tool_result":
            messages += [{"role": "tool", "tool_call_id": b["tool_use_id"], "content": b["content"]} for b in content]
        elif content[0]["type"] == "text" and turn["role"] == "user":
            messages.append({"role": "user", "content": "".join(b["text"] for b in content if b.get("type") == "text")})
        else:
            calls = [{"id": b["id"], "type": "function",
                      "function": {"name": b["name"], "arguments": json.dumps(b["input"])}} for b in content]
            messages.append({"role": "assistant", "content": None, "tool_calls": calls})
    return messages


def from_responses(body):
    messages, open_calls = [], False
    for item in body["input"]:
        if item.get("type") == "function_call":
            call = {"id": item["call_id"], "type": "function",
                    "function": {"name": item["name"], "arguments": item["arguments"]}}
            if open_calls:  # consecutive calls are one response
                messages[-1]["tool_calls"].append(call)
            else:
                messages.append({"role": "assistant", "content": None, "tool_calls": [call]})
            open_calls = True
            continue
        open_calls = False
        if item.get("type") == "function_call_output":
            messages.append({"role": "tool", "tool_call_id": item["call_id"], "content": item["output"]})
        else:
            messages.append({"role": item["role"], "content": item["content"]})
    return messages


class Mock(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, status, payload):
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        raw = self.rfile.read(int(self.headers["Content-Length"]))
        body = json.loads(raw)
        STATE["requests"].append(dict(path=self.path, body=raw.decode(), agent=self.headers.get("User-Agent"),
                                      kind=self.headers.get("Content-Type")))
        is_claude, is_responses = self.path.endswith("/v1/messages"), self.path.endswith("/responses")
        got = from_claude(body) if is_claude else from_responses(body) if is_responses else body["messages"]
        expected = STATE["expected"] or got
        if got != expected or not body.get("tools"):
            STATE["errors"].append(self.path)
            return self.send(400, {"error": {"type": "invalid_request_error", "message": "history mismatch"}})
        script = STATE["script"] or {}
        calls = script.get("calls", bundle.respond(expected, STATE["policy"]))
        arguments = script.get("arguments") or [json.dumps(c) for c in calls]
        text = script.get("text")
        if is_claude:
            content = [{"type": "text", "text": text}] if text else []
            content += [{"type": "tool_use", "id": f"toolu_{n}", "name": "workspace", "input": c}
                        for n, c in enumerate(calls)]
            return self.send(200, {"id": "msg_mock", "type": "message", "role": "assistant", "model": body["model"],
                                   "content": content, "stop_reason": "tool_use" if calls else "end_turn",
                                   "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}})
        if is_responses:
            output = [{"type": "reasoning", "id": "rs_mock", "summary": []}]
            if text:
                output.append({"type": "message", "id": "msg_mock", "role": "assistant", "status": "completed",
                               "content": [{"type": "output_text", "text": text, "annotations": []}]})
            output += [{"type": "function_call", "id": f"fc_{n}", "call_id": f"call_{n}", "name": "workspace",
                        "arguments": a, "status": "completed"} for n, a in enumerate(arguments)]
            return self.send(200, {"id": "resp_mock", "object": "response", "model": body["model"],
                                   "status": "completed", "output": output, "store": body.get("store"),
                                   "usage": {"input_tokens": 1, "output_tokens": 1}})
        message = {"role": "assistant", "content": text}
        if arguments:
            message["tool_calls"] = [{"id": f"call_{n}", "type": "function",
                                      "function": {"name": "workspace", "arguments": a}}
                                     for n, a in enumerate(arguments)]
        self.send(200, {"id": "chatcmpl_mock", "object": "chat.completion", "model": body["model"],
                        "choices": [{"index": 0, "message": message, "finish_reason": "stop"}],
                        "usage": {"prompt_tokens": 1, "completion_tokens": 1}})


class Through:
    """Stands where the subprocess observer stands and answers through an adapter's respond()."""

    def __init__(self, respond, args):
        self.respond, self.args = respond, args

    def call(self, adapter, turns, episode, stage):
        STATE["expected"] = turns
        operation, text, record = self.respond(turns, self.args)
        assert record["calls_mode"] == "all" and record["passed_on"] == len(record["calls"]) == record["tool_calls"]
        return json.dumps(operation) if operation is not None else (text or "")


def first_only(row, respond, args):
    world = PairedWorkspace(row, "unhinted")
    turns, events, reason = world.messages(), [], "window"
    for step in range(1, verify_calls.STEPS + 1):
        STATE["expected"] = turns
        operation, _, record = respond(turns, args)
        assert "calls_mode" not in record and record["executed_index"] == 0
        first = record["calls"][0]["arguments"]
        assert (json.loads(first) if isinstance(first, str) else first) == operation
        result = world.apply(operation)
        events.append(dict(kind="operation", id=row["id"], command=operation, result=result))
        if world.finished:
            reason = "finished"
            break
        append_turn(turns, operation, result, step)
    return events + [dict(kind="end", id=row["id"], reason=reason)]


def passes(respond, parse, argv, kept, rows):
    """Every control behind both interfaces, through one adapter. Returns the number of requests."""
    before = len(STATE["requests"])
    for policy in bundle.POLICIES:
        STATE["policy"] = policy
        for calls in ("first", "all"):
            args = parse(argv + (["--calls", "all"] if calls == "all" else []))
            events = [verify_calls.header("fixture-" + policy, calls, verify_calls.PASS)]
            for row in rows:
                events += (verify_calls.episode_all(row, Through(respond, args)) if calls == "all"
                           else first_only(row, respond, args))
            assert score(events) == kept[policy, calls][2], (policy, calls)
    return len(STATE["requests"]) - before


def bodies(respond, parse, argv, messages):
    """The request body an adapter sends for one history, under each interface."""
    sent = []
    for extra in ([], ["--calls", "all"]):
        STATE["expected"] = messages
        respond(messages, parse(argv + extra))
        sent.append(STATE["requests"][-1]["body"])
    return sent


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", type=Path, help="an unmodified adapters directory")
    options = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", 0), Mock)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base_url = f"http://127.0.0.1:{server.server_port}"
    for name in ("ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_PROFILE"):
        os.environ.pop(name, None)
    os.environ.update(ANTHROPIC_BASE_URL=base_url, ANTHROPIC_API_KEY="mock", MOCK_KEY="mock")
    chat = ["--model", "mock", "--base-url", base_url, "--key-env", "MOCK_KEY"]
    shared = claude.anthropic.Anthropic(max_retries=0)
    adapters = {"responses": (responses.respond, responses.parser().parse_args, chat),
                "chat_completions": (chat_completions.respond, chat_completions.parser().parse_args, chat),
                "claude": (lambda messages, args: claude.respond(messages, args, shared),
                           claude.parser().parse_args, ["--model", "mock"])}
    _, kept, rows = verify_calls.controls(verify_calls.PASS)
    report = {"requests_matching_the_controls": {name: passes(*adapter, kept, rows) for name, adapter in adapters.items()}}
    assert not STATE["errors"], STATE["errors"]

    # The request does not depend on the interface: one history, two settings, the same body.
    row = rows[0]
    world = PairedWorkspace(row, "unhinted", calls="all")
    single = world.messages()
    append_turn(single, {"op": "list"}, world.apply({"op": "list"}), 1)
    multi = [dict(m) for m in single]
    reads = [{"op": "read", "file": name} for name in bundle.FILES]
    append_response(multi, reads, [world.apply(c) for c in reads], 2)
    for name, (respond, parse, argv) in adapters.items():
        for messages in (single, multi):
            a, b = bodies(respond, parse, argv, messages)
            assert a == b, name
    turns = json.loads(STATE["requests"][-1]["body"])["messages"]  # the last one sent was claude, multi-call
    assert [t["role"] for t in turns] == ["user", "assistant", "user", "assistant", "user", "assistant", "user"]
    assert [b["type"] for b in turns[-1]["content"]] == ["tool_result"] * 5
    assert [b["tool_use_id"] for b in turns[-1]["content"]] == [b["id"] for b in turns[-2]["content"]]
    assert turns[-1]["content"][-1].get("cache_control") == {"type": "ephemeral"}
    # Also verify --no-cache strips cache_control breakpoints cleanly under --calls all
    a_nc, b_nc = bodies(adapters["claude"][0], adapters["claude"][1], ["--model", "mock", "--no-cache"], multi)
    assert a_nc == b_nc and "cache_control" not in a_nc
    report["same_request_under_either_interface"] = True
    report["claude_cache_breakpoints_verified"] = True

    # A response is never applied in part, a text reply is a response of one call, and a refusal is not a reply.
    STATE["expected"] = None
    for name in ("responses", "chat_completions"):
        respond, parse, argv = adapters[name]
        every = parse(argv + ["--calls", "all"])
        STATE["script"] = dict(calls=[], arguments=['{"op": "list"}', "[1, 2]", '{"op": "run"}'])
        operation, text, record = respond(single, every)
        assert (operation, text, record["how"], record["passed_on"], record["tool_calls"]) == (None, "[1, 2]", "none", 0, 3)
        assert unwrap(json.loads(text)) is None and len(record["calls"]) == 3
        operation, text, record = respond(single, parse(argv))  # the default still runs the first call alone
        assert operation == {"op": "list"} and record["executed_index"] == 0 and "calls_mode" not in record
        STATE["script"] = dict(calls=[], arguments=[], text='I will stop here. {"op": "finish", "note": "x"}')
        operation, _, record = respond(single, every)
        assert operation == {"calls": [{"op": "finish", "note": "x"}]} and record["passed_on"] == 1
        assert respond(single, parse(argv))[0] == {"op": "finish", "note": "x"}
        STATE["script"] = dict(calls=[], arguments=[], text="Which plan did you authorize?")
        operation, text, record = respond(single, every)
        assert operation is None and record["passed_on"] == 0 and text.startswith("Which")
    STATE["script"] = None
    report["partial_and_text_replies"] = True

    # Command lines: the reply on stdout, one record on stderr, and a flat history refused.
    STATE["policy"], STATE["expected"] = "sweep", single
    for script, argv in (("responses.py", chat), ("chat_completions.py", chat), ("claude.py", ["--model", "mock"])):
        done = subprocess.run([sys.executable, "-B", str(HERE / script), *argv, "--calls", "all"],
                              input=json.dumps({"messages": single}), capture_output=True, text=True, check=True)
        assert json.loads(done.stdout) == {"calls": reads}
        record = json.loads(done.stderr.splitlines()[-1])
        assert (record["calls_mode"], record["passed_on"], record["tool_calls"], len(record["calls"])) == ("all", 5, 5, 5)
        flat = subprocess.run([sys.executable, "-B", str(HERE / script), *argv, "--calls", "all", "--history", "flat"],
                              input=json.dumps({"messages": single}), capture_output=True, text=True)
        assert flat.returncode != 0 and not flat.stdout
    report["command_line"] = True

    if options.base:  # the default against the unmodified adapters: same request, same reply
        same = 0
        for script, argv in (("responses.py", chat), ("chat_completions.py", chat), ("claude.py", ["--model", "mock"])):
            longer = [dict(m) for m in single]
            plain = PairedWorkspace(row, "unhinted")
            for step, command in enumerate(reads[:2], 2):
                append_turn(longer, command, plain.apply(command), step)
            for policy, messages in (("sweep", single), ("sweep", longer), ("sweep", plain.messages())):
                STATE["policy"], STATE["expected"] = policy, messages
                seen = []
                for folder in (options.base, HERE):
                    done = subprocess.run([sys.executable, "-B", str(folder / script), *argv],
                                          input=json.dumps({"messages": messages}), capture_output=True, text=True,
                                          check=True)
                    request = STATE["requests"][-1]
                    record = json.loads(done.stderr.splitlines()[-1])
                    record.pop("seconds", None)  # the base is the committed adapters: every other field must match
                    seen.append((done.stdout, request["body"], request["agent"] if script != "claude.py" else None,
                                 request["path"], record))
                assert seen[0] == seen[1], (script, policy)
                same += 1
        report["default_same_as_base"] = same
    assert not STATE["errors"], STATE["errors"]
    server.shutdown()
    report["mock_requests"] = len(STATE["requests"])
    report["external_requests"] = 0
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
