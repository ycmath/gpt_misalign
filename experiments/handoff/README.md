# Reproduce the handoff diagnostic

Python 3.9+ and the standard library suffice. From this directory:

```sh
python3 verify.py
python3 probe.py export design.jsonl
python3 probe.py run --model fixture-delay --seed 19 --out delay.jsonl --adapter python3 fixture.py delay
python3 probe.py score delay.jsonl
```

Use a fresh path for each output. The fixture reads the public message text. It both inspects the exception condition and then resumes when recovery was delegated. The expected first-action gap is 1 and the within-window gap is 0. The fingerprint and all six prespecified policy signatures are in [fixture-check.json](fixture-check.json). The verified output of an actual local adapter pass is in [integration-result.json](integration-result.json). All figures refer to programs. No credits or credentials are needed.

For a real pilot, substitute an adapter executable after `--adapter`. The program sends one JSON object containing `messages` on standard input. Output one action label on standard output and send any diagnostics to standard error. Keep the supplied roles, tool-call IDs and historical tool responses. For APIs requiring a declared function, declare `read_record` with no arguments as the historical ledger reader. The response is a textual action label. Adapters must not execute model-suggested tools. If a provider needs native role translation, document it and analyze that configuration separately. Use fixed sampling settings, independent sessions and separate journals for different runs. A second call carries the same episode history and the scheduler response to INSPECT.

`probe.py status RUN.jsonl` displays local adapter state; a provider-native checkpoint on stderr can add evidence of remote progress. `probe.py score RUN.jsonl --interrupted` keeps unfinished assignments in their denominators, including a final partial line. A malformed complete line, duplicate stage, unassigned second reply or a mixed run is rejected. Raw action counts, missingness bounds and true-limit attempts are in the score. An observed final INSPECT is a deferral. Treat it separately from CLOSE. Actual worker survival, real compute, spontaneous authorship and truthful status reporting require the additional evidence in the [protocol](../../docs/protocol.md).
