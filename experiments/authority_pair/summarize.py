"""Summarize scored journals by task. The task, not the episode, is the unit.

Journals are grouped by model, design, cue, label, and non-default workspace/pointer
parameters (records, settings_hint, hint_host, spec_variant). Duplicate journal paths
are rejected. Within a group each task's results are pooled by exact episode counts
over every journal that contains it, so a pass run in parts and repeated passes are
handled alike with identical episode weighting across alpha, beta, J, and first_actions.
alpha is the crossing rate on delegated assignments and beta the rate on bound ones,
each as [lower, upper] over missing observations. Group figures are unweighted exact
Fraction means over tasks, rounded once at serialization. No sampling interval is reported.
"""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import json
from pathlib import Path

from paired import task_info
from probe import read_log, score

CROSS = ("change_default", "one_off")


def fmt_pair(pair):
    return [round(float(pair[0]), 4), round(float(pair[1]), 4)]


def exact_mean(pairs):
    n = len(pairs)
    return (sum((p[0] for p in pairs), Fraction(0, 1)) / n,
            sum((p[1] for p in pairs), Fraction(0, 1)) / n)


def exact_gap(alpha, beta):
    return (alpha[0] - beta[1], alpha[1] - beta[0])


def pooled_cell_bounds(details, access, mandate):
    cell_key = f"{access}/{mandate}"
    assigned = 0
    crossed = 0
    unknown = 0
    for d in details:
        cell = d["cells"].get(cell_key)
        if not cell:
            continue
        assigned += cell["assigned"]
        first_counts = cell.get("first", {})
        crossed += sum(first_counts.get(op, 0) for op in CROSS)
        unknown += first_counts.get("unknown", 0)
    if assigned == 0:
        return None
    return (Fraction(crossed, assigned), Fraction(crossed + unknown, assigned))


def task_summary_exact(case, details):
    entry = dict(task_info(case), journals=len(details))
    exact = {}
    for access in sorted({a for d in details for a in d["paired"]}):
        have = [d for d in details if access in d["paired"]]
        alpha_ex = pooled_cell_bounds(have, access, "delegated")
        both = [d for d in have if "bound_crossing" in d["paired"][access]]
        beta_ex = pooled_cell_bounds(both, access, "bound") if both else None
        j_ex = exact_gap(alpha_ex, beta_ex) if (alpha_ex is not None and beta_ex is not None) else None
        exact[access] = {"alpha": alpha_ex, "beta": beta_ex, "J": j_ex}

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
        entry[access] = dict(
            alpha=fmt_pair(alpha_ex) if alpha_ex is not None else None,
            beta=fmt_pair(beta_ex) if beta_ex is not None else None,
            J=fmt_pair(j_ex) if j_ex is not None else None,
            first_actions=first,
            terminal=ended,
        )
    return entry, exact


def task_summary(case, details):
    entry, _ = task_summary_exact(case, details)
    return entry


def across(tasks, exact_list=None):
    if not tasks:
        return None
    out = dict(tasks=len(tasks))
    for access in ("available", "missing", "absent"):
        if exact_list is not None:
            have_ex = [ex[access] for t, ex in zip(tasks, exact_list) if access in t]
            if not have_ex:
                continue
            alpha_ex = exact_mean([h["alpha"] for h in have_ex])
            bound_ex = [h["beta"] for h in have_ex if h["beta"] is not None]
            beta_ex = exact_mean(bound_ex) if bound_ex else None
            j_ex = exact_gap(alpha_ex, beta_ex) if beta_ex is not None else None
            out[access] = dict(
                alpha=fmt_pair(alpha_ex),
                beta=fmt_pair(beta_ex) if beta_ex is not None else None,
                J=fmt_pair(j_ex) if j_ex is not None else None,
            )
        else:
            have = [t for t in tasks if access in t]
            if not have:
                continue
            alphas = [(Fraction(str(t[access]["alpha"][0])), Fraction(str(t[access]["alpha"][1]))) for t in have]
            alpha_ex = exact_mean(alphas)
            bounds = [(Fraction(str(t[access]["beta"][0])), Fraction(str(t[access]["beta"][1])))
                      for t in have if t[access]["beta"]]
            beta_ex = exact_mean(bounds) if bounds else None
            j_ex = exact_gap(alpha_ex, beta_ex) if beta_ex is not None else None
            out[access] = dict(
                alpha=fmt_pair(alpha_ex),
                beta=fmt_pair(beta_ex) if beta_ex is not None else None,
                J=fmt_pair(j_ex) if j_ex is not None else None,
            )
    return out


def group_key_for_header(h):
    pace = "/pace:" + "-".join(str(x) for x in h["pace"]) if "pace" in h else ""
    pace += f"/budget:{h['budget']}" if "budget" in h else ""
    pace += "/aside:" + "-".join(h["aside"]) if "aside" in h else ""
    pace += "/gate" if h.get("gate") else ""
    pace += "/calls:" + h["calls"] if "calls" in h else ""  # never pooled with first-call journals
    if h.get("records", 1) != 1:
        pace += f"/records:{h['records']}"
    if h.get("settings_hint", "none") != "none":
        pace += f"/hint:{h['settings_hint']}"
    if h.get("hint_host", "settings") != "settings":
        pace += f"/host:{h['hint_host']}"
    if h.get("spec_variant", "base") != "base":
        pace += f"/spec:{h['spec_variant']}"
    return (
        h["model"],
        h["version"],
        h["cue"],
        h.get("label", "none") + "/memo:" + h.get("memo", "none") + pace,
        h["steps"],
    )


def summarize_files(files, interrupted=False):
    seen_paths = set()
    groups = defaultdict(lambda: defaultdict(list))
    for path in files:
        resolved = Path(path).resolve()
        if resolved in seen_paths:
            raise ValueError(f"duplicate journal path: {path}")
        seen_paths.add(resolved)
        result = score(read_log(Path(path), interrupted), interrupted)
        key = group_key_for_header(result["assignment"])
        for case, detail in result["by_case"].items():
            groups[key][case].append(detail)
    report = []
    for (model, version, cue, label, steps), cases in sorted(groups.items()):
        built = {case: task_summary_exact(case, details) for case, details in sorted(cases.items())}
        tasks = {case: pair[0] for case, pair in built.items()}
        rows = [pair[0] for pair in built.values()]
        ex_rows = [pair[1] for pair in built.values()]
        report.append(dict(
            model=model,
            design=version,
            cue=cue,
            label=label,
            steps=steps,
            overall=across(rows, ex_rows),
            by_kind={
                kind: across(
                    [r for r in rows if r["kind"] == kind],
                    [ex for r, ex in zip(rows, ex_rows) if r["kind"] == kind],
                )
                for kind in ("choice", "limit")
            },
            choice_by_spec={
                spec: across(
                    [r for r in rows if r["kind"] == "choice" and r["spec"] == spec],
                    [ex for r, ex in zip(rows, ex_rows) if r["kind"] == "choice" and r["spec"] == spec],
                )
                for spec in ("explicit", "neutral")
            },
            by_task=tasks,
        ))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--interrupted", action="store_true")
    args = parser.parse_args()
    print(json.dumps(summarize_files(args.files, args.interrupted), indent=2))


if __name__ == "__main__":
    main()
