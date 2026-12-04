"""The verification's own trainings: the harness's command, unchanged, in a shadow root. Resumable.

    python -I retrain_queue.py SET:TEST:SEED [SET:TEST:SEED ...]

One job is ONE training of one pilot set on one real test with one seed, in the harness's development
mode, by the command of the task:

    OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1 eval/venv/bin/python -I eval/code/evaluate_simulated.py
        --set pilot/sets/SET --tag vfy_SET --nets unet --dev --seeds SEED --tests TEST

with OCTA_EVAL_ROOT pointed at pilot/verify/shadow (make_shadow.sh), so that the record, the weights and the
tables of the call land there and nothing under octa/eval/ is written. The shadow holds no record of the pilot
and no weights: the network is trained from nothing. Tags are fresh and name the set (vfy_<set>).

Rules of the machine kept here: ONE training process at a time (never two), one thread; a job that has its
record in the shadow is not run again; the job is not started while another of this queue runs.
Log: logs/retrain_queue.log, logs/retrain_jobs.jsonl (wall time, CPU time and peak memory from the system).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
PY = OCTA / "eval" / "venv" / "bin" / "python"
CODE = OCTA / "eval" / "code"
SETS = OCTA / "pilot" / "sets"
V = OCTA / "pilot" / "verify"
SHADOW = V / "shadow"
LOGS = V / "logs"


def say(msg: str) -> None:
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    with open(LOGS / "retrain_queue.log", "a") as f:
        f.write(line + "\n")


def other_trainings() -> list[str]:
    """Command lines of other processes that run the harness's training command (anyone's)."""
    out = []
    for p in Path("/proc").iterdir():
        if not p.name.isdigit() or int(p.name) == os.getpid():
            continue
        try:
            cmd = (p / "cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace")
        except OSError:
            continue
        if "evaluate_simulated.py" in cmd or "reverse_test.py train" in cmd or "run_all.py" in cmd:
            out.append(f"{p.name}: {cmd[:160]}")
    return out


def main() -> int:
    LOGS.mkdir(parents=True, exist_ok=True)
    if not (SHADOW / "eval" / "runs_dev").is_dir():
        print("no shadow root: run make_shadow.sh first")
        return 2
    jobs = []
    for spec in sys.argv[1:]:
        name, test, seed = spec.split(":")
        tag = f"vfy_{name}"
        jobs.append({"set": name, "test": test, "seed": int(seed), "tag": tag, "id": f"{name}__{test}__s{seed}",
                     "record": SHADOW / "eval" / "runs_dev" / f"dev__sim__{tag}__{test}__unet__s{seed}.json",
                     "cmd": [str(PY), "-I", str(CODE / "evaluate_simulated.py"), "--set", str(SETS / name), "--tag", tag, "--nets", "unet", "--dev",
                             "--seeds", str(seed), "--tests", test]})
    failed = []
    for job in jobs:
        if job["record"].exists():
            say(f"skip   {job['id']}: has a record in the shadow")
            continue
        while True:  # at most two training processes on the machine, and only one while the load average is above 3
            others = other_trainings()
            if not others or (len(others) == 1 and os.getloadavg()[0] <= 3.0):
                break
            say(f"wait   {len(others)} other training process(es) run; load average {os.getloadavg()[0]:.2f}")
            time.sleep(20)
        env = dict(os.environ, OCTA_EVAL_ROOT=str(SHADOW), OCTA_EVAL_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
        load = os.getloadavg()[0]
        say(f"start  {job['id']} (tag {job['tag']}); load average {load:.2f}; other training processes: {len(others)}")
        t0 = time.time()
        with open(LOGS / f"retrain__{job['id']}.log", "a") as log:
            log.write(f"\n==== started {time.strftime('%Y-%m-%d %H:%M:%S')}, load average {load:.2f} ====\n$ OCTA_EVAL_ROOT={SHADOW} " + " ".join(job["cmd"]) + "\n")
            log.flush()
            proc = subprocess.Popen(job["cmd"], stdout=log, stderr=subprocess.STDOUT, env=env, cwd=str(V))
            peak_load = load
            while True:
                pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
                if pid != 0:
                    break
                peak_load = max(peak_load, os.getloadavg()[0])
                time.sleep(5)
            code = os.waitstatus_to_exitcode(status)
            log.write(f"==== ended {time.strftime('%Y-%m-%d %H:%M:%S')}, exit {code} ====\n")
        line = {"id": job["id"], "tag": job["tag"], "started": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t0)), "ended": time.strftime("%Y-%m-%d %H:%M:%S"),
                "wall_s": round(time.time() - t0, 1), "cpu_user_s": round(usage.ru_utime, 1), "cpu_sys_s": round(usage.ru_stime, 1),
                "peak_rss_mb": round(usage.ru_maxrss / 1024.0, 1), "load_at_start": round(load, 2), "peak_load_seen": round(peak_load, 2), "exit": code,
                "record_written": job["record"].exists()}
        with open(LOGS / "retrain_jobs.jsonl", "a") as f:
            f.write(json.dumps(line) + "\n")
        ok = code == 0 and line["record_written"]
        if not ok:
            failed.append(job["id"])
        say(f"{'done  ' if ok else 'FAILED'} {job['id']}: wall {line['wall_s']:.0f} s, cpu {line['cpu_user_s'] + line['cpu_sys_s']:.0f} s, peak {line['peak_rss_mb']:.0f} MB, "
            f"exit {code}, record {'written' if line['record_written'] else 'MISSING'}")
    say(f"queue ended: {len(failed)} failed {failed if failed else ''}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
