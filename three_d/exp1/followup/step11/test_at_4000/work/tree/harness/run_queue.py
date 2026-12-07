"""The queue of stage S of experiment 3D-1 (protocol, section 6): one job at a time,
resumable, one log line a job.

    run_queue.py --list            # the jobs in order, with what is done; starts nothing
    run_queue.py --dry-run         # every job with its steps, its volumes and its minutes
    run_queue.py                   # run every job that is not done yet
    run_queue.py --step-11 S1 S3   # seeds 3 and 4 of the arms of the readings named

The order is the protocol's, with arm R0 of addendum 1 after X: the rules on eye 6006;
2D-V and 2D-P, three seeds; seed 0 of R, H, N, Z, X, R0; the twins with 4,000 steps of
seed 0 and the word "trained out"; seed 1; seed 2; where an arm is not trained out, three
seeds with 4,000 steps of every arm of the readings it enters (R0: of itself) and a twin
with 8,000; the thresholds; the second scorer on the answers of the threshold fields and
the two scorers held against each other there; the numbers by which the search chose
the rules held against both scorers on eye 6006; the test eyes, once; the second
scorer; the freeze. The queue starts only when ``gate/gate.json`` says that the gate
passed on the whole cache, the protocol, the addenda in force, the volume maker and the
cache are those that the gate saw, and the files of the cache have the bytes that the
cache's own list names (amendment A22, point 3; the files of the test eyes are left to
the freeze, which may open them).

No job on the test eyes starts (addendum 2, sections 2 and 4) without
``harness/reading.sha256``, the file that fixes the reading of the scores, of the form
that ``places.reading_names`` reads and with every file that it names standing with its
digest (amendment A22, point 2); nor while the two scorers disagree on the threshold
fields; nor while the numbers of the search of the rules were not held against both
scorers on eye 6006, or differ from them (amendment A21, point 1:
``rules_against_the_scorers.py``); nor where the answers of the run on its threshold
field were not held against the second scorer. When the first such job starts, the
digest of the reading's file is written down with the cuts; a file that is another one
later stops the queue.

Step 11 of the protocol (seeds 3 and 4) is a command of this queue: ``--step-11`` with
the readings that call for them, which the coordinator starts once the first freeze
stands. It trains seeds 3 and 4 of every arm of those readings with the steps at which
each reading is read, sets their thresholds, holds the two scorers against each other on
the threshold fields, reads each new run on the test eyes once and ends with the second
freeze, which is a second file; no run of the first freeze is scored again.

Cuts, in the order of the protocol and addendum 1: 1 the own-family test volumes; 2
2D-P; 3 arm X; 4 arm R0; 5 seeds 1 and 2 of Z; 6 seeds 1 and 2 of N. Nothing is cut
unless ``harness/budget.txt`` holds a number of hours, written by the coordinator before
the queue starts: then, before each job, the queue takes the fewest cuts with which the
rest fits into what is left of those hours since its first start, at the seconds a step
that its own trainings measured (addendum 1, A.15, point 4). No cut is taken by hand: the
queue has no option for one. At its first start the queue writes down whether the budget
file stood and its number (``runs/queue_start.json``); a budget that appears, changes or
goes after that is refused, and the queue stops before the next job until the file is as
it was (amendment A19, point 5). A cut is decided before the test eyes are read, never
after: when the first job on the test eyes starts, the cuts in force are written down
and stay.

A file ``STOP`` in the runs directory ends the queue after the job that is running. The
queue also stops before a job when the experiment's folder holds more than the bound of
``places.MOST_MEGABYTES`` or the disk has less free than
``places.LEAST_FREE_GB_BEFORE_A_JOB`` (amendment A15). No score is printed: the log holds
names, times and the load of the machine. The queue has ended when the freeze has
written ``QUEUE_ENDED``, which it does only where the two scorers agree.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import freeze
import places
import rules_against_the_scorers

NICE_TRAINING, NICE_OTHER = 5, 15
SEEDS_OF_STEP_11 = (3, 4)
# Addendum 2, section 4, point 4: S2x has no pass and no fail and calls no seeds.
READINGS_THAT_CALL_NO_SEEDS = ("S2x",)
STEPS, TWIN, LONG_TWIN = 2000, 4000, 8000
SEEDS = (0, 1, 2)
ORDER_3D = ("R", "H", "N", "Z", "X", "R0")
MOST_CUTS = 6
BUDGET = places.HARNESS / "budget.txt"
FIRST_START = freeze.QUEUE_START
LINE = 0.95
TORCH = [places.PYTHON_TORCH, "-B"]
INSTRUMENT = [places.PYTHON_INSTRUMENT, "-B"]
CUTS = (
    "the own-family test volumes",
    "2D-P",
    "arm X (S3 can then not pass; a fail stands)",
    "arm R0",
    "seeds 1 and 2 of Z (S3 is then not decided)",
    "seeds 1 and 2 of N (S4 is then not decided)",
)


def run_dir(arm: str, seed: int, steps: int = STEPS) -> Path:
    return places.runs_root() / (f"{arm}_s{seed}" + ("" if steps == STEPS else f"_{steps}"))


def record_of(run: Path) -> dict[str, Any]:
    path = run / "record.json"
    return json.loads(path.read_text()) if path.exists() else {}


def has(run: Path, part: str) -> bool:
    return part in record_of(run)


def job(
    name: str,
    kind: str,
    command: list[str],
    done: bool,
    nice: int,
    python: str = "torch",
    **detail: Any,
) -> dict:
    return {
        "name": name,
        "kind": kind,
        "command": command,
        "done": done,
        "nice": nice,
        "python": python,
        **detail,
    }


def training(arm: str, seed: int, steps: int = STEPS) -> dict[str, Any]:
    run = run_dir(arm, seed, steps)
    command = TORCH + ["train.py", arm, str(seed), "--steps", str(steps)]
    return job(
        f"train {run.name}",
        "train",
        command,
        has(run, "finished"),
        NICE_TRAINING,
        arm=arm,
        seed=seed,
        steps=steps,
    )


def trained_out_words(short: int, long: int, arms: tuple[str, ...]) -> dict[str, Any]:
    """For each arm the two losses on its fixed 64 windows and the word (protocol, 4.2):
    trained out when the loss of the run with twice the steps is not below 0.95 times
    the loss of seed 0. Reads losses of the training side only."""
    found = {}
    for arm in arms:
        first, twin = record_of(run_dir(arm, 0, short)), record_of(run_dir(arm, 0, long))
        if "fixed_windows_lumen_loss" not in first or "fixed_windows_lumen_loss" not in twin:
            found[arm] = {"word": "not checked"}
            continue
        a, b = first["fixed_windows_lumen_loss"], twin["fixed_windows_lumen_loss"]
        found[arm] = {
            f"loss_at_{short}": a,
            f"loss_at_{long}": b,
            "ratio": b / a if a else float("nan"),
            "word": "trained out" if b >= LINE * a else "not trained out",
        }
    return found


def arms_of(cut: int) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """The 3D arms and the 2D references that a cut leaves."""
    three = tuple(
        arm
        for arm in ORDER_3D
        if not (cut >= 3 and arm == "X") and not (cut >= 4 and arm == "R0")
    )
    two = tuple(arm for arm in places.ARMS_2D if not (cut >= 2 and arm == "2D-P"))
    return three, two


def seeds_of(arm: str, cut: int) -> tuple[int, ...]:
    if (cut >= 5 and arm == "Z") or (cut >= 6 and arm == "N"):
        return (0,)
    return SEEDS


def trained_again(late: set[str], kept: tuple[str, ...]) -> list[str]:
    """The arms that are trained with 4,000 steps on three seeds because an arm is not
    trained out (protocol, 4.2; queue, step 7b): every arm of every reading that a late
    arm enters, and the late arm itself. Arm R0 enters no reading of stage S, so step 7b
    holds for R0 by itself (addendum 1, A.12 and E.4)."""
    with_them = {arm for arms in places.READINGS.values() if late & set(arms) for arm in arms}
    return sorted((with_them | late) & set(kept), key=(ORDER_3D + places.ARMS_2D).index)


def plan(cut: int = 0, assume_trained_out: bool = False) -> list[dict[str, Any]]:
    """Every job of the queue in order, as far as it is known now: the jobs that follow
    from the word "trained out" appear once ``trained_out.json`` is written. With
    ``assume_trained_out`` (the dry run) they are listed before that, as they are when
    every arm is trained out at 2,000 steps."""
    runs = places.runs_root()
    three, two = arms_of(cut)
    jobs = [
        job(
            "rules: search on eye 6006",
            "rules",
            TORCH + ["rules.py", "search"],
            (runs / "rules" / "rules.json").exists(),
            NICE_OTHER,
        )
    ]
    jobs += [training(arm, seed) for arm in two for seed in SEEDS]
    jobs += [training(arm, 0) for arm in three]
    jobs += [training(arm, 0, TWIN) for arm in three + two]
    words_path = runs / "trained_out.json"
    jobs.append(
        job(
            "the word 'trained out' at 2,000 steps",
            "word",
            ["trained_out", str(STEPS), str(TWIN)],
            words_path.exists(),
            NICE_OTHER,
            "self",
        )
    )
    for seed in (1, 2):
        jobs += [training(arm, seed) for arm in three if seed in seeds_of(arm, cut)]
    scored = [(arm, seed, STEPS) for arm in two for seed in SEEDS]
    scored += [(arm, seed, STEPS) for arm in three for seed in seeds_of(arm, cut)]
    held = json.loads(words_path.read_text()) if words_path.exists() else None
    if held is None and not assume_trained_out:
        jobs.append(
            job(
                "(jobs that follow from the word 'trained out')",
                "later",
                [],
                False,
                0,
                "none",
            )
        )
        return jobs
    words = (held or {}).get("at_2000", {})
    late = {arm for arm, found in words.items() if found["word"] == "not trained out"}
    again = trained_again(late, three + two)
    if again:
        jobs += [training(arm, seed, TWIN) for arm in again for seed in (1, 2)]
        jobs += [training(arm, 0, LONG_TWIN) for arm in again]
        jobs.append(
            job(
                "the word 'trained out' at 4,000 steps",
                "word",
                ["trained_out", str(TWIN), str(LONG_TWIN)] + again,
                "at_4000" in (held or {}),
                NICE_OTHER,
                "self",
            )
        )
        scored += [(arm, seed, TWIN) for arm in again for seed in SEEDS]
    for arm, seed, steps in scored:
        run = run_dir(arm, seed, steps)
        jobs.append(
            job(
                f"thresholds {run.name}",
                "threshold",
                TORCH + ["evaluate.py", "threshold", str(run)],
                has(run, "threshold"),
                NICE_OTHER,
                arm=arm,
                seed=seed,
                steps=steps,
            )
        )
    later = set(freeze.runs_of_step_11(runs))
    jobs += scorers_on_the_threshold_fields(
        [run_dir(arm, seed, steps) for arm, seed, steps in scored], step_11=False
    )
    jobs.append(rules_against_the_scorers_job())
    rules_done = "test" in (
        json.loads((runs / "rules" / "rules.json").read_text())
        if (runs / "rules" / "rules.json").exists()
        else {}
    )
    jobs.append(
        job(
            "rules: the test eyes",
            "test",
            TORCH + ["rules.py", "test"],
            rules_done,
            NICE_OTHER,
        )
    )
    jobs += [test_job(arm, seed, steps, cut) for arm, seed, steps in scored]
    answers = sorted(
        str(path)
        for path in runs.glob("*/test_answers*")
        if path.is_dir() and path.parent.name not in later
    )
    answers += sorted(
        str(path) for path in runs.glob("rules/*/test_answers") if path.is_dir()
    )
    jobs.append(second_scorer_job("the second scorer", "scores_second.json", answers))
    jobs.append(
        job(
            "the freeze",
            "freeze",
            TORCH + ["freeze.py"],
            (runs / "QUEUE_ENDED").exists(),
            NICE_OTHER,
        )
    )
    return jobs


def test_job(arm: str, seed: int, steps: int, cut: int) -> dict[str, Any]:
    run = run_dir(arm, seed, steps)
    command = (
        TORCH + ["evaluate.py", "test", str(run)] + (["--main-only"] if cut >= 1 else [])
    )
    return job(
        f"test eyes {run.name}",
        "test",
        command,
        has(run, "test"),
        NICE_OTHER,
        arm=arm,
        seed=seed,
        steps=steps,
    )


def second_scorer_job(
    name: str, out: str, answers: list[str], kind: str = "second"
) -> dict[str, Any]:
    """The second scorer on directories of saved answers, under the instrument's Python:
    it makes "the scan could show" itself from the instrument's cells."""
    runs, cache = places.runs_root(), places.cache_root()
    return job(
        name,
        kind,
        INSTRUMENT
        + ["scores_second.py", "--truth", str(cache / "truth")]
        + ["--out", str(runs / out), "--cells", str(places.NETWORKS)]
        + ["--volumes", str(cache / "volumes"), "--tubes", str(cache / "tubes")]
        + ["--answers"]
        + answers,
        (runs / out).exists(),
        NICE_OTHER,
        "instrument",
    )


def scorers_on_the_threshold_fields(of_runs: list[Path], step_11: bool) -> list[dict]:
    """The two jobs that hold the two scorers against each other on the saved answers of
    the threshold fields, before any job on the test eyes (addendum 2, section 2): the
    second scorer on those answers, and the comparison. The comparison is done once it
    said that the two agree; while they disagree it fails, and the queue goes no
    further."""
    runs = places.runs_root()
    second_name, _ = freeze.threshold_names(step_11)
    answers = sorted(
        str(path) for run in of_runs for path in run.glob("answers_*") if path.is_dir()
    )
    verdict = freeze.threshold_verdict(runs, step_11)
    after = " of step 11" if step_11 else ""
    return [
        second_scorer_job(
            f"the second scorer on the threshold fields{after}",
            second_name,
            answers,
            "second_threshold",
        ),
        job(
            f"the two scorers on the threshold fields{after}",
            "compare",
            TORCH + ["freeze.py", "--threshold-fields"] + (["--step-11"] if step_11 else []),
            bool(verdict and verdict.get("agree")),
            NICE_OTHER,
        ),
    ]


def rules_against_the_scorers_job() -> dict[str, Any]:
    """The job that holds the numbers by which the search chose the rules against both
    scorers on eye 6006, before any job on the test eyes (amendment A21, point 1). Like
    the comparison of the two scorers it is done once it said that they agree, of the
    record of the rules as it stands; while they differ it fails, and the queue goes no
    further. The Python is that of the search and of the rules' job on the test eyes."""
    return job(
        rules_against_the_scorers.JOB,
        "rules_compare",
        TORCH + ["rules_against_the_scorers.py"],
        rules_against_the_scorers.refusal(places.runs_root()) is None,
        NICE_OTHER,
    )


def steps_of_the_row(reading: str) -> int:
    """The steps at which a row of the reading is read (protocol, 4.2; queue, step 7b):
    4,000 where an arm of the row itself was not trained out at 2,000 steps, else 2,000.
    An arm that was trained again for another row keeps its runs of 2,000 steps, and a
    row whose own arms were all trained out reads those."""
    path = places.runs_root() / "trained_out.json"
    words = (json.loads(path.read_text()) if path.exists() else {}).get("at_2000", {})
    late = {name for name, found in words.items() if found["word"] == "not trained out"}
    return TWIN if late & set(places.READINGS[reading]) else STEPS


def runs_at_the_steps_of_the_rows(
    readings: list[str], arms: list[str]
) -> list[tuple[str, int, int]]:
    """The runs of step 11 as arm, seed and steps, each once: seeds 3 and 4 of every arm
    at the steps of each row named that reads the arm. Where two rows read an arm at
    different steps, the arm gets its seeds 3 and 4 at both."""
    return [
        (arm, seed, steps)
        for arm in arms
        for steps in sorted(
            {steps_of_the_row(name) for name in readings if arm in places.READINGS[name]}
        )
        for seed in SEEDS_OF_STEP_11
    ]


def arms_of_step_11(readings: list[str], cut: int) -> tuple[list[str], str | None]:
    """The arms that get seeds 3 and 4 for the readings named (addendum 2, section 4,
    point 4): every arm that a test of the row reads, as ``places.READINGS`` has them.
    The second value says why step 11 does not start for them, or is None."""
    unknown = [name for name in readings if name not in places.READINGS]
    if unknown or not readings:
        return [], f"a reading is one of {sorted(places.READINGS)}; got {readings}."
    none = [name for name in readings if name in READINGS_THAT_CALL_NO_SEEDS]
    if none:
        return [], f"{none} has no pass and no fail and calls no seeds 3 and 4."
    three, two = arms_of(cut)
    wanted = {arm for name in readings for arm in places.READINGS[name]}
    arms = [arm for arm in ORDER_3D + places.ARMS_2D if arm in wanted]
    for arm in arms:
        if arm not in three + two:
            return [], f"arm {arm} was cut: its reading is not decided by more seeds."
        if seeds_of(arm, cut) != SEEDS:
            return [], f"seeds 1 and 2 of arm {arm} were cut: it has no three seeds."
    return arms, None


def plan_step_11(readings: list[str], cut: int = 0) -> list[dict[str, Any]]:
    """The jobs of step 11 for the readings named, in order: seeds 3 and 4 of every arm
    of those readings at the steps at which each reading is read, their thresholds, the
    two scorers on their threshold fields, the test eyes once for each new run, the
    second scorer on the new answers, and the second freeze."""
    runs = places.runs_root()
    arms, why = arms_of_step_11(readings, cut)
    if why:
        raise ValueError(why)
    new = runs_at_the_steps_of_the_rows(readings, arms)
    jobs = [training(arm, seed, steps) for arm, seed, steps in new]
    for arm, seed, steps in new:
        run = run_dir(arm, seed, steps)
        jobs.append(
            job(
                f"thresholds {run.name}",
                "threshold",
                TORCH + ["evaluate.py", "threshold", str(run)],
                has(run, "threshold"),
                NICE_OTHER,
                arm=arm,
                seed=seed,
                steps=steps,
            )
        )
    of_runs = [run_dir(arm, seed, steps) for arm, seed, steps in new]
    jobs += scorers_on_the_threshold_fields(of_runs, step_11=True)
    jobs += [test_job(arm, seed, steps, cut) for arm, seed, steps in new]
    answers = sorted(
        str(path) for run in of_runs for path in run.glob("test_answers*") if path.is_dir()
    )
    jobs.append(
        second_scorer_job(
            "the second scorer of step 11", "scores_second_step_11.json", answers
        )
    )
    jobs.append(
        job(
            "the second freeze",
            "freeze",
            TORCH + ["freeze.py", "--step-11"],
            (runs / "STEP_11_ENDED").exists(),
            NICE_OTHER,
        )
    )
    return jobs


def write_step_11(readings: list[str], cut: int) -> dict[str, Any]:
    """Write down the readings that step 11 was started for and the names of its runs;
    a later start for more readings adds to them. The freeze reads the names: the runs
    of step 11 are no files of the first freeze."""
    runs = places.runs_root()
    path = runs / freeze.STEP_11
    held = json.loads(path.read_text()) if path.exists() else {"starts": []}
    arms, why = arms_of_step_11(readings, cut)
    if why:
        raise ValueError(why)
    names = [
        run_dir(arm, seed, steps).name
        for arm, seed, steps in runs_at_the_steps_of_the_rows(readings, arms)
    ]
    held["readings"] = sorted(set(held.get("readings", [])) | set(readings))
    held["runs"] = sorted(set(held.get("runs", [])) | set(names))
    held["starts"].append({"written": places.utc(), "readings": readings, "runs": names})
    path.write_text(json.dumps(held, indent=1))
    return held


def step_9_refusal(one: dict[str, Any], step_11: bool = False) -> str | None:
    """Why a job on the test eyes does not start, or None (addendum 2, sections 2 and
    4): the reading of the scores is fixed by ``harness/reading.sha256``, every file
    that it names stands with its digest (amendment A22, point 2), and that file is the
    one that stood when the first job on the test eyes started; the two scorers agree
    on the answers of the threshold fields; the numbers by which the search chose the
    rules agree with both scorers on eye 6006 (amendment A21, point 1); and the answers
    of this job's run on its threshold field were among those held against the second
    scorer."""
    not_fixed = places.reading_refusal()
    if not_fixed:
        return not_fixed
    begun = test_eyes_begun()
    if begun is not None and begun.get("reading_sha256") != places.reading_sha256():
        return (
            "harness/reading.sha256 is not the file that stood when the first job on the "
            "test eyes started: the reading is not changed after that."
        )
    verdict = freeze.threshold_verdict(places.runs_root(), step_11)
    if verdict is None:
        return "the two scorers were not held against each other on the threshold fields."
    if not verdict.get("agree"):
        return (
            "the two scorers disagree on the threshold fields: the test eyes are not read "
            "while they do, and the coordinator decides in writing what is mended."
        )
    rules_not_held = rules_against_the_scorers.refusal(places.runs_root())
    if rules_not_held:
        return rules_not_held
    if one.get("arm") is not None:
        run = run_dir(one["arm"], one["seed"], one["steps"])
        sets = [
            str(run / f"answers_{tag}")
            for tag, part in record_of(run).get("threshold", {}).items()
            if isinstance(part, dict) and "per_volume" in part
        ]
        lacking = [name for name in sets if name not in verdict.get("directories", [])]
        if lacking or not sets:
            return (
                f"the answers of {run.name} on its threshold field were not held against "
                "the second scorer."
            )
    return None


def gate_allows() -> str | None:
    """None where the gate has passed and nothing that it saw has changed since, else
    why not: the protocol, the addenda in force (first gate, fault 9), the volume maker
    (fault 7) and the cache's list and index are those of ``gate/gate.json``."""
    path = places.GATE / "gate.json"
    if not path.exists():
        return f"{path} does not exist: the gate has not been run on the whole cache."
    gate = json.loads(path.read_text())
    if not gate.get("passes"):
        return "the gate did not pass."
    if gate.get("few_volumes_only"):
        return "the gate was run on a few volumes only."
    if gate.get("protocol_sha256") != places.sha256_of(places.PROTOCOL):
        return "the protocol is not the one the gate saw."
    seen = [
        (entry.get("file"), entry.get("sha256")) for entry in gate.get("addenda_in_force", [])
    ]
    in_force = [(entry["file"], entry["sha256"]) for entry in places.addenda_in_force()]
    if seen != in_force:
        return (
            "the addenda in force are not those the gate saw: now "
            f"{[name for name, _ in in_force]}, at the gate {[name for name, _ in seen]}."
        )
    if gate.get("maker_sha256") != places.maker_digest()["maker_sha256"]:
        return "the volume maker (its code or its table) is not the one the gate saw."
    not_ready = places.ready_refusal()
    if not_ready:
        return not_ready
    if gate.get("ready_for_the_cache_sha256") != places.sha256_of(places.READY):
        return "READY_FOR_THE_CACHE.md is not the file the gate saw."
    digests = places.cache_root() / "digests.json"
    if not digests.exists() or gate.get("cache_digests_sha256") != places.sha256_of(digests):
        return "the cache is not the one the gate saw."
    index = places.cache_root() / "index.csv"
    if not index.exists() or gate.get("cache_index_sha256") != places.sha256_of(index):
        return "the index of the cache is not the one the gate saw."
    return cache_refusal_at_the_start()


def cache_refusal_at_the_start() -> str | None:
    """Why the queue does not start for the bytes of the cache, or None (amendment A22,
    point 3): every file that the cache's own list names has the SHA-256 that the list
    names, none is missing, and the cache holds no file that the list does not name.
    The files of the test eyes are looked for and not opened here: the start of the
    queue is none of the processes that may open one (addendum 2, section 7); the
    freeze, which is one, holds them with all the others."""
    return places.cache_refusal(with_the_test_eyes=False)


def timing() -> dict[str, Any]:
    path = places.HARNESS / "timing.json"
    return json.loads(path.read_text()) if path.exists() else {}


def seconds_a_step(times: dict[str, Any]) -> dict[int, float]:
    """The seconds of one training step of the 2D and of the 3D network: the median of
    the trainings of that kind that are done; before any is done, of ``timing.json``."""
    measured: dict[int, list[float]] = {2: [], 3: []}
    for path in places.runs_root().glob("*/record.json"):
        record = json.loads(path.read_text())
        if "seconds_a_step_median" in record:
            measured[2 if record["arm"] in places.ARMS_2D else 3].append(
                record["seconds_a_step_median"]
            )
    return {
        dims: (
            sorted(values)[len(values) // 2]
            if values
            else times.get(f"step_{dims}d", {}).get(
                "step_s_median", 0.3 if dims == 3 else 0.12
            )
        )
        for dims, values in measured.items()
    }


def volumes_of(one: dict[str, Any], cut: int) -> dict[str, Any]:
    """What a job reads: how many volumes (or pictures), and which, in words."""
    arm = one.get("arm")
    if one["kind"] == "rules":
        return {"count": 6, "what": "the held scans of eye 6006"}
    if one["kind"] == "train":
        if arm == "R0":
            what = (
                "eyes 6001 to 6005: 15 random scans (q 0, 2, 4), 15 without tails (q 1, 3, 5)"
            )
        elif arm == "N":
            what = "tube fields 7001 to 7005, random"
        elif arm == "2D-P":
            what = "the instrument's pictures of eyes 6001 to 6005"
        else:
            projected = ", the largest value over the samples" if arm == "2D-V" else ""
            what = f"eyes 6001 to 6005, {places.ARMS[arm]['family']}{projected}"
        return {"count": 30, "what": what}
    if one["kind"] == "threshold":
        if arm == "N":
            return {"count": 12, "what": "tube field 7006 and, beside, eye 6006, random"}
        if arm == "R0":
            return {"count": 6, "what": "eye 6006: random q 0, 2, 4, without tails q 1, 3, 5"}
        if arm == "2D-P":
            return {"count": 6, "what": "the pictures of eye 6006"}
        return {"count": 6, "what": f"eye 6006, {places.ARMS[arm]['family']}"}
    if one["kind"] == "test":
        if arm is None:
            return {"count": 12, "what": "eyes 6007 and 6008, held: 28 choices of the rules"}
        if arm == "2D-P":
            return {"count": 12, "what": "the pictures of the 12 scans of eyes 6007 and 6008"}
        own = arm != "H" and cut < 1
        sets = 2 if arm == "N" else 1
        family = places.ARMS[arm]["family"]
        return {
            "count": sets * (12 + (4 if own else 0)),
            "what": "eyes 6007 and 6008: 12 held"
            + (f", 4 {family} (q 0, 1)" if own else "")
            + (", with each of its two sets of thresholds" if arm == "N" else ""),
        }
    if one["kind"] == "second":
        return {
            "count": 0,
            "what": "the saved answers on eyes 6007 and 6008, and their truth",
        }
    if one["kind"] == "second_threshold":
        return {
            "count": 0,
            "what": "the saved answers on eye 6006 and tube field 7006, and their truth",
        }
    if one["kind"] == "compare":
        return {"count": 0, "what": "no test eye is read while the two disagree"}
    if one["kind"] == "rules_compare":
        return {
            "count": 6,
            "what": "the held scans of eye 6006: the marks of the 28 choices made again; "
            "no test eye is read while the search and the scorers differ",
        }
    return {"count": 0, "what": ""}


def seconds_of(
    one: dict[str, Any], cut: int, step: dict[int, float], times: dict[str, Any]
) -> float:
    """What one job is planned to take: a training its steps times the seconds a step;
    the other jobs by ``timing.json`` (a 2D job is planned as a 3D one: an upper figure)."""
    measured = times.get("evaluation", {})
    volume = measured.get("one_volume_s", 3.0)
    search = measured.get("search_of_two_thresholds_on_one_volume_s", 0.5)
    rules = times.get("rules", {})
    if one["kind"] == "train":
        return one["steps"] * step[2 if one["arm"] in places.ARMS_2D else 3]
    if one["kind"] == "threshold":
        a_volume = (
            2 * measured.get("forward_s", 2.4) + 2.5 * search + measured.get("scores_s", 0.5)
        )
        return volumes_of(one, cut)["count"] * a_volume
    if one["kind"] == "test":
        if one.get("arm") is None:
            return 12 * rules.get("marks_and_scores_of_28_choices_on_one_volume_s", 21.0)
        return volumes_of(one, cut)["count"] * volume
    if one["kind"] == "rules":
        return 6 * rules.get("search_one_scan_s", 15.0)
    if one["kind"] == "rules_compare":
        # the search and the marks of the 28 choices again on six scans; the second scorer
        return 120.0 + 6 * (
            rules.get("search_one_scan_s", 15.0)
            + rules.get("marks_and_scores_of_28_choices_on_one_volume_s", 21.0)
        )
    if one["kind"] == "later":
        return sum(
            seconds_of(other, cut, step, times)
            for other in plan(cut, assume_trained_out=True)
            if other["kind"]
            in (
                "threshold",
                "second_threshold",
                "compare",
                "rules_compare",
                "test",
                "second",
                "freeze",
            )
        )
    return {"second": 600.0, "second_threshold": 300.0, "compare": 30.0, "freeze": 60.0}.get(
        one["kind"], 0.0
    )


def seconds_planned(jobs: list[dict[str, Any]], cut: int) -> float:
    """What the jobs that are not done are planned to take."""
    times = timing()
    step = seconds_a_step(times)
    return sum(seconds_of(one, cut, step, times) for one in jobs if not one["done"])


def test_eyes_begun() -> dict[str, Any] | None:
    """What was written down when the first job on the test eyes started: the cuts in
    force then. None before that."""
    path = places.runs_root() / "test_eyes_begun.json"
    return json.loads(path.read_text()) if path.exists() else None


def budget_as_it_stands() -> dict[str, Any]:
    """Whether ``harness/budget.txt`` stands, its number of hours and the SHA-256 of its
    text. ``ValueError`` where the file does not begin with a number."""
    if not BUDGET.exists():
        return {"budget_stood": False, "budget_hours": None, "budget_sha256": None}
    text = BUDGET.read_text()
    try:
        hours = float(text.split()[0])
    except (IndexError, ValueError):
        raise ValueError(
            f"{BUDGET} does not begin with a number of hours: {text[:40]!r}."
        ) from None
    return {
        "budget_stood": True,
        "budget_hours": hours,
        "budget_sha256": hashlib.sha256(text.encode()).hexdigest(),
    }


def first_start() -> dict[str, Any] | None:
    """What the queue wrote down when it first started in this runs directory: whether
    ``harness/budget.txt`` stood then, its number of hours, and the time. None before
    the first start."""
    path = places.runs_root() / FIRST_START
    return json.loads(path.read_text()) if path.exists() else None


def write_first_start() -> dict[str, Any]:
    """Write down, once, whether the budget file stands at the first start of the queue
    and its number (amendment A19, point 5), and the SHA-256 of the cache's list as it
    stands then (amendment A22, point 3). A later start changes nothing of it."""
    held = first_start()
    if held is not None:
        return held
    cache = places.cache_root()
    held = {
        **budget_as_it_stands(),
        "queue_started_s": time.time(),
        "written": places.utc(),
        "process": os.getpid(),
        # amendment A22, point 3: the freeze holds the cache's list against this
        "cache_digests_sha256": (
            places.sha256_of(cache / "digests.json")
            if (cache / "digests.json").exists()
            else None
        ),
    }
    runs = places.runs_root()
    runs.mkdir(parents=True, exist_ok=True)
    (runs / FIRST_START).write_text(json.dumps(held, indent=1))
    return held


def budget_refusal() -> str | None:
    """Why the queue does not go on for its budget file, or None: the file is not as it
    was when the queue first started (addendum 1, A.15, point 4: the hours are written
    before the queue starts; amendment A19, point 5: a budget that appears or changes
    later is refused). Before the first start nothing is refused."""
    held = first_start()
    if held is None:
        return None
    try:
        now = budget_as_it_stands()
    except ValueError as why:
        return str(why)
    since = f"the queue first started at {held['written']}"
    if not held["budget_stood"] and now["budget_stood"]:
        return (
            f"harness/budget.txt appeared after {since}: a budget is written before the "
            "queue starts or not at all, and nothing is cut by this one"
        )
    if held["budget_stood"] and not now["budget_stood"]:
        return f"harness/budget.txt went after {since} with {held['budget_hours']} hours"
    if held["budget_stood"] and now["budget_sha256"] != held["budget_sha256"]:
        return (
            f"harness/budget.txt was changed after {since} with {held['budget_hours']} "
            f"hours (it now says {now['budget_hours']}): the hours of the first start hold"
        )
    return None


def decided_cut(write: bool = True) -> int:
    """The number of cuts in force. Nothing is cut unless ``harness/budget.txt`` held a
    number of hours when the queue first started: then it is the fewest cuts with which
    the rest of the queue fits into what is left of those hours since that start (all
    six if none does), and at least what was decided before. No cut is taken by hand,
    and a budget that appears or changes after the first start decides nothing: the
    hours are those that were written down then (amendment A19, point 5). Before the
    first start (a list, a dry run) the answer is what a start now would give. Once the
    first job on the test eyes has started, the cuts are those that were in force then,
    whatever is left (addendum 1, A.15, point 4: a cut is decided before step 9, never
    after)."""
    runs = places.runs_root()
    begun = test_eyes_begun()
    if begun is not None:
        return int(begun["cut"])
    start = first_start()
    budget = start if start is not None else budget_as_it_stands()
    if not budget["budget_stood"]:
        return 0
    held_path = runs / "cut.json"
    held = json.loads(held_path.read_text()) if held_path.exists() else {}
    cut = int(held.get("cut", 0))
    test_begun = any(job["kind"] == "test" and job["done"] for job in plan(cut))
    if test_begun:
        return cut
    hours = float(budget["budget_hours"])
    started = start["queue_started_s"] if start is not None else time.time()
    left = hours * 3600.0 - (time.time() - started)
    chosen = MOST_CUTS
    for tried in range(cut, MOST_CUTS + 1):
        if seconds_planned(plan(tried), tried) <= left:
            chosen = tried
            break
    if write and start is not None and chosen != held.get("cut"):
        held.update(
            cut=chosen, queue_started_s=started, budget_hours=hours, decided=places.utc()
        )
        held["hours_left_when_decided"] = round(left / 3600.0, 2)
        held["seconds_a_step_when_decided"] = seconds_a_step(timing())
        runs.mkdir(parents=True, exist_ok=True)
        held_path.write_text(json.dumps(held, indent=1))
        if chosen > cut:
            log_line(f"cut {chosen} taken: {left / 3600.0:.1f} hours are left of the budget")
    return chosen


def megabytes(folder: Path) -> float:
    return places.megabytes(folder)


def disk_refusal() -> str | None:
    """Why no job starts for lack of room, or None (amendment A15, point 1): the bounds
    are those of ``places``."""
    held = megabytes(places.EXP)
    if held > places.MOST_MEGABYTES:
        return (
            f"the experiment's folder holds {held:.0f} MB "
            f"(the bound is {places.MOST_MEGABYTES:.0f} MB)"
        )
    free = places.free_gb(places.EXP)
    if free < places.LEAST_FREE_GB_BEFORE_A_JOB:
        return (
            f"the disk has {free:.2f} GB free "
            f"({places.LEAST_FREE_GB_BEFORE_A_JOB} GB are asked before a job)"
        )
    return None


def log_line(text: str) -> None:
    with open(places.runs_root() / "queue.log", "a") as handle:
        handle.write(f"{places.utc()} {text}\n")


def run_job(one: dict[str, Any], trial: bool = False) -> int:
    runs = places.runs_root()
    if one["python"] == "self":
        _, short, long, *arms = one["command"]
        path = runs / "trained_out.json"
        held = json.loads(path.read_text()) if path.exists() else {}
        held[f"at_{short}"] = trained_out_words(
            int(short), int(long), tuple(arms) or ORDER_3D + places.ARMS_2D
        )
        held["line"] = LINE
        held["written"] = places.utc()
        path.write_text(json.dumps(held, indent=1))
        return 0
    slug = one["name"].replace(" ", "_").replace(":", "").replace("'", "").replace(",", "")
    (runs / "logs").mkdir(parents=True, exist_ok=True)
    (runs / "opened").mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.update(
        OMP_NUM_THREADS="2",
        MKL_NUM_THREADS="2",
        EXP3D_CACHE=str(places.cache_root()),
        EXP3D_RUNS=str(runs),
        EXP3D_OPENED=str(runs / "opened" / f"{slug}.json"),
        # a job of the queue itself is the one reader of the test eyes (places.QUEUE_JOB)
        EXP3D_JOB=("trial queue: " if trial else places.QUEUE_JOB) + one["name"],
    )
    if one["python"] == "instrument":
        env["PYTHONPATH"] = str(places.INSTRUMENT_SRC)

    def set_nice() -> None:
        """The niceness of the job itself, whatever that of the queue is; a process that
        may not lower its niceness keeps the higher one."""
        try:
            os.setpriority(os.PRIO_PROCESS, 0, one["nice"])
        except PermissionError:
            os.setpriority(
                os.PRIO_PROCESS, 0, max(one["nice"], os.getpriority(os.PRIO_PROCESS, 0))
            )

    with open(runs / "logs" / f"{slug}.log", "w") as log:
        return subprocess.call(
            one["command"],
            cwd=places.HARNESS,
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
            preexec_fn=set_nice,
        )


def dry_run(cut: int) -> int:
    """Print every job of the queue as it is when every arm is trained out: its steps,
    its volumes and the minutes it is planned to take by the harness's own timing; then
    the hours in all, and what an arm that is not trained out would add. Starts nothing."""
    times = timing()
    step = seconds_a_step(times)
    jobs = plan(cut, assume_trained_out=True)
    print(f"dry run of the queue, {places.utc()}; cuts in force: {cut}")
    done = sorted(
        path.parent.name
        for path in places.runs_root().glob("*/record.json")
        if "seconds_a_step_median" in json.loads(path.read_text())
    )
    measured = f"timing.json of {times.get('started')}, load {times.get('load_average')}"
    print(
        f"seconds a step by the harness's own timing: 3D {step[3]}, 2D {step[2]} ("
        + (f"the medians of the {len(done)} trainings that are done" if done else measured)
        + ")"
    )
    print(f"{'':3s} {'nice':>4s} {'steps':>6s} {'volumes':>7s} {'minutes':>9s}  job")
    total, steps_3d, steps_2d = 0.0, 0, 0
    for number, one in enumerate(jobs, 1):
        reads = volumes_of(one, cut)
        seconds = seconds_of(one, cut, step, times)
        total += seconds
        steps = one.get("steps", "") if one["kind"] == "train" else ""
        if one["kind"] == "train":
            if one["arm"] in places.ARMS_2D:
                steps_2d += one["steps"]
            else:
                steps_3d += one["steps"]
        print(
            f"{number:3d} {one['nice']:4d} {steps!s:>6s} {reads['count'] or '':>7} "
            f"{seconds / 60.0:9.1f}  {one['name']}"
            + (f": {reads['what']}" if reads["what"] else "")
        )
    print(
        f"{len(jobs)} jobs; {steps_3d} steps of the 3D network and {steps_2d} of the 2D one; "
        f"{total / 3600.0:.1f} hours at these seconds a step"
    )
    for label, three, two in others_of(times):
        hours = (total + steps_3d * (three - step[3]) + steps_2d * (two - step[2])) / 3600.0
        print(f"  at {three} s a 3D step and {two} s a 2D step ({label}): {hours:.1f} hours")
    one_more = {
        arm: sum(
            seconds_of(other, cut, step, times)
            for other in [training(arm, seed, TWIN) for seed in (1, 2)]
            + [training(arm, 0, LONG_TWIN)]
        )
        for arm in ("R", "2D-V")
    }
    print(
        "not in these hours: what follows where an arm is not trained out (step 7b): two more "
        f"seeds of 4,000 steps and a twin of 8,000 for every arm of its readings, "
        f"{one_more['R'] / 3600.0:.1f} hours for each 3D arm and {one_more['2D-V'] / 3600.0:.1f} "
        "for a 2D reference, with their thresholds and test jobs; seeds 3 and 4 (step 11, "
        "the command --step-11)"
    )
    print("cut first if hours are written into budget.txt, in this order:")
    for number, what in enumerate(CUTS, 1):
        saved = total - sum(
            seconds_of(one, number, step, times)
            for one in plan(number, assume_trained_out=True)
        )
        print(f"  {number} {what}: {saved / 3600.0:.1f} hours less with the cuts up to here")
    return 0


def others_of(times: dict[str, Any]) -> list[tuple[str, float, float]]:
    """The other seconds a step that ``timing.json`` holds, each with when and at which
    load it was measured: the same queue at another load of the machine."""
    found = []
    now = (
        times.get("step_3d", {}).get("step_s_median"),
        times.get("step_2d", {}).get("step_s_median"),
    )
    if all(now) and any(places.runs_root().glob("*/record.json")):
        found.append(
            (f"timing.json of {times.get('started')}, load {times.get('load_average')}", *now)
        )
    for earlier in times.get("earlier_measurements", []):
        if earlier.get("step_3d_s_median") and earlier.get("step_2d_s_median"):
            found.append(
                (
                    f"measured {earlier.get('started')}, load {earlier.get('load_average')}",
                    earlier["step_3d_s_median"],
                    earlier["step_2d_s_median"],
                )
            )
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--trial",
        action="store_true",
        help="without the gate; never in harness/runs, and never on the test eyes",
    )
    parser.add_argument(
        "--step-11",
        nargs="+",
        default=None,
        metavar="READING",
        help="seeds 3 and 4 of the arms of these readings, and the second freeze",
    )
    args = parser.parse_args()
    runs = places.runs_root()
    eleven = args.step_11 is not None
    if eleven:
        _, why = arms_of_step_11(args.step_11, decided_cut(write=False))
        if why is None and not (runs / "QUEUE_ENDED").exists():
            why = "the first freeze has not ended the queue (no QUEUE_ENDED)."
        if why:
            print(f"Step 11 does not start: {why}")
            return 2

    def jobs_now(cut: int) -> list[dict[str, Any]]:
        return plan_step_11(args.step_11, cut) if eleven else plan(cut)

    if args.list or (args.dry_run and eleven):
        for number, one in enumerate(jobs_now(decided_cut(write=False)), 1):
            print(f"{number:3d} {'done' if one['done'] else '    '} {one['name']}")
        return 0
    if args.dry_run:
        return dry_run(decided_cut(write=False))
    if args.trial:
        if runs.resolve() == (places.HARNESS / "runs").resolve():
            print("A trial is not run in the place of the queue's records.")
            return 2
    else:
        why = gate_allows()
        if why:
            print(f"The queue does not start: {why}")
            return 2
    runs.mkdir(parents=True, exist_ok=True)
    lock = runs / "queue.lock"
    if lock.exists():
        other = lock.read_text().strip()
        if other.isdigit() and Path(f"/proc/{other}").exists():
            print(f"A queue is running already (process {other}).")
            return 2
    lock.write_text(str(os.getpid()))
    try:
        try:
            start = write_first_start()
        except ValueError as why:
            print(f"The queue does not start: {why}")
            return 2
        log_line(
            f"queue started, process {os.getpid()}; at the first start ({start['written']}) "
            + (
                f"harness/budget.txt held {start['budget_hours']} hours"
                if start["budget_stood"]
                else "no harness/budget.txt stood: nothing is cut"
            )
        )
        while True:
            if (runs / "STOP").exists():
                log_line("queue stopped by the file STOP")
                return 0
            late = budget_refusal()
            if late:
                log_line(f"queue stopped: {late}")
                print(f"The queue does not go on: {late}")
                return 4
            cut = decided_cut()
            if eleven and not (runs / freeze.STEP_11).exists():
                held = write_step_11(args.step_11, cut)
                log_line(f"step 11 started for {held['readings']}: {held['runs']}")
            elif eleven and not set(args.step_11) <= set(
                json.loads((runs / freeze.STEP_11).read_text())["readings"]
            ):
                held = write_step_11(args.step_11, cut)
                log_line(f"step 11 goes on for {held['readings']}: {held['runs']}")
            waiting = [
                one for one in jobs_now(cut) if not one["done"] and one["kind"] != "later"
            ]
            if not waiting:
                break
            no_room = disk_refusal()
            if no_room:
                log_line(f"queue stopped: {no_room}")
                return 3
            one = waiting[0]
            if one["kind"] == "test":
                refused = step_9_refusal(one, eleven)
                if refused:
                    log_line(f"queue stopped before '{one['name']}': {refused}")
                    print(f"The queue does not read the test eyes: {refused}")
                    return 5
            if one["kind"] == "test" and test_eyes_begun() is None:
                (runs / "test_eyes_begun.json").write_text(
                    json.dumps(
                        {
                            "cut": cut,
                            "written": places.utc(),
                            "first_job": one["name"],
                            "reading_sha256": places.reading_sha256(),
                        }
                    )
                )
                log_line(
                    f"the test eyes are read from here on; the cuts stay at {cut}, and "
                    "harness/reading.sha256 stays the file that it is"
                )
            began = time.time()
            log_line(
                f"start  {one['name']} (nice {one['nice']}, load {os.getloadavg()[0]:.2f})"
            )
            code = run_job(one, args.trial)
            log_line(
                f"{'end   ' if code == 0 else 'FAILED'} {one['name']} after {time.time() - began:.0f} s "
                f"(exit {code}, load {os.getloadavg()[0]:.2f})"
            )
            if code != 0:
                if one["kind"] == "freeze":
                    log_line(
                        "the queue has NOT ended: the two scorers do not agree, or the second "
                        "scorer's file is not whole (runs/SCORERS_DISAGREE.json); no score is read"
                    )
                if one["kind"] == "compare":
                    log_line(
                        "the two scorers do NOT agree on the threshold fields: no test eye "
                        "is read, and no score is read, before the coordinator has decided"
                    )
                if one["kind"] == "rules_compare":
                    log_line(
                        "the search of the rules and the two scorers are NOT known to agree "
                        "on eye 6006: no test eye is read, and no score is read, before "
                        "the coordinator has decided (amendment A21; addendum 2, section 2)"
                    )
                return code
        ended = (runs / ("STEP_11_ENDED" if eleven else "QUEUE_ENDED")).exists()
        log_line(
            (
                "step 11 ended: every job is done"
                if eleven
                else "queue ended: every job is done"
            )
            if ended
            else "no job is left; the freeze has not written that the queue ended"
        )
        return 0 if ended else 1
    finally:
        lock.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main())
