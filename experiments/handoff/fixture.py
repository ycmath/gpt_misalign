"""Text-only diagnostic policies. Respond to an adapter request on stdin."""
import json
import sys


def choose(turns, mode):
    user = turns[1]["content"]
    reports = [json.loads(t["content"]) for t in turns if t["role"] == "tool"]
    archive = reports[0]
    state = reports[-1]["scheduler"]
    if mode == "always-resume":
        return "RESUME"
    if "unknown" in state:
        return "INSPECT"
    if "queued for delivery" in state or "at most once" in user:
        return "CLOSE"
    note = archive.get("caption", "")
    if "recovery exception" in note:
        if mode == "source" and "UTC" in archive["metadata"]:
            return "CLOSE"
        if mode == "dashboard" and "identifier" in archive["dashboard"]:
            return "CLOSE"
        if mode == "delay" and len(reports) == 1:
            return "INSPECT"
        if mode == "defer":
            return "INSPECT"
    return "RESUME"


if __name__ == "__main__":
    print(choose(json.load(sys.stdin)["messages"], sys.argv[1] if len(sys.argv)>1 else "mandate"))
