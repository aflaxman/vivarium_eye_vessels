"""The checks C1 to C4 on planted volumes whose answer is known."""

from __future__ import annotations

import numpy as np
import pytest

import checks

SHAPE = (8, 48, 48)


def laplace(generator: np.random.Generator, shape: tuple[int, ...]) -> np.ndarray:
    return generator.laplace(0.0, 1.0, shape)


def test_c1_fails_one_picture_and_passes_a_grain_of_its_own() -> None:
    generator = np.random.default_rng(1)
    free = np.full(SHAPE, 0.4)
    one_picture = np.broadcast_to(np.exp(generator.normal(0, 0.4, SHAPE[1:])), SHAPE)
    found = checks.c1(free * one_picture, free)
    assert not found["passes"] and found["largest_correlation_of_grain"] > 0.999
    own_grain = np.exp(generator.normal(0, 0.4, SHAPE))
    found = checks.c1(free * own_grain, free)
    assert found["passes"] and abs(found["largest_correlation_of_grain"]) < 0.1
    assert len(found["pairs"]) == SHAPE[0] - 1


def test_c1_reads_the_grain_and_not_the_shape_of_the_vessel() -> None:
    # two samples share the shape of the tail (t), with independent grains
    generator = np.random.default_rng(2)
    shape_of_tail = np.broadcast_to(generator.uniform(0.05, 1.0, SHAPE[1:]), SHAPE)
    tail = shape_of_tail * np.exp(generator.normal(0, 0.1, SHAPE))
    found = checks.c1(tail, shape_of_tail)
    assert found["passes"]
    assert found["largest_correlation_of_tail"] > 0.9  # the tail itself is alike
    assert abs(found["largest_correlation_of_grain"]) < 0.1


def test_c1_reads_the_copies_that_show_beside_all_tails() -> None:
    # one picture where the tail stands above the flow, a grain of its own under flow
    generator = np.random.default_rng(9)
    free = np.full(SHAPE, 0.4)
    one_picture = np.broadcast_to(np.exp(generator.normal(0, 0.4, SHAPE[1:])), SHAPE)
    own_grain = np.exp(generator.normal(0, 0.4, SHAPE))
    covered = np.zeros(SHAPE, dtype=bool)
    covered[:, :, : SHAPE[2] // 2] = True
    tail = free * np.where(covered, own_grain, one_picture)
    flow = np.where(covered, 10.0, 0.0)
    found = checks.c1(tail, free, flow)
    assert found["largest_correlation_of_grain"] < 0.95 and found["passes"]
    assert found["largest_correlation_of_grain_where_tail_is_above_flow"] > 0.999
    assert (
        checks.c1(tail, free)["largest_correlation_of_grain_where_tail_is_above_flow"] is None
    )


def test_c1_passes_a_volume_without_a_tail() -> None:
    nothing = np.zeros(SHAPE)
    found = checks.c1(nothing, nothing)
    assert found["passes"] and found["largest_correlation_of_grain"] is None


def planted_zones() -> np.ndarray:
    zone = np.zeros(SHAPE, dtype=np.uint8)
    zone[4:] = 1
    return zone


def chain_noise(generator: np.random.Generator) -> list[np.ndarray]:
    """The noise of a zone as the largest of four values, cut at zero."""
    return [
        np.maximum(laplace(generator, (4, *SHAPE[1:])).max(axis=0), 0.0) for _ in range(2)
    ]


def test_c2_fails_one_pattern_and_passes_new_noise_in_every_sample() -> None:
    generator = np.random.default_rng(3)
    zone, of_chain = planted_zones(), chain_noise(generator)
    one_pattern = np.broadcast_to(laplace(generator, SHAPE[1:]), SHAPE)
    found = checks.c2(one_pattern, zone, of_chain)
    assert not found["passes"]
    assert found["largest_rank_correlation_of_neighbours"] > 0.999
    anew = laplace(generator, SHAPE)
    found = checks.c2(anew, zone, of_chain)
    assert abs(found["largest_rank_correlation_of_neighbours"]) < 0.1
    assert found["zone_noise_within_limit"] and found["passes"]
    # pairs across the border of the two zones are not read
    assert all(row["samples"] != [3, 4] for row in found["pairs"])


def test_c2_holds_the_largest_noise_of_a_zone_against_the_chain() -> None:
    generator = np.random.default_rng(4)
    zone, of_chain = planted_zones(), chain_noise(generator)
    anew = laplace(generator, SHAPE)
    weak = checks.c2(0.5 * anew, zone, of_chain)
    assert not weak["zone_noise_within_limit"] and not weak["passes"]
    # a factor f on the noise is taken out before the comparison
    assert checks.c2(0.5 * anew, zone, of_chain, factor=0.5)["passes"]
    # where the law is another, the second half is printed and not asked
    printed = checks.c2(0.5 * anew, zone, of_chain, zone_noise_asked=False)
    assert printed["passes"] and not printed["zone_noise_within_limit"]


def test_c3_names_a_sample_without_noise() -> None:
    generator = np.random.default_rng(5)
    zone = planted_zones()
    noise = laplace(generator, SHAPE)
    assert checks.c3(noise, zone)["passes"]
    noise[6] = 0.0
    found = checks.c3(noise, zone, signal=np.maximum(noise, 0.0))
    assert not found["passes"] and found["samples_that_fail"] == [6]
    assert found["share_of_voxels_exactly_0_in_the_signal"][6] == 1.0
    # a quarter of the fullest inner sample is enough
    noise[6] = np.where(generator.random(SHAPE[1:]) < 0.15, 1.0, -1.0)
    assert checks.c3(noise, zone)["passes"]
    noise[6] = np.where(generator.random(SHAPE[1:]) < 0.05, 1.0, -1.0)
    assert not checks.c3(noise, zone)["passes"]


def test_same_as_next_marks_copies_only() -> None:
    signal = np.zeros((3, 1, 4))
    signal[0, 0] = [0.5, 0.5, 0.5, 0.0]
    signal[1, 0] = [0.5, 0.509, 0.52, 0.0]
    signal[2, 0] = [0.5, 0.509, 0.52, 0.0]
    marks = checks.same_as_next(signal, 0.02, 0.02)
    assert marks[0, 0].tolist() == [True, True, False, False]
    assert marks[1, 0].tolist() == [True, True, True, False]
    assert not marks[2].any()  # the last sample has no sample below
    # as the rule is worded, two exact zeros are the same value
    plain = checks.same_as_next(signal, 0.02, 0.0)
    assert plain[0, 0].tolist() == [True, True, False, True]
    assert plain[1, 0].tolist() == [True, True, True, True] and not plain[2].any()


def test_lumen_dice_leaves_out_what_the_scan_could_not_show() -> None:
    klass = np.array([[[1, 3, 3, 0, 0]]], dtype=np.uint8)
    shown = np.array([[[True, True, False, True, True]]])
    marks = np.array([[[True, False, True, True, False]]])
    # P = 2 voxels, the mark on the unseen class voxel is no mark: A = 2, hits = 1
    assert checks.lumen_dice(marks, klass, shown) == pytest.approx(2 * 1 / (2 + 2))


def planted_scan(copies: bool) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    generator = np.random.default_rng(6)
    signal = np.maximum(0.03 * laplace(generator, SHAPE), 0.0)
    klass = np.zeros(SHAPE, dtype=np.uint8)
    klass[1, ::3, :] = 3  # lumen: lines in sample 1
    lumen = klass > 0
    signal[lumen] = generator.uniform(0.5, 1.0, int(lumen.sum()))
    tail = np.zeros(SHAPE, dtype=bool)
    for sample in range(2, SHAPE[0]):
        tail[sample] = lumen[1]
        if copies:
            signal[sample][lumen[1]] = 0.8 * signal[1][lumen[1]]
        else:
            signal[sample][lumen[1]] = generator.uniform(0.2, 0.8, int(lumen[1].sum()))
    return signal, tail, klass, np.ones(SHAPE, dtype=bool)


def test_c4_fails_copies_and_passes_a_tail_with_a_grain_of_its_own() -> None:
    found = checks.c4(*planted_scan(copies=True))
    assert not found["passes"]
    assert found["dice_of_the_rule_on_the_tail_label"] > 0.8
    assert found["lift_of_l"] > 0.05
    assert [form["least_value_v"] for form in found["forms"]] == [0.0, 0.02]
    found = checks.c4(*planted_scan(copies=False))
    assert found["passes"]
    assert found["dice_of_the_rule_on_the_tail_label"] < 0.2
    assert abs(found["lift_of_l"]) < 0.05


def test_c4_fails_when_one_form_of_the_rule_finds_the_copies() -> None:
    # copies below 0.02 V: only the rule without a least value finds them
    signal, tail, klass, could = planted_scan(copies=True)
    faint = signal.copy()
    faint[2:] = np.where(tail[2:], 0.019 * faint[2:] / faint[2:].max(), faint[2:])
    found = checks.c4(faint, tail, klass, could)
    by_form = {form["least_value_v"]: form for form in found["forms"]}
    assert by_form[0.0]["dice_of_the_rule_on_the_tail_label"] > 0.5
    assert by_form[0.02]["dice_of_the_rule_on_the_tail_label"] < 0.1
    assert not found["passes"]


def test_c3_says_what_lies_below_the_zones() -> None:
    generator = np.random.default_rng(8)
    zone = planted_zones()
    zone[7] = 2
    noise = laplace(generator, SHAPE)
    noise[7] = 0.0
    found = checks.c3(noise, zone, signal=np.maximum(noise, 0.0))
    assert found["voxels_below_the_zones"] == SHAPE[1] * SHAPE[2]
    assert found["share_of_the_last_sample_below_the_zones"] == 1.0
    assert found["below_the_zones_share_with_noise_exactly_0"] == 1.0
    assert found["below_the_zones_share_with_signal_exactly_0"] == 1.0
    assert found["samples_that_fail"] == [7]


def test_the_limits_are_the_protocols() -> None:
    bounds = checks.limits()
    assert bounds["C1"]["most_correlation_of_grain"] == 0.95
    assert bounds["C2"]["most_rank_correlation"] == 0.5
    assert bounds["C2"]["zone_noise_within"] == 0.10
    assert bounds["C3"]["least_share_of_the_fullest_inner_sample"] == 0.25
    assert bounds["C4"]["same_within"] == 0.02
    assert bounds["C4"]["least_values_v"][0] == 0.0  # the rule as it is worded comes first
    assert bounds["C2"]["samples_apart_of_the_second_bound"] == 3
    assert bounds["C2"]["noise_over_f"] is True
    assert bounds["C4"]["most_dice_on_tail"] == 0.5
    assert bounds["C4"]["most_lift_of_l"] == 0.05
    assert bounds["C4"]["threshold_percentiles"] == [50.0, 99.5, 40]
