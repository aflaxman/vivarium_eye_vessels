"""A26, points 19 (d) and 21 (c), and what no text decides beside them: both makings run
as the harness runs a making, from a place where another file stands for the helper.

    helper_states.py        # writes helper_states.json

A copy of each making is put where ``../../protocol/power_of_the_rule.py`` is a file of
this script, and run on the made-up runs directory of the base case. The frozen helper is
not touched. Held: the exit code, whether a reading was written, and whether the two
readings are the same by the rule of the harness.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from typing import Any

import as_the_harness
import tools

sys.dont_write_bytecode = True
PLACE = as_the_harness.WORK / "helper_states"
STATES: dict[str, str | None] = {
    "it is not there": None,
    "it is no Python": "def caught_nine_in_ten(:\n",
    "it ends in an error while it is loaded": "raise RuntimeError('made up')\n",
    "it ends the process with exit code 0 while it is loaded": "import sys\nsys.exit(0)\n",
    "it ends the process with exit code 3 while it is loaded": "import sys\nsys.exit(3)\n",
    "it has no function caught_nine_in_ten": "def another(spread, margin, n):\n    return 0.1\n",
    "caught_nine_in_ten is no function": "caught_nine_in_ten = 0.1\n",
    "the function fails in every call": (
        "def caught_nine_in_ten(spread, margin, n):\n    raise RuntimeError('made up')\n"
    ),
    "the function gives no number (NaN)": (
        "def caught_nine_in_ten(spread, margin, n):\n    return float('nan')\n"
    ),
    "the function gives a text": "def caught_nine_in_ten(spread, margin, n):\n    return 'x'\n",
    "the function ends the process with exit code 0 in a call": (
        "import sys\ndef caught_nine_in_ten(spread, margin, n):\n    sys.exit(0)\n"
    ),
    # round 4: what a function of the file is, and what ends the process
    "caught_nine_in_ten is a lambda": "caught_nine_in_ten = lambda spread, margin, n: 0.1\n",
    "caught_nine_in_ten is an object that can be called": (
        "class Caught:\n    def __call__(self, spread, margin, n):\n        return 0.1\n"
        "caught_nine_in_ten = Caught()\n"
    ),
    "caught_nine_in_ten is a class": (
        "class caught_nine_in_ten(float):\n    def __new__(cls, spread, margin, n):\n"
        "        return float.__new__(cls, 0.1)\n"
    ),
    "caught_nine_in_ten is a built-in function": "caught_nine_in_ten = max\n",
    "caught_nine_in_ten is a function with some arguments set (functools.partial)": (
        "import functools\ndef caught(spread, margin, n, more):\n    return 0.1\n"
        "caught_nine_in_ten = functools.partial(caught, more=1)\n"
    ),
    "caught_nine_in_ten is a text": "caught_nine_in_ten = 'caught'\n",
    "caught_nine_in_ten is None": "caught_nine_in_ten = None\n",
    "it ends the process at once (os._exit) with exit code 0 while it is loaded": (
        "import os\nos._exit(0)\n"
    ),
    "it ends the process at once (os._exit) with exit code 3 while it is loaded": (
        "import os\nos._exit(3)\n"
    ),
    "the function ends the process with exit code 3 in a call": (
        "import sys\ndef caught_nine_in_ten(spread, margin, n):\n    sys.exit(3)\n"
    ),
    "the function takes two arguments": (
        "def caught_nine_in_ten(spread, margin):\n    return 0.1\n"
    ),
    "the function gives an infinite number": (
        "def caught_nine_in_ten(spread, margin, n):\n    return float('inf')\n"
    ),
    "the function gives a truth value": (
        "def caught_nine_in_ten(spread, margin, n):\n    return True\n"
    ),
    "the function gives nothing (None)": (
        "def caught_nine_in_ten(spread, margin, n):\n    return None\n"
    ),
    "the function stops the reading (KeyboardInterrupt) in a call": (
        "def caught_nine_in_ten(spread, margin, n):\n    raise KeyboardInterrupt\n"
    ),
    "it stops the reading (KeyboardInterrupt) while it is loaded": "raise KeyboardInterrupt\n",
}


def main() -> int:
    as_the_harness.WORK.mkdir(exist_ok=True)
    runs = as_the_harness.made("all_pass")
    found: dict[str, Any] = {}
    for state, text in STATES.items():
        if PLACE.exists():
            shutil.rmtree(PLACE)
        wrote: dict[str, Any] = {}
        of_state: dict[str, Any] = {}
        for making in ("a", "b"):
            folder = PLACE / "reading" / making
            folder.mkdir(parents=True)
            shutil.copy(tools.HERE / making / "read.py", folder / "read.py")
            helper = PLACE / "protocol" / "power_of_the_rule.py"
            helper.parent.mkdir(exist_ok=True)
            if text is not None:
                helper.write_text(text)
            out = PLACE / f"making_{making}.json"
            code, seconds, said = as_the_harness.run(folder / "read.py", runs, out)
            wrote[making] = json.loads(out.read_text()) if out.exists() else None
            of_state[making] = {
                "exit_code": code,
                "wrote_a_reading": wrote[making] is not None,
                "rows": (
                    None
                    if wrote[making] is None
                    else {
                        row: wrote[making][row].get(
                            "not_read_because", wrote[making][row].get("word")
                        )
                        for row in tools.ROWS
                    }
                ),
            }
        both = wrote["a"] is not None and wrote["b"] is not None
        of_state["the_two_readings_differ_in"] = (
            tools.differences(wrote["a"], wrote["b"])[:8] if both else None
        )
        of_state["the_two_end_alike"] = (
            (of_state["a"]["exit_code"] == 0) == (of_state["b"]["exit_code"] == 0)
            and of_state["a"]["wrote_a_reading"] == of_state["b"]["wrote_a_reading"]
            and not of_state["the_two_readings_differ_in"]
        )
        found[state] = of_state
        print(state, json.dumps(of_state), flush=True)
    shutil.rmtree(PLACE)
    shutil.rmtree(runs)
    (tools.HERE / "helper_states.json").write_text(json.dumps(found, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
