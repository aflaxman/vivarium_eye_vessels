"""What a scan of the OCTA instrument lays beside the flow of a slab, and how the picture
of a slab is composed of it: the reflectance of a scan, the static noise of the tissue,
the tails that vessels leave in the slabs below them, their removal, what a slab loses of
itself to that removal and what comes back of that.

Each rule is worked out a second time, with code of the tests' own: the reflectance and
the shadows of floaters place by place, the static noise of an A-scan from the numbers of
its zones, the weight of a tail from the calibre of a vessel, the three cases of the
composition number by number. What is random is held against its law: the fields of the
noise zones against the correlation that a zone asks for, and the noise of a field
without vessels against the mean, the spread and the share of black pixels of the largest
of K values, with K as the thickness of the tissue gives it.

The networks are level vessels and fields without a vessel, as the tests of the
acquisition have them. The retina is flat, or it has a pit: a layer grid of the tests'
own in which the inner layers thin out to nothing towards the centre of the field, as
they do in a fovea, because a noise zone without thickness is where the least number of
its cells shows. Whole scans are taken without motion: what the movement of the eye
does to a picture is held with the acquisition (``tests/test_octa_acquire.py``).

Nothing is downloaded, and no test reads a file from outside the package.
"""

import dataclasses
import json
import math
import os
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
    CAPILLARY,
    CORE,
    FLAT,
    PATTERN,
    Tables,
    a_busy_shot,
    digest,
    digests,
    network,
    vessel,
    with_tissue_between,
)
from octa_presets_noncommercial import NUMBERS as UNDER_NOTICE
from octa_presets_noncommercial import UNIT_V
from scipy import ndimage
from scipy.special import ndtr, ndtri
from scipy.stats import poisson

from vivarium_eye_vessels.octa import compose
from vivarium_eye_vessels.octa.acquire import acquire, cells_at_a_scans, merged, project
from vivarium_eye_vessels.octa.compose import (
    Composition,
    above_about,
    back_from_removal,
    composed,
    flow_factor,
    grain_of_scan,
    grey_in_patches,
    grey_of_removal,
    haze_of_removal,
    lost_to_removal,
    noise_after_removal,
    noise_gain,
    reflectance,
    rise_beside_flow,
    share_of_own_flow,
    static_noise,
    tail_weights,
    zone_fields,
)
from vivarium_eye_vessels.octa.presets import (
    PRESETS,
    Noise,
    Preset,
    SlabRule,
    Veil,
    preset,
)
from vivarium_eye_vessels.octa.randomise import Acquisition, generator
from vivarium_eye_vessels.octa.scene import FLAT_DEPTHS_UM, Scene, build_scene
from vivarium_eye_vessels.octa.surfaces import SURFACES, flat, from_layer_grid
from vivarium_eye_vessels.octa.uneven import smooth_number
from vivarium_eye_vessels.vnv import octa_measures as om

A3 = PRESETS["angiovue_3mm"]
# The nominal scan without motion, and the same without static noise: flow and tails
# alone.
NOISY = Acquisition(motion=0.0)
WITH_TAILS = Acquisition(background=0.0, motion=0.0)
# The layer grid of a network has a point every 20 um.
GRID_STEP_MM = 0.02
# The seeds over which what is random is averaged.
SEEDS = range(1, 9)


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn. In a run of all tests that is so anyway; this file run
    alone is no other."""
    with np.errstate(all="raise"):
        yield


# ----------------------------------------------------------------------------
# presets, networks and surfaces of the tests
# ----------------------------------------------------------------------------
def small(name: str = "angiovue_3mm", **changes: Any) -> Preset:
    """A preset with the small pattern: 100 A-scans a side over 1 mm."""
    return preset(name, **{**PATTERN, **changes})


def with_deep(device: Preset, **changes: Any) -> Preset:
    """A preset with another rule for its deep slab."""
    deep = dataclasses.replace(device.slabs["deep"], **changes)
    return dataclasses.replace(device, slabs={**device.slabs, "deep": deep})


def with_zones(device: Preset, **changes: tuple[Any, Any]) -> Preset:
    """A preset with other numbers in its two noise zones: for each name the value of
    the inner and of the outer zone."""
    zones = [
        dataclasses.replace(
            zone, **{name: values[number] for name, values in changes.items()}
        )
        for number, zone in enumerate(device.noise)
    ]
    return dataclasses.replace(device, noise=(zones[0], zones[1]))


def level_vessels(
    device: Preset,
    lumens_um: Sequence[float],
    depths_um: Sequence[float],
    rows: Sequence[int],
    kind: int = ARTERY,
) -> Tables:
    """Straight level vessels along x, each with its axis on the centres of the A-scans
    of a row of the picture of a preset about the origin."""
    pitch_mm = device.field_mm / device.a_scans
    vessels = []
    for lumen, depth, row in zip(lumens_um, depths_um, rows, strict=True):
        y = device.field_mm / 2 - (row + 0.5) * pitch_mm
        vessels.append(vessel((0.0, y), 0.0, lumen, depth, kind=kind))
    return network(vessels, side=device.field_mm)


def pit_grid(meta: dict[str, Any], pit_mm: float, rim_mm: float) -> dict[str, np.ndarray]:
    """A layer grid over field and margin of a network, as a layer file holds it: depths
    in mm on a grid of 20 um, one value for every y, then for every x. Beyond ``rim_mm``
    from the centre of the field the retina is the flat one; within ``pit_mm`` every
    layer down to the outer plexiform layer has no thickness, and between the two they
    grow as a straight line. The layers below keep their thickness everywhere, and the
    inner surface lies at 0."""
    half = meta["field"]["side"] / 2 + meta["field"]["margin"]
    steps = math.ceil(round(2 * half / GRID_STEP_MM, 6))
    grid: dict[str, np.ndarray] = {}
    for axis, centre in zip("xy", meta["field"]["centre"]):
        grid[axis] = centre - half + GRID_STEP_MM * np.arange(steps + 1)
    x, y = np.meshgrid(grid["x"], grid["y"])
    grown = np.clip((np.hypot(x, y) - pit_mm) / (rim_mm - pit_mm), 0.0, 1.0)
    inner_um = FLAT_DEPTHS_UM["OPL_ONL"]
    for surface, flat_um in FLAT_DEPTHS_UM.items():
        depth_um = min(flat_um, inner_um) * grown + max(flat_um - inner_um, 0.0)
        grid[f"z_{surface.lower()}"] = (depth_um / 1000.0).astype(np.float32)
    return grid


def sinking_grid(
    meta: dict[str, Any], towards: str, um_per_mm: float
) -> dict[str, np.ndarray]:
    """A layer grid over field and margin of a network in which every surface below the
    inner one lies deeper by ``um_per_mm`` for every mm towards positive x, or y, and
    as deep as in the flat retina at the centre of the field."""
    half = meta["field"]["side"] / 2 + meta["field"]["margin"]
    steps = math.ceil(round(2 * half / GRID_STEP_MM, 6))
    grid: dict[str, np.ndarray] = {}
    for axis, centre in zip("xy", meta["field"]["centre"]):
        grid[axis] = centre - half + GRID_STEP_MM * np.arange(steps + 1)
    along = np.meshgrid(grid["x"], grid["y"])["xy".index(towards)]
    for surface, flat_um in FLAT_DEPTHS_UM.items():
        depth_um = flat_um + (0.0 if surface == "ILM" else um_per_mm) * along
        grid[f"z_{surface.lower()}"] = (depth_um / 1000.0).astype(np.float32)
    return grid


def empty_with_a_pit(device: Preset, pit_mm: float, rim_mm: float) -> Scene:
    """The scene of a field without vessels for a preset, in a retina with a pit."""
    tables = om.empty_field(device.field_mm)
    surfaces = from_layer_grid(pit_grid(tables[2], pit_mm, rim_mm))
    return build_scene(*tables, surfaces, device)


def mm_from_the_centre(made: Scene) -> np.ndarray:
    """The distance of every A-scan of a scene from the centre of its field, mm."""
    x, y = np.meshgrid(made.grid.x_mm(), made.grid.y_mm())
    return np.hypot(x - made.grid.centre_mm[0], y - made.grid.centre_mm[1])


def places(shape: tuple[int, int]) -> tuple[np.ndarray, np.ndarray]:
    """u and v of the A-scans of a picture: the place of the centre of each in the
    field, from -1 at one edge to 1 at the other, u growing with x, to the right, and
    v with y, upward."""
    rows, columns = shape
    u = (2.0 * np.arange(columns) + 1.0) / columns - 1.0
    v = 1.0 - (2.0 * np.arange(rows) + 1.0) / rows
    grid_u, grid_v = np.meshgrid(u, v)
    return grid_u, grid_v


# ----------------------------------------------------------------------------
# the reflectance of a scan
# ----------------------------------------------------------------------------
def test_the_reflectance_of_the_nominal_scan_is_that_of_the_median_scan() -> None:
    total, parts = reflectance((7, 5), Acquisition(), 3)

    assert list(parts) == ["signal", "vignette", "tilt", "floaters"]
    for part in (total, *parts.values()):
        assert part.shape == (7, 5) and part.dtype == np.float64
        assert not part.any() and not np.signbit(part).any()
    # the level of a scan is one number for every place, and the direction of a tilt
    # that the scan does not have is nothing
    weaker = Acquisition(signal=-0.25, tilt_angle=1.0)
    total, parts = reflectance((7, 5), weaker, 3)
    assert (total == -0.25).all() and (parts["signal"] == -0.25).all()
    assert not any(parts[name].any() for name in ("vignette", "tilt", "floaters"))
    # the parts are the caller's own
    parts["signal"][:] = 9.0
    assert (reflectance((7, 5), weaker, 3)[0] == -0.25).all()


def test_the_vignette_and_the_tilt_of_a_scan() -> None:
    """A vignette takes most in the corners of the field and nothing at its centre; a
    tilt takes nothing at one edge and all of itself at the other, in its direction:
    at the angle 0 towards greater x, which is the right of a picture, and at a quarter
    turn towards greater y, which is its top."""
    shape = (6, 9)
    u, v = places(shape)

    _, vignette = reflectance(shape, Acquisition(vignette=0.4), 1)
    _, to_the_right = reflectance(shape, Acquisition(tilt=0.3), 1)
    _, upward = reflectance(shape, Acquisition(tilt=0.3, tilt_angle=math.pi / 2), 1)
    total, oblique = reflectance(
        shape, Acquisition(signal=0.1, vignette=0.4, tilt=0.3, tilt_angle=math.pi / 4), 1
    )

    for row in range(shape[0]):
        for column in range(shape[1]):
            here = (row, column)
            towards_corners = (u[here] ** 2 + v[here] ** 2) / 2.0
            assert vignette["vignette"][here] == pytest.approx(-0.4 * towards_corners**2)
            assert to_the_right["tilt"][here] == pytest.approx(-0.3 * (u[here] + 1.0) / 2.0)
            assert upward["tilt"][here] == pytest.approx(-0.3 * (v[here] + 1.0) / 2.0)
            across = (u[here] + v[here]) / math.sqrt(2.0)
            fallen = min(max((across + 1.0) / 2.0, 0.0), 1.0)
            assert oblique["tilt"][here] == pytest.approx(-0.3 * fallen, abs=1e-15)
            assert total[here] == pytest.approx(
                0.1 - 0.4 * towards_corners**2 - 0.3 * fallen, abs=1e-15
            )
    # the left edge of the picture and its bottom row lose next to nothing, the right
    # edge and the top row nearly all of the tilt
    assert to_the_right["tilt"][:, 0] == pytest.approx(-0.3 / 18.0)
    assert to_the_right["tilt"][:, -1] == pytest.approx(-0.3 * 17.0 / 18.0)
    assert upward["tilt"][-1] == pytest.approx(-0.3 / 12.0)
    assert upward["tilt"][0] == pytest.approx(-0.3 * 11.0 / 12.0)
    # across a diagonal the tilt is whole before the corner and nothing in the other
    assert oblique["tilt"][0, -1] == -0.3 and oblique["tilt"][-1, 0] == 0.0
    assert not np.signbit(oblique["tilt"][-1, 0])
    # a part takes away and never adds; a setting that is 0 leaves its part at 0
    assert vignette["vignette"].max() < 0.0 and not vignette["tilt"].any()
    assert np.array_equal(vignette["vignette"], oblique["vignette"])


def shadows_by_hand(shape: tuple[int, int], seed: int, count: int) -> list[np.ndarray]:
    """The shadows of the first ``count`` floaters of a seed, one map for each: six
    uniform numbers a floater, in the order centre along u, centre along v, length,
    width, angle, depth."""
    u, v = places(shape)
    numbers = generator(seed, "floaters", 0, 0)
    shadows = []
    for _ in range(count):
        drawn = numbers.random(6)
        at_u, at_v = -0.9 + 1.8 * drawn[0], -0.9 + 1.8 * drawn[1]
        length, width = 0.1 + 0.5 * drawn[2], 0.04 + 0.16 * drawn[3]
        angle, depth = math.pi * drawn[4], 0.15 + 0.55 * drawn[5]
        along = (u - at_u) * math.cos(angle) + (v - at_v) * math.sin(angle)
        beside = (v - at_v) * math.cos(angle) - (u - at_u) * math.sin(angle)
        # far from a floater its shadow is too faint for a number
        with np.errstate(under="ignore"):
            profile = np.exp(-((along / length) ** 2 + (beside / width) ** 2) / 2.0)
            shadows.append(-depth * profile)
    return shadows


@pytest.mark.parametrize("seed", [0, 5, 2**64 + 5])
def test_the_floaters_of_a_scan_by_the_rule(seed: int) -> None:
    """A floater is an ellipse with a Gaussian profile, somewhere in the field, at some
    angle; where several lie over a place, the deepest shadow stands. They come from a
    generator of their own, so that the same seed has the same floaters in every
    picture, and one floater more leaves those that were there."""
    shape = (120, 90)
    by_hand = shadows_by_hand(shape, seed, 3)

    total, parts = reflectance(shape, Acquisition(signal=-0.05, floaters=3), seed)
    _, of_two = reflectance(shape, Acquisition(floaters=2), seed)
    _, of_one = reflectance(shape, Acquisition(floaters=1), seed)

    assert parts["floaters"] == pytest.approx(np.minimum.reduce(by_hand), abs=1e-15)
    assert of_two["floaters"] == pytest.approx(np.minimum(*by_hand[:2]), abs=1e-15)
    assert of_one["floaters"] == pytest.approx(by_hand[0], abs=1e-15)
    assert total == pytest.approx(-0.05 + parts["floaters"], abs=1e-15)
    # the centre of a floater lies in the field, where its shadow is as deep as it gets:
    # between 0.15 and 0.7 of a decade
    for shadow in by_hand:
        assert -0.7 < shadow.min() < -0.14
    assert parts["floaters"].min() == pytest.approx(min(s.min() for s in by_hand), abs=1e-15)
    assert (parts["floaters"] <= of_two["floaters"]).all()
    assert (of_two["floaters"] <= of_one["floaters"]).all()
    # the same seed, the same floaters; and a long seed is a seed of its own
    again = reflectance(shape, Acquisition(floaters=3), seed)[1]["floaters"]
    other = reflectance(shape, Acquisition(floaters=3), seed + 1)[1]["floaters"]
    assert np.array_equal(again, parts["floaters"])
    assert not np.array_equal(other, parts["floaters"])


def test_the_shadow_of_a_floater_ends() -> None:
    """Some twelve widths from its axis the shadow of a floater has fallen to a part in
    1e30 of its depth, and ends there: the reflectance holds a plain 0 beyond it, and
    nowhere a number so small that the next step could not compute with it."""
    least = np.finfo(np.float32).tiny
    without_shadow = 0
    for seed in range(20):
        total, parts = reflectance((300, 300), Acquisition(floaters=1), seed)
        shadow = parts["floaters"]
        assert (shadow <= 0.0).all() and not np.signbit(shadow[shadow == 0.0]).any()
        assert np.abs(shadow[shadow != 0.0]).min() > 1e-31 > least
        by_hand = shadows_by_hand((300, 300), seed, 1)[0]
        # the shadow without an end holds numbers too small to compare by their ratio
        with np.errstate(under="ignore"):
            np.testing.assert_allclose(shadow, by_hand, rtol=1e-9, atol=1e-30)
        without_shadow += int((shadow == 0.0).any())
        # every step after it computes with numpy set to raise, also with the numbers
        # of 32 bits that a record holds
        assert noise_gain(total).min() >= 0.55 and flow_factor(total, 0.0, 0.5).max() <= 1.0
        in_32_bits = shadow.astype(np.float32)
        assert np.abs(in_32_bits[in_32_bits != 0.0]).min() > least
        assert (in_32_bits * np.float32(0.3) <= 0.0).all()
    assert without_shadow >= 10


def test_more_floaters_than_a_scan_may_have_are_refused() -> None:
    """Every floater of a scan is a pass over its picture, so a count without bound
    would take time without bound. More than 1,000 are refused by the name of the
    setting before a shadow is laid, by the step and by an acquisition, which makes
    the reflectance of a scan before it reads a cell; 1,000 are taken. No scan of the
    randomiser comes near: it draws a Poisson number that is above 0 in a share of the
    scans, and for no share below 1 is a uniform number below the chance of more than
    1,000."""
    sentence = "no more than 1000 floaters.*setting 'floaters' of the acquisition is 1001"
    with pytest.raises(ValueError, match=sentence):
        reflectance((20, 20), Acquisition(floaters=1001), 3)
    made = build_scene(*om.empty_field(1.0), FLAT, small())
    with pytest.raises(ValueError, match=sentence):
        acquire(made, 3, dataclasses.replace(NOISY, floaters=1001))
    total, parts = reflectance((20, 20), Acquisition(floaters=1000), 3)
    of_fewer = reflectance((20, 20), Acquisition(floaters=999), 3)[1]["floaters"]
    assert parts["floaters"].max() < -0.3 and np.array_equal(total, parts["floaters"])
    assert (parts["floaters"] <= of_fewer).all()
    # the greatest share of scans with a floater that is a number below 1
    most_often = 1.0 - 2.0**-53
    mean = -math.log1p(-most_often)
    assert 36.0 < mean < 37.0 and float(poisson.sf(1000, mean)) == 0.0
    assert float(poisson.sf(100, mean)) < 1e-15


def test_what_the_reflectance_of_a_place_makes_of_its_flow() -> None:
    """Flow is whole down to half a decade below the median scan and is lost at one
    decade below it. On a device whose flow signal follows the reflectance it follows
    that of the place, over that of the scan as a whole."""
    log_r = np.array([0.3, 0.0, -0.25, -0.5, -0.6, -0.75, -0.9, -1.0, -1.4])
    above_the_mask = np.array([1.0, 1.0, 1.0, 1.0, 0.8, 0.5, 0.2, 0.0, 0.0])

    assert flow_factor(log_r, 0.0, 0.0) == pytest.approx(above_the_mask, abs=1e-12)
    # a ratio does not know the level of the scan
    assert np.array_equal(flow_factor(log_r, -0.3, 0.0), flow_factor(log_r, 0.0, 0.0))
    assert flow_factor(log_r, 0.0, 1.0) == pytest.approx(above_the_mask * 10.0**log_r)
    assert flow_factor(log_r, -0.25, 1.0) == pytest.approx(
        above_the_mask * 10.0 ** (log_r + 0.25)
    )
    assert flow_factor(log_r, -0.25, 0.5) == pytest.approx(
        above_the_mask * np.sqrt(10.0 ** (log_r + 0.25))
    )
    # a scan that is weaker or stronger as a whole, and has no shadow, keeps its flow
    for signal in (-0.4, -0.2, 0.0, 0.15):
        for coupling in (0.0, 0.5, 1.0):
            assert (flow_factor(np.full((3, 4), signal), signal, coupling) == 1.0).all()
    # a map of 32-bit numbers, as a record holds it, is computed with in full
    single = flow_factor(log_r.astype(np.float32).reshape(3, 3), 0.0, 1.0)
    assert single.shape == (3, 3) and single.dtype == np.float64
    assert single.ravel() == pytest.approx(above_the_mask * 10.0**log_r, rel=1e-6)
    assert not flow_factor(np.array([-1.0, -3.0, -300.0]), 0.0, 1.0).any()


def test_what_the_reflectance_of_a_place_makes_of_its_noise() -> None:
    """The static noise follows the line of Gao et al. 2016 for the mean background
    against the signal strength of a scan, 2.164 of itself for every decade, down to
    0.55 of itself, where that paper finds the fall to end. The paper gives the
    background at five strengths as shares of that at the strength 1067; a strength is
    800 times the logarithm of the reflectance and a constant."""
    log_r = np.array([0.2, 0.1, 0.0, -0.1, -0.2, -0.208, -0.3, -1.0])
    expected = [1.4328, 1.2164, 1.0, 0.7836, 0.5672, 0.55, 0.55, 0.55]

    assert noise_gain(log_r) == pytest.approx(expected, abs=1e-4)
    assert noise_gain(np.float32(-0.1)) == pytest.approx(0.7836, abs=1e-6)
    assert noise_gain(log_r.reshape(2, 4)).shape == (2, 4)
    target = om.BENCH["B6"]
    for strength, published in target.published.items():
        gain = float(noise_gain(np.array((float(strength) - 1067.0) / 800.0)))
        assert target.near(gain, strength), (strength, gain, published)


# ----------------------------------------------------------------------------
# the fields of the noise zones
# ----------------------------------------------------------------------------
def test_the_fields_of_the_noise_zones_by_the_rule() -> None:
    """Each zone has one field for a scan: normal numbers of the generator of the seed,
    the stream of the noise and the number of the zone, filtered along the rows and the
    columns of the picture with the two lengths of the zone, wrapped at the edges,
    brought to the standard deviation 1 and taken through the normal distribution."""
    device = small("plex_3mm")
    made = build_scene(*om.empty_field(1.0), FLAT, device)
    seed = 2**64 + 11

    fields = zone_fields(made, seed)

    assert len(fields) == 2
    for number, (field, zone) in enumerate(zip(fields, device.noise)):
        normals = generator(seed, "noise", 0, number).standard_normal((100, 100))
        along_rows = ndimage.gaussian_filter1d(
            normals, zone.corr_fast_px, axis=1, mode="wrap"
        )
        both = ndimage.gaussian_filter1d(along_rows, zone.corr_slow_px, axis=0, mode="wrap")
        assert field.shape == (100, 100) and field.dtype == np.float64
        assert field == pytest.approx(ndtr(both / both.std()), abs=1e-12)
        assert 1e-9 <= field.min() and field.max() <= 1.0 - 1e-9
    assert device.noise[0].corr_fast_px == 0.85
    assert device.noise[0].corr_slow_px == 0.6
    # the same seed, the same fields, whatever the scene keeps and whatever it holds
    again = zone_fields(made.without_cache(), seed)
    with_a_vessel = build_scene(*level_vessels(device, [30.0], [60.0], [50]), FLAT, device)
    for field, same, of_other_network in zip(fields, again, zone_fields(with_a_vessel, seed)):
        assert np.array_equal(field, same) and np.array_equal(field, of_other_network)
    # and a seed of its own has fields of its own
    assert not np.array_equal(zone_fields(made, 11)[0], fields[0])


def lag_one(sigma_px: float) -> float:
    """The correlation of neighbours in white noise that was filtered with a Gaussian
    of a sigma in pixels, as a filter does it that ends four sigmas from its centre."""
    reach = int(4.0 * sigma_px + 0.5)
    weights = np.exp(-0.5 * (np.arange(-reach, reach + 1) / sigma_px) ** 2)
    return float((weights[:-1] * weights[1:]).sum() / (weights * weights).sum())


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_3mm"])
def test_the_field_of_a_zone_is_correlated_as_the_zone_says(name: str) -> None:
    """Along the rows of a picture, which are the B-scans of the first volume, with
    ``corr_fast_px`` and along its columns with ``corr_slow_px``; the two zones of a
    scan have nothing in common, and neither have the fields of two seeds. The share of
    the normal distribution below a field is uniform between 0 and 1."""
    device = PRESETS[name]
    made = build_scene(*om.empty_field(device.field_mm), FLAT, device)

    fields = zone_fields(made, 3)

    for field, zone in zip(fields, device.noise):
        normal = ndtri(field)
        along_rows = np.corrcoef(normal[:, :-1].ravel(), normal[:, 1:].ravel())[0, 1]
        along_columns = np.corrcoef(normal[:-1].ravel(), normal[1:].ravel())[0, 1]
        assert along_rows == pytest.approx(lag_one(zone.corr_fast_px), abs=0.012)
        assert along_columns == pytest.approx(lag_one(zone.corr_slow_px), abs=0.012)
        # wrapped: the last column goes with the first as any column with the next
        around = np.corrcoef(normal[:, 0], normal[:, -1])[0, 1]
        assert around == pytest.approx(lag_one(zone.corr_fast_px), abs=0.15)
        assert normal.std() == pytest.approx(1.0, abs=1e-6)
        assert field.mean() == pytest.approx(0.5, abs=0.01)
        assert field.var() == pytest.approx(1.0 / 12.0, rel=0.02)
        tenths = np.histogram(field, bins=10, range=(0.0, 1.0))[0] / field.size
        assert tenths == pytest.approx(np.full(10, 0.1), abs=0.008)
    assert lag_one(0.85) == pytest.approx(0.705, abs=0.001) and lag_one(0.6) < 0.45
    assert abs(np.corrcoef(fields[0].ravel(), fields[1].ravel())[0, 1]) < 0.02
    other = zone_fields(made, 4)
    for number in (0, 1):
        assert abs(np.corrcoef(fields[number].ravel(), other[number].ravel())[0, 1]) < 0.02


def test_a_part_of_the_field_of_a_noise_zone_lies_in_clusters() -> None:
    """With ``clusters`` of a share c the field of a zone is, before it is taken through the
    normal distribution, the root of 1 - c times the field that it is without them and the
    root of c times normal numbers that are evened over the reach of the clusters, those of
    the key (1, zone) of the noise. The variance is 1 over the scans, so that the law of the
    noise at an A-scan is what it was; and what lies near to each other is alike by c."""
    plain = small("plex_3mm")
    device = with_zones(plain, clusters=((0.1, 80.0), (0.3, 50.0)))
    made, without = (build_scene(*om.empty_field(1.0), FLAT, one) for one in (device, plain))
    seed = 77

    fields, before = zone_fields(made, seed), zone_fields(without, seed)

    pitch_um = 1000.0 * device.field_mm / device.a_scans
    for number, (field, old, zone) in enumerate(zip(fields, before, device.noise)):
        share, reach_um = zone.clusters
        drawn = generator(seed, "noise", 1, number).standard_normal((100, 100))
        evened = ndimage.gaussian_filter(drawn, reach_um / pitch_um, mode="wrap")
        expected = math.sqrt(1.0 - share) * ndtri(old)
        expected = expected + math.sqrt(share) * evened / evened.std()
        assert ndtri(field) == pytest.approx(expected, abs=1e-6)
    # the law over many scans, and what a neighbourhood has in common
    many = [ndtri(np.array(zone_fields(made, of_scan))) for of_scan in range(40)]
    of_all = np.array(many)
    for number, zone in enumerate(device.noise):
        numbers = of_all[:, number]
        assert numbers.mean() == pytest.approx(0.0, abs=0.03)
        assert numbers.var() == pytest.approx(1.0, abs=0.03)
        apart = np.mean([(one[:, :-40] * one[:, 40:]).mean() for one in numbers])
        assert apart == pytest.approx(0.0, abs=0.02)
        aside = np.mean([(one[:, :-4] * one[:, 4:]).mean() for one in numbers])
        share, reach_um = zone.clusters
        alike = math.exp(-((4.0 * pitch_um / reach_um) ** 2) / 4.0)
        assert aside == pytest.approx(share * alike, abs=0.03)


@pytest.mark.parametrize("share, of_rows", [(0.07, 0.93), (0.3, 0.7), (0.55, 0.45)])
def test_a_field_of_clusters_and_rows_alone_is_a_field(share: float, of_rows: float) -> None:
    """The two shares may make 1 together, and the last digit of what they leave can lie
    below 0: the field is then that of the clusters and the rows, a number at every place."""
    device = with_zones(
        small("plex_3mm"), clusters=((share, 60.0), (0.0, 0.0)), rows=(of_rows, 0.0)
    )

    field, _ = zone_fields(build_scene(*om.empty_field(1.0), FLAT, device), 79)

    drawn = generator(79, "noise", 1, 0).standard_normal((100, 100))
    evened = ndimage.gaussian_filter(drawn, 6.0, mode="wrap")
    lines = generator(79, "noise", 2, 0).standard_normal((100, 1))
    expected = math.sqrt(share) * evened / evened.std() + math.sqrt(of_rows) * lines
    assert ndtri(field) == pytest.approx(expected, abs=1e-6)


def test_a_part_of_the_field_of_a_noise_zone_is_common_to_a_row() -> None:
    """With ``rows`` of a share d every row of the field has the root of d times one normal
    number, of the key (2, zone) of the noise, in the place of that share of the variance of
    the rest. So the law of the noise at an A-scan is what it was, two places of one row are
    alike by d however far apart they lie, and two of one column are not."""
    plain = small("plex_3mm")
    device = with_zones(plain, clusters=((0.1, 80.0), (0.0, 0.0)), rows=(0.2, 0.3))
    made, without = (build_scene(*om.empty_field(1.0), FLAT, one) for one in (device, plain))
    seed = 78

    fields, before = zone_fields(made, seed), zone_fields(without, seed)

    pitch_um = 1000.0 * device.field_mm / device.a_scans
    for number, (field, old, zone) in enumerate(zip(fields, before, device.noise)):
        share, reach_um = zone.clusters
        expected = math.sqrt(1.0 - share - zone.rows) * ndtri(old)
        if share:
            drawn = generator(seed, "noise", 1, number).standard_normal((100, 100))
            evened = ndimage.gaussian_filter(drawn, reach_um / pitch_um, mode="wrap")
            expected = expected + math.sqrt(share) * evened / evened.std()
        of_rows = generator(seed, "noise", 2, number).standard_normal(100)
        expected = expected + math.sqrt(zone.rows) * of_rows[:, None]
        assert ndtri(field) == pytest.approx(expected, abs=1e-6)
    of_all = np.array([ndtri(np.array(zone_fields(made, scan))) for scan in range(60)])
    for number, zone in enumerate(device.noise):
        numbers = of_all[:, number]
        assert numbers.mean() == pytest.approx(0.0, abs=0.03)
        assert numbers.var() == pytest.approx(1.0, abs=0.03)
        along = np.mean([(one[:, :-40] * one[:, 40:]).mean() for one in numbers])
        across = np.mean([(one[:-40] * one[40:]).mean() for one in numbers])
        assert along == pytest.approx(zone.rows, abs=0.03)
        assert across == pytest.approx(0.0, abs=0.03)


def test_the_field_of_a_noise_zone_is_drawn_out_into_strokes() -> None:
    """With ``strokes_px`` the field of a zone, after its clusters and its rows, is at every
    A-scan the largest of twelve means: under a Gaussian of the one sigma along a line and the
    other across it, the line turned by 15 degrees from one to the next and the field going on
    at the other edge. Here each mean is a sum over the places about the A-scan. The result has
    the mean 0 and the spread 1, and the other zone is what it was. Which of the two sigmas
    stands first makes no difference, as the line turns through half a turn."""
    mixed = dict(clusters=((0.2, 50.0), (0.0, 0.0)), rows=(0.1, 0.0))
    device = with_zones(small("plex_3mm"), **mixed)
    drawn_out = with_zones(device, strokes_px=((3.0, 1.8), (0.0, 0.0)))
    turned = with_zones(device, strokes_px=((1.8, 3.0), (0.0, 0.0)))

    before, found, other = (
        zone_fields(build_scene(*om.empty_field(1.0), FLAT, one), 80)
        for one in (device, drawn_out, turned)
    )

    field = ndtri(before[0])
    rows, columns = np.mgrid[-18:19, -18:19].reshape(2, -1)
    means = []
    for step in range(12):
        turn = math.radians(15.0 * step)
        along = columns * math.cos(turn) + rows * math.sin(turn)
        across = rows * math.cos(turn) - columns * math.sin(turn)
        weight = np.exp(-0.5 * ((along / 3.0) ** 2 + (across / 1.8) ** 2))
        total = np.zeros_like(field)
        for down, right, share in zip(rows, columns, weight / weight.sum()):
            total += share * np.roll(field, (-down, -right), axis=(0, 1))
        means.append(total)
    largest = np.max(means, axis=0)
    expected = (largest - largest.mean()) / largest.std()
    assert ndtri(found[0]) == pytest.approx(expected, abs=1e-6)
    assert np.array_equal(found[1], before[1])
    assert ndtri(other[0]) == pytest.approx(ndtri(found[0]), abs=1e-9)


def test_strokes_leave_the_law_of_the_noise_nearly_what_it_was() -> None:
    """The largest of twelve means that are so much alike is nearly a normal number: with
    the sigmas of ``plex_3mm_matched`` it lies below 1.96 as often as such a number to a third
    of a per cent, and its pieces above the brightest fifth are longer than those of the same
    noise without strokes."""
    device = PRESETS["plex_3mm_matched"]
    little = preset(
        "plex_3mm_matched", field_mm=1.0, a_scans=100, b_scans=100, export_pixels=100
    )
    plain = with_zones(little, strokes_px=((0.0, 0.0), (0.0, 0.0)))
    assert device.noise[1].strokes_px == little.noise[1].strokes_px != (0.0, 0.0)
    made, without = (build_scene(*om.empty_field(1.0), FLAT, one) for one in (little, plain))
    long, before = (
        np.array([ndtri(zone_fields(scene, seed)[1]) for seed in range(200)])
        for scene in (made, without)
    )
    assert (long < 1.96).mean() == pytest.approx(0.974, abs=0.003)
    assert long.mean() == pytest.approx(0.0, abs=1e-3) and long.std() == pytest.approx(1.0)

    def of_the_pieces(numbers: np.ndarray) -> float:
        """The mean number of A-scans in a piece of the brightest fifth."""
        bright = numbers > np.quantile(numbers, 0.8)
        pieces = sum(ndimage.label(one, np.ones((3, 3)))[1] for one in bright)
        return float(bright.sum() / pieces)

    assert of_the_pieces(long) > 1.5 * of_the_pieces(before)


def test_a_noise_that_is_correlated_over_too_many_pixels_is_refused() -> None:
    """The kernel of a filter is as long as its sigma: a correlation over more than 256
    pixels is refused before an array is made, by the name of its number."""
    tables = om.empty_field(1.0)
    for number, name in ((0, "corr_fast_px"), (1, "corr_slow_px")):
        lengths = [0.5, 0.5]
        lengths[number] = 1e12
        device = with_zones(small(), **{name: (lengths[0], lengths[1])})
        made = build_scene(*tables, FLAT, device)
        with pytest.raises(
            ValueError,
            match=rf"no more than 256 pixels \({name}\); zone {number} of the preset "
            r"'angiovue_3mm' has 1000000000000\.0",
        ):
            zone_fields(made, 1)
    device = with_zones(small(), clusters=((0.0, 0.0), (0.1, 1e12)))
    with pytest.raises(
        ValueError, match=r"no more than 256 pixels \(the reach of clusters\)"
    ):
        zone_fields(build_scene(*tables, FLAT, device), 1)
    for sigmas in ((257.0, 0.0), (0.0, 1e12)):
        device = with_zones(small(), strokes_px=((0.0, 0.0), sigmas))
        with pytest.raises(ValueError, match=r"no more than 256 pixels \(strokes_px\)"):
            zone_fields(build_scene(*tables, FLAT, device), 1)
    # 256 pixels are taken, and so is a zone that is not correlated at all
    at_most = with_zones(small(), corr_fast_px=(256.0, 0.0), corr_slow_px=(0.5, 0.0))
    inner, outer = zone_fields(build_scene(*tables, FLAT, at_most), 1)
    assert inner.std(axis=1).max() < 0.02 < inner.std(axis=0).min()
    drawn = generator(1, "noise", 0, 1).standard_normal((100, 100))
    assert ndtri(outer) == pytest.approx(drawn / drawn.std(), abs=1e-6)


# ----------------------------------------------------------------------------
# the static noise of a place
# ----------------------------------------------------------------------------
def noise_of_a_place(
    rules: Sequence[Noise],
    zones_um: Sequence[tuple[float, float]],
    slab_um: tuple[float, float],
    shares: Sequence[float],
    whole: Sequence[bool],
    inner_um: float = 0.0,
) -> float:
    """The static noise of a slab at one A-scan, in units of V, from the numbers of the
    place: the bounds of the two zones and of the slab, the two fields there, and the
    depth of the inner surface, above which nothing is tissue. ``whole`` says of each
    zone whether the slab takes all of it where it has no thickness: whether the rule
    of the slab holds the rule of the zone."""
    slab_top, slab_bottom = (max(bound, inner_um) for bound in slab_um)
    largest = 0.0
    for rule, bounds, share, takes_all in zip(rules, zones_um, shares, whole, strict=True):
        top, bottom = (max(bound, inner_um) for bound in bounds)
        thickness = bottom - top
        held = max(min(slab_bottom, bottom) - max(slab_top, top), 0.0)
        if thickness > 0:
            of_zone = held / thickness
        else:
            of_zone = 1.0 if takes_all else 0.0
        cells = of_zone * (rule.cells_min + rule.cells_per_um * thickness)
        if cells <= 0:
            continue
        of_largest = max(share ** (1.0 / cells), 1e-300)
        if rule.family == "normal":
            quantile = NormalDist().inv_cdf(of_largest)
        elif of_largest >= 0.5:
            quantile = -math.log(2.0 * (1.0 - of_largest))
        else:
            quantile = math.log(2.0 * of_largest)
        if rule.skew > 0:
            assert rule.family == "normal"
            middle = math.exp(rule.skew**2 / 2.0)
            spread = math.sqrt(math.exp(2.0 * rule.skew**2) - math.exp(rule.skew**2))
            quantile = (math.exp(rule.skew * quantile) - middle) / spread
        scale = rule.scale * (1.0 + rule.scale_per_um * held)
        of_thin_tissue = (100.0 / max(held, 10.0)) ** rule.thin_power
        largest = max(largest, (rule.offset + scale * quantile) * of_thin_tissue)
    return largest


# Two slabs that no preset has: one that holds the upper part of the inner zone, and one
# that lies across the bound of the two zones and holds a part of each.
PARTS_OF_ZONES = {
    "upper": SlabRule(top=("ILM", 0.0), bottom=("GCL_IPL", 0.0), removal=False, gain=1.0),
    "across": SlabRule(
        top=("GCL_IPL", 0.0), bottom=("INL_OPL", 0.0), removal=False, gain=1.0
    ),
}
# Whether the rule of a slab holds the rule of the inner and of the outer zone of its
# preset, written down slab by slab: the superficial slab is the inner zone and the deep
# slab the outer one, or a part of it where that zone is laid to begin above the slab, the
# slab of both complexes and that of the whole retina reach from the inner surface to the
# lower bound of the outer zone or beyond it, the two slabs of the tests end inside a zone or
# begin inside one, and a slab of the tissue between two slabs holds no zone.
HOLDS_THE_ZONES = {
    "superficial": (True, False),
    "deep": (False, True),
    "all": (True, True),
    "retina": (True, True),
    "upper": (False, False),
    "across": (False, False),
    "between": (False, False),
}


@pytest.mark.parametrize(
    "name, per_um, offsets, apart",
    [
        ("angiovue_3mm", (0.0, 0.0), (0.0, 0.0), ""),
        ("angiovue_3mm", (0.012, 0.004), (0.0, 0.0), ""),
        ("triton_3mm", (0.0, 0.0), (0.03, 0.06), ""),
        ("plex_3mm", (0.0, 0.0), (0.1333, 0.0776), ""),
        ("plex_3mm", (0.005, 0.02), (0.1333, 0.0776), ""),
        ("plex_3mm", (0.0, 0.03), (0.06, -0.01), "slabs and zones"),
        ("plex_3mm", (0.0, 0.03), (0.06, -0.01), "slabs alone"),
    ],
)
def test_the_static_noise_of_a_place_by_the_rule(
    name: str, per_um: tuple[float, float], offsets: tuple[float, float], apart: str
) -> None:
    """At places in the pit, on its slope and outside it: from each zone a slab takes
    the largest of psi K values, K a straight line in the thickness of the zone and psi
    the share of the zone that lies in the slab; the values have the scale of the zone,
    which with ``scale_per_um`` grows with the tissue of the zone that the slab holds,
    about its offset, with a ``skew`` those of a normal zone lean to large ones, as the
    exponential of a normal number does that is brought to the mean 0 and the spread 1 again,
    and with a ``thin_power`` they are multiplied by that power of 100 um
    over that tissue, which counts as 10 um at the least; and the slab shows the largest over
    its zones. Also for a slab
    that holds a part of a zone, and for one across the bound of the two. Where a zone
    has no thickness, as the inner zone of an AngioVue and of a Triton in the pit, the
    slabs whose rule holds its rule take all of it, its least number of cells, and the
    others nothing: the deep slab shows the noise of the outer zone alone there. No
    preset has an offset in a zone of the Laplace family, where it lifts the lower
    half of the values above 0: the Triton of this test is given one.

    One device has two slabs without a border in common: its superficial slab ends, with its
    inner zone, at a border of the layers, and its deep slab begins further down by the rule
    of the Zeiss software. Where the outer zone begins there as well, the deep slab has all of
    it, and the tissue between the two slabs has no noise. Where that zone begins at the end
    of the inner one, the tissue between is in it, and the deep slab has a part of it
    everywhere. In the pit of either no rule says whether the slab of both complexes, which
    ends by that software, ends below the inner zone; it does at every place of the pit, and
    has all of that zone."""
    device, slabs = small(name), dict(PARTS_OF_ZONES)
    if apart:
        end = ("IPL_INL", -30.0)
        one_border = end if apart == "slabs alone" else None
        device = with_tissue_between(device, end, outer_zone_from=one_border)
        slabs["between"] = SlabRule(
            top=end, bottom=device.slabs["deep"].top, removal=False, gain=1.0
        )
    device = with_zones(
        dataclasses.replace(device, slabs={**device.slabs, **slabs}),
        scale_per_um=per_um,
        offset=offsets,
        thin_power=(0.3, 0.6) if per_um[0] > 0 else (0.0, 0.0),
        skew=(0.35, 0.9) if per_um[0] > 0 and name == "plex_3mm" else (0.0, 0.0),
    )
    if not apart:
        assert tuple(zone.offset for zone in PRESETS[name].noise) == (
            (0.0, 0.0) if name == "triton_3mm" else offsets
        )
    made = empty_with_a_pit(device, 0.12, 0.42)
    fields = zone_fields(made, 7)
    unit, gain, background = 1.7, 0.8, 1.3
    here = [((37 * number + 11) % 100, (53 * number + 29) % 100) for number in range(150)]
    here += [(50, column) for column in range(0, 100, 2)]

    found = {
        slab: static_noise(made, fields, slab, unit, gain, background) for slab in made.slabs
    }

    of_inner_zone = []
    for slab, noise in found.items():
        assert noise.shape == (100, 100) and noise.dtype == np.float64
        assert (noise >= 0.0).all() and not np.signbit(noise).any()
        for row, column in here:
            zones_um = [
                (float(zone.top_um[row, column]), float(zone.bottom_um[row, column]))
                for zone in made.zones
            ]
            of_slab = made.slabs[slab]
            slab_um = (
                float(of_slab.top_um[row, column]),
                float(of_slab.bottom_um[row, column]),
            )
            shares = [float(field[row, column]) for field in fields]
            expected = noise_of_a_place(
                device.noise, zones_um, slab_um, shares, HOLDS_THE_ZONES[slab]
            )
            assert noise[row, column] == pytest.approx(
                expected * unit * gain * background, rel=1e-9, abs=1e-12
            ), (slab, row, column)
            of_inner_zone.append(max(zones_um[0][1], 0.0) - max(zones_um[0][0], 0.0))
    # the places are in the pit, on its slope and in the tissue beside it; in the pit
    # the inner zone of an AngioVue and of a Triton has no thickness
    assert min(of_inner_zone) < 15.0 and max(of_inner_zone) > (80.0 if apart else 100.0)
    assert sum(15.0 < thickness < 90.0 for thickness in of_inner_zone) > 100
    assert (min(of_inner_zone) == 0.0) == (name != "plex_3mm" or bool(apart))
    if apart:
        assert found["between"].any() == (apart == "slabs alone")
    # where the inner zone has no thickness, the deep slab has the noise of the outer
    # zone alone, which the slab of both complexes has beside that of the superficial
    # slab; the Triton of this test has an offset there, so its superficial slab is
    # nowhere without noise
    no_inner = (made.zones[0].bottom_um <= 0.0) & (made.zones[0].top_um <= 0.0)
    assert no_inner.any() == (name != "plex_3mm" or bool(apart))
    if no_inner.any():
        of_outer_alone = static_noise(made, (1e-9, fields[1]), "all", unit, gain, background)
        if apart == "slabs alone":
            # the deep slab holds less of the outer zone than the slab of both complexes
            less = found["deep"] < of_outer_alone
            assert (found["deep"] <= of_outer_alone).all() and less[no_inner].mean() > 0.3
        else:
            assert (found["deep"][no_inner] == of_outer_alone[no_inner]).all()
        both = np.maximum(found["superficial"], of_outer_alone)
        assert found["all"][no_inner] == pytest.approx(both[no_inner], rel=1e-12)
        assert (found["superficial"][no_inner] > found["deep"][no_inner]).any()
    # a factor on unit, gain or background is a factor on the noise, and a gain may be
    # a map of its own
    plain = static_noise(made, fields, "all", 1.0, 1.0, 1.0)
    assert found["all"] == pytest.approx(plain * unit * gain * background, rel=1e-12)
    ramp = np.linspace(0.55, 1.0, 100)[None, :] * np.ones((100, 1))
    assert static_noise(made, fields, "all", 1.0, ramp, 1.0) == pytest.approx(plain * ramp)
    assert not static_noise(made, fields, "all", 1.0, 1.0, 0.0).any()
    # the slab of both complexes is nowhere below one of the two; and in the tissue
    # beside the pit, where the slab of the upper layers holds a part of the inner zone
    # and nothing else, it shows a weaker form of the noise of the superficial slab
    assert (found["all"] >= found["superficial"]).all() and (
        found["all"] >= found["deep"]
    ).all()
    if per_um == (0.0, 0.0):
        tissue = mm_from_the_centre(made) > 0.42
        assert (found["upper"][tissue] <= found["superficial"][tissue]).all()
        assert found["upper"][tissue].mean() < 0.9 * found["superficial"][tissue].mean()


def test_which_slab_takes_a_zone_that_has_no_thickness() -> None:
    """A zone without thickness goes to the slabs whose rule holds its rule: the slab
    begins at the upper bound of the zone or further in and ends at its lower bound or
    further out. Two bounds at one surface are compared by their offsets, and two at
    different surfaces by the surfaces, from the inside. For the slabs of every preset
    and of these tests the answer is the one that is written down beside them. No rule
    says of a surface of the Zeiss rule where it lies among the borders of the layers:
    there the answer is what the depths at the place say, and without them it is no. So it
    is for the slab of both complexes of a device that cuts by the Zeiss rule where its
    inner zone ends at a border of the layers, for its deep slab where the outer zone begins
    at such a border, and for a slab between two borders and a zone of the Zeiss rule. No
    preset has such a zone."""
    holds = compose._holds_the_rule
    for name, device in PRESETS.items():
        slabs = {**device.slabs, **PARTS_OF_ZONES}
        for slab, rule in slabs.items():
            found = tuple(holds(rule, zone) for zone in device.noise)
            assert found == HOLDS_THE_ZONES[slab], (name, slab)
            if slab in device.slabs:
                # the depths say nothing where the rules do
                assert found == tuple(holds(rule, zone, True, True) for zone in device.noise)
        # a zone is held by the slab that it is the zone of, and by no other single slab
        assert device.noise[0].top == device.slabs["superficial"].top
        assert device.noise[1].bottom == device.slabs["deep"].bottom
    end = ("IPL_INL", 2.0)
    apart = with_tissue_between(PRESETS["plex_3mm"], end)
    inner, outer = apart.noise
    _, from_the_border = with_tissue_between(apart, end, outer_zone_from=end).noise
    for there in (True, False):
        assert holds(apart.slabs["all"], inner, False, there) is there
        assert not holds(apart.slabs["superficial"], outer, True, False)
        assert not holds(apart.slabs["deep"], inner, True, there)
        assert holds(apart.slabs["deep"], from_the_border, there, False) is there
    here = np.array([True, False])
    assert holds(apart.slabs["all"], inner, ~here, here).tolist() == [True, False]
    # every surface has its place in an order from the inside, the borders of the
    # layers as the surfaces list them
    orders = compose._FROM_THE_INSIDE
    assert {surface for order in orders for surface in order} == set(SURFACES)
    assert orders[0] == SURFACES[: len(orders[0])]
    inner_zone = A3.noise[0]
    for top, bottom, expected in (
        (("ILM", 0.0), ("IPL_INL", -9.0), True),
        (("ILM", 0.0), ("IPL_INL", -9.5), False),
        (("ILM", 0.5), ("IPL_INL", -9.0), False),
        (("ILM", -3.0), ("IPL_INL", 0.0), True),
        (("ILM", 0.0), ("GCL_IPL", 400.0), False),
        (("ILM", 0.0), ("BM", -400.0), True),
        (("NFL_GCL", -50.0), ("RPE", 0.0), False),
        (("ILM", 0.0), ("ZEISS_OPL", 0.0), False),
    ):
        rule = SlabRule(top=top, bottom=bottom, removal=False, gain=1.0)
        assert holds(rule, inner_zone) is expected, (top, bottom)
    zeiss_inner = PRESETS["plex_3mm"].noise[0]
    for bottom, expected in ((("ZEISS_IPL", 0.0), True), (("RPE", -20.0), True)):
        rule = SlabRule(top=("ILM", 0.0), bottom=bottom, removal=False, gain=1.0)
        assert holds(rule, zeiss_inner) is expected, bottom


def laplace_quantile(share: np.ndarray) -> np.ndarray:
    """The quantile of a number with the median 0 whose two tails fall as e^-|x|."""
    upper = -np.log(2.0 * np.minimum(1.0 - share, 0.5))
    return np.where(share >= 0.5, upper, np.log(2.0 * np.minimum(share, 0.5)))


def test_the_thickness_of_tissue_is_counted_from_the_inner_surface() -> None:
    """Where the rule of a zone or of a slab puts a bound above the inner surface, as
    nine um above a layer that lies two um under it, the part above the surface is no
    tissue: the zone is as thick as what lies below the surface, wherever on the depth
    axis the surface lies."""
    depths = {name: 12.0 + 0.02 * depth for name, depth in FLAT_DEPTHS_UM.items()}
    depths.update({"HFL_ONL": 80.0, "ELM": 120.0, "EZ": 140.0, "RPE": 160.0, "BM": 180.0})
    assert depths["ILM"] == 12.0 and depths["IPL_INL"] == pytest.approx(14.22)
    device = small()
    made = build_scene(*om.empty_field(1.0), flat(depths), device)
    fields = zone_fields(made, 2)
    inner, outer = device.noise

    found = {slab: static_noise(made, fields, slab, 1.0, 1.0, 1.0) for slab in device.slabs}

    # the inner zone has no thickness. The outer zone reaches from the inner surface at
    # 12 um, not from the 5.22 um of its rule, down to 24.62 um
    assert made.zones[1].top_um[0, 0] == pytest.approx(5.22)
    assert made.zones[1].bottom_um[0, 0] == pytest.approx(24.62)
    of_inner = np.maximum(
        inner.scale * laplace_quantile(fields[0] ** (1.0 / inner.cells_min)), 0.0
    )
    by_thickness = {}
    for thickness in (12.62, 19.4):
        cells = outer.cells_min + outer.cells_per_um * thickness
        of_outer = outer.scale * laplace_quantile(fields[1] ** (1.0 / cells))
        by_thickness[thickness] = np.maximum(of_outer, 0.0)
    assert found["superficial"] == pytest.approx(of_inner, rel=1e-9, abs=1e-12)
    # the deep slab begins where the inner zone ends: of a zone without thickness it
    # has nothing, and shows the outer zone alone, as thick as the tissue that it holds
    assert found["deep"] == pytest.approx(by_thickness[12.62], rel=1e-9, abs=1e-12)
    assert np.abs(found["deep"] - by_thickness[19.4]).max() > 1e-3
    assert (found["deep"] < of_inner).mean() > 0.02
    # the slab of both complexes holds both zones by its rule
    assert found["all"] == pytest.approx(
        np.maximum(of_inner, by_thickness[12.62]), rel=1e-9, abs=1e-12
    )


def distribution(rule: Noise, level: np.ndarray) -> np.ndarray:
    """The share of the values of a noise family that lie at or below levels in V."""
    of_one = (level - rule.offset) / rule.scale
    if rule.family == "normal":
        return np.asarray(ndtr(of_one))
    with np.errstate(under="ignore", over="ignore"):
        below = 0.5 * np.exp(np.minimum(of_one, 0.0))
        above = 1.0 - 0.5 * np.exp(-np.maximum(of_one, 0.0))
    return np.where(of_one < 0, below, above)


def law(zones: Sequence[tuple[Noise, float]]) -> tuple[float, float, float]:
    """Mean, standard deviation and share of zeros of the static noise of a place, in
    units of V: the largest, and not below 0, of so many values of each of its zones.
    From the distribution function, by a sum over levels from 0 to 3 V."""
    levels = np.linspace(0.0, 3.0, 300001)
    below = np.ones_like(levels)
    for rule, cells in zones:
        with np.errstate(under="ignore"):
            below *= distribution(rule, levels) ** cells
    above = 1.0 - below
    step = levels[1] - levels[0]

    def summed(values: np.ndarray) -> float:
        return float(step * (values.sum() - 0.5 * (values[0] + values[-1])))

    mean, second = summed(above), summed(2.0 * levels * above)
    return mean, math.sqrt(second - mean * mean), float(below[0])


def test_the_law_of_the_largest_of_some_values() -> None:
    """The sums of these tests against what can be written down: one value of the
    Laplace family is below 0 in half of all cases and has the mean scale / 2 above
    it; the largest of two is at 0 in a quarter; one normal value far above 0 keeps its
    mean and its spread."""
    laplace = Noise(("ILM", 0.0), ("IPL_INL", 0.0), "laplace", 0.04, 0.0, 1.0, 0.0, 0.5, 0.5)
    normal = dataclasses.replace(laplace, family="normal", offset=0.3)

    assert law([(laplace, 1.0)]) == pytest.approx(
        (0.02, 0.04 * math.sqrt(0.75), 0.5), rel=1e-4
    )
    assert law([(laplace, 2.0)])[2] == pytest.approx(0.25)
    assert law([(laplace, 1.0), (laplace, 1.0)]) == pytest.approx(law([(laplace, 2.0)]))
    assert (
        law([(laplace, 1.7)])[2] == pytest.approx(0.5**1.7) == pytest.approx(0.3078, abs=1e-4)
    )
    assert law([(normal, 1.0)]) == pytest.approx((0.3, 0.04, 0.0), abs=1e-6)


# Where the noise of a field without vessels is read: in the pit, where the inner layers
# have no thickness, and in the tissue beside it, mm from the centre of the field; the
# layers grow between 1.0 and 1.3 mm.
PIT_MM, RIM_MM = 1.0, 1.3
IN_THE_PIT_MM, IN_TISSUE_MM = 0.95, 1.35


@pytest.mark.parametrize("name", ["angiovue_3mm", "triton_3mm", "plex_3mm"])
def test_the_noise_of_a_field_without_vessels_follows_the_law_of_its_place(
    name: str, capsys: pytest.CaptureFixture[str]
) -> None:
    """Over eight scans the mean and the standard deviation of the static noise of
    every slab are those of the largest of K values of the zones of the place, within 3
    %: in the pit, where a zone without thickness has its least number of cells, and in
    the tissue beside it, where it has that and so many more for every um. Where the
    superficial slab has no thickness, the share of pixels without noise is the share
    of the cases in which the largest of so few values lies below 0, half to the power
    of that number in the Laplace family. The deep slab over the pit shows the outer
    zone alone, with the cells of the nine um of tissue that it holds there and
    nothing of the inner zone, which has no thickness. And at every A-scan of every
    scan the slab of both complexes shows no less than either of the two."""
    device = PRESETS[name]
    made = empty_with_a_pit(device, PIT_MM, RIM_MM)
    inner, outer = device.noise
    away = mm_from_the_centre(made)
    regions = {"pit": away < IN_THE_PIT_MM, "tissue": away > IN_TISSUE_MM}
    flat_um = FLAT_DEPTHS_UM
    if name == "plex_3mm":
        # the rule of the Zeiss software cuts from the pigment epithelium, which lies
        # 129 um deep in the pit and 310 um in the tissue: 110 um above it, and 0.7 of
        # the way down to there from the inner surface, which lies at 0 in this grid
        cuts = {"pit": (0.7 * 19.0, 19.0), "tissue": (0.7 * 200.0, 200.0)}
    else:
        cuts = {
            "pit": (0.0, 9.0),
            "tissue": (flat_um["IPL_INL"] - 9.0, flat_um["OPL_ONL"] + 9.0),
        }
    laws = {}
    for region, (cut, bottom) in cuts.items():
        for_inner = (inner, inner.cells_min + inner.cells_per_um * cut)
        for_outer = (outer, outer.cells_min + outer.cells_per_um * (bottom - cut))
        laws["superficial", region] = law([for_inner])
        laws["deep", region] = law([for_outer])
        laws["all", region] = law([for_inner, for_outer])
    deep = made.slabs["deep"]
    assert cuts["tissue"] == pytest.approx(
        (deep.top_um[0, 0], deep.bottom_um[0, 0]), abs=1e-3
    )
    middle = (device.a_scans // 2, device.a_scans // 2)
    assert cuts["pit"] == pytest.approx(
        (max(deep.top_um[middle], 0.0), deep.bottom_um[middle]), abs=1e-3
    )

    # for every slab and region: the mean, the mean square and the share of zeros
    sums = {key: np.zeros(3) for key in laws}
    for seed in SEEDS:
        fields = zone_fields(made, seed)
        noise = {
            slab: static_noise(made, fields, slab, 1.0, 1.0, 1.0) for slab in device.slabs
        }
        assert (noise["all"] >= noise["superficial"]).all(), seed
        assert (noise["all"] >= noise["deep"]).all(), seed
        # the deep slab is the outer zone, in the pit as in the tissue, and the slab of
        # both complexes the larger of the two single slabs
        of_outer = static_noise(made, (1e-9, fields[1]), "all", 1.0, 1.0, 1.0)
        assert (noise["deep"] == of_outer).all(), seed
        assert noise["all"] == pytest.approx(
            np.maximum(noise["superficial"], noise["deep"]), rel=1e-12, abs=1e-15
        ), seed
        for slab, region in laws:
            values = noise[slab][regions[region]]
            sums[slab, region] += [
                values.mean(),
                (values * values).mean(),
                (values == 0).mean(),
            ]

    lines = []
    for key, expected in laws.items():
        mean, mean_square, zeros = sums[key] / len(SEEDS)
        spread = math.sqrt(mean_square - mean * mean)
        lines.append(
            f"{key[0]:>11} {key[1]:>6}: mean {mean:.5f} (law {expected[0]:.5f}), SD "
            f"{spread:.5f} ({expected[1]:.5f}), zeros {zeros:.4f} ({expected[2]:.4f})"
        )
        assert mean == pytest.approx(expected[0], rel=0.03), key
        assert spread == pytest.approx(expected[1], rel=0.03), key
        if key == ("superficial", "pit") and inner.family == "laplace":
            assert expected[2] == pytest.approx(0.5**inner.cells_min, rel=1e-6)
            assert zeros == pytest.approx(expected[2], rel=0.03)
    with capsys.disabled():
        print(f"\nstatic noise of {name}, {len(SEEDS)} scans, of V:\n" + "\n".join(lines))
    assert regions["pit"].sum() > 20_000 and regions["tissue"].sum() > 20_000
    if name == "angiovue_3mm":
        cells = UNDER_NOTICE[name]["noise.0.cells_min"]
        assert laws["superficial", "pit"][2] == pytest.approx(0.5**cells, abs=0.001)
        # more tissue, more cells, more noise
        assert laws["superficial", "tissue"][0] > 2.0 * laws["superficial", "pit"][0]
    if name != "plex_3mm":
        # with the least cells of the inner zone beside those of the outer one, the deep
        # slab over the pit would have a mean that the 3 % of this test tell from the
        # mean of the outer zone alone
        assert cuts["pit"] == (0.0, 9.0)
        of_outer = (outer, outer.cells_min + outer.cells_per_um * 9.0)
        with_inner = law([(inner, inner.cells_min), of_outer])
        assert with_inner[0] > 1.05 * laws["deep", "pit"][0]


def test_the_noise_of_a_scan_is_in_the_unit_of_its_picture_and_follows_its_settings() -> None:
    """On a field without vessels a picture is its static noise: that of the fields of
    the seed, in units of V. The background setting is a factor on it. A scan that is
    weaker as a whole has less of it by the line of the noise against the signal
    strength: at a tenth of a decade 1 - 0.2164 of the nominal, at three tenths not the
    0.35 of the line but 0.55, below which the noise does not fall."""
    device = with_zones(small(), scale_per_um=(0.004, 0.0))
    made = empty_with_a_pit(device, 0.12, 0.42)
    fields = zone_fields(made, 4)

    nominal = acquire(made, 4, NOISY)

    unit = nominal.record["plateau_gain"]
    assert unit == pytest.approx(UNIT_V[device.name], abs=0.001)
    for slab in device.slabs:
        in_v = static_noise(made, fields, slab, 1.0, 1.0, 1.0)
        assert nominal.linear[slab] == pytest.approx(in_v, rel=1e-6, abs=1e-9), slab
        assert 0.02 < nominal.linear[slab].mean() < 0.3 and not nominal.clean[slab].any()
        assert not nominal.record["replica"][slab].any()
    for setting, value, factor in (
        ("background", 1.4, 1.4),
        ("background", 0.5, 0.5),
        ("signal", -0.1, 1.0 - 0.2164),
        ("signal", -0.3, 0.55),
        ("signal", 0.1, 1.2164),
        ("display_gain", 0.9, 0.9),
        ("speckle", 1.2, 1.0),
        ("tails", 0.3, 1.0),
    ):
        scan = dataclasses.replace(NOISY, **{setting: value})
        other = acquire(made, 4, scan)
        for slab in device.slabs:
            assert other.linear[slab] == pytest.approx(
                factor * nominal.linear[slab], rel=1e-5, abs=1e-9
            ), (setting, slab)
            ratio = other.linear[slab].mean(dtype=float) / nominal.linear[slab].mean(
                dtype=float
            )
            assert ratio == pytest.approx(factor, rel=0.02)
    # without the background setting there is no noise, and no field is made for it
    assert not any(picture.any() for picture in acquire(made, 4, WITH_TAILS).linear.values())


def test_a_tilt_lowers_the_noise_on_one_side_and_not_below_its_floor() -> None:
    """A tilt of three tenths of a decade towards the right of the picture: the noise
    of every A-scan is that of the scan without the tilt times the gain for the
    reflectance of its place, from all of it at the left edge to 0.55 of it from where
    the line of the gain would fall further."""
    made = empty_with_a_pit(small(), 0.12, 0.42)
    tilted = dataclasses.replace(NOISY, tilt=0.3)

    level, with_tilt = acquire(made, 6, NOISY), acquire(made, 6, tilted)

    log_r = with_tilt.record["reflectance_log10"].astype(np.float64)
    assert log_r[:, 0] == pytest.approx(-0.0015) and log_r[:, -1] == pytest.approx(-0.2985)
    gain = np.maximum(0.55, 1.0 + 2.164 * log_r)
    assert gain[:, 0] == pytest.approx(0.99675, abs=1e-5) and (gain[:, 70:] == 0.55).all()
    assert (gain[:, :69] > 0.55).all()
    for slab in made.slabs:
        assert with_tilt.linear[slab] == pytest.approx(
            gain * level.linear[slab], rel=1e-5, abs=1e-9
        ), slab
        right = with_tilt.linear[slab][:, 70:].mean() / level.linear[slab][:, 70:].mean()
        assert right == pytest.approx(0.55, rel=1e-5)
    # the direction of a tilt is that of its angle: a quarter turn on, the top of the
    # picture has the least noise
    upward = acquire(made, 6, dataclasses.replace(tilted, tilt_angle=math.pi / 2))
    of_rows = upward.linear["all"].mean(axis=1) / level.linear["all"].mean(axis=1)
    assert of_rows[:30] == pytest.approx(0.55, rel=1e-5) and of_rows[-1] > 0.99


def test_the_level_that_the_noise_of_a_place_stays_below() -> None:
    """With a number in the place of each field the static noise is a level: with
    0.975, the level below which the noise of a zone stays in 97.5 of 100 scans. That
    is what a label of the vessels that can be seen is drawn against. In the flat
    tissue of an AngioVue it is 0.186 V in the superficial slab."""
    made = empty_with_a_pit(A3, PIT_MM, RIM_MM)
    tissue = mm_from_the_centre(made) > IN_TISSUE_MM
    inner, outer = A3.noise

    level = {
        slab: static_noise(made, (0.975, 0.975), slab, 1.0, 1.0, 1.0) for slab in A3.slabs
    }

    cells = inner.cells_min + inner.cells_per_um * 102.0
    by_hand = inner.scale * -math.log(2.0 * (1.0 - 0.975 ** (1.0 / cells)))
    assert level["superficial"][tissue] == pytest.approx(by_hand, rel=1e-4)
    assert by_hand == pytest.approx(0.186, abs=0.001)
    cells = outer.cells_min + outer.cells_per_um * 88.0
    of_outer = outer.scale * -math.log(2.0 * (1.0 - 0.975 ** (1.0 / cells)))
    assert level["deep"][tissue] == pytest.approx(of_outer, rel=1e-4)
    assert level["all"][tissue] == pytest.approx(max(by_hand, of_outer), rel=1e-4)
    # it is a level of the place: lower in the pit, where a zone has fewer cells
    assert level["superficial"][0, 0] > 1.2 * level["superficial"][152, 152] > 0.0
    below = {slab: 0.0 for slab in A3.slabs}
    for seed in SEEDS:
        fields = zone_fields(made, seed)
        for slab in A3.slabs:
            noise = static_noise(made, fields, slab, 1.0, 1.0, 1.0)
            below[slab] += float((noise <= level[slab]).mean()) / len(SEEDS)
    assert below["superficial"] == pytest.approx(0.975, abs=0.003)
    # a slab with both zones stays below the higher of their two levels a little less
    # often: in 95 of 100 scans or more
    assert 0.95 < below["all"] < 0.975 and 0.95 < below["deep"] <= 0.9765
    # the reflectance of a scan moves the level as it moves the noise
    lower = static_noise(
        made, (0.975, 0.975), "all", 1.0, noise_gain(np.full((304, 304), -0.1)), 1.0
    )
    assert lower == pytest.approx(0.7836 * level["all"], rel=1e-9)


def test_what_is_no_slab_of_the_preset_and_no_field_for_each_zone_is_refused() -> None:
    made = build_scene(*om.empty_field(1.0), FLAT, small())
    fields = zone_fields(made, 1)

    for slab in ("retina", "", None, 3):
        with pytest.raises(
            ValueError, match=r"has no slab .*\. Its slabs: \['superficial', 'deep', 'all'\]"
        ):
            static_noise(made, fields, slab, 1.0, 1.0, 1.0)  # type: ignore[arg-type]
        with pytest.raises(ValueError, match="has no slab"):
            tail_weights(made, slab)  # type: ignore[arg-type]
    for no_fields in ((fields[0],), (), (0.5, 0.5, 0.5)):
        with pytest.raises(ValueError, match="a field for each of its 2 zones"):
            static_noise(made, no_fields, "deep", 1.0, 1.0, 1.0)
    # a number in the place of a field is a field, also as a number of numpy
    level = static_noise(made, (np.float32(0.5), np.array(0.5)), "deep", 1.0, 1.0, 1.0)
    assert level.shape == (100, 100) and len(np.unique(level)) == 1


# ----------------------------------------------------------------------------
# the weight of a tail
# ----------------------------------------------------------------------------
LUMENS_UM = (28.9, 37.5, 47.0, 6.5, 100.0)
ROWS_OF_LUMENS = (40, 90, 140, 190, 250)


def weight_by_calibre(
    lumen_um: float, rise_um: float = 37.5, weight: float = A3.tail_weight
) -> float:
    """The weight of the tail of a vessel of a calibre, with a rise over ``rise_um``:
    the tail weight of the preset at 35 um. Left to itself, of the preset of these
    tests."""
    return weight * (1.0 - math.exp(-lumen_um / rise_um)) / (1.0 - math.exp(-35.0 / rise_um))


def five_vessels(device: Preset) -> Tables:
    """Five level vessels in the superficial slab of a preset, of the lumens above."""
    return level_vessels(device, LUMENS_UM, [40.0, 40.0, 45.0, 55.0, 60.0], ROWS_OF_LUMENS)


def by_calibre(device: Preset, **changes: Any) -> tuple[Scene, Preset]:
    """The five vessels above an empty deep slab from which nothing is removed, for a
    preset whose tail weight rises with the calibre over 37.5 um."""
    device = dataclasses.replace(
        with_deep(device, removal=False), tail_by_calibre_um=37.5, **changes
    )
    return build_scene(*five_vessels(device), FLAT, device), device


def test_the_weight_of_a_tail_is_one_number_or_follows_the_calibre() -> None:
    """The six presets of a device have one weight for every vessel, and the two that were
    made for the vessels with side trees a rise. With a rise
    over 37.5 um the weight is that of the calibre of the widest vessel with lumen above the
    slab under the A-scan: the tail weight at 35 um, less under a thinner vessel, more under
    a wider one, and nothing beside a vessel."""
    made, device = by_calibre(A3)
    plain = build_scene(*level_vessels(A3, [60.0], [40.0], [100]), FLAT, A3)
    rises = {name: one.tail_by_calibre_um for name, one in PRESETS.items()}
    of_side_trees = {rises.pop("plex_3mm_matched"), rises.pop("plex_3mm_export")}
    assert min(of_side_trees) > 0.0 and set(rises.values()) == {0.0}

    for slab in A3.slabs:
        weight = tail_weights(plain, slab)
        assert type(weight) is float and weight == A3.tail_weight
    assert A3.tail_weight == UNDER_NOTICE["angiovue_3mm"]["tail_weight"]
    weights = tail_weights(made, "deep")

    assert isinstance(weights, np.ndarray) and weights.shape == (304, 304)
    assert weights.dtype == np.float64 and (weights >= 0.0).all()
    on_axes = [float(weights[row, 150]) for row in ROWS_OF_LUMENS]
    assert on_axes == pytest.approx(
        [weight_by_calibre(lumen) for lumen in LUMENS_UM], rel=1e-6
    )
    # by hand, as parts of the weight of the preset
    by_hand = [0.8855, 1.0418, 1.1775, 0.2623, 1.5336]
    assert on_axes == pytest.approx([part * A3.tail_weight for part in by_hand], abs=0.0006)
    # at 35 um it is the weight of the preset, and it is not held there
    assert weight_by_calibre(35.0) == pytest.approx(A3.tail_weight, rel=1e-12)
    assert weights.max() == pytest.approx(on_axes[-1])
    assert on_axes[-1] > 1.5 * A3.tail_weight
    # a tail is as wide as its vessel: the A-scans that have the centre of one of the
    # four fine pixels round their own centre in the lumen
    pitch_um, fine_um = made.grid.pitch_um, made.grid.fine_um
    for row, lumen in zip(ROWS_OF_LUMENS, LUMENS_UM):
        across = weights[row - 9 : row + 10, 150]
        beside = int((lumen / 2.0 + fine_um / 2.0) / pitch_um)
        assert (across > 0).sum() == 2 * beside + 1, lumen
        assert set(across[across > 0]) == {weights[row, 150]}
    assert (weights[:, 150] > 0).sum() == 3 + 5 + 5 + 1 + 11
    assert np.array_equal(weights, np.repeat(weights[:, :1], 304, axis=1))
    # the weights of a slab do not depend on what the scene keeps, and a slab from the
    # inner surface has no vessel above it
    assert np.array_equal(tail_weights(made.without_cache(), "deep"), weights)
    assert not np.asarray(tail_weights(made, "superficial")).any()
    assert not np.asarray(tail_weights(made, "all")).any()
    # the weight of the preset is a factor on all of them; and with a rise over next to
    # no length every vessel has the weight of the preset
    lighter = tail_weights(by_calibre(A3, tail_weight=0.5)[0], "deep")
    assert lighter == pytest.approx(weights * 0.5 / A3.tail_weight, rel=1e-12)
    at_once = dataclasses.replace(device, tail_by_calibre_um=1e-6)
    of_any = tail_weights(build_scene(*five_vessels(device), FLAT, at_once), "deep")
    assert set(np.unique(of_any)) == {0.0, A3.tail_weight}


def test_a_vessel_counts_for_the_tail_of_a_slab_when_it_has_lumen_above_it() -> None:
    """The deep slab of a flat retina begins 102 um deep. A vessel of 20 um whose axis
    lies 110 um deep reaches up to 100 um and counts; one at 113 um ends at 103 um and
    does not; and the calibre of a vessel is that of the lumen that is drawn, which a
    preset can draw narrower than the network has it."""
    device = dataclasses.replace(small(), tail_by_calibre_um=37.5)
    tables = level_vessels(device, [20.0, 20.0, 30.0], [110.0, 113.0, 40.0], [20, 50, 80])
    made = build_scene(*tables, FLAT, device)

    weights = tail_weights(made, "deep")

    assert weights[20, 50] == pytest.approx(weight_by_calibre(20.0), rel=1e-6)
    assert not weights[40:60].any()
    assert weights[80, 50] == pytest.approx(weight_by_calibre(30.0), rel=1e-6)
    inset = dataclasses.replace(device, scatter_inset_um=2.0)
    narrower = tail_weights(build_scene(*tables, FLAT, inset), "deep")
    assert narrower[80, 50] == pytest.approx(weight_by_calibre(26.0), rel=1e-6)
    # of two vessels over an A-scan the wider gives the weight
    crossed = network(
        [
            vessel((0.0, 0.0), 0.0, 20.0, 30.0, kind=ARTERY),
            vessel((0.0, 0.0), 90.0, 44.0, 60.0, kind=ARTERY),
        ]
    )
    at_crossing = tail_weights(build_scene(*crossed, FLAT, device), "deep")
    assert at_crossing[50, 50] == pytest.approx(weight_by_calibre(44.0), rel=1e-6)
    assert at_crossing[50, 10] == pytest.approx(weight_by_calibre(20.0), rel=1e-6)
    assert at_crossing[10, 50] == pytest.approx(weight_by_calibre(44.0), rel=1e-6)


@pytest.mark.parametrize("towards", ["x", "y"])
def test_a_vessel_has_lumen_above_a_slab_where_the_slab_begins_below_it(towards: str) -> None:
    """Under layers that sink across the field by 30 um for every mm, the deep slab
    begins 102 um deep at the centre of the field and deeper towards positive x, or y.
    A level vessel of 20 um along that direction, its upper end 95 um deep, has lumen
    above the slab from the place on where the slab begins below 95 um, 0.233 mm before
    the centre: it has a weight from there on and none before. (Were the top of the
    slab read turned or mirrored against the A-scans, the weight would begin
    elsewhere, or nowhere; under flat surfaces that could not be seen.) The top is
    that of the A-scan over which the middle of a piece lies: the pieces of this vessel
    begin 3 um before the edge of an A-scan and have their middle in the next."""
    device = dataclasses.replace(small(), tail_by_calibre_um=37.5)
    along_x = towards == "x"
    tables = network(
        [
            vessel(
                (0.007, -0.005) if along_x else (0.005, 0.007),
                0.0 if along_x else 90.0,
                20.0,
                105.0,
            )
        ]
    )
    made = build_scene(
        *tables, from_layer_grid(sinking_grid(tables[2], towards, 30.0)), device
    )
    top_um = made.slabs["deep"].top_um
    assert top_um[50, 50] == pytest.approx(102.15 if along_x else 101.85, abs=1e-3)

    weights = tail_weights(made, "deep")

    assert isinstance(weights, np.ndarray)
    on_axis = weights[50] if along_x else weights[:, 50]
    begins_below = (top_um[50] if along_x else top_um[:, 50]) > 95.0
    # along x from column 27 on, along y in the rows up to 72
    assert np.flatnonzero(begins_below).tolist() == (
        list(range(27, 100)) if along_x else list(range(73))
    )
    # the lumen of a piece is drawn with round ends, which reach one A-scan further
    reached = ndimage.binary_dilation(begins_below, iterations=1)
    assert np.array_equal(on_axis > 0, reached)
    assert set(on_axis[on_axis > 0]) == {weights[50, 60] if along_x else weights[40, 50]}
    assert on_axis.max() == pytest.approx(weight_by_calibre(20.0), rel=1e-6)
    # and beside the vessel there is no weight
    beside = weights[:, 60] if along_x else weights[40]
    assert (beside > 0).sum() == 3


def test_the_weights_of_a_volume_whose_b_scans_are_displaced() -> None:
    """An A-scan of a displaced B-scan reads the weight at the place where it reads its
    cells: so many fine pixels along x, towards greater columns, and so many along y,
    towards lesser rows, of which four are one A-scan."""
    device = dataclasses.replace(small(), tail_by_calibre_um=37.5)
    crossed = network(
        [
            vessel((0.0, 0.2), 0.0, 20.0, 30.0, kind=ARTERY),
            vessel((0.1, 0.0), 90.0, 44.0, 60.0, kind=ARTERY),
        ]
    )
    made = build_scene(*crossed, FLAT, device)
    in_place = tail_weights(made, "deep")

    def moved(along_x: int, along_y: int) -> np.ndarray:
        shifts = np.zeros((100, 100, 2), dtype=np.int64)
        shifts[..., 0], shifts[..., 1] = along_x, along_y
        weights = tail_weights(made, "deep", shifts)
        assert isinstance(weights, np.ndarray)
        return weights

    assert np.array_equal(moved(0, 0), in_place)
    assert np.array_equal(tail_weights(made, "deep", None), in_place)
    # one A-scan to the right: every A-scan has the weight of its right neighbour
    assert np.array_equal(moved(4, 0)[:, :-1], in_place[:, 1:])
    assert np.array_equal(moved(-8, 0)[:, 2:], in_place[:, :-2])
    # one A-scan up: every A-scan has the weight of the neighbour above it
    assert np.array_equal(moved(0, 4)[1:], in_place[:-1])
    assert np.array_equal(moved(0, -12)[:-3], in_place[3:])
    assert np.array_equal(moved(8, 4)[1:, :-2], in_place[:-1, 2:])
    # by less than an A-scan: the widest lumen over the four fine pixels that it reads
    assert not np.array_equal(moved(2, 0), in_place)
    assert (moved(1, 0)[:, 59] >= in_place[:, 59]).all()
    # each A-scan by its own shift: the upper half of the picture alone
    halves = np.zeros((100, 100, 2), dtype=np.int32)
    halves[:50, :, 0] = 4
    of_halves = tail_weights(made, "deep", halves)
    assert isinstance(of_halves, np.ndarray)
    assert np.array_equal(of_halves[:50], moved(4, 0)[:50])
    assert np.array_equal(of_halves[50:], in_place[50:])
    # the fine grid reaches eight A-scans beyond the field: 32 fine pixels, and with
    # the pixel beside the centre of an A-scan 33 towards lesser columns and rows
    for along_x, along_y in ((33, 0), (-33, 0), (0, 33), (0, -33), (33, -33)):
        assert moved(along_x, along_y).shape == (100, 100)
    for along_x, along_y in ((34, 0), (-34, 0), (0, 34), (0, -34), (10**9, 0)):
        with pytest.raises(ValueError, match="beyond the fine grid .* 32 fine pixels"):
            moved(along_x, along_y)
    for no_shifts in (
        np.zeros((100, 100)),
        np.zeros((100, 100, 2)),
        np.zeros((99, 100, 2), int),
    ):
        with pytest.raises(ValueError, match=r"whole fine pixels .* \(100, 100, 2\); got"):
            tail_weights(made, "deep", no_shifts)
    # a preset with one weight has it wherever its A-scans read
    one_weight = tail_weights(build_scene(*crossed, FLAT, small()), "deep", halves)
    assert one_weight == UNDER_NOTICE["angiovue_3mm"]["tail_weight"]


# ----------------------------------------------------------------------------
# the grey ground in patches
# ----------------------------------------------------------------------------
# A grey ground with every number another one, whole where 0.12 of the tissue lies over lumen.
GROUND = Veil(level=0.2, patches_um=150.0, begins=0.3, reach_um=60.0, lumen=0.12, grain=0.7)


def half_a_field(centre: tuple[float, float] = (0.0, 0.0), more: float = 0.0) -> Tables:
    """Deep capillaries that run straight up and down, 40 to 70 um apart, in the tissue on the
    left of x = 0.02 mm and none on its right; and one superficial capillary across them.
    ``more`` is laid on top of the margin of the network, mm."""
    apart = np.cumsum(np.tile([0.04, 0.07, 0.05], 12))
    places = [float(x) for x in np.concatenate([[0.0], -apart]) if x > -0.95 - more]
    down = [vessel((x + 0.02, 0.0), 90.0, 12.0, 160.0, bed=3) for x in places]
    across = vessel((0.0, 0.1), 0.0, 8.0, 60.0)
    moved = [
        {**one, "point": (one["point"][0] - centre[0], one["point"][1] - centre[1])}
        for one in (*down, across)
    ]
    return network(moved, margin=0.4 + more, centre=centre)


def mean_about(values: np.ndarray, sigma_px: float, around: bool) -> np.ndarray:
    """The mean of a picture under a Gaussian that ends four sigmas from its middle, by the
    matrix of its weights along either axis: ``around`` goes on at the other end of a row, and
    otherwise the value at the edge is repeated."""
    count, reach = len(values), int(4.0 * sigma_px + 0.5)
    weights = np.zeros((count, count))
    for away in range(-reach, reach + 1):
        there = np.arange(count) + away
        there = there % count if around else np.clip(there, 0, count - 1)
        weights[np.arange(count), there] += math.exp(-0.5 * (away / sigma_px) ** 2)
    weights /= weights.sum(axis=1, keepdims=True)
    return weights @ values @ weights.T


def ground_by_hand(
    made: Scene, veil: Veil, along_x: np.ndarray, along_y: np.ndarray
) -> np.ndarray:
    """The grey ground of the deep slab without a grain, at the places that lie so many fine
    pixels to the right of the A-scans and so many above them: the level times how far the
    smooth number of the tissue there lies above the one from which a patch begins, times how
    far the share over lumen about the place lies above half of the one that makes it whole,
    read between the four A-scans about the place in proportion."""
    of_lumen = made.slabs["deep"].lumen.reshape(100, 4, 100, 4).mean(axis=(1, 3)) / 255.0
    about = mean_about(of_lumen, veil.reach_um / 10.0, around=False)
    whole = np.clip(2.0 * about / veil.lumen - 1.0, 0.0, 1.0)
    row, column = np.indices((100, 100)).astype(np.float64)
    row, column = np.clip(row - along_y / 4, 0, 99), np.clip(column + along_x / 4, 0, 99)
    up, left = np.minimum(row.astype(int), 98), np.minimum(column.astype(int), 98)
    down, right = row - up, column - left
    share = (
        whole[up, left] * (1 - down) * (1 - right)
        + whole[up, left + 1] * (1 - down) * right
        + whole[up + 1, left] * down * (1 - right)
        + whole[up + 1, left + 1] * down * right
    )
    (centre_x, centre_y), at = made.grid.centre_mm, -0.495 + 0.01 * np.arange(100)
    x = centre_x + at[None, :] + 0.0025 * along_x
    y = centre_y - at[:, None] + 0.0025 * along_y
    x, y = np.broadcast_arrays(x, y)
    v = smooth_number(made.meta["seed"], "veil", x, y, veil.patches_um)
    return veil.level * np.maximum(v - veil.begins, 0.0) / (1.0 - veil.begins) * share


def test_a_grey_ground_lies_in_patches_where_a_slab_holds_vessels() -> None:
    """The deep slab of a field whose left half has deep capillaries: at every A-scan the
    grey is that of the rule, worked out place by place. It is up to the level in the patches
    of the left half, none between them, and none on the right farther from the vessels than
    the rule reads. The slab that holds one vessel has none, and a preset without the form
    has none in any slab."""
    made = build_scene(*half_a_field(), FLAT, dataclasses.replace(small(), veil=GROUND))
    ground = grey_in_patches(made, "deep")
    nowhere = np.zeros((100, 100), dtype=int)
    by_hand = ground_by_hand(made, GROUND, nowhere, nowhere)

    np.testing.assert_allclose(ground, by_hand, atol=1e-12)
    left, right = ground[:, :45], ground[:, 60:]
    assert 0.1 < left.max() <= 0.2 and 0.1 < (left == 0.0).mean() < 0.6
    assert not right.any() and (right.shape, left.shape) == ((100, 40), (100, 45))
    assert not grey_in_patches(made, "superficial").any()
    plain = build_scene(*half_a_field(), FLAT, small())
    assert np.array_equal(grey_in_patches(plain, "deep"), np.zeros((100, 100)))


def test_a_grey_ground_is_read_where_the_a_scans_of_a_volume_read() -> None:
    """An A-scan with the shift (sx, sy) has the grey of the place sx fine pixels to its right
    and sy above it: the patches of the tissue there, and the share of the vessels between
    the A-scans about it in proportion. By whole A-scans it is the grey of the neighbour."""
    made = build_scene(*half_a_field(), FLAT, dataclasses.replace(small(), veil=GROUND))
    shifts = np.random.default_rng(4).integers(-9, 10, (100, 100, 2))
    moved = grey_in_patches(made, "deep", shifts)
    by_hand = ground_by_hand(made, GROUND, shifts[..., 0], shifts[..., 1])
    np.testing.assert_allclose(moved, by_hand, atol=1e-12)

    still = grey_in_patches(made, "deep")
    shifts[...] = (8, 4)
    by_two_and_one = grey_in_patches(made, "deep", shifts)
    np.testing.assert_allclose(by_two_and_one[1:, :-2], still[:-1, 2:], atol=1e-12)
    assert np.abs(by_two_and_one - still).max() > 0.02


def test_the_patches_of_a_grey_ground_belong_to_the_tissue() -> None:
    """Two fields of an eye whose middles lie 0.1 and 0.05 mm apart have one grey where both
    see the vessels about a place whole, and another eye has patches in other places."""
    device = dataclasses.replace(small(), veil=GROUND)
    first = build_scene(*half_a_field(), FLAT, device)
    second = build_scene(*half_a_field((0.1, -0.05), more=0.1), FLAT, device)
    of_first, of_second = (grey_in_patches(made, "deep") for made in (first, second))
    # ten columns to the right and five rows down, away from the edges as far as is read
    inside = np.s_[30:70, 40:60]
    np.testing.assert_allclose(of_second[25:65, 30:50], of_first[inside], atol=1e-9)
    assert of_first[inside].max() > 0.05

    nodes, segments, meta = half_a_field()
    other = build_scene(nodes, segments, {**meta, "seed": 8}, FLAT, device)
    of_other = grey_in_patches(other, "deep")
    both = (of_first[:, :40] > 0) & (of_other[:, :40] > 0)
    assert 0.02 < both.mean() < 0.8 and np.abs(of_other - of_first).max() > 0.1


def test_a_reach_that_no_filter_has_and_what_is_no_slab_are_refused() -> None:
    """The reach is a filter over the A-scans, of 256 at the most: a preset that asks for more
    is refused where the grey is made, by the name of the number."""
    dense = {"a_scans": 200, "b_scans": 200, "export_pixels": 200}
    for reach_um, taken in ((1280.0, True), (1281.0, False)):
        device = dataclasses.replace(
            small(**dense), veil=dataclasses.replace(GROUND, reach_um=reach_um)
        )
        made = build_scene(*half_a_field(), FLAT, device)
        if taken:
            assert grey_in_patches(made, "deep").shape == (200, 200)
            continue
        with pytest.raises(ValueError, match=r"\(veil\.reach_um\) is 256\.2 A-scans"):
            grey_in_patches(made, "deep")
    with pytest.raises(ValueError, match="no slab"):
        grey_in_patches(made, "choroid")


def test_the_grain_of_a_grey_ground_is_that_of_the_scan() -> None:
    """The grain of a scan is 1 and the ``grain`` of the preset times standard normal numbers
    of a stream of its own, which are alike over some 0.6 A-scans, and nowhere below 0: worked
    out from the numbers of the generator of the seed. Every scan has another, whatever the
    eye; with a ``grain`` of 0 it is 1 everywhere."""
    nodes, segments, meta = half_a_field()
    device = dataclasses.replace(small(), veil=GROUND)
    made = build_scene(nodes, segments, meta, FLAT, device)
    drawn = np.random.default_rng(np.random.SeedSequence([5, 7014])).standard_normal(
        (100, 100)
    )
    field = mean_about(drawn, 0.6, around=True)
    by_hand = np.maximum(1.0 + 0.7 * field / field.std(), 0.0)
    grain = grain_of_scan(made, 5)
    np.testing.assert_allclose(grain, by_hand, atol=1e-10)
    # nothing is taken off the numbers, but those below 0 are held there
    held = NormalDist().cdf(-1.0 / 0.7)
    assert (grain == 0.0).mean() == pytest.approx(held, abs=0.02)
    assert np.corrcoef(grain[:, 1:].ravel(), grain[:, :-1].ravel())[0, 1] > 0.35

    assert np.abs(np.corrcoef(grain.ravel(), grain_of_scan(made, 6).ravel())[0, 1]) < 0.05
    other_eye = build_scene(nodes, segments, {**meta, "seed": 8}, FLAT, device)
    assert np.array_equal(grain_of_scan(other_eye, 5), grain)
    smooth = dataclasses.replace(device, veil=dataclasses.replace(GROUND, grain=0.0))
    of_none = grain_of_scan(build_scene(nodes, segments, meta, FLAT, smooth), 5)
    assert np.array_equal(of_none, np.ones((100, 100)))


# ----------------------------------------------------------------------------
# composition and removal
# ----------------------------------------------------------------------------
def test_the_three_cases_of_the_composition_number_by_number() -> None:
    """Flow F, tail T and noise N at ten places, with a flow gain of 1.25, a residue of
    one half and a unit V of 2, so that flow counts as removed from 0.4.

    A slab from the inner surface shows the larger of 1.25 F and N. A slab below shows
    the largest of 1.25 F, T and N. Where the device removes projections, F is kept
    where it is above T / 2, and the slab shows the largest of 1.25 x kept, T / 2 and
    N."""
    flow = np.array([1.0, 0.0, 0.5, 0.3, 0.6, 0.9, 0.5, 0.0, 0.5, 0.45])
    tail = np.array([0.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.0, 1.2, 0.8])
    noise = np.array([0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.7, 0.0, 0.6, 0.6])
    removing = SlabRule(
        top=("IPL_INL", -9.0), bottom=("OPL_ONL", 9.0), removal=True, gain=1.25
    )
    keeping = dataclasses.replace(removing, removal=False)
    yes, no = True, False

    from_inner_surface = composed(flow, None, noise, removing, 0.5, 2.0)
    below = composed(flow, tail, noise, keeping, 0.5, 2.0)
    removed = composed(flow, tail, noise, removing, 0.5, 2.0)

    in_situ = [1.25, 0.0, 0.625, 0.375, 0.75, 1.125, 0.625, 0.0, 0.625, 0.5625]
    assert from_inner_surface.linear.tolist() == [
        1.25, 0.1, 0.625, 0.375, 0.75, 1.125, 0.7, 0.0, 0.625, 0.6
    ]  # fmt: skip
    assert np.array_equal(from_inner_surface.raw, from_inner_surface.linear)
    for mask in from_inner_surface[2:]:
        assert mask.dtype == np.bool_ and mask.shape == (10,) and not mask.any()
    # with the tail: the copy of a vessel above stands where it is above flow and noise
    before = [1.25, 1.0, 1.0, 1.0, 1.0, 1.125, 1.0, 0.0, 1.2, 0.8]
    replica = [no, yes, yes, yes, yes, no, yes, no, yes, yes]
    assert below.linear.tolist() == before and below.raw.tolist() == before
    assert below.replica.tolist() == replica and below.replica_left.tolist() == replica
    assert not below.removed_flow.any()
    # with the removal: flow is kept at the places 0, 4, 5 and 9 and at none where it is
    # at or below half the tail; what is left of a tail stands where it is above kept
    # flow and noise; and flow counts as removed where it was above 0.4 and, with its
    # gain, above the noise: at place 8 it is 0.625 with the gain over a noise of 0.6
    kept = [1.25, 0.0, 0.0, 0.0, 0.75, 1.125, 0.0, 0.0, 0.0, 0.5625]
    assert removed.linear.tolist() == [1.25, 0.5, 0.5, 0.5, 0.75, 1.125, 0.7, 0.0, 0.6, 0.6]
    assert removed.linear.tolist() == [
        max(of_kept, 0.5 * of_tail, of_noise)
        for of_kept, of_tail, of_noise in zip(kept, tail.tolist(), noise.tolist())
    ]
    assert removed.raw.tolist() == before and removed.replica.tolist() == replica
    assert removed.replica_left.tolist() == [no, yes, yes, yes, no, no, no, no, no, no]
    assert removed.removed_flow.tolist() == [no, no, yes, no, no, no, no, no, yes, no]
    assert [of_flow > 0.5 * of_tail for of_flow, of_tail in zip(flow, tail)] == [
        value > 0 for value in kept
    ]
    assert in_situ == (1.25 * flow).tolist()
    # the five arrays of a composition are each their own, and none is an argument
    for made in (from_inner_surface, below, removed):
        assert isinstance(made, Composition) and len(made) == 5
        arrays = [*made, flow, tail, noise]
        for one in range(len(arrays)):
            for other in range(one + 1, len(arrays)):
                assert not np.shares_memory(arrays[one], arrays[other])
    # the unit of a scan moves the level from which flow counts as removed and nothing
    # else; the residue 0 removes every tail and no flow; the residue 1 leaves it whole
    lower = composed(flow, tail, noise, removing, 0.5, 1.0)
    assert np.array_equal(lower.linear, removed.linear)
    assert lower.removed_flow.tolist() == [no, no, yes, yes, no, no, no, no, yes, no]
    without = composed(flow, tail, noise, removing, 0.0, 2.0)
    assert without.linear.tolist() == np.maximum(1.25 * flow, noise).tolist()
    assert not without.replica_left.any() and not without.removed_flow.any()
    assert without.replica.tolist() == replica
    whole = composed(flow, tail, noise, removing, 1.0, 2.0)
    assert whole.replica_left.tolist() == [no, yes, yes, yes, yes, yes, yes, no, yes, yes]


def test_what_a_slab_loses_to_the_removal_number_by_number() -> None:
    """A, what a scan shows of the vessels above a slab, at eight places, with a unit V of
    2: with a loss of one half the slab loses 0.5 x min(A / 2, 1) of its flow F, nothing
    where A is 0 and one half from the unit on. F is then kept where what is left of it is
    above half the tail T, with a flow gain of 1.25; the slab shows the largest of 1.25 x
    kept, T / 2 and its noise N, of which nothing is lost, as of the tail. The slab
    before the removal and the mask of its copies are those of the slab that loses
    nothing. Flow that was above 0.4 and, with its gain, above the noise before the
    removal and of which nothing is kept is marked as removed; flow that lost a share and
    is shown is not. Where the device removes nothing, and in a slab without a tail, the
    share is not read."""
    above = np.array([0.0, 1.0, 2.0, 3.0, 2.0, 1.0, 2.0, 0.5])
    flow = np.array([1.0, 1.0, 1.0, 1.0, 0.0, 0.0, 0.3, 2.0])
    tail = np.array([0.0, 0.5, 1.0, 0.5, 0.0, 1.0, 0.8, 0.0])
    noise = np.array([0.1, 0.25, 0.25, 1.5, 0.5, 0.5, 0.1, 0.0])
    removing = SlabRule(
        top=("IPL_INL", -9.0), bottom=("OPL_ONL", 9.0), removal=True, gain=1.25
    )
    keeping = dataclasses.replace(removing, removal=False)
    yes, no = True, False

    lost = lost_to_removal(above, 0.5, 2.0)
    assert lost.tolist() == [0.0, 0.25, 0.5, 0.5, 0.5, 0.25, 0.5, 0.125]
    assert lost_to_removal(above, 1.0, 2.0).tolist() == [0, 0.5, 1, 1, 1, 0.5, 1, 0.25]
    assert not lost_to_removal(above, 0.0, 2.0).any()
    assert above.tolist() == [0.0, 1.0, 2.0, 3.0, 2.0, 1.0, 2.0, 0.5]

    made = composed(flow, tail, noise, removing, 0.5, 2.0, lost)
    whole = composed(flow, tail, noise, removing, 0.5, 2.0)
    # what is left of the flow is 1, 0.75, 0.5, 0.5, 0, 0, 0.15 and 1.75, and it is kept
    # at the places 0, 1, 3 and 7: at place 2 it is no more than half the tail
    kept = [1.25, 0.9375, 0.0, 0.625, 0.0, 0.0, 0.0, 2.1875]
    assert made.linear.tolist() == [1.25, 0.9375, 0.5, 1.5, 0.5, 0.5, 0.4, 2.1875]
    assert made.linear.tolist() == [
        max(numbers) for numbers in zip(kept, (0.5 * tail).tolist(), noise.tolist())
    ]
    assert whole.linear.tolist() == [1.25, 1.25, 1.25, 1.5, 0.5, 0.5, 0.4, 2.5]
    # before the removal nothing is lost
    assert np.array_equal(made.raw, whole.raw) and np.array_equal(made.replica, whole.replica)
    assert made.raw.tolist() == [1.25, 1.25, 1.25, 1.5, 0.5, 1.0, 0.8, 2.5]
    assert made.replica.tolist() == [no, no, no, no, no, yes, yes, no]
    # what is left of a copy stands over less: at place 2 over a flow that hid it
    assert made.replica_left.tolist() == [no, no, yes, no, no, no, yes, no]
    assert whole.replica_left.tolist() == [no, no, no, no, no, no, yes, no]
    # the flow of place 2 is taken whole; that of the places 1, 3 and 7 lost a share, and
    # that of place 6 was no flow of 0.4
    assert made.removed_flow.tolist() == [no, no, yes, no, no, no, no, no]
    assert not whole.removed_flow.any()
    # a loss of 1 leaves nothing of the flow under one V, and it counts as removed
    nothing_left = composed(flow, tail, noise, removing, 0.5, 2.0, np.ones(8))
    assert nothing_left.linear.tolist() == np.maximum(0.5 * tail, noise).tolist()
    assert nothing_left.removed_flow.tolist() == [yes, yes, yes, no, no, no, no, yes]
    # nothing is lost where nothing is removed
    for of_tail, rule in ((None, removing), (None, keeping), (tail, keeping)):
        for one, other in zip(
            composed(flow, of_tail, noise, rule, 0.5, 2.0, lost),
            composed(flow, of_tail, noise, rule, 0.5, 2.0),
        ):
            assert np.array_equal(one, other)
    # the arrays are each their own, and no argument is changed
    arrays = [*made, flow, tail, noise, lost]
    for one in range(len(arrays)):
        for other in range(one + 1, len(arrays)):
            assert not np.shares_memory(arrays[one], arrays[other])
    assert flow.tolist() == [1.0, 1.0, 1.0, 1.0, 0.0, 0.0, 0.3, 2.0]
    assert noise.tolist() == [0.1, 0.25, 0.25, 1.5, 0.5, 0.5, 0.1, 0.0]


def test_what_the_removal_takes_and_leaves_goes_in_proportion_number_by_number() -> None:
    """A at eight places, with a unit V of 2. A slab loses its loss times min(A / 2, 1),
    never more than the loss, which stands from the unit on, and nothing where A is 0. It
    has the grey, in units of V, times A / 2, which is held at nothing: where a vessel above
    is brighter than the unit its copy is so as well. Neither is a share of the unit: a scan
    with another unit has the same of both under its own plateau. On numbers of every size
    they are these products bit for bit, and a number that is too small for the machine is
    nothing, and no error where numpy raises on it."""
    above = np.array([0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 2.0, 0.5])
    lost = [0.0, 0.125, 0.25, 0.375, 0.5, 0.5, 0.5, 0.125]
    grey = [0.0, 0.0625, 0.125, 0.1875, 0.25, 0.375, 0.25, 0.0625]
    assert lost_to_removal(above, 0.5, 2.0).tolist() == lost
    assert grey_of_removal(above, 0.25, 2.0).tolist() == grey
    assert lost_to_removal(2.0 * above, 0.5, 4.0).tolist() == lost
    assert grey_of_removal(2.0 * above, 0.25, 4.0).tolist() == grey
    assert not grey_of_removal(above, 0.0, 2.0).any()
    assert above.tolist() == [0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 2.0, 0.5]

    of_every_size = np.random.default_rng(5).gamma(0.4, 1.3, size=(200, 200))
    over_the_unit = of_every_size / 1.7
    assert np.array_equal(
        lost_to_removal(of_every_size, 0.37, 1.7), 0.37 * np.minimum(over_the_unit, 1.0)
    )
    assert np.array_equal(grey_of_removal(of_every_size, 0.37, 1.7), 0.37 * over_the_unit)
    for made in (lost_to_removal, grey_of_removal):
        assert made(np.array([1e-300]), 1e-30, 1.0).tolist() == [0.0]


def test_the_haze_about_the_vessels_above_number_by_number() -> None:
    """The haze is a level times the mean, under a Gaussian of the reach, of what a scan shows
    of the vessels above in units of V, held at 1: over an even half of a unit a level of 0.4
    gives 0.2, over three units 0.4; about one A-scan with a vessel it is the Gaussian of the
    reach about that. The value at the edge goes on beyond it. A level of 0 gives none, and a
    reach over more than 256 A-scans is refused by its name. No argument is changed."""
    for shown, level in ((1.0, 0.2), (6.0, 0.4)):
        haze = haze_of_removal(np.full((30, 40), shown), (0.4, 40.0), 2.0, 10.0)
        assert haze == pytest.approx(np.full((30, 40), level))
    one = np.zeros((41, 41))
    one[20, 20] = 7.0
    found = haze_of_removal(one, (0.5, 30.0), 3.5, 10.0)
    away = np.exp(-0.5 * (np.arange(-20, 21) / 3.0) ** 2) * (np.abs(np.arange(-20, 21)) <= 12)
    bell = away / away.sum()
    assert found == pytest.approx(0.5 * np.outer(bell, bell), rel=1e-12, abs=1e-300)
    assert found[0, 0] == 0.0 and one.sum() == 7.0 and found[20, 23] == found[23, 20] > 0.0
    assert not haze_of_removal(one, (0.0, 30.0), 3.5, 10.0).any()
    assert haze_of_removal(one, (0.0, 0.0), 3.5, 10.0).shape == one.shape
    with pytest.raises(ValueError, match=r"leaves \(removal_haze\) is 300 A-scans"):
        haze_of_removal(one, (1.0, 3000.0), 1.0, 10.0)


def test_by_what_the_noise_beside_flow_is_the_stronger_number_by_number() -> None:
    """The factor on what the removal leaves of a noise is 1 and a number times the mean of
    the slab's own flow about the place, in units of V: over an even flow of half a unit 1.75
    with the number 1.5; about one A-scan with a flow the Gaussian of the reach about it; 1
    where nothing flows; and 1 everywhere with the number 0. The value at the edge goes on
    beyond it. A reach over more than 256 A-scans is refused by its name."""
    even = np.full((30, 40), 1.0)
    assert rise_beside_flow(even, (1.5, 40.0), 2.0, 10.0) == pytest.approx(
        np.full((30, 40), 1.75)
    )
    one = np.zeros((41, 41))
    one[20, 20] = 3.0
    found = rise_beside_flow(one, (2.0, 30.0), 1.5, 10.0)
    away = np.exp(-0.5 * (np.arange(-20, 21) / 3.0) ** 2) * (np.abs(np.arange(-20, 21)) <= 12)
    bell = away / away.sum()
    assert found == pytest.approx(1.0 + 2.0 * 3.0 / 1.5 * np.outer(bell, bell), rel=1e-12)
    assert found[0, 0] == 1.0 and one.sum() == 3.0
    assert (rise_beside_flow(one, (0.0, 0.0), 1.5, 10.0) == 1.0).all()
    with pytest.raises(ValueError, match=r"own flow \(noise_beside_flow\) is 300 A-scans"):
        rise_beside_flow(one, (1.0, 3000.0), 1.0, 10.0)
    # a skew is of the normal family alone, whose tail is short enough for it
    with pytest.raises(ValueError, match="'skew' of a Noise is for the family 'normal'"):
        dataclasses.replace(PRESETS["triton_3mm"].noise[0], skew=0.2)
    # a skew that is next to nothing is none
    device = with_zones(small("plex_3mm"), skew=(1e-300, 1e-9))
    made, plain = (
        build_scene(*om.empty_field(1.0), FLAT, one) for one in (device, small("plex_3mm"))
    )
    fields = zone_fields(plain, 3)
    for slab in ("superficial", "deep"):
        found, expected = (
            static_noise(one, fields, slab, 1.0, 1.0, 1.0) for one in (made, plain)
        )
        assert found == pytest.approx(expected, rel=1e-6)


def test_a_removal_goes_by_the_mean_of_what_lies_above_over_its_reach() -> None:
    """What lies above a slab, as a removal with a reach goes by it, is at every place the
    mean under the Gaussian of the reach, worked out by the matrix of its weights: of a grain
    from A-scan to A-scan little is left, and an even vessel is what it was up to the edge.
    The reach is in um: over places a quarter as far apart a quarter of it does the same.
    Without a reach it is the map as it is, bit for bit. A reach over more than 256 places is
    refused by the name of its field, one over 256 is taken, and the map is not changed."""
    shown = np.random.default_rng(6).gamma(4.0, 0.25, size=(70, 70)).astype(np.float32)
    before = shown.copy()
    found = above_about(shown, 23.0, 10.0)
    by_hand = mean_about(shown.astype(np.float64), 2.3, around=False)
    np.testing.assert_allclose(found, by_hand, rtol=1e-10)
    assert found.std() < 0.2 * shown.std()
    assert np.array_equal(above_about(shown, 5.75, 2.5), found)
    even = above_about(np.full((30, 40), 1.5), 40.0, 10.0)
    np.testing.assert_allclose(even, np.full((30, 40), 1.5), rtol=1e-12)
    assert not above_about(np.zeros((30, 40)), 40.0, 10.0).any()

    as_it_is = above_about(shown, 0.0, 10.0)
    assert np.array_equal(as_it_is, before) and as_it_is.dtype == np.float32
    assert above_about(shown, 2560.0, 10.0).shape == (70, 70)
    with pytest.raises(ValueError, match=r"\(removal_reach_um\) is 256\.1 pixels"):
        above_about(shown, 2561.0, 10.0)
    assert np.array_equal(shown, before)


def test_by_its_power_a_small_vessel_takes_less_than_in_proportion_number_by_number() -> None:
    """A at six places, with a unit V of 2 and a loss of one half. With a power p a slab loses
    0.5 x min(A / 2, 1)^p: with 2 a vessel of half the brightness of a wide one takes a
    quarter of what that takes, with 0.5 it takes 0.71 of it, and with 1 one half, bit for bit
    what is lost without a power. Whatever the power, nothing is lost where A is 0, and the
    whole loss from the unit on. On numbers of every size it is the power by logarithms, and a
    power that is too small a number for the machine is nothing, and no error where numpy
    raises on it."""
    above = np.array([0.0, 0.5, 1.0, 1.5, 2.0, 3.0])
    by_two = [0.0, 0.03125, 0.125, 0.28125, 0.5, 0.5]
    by_a_half = [0.0, 0.25, 0.3535533906, 0.4330127019, 0.5, 0.5]
    assert lost_to_removal(above, 0.5, 2.0, 2.0).tolist() == by_two
    assert lost_to_removal(above, 0.5, 2.0, 0.5) == pytest.approx(by_a_half, rel=1e-9)
    assert lost_to_removal(above, 0.5, 2.0, 1.0).tolist() == [0, 0.125, 0.25, 0.375, 0.5, 0.5]
    assert lost_to_removal(2.0 * above, 0.5, 4.0, 2.0).tolist() == by_two
    assert lost_to_removal(above, 1.0, 2.0, 2.0).tolist() == [2.0 * one for one in by_two]
    assert not lost_to_removal(above, 0.0, 2.0, 2.0).any()
    assert above.tolist() == [0.0, 0.5, 1.0, 1.5, 2.0, 3.0]

    of_every_size = np.random.default_rng(5).gamma(0.4, 1.3, size=(200, 200))
    under = np.minimum(of_every_size / 1.7, 1.0)
    assert np.array_equal(lost_to_removal(of_every_size, 0.37, 1.7, 1.0), 0.37 * under)
    for power in (0.6, 2.5):
        by_logarithms = 0.37 * np.exp(power * np.log(under))
        found = lost_to_removal(of_every_size, 0.37, 1.7, power)
        np.testing.assert_allclose(found, by_logarithms, rtol=1e-12)
    assert lost_to_removal(np.array([1e-200]), 1.0, 1.0, 2.0).tolist() == [0.0]


def test_what_comes_back_of_a_loss_is_a_share_of_the_mean_flow_number_by_number() -> None:
    """Of a slab with an even flow of 0.8 that loses one half of it a quarter of the loss
    comes back, times the gain of 1.25: 0.125 everywhere. About a single A-scan with a flow it
    is the share, the gain, what is lost at the place itself and the mean of the flow about
    it, worked out by the matrix of its weights; so it has nothing of the pattern of the slab,
    and is nothing where nothing is lost. A share of 0 gives none, whatever its reach. A reach
    over more than 256 A-scans is refused by the name of its field, and no argument is
    changed."""
    flow, lost = np.full((30, 40), 0.8), np.full((30, 40), 0.5)
    even = back_from_removal(flow, lost, (0.25, 40.0), 1.25, 10.0)
    np.testing.assert_allclose(even, np.full((30, 40), 0.125), rtol=1e-12)

    one, lost = np.zeros((41, 41)), np.random.default_rng(8).random((41, 41))
    one[20, 20], lost[:, :15] = 3.0, 0.0
    found = back_from_removal(one, lost, (0.3, 30.0), 0.9, 10.0)
    by_hand = 0.3 * 0.9 * lost * mean_about(one, 3.0, around=False)
    np.testing.assert_allclose(found, by_hand, rtol=1e-12, atol=1e-300)
    assert not found[:, :15].any() and found[20, 23] > 0.0 and found[20, 20] < 0.02
    for reach_um in (0.0, 30.0):
        nothing = back_from_removal(one, lost, (0.0, reach_um), 0.9, 10.0)
        assert nothing.shape == (41, 41) and not nothing.any()
    assert back_from_removal(one, lost, (0.3, 2560.0), 0.9, 10.0).shape == (41, 41)
    with pytest.raises(ValueError, match=r"own flow \(removal_even\) is 256\.1 A-scans"):
        back_from_removal(one, lost, (0.3, 2561.0), 0.9, 10.0)
    assert one.sum() == 3.0 and not lost[:, :15].any() and lost[:, 15:].any()


def test_the_share_of_a_slab_by_its_own_flow_is_refused_by_the_field_that_asked() -> None:
    """The share of a slab by what it shows of its own flow is the mean of that about the
    place over a level in units of V, and 1 at the most: over an even flow of 0.5 one half
    with a level of 0.5 and a unit of 2, over a flow of 3 the whole; about a single A-scan the
    Gaussian of the reach, held at 1; 0 where nothing flows, and 1 everywhere with a level of
    0. Two forms ask for it, the grey and the noise of a removal: the numbers are the same for
    both, and a reach over more than 256 A-scans is refused by the name of the one that
    asked."""
    of_the_noise = "removal_noise_near"
    for flow, share in ((0.5, 0.5), (3.0, 1.0), (0.0, 0.0)):
        found = share_of_own_flow(np.full((30, 40), flow), (0.5, 40.0), 2.0, 10.0)
        np.testing.assert_allclose(found, np.full((30, 40), share), rtol=1e-12)
    one = np.zeros((41, 41))
    one[20, 20] = 9.0
    by_hand = np.minimum(mean_about(one, 3.0, around=False) / (0.05 * 1.5), 1.0)
    found = share_of_own_flow(one, (0.05, 30.0), 1.5, 10.0)
    np.testing.assert_allclose(found, by_hand, rtol=1e-12, atol=1e-300)
    assert found[20, 20] == 1.0 and 0.0 < found[20, 27] < 1.0 and found[0, 0] == 0.0
    assert np.array_equal(
        share_of_own_flow(one, (0.05, 30.0), 1.5, 10.0, of_the_noise), found
    )
    assert share_of_own_flow(one, (0.0, 0.0), 1.5, 10.0, of_the_noise).tolist() == (
        np.ones((41, 41)).tolist()
    )
    with pytest.raises(ValueError, match=r"own flow \(removal_near\) is 256\.1 A-scans"):
        share_of_own_flow(one, (0.05, 2561.0), 1.5, 10.0)
    with pytest.raises(
        ValueError, match=r"own flow \(removal_noise_near\) is 256\.1 A-scans"
    ):
        share_of_own_flow(one, (0.05, 2561.0), 1.5, 10.0, of_the_noise)
    assert share_of_own_flow(one, (0.05, 2560.0), 1.5, 10.0, of_the_noise).max() < 0.1


def test_the_removal_leaves_the_noise_alone_where_a_slab_shows_nothing_of_its_own() -> None:
    """The noise N of a slab at eight places under a brightness A, with a unit V of 2, one
    half of a V taken from it and its spread made half as large again. With the share s of a
    place it is N x (1 + 0.5 a) - a and not below 0, where a is min(A / 2, 1) x s. With a
    share of 1 it is what it is without one, and with 0 the noise itself, to the last bit. In
    a field whose left third alone shows vessels of its own, all of it under a wide vessel,
    the noise is less and rougher among them and what it was in the dark beside them."""
    above = np.array([0.0, 1.0, 2.0, 3.0, 2.0, 2.0, 2.0, 1.0])
    noise = np.array([1.0, 1.0, 1.0, 1.0, 0.2, 0.0, 0.5, 1.0])
    near = np.array([1.0, 1.0, 1.0, 0.5, 1.0, 1.0, 0.0, 0.5])
    by_the_share = noise_after_removal(noise, above, (0.5, 0.5), 2.0, near)
    assert by_the_share.tolist() == [1.0, 0.75, 0.5, 0.75, 0.0, 0.0, 0.5, 0.875]
    whole = noise_after_removal(noise, above, (0.5, 0.5), 2.0)
    assert whole.tolist() == [1.0, 0.75, 0.5, 0.5, 0.0, 0.0, 0.0, 0.75]
    assert np.array_equal(
        noise_after_removal(noise, above, (0.5, 0.5), 2.0, np.ones(8)), whole
    )
    for taken, share in (((0.5, 0.5), np.zeros(8)), ((0.0, 0.0), near)):
        assert np.array_equal(noise_after_removal(noise, above, taken, 2.0, share), noise)

    grain = np.random.default_rng(9).exponential(0.2, size=(60, 60))
    own = np.zeros((60, 60))
    own[:, :20] = 1.0
    share = share_of_own_flow(own, (0.2, 30.0), 1.0, 10.0, "removal_noise_near")
    found = noise_after_removal(grain, np.full((60, 60), 2.0), (0.1, 0.5), 1.0, share)
    # the mean of the flow is above its level up to the edge of the vessels, and nothing
    # farther from them than four times 30 um
    among = np.maximum(1.5 * grain[:, :20] - 0.1, 0.0)
    np.testing.assert_allclose(found[:, :20], among, rtol=1e-12, atol=1e-12)
    assert np.array_equal(found[:, 32:], grain[:, 32:])
    assert (found[:, :20] == 0.0).mean() > 0.2 and (grain > 0.0).all()


def test_the_gain_of_a_slab_is_a_factor_on_its_own_flow_and_on_nothing_else() -> None:
    """Without a tail and without noise a slab is its flow times its gain, to the last
    bit; the tail and the noise of a slab are the same under every gain, and so is the
    flow that the removal keeps."""
    numbers = np.random.default_rng(3)
    flow = numbers.gamma(2.0, 0.3, size=(40, 50)) * (numbers.random((40, 50)) < 0.6)
    tail = numbers.gamma(2.0, 0.3, size=(40, 50)) * (numbers.random((40, 50)) < 0.5)
    noise = numbers.exponential(0.1, size=(40, 50))
    nothing = np.zeros((40, 50))
    rule = SlabRule(top=("IPL_INL", -9.0), bottom=("OPL_ONL", 9.0), removal=True, gain=1.25)
    # the residue of a preset and the unit V of its pictures
    residue, unit = A3.removal_residue, UNIT_V[A3.name]

    for removal in (True, False):
        of_rule = dataclasses.replace(rule, removal=removal)
        for no_tail in (None, nothing):
            alone = composed(flow, no_tail, nothing, of_rule, residue, unit)
            assert np.array_equal(alone.linear, 1.25 * flow)
            assert np.array_equal(alone.raw, 1.25 * flow)
            assert not np.signbit(alone.linear).any()
            assert not (alone.replica.any() or alone.replica_left.any())
            assert not alone.removed_flow.any()
    once = composed(flow, tail, noise, rule, residue, unit)
    twice = composed(flow, tail, noise, dataclasses.replace(rule, gain=2.5), residue, unit)
    stands_out = flow > residue * tail
    assert 0.2 < stands_out.mean() < 0.8
    tail_or_noise = once.linear > 1.25 * np.where(stands_out, flow, 0.0)
    assert np.array_equal(
        once.linear[tail_or_noise], np.maximum(residue * tail, noise)[tail_or_noise]
    )
    of_flow = twice.linear > np.maximum(residue * tail, noise)
    assert np.array_equal(twice.linear[of_flow], 2.5 * flow[of_flow])
    assert (stands_out[of_flow]).all()
    # a gain of 0 leaves tail and noise
    without = composed(flow, tail, noise, dataclasses.replace(rule, gain=0.0), residue, unit)
    assert np.array_equal(without.linear, np.maximum(residue * tail, noise))
    assert np.array_equal(without.raw, np.maximum(tail, noise))


# ----------------------------------------------------------------------------
# tails and their removal in whole scans
# ----------------------------------------------------------------------------
def test_a_vessel_leaves_its_tail_in_the_empty_slab_under_it(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A vessel of 60 um and a capillary, each alone above a deep slab without a vessel,
    read on the signal in units of V before any gain. Under the wide vessel the deep
    slab reads the tail weight of the preset before the removal of projections, and the
    residue of that after it; the masks mark it. Under the capillary the copy is the
    tail weight times what the capillary reads in its own slab: the tail of a vessel is
    that share of a picture value which the vessel could have had, with a grain of its
    own."""
    removing = A3
    keeping = with_deep(A3, removal=False)
    tables = level_vessels(A3, [60.0, 6.5], [40.0, 55.0], [100, 200])
    scenes = [build_scene(*tables, FLAT, device) for device in (removing, keeping)]
    wide, capillary = (100, slice(20, -20)), (200, slice(20, -20))
    held = UNDER_NOTICE["angiovue_3mm"]
    assert A3.tail_weight == held["tail_weight"]
    assert A3.removal_residue == held["removal_residue"]

    read: dict[str, list[np.ndarray]] = {
        key: [] for key in ("raw", "left", "own", "copy", "of")
    }
    for seed in SEEDS:
        after, before = (
            acquire(made, seed, WITH_TAILS, ["superficial", "deep"]) for made in scenes
        )
        read["raw"].append(before.linear["deep"][wide])
        read["left"].append(after.linear["deep"][wide])
        read["own"].append(before.linear["superficial"][wide])
        read["copy"].append(before.linear["deep"][capillary])
        read["of"].append(before.linear["superficial"][capillary])
        # the deep slab has no flow of its own, and the removal leaves the residue
        assert not before.clean["deep"].any() and not after.clean["deep"].any()
        assert after.linear["deep"] == pytest.approx(
            A3.removal_residue * before.linear["deep"], rel=1e-5, abs=1e-9
        )
        # the picture before the removal is the picture of the device that removes
        # nothing, and where nothing is removed there is no such picture
        assert list(after.raw) == ["deep"] and list(before.raw) == []
        assert np.array_equal(after.raw["deep"], before.images["deep"])
        assert np.array_equal(after.images["superficial"], before.images["superficial"])
        for shot in (after, before):
            for mask in ("replica", "replica_left"):
                assert shot.record[mask]["deep"][wide].all()
                assert shot.record[mask]["deep"][capillary].all()
                assert not shot.record[mask]["deep"][140:160].any()
                assert not shot.record[mask]["superficial"].any()
            assert not shot.record["removed_flow"]["deep"].any()

    mean = {key: float(np.mean(values)) for key, values in read.items()}
    with capsys.disabled():
        print(
            f"\ntails, {len(SEEDS)} scans: under a vessel of 60 um {mean['raw']:.4f} V before "
            f"the removal and {mean['left']:.4f} V after it; the copy of a capillary "
            f"{mean['copy'] / mean['of']:.4f} of the capillary"
        )
    assert mean["own"] == pytest.approx(1.0, abs=0.02)
    assert mean["raw"] == pytest.approx(A3.tail_weight, rel=0.05)
    assert mean["left"] == pytest.approx(A3.removal_residue * A3.tail_weight, rel=0.05)
    assert mean["copy"] / mean["of"] == pytest.approx(A3.tail_weight, rel=0.05)
    assert 0.4 < mean["of"] < 0.5
    # the grain of a copy is not the grain of its vessel
    own, copy = np.concatenate(read["own"]), np.concatenate(read["raw"])
    assert abs(np.corrcoef(own, copy)[0, 1]) < 0.1
    assert copy.std() / copy.mean() == pytest.approx(own.std() / own.mean(), rel=0.15)
    # the tails setting of a scan is a factor on the copy
    half = dataclasses.replace(WITH_TAILS, tails=0.5)
    weaker = acquire(scenes[1], SEEDS[-1], half, ["deep"]).linear["deep"]
    assert weaker == pytest.approx(0.5 * before.linear["deep"], rel=1e-5, abs=1e-9)


def test_the_removal_keeps_the_flow_that_stands_out_from_the_tail_above_it(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A deep capillary right under a vessel of 20 um, which has fewer looks than an
    A-scan sees, so that the capillary is seen under it. Where the flow of the
    capillary is above the residue of the tail, it is kept; where it is below, the slab
    shows what is left of the tail, and the place is marked as flow that the removal
    took away. A capillary with nothing above it is kept whole.

    The flow of the deep slab is read from the scan without tails, and the tail from a
    preset whose deep slab has no flow gain and no removal: the two have a speckle each,
    which does not depend on the other."""
    device = with_deep(small(), gain=1.0)
    tail_alone = with_deep(small(), gain=0.0, removal=False)
    tables = level_vessels(
        device, [20.0, 6.5, 6.5], [40.0, 150.0, 150.0], [35, 35, 80], kind=CAPILLARY
    )
    made, of_tail = build_scene(*tables, FLAT, device), build_scene(*tables, FLAT, tail_alone)
    residue = device.removal_residue
    under, lone = (35, slice(20, -20)), (80, slice(20, -20))
    kept_under, removed_under = [], 0

    for strength in (1.0, 1.6):
        scan = dataclasses.replace(WITH_TAILS, tails=strength)
        for seed in (1, 2, 3, 4):
            shot = acquire(made, seed, scan, ["deep"])
            flow = acquire(made, seed, CORE, ["deep"]).linear["deep"].astype(np.float64)
            tail = acquire(of_tail, seed, scan, ["deep"]).linear["deep"].astype(np.float64)
            left = residue * tail
            # a picture holds 32-bit numbers: at a place where the flow and what is left
            # of the tail are that close, either may be the larger
            even = (np.abs(flow - left) <= 1e-5 * np.maximum(flow, left)) & (flow > 0)
            kept = flow > left
            record = shot.record
            assert shot.linear["deep"][~even] == pytest.approx(
                np.maximum(np.where(kept, flow, 0.0), left)[~even], rel=1e-5, abs=1e-7
            )
            removed = ~kept & (flow > 0.2)
            assert np.array_equal(record["removed_flow"]["deep"][~even], removed[~even])
            assert np.array_equal(
                record["replica"]["deep"][~even], ((tail > flow) & (tail > 0))[~even]
            )
            assert np.array_equal(
                record["replica_left"]["deep"][~even],
                ((left > np.where(kept, flow, 0.0)) & (tail > 0))[~even],
            )
            assert even.sum() < 5
            # the capillary under the vessel is seen, and so is the one beside it
            assert shot.clean["deep"][under].min() > 0.3
            assert shot.clean["deep"][lone].min() > 0.3
            assert flow[under].mean() == pytest.approx(flow[lone].mean(), rel=0.15)
            assert not record["removed_flow"]["deep"][70:90].any()
            assert np.array_equal(shot.linear["deep"][70:90], flow[70:90].astype(np.float32))
            if strength == 1.0:
                kept_under.append(float(kept[under].mean()))
            removed_under += int(record["removed_flow"]["deep"][under].sum())
            assert (
                record["removed_flow"]["deep"].sum()
                == record["removed_flow"]["deep"][30:41].sum()
            )

    with capsys.disabled():
        print(
            f"\na capillary under a vessel of 20 um: kept at {np.mean(kept_under):.3f} of "
            f"the A-scans on its axis; marked as removed at {removed_under} in 8 scans"
        )
    # most of the capillary stands out from the residue of the nominal tail, some of it
    # does not, and under a stronger tail much of it does not
    assert 0.85 < np.mean(kept_under) < 1.0
    assert removed_under > 60


def test_the_tail_of_a_vessel_by_its_calibre(capsys: pytest.CaptureFixture[str]) -> None:
    """With a weight that rises with the calibre over 37.5 um, the copy of a vessel in
    the empty deep slab under it is its weight times what the vessel reads in its own
    slab: 0.886 of the weight of the preset at 28.9 um, 1.042 at 37.5 um, 1.177 at 47
    um and 1.534 at 100 um, on either side of the 35 um at which the weight is that of
    the preset, and 0.262 of it under a capillary. The copy of a capillary is one
    A-scan wide where the capillary is wider, so the smoothing of a picture lowers it
    a little more than the capillary: it is read without the smoothing as well."""
    found = {}
    for smoothing in (A3.smooth_px, 0.0):
        made, _ = by_calibre(A3, smooth_px=smoothing)
        copy, own = np.zeros(5), np.zeros(5)
        for seed in SEEDS:
            shot = acquire(made, seed, WITH_TAILS, ["superficial", "deep"])
            copy += shot.linear["deep"][list(ROWS_OF_LUMENS), 20:-20].mean(axis=1)
            own += shot.linear["superficial"][list(ROWS_OF_LUMENS), 20:-20].mean(axis=1)
        found[smoothing] = copy / own

    expected = [weight_by_calibre(lumen) for lumen in LUMENS_UM]
    with capsys.disabled():
        print(
            "\nthe copy of a vessel over the vessel, by calibre "
            f"{LUMENS_UM} um: {np.round(found[A3.smooth_px], 4)} with the smoothing of the "
            f"preset, {np.round(found[0.0], 4)} without; the weights {np.round(expected, 4)}"
        )
    assert found[0.0] == pytest.approx(expected, rel=0.05)
    wide = [0, 1, 2, 4]
    assert found[A3.smooth_px][wide] == pytest.approx(np.array(expected)[wide], rel=0.05)
    assert found[A3.smooth_px][3] == pytest.approx(expected[3], rel=0.08)
    assert found[0.0][2] > 1.25 * found[0.0][0]
    assert found[0.0][4] > A3.tail_weight * 1.4


# ----------------------------------------------------------------------------
# the reflectance in whole scans
# ----------------------------------------------------------------------------
def test_flow_is_lost_where_the_reflectance_falls_to_the_level_of_the_mask() -> None:
    """A tilt of 1.2 decades towards the right, over capillaries all across the field:
    the picture is that of the level scan where the reflectance has fallen by less than
    half a decade, nothing where it has fallen by a decade, and a share between. The
    tails fall with the flow, and the noise-free signal stays what the scene gives."""
    device = dataclasses.replace(small(), smooth_px=0.0)
    rows = list(range(5, 100, 10))
    of_slab = {"deep": rows[:5], "superficial": rows[5:], "all": rows}
    tables = level_vessels(
        device, [6.5] * 5 + [30.0] * 5, [150.0] * 5 + [40.0] * 5, rows, kind=CAPILLARY
    )
    made = build_scene(*tables, FLAT, device)
    tilted = dataclasses.replace(WITH_TAILS, tilt=1.2)

    level, with_tilt = acquire(made, 3, WITH_TAILS), acquire(made, 3, tilted)

    log_r = with_tilt.record["reflectance_log10"].astype(np.float64)
    whole, lost = log_r >= -0.5, log_r <= -1.0
    assert whole[:, :41].all() and lost[:, 83:].all() and not (whole | lost)[:, 42:83].any()
    share = np.clip((log_r + 1.0) / 0.5, 0.0, 1.0)
    for slab in device.slabs:
        assert level.linear[slab][of_slab[slab]].min() > 0.05, slab
        assert with_tilt.linear[slab] == pytest.approx(
            share * level.linear[slab], rel=2e-5, abs=1e-7
        ), slab
        assert not with_tilt.linear[slab][lost].any()
        assert not with_tilt.images[slab][:, 83:].any()
        assert np.array_equal(with_tilt.linear[slab][:, :41], level.linear[slab][:, :41])
        assert np.array_equal(with_tilt.clean[slab], level.clean[slab])
    # the copies of the wide vessels in the deep slab are lost with them
    assert level.record["replica"]["deep"][55:, 83:].any()
    assert not with_tilt.record["replica"]["deep"][:, 83:].any()
    # a scan that is a decade weaker as a whole has no flow at all, and still its noise
    dark = acquire(made, 3, Acquisition(signal=-1.0, motion=0.0))
    for slab in device.slabs:
        fields = zone_fields(made, 3)
        floor = 0.55 * static_noise(made, fields, slab, 1.0, 1.0, 1.0)
        assert dark.linear[slab] == pytest.approx(floor, rel=1e-6, abs=1e-9)
        assert dark.clean[slab].max() > 0.3


def test_a_device_that_reads_a_difference_follows_the_reflectance_of_a_place() -> None:
    """A wide vessel across the field on a PLEX Elite, whose flow signal follows the
    reflectance, and on an AngioVue, whose signal is a ratio. A scan that is weaker as
    a whole by a fifth of a decade leaves the vessel as bright on both, within 1 %: the
    display of a device evens out the level of a scan. The shadow of a floater dims the
    vessel on the PLEX Elite by the reflectance that it takes, and on the AngioVue not
    before the reflectance has fallen by half a decade."""
    for name, coupling in (("plex_3mm", 1.0), ("angiovue_3mm", 0.0)):
        device = dataclasses.replace(small(name), smooth_px=0.0)
        assert device.flow_coupling == coupling
        tables = level_vessels(device, [60.0] * 5, [40.0] * 5, [10, 30, 50, 70, 90])
        made = build_scene(*tables, FLAT, device)
        axes = [10, 30, 50, 70, 90]

        nominal = acquire(made, 5, NOISY, ["superficial"]).linear["superficial"]
        weaker = acquire(made, 5, dataclasses.replace(NOISY, signal=-0.2), ["superficial"])
        shadowed = acquire(made, 5, dataclasses.replace(NOISY, floaters=2), ["superficial"])

        assert nominal[axes].mean() == pytest.approx(1.0, abs=0.05)
        of_weaker = weaker.linear["superficial"]
        assert of_weaker[axes].mean() == pytest.approx(nominal[axes].mean(), rel=0.01)
        assert np.array_equal(of_weaker[axes], nominal[axes])
        # between the vessels the picture is noise, which the weaker scan has less of
        assert of_weaker[20].mean() == pytest.approx(0.5672 * nominal[20].mean(), rel=1e-4)
        log_r = shadowed.record["reflectance_log10"].astype(np.float64)
        assert log_r.min() < -0.55 and np.array_equal(
            shadowed.record["reflectance_parts"]["floaters"],
            shadowed.record["reflectance_log10"],
        )
        ramp = np.clip((log_r + 1.0) / 0.5, 0.0, 1.0)
        dimmed = ramp * 10.0 ** (coupling * log_r)
        on_vessels = np.zeros((100, 100), dtype=bool)
        on_vessels[axes] = True
        on_vessels &= dimmed * nominal > 0.3
        assert on_vessels.sum() > 400
        of_shadowed = shadowed.linear["superficial"]
        assert of_shadowed[on_vessels] == pytest.approx(
            (dimmed * nominal)[on_vessels], rel=2e-5
        )
        in_shadow = on_vessels & (log_r < -0.1) & (log_r > -0.5)
        assert in_shadow.sum() > 50
        ratio = of_shadowed[in_shadow].mean() / nominal[in_shadow].mean()
        if coupling:
            assert ratio < 0.75
            assert of_shadowed[in_shadow] == pytest.approx(
                (10.0**log_r * nominal)[in_shadow], rel=2e-5
            )
        else:
            assert ratio == 1.0
        # no number of a record is too small to compute with
        for part in shadowed.record["reflectance_parts"].values():
            assert part.dtype == np.float32
            assert (np.abs(part[part != 0]) > 1e-31).all()


# ----------------------------------------------------------------------------
# what a seed fixes
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("name", ["angiovue_3mm", "plex_3mm"])
def test_a_fresh_process_gives_the_same_scan_with_noise_tails_and_shadows(name: str) -> None:
    """The fields of the noise, the speckle of the tails and the floaters of a scan are
    named by its seed and by nothing of the process that makes them: every array of a
    scan with static noise, tails by calibre, floaters, a tilt and a vignette, its
    pictures, its reflectance and its masks, is the same from a process of its own."""
    script = "\n".join(
        [
            "import json, sys",
            f"sys.path.insert(0, {str(Path(__file__).parent)!r})",
            "import numpy as np",
            "np.seterr(all='raise')",
            "np.random.seed(123)",
            "import octa_helpers",
            f"shot = octa_helpers.a_busy_shot({name!r})",
            "print(json.dumps(octa_helpers.digests(shot, record=True)))",
        ]
    )

    printed = subprocess.run(
        [sys.executable, "-c", script],
        check=True,
        capture_output=True,
        text=True,
        env=os.environ,
    ).stdout

    here = digests(a_busy_shot(name), record=True)
    assert len(here) >= 4 * 3 + 5 and json.loads(printed) == here
    assert digests(a_busy_shot(name), record=True) == here
    # the masks and the shadows are not empty
    nothing = digest(np.zeros((100, 100), dtype=bool))
    assert here["replica.deep"] != nothing and here["replica_left.deep"] != nothing
    assert here["replica.superficial"] == nothing
    assert here["reflectance.floaters"] != digest(np.zeros((100, 100), dtype=np.float32))


def test_the_tail_of_a_scan_is_a_second_projection_with_a_speckle_of_its_own() -> None:
    """The tail of a slab is made by the steps of the chain: the cells above the top of
    the slab that an A-scan sees, projected a second time with the normal numbers of
    the stream of the tails, each volume by itself, times the weight of the tail and
    the tails setting, merged and smoothed as the flow is. The deep slab of this preset
    has no flow gain and no removal, so that its picture is its tail."""
    device = with_deep(small(), gain=0.0, removal=False)
    tables = level_vessels(device, [44.0, 6.5, 20.0], [40.0, 55.0, 105.0], [20, 50, 80])
    made = build_scene(*tables, FLAT, device)
    scan = dataclasses.replace(WITH_TAILS, tails=0.8, speckle=1.1)
    speckle = device.speckle_cv * scan.speckle

    shot = acquire(made, 12, scan, ["deep"])

    copies, of_tail_stream, of_flow_stream = [], [], []
    for volume in range(device.volumes):
        sampled = cells_at_a_scans(made, device.beam_fwhm_um, volume)
        above = project(
            made, sampled, 12, volume, speckle, ["deep"], stream="tail", above=True
        )
        copies.append(device.tail_weight * scan.tails * above.flow["deep"])
        # above the deep slab of a flat retina lie the cells of the superficial slab
        upper = project(made, sampled, 12, volume, speckle, ["superficial"], stream="tail")
        for part in ("flow", "clean", "looks"):
            assert np.array_equal(
                getattr(above, part)["deep"], getattr(upper, part)["superficial"]
            ), part
        assert above.lumen["deep"] == upper.lumen["superficial"] > 0.0
        of_tail_stream.append(upper.flow["superficial"])
        own = project(made, sampled, 12, volume, speckle, ["superficial", "all"])
        of_flow_stream.append(own.flow["superficial"])
        # the looks that are seen are the same in both projections, the speckle is not
        assert np.array_equal(own.clean["superficial"], upper.clean["superficial"])
        # a slab from the inner surface has no cell above its top
        nothing = project(
            made,
            sampled,
            12,
            volume,
            speckle,
            ["superficial", "all"],
            stream="tail",
            above=True,
        )
        for slab in ("superficial", "all"):
            assert not nothing.flow[slab].any() and not nothing.clean[slab].any()
            assert nothing.lumen[slab] == nothing.unseen[slab] == 0.0
    expected = merged(copies, device.smooth_px) / shot.record["plateau_gain"]
    assert shot.linear["deep"] == pytest.approx(expected, rel=1e-6, abs=1e-9)
    # under the wide vessel and under the capillary the tail is theirs; of the vessel
    # whose lumen reaches from 95 to 115 um, across the top of the deep slab at 102 um,
    # it is what the cells above the slab hold
    for row in (20, 50, 80):
        assert shot.linear["deep"][row, 20:-20].min() > 0.02, row
    assert shot.linear["deep"][80].max() < shot.linear["deep"][20].max()
    on_the_wide = (20, slice(20, -20))
    for of_tail, of_flow in zip(of_tail_stream, of_flow_stream):
        assert abs(np.corrcoef(of_tail[on_the_wide], of_flow[on_the_wide])[0, 1]) < 0.35
        assert of_tail[on_the_wide].mean() == pytest.approx(
            of_flow[on_the_wide].mean(), rel=0.2
        )


# ----------------------------------------------------------------------------
# the bench: the background against the signal strength of a scan
# ----------------------------------------------------------------------------
def test_the_background_of_a_scan_against_its_signal_strength(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Gao et al. 2016 give the mean background of an avascular zone at six signal
    strengths, and its spread. The mean of the chain follows the line of that paper
    with its floor, because the gain of the noise is that line. The spread over the
    mean falls with the strength in the paper, from 0.59 to 0.31; in the chain it is
    the same at every strength, because the one gain is a factor on both: that number
    of the paper is not met, and nothing in the chain is built to meet it.

    A strength S is 800 times the logarithm of the reflectance and a constant: a scan
    of the strength S has the signal (S - 1067) / 800. The background is read on the
    superficial pictures of eight scans of a field without vessels, in a pit of 0.2 mm
    and outside it."""
    made = empty_with_a_pit(A3, 0.2, 0.6)
    mean_of, spread_of = om.BENCH["B6"], om.BENCH["B7"]
    strengths = ("767", "917", "992", "1067", "1142", "1217")

    levels = {}
    for strength in strengths:
        scan = Acquisition(signal=(float(strength) - 1067.0) / 800.0, motion=0.0)
        pictures = [
            acquire(made, seed, scan, ["superficial"]).linear["superficial"] for seed in SEEDS
        ]
        levels[strength] = om.background_levels(pictures, A3.field_mm)
    found = om.background_by_strength(levels)

    lines = []
    for where in ("zone", "outside"):
        relative, spread = found[f"{where}_mean_relative"], found[f"{where}_sd_over_mean"]
        lines.append(
            f"  {where}: mean over that at 1067 "
            + ", ".join(f"{strength} {relative[strength]:.3f}" for strength in strengths)
            + "; SD over mean "
            + ", ".join(f"{strength} {spread[strength]:.3f}" for strength in strengths)
        )
        for strength in mean_of.published:
            assert mean_of.near(relative[strength], strength), (where, strength)
        assert relative["767"] == pytest.approx(0.55, rel=1e-5)
        # one gain: the spread over the mean is one number
        assert max(spread.values()) == pytest.approx(min(spread.values()), rel=1e-5)
    with capsys.disabled():
        print(
            "\nbackground against signal strength (published: mean "
            f"{dict(mean_of.published)}, SD over mean {dict(spread_of.published)}):\n"
            + "\n".join(lines)
        )
    met = [
        spread_of.near(found[f"{where}_sd_over_mean"][strength], strength)
        for where in ("zone", "outside")
        for strength in spread_of.published
    ]
    assert not all(met[:3]) and not all(met[3:])
