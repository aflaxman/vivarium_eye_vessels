"""The checker's runner: jobs of the cell (a byte-for-byte copy of build/code in verify/code_run) one at a time, in
the queue's manner: nice -n 5, one thread, 6 GB of address space at most, started only while no other process on the
machine has PyTorch loaded; ended in its first seconds if another PyTorch process shows up beside it. No PyTorch here.

    python -I -B v_runner.py JOBS.json LOG.jsonl
JOBS.json: a list of {"id": ..., "args": [arguments of fd_run_one.py], "strace": false, "limit_s": 600}
"""
from __future__ import annotations

import json
import os
import random
import resource
import subprocess
import sys
import time
from pathlib import Path

VERIFY = Path(__file__).resolve().parent.parent
RUN_ONE = VERIFY / "code_run" / "fd_run_one.py"
PY = VERIFY.parent.parent / "venv" / "bin" / "python"
THREAD_ENV = {"OCTA_EVAL_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
AS_LIMIT = 6_000_000 * 1024


def utc() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def say(msg: str) -> None:
    line = f"{utc()} {msg}"
    print(line, flush=True)
    with open(VERIFY / "logs" / "runner.log", "a") as f:
        f.write(line + "\n")


def parent_of(pid: int) -> int:
    return int(Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[1])


def descends_from(pid: int, ancestor: int) -> bool:
    try:
        while pid > 1:
            if pid == ancestor:
                return True
            pid = parent_of(pid)
    except (OSError, ValueError, IndexError):
        pass
    return False


def other_torch() -> list[tuple[int, str]]:
    """Every process with libtorch in its memory map that is no descendant of this runner."""
    me, out = os.getpid(), []
    for p in Path("/proc").iterdir():
        if not p.name.isdigit():
            continue
        try:
            if "libtorch" not in (p / "maps").read_text():
                continue
            if descends_from(int(p.name), me):
                continue
            cmd = (p / "cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace").strip()
        except OSError:
            continue
        out.append((int(p.name), cmd[:160]))
    return sorted(out)


def limits() -> None:
    resource.setrlimit(resource.RLIMIT_AS, (AS_LIMIT, AS_LIMIT))


def run(job: dict, out_jsonl: Path) -> None:
    limit = float(job.get("limit_s", 600))
    cmd = ["nice", "-n", "5"]
    if job.get("strace"):
        cmd += ["strace", "-f", "-qq", "-e", "trace=%file", "-o", str(VERIFY / "logs" / f"strace__{job['id']}.txt")]
    cmd += [str(PY), "-I", "-B", str(RUN_ONE), *job["args"], "--wait", "120"]
    env = dict(os.environ, **THREAD_ENV, PYTHONDONTWRITEBYTECODE="1")
    env.pop("OCTA_EVAL_ROOT", None)
    tries = 0
    while True:
        tries += 1
        waited, said = time.time(), False
        while True:
            others = other_torch()
            if not others:
                break
            if not said:
                say(f"waiting before {job['id']}: another process has PyTorch loaded: {others}")
                said = True
            time.sleep(3.0)
        waited = time.time() - waited
        load = os.getloadavg()[0]
        say(f"start  {job['id']} (try {tries}); waited {waited:.0f} s for the machine; load average {load:.2f}")
        log_path = VERIFY / "logs" / f"job__{job['id']}.log"
        with open(log_path, "a") as log:
            log.write(f"\n==== started {utc()} UTC, load average {load:.2f}, limit {limit:.0f} s; {' '.join(cmd)} ====\n")
            log.flush()
            t0 = time.time()
            proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env, cwd=str(VERIFY), preexec_fn=limits)
            beside: dict[int, str] = {}
            yielded, timed_out, n = [], False, 0
            while proc.poll() is None:
                n += 1
                if n % 5 == 0:
                    others = other_torch()
                    if n in (5, 10) and others:
                        yielded = others
                        proc.terminate()
                        proc.wait()
                        break
                    for pid, c in others:
                        beside.setdefault(pid, c)
                if time.time() - t0 > limit:
                    timed_out = True
                    proc.terminate()
                    proc.wait()
                    break
                time.sleep(1.0)
            code = proc.returncode
            wall = round(time.time() - t0, 1)
            log.write(f"==== ended {utc()} UTC, exit {code}{'; gave way to ' + str(yielded) if yielded else ''}{'; ENDED after the limit' if timed_out else ''} ====\n")
        row = {"id": job["id"], "args": job["args"], "strace": bool(job.get("strace")), "ended": utc(), "wall_s": wall, "exit": code, "load_at_start": round(load, 2),
               "gave_way": bool(yielded), "timed_out": timed_out, "other_pytorch_processes_seen_beside_it": [f"{k}: {v}" for k, v in sorted(beside.items())], "try": tries}
        with open(out_jsonl, "a") as f:
            f.write(json.dumps(row) + "\n")
        if yielded and tries < 20:
            pause = random.uniform(2.0, 8.0)
            say(f"gave way: {job['id']} was ended in its first seconds (another PyTorch process: {yielded}); again in {pause:.0f} s")
            time.sleep(pause)
            continue
        if code == 75 and tries < 20:
            say(f"not run {job['id']}: the machine was not free in time; again")
            time.sleep(10.0)
            continue
        say(f"{'done  ' if code == 0 else 'FAILED'} {job['id']}: wall {wall:.0f} s, exit {code}"
            + (f"; OTHER PYTORCH PROCESSES SEEN BESIDE IT: {row['other_pytorch_processes_seen_beside_it']}" if beside else ""))
        return


def main() -> None:
    jobs = json.loads(Path(sys.argv[1]).read_text())
    out = Path(sys.argv[2])
    say(f"runner started (pid {os.getpid()}): {len(jobs)} jobs")
    for job in jobs:
        run(job, out)
    say("runner ended")


if __name__ == "__main__":
    main()
