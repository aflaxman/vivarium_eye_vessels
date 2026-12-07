"""The queue of the experiment with a wider network (E35): resumable, ONE job at a time. It loads no PyTorch itself.

    setsid nohup PY -I -B code/lg_queue.py >> logs/queue.out 2>&1 < /dev/null &      the whole plan of the addendum, in its order
    setsid nohup PY -I -B code/lg_queue.py --gate >> logs/queue.out 2>&1 < /dev/null &   block G0 (the gate) alone, then it ends
    PY -I -B code/lg_queue.py --dry-run                                               the jobs, which of them have a record, the blocks and their minutes
    options: --max-jobs N   --max-minutes M
(code/lg_gate.sh and code/lg_start.sh are these two starts.)

A copy of eval/draws/build/code/dr_queue.py (the fourth few-label experiment's queue), changed for this plan; what
differs is listed in ../log.md and logs/diff_lg_queue.txt. The jobs, in order: block G0, THE GATE (the planted tests that
load PyTorch, lg_tests_torch.py, one process, no training; the small from-scratch cell that must be the fourth
experiment's record; the same cell from an untrained file; the small network pre-trained on U with seed 0, which must be
the saved file; the two wide from-scratch cells; then the gate's check, lg_tests.py gate, no PyTorch); block P1, the
pre-trainings (after the first, the wider network on U with seed 0, its stop rule: lg_tests.py pregate); block Z, the
readings with no label; then the blocks of trainings on real labels. The queue REFUSES TO START without the addendum,
when runs/ holds a record that another addendum made or a cell that did not come out as the earlier experiment's record,
and when the planted tests without PyTorch (lg_tests.py guards plan queue) do not hold on the code and the addendum as
they are now; it ENDS when its planted tests with PyTorch, the gate, the stop rule of the first wide pre-training or a
reading of block Z do not hold, and when a cell that an earlier experiment holds is not that record again.

Rules of the machine, kept here:
  - never two copies of this queue (logs/queue.lock with the pid); one job at a time, one thread;
  - PRIORITY: while a process whose OWN SCRIPT is fd_queue.py is alive (the third few-label experiment's queue), this
    queue starts nothing. A queue with priority is known by the script name of a Python process alone (script_of()):
    never by a word in a path or in the text of a shell command, so that no waiting command of anybody can be taken
    for one;
  - a job is started only when no other process on the machine has PyTorch loaded (libtorch in /proc/<pid>/maps, as
    every queue of this project looks);
  - two queues that look in the same second would both start: 5 s and 10 s after every start the queue looks again,
    and if another process with PyTorch is there it ends its own child (nothing has been written by then), waits a
    random few seconds and starts the job again;
  - after each of its jobs the turn is given back: if another queue is on the machine and no queue with priority is
    alive already, this queue waits up to 30 s for another process to load PyTorch before it looks again;
  - every job is started with `nice -n 5`, the checks without PyTorch and the table maker with `nice -n 15`; no child
    may pass 6 GB of address space (RLIMIT_AS); a child that runs longer than THE TIME LIMIT OF ITS KIND (the plan's
    time_limit_s: a cell, a cell with twice the steps, a pre-training, the readings, the planted tests) is ended and
    counts as failed;
  - THE WEIGHT OF THE QUEUE'S SCHEDULING GROUP IS LEFT ALONE (item 16 of FOR_THE_FINAL_COMPARISON.md): nothing is
    written into /proc/self/autogroup; the queue only says what it finds there;
  - a file PAUSE in the folder holds the queue before its next start, a file STOP ends it after the running job;
  - a job that has its record is not run again, so the queue can be started any number of times; a job that was cut
    is run again from its start and gives the same record (same draw, same seed);
  - three failed jobs in a row end the queue;
  - THE BUDGET of the addendum: before the first job of a block (and again when a call of the queue comes back into a
    block that it left unfinished) the queue adds the planned seconds of the block's jobs that have no record to the
    wall seconds of every process of its own that loaded PyTorch so far (logs/queue_jobs.jsonl, all calls, whatever
    the end of the process); if the sum is over the plan's budget_minutes the queue ends there, and that block and
    the blocks after it are not run.
After the last job of a block the tables are written again (lg_tables.py), if that file is there.
Logs: logs/queue.log (a line with the clock at every start and end), logs/queue_jobs.jsonl (one line per job),
logs/jobs/<job>.log (what the job printed).
"""
from __future__ import annotations

import argparse
import json
import os
import random
import resource
import signal
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402
import fd_machine  # noqa: E402
import fd_plan  # noqa: E402

NICE_JOB = ["nice", "-n", "5"]
NICE_OTHER = ["nice", "-n", "15"]
RUN_ONE = fd_paths.HERE / "fd_run_one.py"
TABLES = fd_paths.HERE / "lg_tables.py"
TESTS_TORCH = fd_paths.HERE / "lg_tests_torch.py"
TESTS = fd_paths.HERE / "lg_tests.py"
PRIORITY_SCRIPT = "fd_queue.py"  # the third few-label experiment's queue
TURN_SCRIPTS = ("fe_turns.py",)  # scripts that run another queue in turns and are no queue by their name
TURN_WAIT_S = 30.0  # how long this queue waits, after a job of its own, for another queue to start its job
LOOK_S = 1.0  # how often this queue looks while it waits
AS_LIMIT_BYTES = 6_000_000 * 1024  # as `ulimit -v 6000000`
CHECK_TIMEOUT_S = 600.0  # the checks without PyTorch and the table maker
EXIT_BUSY, EXIT_NOT_AGAIN = 75, 4
MAX_FAILURES_IN_A_ROW = 3
SECTIONS_BEFORE = ("guards", "plan", "queue")  # without PyTorch: run by hand before the queue; the queue refuses to start without them
SECTIONS_TORCH = ("refusals", "weights", "counts")  # lg_tests_torch.py: the first job of the gate
TEST_SECTIONS = SECTIONS_BEFORE + SECTIONS_TORCH + ("gate", "pregate")
COUNTED = ("tests", "few", "zero", "pre")  # the kinds of jobs that load PyTorch: their planned seconds enter the budget rule
NOT_SPENT = ("tables", "compare", "busy")  # lines of the job log of processes that did not load PyTorch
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


def script_of(argv: list[str]) -> str | None:
    """The file name of the script that a Python process runs, from its arguments alone: the first argument after the
    interpreter that is no option. None for another program (a shell whose command text names a script is no Python
    process), for `python -c ...`, for `python -m ...` and for an interpreter without a script."""
    if not argv or not Path(argv[0]).name.startswith("python"):
        return None
    i = 1
    while i < len(argv):
        a = argv[i]
        if a in ("-c", "-m"):
            return None
        if a in ("-W", "-X"):  # options that take a value of their own
            i += 2
            continue
        if a.startswith("-") and a != "-":
            i += 1
            continue
        return Path(a).name
    return None


def is_priority(argv: list[str]) -> bool:
    return script_of(argv) == PRIORITY_SCRIPT and "--dry-run" not in argv


def is_other_queue(argv: list[str]) -> bool:
    s = script_of(argv)
    return s is not None and (s.endswith("queue.py") or s in TURN_SCRIPTS) and "--dry-run" not in argv


def python_processes() -> list[tuple[int, list[str]]]:
    out = []
    me = os.getpid()
    for p in Path("/proc").iterdir():
        if not p.name.isdigit() or int(p.name) == me:
            continue
        try:
            argv = [a for a in (p / "cmdline").read_bytes().decode(errors="replace").split("\0") if a]
        except OSError:
            continue
        if argv:
            out.append((int(p.name), argv))
    return out


def priority_queues() -> list[tuple[int, str]]:
    """Queues that have priority over this one and are alive: Python processes whose own script is fd_queue.py."""
    return sorted((pid, " ".join(argv)[-110:]) for pid, argv in python_processes() if is_priority(argv))


def other_queues() -> list[tuple[int, str]]:
    """Every other queue on the machine: Python processes whose own script has a name that ends in queue.py, or is fe_turns.py."""
    return sorted((pid, " ".join(argv)[-110:]) for pid, argv in python_processes() if is_other_queue(argv))


def wait_for_the_machine(what: str, stop_file: Path, pause_file: Path) -> tuple[bool, float]:
    """Wait until no queue with priority is alive, no other process has PyTorch loaded and no PAUSE file lies there.
    Returns (free, seconds waited); free is False when the STOP file appeared while waiting."""
    t0, said = time.time(), None
    while True:
        first = priority_queues()
        second = [] if first else fd_machine.other_torch_processes(ignore_children_of=os.getpid())
        reason = (f"a queue with priority is alive: {first}" if first else f"another process has PyTorch loaded: {second}" if second
                  else "the file PAUSE" if pause_file.exists() else None)
        if reason is None:
            waited = time.time() - t0
            if said is not None:
                say(f"waited {waited:.0f} s before {what}; load average now {fd_machine.load1():.2f}")
            return True, waited
        kind = reason.split(":")[0]
        if kind != said:
            say(f"waiting before {what}: {reason}")
            said = kind
        if stop_file.exists():
            return False, time.time() - t0
        time.sleep(LOOK_S)


def give_turn() -> float:
    """After a job of this queue the next turn is another queue's, if one is there. A queue with priority that is alive
    already is waited for by wait_for_the_machine(); otherwise wait until another process has PyTorch loaded or a
    queue with priority has come alive, at most TURN_WAIT_S seconds. Returns the seconds waited."""
    if priority_queues() or not other_queues():
        return 0.0
    t0 = time.time()
    while time.time() - t0 < TURN_WAIT_S:
        if priority_queues() or fd_machine.other_torch_processes(ignore_children_of=os.getpid()):
            return time.time() - t0
        time.sleep(0.5)
    say(f"another queue is on the machine ({other_queues()}) but started no job within {TURN_WAIT_S:.0f} s of the end of mine; this queue goes on")
    return time.time() - t0


def command(job: dict) -> list[str]:
    if job["kind"] == "tests":
        return [*NICE_JOB, str(fd_paths.PY), "-I", "-B", str(TESTS_TORCH)]
    if job["kind"] == "compare":
        return [*NICE_OTHER, str(fd_paths.PY), "-I", "-B", str(TESTS), job["section"]]
    head = [*NICE_JOB, str(fd_paths.PY), "-I", "-B", str(RUN_ONE), job["kind"], "--net", job["net"], "--test", job["test"]]
    if job["kind"] == "zero":
        return [*head, "--init", job["init"]]
    if job["kind"] == "pre":
        return [*head, "--set", job["set"], "--seed", str(job["seed"])] + (["--check"] if job["check"] else [])
    return [*head, "--variant", job["variant"], "--init", job["init"], "--k", str(job["k"]), "--draw", str(job["draw"])]


def has_records(job: dict) -> bool:
    """A job is done when every record it makes is there (a block of readings makes several; a pre-training also its network)."""
    if job["kind"] == "tests":
        return planted_tests(sections=SECTIONS_TORCH)[0]
    if job["kind"] == "compare":
        return planted_tests(sections=(job["section"],))[0]
    done = all((fd_paths.RUNS / f"{name}.json").exists() for name in job["records"])
    if job["kind"] == "pre":
        done = done and (fd_paths.WEIGHTS / f"{job['name']}.pt").exists()
    return done


def spent_seconds() -> float:
    """The wall seconds of every process of this queue that loaded PyTorch, over all its calls, whatever its end (the
    tables and the checks without PyTorch are left out, and a job that found the machine busy and loaded nothing)."""
    path = fd_paths.LOGS / "queue_jobs.jsonl"
    total = 0.0
    if path.exists():
        for line in path.read_text().splitlines():
            row = json.loads(line)
            if row.get("kind") not in NOT_SPENT:
                total += float(row.get("wall_s", 0.0))
    return total


def planned_seconds(jobs: list[dict]) -> float:
    return float(sum(j.get("planned_s", 0.0) for j in jobs if j["kind"] in COUNTED))


def over_budget(spent_s: float, planned_s: float, budget_minutes: float) -> bool:
    """THE CUT: a block is not run when the seconds spent so far plus the planned seconds of its jobs without a record are over the budget."""
    return spent_s + planned_s > 60.0 * float(budget_minutes)


def simulate_cut(plan: dict, todo: list[dict], seconds_of) -> dict:  # noqa: ANN001
    """What the cut rule does when every job takes seconds_of(job) seconds: which blocks run and which are cut. Runs nothing."""
    names = [b["name"] for b in plan["blocks"]]
    spent, ran = 0.0, []
    for i, name in enumerate(names):
        mine = [j for j in todo if j["block"] == name and j["kind"] in COUNTED]
        if over_budget(spent, planned_seconds(mine), plan["budget_minutes"]):
            return {"run": ran, "cut": names[i:], "spent_min": spent / 60.0, "planned_min_of_the_first_cut_block": planned_seconds(mine) / 60.0}
        ran.append(name)
        spent += float(sum(seconds_of(j) for j in mine))
    return {"run": ran, "cut": [], "spent_min": spent / 60.0, "planned_min_of_the_first_cut_block": None}


def _limits() -> None:
    resource.setrlimit(resource.RLIMIT_AS, (AS_LIMIT_BYTES, AS_LIMIT_BYTES))


def run(cmd: list[str], log_path: Path, env: dict, guard: bool = True, limit_s: float = CHECK_TIMEOUT_S) -> dict:
    """Start one child and wait for it. With `guard`, a child beside which another PyTorch process shows up 5 s or 10 s
    after its start is ended (nothing has been written by then) and reported as gave_way. A child that runs longer
    than `limit_s` (the time limit of its kind of job) is ended."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "a") as log:
        log.write(f"\n==== started {fd_machine.utc()} UTC, load average {fd_machine.load1():.2f}, time limit {limit_s:.0f} s ====\n")
        log.flush()
        t0 = time.time()
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env, cwd=str(fd_paths.ROOT), preexec_fn=_limits)
        CHILD["proc"] = proc
        peak = fd_machine.load1()
        beside: dict[int, str] = {}
        yielded: list = []
        timed_out = False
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
            if time.time() - t0 > limit_s:
                timed_out = True
                proc.terminate()
                pid, status, usage = os.wait4(proc.pid, 0)
                break
            time.sleep(1.0)
        CHILD["proc"] = None
        code = os.waitstatus_to_exitcode(status)
        log.write(f"==== ended {fd_machine.utc()} UTC, exit {code}"
                  + (f"; ENDED BY THE QUEUE in its first seconds, because another process with PyTorch had started at the same moment: {yielded}" if yielded else "")
                  + (f"; ENDED BY THE QUEUE after {limit_s:.0f} s" if timed_out else "") + " ====\n")
    return {"wall_s": round(time.time() - t0, 1), "cpu_user_s": round(usage.ru_utime, 1), "cpu_sys_s": round(usage.ru_stime, 1),
            "peak_rss_mb": round(usage.ru_maxrss / 1024.0, 1), "peak_load_seen": round(peak, 2), "exit": code, "gave_way": bool(yielded), "timed_out": timed_out,
            "limit_s": limit_s, "other_pytorch_processes_seen_beside_it": [f"{k}: {v}" for k, v in sorted(beside.items())]}


def write_tables(env: dict, why: str) -> None:
    if not TABLES.exists():
        return
    got = run([*NICE_OTHER, str(fd_paths.PY), "-I", "-B", str(TABLES)], fd_paths.LOGS / "tables.log", env, guard=False)
    jsonl({"id": "tables", "kind": "tables", "why": why, "ended": fd_machine.utc(), **got})
    say(f"tables {'written' if got['exit'] == 0 else 'FAILED (exit ' + str(got['exit']) + '; see logs/tables.log; the queue goes on)'} after {why}: {fd_paths.RESULTS_MD}")


def notes_seen(known: set[str]) -> None:
    for folder in (fd_paths.REAL_ROOT.parent, fd_paths.ROOT):
        for p in sorted(folder.glob("NOTE_FROM_THE_COORDINATOR_*.md")):
            if p.name not in known:
                known.add(p.name)
                say(f"A NOTE FROM THE COORDINATOR lies in {folder}: {p.name}. The queue goes on; whoever runs this stage reads it and says so in log.md.")


def foreign_records(sha: str) -> list[str]:
    out = []
    for p in sorted(fd_paths.RUNS.glob(fd_plan.PREFIX + "*.json")):
        try:
            if json.loads(p.read_text()).get("addendum_sha256") != sha:
                out.append(p.name)
        except (OSError, ValueError):
            out.append(p.name + " (cannot be read)")
    return out


def not_again_records() -> list[str]:
    """Records of cells that an earlier experiment holds and that did not come out as that record: the queue runs nothing more."""
    out = []
    for p in sorted(fd_paths.RUNS.glob(fd_plan.PREFIX + "*.json")):
        try:
            again = json.loads(p.read_text()).get("made_again")
        except (OSError, ValueError):
            continue
        if again is not None and not again.get("equal"):
            out.append(p.name)
    return out


def code_state() -> dict:
    """The SHA-256 of every file that decides a number of a run, of the queue and of the planted tests."""
    return {**fd_plan.code_hashes(), "queue": {f: fd_plan.sha256_of(fd_paths.HERE / f) for f in ("lg_queue.py", "lg_tests.py", "lg_tests_torch.py")}}


def planted_tests(path: Path | None = None, sections: tuple[str, ...] = TEST_SECTIONS) -> tuple[bool, str]:
    """Do these sections of the planted tests hold on the code AND the addendum as they are now? (tests_out/results.json of the real folder)"""
    path = fd_paths.REAL_ROOT / "tests_out" / "results.json" if path is None else Path(path)
    if not path.exists():
        return False, f"the planted tests have no results ({path}): run code/lg_tests.py guards plan queue"
    done = json.loads(path.read_text()).get("sections", {})
    missing = [s for s in sections if s not in done]
    if missing:
        return False, f"sections of the planted tests that were not run: {missing}"
    failed = [f"{s}: {c['test'][:60]}" for s in sections for c in done[s]["checks"] if not c["holds"]]
    if failed:
        return False, f"{len(failed)} checks of the planted tests do not hold: {failed[:3]}"
    now = code_state()
    stale = [s for s in sections if done[s].get("code_sha256") != now]
    if stale:
        return False, f"a file of the code or of the harness has changed since these sections of the planted tests ran: {stale}; run them again"
    sha = fd_plan.sha256_of(fd_paths.ADDENDUM) if fd_paths.ADDENDUM.exists() else None
    other = [s for s in sections if done[s].get("addendum_sha256") != sha]
    if other:
        return False, f"these sections of the planted tests ran under another addendum than the one that lies there now: {other}; run them again"
    n = sum(len(done[s]["checks"]) for s in sections)
    return True, f"the planted tests hold on this code and addendum: {n} of {n} checks in the sections {list(sections)} (last ended {max(done[s]['ended_utc'] for s in sections)} UTC)"


def all_jobs(plan: dict) -> list[dict]:
    """The jobs in the order of the queue: the planted tests with PyTorch, the gate's trainings, the gate's check; the
    pre-trainings with the stop rule after the first; the readings with no label; the blocks of trainings."""
    jobs = fd_plan.jobs(plan)
    gate = next(b["name"] for b in plan["blocks"] if b.get("kind") == "gate")
    extra = {"variant": "tests", "test": "-", "k": None, "draw": None, "init": "-", "net": "-", "name": None, "records": [], "planned_s": 0.0, "limit_s": CHECK_TIMEOUT_S}
    tests = {**extra, "kind": "tests", "id": "planted_tests_with_pytorch", "block": gate, "counted_in": gate, "planned_s": float(plan["planned_seconds"]["tests"]),
             "limit_s": float(plan["time_limit_s"]["tests"])}
    check = {**extra, "kind": "compare", "section": "gate", "id": "the_gate_holds", "block": gate, "counted_in": gate}
    first = plan["gate"]["first_wide_pretraining"]  # [set, seed, net]: its stop rule is read right after it
    first_id = fd_plan.pre_name(plan["tests"][0], first[2], first[0], first[1]).removeprefix(fd_plan.PREFIX)
    out = [tests]
    for j in jobs:
        if j["block"] != gate and out[-1]["block"] == gate:
            out.append(check)
        out.append(j)
        if j["id"] == first_id:
            out.append({**extra, "kind": "compare", "section": "pregate", "id": "the_first_wide_pretraining_trains", "block": j["block"], "counted_in": j["block"]})
    return out


def take_lock() -> bool:
    lock = fd_paths.QUEUE_LOCK
    lock.parent.mkdir(parents=True, exist_ok=True)
    if lock.exists():
        try:
            pid = int(lock.read_text().strip())
            argv = [a for a in Path(f"/proc/{pid}/cmdline").read_bytes().decode(errors="replace").split("\0") if a]
            if script_of(argv) == Path(__file__).name:
                print(f"another copy of the queue is running (pid {pid}); not started")
                return False
        except (OSError, ValueError):
            pass
    lock.write_text(str(os.getpid()))
    return True


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--gate", action="store_true", help="run block G0 (the gate) alone and end")
    ap.add_argument("--max-jobs", type=int, default=0, help="stop after this many jobs of this call (0: no limit)")
    ap.add_argument("--max-minutes", type=float, default=0.0, help="start no further job once this call has run for so many minutes (0: no limit)")
    args = ap.parse_args()
    if not fd_paths.STRICT:
        print("NOT STARTED: this queue runs the real experiment only (LARGER_ROOT is set)")
        return 2
    fd_paths.LOGS.mkdir(parents=True, exist_ok=True)
    fd_paths.RUNS.mkdir(parents=True, exist_ok=True)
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
    todo = all_jobs(plan)
    gate = next(b["name"] for b in plan["blocks"] if b.get("kind") == "gate")
    pending = [j for j in todo if not has_records(j) and (not args.gate or j["block"] == gate)]
    if args.dry_run:
        for n, j in enumerate(todo, 1):
            print(f"{n:3d} {'to run' if not has_records(j) else 'done  '} {j['block'][:34]:34s} {j.get('planned_s', 0):5.0f} s  limit {j.get('limit_s', 0):5.0f} s  {j['id']}")
        print(f"{len(todo)} jobs, {sum(has_records(j) for j in todo)} have a record; addendum {sha}")
        for row in fd_plan.block_table(plan):
            print(f"  block {row['group']:4s} {row['pretrainings']:3d} pre-trainings {row['cells']:3d} cells {row['readings']:3d} readings  {row['planned_s'] / 60.0:6.2f} min planned"
                  + (f"  ({row['run_here_counted_later']} of its jobs are counted in a later block)" if row["run_here_counted_later"] else ""))
        print(f"planned seconds of the jobs to run: {planned_seconds([j for j in todo if not has_records(j)]):.0f}; spent so far {spent_seconds():.0f} s; budget {plan['budget_minutes']} min")
        return 0
    again = not_again_records()
    if again:
        print(f"NOT STARTED: {len(again)} cells that an earlier experiment holds did not come out as its record: {again[:6]}. Nothing more is run; the coordinator is told.")
        return 2
    tested, tests_note = planted_tests(sections=SECTIONS_BEFORE)
    if not tested:
        print(f"NOT STARTED: {tests_note}")
        return 2
    if not take_lock():
        return 2
    env = dict(os.environ, **fd_paths.THREAD_ENV, PYTHONDONTWRITEBYTECODE="1")
    say(f"queue started (pid {os.getpid()}{', THE GATE ALONE' if args.gate else ''}): {len(todo)} jobs, {sum(has_records(j) for j in todo)} have a record, {len(pending)} to run in this call; "
        f"load average {fd_machine.load1():.2f}; addendum SHA-256 {sha}")
    say(tests_note)
    try:
        say(f"the weight of the queue's scheduling group is left as it is: {Path('/proc/self/autogroup').read_text().strip()}"
            + ("" if os.getsid(0) == os.getpid() else "; the queue does not lead a session of its own (start it with setsid, so that it outlives the shell that starts it)"))
    except OSError as exc:
        say(f"the weight of the queue's scheduling group could not be read ({exc}); nothing is written there; the queue goes on")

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
    in_a_row = done = index = busy_tries = 0
    waited_total = 0.0
    notes: set[str] = set()
    entered = None  # the block whose budget this call has looked at last
    ended_why = "every job of the gate has a record" if args.gate else "every job has a record"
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
        if has_records(job):
            say(f"skip   {job['id']}: has a record")
            index += 1
            continue
        if job["kind"] in COUNTED and job["block"] != entered:  # the first job of a block in this call
            left = [j for j in todo if j["block"] == job["block"] and j["kind"] in COUNTED and not has_records(j)]
            spent, cost = spent_seconds(), planned_seconds(left)
            if over_budget(spent, cost, plan["budget_minutes"]):
                ended_why = (f"THE BUDGET: {spent / 60.0:.1f} min of jobs so far, the jobs of the block '{job['block']}' that have no record are planned at {cost / 60.0:.1f} min, "
                             f"the budget is {plan['budget_minutes']} min; this block and those after it are not run")
                break
            say(f"block  '{job['block']}': {len(left)} jobs without a record planned at {cost / 60.0:.1f} min; {spent / 60.0:.1f} min of jobs so far; budget {plan['budget_minutes']} min")
            entered = job["block"]
        if job["kind"] != "compare":  # a check without PyTorch waits for nobody
            free, waited = wait_for_the_machine(job["id"], stop_file, pause_file)
            waited_total += waited
            if not free:
                continue  # the STOP file appeared while waiting: the top of the loop ends the queue
        load = fd_machine.load1()
        say(f"start  {job['id']}; load average {load:.2f}; time limit {job['limit_s']:.0f} s")
        got = run(command(job), fd_paths.LOGS / "jobs" / f"{job['id']}.log", env, guard=job["kind"] != "compare", limit_s=job["limit_s"])
        line = {"id": job["id"], "kind": job["kind"], "variant": job["variant"], "block": job["block"], "test": job["test"], "net": job.get("net"), "k": job.get("k"), "draw": job.get("draw"),
                "init": job["init"], "planned_s": job.get("planned_s"), "ended": fd_machine.utc(), "load_at_start": round(load, 2), "addendum_sha256": sha, **got}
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
        written = has_records(job)
        ok = got["exit"] == 0 and written
        jsonl({**line, "record_written": written, "ok": ok})
        say(f"{'done  ' if ok else 'FAILED'} {job['id']}: wall {got['wall_s']:.0f} s (planned {job.get('planned_s', 0):.0f}), cpu {got['cpu_user_s'] + got['cpu_sys_s']:.0f} s, peak {got['peak_rss_mb']:.0f} MB, "
            f"peak load seen {got['peak_load_seen']:.2f}, exit {got['exit']}, {'records written' if written else 'RECORD OR RESULT MISSING'}"
            + (f"; ENDED AFTER {got['limit_s']:.0f} s" if got["timed_out"] else "")
            + (f"; OTHER PYTORCH PROCESSES SEEN BESIDE IT: {got['other_pytorch_processes_seen_beside_it']}" if got["other_pytorch_processes_seen_beside_it"] else ""))
        done += 1
        index += 1
        if got["exit"] == EXIT_NOT_AGAIN:
            failed.append(job["id"])
            ended_why = (f"A CELL THAT AN EARLIER EXPERIMENT HOLDS DID NOT COME OUT AS ITS RECORD ({job['id']}; its record is written and says where they differ): "
                         "nothing more is run, and the coordinator is told")
            break
        if job["kind"] in ("tests", "compare", "zero") and not ok:
            failed.append(job["id"])
            ended_why = {"tests": f"THE PLANTED TESTS DO NOT HOLD ({job['id']}; see logs/jobs/ and tests_out/results.json): nothing more is run",
                         "compare": (f"THE GATE DOES NOT HOLD ({job['id']}: a stop rule of the addendum, section 4; see logs/jobs/{job['id']}.log and tests_out/results.json): "
                                     "nothing more is run, and the coordinator is told"),
                         "zero": "A READING OF BLOCK Z DOES NOT GIVE THE SCORES OF ITS RECORD AGAIN, or failed (see logs/jobs/): nothing more is run"}[job["kind"]]
            break
        if job["kind"] != "compare":
            turn = give_turn()
            if turn:
                say(f"turn   waited {turn:.0f} s after the end of mine for another queue's job")
        if ok:
            in_a_row = 0
        else:
            failed.append(job["id"])
            in_a_row += 1
            if in_a_row >= MAX_FAILURES_IN_A_ROW:
                ended_why = f"{MAX_FAILURES_IN_A_ROW} jobs failed in a row: see logs/jobs/"
                break
        if index == len(pending) or pending[index]["block"] != job["block"]:
            write_tables(env, f"the block {job['block']}")
    write_tables(env, "the end of the queue")
    left = [j["id"] for j in todo if not has_records(j)]
    say(f"queue ended ({ended_why}): {done} jobs run in this call in {(time.time() - t_queue) / 60.0:.1f} min, {len(failed)} failed {failed if failed else ''}, "
        f"{len(left)} jobs of the plan without a record; waited {waited_total / 60.0:.1f} min for the machine in all; {spent_seconds() / 60.0:.1f} min of jobs in all calls")
    fd_paths.QUEUE_LOCK.unlink(missing_ok=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
