"""A short form of ``every_combination.py`` for a copy with a planted fault, and the words
that the long form does not plant: an arm that is "not checked", an arm without an entry,
and no ``trained_out.json`` at all.

    quick.py --harness COPY --before COPY_AS_IT_STANDS --work DIR --out FILE

Part 1: the 64 sets of late arms among the six arms of the rows, cuts 0 and 3, every
single row, all rows, the six that call, and two pairs. Part 2: each arm in turn with the
word "not checked" or with no entry, beside no late arm or one of four, and no file: a row
is planned at 4,000 steps only where an arm of it has "not trained out". The rule is that
of ``every_combination.py``; every runs folder is made up.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

import every_combination as ec

SIX = ("R", "H", "N", "Z", "X", "2D-V")


def other_words(module: Any, before: Any, runs: Path, readings: dict) -> dict[str, Any]:
    calling = tuple(row for row in readings if row not in ec.ROWS_THAT_CALL_NO_SEEDS)
    row_sets = [(row,) for row in readings] + [calling]
    cases = differ = 0
    examples: list[dict[str, Any]] = []

    def held(late: frozenset[str], cut: int, what: str) -> None:
        nonlocal cases, differ
        begun = runs / "test_eyes_begun.json"
        if cut:
            begun.write_text(json.dumps({"cut": cut}))
        else:
            begun.unlink(missing_ok=True)
        for rows in row_sets:
            cases += 1
            want = ec.asked(rows, late, cut, readings)
            code, said = ec.listed(module, rows)
            wrong: list[str] = []
            if want is None:
                if code != 2 or (code, said) != ec.listed(before, rows):
                    wrong.append("the refusal is not the print of before")
            elif code != 0:
                wrong.append(f"exit code {code}")
            else:
                names = [line[9:] for line in said.splitlines()]
                wrong += ec.held_against_the_plan(module, runs, rows, cut, want, names)
            if wrong:
                differ += 1
                if len(examples) < 10:
                    examples.append(
                        {"words": what, "late": sorted(late), "cut": cut, "rows": list(rows)}
                    )

    for arm in ec.ARMS:
        for word in ("not checked", None):
            others = [frozenset()] + [
                frozenset({other}) for other in ("R", "H", "N", "2D-V") if other != arm
            ]
            for late in others:
                found = {
                    name: {"word": "not trained out" if name in late else "trained out"}
                    for name in ec.ARMS
                }
                if word is None:
                    del found[arm]
                else:
                    found[arm] = {"word": word}
                (runs / "trained_out.json").write_text(json.dumps({"at_2000": found}))
                for cut in (0, 3, 6):
                    held(late, cut, f"{arm}: {word or 'no entry'}")
    (runs / "trained_out.json").unlink()
    for cut in range(7):
        held(frozenset(), cut, "no trained_out.json")
    (runs / "trained_out.json").write_text(json.dumps({"line": 0.95}))
    for cut in range(7):
        held(frozenset(), cut, "trained_out.json without at_2000")
    return {"cases": cases, "differ": differ, "examples": examples}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--harness", type=Path, required=True)
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    harness, before_path = args.harness.resolve(), args.before.resolve()
    work = args.work.resolve()
    if work.exists():
        raise SystemExit(f"{work} exists already.")
    runs = work / "runs"
    ec.a_made_up_folder(runs)
    os.environ["EXP3D_RUNS"] = str(runs)
    os.environ["EXP3D_CACHE"] = str(work / "no_cache")
    sys.path.insert(0, str(harness))
    module = ec.load(harness, "run_queue")
    before = ec.load(before_path, "run_queue_as_it_stands")
    readings: dict[str, tuple[str, ...]] = dict(sys.modules["places"].READINGS)
    rows_all = tuple(readings)
    calling = tuple(row for row in rows_all if row not in ec.ROWS_THAT_CALL_NO_SEEDS)
    row_sets = [(row,) for row in rows_all]
    row_sets += [
        rows_all,
        calling,
        ("S1", "S4"),
        ("S4", "S1", "S4"),
        ("S1", "S2"),
        ("S3", "S5"),
    ]
    eight = ec.ARMS
    ec.ARMS = SIX
    found: dict[str, Any] = {"harness": str(harness)}
    try:
        found["sweep"] = ec.sweep(module, before, runs, row_sets, [0, 3])
    except Exception as why:  # a planted fault may break the plan itself
        found["sweep"] = {"counts": {"differ": -1}, "broke": repr(why)}
    ec.ARMS = eight
    (runs / "step_11.json").unlink(missing_ok=True)
    try:
        found["other_words"] = other_words(module, before, runs, readings)
    except Exception as why:
        found["other_words"] = {"differ": -1, "broke": repr(why)}
    args.out.write_text(json.dumps(found, indent=1))
    differ = found["sweep"]["counts"]["differ"], found["other_words"]["differ"]
    print(f"quick: {differ[0]} of the sweep differ, {differ[1]} of the other words")
    return 1 if any(differ) else 0


if __name__ == "__main__":
    sys.exit(main())
