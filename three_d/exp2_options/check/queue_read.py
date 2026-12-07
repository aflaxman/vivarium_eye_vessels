"""A reading of 3D-1's queue log of my own: kinds of job, their seconds, the span of the queue.

It reads one file (exp1/harness/runs/queue.log) and computes. It trains nothing, scores nothing
and opens no file of a test eye.

Run: nice -n 15 /opt/vev/bin/python -B queue_read.py   (writes queue_read.json beside itself)
"""

import json
import re
import statistics
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG = HERE.parents[1] / "exp1" / "harness" / "runs" / "queue.log"

LINE_END = re.compile(r"^(\S+)\s+end\s+(.*?) after (\d+) s \(exit (\d+), load ([0-9.]+)\)$")
LINE_START = re.compile(r"^(\S+)\s+start\s+(.*?) \(nice (\d+), load ([0-9.]+)\)$")


def stamp(text: str) -> datetime:
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ")


def kind_of(name: str) -> str:
    if name.startswith("train "):
        run = name.split()[1]
        steps = "2000"
        for length in ("4000", "8000", "16000"):
            if run.endswith("_" + length):
                steps = length
        dims = "2D" if run.startswith("2D") else "3D"
        return f"train {dims} {steps}"
    if name.startswith("thresholds "):
        run = name.split()[1]
        return "thresholds " + ("2D" if run.startswith("2D") else "N" if run.startswith("N_") else "3D")
    if name.startswith("test eyes "):
        run = name.split()[2]
        return "test " + ("2D" if run.startswith("2D") else "N" if run.startswith("N_") else "3D")
    return name


def main() -> None:
    lines = LOG.read_text().splitlines()
    ended: dict[str, list[int]] = {}
    nice_of: dict[str, set[int]] = {}
    exits: dict[int, int] = {}
    other_lines: list[str] = []
    names_by_kind: dict[str, list[str]] = {}
    for line in lines:
        end = LINE_END.match(line)
        start = LINE_START.match(line)
        if end:
            kind = kind_of(end.group(2))
            ended.setdefault(kind, []).append(int(end.group(3)))
            names_by_kind.setdefault(kind, []).append(end.group(2))
            exits[int(end.group(4))] = exits.get(int(end.group(4)), 0) + 1
        elif start:
            nice_of.setdefault(kind_of(start.group(2)), set()).add(int(start.group(3)))
        else:
            other_lines.append(line)

    first, last = stamp(lines[0].split()[0]), stamp(lines[-1].split()[0])
    span_seconds = (last - first).total_seconds()

    def three(values: list[int]) -> dict[str, float]:
        return {
            "jobs": len(values),
            "least": min(values),
            "median": statistics.median(values),
            "most": max(values),
            "sum": sum(values),
        }

    kinds = {kind: three(values) for kind, values in sorted(ended.items())}
    trainings = sum(v["jobs"] for k, v in kinds.items() if k.startswith("train "))
    thresholds = sum(v["jobs"] for k, v in kinds.items() if k.startswith("thresholds "))
    tests = sum(v["jobs"] for k, v in kinds.items() if k.startswith("test "))
    result = {
        "first_line": lines[0].split()[0],
        "last_line": lines[-1].split()[0],
        "span_seconds": span_seconds,
        "span_hours": round(span_seconds / 3600, 3),
        "jobs_ended": sum(len(v) for v in ended.values()),
        "exit_codes": exits,
        "trainings": trainings,
        "threshold_jobs": thresholds,
        "test_eye_jobs": tests,
        "seconds_in_jobs": sum(sum(v) for v in ended.values()),
        "seconds_in_trainings": sum(sum(v) for k, v in ended.items() if k.startswith("train ")),
        "kinds": kinds,
        "nice_by_kind": {kind: sorted(values) for kind, values in sorted(nice_of.items())},
        "names_of_8000": names_by_kind.get("train 3D 8000", []) + names_by_kind.get("train 2D 8000", []),
        "lines_that_are_neither_start_nor_end": other_lines,
    }
    (HERE / "queue_read.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
