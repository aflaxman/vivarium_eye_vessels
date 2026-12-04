"""The queue of the pre-training test of round 2 (development parts only), resumable, ONE job at a time.

    python -I run_queue.py [--dry-run] [--only-seed N] [--max-jobs N]

A job is ONE training: one simulated set on one real test with one seed in the harness's development mode
(`evaluate_simulated.py --dev --nets unet`, one thread). The harness is used as it is; it writes its own records
(eval/runs_dev/), weights (eval/weights/: networks that saw simulated pictures only) and tables
(eval/results_dev.*). A job that has its record is not run again, so the queue can be started any number of
times; a job that was cut is run again from its start.

Order: the questions by their weight; see jobs() for the order and for how it was changed on the way.

Rules of the machine, kept here (as the coordinator changed them at 18:44 UTC on 3 December: this test has
priority over everything else on the machine):
  - one process of this queue at a time, one thread;
  - the load average is NOT waited for any more (until 18:44 nothing was started above 4.0, and the queue
    waited four fifths of its time); it is still written into the log;
  - every training and every post step is started with `nice -n NICE` (5); all other jobs on the machine run
    at nice 15, so a training gets a core of its own;
  - a training is never started beside another process that has loaded PyTorch (any other training);
  - never two copies of the queue (lock file with the pid);
  - a file PAUSE in the transfer folder holds the queue before its next start (for measurements that must
    not run beside a training); a file STOP ends it after the running job.

Before every training the queue runs, in the same slot, the steps that keep the report current, if their
scripts exist: code/rescore.py --missing (every network that has a record and no reading yet) and
code/report.py (results.md, results.json). They run again when the queue ends.

Logs: logs/queue.log (text), logs/queue_jobs.jsonl (one line per finished job), logs/<job>.log.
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
SETS = OCTA / "round2" / "judging" / "sets"
HERE = OCTA / "round2" / "judging" / "transfer"
LOGS = HERE / "logs"
RUNS_DEV = OCTA / "eval" / "runs_dev"
LOCK = HERE / "logs" / "queue.lock"

NICE = ["nice", "-n", "5"]  # before every command the queue starts (the queue itself runs at nice 0, so its children run at 5)
# On this machine /proc/sys/kernel/sched_autogroup_enabled is 1: every session (setsid) is a scheduling group of its
# own, the groups share the cores equally whatever the nice values of the processes in them, and a nice value orders
# processes within ONE session only. So `nice -n 5` here against `nice 15` in the other sessions changes nothing
# (measured 18:48 UTC: the training got 52 % of a core, like every other job). What gives a training a core of its
# own, which is what the coordinator's rule is for, is the weight of this queue's own group: AUTOGROUP_NICE is
# written to /proc/self/autogroup when the queue starts (measured 18:50: 96 % of a core). Only this queue's own
# session is touched; the setting ends with the queue.
AUTOGROUP_NICE = -5
POLL_S = 3.0  # how often a PAUSE file or a foreign PyTorch process is looked for while the queue is held
DESIGNS = ("units", "sprouts", "lobules", "fitted")  # the two that Q3 and Q4 ask for come first


def jobs() -> list[dict]:
    out: list[dict] = []

    def add(question: str, name: str, test: str, seed: int) -> None:
        job_id = f"{name}__{test}__s{seed}"
        if any(j["id"] == job_id for j in out):
            return
        out.append({
            "question": question, "set": name, "tag": name, "test": test, "seed": seed, "id": job_id,
            "record": str(RUNS_DEV / f"dev__sim__{name}__{test}__unet__s{seed}.json"),
            "cmd": [*NICE, str(PY), "-I", str(CODE / "evaluate_simulated.py"), "--set", str(SETS / name), "--tag", name, "--nets", "unet", "--dev",
                    "--seeds", str(seed), "--tests", test],
        })

    inner_svc = lambda d, seed: (add("Q1", f"r2_{d}_loss_inner", "octa500_3m", seed), add("Q1", f"r2_{d}_loss_svc", "octa500_3m", seed))  # noqa: E731

    def on_octa500(seed: int) -> None:
        for d in ("lobules", "fitted"):  # Q2, the pattern (units and sprouts are those of Q1)
            add("Q2", f"r2_{d}_loss_inner", "octa500_3m", seed)
        for d in ("units", "sprouts"):  # Q3, the form
            add("Q3", f"r2_{d}_all_inner", "octa500_3m", seed)
        for d in ("units", "sprouts"):  # Q4, the label
            add("Q4", f"r2_{d}_loss_inner_large2", "octa500_3m", seed)

    def superficial_on(test: str, seed: int) -> None:
        for d in DESIGNS:  # Q2
            add("Q2", f"r2_{d}_loss_svc", test, seed)
        for d in ("units", "sprouts"):  # Q3
            add("Q3", f"r2_{d}_all_svc", test, seed)

    # ORDER. First order (16:34): seed 0 of everything in the order of the questions, then seed 1. Changed at 17:36
    # and again at 18:35 on 3 December, because the crowded machine let seven trainings through in two hours
    # (log.md says why each time). Now, within each seed, OCTA-500 first (the test that says most about a
    # simulator: protocol, section 9.3), then ROSE-1 superficial, then Giarratano:
    # 1. Q1, seed 0, units and sprouts (done by 17:17); 2. the second training of the Q1 pair of units (done 18:23)
    for d in ("units", "sprouts"):
        inner_svc(d, 0)
    inner_svc("units", 1)
    # 3. seed 0 on OCTA-500: Q2 (lobules, fitted), Q3 (every capillary), Q4 (the second label rule)
    on_octa500(0)
    # 4. seed 0 on ROSE-1 superficial, then on Giarratano: Q2 (four designs) and Q3 (units and sprouts, every capillary)
    superficial_on("rose1_svc", 0)
    superficial_on("giarratano", 0)
    # 5. seed 1 on OCTA-500: the Q1 pair of sprouts, then Q2, Q3, Q4
    inner_svc("sprouts", 1)
    on_octa500(1)
    # 6. Q6, the deep slab, one seed
    for d in DESIGNS:
        add("Q6", f"r2_{d}_loss_dvc", "rose1_dvc", 0)
    # 7. seed 1 on ROSE-1 superficial and on Giarratano
    superficial_on("rose1_svc", 1)
    superficial_on("giarratano", 1)
    # 8. what the answers need least, if the machine allows: Q1 for lobules and fitted (their superficial sets on
    #    OCTA-500), and for Q5 the form nearest to the pilot's instruments on the slab the pilot trained on
    for seed in (0, 1):
        for d in ("lobules", "fitted"):
            add("Q1", f"r2_{d}_loss_svc", "octa500_3m", seed)
        add("Q5", "r2_units_all_svc", "octa500_3m", seed)
    return out


def say(msg: str) -> None:
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())} {msg}"
    print(line, flush=True)
    with open(LOGS / "queue.log", "a") as f:
        f.write(line + "\n")


def load1() -> float:
    return os.getloadavg()[0]


def other_torch_processes() -> list[tuple[int, str]]:
    """Processes that are not this queue's and have PyTorch loaded (any training on this machine has)."""
    found = []
    me = os.getpid()
    for p in Path("/proc").iterdir():
        if not p.name.isdigit() or int(p.name) == me:
            continue
        try:
            cmd = (p / "cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace")
            if "python" not in cmd:
                continue
            if int((p / "stat").read_text().rsplit(")", 1)[1].split()[1]) == me:  # a child of this queue
                continue
            maps = (p / "maps").read_text()
        except (OSError, ValueError, IndexError):
            continue
        if "libtorch" in maps:
            found.append((int(p.name), cmd[:160]))
    return found


def wait_for_a_free_machine(what: str) -> float:
    """Blocks until no PAUSE file lies there and no other process has PyTorch loaded. The load average is not a
    reason to wait any more (the coordinator's rule of 18:44 UTC). Returns the seconds waited."""
    t0 = time.time()
    said = None
    while True:
        load = load1()
        others = other_torch_processes()
        reason = "the file PAUSE" if (HERE / "PAUSE").exists() else f"another process with PyTorch: {others}" if others else None
        if reason is None:
            waited = time.time() - t0
            if said is not None:
                say(f"waited {waited:.0f} s before {what}; load average now {load:.2f}")
            return waited
        kind = reason.split(":")[0].split(" average")[0]
        if kind != said:
            say(f"waiting before {what}: {reason}")
            said = kind
        if (HERE / "STOP").exists():
            return time.time() - t0
        time.sleep(POLL_S)


def run(cmd: list[str], log_path: Path, env: dict) -> dict:
    with open(log_path, "a") as log:
        log.write(f"\n==== started {time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())} UTC, load average {load1():.2f} ====\n")
        log.flush()
        t0 = time.time()
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env, cwd=str(HERE))
        CHILD["proc"] = proc
        peak = load1()
        while True:
            pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid != 0:
                break
            peak = max(peak, load1())
            time.sleep(5.0)
        CHILD["proc"] = None
        code = os.waitstatus_to_exitcode(status)
        log.write(f"==== ended {time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())} UTC, exit {code} ====\n")
    return {"wall_s": round(time.time() - t0, 1), "cpu_user_s": round(usage.ru_utime, 1), "cpu_sys_s": round(usage.ru_stime, 1),
            "peak_rss_mb": round(usage.ru_maxrss / 1024.0, 1), "peak_load_seen": round(peak, 2), "exit": code}


CHILD: dict = {"proc": None}


def post_steps(env: dict) -> None:
    for script, args in (("rescore.py", ["--missing"]), ("report.py", [])):
        path = HERE / "code" / script
        if not path.exists():
            continue
        got = run([*NICE, str(PY), "-I", str(path), *args], LOGS / f"post__{script.removesuffix('.py')}.log", env)
        with open(LOGS / "queue_jobs.jsonl", "a") as f:
            f.write(json.dumps({"id": f"post__{script}", "ended": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), **got}) + "\n")
        if got["exit"] != 0:
            say(f"post step {script} FAILED (exit {got['exit']}); see logs/post__{script.removesuffix('.py')}.log; the queue goes on")
        elif got["wall_s"] > 20:
            say(f"post step {script}: {got['wall_s']:.0f} s, peak {got['peak_rss_mb']:.0f} MB")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only-seed", type=int, default=None)
    ap.add_argument("--max-jobs", type=int, default=0, help="stop after this many trainings (0: no limit)")
    args = ap.parse_args()
    LOGS.mkdir(parents=True, exist_ok=True)
    todo = [j for j in jobs() if args.only_seed is None or j["seed"] == args.only_seed]
    pending = [j for j in todo if not Path(j["record"]).exists()]
    if args.dry_run:
        for n, j in enumerate(todo, 1):
            print(f"{n:3d} {'done  ' if Path(j['record']).exists() else 'to run'} {j['question']} {j['id']}")
        print(f"{len(todo)} jobs, {len(todo) - len(pending)} have a record")
        return 0
    if LOCK.exists():
        try:
            pid = int(LOCK.read_text().strip())
            if Path(f"/proc/{pid}").exists() and "run_queue.py" in Path(f"/proc/{pid}/cmdline").read_bytes().decode(errors="replace"):
                print(f"another copy of the queue is running (pid {pid}); not started")
                return 2
        except (OSError, ValueError):
            pass
    LOCK.write_text(str(os.getpid()))
    env = dict(os.environ, OCTA_EVAL_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    say(f"queue started (pid {os.getpid()}): {len(todo)} jobs, {len(todo) - len(pending)} have a record, {len(pending)} to run; load average {load1():.2f}")
    try:
        if os.getsid(0) == os.getpid():  # only when the queue leads a session of its own (started with setsid): never another session's group
            Path("/proc/self/autogroup").write_text(str(AUTOGROUP_NICE))
            say(f"scheduling group of this queue: {Path('/proc/self/autogroup').read_text().strip()}")
        else:
            say("the queue does not lead a session of its own (start it with setsid): the weight of its scheduling group is left as it is")
    except OSError as exc:
        say(f"the weight of the queue's scheduling group could not be set ({exc}); the queue goes on")

    def stop(signum, frame) -> None:  # noqa: ANN001
        proc = CHILD["proc"]
        say(f"signal {signum}: the queue stops" + ("; the running job is ended and will be run again from its start" if proc else ""))
        if proc is not None:
            try:
                proc.terminate()
            except OSError:
                pass
        LOCK.unlink(missing_ok=True)
        sys.exit(1)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    failed: list[str] = []
    done = 0
    waited_total = 0.0
    for job in pending:
        if (HERE / "STOP").exists():
            say("the file STOP lies there: the queue ends before its next job")
            break
        if Path(job["record"]).exists():
            say(f"skip   {job['id']}: has a record")
            continue
        waited_total += wait_for_a_free_machine(job["id"])
        if (HERE / "STOP").exists():
            say("the file STOP lies there: the queue ends before its next job")
            break
        post_steps(env)
        waited_total += wait_for_a_free_machine(job["id"])  # the machine is looked at again right before the training
        if (HERE / "STOP").exists():
            say("the file STOP lies there: the queue ends before its next job")
            break
        load = load1()
        say(f"start  {job['question']} {job['id']}; load average {load:.2f}")
        got = run(job["cmd"], LOGS / f"{job['id']}.log", env)
        line = {"id": job["id"], "question": job["question"], "set": job["set"], "test": job["test"], "seed": job["seed"],
                "ended": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), "load_at_start": round(load, 2), **got,
                "record_written": Path(job["record"]).exists()}
        with open(LOGS / "queue_jobs.jsonl", "a") as f:
            f.write(json.dumps(line) + "\n")
        ok = got["exit"] == 0 and line["record_written"]
        if not ok:
            failed.append(job["id"])
        say(f"{'done  ' if ok else 'FAILED'} {job['id']}: wall {got['wall_s']:.0f} s, cpu {got['cpu_user_s'] + got['cpu_sys_s']:.0f} s, peak {got['peak_rss_mb']:.0f} MB, "
            f"peak load seen {got['peak_load_seen']:.2f}, exit {got['exit']}, record {'written' if line['record_written'] else 'MISSING'}")
        done += 1
        if args.max_jobs and done >= args.max_jobs:
            say(f"--max-jobs {args.max_jobs} reached")
            break
    waited_total += wait_for_a_free_machine("the closing steps")
    post_steps(env)
    left = [j["id"] for j in todo if not Path(j["record"]).exists()]
    say(f"queue ended: {done} trainings run, {len(failed)} failed {failed if failed else ''}, {len(left)} jobs without a record; waited {waited_total / 60.0:.0f} min for the machine in all")
    LOCK.unlink(missing_ok=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
