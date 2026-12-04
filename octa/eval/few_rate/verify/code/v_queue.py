"""The checker's queue: a few cells trained again, ONE at a time on the whole machine. It loads no PyTorch itself.

    setsid nohup PY -I -B code/v_queue.py >> logs/queue.out 2>&1 < /dev/null &

In the manner of the first test's queue (eval/few_dev/code/fd_queue.py), whose rules it keeps:
  - a job is one process, started with `nice -n 5`, one thread;
  - it is started only when no other process on the machine has PyTorch loaded (libtorch in /proc/<pid>/maps:
    fd_machine.other_torch_processes, the first test's file unchanged); otherwise the queue waits;
  - 5 s and 10 s after a start the queue looks again: if another process with PyTorch is there, it ends its own
    child (nothing has been written by then), waits a random 2 to 8 s and starts the job again;
  - a job whose result file is there is not run again; a file STOP in verify/ ends the queue after the running job;
  - when it leads a session of its own (setsid) it writes -5 into /proc/self/autogroup, as the queues before it;
  - never two copies (logs/queue.lock).
  - ONE JOB PER GAP: after a job the queue pauses 12 s before it looks again, so that a queue that waited goes first
    (added after the first three jobs, which had run in a row while another queue waited).
Its own: the jobs are read from verify/queue_jobs.json before every start (a list of {"mode": "own" | "theirs",
"variant", "test", "k", "draw", "init"}), and the queue ENDS when a job's result is not identical to the builder's
record, so that no further slot of the machine is used before the checker has looked.
"""
from __future__ import annotations

import json
import os
import random
import signal
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402
import fd_machine  # noqa: E402

VERIFY = fd_paths.REAL_ROOT
LOGS = VERIFY / "logs"
OUT = VERIFY / "out"
JOBS_FILE = VERIFY / "queue_jobs.json"
QUEUE_LOCK = LOGS / "queue.lock"
STOP = VERIFY / "STOP"
SCRIPT = {"own": fd_paths.HERE / "v_retrain.py", "theirs": fd_paths.HERE / "v_their_cell.py"}
POLL_S = 1.0
COURTESY_S = 12.0  # after a job of this queue: a queue that waited (it looks every 3 s and needs some seconds until its PyTorch shows) goes first
CHILD: dict = {"proc": None}


def say(msg: str) -> None:
    line = f"{fd_machine.utc()} {msg}"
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


def wait_free(what: str) -> tuple[bool, float]:
    t0 = time.time()
    said = False
    while True:
        others = fd_machine.other_torch_processes(ignore_children_of=os.getpid())
        if not others:
            waited = time.time() - t0
            if said:
                say(f"waited {waited:.0f} s before {what}; load average now {fd_machine.load1():.2f}")
            return True, waited
        if not said:
            say(f"waiting before {what}: another process has PyTorch loaded: {[(p, c[-110:]) for p, c in others]}")
            said = True
        if STOP.exists():
            return False, time.time() - t0
        time.sleep(POLL_S)


def run(job: dict, env: dict) -> dict:
    cmd = ["nice", "-n", "5", str(fd_paths.PY), "-I", "-B", str(SCRIPT[job["mode"]]), "--variant", job["variant"], "--test", job["test"], "--k", str(job["k"]),
           "--draw", str(job["draw"]), "--init", job["init"], "--out", str(out_path(job))]
    log_path = LOGS / "jobs" / f"{job_id(job)}.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "a") as log:
        log.write(f"\n==== started {fd_machine.utc()} UTC, load average {fd_machine.load1():.2f} ====\n")
        log.flush()
        t0 = time.time()
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env, cwd=str(VERIFY))
        CHILD["proc"] = proc
        beside: dict[int, str] = {}
        yielded: list = []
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
            time.sleep(1.0)
        CHILD["proc"] = None
        code = os.waitstatus_to_exitcode(status)
        log.write(f"==== ended {fd_machine.utc()} UTC, exit {code}" + (f"; ENDED BY THE QUEUE in its first seconds: another process with PyTorch had started at the same moment: {yielded}" if yielded else "") + " ====\n")
    return {"wall_s": round(time.time() - t0, 1), "cpu_s": round(usage.ru_utime + usage.ru_stime, 1), "peak_rss_mb": round(usage.ru_maxrss / 1024.0, 1), "exit": code,
            "gave_way": bool(yielded), "gave_way_to": [f"{p}: {c[-110:]}" for p, c in yielded], "other_pytorch_processes_seen_beside_it": [f"{k}: {v}" for k, v in sorted(beside.items())]}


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
    say(f"checker's queue started (pid {os.getpid()}): {len(pending())} jobs to run; load average {fd_machine.load1():.2f}")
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
    waited_total, gave_way, done, busy = 0.0, 0, 0, 0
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
        # (07:23 UTC, 4 December: the random delay before a start, tried from 07:08 to 07:23, is taken out again. The other queue's next job shows its PyTorch
        # within a second, so a delayed start only lost the gap; and a start timed to land just after the other queue's would be a race, not waiting.
        # This queue now does what the first test's queue does: it starts when it sees the machine free and gives way if another process shows up.)
        say(f"start  {job_id(job)}; load average {fd_machine.load1():.2f}")
        got = run(job, env)
        with open(LOGS / "queue_jobs.jsonl", "a") as f:
            f.write(json.dumps({"id": job_id(job), "ended": fd_machine.utc(), **got}) + "\n")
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
        say(f"{'done  ' if ok else 'FAILED'} {job_id(job)}: wall {got['wall_s']:.0f} s, cpu {got['cpu_s']:.0f} s, peak {got['peak_rss_mb']:.0f} MB, exit {got['exit']}; identical to the builder's record: {identical}"
            + (f"; OTHER PYTORCH PROCESSES SEEN BESIDE IT: {got['other_pytorch_processes_seen_beside_it']}" if got["other_pytorch_processes_seen_beside_it"] else ""))
        done += 1
        if not ok:
            why = f"the job {job_id(job)} failed (exit {got['exit']}): see logs/jobs/"
            break
        if identical is not True:
            why = f"the result of {job_id(job)} is NOT identical to the builder's record: the checker looks before another slot is used"
            break
        if pending():  # ONE JOB PER GAP (added 07:02 UTC, 4 December): another queue that waits looks every 3 s; give it time to start before this queue looks again
            say(f"pause of {COURTESY_S:.0f} s so that a queue that waited can take its turn")
            time.sleep(COURTESY_S)
    say(f"checker's queue ended ({why}): {done} jobs run, gave way {gave_way} times, waited {waited_total / 60.0:.1f} min for the machine in all; {len(pending())} jobs without a result")
    QUEUE_LOCK.unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
