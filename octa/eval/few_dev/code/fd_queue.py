"""The queue of the few-label test in its development form: resumable, ONE job at a time. It loads no PyTorch itself.

    setsid nohup PY -I -B fd_queue.py >> ../logs/queue.out 2>&1 &         the whole plan of the addendum, in its order
    PY -I -B fd_queue.py --dry-run                                        the jobs and which of them have a record
    PY -I -B fd_queue.py --blind-timing                                   what a training costs here (seconds only; see below)
    options: --max-jobs N   --max-minutes M   --no-group-weight   --only-test TEST

A job is ONE process (fd_run_one.py): a zero-shot reading of a saved network, or one training on k real images with
its scoring on the validation part and its record in runs/. The jobs and their order are those of the plan block of
addendum.md (fd_plan.jobs): test by test; within a test the zero-shot readings, then k in the plan's order, draw by
draw, the starts of one draw together. The queue REFUSES TO START without the addendum, when runs/ holds a record
that another addendum made, and when the planted tests (fd_tests.py, all eleven sections) do not hold on the code as it
is now: a guard is worth what its test is worth, so a file that was changed after the tests ran means the tests are
run again first (--untested starts it all the same and says so in the log).

Rules of the machine, kept here:
  - never two copies of the queue (logs/queue.lock with the pid); one job at a time, one thread;
  - a job is started only when no other process on the machine has PyTorch loaded (libtorch in /proc/<pid>/maps, as
    the transfer queue and the grader stage look); otherwise the queue waits and goes on when the machine is free.
    Two queues that look in the same second would both start: 5 s and 10 s after every start the queue looks again,
    and if another process with PyTorch is there it ends its own child (nothing has been written by then), waits a
    random few seconds and starts the job again. Later on, a process with PyTorch that appears beside a running
    training can only be written into the log, and is;
  - every job is started with `nice -n 5`, the table maker with `nice -n 15`;
  - `nice` orders nothing between sessions on this machine (every session is a scheduling group of its own:
    kernel.sched_autogroup_enabled = 1; found by the transfer stage, 3 December 18:48). What gives a training the
    place that "trainings at nice 5, everything else at nice 15" means is the weight of the queue's own group; like
    the two queues before it this one writes -5 into /proc/self/autogroup when it leads a session of its own
    (start it with setsid). Only this queue's session is touched and the setting ends with it; --no-group-weight
    leaves it alone;
  - a file PAUSE in few_dev/ holds the queue before its next start, a file STOP ends it after the running job;
  - a job that has its record is not run again, so the queue can be started any number of times; a job that was
    cut is run again from its start and gives the same record (same draw, same seed);
  - three failed jobs in a row end the queue: something is wrong, and its time is not to be burned.

After the last job of a block (the zero-shot readings of a test; one k of a test) the tables are written again
(fd_tables.py: results.md and results.json), so the first tables come early.

--blind-timing runs, through the same machinery, the code path of a cell on a draw of no plan for every test and
k = 1, 5, 20 and keeps nothing but seconds (logs/timing/blind.jsonl). It needs no addendum: it is how the plan was
sized before the rules were fixed.

Logs: logs/queue.log (a line with the clock at every start and end), logs/queue_jobs.jsonl (one line per job),
logs/jobs/<job>.log (what the job printed).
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402
import fd_machine  # noqa: E402
import fd_plan  # noqa: E402

NICE_JOB = ["nice", "-n", "5"]
NICE_OTHER = ["nice", "-n", "15"]
AUTOGROUP_NICE = -5  # as the transfer queue and the grader queue set it; see the top of the file
RUN_ONE = fd_paths.HERE / "fd_run_one.py"
TABLES = fd_paths.HERE / "fd_tables.py"
EXIT_BUSY = 75
MAX_FAILURES_IN_A_ROW = 3
BLIND_TESTS = ("giarratano", "octa500_3m", "rose1_svc", "rose1_dvc")
BLIND_KS = (1, 5, 20)
CHILD: dict = {"proc": None}


def say(msg: str) -> None:
    line = f"{fd_machine.utc()} {msg}"
    print(line, flush=True)
    fd_paths.LOGS.mkdir(parents=True, exist_ok=True)
    with open(fd_paths.LOGS / "queue.log", "a") as f:
        f.write(line + "\n")


def jsonl(line: dict) -> None:
    with open(fd_paths.LOGS / "queue_jobs.jsonl", "a") as f:
        f.write(json.dumps(line) + "\n")


def command(job: dict, child: Path = RUN_ONE) -> list[str]:
    cmd = [*NICE_JOB, str(fd_paths.PY), "-I", "-B", str(child), job["kind"], "--test", job["test"], "--init", job["init"]]
    if job["kind"] in ("few", "blind"):
        cmd += ["--k", str(job["k"])]
    if job["kind"] == "few":
        cmd += ["--draw", str(job["draw"])]
    if job["kind"] == "blind":
        cmd += ["--out", str(fd_paths.LOGS / "timing" / "blind.jsonl")]
    return cmd


def run(cmd: list[str], log_path: Path, env: dict, guard: bool = True) -> dict:
    """Start one child and wait for it. With `guard`, a child beside which another PyTorch process shows up in its
    first 10 s is ended (nothing has been written by then) and reported as gave_way."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "a") as log:
        log.write(f"\n==== started {fd_machine.utc()} UTC, load average {fd_machine.load1():.2f} ====\n")
        log.flush()
        t0 = time.time()
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env, cwd=str(fd_paths.ROOT))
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
                others = fd_machine.other_torch_processes(ignore_children_of=os.getpid())
                others = [(p, c) for p, c in others if p != proc.pid]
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
                  + (f"; ENDED BY THE QUEUE in its first seconds, because another process with PyTorch had started at the same moment: {yielded}" if yielded else "")
                  + " ====\n")
    return {"wall_s": round(time.time() - t0, 1), "cpu_user_s": round(usage.ru_utime, 1), "cpu_sys_s": round(usage.ru_stime, 1),
            "peak_rss_mb": round(usage.ru_maxrss / 1024.0, 1), "peak_load_seen": round(peak, 2), "exit": code, "gave_way": bool(yielded),
            "other_pytorch_processes_seen_beside_it": [f"{k}: {v}" for k, v in sorted(beside.items())]}


def write_tables(env: dict, why: str) -> None:
    if not TABLES.exists():
        return
    got = run([*NICE_OTHER, str(fd_paths.PY), "-I", "-B", str(TABLES)], fd_paths.LOGS / "tables.log", env, guard=False)
    jsonl({"id": "tables", "kind": "tables", "why": why, "ended": fd_machine.utc(), **got})
    say(f"tables {'written' if got['exit'] == 0 else 'FAILED (exit ' + str(got['exit']) + '; see logs/tables.log; the queue goes on)'} after {why}: {fd_paths.RESULTS_MD}")


def notes_seen(known: set[str]) -> None:
    for p in sorted(fd_paths.ROOT.glob("NOTE_FROM_THE_COORDINATOR_*.md")):
        if p.name not in known:
            known.add(p.name)
            say(f"A NOTE FROM THE COORDINATOR lies in the folder: {p.name}. The queue goes on; whoever runs this stage reads it and says so in log.md.")


def foreign_records(sha: str) -> list[str]:
    out = []
    for p in sorted(fd_paths.RUNS.glob("fewdev__*.json")):
        try:
            if json.loads(p.read_text()).get("addendum_sha256") != sha:
                out.append(p.name)
        except (OSError, ValueError):
            out.append(p.name + " (cannot be read)")
    return out


TEST_SECTIONS = ("guards", "tables", "queue", "harness", "guards_run", "same_twice", "planted", "rehearsal", "real_plan", "zero", "pilot")


def planted_tests(path: Path | None = None) -> tuple[bool, str]:
    """Do all sections of the planted tests hold on the code as it is now? (tests_out/results.json of the real folder)"""
    path = fd_paths.REAL_ROOT / "tests_out" / "results.json" if path is None else Path(path)
    if not path.exists():
        return False, f"the planted tests have no results ({path}): run code/fd_tests.py, then code/fd_tests.py real_plan zero pilot"
    sections = json.loads(path.read_text()).get("sections", {})
    missing = [s for s in TEST_SECTIONS if s not in sections]
    if missing:
        return False, f"sections of the planted tests that were not run: {missing}"
    failed = [f"{s}: {c['test'][:60]}" for s in TEST_SECTIONS for c in sections[s]["checks"] if not c["holds"]]
    if failed:
        return False, f"{len(failed)} checks of the planted tests do not hold: {failed[:3]}"
    now = fd_plan.code_hashes()
    stale = [s for s in TEST_SECTIONS if sections[s].get("code_sha256") != now]
    if stale:
        return False, f"a file of the code or of the harness has changed since these sections of the planted tests ran: {stale}; run them again"
    n = sum(len(sections[s]["checks"]) for s in TEST_SECTIONS)
    return True, f"the planted tests hold on this code: {n} of {n} checks in {len(TEST_SECTIONS)} sections (last ended {max(sections[s]['ended_utc'] for s in TEST_SECTIONS)} UTC)"


def block_of(job: dict) -> tuple:
    return (job["test"], "zero") if job["kind"] == "zero" else (job["test"], job["k"])


def take_lock() -> bool:
    lock = fd_paths.QUEUE_LOCK
    lock.parent.mkdir(parents=True, exist_ok=True)
    if lock.exists():
        try:
            pid = int(lock.read_text().strip())
            if Path(f"/proc/{pid}").exists() and "fd_queue.py" in Path(f"/proc/{pid}/cmdline").read_bytes().decode(errors="replace"):
                print(f"another copy of the queue is running (pid {pid}); not started")
                return False
        except (OSError, ValueError):
            pass
    lock.write_text(str(os.getpid()))
    return True


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--blind-timing", action="store_true", help="time the code path of a cell for every test and k; keeps seconds only; needs no addendum")
    ap.add_argument("--max-jobs", type=int, default=0, help="stop after this many jobs of this call (0: no limit)")
    ap.add_argument("--max-minutes", type=float, default=0.0, help="start no further job once this call has run for so many minutes (0: no limit)")
    ap.add_argument("--only-test", default=None, help="only the jobs of one test of the plan")
    ap.add_argument("--no-group-weight", action="store_true", help="leave the weight of the queue's scheduling group as it is")
    ap.add_argument("--untested", action="store_true", help="start although the planted tests do not hold on the code as it is (it is said in the log)")
    ap.add_argument("--child", type=Path, default=RUN_ONE, help="for the tests of the queue only: another script in the place of fd_run_one.py")
    ap.add_argument("--blind-inits", default="scratch", help="blind timing: the starts to time, separated by commas")
    args = ap.parse_args()
    if args.child != RUN_ONE and fd_paths.STRICT:
        ap.error("--child is for the tests of the queue, which run in a root of their own (FEW_DEV_ROOT)")
    fd_paths.LOGS.mkdir(parents=True, exist_ok=True)
    fd_paths.RUNS.mkdir(parents=True, exist_ok=True)

    if args.blind_timing:
        sha = None
        todo = [{"kind": "blind", "test": t, "k": k, "init": i, "id": f"blind__{t}__k{k}__{i}", "name": None}
                for t in BLIND_TESTS for k in BLIND_KS for i in args.blind_inits.split(",") if args.only_test in (None, t)]
        pending = list(todo)
    else:
        try:
            plan, sha = fd_plan.load()
        except (FileNotFoundError, ValueError) as exc:
            print(f"NOT STARTED: {exc}")
            return 2
        foreign = foreign_records(sha)
        if foreign:
            print(f"NOT STARTED: {len(foreign)} records in {fd_paths.RUNS} were made under another addendum than the one that lies there now "
                  f"({sha[:12]}): {foreign[:6]}{' ...' if len(foreign) > 6 else ''}. Records of two sets of rules are not pooled: move them away or restore their addendum.")
            return 2
        todo = [j for j in fd_plan.jobs(plan) if args.only_test in (None, j["test"])]
        pending = [j for j in todo if not (fd_paths.RUNS / f"{j['name']}.json").exists()]
    if args.dry_run:
        for n, j in enumerate(todo, 1):
            print(f"{n:3d} {'to run' if j in pending else 'done  '} {j['id']}")
        print(f"{len(todo)} jobs, {len(todo) - len(pending)} have a record" + (f"; addendum {sha}" if sha else ""))
        return 0
    tests_note = None
    if fd_paths.STRICT and not args.blind_timing:
        tested, tests_note = planted_tests()
        if not tested and not args.untested:
            print(f"NOT STARTED: {tests_note}")
            return 2
        if not tested:
            tests_note = "STARTED WITH --untested ALTHOUGH " + tests_note
    if not take_lock():
        return 2
    env = dict(os.environ, **fd_paths.THREAD_ENV, PYTHONDONTWRITEBYTECODE="1")
    say(f"queue started (pid {os.getpid()}{', BLIND TIMING' if args.blind_timing else ''}): {len(todo)} jobs, {len(todo) - len(pending)} have a record, {len(pending)} to run; "
        f"load average {fd_machine.load1():.2f}" + (f"; addendum SHA-256 {sha}" if sha else ""))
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
        fd_paths.QUEUE_LOCK.unlink(missing_ok=True)
        sys.exit(1)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    stop_file, pause_file = fd_paths.ROOT / "STOP", fd_paths.ROOT / "PAUSE"
    t_queue = time.time()
    failed: list[str] = []
    in_a_row = 0
    done = 0
    waited_total = 0.0
    notes: set[str] = set()
    ended_why = "every job has a record" if not args.blind_timing else "every timing run was made"
    index = 0
    busy_tries = 0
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
        if job["name"] and (fd_paths.RUNS / f"{job['name']}.json").exists():
            say(f"skip   {job['id']}: has a record")
            index += 1
            continue
        free, waited = fd_machine.wait_until_free(job["id"], say=say, ignore_children_of=os.getpid(), stop_file=stop_file, pause_file=pause_file)
        waited_total += waited
        if not free:
            continue  # the STOP file appeared while waiting: the top of the loop ends the queue
        load = fd_machine.load1()
        say(f"start  {job['id']}; load average {load:.2f}")
        got = run(command(job, args.child), fd_paths.LOGS / "jobs" / f"{job['id']}.log", env)
        line = {"id": job["id"], "kind": job["kind"], "test": job["test"], "k": job.get("k"), "draw": job.get("draw"), "init": job["init"],
                "ended": fd_machine.utc(), "load_at_start": round(load, 2), "addendum_sha256": sha, **got}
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
        written = job["name"] is None or (fd_paths.RUNS / f"{job['name']}.json").exists()
        ok = got["exit"] == 0 and written
        jsonl({**line, "record_written": written, "ok": ok})
        say(f"{'done  ' if ok else 'FAILED'} {job['id']}: wall {got['wall_s']:.0f} s, cpu {got['cpu_user_s'] + got['cpu_sys_s']:.0f} s, peak {got['peak_rss_mb']:.0f} MB, "
            f"peak load seen {got['peak_load_seen']:.2f}, exit {got['exit']}" + ("" if job["name"] is None else f", record {'written' if written else 'MISSING'}")
            + (f"; OTHER PYTORCH PROCESSES SEEN BESIDE IT: {got['other_pytorch_processes_seen_beside_it']}" if got["other_pytorch_processes_seen_beside_it"] else ""))
        done += 1
        index += 1
        if ok:
            in_a_row = 0
        else:
            failed.append(job["id"])
            in_a_row += 1
            if in_a_row >= MAX_FAILURES_IN_A_ROW:
                ended_why = f"{MAX_FAILURES_IN_A_ROW} jobs failed in a row: see logs/jobs/"
                break
        if not args.blind_timing and (index == len(pending) or block_of(pending[index]) != block_of(job)):
            write_tables(env, f"the block {block_of(job)[0]}, {'zero-shot readings' if job['kind'] == 'zero' else 'k = ' + str(job['k'])}")
    if not args.blind_timing:
        write_tables(env, "the end of the queue")
        left = [j["id"] for j in todo if not (fd_paths.RUNS / f"{j['name']}.json").exists()]
    else:
        left = []
    say(f"queue ended ({ended_why}): {done} jobs run in this call in {(time.time() - t_queue) / 60.0:.1f} min, {len(failed)} failed {failed if failed else ''}, "
        f"{len(left)} jobs of the plan without a record; waited {waited_total / 60.0:.1f} min for the machine in all")
    fd_paths.QUEUE_LOCK.unlink(missing_ok=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
