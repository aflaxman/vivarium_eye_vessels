"""Starts this experiment's queue at a moment that costs the other experiment's queue nothing. No PyTorch; trains nothing.

    setsid nohup PY -I -B code/dr_start.py >> logs/start.out 2>&1 < /dev/null &

The third few-label experiment's queue runs in calls of ten jobs while no other queue is on the machine, and in calls
of ONE job, each followed by a turn for the other queue, once it sees one (its fe_turns.py looks before every call).
A queue of this experiment that comes alive in the middle of a call of ten would make that call wait 30 s after each
of its remaining jobs for a job that this queue may not start (it starts nothing while that process lives). So this
script waits for the end of the running call: when the last job of the call has its line in that queue's log it waits
0.3 s (the other queue's own look for another queue comes right after that line) and becomes the queue (exec: the same
process, session and output). The other queue then writes its tables (one second), ends, and its fe_turns.py finds
this queue at its next look. With no call of ten running the queue is started at once.

The command line of this script names no queue, so that nothing takes IT for a queue while it waits.
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fd_paths  # noqa: E402
import fd_machine  # noqa: E402
import dr_queue as q  # noqa: E402

OTHER_LOG = fd_paths.THIRD / "logs" / ("queue" + ".log")
MINE = HERE / ("dr_" + "queue" + ".py")
GIVE_UP_S = 1500.0


def say(msg: str) -> None:
    line = f"{fd_machine.utc()} {msg}"
    print(line, flush=True)
    with open(fd_paths.LOGS / "start.log", "a") as f:
        f.write(line + "\n")


def the_call() -> tuple[int, int] | None:
    """(pid, jobs of the call) of the other queue's running call, or None."""
    for pid, argv in q.python_processes():
        if q.is_priority(argv):
            n = int(argv[argv.index("--max-jobs") + 1]) if "--max-jobs" in argv else 0
            return pid, n
    return None


def jobs_ended(pid: int) -> int:
    lines = OTHER_LOG.read_text(errors="replace").splitlines()
    start = max((i for i, x in enumerate(lines) if f"queue started (pid {pid})" in x), default=None)
    if start is None:
        return -1
    return sum((" done   " in x or " FAILED " in x) for x in lines[start:])


def main() -> int:
    fd_paths.LOGS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    said = None
    while True:
        call = the_call()
        if call is None:
            why = "no call of the other queue is running"
            break
        pid, n = call
        if n == 1:
            why = f"the other queue runs one job per call (pid {pid}): it takes turns already"
            break
        ended = jobs_ended(pid)
        if n and ended >= n:
            time.sleep(0.3)
            why = f"the last of the {n} jobs of the other queue's call (pid {pid}) has ended"
            break
        if said != (pid, ended):
            say(f"waiting: the other queue's call (pid {pid}) of {n} jobs has ended {ended} of them")
            said = (pid, ended)
        if time.time() - t0 > GIVE_UP_S:
            why = f"waited {GIVE_UP_S:.0f} s; starting whatever the other queue does"
            break
        time.sleep(0.1)
    say(f"starting the queue: {why}")
    sys.stdout.flush()
    out = os.open(str(fd_paths.LOGS / "queue.out"), os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    os.dup2(out, 1)
    os.dup2(out, 2)
    os.execv(str(fd_paths.PY), [str(fd_paths.PY), "-I", "-B", str(MINE)])
    return 0


if __name__ == "__main__":
    sys.exit(main())
