"""Tests of what holds the harness together: the volumes of the protocol, the guard on
what a process may open, the order of the queue and the word "trained out"."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pytest

import data
import gate
import places
import run_queue


def test_the_222_volumes_of_the_protocol_and_its_addendum() -> None:
    rows = places.needed_volumes()
    assert len(rows) == 222
    assert Counter(row["set"] for row in rows) == {
        "training": 120 + 15,
        "training of N": 30,
        "threshold": 24 + 3,
        "threshold of N": 6,
        "test, main": 12,
        "test, own family": 12,
    }
    assert len({(row["family"], row["field"], row["q"]) for row in rows}) == 222
    without_tails = [row for row in rows if row["family"] == "random_notail"]
    assert {row["field"] for row in without_tails} == {6001, 6002, 6003, 6004, 6005, 6006}
    assert {row["q"] for row in without_tails} == {1, 3, 5} and len(without_tails) == 18
    assert [places.family_of("R0", q) for q in range(6)] == ["random", "random_notail"] * 3
    assert {places.family_of("R", q) for q in range(6)} == {"random"}
    assert not any(row["field"] in places.EYES_TEST for row in without_tails)
    main = [row for row in rows if row["set"] == "test, main"]
    assert {row["family"] for row in main} == {"held"} and {row["field"] for row in main} == {
        6007,
        6008,
    }


def test_the_arms_of_the_protocol() -> None:
    assert {arm: spec["number"] for arm, spec in places.ARMS.items()} == {
        "R": 0,
        "N": 1,
        "X": 2,
        "Z": 3,
        "H": 4,
        "2D-V": 5,
        "2D-P": 6,
        "R0": 7,
    }
    assert places.READINGS["S3"] == ("R", "Z", "X") and places.READINGS["S5"] == ("R", "2D-V")
    assert not any("R0" in arms for arms in places.READINGS.values())
    assert places.ARMS["N"]["fields"] == (7001, 7002, 7003, 7004, 7005)
    assert places.ARMS["N"]["threshold"] == 7006 and places.ARMS["H"]["family"] == "held"
    assert (
        places.THRESHOLDS[0] == 0.05
        and places.THRESHOLDS[-1] == 0.95
        and len(places.THRESHOLDS) == 19
    )


def test_closed_places_are_refused_and_open_ones_are_not() -> None:
    octa = places.SCRATCH / "octa"
    closed = [
        octa / "eval" / "runs" / "any.json",
        octa / "eval" / "results.json",
        octa / "eval" / "results_dev.md",
        octa / "eval" / "larger" / "build" / "results.md",
        octa / "eval" / "larger" / "build" / "runs" / "x" / "record.json",
        octa / "eval" / "code" / "check_protocol.py",
        octa / "eval" / "cache" / "x.npy",
        octa / "round3" / "nfl2" / "x",
        octa / "data" / "OCTA-500" / "x.bmp",
        places.SCRATCH / "three_d" / "depth_forms" / "measure" / "x.npy",
        places.HARNESS / "runs_trial" / "R_s0_20" / "record.json",
        places.HARNESS / "rules_trial.log",
        places.HARNESS / "kept_for_the_record" / "inputs_of_the_trial_of_0358" / "moved.json",
        Path.home() / ".cache" / "vivarium_eye_vessels" / "hrf" / "x.png",
    ]
    for role in ("train", "score", "make", "gate"):
        for path in closed:
            assert places.refusal(str(path), role), (role, path)
    for path in (
        places.NETWORKS / "eye6001_3mm_fovea.json",
        places.MODELS_2D,
        places.cache_root() / "volumes" / "random" / "field6001_q0.npz",
        places.cache_root() / "truth" / "field6006.npz",
        places.EXP / "protocol" / "depth_over_width.py",
    ):
        assert places.refusal(str(path), "train") is None, path


def test_a_file_of_a_test_eye_is_for_the_scoring_code_only() -> None:
    for name in (
        "volumes/held/field6007_q3.npz",
        "truth/field6008.npz",
        "pictures/field6007_q0.npy",
    ):
        path = str(places.cache_root() / name)
        assert places.refusal(path, "train")
        assert places.refusal(path, "score") is None
    assert places.refusal(str(places.NETWORKS / "eye6008_3mm_fovea_nodes.parquet"), "train")
    assert (
        places.refusal(str(places.cache_root() / "truth" / "field6006.npz"), "train") is None
    )
    assert (
        places.refusal(str(places.cache_root() / "truth" / "field60070.npz"), "train") is None
    )


def test_the_loader_hands_a_test_eye_to_the_scoring_code_only(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for role, purpose, allowed in (
        ("train", "train", False),
        ("train", "threshold", False),
        ("train", "score", False),
        ("score", "train", False),
        ("score", "score", True),
        ("none", "score", False),
    ):
        monkeypatch.setattr(places, "ROLE", role)
        for field in places.EYES_TEST:
            if allowed:
                data.allowed(field, purpose)
            else:
                with pytest.raises(PermissionError):
                    data.allowed(field, purpose)
        data.allowed(6006, purpose)
        data.allowed(7001, purpose)
    with pytest.raises(ValueError):
        data.allowed(6001, "look")


def test_the_text_of_the_harness_names_the_test_purpose_in_the_scoring_code_only() -> None:
    found = gate.step_test_eyes_in_the_text()
    assert found["passes"], found
    assert set(found["functions_that_name_the_purpose_score"]) == {"evaluate.py", "rules.py"}


def names(cut: int = 0) -> list[str]:
    return [job["name"] for job in run_queue.plan(cut)]


def test_the_order_of_the_queue(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    listed = names()
    assert listed[0] == "rules: search on eye 6006"
    assert listed[1:7] == [
        f"train {arm}_s{seed}" for arm in ("2D-V", "2D-P") for seed in (0, 1, 2)
    ]
    three = ("R", "H", "N", "Z", "X", "R0")
    assert listed[7:13] == [f"train {arm}_s0" for arm in three]
    assert listed[13:21] == [f"train {arm}_s0_4000" for arm in three + ("2D-V", "2D-P")]
    assert listed[21] == "the word 'trained out' at 2,000 steps"
    assert listed[22:34] == [f"train {arm}_s{seed}" for seed in (1, 2) for arm in three]
    assert len(listed) == 35 and "follow" in listed[34]
    assert not any(job["done"] for job in run_queue.plan())
    assert {job["nice"] for job in run_queue.plan() if job["kind"] == "train"} == {5}


def test_the_cuts_in_the_order_of_the_protocol(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    assert names(1) == names(0)
    assert not any("2D-P" in name for name in names(2)) and any(
        "2D-V_s2" in name for name in names(2)
    )
    assert not any(
        name.startswith("train X") for name in names(3)
    ) and "train R0_s2" in names(3)
    assert not any(
        name.startswith("train R0") for name in names(4)
    ) and "train Z_s2" in names(4)
    assert (
        "train Z_s0" in names(5) and "train Z_s1" not in names(5) and "train N_s2" in names(5)
    )
    assert "train N_s0" in names(6) and "train N_s1" not in names(6)
    for cut in range(7):
        for arm in ("R", "H"):
            assert all(f"train {arm}_s{seed}" in names(cut) for seed in (0, 1, 2))
            assert f"train {arm}_s0_4000" in names(cut)
        assert "train 2D-V_s0" in names(cut) and names(cut)[0].startswith("rules")


def write_record(runs: Path, name: str, loss: float) -> None:
    (runs / name).mkdir(parents=True, exist_ok=True)
    record = {"finished": "now", "fixed_windows_lumen_loss": loss, "arm": name.split("_")[0]}
    (runs / name / "record.json").write_text(json.dumps(record))


def test_the_word_trained_out_and_what_follows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    arms = ("R", "H", "N", "Z", "X", "R0", "2D-V", "2D-P")
    for arm in arms:
        write_record(tmp_path, f"{arm}_s0", 1.0)
        write_record(tmp_path, f"{arm}_s0_4000", 0.96)
    write_record(tmp_path, "X_s0_4000", 0.94)
    words = run_queue.trained_out_words(2000, 4000, arms)
    assert words["R"]["word"] == "trained out" and words["X"]["word"] == "not trained out"
    assert words["X"]["ratio"] == pytest.approx(0.94)
    assert (
        run_queue.run_job(next(job for job in run_queue.plan() if job["kind"] == "word")) == 0
    )
    listed = names()
    # X enters the readings S2x (with R) and S3 (with R and Z): the three are trained again
    for name in ("train R_s1_4000", "train R_s2_4000", "train X_s1_4000", "train Z_s2_4000"):
        assert name in listed
    assert (
        "train R_s0_8000" in listed
        and "train X_s0_8000" in listed
        and "train Z_s0_8000" in listed
    )
    assert "train H_s1_4000" not in listed and "train N_s0_8000" not in listed
    assert "train R0_s1_4000" not in listed
    assert "the word 'trained out' at 4,000 steps" in listed
    assert listed.index("thresholds 2D-V_s0") < listed.index("rules: the test eyes")
    assert listed.index("rules: the test eyes") < listed.index("test eyes R_s0")
    assert listed[-2:] == ["the second scorer", "the freeze"]
    assert "thresholds R_s1_4000" in listed and "test eyes X_s2_4000" in listed


def test_arm_r0_not_trained_out_is_trained_again_by_itself(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    for arm in ("R", "H", "N", "Z", "X", "R0", "2D-V", "2D-P"):
        write_record(tmp_path, f"{arm}_s0", 1.0)
        write_record(tmp_path, f"{arm}_s0_4000", 0.5 if arm == "R0" else 1.0)
    assert (
        run_queue.run_job(next(job for job in run_queue.plan() if job["kind"] == "word")) == 0
    )
    again = [
        name
        for name in names()
        if name.startswith("train ")
        and name.endswith(("_4000", "_8000"))
        and "_s0_4000" not in name
    ]
    assert again == ["train R0_s1_4000", "train R0_s2_4000", "train R0_s0_8000"]


def test_cuts_by_a_budget_of_hours(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path / "runs"))
    monkeypatch.setattr(run_queue, "BUDGET", tmp_path / "budget.txt")
    assert run_queue.decided_cut(0) == 0 and run_queue.decided_cut(2) == 2
    (tmp_path / "budget.txt").write_text("100000\n")
    assert run_queue.decided_cut(0) == 0
    whole = run_queue.seconds_planned(run_queue.plan(0), 0)
    least = run_queue.seconds_planned(run_queue.plan(6), 6)
    assert 0 < least < whole
    (tmp_path / "budget.txt").write_text(f"{(whole + least) / 2 / 3600.0}\n")
    (tmp_path / "runs" / "cut.json").unlink()
    cut = run_queue.decided_cut(0)
    assert 0 < cut <= 6
    assert run_queue.seconds_planned(run_queue.plan(cut), cut) <= (whole + least) / 2
    assert (
        run_queue.seconds_planned(run_queue.plan(cut - 1), cut - 1) > (whole + least) / 2 - 5
    )
    # a cut that was taken stays, and nothing is cut after the first job on the test eyes
    (tmp_path / "budget.txt").write_text("100000\n")
    assert run_queue.decided_cut(0) == cut
    (tmp_path / "budget.txt").write_text("0.001\n")
    assert run_queue.decided_cut(0) == 6


def test_every_read_of_a_test_eye_is_listed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    log = tmp_path / "torch_processes.log"
    monkeypatch.setattr(places, "TORCH_LOG", log)
    lines = [
        "2026-12-05T03:49:24Z pid 1 train.py R 0 --fields 6001 --scans 0,1 --steps 20",
        "2026-12-05T03:58:07Z pid 2 evaluate.py test runs_trial/R_s0_20 --fields 6007 --scans 0 --main-only",
        "2026-12-05T03:58:46Z pid 3 rules.py test --fields 6007 --scans 0",
        "2026-12-05T04:15:38Z pid 4 evaluate.py test /x/gate/trial_few/R_trial --scans 0 --fields 6006 --main-only",
        "2026-12-05T04:15:24Z pid 5 evaluate.py threshold /x/gate/trial_few/R_trial --scans 0",
    ]
    log.write_text("\n".join(lines) + "\n")
    found = gate.step_reads_of_a_test_eye()
    assert found["passes"] and len(found["reads_of_a_test_eye"]) == 2
    assert all(read["of_the_trial_of_0358"] for read in found["reads_of_a_test_eye"])
    for more in (
        "2026-12-05T05:00:00Z pid 6 /x/harness/evaluate.py test /x/harness/runs/R_s0",
        "2026-12-05T05:00:00Z pid 7 rules.py test --fields 6006,6008",
    ):
        log.write_text("\n".join(lines + [more]) + "\n")
        found = gate.step_reads_of_a_test_eye()
        assert (
            not found["passes"]
            and len(found["faults"]) == 1
            and len(found["reads_of_a_test_eye"]) == 3
        )


def test_a_run_without_a_twin_is_not_checked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    write_record(tmp_path, "R_s0", 1.0)
    assert run_queue.trained_out_words(2000, 4000, ("R",))["R"]["word"] == "not checked"


def test_the_queue_does_not_start_without_the_whole_gate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(places, "GATE", tmp_path)
    assert "does not exist" in (run_queue.gate_allows() or "")
    (tmp_path / "gate.json").write_text(
        json.dumps({"passes": True, "few_volumes_only": True})
    )
    assert "few volumes" in (run_queue.gate_allows() or "")
    (tmp_path / "gate.json").write_text(json.dumps({"passes": False}))
    assert "did not pass" in (run_queue.gate_allows() or "")
