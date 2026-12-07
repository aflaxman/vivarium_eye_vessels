"""What the reading of ``reading/a`` does where another file stands in the helper's place.

    helper_states_of_a.py        # writes helper_states_of_a.json beside this file

A copy of ``reading/a/read.py`` is put where ``../../protocol/power_of_the_rule.py`` is a
file of this script, and run as the harness runs a making (a process of its own, started
in the folder of the copy, nice 15, two threads) on the made-up records of the case
``all_pass`` and on the same records without ``scores.json``. The frozen helper is not
touched. Held for each state: the exit code, whether a reading was written, and the word
of each row or why it has none.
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
PYTHON = "/opt/vev/bin/python"
WORK = HERE / "work_of_the_helper_states"
STATES: dict[str, str | None] = {
    "the file is not there": None,
    "the file is no Python": "def caught_nine_in_ten(:\n",
    "the file ends in an error while it is loaded": "raise RuntimeError('made up')\n",
    "the file ends the process with exit code 0 while it is loaded": (
        "import sys\n\nsys.exit(0)\n"
    ),
    "the file ends the process and names no exit code while it is loaded": (
        "raise SystemExit\n"
    ),
    "the file ends the process with exit code 3 while it is loaded": (
        "import sys\n\nsys.exit(3)\n"
    ),
    "the file has no name caught_nine_in_ten": (
        "def another(spread, margin, n):\n    return 0.1\n"
    ),
    "caught_nine_in_ten is no function (a number)": "caught_nine_in_ten = 0.1\n",
    "caught_nine_in_ten is no function (a class)": (
        "class caught_nine_in_ten:\n    def __init__(self, spread, margin, n):\n        pass\n"
    ),
    "caught_nine_in_ten is no function (an object that can be called)": (
        "import functools\n\n\ndef number(first, spread, margin, n):\n    return 0.1\n\n\n"
        "caught_nine_in_ten = functools.partial(number, 0)\n"
    ),
    "caught_nine_in_ten is no function (a built-in)": "caught_nine_in_ten = max\n",
    "the function fails in every call": (
        "def caught_nine_in_ten(spread, margin, n):\n    raise RuntimeError('made up')\n"
    ),
    "the function gives no number (NaN)": (
        "def caught_nine_in_ten(spread, margin, n):\n    return float('nan')\n"
    ),
    "the function gives a text": "def caught_nine_in_ten(spread, margin, n):\n    return 'x'\n",
    "the function ends the process with exit code 0 in a call": (
        "import sys\n\n\ndef caught_nine_in_ten(spread, margin, n):\n    sys.exit(0)\n"
    ),
    "the file ends the process past Python with exit code 0 while it is loaded": (
        "import os\n\nos._exit(0)\n"
    ),
    "the function gives a text that reads as a number": (
        "def caught_nine_in_ten(spread, margin, n):\n    return '0.1'\n"
    ),
    "the function gives a number": (
        "def caught_nine_in_ten(spread, margin, n):\n    return 0.1\n"
    ),
}


def run(helper: str | None, runs: Path) -> dict[str, Any]:
    place = WORK / "exp1"
    if place.exists():
        shutil.rmtree(place)
    making = place / "reading" / "a"
    making.mkdir(parents=True)
    shutil.copy(READING / "a" / "read.py", making / "read.py")
    (place / "protocol").mkdir()
    if helper is not None:
        (place / "protocol" / "power_of_the_rule.py").write_text(helper)
    out = WORK / "making.json"
    out.unlink(missing_ok=True)
    command = ["nice", "-n", "15", PYTHON, "-B", str(making / "read.py")]
    command += ["--runs", str(runs), "--out", str(out)]
    env = dict(os.environ, OMP_NUM_THREADS="2", MKL_NUM_THREADS="2")
    ended = subprocess.run(command, cwd=making, env=env, capture_output=True, timeout=300)
    wrote = json.loads(out.read_text()) if out.exists() else None
    return {
        "exit_code": ended.returncode,
        "wrote_a_reading": wrote is not None,
        "rows": (
            None
            if wrote is None
            else {row: e.get("not_read_because", e.get("word")) for row, e in wrote.items()}
        ),
    }


def main() -> int:
    WORK.mkdir(exist_ok=True)
    runs = WORK / "all_pass"
    made = ["nice", "-n", "15", PYTHON, "-B", str(READING / "records" / "make_records.py")]
    subprocess.run(
        made + ["all_pass", str(runs)], check=True, capture_output=True, timeout=300
    )
    without_scores = WORK / "all_pass_without_scores"
    shutil.copytree(runs, without_scores)
    (without_scores / "scores.json").unlink()
    found = {}
    for state, helper in STATES.items():
        found[state] = {
            "on the records of all_pass": run(helper, runs),
            "on the same records without scores.json": run(helper, without_scores),
        }
        print(state, json.dumps(found[state]), flush=True)
    shutil.rmtree(WORK)
    (HERE / "helper_states_of_a.json").write_text(json.dumps(found, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
