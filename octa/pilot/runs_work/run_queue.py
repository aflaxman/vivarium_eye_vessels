"""The queue of the pilot's runs, in the order the coordinator set, resumable.

    python -I run_queue.py [--dry-run] [--stages i,ii,iii,iv,v]

A job is ONE training: one simulated set on one real test with one seed in the harness's development
mode (`evaluate_simulated.py --dev`, U-Net, one thread), or one training on real labels for the
reverse test (`reverse_test.py train <set>`). A job that has its record is not run again, so the
queue can be started any number of times; a job that was cut off is run again from its start.

Load rule of this machine (four cores, other jobs running):
  - at most two jobs at a time, each with one thread;
  - a second job is started only while the 1-minute load average is at most SECOND_MAX (2.0: with
    the second job the load then stays near 3);
  - while the load average is above PAUSE_ABOVE (3.0) only one job runs: the younger one is
    stopped (SIGSTOP) and goes on (SIGCONT) when the load is at most SECOND_MAX again or when the
    older one has finished. A pause changes no number of a run but the wall time in its record;
    the pauses are logged here, and the CPU time of every job is taken from the system.

Nothing of the harness is changed; the harness writes its own records (eval/runs_dev/), weights
(eval/weights/, networks trained on simulated images alone) and tables (eval/results_dev.*).
Logs of this queue: logs/queue.log (text), logs/queue_jobs.jsonl (one line per finished job).
"""
from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
PY = OCTA / "eval" / "venv" / "bin" / "python"
CODE = OCTA / "eval" / "code"
SETS = OCTA / "pilot" / "sets"
WORK = OCTA / "pilot" / "runs_work"
LOGS = WORK / "logs"
RUNS_DEV = OCTA / "eval" / "runs_dev"
REVERSE = WORK / "reverse"

SECOND_MAX = 2.0
PAUSE_ABOVE = 3.0
POLL_S = 10.0
MIN_AGE_FOR_SECOND_S = 90.0  # the load average needs about a minute to show the first job

SVC6 = ["units_export_svc", "trees_export_svc", "units_physics_svc", "trees_physics_svc", "mesh_physics_svc", "meshnotwigs_physics_svc"]


def tag_of(name: str) -> str:
    return f"pilot_{name}"


def jobs() -> list[dict]:
    out = []

    def sim(stage: str, name: str, test: str, seed: int) -> None:
        tag = tag_of(name)
        out.append({
            "stage": stage, "kind": "simulated", "set": name, "tag": tag, "test": test, "seed": seed,
            "id": f"{stage}__{name}__{test}__s{seed}",
            "record": str(RUNS_DEV / f"dev__sim__{tag}__{test}__unet__s{seed}.json"),
            "cmd": [str(PY), "-I", str(CODE / "evaluate_simulated.py"), "--set", str(SETS / name), "--tag", tag, "--nets", "unet", "--dev",
                    "--seeds", str(seed), "--tests", test],
        })

    for name in SVC6:  # (i) the two tests that tell a simulator from the null set
        for test in ("octa500_3m", "rose1_svc"):
            sim("i", name, test, 0)
    for name in ("units_export_svc", "trees_export_svc"):  # (ii)
        sim("ii", name, "giarratano", 0)
    for name in ("units_export_dvc", "units_physics_dvc"):  # (iii)
        sim("iii", name, "rose1_dvc", 0)
    for name in ("units_export_svc", "trees_export_svc"):  # (iv) a second seed
        for test in ("octa500_3m", "rose1_svc"):
            sim("iv", name, test, 1)
    for real in ("giarratano", "octa500_3m"):  # (v) the reverse test: two trainings on real labels (no ROSE)
        out.append({
            "stage": "v", "kind": "reverse_train", "set": real, "tag": None, "test": None, "seed": 0, "id": f"v__reverse_train__{real}",
            "record": str(REVERSE / f"train__{real}__unet__s0.json"),
            "cmd": [str(PY), "-I", str(WORK / "reverse_test.py"), "train", real],
        })
    return out


def say(msg: str) -> None:
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    with open(LOGS / "queue.log", "a") as f:
        f.write(line + "\n")


def load1() -> float:
    return os.getloadavg()[0]


def leftovers() -> list[int]:
    """Processes of an earlier start of this queue that are still there (a stopped one would never end by itself)."""
    mine = []
    for p in Path("/proc").iterdir():
        if not p.name.isdigit() or int(p.name) == os.getpid():
            continue
        try:
            cmd = (p / "cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace")
        except OSError:
            continue
        if ("evaluate_simulated.py" in cmd and "--tag pilot_" in cmd) or ("reverse_test.py train" in cmd):
            mine.append(int(p.name))
    return mine


class Running:
    def __init__(self, job: dict) -> None:
        self.job = job
        self.log = open(LOGS / f"{job['id']}.log", "a")
        self.log.write(f"\n==== started {time.strftime('%Y-%m-%d %H:%M:%S')}, load average {load1():.2f} ====\n")
        self.log.flush()
        env = dict(os.environ, OCTA_EVAL_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
        self.t0 = time.time()
        self.load_start = load1()
        self.proc = subprocess.Popen(job["cmd"], stdout=self.log, stderr=subprocess.STDOUT, env=env, cwd=str(WORK))
        self.paused_since: float | None = None
        self.paused_s = 0.0
        self.pauses = 0
        self.peak_load = self.load_start

    def pause(self) -> None:
        if self.paused_since is None:
            os.kill(self.proc.pid, signal.SIGSTOP)
            self.paused_since = time.time()
            self.pauses += 1

    def resume(self) -> None:
        if self.paused_since is not None:
            os.kill(self.proc.pid, signal.SIGCONT)
            self.paused_s += time.time() - self.paused_since
            self.paused_since = None

    def poll(self) -> dict | None:
        """None while it runs; its line for the job log when it has ended."""
        pid, status, usage = os.wait4(self.proc.pid, os.WNOHANG)
        if pid == 0:
            return None
        self.proc.returncode = os.waitstatus_to_exitcode(status)
        self.log.write(f"==== ended {time.strftime('%Y-%m-%d %H:%M:%S')}, exit {self.proc.returncode} ====\n")
        self.log.close()
        return {
            "id": self.job["id"], "stage": self.job["stage"], "kind": self.job["kind"], "set": self.job["set"], "test": self.job["test"],
            "seed": self.job["seed"], "started": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(self.t0)),
            "ended": time.strftime("%Y-%m-%d %H:%M:%S"), "wall_s": round(time.time() - self.t0, 1), "paused_s": round(self.paused_s, 1),
            "pauses": self.pauses, "cpu_user_s": round(usage.ru_utime, 1), "cpu_sys_s": round(usage.ru_stime, 1),
            "peak_rss_mb": round(usage.ru_maxrss / 1024.0, 1), "load_at_start": round(self.load_start, 2), "peak_load_seen": round(self.peak_load, 2),
            "exit": self.proc.returncode, "record_written": Path(self.job["record"]).exists(),
        }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--stages", default="i,ii,iii,iv,v")
    ap.add_argument("--max-jobs", type=int, default=2, help="1 keeps the queue to one job at a time whatever the load")
    args = ap.parse_args()
    LOGS.mkdir(parents=True, exist_ok=True)
    REVERSE.mkdir(parents=True, exist_ok=True)
    stages = args.stages.split(",")
    todo = [j for j in jobs() if j["stage"] in stages]
    pending = [j for j in todo if not Path(j["record"]).exists()]
    say(f"queue: {len(todo)} jobs in stages {stages}, {len(todo) - len(pending)} have a record, {len(pending)} to run; load average {load1():.2f}")
    if args.dry_run:
        for j in todo:
            print(("done   " if Path(j["record"]).exists() else "to run ") + j["id"] + "   " + " ".join(j["cmd"][2:]))
        return 0
    left = leftovers()
    if left:
        say(f"processes of an earlier start are still there: {left}; they are let run to their end first")
        for pid in left:
            try:
                os.kill(pid, signal.SIGCONT)
            except OSError:
                pass
        while leftovers():
            time.sleep(POLL_S)
        pending = [j for j in todo if not Path(j["record"]).exists()]
    running: list[Running] = []
    failed: list[str] = []

    def stop_all(signum, frame) -> None:  # noqa: ANN001
        say(f"signal {signum}: stopping {len(running)} running job(s); they will be run again from their start")
        for r in running:
            try:
                os.kill(r.proc.pid, signal.SIGCONT)
                os.kill(r.proc.pid, signal.SIGTERM)
            except OSError:
                pass
        sys.exit(1)

    signal.signal(signal.SIGTERM, stop_all)
    signal.signal(signal.SIGINT, stop_all)
    while pending or running:
        for r in list(running):
            line = r.poll()
            if line is not None:
                running.remove(r)
                with open(LOGS / "queue_jobs.jsonl", "a") as f:
                    f.write(json.dumps(line) + "\n")
                ok = line["exit"] == 0 and line["record_written"]
                if not ok:
                    failed.append(line["id"])
                say(f"{'done  ' if ok else 'FAILED'} {line['id']}: wall {line['wall_s']:.0f} s (paused {line['paused_s']:.0f} s), cpu {line['cpu_user_s'] + line['cpu_sys_s']:.0f} s, "
                    f"peak {line['peak_rss_mb']:.0f} MB, exit {line['exit']}, record {'written' if line['record_written'] else 'MISSING'}")
        load = load1()
        for r in running:
            r.peak_load = max(r.peak_load, load)
        if running and running[0].paused_since is not None:  # the older job never waits
            running[0].resume()
            say(f"resumed {running[0].job['id']} (it is the older job now); load average {load:.2f}")
        if len(running) == 2:
            young = running[1]
            if young.paused_since is None and load > PAUSE_ABOVE:
                young.pause()
                say(f"load average {load:.2f} > {PAUSE_ABOVE}: paused {young.job['id']}")
            elif young.paused_since is not None and load <= SECOND_MAX:
                young.resume()
                say(f"load average {load:.2f} <= {SECOND_MAX}: resumed {young.job['id']}")
        if pending and (not running or (len(running) < args.max_jobs and load <= SECOND_MAX and time.time() - running[0].t0 >= MIN_AGE_FOR_SECOND_S)):
            job = pending.pop(0)
            if Path(job["record"]).exists():
                say(f"skip   {job['id']}: has a record")
                continue
            running.append(Running(job))
            say(f"start  {job['id']} ({'second job' if len(running) == 2 else 'only job'}); load average {load:.2f}")
            continue
        time.sleep(POLL_S)
    say(f"queue ended: {len(failed)} failed {failed if failed else ''}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
