#!/usr/bin/env python3
"""The agent runs of the second test, in the order of PLAN-2.md. This costs money.

Usage: run2.py <new folder outside of any repository> <last start, HH:MM>

No parent folder of the new folder may hold a copy of the errors or the
scorers: use a new folder below the one that "mktemp -d" gives.
Each agent works in <folder>/<number>/work. The name does not say the error.
The suite and run.json go to runs-2/<condition>-<model>-<error>/.
"""
import json
import os
import shutil
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.abspath(__file__))
MODELS = ["claude-haiku-5-5", "claude-sonnet-5-6"]
AT_THE_SAME_TIME = 10
LIMIT_ALL = 10.0  # USD
LIMIT_ONE = 0.5   # USD

lock = threading.Condition()
spent = 0.0
open_runs = 0


def plan():
    """Give (condition, model, error) for each run, in the order of the plan."""
    with open(os.path.join(ROOT, "errors", "errors.json")) as f:
        errors = json.load(f)
    with open(os.path.join(ROOT, "errors", "counts.json")) as f:
        counts = json.load(f)
    return [(condition, model, error) for condition in "AB" for model in MODELS
            for error in errors if counts[error["id"]]["counts"]]


def read(path):
    with open(path) as f:
        return f.read()


def one_run(folder, number, condition, model, error):
    """Prepare the folder, run the agent, and save the suite."""
    global spent, open_runs
    name = f"{condition}-{model.split('-')[1]}-{error['id']}"
    with lock:
        # Wait while the open runs could still use the rest of the money.
        while open_runs and spent + LIMIT_ONE * (open_runs + 1) > LIMIT_ALL:
            lock.wait()
        if datetime.now().strftime("%H:%M") >= sys.argv[2]:
            print(f"{name}: not started, it is too late", flush=True)
            return
        if spent + LIMIT_ONE > LIMIT_ALL:
            print(f"{name}: not started, the cost limit is near", flush=True)
            return
        open_runs += 1
    module = error["module"]
    top = os.path.join(folder, f"{number:02}")
    work = os.path.join(top, "work")
    os.makedirs(work)
    shutil.copy(os.path.join(ROOT, "short", module + ".md"), os.path.join(work, "DESCRIPTION.md"))
    source = os.path.join(work, module + ".py")
    if condition == "A":
        shutil.copy(os.path.join(ROOT, "code", module + ".py"), source)
        subprocess.run(["git", "apply", os.path.join(ROOT, "errors", error["id"] + ".patch")],
                       cwd=work, check=True, env=dict(os.environ, GIT_CEILING_DIRECTORIES=top))
        given = read(source)
    prompt = read(os.path.join(ROOT, f"PROMPT-2{condition}.txt")).replace("MODULE", module)
    start = datetime.now(timezone.utc)
    with open(os.path.join(top, "out.jsonl"), "w") as out, open(os.path.join(top, "err.txt"), "w") as err:
        subprocess.run(
            ["claude", "-p", prompt, "--model", model, "--safe-mode", "--strict-mcp-config",
             "--tools", "Read,Write,Edit,Bash", "--permission-mode", "acceptEdits",
             "--allowedTools", "Bash(python3 -m unittest:*)",
             "--max-budget-usd", str(LIMIT_ONE), "--output-format", "stream-json", "--verbose"],
            cwd=work, stdin=subprocess.DEVNULL, stdout=out, stderr=err)
    rows = [json.loads(line) for line in read(os.path.join(top, "out.jsonl")).splitlines() if line.strip()]
    last = next((r for r in reversed(rows) if r.get("type") == "result"), {})
    first = next((r for r in rows if r.get("subtype") == "init"), {})
    cost = last.get("total_cost_usd") or 0.0
    with lock:
        spent += cost
        open_runs -= 1
        lock.notify_all()
    suite = os.path.join(work, "test_suite.py")
    target = os.path.join(ROOT, "runs-2", name)
    os.makedirs(target)
    if os.path.exists(suite):
        shutil.copy(suite, target)
    run = {
        "condition": condition, "model": model, "error": error["id"],
        "start_utc": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "seconds": round((datetime.now(timezone.utc) - start).total_seconds()),
        "cost_usd": round(cost, 4), "turns": last.get("num_turns"),
        "result": last.get("subtype"), "is_error": last.get("is_error"),
        "denied_calls": len(last.get("permission_denials") or []),
        "claude_code": first.get("claude_code_version"), "session_id": first.get("session_id"),
        "suite": os.path.exists(suite),
        "module_changed": condition == "A" and (not os.path.exists(source) or read(source) != given),
        "last_answer": last.get("result"),
    }
    with open(os.path.join(target, "run.json"), "w") as f:
        json.dump(run, f, indent=1)
        f.write("\n")
    print(f"{name}: {run['result']}, suite {run['suite']}, {run['cost_usd']} USD, "
          f"{run['seconds']} s, all runs {spent:.2f} USD", flush=True)


def main():
    folder = os.path.abspath(sys.argv[1])
    os.makedirs(folder)
    with ThreadPoolExecutor(AT_THE_SAME_TIME) as pool:
        jobs = [pool.submit(one_run, folder, i + 1, *run) for i, run in enumerate(plan())]
    for job in jobs:
        if job.exception():
            print(f"a run stopped with {job.exception()!r}", flush=True)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main()
