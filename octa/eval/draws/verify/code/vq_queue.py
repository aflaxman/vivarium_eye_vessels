"""The queue of the CHECK of the experiment on draws: resumable, ONE job at a time. It loads no PyTorch itself.

    setsid nohup PY -I -B code/vq_queue.py >> logs/queue.out 2>&1 < /dev/null &

Written by the checker. The rules of the machine are those of the builder's queue (eval/draws/build/code/dr_queue.py),
whose functions script_of(), is_priority(), is_other_queue(), python_processes() are copied here unchanged:
  - a queue with priority is a Python process whose OWN SCRIPT is fd_queue.py; while one is alive nothing is started;
  - a job is started only when no other process on the machine has PyTorch loaded (libtorch in /proc/<pid>/maps);
  - 5 s and 10 s after every start the queue looks again; if another process with PyTorch is there it ends its own
    child, waits a random few seconds and starts the job again;
  - after each job the turn is given back: if another queue is on the machine (a Python process whose script name ends
    in queue.py, or fe_turns.py) this queue waits up to 30 s for another process to load PyTorch before it looks again;
  - every job runs at nice 5 with one thread, limited to 6 GB of address space and to its time limit;
  - a job whose result file is there is not run again;
  - a file STOP in the folder ends the queue after the running job, a file PAUSE holds it.
What differs from the builder's queue: the jobs come from work/jobs.json (read again before every job, so that jobs can
be added while it runs); "another process" leaves out every descendant of this queue (a job that runs under strace is a
grandchild); the weight of the scheduling group is NOT changed (the task asks for nice 5, nothing more); a budget of
minutes of jobs of its own (work/jobs.json: budget_minutes): before a job the queue adds its planned seconds to the
wall seconds of the jobs run so far, and ends if the sum is over the budget.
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

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fd_paths  # noqa: E402
import fd_machine  # noqa: E402

ROOT = fd_paths.REAL_ROOT  # eval/draws/verify
LOGS = ROOT / "logs"
JOBS = ROOT / "work" / "jobs.json"
PRIORITY_SCRIPT = "fd_queue.py"
TURN_SCRIPTS = ("fe_turns.py",)
TURN_WAIT_S = 30.0
LOOK_S = 1.0
AS_LIMIT_BYTES = 6_000_000 * 1024
EXIT_BUSY = 75
CHILD: dict = {"proc": None}


def say(msg: str) -> None:
    line = f"{fd_machine.utc()} {msg}"
    print(line, flush=True)
    LOGS.mkdir(parents=True, exist_ok=True)
    with open(LOGS / "queue.log", "a") as f:
        f.write(line + "\n")


def jsonl(line: dict) -> None:
    with open(LOGS / "queue_jobs.jsonl", "a") as f:
        f.write(json.dumps(line) + "\n")


def script_of(argv: list[str]) -> str | None:
    if not argv or not Path(argv[0]).name.startswith("python"):
        return None
    i = 1
    while i < len(argv):
        a = argv[i]
        if a in ("-c", "-m"):
            return None
        if a in ("-W", "-X"):
            i += 2
            continue
        if a.startswith("-") and a != "-":
            i += 1
            continue
        return Path(a).name
    return None


def is_priority(argv: list[str]) -> bool:
    return script_of(argv) == PRIORITY_SCRIPT and "--dry-run" not in argv


def is_other_queue(argv: list[str]) -> bool:
    s = script_of(argv)
    return s is not None and (s.endswith("queue.py") or s in TURN_SCRIPTS) and "--dry-run" not in argv


def python_processes() -> list[tuple[int, list[str]]]:
    out = []
    me = os.getpid()
    for p in Path("/proc").iterdir():
        if not p.name.isdigit() or int(p.name) == me:
            continue
        try:
            argv = [a for a in (p / "cmdline").read_bytes().decode(errors="replace").split("\0") if a]
        except OSError:
            continue
        if argv:
            out.append((int(p.name), argv))
    return out


def priority_queues() -> list[tuple[int, str]]:
    return sorted((pid, " ".join(argv)[-110:]) for pid, argv in python_processes() if is_priority(argv))


def other_queues() -> list[tuple[int, str]]:
    return sorted((pid, " ".join(argv)[-110:]) for pid, argv in python_processes() if is_other_queue(argv))


def _parent(pid: int) -> int:
    return int(Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[1])


def is_mine(pid: int) -> bool:
    """Is the process a descendant of this queue?"""
    me = os.getpid()
    try:
        for _ in range(64):
            if pid == me:
                return True
            if pid <= 1:
                return False
            pid = _parent(pid)
    except (OSError, ValueError, IndexError):
        return False
    return False


def other_torch() -> list[tuple[int, str]]:
    """Every process with PyTorch loaded that is no descendant of this queue."""
    return [(p, c) for p, c in fd_machine.other_torch_processes() if not is_mine(p)]


def wait_for_the_machine(what: str, stop_file: Path, pause_file: Path) -> tuple[bool, float]:
    t0, said = time.time(), None
    while True:
        first = priority_queues()
        second = [] if first else other_torch()
        reason = (f"a queue with priority is alive: {first}" if first else f"another process has PyTorch loaded: {second}" if second
                  else "the file PAUSE" if pause_file.exists() else None)
        if reason is None:
            waited = time.time() - t0
            if said is not None:
                say(f"waited {waited:.0f} s before {what}; load average now {fd_machine.load1():.2f}")
            return True, waited
        kind = reason.split(":")[0]
        if kind != said:
            say(f"waiting before {what}: {reason}")
            said = kind
        if stop_file.exists():
            return False, time.time() - t0
        time.sleep(LOOK_S)


def give_turn() -> float:
    if priority_queues() or not other_queues():
        return 0.0
    t0 = time.time()
    while time.time() - t0 < TURN_WAIT_S:
        if priority_queues() or other_torch():
            return time.time() - t0
        time.sleep(0.5)
    say(f"another queue is on the machine ({other_queues()}) but started no job within {TURN_WAIT_S:.0f} s of the end of mine; this queue goes on")
    return time.time() - t0


def _limits() -> None:
    resource.setrlimit(resource.RLIMIT_AS, (AS_LIMIT_BYTES, AS_LIMIT_BYTES))


def run(cmd: list[str], log_path: Path, env: dict, timeout_s: float) -> dict:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "a") as log:
        log.write(f"\n==== started {fd_machine.utc()} UTC, load average {fd_machine.load1():.2f} ====\n")
        log.flush()
        t0 = time.time()
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env, cwd=str(ROOT), preexec_fn=_limits, start_new_session=False)
        CHILD["proc"] = proc
        peak = fd_machine.load1()
        beside: dict[int, str] = {}
        yielded: list = []
        timed_out = False
        n = 0
        while True:
            pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid != 0:
                break
            peak = max(peak, fd_machine.load1())
            n += 1
            if n % 5 == 0:
                others = other_torch()
                if n in (5, 10) and others:
                    yielded = others
                    proc.terminate()
                    pid, status, usage = os.wait4(proc.pid, 0)
                    break
                for opid, ocmd in others:
                    beside.setdefault(opid, ocmd)
            if time.time() - t0 > timeout_s:
                timed_out = True
                proc.terminate()
                pid, status, usage = os.wait4(proc.pid, 0)
                break
            time.sleep(1.0)
        CHILD["proc"] = None
        code = os.waitstatus_to_exitcode(status)
        log.write(f"==== ended {fd_machine.utc()} UTC, exit {code}"
                  + (f"; ENDED BY THE QUEUE in its first seconds, because another process with PyTorch had started at the same moment: {yielded}" if yielded else "")
                  + (f"; ENDED BY THE QUEUE after {timeout_s:.0f} s" if timed_out else "") + " ====\n")
    return {"wall_s": round(time.time() - t0, 1), "cpu_user_s": round(usage.ru_utime, 1), "cpu_sys_s": round(usage.ru_stime, 1),
            "peak_rss_mb": round(usage.ru_maxrss / 1024.0, 1), "peak_load_seen": round(peak, 2), "exit": code, "gave_way": bool(yielded), "timed_out": timed_out,
            "other_pytorch_processes_seen_beside_it": [f"{k}: {v}" for k, v in sorted(beside.items())]}


def spent_seconds() -> float:
    path = LOGS / "queue_jobs.jsonl"
    total = 0.0
    if path.exists():
        for line in path.read_text().splitlines():
            total += float(json.loads(line).get("wall_s", 0.0))
    return total


def load_jobs() -> dict:
    doc = json.loads(JOBS.read_text())
    for job in doc["jobs"]:
        job["cmd"] = [c.replace("{PY}", str(fd_paths.PY)).replace("{ROOT}", str(ROOT)) for c in job["cmd"]]
        job["done"] = [str(ROOT / d) for d in job["done"]]
    return doc


def is_done(job: dict) -> bool:
    return all(Path(d).exists() for d in job["done"])


def main() -> int:
    lock = LOGS / "queue.lock"
    LOGS.mkdir(parents=True, exist_ok=True)
    if lock.exists():
        try:
            pid = int(lock.read_text().strip())
            argv = [a for a in Path(f"/proc/{pid}/cmdline").read_bytes().decode(errors="replace").split("\0") if a]
            if script_of(argv) == Path(__file__).name:
                print(f"another copy of the queue is running (pid {pid}); not started")
                return 2
        except (OSError, ValueError):
            pass
    lock.write_text(str(os.getpid()))
    env = dict(os.environ, **fd_paths.THREAD_ENV, PYTHONDONTWRITEBYTECODE="1")
    doc = load_jobs()
    say(f"queue of the check started (pid {os.getpid()}): {len(doc['jobs'])} jobs in the list, {sum(is_done(j) for j in doc['jobs'])} done; "
        f"budget {doc['budget_minutes']} min of jobs, {spent_seconds() / 60.0:.1f} spent; load average {fd_machine.load1():.2f}")

    def stop(signum, frame) -> None:  # noqa: ANN001
        proc = CHILD["proc"]
        say(f"signal {signum}: the queue stops" + ("; the running job is ended" if proc else ""))
        if proc is not None:
            try:
                proc.terminate()
            except OSError:
                pass
        lock.unlink(missing_ok=True)
        sys.exit(1)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    stop_file, pause_file = ROOT / "STOP", ROOT / "PAUSE"
    failed: dict[str, int] = {}
    busy: dict[str, int] = {}
    ran = 0
    waited_total = 0.0
    why = "every job of the list has its result"
    t_queue = time.time()
    while True:
        if stop_file.exists():
            why = "the file STOP lies there"
            break
        doc = load_jobs()
        pending = [j for j in doc["jobs"] if not is_done(j) and failed.get(j["id"], 0) < 2]
        if not pending:
            if any(not is_done(j) for j in doc["jobs"]):
                why = f"jobs that failed twice are left: {[j['id'] for j in doc['jobs'] if not is_done(j)]}"
            break
        job = pending[0]
        spent = spent_seconds()
        if spent + job["planned_s"] > 60.0 * doc["budget_minutes"]:
            why = f"THE BUDGET: {spent / 60.0:.1f} min of jobs so far, {job['id']} is planned at {job['planned_s']} s, the budget is {doc['budget_minutes']} min"
            break
        free, waited = wait_for_the_machine(job["id"], stop_file, pause_file)
        waited_total += waited
        if not free:
            continue
        load = fd_machine.load1()
        say(f"start  {job['id']}; load average {load:.2f}")
        got = run(["nice", "-n", "5", *job["cmd"]], LOGS / "jobs" / f"{job['id']}.log", env, float(job.get("timeout_s", 600)))
        line = {"id": job["id"], "kind": job["kind"], "ended": fd_machine.utc(), "load_at_start": round(load, 2), **got}
        if got["gave_way"]:
            jsonl({**line, "kind": "gave_way"})
            pause = random.uniform(2.0, 8.0)
            say(f"gave way: {job['id']} was ended in its first seconds because another process with PyTorch had started at the same moment; trying again in {pause:.0f} s or later")
            time.sleep(pause)
            continue
        if got["exit"] == EXIT_BUSY and busy.get(job["id"], 0) < 5:
            busy[job["id"]] = busy.get(job["id"], 0) + 1
            jsonl({**line, "kind": "busy"})
            say(f"not run {job['id']}: the machine or the lock was not free in time (try {busy[job['id']]} of 5)")
            time.sleep(10.0)
            continue
        done = is_done(job)
        ok = got["exit"] == 0 and done
        jsonl({**line, "result_written": done, "ok": ok})
        say(f"{'done  ' if ok else 'FAILED'} {job['id']}: wall {got['wall_s']:.0f} s, cpu {got['cpu_user_s'] + got['cpu_sys_s']:.0f} s, peak {got['peak_rss_mb']:.0f} MB, "
            f"peak load seen {got['peak_load_seen']:.2f}, exit {got['exit']}, {'result written' if done else 'RESULT MISSING'}"
            + ("; ENDED AFTER ITS TIME LIMIT" if got["timed_out"] else "")
            + (f"; OTHER PYTORCH PROCESSES SEEN BESIDE IT: {got['other_pytorch_processes_seen_beside_it']}" if got["other_pytorch_processes_seen_beside_it"] else ""))
        ran += 1
        if not ok:
            failed[job["id"]] = failed.get(job["id"], 0) + 1
        turn = give_turn()
        if turn:
            say(f"turn   waited {turn:.0f} s after the end of mine for another queue's job")
    say(f"queue of the check ended ({why}): {ran} jobs run in this call in {(time.time() - t_queue) / 60.0:.1f} min; waited {waited_total / 60.0:.1f} min for the machine; "
        f"{spent_seconds() / 60.0:.1f} min of jobs in all calls; failed {failed if failed else 'none'}")
    lock.unlink(missing_ok=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
