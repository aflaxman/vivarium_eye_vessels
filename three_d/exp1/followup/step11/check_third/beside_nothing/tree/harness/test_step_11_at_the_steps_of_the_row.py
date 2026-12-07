"""Tests of step 11 at the steps of the row (protocol, 4.2, section 5 and section 6, steps
7b and 11; addendum 1, A.15, point 3; addendum 2, section 4, point 4): seeds 3 and 4 of
an arm are trained and scored at the steps at which each row named is read, and what
follows a run of step 11 follows that run's own steps. What step 11 refuses stays, a
second call for further rows does what it did, and steps 1 to 10 of the queue print what
they printed. Every runs folder here is made up, with planted numbers that are the score
of nothing: nothing is trained, nothing is scored, and no file of an eye is read."""

from __future__ import annotations

import hashlib
import itertools
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Callable, Iterable

import pytest

import freeze
import made_up
import places
import progress
import run_queue

ARMS = ("R", "H", "N", "Z", "X", "R0", "2D-V", "2D-P")
# The rows that can call seeds 3 and 4, each with the arms that a test of the row reads:
# written here a second time, from addendum 2, section 4, point 4.
ROWS = {
    "S1": ("R", "H"),
    "S2": ("H", "R"),
    "S3": ("R", "Z", "X"),
    "S4": ("R", "N"),
    "S4-K": ("R", "N", "2D-V"),
    "S5": ("R", "2D-V"),
}
ORDER = ("R", "H", "N", "Z", "X", "2D-V")
LATE = ((), ("H",), ("N",), ("R",), ("Z",), ("X",), ("2D-V",), ("R0",), ("2D-P",))
LATE += (("H", "N"), ("X", "2D-V"), ("N", "Z", "R0"), ARMS)
PLANTED = {"L.all": 0.25, "U.all": 0.75}
VOLUME = "made_up_volume"

# Where this copy lies beside the files of the harness as they stood before the mend.
BESIDE = places.EXP.parent
AS_IT_STANDS = BESIDE / "tree_as_it_stands" / "harness"
DIGESTS_BEFORE = BESIDE / "digests_before.txt"
CHANGED = ["DEPARTURES.md", "README.md", "run_queue.py"]
# The queue's script run as it is, in a process whose clock reads one fixed time.
PINNED = (
    "import runpy, sys, time; then = time.gmtime(0); time.gmtime = lambda *seconds: then; "
    "sys.argv[0] = 'run_queue.py'; runpy.run_path('run_queue.py', run_name='__main__')"
)
THE_CLOCK = re.compile(rb"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ")


# ----------------------------------------------------------------------------
# made-up runs folders, and the rule a second time
# ----------------------------------------------------------------------------
def words(runs: Path, late: Iterable[str] = (), **other: str) -> None:
    """A made-up ``trained_out.json``: the arms named are not trained out at 2,000
    steps, every other arm is; ``other`` gives an arm another word."""
    late = tuple(late)
    found = {
        arm: {"word": "not trained out" if arm in late else "trained out"} for arm in ARMS
    }
    found.update({arm.replace("_", "-"): {"word": word} for arm, word in other.items()})
    runs.mkdir(parents=True, exist_ok=True)
    (runs / "trained_out.json").write_text(json.dumps({"at_2000": found, "line": 0.95}))


def read_at_steps(row: str, late: Iterable[str]) -> int:
    """The steps a row is read at, by the format of the reading (FORMAT.md, 2.5): 4,000
    where an arm of the row has "not trained out" at 2,000 steps, else 2,000."""
    return 4000 if set(ROWS[row]) & set(late) else 2000


def named(arm: str, seed: int, steps: int) -> str:
    """The folder of a run (FORMAT.md, the words at its head)."""
    return f"{arm}_s{seed}" + ("" if steps == 2000 else f"_{steps}")


def runs_the_reading_reads(rows: Iterable[str], late: Iterable[str]) -> list[str]:
    """The runs of seeds 3 and 4 that give the rows named five seeds, by the format of
    the reading (FORMAT.md, 1.6 and 2.7): every arm of a row at the steps the row is
    read at. Each once, in the order of the queue's arms, 2,000 steps first."""
    late = tuple(late)
    wanted = {(arm, read_at_steps(row, late)) for row in rows for arm in ROWS[row]}
    return [
        named(arm, seed, steps)
        for arm in ORDER
        for steps in (2000, 4000)
        for seed in (3, 4)
        if (arm, steps) in wanted
    ]


def runs_as_step_11_was_built(rows: Iterable[str], late: Iterable[str]) -> list[str]:
    """The runs of seeds 3 and 4 as step 11 was built before the mend (DEPARTURES.md,
    point 66): 4,000 steps where the arm was trained again for any reading that an arm
    not trained out enters, else 2,000."""
    late = set(late)
    again = late | {
        arm for arms in places.READINGS.values() if late & set(arms) for arm in arms
    }
    wanted = {arm for row in rows for arm in ROWS[row]}
    return [
        named(arm, seed, 4000 if arm in again else 2000)
        for arm in ORDER
        if arm in wanted
        for seed in (3, 4)
    ]


def trainings(jobs: list[dict]) -> list[str]:
    return [one["name"].removeprefix("train ") for one in jobs if one["kind"] == "train"]


def parts(name: str) -> tuple[str, int, int]:
    """Arm, seed and steps of a run, from the name of its folder."""
    arm, _, rest = name.partition("_s")
    seed, _, steps = rest.partition("_")
    return arm, int(seed), int(steps or 2000)


def a_made_up_run(runs: Path, name: str) -> dict[str, dict[str, dict[str, float]]]:
    """A run as the queue leaves it, with planted numbers that are the score of nothing:
    weights, answers on a threshold field and on a made-up volume, and a record. Returns
    what a second scorer that agrees gives, by the directory of the answers."""
    run = runs / name
    for folder in ("answers_own", "test_answers_own"):
        (run / folder).mkdir(parents=True, exist_ok=True)
        (run / folder / f"{VOLUME}.npz").write_bytes(f"{name} {folder}".encode())
    (run / "weights.pt").write_bytes(f"made-up weights of {name}".encode())
    part = {"main": PLANTED, "per_volume": {f"{VOLUME}.npz": PLANTED}}
    record = {
        "arm": parts(name)[0],
        "finished": "then",
        "threshold": {"own": {"thresholds": {"L": 0.5}, "per_volume": part["per_volume"]}},
        "test": {"by_threshold_set": {"own": part}},
    }
    (run / "record.json").write_text(json.dumps(record))
    return {
        str(run / folder): {VOLUME: dict(PLANTED)}
        for folder in ("answers_own", "test_answers_own")
    }


def second_scorer(file: Path, answers: dict, folder: str) -> None:
    """A made-up file of the second scorer on the directories ``folder`` of ``answers``."""
    kept = {name: found for name, found in answers.items() if Path(name).name == folder}
    shown = {"a made-up field": freeze.MADE_BY_ITSELF}
    file.write_text(json.dumps({"answers": kept, "shown": shown}))


def a_made_up_cache(root: Path) -> None:
    """A cache that stands as its own list has it: one file of made-up bytes."""
    (root / "truth").mkdir(parents=True)
    (root / "truth" / "made_up.npz").write_bytes(b"made-up bytes")
    digest = hashlib.sha256(b"made-up bytes").hexdigest()
    (root / "digests.json").write_text(json.dumps({"files": {"truth/made_up.npz": digest}}))
    (root / "index.csv").write_text("file\n")


# ----------------------------------------------------------------------------
# the plan of step 11
# ----------------------------------------------------------------------------
def test_the_example_one_arm_of_another_row_is_late(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # H is not trained out, every other arm is: R and H are trained again, S1 and S2 are
    # read at 4,000 steps and every other row at 2,000
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    words(tmp_path, ("H",))
    assert run_queue.trained_again({"H"}, run_queue.ORDER_3D + places.ARMS_2D) == ["R", "H"]
    assert {row: run_queue.steps_of_the_row(row) for row in ROWS} == {
        "S1": 4000,
        "S2": 4000,
        "S3": 2000,
        "S4": 2000,
        "S4-K": 2000,
        "S5": 2000,
    }
    # S4 calls seeds 3 and 4: R and N at the 2,000 steps at which S4 is read
    jobs = run_queue.plan_step_11(["S4"])
    assert trainings(jobs) == ["R_s3", "R_s4", "N_s3", "N_s4"]
    assert [one["command"][2:] for one in jobs[:4]] == [
        ["train.py", arm, seed, "--steps", "2000"] for arm in "RN" for seed in "34"
    ]
    assert {one["steps"] for one in jobs if "steps" in one} == {2000}
    assert not any("4000" in one["name"] for one in jobs)
    # as it was built, R had 4,000 steps here and S4 never had five seeds
    assert runs_as_step_11_was_built(["S4"], ("H",))[:2] == ["R_s3_4000", "R_s4_4000"]
    # S1 calls them: R and H at the 4,000 steps at which S1 is read
    jobs = run_queue.plan_step_11(["S1"])
    assert trainings(jobs) == ["R_s3_4000", "R_s4_4000", "H_s3_4000", "H_s4_4000"]
    assert [one["command"][2:] for one in jobs[:4]] == [
        ["train.py", arm, seed, "--steps", "4000"] for arm in "RH" for seed in "34"
    ]
    assert {one["steps"] for one in jobs if "steps" in one} == {4000}


def test_a_row_at_4000_steps_and_a_row_beside_it_at_2000(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # N is not trained out: R, N and 2D-V are trained again for S4 and S4-K
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    words(tmp_path, ("N",))
    assert run_queue.trained_again({"N"}, run_queue.ORDER_3D + places.ARMS_2D) == [
        "R",
        "N",
        "2D-V",
    ]
    assert trainings(run_queue.plan_step_11(["S4"])) == [
        "R_s3_4000",
        "R_s4_4000",
        "N_s3_4000",
        "N_s4_4000",
    ]
    assert trainings(run_queue.plan_step_11(["S4-K"])) == [
        f"{arm}_s{seed}_4000" for arm in ("R", "N", "2D-V") for seed in (3, 4)
    ]
    # S5 reads R and 2D-V, which were both trained again, and is itself read at 2,000
    assert trainings(run_queue.plan_step_11(["S5"])) == [
        "R_s3",
        "R_s4",
        "2D-V_s3",
        "2D-V_s4",
    ]
    assert trainings(run_queue.plan_step_11(["S1"])) == ["R_s3", "R_s4", "H_s3", "H_s4"]


def test_two_rows_that_read_an_arm_at_different_steps_give_it_both_each_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    words(tmp_path, ("H",))
    wanted = ["R_s3", "R_s4", "R_s3_4000", "R_s4_4000"]
    wanted += ["H_s3_4000", "H_s4_4000", "N_s3", "N_s4"]
    assert trainings(run_queue.plan_step_11(["S1", "S4"])) == wanted
    # the order of the rows, a row named twice and a second row at the same steps change
    # nothing: every run once
    for rows in (["S4", "S1"], ["S1", "S4", "S1"], ["S2", "S4-K", "S1", "S4"]):
        jobs = run_queue.plan_step_11(rows)
        more = ["2D-V_s3", "2D-V_s4"] if "S4-K" in rows else []
        assert trainings(jobs) == wanted + more
        names = [one["name"] for one in jobs]
        assert len(names) == len(set(names))
    held = run_queue.write_step_11(["S1", "S4"], 0)
    assert held["runs"] == sorted(wanted)


def test_every_arm_late_and_no_arm_late_are_planned_as_they_were(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    several = [["S1", "S4"], ["S3", "S5"], list(ROWS)]
    # before the word "trained out" is written, and with every arm trained out
    for write in (False, True):
        if write:
            words(tmp_path)
        for rows in [[row] for row in ROWS] + several:
            arms = [arm for arm in ORDER if any(arm in ROWS[row] for row in rows)]
            wanted = [f"{arm}_s{seed}" for arm in arms for seed in (3, 4)]
            assert trainings(run_queue.plan_step_11(rows)) == wanted
            assert wanted == runs_as_step_11_was_built(rows, ())
    # every arm late, and R late (R is an arm of every row): every row at 4,000 steps
    for late in (ARMS, ("R",)):
        words(tmp_path, late)
        for rows in [[row] for row in ROWS] + several:
            arms = [arm for arm in ORDER if any(arm in ROWS[row] for row in rows)]
            wanted = [f"{arm}_s{seed}_4000" for arm in arms for seed in (3, 4)]
            assert trainings(run_queue.plan_step_11(rows)) == wanted
            assert wanted == runs_as_step_11_was_built(rows, late)


def test_the_plan_gives_every_row_named_seeds_3_and_4_at_the_steps_it_is_read_at(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # every choice of rows, under thirteen sets of arms that are not trained out
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    choices = [
        list(rows)
        for size in range(1, len(ROWS) + 1)
        for rows in itertools.combinations(ROWS, size)
    ]
    assert len(choices) == 63
    mended = 0
    for late in LATE:
        words(tmp_path, late)
        for row in ROWS:
            assert run_queue.steps_of_the_row(row) == read_at_steps(row, late)
        for rows in choices:
            jobs = run_queue.plan_step_11(rows)
            wanted = runs_the_reading_reads(rows, late)
            assert trainings(jobs) == wanted, (late, rows)
            assert [one["name"] for one in jobs if one["kind"] == "threshold"] == [
                f"thresholds {name}" for name in wanted
            ]
            assert [one["name"] for one in jobs if one["kind"] == "test"] == [
                f"test eyes {name}" for name in wanted
            ]
            # the row has five seeds: every arm of it at the steps it is read at
            for row in rows:
                for arm in ROWS[row]:
                    for seed in (3, 4):
                        assert named(arm, seed, read_at_steps(row, late)) in wanted
            mended += wanted != runs_as_step_11_was_built(rows, late)
    # where no arm, every arm or R is late, nothing differs from step 11 as it was built
    assert 0 < mended < len(LATE) * len(choices)


def test_what_follows_a_run_of_step_11_follows_its_own_steps(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    words(tmp_path, ("H",))
    rows = ["S1", "S4"]
    names = ["R_s3", "R_s4", "R_s3_4000", "R_s4_4000"]
    names += ["H_s3_4000", "H_s4_4000", "N_s3", "N_s4"]
    answers: dict = {}
    for name in names + ["R_s0", "R_s0_4000"]:
        answers.update(a_made_up_run(tmp_path, name))
    jobs = run_queue.plan_step_11(rows)
    kinds = ["train"] * 8 + ["threshold"] * 8 + ["second_threshold", "compare"]
    assert [one["kind"] for one in jobs] == kinds + ["test"] * 8 + ["second", "freeze"]
    for position, name in enumerate(names):
        arm, seed, steps = parts(name)
        train, threshold, test = jobs[position], jobs[8 + position], jobs[18 + position]
        assert train["name"] == f"train {name}" and train["nice"] == 5
        assert train["command"][2:] == ["train.py", arm, str(seed), "--steps", str(steps)]
        assert threshold["name"] == f"thresholds {name}"
        assert threshold["command"][2:] == ["evaluate.py", "threshold", str(tmp_path / name)]
        assert test["name"] == f"test eyes {name}"
        assert test["command"][2:] == ["evaluate.py", "test", str(tmp_path / name)]
        for one in (train, threshold, test):
            assert (one["arm"], one["seed"], one["steps"]) == (arm, seed, steps)
            assert run_queue.run_dir(one["arm"], one["seed"], one["steps"]).name == name
            assert one["done"]
    # both scorers on the threshold fields, and the second scorer, are handed the answers
    # of the runs of step 11 and of no other run
    for number, folder, out in (
        (16, "answers_own", "scores_second_threshold_step_11.json"),
        (26, "test_answers_own", "scores_second_step_11.json"),
    ):
        command = jobs[number]["command"]
        handed = command[command.index("--answers") + 1 :]
        assert handed == sorted(str(tmp_path / name / folder) for name in names)
        assert command[command.index("--out") + 1] == str(tmp_path / out)
    assert jobs[17]["command"][2:] == ["freeze.py", "--threshold-fields", "--step-11"]
    assert jobs[27]["command"][2:] == ["freeze.py", "--step-11"]
    # the names that are written down are those of the plan, and the freeze takes the
    # runs of step 11 by them: both runs of R's seed 3, and no run of the first freeze
    held = run_queue.write_step_11(rows, 0)
    assert held["runs"] == sorted(names) == freeze.runs_of_step_11(tmp_path)
    assert held["starts"][0]["runs"] == names
    of_step_11 = sorted(str(tmp_path / name / "answers_own") for name in names)
    assert sorted(freeze.on_the_threshold_fields(tmp_path, step_11=True)) == of_step_11
    assert sorted(freeze.on_the_threshold_fields(tmp_path)) == [
        str(tmp_path / name / "answers_own") for name in ("R_s0", "R_s0_4000")
    ]
    assert sorted(freeze.gathered(tmp_path, step_11=True)["runs"]) == sorted(names)
    assert sorted(freeze.gathered(tmp_path)["runs"]) == ["R_s0", "R_s0_4000"]
    # a job on the test eyes is asked of the answers of its own run on its threshold
    # field: with those of the runs of 4,000 steps compared, R's seed 3 of 2,000 is refused
    made_up.rules_held(tmp_path)
    verdict = tmp_path / freeze.threshold_names(True)[1]
    of_4000 = [name for name in of_step_11 if Path(name).parent.name.endswith("_4000")]
    verdict.write_text(json.dumps({"agree": True, "directories": of_4000}))
    refused = {one["name"]: run_queue.step_9_refusal(one, True) for one in jobs[18:26]}
    for name in names:
        why = refused[f"test eyes {name}"]
        if "_4000" in name:
            assert why is None
        else:
            assert f"the answers of {name} on its threshold field were not held" in why
    second_scorer(tmp_path / freeze.threshold_names(True)[0], answers, "answers_own")
    assert not freeze.hold_on_the_threshold_fields(tmp_path, step_11=True)[0]
    kept = {name: found for name, found in answers.items() if Path(name).parent.name in names}
    second_scorer(tmp_path / freeze.threshold_names(True)[0], kept, "answers_own")
    assert freeze.hold_on_the_threshold_fields(tmp_path, step_11=True)[0]
    assert all(run_queue.step_9_refusal(one, True) is None for one in jobs[18:26])


def test_a_cut_changes_no_step_of_a_row_that_step_11_does_not_refuse(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    refused = {3: ("S3",), 4: ("S3",), 5: ("S3",), 6: ("S3", "S4", "S4-K")}
    for late in LATE:
        words(tmp_path, late)
        for cut in range(7):
            for row in ROWS:
                if row in refused.get(cut, ()):
                    assert run_queue.arms_of_step_11([row], cut)[1] is not None
                    continue
                jobs = run_queue.plan_step_11([row], cut)
                assert trainings(jobs) == runs_the_reading_reads([row], late), (late, cut)
                tests = [one for one in jobs if one["kind"] == "test"]
                assert all(("--main-only" in one["command"]) == (cut >= 1) for one in tests)


def test_an_arm_that_is_not_checked_or_has_no_word_leaves_its_row_at_2000_steps(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # run_queue.trained_out_words gives three words: trained out, not trained out, not checked
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    path = tmp_path / "trained_out.json"
    # N is not checked and H is not trained out: S4 stays at 2,000 steps beside S1 at 4,000
    words(tmp_path, ("H",), N="not checked")
    assert json.loads(path.read_text())["at_2000"]["N"] == {"word": "not checked"}
    assert run_queue.steps_of_the_row("S4") == 2000
    assert run_queue.steps_of_the_row("S1") == 4000
    assert trainings(run_queue.plan_step_11(["S4"])) == ["R_s3", "R_s4", "N_s3", "N_s4"]
    wanted = ["R_s3", "R_s4", "R_s3_4000", "R_s4_4000"]
    wanted += ["H_s3_4000", "H_s4_4000", "N_s3", "N_s4"]
    assert trainings(run_queue.plan_step_11(["S1", "S4"])) == wanted
    # R, the other arm of S4, is not trained out: S4 is read at 4,000 steps
    words(tmp_path, ("R",), N="not checked")
    assert run_queue.steps_of_the_row("S4") == 4000
    assert trainings(run_queue.plan_step_11(["S4"])) == [
        f"{arm}_s{seed}_4000" for arm in "RN" for seed in (3, 4)
    ]
    # every arm of every row, not checked and then without an entry at 2,000 steps, while
    # other arms are not trained out: the row is read at 2,000 steps, unless another arm
    # of the same row is not trained out
    seen = set()
    for late in LATE:
        for row, arms in ROWS.items():
            for arm in arms:
                if arm in late:
                    continue
                words(tmp_path, late, **{arm: "not checked"})
                held = json.loads(path.read_text())
                assert held["at_2000"][arm] == {"word": "not checked"}
                steps = read_at_steps(row, late)
                for entry in (True, False):
                    if not entry:
                        del held["at_2000"][arm]
                        path.write_text(json.dumps(held))
                    case = (late, row, arm, entry)
                    assert run_queue.steps_of_the_row(row) == steps, case
                    listed = trainings(run_queue.plan_step_11([row]))
                    assert listed == runs_the_reading_reads([row], late), case
                seen.add(steps)
    assert seen == {2000, 4000}
    # every arm not checked, then no arm with an entry: every row is read at 2,000 steps
    for found in ({arm: {"word": "not checked"} for arm in ARMS}, {}):
        path.write_text(json.dumps({"at_2000": found, "line": 0.95}))
        for row in ROWS:
            assert run_queue.steps_of_the_row(row) == 2000
            listed = trainings(run_queue.plan_step_11([row]))
            assert listed == runs_the_reading_reads([row], ())


def test_the_words_at_4000_steps_change_no_step_of_a_row(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # once an arm was trained again, run_queue.run_job adds the part at_4000 to the file:
    # the words at 4,000 steps of the arms that were trained again. Here with each of the
    # three words, and empty where no arm was trained again
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    path = tmp_path / "trained_out.json"
    seen = set()
    for late in LATE:
        again = run_queue.trained_again(set(late), run_queue.ORDER_3D + places.ARMS_2D)
        for word in ("trained out", "not trained out", "not checked"):
            words(tmp_path, late)
            held = json.loads(path.read_text())
            held["at_4000"] = {arm: {"word": word} for arm in again}
            path.write_text(json.dumps(held))
            for row in ROWS:
                case = (late, word, row)
                assert run_queue.steps_of_the_row(row) == read_at_steps(row, late), case
                listed = trainings(run_queue.plan_step_11([row]))
                assert listed == runs_the_reading_reads([row], late), case
                seen.add((bool(set(ROWS[row]) & set(again)), read_at_steps(row, late)))
    # a row one of whose arms was trained again for another row is read at 2,000 steps
    assert seen == {(False, 2000), (True, 2000), (True, 4000)}
    # an arm that is not checked at 2,000 steps and not trained out at 4,000
    for arm in ("N", "Z", "X", "2D-V"):
        words(tmp_path, (), **{arm: "not checked"})
        held = json.loads(path.read_text())
        held["at_4000"] = {arm: {"word": "not trained out"}}
        path.write_text(json.dumps(held))
        for row in ROWS:
            assert run_queue.steps_of_the_row(row) == 2000, (arm, row)
            listed = trainings(run_queue.plan_step_11([row]))
            assert listed == runs_the_reading_reads([row], ())


# ----------------------------------------------------------------------------
# what step 11 refuses stays
# ----------------------------------------------------------------------------
def list_of_step_11(
    rows: list[str], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> tuple[int, str]:
    """The exit code and the print of ``run_queue.py --step-11 ROWS --list``."""
    monkeypatch.setattr(run_queue, "BUDGET", places.runs_root() / "no_budget.txt")
    monkeypatch.setattr(sys, "argv", ["run_queue.py", "--step-11", *rows, "--list"])
    capsys.readouterr()
    return run_queue.main(), capsys.readouterr().out


def test_an_arm_that_was_cut_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    (tmp_path / "QUEUE_ENDED").write_text("then\n")
    for late in ((), ("Z",), ("X",), ARMS):
        words(tmp_path, late)
        for cut in (3, 4):
            assert "arm X was cut" in (run_queue.arms_of_step_11(["S3"], cut)[1] or "")
            for rows in (["S3"], ["S1", "S3"]):
                with pytest.raises(ValueError, match="arm X was cut"):
                    run_queue.plan_step_11(rows, cut)
                with pytest.raises(ValueError, match="arm X was cut"):
                    run_queue.write_step_11(rows, cut)
            # 2D-P and R0 are arms of no row: their cuts refuse nothing
            for row in ("S1", "S2", "S4", "S4-K", "S5"):
                arms = [arm for arm in ORDER if arm in ROWS[row]]
                assert run_queue.arms_of_step_11([row], cut) == (arms, None)
        (tmp_path / "test_eyes_begun.json").write_text(json.dumps({"cut": 3}))
        code, said = list_of_step_11(["S3"], monkeypatch, capsys)
        assert code == 2 and said.startswith("Step 11 does not start: arm X was cut")
        (tmp_path / "test_eyes_begun.json").unlink()
    assert not (tmp_path / freeze.STEP_11).exists()


def test_an_arm_whose_seeds_1_and_2_were_cut_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    (tmp_path / "QUEUE_ENDED").write_text("then\n")
    for late in ((), ("N",), ("H",), ARMS):
        words(tmp_path, late)
        assert "seeds 1 and 2 of arm Z" in (run_queue.arms_of_step_11(["S3"], 5)[1] or "")
        for row in ("S4", "S4-K"):
            assert run_queue.arms_of_step_11([row], 5)[1] is None
            assert "seeds 1 and 2 of arm N" in (run_queue.arms_of_step_11([row], 6)[1] or "")
            with pytest.raises(ValueError, match="seeds 1 and 2 of arm N were cut"):
                run_queue.plan_step_11([row, "S1"], 6)
        for row in ("S1", "S2", "S5"):
            assert run_queue.arms_of_step_11([row], 6)[1] is None
        (tmp_path / "test_eyes_begun.json").write_text(json.dumps({"cut": 6}))
        code, said = list_of_step_11(["S4"], monkeypatch, capsys)
        assert code == 2 and "seeds 1 and 2 of arm N were cut" in said
        code, said = list_of_step_11(["S5"], monkeypatch, capsys)
        assert code == 0 and "the second freeze" in said
        (tmp_path / "test_eyes_begun.json").unlink()
    assert not (tmp_path / freeze.STEP_11).exists()


def test_s2x_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    (tmp_path / "QUEUE_ENDED").write_text("then\n")
    for late in ((), ("X",), ("H",), ARMS):
        words(tmp_path, late)
        for rows in (["S2x"], ["S1", "S2x"], ["S2x", "S4"]):
            assert "calls no seeds 3 and 4" in (run_queue.arms_of_step_11(rows, 0)[1] or "")
            with pytest.raises(ValueError, match="calls no seeds 3 and 4"):
                run_queue.plan_step_11(rows)
            with pytest.raises(ValueError, match="calls no seeds 3 and 4"):
                run_queue.write_step_11(rows, 0)
            code, said = list_of_step_11(rows, monkeypatch, capsys)
            assert code == 2 and "['S2x'] has no pass and no fail" in said
    code, said = list_of_step_11(["S9"], monkeypatch, capsys)
    assert code == 2 and "a reading is one of" in said
    assert sorted(path.name for path in tmp_path.iterdir()) == [
        "QUEUE_ENDED",
        "trained_out.json",
    ]


def test_step_11_is_refused_before_the_first_freeze_has_ended_the_queue(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    for late in ((), ("H",), ARMS):
        words(tmp_path, late)
        for rows in (["S4"], ["S1", "S4"]):
            code, said = list_of_step_11(rows, monkeypatch, capsys)
            assert code == 2
            assert said == (
                "Step 11 does not start: the first freeze has not ended the queue "
                "(no QUEUE_ENDED).\n"
            )
    assert [path.name for path in tmp_path.iterdir()] == ["trained_out.json"]
    # once the queue has ended, the list of step 11 starts nothing and writes nothing
    (tmp_path / "QUEUE_ENDED").write_text("then\n")
    code, said = list_of_step_11(["S1", "S4"], monkeypatch, capsys)
    wanted = runs_the_reading_reads(["S1", "S4"], ARMS)
    assert code == 0 and len(wanted) == 6
    assert [line[9:] for line in said.splitlines()][:6] == [
        f"train {name}" for name in wanted
    ]
    assert sorted(path.name for path in tmp_path.iterdir()) == [
        "QUEUE_ENDED",
        "trained_out.json",
    ]


# ----------------------------------------------------------------------------
# the second freeze, and a second call
# ----------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("late", "rows"),
    [
        (("H",), ["S4"]),
        (("H",), ["S1", "S4"]),
        (("N",), ["S5", "S4-K"]),
        ((), ["S3"]),
        (ARMS, ["S2", "S5"]),
    ],
)
def test_the_second_freeze_gathers_the_runs_that_the_reading_reads(
    late: tuple[str, ...], rows: list[str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    runs = tmp_path / "runs"
    monkeypatch.setenv("EXP3D_RUNS", str(runs))
    monkeypatch.setenv("EXP3D_CACHE", str(tmp_path / "cache"))
    a_made_up_cache(tmp_path / "cache")
    words(runs, late)
    # the first freeze: the three seeds of every arm of the rows named, at the steps at
    # which the rows are read; the queue's own plan scores them
    three = sorted(
        {
            named(arm, seed, read_at_steps(row, late))
            for row in rows
            for arm in ROWS[row]
            for seed in (0, 1, 2)
        }
    )
    planned = [one["name"] for one in run_queue.plan(0)]
    assert all(f"test eyes {name}" in planned for name in three)
    answers: dict = {}
    for name in three:
        answers.update(a_made_up_run(runs, name))
    second_scorer(runs / "scores_second.json", answers, "test_answers_own")
    ended, lines = freeze.freeze(runs)
    assert ended, lines
    first = (runs / "freeze.json").read_bytes()
    # step 11 for the rows named, and the second freeze
    held = run_queue.write_step_11(rows, 0)
    wanted = runs_the_reading_reads(rows, late)
    assert held["runs"] == sorted(wanted) and held["readings"] == sorted(rows)
    assert not freeze.freeze_step_11(runs)[0]
    answers = {}
    for name in held["runs"]:
        answers.update(a_made_up_run(runs, name))
    second_scorer(runs / "scores_second_step_11.json", answers, "test_answers_own")
    ended, lines = freeze.freeze_step_11(runs)
    assert ended and (runs / "STEP_11_ENDED").exists(), lines
    gathered = json.loads((runs / "scores_step_11.json").read_text())
    assert sorted(gathered["runs"]) == sorted(wanted) and gathered["rules"] == {}
    frozen = json.loads((runs / "freeze_step_11.json").read_text())
    assert frozen["runs"] == held["runs"] and not frozen["runs_without_their_test_part"]
    assert sorted({name.split("/")[0] for name in frozen["files"]}) == held["runs"]
    # FORMAT.md, 2.7: a row has five seeds where every arm of the row has the runs of
    # seeds 3 and 4 at the steps the row is read at; seeds 0 to 2 stand in scores.json
    scored = set(json.loads((runs / "scores.json").read_text())["runs"])
    for row in rows:
        for arm in ROWS[row]:
            steps = read_at_steps(row, late)
            assert {named(arm, seed, steps) for seed in (0, 1, 2)} <= scored
            assert {named(arm, seed, steps) for seed in (3, 4)} <= set(gathered["runs"])
    # the first freeze is as it was; made again, it takes no run of step 11
    assert (runs / "freeze.json").read_bytes() == first
    taken = {name.split("/")[0] for name in freeze.digests_of(runs)}
    assert set(three) <= taken and not taken & set(held["runs"])
    # a run of step 11 without its test part: step 11 has not ended
    record = runs / held["runs"][0] / "record.json"
    kept = json.loads(record.read_text())
    record.write_text(
        json.dumps({name: part for name, part in kept.items() if name != "test"})
    )
    ended, lines = freeze.freeze_step_11(runs)
    assert not ended and f"without their test part: ['{held['runs'][0]}']" in "\n".join(lines)


def test_a_second_call_for_further_rows_does_what_it_did(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    words(tmp_path, ("H",))
    made_up.rules_held(tmp_path)
    # the first call, for S1, ran to its end
    first = run_queue.write_step_11(["S1"], 0)
    assert first["runs"] == ["H_s3_4000", "H_s4_4000", "R_s3_4000", "R_s4_4000"]
    answers: dict = {}
    for name in first["runs"]:
        answers.update(a_made_up_run(tmp_path, name))
    second_scorer(tmp_path / freeze.threshold_names(True)[0], answers, "answers_own")
    assert freeze.hold_on_the_threshold_fields(tmp_path, step_11=True)[0]
    second_scorer(tmp_path / "scores_second_step_11.json", answers, "test_answers_own")
    (tmp_path / "STEP_11_ENDED").write_text("then\n")
    assert all(one["done"] for one in run_queue.plan_step_11(["S1"]))
    # a second call for a row that reads the same runs adds the row and no run
    again = run_queue.write_step_11(["S2"], 0)
    assert again["readings"] == ["S1", "S2"] and again["runs"] == first["runs"]
    assert all(one["done"] for one in run_queue.plan_step_11(["S2"]))
    # a second call for S4: the row and the names of its runs are added to what stands,
    # and the plan is that of the rows named in the call
    held = run_queue.write_step_11(["S4"], 0)
    new = ["R_s3", "R_s4", "N_s3", "N_s4"]
    assert held["readings"] == ["S1", "S2", "S4"]
    assert held["runs"] == sorted(first["runs"] + new)
    assert [start["readings"] for start in held["starts"]] == [["S1"], ["S2"], ["S4"]]
    assert held["starts"][2]["runs"] == new
    jobs = run_queue.plan_step_11(["S4"])
    assert trainings(jobs) == new
    waiting = [one["name"] for one in jobs if not one["done"]]
    assert waiting == [
        f"{what} {name}" for what in ("train", "thresholds") for name in new
    ] + [f"test eyes {name}" for name in new]
    # once the new runs are trained and have their thresholds, the jobs that hold the
    # scorers against each other on the threshold fields of step 11 are not waiting:
    # their files stand from the first call. So the first job on the test eyes of a new
    # run is refused, and the queue stops there
    for name in new:
        a_made_up_run(tmp_path, name)
        record = json.loads((tmp_path / name / "record.json").read_text())
        del record["test"]
        (tmp_path / name / "record.json").write_text(json.dumps(record))
    jobs = run_queue.plan_step_11(["S4"])
    waiting = [one for one in jobs if not one["done"]]
    assert [one["name"] for one in waiting] == [f"test eyes {name}" for name in new]
    assert "the answers of R_s3 on its threshold field were not held against" in (
        run_queue.step_9_refusal(waiting[0], True) or ""
    )


def test_progress_counts_the_jobs_of_steps_1_to_10_and_no_run_of_step_11(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    runs = tmp_path / "runs"
    monkeypatch.setenv("EXP3D_RUNS", str(runs))
    monkeypatch.setattr(run_queue, "BUDGET", tmp_path / "no_budget.txt")
    ended_with_step_11(runs)
    of_step_11 = freeze.runs_of_step_11(runs)
    assert "R_s3" in of_step_11 and "R_s3_4000" in of_step_11
    planned = run_queue.plan(0)
    monkeypatch.setattr(sys, "argv", ["progress.py"])
    assert progress.main() == 0
    said = capsys.readouterr().out
    for kind in ("train", "threshold", "test"):
        of_kind = [one for one in planned if one["kind"] == kind]
        done = sum(one["done"] for one in of_kind)
        assert f"  {kind:9s} {done:3d} of {len(of_kind):3d} done" in said
    # no job of steps 1 to 10 is of a run of step 11, whatever its steps, and the second
    # scorer of the first freeze is handed no answers of one
    assert not [one["name"] for one in planned if one["name"].split()[-1] in of_step_11]
    command = next(one for one in planned if one["name"] == "the second scorer")["command"]
    handed = command[command.index("--answers") + 1 :]
    assert handed == [str(runs / "R_s0" / "test_answers_own")]


# ----------------------------------------------------------------------------
# nothing else changed: against the files of the harness as they stood
# ----------------------------------------------------------------------------
def digests_before() -> dict[str, str]:
    """The SHA-256 of every file of the harness as it stood before the mend, by name; a
    skip where this copy does not lie beside them."""
    if not DIGESTS_BEFORE.exists() or not AS_IT_STANDS.is_dir():
        pytest.skip("the files of the harness as they stood are not beside this copy")
    lines = DIGESTS_BEFORE.read_text().splitlines()
    return {name: digest for digest, name in (line.split("  ", 1) for line in lines)}


def test_only_the_queue_and_its_text_differ_from_the_harness_as_it_stood() -> None:
    before = digests_before()
    assert len(before) == 49
    for name, digest in before.items():
        assert places.sha256_of(AS_IT_STANDS / name) == digest, name
    differ = sorted(
        name
        for name, digest in before.items()
        if places.sha256_of(places.HARNESS / name) != digest
    )
    assert differ == CHANGED
    new = sorted(
        path.name
        for path in places.HARNESS.iterdir()
        if path.suffix in (".py", ".md", ".sh", ".json") and path.name not in before
    )
    assert new == [Path(__file__).name]


def printed(
    harness: Path, runs: Path, *arguments: str, pinned: bool = False
) -> tuple[int, bytes, bytes]:
    """What ``run_queue.py`` of a copy prints for a made-up runs folder, with ``--list``
    or ``--dry-run``: its exit code and the bytes of its two streams. With ``pinned`` the
    clock of the process reads one fixed time, which the first line of a dry run names."""
    assert "--list" in arguments or "--dry-run" in arguments
    env = dict(os.environ, EXP3D_RUNS=str(runs), EXP3D_CACHE=str(runs.parent / "no_cache"))
    env.update(OMP_NUM_THREADS="2", MKL_NUM_THREADS="2")
    script = ["-c", PINNED] if pinned else ["run_queue.py"]
    done = subprocess.run(
        [sys.executable, "-B", *script, *arguments],
        cwd=harness,
        env=env,
        capture_output=True,
        timeout=300,
    )
    return done.returncode, done.stdout, done.stderr


def under_way(runs: Path) -> None:
    """A queue under way, made up: trainings that are done with planted seconds a step,
    H not trained out, the record of the rules held against the scorers."""
    words(runs, ("H",))
    for name, seconds in (
        ("2D-V_s0", 0.07),
        ("R_s0", 0.4),
        ("R_s0_4000", 0.41),
        ("H_s0", 0.45),
    ):
        (runs / name).mkdir()
        record = {"arm": parts(name)[0], "finished": "then", "seconds_a_step_median": seconds}
        (runs / name / "record.json").write_text(json.dumps({**record, "threshold": {}}))
    made_up.rules_held(runs)


def ended_with_step_11(runs: Path) -> None:
    """A queue that has ended, made up, with step 11 under way for S1 and S4: the names
    of its runs as they are written down since the mend, some trained and read."""
    under_way(runs)
    (runs / "QUEUE_ENDED").write_text("then\n")
    names = runs_the_reading_reads(["S1", "S4"], ("H",))
    held = {"readings": ["S1", "S4"], "runs": sorted(names), "starts": []}
    (runs / freeze.STEP_11).write_text(json.dumps(held))
    for name in names[:5] + ["R_s0"]:
        a_made_up_run(runs, name)


def by_a_budget(runs: Path) -> None:
    """Two cuts taken by a budget of hours that stood at the first start, made up."""
    words(runs, ("N",))
    start = {"budget_stood": True, "budget_hours": 1e6, "queue_started_s": time.time()}
    (runs / run_queue.FIRST_START).write_text(json.dumps({**start, "written": "then"}))
    (runs / "cut.json").write_text(json.dumps({"cut": 2}))


# Six made-up files of the word "trained out", each under every cut; then other folders.
WORDS: dict[str, Callable[[Path], None]] = {
    "every arm trained out": lambda runs: words(runs),
    "H late": lambda runs: words(runs, ("H",)),
    "N late": lambda runs: words(runs, ("N",)),
    "R late": lambda runs: words(runs, ("R",)),
    "X and 2D-V late": lambda runs: words(runs, ("X", "2D-V")),
    "every arm late": lambda runs: words(runs, ARMS),
}
OTHERS: dict[str, tuple[Callable[[Path], None], int]] = {
    "no word yet": (lambda runs: runs.mkdir(), 0),
    "no word yet, four cuts": (lambda runs: runs.mkdir(), 4),
    "R0 late": (lambda runs: words(runs, ("R0",)), 0),
    "Z not checked, 2D-P late": (lambda runs: words(runs, ("2D-P",), Z="not checked"), 3),
    "under way": (under_way, 0),
    "ended, with step 11": (ended_with_step_11, 0),
    "ended, with step 11, five cuts": (ended_with_step_11, 5),
    "two cuts by a budget": (by_a_budget, 0),
}


def test_steps_1_to_10_print_the_same_bytes_as_the_harness_as_it_stood(
    tmp_path: Path,
) -> None:
    digests_before()
    cases = [(name, fill, cut) for name, fill in WORDS.items() for cut in range(7)]
    cases += [(name, fill, cut) for name, (fill, cut) in OTHERS.items()]
    assert len(cases) == 6 * 7 + 8
    seen = set()
    for number, (name, fill, cut) in enumerate(cases):
        runs = tmp_path / f"case_{number}" / "runs"
        runs.parent.mkdir()
        fill(runs)
        if cut:
            (runs / "test_eyes_begun.json").write_text(json.dumps({"cut": cut}))
        before = sorted(str(path) for path in runs.rglob("*"))
        for option in ("--list", "--dry-run"):
            pinned = option == "--dry-run"
            mended = printed(places.HARNESS, runs, option, pinned=pinned)
            as_it_stood = printed(AS_IT_STANDS, runs, option, pinned=pinned)
            assert mended == as_it_stood, (name, cut, option)
            assert mended[0] == 0 and mended[1] and not mended[2], (name, cut, option)
            seen.add(mended[1])
            if pinned:
                in_force = 2 if fill is by_a_budget else cut
                head = (
                    f"dry run of the queue, 1970-01-01T00:00:00Z; cuts in force: {in_force}"
                )
                assert mended[1].splitlines()[0] == head.encode(), (name, cut)
        # neither copy wrote anything into the runs folder
        assert sorted(str(path) for path in runs.rglob("*")) == before
    # the cases are not all one print: cuts and words change what is planned
    assert len(seen) > 40


def test_a_dry_run_by_its_plain_command_differs_in_the_reading_of_the_clock_alone(
    tmp_path: Path,
) -> None:
    digests_before()
    for cut in range(7):
        runs = tmp_path / f"cut_{cut}" / "runs"
        runs.parent.mkdir()
        words(runs, ("H", "N")[: cut % 3])
        if cut:
            (runs / "test_eyes_begun.json").write_text(json.dumps({"cut": cut}))
        mended = printed(places.HARNESS, runs, "--dry-run")
        as_it_stood = printed(AS_IT_STANDS, runs, "--dry-run")
        assert mended[0] == as_it_stood[0] == 0 and mended[2] == as_it_stood[2] == b""
        first, rest = mended[1].split(b"\n", 1)
        first_then, rest_then = as_it_stood[1].split(b"\n", 1)
        assert rest == rest_then
        assert len(THE_CLOCK.findall(first)) == 1 and b"1970" not in first
        assert THE_CLOCK.sub(b"", first) == THE_CLOCK.sub(b"", first_then)
        if cut not in (0, 6):
            continue
        # the same script with the clock held at one time: the same bytes but that time
        pinned = printed(places.HARNESS, runs, "--dry-run", pinned=True)
        assert pinned[0] == 0 and pinned[2] == b"" and pinned[1].split(b"\n", 1)[1] == rest
        assert THE_CLOCK.sub(b"", pinned[1].split(b"\n", 1)[0]) == THE_CLOCK.sub(b"", first)


def test_the_list_of_step_11_is_what_it_was_where_the_steps_were_those_of_the_row(
    tmp_path: Path,
) -> None:
    digests_before()
    cases: list[tuple[tuple[str, ...], list[str]]] = [((), [row]) for row in ROWS]
    cases += [((), list(ROWS)), (ARMS, list(ROWS)), (ARMS, ["S4"]), (("R",), list(ROWS))]
    cases += [(("H",), ["S1"]), (("H",), ["S4"]), (("N",), ["S5"]), (("H",), ["S1", "S4"])]
    differ = []
    for number, (late, rows) in enumerate(cases):
        runs = tmp_path / f"case_{number}" / "runs"
        runs.parent.mkdir()
        words(runs, late)
        (runs / "QUEUE_ENDED").write_text("then\n")
        mended = printed(places.HARNESS, runs, "--step-11", *rows, "--list")
        as_it_stood = printed(AS_IT_STANDS, runs, "--step-11", *rows, "--list")
        assert mended[0] == as_it_stood[0] == 0 and not mended[2] and not as_it_stood[2]
        listed = [line[9:] for line in mended[1].decode().splitlines()]
        wanted = runs_the_reading_reads(rows, late)
        assert listed[: len(wanted)] == [f"train {name}" for name in wanted]
        was = runs_as_step_11_was_built(rows, late)
        then = [line[9:] for line in as_it_stood[1].decode().splitlines()]
        assert then[: len(was)] == [f"train {name}" for name in was]
        assert (mended == as_it_stood) == (wanted == was), (late, rows)
        if mended != as_it_stood:
            differ.append((late, rows))
    # the faulty cases, and no other: an arm of the row was trained again for another row
    assert differ == [(("H",), ["S4"]), (("N",), ["S5"]), (("H",), ["S1", "S4"])]
