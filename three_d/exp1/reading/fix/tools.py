"""Tools of the stage that fixes the reading of experiment 3D-1.

The two makings of the reading (``reading/a/read.py`` and ``reading/b/read.py``) and the
made-up records (``reading/records``) are held here as they stand, before their SHA-256
go into ``harness/reading.sha256``. Nothing here changes a making or a record, and
nothing here opens a record of the queue: every runs directory is made up by
``make_records.py`` and goes again when it has been read.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
FIX = Path(__file__).resolve().parent
READING = FIX.parent
EXPERIMENT = READING.parent
CLEAN = FIX / "clean" / "reading"
WORK = FIX / "work"
PYTHON = "/opt/vev/bin/python"
ROWS = ("S1", "S2", "S2x", "S3", "S4", "S4-K", "S5")
SAME_NUMBER = 1e-9
NICE = 15
SECONDS = 300
# Which making is run as the first and which as the second (harness/reading.sha256).
NUMBER_OF = {"a": 1, "b": 2}


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digests(folder: Path) -> dict[str, str]:
    """The SHA-256 of every file below a folder, by its path below it. A folder that is
    reached through a link is not entered."""
    found = {}
    for root, _, names in os.walk(folder):
        for name in names:
            path = Path(root) / name
            if path.is_file():
                found[path.relative_to(folder).as_posix()] = sha256_of(path)
    return dict(sorted(found.items()))


def cases(records: Path) -> list[str]:
    return list(json.loads((records / "cases.json").read_text())["cases"])


def make_case(records: Path, case: str, out: Path) -> str:
    """Make the runs directory of one made-up case anew with the generator of a records
    folder, in a process of its own. Returns the digest that the generator prints."""
    command = ["nice", "-n", str(NICE), PYTHON, "-B", str(records / "make_records.py")]
    done = subprocess.run(
        command + [case, str(out)],
        cwd=records,
        check=True,
        capture_output=True,
        text=True,
        timeout=SECONDS,
    )
    return done.stdout.strip()


def run_as_the_harness(
    file: Path, runs: Path, number: int, seconds: float = SECONDS
) -> tuple[int, Path, Path]:
    """Run one making as ``print_scores.run_making`` of the harness builds the command:
    the instrument's Python with ``-B``, a process of its own that is started in the
    folder of the file, at nice 15 with two threads, with ``--runs`` and with ``--out``
    as ``makings/making_<number>.json`` of the runs directory; what it prints goes into
    the log beside. Returns the exit code, the file of ``--out`` and the log."""
    folder = runs / "makings"
    folder.mkdir(parents=True, exist_ok=True)
    out, log = folder / f"making_{number}.json", folder / f"making_{number}.log"
    out.unlink(missing_ok=True)
    env = dict(os.environ)
    env.update(OMP_NUM_THREADS="2", MKL_NUM_THREADS="2")
    for name in ("EXP3D_OPENED", "EXP3D_JOB"):
        env.pop(name, None)
    command = ["nice", "-n", str(NICE), PYTHON, "-B", str(file)]
    command += ["--runs", str(runs), "--out", str(out)]
    with open(log, "w") as handle:
        code = subprocess.call(
            command,
            cwd=file.parent,
            env=env,
            stdout=handle,
            stderr=subprocess.STDOUT,
            timeout=seconds,
        )
    return code, out, log


def differences(a: Any, b: Any, name: str = "") -> list[str]:
    """The names of what differs between two things that the makings gave, by the rule
    of the harness: words and truth values the same, numbers the same to 1e-9, two
    numbers that are both no number the same, null equal to null only, lists of one
    length and order, and an entry that one alone has is a difference."""
    if isinstance(a, dict) and isinstance(b, dict):
        found = []
        for key in sorted(set(a) | set(b)):
            inner = f"{name}.{key}" if name else str(key)
            if key not in a or key not in b:
                found.append(f"{inner} (one alone)")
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


def order_of_names(a: Any, b: Any, name: str = "") -> list[str]:
    """Where two objects hold the same names in another order."""
    found = []
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) == set(b) and list(a) != list(b):
            found.append(name or "<the object>")
        for key in a:
            if key in b:
                found += order_of_names(a[key], b[key], f"{name}.{key}" if name else key)
    elif isinstance(a, list) and isinstance(b, list):
        for index, (x, y) in enumerate(zip(a, b)):
            found += order_of_names(x, y, f"{name}[{index}]")
    return found


def form_of_the_harness(rows: Any) -> list[str]:
    """What ``print_scores.run_making`` would refuse in what a making wrote, and what
    the task of the reading asks beside: one JSON object, one entry a row of the
    reading and no other, each an object with the key ``word``."""
    if not isinstance(rows, dict) or not rows:
        return ["no JSON object with one entry a row"]
    found = [
        f"{row}: no object with the key 'word'"
        for row, entry in rows.items()
        if not isinstance(entry, dict) or "word" not in entry
    ]
    if tuple(rows) != ROWS:
        found.append(f"the rows are {list(rows)}")
    return found


def words_against_the_answer(given: dict[str, Any], answer: dict[str, Any]) -> list[str]:
    """Where the words of a reading differ from the answer by construction of a case:
    the word of every row, on three and on five seeds, the two readings of a tie, the
    arms that seeds 3 and 4 are called for, and the rows that cannot be read."""
    found = []
    not_read = {
        row: why for row, why in answer.get("not_read_because", {}).items() if why is not None
    }
    for row in ROWS:
        of_row = given.get(row)
        if not isinstance(of_row, dict):
            found.append(f"{row} (no entry)")
        elif row in not_read:
            if of_row != {"word": None, "not_read_because": not_read[row]}:
                found.append(f"{row} (a row that cannot be read: two keys, to the letter)")
        elif "not_read_because" in of_row:
            found.append(f"{row}.not_read_because (the answer reads the row)")
        else:
            for key in ("word", "word_on_three_seeds", "word_on_five_seeds", "two_readings"):
                if key not in of_row or differences(of_row[key], answer[key][row]):
                    found.append(f"{row}.{key}")
            called = of_row.get("seeds_3_and_4", {}).get("arms", "<absent>")
            if differences(called, answer["seeds_3_and_4_called_for"][row]):
                found.append(f"{row}.seeds_3_and_4.arms")
    return found
