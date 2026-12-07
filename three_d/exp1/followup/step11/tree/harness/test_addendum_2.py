"""Tests of what addendum 2 of the protocol rules otherwise than the harness was first
built (its section 9, the rows marked "change"): K2 without the largest vessel, the
score without a threshold and the rate e in both scorers; a missing number counted both
ways; the two scorers on the threshold fields before the test eyes; the file that fixes
the reading; the blind comparison of the two makings; step 11 and the second freeze;
the gate's own planted cases and its print of the tubes. No test eye is read: every
record here is made up."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

import freeze
import gate
import made_up
import places
import planted_by_the_gate
import print_scores
import run_queue
import scores
import scores_second
import selftest
from test_freeze import SECRET, made_up_runs


# ----------------------------------------------------------------------------
# the three scores (addendum 2, 1.5 and 6.3)
# ----------------------------------------------------------------------------
def test_the_gates_planted_cases_pass() -> None:
    assert planted_by_the_gate.run() == []
    found = gate.step_planted()
    assert found["passes"] and len(found["cases"]) == 4
    assert found["numbers_held_against_two_scorers"] == 12


def test_k2_without_the_largest_vessel_takes_pixels_away_and_adds_none() -> None:
    case = planted_by_the_gate.k2_case()
    truth = planted_by_the_gate.truth_for_the_harness(case)
    runs = scores.runs_of(truth["k"])
    first_form = scores.one_kind(scores.k2_of(truth["k"]))
    second_form = scores.one_kind_without_largest(truth["k"], runs)
    # 14 artery and 16 vein pixels; 4 and 4 are left, and every one of them was counted
    assert [int((first_form == kind).sum()) for kind in (1, 2)] == [14, 16]
    assert [int((second_form == kind).sum()) for kind in (1, 2)] == [4, 4]
    assert ((second_form == first_form) | (second_form == 0)).all()
    # the pixels made again from the voxels that are left hold 2 + 2 pixels more: those
    # under A_big with A_small, and those that held both kinds
    made_again = scores.one_kind(scores.k2_of(scores.without_largest(truth["k"], runs)))
    assert [int((made_again == kind).sum()) for kind in (1, 2)] == [6, 6]
    found = scores.score_volume(case["answer"], truth)
    assert found["K2.without_largest"] == pytest.approx(13 / 21)
    assert scores.two_dice(case["answer"]["artery_2d"], made_again) == pytest.approx(2 / 3)


def test_the_gates_planted_cases_can_fail(monkeypatch: pytest.MonkeyPatch) -> None:
    # K2 as it was first built: the pixels made again from the voxels that are left
    monkeypatch.setattr(
        scores,
        "one_kind_without_largest",
        lambda k, runs: scores.one_kind(scores.k2_of(scores.without_largest(k, runs))),
    )
    failures = planted_by_the_gate.run()
    assert len(failures) == 1 and "K2.without_largest" in failures[0]
    assert "scores.py" in failures[0]
    monkeypatch.undo()
    # a sample with exactly 500 voxels of a part is read; with 501 asked it is not
    monkeypatch.setattr(scores, "LEAST_OF_A_PART", 501)
    failures = planted_by_the_gate.run()
    assert [("e.L" in failure, "scores.py" in failure) for failure in failures] == [
        (True, True)
    ]
    monkeypatch.undo()
    monkeypatch.setattr(scores_second, "LEAST_IN_A_SAMPLE", 501)
    failures = planted_by_the_gate.run()
    assert len(failures) == 1 and "e.L" in failures[0] and "scores_second.py" in failures[0]


def test_the_harness_gives_the_runs_of_k_beside_a_2d_answer() -> None:
    truth = selftest.planted()
    flat = {"artery_2d": truth["k2"] == 1}
    found = scores.score_volume(flat, truth)
    derived = scores_second.derive(
        truth["klass"], truth["calibre_um"], truth["both"], truth["shown"]
    )
    again = scores_second.score(flat, derived)
    for name in ("runs.artery", "runs.vein", "largest_run_share.artery"):
        assert found[name] == pytest.approx(again[name]), name
    assert found["runs.artery"] == 1 and found["largest_run_share.vein"] == 400 / 414
    assert "K3" not in found and "Kv" not in found and "on_top.pixels" not in found
    assert {name for name in scores.READ_BY_A_TEST if name in found} == {
        name for name in scores.READ_BY_A_TEST if name in again
    }


def test_equal_answers_are_one_step_whatever_the_order_of_the_array() -> None:
    rng = np.random.default_rng([2, 5])
    klass = np.where(rng.random((4, 9, 9)) < 0.3, 3, 0).astype(np.uint8)
    truth = {"klass": klass, "shown": rng.random(klass.shape) < 0.9}
    answer = rng.integers(0, 6, klass.shape) / 5.0  # six values: many equal answers
    wanted = scores.area_under_precision_recall(answer, truth)
    order = rng.permutation(klass.size)
    moved = {name: array.ravel()[order].reshape(klass.shape) for name, array in truth.items()}
    assert scores.area_under_precision_recall(
        answer.ravel()[order].reshape(klass.shape), moved
    ) == pytest.approx(wanted, abs=1e-12)
    # a third time, step by step
    outside = ~((klass > 0) & ~truth["shown"])
    positive, values = ((klass > 0) & truth["shown"])[outside], answer[outside]
    total, seen, found = 0.0, 0, 0
    for value in sorted(set(values.tolist()), reverse=True):
        of_step = values == value
        seen += int(of_step.sum())
        found += int(positive[of_step].sum())
        total += int(positive[of_step].sum()) * found / seen
    assert wanted == pytest.approx(total / positive.sum(), abs=1e-12)


def rate_by_its_words(
    marks: np.ndarray,
    tail: np.ndarray,
    klass: np.ndarray,
    inside: np.ndarray | None,
    least: int,
) -> float:
    """Addendum 2, 6.3, voxel by voxel: a third computation of the rate e."""
    of_class = np.argwhere(klass > 0)
    weighted, weights = 0.0, 0
    for sample in range(klass.shape[0]):
        counts = {"first": [0, 0], "second": [0, 0]}
        for row in range(klass.shape[1]):
            for column in range(klass.shape[2]):
                place = np.array([sample, row, column])
                if len(of_class) and ((of_class - place) ** 2).sum(axis=1).min() <= 4:
                    continue
                if tail[sample, row, column]:
                    if inside is not None and not inside[sample, row, column]:
                        continue
                    part = "first"
                else:
                    part = "second"
                counts[part][0] += 1
                counts[part][1] += int(marks[sample, row, column])
        (n_first, m_first), (n_second, m_second) = counts["first"], counts["second"]
        if n_first >= least and n_second >= least:
            weighted += n_first * (m_first / n_first - m_second / n_second)
            weights += n_first
    return weighted / weights if weights else float("nan")


@pytest.mark.parametrize("seed", range(3))
def test_the_rate_e_by_its_words_on_a_random_field(
    seed: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    from test_scores import random_answer, random_field

    truth = random_field(seed, (5, 24, 24))
    answer = random_answer(seed, truth)
    for least in (500, 40):
        monkeypatch.setattr(scores, "LEAST_OF_A_PART", least)
        monkeypatch.setattr(scores_second, "LEAST_IN_A_SAMPLE", least)
        first = scores.score_volume(answer, truth, truth["tail"])
        derived = scores_second.derive(
            truth["klass"], truth["calibre_um"], truth["both"], truth["shown"]
        )
        second = scores_second.score(answer, derived, truth["tail"])
        for name, key, inside in (("L", "lumen_l", None), ("U", "lumen_u", truth["under"])):
            by_words = rate_by_its_words(
                answer[key], truth["tail"], truth["klass"], inside, least
            )
            for found in (first[f"e.{name}"], second[f"e.{name}"]):
                assert (math.isnan(found) and math.isnan(by_words)) or found == pytest.approx(
                    by_words, abs=1e-12
                )
        if least == 40:
            # 576 voxels a sample: with 40 asked the L marks are read in every seed
            assert not math.isnan(first["e.L"]) and first["e.L.samples"] >= 1
        else:
            assert math.isnan(first["e.L"]) and first["e.L.samples"] == 0


def test_the_rate_e_does_not_count_the_rims_of_the_vessels() -> None:
    # the field planted for e: 32 marks beside C belong to neither part, 30 of them carry
    # the tail label. Without them every form of the rate reads as with them, but the
    # rate as addendum 1 worded it, which counts them
    case = selftest.cases()[-1]
    truth, answer = case["truth"], dict(case["answer"])
    assert case["name"] == "the rate e, sample by sample"
    with_rims = scores.score_volume(answer, truth, truth["tail"])
    thinner = answer["lumen_l"].copy()
    thinner[7:12, 35:40, 35:40] = False
    thinner[9, 37, 37] = True
    answer["lumen_l"] = answer["lumen_u"] = thinner
    without = scores.score_volume(answer, truth, truth["tail"])
    for name in ("e.L", "e.U", "e_pooled.L", "e_pooled.U", "e_as_addendum_1.U"):
        assert with_rims[name] == without[name], name
    assert with_rims["e_as_addendum_1.L"] != without["e_as_addendum_1.L"]
    assert without["e_as_addendum_1.L"] == pytest.approx(679 / 10198 - 154 / 14501)
    assert with_rims["e.L.samples"] == 9 and with_rims["e.U.samples"] == 9


# ----------------------------------------------------------------------------
# the file that fixes the reading (addendum 2, section 4, point 3)
# ----------------------------------------------------------------------------
def test_the_reading_is_fixed_by_a_file_that_names_its_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "reading.sha256"
    monkeypatch.setattr(places, "READING", path)
    monkeypatch.setattr(places, "READING_ROOT", tmp_path)
    assert "does not stand" in (places.reading_refusal() or "")
    assert places.reading_sha256() is None
    # three SHA-256 and no path, as the file was first built, fix nothing (amendment A22,
    # point 2): the file names every file of both makings and of the made-up records
    path.write_text("".join(digit * 64 + "\n" for digit in "abc"))
    assert "is not of its form" in (places.reading_refusal() or "")
    assert made_up.reading(tmp_path) == path
    assert places.reading_refusal() is None
    assert places.reading_sha256() == places.sha256_of(path)


def test_the_freeze_takes_the_digest_of_the_reading_and_does_not_end_without_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    made_up_runs(tmp_path)
    reading = places.READING
    kept = reading.read_text()
    reading.unlink()
    ended, lines = freeze.freeze(tmp_path)
    assert not ended and not (tmp_path / "QUEUE_ENDED").exists()
    assert "the reading of the scores is not fixed" in "\n".join(lines)
    assert not (tmp_path / "scores.json").exists()
    reading.write_text(kept)
    # the file is another one than when the first job on the test eyes started
    (tmp_path / "test_eyes_begun.json").write_text(
        json.dumps({"cut": 0, "reading_sha256": "0" * 64})
    )
    ended, lines = freeze.freeze(tmp_path)
    assert not ended and "is not the file that stood" in "\n".join(lines)
    (tmp_path / "test_eyes_begun.json").write_text(
        json.dumps({"cut": 0, "reading_sha256": places.sha256_of(reading)})
    )
    ended, _ = freeze.freeze(tmp_path)
    assert ended
    frozen = json.loads((tmp_path / "freeze.json").read_text())
    assert frozen["reading_sha256"] == places.sha256_of(reading)
    assert frozen["reading"]["as_when_the_test_eyes_were_first_read"] is True
    # the command that prints scores refuses without the file, and with another one
    monkeypatch.setattr(sys, "argv", ["print_scores.py"])
    reading.write_text(kept + "# changed after the freeze\n")
    assert print_scores.main() == 2
    printed = capsys.readouterr().out
    assert "not the file whose digest the freeze took" in printed
    assert str(SECRET) not in printed and "0.1235" not in printed
    reading.unlink()
    assert print_scores.main() == 2
    assert "The reading of the scores is not fixed" in capsys.readouterr().out
    reading.write_text(kept)
    assert print_scores.main() == 0


def test_the_two_makings_are_held_against_each_other_before_any_score_is_printed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    made_up_runs(tmp_path)
    assert freeze.freeze(tmp_path)[0]
    # what a making gave is not taken by hand any more (amendment A22, point 2)
    monkeypatch.setattr(sys, "argv", ["print_scores.py", "--makings", "a.json", "b.json"])
    assert print_scores.main() == 2
    printed = capsys.readouterr().out
    assert "No result file of a making is taken by hand" in printed
    assert "0.1235" not in printed and not (tmp_path / "makings").exists()
    # two makings that agree: the rows first, then scores and words in the same step
    monkeypatch.setattr(sys, "argv", ["print_scores.py"])
    assert print_scores.main() == 0
    printed = capsys.readouterr().out
    assert printed.index("S1: agree") < printed.index("R0_s0, own")
    assert "S1: pass" in printed and "0.1235" in printed
    # two makings that differ, in a number below 1e-9 (the same) and above it
    made_up.what_a_making_gives(tmp_path, 2, {"S1": {"word": "pass", "mean": 0.25 + 1e-12}})
    assert print_scores.main() == 0
    capsys.readouterr()
    planted = {"S1": {"word": "fail", "mean": 0.26}, "S3": {"word": "not decided"}}
    made_up.what_a_making_gives(tmp_path, 2, planted)
    assert print_scores.main() == 3
    printed = capsys.readouterr().out
    assert "S1: differ in mean, word" in printed and "S3: differ in the row" in printed
    # names only: no value of a making and no score
    for value in ("0.26", "0.25", "fail", "0.1235", "R0_s0"):
        assert value not in printed, value
    # the coordinator's written decision says which making holds
    monkeypatch.setattr(sys, "argv", ["print_scores.py", "--holds", "2"])
    assert print_scores.main() == 3
    assert "0.1235" not in capsys.readouterr().out
    decision = tmp_path / "decision.md"
    decision.write_text("Making 2 holds, decided from the names and made-up records.\n")
    monkeypatch.setattr(
        sys, "argv", ["print_scores.py", "--holds", "2", "--decision", str(decision)]
    )
    assert print_scores.main() == 0
    printed = capsys.readouterr().out
    assert "making 2 holds" in printed and "S1: fail" in printed and "0.1235" in printed


def test_what_differs_between_two_makings_is_named_and_never_shown() -> None:
    a = {"d": [0.1, 0.2], "word": "pass", "called": False, "n": float("nan")}
    assert print_scores.differences(a, json.loads(json.dumps(a))) == []
    b = {"d": [0.1, 0.2 + 1e-8], "word": "pass", "called": True, "n": 1.0, "more": 1}
    assert print_scores.differences(a, b) == [
        "called",
        "d[1]",
        "more (one making alone)",
        "n",
    ]
    assert print_scores.differences({"d": [1]}, {"d": [1, 2]}) == ["d (another length)"]
    assert print_scores.differences({"flag": True}, {"flag": 1}) == ["flag"]


# ----------------------------------------------------------------------------
# the two scorers on the threshold fields, before the test eyes (section 2)
# ----------------------------------------------------------------------------
def threshold_runs(runs: Path, arms: tuple[str, ...] = ("R", "N"), seed: int = 0) -> dict:
    """Records as ``evaluate.py threshold`` leaves them, with made-up numbers, and what
    a second scorer that agrees would give."""
    answers = {}
    for arm in arms:
        run = runs / f"{arm}_s{seed}"
        sets = ("own", "eye6006") if arm == "N" else ("own",)
        numbers = {"L.all": SECRET, "U.all": 0.25, "K2": 0.5}
        record = {"arm": arm, "threshold": {"seconds": 1.0, "written": "then"}}
        for tag in sets:
            (run / f"answers_{tag}").mkdir(parents=True)
            record["threshold"][tag] = {
                "thresholds": {"L": 0.5},
                "per_volume": {"random_field6006_q0.npz": dict(numbers)},
            }
            answers[str(run / f"answers_{tag}")] = {"random_field6006_q0": dict(numbers)}
        (run / "record.json").write_text(json.dumps(record))
    how = freeze.MADE_BY_ITSELF
    return {"answers": answers, "shown": {"6006": how, "7006": how}}


def test_the_two_scorers_are_held_against_each_other_on_the_threshold_fields(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    second = threshold_runs(tmp_path)
    assert freeze.threshold_verdict(tmp_path) is None
    # without the second scorer's file there is no agreement
    agree, lines = freeze.hold_on_the_threshold_fields(tmp_path)
    assert not agree and "no scores of the second scorer" in "\n".join(lines)
    (tmp_path / freeze.THRESHOLD_SECOND).write_text(json.dumps(second))
    agree, lines = freeze.hold_on_the_threshold_fields(tmp_path)
    verdict = freeze.threshold_verdict(tmp_path)
    assert agree and verdict["agree"] and len(verdict["directories"]) == 3
    assert str(tmp_path / "N_s0" / "answers_eye6006") in verdict["directories"]
    assert str(SECRET) not in "\n".join(lines)
    # a planted difference, and a number that one scorer alone has, each way
    directory = str(tmp_path / "R_s0" / "answers_own")
    for planted, said in (
        ({"L.all": SECRET + 0.01}, "L.all: differs by 0.01"),
        ({"Kv": 0.5}, "Kv: differs by one scorer gives no number"),
        ({"K2": None}, "K2: differs by one scorer gives no number"),
    ):
        other = json.loads(json.dumps(second))
        for name, value in planted.items():
            if value is None:
                del other["answers"][directory]["random_field6006_q0"][name]
            else:
                other["answers"][directory]["random_field6006_q0"][name] = value
        (tmp_path / freeze.THRESHOLD_SECOND).write_text(json.dumps(other))
        agree, lines = freeze.hold_on_the_threshold_fields(tmp_path)
        text = "\n".join(lines)
        assert not agree and not freeze.threshold_verdict(tmp_path)["agree"]
        assert "THE TEST EYES ARE NOT READ" in text and said in text
        assert f"run {directory}, volume random_field6006_q0" in text
        assert str(SECRET) not in text and "0.1335" not in text
    # the second scorer read the mask of 3.3 from the truth file
    other = json.loads(json.dumps(second))
    other["shown"]["6006"] = "read from the truth file"
    (tmp_path / freeze.THRESHOLD_SECOND).write_text(json.dumps(other))
    assert not freeze.hold_on_the_threshold_fields(tmp_path)[0]


def test_the_queue_holds_the_scorers_against_each_other_before_the_test_eyes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    jobs = run_queue.plan(0, assume_trained_out=True)
    names = [one["name"] for one in jobs]
    kinds = [one["kind"] for one in jobs]
    second, compare = names.index("the second scorer on the threshold fields"), names.index(
        "the two scorers on the threshold fields"
    )
    assert kinds[second] == "second_threshold" and kinds[compare] == "compare"
    assert max(i for i, kind in enumerate(kinds) if kind == "threshold") < second < compare
    assert compare < min(i for i, kind in enumerate(kinds) if kind == "test")
    assert jobs[second]["python"] == "instrument" and "--tubes" in jobs[second]["command"]
    assert jobs[compare]["command"][-2:] == ["freeze.py", "--threshold-fields"]
    # the comparison is done only once it has said that the two agree
    assert not jobs[compare]["done"]
    (tmp_path / freeze.THRESHOLD_VERDICT).write_text(json.dumps({"agree": False}))
    assert not run_queue.plan(0, assume_trained_out=True)[compare]["done"]
    (tmp_path / freeze.THRESHOLD_VERDICT).write_text(json.dumps({"agree": True}))
    assert run_queue.plan(0, assume_trained_out=True)[compare]["done"]
    # the second scorer is handed the answers of the threshold fields, not of a test eye
    second_runs = threshold_runs(tmp_path)
    command = run_queue.plan(0, assume_trained_out=True)[second]["command"]
    handed = command[command.index("--answers") + 1 :]
    assert sorted(handed) == sorted(second_runs["answers"])
    assert not any("test_answers" in name for name in handed)


def test_no_job_on_the_test_eyes_without_the_reading_or_while_the_scorers_disagree(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    runs = tmp_path / "runs"
    runs.mkdir()
    monkeypatch.setenv("EXP3D_RUNS", str(runs))
    reading = tmp_path / "reading.sha256"
    monkeypatch.setattr(places, "READING", reading)
    monkeypatch.setattr(places, "READING_ROOT", tmp_path)
    second = threshold_runs(runs, ("R",))
    one = {"name": "test eyes R_s0", "kind": "test", "arm": "R", "seed": 0, "steps": 2000}
    rules = {"name": "rules: the test eyes", "kind": "test"}
    assert "does not stand" in (run_queue.step_9_refusal(one) or "")
    made_up.reading(tmp_path)
    assert "were not held against each other" in (run_queue.step_9_refusal(one) or "")
    (runs / freeze.THRESHOLD_SECOND).write_text(json.dumps(second))
    assert freeze.hold_on_the_threshold_fields(runs)[0]
    # amendment A21: the numbers of the search of the rules against both scorers
    for job in (one, rules):
        assert "amendment A21" in (run_queue.step_9_refusal(job) or "")
    made_up.rules_held(runs)
    assert run_queue.step_9_refusal(one) is None and run_queue.step_9_refusal(rules) is None
    # a run whose answers on its threshold field were not among those compared
    threshold_runs(runs, ("H",))
    other = dict(one, name="test eyes H_s0", arm="H")
    assert "were not held against the second scorer" in (
        run_queue.step_9_refusal(other) or ""
    )
    # the two scorers disagree
    second["answers"][str(runs / "R_s0" / "answers_own")]["random_field6006_q0"][
        "L.all"
    ] = 0.9
    (runs / freeze.THRESHOLD_SECOND).write_text(json.dumps(second))
    assert not freeze.hold_on_the_threshold_fields(runs)[0]
    for job in (one, rules):
        assert "disagree on the threshold fields" in (run_queue.step_9_refusal(job) or "")
    second["answers"][str(runs / "R_s0" / "answers_own")]["random_field6006_q0"][
        "L.all"
    ] = SECRET
    (runs / freeze.THRESHOLD_SECOND).write_text(json.dumps(second))
    (runs / "H_s0" / "record.json").unlink()
    assert freeze.hold_on_the_threshold_fields(runs)[0]
    assert run_queue.step_9_refusal(one) is None
    # the reading is another file than when the first job on the test eyes started
    (runs / "test_eyes_begun.json").write_text(
        json.dumps({"cut": 0, "reading_sha256": places.sha256_of(reading)})
    )
    assert run_queue.step_9_refusal(one) is None
    reading.write_text(reading.read_text() + "# a line more\n")
    assert "is not the file that stood" in (run_queue.step_9_refusal(one) or "")


def test_the_queue_stops_before_the_first_job_on_the_test_eyes_without_the_reading(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    runs = tmp_path / "runs"
    monkeypatch.setenv("EXP3D_RUNS", str(runs))
    monkeypatch.setattr(run_queue, "BUDGET", tmp_path / "budget.txt")
    reading = tmp_path / "reading.sha256"
    monkeypatch.setattr(places, "READING", reading)
    monkeypatch.setattr(places, "READING_ROOT", tmp_path)
    test_job = run_queue.job(
        "test eyes R_s0", "test", ["true"], False, 15, arm="R", seed=0, steps=2000
    )
    monkeypatch.setattr(run_queue, "plan", lambda cut: [test_job])
    started = []
    monkeypatch.setattr(run_queue, "run_job", lambda *a, **k: started.append(a) or 0)
    monkeypatch.setattr(sys, "argv", ["run_queue.py", "--trial"])
    assert run_queue.main() == 5
    assert not started and not (runs / "test_eyes_begun.json").exists()
    assert "queue stopped before 'test eyes R_s0'" in (runs / "queue.log").read_text()
    # with the reading fixed, the scorers agreed and the numbers of the rules held, the
    # job starts, and the digest of the reading's file is written down with the cuts
    made_up.reading(tmp_path)
    (runs / freeze.THRESHOLD_SECOND).write_text(json.dumps(threshold_runs(runs, ("R",))))
    assert freeze.hold_on_the_threshold_fields(runs)[0]
    made_up.rules_held(runs)
    done = []

    def run_once(one: dict, trial: bool = False) -> int:
        done.append(one["name"])
        test_job["done"] = True
        return 0

    monkeypatch.setattr(run_queue, "run_job", run_once)
    run_queue.main()
    assert done == ["test eyes R_s0"]
    begun = json.loads((runs / "test_eyes_begun.json").read_text())
    assert begun["reading_sha256"] == places.sha256_of(reading)


# ----------------------------------------------------------------------------
# step 11 and the second freeze (addendum 2, section 4, points 4 and 6)
# ----------------------------------------------------------------------------
def test_the_arms_of_a_reading_get_seeds_3_and_4(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    assert run_queue.arms_of_step_11(["S3"], 0) == (["R", "Z", "X"], None)
    assert run_queue.arms_of_step_11(["S1", "S5"], 0) == (["R", "H", "2D-V"], None)
    assert run_queue.arms_of_step_11(["S4-K"], 0)[0] == ["R", "N", "2D-V"]
    assert "calls no seeds" in (run_queue.arms_of_step_11(["S2x"], 0)[1] or "")
    assert "a reading is one of" in (run_queue.arms_of_step_11(["S9"], 0)[1] or "")
    assert "arm X was cut" in (run_queue.arms_of_step_11(["S3"], 3)[1] or "")
    assert "seeds 1 and 2 of arm Z" in (run_queue.arms_of_step_11(["S3"], 5)[1] or "")
    jobs = run_queue.plan_step_11(["S3"])
    names = [one["name"] for one in jobs]
    assert names[:6] == [f"train {arm}_s{seed}" for arm in "RZX" for seed in (3, 4)]
    assert names[6:12] == [f"thresholds {arm}_s{seed}" for arm in "RZX" for seed in (3, 4)]
    assert names[12:14] == [
        "the second scorer on the threshold fields of step 11",
        "the two scorers on the threshold fields of step 11",
    ]
    assert names[14:20] == [f"test eyes {arm}_s{seed}" for arm in "RZX" for seed in (3, 4)]
    assert names[20:] == ["the second scorer of step 11", "the second freeze"]
    assert jobs[-1]["command"][-2:] == ["freeze.py", "--step-11"]
    assert {one["nice"] for one in jobs if one["kind"] == "train"} == {5}
    # an arm whose three seeds were trained with 4,000 steps gets 4,000 for seeds 3 and 4
    words = {"at_2000": {"R": {"word": "not trained out"}, "Z": {"word": "trained out"}}}
    (tmp_path / "trained_out.json").write_text(json.dumps(words))
    names = [one["name"] for one in run_queue.plan_step_11(["S1"])]
    assert names[:4] == [
        "train R_s3_4000",
        "train R_s4_4000",
        "train H_s3_4000",
        "train H_s4_4000",
    ]


def test_step_11_does_not_start_before_the_first_freeze(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    monkeypatch.setattr(run_queue, "BUDGET", tmp_path / "budget.txt")
    monkeypatch.setattr(sys, "argv", ["run_queue.py", "--trial", "--step-11", "S3"])
    assert run_queue.main() == 2
    assert "the first freeze has not ended the queue" in capsys.readouterr().out
    monkeypatch.setattr(sys, "argv", ["run_queue.py", "--trial", "--step-11", "S2x"])
    assert run_queue.main() == 2
    assert "calls no seeds 3 and 4" in capsys.readouterr().out
    # the list of step 11 starts nothing and writes nothing
    (tmp_path / "QUEUE_ENDED").write_text("then\n")
    monkeypatch.setattr(sys, "argv", ["run_queue.py", "--step-11", "S3", "--list"])
    assert run_queue.main() == 0
    assert "the second freeze" in capsys.readouterr().out
    assert sorted(path.name for path in tmp_path.iterdir()) == ["QUEUE_ENDED"]


def test_the_second_freeze_is_a_second_file_and_scores_no_run_of_the_first_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    made_up_runs(tmp_path)
    (tmp_path / "logs").mkdir()
    (tmp_path / "queue.log").write_text("the queue's log before the freeze\n")
    (tmp_path / "logs" / "the_freeze.log").write_text("a log that is still written\n")
    assert freeze.freeze(tmp_path)[0]
    first = (tmp_path / "freeze.json").read_bytes()
    scored = (tmp_path / "scores.json").read_bytes()
    # the queue's own log and the logs of its jobs go on after the freeze: they are no
    # files of a run, and the second freeze does not ask that they stayed
    (tmp_path / "queue.log").write_text("the queue's log goes on\n")
    (tmp_path / "logs" / "the_freeze.log").write_text("the log was written to its end\n")
    assert freeze.of_a_run("R_s0/weights.pt") and freeze.of_a_run("rules/rules.json")
    assert freeze.of_a_run("scores.json") and not freeze.of_a_run("queue.log")
    assert not freeze.of_a_run("logs/the_freeze.log")
    # without the runs of step 11 there is no second freeze
    assert not freeze.freeze_step_11(tmp_path)[0]
    held = run_queue.write_step_11(["S1"], 0)
    assert held["runs"] == ["H_s3", "H_s4", "R_s3", "R_s4"]
    answers = {}
    for name in held["runs"]:
        run = tmp_path / name
        (run / "test_answers_own").mkdir(parents=True)
        (run / "test_answers_own" / "held_field6007_q0.npz").write_bytes(name.encode())
        (run / "weights.pt").write_bytes(f"weights of {name}".encode())
        numbers = {"L.all": 0.7, "U.all": 0.2}
        record = {
            "arm": name.split("_")[0],
            "test": {
                "by_threshold_set": {
                    "own": {"main": numbers, "per_volume": {"held_field6007_q0.npz": numbers}}
                }
            },
        }
        (run / "record.json").write_text(json.dumps(record))
        answers[str(run / "test_answers_own")] = {"held_field6007_q0": dict(numbers)}
    how = freeze.MADE_BY_ITSELF
    second = {"answers": answers, "shown": {"6007": how, "6008": how}}
    (tmp_path / "scores_second_step_11.json").write_text(json.dumps(second))
    ended, lines = freeze.freeze_step_11(tmp_path)
    assert ended and (tmp_path / "STEP_11_ENDED").exists()
    assert "0.7" not in "\n".join(lines)
    # the first freeze is as it was, to the byte, and the second names it by its digest
    assert (tmp_path / "freeze.json").read_bytes() == first
    assert (tmp_path / "scores.json").read_bytes() == scored
    later = json.loads((tmp_path / "freeze_step_11.json").read_text())
    assert later["first_freeze_sha256"] == places.sha256_of(tmp_path / "freeze.json")
    assert sorted({name.split("/")[0] for name in later["files"]}) == held["runs"]
    assert set(json.loads((tmp_path / "scores_step_11.json").read_text())["runs"]) == set(
        held["runs"]
    )
    # a first freeze made again does not take the runs of step 11
    assert not any(name.startswith(("R_s3", "H_s4")) for name in freeze.digests_of(tmp_path))
    # a file of the first freeze that changed: step 11 has not ended
    (tmp_path / "R_s0" / "weights.pt").write_bytes(b"other weights")
    ended, lines = freeze.freeze_step_11(tmp_path)
    assert not ended and not (tmp_path / "STEP_11_ENDED").exists()
    assert "1 files of the first freeze are not as it left them" in "\n".join(lines)
    (tmp_path / "R_s0" / "weights.pt").write_bytes(b"weights of R")
    assert freeze.freeze_step_11(tmp_path)[0]
    # the two scorers disagree on a new run
    second["answers"][str(tmp_path / "R_s3" / "test_answers_own")]["held_field6007_q0"][
        "L.all"
    ] = 0.71
    (tmp_path / "scores_second_step_11.json").write_text(json.dumps(second))
    ended, lines = freeze.freeze_step_11(tmp_path)
    assert not ended and (tmp_path / "SCORERS_DISAGREE_STEP_11.json").exists()
    assert "L.all: differs by 0.01" in "\n".join(lines)
    assert (tmp_path / "QUEUE_ENDED").exists() and (
        tmp_path / "freeze.json"
    ).read_bytes() == first


# ----------------------------------------------------------------------------
# the gate prints the tubes of every tube field (addendum 2, 1.1 and 8.6)
# ----------------------------------------------------------------------------
def test_the_gate_prints_the_tubes_of_every_tube_field() -> None:
    pytest.importorskip("pyarrow", reason="the network files are read with pyarrow")
    if not (places.cache_root() / "tubes" / "field7001_segments.parquet").exists():
        pytest.skip("the cache of a few volumes holds no tube field")
    found = gate.tubes_of_the_tube_fields()
    assert found["ran"] and found["tubes_are_those_that_the_maker_counted"]
    field = found["fields"]["7001"]
    # addendum 2, 1.1: tube field 7001 has 14,063 tubes of mean length 102.9 um; 23.6 %
    # of them are exactly three pieces of 10 um and none is shorter
    assert field["tubes"] == 14063 == field["tubes_by_the_count_of_the_maker_of_the_field"]
    assert field["share_of_tubes_at_30_um"] == pytest.approx(0.236, abs=0.0005)
    assert field["share_of_tubes_shorter_than_30_um"] == 0.0
    assert field["mean_length_um"] == pytest.approx(102.9, abs=0.05)
