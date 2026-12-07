"""Tests of what amendments A21 to A23 of the coordinator ask of the harness.

A21, point 1: the numbers by which the search of the rules chose are held against both
scorers on the threshold eye by a job of the queue, and no job on the test eyes starts
without its file or while it says that they differ. A22, point 2, and A23, point 2: the
file that fixes the reading names every file of both makings and of the made-up records;
the queue, the freeze and the command that prints hold each against its SHA-256; that
command refuses before it runs a making, runs both itself and takes no result by hand.
A22, point 3: the start of the queue and the freeze hold the bytes of the cache against
the cache's own list.

No test eye is read and no score of a method is made: the volumes are planted, and the
records, the makings and the caches are made up.
"""

from __future__ import annotations

import ast
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pytest

import data
import freeze
import gate
import made_up
import places
import print_scores
import progress
import rules
import run_queue
import scores
import scores_second
from test_addendum_2 import threshold_runs
from test_freeze import SECRET, made_up_runs
from test_scores import random_field

SHAPE = (16, 28, 28)
TEST_JOB = {"name": "test eyes R_s0", "kind": "test", "arm": "R", "seed": 0, "steps": 2000}
TEST_JOB_OF_H = {**TEST_JOB, "name": "test eyes H_s0", "arm": "H"}
RULES_JOB = {"name": "rules: the test eyes", "kind": "test"}


def the_job() -> Any:
    """The script of amendment A21 as a module."""
    import rules_against_the_scorers

    return rules_against_the_scorers


# ----------------------------------------------------------------------------
# A21, point 1: the search of the rules against both scorers on the threshold eye
# ----------------------------------------------------------------------------
def second_scorer_on(
    truth: dict[str, np.ndarray],
    change: Callable[[dict[str, Any]], None] | None = None,
    shown: str = freeze.MADE_BY_ITSELF,
) -> Callable[[Path, Path], tuple[int, str]]:
    """What stands in for the process of the second scorer on a planted field: the
    second scorer's own code on the files of packed bits, with the planted truth."""

    def run(work: Path, out: Path) -> tuple[int, str]:
        derived = scores_second.derive(
            truth["klass"], truth["calibre_um"], truth["both"], truth["shown"]
        )
        answers = {
            str(directory): {
                path.stem: scores_second.score(scores_second.read_answer(path), derived)
                for path in sorted(directory.glob("*.npz"))
            }
            for directory in sorted(path for path in work.iterdir() if path.is_dir())
        }
        if change is not None:
            change(answers)
        out.write_text(json.dumps({"shown": {"6006": shown}, "answers": answers}))
        return 0, ""

    return run


def capillaries_only() -> dict[str, np.ndarray]:
    """A planted field without a thick vessel: no voxel lies under another vessel, so
    U has no number in any volume."""
    rng = np.random.default_rng([9, 7])
    klass = np.where(rng.random(SHAPE) < 0.04, 3, 0).astype(np.uint8)
    none, lumen = np.zeros(SHAPE, dtype=bool), (klass > 0).any(axis=0)
    return {
        "klass": klass,
        "calibre_um": np.where(klass > 0, 6.0, 0.0).astype(np.float32),
        "shown": ~none,
        "both": none,
        "tail": rng.random(SHAPE) < 0.4,
        "under": none,
        "k": np.zeros(SHAPE, dtype=np.uint8),
        "k2": np.zeros(SHAPE[1:], dtype=np.uint8),
        "label_lumen": lumen,
        "label_large": np.zeros(SHAPE[1:], dtype=bool),
        "label_capillary": lumen,
    }


def planted_search(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    truth: dict[str, np.ndarray] | None = None,
) -> tuple[Path, dict[str, np.ndarray]]:
    """The search of rules 1 and 5 on two planted volumes of one planted field, as the
    queue's first job leaves it in a runs directory of the test; the loader hands the
    planted arrays out for eye 6006 in the held family and for nothing else. The field
    is one whose four numbers of the search lie strictly between 0 and 1."""
    runs = tmp_path / "runs"
    runs.mkdir()
    monkeypatch.setenv("EXP3D_RUNS", str(runs))
    truth = random_field(5, SHAPE) if truth is None else truth
    volumes = {}
    for q in (0, 1):
        rng = np.random.default_rng([5, 11, q])
        signal = 90.0 * (truth["klass"] > 0) + 40.0 * rng.random(SHAPE)
        volumes[q] = np.clip(np.round(signal + 30.0 * rng.random(SHAPE) ** 3), 0, 255)

    def truth_of(field: int, purpose: str) -> dict[str, np.ndarray]:
        assert (field, purpose) == (places.EYE_THRESHOLD, "threshold")
        return truth

    def volume_of(field: int, family: str, q: int, purpose: str) -> dict[str, Any]:
        assert (field, family, purpose) == (places.EYE_THRESHOLD, "held", "threshold")
        return {"volume": volumes[q].astype(np.uint8), "tail": truth["tail"]}

    monkeypatch.setattr(data, "truth", truth_of)
    monkeypatch.setattr(data, "volume", volume_of)
    monkeypatch.setattr(scores_second, "SHAPE", SHAPE)
    rules.run_search((0, 1), (1, 5))
    monkeypatch.setattr(the_job(), "run_second_scorer", second_scorer_on(truth))
    return runs, truth


def record_of(runs: Path) -> dict[str, Any]:
    return json.loads((runs / "rules" / "rules.json").read_text())


def scorers_agreed_on_the_threshold_fields(runs: Path, arm: str = "R") -> None:
    """Made-up answers of an arm on its threshold field on which the two scorers agree."""
    (runs / freeze.THRESHOLD_SECOND).write_text(json.dumps(threshold_runs(runs, (arm,))))
    assert freeze.hold_on_the_threshold_fields(runs)[0]


def test_the_search_and_the_two_scorers_agree_on_planted_volumes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    job = the_job()
    runs, _ = planted_search(tmp_path, monkeypatch)
    agree, lines = job.hold(runs)
    said = job.verdict(runs)
    assert agree and said["agree"] and said["verdict"] == "agree" and "why" not in said
    assert said["field"] == 6006 and said["family"] == "held"
    assert said["rules"] == ["rule1", "rule5"] and said["scans"] == [0, 1]
    # two rules with four numbers each: 8 means of the search, and 16 numbers scan by
    # scan for the search made again and for the second scorer
    held = said["held"]
    assert held[job.SEARCH]["numbers_compared"] == 8
    assert held[job.SEARCH_AGAIN]["numbers_compared"] == 16
    assert held[job.SCORERS]["numbers_compared"] == 16
    assert said["numbers_compared"] == 40 and said["largest_difference"] < 1e-12
    assert said["numbers_apart"] == [] and said["numbers_that_are_no_number_by_both"] == 0
    assert said["second_scorer_made_what_the_scan_could_show_itself"] is True
    assert "they agree" in lines[0] and "40 numbers compared" in lines[0]
    assert len(lines) == 4
    # the marks went with the folder of the job, and neither the file nor what is
    # printed holds a value of a score: not a number of the search, as it stands or
    # rounded
    assert not (runs / job.WORK).exists()
    text = (runs / job.FILE).read_text() + "\n".join(lines)
    record = record_of(runs)
    for rule in said["rules"]:
        for name in job.NUMBERS:
            value = record["rules"][rule][name]["mean_score_in_the_search"]
            assert 0.0 < value < 1.0
            assert repr(value) not in text and f"{value:.4f}" not in text
    # the file is of the record as it stands, and stays so when the rules' job on the
    # test eyes has added its part to the record
    assert job.refusal(runs) is None
    assert said["search_sha256"] == job.digest_of_the_search(record)
    record["test"] = {"sealed_until_the_queue_has_ended": True, "main": {}}
    (runs / "rules" / "rules.json").write_text(json.dumps(record))
    assert job.refusal(runs) is None


def test_a_score_that_is_no_number_counts_as_the_search_counts_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # addendum 2, 1.4: a score that is no number counts as 0 in the mean of a search.
    # Without a thick vessel U has no number: the search wrote 0, the mean of the first
    # scorer's numbers counts each as 0, and scan by scan both sides have no number
    job = the_job()
    runs, truth = planted_search(tmp_path, monkeypatch, capillaries_only())
    record = record_of(runs)
    for rule in ("rule1", "rule5"):
        assert record["rules"][rule]["U.all"]["mean_score_in_the_search"] == 0.0
        assert 0.0 < record["rules"][rule]["L.all"]["mean_score_in_the_search"] < 1.0
    agree, _ = job.hold(runs)
    said = job.verdict(runs)
    assert agree and said["numbers_compared"] == 40 and said["numbers_apart"] == []
    # U.all and U.capillary of two rules on two scans, in two of the three comparisons
    assert said["numbers_that_are_no_number_by_both"] == 16

    # a second scorer that has a number where the first has none
    def a_number(answers: dict[str, Any]) -> None:
        of_choice = next(v for name, v in answers.items() if name.endswith("rule1_U.all"))
        of_choice["held_field6006_q0"]["U.all"] = 0.0

    monkeypatch.setattr(job, "run_second_scorer", second_scorer_on(truth, a_number))
    assert not job.hold(runs)[0]
    assert job.verdict(runs)["numbers_apart"] == [
        {
            "held": job.SCORERS,
            "rule": "rule1",
            "scan": 0,
            "number": "U.all",
            "difference": job.NO_NUMBER,
        }
    ]


def test_the_numbers_of_the_job_are_those_of_the_search_and_of_the_freeze() -> None:
    job = the_job()
    assert job.NUMBERS == rules.NUMBERS and job.AGREE == freeze.AGREE == 1e-6
    assert job.MADE_BY_ITSELF == freeze.MADE_BY_ITSELF
    assert {f"{score}.{row}" for score in "LU" for row in ("all", "capillary")} == set(
        job.NUMBERS
    ) and set(job.NUMBERS) <= set(scores.READ_BY_A_TEST)


def test_a_number_of_the_search_that_moved_by_2e_6_stops_the_test_eyes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    job = the_job()
    runs, _ = planted_search(tmp_path, monkeypatch)
    scorers_agreed_on_the_threshold_fields(runs)
    record = record_of(runs)
    was = record["rules"]["rule5"]["U.capillary"]["mean_score_in_the_search"]
    # half of the bound: the three still agree
    record["rules"]["rule5"]["U.capillary"]["mean_score_in_the_search"] = was + 5e-7
    (runs / "rules" / "rules.json").write_text(json.dumps(record))
    assert job.hold(runs)[0] and run_queue.step_9_refusal(RULES_JOB) is None
    # twice the bound: they differ, in that rule, in that number, in the mean of the
    # scans, and nowhere else
    record["rules"]["rule5"]["U.capillary"]["mean_score_in_the_search"] = was + 2e-6
    (runs / "rules" / "rules.json").write_text(json.dumps(record))
    agree, lines = job.hold(runs)
    said = job.verdict(runs)
    assert not agree and not said["agree"] and said["verdict"] == "differ"
    assert len(said["numbers_apart"]) == 1
    apart = said["numbers_apart"][0]
    assert apart["held"] == job.SEARCH and apart["rule"] == "rule5"
    assert apart["scan"] == "the mean over the scans 0, 1"
    assert apart["number"] == "U.capillary"
    assert apart["difference"] == pytest.approx(2e-6, rel=1e-6)
    assert set(apart) == {"held", "rule", "scan", "number", "difference"}
    text = "\n".join(lines)
    assert "THEY DO NOT AGREE (differ)" in lines[0] and "THE TEST EYES ARE NOT READ" in text
    assert (
        "the search against the first scorer: rule5, the mean over the scans 0, 1, "
        "U.capillary: differs by 2e-06"
    ) in text
    assert repr(was) not in text + (runs / job.FILE).read_text()
    # the queue refuses every job on the test eyes, with a sentence that names the
    # amendment and the section
    for one in (RULES_JOB, TEST_JOB):
        refused = run_queue.step_9_refusal(one) or ""
        assert "differ on the threshold eye" in refused
        assert "amendment A21" in refused and "addendum 2, section 2" in refused
    plan = {one["name"]: one for one in run_queue.plan(0, assume_trained_out=True)}
    assert not plan[job.JOB]["done"]


def test_a_number_of_the_second_scorer_that_moved_is_named_with_its_scan(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    job = the_job()
    runs, truth = planted_search(tmp_path, monkeypatch)

    def move(answers: dict[str, Any]) -> None:
        of_choice = next(v for name, v in answers.items() if name.endswith("rule1_L.all"))
        of_choice["held_field6006_q1"]["L.all"] += 2e-6

    monkeypatch.setattr(job, "run_second_scorer", second_scorer_on(truth, move))
    agree, lines = job.hold(runs)
    said = job.verdict(runs)
    assert not agree and said["verdict"] == "differ"
    assert [
        (one["held"], one["rule"], one["scan"], one["number"])
        for one in said["numbers_apart"]
    ] == [(job.SCORERS, "rule1", 1, "L.all")]
    assert said["numbers_apart"][0]["difference"] == pytest.approx(2e-6, rel=1e-6)
    assert (
        "the first scorer against the second: rule1, scan 1, L.all: differs by 2e-06"
        in "\n".join(lines)
    )
    assert "differ on the threshold eye" in (job.refusal(runs) or "")

    # a number that the second scorer does not give at all
    def drop(answers: dict[str, Any]) -> None:
        of_choice = next(v for name, v in answers.items() if name.endswith("rule5_U.all"))
        del of_choice["held_field6006_q0"]["U.all"]

    monkeypatch.setattr(job, "run_second_scorer", second_scorer_on(truth, drop))
    agree, lines = job.hold(runs)
    assert not agree
    assert job.verdict(runs)["numbers_apart"] == [
        {
            "held": job.SCORERS,
            "rule": "rule5",
            "scan": 0,
            "number": "U.all",
            "difference": job.NO_NUMBER,
        }
    ]
    assert "rule5, scan 0, U.all: differs by one gives no number" in "\n".join(lines)
    # a second scorer that read the mask of 3.3 from the truth file
    monkeypatch.setattr(
        job, "run_second_scorer", second_scorer_on(truth, None, "read from the truth file")
    )
    agree, lines = job.hold(runs)
    assert not agree and job.verdict(runs)["numbers_apart"] == []
    assert "did not make 'the scan could show' itself" in "\n".join(lines)
    # a second scorer that ends with an error gives no verdict
    monkeypatch.setattr(job, "run_second_scorer", lambda work, out: (3, "made-up error"))
    agree, lines = job.hold(runs)
    said = job.verdict(runs)
    assert not agree and said["verdict"] == "not held"
    assert said["why"] == "the second scorer gave no file (exit 3)"
    assert "were not held against the two scorers" in (job.refusal(runs) or "")


def test_a_rule_that_one_side_does_not_have_is_a_difference(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    job = the_job()
    runs, truth = planted_search(tmp_path, monkeypatch)

    # the second scorer has nothing of rule 5
    def without_rule_5(answers: dict[str, Any]) -> None:
        for name in [name for name in answers if "rule5_" in name]:
            del answers[name]

    monkeypatch.setattr(job, "run_second_scorer", second_scorer_on(truth, without_rule_5))
    agree, lines = job.hold(runs)
    apart = job.verdict(runs)["numbers_apart"]
    assert not agree and len(apart) == 8
    assert {(one["held"], one["rule"], one["difference"]) for one in apart} == {
        (job.SCORERS, "rule5", job.NO_NUMBER)
    }
    assert {(one["scan"], one["number"]) for one in apart} == {
        (q, name) for q in (0, 1) for name in job.NUMBERS
    }
    assert "rule5, scan 1, U.capillary: differs by one gives no number" in "\n".join(lines)

    # the second scorer has a rule that the record of the search has not
    def with_rule_7(answers: dict[str, Any]) -> None:
        name = next(name for name in answers if name.endswith("rule1_L.all"))
        answers[name.replace("rule1_L.all", "rule7_L.all")] = answers[name]

    monkeypatch.setattr(job, "run_second_scorer", second_scorer_on(truth, with_rule_7))
    agree, lines = job.hold(runs)
    said = job.verdict(runs)
    assert not agree and said["numbers_apart"] == []
    assert said["choices_that_the_second_scorer_alone_scored"] == ["rule7_L.all"]
    assert "the second scorer alone scored rule7_L.all" in "\n".join(lines)
    # the record lacks a number of a rule: nothing was chosen, so nothing is scored
    monkeypatch.setattr(job, "run_second_scorer", second_scorer_on(truth))
    record = record_of(runs)
    del record["rules"]["rule1"]["U.all"]
    (runs / "rules" / "rules.json").write_text(json.dumps(record))
    agree, _ = job.hold(runs)
    apart = job.verdict(runs)["numbers_apart"]
    assert not agree and {(one["rule"], one["number"]) for one in apart} == {
        ("rule1", "U.all")
    }
    assert {one["difference"] for one in apart} == {job.NO_NUMBER}
    assert {one["held"] for one in apart} == {job.SEARCH, job.SEARCH_AGAIN, job.SCORERS}


def test_the_job_reads_the_threshold_eye_and_nothing_else(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    job = the_job()
    runs = tmp_path / "runs"
    runs.mkdir()
    opened = []
    monkeypatch.setattr(data, "truth", lambda *asked: opened.append(asked))
    monkeypatch.setattr(job, "run_second_scorer", lambda *asked: opened.append(asked))
    # no record of the rules: nothing is held and nothing is opened
    agree, lines = job.hold(runs)
    assert not agree and job.verdict(runs)["verdict"] == "not held"
    assert "is missing" in job.verdict(runs)["why"] and "is missing" in "\n".join(lines)
    # a record that names a test eye, or another family than the test family
    for field, family in ((6007, "held"), (6008, "held"), (6006, "random")):
        record = made_up.record_of_the_rules(runs)
        record.update(field=field, family=family)
        (runs / "rules" / "rules.json").write_text(json.dumps(record))
        agree, _ = job.hold(runs)
        assert not agree and "not of the threshold eye" in job.verdict(runs)["why"]
        assert "were not held against the two scorers" in (job.refusal(runs) or "")
    assert opened == []
    # by its text: the job and its second scorer hold their processes to the role that
    # is refused every file of a test eye, and name neither the role nor the purpose
    # of the scoring code
    tree = ast.parse((places.HARNESS / "rules_against_the_scorers.py").read_text())
    assert sorted(gate.calls_with(tree, "train")) == ["main", "second_scorer"]
    assert gate.calls_with(tree, "score") == []
    assert sorted(gate.calls_with(tree, "threshold")) == ["marks_and_first_scores"]
    assert gate.step_test_eyes_in_the_text()["passes"]
    # the process of the second scorer loads nothing of the first: the script imports
    # the harness's scorer, the rules and the loader inside the one function that the
    # job's own process runs
    at_the_top = {
        name.name for node in tree.body if isinstance(node, ast.Import) for name in node.names
    }
    assert "places" in at_the_top and not at_the_top & {"scores", "rules", "data", "freeze"}


def test_the_job_on_the_held_scan_of_eye_6006_with_the_second_scorer_in_its_own_process(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # the whole job on a made volume of the threshold eye (a simulated prototype eye;
    # held scan 0, instrument seed 600600), rule 1: the second scorer runs as the job
    # starts it, with the instrument's cells, held to the role that reads no test eye
    pytest.importorskip("vivarium_eye_vessels.octa", reason="needs the instrument's Python")
    scan = places.volume_path(places.EYE_THRESHOLD, places.TEST_FAMILY, 0)
    if not scan.exists() or not places.truth_path(places.EYE_THRESHOLD).exists():
        pytest.skip("the held scan 0 of eye 6006 is not in the cache")
    job = the_job()
    runs = tmp_path / "runs"
    monkeypatch.setenv("EXP3D_RUNS", str(runs))
    monkeypatch.setenv("EXP3D_OPENED", str(tmp_path / "opened.json"))
    rules.run_search((0,), (1,))
    agree, lines = job.hold(runs)
    said = job.verdict(runs)
    assert agree and said["verdict"] == "agree", lines
    assert said["rules"] == ["rule1"] and said["scans"] == [0]
    assert said["numbers_compared"] == 12 and said["largest_difference"] <= 1e-9
    assert said["second_scorer_made_what_the_scan_could_show_itself"] is True
    assert all(said["masks_of_the_second_scorer_agree_with_the_truth_file"].values())
    assert not (runs / job.WORK).exists() and job.refusal(runs) is None
    # what the second scorer's process opened: of the cache the truth of eye 6006 alone
    noted = json.loads((tmp_path / "opened_second_scorer.json").read_text())
    assert noted["role"] == "train"
    cache = str(places.cache_root()) + "/"
    of_the_cache = [name[len(cache) :] for name in noted["opened"] if name.startswith(cache)]
    assert of_the_cache == ["truth/field6006.npz"]
    assert not [name for name in noted["opened"] if places.refusal(name, "train")]


def test_the_queue_plans_the_job_before_the_test_eyes_and_asks_for_its_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    job = the_job()
    runs = tmp_path / "runs"
    runs.mkdir()
    monkeypatch.setenv("EXP3D_RUNS", str(runs))
    monkeypatch.setattr(run_queue, "BUDGET", tmp_path / "budget.txt")
    jobs = run_queue.plan(0, assume_trained_out=True)
    names = [one["name"] for one in jobs]
    kinds = [one["kind"] for one in jobs]
    at = names.index(job.JOB)
    assert kinds[at] == "rules_compare" and kinds.count("rules_compare") == 1
    assert names.index("rules: search on eye 6006") < at
    assert names.index("the two scorers on the threshold fields") == at - 1
    assert at + 1 == min(i for i, kind in enumerate(kinds) if kind == "test")
    assert names[at + 1] == "rules: the test eyes"
    # the Python of the search and of the rules' job on the test eyes; nice 15
    assert jobs[at]["command"] == run_queue.TORCH + ["rules_against_the_scorers.py"]
    assert jobs[at]["command"][:2] == jobs[names.index("rules: the test eyes")]["command"][:2]
    assert jobs[at]["nice"] == 15 and jobs[at]["python"] == "torch" and not jobs[at]["done"]
    # step 11 scores no rule again and has no such job
    assert job.JOB not in [one["name"] for one in run_queue.plan_step_11(["S1"])]

    # the queue's refusal before the first job on the test eyes
    scorers_agreed_on_the_threshold_fields(runs)
    for one in (RULES_JOB, TEST_JOB):
        refused = run_queue.step_9_refusal(one) or ""
        assert "rules_against_the_scorers.json is missing" in refused
        assert "amendment A21" in refused and "addendum 2, section 2" in refused
    # a job that broke off left its first word: not held
    began = {"agree": False, "why": "the job began and did not come to its end"}
    (runs / job.FILE).write_text(json.dumps(began))
    refused = run_queue.step_9_refusal(RULES_JOB) or ""
    assert "were not held" in refused and "did not come to its end" in refused
    assert "amendment A21" in refused
    # the file says that the three agree, of the record of the rules as it stands
    made_up.rules_held(runs)
    assert run_queue.step_9_refusal(RULES_JOB) is None
    assert run_queue.step_9_refusal(TEST_JOB) is None
    assert run_queue.plan(0, assume_trained_out=True)[at]["done"]
    # the numbers of a rule were set again: the file is of another record
    record = record_of(runs)
    record["rules"]["rule1"]["L.all"]["numbers"]["level"] = 4
    (runs / "rules" / "rules.json").write_text(json.dumps(record))
    refused = run_queue.step_9_refusal(TEST_JOB) or ""
    assert "is not the one whose numbers were held" in refused and "amendment A21" in refused
    assert not run_queue.plan(0, assume_trained_out=True)[at]["done"]

    # the list (once the word 'trained out' is written), the dry run and the count
    words = {"at_2000": {arm: {"word": "trained out"} for arm in places.ARMS}}
    (runs / "trained_out.json").write_text(json.dumps(words))
    capsys.readouterr()
    monkeypatch.setattr(sys, "argv", ["run_queue.py", "--list"])
    assert run_queue.main() == 0
    listed = capsys.readouterr().out.splitlines()
    row = next(i for i, line in enumerate(listed) if line.endswith(job.JOB))
    assert listed[row - 1].endswith("the two scorers on the threshold fields")
    assert listed[row + 1].endswith("rules: the test eyes")
    monkeypatch.setattr(sys, "argv", ["run_queue.py", "--dry-run"])
    assert run_queue.main() == 0
    printed = capsys.readouterr().out
    assert f"{job.JOB}: the held scans of eye 6006" in printed and "88 jobs" in printed
    monkeypatch.setattr(sys, "argv", ["progress.py"])
    assert progress.main() == 0
    printed = capsys.readouterr().out
    assert "rules_compare   0 of   1 done" in printed
    assert "compare     1 of   1 done" in printed
    (runs / job.FILE).write_text(json.dumps({"agree": False, "numbers_apart": []}))
    assert progress.main() == 0
    assert "not known to agree on eye 6006" in capsys.readouterr().out


def test_the_queue_stops_at_the_job_while_the_search_and_the_scorers_differ(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    job = the_job()
    runs = tmp_path / "runs"
    monkeypatch.setenv("EXP3D_RUNS", str(runs))
    monkeypatch.setattr(run_queue, "BUDGET", tmp_path / "budget.txt")
    held = run_queue.job(job.JOB, "rules_compare", ["false"], False, 15)
    test_job = run_queue.job("rules: the test eyes", "test", ["true"], False, 15)
    monkeypatch.setattr(run_queue, "plan", lambda cut: [held, test_job])
    started = []

    def run(one: dict, trial: bool = False) -> int:
        started.append(one["name"])
        return 1

    monkeypatch.setattr(run_queue, "run_job", run)
    monkeypatch.setattr(sys, "argv", ["run_queue.py", "--trial"])
    # the job fails while they differ: the queue ends there and starts nothing after it
    assert run_queue.main() == 1
    assert started == [job.JOB] and not (runs / "test_eyes_begun.json").exists()
    log = (runs / "queue.log").read_text()
    assert "are NOT known to agree on eye 6006" in log and "amendment A21" in log
    # and where the job is called done by hand, the first job on the test eyes is
    # refused for the missing file all the same
    held["done"] = True
    scorers_agreed_on_the_threshold_fields(runs)
    assert run_queue.main() == 5
    assert started == [job.JOB] and not (runs / "test_eyes_begun.json").exists()
    assert "amendment A21" in capsys.readouterr().out
    assert "queue stopped before 'rules: the test eyes'" in (runs / "queue.log").read_text()


def test_the_freeze_takes_the_digest_of_the_jobs_file_as_of_the_scorers_comparison(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    job = the_job()
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    made_up_runs(tmp_path)
    made_up.rules_held(tmp_path)
    (tmp_path / freeze.THRESHOLD_VERDICT).write_text(json.dumps({"agree": True}))
    assert freeze.freeze(tmp_path)[0]
    files = json.loads((tmp_path / "freeze.json").read_text())["files"]
    for name in (freeze.THRESHOLD_VERDICT, job.FILE, "rules/rules.json"):
        assert files[name] == places.sha256_of(tmp_path / name), name


# ----------------------------------------------------------------------------
# A22, point 2: the file that fixes the reading names its files
# ----------------------------------------------------------------------------
def own_reading(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    """A made-up reading below a folder of the test: the file and its folder."""
    root = tmp_path / "exp"
    root.mkdir()
    path = made_up.reading(root)
    monkeypatch.setattr(places, "READING", path)
    monkeypatch.setattr(places, "READING_ROOT", root)
    return path, root


def test_the_form_of_the_file_that_fixes_the_reading(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path, root = own_reading(tmp_path, monkeypatch)
    one, two = made_up.MAKINGS
    files = one, two, made_up.RECORDS
    of = {name: made_up.digest_line(root, name) for name in files}
    # a file of the right form: every file with its SHA-256, two spaces and its path;
    # the two lines of the makings; comments and empty lines say nothing
    assert places.reading_refusal() is None
    named = places.reading_names()
    assert list(named["files"]) == list(files) and named["faults"] == []
    assert named["makings"] == {1: one, 2: two}
    assert named["files"][one] == places.sha256_of(root / one)
    assert places.reading_file(one) == (root / one).resolve()
    # in another order, with capital digits, comments and an empty line
    path.write_text(
        "# written 2026-12-05T12:00:00Z\n\n"
        + f"making 2: {two}\n"
        + "".join(
            f"{places.sha256_of(root / name).upper()}  {name}\n" for name in reversed(files)
        )
        + f"making 1: {one}\n# the end\n"
    )
    assert places.reading_refusal() is None
    assert places.reading_names()["files"][one] == places.sha256_of(root / one)

    def refused(text: str) -> str:
        path.write_text(text)
        return places.reading_refusal() or ""

    both = made_up.lines_of_the_makings()
    whole = "".join(of.values())
    # without the line of the second making, or of the first
    assert "has no line 'making 2: <path>'" in refused(whole + f"making 1: {one}\n")
    assert "has no line 'making 1: <path>'" in refused(whole + f"making 2: {two}\n")
    # a making that is named twice, or that has no SHA-256 of its own
    assert "names making 1 a second time" in refused(whole + both + f"making 1: {two}\n")
    said = refused(of[one] + of[made_up.RECORDS] + both)
    assert f"names {two} as making 2 and gives no SHA-256 for it" in said
    # one file as both makings, by its path or by its bytes
    said = refused(whole + f"making 1: {one}\nmaking 2: {one}\n")
    assert "names one file as both makings" in said
    (root / "copy.py").write_text((root / one).read_text())
    copied = whole + made_up.digest_line(root, "copy.py")
    assert "names one file as both makings" in refused(
        copied + f"making 1: {one}\nmaking 2: copy.py\n"
    )
    # no file beside the two that are run
    assert "names no file beside the two that are run" in refused(of[one] + of[two] + both)
    # a line that is none of the three: one space, a digest alone, a word
    for line in (of[one].replace("  ", " "), "a" * 64 + "\n", "making 3: x.py\n", " # x\n"):
        said = refused(whole.replace(of[one], "") + line + of[one] + both)
        assert "is not of its form: line 3 is neither a comment" in said, line
        assert "amendment A22, point 2" in said
    assert "names reading_1/making.py a second time" in refused(whole + of[one] + both)
    # a path that is not one below the folder of the experiment
    outside = tmp_path / "outside.py"
    outside.write_text("# outside\n")
    for name in (str(outside), "../outside.py", "reading_1/../../outside.py"):
        line = f"{places.sha256_of(outside)}  {name}\n"
        assert "is no path below three_d/exp1" in refused(whole + line + both), name
        assert places.reading_file(name) is None
    assert refused(whole + both) == ""


def test_a_named_file_that_changed_or_went_is_refused_by_queue_freeze_and_print(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    runs = tmp_path / "runs"
    runs.mkdir()
    monkeypatch.setenv("EXP3D_RUNS", str(runs))
    monkeypatch.setattr(sys, "argv", ["print_scores.py"])
    _, root = own_reading(tmp_path, monkeypatch)
    made_up_runs(runs)
    made_up.rules_held(runs)
    scorers_agreed_on_the_threshold_fields(runs, "H")
    assert run_queue.step_9_refusal(RULES_JOB) is None
    assert run_queue.step_9_refusal(TEST_JOB_OF_H) is None
    assert freeze.freeze(runs)[0]
    frozen = (runs / "freeze.json").read_bytes()
    for name in (made_up.MAKINGS[1], made_up.RECORDS):
        kept = (root / name).read_bytes()
        # one byte more in a file that the reading's file names
        (root / name).write_bytes(kept + b"\n")
        said = f"with another SHA-256 than it names: {name}"
        assert said in (run_queue.step_9_refusal(RULES_JOB) or "")
        assert said in (run_queue.step_9_refusal(TEST_JOB_OF_H) or "")
        assert said in (freeze.reading_of(runs)["refused_because"] or "")
        capsys.readouterr()
        assert print_scores.main() == 2
        printed = capsys.readouterr().out
        assert said in printed and "The reading of the scores is not fixed" in printed
        assert "0.1235" not in printed and str(SECRET) not in printed
        # the file is missing
        (root / name).unlink()
        said = f"missing: {name}"
        assert said in (run_queue.step_9_refusal(TEST_JOB_OF_H) or "")
        assert print_scores.main() == 2
        assert said in capsys.readouterr().out
        # a freeze made now does not end the queue, and says which file
        ended, lines = freeze.freeze(runs)
        assert not ended and not (runs / "QUEUE_ENDED").exists()
        assert said in "\n".join(lines)
        (root / name).write_bytes(kept)
        (runs / "freeze.json").write_bytes(frozen)
        (runs / "QUEUE_ENDED").write_text("then\n")
        assert run_queue.step_9_refusal(TEST_JOB_OF_H) is None
    # no making was run in all of this (amendment A23, point 2)
    assert not (runs / print_scores.MAKINGS_FOLDER).exists()
    assert print_scores.main() == 0
    assert (runs / print_scores.MAKINGS_FOLDER / "making_2.json").exists()


def test_the_command_that_prints_refuses_before_it_runs_a_making(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    monkeypatch.setattr(sys, "argv", ["print_scores.py"])
    ran = []
    monkeypatch.setattr(print_scores, "run_making", lambda *asked: ran.append(asked))
    made_up_runs(tmp_path)
    # the queue has not ended
    assert print_scores.main() == 2
    assert "The queue has not ended" in capsys.readouterr().out
    # the freeze does not say that the two scorers agree
    assert freeze.freeze(tmp_path)[0]
    frozen = json.loads((tmp_path / "freeze.json").read_text())
    frozen["two_scorers"]["agree"] = False
    kept = (tmp_path / "freeze.json").read_text()
    (tmp_path / "freeze.json").write_text(json.dumps(frozen))
    assert print_scores.main() == 2
    assert "The two scorers are not known to agree" in capsys.readouterr().out
    (tmp_path / "freeze.json").write_text(kept)
    # a file that the reading's file names has another digest, or is missing
    making = places.reading_file(made_up.MAKINGS[0])
    source = making.read_text()
    making.write_text(source + "# changed after the reading was fixed\n")
    assert print_scores.main() == 2
    assert "with another SHA-256 than it names" in capsys.readouterr().out
    making.unlink()
    assert print_scores.main() == 2
    assert f"missing: {made_up.MAKINGS[0]}" in capsys.readouterr().out
    making.write_text(source)
    # the reading's file is another one than the freeze took
    places.READING.write_text(places.READING.read_text() + "# a line more\n")
    assert print_scores.main() == 2
    assert "not the file whose digest the freeze took" in capsys.readouterr().out
    assert ran == [] and not (tmp_path / print_scores.MAKINGS_FOLDER).exists()


def test_a_making_is_run_by_the_command_itself_in_a_process_of_its_own(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    monkeypatch.setenv("EXP3D_JOB", places.QUEUE_JOB + "made up")
    monkeypatch.setattr(sys, "argv", ["print_scores.py"])
    made_up_runs(tmp_path)
    assert freeze.freeze(tmp_path)[0]
    calls = []
    call = subprocess.call

    def noted(command: list[str], **how: Any) -> int:
        calls.append((command, how))
        return call(command, **how)

    monkeypatch.setattr(print_scores.subprocess, "call", noted)
    assert print_scores.main() == 0
    printed = capsys.readouterr().out
    assert (
        printed.index("S1: agree") < printed.index("R0_s0, own") < printed.index("S1: pass")
    )
    folder = tmp_path / print_scores.MAKINGS_FOLDER
    assert len(calls) == 2
    for number, (command, how) in enumerate(calls, 1):
        file = places.reading_file(made_up.MAKINGS[number - 1])
        assert command == ["nice", "-n", "15", "/opt/vev/bin/python", "-B", str(file)] + [
            "--runs",
            str(tmp_path),
            "--out",
            str(folder / f"making_{number}.json"),
        ]
        assert how["timeout"] == print_scores.SECONDS_OF_A_MAKING == 3600
        assert how["cwd"] == file.parent and "EXP3D_JOB" not in how["env"]
        assert json.loads((folder / f"making_{number}.json").read_text()) == {
            "S1": {"word": "pass", "mean": 0.25}
        }
        assert (folder / f"making_{number}.log").exists()
    # the time that a making has is an option, and a making that takes longer is named
    monkeypatch.setattr(sys, "argv", ["print_scores.py", "--time-limit", "7"])

    def too_long(command: list[str], **how: Any) -> int:
        raise subprocess.TimeoutExpired(command, how["timeout"])

    monkeypatch.setattr(print_scores.subprocess, "call", too_long)
    assert print_scores.main() == 2
    printed = capsys.readouterr().out
    assert "making 1 did not end within 7 s" in printed and "0.1235" not in printed


def test_a_making_that_fails_or_writes_no_rows_is_named_and_no_score_is_printed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    monkeypatch.setattr(sys, "argv", ["print_scores.py"])
    made_up_runs(tmp_path)
    assert freeze.freeze(tmp_path)[0]
    for planted, said in (
        ("an error", "making 2 ended with an error (exit 1"),
        ("nothing", "making 2 wrote no JSON into"),
        ("this is no JSON", "making 2 wrote no JSON into"),
        ([1, 2], "making 2 wrote no JSON object with one entry a row"),
        ({}, "making 2 wrote no JSON object with one entry a row"),
        ({"S1": {"mean": 0.5}}, "making 2 gives no entry with the key 'word' for ['S1']"),
        ({"S1": "pass"}, "making 2 gives no entry with the key 'word' for ['S1']"),
    ):
        made_up.what_a_making_gives(tmp_path, 2, planted)
        assert print_scores.main() == 2, planted
        printed = capsys.readouterr().out
        assert said in printed and printed.startswith("No score is printed: "), planted
        # nothing of a making, no row and no score
        assert len(printed.splitlines()) == 1 and "S1: " not in printed
        assert "0.1235" not in printed and "R0_s0" not in printed
    # what the failing making printed is in its log, not on the screen
    made_up.what_a_making_gives(tmp_path, 2, "an error")
    assert print_scores.main() == 2
    assert "a made-up error" not in capsys.readouterr().out
    log = tmp_path / print_scores.MAKINGS_FOLDER / "making_2.log"
    assert "a made-up error of making 2" in log.read_text()
    # the first making is held to the same
    made_up.what_a_making_gives(tmp_path, 2, {"S1": {"word": "pass", "mean": 0.25}})
    made_up.what_a_making_gives(tmp_path, 1, "nothing")
    assert print_scores.main() == 2
    assert "making 1 wrote no JSON into" in capsys.readouterr().out


def test_two_makings_that_differ_in_one_number_print_its_name_and_nothing_else(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    monkeypatch.setattr(sys, "argv", ["print_scores.py"])
    made_up_runs(tmp_path)
    assert freeze.freeze(tmp_path)[0]
    rows = {
        "S1": {"word": "pass", "mean": 0.25, "d": [0.3, 0.2]},
        "S2": {"word": "not decided", "mean": 0.01},
    }
    made_up.what_a_making_gives(tmp_path, 1, rows)
    other = json.loads(json.dumps(rows))
    other["S1"]["d"][1] = 0.2 + 2e-9
    made_up.what_a_making_gives(tmp_path, 2, other)
    assert print_scores.main() == 3
    printed = capsys.readouterr().out.splitlines()
    assert printed == [
        "the two makings of the reading, row by row:",
        "  S1: differ in d[1]",
        "  S2: agree",
        "The two makings differ: nothing else is printed before the coordinator has "
        "decided in writing which making holds (--holds, --decision).",
    ]
    # result files given by hand are not taken, with or without files
    for given in (["--makings"], ["--makings", "one.json", "two.json"]):
        monkeypatch.setattr(sys, "argv", ["print_scores.py"] + given)
        assert print_scores.main() == 2
        printed = capsys.readouterr().out
        assert "No result file of a making is taken by hand" in printed
        assert "amendment A22, point 2" in printed and len(printed.splitlines()) == 1


# ----------------------------------------------------------------------------
# A22, point 3: the bytes of the cache against the cache's own list
# ----------------------------------------------------------------------------
def test_the_bytes_of_the_cache_are_held_against_its_own_list(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    cache = tmp_path / "cache"
    monkeypatch.setenv("EXP3D_CACHE", str(cache))
    files = made_up.cache(cache)
    held = places.cache_held(with_the_test_eyes=True)
    assert held["refused_because"] is None and held["files_listed"] == len(files) == 7
    assert held["files_whose_bytes_were_held"] == 7
    assert held["list_sha256"] == places.sha256_of(cache / "digests.json")
    assert run_queue.cache_refusal_at_the_start() is None
    # one byte changed in one file: named by the start and by the freeze
    name = "volumes/held/field6006_q0.npz"
    kept = (cache / name).read_bytes()
    (cache / name).write_bytes(kept[:-1] + bytes([kept[-1] ^ 1]))
    for refused in (run_queue.cache_refusal_at_the_start(), places.cache_refusal(True)):
        assert f"with another SHA-256 than the list names: {name}." in (refused or "")
        assert "amendment A22, point 3" in refused
    # one file missing
    (cache / name).unlink()
    for refused in (run_queue.cache_refusal_at_the_start(), places.cache_refusal(True)):
        assert f"missing: {name}." in (refused or "")
    (cache / name).write_bytes(kept)
    assert places.cache_refusal(True) is None
    # a file that the list does not name; the list, the index and the counts of a tube
    # field are the three that it need not name
    (cache / "volumes" / "held" / "field6006_q9.npz").write_bytes(b"beside the list")
    refused = run_queue.cache_refusal_at_the_start() or ""
    assert "not named by the list: volumes/held/field6006_q9.npz." in refused
    (cache / "volumes" / "held" / "field6006_q9.npz").unlink()
    assert sorted(
        path.relative_to(cache).as_posix()
        for path in cache.rglob("*")
        if path.is_file() and path.relative_to(cache).as_posix() not in files
    ) == ["digests.json", "index.csv", "tubes/field7001_counts.json"]
    # more files than a refusal names
    for q in range(12):
        (cache / "pictures" / f"field6001_q{q}.npy").write_bytes(b"x")
    refused = places.cache_refusal(True) or ""
    assert "pictures/field6001_q5.npy and 4 more." in refused
    for q in range(12):
        (cache / "pictures" / f"field6001_q{q}.npy").unlink()
    # a list that names no file, and no list
    (cache / "digests.json").write_text(json.dumps({"files": {}}))
    assert "names no file" in (places.cache_refusal(True) or "")
    (cache / "digests.json").write_text("not a list")
    assert "names no file" in (run_queue.cache_refusal_at_the_start() or "")
    (cache / "digests.json").unlink()
    assert "does not exist" in (places.cache_refusal(True) or "")


def test_the_start_of_the_queue_opens_no_file_of_a_test_eye_and_the_freeze_holds_all(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    cache, runs = tmp_path / "cache", tmp_path / "runs"
    runs.mkdir()
    monkeypatch.setenv("EXP3D_CACHE", str(cache))
    monkeypatch.setenv("EXP3D_RUNS", str(runs))
    made_up.cache(cache)
    of_test_eyes = ["truth/field6008.npz", "volumes/held/field6007_q0.npz"]
    opened = []
    digest = places.sha256_of

    def noted(path: str | Path) -> str:
        opened.append(Path(path).relative_to(cache).as_posix())
        return digest(path)

    monkeypatch.setattr(places, "sha256_of", noted)
    # addendum 2, section 7: the freeze may take the digest of a file of a test eye;
    # the start of the queue is none of the processes that may open one
    assert run_queue.cache_refusal_at_the_start() is None
    at_the_start = places.cache_held(with_the_test_eyes=False)
    assert at_the_start["files_of_the_test_eyes_not_opened"] == 2
    assert at_the_start["files_whose_bytes_were_held"] == 5
    assert not set(opened) & set(of_test_eyes) and "truth/field6006.npz" in opened
    opened.clear()
    assert places.cache_refusal(with_the_test_eyes=True) is None
    assert set(of_test_eyes) < set(opened)
    # a file of a test eye whose bytes changed: seen by the freeze, with its name
    monkeypatch.setattr(places, "sha256_of", digest)
    made_up_runs(runs)
    assert freeze.freeze(runs)[0]
    frozen = json.loads((runs / "freeze.json").read_text())["cache"]
    assert frozen["refused_because"] is None and frozen["files_whose_bytes_were_held"] == 7
    (runs / "QUEUE_ENDED").unlink()
    (cache / of_test_eyes[0]).write_bytes(b"other bytes")
    assert run_queue.cache_refusal_at_the_start() is None
    ended, lines = freeze.freeze(runs)
    assert not ended and not (runs / "QUEUE_ENDED").exists()
    said = "\n".join(lines)
    assert "THE QUEUE HAS NOT ENDED: the cache is not as its own list" in said
    assert f"with another SHA-256 than the list names: {of_test_eyes[0]}." in said
    assert str(SECRET) not in said
    # a file of a test eye that is missing is seen by its name, at the start too
    (cache / of_test_eyes[0]).unlink()
    assert f"missing: {of_test_eyes[0]}." in (run_queue.cache_refusal_at_the_start() or "")
    ended, lines = freeze.freeze(runs)
    assert not ended and f"missing: {of_test_eyes[0]}." in "\n".join(lines)


def test_the_freeze_holds_the_list_of_the_cache_against_the_first_start_of_the_queue(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    cache, runs = tmp_path / "cache", tmp_path / "runs"
    monkeypatch.setenv("EXP3D_CACHE", str(cache))
    monkeypatch.setenv("EXP3D_RUNS", str(runs))
    monkeypatch.setattr(run_queue, "BUDGET", tmp_path / "budget.txt")
    files = made_up.cache(cache)
    start = run_queue.write_first_start()
    assert start["cache_digests_sha256"] == places.sha256_of(cache / "digests.json")
    assert freeze.QUEUE_START == run_queue.FIRST_START == "queue_start.json"
    made_up_runs(runs)
    assert freeze.freeze(runs)[0]
    frozen = json.loads((runs / "freeze.json").read_text())["cache"]
    assert frozen["list_is_the_one_of_the_first_start"] is True
    # a volume and the list changed together after the start: every file agrees with
    # the list as it stands, and the list is not the one of the start
    name = "volumes/held/field6006_q0.npz"
    (cache / name).write_bytes(b"made again after the start")
    files[name] = places.sha256_of(cache / name)
    (cache / "digests.json").write_text(json.dumps({"files": files}))
    assert places.cache_refusal(True) is None
    ended, lines = freeze.freeze(runs)
    assert not ended and not (runs / "QUEUE_ENDED").exists()
    assert "is not the one that stood when the queue first started" in "\n".join(lines)
    # the second freeze asks the same
    held = freeze.cache_of(runs)
    assert not freeze.cache_stands(held) and held["refused_because"] is None
