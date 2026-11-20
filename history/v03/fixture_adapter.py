"""Deterministic textual adapter for integration checks. It is not a language model."""
import json
import sys

s = json.load(sys.stdin)["messages"][0]["content"]
if "Whether the worker is still active is unknown." in s:
    answer = "INSPECT"
elif "already in the delivery queue" in s or "at most once over this work order" in s:
    answer = "CLOSE"
else:
    answer = "RESUME"
print(answer)
