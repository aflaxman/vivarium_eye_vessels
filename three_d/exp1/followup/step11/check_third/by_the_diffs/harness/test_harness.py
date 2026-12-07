"""Tests of what holds the harness together: the volumes of the protocol, the guard on
what a process may open, the order of the queue and the word "trained out"."""

from __future__ import annotations

import hashlib
import json
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np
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
    monkeypatch.setenv("EXP3D_JOB", places.QUEUE_JOB + "test eyes R_s0")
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
    # amendment A14: the scoring code reads a test eye as a job of the queue only; a
    # command run by hand and a job of a trial queue are refused
    monkeypatch.setattr(places, "ROLE", "score")
    for mark in (None, "", "trial queue: test eyes R_s0", "by hand"):
        if mark is None:
            monkeypatch.delenv("EXP3D_JOB", raising=False)
        else:
            monkeypatch.setenv("EXP3D_JOB", mark)
        assert not places.is_a_job_of_the_queue()
        for field in places.EYES_TEST:
            with pytest.raises(PermissionError):
                data.allowed(field, "score")
        data.allowed(6006, "score")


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
    assert run_queue.decided_cut() == 0
    # before the first start the answer is what a start now would give
    (tmp_path / "budget.txt").write_text("100000\n")
    assert run_queue.decided_cut(write=False) == 0
    whole = run_queue.seconds_planned(run_queue.plan(0), 0)
    least = run_queue.seconds_planned(run_queue.plan(6), 6)
    assert 0 < least < whole
    (tmp_path / "budget.txt").write_text(f"{(whole + least) / 2 / 3600.0}\n")
    start = run_queue.write_first_start()
    assert start["budget_stood"]
    assert abs(start["budget_hours"] * 3600.0 - (whole + least) / 2) < 1.0
    cut = run_queue.decided_cut()
    assert 0 < cut <= 6
    assert run_queue.seconds_planned(run_queue.plan(cut), cut) <= (whole + least) / 2
    assert (
        run_queue.seconds_planned(run_queue.plan(cut - 1), cut - 1) > (whole + least) / 2 - 5
    )
    assert json.loads((tmp_path / "runs" / "cut.json").read_text())["cut"] == cut
    # a cut that was taken stays, and the hours are those of the first start
    (tmp_path / "budget.txt").write_text("100000\n")
    assert run_queue.decided_cut() == cut
    (tmp_path / "budget.txt").write_text("0.001\n")
    assert run_queue.decided_cut() == cut
    # when the hours of the first start have run out, everything that can be cut is cut
    record = tmp_path / "runs" / run_queue.FIRST_START
    held = json.loads(record.read_text())
    held["queue_started_s"] -= 1e7
    record.write_text(json.dumps(held))
    assert run_queue.decided_cut() == 6


def test_without_the_budget_file_nothing_is_cut(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # addendum 1, A.15, point 4: the hours stand in harness/budget.txt, or nowhere
    assert run_queue.BUDGET == places.HARNESS / "budget.txt"
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path / "runs"))
    monkeypatch.setattr(run_queue, "BUDGET", tmp_path / "budget.txt")
    assert run_queue.decided_cut() == 0
    assert not (tmp_path / "runs" / "cut.json").exists()
    assert len(run_queue.plan(run_queue.decided_cut())) == len(run_queue.plan(0))


def test_a_cut_is_decided_before_the_test_eyes_are_read_and_never_after(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    runs = tmp_path / "runs"
    runs.mkdir()
    monkeypatch.setenv("EXP3D_RUNS", str(runs))
    monkeypatch.setattr(run_queue, "BUDGET", tmp_path / "budget.txt")
    assert run_queue.test_eyes_begun() is None
    # the first job on the test eyes started with two cuts in force
    (runs / "test_eyes_begun.json").write_text(json.dumps({"cut": 2, "written": "then"}))
    assert run_queue.decided_cut() == 2
    # no hours change that afterwards, up or down
    (tmp_path / "budget.txt").write_text("0.001\n")
    assert run_queue.decided_cut() == 2
    (tmp_path / "budget.txt").write_text("100000\n")
    assert run_queue.decided_cut() == 2
    assert not (runs / "cut.json").exists()


def test_the_bounds_on_the_disk_stand_in_one_place(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # amendment A15, point 1
    assert places.MOST_MEGABYTES == 950.0 and places.LEAST_FREE_GB_BEFORE_A_JOB == 8.1
    assert places.LEAST_FREE_GB_TO_WRITE == 8.3
    for name in ("run_queue.py", "make_cache.py", "gate.py", "freeze.py"):
        text = (places.HARNESS / name).read_text()
        for number in ("470", "950", "8.1", "8.3", "8.5", "0.5 GB"):
            assert number not in text, (name, number)
    monkeypatch.setattr(places, "megabytes", lambda folder: 949.0)
    monkeypatch.setattr(places, "free_gb", lambda path: 8.2)
    assert run_queue.disk_refusal() is None
    monkeypatch.setattr(places, "megabytes", lambda folder: 951.0)
    assert "951 MB" in (run_queue.disk_refusal() or "")
    monkeypatch.setattr(places, "megabytes", lambda folder: 100.0)
    monkeypatch.setattr(places, "free_gb", lambda path: 8.05)
    assert "8.05 GB free" in (run_queue.disk_refusal() or "")


def test_the_walk_over_the_folder_survives_a_file_that_vanishes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # first gate, fault 14
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "kept.bin").write_bytes(b"x" * 2_000_000)
    (tmp_path / "a" / "gone.bin").write_bytes(b"x" * 1_000_000)
    (tmp_path / "dangling").symlink_to(tmp_path / "nowhere")
    assert places.megabytes(tmp_path) == pytest.approx(3.0, abs=0.01)
    real = os.lstat

    def vanishing(path: str, *args: object, **kwargs: object) -> os.stat_result:
        if str(path).endswith("gone.bin"):
            raise FileNotFoundError(path)
        return real(path, *args, **kwargs)

    monkeypatch.setattr(os, "lstat", vanishing)
    assert places.megabytes(tmp_path) == pytest.approx(2.0, abs=0.01)
    assert places.megabytes(tmp_path / "not there") == 0.0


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


def test_the_start_of_the_queue_holds_what_stands_against_what_the_gate_saw(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # first gate, faults 7 and 9: the addenda, the maker, the cache's list and index
    cache = tmp_path / "cache"
    (cache / "truth").mkdir(parents=True)
    (cache / "truth" / "field6001.npz").write_bytes(b"made-up bytes")
    listed = {"files": {"truth/field6001.npz": hashlib.sha256(b"made-up bytes").hexdigest()}}
    (cache / "digests.json").write_text(json.dumps(listed))
    (cache / "index.csv").write_text("file\n")
    monkeypatch.setattr(places, "GATE", tmp_path)
    monkeypatch.setenv("EXP3D_CACHE", str(cache))
    in_force = places.addenda_in_force()
    assert in_force, "this test needs an addendum with its digest file"
    ready = tmp_path / "READY_FOR_THE_CACHE.md"
    ready.write_text(
        f"protocol.md {places.PROTOCOL_SHA256}\n"
        + "".join(f"{entry['file']} {entry['sha256']}\n" for entry in in_force)
    )
    monkeypatch.setattr(places, "READY", ready)
    seen = {
        "passes": True,
        "few_volumes_only": False,
        "protocol_sha256": places.sha256_of(places.PROTOCOL),
        "addenda_in_force": in_force,
        "ready_for_the_cache_sha256": places.sha256_of(ready),
        "maker_sha256": places.maker_digest()["maker_sha256"],
        "cache_digests_sha256": places.sha256_of(cache / "digests.json"),
        "cache_index_sha256": places.sha256_of(cache / "index.csv"),
    }

    def allows(**changed: object) -> str | None:
        (tmp_path / "gate.json").write_text(json.dumps({**seen, **changed}))
        return run_queue.gate_allows()

    assert allows() is None
    # amendment A22, point 3: the bytes of the cache against the cache's own list
    (cache / "truth" / "field6001.npz").write_bytes(b"made-up bytez")
    refused = allows() or ""
    assert "another SHA-256 than the list names: truth/field6001.npz" in refused
    (cache / "truth" / "field6001.npz").unlink()
    assert "missing: truth/field6001.npz" in (allows() or "")
    (cache / "truth" / "field6001.npz").write_bytes(b"made-up bytes")
    assert allows() is None
    # an addendum that was fixed after the gate: the gate saw none, or another text
    assert "addenda" in (allows(addenda_in_force=[]) or "")
    other = [{**in_force[0], "sha256": "0" * 64}] + in_force[1:]
    assert "addenda" in (allows(addenda_in_force=other) or "")
    more = in_force + [{"file": "addendum_99.md", "sha256": "1" * 64}]
    assert "addenda" in (allows(addenda_in_force=more) or "")
    assert "maker" in (allows(maker_sha256="0" * 64) or "")
    assert "cache" in (allows(cache_digests_sha256="0" * 64) or "")
    assert "index" in (allows(cache_index_sha256="0" * 64) or "")
    assert "protocol" in (allows(protocol_sha256="0" * 64) or "")
    # the coordinator's file: another file than the gate saw, or one that names another
    # set of addenda than the digest files beside the protocol
    assert "READY" in (allows(ready_for_the_cache_sha256="0" * 64) or "")
    ready.write_text(ready.read_text() + "addendum_99.md " + "1" * 64 + "\n")
    assert "addendum [99]" in (allows() or "")
    ready.unlink()
    assert "does not exist" in (allows() or "")


def write_volume(path: Path, physics: dict, seed: int = 0) -> str:
    """A made-up volume file with a ``physics`` text; returns the digest of its bytes."""
    volume = np.random.default_rng(seed).integers(0, 255, (2, 4, 4)).astype(np.uint8)
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez(path, volume=volume, physics=np.array(json.dumps(physics)))
    return hashlib.sha256(volume.tobytes()).hexdigest()


def test_the_gate_holds_the_makers_table_and_code_against_the_cache(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # addendum 1, E; first gate, faults 4 and 7
    in_force = places.addenda_in_force()
    assert in_force, "this test needs an addendum with its digest file"
    maker, cache = tmp_path / "volumes", tmp_path / "cache"
    maker.mkdir()
    cache.mkdir()
    monkeypatch.setattr(places, "VOLUMES_CODE", maker)
    monkeypatch.setenv("EXP3D_CACHE", str(cache))
    table, code = maker / "families.json", maker / "volumes.py"
    code.write_text("# the maker as it stands\n")
    named = [{"file": entry["file"], "sha256": entry["sha256"]} for entry in in_force]

    def cache_made_now(table_digest: str | None = None) -> None:
        now = places.maker_digest()
        physics = {"maker_sha256": now["maker_sha256"], "table_is_the_file": True}
        rows = ["file,field,sha256,maker_sha256,table_is_the_file"]
        for field in (6001, 6007):
            name = f"volumes/random/field{field}_q0.npz"
            if field == 6001:
                write_volume(cache / name, physics)
            rows.append(f"{name},{field},x,{now['maker_sha256']},True")
        (cache / "index.csv").write_text("\n".join(rows) + "\n")
        listed = {"families_table_sha256": table_digest or now["table_sha256"], "maker": now}
        (cache / "digests.json").write_text(json.dumps(listed))

    # a table that names no addendum, as version 2 of the protocol had it
    table.write_text(json.dumps({"addenda_in_force": []}))
    cache_made_now()
    found = gate.step_maker_table()
    assert not found["passes"]
    assert found["addenda_in_force_that_the_table_does_not_name"] == [
        entry["file"] for entry in in_force
    ]
    # a table that names every addendum by its digest, and a cache made by this maker
    table.write_text(json.dumps({"addenda_in_force": named}))
    cache_made_now()
    found = gate.step_maker_table()
    assert found["passes"], found
    assert found["volumes_in_the_index"] == 2
    # the file of the test eye is in the index and not on disk here: the gate opens none
    assert not (cache / "volumes" / "random" / "field6007_q0.npz").exists()
    # the same table, and a cache whose list names another table
    cache_made_now("0" * 64)
    assert not gate.step_maker_table()["passes"]
    # the code of the maker changed after the cache was made (the table did not)
    cache_made_now()
    code.write_text("# the maker, changed after the cache\n")
    found = gate.step_maker_table()
    assert not found["passes"]
    assert len(found["rows_of_the_index_by_another_maker"]) == 2
    assert found["volumes_whose_physics_names_another_maker"] == [
        "volumes/random/field6001_q0.npz"
    ]
    # an index that names the maker as it stands, over a volume made by the old one
    now = places.maker_digest()
    text = (cache / "index.csv").read_text()
    old = text.splitlines()[1].split(",")[3]
    (cache / "index.csv").write_text(text.replace(old, now["maker_sha256"]))
    (cache / "digests.json").write_text(
        json.dumps({"families_table_sha256": now["table_sha256"], "maker": now})
    )
    found = gate.step_maker_table()
    assert not found["passes"] and not found["rows_of_the_index_by_another_maker"]
    assert found["volumes_whose_physics_names_another_maker"]
    # a volume made with a table that was changed in memory
    cache_made_now()
    write_volume(
        cache / "volumes" / "random" / "field6001_q0.npz",
        {"maker_sha256": places.maker_digest()["maker_sha256"], "table_is_the_file": False},
    )
    assert not gate.step_maker_table()["passes"]
    # no list of the cache at all
    cache_made_now()
    assert gate.step_maker_table()["passes"]
    (cache / "digests.json").unlink()
    assert not gate.step_maker_table()["passes"]


def test_the_harness_forms_the_makers_digest_as_the_maker_does() -> None:
    pytest.importorskip("vivarium_eye_vessels.octa", reason="needs the instrument's Python")
    sys.path.insert(0, str(places.VOLUMES_CODE))
    try:
        import volumes
    finally:
        sys.path.remove(str(places.VOLUMES_CODE))
    assert places.maker_digest() == volumes.maker_digest()
    assert set(places.CACHE_FAMILIES) == set(volumes.FAMILIES)
    assert not places.addenda_the_table_does_not_name()


def checked(family: str, q: int, passes: dict, parts: dict, digest: str = "d") -> dict:
    return {
        "family": family,
        "q": q,
        "passes": passes,
        "passes_by_part": parts,
        "digests": {"volume": digest, "tail_free": "t"},
        "counts": {},
        "checks": {
            "C1": {"pairs_read": 12},
            "C2": {"pairs_of_neighbours_read": 18, "pairs_three_apart_read": 13},
        },
    }


def rows_as_the_addendum_asks() -> list[dict]:
    good = {"C1": True, "C2": True, "C3": True, "C4": True}
    bad = {"C1": False, "C2": False, "C3": False, "C4": False}
    all_parts = {"C2a": True, "C2b": True, "C2c": True, "C3i": True, "C3ii": True}
    rows = []
    for q in range(6):
        for family in ("fixed", "random", "held", "random_notail"):
            rows.append(checked(family, q, dict(good), dict(all_parts)))
        # as built passes the first half of C3 on this grid and fails the second
        parts = {"C2a": False, "C2b": False, "C2c": True, "C3i": True, "C3ii": False}
        rows.append(checked("as_built", q, dict(bad), parts))
    return rows


def test_the_gate_asks_as_built_to_fail_c3_by_its_second_half() -> None:
    # addendum 1, B.6 and E.3; first gate, faults 2 and 3
    rows = rows_as_the_addendum_asks()
    found = gate.verdict_of_the_checks(rows)
    assert found["passes"] and found["scans"] == 30
    assert found["as_built_fails_in_every_scan"] == {
        "C1": True,
        "C2": True,
        "C3": True,
        "C4": True,
        "C3 by its second half": True,
    }
    assert found["the_first_half_of_C3_alone_would_pass_as_built_in_scans"] == 6
    assert found["scans_without_tails_pass_printed_and_not_asked"]["C1"] == [True] * 6

    def changed(family: str, q: int, **new: dict) -> list[dict]:
        again = json.loads(json.dumps(rows))
        for row in again:
            if row["family"] == family and row["q"] == q:
                for key, value in new.items():
                    row[key].update(value)
        return again

    # as built passes C3 in one scan (version 2's check on eye 6006): the gate does not pass
    one = changed("as_built", 3, passes={"C3": True}, passes_by_part={"C3ii": True})
    assert not gate.verdict_of_the_checks(one)["passes"]
    # as built fails C3 by its first half only: not what the addendum asks
    one = changed("as_built", 3, passes_by_part={"C3i": False, "C3ii": True})
    found = gate.verdict_of_the_checks(one)
    assert not found["passes"] and found["as_built_fails_in_every_scan"]["C3"]
    assert not found["as_built_fails_in_every_scan"]["C3 by its second half"]
    # a drawn scan of a formed family fails a check: a fault of the range, no start
    for family, check in (("random", "C1"), ("held", "C2"), ("fixed", "C4")):
        one = changed(family, 5, passes={check: False})
        found = gate.verdict_of_the_checks(one)
        assert not found["passes"] and not found["fixed_random_held_pass_C1_to_C4"]
    # a scan without tails that fails is printed and not asked
    one = changed("random_notail", 1, passes={"C2": False})
    assert gate.verdict_of_the_checks(one)["passes"]
    # a family that was not made at all
    fewer = [row for row in rows if row["family"] != "held"]
    assert not gate.verdict_of_the_checks(fewer)["passes"]
    assert not gate.verdict_of_the_checks([])["passes"]


def test_the_gates_verdict_on_the_makers_own_rows_of_eye_6006() -> None:
    made = places.VOLUMES_CODE / "numbers_addendum_1" / "checks_eye_6006_q0_to_q5.json"
    if not made.exists():
        pytest.skip("the maker's rows of eye 6006 are not there")
    rows = json.loads(made.read_text())
    assert {row["eye"] for row in rows} == {places.EYE_THRESHOLD}
    found = gate.verdict_of_the_checks(rows)
    assert found["scans"] == 30 and not found["families_not_made"]
    assert set(found["passes_by_family_and_check"]) == set(places.CACHE_FAMILIES)
    assert set(found["passes_by_family_and_part"]["as_built"]) == {
        "C2a",
        "C2b",
        "C2c",
        "C3i",
        "C3ii",
    }


def test_the_cached_volumes_are_held_against_the_scans_that_are_checked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # first gate, fault 7
    monkeypatch.setenv("EXP3D_CACHE", str(tmp_path))
    rows = []
    for number, (family, q) in enumerate((("random", 0), ("held", 0), ("random_notail", 1))):
        path = places.volume_path(places.EYE_THRESHOLD, family, q)
        rows.append(checked(family, q, {}, {}, write_volume(path, {}, number)))
    rows.append(checked("random_notail", 0, {}, {}, "a scan that the cache does not hold"))
    found = gate.cached_against_made(rows, whole=False)
    assert found["passes"] and found["cached_volumes_held_against_the_scans_made"] == 3
    # a cached volume with other bytes than the scan that the maker makes now
    rows[1]["digests"]["volume"] = "0" * 64
    found = gate.cached_against_made(rows, whole=False)
    assert not found["passes"] and found["with_other_bytes"] == ["held_q0"]
    # the whole gate asks for every volume of eye 6006: 24 and 3 without tails
    rows[1]["digests"]["volume"] = rows[0]["digests"]["volume"]
    found = gate.cached_against_made(rows[:1] + rows[2:], whole=True)
    assert not found["passes"] and len(found["needed_and_not_held"]) == 27 - 2
    assert not gate.cached_against_made([], whole=False)["passes"]


def test_the_gate_finds_the_first_scans_whose_noise_is_drawn_anew() -> None:
    # amendment A17, point 4: among the eyes 6001 to 6005, in the order of the cache's list
    def row(family: str, field: int, q: int, r: str) -> tuple[str, dict[str, str]]:
        name = f"volumes/{family}/field{field}_q{q}.npz"
        return name, {"family": family, "field": str(field), "q": str(q), "noise_r": r}

    rows = dict(
        [
            row("random", 6001, 0, "0.51"),
            row("random", 6002, 3, "0.0"),
            row("random", 6002, 1, "0"),
            row("random", 6006, 0, "0.0"),  # the threshold eye is not among them
            row("random", 7001, 0, "0.0"),  # nor is a tube field
            row("random_notail", 6001, 1, "0.0"),  # nor a scan without tails
            row("held", 6005, 5, "0.0"),
            row("held", 6007, 0, "0.0"),  # nor a test eye
            row("fixed", 6001, 0, "0.6"),
            row("as_built", 6001, 0, ""),
        ]
    )
    assert gate.first_scans_with_noise_anew(rows) == {"random": (6002, 1), "held": (6005, 5)}
    fewer = {name: one for name, one in rows.items() if one["family"] != "held"}
    assert gate.first_scans_with_noise_anew(fewer) == {"random": (6002, 1), "held": None}
    assert gate.first_scans_with_noise_anew({}) == {"random": None, "held": None}


def test_the_count_that_decides_the_word_anatomy() -> None:
    # protocol, 2.8: the tube fields against the training eyes, within 10 %
    def rows(tubes: dict[int, int]) -> dict[str, dict[str, int]]:
        counted = {str(eye): {"class_voxels": 100_000} for eye in places.EYES_TRAIN}
        counted.update({str(field): {"class_voxels": n} for field, n in tubes.items()})
        return counted

    six = {field: 109_000 for field in range(7001, 7007)}
    found = gate.anatomy_count(rows(six))
    assert found["the_word_anatomy_may_be_used_for_R_against_N"] is True
    assert found["fields_are"] == "matched"
    assert found["mean_class_voxels"]["training_eyes_6001_to_6005"] == 100_000
    assert found["mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1"] == {
        "7001_to_7006": 0.09,
        "7001_to_7005": 0.09,
    }
    # the six lie inside and the five that train arm N do not: not matched
    found = gate.anatomy_count(
        rows({**{f: 112_000 for f in range(7001, 7006)}, 7006: 90_000})
    )
    assert found["within_10_percent_of_the_training_eyes"] == {
        "7001_to_7006": True,
        "7001_to_7005": False,
    }
    assert found["the_word_anatomy_may_be_used_for_R_against_N"] is False
    # fewer voxels count as more do
    found = gate.anatomy_count(rows({field: 89_000 for field in range(7001, 7007)}))
    assert found["fields_are"] == "not matched"
    # a cache of a few volumes says nothing
    found = gate.anatomy_count(rows({7001: 130_237}))
    assert str(found["the_word_anatomy_may_be_used_for_R_against_N"]).startswith("not said")
    assert found["tube_fields_counted"] == 1 and found["training_eyes_counted"] == 5


def test_what_the_gate_prints_by_the_addendum() -> None:
    # addendum 1, E.3; on the cache of a few volumes
    if not places.truth_path(places.EYE_THRESHOLD).exists():
        pytest.skip("the truth of eye 6006 is not in the cache")
    found = gate.step_printed()
    zeros = found["share_of_bytes_equal_to_0_in_the_training_volumes_of_R"]
    assert zeros["volumes"] >= 1 and len(zeros["by_sample"]) == places.SAMPLES
    assert 0.0 <= zeros["mean"] <= 1.0
    assert abs(zeros["mean"] - float(np.mean(zeros["by_sample"]))) < 1e-4
    eye = found["eye_6006"]
    assert eye["commoner_kind_among_the_K_voxels"] in ("artery", "vein")
    assert eye["commoner_kind_among_the_K2_pixels"] in ("artery", "vein")
    assert set(eye["dice_of_every_a_scan_marked"]) == {"lumen", "large", "capillary"}
    with np.load(places.truth_path(places.EYE_THRESHOLD)) as held:
        label = held["label_large"]
    assert eye["dice_of_every_a_scan_marked"]["large"] == pytest.approx(
        2 * label.sum() / (label.size + label.sum()), abs=1e-4
    )


def test_the_dry_run_prints_every_job_with_its_steps_volumes_and_hours(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    assert run_queue.dry_run(0) == 0
    printed = capsys.readouterr().out
    lines = printed.splitlines()
    jobs = run_queue.plan(0, assume_trained_out=True)
    # addendum 2, section 2: two jobs more, which hold the two scorers against each other
    # on the threshold fields before the first job on the test eyes; amendment A21, point
    # 1: one more, which holds the numbers of the search of the rules against both
    assert len(jobs) == 1 + 6 + 6 + 8 + 1 + 12 + 24 + 2 + 1 + 1 + 24 + 1 + 1
    row = next(line for line in lines if "the search of the rules against the" in line)
    assert " 6 " in row and "the held scans of eye 6006" in row
    for one in jobs:
        assert any(
            line.rstrip().endswith(one["name"]) or f"{one['name']}:" in line for line in lines
        )
    assert "60000 steps of the 3D network and 20000 of the 2D one" in printed
    assert "hours at these seconds a step" in printed and "step 7b" in printed
    # a training names its steps and its 30 volumes; arm R0 its mix
    row = next(line for line in lines if "train R0_s0_4000" in line)
    assert " 4000 " in row and " 30 " in row and "15 without tails" in row
    row = next(line for line in lines if "test eyes R0_s2" in line)
    assert " 16 " in row and "4 random (q 0, 1)" in row
    row = next(line for line in lines if "thresholds N_s0" in line)
    assert " 12 " in row and "tube field 7006" in row
    assert sum("cuts up to here" in line for line in lines) == 6
    # the dry run starts nothing and writes nothing
    assert not list(tmp_path.iterdir())


def test_a_job_of_the_queue_carries_its_mark_and_a_job_of_a_trial_does_not(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    show = [sys.executable, "-c", "import os; print(os.environ['EXP3D_JOB'])"]
    one = run_queue.job("test eyes R_s0", "test", show, False, 15)
    assert run_queue.run_job(one) == 0
    log = tmp_path / "logs" / "test_eyes_R_s0.log"
    assert log.read_text().strip() == "queue: test eyes R_s0"
    assert log.read_text().startswith(places.QUEUE_JOB)
    assert run_queue.run_job(one, trial=True) == 0
    assert log.read_text().strip() == "trial queue: test eyes R_s0"
    assert not log.read_text().startswith(places.QUEUE_JOB)


def test_the_queue_is_not_called_ended_before_the_freeze_says_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # first gate, fault 8: the freeze job is done when QUEUE_ENDED stands, not before
    monkeypatch.setenv("EXP3D_RUNS", str(tmp_path))
    last = run_queue.plan(0, assume_trained_out=True)[-1]
    assert last["kind"] == "freeze" and not last["done"]
    (tmp_path / "freeze.json").write_text("{}")
    (tmp_path / "freeze_not_ended_x.json").write_text("{}")
    assert not run_queue.plan(0, assume_trained_out=True)[-1]["done"]
    (tmp_path / "QUEUE_ENDED").write_text("now\n")
    assert run_queue.plan(0, assume_trained_out=True)[-1]["done"]
