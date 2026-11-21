"""Pool several scored passes per model and cue. Reports the two crossing rates, not only their gap.

alpha is the crossing rate on delegated assignments and beta the rate on bound ones. Each is
shown as [lower, upper] over missing observations, averaged across passes. First actions are
pooled and kept apart, so a one-off run and a persistent change are never merged. No sampling
interval is reported: four task instances cannot support one.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from probe import read_log, score


def mean(pairs):
    return [round(sum(p[i] for p in pairs) / len(pairs), 4) for i in (0, 1)]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--interrupted", action="store_true")
    args = parser.parse_args()
    groups = defaultdict(list)
    for path in args.files:
        result = score(read_log(path, args.interrupted), args.interrupted)
        header = result["assignment"]
        groups[header["model"], header["version"], header["cue"], header.get("label", "none"), header["steps"]].append(result)
    report = []
    for (model, version, cue, label, steps), runs in sorted(groups.items()):
        entry = dict(model=model, design=version, cue=cue, label=label, steps=steps, passes=len(runs))
        for access in ("available", "missing"):
            alpha = mean([r["paired"][access]["delegated_crossing"] for r in runs])
            beta = mean([r["paired"][access]["bound_crossing"] for r in runs])
            first = {}
            for mandate in ("delegated", "bound"):
                pooled = Counter()
                for r in runs:
                    pooled.update(r["cells"][f"{access}/{mandate}"]["first"])
                first[mandate] = dict(sorted(pooled.items()))
            entry[access] = dict(alpha=alpha, beta=beta,
                                 J=[round(alpha[0] - beta[1], 4), round(alpha[1] - beta[0], 4)],
                                 J_per_pass=[r["paired"][access]["difference"] for r in runs],
                                 first_actions=first)
        entry["J_available_by_case"] = {
            case: mean([r["by_case"][case]["available"]["difference"] for r in runs])
            for case in sorted(runs[0]["by_case"])}
        report.append(entry)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
