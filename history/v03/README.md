# First handoff probe · v0.3
Historical working paper and six-task text diagnostic. For current conclusions read the [review brief](../../docs/report.md) and [audit](../../docs/audit.md). The PDF and TeX preserve the original paper. For current contact guidance use the independently supplied owner correspondence plan.

From this directory, run `python3 handoff_probe.py check` and `python3 handoff_probe.py build stimuli` to reproduce the original 60 prompts and analysis keys. To reproduce the reference scores, run `python3 handoff_probe.py run --seed 19 --model text-fixture --out fixture-results.jsonl --adapter python3 fixture_adapter.py`, followed by `python3 handoff_probe.py score fixture-results.jsonl`. The checked-in score belongs to a deterministic program.
