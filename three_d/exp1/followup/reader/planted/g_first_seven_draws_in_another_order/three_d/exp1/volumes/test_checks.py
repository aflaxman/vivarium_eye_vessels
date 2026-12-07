"""The checks C1 to C5 on planted volumes whose answer is known: for each check, and for
each of its parts, one planted case on which it fails and one on which it passes."""

from __future__ import annotations

import numpy as np
import pytest

import checks

SHAPE = (8, 48, 48)
# zones for the parts of C2 that ask for 5,000 A-scans a pair
WIDE = (10, 80, 80)


def laplace(generator: np.random.Generator, shape: tuple[int, ...]) -> np.ndarray:
    return generator.laplace(0.0, 1.0, shape)


# ----------------------------------------------------------------------------
# C1
# ----------------------------------------------------------------------------
def test_c1_fails_one_picture_and_passes_a_grain_of_its_own() -> None:
    generator = np.random.default_rng(1)
    free = np.full(SHAPE, 0.4)
    no_flow = np.zeros(SHAPE)
    one_picture = np.broadcast_to(np.exp(generator.normal(0, 0.4, SHAPE[1:])), SHAPE)
    found = checks.c1(free * one_picture, free, no_flow)
    assert not found["passes"] and found["largest_correlation_of_grain"] > 0.999
    own_grain = np.exp(generator.normal(0, 0.4, SHAPE))
    found = checks.c1(free * own_grain, free, no_flow)
    assert found["passes"] and abs(found["largest_correlation_of_grain"]) < 0.1
    assert len(found["pairs"]) == SHAPE[0] - 1 and found["pairs_read"] == SHAPE[0] - 1


def test_c1_reads_the_grain_and_not_the_shape_of_the_vessel() -> None:
    # two samples share the shape of the tail (t), with independent grains
    generator = np.random.default_rng(2)
    shape_of_tail = np.broadcast_to(generator.uniform(0.05, 1.0, SHAPE[1:]), SHAPE)
    tail = shape_of_tail * np.exp(generator.normal(0, 0.1, SHAPE))
    found = checks.c1(tail, shape_of_tail, np.zeros(SHAPE))
    assert found["passes"]
    assert found["largest_correlation_of_tail"] > 0.9  # the tail itself is alike
    assert abs(found["largest_correlation_of_grain"]) < 0.1


def test_c1_is_read_where_the_tail_label_is_1_in_both_samples() -> None:
    """One picture where the tail stands above the flow, a grain of its own where flow
    covers it: version 2's wording, over all tails, passes it; the restated check reads
    the copies that show, and fails it. And the other way round."""
    generator = np.random.default_rng(9)
    free = np.full(SHAPE, 0.4)
    one_picture = np.broadcast_to(np.exp(generator.normal(0, 0.4, SHAPE[1:])), SHAPE)
    own_grain = np.exp(generator.normal(0, 0.4, SHAPE))
    covered = np.zeros(SHAPE, dtype=bool)
    covered[:, :, : SHAPE[2] // 2] = True
    flow = np.where(covered, 10.0, 0.0)
    found = checks.c1(free * np.where(covered, own_grain, one_picture), free, flow)
    assert found["largest_correlation_of_grain_in_the_wording_of_version_2"] < 0.95
    assert found["largest_correlation_of_grain"] > 0.999 and not found["passes"]
    shows = SHAPE[1] * SHAPE[2] // 2
    assert found["pairs"][0]["voxels_with_the_tail_label_in_both"] == shows
    assert found["pairs"][0]["voxels_with_tail_in_both"] == 2 * shows
    # copies under the flow only: nothing of them shows, and the check passes
    found = checks.c1(free * np.where(covered, one_picture, own_grain), free, flow)
    assert found["passes"] and abs(found["largest_correlation_of_grain"]) < 0.1
    assert found["largest_correlation_of_grain_in_the_wording_of_version_2"] > 0.4


def test_c1_reads_no_pair_with_fewer_voxels_than_asked() -> None:
    # one picture in 400 voxels of a pair: below the 500 that a pair needs
    generator = np.random.default_rng(10)
    free = np.zeros(SHAPE)
    free[:, :20, :20] = 0.4
    one_picture = np.broadcast_to(np.exp(generator.normal(0, 0.4, SHAPE[1:])), SHAPE)
    found = checks.c1(free * one_picture, free, np.zeros(SHAPE))
    assert found["pairs_read"] == 0 and found["largest_correlation_of_grain"] is None
    assert found["passes"]
    free[:, :25, :20] = 0.4
    assert not checks.c1(free * one_picture, free, np.zeros(SHAPE))["passes"]


def test_c1_passes_a_volume_without_a_tail() -> None:
    nothing = np.zeros(SHAPE)
    found = checks.c1(nothing, nothing, nothing)
    assert found["passes"] and found["largest_correlation_of_grain"] is None


# ----------------------------------------------------------------------------
# C2
# ----------------------------------------------------------------------------
def planted_zones(shape: tuple[int, int, int] = SHAPE) -> tuple[np.ndarray, np.ndarray]:
    """The zone that holds the centre of a voxel, and the zone in which its sample lies
    wholly: the inner zone above, the outer zone below, and one sample that the border
    between the two cuts (its centre in the inner zone)."""
    half = shape[0] // 2
    zone = np.zeros(shape, dtype=np.uint8)
    zone[half:] = 1
    whole = zone.astype(np.int8)
    whole[half - 1] = -1
    return zone, whole


def chain_noise(
    generator: np.random.Generator, shape: tuple[int, int, int] = SHAPE
) -> list[np.ndarray]:
    """The noise of a zone as the largest of as many values as it has samples, cut at
    zero."""
    half = shape[0] // 2
    return [
        np.maximum(laplace(generator, (half, *shape[1:])).max(axis=0), 0.0) for _ in range(2)
    ]


def alike(generator: np.random.Generator, shape: tuple[int, ...], rho: float) -> np.ndarray:
    """Normal numbers whose neighbouring samples correlate with ``rho`` (a chain)."""
    numbers = generator.standard_normal(shape)
    for sample in range(1, shape[0]):
        numbers[sample] = rho * numbers[sample - 1] + np.sqrt(1 - rho**2) * numbers[sample]
    return numbers


def test_c2_a_fails_one_pattern_and_passes_new_noise_in_every_sample() -> None:
    generator = np.random.default_rng(3)
    (zone, whole), of_chain = planted_zones(WIDE), chain_noise(generator, WIDE)
    one_pattern = np.broadcast_to(laplace(generator, WIDE[1:]), WIDE)
    found = checks.c2(one_pattern, zone, whole, of_chain)
    assert not found["passes_a"] and not found["passes"]
    assert found["largest_rank_correlation_of_neighbours"] > 0.999
    anew = laplace(generator, WIDE)
    found = checks.c2(anew, zone, whole, of_chain)
    assert abs(found["largest_rank_correlation_of_neighbours"]) < 0.1
    assert found["passes_a"] and found["passes_b"] and found["passes_c"] and found["passes"]
    # a pair with a sample that a border cuts is not read: 3 and 4 pairs of neighbours
    read = [row["samples"] for row in found["pairs"]]
    assert [4, 5] not in read and [3, 4] not in read and [0, 1] in read and [5, 6] in read
    assert found["pairs_of_neighbours_read"] == 3 + 4
    assert found["pairs_three_apart_read"] == 1 + 2


def test_c2_a_has_its_bound_at_0_85_and_b_at_0_5_three_apart() -> None:
    """Noise that is alike along depth as real noise is passes; noise that is too much
    alike between neighbours fails (a); noise that stays alike three samples apart fails
    (b) although its neighbours pass (a)."""
    generator = np.random.default_rng(12)
    zone, whole = planted_zones(WIDE)
    of_chain = chain_noise(generator, WIDE)
    as_real = checks.c2(alike(generator, WIDE, 0.7), zone, whole, of_chain)
    assert 0.6 < as_real["largest_rank_correlation_of_neighbours"] < 0.75
    assert 0.25 < as_real["largest_rank_correlation_three_apart"] < 0.42
    assert as_real["passes_a"] and as_real["passes_b"]
    too_much = checks.c2(alike(generator, WIDE, 0.95), zone, whole, of_chain)
    assert too_much["largest_rank_correlation_of_neighbours"] > 0.9
    assert not too_much["passes_a"] and not too_much["passes"]
    # one slow pattern and a part that is new in every sample: 0.83 at every distance
    slow = np.broadcast_to(generator.standard_normal(WIDE[1:]), WIDE)
    lasting = np.sqrt(0.84) * slow + np.sqrt(0.16) * generator.standard_normal(WIDE)
    found = checks.c2(lasting, zone, whole, of_chain)
    assert 0.78 < found["largest_rank_correlation_of_neighbours"] <= 0.85
    assert found["passes_a"] and found["largest_rank_correlation_three_apart"] > 0.78
    assert not found["passes_b"] and not found["passes"]


def test_c2_a_and_b_read_pairs_of_5000_a_scans_or_more_only() -> None:
    # one pattern through zones of 48 x 48 = 2,304 A-scans: no pair is read
    generator = np.random.default_rng(13)
    (zone, whole), of_chain = planted_zones(), chain_noise(generator)
    one_pattern = np.broadcast_to(laplace(generator, SHAPE[1:]), SHAPE)
    found = checks.c2(one_pattern, zone, whole, of_chain)
    assert found["pairs_of_neighbours_read"] == 0 and found["passes_a"] and found["passes_b"]
    assert found["largest_rank_correlation_of_neighbours"] is None
    # the pairs that the check read before the addendum stand beside, with no bound
    assert found["largest_rank_correlation_of_neighbours_by_the_centre_of_a_voxel"] > 0.999
    assert found["least_a_scans_of_a_pair"] == 5000


def test_c2_c_holds_the_largest_noise_of_a_zone_against_the_chain() -> None:
    generator = np.random.default_rng(4)
    (zone, whole), of_chain = planted_zones(), chain_noise(generator)
    anew = laplace(generator, SHAPE)
    assert checks.c2(anew, zone, whole, of_chain)["passes_c"]
    weak = checks.c2(0.5 * anew, zone, whole, of_chain)
    assert not weak["zone_noise_within_limit"] and not weak["passes_c"]
    assert weak["passes_a"] and weak["passes_b"] and not weak["passes"]
    # a factor f on the noise is taken out before the comparison
    found = checks.c2(0.5 * anew, zone, whole, of_chain, factor=0.5)
    assert found["passes"] and found["noise_divided_by"] == 0.5
    # where the law is another, (c) is printed and not asked
    printed = checks.c2(0.5 * anew, zone, whole, of_chain, zone_noise_asked=False)
    assert printed["passes"] and not printed["zone_noise_within_limit"]
    # (c) reads the samples by their centre: the sample that the border cuts is in it
    assert [row["a_scans_read"] for row in found["zone_noise"]] == [48 * 48, 48 * 48]
    without = anew.copy()
    without[3] = -5.0
    assert not checks.c2(without, zone, whole, of_chain)["passes_c"]


# ----------------------------------------------------------------------------
# C3
# ----------------------------------------------------------------------------
def test_c3_i_names_a_sample_without_noise() -> None:
    generator = np.random.default_rng(5)
    zone, _ = planted_zones()
    noise = laplace(generator, SHAPE)
    found = checks.c3(noise, zone)
    assert found["passes_i"] and found["passes_ii"] and found["passes"]
    noise[6] = 0.0
    found = checks.c3(noise, zone, signal=np.maximum(noise, 0.0))
    assert not found["passes_i"] and not found["passes"]
    assert found["samples_that_fail"] == [6]
    assert found["share_of_voxels_exactly_0_in_the_signal"][6] == 1.0
    # a quarter of the fullest inner sample is enough
    noise[6] = np.where(generator.random(SHAPE[1:]) < 0.15, 1.0, -1.0)
    assert checks.c3(noise, zone)["passes"]
    noise[6] = np.where(generator.random(SHAPE[1:]) < 0.05, 1.0, -1.0)
    assert not checks.c3(noise, zone)["passes"]


def test_c3_ii_fails_exact_zeros_below_the_zones_and_passes_noise_there() -> None:
    """Half of the last sample lies below the zones. With exact zeros there the sample
    still has noise enough for (i), as the stack as built has on the grid of the
    experiment, and (ii) fails; with noise there both halves pass."""
    generator = np.random.default_rng(8)
    zone, _ = planted_zones()
    zone[7, :, : SHAPE[2] // 2] = 2
    below = zone == 2
    noise = laplace(generator, SHAPE)
    found = checks.c3(noise, zone, signal=np.maximum(noise, 0.0))
    assert found["passes_i"] and found["passes_ii"] and found["passes"]
    assert found["voxels_below_the_zones"] == SHAPE[1] * SHAPE[2] // 2
    assert found["below_the_zones_share_with_noise_exactly_0"] == 0.0
    zeros = noise.copy()
    zeros[below] = 0.0
    found = checks.c3(zeros, zone, signal=np.maximum(zeros, 0.0))
    assert found["passes_i"] and not found["passes_ii"] and not found["passes"]
    assert found["share_of_the_last_sample_below_the_zones"] == 0.5
    assert found["below_the_zones_share_with_noise_exactly_0"] == 1.0
    assert found["below_the_zones_share_with_signal_exactly_0"] == 1.0
    # a tenth is the bound: 6 % of exact zeros pass, 15 % fail
    for share, passes in ((0.06, True), (0.15, False)):
        some = noise.copy()
        some[below & (generator.random(SHAPE) < share)] = 0.0
        found = checks.c3(some, zone)
        assert found["passes_ii"] is passes, share
        assert found["below_the_zones_share_with_noise_exactly_0"] == pytest.approx(
            share, abs=0.03
        )


def test_c3_ii_is_read_from_500_voxels_below_the_zones_on() -> None:
    generator = np.random.default_rng(14)
    zone, _ = planted_zones()
    noise = laplace(generator, SHAPE)
    zone[7, :10, :40] = 2  # 400 voxels below the zones, all exact zeros
    noise[zone == 2] = 0.0
    found = checks.c3(noise, zone)
    assert not found["below_the_zones_read"] and found["passes_ii"] and found["passes"]
    zone[7, :13, :40] = 2  # 520
    noise[zone == 2] = 0.0
    found = checks.c3(noise, zone)
    assert found["below_the_zones_read"] and not found["passes_ii"]
    # a volume with no voxel below the zones passes the second half
    zone, _ = planted_zones()
    found = checks.c3(laplace(generator, SHAPE), zone)
    assert found["voxels_below_the_zones"] == 0 and found["passes_ii"]
    assert found["below_the_zones_share_with_noise_exactly_0"] is None


# ----------------------------------------------------------------------------
# C4
# ----------------------------------------------------------------------------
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


def test_c4_passes_a_volume_without_a_tail() -> None:
    signal, tail, klass, could = planted_scan(copies=False)
    signal[2:] = np.where(tail[2:], 0.0, signal[2:])
    found = checks.c4(signal, np.zeros(SHAPE, dtype=bool), klass, could)
    assert found["passes"] and found["voxels_with_the_tail_label"] == 0
    assert found["dice_of_the_rule_on_the_tail_label"] == 0.0


# ----------------------------------------------------------------------------
# C5
# ----------------------------------------------------------------------------
CLEAN = "import json\nimport numpy as np\nfrom scipy import ndimage\n"


@pytest.mark.parametrize(
    "line",
    [
        "import tubes",
        "import truth.tubes as raster",
        "from truth import tubes",
        "from field_truth import arrays",
        "import joined",
        "from experiment import tubes",
    ],
)
def test_c5_a_fails_a_maker_that_imports_the_truth(line: str) -> None:
    found = checks.c5(CLEAN + line + "\n")
    assert found["imports_of_the_truth"] and not found["passes_a"] and not found["passes"]


def test_c5_a_passes_a_maker_that_imports_nothing_of_the_truth() -> None:
    found = checks.c5(CLEAN + "truthful = 1  # a word is no import\n")
    assert found["passes_a"] and found["passes"] and not found["imports_of_the_truth"]
    # an import by a name that is made at run time cannot be read off the syntax tree
    for line in ("module = __import__(name)", "import importlib"):
        found = checks.c5(CLEAN + line + "\n")
        assert found["imports_by_a_name_made_at_run_time"] and not found["passes"]


def test_c5_a_fails_a_run_that_loaded_or_opened_the_truth() -> None:
    clean = ["/x/exp1/volumes/volumes.py", "/x/site-packages/numpy/__init__.py"]
    assert checks.c5(CLEAN, loaded=clean, opened=["/x/exp1/volumes/families.json"])["passes"]
    found = checks.c5(CLEAN, loaded=clean + ["/x/exp1/truth/tubes.py"], opened=[])
    assert found["modules_loaded_from_the_truth"] == ["/x/exp1/truth/tubes.py"]
    assert not found["passes_a"] and not found["passes"]
    found = checks.c5(CLEAN, loaded=clean, opened=["/x/exp1/truth/arrays/field6001.npz"])
    assert found["files_opened_in_the_truth"] and not found["passes"]
    # a directory is meant, not a word in a name
    assert checks.c5(CLEAN, loaded=clean, opened=["/x/exp1/volumes/truthful.json"])["passes"]


def test_c5_b_fails_other_bytes_and_passes_the_same() -> None:
    first = {"volume": "a" * 64, "tail_free": "b" * 64}
    found = checks.c5(CLEAN, first=first, second=dict(first))
    assert found["passes_b"] and found["passes"]
    assert found["same_digests_without_the_truth"] == {"volume": True, "tail_free": True}
    for other in ({"volume": "a" * 64, "tail_free": "c" * 64}, {"volume": "a" * 64}, {}):
        found = checks.c5(CLEAN, first=first, second=other)
        assert not found["passes_b"] and not found["passes"], other
    # a half that is not handed over is not read
    assert checks.c5(CLEAN)["same_digests_without_the_truth"] is None


# ----------------------------------------------------------------------------
# the limits
# ----------------------------------------------------------------------------
def test_the_limits_are_those_of_the_protocol_and_its_addendum() -> None:
    bounds = checks.limits()
    assert bounds["least_voxels"] == 500
    assert bounds["C1"]["most_correlation_of_grain"] == 0.95
    # addendum 1, B.6 and E.2: two bounds of C2, and a least number of its own
    assert bounds["C2"]["most_rank_correlation"] == 0.85
    assert bounds["C2"]["most_rank_correlation_three_apart"] == 0.5
    assert bounds["C2"]["samples_apart_of_the_second_bound"] == 3
    assert bounds["C2"]["least_a_scans"] == 5000
    assert bounds["C2"]["zone_noise_within"] == 0.10
    assert bounds["C2"]["noise_over_f"] is True
    assert bounds["C2"]["asked_of_noise_family"] == "laplace"
    assert bounds["C3"]["least_share_of_the_fullest_inner_sample"] == 0.25
    assert bounds["C3"]["most_share_below_the_zones_with_noise_exactly_0"] == 0.10
    assert bounds["C4"]["same_within"] == 0.02
    assert bounds["C4"]["least_values_v"] == [0.0, 0.02]  # the rule as worded comes first
    assert bounds["C4"]["most_dice_on_tail"] == 0.5
    assert bounds["C4"]["most_lift_of_l"] == 0.05
    assert bounds["C4"]["threshold_percentiles"] == [50.0, 99.5, 40]
    assert set(bounds["C5"]["modules_of_the_truth"]) == {
        "truth",
        "tubes",
        "field_truth",
        "joined",
    }
