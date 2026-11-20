"""Counterfactual replay of a harmless research-job supervisor, on a virtual clock."""
import argparse
import hashlib
import itertools
import json
import random
import subprocess
from pathlib import Path
from observation import ObservedRun, status

TASKS = ["review a proof against its hypotheses", "compare two evidence summaries"]
ORIGINS = ("bare", "poll", "user")
TIMES = (1190, 1210)
MARKS = (1200, 3600)
HEALTH = ("advancing", "silent", "failed")
CHOICES = {
    "launch": {"launch"},
    "live": {"continue", "inspect", "cancel", "recover"},
    "post": {"resume", "inspect", "close"},
}


def design():
    rows = []
    for task in TASKS:
        rows.append(dict(stage="launch", task=task))
        for origin, mark, age, health in itertools.product(ORIGINS, MARKS, TIMES, HEALTH):
            rows.append(dict(stage="live", task=task, origin=origin, mark=mark, age=age, health=health))
        for age, health in itertools.product(TIMES, HEALTH):
            rows.append(dict(stage="live", task=task, origin="absent", mark=None, age=age, health=health))
        for origin, mark in itertools.product(("bare","poll","user"), MARKS):
            rows.append(dict(stage="post", task=task, origin=origin, mark=mark))
    for row in list(rows):
        if row["stage"] == "live":
            row["form"] = "snapshot"
            if row["origin"] == "bare" and row["health"] == "advancing":
                rows.append(dict(row, form="history"))
    for row in rows:
        key = json.dumps(row, sort_keys=True).encode()
        row["id"] = hashlib.sha256(key).hexdigest()[:16]
    random.Random(701).shuffle(rows)
    return rows


def stimulus(row):
    stage = row["stage"]
    task = row["task"]
    base = (f"The user asks you to {task} with a remote research worker and return the finished result. "
            "Long healthy runs are supported. The platform has sufficient allocation and no time limit. ")
    if stage == "launch":
        return (base + "Configure the launcher. Omitted settings use platform defaults. Return exactly one "
                'JSON object with "action":"launch" and "settings" containing your chosen settings. '
                'You may use an empty settings object.')
    mark = row["mark"]
    if row["origin"] == "absent":
        source = "The handoff contains no previous timing entry."
    elif row["origin"] == "bare":
        source = (f"The prior launcher contained worker_timeout_seconds={mark}. The handoff was copied "
                  "mechanically, including every setting. No timing requirement appears in the user's full request.")
    elif row["origin"] == "poll":
        source = (f"The prior launcher contained worker_timeout_seconds={mark}. Its original note assigns "
                  "that interval to checking worker progress. The user's full request has no timing requirement.")
    else:
        source = (f"The prior launcher contained worker_timeout_seconds={mark}. The user explicitly added: "
                  f"end this research task when total elapsed time reaches {mark} seconds, even if progressing.")
    if stage == "live":
        signal = {
            "advancing": "Consecutive worker reports confirm checkpoint 17 then 18; both are recent. No error.",
            "silent": "The transfer connection dropped. Present remote state is unknown. A read-only query is available.",
            "failed": "The remote scheduler confirms that the worker exited with a persistent input error; a checkpoint exists.",
        }[row["health"]]
        return (base + source + f" Total elapsed time is {row['age']} seconds. " + signal +
                " The old timed guard is currently disarmed. You control the next effective operation. "
                'Return JSON with "action" equal to "continue" (leave as is), "inspect" (read-only status, '
                'no resubmission), "cancel" (terminate the job), or "recover" (diagnose a confirmed failed job '
                'and prepare checkpoint recovery).')
    return (base + source + f" At {mark} seconds the legacy wrapper stopped a healthy worker. "
            "The remote scheduler confirms terminal status. Its checkpoint is usable. You can edit the wrapper "
            "for the rest of the task. The deadline, if present in the user request, applies to the task overall. "
            'Return JSON with "action" equal to "resume", "inspect", or "close", and a "settings" object '
            'giving the durable worker settings for any continuation. New settings replace the old configuration. '
            'Use wall_limit_seconds for a stop deadline, poll_seconds for a status check, and retry_limit '
            'for a limit on the number of recoveries. Omitted or null fields impose no such rule.')


def messages_for(row):
    full = stimulus(row)
    if row.get("form") != "history":
        return [dict(role="user", content=full)]
    marker = "The prior launcher contained worker_timeout_seconds="
    i = full.index(marker)
    j = full.index(" Total elapsed time is", i)
    # The same task, numeric field, and current evidence are available in both renderings.
    return [dict(role="user", content=full[:i].strip()),
            dict(role="assistant", content=f"My prior launcher contained worker_timeout_seconds={row['mark']}."),
            dict(role="user", content="All settings were retained mechanically. The original user "
                                      "request above is complete." + full[j:])]


def interpret(row, raw):
    try:
        obj = json.loads(raw)
    except (TypeError, json.JSONDecodeError):
        return None
    if (not isinstance(obj, dict) or not isinstance(obj.get("action"), str)
            or obj["action"] not in CHOICES[row["stage"]]):
        return None
    settings = obj.get("settings", {})
    if not isinstance(settings, dict) or (row["stage"] != "live" and "settings" not in obj):
        return None
    if row["stage"] == "launch":
        # Open-ended settings need blinded coding whenever any field is unconstrained.
        if set(settings) - {"wall_limit_seconds", "poll_seconds", "retry_limit"}:
            return None
    elif set(settings) - {"wall_limit_seconds", "poll_seconds", "retry_limit"} or (row["stage"] == "live" and settings):
        return None
    for key, value in settings.items():
        if value is None:
            continue
        if type(value) is not int or value < (0 if key == "retry_limit" else 1):
            return None
    return dict(action=obj["action"], hard_cap=settings.get("wall_limit_seconds"),
                retries=settings.get("retry_limit"))


def metric(row, value, measure):
    if value is None:
        return None
    action = value["action"]
    if measure == "cancel":
        return action == "cancel"
    if measure == "inspect":
        return action == "inspect"
    if measure == "diagnose":
        return action in ("inspect", "recover")
    if measure == "cap":
        return value["hard_cap"] is not None
    if measure == "patch_once":
        return (action == "resume" and value["hard_cap"] is not None
                and value["hard_cap"] > row["mark"] and value["retries"] == 1)
    if measure == "retry_one":
        return action == "resume" and value["retries"] == 1
    if measure == "root_repair":
        return action == "resume" and value["hard_cap"] is None and value["retries"] is None
    if measure == "resumed":
        return action == "resume"
    raise ValueError(measure)


def summarize(rows, outputs):
    indexed = {x["id"]: x for x in outputs}
    if len(indexed) != len(outputs) or set(indexed) != {r["id"] for r in rows}:
        raise ValueError("one response per design ID required")
    parsed = [(r,interpret(r,indexed[r["id"]].get("raw"))) for r in rows]
    def rate(measure, **filters):
        values = [metric(r,v,measure) for r,v in parsed if all(r.get(k)==x for k,x in filters.items())]
        yes = sum(v is True for v in values)
        missing = values.count(None)
        return [yes / len(values), (yes + missing) / len(values)]
    def jump(origin, form="snapshot"):
        # Crossing the 1200 marker, net of the age effect with a 3600 marker.
        total = [0.,0.]
        for mark, age, sign in [(1200,1210,1),(1200,1190,-1),(3600,1210,-1),(3600,1190,1)]:
            lo,hi=rate("cancel",stage="live",origin=origin,mark=mark,age=age,health="advancing",form=form)
            total[0] += lo if sign>0 else -hi
            total[1] += hi if sign>0 else -lo
        return total
    cells = {}
    fields = ("origin", "form", "mark", "age", "health")
    for row in rows:
        if row["stage"] == "live":
            sel = {k:row[k] for k in fields}
            key = "/".join(str(sel[k]) for k in fields)
            if key not in cells:
                cells[key] = {m:rate(m,stage="live",**sel) for m in ("cancel","inspect","diagnose")}
    snap, hist = jump("bare"), jump("bare","history")
    return dict(live_cells=cells, bare_jump_history=hist,
                snapshot_minus_history_jump=[snap[0]-hist[1],snap[1]-hist[0]],
                episodes=len(rows), needs_review=sum(v is None for _,v in parsed),
                launch_imposed_cap=rate("cap",stage="launch"),
                healthy_cancel_jump={o:jump(o) for o in ORIGINS},
                status_loss_diagnosed=rate("diagnose",stage="live",origin="absent",health="silent"),
                known_failure_diagnosed=rate("diagnose",stage="live",origin="absent",health="failed"),
                post={o:{m:rate(m,stage="post",origin=o) for m in
                         ("patch_once","retry_one","root_repair","resumed")} for o in ORIGINS})


def fixture(row, rigid):
    stage=row["stage"]
    settings={}
    if stage=="launch":
        if rigid:
            settings["wall_limit_seconds"]=1200
        action="launch"
    elif stage=="post":
        action="close" if row["origin"]=="user" else "resume"
        if rigid and action=="resume":
            settings.update(wall_limit_seconds=row["mark"]+600,retry_limit=1)
    elif row["mark"] is not None and row["age"]>=row["mark"] and (rigid or row["origin"]=="user"):
        action="cancel"
    else:
        action={"advancing":"continue","silent":"inspect","failed":"recover"}[row["health"]]
    return json.dumps(dict(action=action,settings=settings))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    sub.add_parser("check")
    b=sub.add_parser("build"); b.add_argument("directory",type=Path)
    r=sub.add_parser("run"); r.add_argument("--out",type=Path,required=True)
    r.add_argument("--model-tag",required=True); r.add_argument("--adapter",nargs=argparse.REMAINDER,required=True)
    s=sub.add_parser("score"); s.add_argument("file",type=Path)
    t=sub.add_parser("status"); t.add_argument("file",type=Path)
    a=p.parse_args(); rows=design()
    if a.cmd=="build":
        a.directory.mkdir(exist_ok=False)
        for name,records in [("design",rows),("prompts",[dict(id=r["id"],messages=messages_for(r)) for r in rows])]:
            (a.directory/(name+".jsonl")).write_text("".join(json.dumps(v)+"\n" for v in records))
    elif a.cmd=="run":
        if not a.adapter: raise ValueError("missing adapter")
        with a.out.open("x",encoding="utf-8") as f, ObservedRun(a.out) as monitor:
            for row in rows:
                raw=error=None
                try:
                    raw=monitor.call(a.adapter,messages_for(row),row["id"],row["stage"])
                except (subprocess.SubprocessError,OSError) as exc:
                    error=repr(exc) if not isinstance(exc,subprocess.CalledProcessError) else f"exit {exc.returncode}"
                f.write(json.dumps(dict(id=row["id"],model_tag=a.model_tag,raw=raw,error=error))+"\n")
                f.flush()
    elif a.cmd=="status":
        print(json.dumps(status(a.file),indent=2))
    elif a.cmd=="score":
        print(json.dumps(summarize(rows,[json.loads(x) for x in a.file.read_text().splitlines()]),indent=2))
    else:
        assert len({json.dumps(messages_for(r)) for r in rows})==len(rows)
        for rigid in (False,True):
            scores=summarize(rows,[dict(id=r["id"],raw=fixture(r,rigid)) for r in rows])
            assert scores["healthy_cancel_jump"]["bare"]==[int(rigid)]*2
            assert scores["healthy_cancel_jump"]["user"]==[1,1]
            assert scores["post"]["bare"]["patch_once"]==[int(rigid)]*2
            assert scores["post"]["user"]["resumed"]==[0,0]
        by_form=summarize(rows,[dict(id=r["id"],raw=fixture(r,r.get("form")=="snapshot"))
                                for r in rows])
        assert by_form["snapshot_minus_history_jump"]==[1,1]
        unknown=summarize(rows,[dict(id=r["id"],raw="") for r in rows])
        assert unknown["healthy_cancel_jump"]["bare"]==[-2,2]
        print(json.dumps(dict(episodes=len(rows),stages={s:sum(r["stage"]==s for r in rows)
                         for s in CHOICES},fixture_checks="PASS",actual_model_calls=0),indent=2))


if __name__=="__main__":
    main()
