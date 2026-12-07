"""Print the scores of stage S of experiment 3D-1, once the queue has ended.

    print_scores.py [NAME ...]
    print_scores.py --holds 1|2 --decision FILE [NAME ...]

Before the file ``QUEUE_ENDED`` exists in the runs directory this script prints nothing
and ends with exit code 2: no score of a test eye is read off before every training is
done (protocol, 2.1 and section 6). The freeze writes that file only where the two
scorers agree; where ``freeze.json`` does not say that they agree, or a file
``SCORERS_DISAGREE.json`` stands, this script prints no score either (first gate, fault
8).

It prints no score without ``harness/reading.sha256``, the file that fixes the reading
of the scores before the test eyes are read, nor where that file is not the one whose
digest the freeze took (addendum 2, section 4, point 3). The file names every file of
both makings of the reading and of their made-up records with its SHA-256, and says
which file is run as the first making and which as the second (``places.reading_names``;
amendment A22, point 2). The SHA-256 of every named file is computed again here, and
where one differs or is missing no score is printed.

It refuses for each of these before it runs a making (amendment A23, point 2): a making
is code from outside the harness, and it is handed the folder with the scores of the
test eyes.

Then it runs both makings itself on the records, each in a process of its own with a
time limit:

    /opt/vev/bin/python -B <its file> --runs <the runs directory> --out <a file>

A making writes a JSON object with one entry a row of the reading, each an object with
the key ``word``. What the two wrote lies in ``makings/`` of the runs directory. No
result file is taken by hand any more. A making that ends with an error, runs out of
its time or writes no such object is named, and no score is printed.

And it prints no score before the two makings were held against each other blind
(addendum 2, section 4, point 5). First only this is printed: for each row, whether the
two agree in every word and in every number to 1e-9, and where they differ the names of
what differs, never a value. Where every row agrees, the scores and the words follow in
the same step. Where a row differs, nothing else is printed until the coordinator has
decided in writing which making holds: ``--holds`` with ``--decision``, the file of that
decision.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import places

SHOWN = (
    "L.all",
    "L.capillary",
    "U.all",
    "U.capillary",
    "K3",
    "K2",
    "P.lumen",
    "P.large",
    "P.capillary",
)
SAME_NUMBER = 1e-9
MAKINGS_FOLDER = "makings"
SECONDS_OF_A_MAKING = 3600
NICE = 15


def differences(a: Any, b: Any, name: str = "") -> list[str]:
    """The names of what differs between two things that the makings gave: a word or a
    truth value that is not the same, a number that differs by more than 1e-9 (two that
    are no number are the same), an entry that one alone has. Names only."""
    if isinstance(a, dict) and isinstance(b, dict):
        found = []
        for key in sorted(set(a) | set(b)):
            inner = f"{name}.{key}" if name else str(key)
            if key not in a or key not in b:
                found.append(f"{inner} (one making alone)")
            else:
                found += differences(a[key], b[key], inner)
        return found
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{name} (another length)"]
        return [
            found
            for index, (x, y) in enumerate(zip(a, b))
            for found in differences(x, y, f"{name}[{index}]")
        ]
    numbers = (int, float)
    if (
        isinstance(a, numbers)
        and isinstance(b, numbers)
        and not isinstance(a, bool)
        and not isinstance(b, bool)
    ):
        if math.isnan(a) and math.isnan(b):
            return []
        if math.isnan(a) or math.isnan(b) or abs(a - b) > SAME_NUMBER:
            return [name]
        return []
    return [] if type(a) is type(b) and a == b else [name]


def rows_compared(first: dict[str, Any], second: dict[str, Any]) -> dict[str, list[str]]:
    """For each row of the reading, the names of what differs between the two makings;
    an empty list where they agree."""
    return {
        row: (
            differences(first[row], second[row])
            if row in first and row in second
            else ["the row (one making alone)"]
        )
        for row in sorted(set(first) | set(second))
    }


def refusal(runs: Path) -> str | None:
    """Why no score is printed and no making is run, or None: the queue has ended, the
    freeze says that the two scorers agree, the file that fixes the reading stands with
    every file that it names (``places.reading_refusal`` computes each SHA-256 again),
    and it is the file whose digest the freeze took."""
    if not (runs / "QUEUE_ENDED").exists():
        return "The queue has not ended: the scores on the test eyes stay sealed."
    frozen_path = runs / "freeze.json"
    frozen = json.loads(frozen_path.read_text()) if frozen_path.exists() else {}
    if not frozen.get("two_scorers", {}).get("agree") or (
        (runs / "SCORERS_DISAGREE.json").exists()
    ):
        return (
            "The two scorers are not known to agree (freeze.json, SCORERS_DISAGREE.json): "
            "no score is printed."
        )
    not_fixed = places.reading_refusal()
    if not_fixed:
        return f"The reading of the scores is not fixed: no score is printed. {not_fixed}"
    if frozen.get("reading_sha256") != places.reading_sha256():
        return (
            "harness/reading.sha256 is not the file whose digest the freeze took: no score "
            "is printed."
        )
    return None


def run_making(number: int, runs: Path, seconds: float) -> tuple[dict[str, Any] | None, str]:
    """Run one making of the reading on the records, in a process of its own: the file
    that ``harness/reading.sha256`` names as making ``number``, with the instrument's
    Python, started in the folder of its file. Returns what it wrote (a JSON object with
    one entry a row, each an object with the key ``word``) and "", or None and why
    not. What it printed goes into a log beside its file, and is not shown."""
    named = places.reading_names()
    file = places.reading_file(named["makings"][number]) if named else None
    if file is None:
        return None, f"making {number} is not named by harness/reading.sha256"
    folder = runs / MAKINGS_FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    out, log = folder / f"making_{number}.json", folder / f"making_{number}.log"
    out.unlink(missing_ok=True)
    env = dict(os.environ)
    env.update(OMP_NUM_THREADS="2", MKL_NUM_THREADS="2")
    for name in ("EXP3D_OPENED", "EXP3D_JOB"):
        env.pop(name, None)
    command = ["nice", "-n", str(NICE), places.PYTHON_INSTRUMENT, "-B", str(file)]
    command += ["--runs", str(runs), "--out", str(out)]
    try:
        with open(log, "w") as handle:
            code = subprocess.call(
                command,
                cwd=file.parent,
                env=env,
                stdout=handle,
                stderr=subprocess.STDOUT,
                timeout=seconds,
            )
    except subprocess.TimeoutExpired:
        return None, f"making {number} did not end within {seconds:.0f} s"
    if code != 0:
        return None, f"making {number} ended with an error (exit {code}; its log: {log})"
    try:
        rows = json.loads(out.read_text())
    except (OSError, ValueError):
        return None, f"making {number} wrote no JSON into {out}"
    if not isinstance(rows, dict) or not rows:
        return None, f"making {number} wrote no JSON object with one entry a row"
    without = sorted(
        str(row)
        for row, entry in rows.items()
        if not isinstance(entry, dict) or "word" not in entry
    )
    if without:
        return None, f"making {number} gives no entry with the key 'word' for {without}"
    return rows, ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("names", nargs="*")
    parser.add_argument("--makings", nargs="*", default=None, help=argparse.SUPPRESS)
    parser.add_argument("--holds", choices=("1", "2"), default=None)
    parser.add_argument("--decision", default=None)
    parser.add_argument(
        "--time-limit",
        type=float,
        default=SECONDS_OF_A_MAKING,
        metavar="SECONDS",
        help="the time that each making has (default: an hour)",
    )
    args = parser.parse_args()
    if args.makings is not None:
        print(
            "No result file of a making is taken by hand: this command runs both makings "
            "itself, as harness/reading.sha256 names them (amendment A22, point 2). No "
            "score is printed."
        )
        return 2
    runs = places.runs_root()
    why = refusal(runs)
    if why:
        print(why)
        return 2
    makings = []
    for number in places.MAKINGS:
        rows, why = run_making(number, runs, args.time_limit)
        if rows is None:
            print(f"No score is printed: {why}.")
            return 2
        makings.append(rows)
    compared = rows_compared(*makings)
    print("the two makings of the reading, row by row:")
    for row, apart in compared.items():
        print(f"  {row}: " + ("agree" if not apart else "differ in " + ", ".join(apart)))
    holds = makings[0]
    if any(compared.values()):
        decided = args.decision is not None and Path(args.decision).exists()
        if args.holds is None or not decided:
            print(
                "The two makings differ: nothing else is printed before the coordinator "
                "has decided in writing which making holds (--holds, --decision)."
            )
            return 3
        holds = makings[int(args.holds) - 1]
        print(
            f"making {args.holds} holds by the coordinator's decision {args.decision}, "
            f"SHA-256 {places.sha256_of(args.decision)}"
        )
    names = tuple(args.names) or SHOWN
    held = json.loads((runs / "scores.json").read_text())
    later = runs / "scores_step_11.json"
    sets = dict(held["runs"])
    if (runs / "STEP_11_ENDED").exists() and later.exists():
        sets.update(json.loads(later.read_text())["runs"])
    print("run, threshold set: " + ", ".join(names))
    for run, by_set in sets.items():
        for tag, part in by_set.items():
            row = ", ".join(f"{part['main'].get(name, float('nan')):.4f}" for name in names)
            print(f"{run}, {tag}: {row}")
    for key, numbers in held["rules"].get("main", {}).items():
        row = ", ".join(f"{numbers.get(name, float('nan')):.4f}" for name in names)
        print(f"{key}: {row}")
    print("the words of the reading:")
    for row, entry in holds.items():
        print(f"  {row}: {entry['word']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
