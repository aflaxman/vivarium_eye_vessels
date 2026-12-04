"""The verification's own trainings: the harness's command, unchanged, in a shadow root. Resumable.

    python -I retrain.py SET:TEST:SEED [SET:TEST:SEED ...]

One job is ONE training of one round 2 set on one real test with one seed in the harness's development mode,
by the command of the colleague's queue (transfer/code/run_queue.py):

    nice -n 5 eval/venv/bin/python -I eval/code/evaluate_simulated.py
        --set round2/judging/sets/SET --tag vfy_SET --nets unet --dev --seeds SEED --tests TEST

with OCTA_EVAL_ROOT pointed at transfer/verify/shadow (make_shadow.sh), so that the record, the weights and the
tables of the call land there and nothing under octa/eval/ is written. The shadow holds no record of round 2
and no weights: the network is trained from nothing. The tag is fresh and names the set (vfy_<set>).

Kept here: ONE training at a time and never beside another process that has PyTorch loaded (anyone's), one
thread, nice 5; a job that has its record in the shadow is not run again.
Log: logs/retrain.log, logs/retrain_jobs.jsonl (wall time, CPU time and peak memory from the system).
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
SETS = OCTA / "round2" / "judging" / "sets"
V = OCTA / "round2" / "judging" / "transfer" / "verify"
SHADOW = V / "shadow"
LOGS = V / "logs"


def say(msg: str) -> None:
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())} UTC {msg}"
    print(line, flush=True)
    with open(LOGS / "retrain.log", "a") as f:
        f.write(line + "\n")


def torch_processes() -> list[str]:
    """Other processes that have PyTorch mapped (a training or a reading of a network, anyone's)."""
    out = []
    me = os.getpid()
    for p in Path("/proc").iterdir():
        if not p.name.isdigit() or int(p.name) == me:
            continue
        try:
            maps = (p / "maps").read_text(errors="replace")
        except OSError:
            continue
        if "libtorch" in maps or "/torch/" in maps:
            try:
                cmd = (p / "cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace")
            except OSError:
                cmd = "?"
            out.append(f"{p.name}: {cmd[:160]}")
    return out


def main() -> int:
    LOGS.mkdir(parents=True, exist_ok=True)
    if not (SHADOW / "eval" / "runs_dev").is_dir():
        print("no shadow root: run make_shadow.sh first")
        return 2
    failed = []
    for spec in sys.argv[1:]:
        name, test, seed = spec.split(":")
        tag = f"vfy_{name}"
        job_id = f"{name}__{test}__s{seed}"
        record = SHADOW / "eval" / "runs_dev" / f"dev__sim__{tag}__{test}__unet__s{seed}.json"
        cmd = ["nice", "-n", "5", str(PY), "-I", str(CODE / "evaluate_simulated.py"), "--set", str(SETS / name), "--tag", tag, "--nets", "unet",
               "--dev", "--seeds", seed, "--tests", test]
        if record.exists():
            say(f"skip   {job_id}: has a record in the shadow")
            continue
        waited = 0
        while True:
            others = torch_processes()
            if not others:
                break
            if waited % 60 == 0:
                say(f"wait   {len(others)} other process(es) with PyTorch: {others[:2]}")
            time.sleep(5)
            waited += 5
        env = dict(os.environ, OCTA_EVAL_ROOT=str(SHADOW), OCTA_EVAL_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
        load = os.getloadavg()[0]
        say(f"start  {job_id} (tag {tag}); load average {load:.2f}")
        t0 = time.time()
        with open(LOGS / f"retrain__{job_id}.log", "a") as log:
            log.write(f"\n==== started {time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())} UTC, load average {load:.2f} ====\n$ OCTA_EVAL_ROOT={SHADOW} " + " ".join(cmd) + "\n")
            log.flush()
            proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env, cwd=str(V))
            peak_load, beside = load, []
            while True:
                pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
                if pid != 0:
                    break
                peak_load = max(peak_load, os.getloadavg()[0])
                for o in torch_processes():
                    if str(proc.pid) != o.split(":")[0] and "evaluate_simulated.py --set " + str(SETS / name) not in o and o not in beside:
                        beside.append(o)
                time.sleep(5)
            code = os.waitstatus_to_exitcode(status)
            log.write(f"==== ended {time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())} UTC, exit {code} ====\n")
        line = {"id": job_id, "tag": tag, "started_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(t0)),
                "ended_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), "wall_s": round(time.time() - t0, 1),
                "cpu_user_s": round(usage.ru_utime, 1), "cpu_sys_s": round(usage.ru_stime, 1), "peak_rss_mb": round(usage.ru_maxrss / 1024.0, 1),
                "load_at_start": round(load, 2), "peak_load_seen": round(peak_load, 2), "exit": code, "record_written": record.exists(),
                "other_torch_processes_seen_beside": beside}
        with open(LOGS / "retrain_jobs.jsonl", "a") as f:
            f.write(json.dumps(line) + "\n")
        ok = code == 0 and line["record_written"]
        if not ok:
            failed.append(job_id)
        say(f"{'done  ' if ok else 'FAILED'} {job_id}: wall {line['wall_s']:.0f} s, cpu {line['cpu_user_s'] + line['cpu_sys_s']:.0f} s, peak {line['peak_rss_mb']:.0f} MB, "
            f"exit {code}, record {'written' if line['record_written'] else 'MISSING'}; other PyTorch processes seen beside it: {len(beside)}")
    say(f"ended: {len(failed)} failed {failed if failed else ''}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
