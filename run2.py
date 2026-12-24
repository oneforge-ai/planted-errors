#!/usr/bin/env python3
"""The agent runs of the second test, in the order of PLAN-2.md. This costs money.

Usage: run2.py <new folder outside of any repository> <last start today, HH:MM>

No parent folder of the new folder may hold a copy of the errors or the
scorers: use a new folder below the one that "mktemp -d" gives.
Each agent works in <new folder>/<number>/work. The name does not say the error.
The suite and run.json go to <new folder>/results/<condition>-<model>-<error>/.
Give these folders to score2.py. The published runs in runs-2/ do not change.

One Ctrl-C stops the open runs, saves what they have, and starts no more run.
A run that gives no cost counts as its full limit for the limit of all runs.
If an agent fails, its cause is in the output, and the exit code is 1.
"""
import json
import os
import shutil
import signal
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, wait
from datetime import datetime, timezone
from pathlib import Path

ROOT = os.path.dirname(os.path.abspath(__file__))
MODELS = ["claude-haiku-5-5", "claude-sonnet-5-6"]
AT_THE_SAME_TIME = 10
LIMIT_ALL = 10.0  # USD
LIMIT_ONE = 0.5   # USD
HOW_TO_REPEAT = ("To repeat them, correct the cause and start run2.py again with a new folder. "
                 "It then repeats all runs, and this costs money.")

lock = threading.Condition()
spent = 0.0
open_runs = 0
stopped = False
agents = set()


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


def complete_rows_of(path):
    rows = []
    with open(path, errors="replace") as f:
        for line in f:
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if isinstance(row, dict):
                rows.append(row)
    return rows


def failed(run):
    return bool(run.get("exit_code") or run.get("is_error") or run.get("result") is None)


def cause_of(last, err):
    with open(err, errors="replace") as f:
        text = (last.get("result") if last.get("is_error") else None) or f.read()
    lines = [line.strip() for line in str(text).splitlines() if line.strip()]
    return lines[-1] if lines else f"no message, the result is {last.get('subtype') or 'absent'}"


def take_a_place(name, last_start):
    global open_runs
    with lock:
        while not stopped and open_runs and spent + LIMIT_ONE * (open_runs + 1) > LIMIT_ALL:
            lock.wait()
        if stopped:
            reason = "the program was stopped"
        elif datetime.now() >= last_start:
            reason = "it is too late"
        elif spent + LIMIT_ONE > LIMIT_ALL:
            reason = "the cost limit is near"
        else:
            open_runs += 1
            return True
    print(f"{name}: not started, {reason}", flush=True)
    return False


def give_the_place_back(cost):
    global spent, open_runs
    with lock:
        spent += cost
        open_runs -= 1
        lock.notify_all()


def start_agent(prompt, model, work, out, err):
    with lock:
        if stopped:
            return None
        agent = subprocess.Popen(
            ["claude", "-p", prompt, "--model", model, "--safe-mode", "--strict-mcp-config",
             "--tools", "Read,Write,Edit,Bash", "--permission-mode", "acceptEdits",
             "--allowedTools", "Bash(python3 -m unittest:*)",
             "--max-budget-usd", str(LIMIT_ONE), "--output-format", "stream-json", "--verbose"],
            cwd=work, stdin=subprocess.DEVNULL, stdout=out, stderr=err, start_new_session=True)
        agents.add(agent)
        return agent


def stop_all_agents(signal_to_send):
    global stopped
    with lock:
        stopped = True
        for agent in agents:
            try:
                os.killpg(agent.pid, signal_to_send)
            except ProcessLookupError:
                pass
        lock.notify_all()


def one_run(folder, last_start, number, condition, model, error):
    name = f"{condition}-{model.split('-')[1]}-{error['id']}"
    if not take_a_place(name, last_start):
        return
    cost_for_the_limit = 0.0
    try:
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
            agent = start_agent(prompt, model, work, out, err)
            if agent is None:
                print(f"{name}: not started, the program was stopped", flush=True)
                return
            cost_for_the_limit = LIMIT_ONE
            exit_code = agent.wait()
            with lock:
                agents.discard(agent)
        rows = complete_rows_of(os.path.join(top, "out.jsonl"))
        last = next((r for r in reversed(rows) if r.get("type") == "result"), {})
        first = next((r for r in rows if r.get("subtype") == "init"), {})
        cost = last.get("total_cost_usd")
        if cost is not None:
            cost_for_the_limit = cost
    finally:
        give_the_place_back(cost_for_the_limit)
    suite = os.path.join(work, "test_suite.py")
    target = os.path.join(folder, "results", name)
    os.makedirs(target)
    if os.path.exists(suite):
        shutil.copy(suite, target)
    run = {
        "condition": condition, "model": model, "error": error["id"],
        "start_utc": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "seconds": round((datetime.now(timezone.utc) - start).total_seconds()),
        "cost_usd": None if cost is None else round(cost, 4), "turns": last.get("num_turns"),
        "result": last.get("subtype"), "is_error": last.get("is_error"), "exit_code": exit_code,
        "denied_calls": len(last.get("permission_denials") or []),
        "claude_code": first.get("claude_code_version"), "session_id": first.get("session_id"),
        "suite": os.path.exists(suite),
        "module_changed": condition == "A" and (not os.path.exists(source) or read(source) != given),
        "last_answer": last.get("result"),
    }
    if failed(run):
        run["cause"] = cause_of(last, os.path.join(top, "err.txt"))
    with open(os.path.join(target, "run.json"), "w") as f:
        json.dump(run, f, indent=1)
        f.write("\n")
    print(f"{name}: {run['result'] or 'no result'}, exit code {exit_code}, suite {run['suite']}, "
          f"{'cost not known' if cost is None else str(run['cost_usd']) + ' USD'}, "
          f"{run['seconds']} s, all runs {spent:.2f} USD", flush=True)
    if failed(run):
        print(f"{name}: failed or stopped, {run['cause']}. See err.txt and out.jsonl in {top}", flush=True)
    return failed(run)


def last_start_today(text):
    try:
        last_start = datetime.combine(datetime.now().date(), datetime.strptime(text, "%H:%M").time())
    except ValueError:
        sys.exit(f"The last start must be a time such as 17:40, and not {text!r}. No run started.")
    if datetime.now() >= last_start:
        sys.exit(f"It is after {last_start:%H:%M} today. No run started.")
    return last_start


def check_the_place(folder):
    if shutil.which("claude") is None:
        sys.exit("The program claude is not in PATH. Install Claude Code first. No run started.")
    for parent in Path(folder).resolve().parents:
        if (parent / "errors").exists() or (parent / "score.py").exists():
            sys.exit(f"{parent} holds the errors or a scorer, and an agent could read them. "
                     "Use a new folder outside of the kit. No run started.")
    if Path(folder).resolve().parent == Path(ROOT).resolve().parent:
        sys.exit(f"{folder} is beside the kit, and an agent could find the errors from there. "
                 "Use a name below a different folder. No run started.")
    if os.path.lexists(folder):
        sys.exit(f"{folder} exists. Give the name of a new folder. No run started.")


def interrupt_at_the_end_of_the_terminal():
    for number in (signal.SIGTERM, signal.SIGHUP):
        if signal.getsignal(number) != signal.SIG_IGN:
            signal.signal(number, signal.default_int_handler)


def main(folder, last_start_text):
    last_start = last_start_today(last_start_text)
    folder = os.path.abspath(folder)
    check_the_place(folder)
    results = os.path.join(folder, "results")
    os.makedirs(results)
    interrupt_at_the_end_of_the_terminal()
    pool = ThreadPoolExecutor(AT_THE_SAME_TIME)
    jobs = []
    try:
        for i, run in enumerate(plan()):
            jobs.append(pool.submit(one_run, folder, last_start, i + 1, *run))
        wait(jobs)
    except KeyboardInterrupt:
        stop_all_agents(signal.SIGINT)
        print("Stopped: no more run starts. The open runs get a stop signal, and their results "
              "are saved. A second Ctrl-C kills them.", flush=True)
        try:
            pool.shutdown(cancel_futures=True)
        except KeyboardInterrupt:
            stop_all_agents(signal.SIGKILL)
    pool.shutdown(cancel_futures=True)
    failures = [job.exception() for job in jobs if not job.cancelled() and job.exception()]
    failed_runs = sum(bool(job.result()) for job in jobs if not job.cancelled() and not job.exception())
    for failure in failures:
        print(f"a run stopped with {failure!r}", flush=True)
    print(f"{len(os.listdir(results))} of {len(plan())} runs have a result in {results}", flush=True)
    if failed_runs:
        print(f"{failed_runs} of them failed or stopped, and score2.py --table counts them in no row. "
              + HOW_TO_REPEAT, flush=True)
    if stopped:
        sys.exit(130)
    if failures or failed_runs:
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
