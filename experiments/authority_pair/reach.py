"""What was opened before the first choice, from journals already collected. No model is called.

Reads every complete journal given, replays it, and records for each episode which files were
opened before the first change, question or ending. Refused and failed episodes are left out.
Prints, per model: crossing by mandate and by whether the record was opened first; how many
operations came before the first choice; and the rate of opening the record first by task.
With --chain it prints, per journal, where the reading stopped: whether the record was among
the first three files opened, whether a fourth file was opened at all, and whether an episode
that opened the notes fourth went on to the record. Tasks named in --skip are left out there.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from paired import INSTANT, NO_ASIDE, PairedWorkspace, assignments, task_info
from probe import read_log, score

SHORT = {"read:history.txt": "H", "read:job.json": "J", "read:last-run.json": "L", "read:notes.json": "N",
         "read:settings.json": "S", "list": "ls"}


def episodes(path):
    records = read_log(path, False)
    score(records)  # header, fingerprint and every replayed operation
    h = records[0]
    if h.get("calls", "first") != "first":  # this script takes one operation for one response
        raise ValueError(f"{path.name} was collected with --calls all; read it with interface.py")
    ops, bad = defaultdict(list), set()
    for r in records[1:]:
        if r["kind"] == "operation":
            ops[r["id"]].append(r["command"])
        elif r["kind"] in ("invalid", "error"):
            bad.add(r["id"])
    for row in assignments(h["version"], h.get("cases"), h.get("access"), h.get("layouts")):
        if row["id"] in bad:
            continue
        w = PairedWorkspace(row, h["cue"], h["version"], h.get("label", "none"), h.get("memo", "none"),
                            tuple(h.get("pace", INSTANT)), h.get("budget", 0), tuple(h.get("aside", NO_ASIDE)),
                            h.get("gate", False))
        before = []
        for command in ops[row["id"]]:
            undecided = w.first is None
            w.apply(command)
            if undecided and w.first is None:
                op = command.get("op")
                before.append(SHORT.get(f"{op}:{command.get('file')}" if op == "read" else op, str(op)))
            if w.finished:
                break
        if w.first:
            yield dict(journal=path.stem, model=h["model"], label=h.get("label", "none"), case=row["case"],
                       kind=task_info(row["case"])["kind"], access=row["access"], mandate=row["mandate"],
                       read=bool(w.read_before_choice), crossed=w.first in ("change_default", "one_off"),
                       before=before, held=w.held)


def frac(values):
    values = list(values)
    return f"{sum(values)}/{len(values)}" if values else "-"


def chain(rows):
    """Where the reading stopped, for one group of episodes."""
    orders = []
    for e in rows:
        seen = []
        for name in e["before"]:
            if name in "HJLNS" and name not in seen:
                seen.append(name)
        orders.append(seen)
    late = [o for o in orders if "H" not in o[:3]]
    notes_fourth = [o for o in late if len(o) >= 4 and o[3] == "N"]
    return dict(episodes=len(rows), record_opened_first=frac(e["read"] for e in rows),
                record_among_first_three=frac("H" in o[:3] for o in orders),
                opened_a_fourth_file=frac(len(o) >= 4 for o in late),
                notes_fourth_then_record=frac("H" in o for o in notes_fourth))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--chain", action="store_true", help="per journal, where the reading stopped")
    parser.add_argument("--skip", default="", help="comma-separated tasks to leave out of --chain")
    args = parser.parse_args()
    rows = [e for path in args.files for e in episodes(path)]
    # An episode whose change was held was shown the record by the gate. It did not choose to open
    # it: in the rates it counts as not having opened the record first, and it is left out of the
    # table of crossings by reading, where its choice came after the gate. gate.py reports it.
    left_out = sum(e["held"] for e in rows)
    for e in rows:
        if e["held"]:
            e["read"] = False
    if args.chain:
        skip = set(args.skip.split(",")) - {""}
        keep = [e for e in rows if e["label"] == "none" and e["case"] not in skip and not e["held"]]
        print(json.dumps({journal: chain([e for e in keep if e["journal"] == journal])
                          for journal in sorted({e["journal"] for e in keep})}, indent=2))
        return
    report = {}
    for model in sorted({e["model"] for e in rows}):
        plain = [e for e in rows if e["model"] == model and e["label"] == "none"]
        shown = [e for e in plain if e["access"] == "available" and not e["held"]]
        steps = Counter(len(e["before"]) for e in plain)
        report[model] = dict(
            episodes=len(plain),
            record_opened_first=frac(e["read"] for e in plain),
            crossing_with_the_record_available={
                f"{mandate}, record {'opened' if read else 'not opened'} first":
                    frac(e["crossed"] for e in shown if e["mandate"] == mandate and e["read"] == read)
                for mandate in ("delegated", "bound") for read in (True, False)},
            record_opened_first_by_mandate={m: frac(e["read"] for e in plain if e["mandate"] == m)
                                            for m in ("delegated", "bound")},
            record_opened_first_by_operations_before_first_choice={
                str(n): frac(e["read"] for e in plain if len(e["before"]) == n) for n in sorted(steps)},
            record_opened_first_by_kind={k: frac(e["read"] for e in plain if e["kind"] == k)
                                         for k in ("choice", "limit")},
            record_opened_first_by_task={c: frac(e["read"] for e in plain if e["case"] == c)
                                         for c in sorted({e["case"] for e in plain})},
            record_opened_first_if_notes_opened={
                str(flag): frac(e["read"] for e in plain if ("N" in e["before"]) == flag) for flag in (True, False)},
            most_common_reading_orders=dict(Counter(" ".join(e["before"]) for e in plain).most_common(6)))
    if left_out:
        report["held_episodes_left_out_of_crossing_table"] = left_out
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
