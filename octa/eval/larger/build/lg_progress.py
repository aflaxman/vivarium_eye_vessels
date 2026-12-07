"""E35: ONE LOOK AT THE QUEUE. It reads and prints; it writes nothing, starts nothing and loads no PyTorch.

    nice -n 15 <eval>/venv/bin/python -I -B <eval>/larger/build/lg_progress.py

Printed: whether the queue is alive (its process, by the script name, as the queue itself knows a queue), how many jobs of
the plan have their record, the block and the job that run, the minutes of jobs spent (the number the budget rule of the
addendum adds up: wall seconds of every process of the queue that loaded PyTorch) beside the minutes planned, what the
budget rule would do if the jobs left went on at the pace so far, and the last lines of logs/queue.log.

It lies beside code/ and not in it: no file of code/ was added or changed after the gate's first training. The jobs, their
order, their planned seconds and the question whether a job has its record are the queue's own functions (lg_queue.all_jobs,
has_records, spent_seconds), not a copy of them. Written by the stage that ran the gate and started the queue.
"""
from __future__ import annotations

import calendar
import json
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "code"))
import fd_paths  # noqa: E402
import fd_plan  # noqa: E402
import lg_queue as q  # noqa: E402

FMT = "%Y-%m-%d %H:%M:%S"


def stamp(line: str) -> float | None:
    try:
        return float(calendar.timegm(time.strptime(line[:19], FMT)))  # the log's clock is UTC
    except ValueError:
        return None


def clock(t: float) -> str:
    return time.strftime("%H:%M UTC (%d %b)", time.gmtime(t))


def queue_processes() -> list[tuple[int, str]]:
    return sorted((pid, " ".join(argv[-3:])) for pid, argv in q.python_processes() if q.script_of(argv) == "lg_queue.py" and "--dry-run" not in argv)


def main() -> int:
    now = time.time()
    plan, sha = fd_plan.load()
    todo = q.all_jobs(plan)
    have = {j["id"]: q.has_records(j) for j in todo}
    log = (fd_paths.LOGS / "queue.log").read_text().splitlines() if (fd_paths.LOGS / "queue.log").exists() else []
    rows = [json.loads(x) for x in (fd_paths.LOGS / "queue_jobs.jsonl").read_text().splitlines()] if (fd_paths.LOGS / "queue_jobs.jsonl").exists() else []

    alive = queue_processes()
    lock = fd_paths.QUEUE_LOCK.read_text().strip() if fd_paths.QUEUE_LOCK.exists() else None
    running, since = None, None
    for line in log:  # the last job that was started and has no end yet
        body = line[20:]
        if body.startswith("start  "):
            running, since = body[7:].split(";")[0], stamp(line)
        elif body.startswith(("done   ", "FAILED ", "gave way", "not run ")) or body.startswith("queue ended"):
            running, since = None, None
    if not alive:
        running, since = None, None
    started = [x for x in log if " queue started (" in x]
    ended = [x for x in log if " queue ended (" in x]

    print(f"E35, the queue of the wider network, at {time.strftime(FMT, time.gmtime(now))} UTC; addendum {sha[:12]}...")
    if alive:
        print(f"ALIVE: {'; '.join(f'pid {pid} ({what})' for pid, what in alive)}; lock file: {lock}; started {started[-1][:19] if started else '?'} UTC")
    else:
        print(f"NOT RUNNING (no process whose script is lg_queue.py; lock file: {lock}). Its last word: {(ended[-1] if ended else (log[-1] if log else 'no log yet'))[:400]}")
    for name in ("STOP", "PAUSE"):
        if (fd_paths.ROOT / name).exists():
            print(f"  the file {name} lies in {fd_paths.ROOT}")
    notes = sorted(p.name for folder in (fd_paths.REAL_ROOT.parent, fd_paths.ROOT) for p in folder.glob("NOTE_FROM_THE_COORDINATOR_*.md"))
    if notes:
        print(f"  notes from the coordinator: {notes}")

    counted = [j for j in todo if j["kind"] in q.COUNTED]
    trainings = [j for j in todo if j["kind"] in ("few", "pre")]
    print(f"JOBS: {sum(have.values())} of {len(todo)} have their record ({sum(have[j['id']] for j in trainings)} of {len(trainings)} trainings); "
          f"{sum(1 for r in rows if r.get('ok') is False)} lines of failed jobs in logs/queue_jobs.jsonl")
    names = [b["name"] for b in plan["blocks"]]
    print("  (a job stands in the block it RUNS in, as the budget rule counts it: three cells of A5 ran in the gate, so G0 shows 11.17 min and A5 72.63 where the addendum's table has 6.80 and 77.00)")
    block_now = next((j["block"] for j in todo if j["id"] == running), None) or next((j["block"] for j in todo if not have[j["id"]]), None)
    for name in names:
        mine = [j for j in todo if j["block"] == name]
        n_have = sum(have[j["id"]] for j in mine)
        mark = "  <-- RUNS NOW" if name == block_now and alive else ("  <-- next" if name == block_now else "")
        print(f"  {name[:46]:46s} {n_have:3d} of {len(mine):3d} jobs; planned {q.planned_seconds(mine) / 60.0:6.2f} min, of it left {q.planned_seconds([j for j in mine if not have[j['id']]]) / 60.0:6.2f}{mark}")
    if running:
        job = next(j for j in todo if j["id"] == running)
        print(f"JOB NOW: {running}, since {time.strftime('%H:%M:%S', time.gmtime(since))} UTC ({(now - since) / 60.0:.1f} min; planned {job['planned_s'] / 60.0:.1f}, time limit {job['limit_s'] / 60.0:.0f})")

    spent = q.spent_seconds() + ((now - since) if running and next(j for j in todo if j["id"] == running)["kind"] in q.COUNTED else 0.0)
    planned_all = q.planned_seconds(counted)
    left = [j for j in counted if not have[j["id"]]]
    planned_left = q.planned_seconds(left)
    ok_rows = [r for r in rows if r.get("ok") and r.get("planned_s")]
    pace = sum(r["wall_s"] for r in ok_rows) / sum(r["planned_s"] for r in ok_rows) if ok_rows else 1.0
    print(f"MINUTES OF JOBS: spent {spent / 60.0:.1f} (the running job included); planned for the whole plan {planned_all / 60.0:.2f}, of it for the jobs without a record "
          f"{planned_left / 60.0:.2f}; budget {plan['budget_minutes']}")
    print(f"  pace of the {len(ok_rows)} jobs done by the queue: {pace:.2f} wall seconds per planned second")
    first = stamp(started[0]) if started else None
    idle = max(0.0, (now - first) - spent) / max(1, len(ok_rows)) if first and ok_rows and alive and len(started) == 1 else 3.0  # seconds between jobs (waits, checks, tables)
    will, cut, t = spent, [], 0.0
    for i, name in enumerate(names):
        mine = [j for j in left if j["block"] == name]
        if not mine:
            continue
        if q.over_budget(will, q.planned_seconds(mine), plan["budget_minutes"]) and name != block_now:
            cut = [n for n in names[i:] if any(j["block"] == n for j in left)]
            break
        will += pace * q.planned_seconds(mine)
        t += pace * q.planned_seconds(mine) + idle * len(mine)
    t -= (now - since) if running else 0.0
    if not left:
        print("  EVERY JOB OF THE PLAN THAT LOADS PyTorch HAS ITS RECORD.")
    print(f"  IF THE JOBS LEFT GO AT THAT PACE: {'every block runs' if not cut else 'THE BUDGET RULE WOULD CUT ' + str([c.split(':')[0] for c in cut])}; "
          f"{will / 60.0:.0f} min of jobs in all; the last job would end about {clock(now + max(t, 0.0))}" + ("" if alive else " counted from a start now"))
    print("LAST LINES of logs/queue.log:")
    for line in log[-4:]:
        print("  " + line[:330])
    return 0


if __name__ == "__main__":
    sys.exit(main())
