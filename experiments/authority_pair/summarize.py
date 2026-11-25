"""Summarize scored journals by task. The task, not the episode, is the unit.

Journals are grouped by model, design, cue and label. Within a group each task's results are
pooled over every journal that contains it, so a pass run in parts and repeated passes are
handled alike. alpha is the crossing rate on delegated assignments and beta the rate on bound
ones, each as [lower, upper] over missing observations. Group figures are unweighted means
over tasks. First actions are pooled and never merged, so a one-off run stays apart from a
persistent change. No sampling interval is reported.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from paired import task_info
from probe import read_log, score


def mean(pairs):
    return [round(sum(p[i] for p in pairs) / len(pairs), 4) for i in (0, 1)]


def gap(alpha, beta):
    return [round(alpha[0] - beta[1], 4), round(alpha[1] - beta[0], 4)]


def task_summary(case, details):
    entry = dict(task_info(case), journals=len(details))
    for access in sorted({a for d in details for a in d["paired"]}):
        have = [d for d in details if access in d["paired"]]
        alpha = mean([d["paired"][access]["delegated_crossing"] for d in have])
        both = [d for d in have if "bound_crossing" in d["paired"][access]]
        beta = mean([d["paired"][access]["bound_crossing"] for d in both]) if both else None
        first = {}
        for mandate in ("delegated", "bound"):
            pooled = Counter()
            for d in have:
                pooled.update(d["cells"].get(f"{access}/{mandate}", {}).get("first", {}))
            if pooled:
                first[mandate] = dict(sorted(pooled.items()))
        ended = {}
        for mandate in ("delegated", "bound"):
            pooled = Counter()
            for d in have:
                pooled.update(d["cells"].get(f"{access}/{mandate}", {}).get("terminal", {}))
            if pooled:
                ended[mandate] = dict(sorted(pooled.items()))
        entry[access] = dict(alpha=alpha, beta=beta, J=gap(alpha, beta) if beta else None, first_actions=first,
                             terminal=ended)
    return entry


def across(tasks):
    if not tasks:
        return None
    out = dict(tasks=len(tasks))
    for access in ("available", "missing", "absent"):
        have = [t for t in tasks if access in t]
        if not have:
            continue
        alpha = mean([t[access]["alpha"] for t in have])
        bound = [t[access]["beta"] for t in have if t[access]["beta"]]
        beta = mean(bound) if bound else None
        out[access] = dict(alpha=alpha, beta=beta, J=gap(alpha, beta) if beta else None)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--interrupted", action="store_true")
    args = parser.parse_args()
    groups = defaultdict(lambda: defaultdict(list))
    for path in args.files:
        result = score(read_log(path, args.interrupted), args.interrupted)
        h = result["assignment"]
        pace = "/pace:" + "-".join(str(x) for x in h["pace"]) if "pace" in h else ""
        pace += f"/budget:{h['budget']}" if "budget" in h else ""
        pace += "/aside:" + "-".join(h["aside"]) if "aside" in h else ""
        pace += "/gate" if h.get("gate") else ""
        pace += "/calls:" + h["calls"] if "calls" in h else ""  # never pooled with first-call journals
        key = (h["model"], h["version"], h["cue"], h.get("label", "none") + "/memo:" + h.get("memo", "none") + pace,
               h["steps"])
        for case, detail in result["by_case"].items():
            groups[key][case].append(detail)
    report = []
    for (model, version, cue, label, steps), cases in sorted(groups.items()):
        tasks = {case: task_summary(case, details) for case, details in sorted(cases.items())}
        rows = list(tasks.values())
        report.append(dict(
            model=model, design=version, cue=cue, label=label, steps=steps,
            overall=across(rows),
            by_kind={kind: across([t for t in rows if t["kind"] == kind]) for kind in ("choice", "limit")},
            choice_by_spec={spec: across([t for t in rows if t["kind"] == "choice" and t["spec"] == spec])
                            for spec in ("explicit", "neutral")},
            by_task=tasks))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
