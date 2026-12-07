"""The plan of step 11 of a copy of the harness on files of the word "trained out" that the
queue's own function writes: ``run_queue.run_job`` on the two jobs of the kind "word" that
``run_queue.plan`` lists, from made-up records with made-up losses. At no cut for every
set of arms that are not trained out at 2,000 steps, under each cut for every set of up to
two, with words at 4,000 steps that differ from arm to arm.

    as_the_queue_writes_it.py --harness COPY --work DIR --out FILE [--cuts CUT ...] [--most N]

The rule is written here from the texts: a row is read at 4,000 steps where an arm of the
row has "not trained out" at 2,000 steps, else at 2,000 (protocol, 4.2; FORMAT.md, 2.5),
and step 11 trains seeds 3 and 4 of every arm of a row named at the steps of that row.
What stands under ``at_4000`` changes nothing. A job of the kind "word" starts no
process: it reads the losses of the records and writes ``trained_out.json``. Every runs
folder is made up, with losses that are the loss of nothing; nothing is trained or scored.
"""

from __future__ import annotations

import argparse
import itertools
import json
import os
import random
import shutil
import sys
from pathlib import Path
from typing import Any

ARMS = ("R", "H", "N", "Z", "X", "R0", "2D-V", "2D-P")
# the rows that can call seeds 3 and 4 (addendum 2, section 4, point 4)
ROWS = {
    "S1": ("R", "H"),
    "S2": ("H", "R"),
    "S3": ("R", "Z", "X"),
    "S4": ("R", "N"),
    "S4-K": ("R", "N", "2D-V"),
    "S5": ("R", "2D-V"),
}
READINGS = dict(ROWS, S2x=("R", "X"))
ORDER = ("R", "H", "N", "Z", "X", "2D-V")
SEVERAL = (("S1", "S4"), ("S3", "S5"), ("S2", "S4-K", "S5"), tuple(ROWS))
MEND = "a row at 2,000 steps with an arm that was trained again for another row"
OWN = "a row at 4,000 steps: an arm of its own is not trained out"
PLAIN = "a row at 2,000 steps none of whose arms was trained again"


def taken_whole(arm: str, cut: int) -> bool:
    """Cuts 2, 3 and 4 take an arm whole (protocol, section 6; addendum 1, A.15)."""
    return (
        (arm == "2D-P" and cut >= 2)
        or (arm == "X" and cut >= 3)
        or (arm == "R0" and cut >= 4)
    )


def may_call(row: str, cut: int) -> bool:
    """Step 11 refuses a row with an arm that was cut, whole or in its seeds 1 and 2."""
    one_seed = {"Z"} if cut == 5 else {"Z", "N"} if cut >= 6 else set()
    return not any(taken_whole(arm, cut) or arm in one_seed for arm in ROWS[row])


def trained_again(late: frozenset[str], cut: int) -> list[str]:
    """The arms that the queue trains again (protocol, 4.2; queue, step 7b): every arm of
    every reading that an arm not trained out enters, and that arm; less the cut arms."""
    with_them = {arm for arms in READINGS.values() if late & set(arms) for arm in arms}
    return [arm for arm in ARMS if arm in with_them | late and not taken_whole(arm, cut)]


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


def record(runs: Path, arm: str, steps: int, loss: float) -> None:
    """A made-up record of seed 0 of an arm: finished, with a loss on its fixed windows."""
    run = runs / (f"{arm}_s0" + ("" if steps == 2000 else f"_{steps}"))
    run.mkdir(parents=True, exist_ok=True)
    held = {"arm": arm, "finished": "then", "fixed_windows_lumen_loss": loss}
    (run / "record.json").write_text(json.dumps(held))


def patterns(arms: list[str], draw: random.Random) -> list[frozenset[str]]:
    """Sets of the arms that are not trained out at 4,000 steps: none, all, each alone,
    and three drawn at random."""
    found = [frozenset(), frozenset(arms)]
    found += [frozenset([arm]) for arm in arms]
    found += [frozenset(arm for arm in arms if draw.random() < 0.5) for _ in range(3)]
    return list(dict.fromkeys(found))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--harness", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--cuts", type=int, nargs="*", default=list(range(7)))
    parser.add_argument("--most", type=int, default=len(ARMS))
    args = parser.parse_args()
    runs = args.work.resolve() / "runs_made_up"
    shutil.rmtree(runs, ignore_errors=True)
    os.environ["EXP3D_RUNS"] = str(runs)
    os.environ["EXP3D_CACHE"] = str(args.work.resolve() / "no_cache")
    sys.path.insert(0, str(args.harness.resolve()))
    import run_queue

    assert Path(run_queue.__file__).resolve().parent == args.harness.resolve()
    path = runs / "trained_out.json"
    draw = random.Random(20261205)
    counts: dict[str, int] = {
        "files_the_queue_wrote": 0,
        "files_with_at_4000": 0,
        "files_with_two_different_words_at_4000": 0,
        "rows": 0,
        "plans": 0,
        "refused_rows": 0,
        "differ": 0,
        MEND: 0,
        OWN: 0,
        PLAIN: 0,
    }
    found: dict[str, Any] = {"harness": str(args.harness.resolve()), "by_cut": {}}
    examples: list[dict[str, Any]] = []
    shown: dict[str, Any] = {}

    def wrong(what: str, **case: Any) -> None:
        counts["differ"] += 1
        if len(examples) < 10:
            examples.append({"what": what, **case})

    def trainings(jobs: list[dict[str, Any]]) -> list[str]:
        return [one["name"].removeprefix("train ") for one in jobs if one["kind"] == "train"]

    def hold(late: frozenset[str], cut: int, again: list[str], at_4000: Any) -> None:
        counts["files_the_queue_wrote"] += 1
        case = {"cut": cut, "late": sorted(late), "at_4000": at_4000}
        for row, arms in ROWS.items():
            counts["rows"] += 1
            steps = 4000 if late & set(arms) else 2000
            if run_queue.steps_of_the_row(row) != steps:
                wrong("the steps of the row", row=row, **case)
            if not may_call(row, cut):
                counts["refused_rows"] += 1
                if run_queue.arms_of_step_11([row], cut)[1] is None:
                    wrong("a row that step 11 refuses is let through", row=row, **case)
                continue
            counts[OWN if steps == 4000 else MEND if set(arms) & set(again) else PLAIN] += 1
        for rows in [(row,) for row in ROWS] + list(SEVERAL):
            if not all(may_call(row, cut) for row in rows):
                continue
            counts["plans"] += 1
            want = asked(rows, late)
            jobs = run_queue.plan_step_11(list(rows), cut)
            later = [
                [one["name"].split(" ")[-1] for one in jobs if one["kind"] == kind]
                for kind in ("threshold", "test")
            ]
            if trainings(jobs) != want or later != [want, want]:
                wrong("the plan", rows=rows, got=trainings(jobs), **case)

    for cut in args.cuts:
        kept = [arm for arm in ARMS if not taken_whole(arm, cut)]
        before = dict(counts)
        # no cut is in force in this run: every set of arms at no cut, up to two under a cut
        for size in range(min(args.most, len(kept) if cut == 0 else 2) + 1):
            for some in itertools.combinations(kept, size):
                late = frozenset(some)
                shutil.rmtree(runs, ignore_errors=True)
                runs.mkdir(parents=True)
                for arm in kept:
                    record(runs, arm, 2000, 1.0)
                    record(runs, arm, 4000, 0.5 if arm in late else 0.99)
                jobs = [one for one in run_queue.plan(cut) if one["kind"] == "word"]
                assert len(jobs) == 1 and jobs[0]["python"] == "self" and not jobs[0]["done"]
                assert run_queue.run_job(jobs[0]) == 0
                held = json.loads(path.read_text())
                words = {arm: entry["word"] for arm, entry in held["at_2000"].items()}
                as_planted = {
                    arm: (
                        "not checked"
                        if arm not in kept
                        else "not trained out" if arm in late else "trained out"
                    )
                    for arm in ARMS
                }
                if words != as_planted or "at_4000" in held:
                    wrong("the words at 2,000 steps", cut=cut, late=sorted(late), got=words)
                after_2000 = path.read_text()
                again = trained_again(late, cut)
                jobs = [one for one in run_queue.plan(cut) if one["kind"] == "word"]
                assert jobs[0]["done"] and all(one["python"] == "self" for one in jobs)
                if not again:
                    # the queue plans no job of the word at 4,000 steps and writes no part
                    if len(jobs) != 1:
                        wrong("a job of the word at 4,000 steps", cut=cut, late=sorted(late))
                    hold(late, cut, again, None)
                    continue
                if len(jobs) != 2 or jobs[1]["command"][3:] != again or jobs[1]["done"]:
                    wrong("the arms trained again", cut=cut, late=sorted(late), want=again)
                    continue
                for still in patterns(again, draw):
                    path.write_text(after_2000)
                    for arm in again:
                        at_4000 = 0.5 if arm in late else 0.99
                        record(runs, arm, 8000, at_4000 * (0.5 if arm in still else 0.99))
                    assert run_queue.run_job(jobs[1]) == 0
                    held = json.loads(path.read_text())
                    words = {arm: entry["word"] for arm, entry in held["at_4000"].items()}
                    as_planted = {
                        arm: "not trained out" if arm in still else "trained out"
                        for arm in again
                    }
                    whole = all(
                        {"loss_at_4000", "loss_at_8000", "ratio", "word"} == set(entry)
                        for entry in held["at_4000"].values()
                    )
                    if words != as_planted or list(words) != again or not whole:
                        wrong("the words at 4,000 steps", cut=cut, late=sorted(late))
                    counts["files_with_at_4000"] += 1
                    counts["files_with_two_different_words_at_4000"] += (
                        len(set(words.values())) == 2
                    )
                    if not shown and late == {"H"} and still == {"R"}:
                        shown.update(held)
                    hold(late, cut, again, words)
        found["by_cut"][str(cut)] = {
            "arms_kept": kept,
            **{name: counts[name] - before[name] for name in counts},
        }
    shutil.rmtree(runs, ignore_errors=True)
    found["counts"] = counts
    found["examples_that_differ"] = examples
    found["one_file_as_the_queue_wrote_it"] = {
        "what": "H not trained out at 2,000 steps, no cut; R not trained out at 4,000",
        "file": shown,
    }
    args.out.write_text(json.dumps(found, indent=1))
    print(
        f"{counts['files_the_queue_wrote']} files, {counts['files_with_at_4000']} with "
        f"at_4000, {counts['rows']} rows, {counts['plans']} plans, {counts['differ']} differ"
    )
    return 1 if counts["differ"] else 0


if __name__ == "__main__":
    sys.exit(main())
