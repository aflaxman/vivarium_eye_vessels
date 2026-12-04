"""The queue of the trainings: resumable, ONE job at a time, and never beside another training on the machine. No PyTorch here.

    setsid nohup EVAL_PY -I -B code/tt_queue.py >> logs/queue.out 2>&1 < /dev/null &      the whole plan of the addendum
    EVAL_PY -I -B code/tt_queue.py --dry-run                                               the jobs and which have a record
    options: --max-jobs N   --max-minutes M   --no-group-weight   --untested

After the model of the few-label test's queue (eval/few_dev/code/fd_queue.py). A job is ONE process (tt_run_one.py):
first the readings of the saved networks of the existing sets of the same recipe (the reference rows; no training),
then the trainings in the plan's order: seed 0 of every set (test by test; U, S, B*), then seed 1, then seed 2. The
queue REFUSES TO START without the addendum, when runs/ holds a record that another addendum made, and when the planted
tests (tt_tests.py) do not hold on the code as it is now.

Rules of the machine, kept here:
  - never two copies of the queue (logs/queue.lock with the pid); one job at a time, one thread;
  - while the queue of the few-label test (fd_queue.py) is running this queue starts nothing, not even in a gap
    between two of its jobs: that queue has priority;
  - a job is started only when no other process on the machine has PyTorch loaded (libtorch in /proc/<pid>/maps);
    otherwise the queue waits (so also for the verifier of the few-label test) and goes on when the machine is free. Two queues that look in the same second would both start: 5 s and 10 s after every start the
    queue looks again, and if another process with PyTorch is there it ends its own child (nothing has been written by
    then), waits a random few seconds and starts the job again. Later on, a process with PyTorch that appears beside a
    running training can only be written into the log, and is;
  - every job is started with `nice -n 5`, the table maker with `nice -n 15`;
  - like the queues before it, this one writes -5 into /proc/self/autogroup when it leads a session of its own (start
    it with setsid): `nice` orders nothing between sessions on this machine, the weight of the session's group does;
  - a file PAUSE in the folder holds the queue before its next start, a file STOP ends it after the running job;
  - a job that has its record is not run again; a job that was cut is run again from its start and gives the same
    record (same set, same seed, one thread);
  - three failed jobs in a row end the queue.
After the reference rows, after every pass of a seed and at the end the tables are written again (tt_tables.py).
Logs: logs/queue.log, logs/queue_jobs.jsonl, logs/jobs/<job>.log.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import signal
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tt_paths as tp  # noqa: E402
import tt_plan  # noqa: E402

sys.path.insert(0, str(tt_plan.FEW_DEV_CODE))
import fd_machine  # noqa: E402  (the few-label test's; no PyTorch, writes nothing)

NICE_JOB, NICE_OTHER = ["nice", "-n", "5"], ["nice", "-n", "15"]
AUTOGROUP_NICE = -5
RUN_ONE, TABLES = HERE / "tt_run_one.py", HERE / "tt_tables.py"
EXIT_BUSY = 75
MAX_FAILURES_IN_A_ROW = 3
TEST_SECTIONS = ("rule", "guards", "queue", "equiv", "planted")
THREAD_ENV = {"OCTA_EVAL_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
CHILD: dict = {"proc": None}


def say(msg: str) -> None:
    line = f"{fd_machine.utc()} {msg}"
    print(line, flush=True)
    tt_plan.LOGS.mkdir(parents=True, exist_ok=True)
    with open(tt_plan.LOGS / "queue.log", "a") as f:
        f.write(line + "\n")


def jsonl(line: dict) -> None:
    with open(tt_plan.LOGS / "queue_jobs.jsonl", "a") as f:
        f.write(json.dumps(line) + "\n")


def all_jobs(plan: dict) -> list[dict]:
    out = []
    for test in plan["tests"]:
        ref = (plan.get("reference") or {}).get(test)
        for seed in (ref or {}).get("seeds", []):
            name = f"reference__{ref['tag']}__{test}__{tt_plan.NET}__s{seed}"
            out.append({"kind": "reference", "test": test, "tag": ref["tag"], "seed": seed, "name": name, "id": name, "block": "reference"})
    for job in tt_plan.jobs(plan):
        out.append({**job, "kind": "train", "block": f"seed {job['seed']}"})
    return out


def command(job: dict, child: Path = RUN_ONE) -> list[str]:
    cmd = [*NICE_JOB, str(tp.EVAL_PY), "-I", "-B", str(child), job["kind"], "--test", job["test"], "--seed", str(job["seed"])]
    return cmd + (["--root", job["root"]] if job["kind"] == "train" else ["--tag", job["tag"]])


def run(cmd: list[str], log_path: Path, env: dict, guard: bool = True) -> dict:
    """Start one child and wait for it. With `guard`, a child beside which another PyTorch process shows up in its
    first 10 s is ended (nothing has been written by then) and reported as gave_way."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "a") as log:
        log.write(f"\n==== started {fd_machine.utc()} UTC, load average {fd_machine.load1():.2f} ====\n")
        log.flush()
        t0 = time.time()
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env, cwd=str(tt_plan.ROOT))
        CHILD["proc"] = proc
        peak = fd_machine.load1()
        beside: dict[int, str] = {}
        yielded: list = []
        n = 0
        while True:
            pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid != 0:
                break
            peak = max(peak, fd_machine.load1())
            n += 1
            if n % 5 == 0:  # every 5 s
                others = [(p, c) for p, c in fd_machine.other_torch_processes(ignore_children_of=os.getpid()) if p != proc.pid]
                if guard and n in (5, 10) and others:
                    yielded = others
                    proc.terminate()
                    pid, status, usage = os.wait4(proc.pid, 0)
                    break
                for opid, ocmd in others:
                    beside.setdefault(opid, ocmd)
            time.sleep(1.0)
        CHILD["proc"] = None
        code = os.waitstatus_to_exitcode(status)
        log.write(f"==== ended {fd_machine.utc()} UTC, exit {code}"
                  + (f"; ENDED BY THE QUEUE in its first seconds, because another process with PyTorch had started at the same moment: {yielded}" if yielded else "") + " ====\n")
    return {"wall_s": round(time.time() - t0, 1), "cpu_user_s": round(usage.ru_utime, 1), "cpu_sys_s": round(usage.ru_stime, 1), "peak_rss_mb": round(usage.ru_maxrss / 1024.0, 1),
            "peak_load_seen": round(peak, 2), "exit": code, "gave_way": bool(yielded), "other_pytorch_processes_seen_beside_it": [f"{k}: {v}" for k, v in sorted(beside.items())]}


def write_tables(env: dict, why: str) -> None:
    if not TABLES.exists():
        return
    got = run([*NICE_OTHER, str(tp.EVAL_PY), "-I", "-B", str(TABLES)], tt_plan.LOGS / "tables.log", env, guard=False)
    jsonl({"id": "tables", "kind": "tables", "why": why, "ended": fd_machine.utc(), **got})
    say(f"tables {'written' if got['exit'] == 0 else 'FAILED (exit ' + str(got['exit']) + '; see logs/tables.log; the queue goes on)'} after {why}: {tt_plan.TABLES_MD}")


def notes_seen(known: set[str]) -> None:
    for p in sorted(tp.HOME.parent.glob("NOTE_FROM_THE_COORDINATOR_*.md")):
        if p.name not in known:
            known.add(p.name)
            say(f"A NOTE FROM THE COORDINATOR lies in the folder: {p.name}. The queue goes on; whoever runs this stage reads it and says so in log.md.")


def foreign_records(sha: str) -> list[str]:
    out = []
    for p in sorted(tt_plan.RUNS.glob("*.json")):
        try:
            if json.loads(p.read_text()).get("addendum_sha256") != sha:
                out.append(p.name)
        except (OSError, ValueError):
            out.append(p.name + " (cannot be read)")
    return out


def planted_tests() -> tuple[bool, str]:
    """Do the planted tests hold on the code as it is now? (tests_out/results.json of the real folder)"""
    path = tt_plan.TESTS_OUT / "results.json"
    if not path.exists():
        return False, f"the planted tests have no results ({path}): run code/tt_tests.py"
    sections = json.loads(path.read_text()).get("sections", {})
    missing = [s for s in TEST_SECTIONS if s not in sections]
    if missing:
        return False, f"sections of the planted tests that were not run: {missing}"
    failed = [f"{s}: {c['test'][:60]}" for s in TEST_SECTIONS for c in sections[s]["checks"] if not c["holds"]]
    if failed:
        return False, f"{len(failed)} checks of the planted tests do not hold: {failed[:3]}"
    now = tt_plan.code_hashes()
    stale = [s for s in TEST_SECTIONS if sections[s].get("code_sha256") != now]
    if stale:
        return False, f"a file of the code, of the few-label test's guards or of the harness has changed since these sections of the planted tests ran: {stale}; run them again"
    n = sum(len(sections[s]["checks"]) for s in TEST_SECTIONS)
    return True, f"the planted tests hold on this code: {n} of {n} checks in {len(TEST_SECTIONS)} sections (last ended {max(sections[s]['ended_utc'] for s in TEST_SECTIONS)} UTC)"


def priority_queues() -> list[tuple[int, str]]:
    """Queues that have priority over this one and are running: the queue of the few-label test (fd_queue.py). While
    one runs, this queue starts nothing, not even in a gap between two of its jobs."""
    out = []
    for p in Path("/proc").iterdir():
        if not p.name.isdigit() or int(p.name) == os.getpid():
            continue
        try:
            cmd = (p / "cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace").strip()
        except OSError:
            continue
        few_label_queue = "fd_queue.py" in cmd or ("/octa/eval/few" in cmd and "queue" in cmd)  # the queue of the few-label test, or one of the same stage under another name
        if few_label_queue and "--dry-run" not in cmd and "tt_queue.py" not in cmd and "tt_tests.py" not in cmd:
            out.append((int(p.name), cmd[:160]))
    return sorted(out)


def wait_for_priority(stop_file: Path) -> float:
    t0, said = time.time(), False
    while True:
        others = priority_queues()
        if not others or stop_file.exists():
            if said:
                say(f"waited {time.time() - t0:.0f} s for a queue that has priority")
            return time.time() - t0
        if not said:
            say(f"waiting: a queue that has priority is running: {others}")
            said = True
        time.sleep(5.0)


def take_lock() -> bool:
    lock = tt_plan.QUEUE_LOCK
    lock.parent.mkdir(parents=True, exist_ok=True)
    if lock.exists():
        try:
            pid = int(lock.read_text().strip())
            if Path(f"/proc/{pid}").exists() and "tt_queue.py" in Path(f"/proc/{pid}/cmdline").read_bytes().decode(errors="replace"):
                print(f"another copy of the queue is running (pid {pid}); not started")
                return False
        except (OSError, ValueError):
            pass
    lock.write_text(str(os.getpid()))
    return True


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--max-jobs", type=int, default=0)
    ap.add_argument("--max-minutes", type=float, default=0.0)
    ap.add_argument("--no-group-weight", action="store_true")
    ap.add_argument("--untested", action="store_true", help="start although the planted tests do not hold on the code as it is (it is said in the log)")
    ap.add_argument("--child", type=Path, default=RUN_ONE, help="for the tests of the queue only: another script in the place of tt_run_one.py")
    args = ap.parse_args()
    if args.child != RUN_ONE and tt_plan.STRICT:
        ap.error("--child is for the tests of the queue, which run in a root of their own (TBT_ROOT)")
    tt_plan.LOGS.mkdir(parents=True, exist_ok=True)
    tt_plan.RUNS.mkdir(parents=True, exist_ok=True)
    try:
        plan, sha = tt_plan.load()
    except (FileNotFoundError, ValueError) as exc:
        print(f"NOT STARTED: {exc}")
        return 2
    foreign = foreign_records(sha)
    if foreign:
        print(f"NOT STARTED: {len(foreign)} records in {tt_plan.RUNS} were made under another addendum than the one that lies there now ({sha[:12]}): {foreign[:6]}. "
              "Records of two sets of rules are not pooled: move them away or restore their addendum.")
        return 2
    todo = all_jobs(plan)
    pending = [j for j in todo if not (tt_plan.RUNS / f"{j['name']}.json").exists()]
    if args.dry_run:
        for n, j in enumerate(todo, 1):
            print(f"{n:3d} {'to run' if j in pending else 'done  '} {j['id']}")
        print(f"{len(todo)} jobs, {len(todo) - len(pending)} have a record; addendum {sha}")
        return 0
    tests_note = None
    if tt_plan.STRICT:
        tested, tests_note = planted_tests()
        if not tested and not args.untested:
            print(f"NOT STARTED: {tests_note}")
            return 2
        if not tested:
            tests_note = "STARTED WITH --untested ALTHOUGH " + tests_note
    if not take_lock():
        return 2
    env = dict(os.environ, **THREAD_ENV, PYTHONDONTWRITEBYTECODE="1")
    say(f"queue started (pid {os.getpid()}): {len(todo)} jobs, {len(todo) - len(pending)} have a record, {len(pending)} to run; load average {fd_machine.load1():.2f}; addendum SHA-256 {sha}")
    if tests_note:
        say(tests_note)
    try:
        if args.no_group_weight:
            say(f"the weight of the queue's scheduling group is left as it is (--no-group-weight): {Path('/proc/self/autogroup').read_text().strip()}")
        elif os.getsid(0) == os.getpid():  # only when the queue leads a session of its own (setsid): never another session's group
            Path("/proc/self/autogroup").write_text(str(AUTOGROUP_NICE))
            say(f"scheduling group of this queue: {Path('/proc/self/autogroup').read_text().strip()}")
        else:
            say("the queue does not lead a session of its own (start it with setsid): the weight of its scheduling group is left as it is")
    except OSError as exc:
        say(f"the weight of the queue's scheduling group could not be read or set ({exc}); the queue goes on")

    def stop(signum, frame) -> None:  # noqa: ANN001
        proc = CHILD["proc"]
        say(f"signal {signum}: the queue stops" + ("; the running job is ended and will be run again from its start" if proc else ""))
        if proc is not None:
            try:
                proc.terminate()
            except OSError:
                pass
        tt_plan.QUEUE_LOCK.unlink(missing_ok=True)
        sys.exit(1)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    stop_file, pause_file = tt_plan.ROOT / "STOP", tt_plan.ROOT / "PAUSE"
    t_queue = time.time()
    failed: list[str] = []
    in_a_row = done = busy_tries = index = 0
    waited_total = 0.0
    notes: set[str] = set()
    ended_why = "every job has a record"
    while index < len(pending):
        job = pending[index]
        notes_seen(notes)
        if stop_file.exists():
            ended_why = "the file STOP lies there"
            break
        if args.max_minutes and (time.time() - t_queue) / 60.0 >= args.max_minutes:
            ended_why = f"--max-minutes {args.max_minutes:g} reached"
            break
        if args.max_jobs and done >= args.max_jobs:
            ended_why = f"--max-jobs {args.max_jobs} reached"
            break
        if (tt_plan.RUNS / f"{job['name']}.json").exists():
            say(f"skip   {job['id']}: has a record")
            index += 1
            continue
        if tt_plan.STRICT or args.child == RUN_ONE or not os.environ.get("TBT_TEST_NO_WAIT"):  # only the test of the queue with its stand-in child (no PyTorch) does not wait
            waited_total += wait_for_priority(stop_file)
            free, waited = fd_machine.wait_until_free(job["id"], say=say, ignore_children_of=os.getpid(), stop_file=stop_file, pause_file=pause_file)
            waited_total += waited
            if not free:
                continue  # the STOP file appeared while waiting: the top of the loop ends the queue
        load = fd_machine.load1()
        say(f"start  {job['id']}; load average {load:.2f}")
        got = run(command(job, args.child), tt_plan.LOGS / "jobs" / f"{job['id']}.log", env)
        line = {"id": job["id"], "kind": job["kind"], "test": job["test"], "root": job.get("root"), "seed": job["seed"], "ended": fd_machine.utc(), "load_at_start": round(load, 2),
                "addendum_sha256": sha, **got}
        if got["gave_way"]:
            jsonl({**line, "kind": "gave_way"})
            pause = random.uniform(2.0, 8.0)
            say(f"gave way: {job['id']} was ended in its first seconds because another process with PyTorch had started at the same moment "
                f"({got['other_pytorch_processes_seen_beside_it'] or 'see its log'}); trying again in {pause:.0f} s or later")
            time.sleep(pause)
            continue
        if got["exit"] == EXIT_BUSY and busy_tries < 5:
            busy_tries += 1
            jsonl({**line, "kind": "busy"})
            say(f"not run {job['id']}: the machine or the lock of this stage was not free in time (try {busy_tries} of 5); waiting and trying again")
            time.sleep(10.0)
            continue
        busy_tries = 0
        written = (tt_plan.RUNS / f"{job['name']}.json").exists()
        ok = got["exit"] == 0 and written
        jsonl({**line, "record_written": written, "ok": ok})
        say(f"{'done  ' if ok else 'FAILED'} {job['id']}: wall {got['wall_s']:.0f} s, cpu {got['cpu_user_s'] + got['cpu_sys_s']:.0f} s, peak {got['peak_rss_mb']:.0f} MB, "
            f"peak load seen {got['peak_load_seen']:.2f}, exit {got['exit']}, record {'written' if written else 'MISSING'}"
            + (f"; OTHER PYTORCH PROCESSES SEEN BESIDE IT: {got['other_pytorch_processes_seen_beside_it']}" if got["other_pytorch_processes_seen_beside_it"] else ""))
        done += 1
        index += 1
        if ok:
            in_a_row = 0
        else:
            failed.append(job["id"])
            in_a_row += 0 if job["kind"] == "reference" else 1  # a reference reading that fails is reported; it is no training and does not end the queue
            if in_a_row >= MAX_FAILURES_IN_A_ROW:
                ended_why = f"{MAX_FAILURES_IN_A_ROW} jobs failed in a row: see logs/jobs/"
                break
        if index == len(pending) or pending[index]["block"] != job["block"]:
            write_tables(env, f"the block '{job['block']}'")
    write_tables(env, "the end of the queue")
    left = [j["id"] for j in todo if not (tt_plan.RUNS / f"{j['name']}.json").exists()]
    say(f"queue ended ({ended_why}): {done} jobs run in this call in {(time.time() - t_queue) / 60.0:.1f} min, {len(failed)} failed {failed if failed else ''}, "
        f"{len(left)} jobs of the plan without a record; waited {waited_total / 60.0:.1f} min for the machine in all")
    tt_plan.QUEUE_LOCK.unlink(missing_ok=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
