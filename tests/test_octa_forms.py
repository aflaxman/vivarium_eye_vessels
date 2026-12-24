"""The five forms of the OCTA instrument that are off unless a preset has them: the
picture is held at a level where its local background is taken (``background_most``), it
loses a second background over a wider reach (``background_wide``), a thin vessel has gaps
where no red cell passed (``gaps``), a slab shows what lies near its bottom more weakly
(``fade``), and the eye drifts, so that every B-scan of a volume lies a little aside of the
one before it (``drift_um``, ``drift_even``, ``drift_back``).

Each rule is worked out a second time here, with code of the tests' own: a Gaussian as
the matrix of its weights, the places without a red cell from the looks of blood place by
place, what a slab keeps of a vessel from the depth of its axis, and the walk of a drift
B-scan by B-scan. What is random is held against numbers that are drawn here from the
generators that the rule names. Then the forms are followed through a whole scan: a
form acts on the pictures, the noise-free maps and the tails that its rule names, and on
nothing else; the labels expect what the forms leave of a vessel in the mean of all
scans, where the A-scans of the scan read it; and a form that is off leaves every array
as it is, to the last bit.

The networks are level vessels and the little eye of the helpers, in fields of 0.4 and
1 mm. The plan of a drift by itself is held with the plans of the other motions
(``tests/test_octa_motion.py``), and the preset that has the five forms on with the others
(``tests/test_octa_presets.py``). Nothing is downloaded, and no test reads a file from
outside the package.
"""

import dataclasses
import json
import math
import os
import re
import subprocess
import sys
from collections.abc import Iterator, Sequence
from pathlib import Path
from statistics import NormalDist
from typing import Any

import numpy as np
import pytest
from octa_helpers import (
    ARTERY,
    CORE,
    FLAT,
    FLAT_DEPTHS_UM,
    MANY_GAPS,
    PATTERN,
    Tables,
    a_scan_with_every_form,
    digest,
    digests,
    event,
    forms_that_are_off,
    little_eye,
    network,
    planted,
    scan_with,
    strip,
    vessel,
    walk_of_a_drift,
    with_drift,
    with_every_form,
)
from scipy import ndimage

from vivarium_eye_vessels.octa import labels as lb
from vivarium_eye_vessels.octa import presets, truth
from vivarium_eye_vessels.octa.acquire import (
    Sampled,
    Shot,
    acquire,
    beam_sigmas_px,
    cell_under_beam,
    cells_at_a_scans,
    grey_levels,
    looks_seen,
    merged,
    processed,
    project,
    share_in_gaps,
    with_gaps,
)
from vivarium_eye_vessels.octa.compose import flow_factor, static_noise
from vivarium_eye_vessels.octa.labels import Policy, labels
from vivarium_eye_vessels.octa.presets import (
    PRESETS,
    Gaps,
    Noise,
    Preset,
    SlabRule,
    preset,
)
from vivarium_eye_vessels.octa.randomise import QUIET, Acquisition
from vivarium_eye_vessels.octa.scene import Scene, build_scene
from vivarium_eye_vessels.octa.surfaces import from_layer_grid

# A smaller pattern than that of the helpers: 40 A-scans a side, 10 um apart.
TINY = {"field_mm": 0.4, "a_scans": 40, "b_scans": 40, "export_pixels": 40}
# The nominal scan without motion and without static noise: flow and tails alone.
WITH_TAILS = Acquisition(background=0.0, motion=0.0)
# The number of the stream of random numbers of the gaps.
OF_THE_GAPS = 7010


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn. In a run of all tests that is so anyway; this file run
    alone is no other."""
    with np.errstate(all="raise"):
        yield


# ----------------------------------------------------------------------------
# presets and networks of the tests, and a Gaussian of their own
# ----------------------------------------------------------------------------
def small(name: str = "plex_3mm", **changes: Any) -> Preset:
    """A preset with the small pattern: 100 A-scans a side over 1 mm."""
    return preset(name, **{**PATTERN, **changes})


def with_slab(device: Preset, slab: str, **changes: Any) -> Preset:
    """A preset with another rule for one of its slabs."""
    rule = dataclasses.replace(device.slabs[slab], **changes)
    return dataclasses.replace(device, slabs={**device.slabs, slab: rule})


def weights_of(sigma: float, count: int, around: bool) -> np.ndarray:
    """A Gaussian over ``count`` numbers in a row as the matrix of its weights: line n
    has what the number n takes of each. It ends four sigmas from its middle. Beyond an
    end of the row it goes on at the other end (``around``), or reads the last number."""
    reach = int(4.0 * sigma + 0.5)
    steps = range(-reach, reach + 1)
    weights = [math.exp(-0.5 * (step / sigma) ** 2) if sigma else 1.0 for step in steps]
    matrix = np.zeros((count, count))
    for place in range(count):
        for step, weight in zip(steps, weights):
            at = place + step
            at = at % count if around else min(max(at, 0), count - 1)
            matrix[place, at] += weight / sum(weights)
    return matrix


def field_by_hand(key: Sequence[int], sigma: tuple[float, float], side: int) -> np.ndarray:
    """A random field over ``side`` x ``side`` A-scans: standard normal numbers of the
    generator that ``key`` names, under a Gaussian of a sigma across the rows and one
    along them that goes round the edges, over their standard deviation."""
    sequence = np.random.SeedSequence(list(key))
    normals = np.random.default_rng(sequence).standard_normal((side, side))
    across, along = (weights_of(one, side, around=True) for one in sigma)
    with np.errstate(under="ignore"):
        field = across @ normals @ along.T
    return field / math.sqrt(((field - field.mean()) ** 2).mean())


# ----------------------------------------------------------------------------
# the backgrounds of a picture that is held at a level
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("most_v", [0.0, 0.25, 0.7, 5.0])
def test_the_local_background_is_that_of_the_picture_held_at_its_level(
    most_v: float,
) -> None:
    """The software takes a share of a Gaussian mean away from a picture. With a level
    above 0 that mean is of the picture held at the level, and what it is taken from is
    the picture as it is: the values are worked out from the weights of the Gaussian. A
    level that no value reaches, and a level of 0, take the mean of the picture itself.
    Where the software takes the offsets of the rows away as well, it does so first. A
    bright band that is held keeps more of itself."""
    numbers = np.random.default_rng(3)
    picture = 0.6 * numbers.random((30, 42))
    picture[12:17] = 1.5 + 0.2 * numbers.random((5, 42))
    display = dataclasses.replace(
        PRESETS["plex_3mm"].display,
        local_background=(0.6, 30.0),
        row_offset_removal=0.0,
        background_most=most_v,
    )
    across, along = (weights_of(3.0, count, around=False) for count in picture.shape)

    def by_hand(shown: np.ndarray, processing: float) -> np.ndarray:
        held = np.where(shown > most_v, most_v, shown) if most_v else shown
        return np.maximum(shown - 0.6 * processing * (across @ held @ along.T), 0.0)

    for processing in (1.0, 0.5):
        found = processed(picture, display, processing, 10.0)
        np.testing.assert_allclose(found, by_hand(picture, processing), atol=1e-12)
    # the offsets of the rows go first, and the level is held against what is left
    with_rows = dataclasses.replace(display, row_offset_removal=0.7)
    rows_alone = dataclasses.replace(with_rows, local_background=(0.0, 0.0))
    without_offsets = processed(picture, rows_alone, 1.0, 10.0)
    assert np.abs(without_offsets - picture).max() > 0.1
    found = processed(picture, with_rows, 1.0, 10.0)
    np.testing.assert_allclose(found, by_hand(without_offsets, 1.0), atol=1e-12)
    # a bright band keeps more of itself where the picture is held below it
    as_it_is = dataclasses.replace(display, background_most=0.0)
    kept, before = (processed(picture, one, 1.0, 10.0) for one in (display, as_it_is))
    if most_v in (0.0, 5.0):
        assert np.array_equal(kept, before)
    else:
        assert kept[14].mean() > before[14].mean() + 0.2


@pytest.mark.parametrize("most_v", [0.0, 0.5])
@pytest.mark.parametrize("local", [(0.0, 0.0), (0.6, 30.0)])
def test_the_wide_background_is_a_second_share_over_a_wider_reach(
    local: tuple[float, float], most_v: float
) -> None:
    """Beside its local background a picture loses a share of its mean under a second,
    wider Gaussian. Both are taken of one picture, held at its level where the display
    holds it, and what they are taken from is the picture as it is: the values are worked
    out from the weights of the two Gaussians. The ``processing`` of the scan is a factor
    on both shares. The wide one acts also where the display has no local background, and
    the offsets of the rows go first."""
    numbers = np.random.default_rng(8)
    picture = 0.8 * numbers.random((32, 44))
    picture[20:24] = 1.4
    display = dataclasses.replace(
        PRESETS["plex_3mm"].display,
        local_background=local,
        background_wide=(0.25, 70.0),
        row_offset_removal=0.0,
        background_most=most_v,
    )

    def by_hand(shown: np.ndarray, processing: float) -> np.ndarray:
        held = np.minimum(shown, most_v) if most_v else shown
        left = shown.copy()
        for share, sigma_um in (local, (0.25, 70.0)):
            across, along = (
                weights_of(sigma_um / 10.0, count, around=False) for count in shown.shape
            )
            left -= share * processing * (across @ held @ along.T)
        return np.maximum(left, 0.0)

    for processing in (1.0, 0.5):
        found = processed(picture, display, processing, 10.0)
        np.testing.assert_allclose(found, by_hand(picture, processing), atol=1e-12)
    with_rows = dataclasses.replace(display, row_offset_removal=0.7)
    rows_alone = dataclasses.replace(
        with_rows, local_background=(0.0, 0.0), background_wide=(0.0, 0.0)
    )
    without_offsets = processed(picture, rows_alone, 1.0, 10.0)
    assert np.abs(without_offsets - picture).max() > 0.1
    found = processed(picture, with_rows, 1.0, 10.0)
    np.testing.assert_allclose(found, by_hand(without_offsets, 1.0), atol=1e-12)
    # a share of 0 takes nothing away, however wide its reach, and nor does a scan whose
    # software takes nothing away
    narrow = dataclasses.replace(display, background_wide=(0.0, 0.0))
    none = dataclasses.replace(display, background_wide=(0.0, 70.0))
    before = processed(picture, narrow, 1.0, 10.0)
    assert np.array_equal(processed(picture, none, 1.0, 10.0), before)
    assert np.array_equal(processed(picture, display, 0.0, 10.0), picture)
    assert np.abs(processed(picture, display, 1.0, 10.0) - before).max() > 0.05


# ----------------------------------------------------------------------------
# a whole scan from the steps of the chain
# ----------------------------------------------------------------------------
def scan_by_hand(
    made: Scene,
    seed: int,
    scan: Acquisition,
    left: Sequence[np.ndarray],
    slab: str,
    shifts: Sequence[np.ndarray | None] = (None, None),
) -> tuple[np.ndarray, np.ndarray]:
    """``linear`` and ``clean`` of a slab of a scan without static noise, without bright
    lines and without the removal of projections, put together from the steps of the
    chain: the cells of every volume where its A-scans read them, with the gaps of the
    volume laid on what was read; of every volume the flow and the tail times what the
    reflectance and the lines of the volume leave of them; then the mean of the volumes,
    smoothed, and the larger of the two. ``left`` is what the dark lines and the blinks
    leave of every volume, and ``shifts`` where the A-scans of each read, None for a
    volume that lay still."""
    device = made.preset
    logs = scan_reflectance(made, seed, scan)
    of_flow = flow_factor(logs, scan.signal, device.flow_coupling)
    flows, tails, cleans = [], [], []
    for volume in range(device.volumes):
        sampled = cells_at_a_scans(made, device.beam_fwhm_um, volume, shifts[volume])
        if device.gaps is not None:
            left_by_gaps = gaps_by_hand(sampled, device.gaps, seed, volume)
            signal = (sampled.signal * left_by_gaps).astype(np.float32)
            sampled = sampled._replace(signal=signal)
        own = project(made, sampled, seed, volume, device.speckle_cv, [slab])
        above = project(
            made,
            sampled,
            seed,
            volume,
            device.speckle_cv,
            [slab],
            stream="tail",
            above=True,
        )
        flows.append(own.flow[slab] * of_flow * left[volume])
        tails.append(device.tail_weight * above.flow[slab] * of_flow * left[volume])
        cleans.append(own.clean[slab].astype(np.float64))
    flow, tail, clean = (merged(maps, device.smooth_px) for maps in (flows, tails, cleans))
    unit = presets.plateau_gain(device)
    shown = np.maximum(device.slabs[slab].gain * flow, tail)
    return shown / unit, clean


def scan_reflectance(made: Scene, seed: int, scan: Acquisition) -> np.ndarray:
    """The logarithm of the reflectance of a scan at every A-scan, from its record."""
    quiet = dataclasses.replace(scan, speckle=0.0, tails=0.0)
    return acquire(made, seed, quiet, ["superficial"]).record["reflectance_log10"]


def drifting(device: Preset, um: float, even: float = 0.0, back: float = 0.0) -> Preset:
    """A preset whose motion is a drift of the eye and nothing else: no events, no strips
    and no raises."""
    calm = dataclasses.replace(
        device.motion, event_rate=0.0, strip_rate=(0.0, 0.0), raise_share=0.0
    )
    return with_drift(dataclasses.replace(device, motion=calm), um, even, back)


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
def test_a_scan_with_a_drift_reads_every_b_scan_where_the_walk_lays_it(name: str) -> None:
    """Whole scans of a preset whose motion is a drift alone, of one volume and of two,
    with a tilt and two shadows, are put together again from the steps of the chain. Every
    volume has a walk of its own, worked out here B-scan by B-scan, and every A-scan of a
    B-scan read as far from its place as that walk lays it: the nearest whole number of
    fine pixels, and no more of them than the reach of the scan. The record of the shot
    has the walks and the shifts, and counts the A-scans that the reach cut. The motion of
    a scan is a factor on the walk, and without motion the scan is that of the preset
    without a drift."""
    plain = with_slab(drifting(small(name), 0.0), "deep", removal=False)
    device = with_drift(plain, 4.0, 0.6, 0.02)
    made = build_scene(*little_eye(), FLAT, device)
    scan = dataclasses.replace(WITH_TAILS, tilt=0.3, floaters=2)
    whole = [np.ones((100, 100))] * device.volumes
    rest = acquire(made, 4, scan)
    for amount in (1.0, 0.5, 5.0):
        shot = acquire(made, 4, dataclasses.replace(scan, motion=amount))
        shifts, cut = [], 0
        for volume, of_volume in enumerate(shot.record["volumes"]):
            walk = walk_of_a_drift(4, volume, 100, 4.0 * amount, 0.6, 0.02)
            np.testing.assert_allclose(of_volume["offset_um"], walk, atol=1e-10)
            lines = np.rint(walk / 2.5)
            of_lines = np.clip(lines, -24, 24).astype(np.int64)
            cut += 100 * int((np.abs(lines) > 24).any(axis=1).sum())
            along = of_lines[:, None] if volume == 0 else of_lines[None, :]
            shift = np.broadcast_to(along, (100, 100, 2))
            assert np.array_equal(of_volume["shift_px"], shift)
            assert (shift != 0).any(axis=-1).mean() > 0.8
            shifts.append(shift)
        assert shot.record["limited"] == cut and (cut > 0) == (amount == 5.0)
        assert not any(of["events"] or of["blinks"] for of in shot.record["volumes"])
        for slab in ("superficial", "deep"):
            linear, clean = scan_by_hand(made, 4, scan, whole, slab, shifts)
            np.testing.assert_allclose(shot.linear[slab], linear, atol=1e-6)
            np.testing.assert_allclose(shot.clean[slab], clean, atol=1e-6)
            assert np.abs(rest.linear[slab] - linear).max() > 0.3
    without = acquire(
        build_scene(*little_eye(), FLAT, plain), 4, dataclasses.replace(scan, motion=1.0)
    )
    assert digests(without, record=True) == digests(rest, record=True)
    assert not rest.record["displacement_um"].any()


# ----------------------------------------------------------------------------
# the fade of a slab
# ----------------------------------------------------------------------------
def kept_by_hand(way: float, fade: tuple[float, float, float]) -> float:
    """What a slab keeps of the signal of a cell at a place on the way from its top (0)
    to its bottom (1)."""
    share, first, second = fade
    if way <= first:
        return 1.0
    if way >= second:
        return 1.0 - share
    return 1.0 - share * (way - first) / (second - first)


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
def test_a_slab_keeps_of_a_vessel_what_its_depth_leaves_of_it(name: str) -> None:
    """The fade goes by the place of the middle of a depth cell between the top and the
    bottom of the slab: down to the first place nothing is lost, from the second on the
    whole share, and a straight line lies between them. Thin level vessels, each in one
    cell, lie in a slab from the inner surface to 100 um: what the slab shows of each,
    with speckle and without, is what it shows without a fade times that, on a device of
    one volume and on one of two, both of which lose it. Another slab over the same cells
    shows them as they are, and so does the slab below, whose tail is made of the vessels
    above it."""
    fade = (0.6, 0.35, 0.75)
    depths_um = [12.5, 32.5, 37.5, 47.5, 57.5, 72.5, 77.5, 92.5]
    device = with_slab(small(name, smooth_px=0.0), "superficial", bottom=("ILM", 100.0))
    device = with_slab(device, "deep", top=("ILM", 100.0), removal=False)
    # one vessel a row, 12 A-scans apart, on the centre of an A-scan
    rows = [8 + 12 * number for number in range(len(depths_um))]
    tables = network(
        [
            vessel((0.0, 0.5 - (row + 0.5) * 0.01), 0.0, 4.0, depth_um)
            for row, depth_um in zip(rows, depths_um)
        ]
    )
    plain = acquire(build_scene(*tables, FLAT, device), 6, WITH_TAILS)
    faded = with_slab(device, "superficial", fade=fade)
    shot = acquire(build_scene(*tables, FLAT, faded), 6, WITH_TAILS)

    kept = [kept_by_hand(depth_um / 100.0, fade) for depth_um in depths_um]
    assert kept[:2] == [1.0, 1.0] and kept[-2:] == pytest.approx([0.4, 0.4])
    assert 1.0 > kept[2] > kept[3] > kept[4] > kept[5] > 0.4
    for row, of_it in zip(rows, kept):
        for made, before in (
            (shot.linear["superficial"], plain.linear["superficial"]),
            (shot.clean["superficial"], plain.clean["superficial"]),
        ):
            assert before[row].min() > 0.1
            np.testing.assert_allclose(made[row], of_it * before[row], rtol=1e-6)
    others = [slab for slab in device.slabs if slab != "superficial"]
    assert set(others) >= {"deep", "all"}
    for slab in others:
        assert plain.linear[slab].max() > 0.1
        assert np.array_equal(shot.linear[slab], plain.linear[slab]), slab
        assert np.array_equal(shot.clean[slab], plain.clean[slab]), slab


def sinking_surfaces(um_per_mm: float) -> Any:
    """The flat surfaces of the helpers, sinking by so many um a mm towards positive x
    everywhere but at the inner surface."""
    steps = 0.02 * np.arange(-45, 46)
    x, _ = np.meshgrid(steps, steps)
    grid = {"x": steps, "y": steps}
    for surface, depth_um in FLAT_DEPTHS_UM.items():
        sunk = depth_um + (0.0 if surface == "ILM" else um_per_mm) * x
        grid[f"z_{surface.lower()}"] = (sunk / 1000.0).astype(np.float32)
    return from_layer_grid(grid)


def test_a_fade_goes_by_the_bounds_of_the_slab_at_the_a_scan() -> None:
    """Between surfaces that sink towards the right of a picture one level vessel lies
    near the bottom of its slab at the left and far from it at the right, and the slab
    keeps less of it at the left. An A-scan that the eye displaced shows what it read
    elsewhere by the bounds of its slab where it stands in the picture: a row that read
    60 um to the right of its place keeps what the row beside it keeps, and not what is
    kept where it read."""
    fade = (0.8, 0.3, 0.9)
    device = small(smooth_px=0.0, beam_fwhm_um=8.6)
    device = with_slab(device, "superficial", bottom=("IPL_INL", -9.0))
    tables = network([vessel((0.0, 0.005 - 0.01 * row), 0.0, 4.0, 72.5) for row in range(2)])
    surfaces = sinking_surfaces(40.0)
    faded = with_slab(device, "superficial", fade=fade)
    shot = acquire(build_scene(*tables, surfaces, faded), 1, QUIET, ["superficial"])
    plain = acquire(build_scene(*tables, surfaces, device), 1, QUIET, ["superficial"])

    x_mm = -0.5 + (np.arange(100) + 0.5) * 0.01
    bottom_um = FLAT_DEPTHS_UM["IPL_INL"] - 9.0 + 40.0 * x_mm
    kept = np.array([kept_by_hand(72.5 / bottom, fade) for bottom in bottom_um])
    assert kept[0] < 0.25 and kept[-1] > 0.6
    for row in (49, 50):
        before = plain.clean["superficial"][row]
        assert before.min() > 0.2
        np.testing.assert_allclose(shot.clean["superficial"][row], kept * before, rtol=2e-5)

    # the second of the two rows reads 60 um to the right of its place
    lines = planted(events=[event(50, step_um=(60.0, 0.0), hold=1)])
    for rule, expected in ((faded, shot), (device, plain)):
        moved = scan_with(build_scene(*tables, surfaces, rule), 1, QUIET, [lines])
        assert (moved.record["volumes"][0]["shift_px"][50, :, 0] == 24).all()
        np.testing.assert_allclose(
            moved.clean["superficial"][50], expected.clean["superficial"][50], rtol=2e-5
        )


def test_a_cell_above_the_top_and_a_slab_without_thickness_lose_nothing() -> None:
    """A slab from the inner surface takes every cell above it, and those lie at the
    beginning of the way; and where a slab has no thickness there is no way. The scene
    says so of any cell. Two places as near to each other as two numbers can be are a
    step: what lies beyond them has lost all of the share."""
    device = small()
    surfaces = from_layer_grid(flat_grid_with_a_step())
    made = build_scene(*network([vessel((0.0, 0.0), 0.0, 8.0, 42.0)]), surfaces, device)
    slab = made.slabs["superficial"]
    thin, thick = slab.thickness_um[:, 0], slab.thickness_um[:, -1]
    assert thin.max() < 1e-3 and thick.min() > 100.0

    left = [slab.left_by_fade(k, (0.7, 0.0, 0.5)) for k in (-3, 0, 8, 40)]
    assert (left[0] == 1.0).all()
    assert (np.array(left)[:, :, 0] == 1.0).all()
    of_the_thick = [
        kept_by_hand((5 * k + 2.5) / thick[0], (0.7, 0.0, 0.5)) for k in (0, 8, 40)
    ]
    for made_of_it, by_hand in zip(left[1:], of_the_thick):
        assert made_of_it[:, -1] == pytest.approx(by_hand, rel=1e-6)
    for fade, kept in (
        ((0.75, 0.0, 5e-324), 0.25),
        ((0.75, 0.5, math.nextafter(0.5, 1)), 1.0),
    ):
        of_a_step = [slab.left_by_fade(k, fade)[:, -1] for k in (-3, 0, 40)]
        assert (of_a_step[0] == 1.0).all()
        assert (of_a_step[1] == kept).all() and (of_a_step[2] == 0.25).all()


def flat_grid_with_a_step() -> dict[str, np.ndarray]:
    """A layer grid whose layers down to the pigment epithelium have no thickness in the
    left half of the field and that of the flat retina in the right half."""
    steps = 0.02 * np.arange(-45, 46)
    x, _ = np.meshgrid(steps, steps)
    grid = {"x": steps, "y": steps}
    for surface, depth_um in FLAT_DEPTHS_UM.items():
        grid[f"z_{surface.lower()}"] = (np.where(x < 0.05, 0.0, depth_um) / 1000.0).astype(
            np.float32
        )
    return grid


# ----------------------------------------------------------------------------
# the gaps of thin vessels
# ----------------------------------------------------------------------------
def share_by_hand(blood: np.ndarray, gaps: Gaps) -> np.ndarray:
    """The share of all places without a red cell at every A-scan and in every cell of
    a stack of the looks of blood (cells, rows, columns) of neighbouring depth cells:
    the sum over five cells, the largest of it over 3 x 3 A-scans, place by place."""
    cells, rows, columns = blood.shape
    made = np.empty(blood.shape)
    for k in range(cells):
        column = [
            [
                sum(blood[m, i, j] for m in range(max(k - 2, 0), min(k + 3, cells)))
                for j in range(columns)
            ]
            for i in range(rows)
        ]
        for i in range(rows):
            for j in range(columns):
                most = max(
                    column[a][b]
                    for a in range(max(i - 1, 0), min(i + 2, rows))
                    for b in range(max(j - 1, 0), min(j + 2, columns))
                )
                made[k, i, j] = min(math.exp(-((most / gaps.looks) ** gaps.power)), 0.95)
    return made


def test_the_share_of_the_gaps_follows_from_the_looks_of_blood_about_a_place() -> None:
    """The share falls with the looks of blood in five depth cells, in that A-scan of the
    3 x 3 about a place that has the most of them, and is 0.95 where there is no blood.
    On a finer grid the 3 x 3 places lie one A-scan apart."""
    numbers = np.random.default_rng(9)
    blood = np.where(numbers.random((7, 8, 9)) < 0.06, 1.5 * numbers.random((7, 8, 9)), 0.0)
    by_hand = share_by_hand(blood, MANY_GAPS)
    assert by_hand.min() < 0.4 and by_hand.max() == 0.95
    for k in range(7):
        about = [blood[m] for m in range(max(k - 2, 0), min(k + 3, 7))]
        found = share_in_gaps(about, MANY_GAPS)
        np.testing.assert_allclose(found, by_hand[k], rtol=1e-12)
        fine = [np.kron(one, np.ones((4, 4))) for one in about]
        # a block of an A-scan has its neighbours a block away, whole
        on_the_fine_grid = share_in_gaps(fine, MANY_GAPS, 4)
        np.testing.assert_allclose(
            on_the_fine_grid, np.kron(by_hand[k], np.ones((4, 4))), rtol=1e-12
        )
    # so much blood that no number is as small as the share, and so much that no number
    # is as large as its power: no gap, and no complaint
    for much, of_gaps in (
        (1e200, MANY_GAPS),
        (1e300, MANY_GAPS),
        (3.0, dataclasses.replace(MANY_GAPS, looks=1e-300, power=12.0)),
    ):
        assert not share_in_gaps([np.full((3, 3), much)], of_gaps).any()


def gaps_by_hand(sampled: Sampled, gaps: Gaps, seed: int, volume: int) -> np.ndarray:
    """What the gaps of a volume leave of the signal of every cell at every A-scan: from
    the looks of blood that its A-scans read the share of the places without a red cell,
    from the numbers that the generator of the seed gives for the volume the field that
    says which places those are, and a gap where the field stands above its quantile at
    one less the share, with a soft edge."""
    # the cells of the list as a stack of neighbours, with the empty cells between them
    cells = sampled.cells.tolist()
    side = sampled.signal.shape[1]
    stack = np.zeros((cells[-1] - cells[0] + 1, side, side))
    for number, k in enumerate(cells):
        stack[k - cells[0]] = sampled.lumen[number].astype(float) * sampled.looks[number]
    share = share_by_hand(stack, gaps)
    field = field_by_hand([seed, OF_THE_GAPS, volume, 0], (gaps.width_px,) * 2, side)
    normal = NormalDist()
    left = np.empty(sampled.signal.shape)
    for number, k in enumerate(cells):
        for i in range(side):
            for j in range(side):
                of_place = max(share[k - cells[0], i, j], 1e-300)
                gap = (field[i, j] + normal.inv_cdf(of_place)) / gaps.soft + 0.5
                left[number, i, j] = 1.0 - (1.0 - gaps.left) * min(max(gap, 0.0), 1.0)
    return left


def crossing_thin_vessels() -> Tables:
    """Thin vessels in cells near to each other and apart, and a wide one, in a field of
    0.4 mm: capillaries of 5 um at 22, 32, 47 and 77 um, and an artery of 40 um."""
    return network(
        [
            vessel((0.0, 0.08), 12.0, 5.0, 22.0),
            vessel((0.0, 0.03), -8.0, 5.0, 32.0),
            vessel((0.05, 0.0), 95.0, 5.0, 47.0),
            vessel((-0.08, 0.0), 80.0, 5.0, 77.0),
            vessel((0.0, -0.12), 3.0, 40.0, 40.0, kind=ARTERY),
        ],
        side=0.4,
    )


@pytest.mark.parametrize("volume", [0, 1])
def test_a_gap_takes_the_signal_where_the_field_of_the_volume_says(volume: int) -> None:
    """The gaps of a volume, cell by cell and place by place, as they are worked out here
    from the looks of blood and from the field of the volume. The signal is multiplied by
    what the gaps leave; the lumen and its looks stay, and so do the cells that the scene
    keeps."""
    device = preset("angiovue_6mm_hd", **TINY)
    made = build_scene(*crossing_thin_vessels(), FLAT, device)
    sampled = cells_at_a_scans(made, device.beam_fwhm_um, volume)
    before = {name: array.copy() for name, array in sampled._asdict().items()}

    found = with_gaps(sampled, MANY_GAPS, 11, volume)

    left = gaps_by_hand(sampled, MANY_GAPS, 11, volume)
    np.testing.assert_allclose(found.signal, sampled.signal * left, atol=2e-7)
    # a thin vessel in the cell 15 has many gaps, and the wide one in the cell 7 none
    in_gaps = {
        k: (left[number][sampled.signal[number] > 0.2] < 0.25).mean()
        for number, k in enumerate(sampled.cells.tolist())
    }
    assert in_gaps[15] > 0.3 and in_gaps[7] == 0.0
    assert np.array_equal(found.lumen, sampled.lumen)
    assert np.array_equal(found.looks, sampled.looks)
    for name, array in before.items():
        assert np.array_equal(getattr(sampled, name), array), name
    with pytest.raises(ValueError, match="read-only"):
        found.signal[0, 0, 0] = 1.0


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
def test_a_scan_lays_the_gaps_of_each_volume_on_what_its_a_scans_read(name: str) -> None:
    """A whole scan of one volume and one of two, of a field of 0.4 mm in which B-scans of
    every volume are displaced, are put together again with the gaps that are worked out
    here: each volume has those of its own field, and the 3 x 3 A-scans about a place are
    those beside it in the picture, each with the blood that it read, displaced or not."""
    device = preset(name, **TINY, gaps=MANY_GAPS, smooth_px=0.0)
    device = with_slab(device, "deep", removal=False)
    made = build_scene(*crossing_thin_vessels(), FLAT, device)
    plans = [
        planted(40, [event(10 + 9 * volume, step_um=(30.0, -40.0), hold=5)])
        for volume in range(device.volumes)
    ]
    shot = scan_with(made, 11, WITH_TAILS, plans)
    shifts = [of["shift_px"] for of in shot.record["volumes"]]
    assert all(np.abs(shift).max() >= 7 for shift in shifts)
    whole = [np.ones((40, 40))] * device.volumes

    for slab in ("superficial", "deep"):
        linear, clean = scan_by_hand(made, 11, WITH_TAILS, whole, slab, shifts)
        np.testing.assert_allclose(shot.linear[slab], linear, atol=1e-6)
        np.testing.assert_allclose(shot.clean[slab], clean, atol=1e-6)
    # in every volume the gaps take much of a vessel, and those that the A-scans would
    # have at rest are others where there is signal
    for volume, shift in enumerate(shifts):
        read = cells_at_a_scans(made, device.beam_fwhm_um, volume, shift)
        rest = cells_at_a_scans(made, device.beam_fwhm_um, volume)
        left, at_rest = (gaps_by_hand(of, MANY_GAPS, 11, volume) for of in (read, rest))
        assert ((1.0 - left) * read.signal).max() > 0.2
        assert (np.abs(left - at_rest) * read.signal).max() > 0.2


def test_a_scan_has_its_gaps_in_its_flow_in_its_copy_and_in_its_noise_free_map() -> None:
    """A thin vessel above a slab leaves a copy of itself there, and the copy has the
    gaps that the vessel has: they are laid on the cells before anything is projected.
    In a scan without speckle what is left at an A-scan is one number for the picture
    of the slab of the vessel, for its noise-free map and for its copy in the slab
    below; a wide vessel has none, and the scan with another seed has its gaps
    elsewhere."""
    device = small(smooth_px=0.0, gaps=MANY_GAPS)
    device = with_slab(device, "deep", removal=False)
    tables = network(
        [
            vessel((0.0, 0.205), 0.0, 5.0, 42.5),
            vessel((0.0, -0.205), 0.0, 60.0, 40.0, kind=ARTERY),
        ]
    )
    still = Acquisition(speckle=0.0, background=0.0, motion=0.0)
    shot = acquire(build_scene(*tables, FLAT, device), 8, still)
    plain = acquire(
        build_scene(*tables, FLAT, dataclasses.replace(device, gaps=None)), 8, still
    )

    row, wide = 29, 70
    left = shot.clean["superficial"][row] / plain.clean["superficial"][row]
    assert (left < 0.21).sum() >= 10 and (left > 0.999).sum() >= 10
    for slab in ("superficial", "deep"):
        of_slab = shot.linear[slab][row] / plain.linear[slab][row]
        np.testing.assert_allclose(of_slab, left, rtol=1e-6)
        assert np.array_equal(shot.linear[slab][wide], plain.linear[slab][wide])
        assert plain.linear[slab][wide].min() > 0.4
    assert not plain.clean["deep"].any() and plain.linear["deep"][row].min() > 0.05
    other = acquire(build_scene(*tables, FLAT, device), 9, still)
    assert not np.array_equal(other.clean["superficial"][row], shot.clean["superficial"][row])


# ----------------------------------------------------------------------------
# the labels follow what a form leaves of a vessel
# ----------------------------------------------------------------------------
def with_form(device: Preset, form: str) -> Preset:
    """A preset with one form that acts on what a vessel shows, strong enough to be
    seen in the mean of some scans."""
    if form == "fade":
        return with_slab(device, "superficial", fade=(0.6, 0.2, 0.5))
    return dataclasses.replace(device, gaps=dataclasses.replace(MANY_GAPS, looks=2.5))


def dice(one: np.ndarray, other: np.ndarray) -> float:
    """The overlap of two masks: 1 for two that are alike."""
    return 2.0 * float((one & other).sum()) / float(one.sum() + other.sum())


def grey_of(linear: np.ndarray, shot: Shot, device: Preset) -> np.ndarray:
    """The grey levels that the display of a shot gives to a picture in units of V."""
    display, white = device.display, shot.record["white"]
    return grey_levels(linear, display.black, white, display.gamma, display.levels)


def from_a_grey(made: Scene, shot: Shot, cut: float) -> np.ndarray:
    """The pixels of the superficial slab at which the labels expect a vessel to show a
    grey level or more, as a policy that says nothing else marks them."""
    record = Policy(
        slab="superficial",
        kinds=(1, 2, 3),
        whole=False,
        seen=False,
        draw="expected",
        grey=cut,
    )
    return labels(made, shot, policies={"from_a_grey": record})["from_a_grey"]


@pytest.mark.parametrize("form", ["fade", "gaps"])
def test_what_the_labels_expect_with_a_form_is_the_mean_of_the_pictures(form: str) -> None:
    """A policy that marks from a grey level on shows what the labels expect a vessel to
    show: with each of the two forms that act on it, it marks what the mean of 16
    pictures has from that level on. What it marks without the form is another thing."""
    tables, plain = little_eye(), small()
    of_pictures: dict[float, np.ndarray] = {}
    marked: dict[str, dict[float, np.ndarray]] = {}
    for name, device in (("with", with_form(plain, form)), ("without", plain)):
        made = build_scene(*tables, FLAT, device)
        shots = [
            acquire(made, seed, CORE, ["superficial"])
            for seed in range(16 if name == "with" else 1)
        ]
        marked[name] = {cut: from_a_grey(made, shots[0], cut) for cut in (50.0, 80.0)}
        if name == "with":
            with np.errstate(under="ignore"):
                mean = np.mean([shot.linear["superficial"] for shot in shots], axis=0)
            grey = grey_of(mean, shots[0], device)
            of_pictures = {cut: grey >= cut for cut in marked[name]}
    for cut, in_the_mean in of_pictures.items():
        found = marked["with"][cut]
        assert dice(found, in_the_mean) > 0.92, cut
        assert 0.95 < found.sum() / in_the_mean.sum() < 1.15, cut
    assert dice(marked["without"][80.0], of_pictures[80.0]) < 0.8


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
def test_the_labels_lie_where_a_drift_has_laid_the_vessels(name: str) -> None:
    """Sixteen scans in which the eye drifts by one and the same walk, each with a speckle
    of its own: what the labels mark from a grey level on is what the mean of their
    pictures has from that level on, a vessel as jagged as the pictures show it, on a
    device of one volume and on one of two, whose volumes drift each its own way. The
    labels of a scan of the same eye at rest lie beside the vessels of those pictures.
    Fine pixel by fine pixel the lumen of a device of one volume is that of the scan at
    rest, read where the walk laid each row."""
    device = small(name)
    made = build_scene(*little_eye(), FLAT, device)
    nothing = [planted() for _ in range(device.volumes)]
    walks = [walk_of_a_drift(3, volume, 100, 6.0, 1.0, 0.05) for volume in (0, 1)]
    plans = [dataclasses.replace(plan, offset_um=walk) for plan, walk in zip(nothing, walks)]
    shots = [scan_with(made, seed, CORE, plans, slabs=["superficial"]) for seed in range(16)]
    rest = scan_with(made, 0, CORE, nothing, slabs=["superficial"])
    with np.errstate(under="ignore"):
        mean = np.mean([shot.linear["superficial"] for shot in shots], axis=0)
    grey = grey_of(mean, shots[0], device)
    for cut in (50.0, 80.0):
        in_the_mean = grey >= cut
        assert dice(from_a_grey(made, shots[0], cut), in_the_mean) > 0.92
        assert dice(from_a_grey(made, rest, cut), in_the_mean) < 0.8

    if device.volumes == 1:
        lumen, at_rest = (
            labels(made, shot, ["superficial"], fine=True, policies=False)[
                "lumen_superficial_fine"
            ]
            for shot in (shots[0], rest)
        )
        px = np.rint(walks[0] / 2.5).astype(int)
        assert np.abs(px).max() <= 24 and np.abs(px).max(axis=0).min() >= 8
        row, column = np.indices((400, 400))
        row -= np.repeat(px[:, 1], 4)[:, None]
        column += np.repeat(px[:, 0], 4)[:, None]
        in_field = (row >= 0) & (row < 400) & (column >= 0) & (column < 400)
        assert in_field.mean() > 0.9
        assert np.array_equal(lumen[in_field], at_rest[row[in_field], column[in_field]])


def seen_the_long_way(
    made: Scene, beam_um: float, volume: int, shift: np.ndarray
) -> dict[Any, np.ndarray]:
    """What the A-scans of a volume of a preset with gaps and a fade are expected to see,
    worked out on whole maps of the fine grid: of every slab, and of the cells above a
    slab that does not begin at the inner surface, the largest over its cells that are
    seen of their signal, times what the gaps leave of it in the mean and what the fade
    of the slab leaves. Each fine pixel of the field reads at the place to which its
    A-scan is displaced; a fade and a slab are those of its A-scan in the picture."""
    grid, device, gaps = made.grid, made.preset, made.preset.gaps
    assert gaps is not None
    across, along = beam_sigmas_px(device, beam_um)
    sigma = (across, along) if volume == 0 else (along, across)
    block = np.ones((4, 4))
    rows, columns = np.indices((4 * grid.a_scans, 4 * grid.a_scans))
    at = (
        32 + rows - np.kron(shift[..., 1], block).astype(int),
        32 + columns + np.kron(shift[..., 0], block).astype(int),
    )
    cells = (grid.k_top + np.flatnonzero(made.occupied)).tolist()
    with np.errstate(under="ignore"):
        under = {k: cell_under_beam(made.cell(k), sigma, device.overlap_b) for k in cells}
        # the 3 x 3 places one A-scan apart, as a footprint on the fine grid
        about = np.zeros((9, 9), dtype=bool)
        about[::4, ::4] = True
        signal: dict[Any, np.ndarray] = {}
        above = np.zeros(rows.shape)
        for k in cells:
            looks = sum(under[m][2].astype(float) for m in cells if abs(m - k) <= 2)
            most = ndimage.maximum_filter(looks, footprint=about, mode="constant")
            share = np.minimum(np.exp(-((most / gaps.looks) ** gaps.power)), 0.95)
            left = 1.0 - (1.0 - gaps.left) * share
            of_cell = (under[k][0] * left)[at]
            lumen, weighted = under[k][1][at], under[k][2][at]
            of_lumen = np.divide(
                weighted, lumen, out=np.zeros_like(weighted), where=lumen > 1e-6
            )
            seen = looks_seen(lumen, of_lumen, above, device.looks_max) > 0
            above += lumen.astype(float) * of_lumen
            for name, slab in made.slabs.items():
                way = (5.0 * k + 2.5 - slab.top_um) / slab.thickness_um
                fade = device.slabs[name].fade
                kept = np.vectorize(lambda one: kept_by_hand(one, fade))(way)
                inside = (slab.first <= k) & (k < slab.end)
                over = k < slab.first
                parts = [(name, inside * kept)]
                if device.slabs[name].top[0] != "ILM":
                    parts.append((("above", name), over * 1.0))
                for part, of_a_scan in parts:
                    shown = np.where(seen, of_cell, 0.0) * np.kron(of_a_scan, block)
                    signal[part] = np.maximum(signal.get(part, 0.0), shown)
    return signal


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
def test_the_labels_lay_the_forms_on_the_cells_where_an_a_scan_reads_them(name: str) -> None:
    """The labels go through the depth cells from the top down with a few of them at
    hand, and for displaced A-scans through parts of the fine grid. Held against whole
    maps of every cell, under surfaces that sink across the field and with B-scans
    displaced to either side: at every fine pixel, still or displaced, a slab is
    expected to show what the gaps leave in the mean and what the fade of the slab
    leaves, and the cells above a slab what the gaps leave alone. A volume that a drift
    has displaced as a whole is read at once, and what is read then is the same."""
    device = with_slab(small(name, gaps=MANY_GAPS), "superficial", fade=(0.7, 0.1, 0.8))
    made = build_scene(*little_eye(), sinking_surfaces(60.0), device)
    for volume in range(device.volumes):
        shift = np.zeros((100, 100, 2), dtype=np.int64)
        lines = np.s_[30:34] if volume == 0 else np.s_[:, 30:34]
        edge = np.s_[0] if volume == 0 else np.s_[:, 99]
        shift[lines], shift[edge] = (9, -14), (-3, 20)
        still = seen_the_long_way(made, 8.6, volume, np.zeros_like(shift))
        moved = seen_the_long_way(made, 8.6, volume, shift)
        with np.errstate(under="ignore"):
            seen = lb._seen(made, 8.6, volume)
            read = lb._read_displaced(made, 8.6, volume, shift)
        assert read is not None and set(seen) == set(read.key_of) == set(still)
        for part, (signal, _) in seen.items():
            assert still[part].max() > 0.3, part
            np.testing.assert_allclose(signal[32:-32, 32:-32], still[part], atol=1e-6)
            of_parts = read.signal[read.key_of[part]]
            np.testing.assert_allclose(
                of_parts, moved[part][read.row, read.column], atol=1e-6
            )
        assert len(read.row) == 500 * 16
        # every B-scan at a place of its own, as a drift lays them
        of_lines = np.clip(np.rint(walk_of_a_drift(2, volume, 100, 9.0) / 2.5), -24, 24)
        along = of_lines[:, None] if volume == 0 else of_lines[None, :]
        shift = np.broadcast_to(along, (100, 100, 2)).astype(np.int64)
        moved = seen_the_long_way(made, 8.6, volume, shift)
        with np.errstate(under="ignore"):
            seen = lb._seen(made, 8.6, volume, lb._tiles(shift))
        assert set(seen) == set(moved) and (shift != 0).any(axis=-1).mean() > 0.8
        for part, (signal, _) in seen.items():
            np.testing.assert_allclose(signal, moved[part], atol=1e-6)


def test_a_vessel_that_a_fade_takes_below_the_level_is_in_the_other_slab_alone() -> None:
    """A thin vessel near the bottom of the superficial slab, whose fade leaves next to
    nothing of it: it is no vessel that the scan can show in that slab, and in the slab
    over the whole depth, which has no fade, it is one. Its lumen is in both."""
    device = with_slab(small(), "superficial", fade=(0.95, 0.1, 0.2))
    tables = network(
        [vessel((0.0, 0.205), 0.0, 6.5, 77.0), vessel((0.0, -0.2), 0.0, 6.5, 12.0)]
    )
    found = labels(
        made := build_scene(*tables, FLAT, device),
        acquire(made, 3, Acquisition(motion=0.0)),
        policies=False,
    )
    deeper, higher = np.s_[26:33], np.s_[66:73]
    assert not found["visible_superficial"][deeper].any()
    assert found["visible_all"][deeper].any(axis=0).all()
    for slab in ("superficial", "all"):
        assert found[f"visible_{slab}"][higher].any(axis=0).all()
        assert (found[f"lumen_{slab}"][deeper] > 0.1).any(axis=0).all()


def test_a_vessel_that_shows_between_its_gaps_alone_is_not_in_the_label() -> None:
    """The labels take what the gaps leave of a vessel in the mean of all scans. Strong
    gaps take the mean of a thin vessel below the level that hides a vessel, and the label
    of what a scan can show has nothing of it, though the flow of the vessel stands above
    that level at many places of its axis in every scan, between its gaps: there the label
    is not the most that the scan can show, as its definition says. Without gaps the vessel
    is in the label all along."""
    tables = network([vessel((0.0, 0.205), 0.0, 6.0, 52.5)])
    nominal, row = Acquisition(motion=0.0), 29
    for gaps in (MANY_GAPS, None):
        made = build_scene(*tables, FLAT, small(gaps=gaps))
        shots = [
            acquire(made, seed, dataclasses.replace(nominal, background=0.0), ["superficial"])
            for seed in range(5)
        ]
        noisy = acquire(made, 0, nominal, ["superficial"])
        found = labels(made, noisy, ["superficial"], policies=False)
        on_its_axis = found["visible_superficial"][row]
        assert on_its_axis.all() if gaps is None else not on_its_axis.any()
        assert (found["lumen_superficial"][row] > 0.2).all()
        # the level of the static noise below which it stays in 97.5 of 100 scans
        level = static_noise(made, (0.975, 0.975), "superficial", 1.0, 1.0, 1.0)[row]
        above = [(shot.linear["superficial"][row] > level).mean() for shot in shots]
        assert min(above) > (0.9 if gaps is None else 0.25)
        assert gaps is None or max(above) < 0.65


def test_the_labels_read_no_gap_of_a_scan_and_neither_of_the_two_backgrounds() -> None:
    """Two scans with their gaps in other places have the same labels. And the labels
    follow no background that a display takes away: with the background of the held
    picture, and with a wide background beside it, every label is what it was, though the
    pictures are others."""
    tables = little_eye()
    noisy = Acquisition(motion=0.0)
    with_them = small(gaps=MANY_GAPS)
    made = build_scene(*tables, FLAT, with_them)
    first, second = (acquire(made, seed, noisy) for seed in (1, 2))
    of_first, of_second = labels(made, first), labels(made, second)
    acted = ("replica_", "removed_flow_")
    for name, array in of_first.items():
        if not name.startswith(acted):
            assert np.array_equal(array, of_second[name]), name

    for changes in ({"background_most": 0.2}, {"background_wide": (0.3, 80.0)}):
        display = dataclasses.replace(with_them.display, **changes)
        of_other = build_scene(*tables, FLAT, dataclasses.replace(with_them, display=display))
        shot = acquire(of_other, 1, noisy)
        assert not np.array_equal(shot.images["superficial"], first.images["superficial"])
        for name, array in labels(of_other, shot).items():
            assert np.array_equal(array, of_first[name]), name


def test_what_a_scan_could_show_in_depth_has_no_gaps() -> None:
    """The volume of what a scan could show says where its A-scans read flow and saw
    looks. The gaps of a scan are what its looks found, as its speckle is: with gaps that
    leave nothing the volume is what it is without them."""
    tables = little_eye()
    volumes = []
    for changes in ({}, {"gaps": dataclasses.replace(MANY_GAPS, left=0.0)}):
        made = build_scene(*tables, FLAT, small(**changes))
        volumes.append(truth.shown(made, acquire(made, 5, CORE), -4, 64))
    assert volumes[0]["shown"].any()
    for name, array in volumes[0].items():
        assert np.array_equal(array, volumes[1][name]), name


# ----------------------------------------------------------------------------
# off, on, and in the record
# ----------------------------------------------------------------------------
def with_labels(made: Scene, shot: Shot) -> dict[str, str]:
    """A digest of every array of a shot, of the maps of its record and of its labels."""
    found = digests(shot, record=True)
    found.update({name: digest(array) for name, array in labels(made, shot).items()})
    return found


def test_the_picture_before_the_removal_is_displayed_with_the_held_background() -> None:
    """``raw`` is the picture of a slab before the device removes projections from it,
    displayed as the picture is: with the background of the picture held at its level,
    and with every other form on as well it is, grey level by grey level, the picture of
    the same device whose software removes nothing."""
    device = with_every_form(small())
    assert device.slabs["deep"].removal and device.display.background_most > 0
    of_the_software = dataclasses.replace(device.display, background_most=0.0)
    unheld = dataclasses.replace(device, display=of_the_software)
    nothing_removed = with_slab(device, "deep", removal=False)
    scan = Acquisition(motion=0.0)
    before, otherwise, plain = (
        acquire(build_scene(*little_eye(), FLAT, one), 4, scan, ["deep"])
        for one in (device, unheld, nothing_removed)
    )
    assert np.array_equal(before.raw["deep"], plain.images["deep"])
    assert not np.array_equal(before.raw["deep"], before.images["deep"])
    assert not np.array_equal(before.raw["deep"], otherwise.raw["deep"])
    assert "deep" not in plain.raw


def test_gaps_carry_a_displacement_one_line_further() -> None:
    """What a scan shows before its display is what the same scan shows without motion in
    every line that no displacement reaches: without gaps those are the lines beside the
    displaced ones, as far as the smoothing goes, which is off here. The gaps of an
    A-scan follow from the blood of its neighbours in the picture, those of a displaced
    line among them, so with gaps one line more on either side is another. So it is
    beside a displaced run of B-scans and beside a strip of the merged picture, which
    displaces rows of both volumes."""
    run = [event(50, step_um=(40.0, 30.0), hold=4)]
    of_rows = [strip(0, 50, (40.0, 30.0), 4)]
    for name, gaps, events, strips, more in (
        ("plex_3mm", None, run, [], 0),
        ("plex_3mm", MANY_GAPS, run, [], 1),
        ("angiovue_6mm_hd", None, [], of_rows, 0),
        ("angiovue_6mm_hd", MANY_GAPS, [], of_rows, 1),
    ):
        made = build_scene(*little_eye(), FLAT, small(name, smooth_px=0.0, gaps=gaps))
        nothing = [planted() for _ in range(made.preset.volumes)]
        moving = [planted(events=events), *nothing[1:]]
        still, moved = (
            scan_with(made, 3, Acquisition(motion=0.0), plans, of_scan)
            for plans, of_scan in ((nothing, []), (moving, strips))
        )
        read_elsewhere = (moved.record["displacement_um"] > 0).any(axis=1)
        assert np.flatnonzero(read_elsewhere).tolist() == list(range(50, 54))
        others = np.zeros(100, dtype=bool)
        for slab in made.preset.slabs:
            others |= (moved.linear[slab] != still.linear[slab]).any(axis=1)
        reached = list(range(50 - more, 54 + more))
        assert np.flatnonzero(others).tolist() == reached, (name, gaps, strips)


def test_a_form_that_is_off_leaves_every_array_as_it_is() -> None:
    """A form is off by its share or by its step, whatever the numbers beside it say: a
    fade of 0 between two other places, a drift of steps of 0 that are evened and taken
    back, and a level and a wide reach of backgrounds of which none is taken away leave
    every picture, map and label to the bit."""
    device = small("angiovue_6mm_hd")
    assert device.display.local_background == (0.0, 0.0)
    off = with_slab(device, "superficial", fade=(0.0, 0.3, 0.4))
    off = with_drift(off, 0.0, 3.0, 0.4)
    display = dataclasses.replace(
        off.display, background_most=0.1, background_wide=(0.0, 80.0)
    )
    off = dataclasses.replace(off, display=display)
    scan = Acquisition(motion=3.0, floaters=1)
    found = []
    for of_it in (device, off):
        made = build_scene(*little_eye(), FLAT, of_it)
        found.append(with_labels(made, acquire(made, 21, scan)))
    assert len(found[0]) > 60 and found[0] == found[1]


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
def test_a_scan_with_every_form_is_the_same_in_another_process(name: str) -> None:
    """A scan and its labels with all five forms on are a function of the arguments: the
    same arrays in this process, a second time, and in a fresh one. One slab asked for
    alone is the slab that it is together with the others."""
    script = "\n".join(
        [
            "import json, sys",
            f"sys.path.insert(0, {str(Path(__file__).parent)!r})",
            "import octa_helpers",
            "from vivarium_eye_vessels.octa.labels import labels",
            f"made, shot = octa_helpers.a_scan_with_every_form({name!r})",
            "found = octa_helpers.digests(shot, record=True)",
            "for name, array in labels(made, shot).items():",
            "    found[name] = octa_helpers.digest(array)",
            "print(json.dumps(found))",
        ]
    )
    printed = subprocess.run(
        [sys.executable, "-c", script],
        check=True,
        capture_output=True,
        text=True,
        env=os.environ,
    ).stdout

    made, shot = a_scan_with_every_form(name)
    here = with_labels(made, shot)
    assert len(here) > 60 and json.loads(printed) == here
    assert with_labels(*a_scan_with_every_form(name)) == here
    alone = acquire(made, 21, Acquisition(motion=3.0, floaters=1), ["deep"])
    for part in ("images", "linear", "clean", "raw"):
        for slab, array in getattr(alone, part).items():
            assert np.array_equal(array, getattr(shot, part)[slab]), (part, slab)


def test_the_record_of_a_shot_names_the_forms_and_what_the_preset_changed() -> None:
    """The record says of each form whether it was on, in plain values: a file of JSON
    can hold them. What a preset has in the place of the preset of its name stands with
    the changes. The docstring of a shot names every form that its record holds."""
    plain, changed = small(), with_every_form(small())
    of_plain, of_changed = (
        acquire(build_scene(*little_eye(), FLAT, device), 1, CORE, ["superficial"]).record
        for device in (plain, changed)
    )
    off = forms_that_are_off(plain)
    assert len(off) == 7 and {name: of_plain["forms"][name] for name in off} == off
    assert {name: of_changed["forms"][name] for name in off} == {
        "background_most": 0.3,
        "background_wide": (0.2, 90.0),
        "gaps": {"looks": 1.6, "power": 1.5, "left": 0.2, "soft": 0.4, "width_px": 0.8},
        "fade": {**off["fade"], "superficial": (0.5, 0.2, 0.6)},
        "drift_um": 2.5,
        "drift_even": 0.8,
        "drift_back": 0.05,
    }
    json.dumps([of_plain["forms"], of_changed["forms"]])
    described = Shot.__doc__ or ""
    of_the_forms = described[
        described.index("the ``forms``") : described.index("the ``seed``")
    ]
    assert set(re.findall(r"``(\w+)``", of_the_forms)) == {"forms", *of_plain["forms"]}
    assert set(of_changed["preset_changes"]) - set(of_plain["preset_changes"]) == {
        "display",
        "gaps",
        "motion",
        "slabs",
    }


@pytest.mark.parametrize(
    ("record", "field", "value", "said"),
    [
        ("display", "background_most", -0.1, "takes a number of 0 or more"),
        ("display", "background_most", math.inf, "finite"),
        ("display", "background_most", "0.5", "takes"),
        ("display", "background_wide", (-0.1, 60.0), "takes a number of 0 or more"),
        ("display", "background_wide", (0.1, -60.0), "takes a number of 0 or more"),
        ("display", "background_wide", (math.nan, 60.0), "finite"),
        ("display", "background_wide", 0.1, "takes 2 values, two numbers"),
        ("motion", "drift_um", -0.1, "takes a number of 0 or more"),
        ("motion", "drift_um", math.inf, "finite"),
        ("motion", "drift_um", True, "takes"),
        ("motion", "drift_even", -0.1, "takes a number from 0 to 256"),
        ("motion", "drift_even", 256.5, "takes a number from 0 to 256"),
        ("motion", "drift_back", -0.01, "takes a number from 0 to 1"),
        ("motion", "drift_back", 1.01, "takes a number from 0 to 1"),
        ("preset", "gaps", 0.5, "takes"),
        ("preset", "gaps", (1.0, 1.7, 0.1, 0.6, 0.5), "takes"),
        ("gaps", "looks", 0.0, "takes a number above 0"),
        ("gaps", "power", -1.0, "takes a number above 0"),
        ("gaps", "soft", 0.0, "takes a number above 0"),
        ("gaps", "left", 1.01, "takes a number from 0 to 1"),
        ("gaps", "left", -0.01, "takes a number from 0 to 1"),
        ("gaps", "width_px", 256.5, "takes a number from 0 to 256"),
        ("gaps", "width_px", math.nan, "finite"),
        ("slab", "fade", (1.1, 0.2, 0.6), "takes a share from 0 to 1 and two places"),
        ("slab", "fade", (-0.1, 0.2, 0.6), "takes a share from 0 to 1 and two places"),
        ("slab", "fade", (0.2, -0.2, 0.6), "takes a share from 0 to 1 and two places"),
        ("slab", "fade", (0.2, 0.2, 1.6), "takes a share from 0 to 1 and two places"),
        ("slab", "fade", (0.2, 0.6, 0.6), "the second above the first"),
        ("slab", "fade", (0.2, 0.7, 0.6), "the second above the first"),
        ("slab", "fade", (0.2, 0.6), "takes 3 values, a share and two places"),
        ("slab", "fade", 0.2, "takes 3 values, a share and two places"),
    ],
)
def test_a_number_that_a_form_cannot_have_is_refused_by_its_name(
    record: str, field: str, value: Any, said: str
) -> None:
    """Where a record is made, before anything is computed with it: a share outside its
    range, a length or a level below 0 and one that would take memory without bound, a
    fade whose places do not follow each other, and what is no number or no record."""
    device = PRESETS["plex_3mm"]
    records: dict[str, Any] = {
        "preset": device,
        "display": device.display,
        "gaps": MANY_GAPS,
        "slab": device.slabs["superficial"],
        "motion": device.motion,
    }
    with pytest.raises(ValueError) as refused:
        dataclasses.replace(records[record], **{field: value})
    message = str(refused.value)
    assert repr(field) in message and said in message, message


def test_the_ends_of_the_ranges_are_taken_and_computed_with() -> None:
    """The least and the greatest value of every form gives a scan and its labels: gaps
    that leave nothing with a hard edge and no width, gaps whose numbers are so small that
    the power of the looks of blood and the field over the edge are no numbers, and gaps
    that leave everything, a fade that takes all from the top on, wide backgrounds of the
    picture itself and of a mean over 256 pixels, and drifts with steps as long as an
    A-scan may be displaced, each its own or evened over 256 B-scans, and with steps whose
    sum is taken back whole."""
    made = with_slab(small("angiovue_6mm_hd"), "deep", fade=(1.0, 0.0, 1.0))
    ends = [
        (
            Gaps(looks=1e-3, power=0.1, left=0.0, soft=1e-6, width_px=0.0),
            (0.5, 0.0),
            (60.0, 0.0, 0.0),
        ),
        (
            Gaps(looks=1e-300, power=12.0, left=0.0, soft=1e-310, width_px=0.0),
            (1.0, 2560.0),
            (60.0, 256.0, 0.0),
        ),
        (
            Gaps(looks=1e6, power=12.0, left=1.0, soft=1e6, width_px=256.0),
            (0.0, 2560.0),
            (4.0, 0.0, 1.0),
        ),
    ]
    for gaps, wide, drift in ends:
        display = dataclasses.replace(made.display, background_wide=wide)
        device = with_drift(dataclasses.replace(made, gaps=gaps, display=display), *drift)
        scene = build_scene(*little_eye(), FLAT, device)
        shot = acquire(scene, 3, Acquisition())
        found = labels(scene, shot, policies=False)
        assert np.isfinite(shot.linear["superficial"]).all()
        assert found["lumen_superficial"].any()
    # gaps that leave everything leave the scan as it is
    kept = Gaps(looks=2.0, power=1.0, left=1.0, soft=0.5, width_px=1.0)
    with_and_without = [
        acquire(
            build_scene(*little_eye(), FLAT, dataclasses.replace(made, gaps=gaps)), 3, CORE
        )
        for gaps in (kept, None)
    ]
    assert digests(with_and_without[0]) == digests(with_and_without[1])


def variations() -> list[Preset]:
    """Presets that differ from plex_3mm in one number of one form each."""
    device = PRESETS["plex_3mm"]
    gaps = Gaps(looks=1.0, power=1.7, left=0.1, soft=0.6, width_px=0.5)
    return [
        *(
            dataclasses.replace(device, display=dataclasses.replace(device.display, **one))
            for one in (
                {"background_most": 0.5},
                {"background_wide": (0.1, 60.0)},
                {"background_wide": (0.0, 60.0)},
            )
        ),
        dataclasses.replace(device, gaps=gaps),
        *(
            dataclasses.replace(device, gaps=dataclasses.replace(gaps, **{field.name: 0.7}))
            for field in dataclasses.fields(Gaps)
        ),
        with_slab(device, "superficial", fade=(0.2, 0.0, 1.0)),
        with_slab(device, "superficial", fade=(0.0, 0.1, 1.0)),
        with_slab(device, "deep", fade=(0.2, 0.0, 1.0)),
        with_drift(device, 1.0),
        with_drift(device, 0.0, 1.0),
        with_drift(device, 0.0, 0.0, 1.0),
    ]


def test_a_digest_leaves_out_what_is_off_and_tells_every_other_preset() -> None:
    """The digest of a preset whose forms are off is made without them, as it was made
    before there were such forms; and two presets have one digest exactly when they are
    equal, also where they differ in a number beside a form that is off."""
    plain = PRESETS["plex_3mm"]
    others = variations()
    assert len({presets.digest(device) for device in (plain, *others)}) == len(others) + 1
    for device in others:
        assert device != plain
        assert presets.digest(dataclasses.replace(device)) == presets.digest(device)
    spelt_out = dataclasses.replace(
        with_drift(plain, 0, 0, 0),
        gaps=None,
        display=dataclasses.replace(
            plain.display, background_most=0.0, background_wide=(0, 0)
        ),
        slabs={
            name: dataclasses.replace(rule, fade=(0, 0, 1))
            for name, rule in plain.slabs.items()
        },
    )
    assert spelt_out == plain and presets.digest(spelt_out) == presets.digest(plain)
    # nothing of a form is in the text of a preset that has none on
    fields = presets._digested(plain)
    assert "gaps" not in fields
    assert not {"background_most", "background_wide"} & set(fields["display"])
    assert not {"drift_um", "drift_even", "drift_back"} & set(fields["motion"])
    assert all("fade" not in rule for rule in fields["slabs"].values())


def test_the_unit_of_a_picture_follows_no_form() -> None:
    """The unit V is what a wide vessel shows on average under free flow: no gap reaches
    a wide vessel and no other form enters it."""
    for name in ("plex_3mm", "angiovue_6mm_hd"):
        device = small(name)
        assert presets.plateau_gain(with_every_form(device)) == presets.plateau_gain(device)


def test_one_table_says_of_every_form_where_it_is_and_with_which_value_it_is_off() -> None:
    """``FORMS`` lists the forms of a preset once. Every place of the table is one of a
    preset, with the name of the form at its end; and a form that is off by default has
    in the table the default of its field. A field of a record with a default is such a
    form, but for the scale of a noise zone that grows with the tissue, which every
    preset holds: a new field with a default is a decision that is made in the table.
    ``forms_of`` reads a preset by the places, one value for every slab and for both
    zones of the noise, and a digest leaves out what stands at its default."""
    records = {
        "": Preset,
        "noise.*.": Noise,
        "slabs.*.": SlabRule,
        "motion.": presets.Motion,
        "display.": presets.Display,
    }
    fields = {
        before + field.name: field.default
        for before, record in records.items()
        for field in dataclasses.fields(record)
    }
    table = {form.place: form.default for form in presets.FORMS.values()}
    assert len(table) == len(presets.FORMS) == 14 and set(table) <= set(fields)
    assert [place.split(".")[-1] for place in table] == list(presets.FORMS)
    of_before = {place for place in table if table[place] is dataclasses.MISSING}
    assert {place: table[place] for place in table if place not in of_before} == {
        place: default
        for place, default in fields.items()
        if default is not dataclasses.MISSING and place != "noise.*.scale_per_um"
    }
    assert presets.OFF_BY_DEFAULT == tuple(
        name for name, form in presets.FORMS.items() if form.place not in of_before
    )
    assert set(presets.OFF_BY_DEFAULT) == set(forms_that_are_off(PRESETS["plex_3mm"]))
    assert all(field.default is dataclasses.MISSING for field in dataclasses.fields(Gaps))

    device = with_every_form(small("plex_3mm"))
    zones = tuple(
        dataclasses.replace(zone, scale_per_um=scale)
        for zone, scale in zip(device.noise, (0.01, 0.02))
    )
    device = dataclasses.replace(device, noise=zones)
    read = presets.forms_of(device)
    assert list(read) == list(presets.FORMS)
    assert read["scale_per_um"] == (0.01, 0.02) and read["gaps"] == dataclasses.asdict(
        device.gaps
    )
    assert read["fade"] == {name: rule.fade for name, rule in device.slabs.items()}
    for name in ("drift_um", "drift_even", "drift_back"):
        assert read[name] == getattr(device.motion, name)
    for name in ("background_most", "background_wide"):
        assert read[name] == getattr(device.display, name)
    for name in ("look_law", "speckle_pairs", "looks_rule", "speckle_depth_um", "looks_max"):
        assert read[name] == getattr(device, name)
    assert read["tail_by_calibre_um"] == device.tail_by_calibre_um
    assert presets.forms_of(PRESETS["plex_3mm"])["gaps"] is None
    # the words of a form go on after its name, in every document that lists the forms
    for name, form in presets.FORMS.items():
        assert re.match(r"(is|says|gives|lets) ", form.words), name
        assert not form.words.endswith("."), name
