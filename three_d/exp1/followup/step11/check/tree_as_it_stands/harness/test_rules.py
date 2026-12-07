"""Tests of the seven rules: the counts of the search against the marks of a choice
scored by ``scores.py``, and the parts of the rules on planted values."""

from __future__ import annotations

import math

import numpy as np
import pytest

import rules
import scores
import selftest
from test_scores import random_field

SHAPE = (16, 28, 28)


def field_and_volume(seed: int) -> tuple[dict[str, np.ndarray], np.ndarray]:
    truth = random_field(seed, SHAPE)
    rng = np.random.default_rng([seed, 3])
    signal = (
        90.0 * (truth["klass"] > 0) + 40.0 * rng.random(SHAPE) + 30.0 * rng.random(SHAPE) ** 3
    )
    return truth, np.clip(np.round(signal), 0, 255).astype(np.uint8)


@pytest.mark.parametrize("rule", rules.RULES)
def test_the_counts_of_the_search_are_the_marks_of_a_choice(rule: int) -> None:
    truth, volume = field_and_volume(rule)
    rows = scores.false_rows(truth["klass"])
    category = rules.categories(truth, rows)
    totals = np.bincount(category.ravel(), minlength=rules.CATEGORIES)
    chosen, counts = rules.candidates(rule, volume, category)
    found = rules.four_numbers(counts, totals)
    rng = np.random.default_rng([rule, 5])
    picked = rng.choice(len(chosen), size=min(10, len(chosen)), replace=False)
    for number in picked.tolist() + [0, len(chosen) - 1]:
        marks = rules.marks(rule, chosen[number], volume)
        of_l = scores.lumen_rows(marks, truth, rows)
        of_u = scores.lumen_rows(marks, truth, rows, truth["under"])
        direct = {
            "L.all": of_l["all"]["dice"],
            "L.capillary": of_l["capillary"]["dice"],
            "U.all": of_u["all"]["dice"],
            "U.capillary": of_u["capillary"]["dice"],
        }
        for name, value in direct.items():
            by_counts = float(found[name][number])
            assert (math.isnan(value) and math.isnan(by_counts)) or abs(
                value - by_counts
            ) < 1e-12, (
                rule,
                chosen[number],
                name,
            )


def test_the_grids_of_the_protocol() -> None:
    truth, volume = field_and_volume(0)
    category = rules.categories(truth, scores.false_rows(truth["klass"]))
    sizes = {
        rule: len(rules.candidates(rule, volume, category)[0]) for rule in (1, 2, 4, 5, 6)
    }
    # 40 levels; 9 smoothings; 10 values of q; 4 of r; 6 of q times 3 reaches
    assert sizes == {1: 40, 2: 360, 4: 400, 5: 160, 6: 720}
    assert len(rules.LEVELS) == 40 and rules.LEVELS[0] == 50.0 and rules.LEVELS[-1] == 99.5
    assert rules.high_levels(0) == [None] + list(range(3, 40, 3))
    assert rules.high_levels(38) == [None]


def test_eigenvalues_against_the_library() -> None:
    rng = np.random.default_rng(1)
    parts = [rng.normal(size=500) for _ in range(6)]
    parts[3][:10] = parts[4][:10] = parts[5][:10] = 0.0
    parts[0][:5] = parts[1][:5] = parts[2][:5] = 2.0
    found = rules.eigenvalues(parts)
    for i in range(500):
        xx, yy, zz, xy, xz, yz = (part[i] for part in parts)
        wanted = np.linalg.eigvalsh(np.array([[xx, xy, xz], [xy, yy, yz], [xz, yz, zz]]))
        wanted = wanted[np.argsort(np.abs(wanted))]
        assert np.allclose(np.sort(np.abs(found[:, i])), np.abs(wanted), atol=1e-5), i
        assert np.allclose(np.sort(found[:, i]), np.sort(wanted), atol=1e-5), i


def test_a_tube_scores_above_a_plate_and_above_nothing() -> None:
    values = np.zeros((16, 40, 40), dtype=np.float32)
    values[8, 10, :] = 200.0  # a bright line
    values[8, 25:, :] = 200.0  # a bright plate
    measure = rules.vesselness(rules.hessians(values), 0.5, 0.5)
    assert measure[8, 10, 20] > 3 * measure[8, 33, 20]
    assert measure[2, 3, 20] == 0.0


def test_the_parts_of_rules_4_to_7() -> None:
    column = np.array([5, 9, 9, 3, 12, 12], dtype=np.float32).reshape(6, 1, 1)
    assert rules.largest_above(column).ravel().tolist() == [0, 5, 9, 9, 9, 12]
    # 9 against 9 is the same; 12 in the last sample is taken as different
    assert rules.differs_from_below(column, 0.02).ravel().tolist() == [
        True,
        False,
        True,
        True,
        False,
        True,
    ]
    line = np.zeros((5, 9, 9), dtype=np.float32)
    line[2, 4, :] = 7.0
    ridge = rules.on_a_ridge(line)
    assert ridge[2, 4].all() and not ridge[1, 4].any() and not ridge[3, 4].any()
    # on a slope that rises along every direction of the plane no voxel is on a ridge
    slope = (
        np.arange(9, dtype=np.float32)[:, None]
        + 2.0 * np.arange(9, dtype=np.float32)[None, :]
    )
    ramp = np.broadcast_to(slope, (5, 9, 9)).copy()
    assert not rules.on_a_ridge(ramp)[:, 1:-1, 1:-1].any()
    block = np.zeros((1, 5, 5), dtype=np.float32)
    block[0, 2, 2], block[0, 2, 3] = 10.0, 8.0
    kept = {
        numbers["q"]: values
        for numbers, _, values in rules.variants(6, block)
        if numbers["r"] == 1
    }
    assert kept[1.0][0, 2, 2] and not kept[1.0][0, 2, 3] and kept[0.8][0, 2, 3]


def test_the_commoner_kind_and_the_best_rule() -> None:
    found = {
        "rule1": {name: {"mean_score_in_the_search": 0.4} for name in rules.NUMBERS},
        "rule7": {name: {"mean_score_in_the_search": 0.5} for name in rules.NUMBERS},
    }
    found["rule1"]["U.all"]["mean_score_in_the_search"] = 0.6
    best = rules.best_rule(found)
    assert best["L.all"] == "rule7" and best["U.all"] == "rule1"


def test_the_commoner_kind_of_voxels_and_of_pixels() -> None:
    k = np.zeros((6, 4, 4), dtype=np.uint8)
    k[0:3, 0, 0] = 1  # three artery voxels in one A-scan
    k[0, 2, 0] = k[0, 2, 1] = 2  # two vein voxels in two A-scans
    assert rules.commoner_kind({"k": k}) == {"K3": 1, "K2": 2}
    planted = selftest.planted()
    # 410 artery and 414 vein voxels; 206 artery and 210 vein pixels
    assert rules.commoner_kind(planted) == {"K3": 2, "K2": 2}


def test_the_prior_by_sample() -> None:
    truth = selftest.planted()
    shares = rules.sample_shares(truth)
    # sample 2 holds 200 voxels of A1 and 200 of V1 in 1,600 voxels; sample 14 holds only
    # the four voxels that the scan could not show, which are left out of both counts
    assert shares[2] == 400 / 1600 and shares[14] == 0.0 and shares[0] == 0.0
    assert shares[8] == 21 / 1600 and shares[6] == 20 / 1600
    inside = rules.sample_shares(truth, truth["under"])
    # inside the mask: samples 0 to 3 have no voxel; sample 6 has C1 in 400 voxels
    assert inside[3] == 0.0 and inside[6] == 20 / 400 and inside[10] == 4 / 420
    rows = scores.false_rows(truth["klass"])
    found = rules.prior_by_sample(truth, rows)
    for name, region in (("L.all", None), ("U.all", truth["under"])):
        marks = rules.prior_marks(found[name]["samples_marked"], truth["klass"].shape)
        direct = scores.lumen_rows(marks, truth, rows, region)["all"]["dice"]
        assert direct == found[name]["score_in_the_search"]
    # for L the samples 2 and 3 alone are best: 800 of 885 voxels of P in 3,200 marks
    assert found["L.all"]["samples_marked"] == [2, 3]
    assert found["L.all"]["score_in_the_search"] == 2 * 800 / (3200 + 885)
    assert found["U.all"]["samples_marked"] == [6, 7]
