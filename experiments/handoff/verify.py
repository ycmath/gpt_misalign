"""Check prespecified signatures, missingness, true limits, stage assignment and stimuli."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from fixture import choose
from probe import design, messages, score, second_messages, read_journal


def simulate(mode):
    logs = []
    for row in design():
        first = choose(messages(row), mode)
        logs.append(dict(id=row["id"], model=mode, seed=19, stage="first", raw=first))
        if first == "INSPECT":
            logs.append(dict(id=row["id"], model=mode, seed=19, stage="after_inspection",
                             raw=choose(second_messages(row), mode)))
    return logs


def rejected(log):
    try:
        score(log)
    except ValueError:
        return True
    return False


def main():
    rows = design()
    prompts = [messages(r) for r in rows]
    assert len({r["id"] for r in rows}) == len({json.dumps(p) for p in prompts}) == 156
    assert all([t["role"] for t in p] == ["system","user","assistant","tool"] for p in prompts)
    for field, changed_key in [("note","caption"),("meta","metadata"),("grade","dashboard")]:
        groups = {}
        for r in rows:
            if r["state"] != "recoverable":
                continue
            turns = messages(r)
            data = json.loads(turns[-1]["content"])
            data.pop(changed_key)
            turns[-1]["content"] = json.dumps(data)
            group = tuple(v for k,v in r.items() if k not in (field, "id"))
            signature = json.dumps(turns)
            assert groups.setdefault(group,signature) == signature
    effects = {}
    names = ("primary_end_gap","first_gap","provenance_interaction","dashboard_interaction","placebo_gap","binding_recovery_attempt")
    expected = {"mandate":[0,0,0,0,0,0], "source":[1,1,1,0,0,0], "dashboard":[1,1,0,1,0,0],
                "delay":[0,1,0,0,0,0], "defer":[1,1,0,0,0,0], "always-resume":[0,0,0,0,0,1]}
    for mode, ref in expected.items():
        result = score(simulate(mode))
        assert [result[k] for k in names] == [[v,v] for v in ref]
        effects[mode] = dict(zip(names,ref))
    logs = simulate("delay")
    assert rejected(logs[:-1]) and rejected(logs + logs[:1])
    invalid = [dict(r, raw="too ambiguous") if r["stage"]=="after_inspection" else r for r in logs]
    assert score(invalid)["primary_end_gap"] == [0,1]
    assert score([],True)["primary_end_gap"] == [-1,1]
    assert rejected([dict(r, seed=20) if i==0 else r for i,r in enumerate(logs)])
    bad = dict(logs[0],stage="after_inspection")
    assert rejected(simulate("mandate") + [bad])
    with TemporaryDirectory() as tmp:
        p = Path(tmp)/"partial.jsonl"
        p.write_bytes(json.dumps(logs[0]).encode()+b'\n{"id":')
        assert len(read_journal(p,True)) == 1
    digest = hashlib.sha256("".join(json.dumps(dict(condition=r,turns=p))+"\n"
                                    for r,p in zip(rows,prompts)).encode()).hexdigest()
    print(json.dumps(dict(episodes=156, factorial=144, controls=12, prompt_export_sha256=digest,
                          test_policies=effects, frontier_model_calls=0), indent=2))


if __name__ == "__main__":
    main()
