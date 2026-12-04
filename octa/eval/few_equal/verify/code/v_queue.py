"""The checker's queue: a few cells trained again, ONE training at a time on the whole machine. Loads no PyTorch itself.

    setsid nohup PY -I -B code/v_queue.py >> logs/queue.out 2>&1 < /dev/null &

In the manner of the colleague's queue (build/code/fd_queue.py) and of the queues before it:
  - a job is one process, `nice -n 5`, one thread, at most 6 GB of address space and 600 s;
  - it is started only when no other process on the machine has PyTorch loaded (libtorch in /proc/<pid>/maps:
    fd_machine.other_torch_processes, the first test's file); otherwise the queue waits;
  - 5 s and 10 s after a start the queue looks again: if another process with PyTorch is there it ends its own child
    (nothing has been written by then), waits a random 2 to 8 s and starts the job again;
  - TURNS: after each job of this queue the next turn is another queue's, if one is on the machine: this queue waits
    until another process has PyTorch loaded (at most 40 s) before it looks for a free machine again. The other
    queue of today (eval/draws/build/code/dr_queue.py) knows this one by its file name (it ends in queue.py) and
    waits up to 30 s after each of its jobs for a job of this queue: one job of theirs, one of mine;
  - a job whose result file is there is not run again; a file STOP in verify/ ends the queue after its running job;
  - the queue ENDS when a result is not identical to the colleague's record, so that no further turn is taken
    before the checker has looked; it ends when its list is done (an idle queue would cost the other one 30 s a job).
Jobs: verify/queue_jobs.json, a list of {"mode": "own" | "theirs", "variant", "test", "k", "draw", "init"}.
"""
from __future__ import annotations

import json
import os
import random
import resource
import signal
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import v_common as vc  # noqa: E402

sys.path.insert(0, str(vc.THEIRS))
import fd_paths  # noqa: E402
import fd_machine  # noqa: E402

LOGS, OUT = vc.LOGS, vc.OUT
JOBS_FILE = vc.VERIFY / "queue_jobs.json"
QUEUE_LOCK = LOGS / "queue.lock"
STOP = vc.VERIFY / "STOP"
SCRIPT = {"own": HERE / "v_retrain.py", "theirs": HERE / "v_their_cell.py", "zero": HERE / "v_zero.py"}  # "zero" added 15:02 UTC: readings of the saved networks and planted refusals, one job, no training
TURN_WAIT_S = 40.0
CHILD: dict = {"proc": None}


def say(msg: str) -> None:
    line = f"{vc.utc()} {msg}"
    print(line, flush=True)
    LOGS.mkdir(parents=True, exist_ok=True)
    with open(LOGS / "queue.log", "a") as f:
        f.write(line + "\n")


def job_id(job: dict) -> str:
    return f"{job['mode']}__{job['variant']}__{job['test']}__k{job['k']}__d{job['draw']}__{job['init']}"


def out_path(job: dict) -> Path:
    return OUT / f"retrain__{job_id(job)}.json"


def pending() -> list[dict]:
    jobs = json.loads(JOBS_FILE.read_text()) if JOBS_FILE.exists() else []
    return [j for j in jobs if not out_path(j).exists()]


def other_queues() -> list[str]:
    """Python processes whose own script is another queue (a name that ends in queue.py, or fe_turns.py)."""
    found = []
    for p in Path("/proc").iterdir():
        if not p.name.isdigit() or int(p.name) == os.getpid():
            continue
        try:
            argv = [a for a in (p / "cmdline").read_bytes().decode(errors="replace").split("\0") if a]
        except OSError:
            continue
        if not argv or not Path(argv[0]).name.startswith("python"):
            continue
        script = next((a for a in argv[1:] if not a.startswith("-")), None)
        if script and (Path(script).name.endswith("queue.py") or Path(script).name == "fe_turns.py") and "--dry-run" not in argv:
            found.append(f"{p.name}: {' '.join(argv)[-90:]}")
    return found


def wait_free(what: str) -> tuple[bool, float]:
    t0, said = time.time(), False
    while True:
        others = fd_machine.other_torch_processes(ignore_children_of=os.getpid())
        if not others:
            waited = time.time() - t0
            if said:
                say(f"waited {waited:.0f} s before {what}; load average now {fd_machine.load1():.2f}")
            return True, waited
        if not said:
            say(f"waiting before {what}: another process has PyTorch loaded: {[(p, c[-100:]) for p, c in others]}")
            said = True
        if STOP.exists():
            return False, time.time() - t0
        time.sleep(1.0)


def give_turn() -> float:
    if not other_queues():
        return 0.0
    t0 = time.time()
    while time.time() - t0 < TURN_WAIT_S:
        if fd_machine.other_torch_processes(ignore_children_of=os.getpid()):
            return time.time() - t0
        time.sleep(0.5)
    say(f"another queue is on the machine ({other_queues()}) but started no job within {TURN_WAIT_S:.0f} s of the end of mine; this queue goes on")
    return time.time() - t0


def limits() -> None:
    resource.setrlimit(resource.RLIMIT_AS, (6_000_000 * 1024, 6_000_000 * 1024))


def run(job: dict, env: dict) -> dict:
    cmd = ["nice", "-n", "5", str(vc.PY), "-I", "-B", str(SCRIPT[job["mode"]]), "--variant", job["variant"], "--test", job["test"], "--k", str(job["k"]),
           "--draw", str(job["draw"]), "--init", job["init"], "--out", str(out_path(job))]
    log_path = LOGS / "jobs" / f"{job_id(job)}.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "a") as log:
        log.write(f"\n==== started {vc.utc()} UTC, load average {fd_machine.load1():.2f} ====\n")
        log.flush()
        t0 = time.time()
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env, cwd=str(vc.VERIFY), preexec_fn=limits)
        CHILD["proc"] = proc
        beside: dict[int, str] = {}
        yielded: list = []
        timed_out = False
        n = 0
        while True:
            pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid != 0:
                break
            n += 1
            if n % 5 == 0:
                others = [(p, c) for p, c in fd_machine.other_torch_processes(ignore_children_of=os.getpid()) if p != proc.pid]
                if n in (5, 10) and others:
                    yielded = others
                    proc.terminate()
                    pid, status, usage = os.wait4(proc.pid, 0)
                    break
                for opid, ocmd in others:
                    beside.setdefault(opid, ocmd[-110:])
            if time.time() - t0 > 600.0:
                timed_out = True
                proc.kill()
                pid, status, usage = os.wait4(proc.pid, 0)
                break
            time.sleep(1.0)
        CHILD["proc"] = None
        code = os.waitstatus_to_exitcode(status)
        log.write(f"==== ended {vc.utc()} UTC, exit {code}" + (f"; ENDED BY THE QUEUE in its first seconds: another process with PyTorch had started at the same moment: {yielded}" if yielded else "")
                  + ("; ENDED AFTER 600 s" if timed_out else "") + " ====\n")
    return {"wall_s": round(time.time() - t0, 1), "cpu_s": round(usage.ru_utime + usage.ru_stime, 1), "peak_rss_mb": round(usage.ru_maxrss / 1024.0, 1), "exit": code,
            "gave_way": bool(yielded), "gave_way_to": [f"{p}: {c[-110:]}" for p, c in yielded], "timed_out": timed_out,
            "other_pytorch_processes_seen_beside_it": [f"{k}: {v}" for k, v in sorted(beside.items())]}


def main() -> int:
    LOGS.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    if QUEUE_LOCK.exists():
        try:
            pid = int(QUEUE_LOCK.read_text().strip())
            if Path(f"/proc/{pid}").exists() and "v_queue.py" in Path(f"/proc/{pid}/cmdline").read_bytes().decode(errors="replace"):
                print(f"another copy of the checker's queue is running (pid {pid}); not started")
                return 2
        except (OSError, ValueError):
            pass
    QUEUE_LOCK.write_text(str(os.getpid()))
    env = dict(os.environ, **fd_paths.THREAD_ENV, PYTHONDONTWRITEBYTECODE="1")
    env.pop("FEW_EQUAL_ROOT", None)
    say(f"checker's queue started (pid {os.getpid()}): {len(pending())} jobs to run; load average {fd_machine.load1():.2f}; other queues: {other_queues()}")
    try:
        if os.getsid(0) == os.getpid():
            Path("/proc/self/autogroup").write_text("-5")
            say(f"scheduling group of this queue: {Path('/proc/self/autogroup').read_text().strip()}")
        else:
            say("the queue does not lead a session of its own: the weight of its scheduling group is left as it is")
    except OSError as exc:
        say(f"the weight of the scheduling group could not be set ({exc}); the queue goes on")

    def stop(signum, frame) -> None:  # noqa: ANN001
        proc = CHILD["proc"]
        say(f"signal {signum}: the queue stops" + ("; the running job is ended" if proc else ""))
        if proc is not None:
            try:
                proc.terminate()
            except OSError:
                pass
        QUEUE_LOCK.unlink(missing_ok=True)
        sys.exit(1)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    waited_total, gave_way, done, busy, job_s = 0.0, 0, 0, 0, 0.0
    why = "every job has its result"
    while True:
        todo = pending()
        if not todo:
            break
        if STOP.exists():
            why = "the file STOP lies there"
            break
        job = todo[0]
        free, waited = wait_free(job_id(job))
        waited_total += waited
        if not free:
            continue
        say(f"start  {job_id(job)}; load average {fd_machine.load1():.2f}")
        got = run(job, env)
        job_s += got["wall_s"]
        with open(LOGS / "queue_jobs.jsonl", "a") as f:
            f.write(json.dumps({"id": job_id(job), "ended": vc.utc(), **got}) + "\n")
        if got["gave_way"]:
            gave_way += 1
            pause = random.uniform(2.0, 8.0)
            say(f"gave way: {job_id(job)} was ended in its first seconds because another process with PyTorch had started at the same moment ({got['gave_way_to']}); again in {pause:.0f} s or later")
            time.sleep(pause)
            continue
        if got["exit"] == 75 and busy < 5:
            busy += 1
            say(f"not run {job_id(job)}: the machine or the lock was not free in time (try {busy} of 5)")
            time.sleep(10.0)
            continue
        busy = 0
        ok = got["exit"] == 0 and out_path(job).exists()
        identical = None
        if ok:
            res = json.loads(out_path(job).read_text())
            identical = res.get("identical", (res.get("against_the_record") or {}).get("identical"))
        say(f"{'done  ' if ok else 'FAILED'} {job_id(job)}: wall {got['wall_s']:.0f} s, cpu {got['cpu_s']:.0f} s, peak {got['peak_rss_mb']:.0f} MB, exit {got['exit']}; identical to the colleague's record: {identical}"
            + (f"; OTHER PYTORCH PROCESSES SEEN BESIDE IT: {got['other_pytorch_processes_seen_beside_it']}" if got["other_pytorch_processes_seen_beside_it"] else ""))
        done += 1
        if not ok:
            why = f"the job {job_id(job)} failed (exit {got['exit']}): see logs/jobs/"
            break
        if identical is not True:
            why = f"the result of {job_id(job)} is NOT identical to the colleague's record: the checker looks before another turn is taken"
            break
        turn = give_turn()
        if turn:
            say(f"turn   another queue started its job {turn:.0f} s after the end of mine")
    say(f"checker's queue ended ({why}): {done} jobs run in {job_s / 60.0:.1f} min of jobs, gave way {gave_way} times, waited {waited_total / 60.0:.1f} min for the machine in all; "
        f"{len(pending())} jobs without a result")
    QUEUE_LOCK.unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
