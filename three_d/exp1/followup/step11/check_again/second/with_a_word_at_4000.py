"""The plan of step 11 of a copy of the harness on made-up ``trained_out.json`` files that
also hold the words at 4,000 steps, as the queue leaves them once an arm was trained
again, and on files in which an arm is "not checked" at 2,000 steps or has no entry.

    with_a_word_at_4000.py --harness COPY --work DIR --out FILE

The rule is written here from the texts: a row is read at 4,000 steps where an arm of the
row has "not trained out" at 2,000 steps, else at 2,000 (protocol, 4.2; FORMAT.md, 2.5),
and step 11 trains seeds 3 and 4 of every arm of a row named at the steps of that row.
What stands under ``at_4000`` changes nothing. Every runs folder is made up; nothing is
trained or scored.
"""

from __future__ import annotations

import argparse
import itertools
import json
import os
import sys
from pathlib import Path
from typing import Any

ARMS = ("R", "H", "N", "Z", "X", "R0", "2D-V", "2D-P")
ROWS = {
    "S1": ("R", "H"),
    "S2": ("H", "R"),
    "S3": ("R", "Z", "X"),
    "S4": ("R", "N"),
    "S4-K": ("R", "N", "2D-V"),
    "S5": ("R", "2D-V"),
}
ORDER = ("R", "H", "N", "Z", "X", "2D-V")
WORDS = ("trained out", "not trained out", "not checked")
SEVERAL = (("S1", "S4"), ("S3", "S5"), ("S2", "S4-K", "S5"), tuple(ROWS))


def asked(rows: tuple[str, ...], late: frozenset[str]) -> list[str]:
    """The runs that the texts ask of step 11 for the rows named."""
    wanted = {
        (arm, 4000 if late & set(ROWS[row]) else 2000) for row in rows for arm in ROWS[row]
    }
    return [
        f"{arm}_s{seed}" + ("" if steps == 2000 else "_4000")
        for arm in ORDER
        for steps in (2000, 4000)
        for seed in (3, 4)
        if (arm, steps) in wanted
    ]


def entry_of(word: str, short: int) -> dict[str, Any]:
    """An entry in the form that ``run_queue.trained_out_words`` writes, with planted
    losses that are the loss of nothing."""
    if word == "not checked":
        return {"word": word}
    ratio = 0.99 if word == "trained out" else 0.5
    losses = {f"loss_at_{short}": 1.0, f"loss_at_{2 * short}": ratio}
    return {**losses, "ratio": ratio, "word": word}


def again(late: frozenset[str]) -> list[str]:
    """The arms that the queue trains again, written here from the protocol (4.2; queue,
    step 7b): every arm of every reading that a late arm enters, and the late arm."""
    readings = dict(ROWS, S2x=("R", "X"))
    with_them = {arm for arms in readings.values() if late & set(arms) for arm in arms}
    return [arm for arm in ARMS if arm in with_them | late]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--harness", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    runs = args.work.resolve() / "runs_made_up"
    runs.mkdir(parents=True)
    os.environ["EXP3D_RUNS"] = str(runs)
    os.environ["EXP3D_CACHE"] = str(args.work.resolve() / "no_cache")
    sys.path.insert(0, str(args.harness.resolve()))
    import run_queue

    assert Path(run_queue.__file__).resolve().parent == args.harness.resolve()
    path = runs / "trained_out.json"
    found: dict[str, Any] = {"harness": str(args.harness.resolve()), "parts": {}}
    examples: list[dict[str, Any]] = []

    def held(part: str, file: dict[str, Any], late: frozenset[str], what: str) -> None:
        counts = found["parts"].setdefault(part, {"files": 0, "plans": 0, "differ": 0})
        path.write_text(json.dumps(file))
        counts["files"] += 1
        for rows in [(row,) for row in ROWS] + list(SEVERAL):
            counts["plans"] += 1
            want = asked(rows, late)
            steps = [run_queue.steps_of_the_row(row) for row in rows]
            jobs = run_queue.plan_step_11(list(rows))
            got = [one["name"][6:] for one in jobs if one["kind"] == "train"]
            later = [
                [one["name"].split(" ")[-1] for one in jobs if one["kind"] == kind]
                for kind in ("threshold", "test")
            ]
            right = steps == [4000 if late & set(ROWS[row]) else 2000 for row in rows]
            if not right or got != want or later != [want, want]:
                counts["differ"] += 1
                if len(examples) < 10:
                    examples.append({"part": part, "what": what, "rows": rows, "got": got})

    # 1. every set of late arms, with the words at 4,000 steps as the queue writes them
    for size in range(len(ARMS) + 1):
        for some in itertools.combinations(ARMS, size):
            late = frozenset(some)
            at_2000 = {
                arm: entry_of("not trained out" if arm in late else "trained out", 2000)
                for arm in ARMS
            }
            held("no at_4000", {"at_2000": at_2000, "line": 0.95}, late, f"late {some}")
            for word in WORDS:
                at_4000 = {arm: entry_of(word, 4000) for arm in again(late)}
                file = {
                    "at_2000": at_2000,
                    "at_4000": at_4000,
                    "line": 0.95,
                    "written": "then",
                }
                assert not late or run_queue.trained_again(set(late), ARMS) == list(at_4000)
                held(
                    f"at_4000 written, every word there '{word}'", file, late, f"late {some}"
                )
    # 2. an arm that is not checked at 2,000 steps, or has no entry there, with any word
    # at 4,000 steps, beside no late arm and beside each other arm late
    for arm in ARMS:
        for other in (None, *[one for one in ARMS if one != arm]):
            late = frozenset([other] if other else [])
            for entry in (True, False):
                at_2000 = {
                    one: entry_of("not trained out" if one in late else "trained out", 2000)
                    for one in ARMS
                }
                at_2000[arm] = entry_of("not checked", 2000)
                if not entry:
                    del at_2000[arm]
                for word in WORDS:
                    at_4000 = {one: entry_of(word, 4000) for one in {arm, *again(late)}}
                    file = {"at_2000": at_2000, "at_4000": at_4000, "line": 0.95}
                    part = "not checked at 2,000" if entry else "no entry at 2,000"
                    held(f"{part}, '{word}' at 4,000", file, late, f"{arm} beside {other}")
    # 3. at_4000 alone, and every arm not trained out at 4,000 while none is at 2,000
    every = {arm: {"word": "not trained out"} for arm in ARMS}
    held("at_4000 alone", {"at_4000": every, "line": 0.95}, frozenset(), "no at_2000")
    fine = {arm: {"word": "trained out"} for arm in ARMS}
    held("late at 4,000 alone", {"at_2000": fine, "at_4000": every}, frozenset(), "all")
    path.unlink()
    runs.rmdir()
    found["files"] = sum(part["files"] for part in found["parts"].values())
    found["plans"] = sum(part["plans"] for part in found["parts"].values())
    found["differ"] = sum(part["differ"] for part in found["parts"].values())
    found["examples"] = examples
    args.out.write_text(json.dumps(found, indent=1))
    print(f"{found['files']} files, {found['plans']} plans, {found['differ']} differ")
    return 1 if found["differ"] else 0


if __name__ == "__main__":
    sys.exit(main())
