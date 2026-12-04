"""The queue of the trainings on the relabelled sets (grader experiment, stage 2), resumable, ONE job at a time.

    setsid python -I run_queue.py [--dry-run] [--check-sets] [--max-jobs N]

Built like the queue of the transfer experiment (octa/round2/judging/transfer/code/run_queue.py), whose functions
for the lock, the wait and the running of a child are taken over nearly word for word. What is the same:
  - a job is ONE training: one simulated set on one real test with one seed in the harness's development mode
    (`evaluate_simulated.py --dev --nets unet`, one thread), the harness as it is, the tag being the name of the set;
  - a job that has its record is not run again, so the queue can be started any number of times; a job that was
    cut is run again from its start;
  - one process of this queue at a time (lock file with the pid), one thread;
  - every training and every other step is started with `nice -n 5`; the load average is not waited for;
  - a training is never started beside another process that has PyTorch loaded (libtorch in its memory map);
  - the weight of the queue's own scheduling group (AUTOGROUP_NICE, see below), as the model queue sets it;
  - a file PAUSE in the runs folder holds the queue before its next start, a file STOP ends it after the running job;
  - the steps that keep the readings current run in the queue's own slot, if their scripts exist: code/rescore_g1.py
    --missing (it loads PyTorch), code/report_g1.py and code/chart_g1.py. (Changed at 23:10 on 3 December, see log.md:
    AFTER every training and at the end, no longer before a training, so that a training starts the moment the machine
    is free; and while the queue waits with a training for a foreign process that is a known READING of networks, its
    own readings run beside that reading. A TRAINING is still never started beside any process with PyTorch.)
What is different:
  - the jobs are read from code/jobs.json (written by code/make_jobs.py) anew before every job, in its order, so
    that the list can be added to while the queue runs;
  - at most MAX_TRAININGS trainings are ever started by this queue (counted in logs/queue_jobs.jsonl, over restarts);
  - `--check-sets` runs the harness's own check (`evaluate_simulated.py ... --check-only`: it loads PyTorch, trains
    nothing, reads no real picture and writes no record) for every set of the list, with the same wait, and writes
    out/harness_check.json; it trains nothing and ends;
  - two queues that look at the machine in the same second would both start. So 5 s and 10 s after every start this
    queue looks again, and if another process with PyTorch is there it ends its own child (nothing has been written
    by then), waits a random few seconds and for a free machine, and starts the job again; such a start is not a
    training (kind "gave_way" in the log). Later in a training, other processes with PyTorch that appear beside it
    can only be recorded: they are written into its line of the log.

Logs: logs/queue.log (text), logs/queue_jobs.jsonl (one line per finished job or step), logs/<job>.log.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
PY = OCTA / "eval" / "venv" / "bin" / "python"
CODE = OCTA / "eval" / "code"
HERE = OCTA / "grader" / "runs"
LOGS = HERE / "logs"
OUT = HERE / "out"
RUNS_DEV = OCTA / "eval" / "runs_dev"
LOCK = LOGS / "queue.lock"
JOBS = HERE / "code" / "jobs.json"

NICE = ["nice", "-n", "5"]
# As the model queue found (its log, 18:48 to 18:50 UTC): on this machine every session is a scheduling group of its
# own and `nice` orders processes within ONE session only, so `nice -n 5` against the other experiments' `nice 15`
# changes nothing between them. What gives a training the place that the rule "trainings at nice 5, everything else at
# nice 15" means is the weight of the queue's own group; the model queue wrote -5 into /proc/self/autogroup, and so
# does this one, when it leads a session of its own. Only this queue's session is touched; it ends with the queue.
AUTOGROUP_NICE = -5
POLL_S = 3.0
MAX_TRAININGS = 30
VERIFY = OCTA / "round2" / "judging" / "transfer" / "verify"  # the folder of the verification of the transfer experiment (another session)


def is_known_reading(pid: int) -> bool:
    """A foreign process that is known to READ networks and to train none: a script v<digit>...py of the verification of
    the transfer experiment, started in its folder (v4_rescore.py, v8_wrong.py: networks applied again from their weights).
    Its own trainings go through its retrain.py and the harness's evaluate_simulated.py, which this does not match."""
    try:
        cwd = os.readlink(f"/proc/{pid}/cwd")
        args = Path(f"/proc/{pid}/cmdline").read_bytes().split(b"\0")
    except OSError:
        return False
    scripts = [Path(a.decode(errors="replace")).name for a in args if a.endswith(b".py")]
    return cwd == str(VERIFY) and len(scripts) == 1 and re.fullmatch(r"v\d+\w*\.py", scripts[0]) is not None


def jobs() -> list[dict]:
    out = []
    for j in json.loads(JOBS.read_text()):
        job_id = f"{j['tag']}__{j['test']}__s{j['seed']}"
        out.append({**j, "id": job_id, "record": str(RUNS_DEV / f"dev__sim__{j['tag']}__{j['test']}__unet__s{j['seed']}.json"),
                    "cmd": [*NICE, str(PY), "-I", str(CODE / "evaluate_simulated.py"), "--set", j["set"], "--tag", j["tag"], "--nets", "unet", "--dev",
                            "--seeds", str(j["seed"]), "--tests", j["test"]]})
    ids = [j["id"] for j in out]
    assert len(ids) == len(set(ids)), "a job stands twice in jobs.json"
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


def wait_for_a_free_machine(what: str, env: dict | None = None) -> float:
    """Blocks until no PAUSE file lies there and no other process has PyTorch loaded. Returns the seconds waited.
    With `env`: while it waits for a foreign process that is a known READING (no training), the queue's own readings
    are brought up to date beside it, once per wait (a reading beside a reading; a TRAINING is never started so)."""
    t0 = time.time()
    said = None
    read_beside = False
    while True:
        others = other_torch_processes()
        if env is not None and others and not read_beside and not (HERE / "PAUSE").exists() and all(is_known_reading(pid) for pid, _ in others):
            read_beside = True
            say(f"waiting before {what}: a known reading of another session has PyTorch loaded ({[pid for pid, _ in others]}); the queue's own readings run beside it meanwhile")
            post_steps(env, beside_readings=True)
            continue
        reason = "the file PAUSE" if (HERE / "PAUSE").exists() else f"another process with PyTorch: {others}" if others else None
        if reason is None:
            waited = time.time() - t0
            if said is not None:
                say(f"waited {waited:.0f} s before {what}; load average now {load1():.2f}")
            return waited
        kind = reason.split(":")[0]
        if kind != said:
            say(f"waiting before {what}: {reason}")
            said = kind
        if (HERE / "STOP").exists():
            return time.time() - t0
        time.sleep(POLL_S)


CHILD: dict = {"proc": None}


def run(cmd: list[str], log_path: Path, env: dict, guard: bool = True) -> dict:
    with open(log_path, "a") as log:
        log.write(f"\n==== started {time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())} UTC, load average {load1():.2f} ====\n")
        log.flush()
        t0 = time.time()
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env, cwd=str(HERE))
        CHILD["proc"] = proc
        peak = load1()
        beside: dict[int, str] = {}
        yielded: list = []
        n = 0
        while True:
            pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid != 0:
                break
            peak = max(peak, load1())
            n += 1
            if guard and n in (2, 3):  # 5 s and 10 s after the start: did another queue start at the same moment? Then this one gives way.
                yielded = other_torch_processes()
                if yielded:
                    proc.terminate()
                    pid, status, usage = os.wait4(proc.pid, 0)
                    break
            elif n % 3 == 0:  # every 15 s: has another process with PyTorch appeared beside this one?
                for opid, ocmd in other_torch_processes():
                    beside.setdefault(opid, ocmd)
            time.sleep(5.0)
        CHILD["proc"] = None
        code = os.waitstatus_to_exitcode(status)
        log.write(f"==== ended {time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())} UTC, exit {code}"
                  + (f"; ENDED BY THE QUEUE in its first seconds, because another process with PyTorch had started at the same moment: {yielded}" if yielded else "") + " ====\n")
    return {"wall_s": round(time.time() - t0, 1), "cpu_user_s": round(usage.ru_utime, 1), "cpu_sys_s": round(usage.ru_stime, 1),
            "peak_rss_mb": round(usage.ru_maxrss / 1024.0, 1), "peak_load_seen": round(peak, 2), "exit": code, "gave_way": bool(yielded),
            "other_pytorch_processes_seen_beside_it": [f"{k}: {v}" for k, v in sorted(beside.items())]}


def give_way(what: str) -> None:
    """After a start that was taken back: say so and wait a random few seconds, so that two queues do not start together again."""
    import random

    pause = random.uniform(2.0, 8.0)
    say(f"gave way: {what} was ended in its first seconds because another process with PyTorch had started at the same moment; trying again in {pause:.0f} s or later")
    time.sleep(pause)


def jsonl(line: dict) -> None:
    with open(LOGS / "queue_jobs.jsonl", "a") as f:
        f.write(json.dumps(line) + "\n")


def trainings_started() -> int:
    log = LOGS / "queue_jobs.jsonl"
    if not log.exists():
        return 0
    return sum(1 for line in log.read_text().splitlines() if json.loads(line).get("kind") == "training")


PY_CHART = Path("/opt/vev/bin/python")  # the harness's environment has no matplotlib; the chart script reads results.json and nothing else


def post_steps(env: dict, beside_readings: bool = False, everything: bool = False) -> None:
    """The readings of the networks that have none yet, then the tables and the chart. `beside_readings`: started while a
    known reading of another session has PyTorch loaded (rescore_g1.py is told so and does not refuse; no giving way).
    `everything`: all missing readings, not only the next few."""
    more = {"MPLBACKEND": "Agg", **({"G1_BESIDE_READINGS": "1"} if beside_readings else {})}
    for script, args, python in (("rescore_g1.py", ["--missing"] + (["--max", "0"] if everything else []), PY), ("report_g1.py", [], PY), ("chart_g1.py", [], PY_CHART)):
        path = HERE / "code" / script
        if not path.exists():
            continue
        got = run([*NICE, str(python), "-I", str(path), *args], LOGS / f"post__{script.removesuffix('.py')}.log", dict(env, **more), guard=not beside_readings)
        jsonl({"id": f"post__{script}", "kind": "post", "ended": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), **got})
        if got["gave_way"]:
            give_way(f"the post step {script}")
            wait_for_a_free_machine("the rest of the post steps")
        elif got["exit"] != 0:
            say(f"post step {script} FAILED (exit {got['exit']}); see logs/post__{script.removesuffix('.py')}.log; the queue goes on")
        elif got["wall_s"] > 20:
            say(f"post step {script}: {got['wall_s']:.0f} s, peak {got['peak_rss_mb']:.0f} MB")


def check_sets(env: dict) -> int:
    """The harness's own check of every set of the list, with every test and seed it is listed for. Nothing is trained."""
    sets: dict[tuple[str, str], dict] = {}
    for j in jobs():
        s = sets.setdefault((j["set"], j["tag"]), {"tests": [], "seeds": []})
        if j["test"] not in s["tests"]:
            s["tests"].append(j["test"])
        if j["seed"] not in s["seeds"]:
            s["seeds"].append(j["seed"])
    doc = {"written": None, "command": "evaluate_simulated.py --set SET --tag TAG --nets unet --dev --seeds SEEDS --tests TESTS --check-only", "sets": []}
    bad = 0
    for (folder, tag), s in sets.items():
        wait_for_a_free_machine(f"the check of {tag}")
        log_path = LOGS / f"check__{tag}.log"
        size = log_path.stat().st_size if log_path.exists() else 0
        cmd = [*NICE, str(PY), "-I", str(CODE / "evaluate_simulated.py"), "--set", folder, "--tag", tag, "--nets", "unet", "--dev",
               "--seeds", ",".join(str(x) for x in s["seeds"]), "--tests", ",".join(s["tests"]), "--check-only"]
        got = run(cmd, log_path, env)
        while got["gave_way"]:
            give_way(f"the check of {tag}")
            wait_for_a_free_machine(f"the check of {tag}")
            size = log_path.stat().st_size
            got = run(cmd, log_path, env)
        text = log_path.read_text()[size:]
        lines = [x for x in text.splitlines() if x.strip() and not x.startswith("====")]
        warn = [x.strip() for x in lines if "WARNING" in x]
        jsonl({"id": f"check__{tag}", "kind": "check", "ended": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), **got})
        doc["sets"].append({"tag": tag, "set": folder, "tests": s["tests"], "seeds": s["seeds"], "exit": got["exit"], "warnings": warn, "output": lines})
        bad += got["exit"] != 0
        say(f"check  {tag} on {','.join(s['tests'])}: exit {got['exit']}" + (f"; {len(warn)} warning(s): {warn}" if warn else ""))
    doc["written"] = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())
    doc["passed"] = f"{len(doc['sets']) - bad} of {len(doc['sets'])}"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "harness_check.json").write_text(json.dumps(doc, indent=1))
    warned = sum(1 for x in doc["sets"] if x["warnings"])
    say(f"harness check: {doc['passed']} sets pass; {warned} with a warning")
    return 1 if bad else 2 if warned else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check-sets", action="store_true", help="run the harness's --check-only for every set of the list and end")
    ap.add_argument("--max-jobs", type=int, default=0, help="stop after this many trainings of this call (0: no limit but MAX_TRAININGS)")
    args = ap.parse_args()
    LOGS.mkdir(parents=True, exist_ok=True)
    todo = jobs()
    if args.dry_run:
        for n, j in enumerate(todo, 1):
            print(f"{n:3d} {'done  ' if Path(j['record']).exists() else 'to run'} {j.get('block', '')} {j['id']}")
        print(f"{len(todo)} jobs, {sum(Path(j['record']).exists() for j in todo)} have a record; {trainings_started()} trainings started so far (limit {MAX_TRAININGS})")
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
    say(f"queue started (pid {os.getpid()}{', --check-sets' if args.check_sets else ''}): {len(todo)} jobs, {sum(Path(j['record']).exists() for j in todo)} have a record; "
        f"{trainings_started()} trainings started so far (limit {MAX_TRAININGS}); load average {load1():.2f}")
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
    if args.check_sets:
        code = check_sets(env)
        LOCK.unlink(missing_ok=True)
        return code

    failed: list[str] = []
    tried: set[str] = set()
    done = 0
    waited_total = 0.0
    while True:
        if (HERE / "STOP").exists():
            say("the file STOP lies there: the queue ends before its next job")
            break
        pending = [j for j in jobs() if not Path(j["record"]).exists() and j["id"] not in tried]  # the list is read anew before every job
        if not pending:
            break
        if trainings_started() >= MAX_TRAININGS:
            say(f"{MAX_TRAININGS} trainings have been started by this queue: no further training; {len(pending)} jobs of the list are left without a record")
            break
        job = pending[0]
        waited_total += wait_for_a_free_machine(job["id"], env)  # the training starts the moment the machine is free; the readings come after it
        if (HERE / "STOP").exists():
            continue
        load = load1()
        say(f"start  {job.get('block', '')} {job['id']}; load average {load:.2f}")
        got = run(job["cmd"], LOGS / f"{job['id']}.log", env)
        if got["gave_way"]:  # no training: nothing was written, the job stays first in the list
            jsonl({"id": job["id"], "kind": "gave_way", "ended": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), **got})
            give_way(job["id"])
            continue
        tried.add(job["id"])
        line = {"id": job["id"], "kind": "training", "block": job.get("block"), "set": job["set"], "tag": job["tag"], "test": job["test"], "seed": job["seed"],
                "ended": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), "load_at_start": round(load, 2), **got, "record_written": Path(job["record"]).exists()}
        jsonl(line)
        ok = got["exit"] == 0 and line["record_written"]
        if not ok:
            failed.append(job["id"])
        say(f"{'done  ' if ok else 'FAILED'} {job['id']}: wall {got['wall_s']:.0f} s, cpu {got['cpu_user_s'] + got['cpu_sys_s']:.0f} s, peak {got['peak_rss_mb']:.0f} MB, "
            f"peak load seen {got['peak_load_seen']:.2f}, exit {got['exit']}, record {'written' if line['record_written'] else 'MISSING'}"
            + (f"; OTHER PYTORCH PROCESSES SEEN BESIDE IT: {got['other_pytorch_processes_seen_beside_it']}" if got["other_pytorch_processes_seen_beside_it"] else ""))
        done += 1
        # the readings of the new network, in the same slot: at once when no other process has PyTorch loaded or the only
        # ones are known readings of another session; otherwise they are left for a later slot
        others = other_torch_processes()
        if not others:
            post_steps(env)
        elif all(is_known_reading(pid) for pid, _ in others):
            post_steps(env, beside_readings=True)
        else:
            say(f"the readings are left for later: another process with PyTorch that is no known reading: {others}")
        if args.max_jobs and done >= args.max_jobs:
            say(f"--max-jobs {args.max_jobs} reached")
            break
    waited_total += wait_for_a_free_machine("the closing steps", env)
    post_steps(env, everything=True)
    left = [j["id"] for j in jobs() if not Path(j["record"]).exists()]
    say(f"queue ended: {done} trainings run in this call, {len(failed)} failed {failed if failed else ''}, {len(left)} jobs without a record; "
        f"{trainings_started()} trainings started in all; waited {waited_total / 60.0:.0f} min for the machine in all")
    LOCK.unlink(missing_ok=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
