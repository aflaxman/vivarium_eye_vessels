"""The states of point 1 of ``reading/compare/round4/for_b.md``, tried as the list tried them.

    helper_states_of_the_list.py        # writes helper_states_of_the_list.json

The making as it stood before this round (``before/read.py``) and the making as it is now
(``reading/b/read.py``) are each copied to a place where another file stands for the
helper, and run as a making is called on the made-up records of the case ``all_pass``. The
frozen helper is not touched. Held for each state and each of the two: the exit code,
whether a reading was written, and its words.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
READING = HERE.parent
RECORDS = READING / "records"
WORK = HERE / "work_helper_states"
PYTHON = "/opt/vev/bin/python"
MAKINGS = {
    "as it stood": HERE / "before" / "read.py",
    "as it is now": READING / "b" / "read.py",
}
ROWS = ("S1", "S2", "S2x", "S3", "S4", "S4-K", "S5")
# The four states of the list in which the name can be called and is no function, and
# the two kinds of function.
STATES: dict[str, str] = {
    "an object that can be called": (
        "class Caught:\n    def __call__(self, spread, margin, n):\n        return 0.1\n"
        "caught_nine_in_ten = Caught()\n"
    ),
    "a class": (
        "class caught_nine_in_ten(float):\n    def __new__(cls, spread, margin, n):\n"
        "        return float.__new__(cls, 0.1)\n"
    ),
    "a built-in function": "caught_nine_in_ten = max\n",
    "a function with some arguments set": (
        "import functools\ndef caught(spread, margin, n, more):\n    return 0.1\n"
        "caught_nine_in_ten = functools.partial(caught, more=1)\n"
    ),
    "a function that lambda makes": "caught_nine_in_ten = lambda spread, margin, n: 0.1\n",
    "a function that def makes": "def caught_nine_in_ten(spread, margin, n):\n    return 0.1\n",
}
NO_FUNCTION = tuple(STATES)[:4]


def tried(making: Path, helper: str, runs: Path) -> dict[str, Any]:
    place = WORK / "place"
    shutil.rmtree(place, ignore_errors=True)
    copy_of_the_making = place / "reading" / "b" / "read.py"
    copy_of_the_making.parent.mkdir(parents=True)
    shutil.copy(making, copy_of_the_making)
    (place / "protocol").mkdir()
    (place / "protocol" / "power_of_the_rule.py").write_text(helper)
    out = place / "out.json"
    env = dict(os.environ, OMP_NUM_THREADS="2", MKL_NUM_THREADS="2")
    command = ["nice", "-n", "15", PYTHON, "-B", str(copy_of_the_making)]
    done = subprocess.run(
        command + ["--runs", str(runs), "--out", str(out)],
        cwd=copy_of_the_making.parent,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    rows = json.loads(out.read_text()) if out.exists() else None
    found = {
        "exit_code": done.returncode,
        "wrote_a_reading": rows is not None,
        "words": None if rows is None else {row: rows[row].get("word") for row in ROWS},
        "last_line_printed": (done.stderr.strip().split("\n") or [""])[-1][-200:],
    }
    shutil.rmtree(place)
    return found


def main() -> int:
    shutil.rmtree(WORK, ignore_errors=True)
    runs = WORK / "all_pass"
    subprocess.run(
        [PYTHON, "-B", str(RECORDS / "make_records.py"), "all_pass", str(runs)],
        check=True,
        capture_output=True,
    )
    found: dict[str, Any] = {}
    for state, helper in STATES.items():
        found[state] = {name: tried(making, helper, runs) for name, making in MAKINGS.items()}
        print(state, json.dumps(found[state]), flush=True)
    shutil.rmtree(WORK)
    now = {state: found[state]["as it is now"] for state in STATES}
    stood = {state: found[state]["as it stood"] for state in STATES}
    result = {
        "as_the_list_asks": all(
            now[state]["exit_code"] == 1 and not now[state]["wrote_a_reading"]
            for state in NO_FUNCTION
        )
        and all(
            now[state]["exit_code"] == 0 and now[state]["wrote_a_reading"]
            for state in STATES
            if state not in NO_FUNCTION
        ),
        "as_the_list_found_the_making": all(
            stood[state]["exit_code"] == 0 and stood[state]["wrote_a_reading"]
            for state in STATES
        ),
        "states": found,
    }
    (HERE / "helper_states_of_the_list.json").write_text(json.dumps(result, indent=1) + "\n")
    print("as the list asks:", result["as_the_list_asks"])
    return 0 if result["as_the_list_asks"] else 1


if __name__ == "__main__":
    sys.exit(main())
