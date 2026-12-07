"""Step 11 of experiment 3D-1 held against the texts, for every set of arms that is not
trained out at 2,000 steps, every cut and every set of rows named.

    every_combination.py --harness COPY --before COPY_AS_IT_STANDS --work DIR --out FILE

What the texts ask is worked out here, from ``places.READINGS`` and the cut rules alone:
for each row named, each arm of the row gets seeds 3 and 4 at 4,000 steps where an arm of
that row is not trained out at 2,000 steps, else at 2,000 (protocol, 4.2 and section 5;
addendum 1, A.15, point 3; addendum 2, section 4, point 4). A call that names a row which
calls no seeds (S2x), a row with an arm that a cut took, or a row with an arm whose seeds
1 and 2 were cut is refused whole, as step 11 was built. No function that the mend added
says here what is right. Every runs folder is made up; nothing is trained or scored.
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import importlib.util
import io
import itertools
import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

ARMS = ("R", "H", "N", "Z", "X", "R0", "2D-V", "2D-P")
ORDER = ("R", "H", "N", "Z", "X", "R0", "2D-V", "2D-P")
ROWS_THAT_CALL_NO_SEEDS = ("S2x",)
SEEDS = (3, 4)
MOST_EXAMPLES = 40
Run = tuple[str, int, int]


def taken_whole(arm: str, cut: int) -> bool:
    """Cuts 2, 3 and 4 take an arm whole: 2D-P, X, R0 (protocol, section 6; A.15, 4)."""
    return (
        (arm == "2D-P" and cut >= 2)
        or (arm == "X" and cut >= 3)
        or (arm == "R0" and cut >= 4)
    )


def left_with_one_seed(arm: str, cut: int) -> bool:
    """Cuts 5 and 6 take seeds 1 and 2 of Z and of N."""
    return (arm == "Z" and cut >= 5) or (arm == "N" and cut >= 6)


def folder(arm: str, seed: int, steps: int) -> str:
    """The folder of a run (protocol, 12.6; ``train.run_name``)."""
    return f"{arm}_s{seed}" + ("" if steps == 2000 else f"_{steps}")


def may_call(row: str, cut: int, readings: dict[str, tuple[str, ...]]) -> bool:
    return row not in ROWS_THAT_CALL_NO_SEEDS and not any(
        taken_whole(arm, cut) or left_with_one_seed(arm, cut) for arm in readings[row]
    )


def read_at(row: str, late: frozenset[str], cut: int, readings: dict) -> int:
    """The steps a row is read at (FORMAT.md, 2.5): 4,000 where an arm of the row, less
    the arms that a cut took whole, is not trained out at 2,000 steps."""
    arms = [arm for arm in readings[row] if not taken_whole(arm, cut)]
    return 4000 if late & set(arms) else 2000


def asked(
    rows: tuple[str, ...], late: frozenset[str], cut: int, readings: dict
) -> set[Run] | None:
    """The runs that the texts ask for the rows named; None where the call is refused."""
    if not all(may_call(row, cut, readings) for row in rows):
        return None
    return {
        (arm, seed, 4000 if late & set(readings[row]) else 2000)
        for row in rows
        for arm in readings[row]
        for seed in SEEDS
    }


def as_it_was_built(rows: tuple[str, ...], late: frozenset[str], readings: dict) -> set[Run]:
    """The runs of step 11 before the mend (DEPARTURES.md, point 66): an arm has 4,000
    steps where it is late or an arm of any reading that a late arm enters."""
    again = set(late)
    for arms in readings.values():
        if late & set(arms):
            again |= set(arms)
    return {
        (arm, seed, 4000 if arm in again else 2000)
        for row in rows
        for arm in readings[row]
        for seed in SEEDS
    }


def trained_again_by_the_queue(late: frozenset[str], cut: int, readings: dict) -> set[str]:
    """The arms whose three seeds are scored at 4,000 steps too (queue, step 7b)."""
    again = set(late)
    for arms in readings.values():
        if late & set(arms):
            again |= set(arms)
    return {arm for arm in again if not taken_whole(arm, cut)}


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(harness: Path, name: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, harness / "run_queue.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def listed(module: Any, rows: tuple[str, ...]) -> tuple[int, str]:
    """The exit code and the print of ``run_queue.py --step-11 ROWS --list``."""
    sys.argv = ["run_queue.py", "--step-11", *rows, "--list"]
    said = io.StringIO()
    with contextlib.redirect_stdout(said):
        code = module.main()
    return code, said.getvalue()


def answers_of(arm: str, test: bool) -> list[str]:
    sets = ("own", "eye6006") if arm == "N" else ("own",)
    return [("test_answers_" if test else "answers_") + name for name in sets]


def a_made_up_folder(runs: Path) -> None:
    """Folders of every run that could be asked, and of others, with empty directories of
    answers: no record, no weights, no number."""
    runs.mkdir(parents=True)
    for arm in ARMS:
        for seed in range(5):
            for steps in (2000, 4000, 8000):
                for test in (False, True):
                    for name in answers_of(arm, test):
                        (runs / folder(arm, seed, steps) / name).mkdir(parents=True)
    (runs / "QUEUE_ENDED").write_text("made up\n")


def words(runs: Path, late: frozenset[str]) -> None:
    found = {
        arm: {"word": "not trained out" if arm in late else "trained out"} for arm in ARMS
    }
    (runs / "trained_out.json").write_text(json.dumps({"at_2000": found, "line": 0.95}))


def tail(command: list[str], start: str) -> list[str]:
    return command[command.index(start) :]


def held_against_the_plan(
    module: Any, runs: Path, rows: tuple[str, ...], cut: int, want: set[Run], names: list[str]
) -> list[str]:
    """What differs between the jobs of the plan and the runs asked: every later job of
    step 11 must name the runs of the trainings, each once."""
    wrong: list[str] = []
    jobs = module.plan_step_11(list(rows), cut)
    if [one["name"] for one in jobs] != names:
        wrong.append("the list is not the plan")
    count = len(want)
    kinds = ["train"] * count + ["threshold"] * count + ["second_threshold", "compare"]
    kinds += ["test"] * count + ["second", "freeze"]
    if [one["kind"] for one in jobs] != kinds:
        return wrong + [
            "the kinds of the jobs are not train, threshold, scorers, test, freeze"
        ]
    trained = [(one["arm"], one["seed"], one["steps"]) for one in jobs[:count]]
    if len(set(trained)) != len(trained):
        wrong.append("a run is trained twice")
    if set(trained) != want:
        wrong.append("the trainings are not the runs asked")
    of_runs = [folder(*run) for run in trained]
    for position, (arm, seed, steps) in enumerate(trained):
        name = of_runs[position]
        train, threshold = jobs[position], jobs[count + position]
        test = jobs[2 * count + 2 + position]
        if train["name"] != f"train {name}" or tail(train["command"], "train.py") != [
            "train.py",
            arm,
            str(seed),
            "--steps",
            str(steps),
        ]:
            wrong.append(f"the training of {name} is not that of its steps")
        if (
            threshold["name"] != f"thresholds {name}"
            or tail(threshold["command"], "evaluate.py")
            != ["evaluate.py", "threshold", str(runs / name)]
            or (threshold["arm"], threshold["seed"], threshold["steps"]) != (arm, seed, steps)
        ):
            wrong.append(f"the threshold job of {name} names another run")
        wanted_test = ["evaluate.py", "test", str(runs / name)]
        wanted_test += ["--main-only"] if cut >= 1 else []
        if (
            test["name"] != f"test eyes {name}"
            or tail(test["command"], "evaluate.py") != wanted_test
            or (test["arm"], test["seed"], test["steps"]) != (arm, seed, steps)
        ):
            wrong.append(f"the job on the test eyes of {name} names another run")
    for number, is_test, out in (
        (2 * count, False, "scores_second_threshold_step_11.json"),
        (3 * count + 2, True, "scores_second_step_11.json"),
    ):
        command = jobs[number]["command"]
        handed = command[command.index("--answers") + 1 :]
        wanted = sorted(
            str(runs / folder(arm, seed, steps) / name)
            for arm, seed, steps in want
            for name in answers_of(arm, is_test)
        )
        if handed != wanted or command[command.index("--out") + 1] != str(runs / out):
            wrong.append(f"the second scorer ({out}) is handed other answers than the runs'")
    if tail(jobs[2 * count + 1]["command"], "freeze.py") != [
        "freeze.py",
        "--threshold-fields",
        "--step-11",
    ]:
        wrong.append("the comparison on the threshold fields is not that of step 11")
    if tail(jobs[-1]["command"], "freeze.py") != ["freeze.py", "--step-11"]:
        wrong.append("the last job is not the second freeze")
    # the names that the queue writes down for the second freeze
    (runs / "step_11.json").unlink(missing_ok=True)
    held = module.write_step_11(list(rows), cut)
    freeze = sys.modules["freeze"]
    if held["runs"] != sorted(folder(*run) for run in want):
        wrong.append("the names written into step_11.json are not the runs asked")
    if freeze.runs_of_step_11(runs) != held["runs"] or held["starts"][-1]["runs"] != of_runs:
        wrong.append("the freeze reads other names than the plan trains")
    if held["readings"] != sorted(set(rows)):
        wrong.append("the rows written into step_11.json are not the rows named")
    (runs / "step_11.json").unlink()
    return wrong


def sweep(
    module: Any, before: Any, runs: Path, row_sets: list[tuple[str, ...]], cuts: list[int]
) -> dict[str, Any]:
    readings: dict[str, tuple[str, ...]] = dict(sys.modules["places"].READINGS)
    counts = dict.fromkeys(
        (
            "combinations",
            "refused_whole",
            "planned",
            "differ",
            "refusal_is_not_the_print_of_before",
            "plan_differs_from_before",
            "plan_is_the_print_of_before",
            "before_and_after_not_as_foretold",
            "rows_read_on_five_seeds",
            "rows_without_their_runs",
            "format_1_6_not_true_to_the_letter",
            "an_arm_at_both_steps",
            "runs_planned",
        ),
        0,
    )
    differences: list[dict[str, Any]] = []
    not_to_the_letter: list[dict[str, Any]] = []
    began = time.time()
    for size in range(len(ARMS) + 1):
        for chosen in itertools.combinations(ARMS, size):
            late = frozenset(chosen)
            words(runs, late)
            for cut in cuts:
                begun = runs / "test_eyes_begun.json"
                if cut:
                    begun.write_text(json.dumps({"cut": cut}))
                else:
                    begun.unlink(missing_ok=True)
                again = trained_again_by_the_queue(late, cut, readings)
                for rows in row_sets:
                    counts["combinations"] += 1
                    want = asked(rows, late, cut, readings)
                    code, said = listed(module, rows)
                    code_before, said_before = listed(before, rows)
                    wrong: list[str] = []
                    if want is None:
                        counts["refused_whole"] += 1
                        if code != 2 or not said.startswith("Step 11 does not start: "):
                            wrong.append("a call that the texts refuse is not refused")
                        if (code, said) != (code_before, said_before):
                            counts["refusal_is_not_the_print_of_before"] += 1
                            wrong.append("the refusal is not the print of before")
                        for call in (module.plan_step_11, module.write_step_11):
                            try:
                                call(list(rows), cut)
                            except ValueError:
                                continue
                            wrong.append(f"{call.__name__} does not refuse")
                        if (runs / "step_11.json").exists():
                            wrong.append("a refused call wrote step_11.json")
                    else:
                        counts["planned"] += 1
                        counts["runs_planned"] += len(want)
                        names = [line[9:] for line in said.splitlines()]
                        if code != 0:
                            wrong.append(f"exit code {code}: {said.strip()[:80]}")
                        else:
                            wrong += held_against_the_plan(
                                module, runs, rows, cut, want, names
                            )
                        # against the print of the code as it stands
                        foretold = as_it_was_built(rows, late, readings) == want
                        same = (code, said) == (code_before, said_before)
                        counts[
                            (
                                "plan_is_the_print_of_before"
                                if same
                                else "plan_differs_from_before"
                            )
                        ] += 1
                        if same != foretold:
                            counts["before_and_after_not_as_foretold"] += 1
                            wrong.append(
                                "the print of before differs, or not, against its rule"
                            )
                        # FORMAT.md, 2.7: every arm of the row at read_at_steps
                        have = {folder(*run) for run in want}
                        for row in rows:
                            steps = read_at(row, late, cut, readings)
                            needs = {
                                folder(arm, seed, steps)
                                for arm in readings[row]
                                if not taken_whole(arm, cut)
                                for seed in SEEDS
                            }
                            if needs <= have:
                                counts["rows_read_on_five_seeds"] += 1
                            else:
                                counts["rows_without_their_runs"] += 1
                                wrong.append(
                                    f"row {row} does not find {sorted(needs - have)}"
                                )
                        # FORMAT.md, 1.6, to the letter: "_4000 where the arm's three seeds
                        # were scored at 4,000 steps"
                        both = {a for a, _, s in want if s == 4000} & {
                            a for a, _, s in want if s == 2000
                        }
                        counts["an_arm_at_both_steps"] += bool(both)
                        letter = {
                            (arm, seed, 4000 if arm in again else 2000)
                            for arm, seed, _ in want
                        }
                        if letter != want:
                            counts["format_1_6_not_true_to_the_letter"] += 1
                            if len(not_to_the_letter) < 6:
                                not_to_the_letter.append(
                                    {
                                        "late": sorted(late),
                                        "cut": cut,
                                        "rows": list(rows),
                                        "runs": sorted(have),
                                    }
                                )
                    if wrong:
                        counts["differ"] += 1
                        if len(differences) < MOST_EXAMPLES:
                            differences.append(
                                {
                                    "late": sorted(late),
                                    "cut": cut,
                                    "rows": list(rows),
                                    "what": wrong,
                                    "asked": (
                                        None
                                        if want is None
                                        else sorted(folder(*r) for r in want)
                                    ),
                                    "listed": said.splitlines()[:30],
                                }
                            )
    return {
        "counts": counts,
        "differences": differences,
        "format_1_6_examples": not_to_the_letter,
        "seconds": round(time.time() - began, 1),
    }


def with_records(module: Any, work: Path, readings: dict) -> dict[str, Any]:
    """The freeze's own functions on made-up records: the runs of step 11 are taken by
    the names written down, on the threshold fields and at the second freeze."""
    freeze = sys.modules["freeze"]
    runs = work / "runs_with_records"
    runs.mkdir(parents=True)
    planted = {"L.all": 0.25, "U.all": 0.75}
    everything: list[str] = []
    for arm in ARMS:
        for seed in range(5):
            for steps in (2000, 4000):
                name = folder(arm, seed, steps)
                everything.append(name)
                (runs / name).mkdir()
                part = {"main": planted, "per_volume": {"made_up_volume.npz": planted}}
                record = {
                    "arm": arm,
                    "threshold": {
                        "own": {"thresholds": {"L": 0.5}, "per_volume": part["per_volume"]}
                    },
                    "test": {"by_threshold_set": {"own": part}},
                }
                (runs / name / "record.json").write_text(json.dumps(record))
    os.environ["EXP3D_RUNS"] = str(runs)
    calling = tuple(row for row in readings if row not in ROWS_THAT_CALL_NO_SEEDS)
    cases = wrong = 0
    examples: list[dict[str, Any]] = []
    six = [arm for arm in ARMS if any(arm in readings[row] for row in calling)]
    for size in range(len(ARMS) + 1):
        for chosen in itertools.combinations(ARMS, size):
            late = frozenset(chosen)
            words(runs, late)
            row_sets = [calling]
            if set(chosen) <= set(six):
                row_sets += [(row,) for row in calling] + [("S1", "S4"), ("S3", "S5")]
            for rows in row_sets:
                cases += 1
                want = asked(rows, late, 0, readings)
                assert want is not None
                names = sorted(folder(*run) for run in want)
                (runs / "step_11.json").unlink(missing_ok=True)
                module.write_step_11(list(rows), 0)
                on_fields = sorted(freeze.on_the_threshold_fields(runs, step_11=True))
                later = sorted(freeze.gathered(runs, step_11=True)["runs"])
                first = sorted(freeze.gathered(runs)["runs"])
                good = (
                    on_fields == sorted(str(runs / name / "answers_own") for name in names)
                    and later == names
                    and first == sorted(set(everything) - set(names))
                )
                if not good:
                    wrong += 1
                    if len(examples) < 10:
                        examples.append({"late": sorted(late), "rows": list(rows)})
    (runs / "step_11.json").unlink(missing_ok=True)
    return {"cases": cases, "differ": wrong, "examples": examples}


def by_the_command(
    harness: Path, before: Path, module: Any, work: Path, readings: dict, count: int
) -> dict[str, Any]:
    """The command itself, as a process of its own in each copy, on a sample: its print is
    the print of the function that the sweep called."""
    runs = work / "runs_for_the_command"
    a_made_up_folder(runs)
    os.environ["EXP3D_RUNS"] = str(runs)
    drawn = random.Random(20261205)
    rows_all = tuple(readings)
    cases: list[tuple[frozenset[str], int, tuple[str, ...]]] = [
        (frozenset({"H"}), 0, ("S4",)),
        (frozenset({"H"}), 0, ("S1", "S4")),
        (frozenset({"N"}), 2, ("S5", "S4-K")),
        (frozenset(), 0, ("S3",)),
        (frozenset({"X"}), 3, ("S3",)),
        (frozenset({"H"}), 6, ("S4",)),
        (frozenset({"R"}), 1, ("S2x", "S1")),
    ]
    while len(cases) < count:
        late = frozenset(arm for arm in ARMS if drawn.random() < 0.3)
        rows = tuple(row for row in rows_all if drawn.random() < 0.35) or ("S5",)
        cases.append((late, drawn.randrange(7), rows))
    differ: list[dict[str, Any]] = []
    env = dict(os.environ, EXP3D_RUNS=str(runs), EXP3D_CACHE=str(work / "no_cache"))
    env.update(OMP_NUM_THREADS="2", MKL_NUM_THREADS="2")
    same_as_before = 0
    for late, cut, rows in cases:
        words(runs, late)
        begun = runs / "test_eyes_begun.json"
        if cut:
            begun.write_text(json.dumps({"cut": cut}))
        else:
            begun.unlink(missing_ok=True)
        code, said = listed(module, rows)
        prints = []
        for copy in (harness, before):
            done = subprocess.run(
                [sys.executable, "-B", "run_queue.py", "--step-11", *rows, "--list"],
                cwd=copy,
                env=env,
                capture_output=True,
                timeout=300,
            )
            prints.append((done.returncode, done.stdout.decode(), done.stderr.decode()))
        if prints[0] != (code, said, ""):
            differ.append({"late": sorted(late), "cut": cut, "rows": list(rows)})
        want = asked(rows, late, cut, readings)
        foretold = want is None or as_it_was_built(rows, late, readings) == want
        same_as_before += prints[0] == prints[1]
        if (prints[0] == prints[1]) != foretold:
            differ.append(
                {"late": sorted(late), "cut": cut, "rows": list(rows), "before": True}
            )
    return {
        "commands": 2 * len(cases),
        "cases": len(cases),
        "same_print_as_the_copy_as_it_stands": same_as_before,
        "differ": differ,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--harness", type=Path, required=True)
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--rows", choices=("all", "pairs", "few"), default="all")
    parser.add_argument("--commands", type=int, default=40)
    parser.add_argument("--cuts", default="0,1,2,3,4,5,6")
    parser.add_argument("--no-records", action="store_true")
    args = parser.parse_args()
    harness, before_path = args.harness.resolve(), args.before.resolve()
    work = args.work.resolve()
    if work.exists():
        raise SystemExit(f"{work} exists already.")
    same = [
        name
        for name in ("places.py", "freeze.py", "rules_against_the_scorers.py", "scores.py")
        if sha256_of(harness / name) == sha256_of(before_path / name)
    ]
    runs = work / "runs"
    a_made_up_folder(runs)
    os.environ["EXP3D_RUNS"] = str(runs)
    os.environ["EXP3D_CACHE"] = str(work / "no_cache")
    sys.path.insert(0, str(harness))
    module = load(harness, "run_queue")
    before = load(before_path, "run_queue_as_it_stands")
    places = sys.modules["places"]
    assert Path(places.__file__).resolve().parent == harness
    assert not (harness / "budget.txt").exists() and not (before_path / "budget.txt").exists()
    readings: dict[str, tuple[str, ...]] = dict(places.READINGS)
    rows_all = tuple(readings)
    if args.rows == "all":
        row_sets = [
            rows
            for size in range(1, len(rows_all) + 1)
            for rows in itertools.combinations(rows_all, size)
        ]
    else:
        row_sets = [(row,) for row in rows_all]
        if args.rows == "pairs":
            row_sets += list(itertools.combinations(rows_all, 2))
        calling = tuple(row for row in rows_all if row not in ROWS_THAT_CALL_NO_SEEDS)
        row_sets += [rows_all, calling, ("S1", "S4"), ("S4", "S1", "S4")]
    cuts = [int(cut) for cut in args.cuts.split(",")]
    found: dict[str, Any] = {
        "harness": str(harness),
        "run_queue_sha256": sha256_of(harness / "run_queue.py"),
        "before": str(before_path),
        "run_queue_before_sha256": sha256_of(before_path / "run_queue.py"),
        "files_with_one_sha256_in_both_copies": same,
        "readings": {row: list(arms) for row, arms in readings.items()},
        "sets_of_late_arms": 2 ** len(ARMS),
        "cuts": list(cuts),
        "sets_of_rows": len(row_sets),
        "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    found["sweep"] = sweep(module, before, runs, row_sets, cuts)
    found["with_records"] = (
        {"cases": 0, "differ": 0, "examples": []}
        if args.no_records
        else with_records(module, work, readings)
    )
    if args.commands:
        found["by_the_command"] = by_the_command(
            harness, before_path, module, work, readings, args.commands
        )
    found["ended"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    args.out.write_text(json.dumps(found, indent=1))
    counts = found["sweep"]["counts"]
    print(json.dumps({key: found[key] for key in ("sets_of_rows", "started", "ended")}))
    print(json.dumps(counts, indent=1))
    print("with records:", json.dumps(found["with_records"]))
    print("by the command:", json.dumps(found.get("by_the_command")))
    print(f"{counts['differ']} combinations differ; {found['sweep']['seconds']} s")
    bad = counts["differ"] or found["with_records"]["differ"]
    bad = bad or found.get("by_the_command", {}).get("differ")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
