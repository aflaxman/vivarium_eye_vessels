"""Faults planted where a making loads the helper (A26, points 19 (d), 21 (c), 22 (c), 23).
No made-up record can notice such a fault: with the frozen helper in its place every copy
reads alike. So each is tried as the states of the helper are tried: a copy of the making
with the fault, and the making as it stands, are run as the harness runs a making, from a
place where another file stands for the helper, on the records of one made-up case.

    helper_faults.py        # writes helper_faults.json

A fault is noticed when the copy with the fault ends otherwise than the making as it
stands: another exit code, or a reading where none was written. The frozen helper is not
touched, and no file of a making is changed.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from typing import Any

import as_the_harness
import faults
import tools

sys.dont_write_bytecode = True
PLACE = as_the_harness.WORK / "helper_faults"
NO_FUNCTION = "caught_nine_in_ten = 0.1\n"
ENDS_THE_PROCESS = "import sys\nsys.exit(0)\n"
BUILT_IN = "caught_nine_in_ten = max\n"
# (name, making, the kind of fault, old text, new text, the file in the helper's place,
# the made-up case)
FAULTS: list[tuple[str, str, str, Any, Any, str | None, str]] = [
    (
        "ha1",
        "a",
        "a name that is no function is taken for the helper",
        "    if not isinstance(function, types.FunctionType):\n"
        '        raise ImportError(f"{POWER_OF_THE_RULE} gives no function caught_nine_in_ten")\n',
        "",
        NO_FUNCTION,
        "all_pass",
    ),
    (
        "ha2",
        "a",
        "a file that ends the process while it is loaded ends the making with its exit code",
        "    except SystemExit as ended:",
        "    except ZeroDivisionError as ended:",
        ENDS_THE_PROCESS,
        "all_pass",
    ),
    (
        "ha3",
        "a",
        "the helper is not loaded where no row can be read",
        "    power = power or Power()",
        "    power = power or (Power() if records.runs else Power(lambda s, m, n: 0.0))",
        None,
        "no_scores_json",
    ),
    (
        "ha4",
        "a",
        "whatever can be called is taken for the helper",
        "    if not isinstance(function, types.FunctionType):",
        "    if not callable(function):",
        BUILT_IN,
        "all_pass",
    ),
    (
        "hb1",
        "b",
        "a name that is no function is taken for the helper",
        "            if not callable(found):\n"
        '                raise ImportError("it has no function caught_nine_in_ten")\n',
        "",
        NO_FUNCTION,
        "all_pass",
    ),
    (
        "hb2",
        "b",
        "a file that ends the process while it is loaded ends the making with its exit code",
        "        except (Exception, SystemExit) as error:",
        "        except Exception as error:",
        ENDS_THE_PROCESS,
        "all_pass",
    ),
    (
        "hb3",
        "b",
        "the helper is not loaded where no row can be read",
        [
            "    try:\n        the_helper()\n    except HelperNotLoaded:",
            "    the_helper()\n    found: dict[str, Any] = {}",
        ],
        [
            '    try:\n        if (Path(args.runs) / "scores.json").exists():\n'
            "            the_helper()\n    except HelperNotLoaded:",
            "    if records.scores_stand:\n        the_helper()\n"
            "    found: dict[str, Any] = {}",
        ],
        None,
        "no_scores_json",
    ),
]


def ended(source: str, helper: str | None, runs: Path) -> dict[str, Any]:
    """How a making with this text ends where this file stands for the helper."""
    if PLACE.exists():
        shutil.rmtree(PLACE)
    folder = PLACE / "reading" / "making"
    folder.mkdir(parents=True)
    (folder / "read.py").write_text(source)
    (PLACE / "protocol").mkdir()
    if helper is not None:
        (PLACE / "protocol" / "power_of_the_rule.py").write_text(helper)
    out = PLACE / "making.json"
    code, _, _ = as_the_harness.run(folder / "read.py", runs, out)
    wrote = json.loads(out.read_text()) if out.exists() else None
    return {
        "exit_code": code,
        "wrote_a_reading": wrote is not None,
        "rows": (
            None
            if wrote is None
            else {
                row: wrote[row].get("not_read_because", wrote[row].get("word"))
                for row in tools.ROWS
            }
        ),
    }


def main() -> int:
    as_the_harness.WORK.mkdir(exist_ok=True)
    made: dict[str, Path] = {}
    found: dict[str, Any] = {}
    for name, making, kind, old, new, helper, case in FAULTS:
        if case not in made:
            made[case] = as_the_harness.made(case)
        source = (tools.HERE / making / "read.py").read_text()
        text = faults.changed(source, old, new)
        if text is None:
            found[name] = {"making": making, "kind": kind, "planted": False}
            print(name, "NOT PLANTED: an old text does not stand once", flush=True)
            continue
        as_it_stands = ended(source, helper, made[case])
        with_the_fault = ended(text, helper, made[case])
        noticed = (as_it_stands["exit_code"] == 0) != (with_the_fault["exit_code"] == 0) or (
            as_it_stands["wrote_a_reading"] != with_the_fault["wrote_a_reading"]
        )
        found[name] = {
            "making": making,
            "kind": kind,
            "planted": True,
            "the_file_in_the_helpers_place": helper,
            "case": case,
            "as_it_stands": as_it_stands,
            "with_the_fault": with_the_fault,
            "noticed": noticed,
        }
        print(
            name, "noticed" if noticed else "NOT NOTICED", json.dumps(found[name]), flush=True
        )
    shutil.rmtree(PLACE)
    for runs in made.values():
        shutil.rmtree(runs)
    (tools.HERE / "helper_faults.json").write_text(json.dumps(found, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
