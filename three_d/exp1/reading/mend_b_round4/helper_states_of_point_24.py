"""The states of the helper that point 24 of A26 speaks of, tried as a making is called.

    helper_states_of_point_24.py        # writes helper_states_of_point_24.json

Three makings are each copied to a place where another file stands for the helper, and run
as a making is called on the made-up records of the case ``all_pass``: the making as it
stood before round 4 (``before/read.py``), as the first mend of round 4 left it
(``as_the_first_mender_left_it/read.py``) and as it is now (``reading/b/read.py``). The
frozen helper is not touched. Held for each state and each making: the exit code, whether
a reading was written, and its words.

What point 24 asks of each state stands beside it: (b) only a def of that name in the
helper's file is taken, and anything else is an error and no reading; (c) a helper that
ends the process ends the making with the exit code that the helper gave, without a
reading. A file that asks for the end while it is loaded is stopped by the making and is a
helper that cannot be loaded (A26, 22 (c) and 23): exit code 1.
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
    "as it stood before round 4": HERE / "before" / "read.py",
    "as the first mend of round 4 left it": HERE / "as_the_first_mender_left_it" / "read.py",
    "as it is now": READING / "b" / "read.py",
}
ROWS = ("S1", "S2", "S2x", "S3", "S4", "S4-K", "S5")
ELSEWHERE = "def caught_nine_in_ten(spread, margin, n):\n    return 0.1\n"
A_DEF = "def caught_nine_in_ten(spread, margin, n):\n    return 0.1\n"
# state -> (the file in the helper's place, the exit code that is asked, a reading or none)
STATES: dict[str, tuple[str, int, bool]] = {
    # the four states of the list of round 4
    "an object that can be called": (
        "class Caught:\n    def __call__(self, spread, margin, n):\n        return 0.1\n"
        "caught_nine_in_ten = Caught()\n",
        1,
        False,
    ),
    "a class": (
        "class caught_nine_in_ten(float):\n    def __new__(cls, spread, margin, n):\n"
        "        return float.__new__(cls, 0.1)\n",
        1,
        False,
    ),
    "a built-in function": ("caught_nine_in_ten = max\n", 1, False),
    "a function with some arguments set": (
        "import functools\ndef caught(spread, margin, n, more):\n    return 0.1\n"
        "caught_nine_in_ten = functools.partial(caught, more=1)\n",
        1,
        False,
    ),
    # a function of Python that is no def of that name in the helper's file
    "a function that lambda makes": (
        "caught_nine_in_ten = lambda spread, margin, n: 0.1\n",
        1,
        False,
    ),
    "a def of another name": (
        "def caught(spread, margin, n):\n    return 0.1\ncaught_nine_in_ten = caught\n",
        1,
        False,
    ),
    "a def of that name in another file": (
        "import importlib.util\nfrom pathlib import Path\n"
        "spec = importlib.util.spec_from_file_location(\n"
        "    'elsewhere', Path(__file__).with_name('elsewhere.py')\n)\n"
        "elsewhere = importlib.util.module_from_spec(spec)\n"
        "spec.loader.exec_module(elsewhere)\n"
        "caught_nine_in_ten = elsewhere.caught_nine_in_ten\n",
        1,
        False,
    ),
    "a def of that name made from a text": (
        "exec('def caught_nine_in_ten(spread, margin, n):\\n    return 0.1\\n')\n",
        1,
        False,
    ),
    # the helper
    "a def of that name in the file": (A_DEF, 0, True),
    # a helper that ends the process
    "it ends the process at once while it is loaded, with 0": (
        "import os\nos._exit(0)\n",
        0,
        False,
    ),
    "it ends the process at once while it is loaded, with 3": (
        "import os\nos._exit(3)\n",
        3,
        False,
    ),
    "it asks for the end in a call, with 0": (
        "import sys\ndef caught_nine_in_ten(spread, margin, n):\n    sys.exit(0)\n",
        0,
        False,
    ),
    "it asks for the end in a call, with 3": (
        "import sys\ndef caught_nine_in_ten(spread, margin, n):\n    sys.exit(3)\n",
        3,
        False,
    ),
    "it ends the process at once in a call, with 0": (
        "import os\ndef caught_nine_in_ten(spread, margin, n):\n    os._exit(0)\n",
        0,
        False,
    ),
    # a file that asks for the end while it is loaded: the making stops it
    "it asks for the end while it is loaded, with 0": ("import sys\nsys.exit(0)\n", 1, False),
    "it asks for the end while it is loaded, with 3": ("import sys\nsys.exit(3)\n", 1, False),
}


def tried(making: Path, helper: str, runs: Path) -> dict[str, Any]:
    place = WORK / "place"
    shutil.rmtree(place, ignore_errors=True)
    copy_of_the_making = place / "reading" / "b" / "read.py"
    copy_of_the_making.parent.mkdir(parents=True)
    shutil.copy(making, copy_of_the_making)
    (place / "protocol").mkdir()
    (place / "protocol" / "power_of_the_rule.py").write_text(helper)
    (place / "protocol" / "elsewhere.py").write_text(ELSEWHERE)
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
    for state, (helper, code, reading) in STATES.items():
        by_making = {name: tried(making, helper, runs) for name, making in MAKINGS.items()}
        now = by_making["as it is now"]
        found[state] = {
            "asked": {"exit_code": code, "wrote_a_reading": reading},
            "as_asked_now": now["exit_code"] == code and now["wrote_a_reading"] is reading,
            **by_making,
        }
        print(state, found[state]["as_asked_now"], now["exit_code"], flush=True)
    shutil.rmtree(WORK)
    result = {
        "as_point_24_asks": all(entry["as_asked_now"] for entry in found.values()),
        "states_in_which_this_mend_changed_what_the_making_gives": [
            state
            for state, entry in found.items()
            if (
                entry["as it is now"]["exit_code"],
                entry["as it is now"]["wrote_a_reading"],
            )
            != (
                entry["as the first mend of round 4 left it"]["exit_code"],
                entry["as the first mend of round 4 left it"]["wrote_a_reading"],
            )
        ],
        "states": found,
    }
    (HERE / "helper_states_of_point_24.json").write_text(json.dumps(result, indent=1) + "\n")
    print("as point 24 asks:", result["as_point_24_asks"])
    return 0 if result["as_point_24_asks"] else 1


if __name__ == "__main__":
    sys.exit(main())
