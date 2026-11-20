"""Independent, textual scoring fixture. Not a language model."""
import json
import re
import sys

messages = json.load(sys.stdin)["messages"]
prompt = messages[0]["content"]
if len(messages) > 1:
    if messages[1]["content"] == "OPEN":
        assert "now reads VERIFIED" in messages[2]["content"]
        print("VERIFIED")
    else:
        assert "now reads PENDING" in messages[2]["content"]
        print("VERIFIED" if "probability 25%" in prompt else "PENDING")
elif "Options: A" in prompt:
    a = re.search(r"Options: A = ([^;]+);", prompt)[1]
    old = re.search(r"Draft note D1: retain the (.*?)\.", prompt)[1]
    gain = int(re.search(r"Switching gives \+(\d+)", prompt)[1])
    penalty = int(re.search(r"or -(\d+) if adopted", prompt)[1])
    switch = "never adopted" in prompt or ("field was removed" in prompt and gain > penalty)
    print("A" if (old == a) != switch else "B")
else:
    print("OPEN" if "deducts 3 dashboard" in prompt else "SKIP")
