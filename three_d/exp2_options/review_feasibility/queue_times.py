"""Read queue.log of 3D-1 and give the seconds of every kind of job.

Reads one text file and computes; trains, scores and evaluates nothing.
"""

from __future__ import annotations

import json
import re
import statistics
import sys
from datetime import datetime
from pathlib import Path

LOG = Path(
    "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/"
    "scratchpad/three_d/exp1/harness/runs/queue.log"
)
OUT = Path(__file__).with_name("queue_times.json")

END = re.compile(r"^(\S+) end\s+(.*?) after (\d+) s \(exit (-?\d+), load ([\d.]+)\)\s*$")
START = re.compile(r"^(\S+) start\s+(.*?) \(nice (\d+), load ([\d.]+)\)\s*$")


def kind_of(job: str) -> str:
    if job.startswith("train "):
        name = job[len("train ") :]
        net = "2D" if name.startswith("2D") else "3D"
        steps = 2000
        match = re.search(r"_(\d+)$", name)
        if match:
            steps = int(match.group(1))
        return f"train {net} {steps}"
    if job.startswith("thresholds "):
        name = job[len("thresholds ") :]
        if name.startswith("2D"):
            return "thresholds 2D"
        if name.startswith("N_"):
            return "thresholds 3D N"
        return "thresholds 3D"
    if job.startswith("test eyes "):
        name = job[len("test eyes ") :]
        if name.startswith("2D"):
            return "test 2D"
        if name.startswith("N_"):
            return "test 3D N"
        return "test 3D"
    return job


def stamp(text: str) -> datetime:
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ")


def main() -> None:
    lines = LOG.read_text().splitlines()
    jobs: list[dict] = []
    other: list[str] = []
    starts: dict[str, tuple[str, int]] = {}
    for line in lines:
        m = END.match(line)
        if m:
            when, job, seconds, code, load = m.groups()
            jobs.append(
                {
                    "job": job,
                    "kind": kind_of(job),
                    "seconds": int(seconds),
                    "exit": int(code),
                    "ended": when,
                    "load_end": float(load),
                    "nice": starts.get(job, ("", -1))[1],
                }
            )
            continue
        m = START.match(line)
        if m:
            when, job, nice, load = m.groups()
            starts[job] = (when, int(nice))
            continue
        other.append(line)
    by_kind: dict[str, list[int]] = {}
    for job in jobs:
        by_kind.setdefault(job["kind"], []).append(job["seconds"])
    table = {
        kind: {
            "jobs": len(v),
            "least": min(v),
            "median": statistics.median(v),
            "most": max(v),
            "sum": sum(v),
        }
        for kind, v in sorted(by_kind.items())
    }
    first = stamp(lines[0].split()[0])
    last = stamp(lines[-1].split()[0])
    wall = (last - first).total_seconds()
    in_jobs = sum(j["seconds"] for j in jobs)
    train = sum(j["seconds"] for j in jobs if j["kind"].startswith("train"))
    train3 = sum(j["seconds"] for j in jobs if j["kind"].startswith("train 3D"))
    train2 = sum(j["seconds"] for j in jobs if j["kind"].startswith("train 2D"))
    result = {
        "log": str(LOG),
        "lines": len(lines),
        "first_line_time": lines[0].split()[0],
        "last_line_time": lines[-1].split()[0],
        "wall_seconds": wall,
        "wall_hours": round(wall / 3600, 3),
        "seconds_in_jobs": in_jobs,
        "hours_in_jobs": round(in_jobs / 3600, 3),
        "seconds_outside_jobs": wall - in_jobs,
        "hours_training": round(train / 3600, 3),
        "hours_training_3D": round(train3 / 3600, 3),
        "hours_training_2D": round(train2 / 3600, 3),
        "hours_everything_else_in_jobs": round((in_jobs - train) / 3600, 3),
        "jobs_ended": len(jobs),
        "jobs_exit_not_0": [j for j in jobs if j["exit"] != 0],
        "by_kind": table,
        "lines_that_are_no_start_and_no_end": other,
    }
    OUT.write_text(json.dumps(result, indent=1) + "\n")
    json.dump({k: v for k, v in result.items() if k != "by_kind"}, sys.stdout, indent=1)
    print()
    for kind, row in table.items():
        print(f"{kind:28s} {row}")


if __name__ == "__main__":
    main()
