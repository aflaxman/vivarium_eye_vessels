"""The checker's queue for everything of its own that loads PyTorch: ONE job at a time, never beside another process
with PyTorch on the machine, resumable. It loads no PyTorch itself.

    setsid nohup octa/eval/venv/bin/python -I -B verify/code/v_queue.py JOBS.json >> verify/work/queue.out 2>&1 < /dev/null &

JOBS.json: a list of {"id": ..., "argv": [script, arg, ...], "done": file that exists when the job is done, "strace": true|false}.
A job whose `done` file exists is not run again. The list is read again before every job, so jobs can be added at its
end while the queue runs.

Rules of the machine (after the builder's tt_queue.py and the few-label stage's fd_queue.py, written again here):
  - while a queue of the few-label stage runs that does NOT give turns (a Python process whose arguments name a script
    fd_queue.py outside octa/eval/few_equal) nothing is started: such a queue has priority;
  - the queue of octa/eval/few_equal GIVES TURNS: after each of its jobs it waits 30 s for a job of another queue
    (give_turn() in its fd_queue.py; fe_turns.py when it runs one job at a time). Those turns are taken: a job of mine
    starts in that gap, and after each job of mine the turn is given back (give_turn() here: up to 30 s for its job to
    start). FIRST FORM OF THIS FILE (10:00 to 10:07): it waited for every fd_queue.py, so it took no turn and made that
    queue wait 30 s after each of five jobs for nothing; changed at 10:07, before any job of mine had run;
  - a job starts only when no other process has PyTorch loaded (libtorch in /proc/<pid>/maps);
  - 5 s and 10 s after a start the queue looks again: if another process with PyTorch is there (two queues that looked
    in the same second), it ends its own job, which has written nothing by then, waits a few seconds and tries again;
  - a job runs at nice 5 with one thread; with "strace": true under `strace -f -e trace=%file` (the list of the files
    it touched goes to verify/work/strace/<id>.txt);
  - a file verify/work/STOP ends the queue after the running job.
Only a process whose own program is Python counts as a queue (not a shell whose command text names one).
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

sys.dont_write_bytecode = True
SCRATCH = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad")
VERIFY = SCRATCH / "octa/macula/transfer_by_trees/verify"
WORK = VERIFY / "work"
PY = SCRATCH / "octa/eval/venv/bin/python"
LOG = WORK / "queue.log"
ENV = {"OCTA_EVAL_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}


def utc() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def say(msg: str) -> None:
    line = f"{utc()} {msg}"
    print(line, flush=True)
    with open(LOG, "a") as f:
        f.write(line + "\n")


def processes():  # noqa: ANN201
    for p in Path("/proc").iterdir():
        if p.name.isdigit() and int(p.name) != os.getpid():
            yield p


def argv_of(p: Path) -> list[str]:
    try:
        return [a for a in (p / "cmdline").read_bytes().decode(errors="replace").split("\0") if a]
    except OSError:
        return []


def priority_queues() -> list[tuple[int, str]]:
    out = []
    for p in processes():
        argv = argv_of(p)
        if argv and Path(argv[0]).name.startswith("python") and any(Path(a).name == "fd_queue.py" for a in argv[1:]) and "--dry-run" not in argv:
            if any("/few_equal/" in a for a in argv[1:]):
                continue  # that queue GIVES TURNS (its give_turn() and fe_turns.py: 30 s after each of its jobs for another queue's job): it is not waited for, its turns are taken
            out.append((int(p.name), " ".join(argv)[-90:]))
    return sorted(out)


def other_queues() -> list[int]:
    out = []
    for p in processes():
        argv = argv_of(p)
        if argv and Path(argv[0]).name.startswith("python") and any(Path(a).name in ("fd_queue.py", "fe_turns.py", "tt_queue.py") for a in argv[1:]):
            out.append(int(p.name))
    return out


def give_turn(limit_s: float = 30.0) -> float:
    """After a job of mine the next turn is another queue's, if one is there: wait until its job has started (another
    process has PyTorch loaded), at most limit_s seconds."""
    if not other_queues():
        return 0.0
    t0 = time.time()
    while time.time() - t0 < limit_s:
        if other_torch(set()):
            break
        time.sleep(0.5)
    return time.time() - t0


def descendants(pid: int) -> set[int]:
    parent = {}
    for p in processes():
        try:
            parent[int(p.name)] = int((p / "stat").read_text().rsplit(")", 1)[1].split()[1])
        except (OSError, ValueError, IndexError):
            continue
    out, grew = {pid}, True
    while grew:
        grew = False
        for child, par in parent.items():
            if par in out and child not in out:
                out.add(child)
                grew = True
    return out


def other_torch(mine: set[int]) -> list[tuple[int, str]]:
    out = []
    for p in processes():
        if int(p.name) in mine:
            continue
        try:
            if "libtorch" not in (p / "maps").read_text():
                continue
        except OSError:
            continue
        out.append((int(p.name), " ".join(argv_of(p))[-90:]))
    return sorted(out)


def wait_for_the_machine(job_id: str, stop: Path) -> float:
    t0, said = time.time(), None
    while not stop.exists():
        first = priority_queues()
        second = [] if first else other_torch(set())
        why = f"a queue with priority runs: {first}" if first else f"another process has PyTorch loaded: {second}" if second else None
        if why is None:
            if said:
                say(f"waited {time.time() - t0:.0f} s before {job_id}")
            return time.time() - t0
        if why.split(":")[0] != said:
            say(f"waiting before {job_id}: {why}")
            said = why.split(":")[0]
        time.sleep(2.0)
    return time.time() - t0


def run(job: dict) -> dict:
    logs = WORK / "queue_jobs"
    logs.mkdir(parents=True, exist_ok=True)
    cmd = ["nice", "-n", "5"]
    if job.get("strace"):
        (WORK / "strace").mkdir(exist_ok=True)
        cmd += ["strace", "-f", "-e", "trace=%file", "-o", str(WORK / "strace" / f"{job['id']}.txt")]
    cmd += [str(PY), "-I", "-B"] + [str(a) for a in job["argv"]]
    t0 = time.time()
    with open(logs / f"{job['id']}.log", "a") as out:
        out.write(f"--- {utc()} {' '.join(cmd)}\n")
        out.flush()
        proc = subprocess.Popen(cmd, stdout=out, stderr=subprocess.STDOUT, env=dict(os.environ, **ENV), cwd=str(VERIFY), start_new_session=True)
        gave_way, seen = False, []
        for look_at in (5.0, 10.0):
            while proc.poll() is None and time.time() - t0 < look_at:
                time.sleep(0.25)
            if proc.poll() is not None:
                break
            seen = other_torch(descendants(proc.pid))
            if seen:
                try:
                    os.killpg(proc.pid, signal.SIGTERM)
                except OSError:
                    pass
                proc.wait()
                gave_way = True
                break
        code = proc.wait()
    return {"exit": code, "wall_s": round(time.time() - t0, 1), "gave_way": gave_way, "seen": seen}


def main() -> int:
    jobs_file = Path(sys.argv[1]).resolve()
    WORK.mkdir(parents=True, exist_ok=True)
    lock = WORK / "queue.lock"
    if lock.exists():
        try:
            pid = int(lock.read_text().strip())
            if Path(f"/proc/{pid}").exists() and "v_queue.py" in " ".join(argv_of(Path(f"/proc/{pid}"))):
                print(f"another copy of the queue is running (pid {pid}); not started")
                return 2
        except (OSError, ValueError):
            pass
    lock.write_text(str(os.getpid()))
    stop = WORK / "STOP"
    say(f"queue started (pid {os.getpid()}): {jobs_file.name}; load average {os.getloadavg()[0]:.2f}")
    failed: dict[str, int] = {}
    waited_total, done = 0.0, 0
    try:
        while not stop.exists():
            jobs = json.loads(jobs_file.read_text())
            pending = [j for j in jobs if not (VERIFY / j["done"]).exists() and failed.get(j["id"], 0) < 2]
            if not pending:
                break
            job = pending[0]
            waited_total += wait_for_the_machine(job["id"], stop)
            if stop.exists():
                break
            say(f"start  {job['id']}; load average {os.getloadavg()[0]:.2f}")
            got = run(job)
            if got["gave_way"]:
                pause = random.uniform(2.0, 8.0)
                say(f"gave way: {job['id']} was ended in its first seconds because another process with PyTorch had started at the same moment ({got['seen']}); again in {pause:.0f} s or later")
                time.sleep(pause)
                continue
            ok = got["exit"] == 0 and (VERIFY / job["done"]).exists()
            say(f"{'done  ' if ok else 'FAILED'} {job['id']}: wall {got['wall_s']} s, exit {got['exit']}")
            if ok:
                done += 1
            else:
                failed[job["id"]] = failed.get(job["id"], 0) + 1
            turn = give_turn()
            if turn >= 30.0:
                say("another queue is on the machine but started no job within 30 s of the end of mine; going on")
        say(f"queue ended: {done} jobs done in this call, failed {dict(failed) or 'none'}; waited {waited_total / 60:.1f} min for the machine" + ("; the file STOP lies there" if stop.exists() else ""))
    finally:
        lock.unlink(missing_ok=True)
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
