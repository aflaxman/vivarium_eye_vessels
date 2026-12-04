"""TURNS with another queue, job by job: runs this experiment's queue (fd_queue.py) ONE JOB AT A TIME while another queue is on the machine.

    setsid nohup PY -I -B code/fe_turns.py >> logs/turns.out 2>&1 < /dev/null &

Why this is needed (found at 08:01 UTC, 4 December): the other queue on the machine (macula/transfer_by_trees, tt_queue.py)
starts no job while a process named fd_queue.py exists: it gives such a queue priority. A queue of this experiment that
stays alive therefore keeps the other one waiting for as long as it runs, whatever it does between its jobs. The
coordinator asked for turns, job by job. So, while another queue is there:
    1. this experiment's queue is started for ONE job (--max-jobs 1): it waits until no process has PyTorch loaded, runs
       the job and ends;
    2. with no fd_queue.py left, the other queue starts its next job; this script waits until it has (another process has
       PyTorch loaded; at most TURN_WAIT_S seconds) and goes to 1. The queue of step 1 is then alive and waiting while the
       other queue's job runs, so that the other queue, at the end of its job, finds it and gives it the next turn.
When no other queue is on the machine the queue runs in calls of CHUNK jobs. The script ends when the queue says that
every job has a record, that the budget is reached, or that something is wrong; a file STOP ends it too.
It loads no PyTorch and trains nothing itself; every rule of the queue (one training at a time, the look 5 s and 10 s
after a start, the budget, the planted tests) is the queue's.
"""
from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402
import fd_machine  # noqa: E402

TURN_WAIT_S = 30.0
CHUNK = 10
QUEUE = fd_paths.HERE / "fd_queue.py"


def say(msg: str) -> None:
    line = f"{fd_machine.utc()} {msg}"
    print(line, flush=True)
    with open(fd_paths.LOGS / "turns.log", "a") as f:
        f.write(line + "\n")


def other_queues() -> list[str]:
    out = []
    for p in Path("/proc").iterdir():
        if not p.name.isdigit() or int(p.name) == os.getpid():
            continue
        try:
            cmd = (p / "cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace").strip()
        except OSError:
            continue
        if "queue.py" in cmd and "python" in cmd and "fd_queue.py" not in cmd:
            out.append(f"{p.name}: {cmd[-70:]}")
    return out


def last_end() -> str:
    lines = [x for x in (fd_paths.LOGS / "queue.log").read_text().splitlines() if "queue ended (" in x]
    return lines[-1] if lines else ""


def main() -> int:
    stop = fd_paths.ROOT / "STOP"
    say(f"turns started (pid {os.getpid()})")
    calls = single = 0
    while not stop.exists():
        others = other_queues()
        cmd = [str(fd_paths.PY), "-I", "-B", str(QUEUE)] + (["--max-jobs", "1", "--no-turn-wait"] if others else ["--max-jobs", str(CHUNK)])
        with open(fd_paths.LOGS / "queue.out", "a") as out:
            code = subprocess.call(cmd, stdout=out, stderr=subprocess.STDOUT, cwd=str(fd_paths.ROOT), start_new_session=True)
        calls += 1
        single += bool(others)
        end = last_end()
        if code not in (0, 1) or any(w in end for w in ("every job has a record", "THE BUDGET", "PLANTED TESTS DO NOT HOLD", "failed in a row", "the file STOP")):
            say(f"the queue ended for good after {calls} calls ({single} of one job, taking turns): exit {code}; {end[20:200]}")
            return 0 if code == 0 else 1
        if others:
            t0 = time.time()
            while time.time() - t0 < TURN_WAIT_S and not stop.exists():
                if fd_machine.other_torch_processes():
                    break
                time.sleep(0.5)
            else:
                say(f"another queue is there ({others}) but started no job within {TURN_WAIT_S:.0f} s of the end of mine; going on")
    say("the file STOP lies there: turns ended")
    return 0


if __name__ == "__main__":
    sys.exit(main())
