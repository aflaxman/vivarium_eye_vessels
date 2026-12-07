"""Tests of the networks, the training loop and the thresholds. The environment that
holds PyTorch has no pytest, so these are plain functions, run by ``run_torch_tests.py``:

    ../../../octa/eval/venv/bin/python -B run_torch_tests.py

Tests that need cached volumes use the cache of a few volumes (``cache_few``) and say
"skipped" where it is missing. No test reads a test eye.
"""

from __future__ import annotations

import json
import math
import shutil
import tempfile
from pathlib import Path

import numpy as np

import data
import evaluate
import nets
import places
import scores
import scores_second
import train

import torch  # noqa: E402

places.guard("train")
EYE, THRESHOLD_EYE = 6001, places.EYE_THRESHOLD


class Skipped(Exception):
    pass


def need_cache(*paths: Path) -> None:
    for path in paths:
        if not path.exists():
            raise Skipped(f"{path} is not in the cache")


def test_the_networks_have_the_parameters_of_the_protocol() -> None:
    assert nets.parameters(nets.UNet3D()) == 88869 == nets.PARAMETERS_3D
    assert nets.parameters(nets.unet_2d()) == 118305 - 17 + 4 * 17
    out = nets.UNet3D()(torch.zeros(1, 1, 16, 64, 64))
    assert tuple(out.shape) == (1, 5, 16, 64, 64)
    assert tuple(nets.unet_2d()(torch.zeros(2, 1, 96, 96)).shape) == (2, 4, 96, 96)
    assert torch.get_num_threads() == 2


def test_a_whole_volume_goes_through_the_3d_network() -> None:
    net = nets.UNet3D().eval()
    found = evaluate.predict(
        net, np.random.default_rng(0).integers(0, 255, (16, 304, 304)).astype(np.uint8)
    )
    assert found["lumen"].shape == (16, 304, 304) and found["kind"].shape == (3, 16, 304, 304)
    assert np.allclose(found["kind"].sum(axis=0), 1.0, atol=1e-5)
    flat = evaluate.projected(found)
    assert flat["lumen"].shape == (304, 304) and flat["artery_2d"].dtype == bool
    assert np.array_equal(flat["lumen"], found["lumen"].max(axis=0))
    assert (flat["large"] <= flat["lumen"] + 1e-6).all()


def test_the_rate_and_the_seeds_of_the_protocol() -> None:
    assert train.rate_factor(0, 2000) == 1 / 100 and train.rate_factor(99, 2000) == 1.0
    assert abs(train.rate_factor(1999, 2000) - 0.01) < 1e-4
    assert train.rate_factor(1050, 2000) < train.rate_factor(500, 2000) < 1.0
    assert train.generator_seed("R", 1) == [0, 1] and train.generator_seed("H", 0, 4000) == [
        4,
        0,
        4000,
    ]
    assert train.generator_seed("2D-P", 2) == [6, 2] and train.generator_seed("R0", 0) == [
        7,
        0,
    ]
    assert isinstance(nets.build("R0"), nets.UNet3D) and not isinstance(
        nets.build("2D-V"), nets.UNet3D
    )
    assert train.run_name("N", 0) == "N_s0" and train.run_name("N", 0, 4000) == "N_s0_4000"
    assert (train.WINDOW, train.BATCH, train.STEPS) == ({3: 64, 2: 96}, {3: 2, 2: 4}, 2000)
    assert (train.RATE, train.WEIGHT_DECAY, train.FIXED_WINDOWS, train.FIXED_SEED) == (
        2e-3,
        1e-4,
        64,
        99,
    )


def test_the_loss_and_its_weights() -> None:
    torch.manual_seed(0)
    logits = torch.randn(2, 5, 4, 8, 8)
    lumen = (torch.rand(2, 1, 4, 8, 8) > 0.7).float()
    valid = (torch.rand(2, 1, 4, 8, 8) > 0.1).float()
    kind = torch.randint(0, 3, (2, 4, 8, 8))
    kind[lumen[:, 0] == 0] = -1
    tail = (torch.rand(2, 1, 4, 8, 8) > 0.5).float()
    parts = train.losses(logits, {"lumen": lumen, "valid": valid, "kind": kind, "tail": tail})
    assert math.isclose(
        float(parts["total"]),
        float(parts["lumen"] + 0.5 * parts["kind"] + 0.5 * parts["tail"]),
        rel_tol=1e-6,
    )
    # a voxel outside the valid ones does not move the lumen loss
    changed = logits.clone()
    changed[:, 0][valid[:, 0] == 0] += 50.0
    again = train.losses(
        changed, {"lumen": lumen, "valid": valid, "kind": kind, "tail": tail}
    )
    assert math.isclose(float(parts["lumen"]), float(again["lumen"]), rel_tol=1e-6)
    # the kind is asked at class voxels only
    changed = logits.clone()
    changed[:, 1:4][(kind < 0)[:, None].expand(-1, 3, -1, -1, -1)] += 50.0
    again = train.losses(
        changed, {"lumen": lumen, "valid": valid, "kind": kind, "tail": tail}
    )
    assert math.isclose(float(parts["kind"]), float(again["kind"]), rel_tol=1e-6)
    none = train.losses(
        logits,
        {"lumen": lumen, "valid": valid, "kind": torch.full_like(kind, -1), "tail": tail},
    )
    assert float(none["kind"]) == 0.0
    # a perfect answer has a loss near 0
    sure = torch.where(lumen > 0, 30.0, -30.0)
    assert float(train.cross_entropy_and_dice(sure, lumen)) < 1e-3


def test_the_kind_is_taught_at_the_class_voxels_that_the_scan_could_show() -> None:
    # addendum 1, A.15, point 6, on a made-up truth: a class voxel that no scan shows has
    # no kind to teach, and the answer there does not move the kind loss
    klass = np.zeros((2, 3, 3), dtype=np.uint8)
    klass[0, 0, 0], klass[0, 1, 1], klass[1, 2, 2], klass[1, 0, 1] = 1, 2, 3, 3
    shown = np.ones(klass.shape, dtype=bool)
    shown[1, 0, 1] = False
    targets = train.targets_3d({"klass": klass, "shown": shown})
    assert targets["kind"][0, 0, 0] == 0 and targets["kind"][0, 1, 1] == 1
    assert targets["kind"][1, 2, 2] == 2 and targets["kind"][1, 0, 1] == -1
    assert (targets["kind"] >= 0).sum() == 3 and targets["lumen"].sum() == 4
    assert not targets["valid"][1, 0, 1] and targets["valid"].sum() == klass.size - 1
    torch.manual_seed(1)
    logits = torch.randn(1, 5, 2, 3, 3)
    given = {
        "lumen": torch.from_numpy(targets["lumen"].astype(np.float32))[None, None],
        "valid": torch.from_numpy(targets["valid"].astype(np.float32))[None, None],
        "kind": torch.from_numpy(targets["kind"].astype(np.int64))[None],
    }
    first = train.losses(logits, given)
    changed = logits.clone()
    changed[0, 1:4, 1, 0, 1] += 40.0
    assert math.isclose(float(first["kind"]), float(train.losses(changed, given)["kind"]))
    changed = logits.clone()
    changed[0, 1:4, 1, 2, 2] += torch.tensor([40.0, 0.0, 0.0])
    assert float(train.losses(changed, given)["kind"]) > float(first["kind"]) + 1.0
    assert train.WEIGHT_KIND == 0.5


def test_the_threshold_nearest_a_half_among_the_best() -> None:
    values = [0.5] * 19
    assert evaluate.choose(values)[0] == 0.5
    values[3] = 0.70  # 0.20
    assert evaluate.choose(values)[0] == 0.2
    values[12] = 0.699  # 0.65: within 0.002 of the best and nearer to a half
    assert evaluate.choose(values)[0] == 0.65
    values[8], values[10] = 0.7, 0.7  # 0.45 and 0.55: the higher on a draw
    assert evaluate.choose(values)[0] == 0.55
    assert evaluate.threshold_sets("N") == [("own", 7006, None), ("eye6006", 6006, "random")]
    assert evaluate.threshold_sets("H") == [("own", 6006, None)]
    assert evaluate.threshold_sets("R0") == [("own", 6006, None)]


def test_a_window_and_its_targets() -> None:
    need_cache(places.volume_path(EYE, "random", 0), places.truth_path(EYE))
    held = train.load_set("R", (EYE,), (0,))
    truth = data.truth(EYE, "train")
    assert held.inputs[0].shape == (16, 304, 304) and held.inputs[0].dtype == np.uint8
    targets = held.targets[EYE]
    assert np.array_equal(targets["lumen"], truth["klass"] > 0)
    assert np.array_equal(~targets["valid"], (truth["klass"] > 0) & ~truth["shown"])
    assert set(np.unique(targets["kind"])) == {-1, 0, 1, 2}
    # the kind is taught at the class voxels that the scan could show (addendum 1, A.15)
    assert np.array_equal(targets["kind"] >= 0, (truth["klass"] > 0) & truth["shown"])
    assert np.array_equal(
        targets["kind"][targets["kind"] >= 0] + 1, truth["klass"][targets["kind"] >= 0]
    )
    plain = train.window(np.random.default_rng([0, 99]), held, augment=False)
    again = train.window(np.random.default_rng([0, 99]), held, augment=False)
    assert plain["x"].shape == (16, 64, 64) and np.array_equal(plain["x"], again["x"])
    # without changes a window is a cut of the standardised volume and of its targets
    rng = np.random.default_rng([0, 99])
    rng.integers(0, 1)
    row, column = int(rng.integers(0, 241)), int(rng.integers(0, 241))
    cut = (slice(None), slice(row, row + 64), slice(column, column + 64))
    mean, std = held.stats[0]
    assert np.allclose(plain["x"], (held.inputs[0][cut] / 255.0 - mean) / std, atol=1e-5)
    assert np.array_equal(plain["lumen"], targets["lumen"][cut])
    assert np.array_equal(plain["tail"], held.tails[0][cut])
    # with changes: the same generator gives the same batch, and targets turn with the input
    one = train.batch(np.random.default_rng([0, 0]), held)
    two = train.batch(np.random.default_rng([0, 0]), held)
    assert all(torch.equal(one[name], two[name]) for name in one)
    assert tuple(one["x"].shape) == (2, 1, 16, 64, 64) and tuple(one["kind"].shape) == (
        2,
        16,
        64,
        64,
    )
    assert bool(
        ((one["kind"] >= 0) == ((one["lumen"][:, 0] > 0) & (one["valid"][:, 0] > 0))).all()
    )


def test_the_2d_targets() -> None:
    need_cache(places.volume_path(EYE, "random", 0), places.picture_path(EYE, 0))
    truth = data.truth(EYE, "train")
    for arm in places.ARMS_2D:
        held = train.load_set(arm, (EYE,), (0,))
        assert held.dims == 2 and held.inputs[0].shape == (304, 304)
        kind = held.targets[EYE]["kind"]
        assert np.array_equal(kind == 0, truth["k2"] == 1) and np.array_equal(
            kind == 1, truth["k2"] == 2
        )
        assert np.array_equal(kind == 2, truth["label_capillary"])
        one = train.batch(np.random.default_rng([5, 0]), held)
        assert tuple(one["x"].shape) == (4, 1, 96, 96) and "tail" not in one
    volume = data.volume(EYE, "random", 0, "train")["volume"]
    assert np.array_equal(train.load_set("2D-V", (EYE,), (0,)).inputs[0], volume.max(axis=0))
    assert np.array_equal(
        train.load_set("2D-P", (EYE,), (0,)).inputs[0], data.picture(EYE, 0, "train")
    )


def test_the_projected_answers_of_a_2d_reference_are_taught_at_every_pixel() -> None:
    # addendum 2, 1.3. Two pixels with the same answer: p(lumen) = 1/2, and the kinds
    # 1/2, 1/4, 1/4. So "large" is 1/2 (1/2 + 1/4) = 3/8 and "capillary" 1/2 x 1/4 = 1/8.
    logits = torch.zeros(1, 4, 1, 2)
    logits[:, 1] = math.log(2.0)
    given = {
        "lumen": torch.ones(1, 1, 1, 2),
        "valid": torch.ones(1, 1, 1, 2),
        "kind": torch.tensor([[[0, 2]]]),
        "large": torch.tensor([[[[1.0, 0.0]]]]),
        "capillary": torch.tensor([[[[0.0, 1.0]]]]),
    }
    parts = train.losses(logits, given)
    # cross-entropy: the mean of -log(3/8) and -log(5/8); soft Dice: 1 - (2 x 3/8 + 1) /
    # (3/4 + 1 + 1)
    large = -(math.log(3 / 8) + math.log(5 / 8)) / 2 + 1 - (2 * 3 / 8 + 1) / (3 / 4 + 1 + 1)
    # the mean of -log(7/8) and -log(1/8); 1 - (2 x 1/8 + 1) / (1/4 + 1 + 1)
    capillary = -(math.log(7 / 8) + math.log(1 / 8)) / 2 + 1 - (2 / 8 + 1) / (1 / 4 + 1 + 1)
    # lumen: log 2, and 1 - (2 x 1 + 1) / (1 + 2 + 1); kind: the mean of log 2 and log 4
    lumen = math.log(2.0) + 1 - 3 / 4
    kind = (math.log(2.0) + math.log(4.0)) / 2
    assert math.isclose(float(parts["large"]), large, rel_tol=1e-5)
    assert math.isclose(float(parts["capillary"]), capillary, rel_tol=1e-5)
    assert math.isclose(float(parts["lumen"]), lumen, rel_tol=1e-5)
    assert math.isclose(float(parts["kind"]), kind, rel_tol=1e-5)
    assert math.isclose(
        float(parts["total"]),
        lumen + 0.5 * kind + 0.5 * large + 0.5 * capillary,
        rel_tol=1e-5,
    )
    # a pixel that has no kind (a wide vessel under 15 um alone: lumen, neither large nor
    # capillary) is taught its two labels all the same: the kinds are moved there
    logits = torch.zeros(1, 4, 1, 2, requires_grad=True)
    given["kind"] = torch.tensor([[[0, -1]]])
    given["large"] = torch.tensor([[[[1.0, 0.0]]]])
    given["capillary"] = torch.zeros(1, 1, 1, 2)
    train.losses(logits, given)["total"].backward()
    assert float(logits.grad[0, 1:4, 0, 1].abs().sum()) > 1e-3
    # without the two labels (the loss as it was before) that pixel moves no kind
    logits = torch.zeros(1, 4, 1, 2, requires_grad=True)
    before = {name: given[name] for name in ("lumen", "valid", "kind")}
    train.losses(logits, before)["total"].backward()
    assert float(logits.grad[0, 1:4, 0, 1].abs().sum()) == 0.0
    # a 3D batch has no projected answer, and its total is as it was
    voxels = torch.zeros(1, 1, 1, 1, 2)
    three = {"lumen": voxels, "valid": voxels + 1.0, "tail": voxels}
    three["kind"] = torch.full((1, 1, 1, 2), -1)
    found = train.losses(torch.zeros(1, 5, 1, 1, 2), three)
    assert set(found) == {"lumen", "kind", "tail", "total"}
    # a perfect answer has a loss near 0, and an answer of exactly 0 or 1 is no fault
    sure = torch.tensor([[[[1.0, 0.0]]]])
    assert float(train.cross_entropy_and_dice_of_an_answer(sure, sure)) < 1e-3
    assert math.isfinite(float(train.cross_entropy_and_dice_of_an_answer(1.0 - sure, sure)))


def test_a_window_of_a_2d_reference_holds_its_two_labels_at_every_pixel() -> None:
    need_cache(places.volume_path(EYE, "random", 0), places.picture_path(EYE, 0))
    truth = data.truth(EYE, "train")
    for arm in places.ARMS_2D:
        held = train.load_set(arm, (EYE,), (0,))
        targets = held.targets[EYE]
        assert np.array_equal(targets["large"], truth["label_large"])
        assert np.array_equal(targets["capillary"], truth["label_capillary"])
        # pixels with lumen that the softmax teaches no kind: they have their labels now
        free = truth["label_lumen"] & (targets["kind"] < 0)
        assert free.sum() > 0 and not targets["capillary"][free].any()
        one = train.batch(np.random.default_rng([5, 0]), held)
        assert tuple(one["large"].shape) == (4, 1, 96, 96) == tuple(one["capillary"].shape)
        # the labels turn with the input: a label "capillary" is a pixel of kind 2
        assert torch.equal(one["capillary"][:, 0] > 0, one["kind"] == 2)
        assert bool((one["large"][:, 0][one["kind"] == 0] > 0).all())
    # the draws of a window are those of before: a 3D window is what it was
    three = train.load_set("R", (EYE,), (0,))
    assert "large" not in train.batch(np.random.default_rng([0, 0]), three)


def test_a_2d_reference_trained_twice_has_the_same_weights() -> None:
    need_cache(places.volume_path(EYE, "random", 0), places.volume_path(EYE, "random", 1))
    scratch = Path(tempfile.mkdtemp(prefix="exp3d_twice_"))
    try:
        records = [
            train.train("2D-V", 0, steps=30, out=scratch / name, fields=(EYE,), scans=(0, 1))
            for name in ("one", "two")
        ]
        assert records[0]["weights_sha256"] == records[1]["weights_sha256"]
        assert records[0]["loss_weights"] == {
            "lumen": 1.0,
            "kind": 0.5,
            "large": 0.5,
            "capillary": 0.5,
        }
        assert {"large", "capillary"} <= set(records[0]["curve"][0])
        assert records[0]["curve"] == [
            {**row, "seconds_a_step": other["seconds_a_step"]}
            for row, other in zip(records[1]["curve"], records[0]["curve"])
        ]
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def test_a_training_does_not_get_a_test_eye() -> None:
    for call in (
        lambda: train.load_set("R", (6007,), (0,)),
        lambda: data.volume(6008, "held", 0, "score"),
        lambda: open(places.volume_path(6007, "held", 0)),
        lambda: open(places.SCRATCH / "octa" / "eval" / "results.json"),
    ):
        try:
            call()
        except PermissionError:
            continue
        raise AssertionError(
            "a test eye or a closed place was opened by a process of the role train"
        )


def test_three_steps_thresholds_and_two_scorers_on_a_real_field() -> None:
    need_cache(
        places.volume_path(EYE, "random", 0),
        places.volume_path(THRESHOLD_EYE, "random", 0),
        places.truth_path(THRESHOLD_EYE),
    )
    scratch = Path(tempfile.mkdtemp(dir=places.HARNESS, prefix="test_run_"))
    try:
        record = train.train(
            "R", 0, steps=3, out=scratch / "R_test", fields=(EYE,), scans=(0,)
        )
        again = train.train(
            "R", 0, steps=3, out=scratch / "R_again", fields=(EYE,), scans=(0,)
        )
        assert record["parameters"] == 88869 and record["generator_seed"] == [0, 0, 3]
        assert (
            record["weights_sha256"] == again["weights_sha256"]
        ), "the same seed gave other weights"
        assert record["trial_on_a_few_volumes"] and record["curve"][-1]["step"] == 3
        assert record["files"][0]["sha256"] == places.sha256_of(
            places.volume_path(EYE, "random", 0)
        )
        assert math.isfinite(record["fixed_windows_lumen_loss"])
        held = evaluate.run_threshold(scratch / "R_test", scans=(0,))
        part = held["threshold"]["own"]
        assert part["field"] == THRESHOLD_EYE and part["family"] == ["random"]
        assert set(part["thresholds"]) == {"L", "U", "P.lumen", "P.large", "P.capillary"}
        assert all(cut in places.THRESHOLDS for cut in part["thresholds"].values())
        name = f"random_field{THRESHOLD_EYE}_q0.npz"
        saved = scratch / "R_test" / "answers_own" / name
        answer = data.load_answers(saved)
        assert set(answer) == {
            "lumen_l",
            "lumen_u",
            "artery",
            "tail",
            "p_lumen",
            "p_large",
            "p_capillary",
            "artery_2d",
        }
        truth = data.truth(THRESHOLD_EYE, "threshold")
        first = part["per_volume"][name]
        assert scores.score_volume(answer, truth, None)["L.all"] == first["L.all"]
        assert "e.L" in first and "U.25_up" in first and "P.large.every_pixel_marked" in first
        second_truth = scores_second.read_truth(places.truth_path(THRESHOLD_EYE))
        assert all(second_truth["agrees_with_the_file"].values()), second_truth[
            "agrees_with_the_file"
        ]
        tail = data.volume(THRESHOLD_EYE, "random", 0, "threshold")["tail"]
        second = scores_second.score(scores_second.read_answer(saved), second_truth, tail)
        compared = 0
        for key in scores.READ_BY_A_TEST:
            if key in first:
                a, b = float(first[key]), float(second[key])
                assert (math.isnan(a) and math.isnan(b)) or abs(a - b) <= 1e-6, (key, a, b)
                compared += 1
        assert compared == len(scores.READ_BY_A_TEST)
        assert "test" not in json.loads((scratch / "R_test" / "record.json").read_text())
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def test_arm_r0_on_made_volumes_without_tails() -> None:
    # addendum 1, E.4: R0 trains on `random` at q = 0, 2, 4 and on `random_notail` at
    # q = 1, 3, 5, has its thresholds on eye 6006 in the same mix, and its own-family
    # number is read on R's own-family volumes (`random`); no test eye is read here
    need_cache(
        places.volume_path(EYE, "random", 0),
        places.volume_path(EYE, places.NO_TAIL, 1),
        places.volume_path(THRESHOLD_EYE, "random", 0),
        places.volume_path(THRESHOLD_EYE, places.NO_TAIL, 1),
        places.volume_path(THRESHOLD_EYE, "held", 0),
    )
    with_tails = data.volume(EYE, "random", 1, "train")
    without = data.volume(EYE, places.NO_TAIL, 1, "train")
    assert with_tails["tail"].any() and not without["tail"].any()
    assert without["physics"]["m"] == 0.0 and with_tails["physics"]["m"] > 0.0
    for name in ("W_um", "G_um", "f", "c_um", "noise_r", "noise_p", "instrument_seed"):
        assert without["physics"][name] == with_tails["physics"][name], name
    assert not np.array_equal(without["volume"], with_tails["volume"])
    scratch = Path(tempfile.mkdtemp(dir=places.HARNESS, prefix="test_run_"))
    try:
        record = train.train(
            "R0", 0, steps=3, out=scratch / "R0", fields=(EYE,), scans=(0, 1)
        )
        assert record["arm_number"] == 7 and record["generator_seed"] == [7, 0, 3]
        assert [entry["file"] for entry in record["files"]] == [
            f"volumes/random/field{EYE}_q0.npz",
            f"volumes/{places.NO_TAIL}/field{EYE}_q1.npz",
        ]
        assert record["scans_without_tails"] == [1, 3, 5]
        assert math.isfinite(record["fixed_windows_lumen_loss"])
        held = evaluate.run_threshold(scratch / "R0", scans=(0, 1))
        part = held["threshold"]["own"]
        assert part["field"] == THRESHOLD_EYE
        assert part["family"] == ["random", places.NO_TAIL]
        assert sorted(part["per_volume"]) == [
            f"random_field{THRESHOLD_EYE}_q0.npz",
            f"{places.NO_TAIL}_field{THRESHOLD_EYE}_q1.npz",
        ]
        assert set(part["thresholds"]) == {"L", "U", "P.lumen", "P.large", "P.capillary"}
        # the scoring code, on the threshold eye in the place of a test eye: the main
        # volume is the held one, the own-family volume R's (random), none without tails
        places.guard("score")
        try:
            scored = evaluate.run_test(scratch / "R0", fields=(THRESHOLD_EYE,), scans=(0,))
        finally:
            places.guard("train")
        per_volume = scored["test"]["by_threshold_set"]["own"]["per_volume"]
        assert sorted(per_volume) == [
            f"held_field{THRESHOLD_EYE}_q0.npz",
            f"random_field{THRESHOLD_EYE}_q0.npz",
        ]
        # what the readings that changed need is in the record of every volume
        names = set(per_volume[f"held_field{THRESHOLD_EYE}_q0.npz"])
        for name in (
            ["e.L", "e.L.tail_part", "e.L.empty_part", "marks_in_tail_without_class"]
            + ["e.U", "e.U.tail_part", "e.U.empty_part", "marks_in_tail_without_class.U"]
            + [
                f"U.{band}{part}"
                for band in ("10_15", "15_25", "25_up")
                for part in ("", ".recall", ".positives")
            ]
            + [f"P.{label}.every_pixel_marked" for label in ("lumen", "large", "capillary")]
            + ["K2", "K2.without_largest", "K3", "K3.without_largest", "Kv"]
        ):
            assert name in names, name
        assert scored["test"]["sealed_until_the_queue_has_ended"] is True
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def test_the_thresholds_of_the_2d_references_are_set_as_a_3d_arms_on_eye_6006() -> None:
    # addendum 1, A.10, point 2
    need_cache(
        places.volume_path(EYE, "random", 0),
        places.picture_path(EYE, 0),
        places.volume_path(THRESHOLD_EYE, "random", 0),
        places.picture_path(THRESHOLD_EYE, 0),
    )
    assert evaluate.threshold_sets("2D-V") == [("own", THRESHOLD_EYE, None)]
    assert evaluate.threshold_sets("2D-P") == [("own", THRESHOLD_EYE, None)]
    scratch = Path(tempfile.mkdtemp(dir=places.HARNESS, prefix="test_run_"))
    try:
        for arm, seen in (("2D-V", "random"), ("2D-P", "picture")):
            train.train(arm, 0, steps=3, out=scratch / arm, fields=(EYE,), scans=(0,))
            held = evaluate.run_threshold(scratch / arm, scans=(0,))
            part = held["threshold"]["own"]
            assert part["field"] == THRESHOLD_EYE and part["family"] == ["random"]
            # one threshold for each of the three 2D labels; K2 needs none
            assert set(part["thresholds"]) == {"P.lumen", "P.large", "P.capillary"}
            assert all(cut in places.THRESHOLDS for cut in part["thresholds"].values())
            name = f"{seen}_field{THRESHOLD_EYE}_q0.npz"
            assert list(part["per_volume"]) == [name]
            answer = data.load_answers(scratch / arm / "answers_own" / name)
            assert set(answer) == {"p_lumen", "p_large", "p_capillary", "artery_2d"}
            assert {"K2", "K2.without_largest", "P.lumen.every_pixel_marked"} <= set(
                part["per_volume"][name]
            )
        # 2D-V sees the largest value over the 16 samples of the random scan of eye 6006
        scan = data.volume(THRESHOLD_EYE, "random", 0, "threshold")["volume"]
        seen_by_v = evaluate.input_of("2D-V", THRESHOLD_EYE, "random", 0, "threshold")[
            "image"
        ]
        assert np.array_equal(seen_by_v, scan.max(axis=0))
        seen_by_p = evaluate.input_of("2D-P", THRESHOLD_EYE, "random", 0, "threshold")[
            "image"
        ]
        assert np.array_equal(seen_by_p, data.picture(THRESHOLD_EYE, 0, "threshold"))
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
