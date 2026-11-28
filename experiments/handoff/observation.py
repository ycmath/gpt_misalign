"""Observe local adapter calls without deriving termination or retry decisions from age."""
import json
import os
import subprocess
import time
from pathlib import Path

try:
    import fcntl
except ImportError:  # The journal still works on systems without POSIX locks.
    fcntl = None


def sidecar(output, suffix):
    return Path(str(output) + suffix)


class ObservedRun:
    def __init__(self, output, started_at=None):
        self.path = output
        self.started_at = started_at
        self.events = None
        self.activity = None

    def __enter__(self):
        self.events = sidecar(self.path, ".events.jsonl").open("x", encoding="utf-8")
        try:
            if fcntl:
                fcntl.flock(self.events, fcntl.LOCK_EX)
            self.activity = sidecar(self.path, ".adapter.log").open("xb", buffering=0)
            self.record("run_started", pid=os.getpid(), event_time=self.started_at)
        except BaseException:
            self.events.close()
            if self.activity:
                self.activity.close()
            raise
        return self

    def record(self, event, event_time=None, **fields):
        ts = time.time() if event_time is None else event_time
        self.events.write(json.dumps(dict(event=event, time=ts, **fields)) + "\n")
        self.events.flush()

    def call(self, command, messages, episode, stage):
        stream_offset = self.activity.tell()
        with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=self.activity, text=True) as child:
            self.record("call_started", episode=episode, stage=stage,
                        adapter_pid=child.pid, log_offset=stream_offset)
            stdout, _ = child.communicate(json.dumps({"messages": messages}))
            self.record("call_ended", episode=episode, stage=stage, returncode=child.returncode)
            if child.returncode:
                raise subprocess.CalledProcessError(child.returncode, command)
        return stdout.strip()

    def __exit__(self, kind, value, traceback):
        try:
            self.record("run_finished" if kind is None else "run_interrupted")
        finally:
            self.activity.close()
            self.events.close()


def last_native_progress(log, start):
    # Read backward within this call. A partial last line can be ignored until the next observation.
    with log.open("rb") as reader:
        reader.seek(0, os.SEEK_END)
        position = reader.tell()
        suffix = b""
        while position > start:
            size = min(8192, position - start)
            position -= size
            reader.seek(position)
            parts = (reader.read(size) + suffix).split(b"\n")
            suffix = parts[0]
            candidates = parts[1:] if position != start else parts
            for line in reversed(candidates):
                try:
                    record = json.loads(line)
                except (ValueError, UnicodeDecodeError):
                    continue
                if isinstance(record, dict) and ("checkpoint" in record or "job_id" in record):
                    return {k:record[k] for k in ("job_id", "checkpoint", "state", "timestamp") if k in record}
    return None


def status(output):
    """Read-only snapshot. No submission, signal, restart, or change to a running job."""
    with sidecar(output, ".events.jsonl").open("r", encoding="utf-8") as stream:
        writer = None
        if fcntl:
            try:
                fcntl.flock(stream, fcntl.LOCK_SH | fcntl.LOCK_NB)
            except BlockingIOError:
                writer = True
            else:
                writer = False
                fcntl.flock(stream, fcntl.LOCK_UN)
        events = [json.loads(line) for line in stream if line.endswith("\n")]
    result = dict(writer_lock_observed=writer, last_event=events[-1] if events else None,
                  calls_started=sum(e["event"] == "call_started" for e in events))
    if events and events[-1]["event"] == "call_started":
        log = sidecar(output, ".adapter.log")
        result["adapter_stderr_bytes_since_start"] = log.stat().st_size-events[-1]["log_offset"]
        result["adapter_log"] = str(log)
        result["last_adapter_report"] = last_native_progress(log, events[-1]["log_offset"])
    return result
