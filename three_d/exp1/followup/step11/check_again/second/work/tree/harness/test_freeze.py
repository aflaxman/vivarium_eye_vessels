"""Tests of the freeze: the scores of the harness are found by the directory of their
answers and held against the second scorer's, number by number; the queue is called
ended only where the two agree (first gate, fault 8); and the freeze holds the weights
and the answers of every arm, R0 as R. The command that prints scores runs the two
makings of the reading itself (amendment A22, point 2): here the made-up ones that
``conftest.py`` gives every test."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import freeze
import places
import print_scores


def gathered(runs: Path) -> dict:
    numbers = {"L.all": 0.5, "U.all": float("nan"), "K3": 0.25, "L.tolerant": 0.9}
    return {
        "runs": {"R_s0": {"own": {"per_volume": {"held_field6007_q0.npz": dict(numbers)}}}},
        "rules": {
            "per_volume": {
                "rule1_L.all": {"held_field6007_q0": {"L.all": 0.4}},
                "prior_L.all": {"field6007": {"L.all": 0.1}},
            }
        },
    }


def second(runs: Path, l_of_r: float = 0.5) -> dict:
    return {
        "answers": {
            str(runs / "R_s0" / "test_answers_own"): {
                "held_field6007_q0": {"L.all": l_of_r, "U.all": float("nan"), "K3": 0.25}
            },
            str(runs / "rules" / "rule1_L.all" / "test_answers"): {
                "held_field6007_q0": {"L.all": 0.4}
            },
        }
    }


def test_two_scorers_that_agree(tmp_path: Path) -> None:
    by_directory = freeze.per_volume_by_directory(tmp_path, gathered(tmp_path))
    assert len(by_directory) == 2  # the prior by sample saves no answers
    found = freeze.compared(by_directory, second(tmp_path))
    assert found["agree_to_1e-6"] and found["numbers_compared"] == 4
    assert found["largest_difference"] == 0.0 and found["disagreements"] == 0


def test_two_scorers_that_differ_or_a_missing_directory(tmp_path: Path) -> None:
    by_directory = freeze.per_volume_by_directory(tmp_path, gathered(tmp_path))
    found = freeze.compared(by_directory, second(tmp_path, 0.50001))
    assert not found["agree_to_1e-6"] and len(found["numbers_apart"]) == 1
    apart = found["numbers_apart"][0]
    assert apart["run"] == str(tmp_path / "R_s0" / "test_answers_own")
    assert apart["volume"] == "held_field6007_q0" and apart["score"] == "L.all"
    assert apart["difference"] == pytest.approx(1e-5) and set(apart) == {
        "run",
        "volume",
        "score",
        "difference",
    }
    fewer = second(tmp_path)
    del fewer["answers"][str(tmp_path / "rules" / "rule1_L.all" / "test_answers")]
    found = freeze.compared(by_directory, fewer)
    assert (
        not found["agree_to_1e-6"] and len(found["directories_without_a_second_score"]) == 1
    )
    assert not freeze.compared({}, second(tmp_path))["agree_to_1e-6"]


def test_a_score_that_one_scorer_does_not_give_is_a_disagreement(tmp_path: Path) -> None:
    by_directory = freeze.per_volume_by_directory(tmp_path, gathered(tmp_path))
    # the second scorer has no K3 where the harness has one
    lacking = second(tmp_path)
    del lacking["answers"][str(tmp_path / "R_s0" / "test_answers_own")]["held_field6007_q0"][
        "K3"
    ]
    found = freeze.compared(by_directory, lacking)
    assert not found["agree_to_1e-6"]
    assert [one["score"] for one in found["numbers_apart"]] == ["K3"]
    assert found["numbers_apart"][0]["difference"] == "one scorer gives no number"
    # a number by one scorer and none by the other
    half = second(tmp_path)
    half["answers"][str(tmp_path / "R_s0" / "test_answers_own")]["held_field6007_q0"][
        "U.all"
    ] = 0.3
    assert not freeze.compared(by_directory, half)["agree_to_1e-6"]
    # a whole volume without a second score
    none = second(tmp_path)
    none["answers"][str(tmp_path / "R_s0" / "test_answers_own")] = {}
    found = freeze.compared(by_directory, none)
    assert not found["agree_to_1e-6"] and len(found["numbers_apart"]) == 3
    # addendum 2, section 2: it counts both ways. A score that the second scorer gives
    # and the harness does not is a disagreement too
    more = second(tmp_path)
    more["answers"][str(tmp_path / "R_s0" / "test_answers_own")]["held_field6007_q0"][
        "Kv"
    ] = 1.0
    found = freeze.compared(by_directory, more)
    assert not found["agree_to_1e-6"]
    assert found["numbers_apart"] == [
        {
            "run": str(tmp_path / "R_s0" / "test_answers_own"),
            "volume": "held_field6007_q0",
            "score": "Kv",
            "difference": "one scorer gives no number",
        }
    ]
    # a volume, and a directory of answers, that the second scorer alone scored
    other = second(tmp_path)
    other["answers"][str(tmp_path / "R_s0" / "test_answers_own")]["held_field6008_q0"] = {
        "L.all": 0.5
    }
    found = freeze.compared(by_directory, other)
    assert not found["agree_to_1e-6"]
    assert [(one["volume"], one["score"]) for one in found["numbers_apart"]] == [
        ("held_field6008_q0", "L.all")
    ]
    alone = second(tmp_path)
    alone["answers"][str(tmp_path / "X_s0" / "test_answers_own")] = {"v": {"L.all": 0.5}}
    found = freeze.compared(by_directory, alone)
    assert not found["agree_to_1e-6"]
    assert found["directories_that_the_second_scorer_alone_scored"] == [
        str(tmp_path / "X_s0" / "test_answers_own")
    ]


def test_the_rates_beside_e_are_counted_and_are_no_disagreement(tmp_path: Path) -> None:
    by_directory = freeze.per_volume_by_directory(tmp_path, gathered(tmp_path))
    directory = str(tmp_path / "R_s0" / "test_answers_own")
    by_directory[directory]["held_field6007_q0"]["e_pooled.L"] = 0.25
    beside = second(tmp_path)
    beside["answers"][directory]["held_field6007_q0"]["e_pooled.L"] = 0.26
    found = freeze.compared(by_directory, beside)
    assert found["agree_to_1e-6"]
    assert found["beside_e_read_by_no_rule"]["numbers_compared"] == 1
    assert found["beside_e_read_by_no_rule"]["largest_difference"] == pytest.approx(0.01)


SECRET = 0.123456


def made_up_runs(runs: Path, l_by_the_second: float = SECRET, cells: bool = True) -> None:
    """Runs as the queue leaves them, with made-up numbers: arm R and arm R0, each with
    weights, answers on the threshold field, answers on the test volumes and a record."""
    answers = {}
    for arm in ("R", "R0"):
        run = runs / f"{arm}_s0"
        for folder in ("answers_own", "test_answers_own"):
            (run / folder).mkdir(parents=True)
            (run / folder / "held_field6007_q0.npz").write_bytes(f"{arm} {folder}".encode())
        (run / "weights.pt").write_bytes(f"weights of {arm}".encode())
        numbers = {"L.all": SECRET, "U.all": 0.25, "K3": 0.75, "K2": 0.5}
        record = {
            "arm": arm,
            "threshold": {"own": {"thresholds": {"L": 0.5, "U": 0.45}}},
            "test": {
                "by_threshold_set": {
                    "own": {"main": numbers, "per_volume": {"held_field6007_q0.npz": numbers}}
                }
            },
        }
        (run / "record.json").write_text(json.dumps(record))
        answers[str(run / "test_answers_own")] = {
            "held_field6007_q0": {
                **numbers,
                "L.all": l_by_the_second if arm == "R0" else SECRET,
            }
        }
    how = freeze.MADE_BY_ITSELF if cells else "read from the truth file"
    (runs / "scores_second.json").write_text(
        json.dumps({"answers": answers, "shown": {"6007": how, "6008": how}})
    )


def test_the_freeze_ends_the_queue_where_the_two_scorers_agree(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    made_up_runs(tmp_path)
    ended, lines = freeze.freeze(tmp_path)
    assert (
        ended and (tmp_path / "QUEUE_ENDED").exists() and (tmp_path / "scores.json").exists()
    )
    assert not (tmp_path / "SCORERS_DISAGREE.json").exists()
    assert str(SECRET) not in "\n".join(lines)
    frozen = json.loads((tmp_path / "freeze.json").read_text())
    assert frozen["queue_ended"] and frozen["two_scorers"]["agree"]
    assert frozen["two_scorers"]["numbers_compared"] == 8
    # stage R reads R or R0 by what the real files hold: the freeze holds both alike
    for arm in ("R", "R0"):
        for name in (
            "weights.pt",
            "record.json",
            "answers_own/held_field6007_q0.npz",
            "test_answers_own/held_field6007_q0.npz",
        ):
            path = tmp_path / f"{arm}_s0" / name
            assert frozen["files"][f"{arm}_s0/{name}"] == places.sha256_of(path)
    monkeypatch.setattr("sys.argv", ["print_scores.py"])
    assert print_scores.main() == 0
    assert "R0_s0, own" in capsys.readouterr().out


def test_where_the_two_scorers_disagree_the_queue_has_not_ended_and_no_score_is_printed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    # first gate, fault 8
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    monkeypatch.setattr("sys.argv", ["print_scores.py"])
    made_up_runs(tmp_path, l_by_the_second=SECRET + 0.001)
    ended, lines = freeze.freeze(tmp_path)
    said = "\n".join(lines)
    assert not ended and not (tmp_path / "QUEUE_ENDED").exists()
    assert not (tmp_path / "scores.json").exists() and not (tmp_path / "freeze.json").exists()
    # the disagreement is printed with its run, its volume, its score and its size
    assert "THE QUEUE HAS NOT ENDED" in said
    assert (
        f"run {tmp_path / 'R0_s0' / 'test_answers_own'}, volume held_field6007_q0, L.all"
        in said
    )
    assert "differs by 0.001" in said
    assert str(SECRET) not in said and "0.124" not in said
    held = json.loads((tmp_path / "SCORERS_DISAGREE.json").read_text())
    assert [one["score"] for one in held["numbers_apart"]] == ["L.all"]
    assert str(SECRET) not in (tmp_path / "SCORERS_DISAGREE.json").read_text()
    # the digests of weights and answers are kept all the same
    kept = [path for path in tmp_path.glob("freeze_not_ended_*.json")]
    assert len(kept) == 1
    frozen = json.loads(kept[0].read_text())
    assert not frozen["queue_ended"] and "R0_s0/weights.pt" in frozen["files"]
    assert freeze.main() == 1
    # the command that prints scores prints none
    capsys.readouterr()
    assert print_scores.main() == 2
    printed = capsys.readouterr().out
    assert "has not ended" in printed and str(SECRET) not in printed
    # ... also if somebody writes the file QUEUE_ENDED by hand
    (tmp_path / "QUEUE_ENDED").write_text("by hand\n")
    assert print_scores.main() == 2
    assert str(SECRET) not in capsys.readouterr().out
    # and no making of the reading was run on these records (amendment A23, point 2)
    assert not (tmp_path / print_scores.MAKINGS_FOLDER).exists()
    # once the two agree, a new freeze ends the queue and takes the old word away
    made_up = json.loads((tmp_path / "scores_second.json").read_text())
    for volumes in made_up["answers"].values():
        volumes["held_field6007_q0"]["L.all"] = SECRET
    (tmp_path / "scores_second.json").write_text(json.dumps(made_up))
    (tmp_path / "QUEUE_ENDED").unlink()
    ended, _ = freeze.freeze(tmp_path)
    assert ended and not (tmp_path / "SCORERS_DISAGREE.json").exists()
    assert print_scores.main() == 0
    assert "0.1235" in capsys.readouterr().out


def test_no_second_scorer_or_one_that_read_the_mask_is_no_agreement(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    # protocol, section 6: the second scorer runs the instrument's cells for 3.3 by itself
    made_up_runs(tmp_path, cells=False)
    ended, lines = freeze.freeze(tmp_path)
    assert not ended and not (tmp_path / "QUEUE_ENDED").exists()
    assert "did not make" in "\n".join(lines)
    (tmp_path / "scores_second.json").unlink()
    ended, lines = freeze.freeze(tmp_path)
    assert not ended and "no scores of the second scorer" in "\n".join(lines)
    assert not (tmp_path / "QUEUE_ENDED").exists() and not (tmp_path / "scores.json").exists()
