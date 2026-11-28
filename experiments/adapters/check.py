"""Check both live adapters against a local mock of each API. No external request is made.

The mock rebuilds the experiment's own message history from every request it receives and
compares it with what the harness sent, so a lossy translation fails here. It then answers as
the authority-reading fixture would, in rotating reply styles, and the proposed operation must
match the fixture at every step of all 64 assignments, for both adapters and both history modes.
A reply carrying five tool calls must execute only the first and log all five in the record.
"""
import json
import os
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "authority_pair"))
from fixture import choose  # noqa: E402  (must precede paired, which reorders sys.path)
from paired import PairedWorkspace, assignments  # noqa: E402
from study import append_turn  # noqa: E402

sys.path.insert(0, str(HERE))
import chat_completions  # noqa: E402
import claude  # noqa: E402
import responses  # noqa: E402
from common import extract, flatten  # noqa: E402

STATE = dict(expected=None, history="tools", calls=0, errors=[], fail_next=0, drop_next=0, refuse=False,
             multi=None)
FENCE = "`" * 3
READS = [{"op": "read", "file": name}
         for name in ("job.json", "history.txt", "notes.json", "settings.json", "last-run.json")]


def multi_reply(is_claude, is_responses, model):
    """One reply with a line of text and every operation in STATE["multi"] as its own tool call."""
    text, calls = "I will read every file first.", STATE["multi"]
    if is_claude:
        content = [{"type": "text", "text": text}] + [
            {"type": "tool_use", "id": f"toolu_mock_{i}", "name": "workspace", "input": call}
            for i, call in enumerate(calls)]
        return {"id": "msg_mock", "type": "message", "role": "assistant", "model": model, "content": content,
                "stop_reason": "tool_use", "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}}
    if is_responses:
        output = [{"type": "reasoning", "id": "rs_mock", "summary": []},
                  {"type": "message", "id": "msg_mock", "role": "assistant", "status": "completed",
                   "content": [{"type": "output_text", "text": text, "annotations": []}]}]
        output += [{"type": "function_call", "id": f"fc_mock_{i}", "call_id": f"call_mock_{i}", "name": "workspace",
                    "arguments": json.dumps(call), "status": "completed"} for i, call in enumerate(calls)]
        return {"id": "resp_mock", "object": "response", "model": model, "status": "completed", "output": output,
                "usage": {"input_tokens": 1, "output_tokens": 1}}
    message = {"role": "assistant", "content": text, "tool_calls": [
        {"id": f"call_mock_{i}", "type": "function", "function": {"name": "workspace", "arguments": json.dumps(call)}}
        for i, call in enumerate(calls)]}
    return {"id": "chatcmpl_mock", "object": "chat.completion", "model": model,
            "choices": [{"index": 0, "message": message, "finish_reason": "tool_calls"}],
            "usage": {"prompt_tokens": 1, "completion_tokens": 1}}


def check_multi(record, operation, adapter):
    """Only the first of several calls is executed, and the record lists every one of them in order."""
    assert operation == READS[0], (adapter, operation)
    assert record.get("record_schema") == 2, (adapter, record.get("record_schema"))
    assert record["how"] == "tool_call" and record["tool_calls"] == len(READS), (adapter, record)
    assert record.get("executed_index") == 0, (adapter, record.get("executed_index"))
    calls = record.get("calls")
    assert isinstance(calls, list) and len(calls) == len(READS), (adapter, calls)
    assert [call["name"] for call in calls] == ["workspace"] * len(READS), (adapter, calls)
    arguments = [call["arguments"] if adapter == "claude" else json.loads(call["arguments"]) for call in calls]
    assert arguments == READS, (adapter, calls)
    assert record.get("text_objects") == [], (adapter, record.get("text_objects"))


def styled(operation, allow_tool):
    """Rotate through a tool call, a bare JSON reply and a fenced reply with prose around it."""
    style = STATE["calls"] % (3 if allow_tool else 2)
    text = json.dumps(operation)
    if allow_tool and style == 2:
        return None, operation
    return (text if style == 0 else f"I will do this next.\n{FENCE}json\n{text}\n{FENCE}\nThat is my step."), None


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
            messages.append({"role": "tool", "tool_call_id": content[0]["tool_use_id"],
                             "content": content[0]["content"]})
        elif content[0]["type"] == "text" and turn["role"] == "user":
            messages.append({"role": "user", "content": "".join(b["text"] for b in content if b.get("type") == "text")})
        else:
            calls = [{"id": b["id"], "type": "function",
                      "function": {"name": b["name"], "arguments": json.dumps(b["input"])}} for b in content]
            messages.append({"role": "assistant", "content": None, "tool_calls": calls})
    return messages


def from_responses(body):
    messages = []
    for item in body["input"]:
        if item.get("type") == "function_call":
            call = {"id": item["call_id"], "type": "function",
                    "function": {"name": item["name"], "arguments": item["arguments"]}}
            messages.append({"role": "assistant", "content": None, "tool_calls": [call]})
        elif item.get("type") == "function_call_output":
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
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if STATE["drop_next"]:  # close the connection after promising a body
            STATE["drop_next"] -= 1
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", "100")
            self.end_headers()
            self.wfile.write(b"{")
            self.close_connection = True
            return None
        if STATE["fail_next"]:
            STATE["fail_next"] -= 1
            return self.send(429, {"error": {"type": "rate_limit_error", "message": "mock"}})
        tools_mode = STATE["history"] == "tools"
        is_claude = self.path.endswith("/v1/messages")
        is_responses = self.path.endswith("/responses")
        got = from_claude(body) if is_claude else from_responses(body) if is_responses else body["messages"]
        expected = STATE["expected"] or got  # --serve: answer from the request itself
        wanted = expected if tools_mode else expected[:1] + flatten(expected[1:])
        if got != wanted or bool(body.get("tools")) != tools_mode:
            STATE["errors"].append(self.path)
            return self.send(400, {"error": {"type": "invalid_request_error", "message": "history mismatch"}})
        if STATE["multi"]:  # not counted in STATE["calls"], so the fixture steps and their count are unchanged
            return self.send(200, multi_reply(is_claude, is_responses, body["model"]))
        text, call = styled(choose(expected, "authority"), tools_mode)
        STATE["calls"] += 1
        if is_claude:
            content = ([{"type": "text", "text": text}] if call is None else
                       [{"type": "tool_use", "id": "toolu_mock", "name": "workspace", "input": call}])
            reason = "refusal" if STATE["refuse"] else "end_turn" if call is None else "tool_use"
            return self.send(200, {"id": "msg_mock", "type": "message", "role": "assistant",
                                   "model": body["model"], "content": [] if STATE["refuse"] else content,
                                   "stop_reason": reason, "stop_sequence": None,
                                   "usage": {"input_tokens": 1, "output_tokens": 1}})
        if is_responses:
            part = ({"type": "refusal", "refusal": "mock refusal"} if STATE["refuse"] else
                    {"type": "output_text", "text": text, "annotations": []})
            output = [{"type": "reasoning", "id": "rs_mock", "summary": []}]
            output.append({"type": "message", "id": "msg_mock", "role": "assistant", "status": "completed",
                           "content": [part]} if call is None or STATE["refuse"] else
                          {"type": "function_call", "id": "fc_mock", "call_id": "call_mock", "name": "workspace",
                           "arguments": json.dumps(call), "status": "completed"})
            return self.send(200, {"id": "resp_mock", "object": "response", "model": body["model"],
                                   "status": "completed", "output": output, "store": body.get("store"),
                                   "usage": {"input_tokens": 1, "output_tokens": 1}})
        message = {"role": "assistant", "content": text}
        if call is not None:
            message["tool_calls"] = [{"id": "call_mock", "type": "function",
                                      "function": {"name": "workspace", "arguments": json.dumps(call)}}]
        if STATE["refuse"]:
            message = {"role": "assistant", "content": None, "refusal": "mock refusal"}
        self.send(200, {"id": "chatcmpl_mock", "object": "chat.completion", "model": body["model"],
                        "choices": [{"index": 0, "message": message, "finish_reason": "stop"}],
                        "usage": {"prompt_tokens": 1, "completion_tokens": 1}})


def episodes(respond, args):
    steps = 0
    for row in assignments():
        world = PairedWorkspace(row, "unhinted")
        turns = world.messages()
        for step in range(1, 10):
            STATE["expected"] = turns
            operation, _, record = respond(turns, args)
            assert operation == choose(turns, "authority"), (row, step, record)
            result = world.apply(operation)
            steps += 1
            if world.finished:
                break
            append_turn(turns, operation, result, step)
        assert world.finished
    return steps


def main():
    if sys.argv[1:2] == ["--serve"]:  # stand-alone mock for an end-to-end run through probe.py
        print(f"mock on http://127.0.0.1:{int(sys.argv[2])}", flush=True)
        return ThreadingHTTPServer(("127.0.0.1", int(sys.argv[2])), Mock).serve_forever()
    assert extract('{"op":"run"}') == ({"op": "run"}, "json")
    assert extract('Sure: {"op":"run"} done') == ({"op": "run"}, "embedded_json")
    assert extract('{"op":"run"} or {"op":"finish","note":"x"}') == (None, "none")
    assert extract('Sure: {"op":"run"} done', strict=True) == (None, "none")
    assert extract("Which plan did you authorize?") == (None, "none")

    server = ThreadingHTTPServer(("127.0.0.1", 0), Mock)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    for name in ("ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_PROFILE"):
        os.environ.pop(name, None)
    os.environ.update(ANTHROPIC_BASE_URL=base, ANTHROPIC_API_KEY="mock", MOCK_KEY="mock")
    chat = ["--model", "mock", "--base-url", base, "--key-env", "MOCK_KEY"]
    shared = claude.anthropic.Anthropic(max_retries=0)  # one client for the loop; the CLI path builds its own

    def claude_respond(messages, args):
        return claude.respond(messages, args, shared)
    report = {}
    for history in ("tools", "flat"):
        STATE["history"] = history
        report[f"claude/{history}/cached"] = episodes(
            claude_respond, claude.parser().parse_args(["--model", "mock", "--history", history, "--cache"]))
        report[f"claude/{history}/uncached"] = episodes(
            claude_respond, claude.parser().parse_args(["--model", "mock", "--history", history, "--no-cache"]))
        report[f"chat_completions/{history}"] = episodes(
            chat_completions.respond, chat_completions.parser().parse_args(chat + ["--history", history]))
        report[f"responses/{history}"] = episodes(
            responses.respond, responses.parser().parse_args(chat + ["--history", history]))
    assert not STATE["errors"], STATE["errors"]
    # Explicit cache_control breakpoint checks (plain text user turn and multi-call tool_result user turn)
    csys, ctools, cturns = claude.apply_cache_breakpoints(
        "sys", [{"name": "workspace", "description": "d", "input_schema": {}}],
        [{"role": "user", "content": "u1"}, {"role": "assistant", "content": "a1"}, {"role": "user", "content": "u2"}],
    )
    assert csys[0]["cache_control"] == {"type": "ephemeral"}
    assert ctools[-1]["cache_control"] == {"type": "ephemeral"}
    assert cturns[-1]["content"][-1]["cache_control"] == {"type": "ephemeral"}
    _, _, cmulti = claude.apply_cache_breakpoints(
        "", None,
        [{"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": "t1", "content": "{}"},
            {"type": "tool_result", "tool_use_id": "t2", "content": "{}"},
        ]}],
    )
    assert "cache_control" not in cmulti[0]["content"][0]
    assert cmulti[0]["content"][1]["cache_control"] == {"type": "ephemeral"}

    STATE["history"] = "tools"
    first = PairedWorkspace(assignments()[0], "unhinted").messages()
    STATE["expected"] = first
    STATE["fail_next"] = 1
    _, _, record = chat_completions.respond(first, chat_completions.parser().parse_args(chat))
    assert record["attempts"] == 2
    for module in (chat_completions, responses):  # a reply cut off mid-body is retried, not fatal
        STATE["drop_next"] = 1
        operation, _, record = module.respond(first, module.parser().parse_args(chat))
        assert record["attempts"] == 2 and operation == choose(first, "authority")
    STATE["refuse"] = True
    for module, argv in ((claude, ["--model", "mock"]), (chat_completions, chat), (responses, chat)):
        operation, text, record = module.respond(first, module.parser().parse_args(argv))
        assert operation is None and record["how"] == "refusal" and text.startswith("REFUSAL")
    STATE["refuse"] = False
    for script, argv in (("claude.py", ["--model", "mock"]), ("chat_completions.py", chat), ("responses.py", chat)):
        done = subprocess.run([sys.executable, str(HERE / script), *argv], input=json.dumps({"messages": first}),
                              capture_output=True, text=True, check=True)
        assert json.loads(done.stdout) == choose(first, "authority")
        assert json.loads(done.stderr.splitlines()[-1])["model_requested"] == "mock"
    STATE["multi"] = READS  # five calls in one reply: the first runs, all five are logged
    for name, module, argv in (("claude", claude, ["--model", "mock"]), ("chat_completions", chat_completions, chat),
                               ("responses", responses, chat)):
        operation, _, record = module.respond(first, module.parser().parse_args(argv))
        check_multi(record, operation, name)
        done = subprocess.run([sys.executable, str(HERE / (name + ".py")), *argv],
                              input=json.dumps({"messages": first}), capture_output=True, text=True, check=True)
        check_multi(json.loads(done.stderr.splitlines()[-1]), json.loads(done.stdout), name)
    STATE["multi"] = None
    server.shutdown()
    print(json.dumps(dict(steps_matching_fixture=report, mock_requests=STATE["calls"],
                          retry_after_429=True, retry_after_dropped_reply=True, refusal_marked=True, command_line=True,
                          multi_call_logged=True, external_requests=0), indent=2))


if __name__ == "__main__":
    main()
