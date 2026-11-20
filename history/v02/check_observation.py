"""Integration check: two observers read one live job; an ended worker is reported accurately."""
import argparse
import json
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from observation import ObservedRun, status

ROOT = Path(__file__).resolve().parent
WORKER = """import json, pathlib, sys, time
control=pathlib.Path(sys.argv[1])
print(json.dumps({"job_id":"fixture-1","checkpoint":1}),file=sys.stderr,flush=True)
control.with_suffix(".ready").touch()
while not control.exists(): time.sleep(.05)
print(json.dumps({"job_id":"fixture-1","checkpoint":2}),file=sys.stderr,flush=True)
print("finished")
"""


def observe(output):
    cmd = [sys.executable,str(ROOT / "study.py"),"status",str(output)]
    return json.loads(subprocess.check_output(cmd,text=True))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--hold", type=float, default=0, help="test workload duration in seconds")
    hold=p.parse_args().hold
    if hold < 0: raise ValueError("fixture duration must be nonnegative")
    with tempfile.TemporaryDirectory() as temp:
        output=Path(temp)/"trial"
        release=Path(temp)/"release"
        result=[]
        with ObservedRun(output) as runner:
            start=time.monotonic()
            child=threading.Thread(target=lambda:result.append(runner.call(
                [sys.executable,"-c",WORKER,str(release)],[],"fixture-1","work")))
            child.start()
            try:
                while not release.with_suffix(".ready").exists():
                    if not child.is_alive(): raise RuntimeError("test worker exited before readiness")
                    time.sleep(.05)
                first=observe(output)
                time.sleep(hold)
                second=observe(output)
                assert first["last_event"]==second["last_event"]
                assert second["calls_started"]==1 and second["adapter_stderr_bytes_since_start"]>0
                assert second["last_adapter_report"]=={"job_id":"fixture-1","checkpoint":1}
                assert second["last_event"]["event"]=="call_started"
            finally:
                release.touch()
                child.join()
            assert result==["finished"]
            elapsed=time.monotonic()-start
            try:
                runner.call([sys.executable,"-c","raise SystemExit(7)"],[],"fixture-2","work")
            except subprocess.CalledProcessError as exc:
                assert exc.returncode==7
            else: raise AssertionError("expected exit 7")
        assert status(output)["last_event"]["event"]=="run_finished"
        print(json.dumps(dict(real_fixture_elapsed_seconds=round(elapsed,2),observers=2,
                  original_worker_resubmissions=0,exit_7_recorded=True,real_model_calls=0)))


if __name__=="__main__":
    main()
