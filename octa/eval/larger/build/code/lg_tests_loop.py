"""E35, a planted test of the queue's own loop on MADE-UP jobs: no PyTorch, no child process, nothing trained, and nothing
written into the real runs/, weights/ or logs/.

    ( nice -n 15 PY -I -B code/lg_tests_loop.py )      writes the section `queue_loop` of tests_out/results.json

The real main() of lg_queue.py is run, in this process, on the plan of the addendum as it lies, with four things
replaced: the folders of records, networks and logs (folders under tests_out/loop), the function that starts a child
(a made-up job that 'takes' a chosen multiple of its planned seconds and leaves a made-up record), the looks at the
machine (always free), and the question whether a section of the planted tests holds (it does once its made-up job
has run). So the order of the jobs, the gate, the stop rules, the cut by the budget and the resuming are the queue's
own code, not a copy of it.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fd_paths  # noqa: E402
import fd_plan  # noqa: E402
import lg_queue as q  # noqa: E402
from lg_tests import Section  # noqa: E402

LOOP_ROOT = fd_paths.TESTS_OUT / "loop"
REAL = {k: getattr(fd_paths, k) for k in ("RUNS", "WEIGHTS", "LOGS", "QUEUE_LOCK", "ROOT")}


class World:
    """A made-up machine: every job 'runs' in no time, costs `factor` times its planned seconds and leaves its record."""

    def __init__(self, name: str, plan: dict, sha: str, factor: float = 1.0, fail_section: str | None = None, not_again: str | None = None) -> None:
        self.root = LOOP_ROOT / name
        shutil.rmtree(self.root, ignore_errors=True)
        (self.root / "runs").mkdir(parents=True)
        self.plan, self.sha, self.factor, self.fail_section, self.not_again = plan, sha, factor, fail_section, not_again
        self.jobs = {j["id"]: j for j in q.all_jobs(plan)}
        self.sections: set[str] = set(q.SECTIONS_BEFORE)
        self.ran: list[str] = []

    def install(self) -> None:
        fd_paths.ROOT, fd_paths.RUNS, fd_paths.WEIGHTS, fd_paths.LOGS = self.root, self.root / "runs", self.root / "weights", self.root / "logs"
        fd_paths.QUEUE_LOCK = fd_paths.LOGS / "queue.lock"
        q.command = lambda job: ["made-up", job["id"]]
        q.run = self.run
        q.planted_tests = lambda path=None, sections=q.TEST_SECTIONS: (all(s in self.sections for s in sections), f"made-up: {sorted(self.sections)}")
        q.wait_for_the_machine = lambda what, stop_file, pause_file: (True, 0.0)
        q.give_turn = lambda: 0.0
        q.write_tables = lambda env, why: None

    def run(self, cmd: list[str], log_path: Path, env: dict, guard: bool = True, limit_s: float = 0.0) -> dict:
        job = self.jobs[cmd[1]]
        self.ran.append(job["id"])
        code = 0
        if job["kind"] == "tests":
            self.sections |= set(q.SECTIONS_TORCH)
        elif job["kind"] == "compare":
            if job["section"] != self.fail_section:
                self.sections.add(job["section"])
            else:
                code = 1
        else:
            again = None
            if job["id"] == self.not_again:
                again, code = {"equal": False, "differ": ["losses"]}, q.EXIT_NOT_AGAIN
            for name in job["records"]:
                (fd_paths.RUNS / f"{name}.json").write_text(json.dumps({"name": name, "addendum_sha256": self.sha, "made_again": again}))
            if job["kind"] == "pre":
                fd_paths.WEIGHTS.mkdir(parents=True, exist_ok=True)
                (fd_paths.WEIGHTS / f"{job['name']}.pt").write_bytes(b"made-up")
        return {"wall_s": round(self.factor * job.get("planned_s", 0.0), 1), "cpu_user_s": 0.0, "cpu_sys_s": 0.0, "peak_rss_mb": 0.0, "peak_load_seen": 0.0, "exit": code, "gave_way": False,
                "timed_out": False, "limit_s": limit_s, "other_pytorch_processes_seen_beside_it": []}

    def call(self, *args: str) -> tuple[int, str]:
        self.install()
        argv, sys.argv = sys.argv, ["lg_queue.py", *args]
        try:
            code = q.main()
        finally:
            sys.argv = argv
        log = (fd_paths.LOGS / "queue.log").read_text() if (fd_paths.LOGS / "queue.log").exists() else ""
        ended = [ln for ln in log.splitlines() if "queue ended" in ln]
        return code, ended[-1] if ended else ""


def main() -> int:
    plan, sha = fd_plan.load()
    order = [j["id"] for j in q.all_jobs(plan)]
    names = [b["name"] for b in plan["blocks"]]
    block_of = {j["id"]: j["block"] for j in q.all_jobs(plan)}
    kept = {k: getattr(q, k) for k in ("command", "run", "planted_tests", "wait_for_the_machine", "give_turn", "write_tables")}
    s = Section("queue_loop")
    try:
        w = World("gate", plan, sha)
        code, ended = w.call("--gate")
        s.check("`--gate` runs the planted tests with PyTorch, the gate's five trainings and the gate's check, in that order, and ends; nothing of a later block is started",
                code == 0 and w.ran == order[:7] and "every job of the gate has a record" in ended, f"{w.ran} | {ended[-120:]}")
        code, ended = w.call("--gate")
        s.check("`--gate` a second time runs nothing (every job of the gate has its record)", code == 0 and len(w.ran) == 7)
        code, ended = w.call()
        s.check("the whole queue after the gate runs every other job once, in the order of the plan (the stop rule of the first wide pre-training right after it), and ends with every job done; "
                "321.25 minutes of jobs are counted", code == 0 and w.ran == order and "every job has a record" in ended and "321.2 min of jobs in all calls" in ended.replace("321.3", "321.2"),
                f"{len(w.ran)} of {len(order)} | {ended[-160:]}")
        w = World("whole", plan, sha)
        code, ended = w.call()
        s.check("the whole queue started without a gate before it runs the gate first and then everything, in the same order", code == 0 and w.ran == order)
        w = World("over15", plan, sha, factor=1.15)
        code, ended = w.call()
        cut = [i for i in order if i not in w.ran]
        s.check("every job 15 % over its plan: the queue ends by THE BUDGET before the last block (S5s) and runs none of its twelve cells; everything before it was run, in order",
                "THE BUDGET" in ended and w.ran == order[:len(w.ran)] and len(cut) == 12 and {block_of[i] for i in cut} == {names[-1]}, f"{len(cut)} not run | {ended[-200:]}")
        code2, ended2 = w.call()
        s.check("started again after the cut it runs nothing more: the cut holds (the same sum, the same end)", "THE BUDGET" in ended2 and len(w.ran) == len(order) - 12)
        w = World("over40", plan, sha, factor=1.4)
        code, ended = w.call()
        cut = [i for i in order if i not in w.ran]
        s.check("every job 40 % over its plan: the last two blocks are not run (S5q and S5s, 60 cells), whole blocks from the end",
                "THE BUDGET" in ended and {block_of[i] for i in cut} == set(names[-2:]) and len(cut) == 60 and w.ran == order[:len(w.ran)], f"{len(cut)} not run")
        w = World("gate_fails", plan, sha, fail_section="gate")
        code, ended = w.call()
        s.check("a gate that does not hold ends the queue: the seven jobs of G0 were run and nothing after them", code == 1 and w.ran == order[:7] and "THE GATE DOES NOT HOLD" in ended, ended[-160:])
        code, ended = w.call()
        s.check("started again, the gate's check is made again, fails again, and nothing after G0 is run", w.ran == order[:7] + ["the_gate_holds"] and "THE GATE DOES NOT HOLD" in ended)
        w = World("pregate_fails", plan, sha, fail_section="pregate")
        code, ended = w.call()
        s.check("a first wide pre-training that breaks its stop rule ends the queue right after it: no second pre-training is started",
                code == 1 and w.ran == order[:9] and w.ran[-2].startswith("pre__U__") and "THE GATE DOES NOT HOLD" in ended, f"{w.ran[-3:]}")
        target = next(j["id"] for j in q.all_jobs(plan) if j["kind"] == "few" and j["block"] == names[3] and j["net"] == "unet" and j["init"] == "U_s0")
        w = World("not_again", plan, sha, not_again=target)
        code, ended = w.call()
        s.check("a cell that an earlier experiment holds and that does not come out as its record (exit 4) ends the queue at that cell; its record is kept",
                code == 1 and w.ran[-1] == target and w.ran == order[:len(w.ran)] and "DID NOT COME OUT AS ITS RECORD" in ended and (fd_paths.RUNS / f"{fd_plan.PREFIX}{target}.json").exists())
        n = len(w.ran)
        code, ended = w.call()
        s.check("and the queue does not start again while that record lies there", code == 2 and len(w.ran) == n)
        w = World("resume", plan, sha)
        w.call("--max-jobs", "30")
        first = list(w.ran)
        code, ended = w.call()
        s.check("a queue that was stopped after 30 jobs and started again goes on where it stopped: no job is run twice, the order is the plan's",
                len(first) == 30 and w.ran == order and len(set(w.ran)) == len(order))
        w = World("foreign", plan, sha)
        fd_paths.RUNS.mkdir(parents=True, exist_ok=True)
        (LOOP_ROOT / "foreign" / "runs" / f"{fd_plan.PREFIX}planted.json").write_text(json.dumps({"addendum_sha256": "0" * 64}))
        code, ended = w.call()
        s.check("a record of another addendum in runs/ keeps the queue from starting", code == 2 and w.ran == [])
    finally:
        for k, v in kept.items():
            setattr(q, k, v)
        for k, v in REAL.items():
            setattr(fd_paths, k, v)
    import os
    import time

    env = dict(os.environ)
    t0 = time.time()
    got = q.run(["sleep", "30"], LOOP_ROOT / "real_run" / "sleep.log", env, guard=False, limit_s=2.0)  # the queue's real function with a real child that outlives its limit
    s.check("the queue's real run() ends a child that passes the time limit of its kind (a made-up job of 30 s under a limit of 2 s is ended after about 3 s and counts as timed out)",
            got["timed_out"] and got["exit"] != 0 and time.time() - t0 < 8.0 and got["limit_s"] == 2.0, str(got))
    got = q.run(["true"], LOOP_ROOT / "real_run" / "true.log", env, guard=False, limit_s=5.0)
    s.check("and lets a child that ends in time end by itself (exit 0, not timed out)", got["exit"] == 0 and not got["timed_out"] and not got["gave_way"], str(got))
    real_now = sorted(p.name for folder in (REAL["RUNS"], REAL["WEIGHTS"]) if folder.exists() for p in folder.iterdir())
    s.check("nothing was written into the real runs/ or weights/, and no queue lock was left in the real logs/", real_now == [] and not REAL["QUEUE_LOCK"].exists(), str(real_now[:3]))
    return 0 if s.save() else 1


if __name__ == "__main__":
    sys.exit(main())
