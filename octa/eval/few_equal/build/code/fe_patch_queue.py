"""Applies the changes of the third experiment to the copy of the second experiment's fd_queue.py (run once; kept for the record)."""
from pathlib import Path

p = Path(__file__).resolve().parent / "fd_queue.py"
t = p.read_text()


def rep(old: str, new: str, count: int = 1) -> None:
    global t
    assert t.count(old) == count, (t.count(old), old[:80])
    t = t.replace(old, new)


head_end = t.index('from __future__ import annotations')
t = '''"""The queue of the THIRD few-label experiment: resumable, ONE job at a time. It loads no PyTorch itself.

A copy of eval/few_rate/build/code/fd_queue.py, changed for this experiment (the changes are listed in ../log.md and
logs/diff_fd_queue.txt):
  - the jobs: first the planted tests that load PyTorch (fe_tests_torch.py, one process, no training), then the three
    planted cells of the plan, then their comparison with the first test's records (fe_tests.py reproduce, no
    PyTorch), then the blocks of the plan. A block of readings before any label is ONE job (kind zero);
  - TURNS: after every job of this queue that had PyTorch loaded, the next turn is another queue's, if there is one
    (a process whose command line names another queue script): this queue waits up to TURN_WAIT_S seconds for the
    other one to start its job, and then waits, as always, until no other process has PyTorch loaded;
  - the BUDGET of the addendum: before the first job of a block the queue adds the planned seconds of the block's
    jobs to the wall seconds of every job it has run so far (logs/queue_jobs.jsonl, all calls); if the sum is over
    the plan's budget_minutes the queue ends there, and that block and the blocks after it are not run. A block that
    has a record already is finished without asking.

    setsid nohup PY -I -B fd_queue.py >> ../logs/queue.out 2>&1 &         the whole plan of the addendum, in its order
    PY -I -B fd_queue.py --dry-run                                        the jobs and which of them have a record
    options: --max-jobs N   --max-minutes M   --no-group-weight   --only-test TEST

A job is ONE process (fd_run_one.py): one training on k real images at the rate of its variant, its scoring on the
validation part and its record in runs/. The queue REFUSES TO START without the addendum, when runs/ holds a record
that another addendum made, and when the planted tests without PyTorch (fe_tests.py guards plan) do not hold on the
code as it is now; it ENDS when its own planted tests (with PyTorch; the three planted cells) do not hold.

Rules of the machine, kept here as in the first test:
  - never two copies of the queue (logs/queue.lock with the pid); one job at a time, one thread;
  - a job is started only when no other process on the machine has PyTorch loaded (libtorch in /proc/<pid>/maps, as
    every queue of this project looks); otherwise the queue waits and goes on when the machine is free.
    Two queues that look in the same second would both start: 5 s and 10 s after every start the queue looks again,
    and if another process with PyTorch is there it ends its own child (nothing has been written by then), waits a
    random few seconds and starts the job again. Later on, a process with PyTorch that appears beside a running
    training can only be written into the log, and is;
  - every job is started with `nice -n 5`, the table maker with `nice -n 15`;
  - `nice` orders nothing between sessions on this machine (every session is a scheduling group of its own). Like the
    queues before it this one writes -5 into /proc/self/autogroup when it leads a session of its own (start it with
    setsid). Only this queue's session is touched and the setting ends with it; --no-group-weight leaves it alone;
  - a file PAUSE in the folder holds the queue before its next start, a file STOP ends it after the running job;
  - a job that has its record is not run again, so the queue can be started any number of times; a job that was
    cut is run again from its start and gives the same record (same draw, same seed);
  - three failed jobs in a row end the queue: something is wrong, and its time is not to be burned.

After the last job of a block the tables are written again (fe_tables.py: results.md and results.json), if that file
is there.

Logs: logs/queue.log (a line with the clock at every start and end), logs/queue_jobs.jsonl (one line per job),
logs/jobs/<job>.log (what the job printed).
"""
''' + t[head_end:]

rep('TABLES = fd_paths.HERE / "fr_tables.py"', 'TABLES = fd_paths.HERE / "fe_tables.py"\nTESTS_TORCH = fd_paths.HERE / "fe_tests_torch.py"\nTESTS = fd_paths.HERE / "fe_tests.py"\nTURN_WAIT_S = 30.0  # how long this queue waits, after a job of its own, for another queue to start its job')

rep('''def command(job: dict, child: Path = RUN_ONE) -> list[str]:
    return [*NICE_JOB, str(fd_paths.PY), "-I", "-B", str(child), job["kind"], "--variant", job["variant"], "--test", job["test"], "--init", job["init"],
            "--k", str(job["k"]), "--draw", str(job["draw"])]
''', '''def command(job: dict, child: Path = RUN_ONE) -> list[str]:
    if job["kind"] == "tests":
        return [*NICE_JOB, str(fd_paths.PY), "-I", "-B", str(TESTS_TORCH)]
    if job["kind"] == "compare":
        return [*NICE_OTHER, str(fd_paths.PY), "-I", "-B", str(TESTS), "reproduce"]
    if job["kind"] == "zero":
        return [*NICE_JOB, str(fd_paths.PY), "-I", "-B", str(child), "zero", "--test", job["test"], "--init", job["init"]]
    return [*NICE_JOB, str(fd_paths.PY), "-I", "-B", str(child), job["kind"], "--variant", job["variant"], "--test", job["test"], "--init", job["init"],
            "--k", str(job["k"]), "--draw", str(job["draw"])]


def other_queues() -> list[tuple[int, str]]:
    """(pid, command) of every other process on the machine whose command line names a queue script of another stage."""
    found = []
    for p in Path("/proc").iterdir():
        if not p.name.isdigit() or int(p.name) == os.getpid():
            continue
        try:
            cmd = (p / "cmdline").read_bytes().replace(b"\\0", b" ").decode(errors="replace").strip()
        except OSError:
            continue
        if "queue.py" in cmd and "python" in cmd and str(fd_paths.HERE) not in cmd:
            found.append((int(p.name), cmd[-110:]))
    return sorted(found)


def give_turn() -> float:
    """After a job of this queue the next turn is another queue's, if one is there: wait until it has started its job
    (another process has PyTorch loaded), at most TURN_WAIT_S seconds. Returns the seconds waited."""
    if not other_queues():
        return 0.0
    t0 = time.time()
    while time.time() - t0 < TURN_WAIT_S:
        if fd_machine.other_torch_processes(ignore_children_of=os.getpid()):
            return time.time() - t0
        time.sleep(1.0)
    say(f"another queue is on the machine ({other_queues()}) but started no job within {TURN_WAIT_S:.0f} s of the end of mine; this queue goes on")
    return time.time() - t0


def has_records(job: dict) -> bool:
    """A job is done when every record it makes is there (a block of readings makes several)."""
    if job["kind"] == "tests":
        return planted_tests(sections=("refusals", "weights"))[0]
    if job["kind"] == "compare":
        return planted_tests(sections=("reproduce",))[0]
    return all((fd_paths.RUNS / f"{name}.json").exists() for name in job["records"])


def spent_seconds() -> float:
    """The wall seconds of every job this queue has run so far, over all its calls (the tables and the comparison, which load no PyTorch, are left out)."""
    path = fd_paths.LOGS / "queue_jobs.jsonl"
    total = 0.0
    if path.exists():
        for line in path.read_text().splitlines():
            row = json.loads(line)
            if row.get("kind") not in ("tables", "compare"):
                total += float(row.get("wall_s", 0.0))
    return total


def planned_seconds(plan: dict, jobs: list[dict]) -> float:
    return float(sum(plan["planned_seconds"][str(j["k"])] for j in jobs))
''')

rep('''TEST_SECTIONS = ("guards", "copies", "tables", "refusals", "plan", "reproduce")


def planted_tests(path: Path | None = None) -> tuple[bool, str]:
    """Do all sections of the planted tests hold on the code as it is now? (tests_out/results.json of the real folder)"""
    path = fd_paths.REAL_ROOT / "tests_out" / "results.json" if path is None else Path(path)
    if not path.exists():
        return False, f"the planted tests have no results ({path}): run code/fr_tests.py, then code/fr_tests.py plan reproduce"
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
''', '''TEST_SECTIONS = ("guards", "plan", "refusals", "weights", "reproduce")
SECTIONS_BEFORE = ("guards", "plan")  # without PyTorch: run by hand before the queue; the queue refuses to start without them


def planted_tests(path: Path | None = None, sections: tuple[str, ...] = TEST_SECTIONS) -> tuple[bool, str]:
    """Do these sections of the planted tests hold on the code AND the addendum as they are now? (tests_out/results.json of the real folder)"""
    path = fd_paths.REAL_ROOT / "tests_out" / "results.json" if path is None else Path(path)
    if not path.exists():
        return False, f"the planted tests have no results ({path}): run code/fe_tests.py guards plan"
    done = json.loads(path.read_text()).get("sections", {})
    missing = [s for s in sections if s not in done]
    if missing:
        return False, f"sections of the planted tests that were not run: {missing}"
    failed = [f"{s}: {c['test'][:60]}" for s in sections for c in done[s]["checks"] if not c["holds"]]
    if failed:
        return False, f"{len(failed)} checks of the planted tests do not hold: {failed[:3]}"
    now = fd_plan.code_hashes()
    stale = [s for s in sections if done[s].get("code_sha256") != now]
    if stale:
        return False, f"a file of the code or of the harness has changed since these sections of the planted tests ran: {stale}; run them again"
    sha = fd_plan.sha256_of(fd_paths.ADDENDUM) if fd_paths.ADDENDUM.exists() else None
    other = [s for s in sections if done[s].get("addendum_sha256") != sha]
    if other:
        return False, f"these sections of the planted tests ran under another addendum than the one that lies there now: {other}; run them again"
    n = sum(len(done[s]["checks"]) for s in sections)
    return True, f"the planted tests hold on this code and addendum: {n} of {n} checks in the sections {list(sections)} (last ended {max(done[s]['ended_utc'] for s in sections)} UTC)"
''')

rep('''    todo = [j for j in fd_plan.jobs(plan) if args.only_test in (None, j["test"])]
    pending = [j for j in todo if not (fd_paths.RUNS / f"{j['name']}.json").exists()]
''', '''    todo = [j for j in fd_plan.jobs(plan) if args.only_test in (None, j["test"])]
    if fd_paths.STRICT and args.only_test is None:  # the queue's own planted tests: before the planted cells, and after them
        n_planted = sum(j["block"] == "planted" for j in todo)
        extra = {"variant": "tests", "test": "-", "k": None, "draw": None, "init": "-", "name": None, "records": []}
        todo = ([{**extra, "kind": "tests", "id": "planted_tests_with_pytorch", "block": "planted tests"}] + todo[:n_planted]
                + [{**extra, "kind": "compare", "id": "planted_cells_against_the_first_test", "block": "planted"}] + todo[n_planted:])
    pending = [j for j in todo if not has_records(j)]
''')
rep('''            print(f"{n:3d} {'to run' if j in pending else 'done  '} {j['block']:28s} {j['id']}")
        print(f"{len(todo)} jobs, {len(todo) - len(pending)} have a record" + (f"; addendum {sha}" if sha else ""))
        return 0''', '''            print(f"{n:3d} {'to run' if j in pending else 'done  '} {j['block']:44s} {j['id']}")
        print(f"{len(todo)} jobs, {len(todo) - len(pending)} have a record" + (f"; addendum {sha}" if sha else ""))
        print(f"planned seconds of the jobs to run: {planned_seconds(plan, [j for j in pending if j['kind'] in ('few', 'zero')]):.0f}; spent so far {spent_seconds():.0f} s; "
              f"budget {plan['budget_minutes']} min")
        return 0''')
rep('''        tested, tests_note = planted_tests()''', '''        tested, tests_note = planted_tests(sections=SECTIONS_BEFORE)''')

rep('''        if job["name"] and (fd_paths.RUNS / f"{job['name']}.json").exists():
            say(f"skip   {job['id']}: has a record")
            index += 1
            continue
''', '''        if has_records(job):
            say(f"skip   {job['id']}: has a record")
            index += 1
            continue
        block_jobs = [j for j in todo if j["block"] == job["block"] and j["kind"] in ("few", "zero")]
        if job["kind"] in ("few", "zero") and job["block"] != "planted" and not any(has_records(j) for j in block_jobs):  # the first job of a block that has not begun
            spent, cost = spent_seconds(), planned_seconds(plan, block_jobs)
            if spent + cost > 60.0 * plan["budget_minutes"]:
                ended_why = (f"THE BUDGET: {spent / 60.0:.1f} min of jobs so far, the block '{job['block']}' is planned at {cost / 60.0:.1f} min, the budget is "
                             f"{plan['budget_minutes']} min; this block and those after it are not run")
                break
            say(f"block  '{job['block']}': {len(block_jobs)} jobs planned at {cost / 60.0:.1f} min; {spent / 60.0:.1f} min of jobs so far; budget {plan['budget_minutes']} min")
''')
rep('''        say(f"start  {job['id']}; load average {load:.2f}")
        got = run(command(job, args.child), fd_paths.LOGS / "jobs" / f"{job['id']}.log", env)
''', '''        say(f"start  {job['id']}; load average {load:.2f}")
        got = run(command(job, args.child), fd_paths.LOGS / "jobs" / f"{job['id']}.log", env, guard=job["kind"] != "compare")
''')
rep('''        written = job["name"] is None or (fd_paths.RUNS / f"{job['name']}.json").exists()
        ok = got["exit"] == 0 and written
''', '''        written = has_records(job)
        ok = got["exit"] == 0 and written
''')
rep('''            f"peak load seen {got['peak_load_seen']:.2f}, exit {got['exit']}" + ("" if job["name"] is None else f", record {'written' if written else 'MISSING'}")''',
    '''            f"peak load seen {got['peak_load_seen']:.2f}, exit {got['exit']}, {'records written' if written else 'RECORD OR RESULT MISSING'}"''')
rep('''        done += 1
        index += 1
        if ok:
            in_a_row = 0
''', '''        done += 1
        index += 1
        if job["kind"] in ("tests", "compare") and not ok:
            failed.append(job["id"])
            ended_why = f"THE PLANTED TESTS DO NOT HOLD ({job['id']}; see logs/jobs/ and tests_out/results.json): nothing more is run"
            break
        if job["kind"] != "compare":
            turn = give_turn()
            if turn:
                say(f"turn   another queue started its job {turn:.0f} s after the end of mine")
        if ok:
            in_a_row = 0
''')
rep('''    left = [j["id"] for j in todo if not (fd_paths.RUNS / f"{j['name']}.json").exists()]''', '''    left = [j["id"] for j in todo if not has_records(j)]''')
p.write_text(t)
print("patched", len(t))
