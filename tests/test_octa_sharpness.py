"""The ``sharpness`` of a preset, with which a share of the flow of every slab lies spread over
the places about it, and with which the rows and the places of one scan differ.

The share that is spread is one map for all slabs of a scan, of a constant and three random
levels, two of the rows and one of the places, that go with the motion of the scan. A slab
shows its flow less that share, and that share of the mean of its flow about the place. The
noise-free map is spread as the flow is, and the labels follow it: a fine vessel is not
visible where the rows of a scan are not sharp.

Each rule is worked out a second time here, with code of the tests' own: a Gaussian as the
matrix of its weights, a level of random numbers from those that the generator of its key
gives, read between the places at which they are drawn; and what a record says of all scans, a
spread and a length, is held against hundreds of them. Then whole scans of a device of one
volume and of one of two, with displaced B-scans, tails, shadows and static noise, are put
together again from the steps of the chain, with the speckle and the noise that the scan has
without the record.

The networks are level vessels and the little eye of the helpers, in a field of 1 mm with 100
A-scans a side. Nothing is downloaded, and no test reads a file from outside the package.
"""

import dataclasses
import json
import math
import os
import subprocess
import sys
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from octa_helpers import (
    A_SHARPNESS,
    ARTERY,
    FLAT,
    PATTERN,
    digests,
    event,
    little_eye,
    mesh,
    network,
    planted,
    scan_with,
    vessel,
)

from vivarium_eye_vessels.octa.acquire import (
    Shot,
    acquire,
    cells_at_a_scans,
    project,
    share_spread,
    spread_out,
)
from vivarium_eye_vessels.octa.compose import (
    flow_factor,
    noise_gain,
    static_noise,
    zone_fields,
)
from vivarium_eye_vessels.octa.labels import Policy, labels
from vivarium_eye_vessels.octa.presets import (
    Preset,
    Sharpness,
    preset,
)
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.octa.scene import Scene, build_scene

# The number of the stream of its random numbers.
OF_THE_SHARPNESS = 7016
# The pattern of the scans: so many A-scans a side, so many um apart.
SIDE, PITCH_UM = 100, 10.0
SLABS = ("superficial", "deep")
# A level of a sharpness that is nothing.
NONE = (0.0, 10.0)


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn. In a run of all tests that is so anyway; this file run
    alone is no other."""
    with np.errstate(all="raise"):
        yield


# ----------------------------------------------------------------------------
# presets of the tests, and Gaussian means and random numbers of their own
# ----------------------------------------------------------------------------
def small(name: str = "plex_3mm", **changes: Any) -> Preset:
    """A preset with the small pattern: 100 A-scans a side over 1 mm."""
    return preset(name, **{**PATTERN, **changes})


def gaussian(sigma: float, count: int) -> np.ndarray:
    """The Gaussian means of ``count`` numbers in a row as the matrix of their weights, a
    line for each. A mean ends four sigmas from its middle. Beyond an end of the row it
    repeats the last number."""
    away = np.arange(-math.floor(4.0 * sigma + 0.5), math.floor(4.0 * sigma + 0.5) + 1)
    weights = np.exp(-0.5 * (away / sigma) ** 2)
    line, step = np.indices((count, len(away)))
    taken = np.clip(line + away[step], 0, count - 1)
    matrix = np.zeros((count, count))
    np.add.at(matrix, (line, taken), (weights / weights.sum())[step])
    return matrix


def mean_about(a_map: np.ndarray, sigma: float) -> np.ndarray:
    """The means of a map under a Gaussian about each of its places."""
    down, across = (gaussian(sigma, count) for count in a_map.shape)
    with np.errstate(under="ignore"):
        return down @ a_map @ across.T


def drawn(seed: int, *key: int, shape: Sequence[int]) -> np.ndarray:
    """The standard normal numbers of the generator that a seed and a key name."""
    return np.random.default_rng(np.random.SeedSequence([seed, *key])).standard_normal(shape)


# ----------------------------------------------------------------------------
# how sharply a scan shows its vessels
# ----------------------------------------------------------------------------
def level_by_hand(seed: int, part: int, over_px: float, counts: Sequence[int]) -> np.ndarray:
    """One of the three levels of a sharpness, of unit variance over all scans, at ``counts``
    places along each of its axes. The numbers of the generator of its key lie as many whole
    places apart as go eight times into its length ``over_px``, one at the least, and begin
    four lengths and two numbers before the first place. Of each the level has a Gaussian
    weight, all of them over the root of the sum of their squares, and between two numbers it
    goes in proportion."""
    apart = max(math.floor(over_px / 8.0), 1)
    sigma = over_px / apart
    before = math.floor(4.0 * sigma) + 2
    sizes = [2 * before + 2 + (count - 1) // apart for count in counts]
    level = drawn(seed, OF_THE_SHARPNESS, part, shape=sizes)
    reach = math.floor(4.0 * sigma + 0.5)
    weights = [math.exp(-0.5 * (step / sigma) ** 2) for step in range(-reach, reach + 1)]
    size = math.sqrt(sum(weight * weight for weight in weights))
    for axis, count in enumerate(counts):
        read = np.zeros((count, sizes[axis]))
        for place in range(count):
            first, past = divmod(place, apart)
            for step, weight in zip(range(-reach, reach + 1), weights):
                read[place, before + first + step] += (1.0 - past / apart) * weight / size
                read[place, before + first + 1 + step] += past / apart * weight / size
        level = np.moveaxis(np.tensordot(read, level, axes=(1, axis)), 0, axis)
    return level


def share_by_hand(
    sharpness: Sharpness, shape: tuple[int, int], pitch_um: float, seed: int, motion: float
) -> np.ndarray:
    """The share of the flow that a scan spreads: the constant, and by the motion of the scan
    a level of the rows that changes slowly, one that changes quickly and one of the places;
    held between 0 and 0.8."""
    (slow, slow_um), (quick, quick_um) = sharpness.slow_rows, sharpness.quick_rows
    places, places_um = sharpness.places
    of_rows = slow * level_by_hand(seed, 0, slow_um / pitch_um, shape[:1])
    of_rows += quick * level_by_hand(seed, 1, quick_um / pitch_um, shape[:1])
    of_places = places * level_by_hand(seed, 2, places_um / pitch_um, shape)
    share = sharpness.share + motion * (of_rows[:, None] + of_places)
    return np.minimum(np.maximum(share, 0.0), 0.8)


def test_the_share_that_is_spread_has_two_levels_of_the_rows_and_one_of_the_places() -> None:
    """The share at every A-scan is the one that is worked out here from the numbers of the
    keys 0, 1 and 2, with lengths of 60, 4 and 24 A-scans, on a picture that is wider than
    high. The motion of the scan is a factor on all three levels: much of it takes the share
    to its bounds, 0 and 0.8, and none leaves the constant everywhere. Without a level of the
    places a row has one share. A length over more than 256 A-scans is refused by its name."""
    device = Sharpness(0.4, (0.05, 300.0), (0.1, 20.0), (0.08, 120.0), (14.0, 22.0))
    shape, seed = (37, 52), 2**66
    for motion in (1.0, 0.5, 9.0):
        found = share_spread(device, shape, 5.0, seed, motion)
        by_hand = share_by_hand(device, shape, 5.0, seed, motion)
        np.testing.assert_allclose(found, by_hand, atol=1e-12)
        at_its_bounds = found.min() == 0.0 and found.max() == 0.8
        assert at_its_bounds == (motion == 9.0) and np.ptp(found) > 0.05
    assert np.array_equal(share_spread(device, shape, 5.0, seed, 0.0), np.full(shape, 0.4))

    of_rows = dataclasses.replace(device, places=NONE)
    found = share_spread(of_rows, shape, 5.0, seed, 1.0)
    assert np.array_equal(found, np.repeat(found[:, :1], shape[1], axis=1))
    assert len(np.unique(found[:, 0])) == shape[0]
    for name in ("slow_rows", "quick_rows", "places"):
        too_long = dataclasses.replace(device, **{name: (0.1, 1300.0)})
        with pytest.raises(ValueError, match=f"sharpness.{name}"):
            share_spread(too_long, shape, 5.0, seed, 1.0)


@pytest.mark.parametrize("name", ["slow_rows", "quick_rows", "places"])
def test_a_level_of_a_sharpness_has_its_spread_and_its_length_over_all_scans(
    name: str,
) -> None:
    """Of 600 scans with one level alone. Over the scans the share has the standard deviation
    of the record at every place, and two places are alike by exp(-1 / 4) where they lie its
    length apart and by exp(-1) at twice as far. A level that changes over five times the
    picture is next to one number in each scan, and as far from scan to scan as the record
    says."""
    shape = (41, 41) if name == "places" else (41, 1)
    for over_um, within in ((200.0, None), (2000.0, 0.2)):
        alone = {"slow_rows": NONE, "quick_rows": NONE, "places": NONE, name: (0.05, over_um)}
        device = Sharpness(share=0.4, blur_um=(14.0, 22.0), **alone)
        shares = np.array(
            [share_spread(device, shape, PITCH_UM, seed, 1.0) for seed in range(600)]
        )
        level = (shares[:, ::20, ::20] - 0.4) / 0.05
        assert np.abs(level.mean(axis=0)).max() < 0.15
        assert level.std(axis=0).mean() == pytest.approx(1.0, abs=0.06)
        if within is not None:
            assert (shares / 0.05).std(axis=(1, 2)).max() < within
            continue
        pairs = [np.moveaxis(level, 1, 0)]
        if name == "places":
            pairs.append(np.moveaxis(level, 2, 0))
        for first, second, third in pairs:
            for other, alike in ((second, math.exp(-0.25)), (third, math.exp(-1.0))):
                assert (first * other).mean() == pytest.approx(alike, abs=0.1)


def test_a_share_of_the_flow_is_its_mean_about_the_place_and_a_level_flow_stays() -> None:
    """What a slab shows is the flow less its share, and that share of the mean of the flow
    under a Gaussian that repeats the flow of the edge, worked out here from the weights of
    the Gaussian. So a level flow keeps its light wherever the share is what it may, and a
    share of 0 leaves the flow to the last bit. A sigma over more than 256 places is refused
    by its name."""
    draws = np.random.default_rng(12)
    flow, share = 1.4 * draws.random((36, 50)), 0.8 * draws.random((36, 50))
    found = spread_out(flow, share, 23.0, 10.0)
    by_hand = flow - share * (flow - mean_about(flow, 2.3))
    np.testing.assert_allclose(found, by_hand, atol=1e-12)
    assert np.abs(found - flow).max() > 0.4
    level = np.full((36, 50), 0.37)
    np.testing.assert_allclose(spread_out(level, share, 23.0, 10.0), level, atol=1e-14)
    assert np.array_equal(spread_out(flow, np.zeros((36, 50)), 23.0, 10.0), flow)
    with pytest.raises(ValueError, match="sharpness.blur_um"):
        spread_out(flow, share, 1300.0, 5.0)


# ----------------------------------------------------------------------------
# whole scans from the steps of the chain
# ----------------------------------------------------------------------------
def scan_by_hand(made: Scene, shot: Shot, slab: str) -> tuple[np.ndarray, np.ndarray]:
    """``linear`` and ``clean`` of a slab of a shot without lines and blinks, put together
    again. Of every volume the cells are read where its A-scans read them. From them come the
    flow of the slab, its tail and what the scan shows of the vessels above it, with the
    speckle that the seed gives each, times what the reflectance leaves, and the noise-free
    map. Each is the mean of the volumes, smoothed. Of the flow and of the noise-free map a
    share is spread, by the share that is worked out here and the sigma of the slab. Where
    projections are removed the flow loses what the vessels above take and is kept where it
    stands above what is left of the tail. The slab is the largest of flow, tail and noise."""
    device, record = made.preset, shot.record
    scan, seed, shape = Acquisition(**record["acquisition"]), record["seed"], (SIDE, SIDE)
    rule, unit = device.slabs[slab], record["plateau_gain"]
    logs = record["reflectance_log10"]
    of_flow = flow_factor(logs, scan.signal, device.flow_coupling)
    cv = device.speckle_cv * scan.speckle
    flow, clean, tail, above = (np.zeros(shape) for _ in range(4))
    for volume, moved in enumerate(record["volumes"]):
        cells = cells_at_a_scans(made, device.beam_fwhm_um, volume, moved["shift_px"])
        own = project(made, cells, seed, volume, cv, [slab])
        flow += own.flow[slab] * of_flow
        clean += own.clean[slab]
        for total, stream in ((tail, "tail"), (above, "speckle")):
            over = project(made, cells, seed, volume, cv, [slab], stream=stream, above=True)
            total += over.flow[slab] * of_flow
    flow, clean, tail, above = (
        mean_about(total / device.volumes, device.smooth_px)
        for total in (flow, clean, tail, above)
    )
    if device.sharpness is not None:
        share = share_by_hand(device.sharpness, shape, PITCH_UM, seed, scan.motion)
        sigma_px = device.sharpness.blur_um[1 if rule.removal else 0] / PITCH_UM
        flow, clean = (
            (1.0 - share) * one + share * mean_about(one, sigma_px) for one in (flow, clean)
        )
    tail *= device.tail_weight * scan.tails
    if rule.removal:
        tail *= device.removal_residue
        flow *= 1.0 - device.removal_loss * np.minimum(above / unit, 1.0)
        flow = np.where(flow > tail, flow, 0.0)
    noise = static_noise(
        made, zone_fields(made, seed), slab, unit, noise_gain(logs), scan.background
    )
    return np.maximum(np.maximum(rule.gain * flow, tail), noise) / unit, clean


# A scan with less speckle and less motion than the nominal one, a tilt and two shadows.
A_SCAN = Acquisition(speckle=0.8, motion=0.7, tilt=0.3, floaters=2)


def displaced(device: Preset, seed: int, scan: Acquisition = A_SCAN) -> tuple[Scene, Shot]:
    """The little eye under a preset, and a scan of it of which six B-scans of every volume
    are displaced, those of the second volume 20 lines on."""
    assert device.tail_by_calibre_um == 0
    made = build_scene(*little_eye(), FLAT, device)
    plans = [
        planted(events=[event(30 + 20 * volume, step_um=(30.0, -40.0), hold=6)])
        for volume in range(device.volumes)
    ]
    return made, scan_with(made, seed, scan, plans, slabs=SLABS)


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
def test_a_scan_spreads_a_share_of_the_flow_of_its_slabs_and_none_of_tail_and_noise(
    name: str,
) -> None:
    """A scan of a device of one volume and one of a device of two are the scans that are put
    together here. One map says for every slab which share of its flow is spread, and the
    record has it; a slab from which projections are removed has the second of the two sigmas.
    The noise-free map is spread as the flow is. The tails, what the scan shows of the vessels
    above a slab and the static noise are as sharp as without the record. In a scan without
    motion the share is the constant of the record."""
    device = small(name, sharpness=A_SHARPNESS, removal_loss=0.5)
    made, shot = displaced(device, 12)
    share = share_by_hand(A_SHARPNESS, (SIDE, SIDE), PITCH_UM, 12, 0.7)
    assert shot.record["share_spread"].dtype == np.float32
    np.testing.assert_allclose(shot.record["share_spread"], share, atol=1e-7)
    assert share.min() < 0.1 and share.max() > 0.3
    _, plain = displaced(dataclasses.replace(device, sharpness=None), 12)
    assert plain.record["share_spread"] is None
    for slab in SLABS:
        linear, clean = scan_by_hand(made, shot, slab)
        np.testing.assert_allclose(shot.linear[slab], linear, atol=2e-6)
        np.testing.assert_allclose(shot.clean[slab], clean, atol=1e-6)
        for part in ("linear", "clean"):
            sharp = getattr(plain, part)[slab]
            assert np.abs(getattr(shot, part)[slab] - sharp).max() > 0.05, part
    still = acquire(made, 12, dataclasses.replace(A_SCAN, motion=0.0), ["deep"])
    assert np.all(still.record["share_spread"] == np.float32(A_SHARPNESS.share))


def test_what_moves_and_what_lies_beside_the_flow_is_the_same_with_the_record() -> None:
    """Vessels in the lower half of a field, in a scan with much motion, a blink and two
    shadows. With a sharpness its events, its strips and its blink, the shift
    of every A-scan, its reflectance and the maps of its lines are those of the scan of the
    same seed without the record; and where no flow is spread to, in the upper rows, every
    slab has its static noise to the last bit. In the lower half the pictures are others."""
    tables = network(
        [
            vessel((0.0, -0.25), 4.0, 6.0, 50.0),
            vessel((0.0, -0.32), -3.0, 40.0, 42.0, kind=ARTERY),
            vessel((0.0, -0.28), 0.0, 6.0, 150.0, bed=3),
        ]
    )
    scan = Acquisition(motion=4.0, floaters=2, blinks=1)
    device = small("angiovue_6mm_hd")
    plain, shot = (
        acquire(build_scene(*tables, FLAT, one), 9, scan)
        for one in (device, dataclasses.replace(device, sharpness=A_SHARPNESS))
    )
    assert all(of["events"] for of in shot.record["volumes"])
    assert shot.record["strips"] and any(of["blinks"] for of in shot.record["volumes"])
    for with_it, without in zip(shot.record["volumes"], plain.record["volumes"]):
        assert set(with_it) == set(without)
        for entry, value in without.items():
            assert np.array_equal(with_it[entry], value), entry
    assert shot.record["strips"] == plain.record["strips"]
    maps = ("reflectance_log10", "rise", "line_gain", "blink", "displacement_um")
    for entry in (*maps, "doubling_um"):
        assert np.array_equal(shot.record[entry], plain.record[entry]), entry
    assert shot.record["counts"] == plain.record["counts"]
    for slab in device.slabs:
        upper, before = shot.linear[slab][:45], plain.linear[slab][:45]
        assert np.array_equal(upper, before) and before.max() > 0.05
        assert np.abs(shot.linear[slab][60:] - plain.linear[slab][60:]).max() > 0.1


# ----------------------------------------------------------------------------
# the labels follow a sharpness
# ----------------------------------------------------------------------------
# Rows of which some are sharp and others are not, at the bounds of the share, and a scan of
# them in which no B-scan is displaced.
SHARP_AND_NOT = Sharpness(0.4, (1.0, 120.0), NONE, NONE, (30.0, 40.0))


def still_scan(made: Scene, seed: int, **settings: float) -> Shot:
    """A scan with the motion setting of the nominal one, and so with a share that changes,
    in which nothing moved."""
    nothing = [planted() for _ in range(made.preset.volumes)]
    return scan_with(made, seed, Acquisition(**settings), nothing, slabs=SLABS)


def test_a_fine_vessel_is_visible_in_sharp_rows_alone_and_a_wide_one_in_all() -> None:
    """Two fine vessels, one of each slab, and a wide one run across the rows of a scan, some
    of which are sharp and others not. In every sharp row the label of what a scan can show
    has the fine vessels, and is that of the scan without the record; in a row that is not
    sharp it has neither of them. The wide vessel is in the label of every row."""
    tables = network(
        [
            vessel((-0.305, 0.0), 90.0, 5.0, 52.5),
            vessel((0.205, 0.0), 90.0, 60.0, 40.0, kind=ARTERY),
            vessel((-0.105, 0.0), 90.0, 5.0, 152.5, bed=3),
        ]
    )
    visible = []
    for sharpness in (SHARP_AND_NOT, None):
        made = build_scene(*tables, FLAT, small(sharpness=sharpness))
        shot = still_scan(made, 4)
        visible.append(labels(made, shot, policies=False))
        if sharpness is not None:
            share = shot.record["share_spread"][:, 0]
    with_it, without = visible
    sharp, not_sharp = share == 0, share == np.float32(0.8)
    assert sharp.sum() >= 15 and not_sharp.sum() >= 15
    for slab, column in (("superficial", 19), ("deep", 39)):
        found, before = (of[f"visible_{slab}"] for of in (with_it, without))
        about = np.s_[column - 6 : column + 7]
        assert before[:, column].all() and found[sharp, column].all(), slab
        assert np.array_equal(found[sharp], before[sharp]), slab
        assert not found[not_sharp][:, about].any(), slab
    of_the_wide = with_it["visible_superficial"][:, 65:76]
    assert (of_the_wide.sum(axis=1) >= 5).all() and of_the_wide[:, 3:8].all()


def test_the_labels_expect_the_flow_as_the_scan_has_spread_it() -> None:
    """In a scan without speckle, noise and tails the picture before its display is what the
    labels expect: a policy that marks from a grey level on marks what the picture has from
    that level on, in both slabs, in sharp rows and in the others. In the rows that are not
    sharp it marks another thing without the record."""
    tables = network([*mesh(0.11, 6.5, 55.0), *mesh(0.13, 6.0, 150.0, bed=3)])
    display = dataclasses.replace(small().display, white=0.8)
    greys = {"superficial": 70.0, "deep": 60.0}
    marked: dict[Any, np.ndarray] = {}
    for sharpness in (SHARP_AND_NOT, None):
        device = small(sharpness=sharpness, display=display)
        made = build_scene(*tables, FLAT, device)
        shot = still_scan(made, 4, speckle=0.0, background=0.0, tails=0.0)
        policies = {
            slab: Policy(slab, (1, 2, 3), whole=False, seen=False, draw="expected", grey=grey)
            for slab, grey in greys.items()
        }
        found = labels(made, shot, policies=policies)
        for slab in SLABS:
            marked[slab, sharpness is None] = found[slab]
            if sharpness is not None:
                marked[slab] = 255.0 * shot.linear[slab] / display.white >= greys[slab]
                share = shot.record["share_spread"][:, 0]

    def overlap(one: np.ndarray, other: np.ndarray) -> float:
        return 2.0 * (one & other).sum() / (one.sum() + other.sum())

    assert min((share < 0.1).sum(), (share > 0.6).sum()) >= 20
    for slab in SLABS:
        for rows in (share < 0.1, share > 0.6):
            assert overlap(marked[slab, False][rows], marked[slab][rows]) > 0.92, slab
        assert overlap(marked[slab, True][share > 0.6], marked[slab][share > 0.6]) < 0.8


# ----------------------------------------------------------------------------
# a seed is one scan
# ----------------------------------------------------------------------------
def test_a_scan_with_a_sharpness_is_one_scan_of_its_seed_in_every_process() -> None:
    """The pictures, the noise-free maps and the maps of the record, the share that is spread
    among them, are the same a second time and in a process of its own. The scan with another
    seed has another share, other noise-free maps and other pictures."""
    script = "\n".join(
        [
            "import json, sys",
            f"sys.path.insert(0, {str(Path(__file__).parent)!r})",
            "from octa_helpers import *",
            "device = preset('angiovue_6mm_hd', **PATTERN, sharpness=A_SHARPNESS)",
            "made = build_scene(*little_eye(), FLAT, device)",
            "shot = acquire(made, 21, Acquisition(motion=2.0))",
            "print(json.dumps(digests(shot, record=True)))",
        ]
    )
    printed = subprocess.run(
        [sys.executable, "-c", script],
        check=True,
        capture_output=True,
        text=True,
        env=os.environ,
    ).stdout

    def scanned(seed: int) -> dict[str, str]:
        device = small("angiovue_6mm_hd", sharpness=A_SHARPNESS)
        made = build_scene(*little_eye(), FLAT, device)
        return digests(acquire(made, seed, Acquisition(motion=2.0)), record=True)

    here = scanned(21)
    assert "share_spread" in here and json.loads(printed) == here == scanned(21)
    other = scanned(22)
    pictures = [f"{part}.{slab}" for part in ("images", "linear", "clean") for slab in SLABS]
    for name in ("share_spread", *pictures):
        assert other[name] != here[name], name
