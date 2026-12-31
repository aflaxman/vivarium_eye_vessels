"""The acquisition of the OCTA instrument: what is refused, what a seed fixes, the beam and
the overlap law, the flow response, the looks that an A-scan sees, speckle and
projection, merging, the forms of a preset, the tails of the vessels above a slab, the
motion of a scan, the display, the record of a shot, and the first check of the core.

The networks of these tests are those of the tests of the scene, which ``octa_helpers``
makes: straight level vessels in a field of 1 mm that a small pattern of 100 A-scans a
side takes, a little eye with two capillary beds, the synthetic network of the first
check, and the phantoms of the bench. What a step has to give is worked out a second
time with code of the tests' own, or read against a number that follows from the rule:
the error function for the share of a beam over a vessel, the expected largest of so
many looks, the variance of the travel of a beam.

Most scans of these tests have no motion. ``CORE`` is the scan with speckle and nothing
else, the scan of the core of the chain: beam, law, looks, speckle, projection and
display. ``QUIET`` is the scan that shows the noise-free signal, and ``NOISY`` the
nominal scan without motion: with static noise, with the tails of the vessels above a
slab and their removal. What the composition of a slab makes of flow, tail and noise is
tested by its functions in ``tests/test_octa_compose.py``; here are the tests of whole
scans.

What the movement of the eye leaves in a scan is drawn as a plan, which
``tests/test_octa_motion.py`` holds as arrays. Here are the tests of what a plan does to
a picture. Where a test has to know what moved, it puts plans of its own in the place of
those that are drawn (``scan_with``, ``plan_of``): B-scans that it displaces, raises,
dims or loses, and strips of the merged picture. ``MOVING`` is a scan with much motion
and a blink, whose plan is drawn as that of any scan.

A preset has forms: the law of a look, the rule by which a lumen has its looks, a
speckle that is correlated along depth. Every preset keeps the forms with which its
numbers were set, and one shot of each is held here by numbers and by the digests of
its pictures as it was before there was a form to choose; the other forms are tested on
presets that are made for the test.

Nothing is downloaded. The tests that read a network from outside the package look for
it in the cache directory and are skipped where it is absent.
"""

import dataclasses
import hashlib
import json
import math
import os
import subprocess
import sys
import tracemalloc
import warnings
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from octa_helpers import (
    A_SHARPNESS,
    ARTERY,
    CAPILLARY,
    CORE,
    FLAT,
    GREY_PATCHES,
    PATTERN,
    VEIN,
    Tables,
    a_shot_of_the_little_eye,
    arrays_of,
    cached,
    digests,
    fingerprint,
    forms_that_are_off,
    gate_network,
    little_eye,
    network,
    plan_of,
    scan_with,
    strip,
    vessel,
    with_drift,
    with_every_form,
    with_roles,
    with_tissue_between,
)
from octa_presets_noncommercial import FORMS
from octa_presets_noncommercial import NUMBERS as UNDER_NOTICE
from octa_presets_noncommercial import UNIT_V
from PIL import Image
from scipy import ndimage
from scipy.optimize import brentq
from scipy.special import erf, gamma, ndtr

from vivarium_eye_vessels.octa import acquire as chain
from vivarium_eye_vessels.octa import motion
from vivarium_eye_vessels.octa.acquire import (
    CELL_KEY,
    Shot,
    acquire,
    beam_sigmas_px,
    beam_um,
    cell_under_beam,
    cells_at_a_scans,
    check_scan,
    check_shot,
    ends_of_filter,
    exported,
    grey_levels,
    largest_look,
    looks_seen,
    merged,
    mostly_displaced,
    processed,
    project,
    speckle_normals,
    white_of_shot,
)
from vivarium_eye_vessels.octa.presets import (
    PRESETS,
    Display,
    Preset,
    SlabRule,
    forms_of,
    looks_gain,
    overlap_b,
    plateau_gain,
    preset,
)
from vivarium_eye_vessels.octa.randomise import (
    PARAMS,
    QUIET,
    STREAMS,
    Acquisition,
    draw,
)
from vivarium_eye_vessels.octa.scene import (
    FLAT_DEPTHS_UM,
    Scene,
    build_scene,
    legacy_network,
)
from vivarium_eye_vessels.octa.surfaces import flat
from vivarium_eye_vessels.vnv import octa_measures as om

MB = 2**20
# Full width at half maximum of a Gaussian over its sigma.
FWHM_PER_SIGMA = 2.3548
# The nominal scan without motion: static noise and tails at the strength of the preset,
# the median signal, no shadow. And the same without static noise: flow and tails alone.
NOISY = Acquisition(motion=0.0)
WITH_TAILS = Acquisition(background=0.0, motion=0.0)
# A scan without motion in which every other setting is away from its nominal value.
BUSY = Acquisition(
    signal=-0.12,
    display_gain=0.9,
    black_shift=0.01,
    speckle=1.2,
    background=1.3,
    defocus_um=6.0,
    tilt=0.2,
    tilt_angle=1.0,
    vignette=0.1,
    floaters=2,
    motion=0.0,
    tails=0.8,
    processing=0.5,
)
# The same with four times the motion of its device and a blink.
MOVING = dataclasses.replace(BUSY, motion=4.0, blinks=1)
# A Gaussian filter ends four sigmas from its centre: what the smoothing of a picture
# with a sigma of half a pixel spreads a changed line by, in pixels.
SMOOTHING_REACH = 2


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn. In a run of all tests that is so anyway; this file run
    alone is no other."""
    with np.errstate(all="raise"):
        yield


# ----------------------------------------------------------------------------
# presets, networks and readings of the tests
# ----------------------------------------------------------------------------
def small(name: str = "angiovue_3mm", **changes: Any) -> Preset:
    """A preset with the small pattern."""
    return preset(name, **{**PATTERN, **changes})


def shown(device: Preset, **changes: Any) -> Preset:
    """A preset with other numbers in its display."""
    return dataclasses.replace(device, display=dataclasses.replace(device.display, **changes))


def level_vessels(
    device: Preset,
    lumens_um: Sequence[float],
    depths_um: Sequence[float],
    rows: Sequence[int],
    kind: int = ARTERY,
    speeds: Sequence[float] | None = None,
) -> Tables:
    """Straight level vessels along x, each with its axis on the centres of the A-scans
    of a row of the picture of a preset about the origin."""
    pitch_mm = device.field_mm / device.a_scans
    vessels = []
    for number, (lumen, depth, row) in enumerate(
        zip(lumens_um, depths_um, rows, strict=True)
    ):
        y = device.field_mm / 2 - (row + 0.5) * pitch_mm
        speed = math.nan if speeds is None else speeds[number]
        vessels.append(vessel((0.0, y), 0.0, lumen, depth, kind=kind, speed=speed))
    return network(vessels, side=device.field_mm)


def assert_same_shot(one: Shot, other: Shot) -> None:
    """Two shots hold the same arrays, and the same numbers in their records."""
    assert digests(one) == digests(other)
    for key in (
        "preset",
        "seed",
        "acquisition",
        "beam_um",
        "plateau_gain",
        "white",
        "counts",
    ):
        assert one.record[key] == other.record[key], key


def assert_greys_alike(found: np.ndarray, expected: np.ndarray, levels: int = 256) -> None:
    """Two pictures of grey levels are the same, but for the few pixels whose value lies
    on the border of two levels and falls to either side with the last digit of a 32-bit
    number: those are a level apart."""
    step = 1 if levels == 256 else math.ceil(255.0 / (levels - 1))
    apart = np.abs(found.astype(int) - expected.astype(int))
    assert apart.max() <= step and (apart > 0).mean() < 0.002


def um_from_lumen(made: Scene) -> np.ndarray:
    """At every A-scan of the field of a scene the distance to the nearest fine pixel
    that holds lumen in some cell, um, to within a fine pixel."""
    lumen = np.zeros(made.grid.shape, dtype=bool)
    for k in made.grid.k_top + np.flatnonzero(made.occupied):
        lumen |= made.cell(int(k)).cover > 0
    away_px = ndimage.distance_transform_edt(~lumen)
    return made.grid.at_a_scans(away_px) * made.grid.fine_um


def variance_across(profile: np.ndarray, places_um: np.ndarray) -> float:
    """The variance of the place under a profile, um2."""
    weight = profile / profile.sum()
    mean = float((weight * places_um).sum())
    return float((weight * (places_um - mean) ** 2).sum())


def touched(shot: Shot) -> np.ndarray:
    """The A-scans of a shot at which the record says that its motion acted: one that
    read beside its own place in some volume, lies on a bright or on a dark line, or
    in the band of a blink."""
    record = shot.record
    return (
        (record["displacement_um"] > 0)
        | (record["rise"] > 0)
        | (record["line_gain"] != 1)
        | record["blink"]
    )


@pytest.fixture(scope="module")
def eye() -> Tables:
    return little_eye()


@pytest.fixture(scope="module")
def scene_of_eye(eye: Tables) -> Scene:
    """The little eye under flat surfaces, for the small pattern of an AngioVue: two
    volumes, and pieces that are weighted by their flow."""
    return build_scene(*eye, FLAT, small())


@pytest.fixture(scope="module")
def few() -> Tables:
    """Three vessels in a field of 1 mm that is otherwise empty: a capillary, an artery
    across it and a vein."""
    return network(
        [
            vessel((0.0, -0.31), 4.0, 6.5, 52.0),
            vessel((0.22, 0.0), 80.0, 30.0, 60.0, kind=ARTERY),
            vessel((0.0, 0.33), -3.0, 44.0, 150.0, kind=VEIN),
        ]
    )


@pytest.fixture(scope="module")
def scene_of_few(few: Tables) -> Scene:
    return build_scene(*few, FLAT, small())


# ----------------------------------------------------------------------------
# what is refused
# ----------------------------------------------------------------------------
def test_a_scan_that_the_chain_takes_gives_the_pictures_of_every_slab(
    scene_of_eye: Scene,
) -> None:
    """The baseline of the cases below."""
    shot = acquire(scene_of_eye, 7, CORE)

    assert (
        list(shot.images)
        == list(shot.linear)
        == list(shot.clean)
        == list(PRESETS["angiovue_3mm"].slabs)
    )
    for slab, picture in shot.images.items():
        assert picture.dtype == np.uint8 and picture.shape == (100, 100)
        assert shot.linear[slab].dtype == shot.clean[slab].dtype == np.float32
        assert picture.max() > 150 and picture.min() == 0
    assert (
        repr(shot)
        == "Shot(preset='angiovue_3mm', seed=7, slabs=['superficial', 'deep', 'all'])"
    )
    # a shot cannot be given other parts
    with pytest.raises(dataclasses.FrozenInstanceError):
        shot.images = {}  # type: ignore[misc]


@pytest.mark.parametrize("seed", [-1, 1.5, 3.0, "3", True, None])
def test_what_is_no_seed_is_refused(scene_of_eye: Scene, seed: Any) -> None:
    with pytest.raises(ValueError, match="A seed is a whole number from 0 up"):
        acquire(scene_of_eye, seed, CORE)


def test_a_long_seed_is_a_seed_of_its_own(scene_of_eye: Scene) -> None:
    short = acquire(scene_of_eye, 5, CORE, ["superficial"])
    long = acquire(scene_of_eye, 2**64 + 5, CORE, ["superficial"])
    numpy_whole = acquire(scene_of_eye, np.int64(5), CORE, ["superficial"])

    assert long.record["seed"] == 2**64 + 5
    # the two have the vessels in common and nothing of their speckle
    assert np.array_equal(long.clean["superficial"], short.clean["superficial"])
    on_vessels = short.clean["superficial"] > 0.5
    differ = long.images["superficial"] != short.images["superficial"]
    assert on_vessels.sum() > 1000 and differ[on_vessels].mean() > 0.9
    # and a whole number of numpy is the seed that it is
    assert_same_shot(numpy_whole, short)


def test_a_slab_that_the_preset_does_not_have_is_refused(scene_of_eye: Scene) -> None:
    with pytest.raises(
        ValueError,
        match=r"has no slab 'retina'\. Its slabs: \['superficial', 'deep', 'all'\]",
    ):
        acquire(scene_of_eye, 1, CORE, ["deep", "retina"])
    for no_list in ("deep", [], 7, [3]):
        with pytest.raises(ValueError, match="slab"):
            acquire(scene_of_eye, 1, CORE, no_list)  # type: ignore[arg-type]
    # a slab that is named twice is one slab, and the order is the order asked
    twice = acquire(scene_of_eye, 1, QUIET, ("deep", "superficial", "deep"))
    assert list(twice.images) == ["deep", "superficial"]


def test_what_is_no_scene_and_no_acquisition_is_refused(
    scene_of_eye: Scene, eye: Tables
) -> None:
    with pytest.raises(ValueError, match="scan of a Scene"):
        acquire(eye, 1, CORE)  # type: ignore[arg-type]
    for no_settings in ({"speckle": 0.0}, "quiet", 1.0):
        with pytest.raises(ValueError, match="settings of a scan are an Acquisition"):
            acquire(scene_of_eye, 1, no_settings)  # type: ignore[arg-type]
    # a setting that does not exist cannot be asked for
    with pytest.raises(TypeError):
        Acquisition(sparkle=0.0)  # type: ignore[call-arg]


def test_the_settings_of_a_scan_are_those_of_the_randomiser() -> None:
    """``Acquisition`` and ``QUIET`` can be taken from the module of the acquisition as
    from the randomiser: they are the same record and the same scan, not copies, so a
    scan that one module made is a scan to the other."""
    assert chain.Acquisition is Acquisition and chain.QUIET is QUIET


@pytest.mark.parametrize("setting, value", [("blinks", 2), ("motion", 5.0)])
def test_a_setting_of_the_motion_acts(
    scene_of_eye: Scene, setting: str, value: float
) -> None:
    """The two settings for which the chain was last without a step: each, changed
    alone in the nominal scan without motion, gives another picture, and the record of
    the shot says where. A blink takes B-scans of the first volume; the motion of a
    scan displaces B-scans of either volume and strips of the merged picture, and
    raises or dims a line. Where the record marks nothing, and the smoothing of the
    preset does not reach from where it marks something, every picture is that of the
    scan without."""
    still = acquire(scene_of_eye, 5, NOISY)

    shot = acquire(scene_of_eye, 5, dataclasses.replace(NOISY, **{setting: value}))

    record = shot.record
    assert record["acquisition"][setting] == value
    acted = touched(shot)
    assert 0.02 < acted.mean() < 0.9 and not touched(still).any()
    if setting == "blinks":
        assert np.array_equal(acted, record["blink"])
        assert [len(volume["blinks"]) for volume in record["volumes"]] == [2, 0]
        assert not any(volume["events"] for volume in record["volumes"])
    else:
        assert not record["blink"].any() and (record["displacement_um"] > 0).any()
        assert sum(len(volume["events"]) for volume in record["volumes"]) >= 2
    near = ndimage.maximum_filter(acted, size=2 * SMOOTHING_REACH + 1)
    for slab in shot.linear:
        changed = shot.linear[slab] != still.linear[slab]
        assert changed.any() and not changed[~near].any(), slab
        assert np.array_equal(shot.images[slab][~near], still.images[slab][~near]), slab


@pytest.mark.parametrize(
    "setting, value",
    [
        ("signal", -0.1),
        ("background", 1.4),
        ("tilt", 0.2),
        ("vignette", 0.15),
        ("floaters", 2),
        ("tails", 0.6),
    ],
)
def test_a_setting_of_the_reflectance_the_noise_or_the_tails_acts(
    scene_of_eye: Scene, setting: str, value: float
) -> None:
    """The six settings for which the chain was once without a step: each, changed
    alone in the nominal scan without motion, gives another picture, and changes what
    it is a setting of. The tails setting moves the slab that has tails and no other.
    The other five move the static noise of every slab. On an AngioVue, whose flow
    signal is a ratio, they leave the flow as it is while the reflectance stays above
    the level from which a device loses its signal; of the five only the shadows of
    these floaters reach below it, and dim the flow as well."""
    nominal = acquire(scene_of_eye, 5, NOISY)
    scan = dataclasses.replace(NOISY, **{setting: value})

    shot = acquire(scene_of_eye, 5, scan)

    assert shot.record["acquisition"][setting] == value
    differs = {
        slab: not np.array_equal(shot.linear[slab], nominal.linear[slab])
        for slab in shot.linear
    }
    assert differs == {"superficial": setting != "tails", "deep": True, "all": differs["all"]}
    assert differs["all"] == differs["superficial"]
    # the noise-free signal is that of the scene whatever the scan
    for slab in shot.clean:
        assert np.array_equal(shot.clean[slab], nominal.clean[slab])
    # without static noise a picture is flow and tails, which the reflectance moves
    # where it has fallen by more than half a decade and nowhere else
    without_noise = acquire(scene_of_eye, 5, dataclasses.replace(scan, background=0.0))
    of_nominal = acquire(scene_of_eye, 5, WITH_TAILS)
    flow_moved = {
        slab: not np.array_equal(without_noise.linear[slab], of_nominal.linear[slab])
        for slab in of_nominal.linear
    }
    below_the_ramp = shot.record["reflectance_log10"] < -0.5
    assert below_the_ramp.any() == (setting == "floaters")
    if setting == "tails":
        assert flow_moved == {"superficial": False, "deep": True, "all": False}
    else:
        assert set(flow_moved.values()) == {bool(below_the_ramp.any())}
        # a picture is dimmer in such a shadow and as far beside it as the smoothing of
        # the preset reaches, which is two pixels, and is brighter nowhere
        changed = without_noise.linear["all"] != of_nominal.linear["all"]
        near_a_shadow = ndimage.maximum_filter(below_the_ramp, size=5)
        assert not changed[~near_a_shadow].any()
        assert not below_the_ramp.any() or changed[below_the_ramp].mean() > 0.9
        assert (without_noise.linear["all"] <= of_nominal.linear["all"]).all()


def test_a_scan_without_settings_is_the_nominal_scan_of_the_device(
    scene_of_eye: Scene,
) -> None:
    """A call that gives no settings makes the nominal scan: the scan of
    ``Acquisition()``, which has the motion of the preset, its static noise and its
    tails, the median signal and no shadow. Under this seed the first volume has one
    event, a bright line on B-scan 50 and a displacement that is held for eight
    B-scans: that is all in which the picture is another than that of the nominal scan
    without motion. And a scan that the randomiser draws is taken as it is drawn."""
    nominal = acquire(scene_of_eye, 5)

    assert nominal.record["acquisition"] == dataclasses.asdict(Acquisition())
    assert nominal.record["acquisition"]["motion"] == 1.0
    assert_same_shot(nominal, acquire(scene_of_eye, 5, Acquisition()))
    events = [volume["events"] for volume in nominal.record["volumes"]]
    assert [len(of_volume) for of_volume in events] == [1, 0]
    assert (events[0][0]["line"], events[0][0]["kind"], events[0][0]["hold"]) == (
        50,
        "bright",
        8,
    )
    assert nominal.record["strips"] == []
    still = acquire(scene_of_eye, 5, NOISY)
    for slab in nominal.linear:
        differ = np.flatnonzero((nominal.linear[slab] != still.linear[slab]).any(axis=1))
        assert set(range(50, 58)) <= set(differ) <= set(range(48, 60)), slab
    for seed in range(4):
        drawn = draw(scene_of_eye.preset, seed, 1.0, "clinic")
        assert drawn.motion > 0 and drawn.background != 1.0 and drawn.tails != 1.0
        shot = acquire(scene_of_eye, seed, drawn, ["deep"])
        assert shot.record["acquisition"] == dataclasses.asdict(drawn)
        assert shot.images["deep"].any()


# The small pattern with twice as many A-scans a side, one every 5 um: there 256 of them are
# 1,280 um, which the records of a preset still take.
FINER = {"a_scans": 200, "b_scans": 200, "export_pixels": 200}
REFUSED_PRESETS: dict[str, tuple[dict[str, Any], dict[str, Any]]] = {
    "volumes": ({"volumes": 3}, {}),
    "overlap_b": ({"overlap_b": -0.1}, {}),
    "scan_duty": ({"scan_duty": -1.0}, {}),
    "flow_coupling": ({"flow_coupling": -1.0}, {}),
    "speckle_cv": ({"speckle_cv": -0.45}, {}),
    "speckle_corr": ({"speckle_corr": 1.0}, {}),
    "speckle_corr of a beam": ({"speckle_corr": 0.99995, "speckle_rule": "beam"}, {}),
    "speckle_depth_um": ({"speckle_depth_um": 2000.0}, {}),
    "looks_max": ({"looks_max": 0.0}, {}),
    "tail_weight": ({"tail_weight": -0.7}, {}),
    "removal_residue": ({"removal_residue": -0.5}, {}),
    "smooth_px": ({"smooth_px": -0.5}, {}),
    "smooth_across": ({"smooth_px": 52.0, "smooth_across": 5.0}, {}),
    "removal_reach_um": ({"removal_reach_um": 2570.0}, {}),
    "removal_noise_near": ({"removal_noise_near": (0.3, 2570.0)}, {}),
    "removal_even": ({"removal_even": (0.3, 2570.0)}, {}),
    "removal_wide": ({"removal_wide": (0.3, 2570.0)}, {}),
    "veil.reach_um": (
        {"veil": dataclasses.replace(GREY_PATCHES, reach_um=1290.0), **FINER},
        {},
    ),
    **{
        f"sharpness.{field}": (
            {"sharpness": dataclasses.replace(A_SHARPNESS, **{field: (0.3, 2570.0)})},
            {},
        )
        for field in ("slow_rows", "quick_rows", "places", "blur_um")
    },
    "display.gamma": ({}, {"gamma": 0.0}),
    "display.levels": ({}, {"levels": 1}),
    "display.white_percentile": ({}, {"white_percentile": 0.0}),
    "display.white_grey": ({}, {"white_grey": 0}),
    "display.jpeg_quality": ({}, {"jpeg_quality": 0}),
    "display.local_background": ({}, {"local_background": (0.3, -60.0)}),
    "display.background_wide": ({}, {"background_wide": (0.3, 2570.0)}),
    "display.row_offset_over_um": ({}, {"row_offset_over_um": 2570.0}),
    "display.row_offset_removal": ({}, {"row_offset_removal": -0.5}),
}


@pytest.mark.parametrize("field", list(REFUSED_PRESETS))
def test_a_preset_that_the_chain_cannot_compute_with_is_refused(
    few: Tables, field: str
) -> None:
    of_preset, of_display = REFUSED_PRESETS[field]
    made = build_scene(*few, FLAT, shown(small(**of_preset), **of_display))

    name, *_ = field.split(" ")
    with pytest.raises(ValueError, match=f"Field '{name}' of the preset 'angiovue_3mm' is"):
        acquire(made, 1, QUIET)


def noisy(device: Preset, zone: int, **changes: Any) -> Preset:
    """A preset with other numbers in one of its two noise zones."""
    zones = list(device.noise)
    zones[zone] = dataclasses.replace(zones[zone], **changes)
    return dataclasses.replace(device, noise=(zones[0], zones[1]))


@pytest.mark.parametrize("zone", [0, 1])
@pytest.mark.parametrize(
    "number", ["scale", "cells_min", "cells_per_um", "corr_fast_px", "corr_slow_px"]
)
def test_a_noise_zone_that_the_chain_cannot_compute_with_is_refused(
    few: Tables, zone: int, number: str
) -> None:
    """A scale, a number of cells or a correlation below 0 is refused by the place of
    the number in the preset, also in a scan that asks for no static noise."""
    made = build_scene(*few, FLAT, noisy(small(), zone, **{number: -0.5}))

    for scan in (QUIET, NOISY):
        with pytest.raises(
            ValueError,
            match=rf"Field 'noise\.{zone}\.{number}' of the preset 'angiovue_3mm' is -0\.5",
        ):
            acquire(made, 1, scan)


# Every number of a form that is the sigma of a Gaussian over a picture: the place of its
# field in a preset, which of the two numbers of the field it is where it holds a pair, and
# what 256 A-scans come to where one stands every 5 um: 1,280 um for a length in um. With the
# share of the smoothing across the rows a sigma is so many times that along them, which is
# 128 A-scans here.
LONGEST = [
    ("smooth_across", None, 2.0),
    ("removal_reach_um", None, 1280.0),
    ("removal_background", 1, 1280.0),
    ("removal_wide", 1, 1280.0),
    ("removal_near", 1, 1280.0),
    ("removal_noise_near", 1, 1280.0),
    ("removal_even", 1, 1280.0),
    ("removal_haze", 1, 1280.0),
    ("noise_beside_flow", 1, 1280.0),
    ("display.background_wide", 1, 1280.0),
    ("display.row_offset_over_um", None, 1280.0),
    ("veil.reach_um", None, 1280.0),
    ("sharpness.slow_rows", 1, 1280.0),
    ("sharpness.quick_rows", 1, 1280.0),
    ("sharpness.places", 1, 1280.0),
    ("sharpness.blur_um", 0, 1280.0),
    ("sharpness.blur_um", 1, 1280.0),
    *((f"noise.{zone}.clusters", 1, 1280.0) for zone in (0, 1)),
    *((f"noise.{zone}.strokes_px", which, 256.0) for zone in (0, 1) for which in (0, 1)),
]


def with_number(device: Preset, place: str, which: int | None, value: float) -> Preset:
    """A preset with another number at one place: in a field of its own, in one of a record
    that it holds ("veil.reach_um") or in one of a noise zone ("noise.0.clusters"), and of a
    pair the one of the two that ``which`` says."""
    *way, field = place.split(".")
    holder: Any = device
    for step in way:
        holder = holder[int(step)] if step.isdigit() else getattr(holder, step)
    given: Any = value
    if which is not None:
        given = [*getattr(holder, field)]
        given[which] = value
    if len(way) == 2:
        return noisy(device, int(way[1]), **{field: given})
    changed = dataclasses.replace(holder, **{field: given})
    return dataclasses.replace(device, **{way[0]: changed}) if way else changed


@pytest.mark.parametrize("place, which, most", LONGEST)
def test_a_length_of_a_form_is_taken_up_to_256_a_scans_and_refused_beyond_by_its_name(
    place: str, which: int | None, most: float
) -> None:
    """A Gaussian of a form has a sigma of 256 A-scans at the most, whatever the grid of the
    export. With a length of just so many a preset that has every form has scans. With the
    next number above it no scan is made, not even a quiet one, in which most of the forms do
    nothing: the refusal names the field, and all that was made until then is smaller than
    the kernel of that one filter, which ends four sigmas from its centre."""
    device = with_every_form(small(**{**FINER, "export_pixels": 100}, smooth_px=128.0))
    check_scan(with_number(device, place, which, most), 1)

    beyond = with_number(device, place, which, math.nextafter(most, math.inf))
    tracemalloc.start()
    try:
        with pytest.raises(ValueError) as refused:
            check_scan(beyond, 1, QUIET)
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    said = str(refused.value)
    assert said.startswith(f"Field '{place}' of the preset '{device.name}' is "), said
    assert peak < 8 * (4 * 256 + 1 + 4 * 256)


def test_a_filter_whose_kernel_would_take_memory_without_bound_is_refused() -> None:
    """The chain filters with Gaussians: the beam over the fine grid, the smoothing and
    the local background over a picture, and the fields of the static noise. The
    kernel of a Gaussian is as long as its sigma, so a number without bound would take
    memory without bound. A sigma of more than 256 pixels of the grid that is filtered
    is refused, by the name of the number that makes it so long and before an array is
    made: by the acquisition, and by each step that filters when it is called alone.

    A scene holds its field with a border of three sigmas of the beam of its preset, so
    a preset with a beam that is too wide gets as far as a scan only on a network with
    a margin to match: 2.2 mm here."""
    line = [vessel((0.0, 0.0), 0.0, 6.5, 60.0)]
    tables, wide_margin = network(line), network(line, margin=2.2)
    # the pitch of the small pattern is 10 um and its fine pixel 2.5 um
    fine_um = 2.5
    refused: list[tuple[Tables, Preset, Acquisition, str]] = [
        (
            tables,
            small(smooth_px=1e9),
            QUIET,
            "Field 'smooth_px' of the preset 'angiovue_3mm'",
        ),
        (
            tables,
            shown(small(), local_background=(0.3, 1e12)),
            QUIET,
            r"Field 'display\.local_background' of the preset",
        ),
        (
            tables,
            shown(small(), background_wide=(0.3, 1e12)),
            QUIET,
            r"Field 'display\.background_wide' of the preset",
        ),
        (
            tables,
            shown(small(), row_offset_over_um=1e12),
            QUIET,
            r"Field 'display\.row_offset_over_um' of the preset",
        ),
        (tables, noisy(small(), 0, corr_fast_px=1e9), QUIET, r"'noise\.0\.corr_fast_px' of"),
        (
            tables,
            noisy(small(), 1, corr_slow_px=257.0),
            NOISY,
            r"'noise\.1\.corr_slow_px' of",
        ),
        (
            tables,
            noisy(small(), 1, clusters=(0.1, 2570.0)),
            NOISY,
            r"'noise\.1\.clusters' of",
        ),
        (
            wide_margin,
            small(beam_fwhm_um=257.5 * FWHM_PER_SIGMA * fine_um, scan_duty=0.0),
            QUIET,
            r"sigma of 257\.5 fine pixels .* field 'beam_fwhm_um' of the preset "
            r"'angiovue_3mm' is 1515\.",
        ),
        (tables, small(scan_duty=1e9), QUIET, r"its field 'scan_duty' 1000000000\.0"),
        (
            tables,
            small(),
            dataclasses.replace(QUIET, defocus_um=1e9),
            r"setting 'defocus_um' of the acquisition is 1000000000\.0",
        ),
    ]
    tracemalloc.start()
    try:
        for of_network, device, scan, sentence in refused:
            made = build_scene(*of_network, FLAT, device)
            with pytest.raises(ValueError, match=sentence):
                acquire(made, 1, scan)
        with pytest.raises(ValueError, match="beam of a scan .* no more than 256 pixels"):
            cell_under_beam(made.cell(12), (1.0, 257.0), 0.32)
        of_the_two = r"smoothing of a picture \(smooth_px, smooth_across\) .* got"
        for smooth_px, across in ((1e9, 1.0), (1e9, 0.0), (1.0, 1e9)):
            with pytest.raises(ValueError, match=of_the_two):
                merged([np.zeros((8, 8))], smooth_px, across)
        wide = Display(0.0, 1.0, None, 255, 1.0, 256, None, (0.3, 1e9), 0.0)
        with pytest.raises(ValueError, match="local background of a display .* got"):
            processed(np.zeros((8, 8)), wide, 1.0, 10.0)
        wider = dataclasses.replace(
            wide, local_background=(0.3, 60.0), background_wide=(0.3, 1e9)
        )
        with pytest.raises(ValueError, match="wide background of a display .* got"):
            processed(np.zeros((8, 8)), wider, 1.0, 10.0)
        along = dataclasses.replace(
            wide, local_background=(0.0, 0.0), row_offset_removal=0.5, row_offset_over_um=1e9
        )
        with pytest.raises(ValueError, match="offset of a row of a display .* got"):
            processed(np.zeros((8, 8)), along, 1.0, 10.0)
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert peak < 50 * MB
    # where a scan asks for no processing neither of the two backgrounds is computed, and no
    # offset of a row
    for display in (wide, wider, along):
        assert not processed(np.zeros((8, 8)), display, 0.0, 10.0).any()
    # and the longest filters that are taken are taken: a smoothing over 256 pixels, a
    # noise that is correlated over 256 pixels along the rows of a picture, which are
    # then each of one level, and a beam with a sigma of 256 fine pixels, under which a
    # capillary is next to nothing
    most = noisy(small(smooth_px=256.0), 0, corr_fast_px=256.0)
    blurred = acquire(build_scene(*tables, FLAT, most), 1, NOISY, ["superficial"])
    along_rows = blurred.linear["superficial"].std(axis=1).max()
    assert along_rows < 0.001 < 0.02 < blurred.linear["superficial"].mean(axis=1).std()
    tiny = {"field_mm": 0.1, "a_scans": 10, "b_scans": 10, "export_pixels": 10}
    widest = preset(
        "angiovue_3mm", **tiny, beam_fwhm_um=255.9 * FWHM_PER_SIGMA * fine_um, scan_duty=0.0
    )
    far_out = acquire(build_scene(*wide_margin, FLAT, widest), 1, QUIET, ["superficial"])
    assert 0.0 < far_out.clean["superficial"].max() < 0.03


def test_a_gain_below_0_and_a_white_without_its_slab_are_refused(few: Tables) -> None:
    rules = PRESETS["triton_3mm"].slabs
    negative = {**rules, "deep": dataclasses.replace(rules["deep"], gain=-1.0)}
    with pytest.raises(ValueError, match=r"Field 'slabs\.deep\.gain' of the preset"):
        acquire(build_scene(*few, FLAT, small(slabs=negative)), 1, QUIET)
    # a device that sets its white by the superficial picture has to have that slab
    without = {"inner": rules["superficial"], "deep": rules["deep"]}
    with pytest.raises(ValueError, match="white for every picture .* 'superficial'"):
        acquire(build_scene(*few, FLAT, small("triton_3mm", slabs=without)), 1, QUIET)


def test_without_a_limit_on_the_looks_a_picture_has_no_unit(few: Tables) -> None:
    """The unit V of a picture is the expected largest of ``looks_max`` looks. Without a
    limit it has no value, unless the scan has no speckle."""
    made = build_scene(*few, FLAT, small(looks_max=math.inf))

    with pytest.raises(ValueError, match="unit V of a picture"):
        acquire(made, 1, CORE)
    assert acquire(made, 1, QUIET).record["plateau_gain"] == 1.0


def test_a_scan_whose_plan_cannot_be_drawn_is_refused(few: Tables) -> None:
    """The plan of the motion of a scan is drawn before a cell is read, and what the
    plan refuses the acquisition refuses with it, by the name of what is wrong: a scan
    with more events or more blinks than it has B-scans, for which what is drawn would
    have no bound, and a number of the motion of the preset with which no plan can be
    drawn, also in a scan without motion."""
    made = build_scene(*few, FLAT, small())

    with pytest.raises(ValueError, match=r"would have 350 events on its 100 lines"):
        acquire(made, 1, dataclasses.replace(QUIET, motion=1000.0))
    with pytest.raises(
        ValueError,
        match=r"at the most \(100 for the preset 'angiovue_3mm'\); got blinks = 101",
    ):
        acquire(made, 1, dataclasses.replace(QUIET, blinks=101))
    assert made.cached_beams == ()
    of_device = dataclasses.replace(made.preset.motion, event_rate=-1.0)
    without_a_plan = build_scene(*few, FLAT, small(motion=of_device))
    for scan in (QUIET, NOISY, Acquisition()):
        with pytest.raises(
            ValueError,
            match=r"Field 'motion\.event_rate' of the preset 'angiovue_3mm' is -1\.0",
        ):
            acquire(without_a_plan, 1, scan)
    assert without_a_plan.cached_beams == ()
    # as many blinks as B-scans, and a motion with which three B-scans of four have an
    # event, are a scan: nearly all of its first volume is lost, and what is left of
    # either lies beside its place, as far as the reach of the scan lets it
    most = dataclasses.replace(QUIET, motion=214.0, blinks=100)
    record = acquire(made, 1, most, ["superficial"]).record
    assert record["blink"].mean() > 0.9 and record["limited"] > 10_000
    assert sum(len(volume["events"]) for volume in record["volumes"]) > 100
    assert max(np.abs(volume["shift_px"]).max() for volume in record["volumes"]) == 24


def test_the_check_of_a_scan_refuses_what_the_acquisition_refuses_in_its_words(
    few: Tables,
) -> None:
    """``check_scan`` is the door of the acquisition without a scene. Whatever
    ``acquire`` refuses of a preset, of a seed, of the settings of a scan and of its
    slabs, the check refuses with the same sentence: every case of the tests above, and
    a device of two volumes with more strips than lines, which the plan of no volume
    refuses, because the strips are those of the merged picture. Whoever makes many
    scans asks it of each before the first is taken."""
    device = small()
    wide_margin = network([vessel((0.0, 0.0), 0.0, 6.5, 60.0)], margin=2.2)
    rules = PRESETS["triton_3mm"].slabs
    Case = tuple[Tables, Preset, Any, Any, Any]
    cases: list[Case] = [
        (few, shown(small(**of_preset), **of_display), 1, QUIET, None)
        for of_preset, of_display in REFUSED_PRESETS.values()
    ]
    cases += [
        (few, noisy(device, zone, **{number: -0.5}), 1, scan, None)
        for zone in (0, 1)
        for number in ("scale", "cells_min", "cells_per_um", "corr_fast_px", "corr_slow_px")
        for scan in (QUIET, NOISY)
    ]
    of_motion = device.motion
    cases += [
        (few, small(smooth_px=1e9), 1, QUIET, None),
        (few, small(smooth_px=1000.0), 1, NOISY, None),
        (few, shown(device, local_background=(0.3, 1e12)), 1, QUIET, None),
        (few, noisy(device, 1, corr_slow_px=257.0), 1, NOISY, None),
        (few, noisy(device, 0, clusters=(0.1, 2570.0)), 1, NOISY, None),
        (
            wide_margin,
            small(beam_fwhm_um=257.5 * FWHM_PER_SIGMA * 2.5, scan_duty=0.0),
            1,
            QUIET,
            None,
        ),
        (few, small(scan_duty=1e9), 1, QUIET, None),
        (few, device, 1, dataclasses.replace(QUIET, defocus_um=1e9), None),
        (few, small(looks_max=math.inf), 1, CORE, None),
        (few, small(speckle_depth_um=-1.0), 1, CORE, None),
        (
            few,
            small(slabs={**rules, "deep": dataclasses.replace(rules["deep"], gain=-1.0)}),
            1,
            QUIET,
            None,
        ),
        (
            few,
            small("triton_3mm", slabs={"inner": rules["superficial"], "deep": rules["deep"]}),
            1,
            QUIET,
            None,
        ),
        (few, device, 1, dataclasses.replace(QUIET, motion=1000.0), None),
        (few, device, 1, dataclasses.replace(QUIET, blinks=101), None),
        (few, device, 1, dataclasses.replace(QUIET, floaters=1001), None),
        (few, small(motion=dataclasses.replace(of_motion, event_rate=-1.0)), 1, QUIET, None),
        (
            few,
            small(motion=dataclasses.replace(of_motion, hold_lines=(5, 2))),
            1,
            Acquisition(),
            None,
        ),
        (few, small(motion=dataclasses.replace(of_motion, dark_share=1.5)), 1, NOISY, None),
        (
            few,
            small(motion=dataclasses.replace(of_motion, strip_rate=(150.0, 0.0))),
            1,
            Acquisition(),
            None,
        ),
        (few, device, -1, QUIET, None),
        (few, device, 1.5, QUIET, None),
        (few, device, "3", QUIET, None),
        (few, device, True, QUIET, None),
        (few, device, 1, {"speckle": 0.0}, None),
        (few, device, 1, "quiet", None),
        (few, device, 1, QUIET, ["deep", "retina"]),
        (few, device, 1, QUIET, "deep"),
        (few, device, 1, QUIET, []),
        (few, device, 1, QUIET, [3]),
    ]
    assert len(cases) > 60
    sentences = set()
    for tables, of_scene, seed, scan, slabs in cases:
        made = build_scene(*tables, FLAT, of_scene)
        with pytest.raises(ValueError) as of_the_scan:
            acquire(made, seed, scan, slabs)
        with pytest.raises(ValueError) as of_the_check:
            check_scan(of_scene, seed, scan, slabs)
        assert str(of_the_check.value) == str(of_the_scan.value)
        sentences.add(str(of_the_scan.value))
    assert len(sentences) > 45
    # one of the scans is refused for its strips and for nothing else
    assert device.volumes == 2
    assert sum("150 strips on its 100 lines" in sentence for sentence in sentences) == 1

    # what is no preset, and a preset whose pattern cannot be laid out, the scene
    # refuses before there is a scan: the check says of them what the scene says
    for no_pattern in (
        dataclasses.replace(device, a_scans=0),
        dataclasses.replace(device, field_mm=-1.0),
        dataclasses.replace(device, b_scans=99),
        "angiovue_3mm",
        None,
    ):
        with pytest.raises(ValueError) as of_the_scene:
            build_scene(*few, FLAT, no_pattern)  # type: ignore[arg-type]
        with pytest.raises(ValueError) as of_the_check:
            check_scan(no_pattern, 1)  # type: ignore[arg-type]
        assert str(of_the_check.value) == str(of_the_scene.value)


def test_the_check_of_a_scan_takes_what_the_acquisition_takes_and_makes_no_picture(
    few: Tables,
) -> None:
    """A call that returns says that the chain takes the scan: the scans of the tests
    above that are taken, and every scan that the randomiser draws for each of the
    presets. The check computes the unit of the pictures and draws the plan of the
    motion, and makes no picture: with a pattern of 2,000 lines, of which one picture
    in the numbers of the chain is 32 MB, it takes the few megabytes that it takes
    with the densest pattern of the presets, and a thousand floaters cost nothing."""
    device = small()
    taken = [
        (device, 1, None, None),
        (device, 2**64 + 5, QUIET, ("deep", "superficial", "deep")),
        (device, np.int64(5), MOVING, ["all"]),
        (device, 1, dataclasses.replace(QUIET, motion=214.0, blinks=100), None),
        (device, 1, dataclasses.replace(QUIET, floaters=1000), None),
        (small(looks_max=math.inf), 1, QUIET, None),
        (noisy(small(smooth_px=256.0), 0, corr_fast_px=256.0), 1, NOISY, None),
    ]
    for of_scene, seed, scan, slabs in taken:
        assert check_scan(of_scene, seed, scan, slabs) is None
        made = build_scene(*few, FLAT, of_scene)
        if scan is None or scan.floaters < 1000:
            assert isinstance(acquire(made, seed, scan, slabs), Shot)
    for name, of_device in PRESETS.items():
        for seed in range(40):
            for population in ("healthy", "clinic"):
                drawn = draw(of_device, seed, 1.0, population)
                assert check_scan(of_device, seed, drawn) is None, (name, seed)

    densest = max(PRESETS.values(), key=lambda of_device: of_device.a_scans)
    larger = dataclasses.replace(densest, a_scans=2000, b_scans=2000, export_pixels=2000)
    assert densest.a_scans == 500
    peaks = []
    for number, of_device in enumerate((densest, larger)):
        # a speckle setting of its own, so that the unit is computed and not looked up
        busy = dataclasses.replace(MOVING, floaters=1000, blinks=3, speckle=1.21 + number)
        tracemalloc.start()
        try:
            check_scan(of_device, 11, busy)
            peaks.append(tracemalloc.get_traced_memory()[1])
        finally:
            tracemalloc.stop()
    assert max(peaks) < 8 * MB < 8 * larger.a_scans**2
    assert abs(peaks[1] - peaks[0]) < MB


def test_the_filter_of_a_beam_ends_four_sigmas_from_its_centre() -> None:
    """``ends_of_filter`` says how far the Gaussian of a beam reaches along each axis,
    in whole pixels: four sigmas, rounded. That is where the filter of scipy ends, so a
    part of a grid that is laid under the beam with that many pixels about it is the
    whole grid laid under the beam, to the last bit; one pixel fewer is not."""
    assert ends_of_filter((1.0, 2.0)) == (4, 8)
    assert ends_of_filter((0.0, 0.1)) == (0, 0)
    assert ends_of_filter((0.124, 0.125)) == (0, 1)
    assert ends_of_filter((2.3, 7.61)) == (9, 30)
    assert all(type(reach) is int for reach in ends_of_filter((2.3, 7.61)))

    rng = np.random.default_rng(3)
    sigma = (2.3, 3.7)
    reach = ends_of_filter(sigma)
    whole = np.zeros((90, 110), dtype=np.float32)
    whole[40:50, 50:65] = rng.random((10, 15), dtype=np.float32)
    under_beam = ndimage.gaussian_filter(whole, sigma, mode="constant")
    lit = np.argwhere(under_beam != 0)
    assert tuple(lit.min(axis=0)) == (40 - reach[0], 50 - reach[1])
    assert tuple(lit.max(axis=0)) == (49 + reach[0], 64 + reach[1])
    part = (
        slice(40 - reach[0], 50 + reach[0]),
        slice(50 - reach[1], 65 + reach[1]),
    )
    of_part = ndimage.gaussian_filter(whole[part], sigma, mode="constant")
    assert np.array_equal(of_part, under_beam[part])
    assert not under_beam[: part[0].start].any() and not under_beam[part[0].stop :].any()
    assert not under_beam[:, : part[1].start].any()
    assert not under_beam[:, part[1].stop :].any()


# ----------------------------------------------------------------------------
# what a seed fixes
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("scan", [CORE, BUSY, MOVING], ids=["core", "busy", "moving"])
def test_the_same_call_gives_the_same_arrays(scene_of_eye: Scene, scan: Acquisition) -> None:
    first = acquire(scene_of_eye, 11, scan)
    acquire(scene_of_eye, 12, scan, ["deep"])
    acquire(scene_of_eye, 11, dataclasses.replace(scan, defocus_um=5.0), ["all"])
    again = acquire(scene_of_eye, 11, scan)

    assert_same_shot(first, again)
    for key in ("reflectance_log10", "replica", "replica_left", "removed_flow"):
        np.testing.assert_equal(first.record[key], again.record[key])
    np.testing.assert_equal(
        first.record["reflectance_parts"], again.record["reflectance_parts"]
    )
    # what moved is the same as well: the plan of every volume, the strips, the shift
    # of every A-scan and the maps of where a line was raised, dimmed or lost
    for key in (
        "volumes",
        "strips",
        "rise",
        "line_gain",
        "blink",
        "displacement_um",
        "doubling_um",
        "limited",
    ):
        np.testing.assert_equal(first.record[key], again.record[key])
    assert touched(first).any() == (scan is MOVING)
    # the arrays of a shot are its own
    assert not np.shares_memory(first.images["deep"], first.raw["deep"])
    first.images["deep"][:] = 0
    first.record["replica"]["deep"][:] = True
    first.record["volumes"][0]["shift_px"][:] = 7
    first.record["volumes"][0]["offset_um"][:] = 7.0
    assert again.images["deep"].any() and again.raw["deep"].any()
    assert not again.record["replica"]["deep"].all()
    third = acquire(scene_of_eye, 11, scan, ["deep"]).record["volumes"][0]
    assert np.array_equal(third["shift_px"], again.record["volumes"][0]["shift_px"])
    assert np.array_equal(third["offset_um"], again.record["volumes"][0]["offset_um"])


def test_a_fresh_process_gives_the_same_shot() -> None:
    script = "\n".join(
        [
            "import json, sys",
            f"sys.path.insert(0, {str(Path(__file__).parent)!r})",
            "import octa_helpers",
            "shot = octa_helpers.a_shot_of_the_little_eye()",
            "print(json.dumps(octa_helpers.digests(shot)))",
        ]
    )

    printed = subprocess.run(
        [sys.executable, "-c", script],
        check=True,
        capture_output=True,
        text=True,
        env=os.environ,
    ).stdout

    here = digests(a_shot_of_the_little_eye())
    assert len(here) == 4 * 3 + 1 and json.loads(printed) == here


def digests_of_motion(shot: Shot) -> dict[str, str]:
    """A digest of every array of a shot and of what its record holds of its motion."""
    record = shot.record
    found = digests(shot, record=True)
    for name in ("rise", "line_gain", "blink", "displacement_um", "doubling_um"):
        found[name] = hashlib.sha256(record[name].tobytes()).hexdigest()
    for number, volume in enumerate(record["volumes"]):
        for name in ("offset_um", "offset_px", "shift_px"):
            found[f"{name} {number}"] = hashlib.sha256(volume[name].tobytes()).hexdigest()
        found[f"events {number}"] = json.dumps([volume["events"], volume["blinks"]])
    found["strips"] = json.dumps(record["strips"])
    return found


def test_a_fresh_process_gives_the_same_shot_with_its_motion() -> None:
    """A scan with motion, a blink, static noise, tails and the shadow of a floater, on a
    device with two volumes and under a seed of more than 64 bits: every picture, and
    all that the record says of what moved, is the same in a process of its own."""
    script = "\n".join(
        [
            "import hashlib, json, sys",
            f"sys.path.insert(0, {str(Path(__file__).parent)!r})",
            "import octa_helpers",
            "from vivarium_eye_vessels.octa.acquire import acquire",
            "from vivarium_eye_vessels.octa.presets import preset",
            "from vivarium_eye_vessels.octa.randomise import Acquisition",
            "from vivarium_eye_vessels.octa.scene import build_scene",
            "device = preset('angiovue_3mm', **octa_helpers.PATTERN)",
            "made = build_scene(*octa_helpers.little_eye(), octa_helpers.FLAT, device)",
            "scan = Acquisition(motion=4.0, blinks=1, floaters=1, defocus_um=5.0)",
            "shot = acquire(made, 2**70 + 3, scan)",
            "record = shot.record",
            "found = octa_helpers.digests(shot, record=True)",
            "for name in ('rise', 'line_gain', 'blink', 'displacement_um', 'doubling_um'):",
            "    found[name] = hashlib.sha256(record[name].tobytes()).hexdigest()",
            "for number, volume in enumerate(record['volumes']):",
            "    for name in ('offset_um', 'offset_px', 'shift_px'):",
            "        digest = hashlib.sha256(volume[name].tobytes()).hexdigest()",
            "        found[f'{name} {number}'] = digest",
            "    drawn = [volume['events'], volume['blinks']]",
            "    found[f'events {number}'] = json.dumps(drawn)",
            "found['strips'] = json.dumps(record['strips'])",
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

    made = build_scene(*little_eye(), FLAT, small())
    scan = Acquisition(motion=4.0, blinks=1, floaters=1, defocus_um=5.0)
    shot = acquire(made, 2**70 + 3, scan)
    here = digests_of_motion(shot)
    # three slabs with three arrays each and the deep slab before its removal; three
    # masks of each slab; the reflectance and its four parts; five maps of the motion,
    # for each volume three arrays and what was drawn; and the strips
    assert len(here) == (3 * 3 + 1) + 3 * 3 + (1 + 4) + 5 + 2 * (3 + 1) + 1
    assert json.loads(printed) == here
    # the scan has what it is to hold: displaced B-scans in both volumes, a strip, a
    # bright line, a blink, and A-scans that the two volumes read at places of their own
    record = shot.record
    assert all(volume["events"] for volume in record["volumes"]) and record["strips"]
    assert record["blink"].any() and (record["rise"] > 0).any()
    assert (record["doubling_um"] > 0).any() and (record["displacement_um"] > 0).any()


@pytest.mark.parametrize("scan", [CORE, BUSY, MOVING], ids=["core", "busy", "moving"])
@pytest.mark.parametrize("name", ["angiovue_3mm", "triton_3mm", "plex_3mm"])
def test_one_slab_alone_is_the_slab_that_it_is_with_the_others(
    eye: Tables, name: str, scan: Acquisition
) -> None:
    """Also on a device that takes its white from the superficial picture, which is then
    computed for the white and not returned; in a scan with static noise, whose fields
    every slab shares, with tails and with the shadows of floaters; and in a scan with
    motion, whose plan no slab moves."""
    made = build_scene(*eye, FLAT, small(name))

    together = acquire(made, 4, scan)
    for slab in made.preset.slabs:
        alone = acquire(made, 4, scan, [slab])
        assert list(alone.images) == [slab]
        for part in ("images", "linear", "clean", "raw"):
            of_all, of_one = getattr(together, part), getattr(alone, part)
            assert list(of_one) == ([slab] if slab in of_all else [])
            if slab in of_all:
                assert np.array_equal(of_one[slab], of_all[slab]), (slab, part)
        for mask in ("replica", "replica_left", "removed_flow"):
            assert list(alone.record[mask]) == [slab]
            assert np.array_equal(alone.record[mask][slab], together.record[mask][slab])
        assert np.array_equal(
            alone.record["reflectance_log10"], together.record["reflectance_log10"]
        )
        assert alone.record["white"] == together.record["white"]
        assert alone.record["counts"]["lumen_unseen"][slab] == (
            together.record["counts"]["lumen_unseen"][slab]
        )
        # the lumen outside the slabs is that outside the slab asked for, whatever slab
        # is computed for the white: the deep slab alone leaves the superficial bed out.
        # It is counted under the beams of the A-scans, where each of them read: a
        # displaced B-scan holds other lumen than the one at its place
        outside = {"superficial": 0.144, "deep": 0.856}.get(slab, 0.0)
        assert alone.record["counts"]["lumen_outside_slabs"] == pytest.approx(
            outside, abs=0.002 if scan.motion == 0 else 0.01
        ), slab
    assert together.record["counts"]["lumen_outside_slabs"] == 0.0


def test_a_vessel_far_below_every_slab_changes_no_picture(eye: Tables) -> None:
    """The speckle of a cell is named by the number of the cell, counted from the inner
    limiting membrane: a scene whose depth axis reaches deeper has the same pictures."""
    nodes, segments, meta = eye
    deep_nodes, deep_segments, _ = network([vessel((0.1, 0.0), 60.0, 30.0, 400.0, kind=VEIN)])
    more = pd.concat(
        [
            segments,
            deep_segments.assign(a=lambda t: t.a + len(nodes), b=lambda t: t.b + len(nodes)),
        ],
        ignore_index=True,
    )
    both = pd.concat([nodes, deep_nodes], ignore_index=True)
    device = small()
    shallow, deeper = build_scene(*eye, FLAT, device), build_scene(
        both, more, meta, FLAT, device
    )
    assert deeper.grid.cells > shallow.grid.cells + 40

    first, second = acquire(shallow, 9, CORE), acquire(deeper, 9, CORE)

    assert digests(first) == digests(second)
    # the vessel is in no slab, and the record of the second shot says so
    assert first.record["counts"]["lumen_outside_slabs"] == 0.0
    assert 0.02 < second.record["counts"]["lumen_outside_slabs"] < 0.2


def test_no_result_depends_on_what_a_scene_keeps(scene_of_eye: Scene) -> None:
    """Also in a scan with motion, whose displaced A-scans read the cells anew while
    the others have what the scene keeps, and in scans as the randomiser draws them."""
    keeping, forgetful = scene_of_eye, scene_of_eye.without_cache()
    scans = [CORE, dataclasses.replace(CORE, defocus_um=7.5), NOISY, BUSY, MOVING]
    # three scans of a clinic whose motion gives the plan of this seed a strip or an
    # event, one of them with a blink
    scans += [draw(keeping.preset, seed, 1.0, "clinic") for seed in (6, 7, 19)]
    moved = 0
    for scan in scans:
        kept, anew = acquire(keeping, 21, scan), acquire(forgetful, 21, scan)
        assert_same_shot(kept, anew)
        for volume, other in zip(kept.record["volumes"], anew.record["volumes"]):
            assert np.array_equal(volume["shift_px"], other["shift_px"])
        moved += int((kept.record["displacement_um"] > 0).any())
    assert moved == 4 and forgetful.cached_beams == ()


def test_a_scene_keeps_the_cells_of_two_beams(eye: Tables) -> None:
    """Scans of every width of the beam leave a scene with what was computed for two:
    the beam of the preset and the one that came last. Counted from after the third
    scan, the memory that is taken does not grow by a scan's worth of cells.

    This is the rule on a small pattern: 100 A-scans a side, the memory that Python
    counts for its own arrays, a growth below a fifth of what one width of the beam
    takes, and a defocus that the test plants in scans that are drawn. The rule as it
    is meant for a device, on the pattern of ``angiovue_3mm`` with scans as they are
    drawn and by the resident size of the process, is the next test."""
    made = build_scene(*eye, FLAT, small())
    device = made.preset
    assert made.cached_beams == ()
    sharp = cells_at_a_scans(made, device.beam_fwhm_um, 0)
    assert made.cached_beams == (device.beam_fwhm_um,)
    # the cells of the beam of the preset are computed once and cannot be written to
    assert cells_at_a_scans(made, beam_um(device, CORE), 0) is sharp
    assert not sharp.signal.flags.writeable and not sharp.cells.flags.writeable
    with pytest.raises(ValueError, match="volumes 0 and 1"):
        cells_at_a_scans(made, device.beam_fwhm_um, 2)

    of_a_width = 2 * sum(array.nbytes for array in sharp)
    tracemalloc.start()
    try:
        for seed in range(30):
            scan = dataclasses.replace(
                draw(device, seed, 1.0, "clinic"),
                defocus_um=3.0 + 0.5 * seed if seed % 3 == 2 else 0.0,
            )
            acquire(made, seed, scan, ["superficial"])
            assert len(made.cached_beams) <= 2
            assert made.cached_beams[0] == device.beam_fwhm_um
            if seed == 2:
                after_three = tracemalloc.get_traced_memory()[0]
        grown = tracemalloc.get_traced_memory()[0] - after_three
    finally:
        tracemalloc.stop()

    assert made.cached_beams == (device.beam_fwhm_um, math.hypot(device.beam_fwhm_um, 17.5))
    assert of_a_width > 2 * MB and grown < 0.2 * of_a_width


# Scans the synthetic network of the first check thirty times in a process of its own,
# with the pattern of an AngioVue at 3 mm and scans as the randomiser draws them for a
# clinic, from a first seed on. Prints, after every scan, the number of beams for which
# the scene keeps something, then after every scan whether the beam of the preset is
# one of them, then after every scan the resident size of the process in MB (nan where
# the system does not keep it); and at last how many of the scans were out of focus,
# how many had displaced A-scans and how many a blink.
DRAWN_SCANS_SCRIPT = """
import gc, sys
sys.path.insert(0, sys.argv[1])
import octa_helpers
from vivarium_eye_vessels.octa.acquire import acquire
from vivarium_eye_vessels.octa.presets import PRESETS
from vivarium_eye_vessels.octa.randomise import draw
from vivarium_eye_vessels.octa.scene import build_scene

def resident_mb():
    try:
        with open("/proc/self/status") as status:
            marks = [line.split()[1] for line in status if line.startswith("VmRSS:")]
        return float(marks[0]) / 1024.0
    except (OSError, IndexError):
        return float("nan")

device = PRESETS["angiovue_3mm"]
made = build_scene(*octa_helpers.gate_network(), octa_helpers.FLAT, device)
kept, of_preset, sizes, blurred, moved, lost = [], [], [], 0, 0, 0
for seed in range(int(sys.argv[2]), int(sys.argv[2]) + 30):
    scan = draw(device, seed, 1.0, "clinic")
    record = acquire(made, seed, scan).record
    blurred += int(scan.defocus_um > 0)
    moved += int((record["displacement_um"] > 0).any())
    lost += int(record["blink"].any())
    del record
    gc.collect()
    kept.append(len(made.cached_beams))
    of_preset.append(int(device.beam_fwhm_um in made.cached_beams))
    sizes.append(resident_mb())
print(*kept, *of_preset, *sizes, blurred, moved, lost)
"""


def test_thirty_drawn_scans_leave_a_process_as_large_as_three(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The rule of the last test as it is meant for a device: thirty scans of one scene
    with the pattern of ``angiovue_3mm``, each as the randomiser draws it for a clinic,
    with its motion, its blinks and its defocus. The first of them is out of focus and
    the second is sharp, so from the second scan on the scene keeps the cells of two
    beams, of which the beam of the preset is one. It never keeps those of more: seven
    later scans are out of focus too, each by a width of its own. Counted from after
    the third scan, the resident size of the process grows by less than 50 MB, where
    the cells of one beam take about 30 MB. In a process of its own, because the
    resident size of a process that has run other tests says nothing."""
    ran = subprocess.run(
        [sys.executable, "-c", DRAWN_SCANS_SCRIPT, str(Path(__file__).parent), "40"],
        check=True,
        capture_output=True,
        text=True,
        env=os.environ,
    )

    numbers = ran.stdout.split()
    kept = [int(number) for number in numbers[:30]]
    of_preset = [int(number) for number in numbers[30:60]]
    sizes = [float(number) for number in numbers[60:90]]
    blurred, moved, lost = (int(number) for number in numbers[90:])
    assert len(numbers) == 93
    assert kept == [1] + [2] * 29 and of_preset == [0] + [1] * 29
    assert blurred == 8 and moved >= 15 and lost >= 2
    if math.isnan(sizes[-1]):
        pytest.skip("This system does not keep the resident size of a process.")
    grown = max(sizes[3:]) - sizes[2]
    with capsys.disabled():
        print(
            f"\nthirty drawn scans of angiovue_3mm: {sizes[2]:.0f} MB resident after "
            f"the third, {sizes[-1]:.0f} MB after the last, {max(sizes):.0f} MB at the "
            f"most; {blurred} out of focus, {moved} with displaced A-scans, {lost} with "
            "a blink",
            end="",
        )
    assert grown < 50.0


def test_the_tables_and_the_scene_are_the_same_after_a_scan(eye: Tables) -> None:
    nodes, segments, meta = eye
    before = fingerprint(nodes, segments, meta, FLAT)
    made = build_scene(nodes, segments, meta, FLAT, small("plex_3mm"))
    scene_before = {name: array.copy() for name, array in arrays_of(made).items()}
    generator = np.random.get_state()

    shot = acquire(made, 5, CORE)
    acquire(made, 6, dataclasses.replace(CORE, defocus_um=4.0))
    acquire(made, 7, BUSY)
    assert (acquire(made, 8, MOVING).record["displacement_um"] > 0).any()

    assert fingerprint(nodes, segments, meta, FLAT) == before
    for name, array in arrays_of(made).items():
        assert np.array_equal(array, scene_before[name], equal_nan=True), name
    # the generator of numpy stands where it stood
    now = np.random.get_state()
    assert now[0] == generator[0] and np.array_equal(now[1], generator[1])
    assert now[2:] == generator[2:]
    # what the record has of the network is a copy of its own, in plain dicts and lists:
    # a change to it reaches neither the scene nor the record of a later shot
    of_the_eye = {key: meta[key] for key in ("seed", "anat", "traits")}
    assert shot.record["network"] == of_the_eye
    assert shot.record["network"]["anat"] is not made.meta["anat"]
    assert type(shot.record["network"]["anat"]) is dict
    assert type(shot.record["network"]["anat"]["fovea"]) is list
    shot.record["network"]["anat"]["fovea"][0] = 9.0
    shot.record["network"]["traits"]["pit_width"] = 9.0
    assert made.meta["anat"]["fovea"] == [0.0, 0.0]
    # and the description that the scene keeps cannot be written to, one level down as
    # little as at the top: every later shot says of the eye what the network said
    for change in (
        lambda: made.meta["anat"].__setitem__("fovea", [9.0, 9.0]),
        lambda: made.meta["anat"]["fovea"].__setitem__(0, 9.0),
        lambda: made.meta["traits"].update(pit_width=9.0),
    ):
        with pytest.raises(TypeError, match="cannot be changed"):
            change()
    assert acquire(made, 7, QUIET, ["deep"]).record["network"] == of_the_eye


# ----------------------------------------------------------------------------
# the beam and the overlap law
# ----------------------------------------------------------------------------
def test_the_beam_of_a_scan_and_its_sigmas() -> None:
    for device in PRESETS.values():
        pitch_um = 1000.0 * device.field_mm / device.a_scans
        fine_um = pitch_um / 4
        # without defocus the beam of the preset, to the last digit
        assert beam_um(device, CORE) == beam_um(device, QUIET) == device.beam_fwhm_um
        defocused = beam_um(device, dataclasses.replace(CORE, defocus_um=6.0))
        assert defocused == pytest.approx(math.sqrt(device.beam_fwhm_um**2 + 36.0))
        across, along = beam_sigmas_px(device, defocused)
        assert across * fine_um == pytest.approx(defocused / FWHM_PER_SIGMA)
        # along the fast axis the beam travels a share of the pitch: a box of that length
        travel_um = device.scan_duty * pitch_um
        assert (along * fine_um) ** 2 == pytest.approx(
            (across * fine_um) ** 2 + travel_um**2 / 12.0
        )
    still = beam_sigmas_px(preset("angiovue_3mm", scan_duty=0.0), 8.6)
    assert still[0] == still[1] == pytest.approx(8.6 / FWHM_PER_SIGMA / (3000.0 / 304 / 4))
    # a beam without a width is a point; one of a width below 0 is none
    assert beam_sigmas_px(preset("angiovue_3mm", scan_duty=0.0), 0.0) == (0.0, 0.0)
    for no_width in (-5.0, math.nan):
        with pytest.raises(ValueError, match="width of a beam is a number of um, 0 or more"):
            beam_sigmas_px(PRESETS["angiovue_3mm"], no_width)


@pytest.mark.parametrize("lumen_um", [5.0, 6.5, 8.0, 12.0, 20.0, 64.0])
def test_under_the_beam_the_axis_of_a_vessel_reads_the_overlap_law(lumen_um: float) -> None:
    """On the fine grid, with a beam that does not travel: the share of a Gaussian beam
    over a long straight vessel under its centre is erf(r / (sigma sqrt 2)), and the
    signal is that share through the law of the overlap."""
    device = small(scan_duty=0.0)
    fine_mm = 0.0025
    # the top of the lumen 32.5 um deep, the axis on the centres of a row of fine pixels
    depth_um = 32.5 + lumen_um / 2
    tables = network([vessel((0.0, 0.5 * fine_mm), 0.0, lumen_um, depth_um)])
    made = build_scene(*tables, FLAT, device)
    row = int(made.grid.row(0.5 * fine_mm))
    assert float(made.grid.row(0.5 * fine_mm)) == pytest.approx(row + 0.5)
    middle = made.grid.side_px // 2

    signal, lumen, looks = cell_under_beam(
        made.cell(int(depth_um // 5)), beam_sigmas_px(device, 8.6), device.overlap_b
    )

    sigma_um = 8.6 / FWHM_PER_SIGMA
    share = erf(lumen_um / 2 / (sigma_um * math.sqrt(2.0)))
    law = share / (device.overlap_b * (1.0 - share) + share)
    assert lumen[row, middle] == pytest.approx(share, abs=0.02)
    assert signal[row, middle] == pytest.approx(law, abs=0.02)
    if lumen_um == 6.5:
        assert law == pytest.approx(0.84, abs=0.005)
    if lumen_um == 64.0:
        assert signal[row, middle] == pytest.approx(1.0, abs=0.01)
    # the third map over the second: the looks of the lumen in the cell of its axis
    assert 1.0 <= looks[row, middle] / lumen[row, middle] <= 2.0
    assert signal.dtype == lumen.dtype == looks.dtype == np.float32
    # and far from the vessel there is nothing
    assert not signal[: row - 40].any() and not lumen[row + 40 :].any()


def test_the_sigmas_of_a_beam_come_in_the_order_of_the_axes_of_the_grid() -> None:
    """Of the two sigmas that a cell is given, the first acts from row to row and the
    second along a row: a thin vessel along x is widened across itself by the first,
    whatever the second is."""
    device = small()
    # the axis on the centres of a row of fine pixels: the lumen is drawn on that row
    made = build_scene(*network([vessel((0.0, 0.00125), 0.0, 0.5, 32.5)]), FLAT, device)
    cell = made.cell(6)
    assert np.flatnonzero(cell.cover.any(axis=1)).tolist() == [int(made.grid.row(0.00125))]
    middle = made.grid.side_px // 2
    rows = np.arange(made.grid.side_px) + 0.5

    across = {}
    for sigma_px in ((1.0, 4.0), (4.0, 1.0)):
        _, lumen, _ = cell_under_beam(cell, sigma_px, device.overlap_b)
        down_a_column = lumen[:, middle].astype(np.float64)
        across[sigma_px] = math.sqrt(variance_across(down_a_column, rows))

    assert across[1.0, 4.0] == pytest.approx(1.0, abs=0.01)
    assert across[4.0, 1.0] == pytest.approx(4.0, abs=0.02)


def test_the_part_of_the_grid_that_is_filtered_changes_nothing(scene_of_eye: Scene) -> None:
    """A cell is filtered within the reach of the filter from its lumen only. The maps are
    those of the whole grid under the filter, to the last bit, with and without a flow
    weight below 1."""
    sigmas = (1.4, 1.9)
    made = scene_of_eye
    two_vessels = build_scene(
        *network(
            [vessel((0.3, 0.2), 30.0, 8.0, 52.0), vessel((0.3, 0.1), 100.0, 20.0, 60.0)]
        ),
        FLAT,
        small(),
    )
    cells = [made.cell(11), made.cell(30), two_vessels.cell(10), two_vessels.cell(12)]
    assert cells[0].moving is not cells[0].cover and cells[2].moving is cells[2].cover

    for cell in cells:
        signal, lumen, looks = cell_under_beam(cell, sigmas, 0.32)

        cover = cell.cover.astype(np.float32) / 255.0
        over_lumen = ndimage.gaussian_filter(cover, sigmas, mode="constant")
        moving = ndimage.gaussian_filter(
            cell.moving.astype(np.float32) / 255.0, sigmas, mode="constant"
        )
        with_looks = cover * (cell.looks.astype(np.float32) / 100.0)
        assert over_lumen.any() and np.array_equal(lumen, over_lumen)
        assert np.array_equal(signal, moving / (0.32 * (1.0 - over_lumen) + over_lumen))
        assert np.array_equal(
            looks, ndimage.gaussian_filter(with_looks, sigmas, mode="constant")
        )
    # a cell without lumen gives maps of nothing
    empty = cell_under_beam(two_vessels.cell(30), sigmas, 0.32)
    assert all(not part.any() and part.shape == two_vessels.grid.shape for part in empty)
    # the signal of a cell is a share of free flow, whatever the overlap constant, and
    # a constant below 0, with which it would not be, is refused
    peaks = []
    for constant in (0.0, 0.32, 1.0, 5.0):
        signal, _, _ = cell_under_beam(cells[3], sigmas, constant)
        assert signal.min() == 0.0 and signal.max() <= 1.0
        peaks.append(float(signal.max()))
    assert peaks[0] == 1.0 and peaks == sorted(peaks, reverse=True) and peaks[-1] > 0.5
    for no_constant in (-1.0, math.nan):
        with pytest.raises(ValueError, match="overlap constant .* 0 or more"):
            cell_under_beam(cells[3], sigmas, no_constant)


def test_an_a_scan_reads_the_cells_at_the_four_fine_pixels_round_its_centre(
    scene_of_eye: Scene,
) -> None:
    made = scene_of_eye
    device, grid = made.preset, made.grid
    across, along = beam_sigmas_px(device, 8.6)

    for volume, sigmas in ((0, (across, along)), (1, (along, across))):
        sampled = cells_at_a_scans(made, 8.6, volume)

        assert np.array_equal(sampled.cells, grid.k_top + np.flatnonzero(made.occupied))
        assert sampled.signal.shape == (len(sampled.cells), 100, 100)
        for number in (0, len(sampled.cells) // 2, len(sampled.cells) - 1):
            fine = cell_under_beam(
                made.cell(int(sampled.cells[number])), sigmas, device.overlap_b
            )
            read = []
            for fine_map in fine:
                of_field = fine_map[32:-32, 32:-32].astype(np.float64)
                four = (
                    of_field[1::4, 1::4]
                    + of_field[2::4, 1::4]
                    + of_field[1::4, 2::4]
                    + of_field[2::4, 2::4]
                )
                read.append(four / 4.0)
            assert sampled.signal[number] == pytest.approx(read[0], rel=1e-6, abs=1e-9)
            assert sampled.lumen[number] == pytest.approx(read[1], rel=1e-6, abs=1e-9)
            # the looks of the lumen under the beam; none where the beam finds next to
            # no lumen (a millionth of itself)
            with np.errstate(invalid="ignore", divide="ignore"):
                looks = np.where(read[1] > 1e-6, read[2] / read[1], 0.0)
            sure = np.abs(read[1] - 1e-6) > 1e-8
            assert sampled.looks[number][sure] == pytest.approx(
                looks[sure], rel=1e-5, abs=1e-7
            )
            assert not sampled.looks[number][read[1] < 0.99e-6].any()
            # a cell never holds more than 2 looks of a lumen
            assert (
                sampled.looks[number].min() == 0.0 and sampled.looks[number].max() <= 2.00001
            )


def test_the_beam_travels_along_the_fast_axis_of_a_volume() -> None:
    """A thin vessel across the fast axis of a volume is wider in what the A-scans read
    than one along it, by the travel of the beam during an A-scan: on the fine grid by
    the difference of the two sigmas of the beam, and at the A-scans, where the reading
    of four fine pixels widens both alike, by the difference of their squares. With an
    overlap constant of 1 the signal is the share of the beam over lumen."""
    device = small(volumes=1, overlap_b=1.0, smooth_px=0.0)
    pitch_mm, fine_um = 0.010, 2.5
    # eight thin vessels along y and eight along x, each at another place within a pitch
    places = [(-42.0 + 12.125 * line) * pitch_mm for line in range(8)]
    lines = [vessel((place, 0.0), 90.0, 0.5, 32.5) for place in places]
    lines += [vessel((0.0, place), 0.0, 0.5, 32.5) for place in places]
    made = build_scene(*network(lines), FLAT, device)
    across, along = beam_sigmas_px(device, device.beam_fwhm_um)
    travel_um2 = (device.scan_duty * 1000.0 * pitch_mm) ** 2 / 12.0
    assert (along**2 - across**2) * fine_um**2 == pytest.approx(travel_um2)
    at_um = (np.arange(100) + 0.5 - 50.0) * 10.0
    apart = np.all(
        [np.abs(at_um / 10.0 - place / pitch_mm) > 5.0 for place in places], axis=0
    )

    variances = {}
    for volume in (0, 1):
        sampled = cells_at_a_scans(made, device.beam_fwhm_um, volume)
        assert len(sampled.cells) == 1
        read = sampled.signal[0].astype(np.float64)
        assert sampled.signal[0] == pytest.approx(sampled.lumen[0], rel=1e-6)
        profiles = {
            "along y": read[apart].mean(axis=0),
            "along x": read[:, apart].mean(axis=1)[::-1],
        }
        for line, profile in profiles.items():
            around = [np.abs(at_um - 1000.0 * place) < 45.0 for place in places]
            offsets = np.concatenate(
                [at_um[near] - 1000.0 * place for near, place in zip(around, places)]
            )
            values = np.concatenate([profile[near] for near in around])
            variances[volume, line] = variance_across(values, offsets)
    # volume 0 scans fast along x and volume 1 along y
    assert variances[0, "along y"] - variances[0, "along x"] == pytest.approx(
        travel_um2, rel=0.05
    )
    assert variances[1, "along x"] - variances[1, "along y"] == pytest.approx(
        travel_um2, rel=0.05
    )
    assert variances[0, "along x"] == pytest.approx(variances[1, "along y"], rel=0.01)

    # on the fine grid, one vessel of each direction far from the others
    fine_at_um = (np.arange(made.grid.side_px) + 0.5 - made.grid.side_px / 2) * fine_um
    # fine rows between two of the vessels along x: rows are counted downward
    between = np.abs(fine_at_um + 125.0) < 30.0
    sigmas = {}
    for line, sigma_px in (
        ("across the fast axis", (across, along)),
        ("along it", (along, across)),
    ):
        _, lumen, _ = cell_under_beam(made.cell(6), sigma_px, 1.0)
        profile = lumen[between].mean(axis=0).astype(np.float64)
        near = np.abs(fine_at_um - 1000.0 * places[3]) < 40.0
        sigmas[line] = math.sqrt(variance_across(profile[near], fine_at_um[near]))
    wider_by = sigmas["across the fast axis"] - sigmas["along it"]
    assert wider_by == pytest.approx((along - across) * fine_um, rel=0.05)
    assert 0.7 < wider_by < 0.8


def test_a_scan_out_of_focus_has_a_wider_beam() -> None:
    """The defocus of a scan is added in quadrature to the beam of the preset: in the
    noise-free picture a thin vessel is wider by the difference of the squares of the
    two beams, and dimmer."""
    device = small(volumes=1, overlap_b=1.0, smooth_px=0.0, scan_duty=0.0)
    places = [(-42.0 + 12.125 * line) * 0.010 for line in range(8)]
    made = build_scene(
        *network([vessel((0.0, place), 0.0, 0.5, 32.5) for place in places]), FLAT, device
    )
    at_um = (np.arange(100) + 0.5 - 50.0) * 10.0

    variances, peaks = [], []
    for defocus_um in (0.0, 10.0):
        scan = dataclasses.replace(QUIET, defocus_um=defocus_um)
        shot = acquire(made, 0, scan, ["superficial"])
        assert shot.record["beam_um"] == math.hypot(8.6, defocus_um)
        profile = shot.clean["superficial"].astype(np.float64).mean(axis=1)[::-1]
        around = [np.abs(at_um - 1000.0 * place) < 45.0 for place in places]
        offsets = np.concatenate(
            [at_um[near] - 1000.0 * place for near, place in zip(around, places)]
        )
        variances.append(
            variance_across(np.concatenate([profile[near] for near in around]), offsets)
        )
        peaks.append(float(profile.max()))

    assert variances[1] - variances[0] == pytest.approx(10.0**2 / FWHM_PER_SIGMA**2, rel=0.05)
    assert peaks[1] < 0.75 * peaks[0]
    assert made.cached_beams == (8.6, math.hypot(8.6, 10.0))


# ----------------------------------------------------------------------------
# flow
# ----------------------------------------------------------------------------
def test_blood_at_rest_gives_no_signal_and_slow_blood_its_share() -> None:
    """Vessels of one lumen whose red cells move at no speed, at 0.1, 0.3 and 1 mm/s,
    over the same vessel without a speed, scanned as an AngioVue scans: the response to
    flow of the bench."""
    device = small()
    target = om.BENCH["B8"]
    speeds = [math.nan, *(float(speed) for speed in target.published)]

    def render(
        nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any], seed: int
    ) -> dict[str, np.ndarray]:
        shot = acquire(
            build_scene(nodes, segments, meta, FLAT, device), seed, QUIET, ["superficial"]
        )
        return {"picture": shot.images["superficial"], "linear": shot.linear["superficial"]}

    rows = om.vessel_tables(
        render, [20.0] * len(speeds), 1.0, speeds=speeds, readings=("linear",)
    )
    response = om.brightness_relative_to_no_speed(rows["linear"])

    assert response[0] == 1.0 and response[1] == 0.0
    assert response[2] == pytest.approx(0.54, abs=0.01)
    for found, speed in zip(response[1:], target.published, strict=True):
        assert target.near(found, speed), speed
    # the vessel without a speed has its full signal: nearly that of the wide vessel
    # beside it, whose peak the smoothing of the picture does not reach
    assert 0.85 < rows["linear"][0]["peak_over_plateau"] < 1.0


# ----------------------------------------------------------------------------
# the looks that an A-scan sees
# ----------------------------------------------------------------------------
def test_an_a_scan_sees_the_first_looks_of_blood() -> None:
    """By hand, at five A-scans under the same column of four cells."""
    lumen = np.array([1.0, 1.0, 0.5, 0.0, 1.0])
    looks = np.array([1.5, 1.5, 2.0, 0.0, 0.004], dtype=np.float32)
    above = np.array([0.0, 7.0, 7.5, 3.0, 7.999])

    seen = looks_seen(lumen, looks, above, 8.0)

    # all of them; the 1 that is left of 8; half of the lumen's 2, because half of the
    # looks of blood under the beam are left; nothing without lumen; a quarter of the
    # looks of a thin lumen right at the limit
    assert seen == pytest.approx([1.5, 1.0, 1.0, 0.0, 0.001], abs=1e-6)
    assert not looks_seen(lumen, looks, np.full(5, 8.0), 8.0).any()
    assert not looks_seen(lumen, looks, np.full(5, 11.0), 8.0).any()
    # without a limit every look is seen, however much blood lies above
    assert np.array_equal(looks_seen(lumen, looks, np.full(5, 1e6), math.inf), looks)
    assert np.array_equal(looks_seen(lumen, looks, np.zeros(5), 1e9), looks)


def test_the_largest_of_some_looks() -> None:
    rng = np.random.default_rng(31)
    normals = rng.standard_normal(200_000)
    sd = math.sqrt(math.log(1.0 + 0.45 * 0.45))

    # one look is a log-normal number of mean 1 with the speckle of the device
    one = largest_look(normals, np.ones(200_000), 0.45)
    assert np.array_equal(one, np.exp(sd * normals - 0.5 * sd * sd))
    assert one.mean() == pytest.approx(1.0, abs=0.004)
    assert one.std() == pytest.approx(0.45, abs=0.01)
    # of several looks the largest: against the looks themselves, and against the
    # expected largest by which a picture is scaled
    drawn = np.exp(sd * rng.standard_normal((200_000, 8)) - 0.5 * sd * sd).max(axis=1)
    eight = largest_look(normals, np.full(200_000, 8.0), 0.45)
    assert np.sort(eight)[2000:-2000:2000] == pytest.approx(
        np.sort(drawn)[2000:-2000:2000], rel=0.03
    )
    for looks in (0.4, 2.3, 8.0, 21.0):
        largest = largest_look(normals, np.full(200_000, looks), 0.45)
        assert largest.mean() == pytest.approx(looks_gain(0.45, looks), rel=0.005), looks
    # more looks never give less, a fraction of a look gives less than one, and a look
    # that is next to none gives next to nothing
    some = largest_look(
        normals[:9], np.array([0.0, 1e-12, 0.3, 1.0, 1.0 + 1e-9, 2.3, 8.0, 50.0, 1e4]), 0.45
    )
    assert (
        some[1] < 1e-6
        and (np.diff(largest_look(np.zeros(9), np.arange(1.0, 10.0), 0.45)) > 0).all()
    )
    assert largest_look(normals[:3], np.array([0.3, 1.0, 5.0]), 0.0).tolist() == [
        1.0,
        1.0,
        1.0,
    ]
    # where it would warn or raise, the largest look of a normal number far out is finite
    far = largest_look(np.array([-40.0, -9.0, 9.0, 40.0]), np.full(4, 2.3), 0.45)
    assert np.isfinite(far).all() and (np.diff(far) >= 0).all()


def weibull_shape(cv: float) -> float:
    """The shape of the Weibull variate with a coefficient of variation: the k at which
    Gamma(1 + 2 / k) / Gamma(1 + 1 / k)^2 - 1 is its square."""
    return float(
        brentq(lambda k: gamma(1 + 2 / k) / gamma(1 + 1 / k) ** 2 - 1 - cv * cv, 0.3, 30.0)
    )


def test_the_largest_of_some_looks_by_the_weibull_law() -> None:
    """Under the other law one look is a Weibull variate of mean 1, or the mean of two
    or three of them, the pairs of repeats of a B-scan; each variate then has the
    speckle of the look times the square root of their number."""
    rng = np.random.default_rng(37)
    normals = rng.standard_normal(200_000)
    ones = np.ones(200_000)
    shape = weibull_shape(0.60)
    assert shape == pytest.approx(1.717, abs=0.001)

    # one pair: the quantile function of the variate at the share of the normal number
    one = largest_look(normals, ones, 0.60, "weibull", 1)
    by_hand = (-np.log1p(-ndtr(normals))) ** (1 / shape) / gamma(1 + 1 / shape)
    assert one == pytest.approx(by_hand, rel=1e-9)
    assert one.mean() == pytest.approx(1.0, abs=0.004)
    assert one.std() == pytest.approx(0.60, abs=0.01)
    # two and three pairs: against the means of so many variates themselves
    for pairs in (2, 3):
        of_each = weibull_shape(0.35 * math.sqrt(pairs))
        look = largest_look(normals, ones, 0.35, "weibull", pairs)
        assert look.mean() == pytest.approx(1.0, abs=0.003)
        assert look.std() == pytest.approx(0.35, abs=0.005)
        drawn = rng.weibull(of_each, (200_000, pairs)).mean(axis=1) / gamma(1 + 1 / of_each)
        assert np.sort(look)[2000:-2000:2000] == pytest.approx(
            np.sort(drawn)[2000:-2000:2000], rel=0.03
        )
    # of several looks the largest: against the looks themselves, and against the
    # expected largest by which a picture is scaled
    drawn = rng.weibull(shape, (200_000, 8)).max(axis=1) / gamma(1 + 1 / shape)
    eight = largest_look(normals, np.full(200_000, 8.0), 0.60, "weibull", 1)
    assert np.sort(eight)[2000:-2000:2000] == pytest.approx(
        np.sort(drawn)[2000:-2000:2000], rel=0.03
    )
    for cv, pairs in ((0.60, 1), (0.35, 3)):
        for looks in (0.4, 2.3, 8.0, 21.0):
            largest = largest_look(normals, np.full(200_000, looks), cv, "weibull", pairs)
            gain = looks_gain(cv, looks, "weibull", pairs)
            assert largest.mean() == pytest.approx(gain, rel=0.005), (cv, pairs, looks)
    # more looks never give less, no speckle gives 1, and a normal number far out gives
    # a finite look
    rising = largest_look(np.zeros(9), np.arange(1.0, 10.0), 0.60, "weibull", 2)
    assert (np.diff(rising) > 0).all()
    assert largest_look(
        normals[:3], np.array([0.3, 1.0, 5.0]), 0.0, "weibull", 1
    ).tolist() == [
        1.0,
        1.0,
        1.0,
    ]
    far = largest_look(
        np.array([-40.0, -9.0, 9.0, 40.0]), np.full(4, 2.3), 0.60, "weibull", 3
    )
    assert np.isfinite(far).all() and (np.diff(far) >= 0).all() and far[0] >= 0.0
    # a law is one of two, and a look the mean of one, two or three pairs
    with pytest.raises(ValueError, match="law of a look is one of"):
        largest_look(normals[:3], ones[:3], 0.45, "rayleigh", 1)
    no_pairs: tuple[Any, ...] = (0, 4, 1.5, True)
    for pairs in no_pairs:
        with pytest.raises(ValueError, match="mean of 1, 2 or 3 pairs"):
            largest_look(normals[:3], ones[:3], 0.45, "weibull", pairs)
    # the log-normal law is the one that it was, named or not, and reads no pairs
    looks = rng.choice(np.array([0.0, 0.3, 1.0, 2.3, 8.0]), size=200_000)
    as_it_was = largest_look(normals, looks, 0.45)
    assert np.array_equal(largest_look(normals, looks, 0.45, "lognormal", 1), as_it_was)
    assert np.array_equal(largest_look(normals, looks, 0.45, "lognormal", 3), as_it_was)
    assert not np.array_equal(largest_look(normals, looks, 0.45, "weibull", 1), as_it_was)


@pytest.mark.parametrize("volume", [0, 1])
def test_the_speckle_of_a_cell_is_a_series_along_the_fast_axis(volume: int) -> None:
    """In a cell with one look the speckle of neighbouring A-scans is correlated along
    the fast axis of the volume, by ``speckle_corr``, and not along the slow one."""
    corr = PRESETS["angiovue_3mm"].speckle_corr
    shape = (304, 304)
    fast, slow = (1, 0) if volume == 0 else (0, 1)

    normals = speckle_normals(5, "speckle", volume, 6, shape, corr)

    def of_neighbours(values: np.ndarray, axis: int) -> float:
        centred = values - values.mean()
        first, second = np.delete(centred, -1, axis=axis), np.delete(centred, 0, axis=axis)
        return float((first * second).mean() / centred.var())

    assert normals.mean() == pytest.approx(0.0, abs=0.02)
    assert normals.std() == pytest.approx(1.0, abs=0.02)
    assert of_neighbours(normals, fast) == pytest.approx(corr, abs=0.03)
    assert of_neighbours(normals, slow) == pytest.approx(0.0, abs=0.03)
    # the series is stationary from its first number on
    first, last = np.take(normals, 0, axis=fast), np.take(normals, -1, axis=fast)
    assert first.std() == pytest.approx(last.std(), abs=0.15)
    # and so is the speckle that is made of it
    speckle = largest_look(normals, np.ones(shape), 0.45)
    assert of_neighbours(speckle, fast) == pytest.approx(corr, abs=0.03)
    assert of_neighbours(speckle, slow) == pytest.approx(0.0, abs=0.03)
    # the rule a second time: the numbers of the generator of the cell, in the rows and
    # columns of a picture, each with a share of the one before it along the fast axis
    drawn = np.random.default_rng(
        np.random.SeedSequence([5, STREAMS["speckle"], volume, 6 + CELL_KEY])
    ).standard_normal(shape)
    along = np.moveaxis(drawn, fast, 0).copy()
    for number in range(1, shape[0]):
        along[number] = corr * along[number - 1] + math.sqrt(1.0 - corr**2) * along[number]
    assert normals == pytest.approx(np.moveaxis(along, 0, fast), abs=1e-12)
    # without a correlation they are the numbers of the generator themselves
    assert np.array_equal(speckle_normals(5, "speckle", volume, 6, shape, 0.0), drawn)
    # every cell, every volume, every stream and every seed has numbers of its own
    others = [
        (5, "speckle", volume, 7),
        (5, "speckle", 1 - volume, 6),
        (5, "tail", volume, 6),
        (6, "speckle", volume, 6),
    ]
    for other in others:
        assert (
            abs(
                np.corrcoef(normals.ravel(), speckle_normals(*other, shape, corr).ravel())[
                    0, 1
                ]
            )
            < 0.02
        )
    # a cell above the inner limiting membrane has a number below 0, and a key of its
    # own all the same: the number of the cell plus 1000. The rule a second time for
    # such a cell, whose numbers are not those of the cell as far below the membrane
    above = speckle_normals(5, "speckle", volume, -11, shape, 0.0)
    by_hand = np.random.default_rng(
        np.random.SeedSequence([5, STREAMS["speckle"], volume, 989])
    ).standard_normal(shape)
    assert CELL_KEY - 11 == 989 and np.array_equal(above, by_hand)
    below = speckle_normals(5, "speckle", volume, 11, shape, 0.0)
    assert abs(np.corrcoef(above.ravel(), below.ravel())[0, 1]) < 0.02
    with_series = [speckle_normals(5, "speckle", volume, k, shape, corr) for k in (-11, 11)]
    assert abs(np.corrcoef(with_series[0].ravel(), with_series[1].ravel())[0, 1]) < 0.02


def weights_of_a_beam(corr: float) -> np.ndarray:
    """The weights of a mean over independent numbers by which numbers m apart are alike by
    ``corr`` ^ (m^2), written out: the spectrum of that likeness as a sum of cosines, its root,
    and the numbers whose spectrum that is, again as a sum of cosines. They stand from the
    middle on, being the same on either side, as far as they are a ten-thousandth of the
    greatest, and the sum of all their squares is 1."""
    angles = 2.0 * np.pi * (np.arange(1024) + 0.5) / 1024
    spectrum = np.ones(1024)
    for apart in range(1, 30):
        spectrum += 2.0 * corr ** (apart * apart) * np.cos(apart * angles)
    weights = np.array([(np.sqrt(spectrum) * np.cos(k * angles)).mean() for k in range(60)])
    weights = weights[: 1 + np.flatnonzero(np.abs(weights) >= 1e-4 * weights[0]).max()]
    return weights / math.sqrt(2.0 * float((weights**2).sum()) - weights[0] ** 2)


@pytest.mark.parametrize("corr", [0.15, 0.7])
@pytest.mark.parametrize("volume", [0, 1])
def test_the_speckle_of_a_beam_is_alike_by_the_square_of_the_distance(
    volume: int, corr: float
) -> None:
    """By the rule "beam" the speckle of A-scans m apart along the fast axis is alike by
    ``speckle_corr`` ^ (m^2), and by the rule "chain" by its power m; along the slow axis it is
    not alike by either. By the first every number is a weighted mean of independent ones,
    of which as many lie beyond both ends of a row as the weights reach, so that a row is as
    strong at its ends as in its middle."""
    shape = (304, 304)
    fast, slow = (1, 0) if volume == 0 else (0, 1)
    of = (5, "speckle", volume, 6, shape, corr)
    normals, chain = speckle_normals(*of, rule="beam"), speckle_normals(*of)

    def alike(values: np.ndarray, axis: int, apart: int) -> float:
        along = np.moveaxis(values, axis, 0)
        return float((along[apart:] * along[:-apart]).mean() / (values**2).mean())

    assert normals.mean() == pytest.approx(0.0, abs=0.02)
    assert normals.std() == pytest.approx(1.0, abs=0.02)
    for apart in (1, 2, 3):
        assert alike(normals, fast, apart) == pytest.approx(corr ** (apart**2), abs=0.025)
        assert alike(chain, fast, apart) == pytest.approx(corr**apart, abs=0.025)
        assert alike(normals, slow, apart) == pytest.approx(0.0, abs=0.025)
    ends = np.take(normals, [0, 1, -2, -1], axis=fast)
    assert ends.std() == pytest.approx(1.0, abs=0.08)

    # the rule a second time, from the numbers of the generator of the cell
    weights = weights_of_a_beam(corr)
    reach = len(weights) - 1
    wider = [304, 304]
    wider[fast] += 2 * reach
    drawn = np.random.default_rng(
        np.random.SeedSequence([5, STREAMS["speckle"], volume, 6 + CELL_KEY])
    ).standard_normal(tuple(wider))
    along = np.moveaxis(drawn, fast, 0)
    by_hand = np.zeros((304, 304))
    for away in range(-reach, reach + 1):
        by_hand += weights[abs(away)] * along[reach + away : reach + away + 304]
    assert reach >= 3
    np.testing.assert_allclose(normals, np.moveaxis(by_hand, 0, fast), atol=1e-9)


def test_the_rules_of_the_speckle_are_two_and_a_beam_has_a_bound() -> None:
    """Without a likeness of neighbours the two rules are one, the numbers of the generator.
    What is no rule is refused, and by the rule of a beam neighbours that are as good as the
    same as well: their weights would reach over as many A-scans as one likes. By the other
    rule they are taken."""
    of = (5, "speckle", 0, 6, (30, 40))
    assert np.array_equal(
        speckle_normals(*of, 0.0, rule="beam"), speckle_normals(*of, 0.0, rule="chain")
    )
    with pytest.raises(ValueError, match="The rule of the speckle is one of .*; got 'spot'"):
        speckle_normals(*of, 0.3, rule="spot")
    with pytest.raises(ValueError, match=r"no more than 0\.9999 .*'beam'.* got 0\.99995"):
        speckle_normals(*of, 0.99995, rule="beam")
    assert speckle_normals(*of, 0.99995).shape == (30, 40)
    assert speckle_normals(*of, 0.9999, rule="beam").shape == (30, 40)


@pytest.mark.parametrize("rule", ["chain", "beam"])
def test_speckle_that_is_correlated_in_depth(rule: str) -> None:
    shape, depth_um = (200, 200), 18.0
    sigma_cells = depth_um / FWHM_PER_SIGMA / 5.0
    reach = int(4.0 * sigma_cells + 0.5)
    weights = np.exp(-0.5 * (np.arange(-reach, reach + 1) / sigma_cells) ** 2)
    weights /= math.sqrt((weights**2).sum())

    of_cells = [
        speckle_normals(8, "speckle", 0, cell, shape, 0.15, depth_um, rule)
        for cell in (4, 5, 9)
    ]

    # a Gaussian mean of the series of the cells about a cell, by their absolute numbers
    by_hand = sum(
        weight * speckle_normals(8, "speckle", 0, 4 + away, shape, 0.15, rule=rule)
        for away, weight in zip(range(-reach, reach + 1), weights)
    )
    assert reach == 6 and of_cells[0] == pytest.approx(by_hand, abs=1e-12)
    # standard normal again, with the series along the fast axis, and alike in cells
    # that lie near each other
    for normals in of_cells:
        assert normals.std() == pytest.approx(1.0, abs=0.02)
        assert np.corrcoef(normals[:, 1:].ravel(), normals[:, :-1].ravel())[
            0, 1
        ] == pytest.approx(0.15, abs=0.03)
    neighbours = float(np.corrcoef(of_cells[0].ravel(), of_cells[1].ravel())[0, 1])
    assert neighbours == pytest.approx(float((weights[1:] * weights[:-1]).sum()), abs=0.01)
    assert (
        neighbours
        > 0.85
        > 0.3
        > abs(np.corrcoef(of_cells[0].ravel(), of_cells[2].ravel())[0, 1])
    )
    # a correlation over less than a cell is none
    alone = speckle_normals(8, "speckle", 0, 4, shape, 0.15, rule=rule)
    assert np.array_equal(speckle_normals(8, "speckle", 0, 4, shape, 0.15, 1.0, rule), alone)
    # the weights of a correlation without bound would take memory without bound: more
    # than the 500 um of an acquisition is refused by the step itself, before any array
    # is made, also where a volume is projected for a preset that holds such a number
    for too_deep in (500.5, 1e12):
        with pytest.raises(ValueError, match="no more than 500 um of depth .* got"):
            speckle_normals(8, "speckle", 0, 4, shape, 0.15, too_deep, rule)
    made = build_scene(*little_eye(), FLAT, small(speckle_depth_um=1e12, speckle_rule=rule))
    sampled = cells_at_a_scans(made, 8.6, 0)
    with pytest.raises(ValueError, match="no more than 500 um of depth"):
        project(made, sampled, 1, 0, 0.45, ["all"])
    assert speckle_normals(8, "speckle", 0, 4, (2, 3), 0.15, 500.0).shape == (2, 3)


# ----------------------------------------------------------------------------
# projection
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("depth_um, rule", [(0.0, "chain"), (18.0, "chain"), (18.0, "beam")])
def test_a_volume_is_projected_by_the_rule(eye: Tables, depth_um: float, rule: str) -> None:
    """The rule a second time, cell by cell from the top, on the little eye, for the speckle of
    a scan and for that of its tails, which has a stream of its own and the same rule."""
    made = build_scene(*eye, FLAT, small(speckle_depth_um=depth_um, speckle_rule=rule))
    device = made.preset
    slabs = list(device.slabs)
    # the looks that an A-scan sees, as the table beside the tests of the notice has them
    sees = device.looks_max
    assert sees == UNDER_NOTICE[device.name]["looks_max"] > 1

    for volume, stream in ((0, "speckle"), (1, "tail"), (1, "speckle")):
        sampled = cells_at_a_scans(made, 8.6, volume)
        found = project(made, sampled, 13, volume, 0.45, slabs, stream=stream)

        above = np.zeros((100, 100))
        flow, clean, looks = (
            {slab: np.zeros((100, 100)) for slab in slabs} for _ in range(3)
        )
        for number, k in enumerate(sampled.cells):
            blood = sampled.lumen[number].astype(np.float64) * sampled.looks[number]
            with np.errstate(divide="ignore", invalid="ignore"):
                left = np.where(blood > 0, np.clip((sees - above) / blood, 0.0, 1.0), 0.0)
            seen = sampled.looks[number] * left
            above += blood
            normals = speckle_normals(
                13, stream, volume, int(k), (100, 100), 0.15, depth_um, rule
            )
            speckled = sampled.signal[number] * largest_look(normals, seen, 0.45)
            centre_um = 5.0 * k + 2.5
            for slab in slabs:
                record = made.slabs[slab]
                from_top = device.slabs[slab].top[0] == "ILM"
                inside = (centre_um < record.bottom_um) & (
                    from_top | (centre_um >= record.top_um)
                )
                picked = inside & (seen > 0)
                flow[slab] = np.maximum(flow[slab], np.where(picked, speckled, 0.0))
                clean[slab] = np.maximum(
                    clean[slab], np.where(picked, sampled.signal[number], 0.0)
                )
                looks[slab] += np.where(picked, seen, 0.0)
        for slab in slabs:
            assert found.flow[slab].max() > 1.0
            assert found.flow[slab] == pytest.approx(flow[slab], rel=1e-12, abs=1e-15), slab
            assert found.clean[slab] == pytest.approx(clean[slab], rel=1e-12, abs=1e-15), slab
            assert found.looks[slab] == pytest.approx(np.minimum(looks[slab], sees), abs=1e-9)
            # without speckle the flow is the noise-free signal itself
            assert np.array_equal(
                project(made, sampled, 13, volume, 0.0, [slab]).flow[slab], found.clean[slab]
            )
    # the slab of both holds what the two hold, and no more looks than an A-scan sees
    assert np.array_equal(
        found.clean["all"], np.maximum(found.clean["superficial"], found.clean["deep"])
    )
    assert found.looks["all"].max() <= sees
    assert found.looks["superficial"].max() > sees - 0.1
    # the stream of a second speckle gives another flow under the same looks
    second = project(made, sampled, 13, 1, 0.45, ["all"], stream="tail")
    assert np.array_equal(second.clean["all"], found.clean["all"])
    assert not np.array_equal(second.flow["all"], found.flow["all"])
    # a slab that the preset of the scene does not have is refused as the acquisition
    # refuses it, by its name and with the slabs that there are
    with pytest.raises(
        ValueError,
        match=r"has no slab 'choroid'\. Its slabs: \['superficial', 'deep', 'all'\]",
    ):
        project(made, sampled, 13, 1, 0.45, ["deep", "choroid"])
    with pytest.raises(ValueError, match="has no slab 7"):
        project(made, sampled, 13, 1, 0.45, [7])  # type: ignore[list-item]
    # a slab that is named twice is one slab: its looks and its lumen are counted once
    twice = project(made, sampled, 13, 1, 0.45, ["deep", "all", "deep"])
    assert list(twice.flow) == list(twice.looks) == ["deep", "all"]
    assert 0 < found.looks["deep"].max() < sees
    assert np.array_equal(twice.looks["deep"], found.looks["deep"])
    assert twice.lumen["deep"] == found.lumen["deep"] > 0
    assert twice.unseen["all"] == found.unseen["all"] > 0


def test_the_volumes_of_a_scan_are_merged_by_their_mean_and_smoothed() -> None:
    rng = np.random.default_rng(3)
    first, second = rng.random((2, 40, 50))

    assert merged([first], 0.0) == pytest.approx(first, abs=1e-15)
    assert merged([first, second], 0.0) == pytest.approx((first + second) / 2, abs=1e-15)
    smoothed = merged([first, second], 0.5)
    by_hand = ndimage.gaussian_filter((first + second) / 2, 0.5, mode="nearest")
    assert smoothed == pytest.approx(by_hand, abs=1e-15)
    # the value at the edge is repeated: a level map stays level
    assert merged([np.full((9, 9), 0.7)] * 2, 0.8) == pytest.approx(np.full((9, 9), 0.7))
    # and the smoothing keeps what there is
    assert smoothed.mean() == pytest.approx((first.mean() + second.mean()) / 2, rel=0.01)


def wide_vessels_of(device: Preset) -> tuple[Scene, list[int], list[float]]:
    """Fifteen level vessels of 40, 60 and 100 um for a preset with the pattern of an
    AngioVue at 3 mm, the top of each lumen 6 to 10 um under the inner limiting
    membrane: the scene, the rows of the picture on which their axes lie, and their
    lumens."""
    rows_for = {40.0: 14, 60.0: 16, 100.0: 22}
    lumens, depths, rows, row = [], [], [], 4
    for lumen, room in rows_for.items():
        for top in (6.0, 7.0, 8.0, 9.0, 10.0):
            lumens.append(lumen)
            depths.append(top + lumen / 2)
            rows.append(row + room // 2)
            row += room
    made = build_scene(*level_vessels(device, lumens, depths, rows), FLAT, device)
    return made, rows, lumens


@pytest.fixture(scope="module")
def wide_vessels() -> tuple[Scene, list[int], list[float]]:
    """The fifteen wide vessels for the AngioVue preset at 3 mm as it stands."""
    return wide_vessels_of(PRESETS["angiovue_3mm"])


def test_a_wide_vessel_reads_the_unit_of_its_picture(
    wide_vessels: tuple[Scene, list[int], list[float]],
) -> None:
    """Along its axis a vessel with more looks than an A-scan sees reads one V on
    average, whatever its calibre and wherever it lies in the raster of cells."""
    made, rows, _ = wide_vessels
    along_axes = np.zeros(len(rows))

    for seed in range(1, 5):
        shot = acquire(made, seed, CORE, ["superficial"])
        along_axes += shot.linear["superficial"][rows, 20:-20].mean(axis=1) / 4

    assert (
        shot.record["plateau_gain"]
        == plateau_gain(made.preset)
        == pytest.approx(UNIT_V[made.preset.name], abs=0.001)
    )
    assert along_axes == pytest.approx(np.ones(len(rows)), abs=0.02)
    assert along_axes.mean() == pytest.approx(1.0, abs=0.005)


def test_without_a_limit_a_vessel_reads_the_largest_of_all_its_looks(
    wide_vessels: tuple[Scene, list[int], list[float]],
) -> None:
    """Under its axis a lumen has a look and one more for every 5 um of its height."""
    made, rows, lumens = wide_vessels
    device = made.preset
    samples = [cells_at_a_scans(made, device.beam_fwhm_um, volume) for volume in (0, 1)]
    along_axes = np.zeros(len(rows))

    for seed in range(1, 5):
        volumes = [
            project(
                made,
                samples[volume],
                seed,
                volume,
                device.speckle_cv,
                ["all"],
                looks_max=math.inf,
            )
            for volume in (0, 1)
        ]
        flow = merged([volume.flow["all"] for volume in volumes], device.smooth_px)
        along_axes += flow[rows, 20:-20].mean(axis=1) / 4

    expected = [looks_gain(device.speckle_cv, 1.0 + lumen / 5.0) for lumen in lumens]
    assert along_axes == pytest.approx(expected, rel=0.03)
    assert expected[0] > plateau_gain(device) and along_axes[-1] > 1.1 * along_axes[0]
    # every look was seen: as many as the lumen has, and more than an A-scan sees
    assert volumes[0].looks["all"][rows[-1], 150] == pytest.approx(21.0, abs=1.5)
    assert volumes[0].unseen["all"] == 0.0


def test_the_speckle_setting_changes_the_grain_and_not_the_plateau(
    wide_vessels: tuple[Scene, list[int], list[float]],
) -> None:
    """A picture is in units of V of its own scan: more speckle makes its wide vessels
    grainier and leaves them as bright. Over eight seeds the plateau of the wide
    vessels is the same within 1 % at the two settings, and so it is in a scan with
    static noise and tails, which lie far below a wide vessel."""
    made, rows, _ = wide_vessels
    level, grain = {}, {}

    for setting in (0.8, 1.25):
        scan = dataclasses.replace(CORE, speckle=setting)
        lines = np.stack(
            [
                acquire(made, seed, scan, ["superficial"]).linear["superficial"][rows, 20:-20]
                for seed in range(1, 9)
            ]
        )
        level[setting] = lines.mean(axis=(0, 2))
        grain[setting] = float((lines.std(axis=2) / lines.mean(axis=2)).mean())
        nominal = dataclasses.replace(NOISY, speckle=setting)
        with_noise = acquire(made, 8, nominal, ["superficial"]).linear["superficial"]
        assert (with_noise[rows, 20:-20] != lines[-1]).mean() < 0.001

    assert level[0.8] == pytest.approx(np.ones(len(rows)), abs=0.02)
    assert level[1.25] == pytest.approx(np.ones(len(rows)), abs=0.02)
    assert level[0.8].mean() == pytest.approx(level[1.25].mean(), rel=0.01)
    assert level[0.8].mean() == pytest.approx(1.0, abs=0.01)
    assert level[1.25].mean() == pytest.approx(1.0, abs=0.01)
    assert grain[1.25] > 1.4 * grain[0.8] > 0.1


def test_two_seeds_give_speckle_that_has_nothing_in_common(
    wide_vessels: tuple[Scene, list[int], list[float]],
) -> None:
    made, rows, _ = wide_vessels
    on_a_vessel = (slice(rows[-1] - 4, rows[-1] + 5), slice(20, -20))
    pictures = [
        acquire(made, seed, CORE, ["superficial"]).linear["superficial"][on_a_vessel].ravel()
        for seed in (5, 6, 2**64 + 5)
    ]

    assert pictures[0].size >= 2000 and min(picture.min() for picture in pictures) > 0.4
    for first, second in ((0, 1), (0, 2), (1, 2)):
        assert abs(np.corrcoef(pictures[first], pictures[second])[0, 1]) < 0.08


def test_two_seeds_give_static_noise_that_has_nothing_in_common() -> None:
    """On a field without vessels a picture is its static noise. The backgrounds of
    two scans are correlated by less than 0.02, in every slab; in one scan the slabs
    share the fields of the two zones, so the slab of both complexes goes with each of
    the other two."""
    device = PRESETS["angiovue_3mm"]
    made = build_scene(*om.empty_field(device.field_mm), FLAT, device)

    one, other = (acquire(made, seed, NOISY).linear for seed in (5, 6))

    found = {
        slab: float(np.corrcoef(one[slab].ravel(), other[slab].ravel())[0, 1])
        for slab in device.slabs
    }
    print(f"\ncorrelation of the background of two seeds: {found}")
    for slab in device.slabs:
        assert one[slab].size > 90_000 and (one[slab] > 0).mean() > 0.95
        assert abs(found[slab]) < 0.02, slab
    within = {
        pair: float(np.corrcoef(one[pair[0]].ravel(), one[pair[1]].ravel())[0, 1])
        for pair in (("superficial", "deep"), ("superficial", "all"), ("deep", "all"))
    }
    assert abs(within[("superficial", "deep")]) < 0.02
    assert within[("superficial", "all")] > 0.2 and within[("deep", "all")] > 0.5


def test_the_brightness_of_a_capillary_does_not_step_with_its_depth() -> None:
    """Twenty parallel capillaries of 6.5 um at depths of 60 to 64.75 um, a quarter of
    a um apart: the looks of a lumen go by its height, shared out over the cells that
    it touches, so the mean along a capillary does not depend on where its lumen lies
    in the raster of cells (with one whole look for every touched cell the greatest
    mean is 1.12 times the least)."""
    device = PRESETS["angiovue_3mm"]
    depths = [60.0 + 0.25 * step for step in range(20)]
    rows = [20 + 13 * number for number in range(20)]
    tables = level_vessels(device, [6.5] * 20, depths, rows, kind=CAPILLARY)
    made = build_scene(*tables, FLAT, device)
    along_axes = np.zeros(20)

    for seed in range(1, 9):
        shot = acquire(made, seed, CORE, ["superficial"])
        along_axes += shot.linear["superficial"][rows, 20:-20].mean(axis=1) / 8

    assert along_axes.max() / along_axes.min() < 1.06
    assert 0.44 < along_axes.min() and along_axes.max() < 0.48


# ----------------------------------------------------------------------------
# the forms of a preset
# ----------------------------------------------------------------------------
# One shot of six presets on the little eye, in the small pattern, with speckle and
# nothing else, under the seed 1. For every slab: the SHA-256 of the grey levels of its
# picture; and of the picture in units of V and of the noise-free signal the mean, the
# standard deviation and the values at twenty pixels. They were taken before a preset
# had its forms (the law of a look and its pairs, the rule of the looks, a tail by
# calibre, a noise that grows with the tissue, a unit V with a correlation along depth)
# and are held so that a form which no preset asks for changes no picture; and so are
# the seven forms that came later, which are off in these six. The seventh preset, which
# has all of the seven on, is younger than this table, and no picture of it is held here.
#
# A digest of a picture is carried from machine to machine here, as the one of the
# reference scan of the measures is (REFERENCE_SCAN_SHA256 of
# tests/test_vnv_octa_measures.py). A picture is made in floating point and rounded to
# whole grey levels, so a numerical library that rounds a last digit otherwise can move
# a pixel by one level; with numpy held to three sets of processor instructions on one
# machine the eighteen digests stayed. Where a digest moves and neither the generators
# nor the chain have changed, the numbers are compared first: they are held to 1e-6. A
# few pixels that differ by one grey level are that rounding, and the digest is then no
# test for more than one machine.
# fmt: off
SHOTS_BEFORE_THE_FORMS = {
    "angiovue_3mm": {
        "superficial": (
            "abc028571a0902c437788675920b4977fbdf76969b61b0b800514abf13a604bb",
            (
                0.2210199, 0.2908226, 0.0000000, 0.0919299, 0.0003275, 1.2522870,
                0.0365582, 0.0989224, 0.4669770, 0.0700638, 0.0000098, 0.1297945,
                0.0093537, 0.4814644, 0.0000000, 0.1744740, 0.1156512, 0.8379344,
                0.1496568, 0.0573920, 0.0971960, 0.4456996,
            ),
            (
                0.2780562, 0.3212805, 0.0000000, 0.1356640, 0.0002298, 0.9884760,
                0.0633543, 0.1460543, 0.5771441, 0.0729584, 0.0000174, 0.2289499,
                0.0123075, 0.6617787, 0.0000000, 0.2368031, 0.1972891, 0.7707254,
                0.2333857, 0.0714561, 0.1368367, 0.5818148,
            ),
        ),
        "deep": (
            "377cbaa175dfebe10c8f2830b32bac2ec8582116b02bcd472a8af071ed64c0fd",
            (
                0.1271317, 0.1948438, 0.0133555, 0.0000006, 0.0051989, 0.0113127,
                0.0006900, 0.0000000, 0.5819300, 0.5107391, 0.0006068, 0.0014953,
                0.3974514, 0.3496250, 0.0000000, 0.0385353, 0.4527917, 0.0001990,
                0.0455295, 0.0407159, 0.0000000, 0.4133996,
            ),
            (
                0.1484471, 0.2189632, 0.0171415, 0.0000008, 0.0054343, 0.0144898,
                0.0010555, 0.0000000, 0.5257055, 0.5190352, 0.0008816, 0.0018095,
                0.5845396, 0.4691107, 0.0000000, 0.0533784, 0.4818553, 0.0002226,
                0.0519181, 0.0585979, 0.0000000, 0.5142674,
            ),
        ),
        "all": (
            "1f0e24cb061e6a1734325bded3ff1a234e629f56422c3c516f4c1320eb7313c9",
            (
                0.3102146, 0.2964827, 0.0112186, 0.0965266, 0.0047110, 1.3149445,
                0.0383892, 0.1038685, 0.6323897, 0.4573202, 0.0005194, 0.1364226,
                0.3338704, 0.5438456, 0.0000000, 0.2042200, 0.4437602, 0.8798312,
                0.1736343, 0.0920350, 0.1020558, 0.5202916,
            ),
            (
                0.3831459, 0.3117827, 0.0171415, 0.1356642, 0.0056641, 0.9885871,
                0.0633628, 0.1460543, 0.6601794, 0.5254899, 0.0008977, 0.2290605,
                0.5845694, 0.6967586, 0.0000001, 0.2712330, 0.5730284, 0.7707254,
                0.2500450, 0.1257528, 0.1368367, 0.6484661,
            ),
        ),
    },
    "angiovue_6mm_hd": {
        "superficial": (
            "a93572ea4a3c4d049c7694c7ce294338cdc8b05e8137b995bceb9980c01ccaf4",
            (
                0.1932377, 0.2689806, 0.0000000, 0.0736942, 0.0002349, 1.1628094,
                0.0285787, 0.0785298, 0.3889462, 0.0550882, 0.0000070, 0.1052815,
                0.0070474, 0.4110453, 0.0000000, 0.1388108, 0.0928122, 0.7401892,
                0.1204241, 0.0456554, 0.0775242, 0.3729841,
            ),
            (
                0.2594208, 0.3106994, 0.0000000, 0.1183448, 0.0001806, 0.9856802,
                0.0542504, 0.1270171, 0.5256415, 0.0626459, 0.0000137, 0.1992687,
                0.0101213, 0.6151751, 0.0000000, 0.2061779, 0.1728448, 0.7398339,
                0.2031610, 0.0613842, 0.1188473, 0.5303064,
            ),
        ),
        "deep": (
            "2e138064326b5bc8d564fb66b64a7b708e6256a586f53d11cd21b027b09d9423",
            (
                0.1115914, 0.1665015, 0.0101722, 0.0000004, 0.0038433, 0.0316871,
                0.0005006, 0.0000000, 0.4818292, 0.4162101, 0.0004421, 0.0010948,
                0.3313185, 0.2864778, 0.0000000, 0.0299915, 0.3730985, 0.0033914,
                0.0356911, 0.0318685, 0.0000000, 0.3412476,
            ),
            (
                0.1420953, 0.2040174, 0.0141708, 0.0000006, 0.0044020, 0.0530402,
                0.0008354, 0.0000000, 0.4739339, 0.4646639, 0.0006967, 0.0014409,
                0.5302356, 0.4183966, 0.0000000, 0.0453914, 0.4306062, 0.0049432,
                0.0441163, 0.0499777, 0.0000000, 0.4625636,
            ),
        ),
        "all": (
            "42cc02d2562aafcc35cccf0266444548772af8aa437a55451fe3b9b04650bc0c",
            (
                0.2680872, 0.2742758, 0.0085447, 0.0773790, 0.0034750, 1.2209911,
                0.0300107, 0.0824563, 0.5275251, 0.3714496, 0.0003784, 0.1106510,
                0.2783177, 0.4593949, 0.0000000, 0.1623346, 0.3660939, 0.7771987,
                0.1393362, 0.0729797, 0.0814004, 0.4354414,
            ),
            (
                0.3552019, 0.3018147, 0.0141708, 0.1183450, 0.0045826, 0.9857901,
                0.0542590, 0.1270171, 0.6045652, 0.4710213, 0.0007094, 0.1993637,
                0.5302665, 0.6489632, 0.0000000, 0.2361184, 0.5134186, 0.7398339,
                0.2175464, 0.1080314, 0.1188473, 0.5924274,
            ),
        ),
    },
    "triton_3mm": {
        "superficial": (
            "388845cfd2d763945cfa1afdb1a53f048dc76a9e1bb122769266f1fc8312c8a8",
            (
                0.2088882, 0.2782618, 0.0000001, 0.0962079, 0.0003745, 1.2632170,
                0.0416037, 0.1181411, 0.4548615, 0.0648073, 0.0000280, 0.1264705,
                0.0118332, 0.3610376, 0.0000001, 0.1621614, 0.1230874, 0.6673811,
                0.1513793, 0.0502883, 0.0905353, 0.4396760,
            ),
            (
                0.2459391, 0.2956851, 0.0000002, 0.1337848, 0.0003977, 0.9778599,
                0.0580152, 0.1395124, 0.4879955, 0.0683261, 0.0000430, 0.1895027,
                0.0140652, 0.5573036, 0.0000001, 0.2069366, 0.1929789, 0.6963258,
                0.1938374, 0.0652615, 0.1312611, 0.4908870,
            ),
        ),
        "deep": (
            "9716d57c589b55a982ab77a13509cf12bc90aebf5aed6db5e7087ea40585472c",
            (
                0.1163104, 0.1728381, 0.0164492, 0.0000028, 0.0068355, 0.0128279,
                0.0008287, 0.0000001, 0.4213386, 0.4275364, 0.0006005, 0.0019176,
                0.4490449, 0.3443837, 0.0000000, 0.0445345, 0.4099337, 0.0002663,
                0.0506344, 0.0385018, 0.0000000, 0.4022487,
            ),
            (
                0.1225121, 0.1771425, 0.0158741, 0.0000029, 0.0066386, 0.0140796,
                0.0010360, 0.0000001, 0.4147737, 0.4155312, 0.0008696, 0.0024480,
                0.4855022, 0.3680495, 0.0000000, 0.0488064, 0.3788064, 0.0002612,
                0.0527756, 0.0534563, 0.0000000, 0.4059509,
            ),
        ),
        "all": (
            "95186c8e352b9200d6718d1d79e74522dec6aaa2fd74eeb9ac42e716d2f60dbf",
            (
                0.2911419, 0.2823539, 0.0138175, 0.1010197, 0.0061351, 1.3265978,
                0.0437013, 0.1240482, 0.5293391, 0.3759188, 0.0005329, 0.1331302,
                0.3772525, 0.3937398, 0.0000001, 0.1948114, 0.4112704, 0.7007502,
                0.1772790, 0.0839344, 0.0950620, 0.5081957,
            ),
            (
                0.3347672, 0.2853792, 0.0158743, 0.1337862, 0.0070363, 0.9782780,
                0.0580582, 0.1395124, 0.5725882, 0.4268848, 0.0009107, 0.1898128,
                0.4856230, 0.5976632, 0.0000001, 0.2397012, 0.4768575, 0.6963258,
                0.2138821, 0.1172319, 0.1312611, 0.5620264,
            ),
        ),
    },
    "triton_6mm": {
        "superficial": (
            "064bec094dee308e01da79a4ac8ab8cfcc65d4ebce0496e4bb148fb31758f447",
            (
                0.2070743, 0.2774065, 0.0000001, 0.0945282, 0.0003640, 1.2625684,
                0.0408280, 0.1160356, 0.4487386, 0.0635650, 0.0000272, 0.1246158,
                0.0115528, 0.3571500, 0.0000001, 0.1591976, 0.1209429, 0.6624671,
                0.1490853, 0.0493691, 0.0888789, 0.4339723,
            ),
            (
                0.2437137, 0.2945247, 0.0000002, 0.1315217, 0.0003867, 0.9773275,
                0.0569338, 0.1370786, 0.4818627, 0.0670686, 0.0000418, 0.1864617,
                0.0137374, 0.5512894, 0.0000001, 0.2034240, 0.1897493, 0.6921234,
                0.1907283, 0.0640707, 0.1289473, 0.4847181,
            ),
        ),
        "deep": (
            "6cae159d0552c23832b3ca0b061b2577c925fd42e364b4e6f10e4a042eefba1a",
            (
                0.1145882, 0.1705480, 0.0160854, 0.0000027, 0.0066649, 0.0125541,
                0.0008063, 0.0000001, 0.4150806, 0.4206946, 0.0005846, 0.0018670,
                0.4428965, 0.3390344, 0.0000000, 0.0436599, 0.4036611, 0.0002583,
                0.0496037, 0.0377635, 0.0000000, 0.3963300,
            ),
            (
                0.1207371, 0.1748567, 0.0155220, 0.0000028, 0.0064724, 0.0137745,
                0.0010083, 0.0000001, 0.4086680, 0.4093070, 0.0008463, 0.0023828,
                0.4791049, 0.3624582, 0.0000000, 0.0478563, 0.3731231, 0.0002533,
                0.0517101, 0.0524316, 0.0000000, 0.3998968,
            ),
        ),
        "all": (
            "6215004b05b869c2f2b0a302077bee77b072fd2a82b2d45b0daae8357ad7b726",
            (
                0.2882756, 0.2815149, 0.0135118, 0.0992560, 0.0059806, 1.3259169,
                0.0428868, 0.1218374, 0.5222027, 0.3697517, 0.0005188, 0.1311758,
                0.3720875, 0.3896488, 0.0000001, 0.1912742, 0.4050381, 0.6955905,
                0.1744134, 0.0823858, 0.0933228, 0.5015990,
            ),
            (
                0.3313935, 0.2842737, 0.0155221, 0.1315231, 0.0068592, 0.9777436,
                0.0569766, 0.1370786, 0.5656328, 0.4206015, 0.0008863, 0.1867660,
                0.4792255, 0.5913921, 0.0000001, 0.2356155, 0.4698055, 0.6921234,
                0.2104190, 0.1150616, 0.1289473, 0.5550649,
            ),
        ),
    },
    "plex_3mm": {
        "superficial": (
            "0831755797d4a3cfa02f0a5da217bc00a2924dc8986fd96edee07dcd137f6d6c",
            (
                0.2039063, 0.2737280, 0.0000003, 0.0905683, 0.0005027, 1.2296333,
                0.0443371, 0.1159333, 0.4737529, 0.0713112, 0.0000491, 0.1399635,
                0.0137406, 0.3264016, 0.0000001, 0.1378730, 0.1235130, 0.6306561,
                0.1382539, 0.0552998, 0.0946102, 0.4022869,
            ),
            (
                0.2391106, 0.2883642, 0.0000004, 0.1405438, 0.0005430, 0.9720939,
                0.0615240, 0.1427815, 0.4711081, 0.0730585, 0.0000721, 0.1885388,
                0.0157092, 0.5299799, 0.0000002, 0.2030603, 0.2032986, 0.6755056,
                0.1931271, 0.0688777, 0.1346190, 0.4726553,
            ),
        ),
        "deep": (
            "4a76c5563b02bf8bde0e4079b5fbd1358f3dfd736193b33685993f9397bac843",
            (
                0.0888897, 0.1296082, 0.0162988, 0.0000039, 0.0057500, 0.0118062,
                0.0008109, 0.0000001, 0.2986447, 0.3108473, 0.0006602, 0.0019654,
                0.3478972, 0.2168810, 0.0000001, 0.0364856, 0.2931544, 0.0002131,
                0.0380191, 0.0344849, 0.0000000, 0.2977650,
            ),
            (
                0.1170735, 0.1658353, 0.0177911, 0.0000054, 0.0076527, 0.0159649,
                0.0013478, 0.0000002, 0.3854656, 0.3910157, 0.0011451, 0.0029659,
                0.4634998, 0.3447675, 0.0000001, 0.0520143, 0.3543882, 0.0002739,
                0.0555848, 0.0567081, 0.0000000, 0.3776359,
            ),
        ),
        "all": (
            "ca0420d4f1314beca99b24cf0bd0b28f43f1989c66cb1774498593a3462559dc",
            (
                0.2695254, 0.2640225, 0.0162990, 0.0905705, 0.0062528, 1.2300320,
                0.0443780, 0.1159333, 0.5248984, 0.3318601, 0.0007080, 0.1405300,
                0.3480060, 0.3482100, 0.0000002, 0.1621335, 0.3594283, 0.6306561,
                0.1520716, 0.0889755, 0.0946102, 0.4541178,
            ),
            (
                0.3244046, 0.2774125, 0.0177914, 0.1405466, 0.0081957, 0.9728565,
                0.0616127, 0.1427815, 0.5559776, 0.4054773, 0.0012144, 0.1890672,
                0.4637347, 0.5747136, 0.0000003, 0.2377647, 0.4604266, 0.6755056,
                0.2158954, 0.1243611, 0.1346190, 0.5457627,
            ),
        ),
        "retina": (
            "ca0420d4f1314beca99b24cf0bd0b28f43f1989c66cb1774498593a3462559dc",
            (
                0.2695254, 0.2640225, 0.0162990, 0.0905705, 0.0062528, 1.2300320,
                0.0443780, 0.1159333, 0.5248984, 0.3318601, 0.0007080, 0.1405300,
                0.3480060, 0.3482100, 0.0000002, 0.1621335, 0.3594283, 0.6306561,
                0.1520716, 0.0889755, 0.0946102, 0.4541178,
            ),
            (
                0.3244046, 0.2774125, 0.0177914, 0.1405466, 0.0081957, 0.9728565,
                0.0616127, 0.1427815, 0.5559776, 0.4054773, 0.0012144, 0.1890672,
                0.4637347, 0.5747136, 0.0000003, 0.2377647, 0.4604266, 0.6755056,
                0.2158954, 0.1243611, 0.1346190, 0.5457627,
            ),
        ),
    },
    "plex_6mm": {
        "superficial": (
            "964eef70a8179a38dd22522f29c7523e12393d808b0baef0d5a0e547fa20eee6",
            (
                0.2326218, 0.3110066, 0.0000000, 0.0591277, 0.0000712, 1.4114066,
                0.0220973, 0.0860266, 0.5453106, 0.0334686, 0.0000017, 0.1034854,
                0.0048142, 0.4164535, 0.0000000, 0.1936646, 0.0744795, 0.8205196,
                0.1356480, 0.0271155, 0.0745249, 0.5255733,
            ),
            (
                0.2751073, 0.3353736, 0.0000000, 0.0815378, 0.0000709, 0.9947543,
                0.0316397, 0.1083332, 0.5594234, 0.0358914, 0.0000030, 0.1790849,
                0.0058862, 0.6906871, 0.0000000, 0.2146561, 0.1138392, 0.7955662,
                0.1833422, 0.0368793, 0.0997701, 0.5678922,
            ),
        ),
        "deep": (
            "cb767f829788bb98ab9f8c6634e74fc8616da4b978297981c90be499515db242",
            (
                0.1113143, 0.1855857, 0.0051701, 0.0000000, 0.0018608, 0.0036703,
                0.0001333, 0.0000000, 0.4707975, 0.4639714, 0.0000908, 0.0004515,
                0.4040522, 0.3990293, 0.0000000, 0.0183383, 0.4649598, 0.0001435,
                0.0250141, 0.0165462, 0.0000000, 0.4337355,
            ),
            (
                0.1460139, 0.2335070, 0.0064661, 0.0000001, 0.0023519, 0.0053032,
                0.0002133, 0.0000000, 0.5598510, 0.5251289, 0.0001714, 0.0006866,
                0.5859445, 0.4831712, 0.0000000, 0.0257947, 0.5005361, 0.0001787,
                0.0304619, 0.0288933, 0.0000000, 0.5462425,
            ),
        ),
        "all": (
            "8d67ded4c10a8e24e61e190fc313ba9caba8824e686c662b20e08222bd00f79b",
            (
                0.3128234, 0.3060807, 0.0051701, 0.0591277, 0.0019320, 1.4114082,
                0.0220974, 0.0860266, 0.5691932, 0.4690922, 0.0000923, 0.1035277,
                0.4040524, 0.4370842, 0.0000000, 0.2052256, 0.4936193, 0.8205196,
                0.1449739, 0.0409713, 0.0745249, 0.5465812,
            ),
            (
                0.3786714, 0.3298169, 0.0064661, 0.0815378, 0.0024228, 0.9947590,
                0.0316399, 0.1083332, 0.6300119, 0.5267407, 0.0001742, 0.1791018,
                0.5859454, 0.7060407, 0.0000000, 0.2315784, 0.5457718, 0.7955662,
                0.1905816, 0.0623812, 0.0997701, 0.6164201,
            ),
        ),
        "retina": (
            "8d67ded4c10a8e24e61e190fc313ba9caba8824e686c662b20e08222bd00f79b",
            (
                0.3128234, 0.3060807, 0.0051701, 0.0591277, 0.0019320, 1.4114082,
                0.0220974, 0.0860266, 0.5691932, 0.4690922, 0.0000923, 0.1035277,
                0.4040524, 0.4370842, 0.0000000, 0.2052256, 0.4936193, 0.8205196,
                0.1449739, 0.0409713, 0.0745249, 0.5465812,
            ),
            (
                0.3786714, 0.3298169, 0.0064661, 0.0815378, 0.0024228, 0.9947590,
                0.0316399, 0.1083332, 0.6300119, 0.5267407, 0.0001742, 0.1791018,
                0.5859454, 0.7060407, 0.0000000, 0.2315784, 0.5457718, 0.7955662,
                0.1905816, 0.0623812, 0.0997701, 0.6164201,
            ),
        ),
    },
}
# fmt: on
# The twenty pixels, as rows and columns of a picture of 100 pixels a side.
PIXELS_HELD = [((37 * number + 11) % 100, (53 * number + 29) % 100) for number in range(20)]


def test_every_preset_without_the_later_forms_has_its_picture_held() -> None:
    """Six presets have the later forms off, and the shot of each stands in the table
    above: a preset that is added with these forms off needs its shot there, and one that
    has a form on is no preset whose picture was the same before there was that form."""
    of_the_later = {
        name: {
            form: value
            for form, value in forms_of(device).items()
            if form in forms_that_are_off()
        }
        for name, device in PRESETS.items()
    }
    assert list(SHOTS_BEFORE_THE_FORMS) == [
        name for name in PRESETS if of_the_later[name] == forms_that_are_off()
    ]
    assert len(SHOTS_BEFORE_THE_FORMS) == 6


@pytest.mark.parametrize("name", list(SHOTS_BEFORE_THE_FORMS))
def test_the_forms_change_no_picture_of_a_preset(eye: Tables, name: str) -> None:
    """Every preset keeps the forms with which its numbers were set, so its pictures
    are the pictures that it gave before it had a form to choose. They are also the
    pictures that the chain gave before it had reflectance, static noise and tails:
    the scan with speckle and nothing else passes through those steps as it is."""
    held = SHOTS_BEFORE_THE_FORMS[name]
    rows, columns = (list(axis) for axis in zip(*PIXELS_HELD))

    shot = acquire(build_scene(*eye, FLAT, small(name)), 1, CORE)

    assert list(shot.images) == list(held)
    for slab, (digest, of_linear, of_clean) in held.items():
        for part, numbers in (("linear", of_linear), ("clean", of_clean)):
            array = getattr(shot, part)[slab]
            found = [
                array.mean(dtype=np.float64),
                array.std(dtype=np.float64),
                *array[rows, columns],
            ]
            assert found == pytest.approx(list(numbers), abs=1e-6), (slab, part)
        picture = shot.images[slab]
        assert picture.dtype == np.uint8 and picture.shape == (100, 100)
        assert hashlib.sha256(picture.tobytes()).hexdigest() == digest, (
            f"The picture of the slab {slab!r} is not the picture that this preset gave "
            "before it had its forms, though its numbers are the same to 1e-6: the "
            "chain builds it otherwise, or a numerical library rounds a pixel to another "
            "grey level (see SHOTS_BEFORE_THE_FORMS)."
        )


@pytest.mark.parametrize("name", ["angiovue_3mm", "triton_3mm", "plex_3mm"])
def test_a_step_with_nothing_to_add_leaves_every_array_as_it_is(
    eye: Tables, name: str
) -> None:
    """Reflectance, static noise and tails leave the core of the chain as it is: a scan
    in which one of them runs and has nothing to add gives, bit for bit, the arrays of
    the scan with speckle and nothing else. Tails of the weight 0; the static noise of
    zones without a level; a scan as a whole that is weaker or stronger, which moves
    the noise alone while the reflectance stays above the level at which a device loses
    its signal; and the direction of a tilt that the scan does not have."""
    device = small(name)
    core = acquire(build_scene(*eye, FLAT, device), 1, CORE)
    silent = tuple(dataclasses.replace(zone, scale=0.0, offset=0.0) for zone in device.noise)
    cases = {
        "tails without a weight": (
            dataclasses.replace(device, tail_weight=0.0),
            dataclasses.replace(CORE, tails=1.0),
        ),
        "noise without a level": (
            dataclasses.replace(device, noise=(silent[0], silent[1])),
            dataclasses.replace(CORE, background=1.0),
        ),
        "a weaker scan": (device, dataclasses.replace(CORE, signal=-0.2)),
        "a stronger scan": (device, dataclasses.replace(CORE, signal=0.15)),
        "a direction without a tilt": (device, dataclasses.replace(CORE, tilt_angle=2.0)),
    }

    for case, (of_case, scan) in cases.items():
        shot = acquire(build_scene(*eye, FLAT, of_case), 1, scan)
        assert digests(shot) == digests(core), case
        assert shot.record["white"] == core.record["white"], case
        for mask in ("replica", "replica_left", "removed_flow"):
            assert not any(found.any() for found in shot.record[mask].values()), case
    # where the device removes projections, the picture before the removal is the
    # picture: nothing was there to remove
    assert list(core.raw) == [slab for slab, rule in device.slabs.items() if rule.removal]
    for slab, picture in core.raw.items():
        assert np.array_equal(picture, core.images[slab])


def test_the_numbers_of_a_shot_that_are_held_tell_one_shot_from_another(eye: Tables) -> None:
    """What is held of a shot is enough to see a change: another seed, another speckle
    and another preset each move the numbers by far more than they are held to."""
    made = build_scene(*eye, FLAT, small())
    rows, columns = (list(axis) for axis in zip(*PIXELS_HELD))
    of_linear = np.array(SHOTS_BEFORE_THE_FORMS["angiovue_3mm"]["superficial"][1])
    others = (
        acquire(made, 2, CORE),
        acquire(made, 1, dataclasses.replace(CORE, speckle=1.01)),
        acquire(build_scene(*eye, FLAT, small(looks_rule="at_least_one")), 1, CORE),
        acquire(build_scene(*eye, FLAT, small(look_law="weibull")), 1, CORE),
    )

    # of the twenty pictures that are held eighteen differ: the picture of the whole retina
    # of a PLEX Elite is that of both complexes, since this eye has no vessel below them
    held = [digest for of in SHOTS_BEFORE_THE_FORMS.values() for digest, _, _ in of.values()]
    assert (len(held), len(set(held))) == (20, 18)
    for other in others:
        array = other.linear["superficial"]
        found = np.array([array.mean(), array.std(), *array[rows, columns]], dtype=float)
        assert np.abs(found - of_linear).max() > 1e-3
        assert (np.abs(found - of_linear) > 1e-5).sum() >= 10


def speckle_factor(device: Preset, lumen_um: float, depths_um: Sequence[float]) -> float:
    """The speckle factor of a level vessel that lies alone in the field: the mean of
    the speckled flow over the mean of the noise-free signal of the projection of all
    slabs, at the A-scans on its axis, over the depths, both volumes and eight seeds."""
    factors = []
    for depth in depths_um:
        made = build_scene(
            *network([vessel((0.0, 0.005), 0.0, lumen_um, depth)]), FLAT, device
        )
        for volume in (0, 1):
            sampled = cells_at_a_scans(made, device.beam_fwhm_um, volume)
            for seed in range(1, 9):
                found = project(made, sampled, seed, volume, device.speckle_cv, ["all"])
                on_axis = (49, slice(10, 90))
                factors.append(
                    found.flow["all"][on_axis].mean() / found.clean["all"][on_axis].mean()
                )
    return float(np.mean(factors))


@pytest.mark.parametrize(
    "law, speckle_cv, rule, on_axis, rendered, by_the_gains",
    [
        ("lognormal", 0.45, "plus_one", 2.3, 0.697, 0.740),
        ("lognormal", 0.45, "at_least_one", 1.3, 0.604, 0.625),
        ("weibull", 0.60, "plus_one", 2.3, 0.666, 0.713),
        ("weibull", 0.60, "at_least_one", 1.3, 0.553, 0.574),
    ],
)
def test_a_capillary_against_a_wide_vessel_under_each_form_of_a_look(
    law: str,
    speckle_cv: float,
    rule: str,
    on_axis: float,
    rendered: float,
    by_the_gains: float,
) -> None:
    """How bright the speckle makes a capillary of 6.5 um against a vessel of 60 um, at
    twenty depths within a cell. The forms of a look move it by a fifth, which is why a
    preset changes none of them alone. The chain renders a little less than the
    quotient of the gains of the looks under the axis of the capillary (2.3 by the one
    rule, 1.3 by the other) and of the looks that an A-scan sees: the beam averages the
    looks over the width of the lumen, and the largest value is taken over two cells of
    unequal signal. The first of the four numbers was measured before a preset had its
    forms."""
    device = small(look_law=law, speckle_cv=speckle_cv, looks_rule=rule)

    capillary = speckle_factor(device, 6.5, [60.0 + 0.25 * step for step in range(20)])
    wide = speckle_factor(device, 60.0, [66.0])

    assert wide == pytest.approx(plateau_gain(device), rel=0.02)
    assert capillary / wide == pytest.approx(rendered, abs=0.02)
    seen, pairs = device.looks_max, device.speckle_pairs
    held = UNDER_NOTICE[device.name]
    assert (seen, pairs) == (held["looks_max"], held["speckle_pairs"])
    of_gains = looks_gain(speckle_cv, on_axis, law, pairs) / looks_gain(
        speckle_cv, seen, law, pairs
    )
    assert of_gains == pytest.approx(by_the_gains, abs=0.001)
    assert 0.01 < of_gains - capillary / wide < 0.06


@pytest.mark.parametrize(
    "forms, unit",
    [
        ({"look_law": "weibull", "speckle_cv": 0.60}, 1.961),
        ({"look_law": "weibull", "speckle_cv": 0.35, "speckle_pairs": 3}, 1.536),
        ({"speckle_depth_um": 11.0}, 1.54),
        ({"look_law": "weibull", "speckle_cv": 0.60, "speckle_depth_um": 11.0}, 1.72),
        ({"looks_rule": "at_least_one"}, None),
    ],
)
def test_a_wide_vessel_reads_the_unit_of_its_picture_under_every_form(
    forms: dict[str, Any], unit: float | None
) -> None:
    """Whatever the law of a look, the pairs of a look, the rule of the looks and the
    correlation of the speckle along depth: a picture is in units of the plateau of its
    own wide vessels, which read one V along their axes. No unit is given where the
    form leaves the unit of the preset as it is."""
    device = dataclasses.replace(PRESETS["angiovue_3mm"], **forms)
    unit = UNIT_V[device.name] if unit is None else unit
    made, rows, _ = wide_vessels_of(device)
    along_axes = np.zeros(len(rows))

    for seed in range(1, 5):
        shot = acquire(made, seed, CORE, ["superficial"])
        along_axes += shot.linear["superficial"][rows, 20:-20].mean(axis=1) / 4

    assert (
        shot.record["plateau_gain"] == plateau_gain(device) == pytest.approx(unit, abs=0.01)
    )
    assert along_axes == pytest.approx(np.ones(len(rows)), abs=0.02)
    assert along_axes.mean() == pytest.approx(1.0, abs=0.01)
    assert shot.record["forms"]["look_law"] == device.look_law


def reference_column(device: Preset, speckle: float = 1.0) -> float:
    """The unit V of a preset whose speckle is correlated along depth, by its rule: the
    mean over 200,000 A-scans of the largest speckle over the cells of a lumen of 60 um
    from its top down. A cell holds 1 + 5 / 60 looks, or 1 by the other rule of the
    looks, and an A-scan sees of them what ``looks_max`` leaves, cell after cell."""
    shape = (1, 200_000)
    in_a_cell = 1.0 + 5.0 / 60.0 if device.looks_rule == "plus_one" else 1.0
    largest, cell, left = np.zeros(shape), 0, device.looks_max
    while left > 0:
        normals = speckle_normals(0, "plateau", 0, cell, shape, 0.0, device.speckle_depth_um)
        seen = np.full(shape, min(in_a_cell, left))
        look = largest_look(
            normals, seen, device.speckle_cv * speckle, device.look_law, device.speckle_pairs
        )
        largest = np.maximum(largest, look)
        cell, left = cell + 1, device.looks_max - (cell + 1) * in_a_cell
    assert cell == 8 or device.looks_max != 8
    return float(largest.mean())


def test_the_unit_of_a_picture_with_a_speckle_that_is_correlated_along_depth() -> None:
    """Looks that are correlated from cell to cell give a projection fewer independent
    values, and the largest of them is lower: the unit V is then the plateau of a
    reference lumen, and no longer the expected largest of independent looks."""
    device = PRESETS["angiovue_3mm"]
    independent = looks_gain(device.speckle_cv, device.looks_max)
    assert plateau_gain(device) == independent
    assert independent == looks_gain(device.speckle_cv, device.looks_max, "lognormal", 1)
    assert independent == pytest.approx(UNIT_V[device.name], abs=0.001)
    assert device.speckle_depth_um == 0.0

    units = {}
    for depth_um in (1.0, 5.0, 11.0, 18.0, 40.0):
        correlated = dataclasses.replace(device, speckle_depth_um=depth_um)
        units[depth_um] = plateau_gain(correlated)
        # the rule a second time, on the numbers of the stream of the plateau
        assert units[depth_um] == pytest.approx(reference_column(correlated), rel=1e-12)

    # over less than a cell there is no correlation: the gain, within the error of a
    # mean over 200,000 columns; from there on the unit falls with the correlation
    assert units[1.0] == pytest.approx(independent, abs=0.004) and units[1.0] != independent
    assert independent - 0.01 > units[5.0] > units[11.0] > units[18.0] > units[40.0] > 1.2
    # against numbers from outside the construction: model volumes, and two other
    # implementations of the rule
    assert units[11.0] == pytest.approx(1.54, abs=0.02)
    assert units[18.0] == pytest.approx(1.41, abs=0.02)
    weibull = dataclasses.replace(device, look_law="weibull", speckle_cv=0.60)
    assert plateau_gain(weibull) == pytest.approx(1.961, abs=0.001)
    for depth_um, unit in ((11.0, 1.72), (18.0, 1.55)):
        correlated = dataclasses.replace(weibull, speckle_depth_um=depth_um)
        assert plateau_gain(correlated) == pytest.approx(unit, abs=0.02)
        assert plateau_gain(correlated) == pytest.approx(
            reference_column(correlated), rel=1e-12
        )
    # the unit follows the speckle of a scan, the pairs of a look and the rule of the
    # looks, each of which gives a column of its own
    eleven = dataclasses.replace(device, speckle_depth_um=11.0)
    assert plateau_gain(eleven, 1.25) == pytest.approx(
        reference_column(eleven, 1.25), rel=1e-12
    )
    assert plateau_gain(eleven, 1.25) > units[11.0] > plateau_gain(eleven, 0.8) > 1.0
    assert plateau_gain(eleven, 0.0) == 1.0
    other_rule = dataclasses.replace(eleven, looks_rule="at_least_one")
    assert plateau_gain(other_rule) == pytest.approx(reference_column(other_rule), rel=1e-12)
    assert plateau_gain(other_rule) != units[11.0]
    three_pairs = dataclasses.replace(
        weibull, speckle_cv=0.35, speckle_pairs=3, speckle_depth_um=11.0
    )
    assert plateau_gain(three_pairs) == pytest.approx(
        reference_column(three_pairs), rel=1e-12
    )
    above = looks_gain(0.35, three_pairs.looks_max, "weibull", 3)
    assert 1.2 < plateau_gain(three_pairs) < above - 0.05
    # twelve looks are seen in a column of twelve cells by the one rule, of which the
    # last is seen in part, and of twelve by the other
    twelve = dataclasses.replace(eleven, looks_max=12.0)
    assert plateau_gain(twelve) == pytest.approx(reference_column(twelve), rel=1e-12)
    assert units[11.0] < plateau_gain(twelve) < looks_gain(device.speckle_cv, 12)
    # without a limit on the looks there is no unit, with or without the correlation
    assert plateau_gain(dataclasses.replace(eleven, looks_max=math.inf)) == math.inf
    # and none for a correlation that no acquisition takes, or for a column of blood
    # that is taller than a scene: both are refused before anything is drawn
    for depth_um in (500.5, 1e12):
        with pytest.raises(
            ValueError,
            match="'speckle_depth_um' of the preset 'angiovue_3mm' is .* 0 to 500 um",
        ):
            plateau_gain(dataclasses.replace(device, speckle_depth_um=depth_um))
    with pytest.raises(ValueError, match="looks_max = 1e\\+06 looks, which is taller than"):
        plateau_gain(dataclasses.replace(eleven, looks_max=1e6))
    assert plateau_gain(dataclasses.replace(device, speckle_depth_um=1e12), 0.0) == 1.0
    # a depth below 0 is no depth, and is not read as no correlation: it is refused
    # whatever the speckle of the scan, by the same sentence
    below = dataclasses.replace(device, speckle_depth_um=-1.0)
    for speckle in (1.0, 0.0):
        with pytest.raises(
            ValueError,
            match=r"'speckle_depth_um' of the preset 'angiovue_3mm' is -1\.0; the unit V "
            r"of a picture takes 0 to 500 um\.",
        ):
            plateau_gain(below, speckle)


def test_the_unit_of_a_picture_is_the_same_number_in_a_fresh_process() -> None:
    script = "\n".join(
        [
            "import dataclasses",
            "from vivarium_eye_vessels.octa.presets import PRESETS, plateau_gain",
            "device = PRESETS['triton_3mm']",
            "for depth_um in (11.0, 18.0):",
            "    made = dataclasses.replace(device, speckle_depth_um=depth_um)",
            "    print(plateau_gain(made).hex(), plateau_gain(made, 1.1).hex())",
        ]
    )

    printed = subprocess.run(
        [sys.executable, "-c", script],
        check=True,
        capture_output=True,
        text=True,
        env=os.environ,
    ).stdout.split()

    here = []
    for depth_um in (11.0, 18.0):
        made = dataclasses.replace(PRESETS["triton_3mm"], speckle_depth_um=depth_um)
        here += [plateau_gain(made).hex(), plateau_gain(made, 1.1).hex()]
    assert printed == here and len(set(here)) == 4


def test_the_unit_of_the_longest_correlation_is_made_cell_by_cell() -> None:
    """At 500 um, the longest correlation that an acquisition takes, a cell is a mean
    over 170 cells to either side: the 348 cells of a column of 200,000 A-scans would
    be half a gigabyte at once. The column is made one cell at a time."""
    device = dataclasses.replace(PRESETS["plex_6mm"], speckle_depth_um=500.0)
    tracemalloc.start()
    try:
        unit = plateau_gain(device, 1.07)
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()

    assert peak < 100 * MB
    # cells so far alike have almost one look between them
    assert 1.0 < unit < 1.1 < plateau_gain(dataclasses.replace(device, speckle_depth_um=40.0))


def test_a_network_gives_the_same_shot_under_either_table_of_roles(
    scene_of_eye: Scene,
) -> None:
    """The chain reads no role of a piece: a network that was written with the twelve
    roles gives, read with the thirteen, every array of the shot of the same pieces,
    and so the other way round."""
    reference = digests(acquire(scene_of_eye, 3, CORE))
    for written_under, read_under in (("twelve", "thirteen"), ("thirteen", "twelve")):
        with pytest.MonkeyPatch.context() as patch:
            names = with_roles(patch, written_under)
            tables = little_eye()
        assert tables[2]["roles"] == list(names)
        with pytest.MonkeyPatch.context() as patch:
            with_roles(patch, read_under)
            shot = acquire(build_scene(*tables, FLAT, small()), 3, CORE)
        assert digests(shot) == reference, (written_under, read_under)


# ----------------------------------------------------------------------------
# vessels and slabs
# ----------------------------------------------------------------------------
def test_a_vessel_whose_lumen_reaches_two_slabs_is_in_both_pictures() -> None:
    """A vessel of 20 um whose axis lies 100 um deep, 2 um above the bound between the
    superficial and the deep slab of a flat retina."""
    device = small()
    made = build_scene(*level_vessels(device, [20.0], [100.0], [50], kind=VEIN), FLAT, device)

    shot = acquire(made, 1, QUIET)

    assert (
        made.slabs["superficial"].bottom_um[0, 0] == made.slabs["deep"].top_um[0, 0] == 102.0
    )
    for slab in ("superficial", "deep", "all"):
        assert shot.clean[slab][50, 20:-20].min() > 0.8, slab
        assert shot.clean[slab][35].max() == 0.0
        assert shot.record["counts"]["lumen_unseen"][slab] == 0.0
    # every cell of its lumen is in one of the two, and all are in the slab of both
    assert shot.record["counts"]["lumen_outside_slabs"] == 0.0
    both = np.maximum(shot.clean["superficial"], shot.clean["deep"])
    assert (shot.clean["all"] >= both - 1e-6).all() and shot.clean["all"].max() < 1.0


@pytest.fixture(scope="module")
def under_a_trunk() -> Scene:
    """A level vessel of 80 um whose top lies 6 um under the inner limiting membrane,
    a capillary 150 um deep right under its axis, and another capillary at that depth
    with nothing above it. The preset has a slab more: ``below``, which begins 50 um
    under the membrane."""
    rules = PRESETS["angiovue_3mm"].slabs
    below = SlabRule(top=("NFL_GCL", 20.0), bottom=("OPL_ONL", 9.0), removal=False, gain=1.0)
    device = small(slabs={**rules, "below": below})
    tables = level_vessels(device, [80.0, 6.5, 6.5], [46.0, 150.0, 150.0], [35, 35, 80])
    return build_scene(*tables, FLAT, device)


def test_a_slab_under_the_looks_that_are_seen_shows_nothing_of_a_trunk(
    under_a_trunk: Scene,
) -> None:
    made = under_a_trunk
    assert made.slabs["below"].top_um[0, 0] == 50.0

    quiet = acquire(made, 1, QUIET)
    speckled = [acquire(made, seed, CORE) for seed in (1, 2)]

    # the lumen of the trunk reaches from 6 to 86 um and is in the lumen of both slabs
    assert made.slabs["below"].lumen[4 * 35 + 2, 200] == 255
    assert made.slabs["superficial"].lumen[4 * 35 + 2, 200] == 255
    # an A-scan sees the first looks of the trunk, as many as the preset sees, and they
    # lie above 50 um: over its axis the superficial picture reads one V, and the slab
    # below reads nothing
    over_axis = (35, slice(20, -20))
    assert quiet.clean["superficial"][over_axis].min() > 0.99
    assert np.mean(
        [shot.linear["superficial"][over_axis].mean() for shot in speckled]
    ) == pytest.approx(1.0, abs=0.04)
    for shot in (quiet, *speckled):
        assert shot.linear["below"][over_axis].max() < 0.02
        assert shot.linear["deep"][over_axis].max() < 0.02
    # beside the axis, where the lumen is less high, the slab below sees its lower part
    assert quiet.clean["below"][35 - 3, 50] > 0.3
    # the capillary under the trunk is in no picture; the one beside it is in the
    # pictures of the slabs that hold it
    for slab in ("deep", "all", "below"):
        assert quiet.clean[slab][80, 20:-20].min() > 0.5, slab
    assert quiet.clean["deep"][35, 20:-20].max() < 0.02
    assert quiet.clean["all"][35, 20:-20].min() > 0.99
    without = level_vessels(made.preset, [80.0, 6.5], [46.0, 150.0], [35, 80])
    trunk_alone = acquire(build_scene(*without, FLAT, made.preset), 1, QUIET)
    for slab in made.preset.slabs:
        assert np.array_equal(trunk_alone.clean[slab], quiet.clean[slab]), slab


def test_a_trunk_leaves_its_tail_in_the_slabs_under_it(under_a_trunk: Scene) -> None:
    """With tails the slab that begins under the looks of the trunk reads the tail
    weight of the preset over its axis, in units of V: the tail is the largest of the
    looks that an A-scan sees above the slab, with a speckle of its own, times that
    weight. The deep slab, from which the device removes projections, reads what the
    removal leaves of it. A slab from the inner surface has no tail, and the capillary
    under the trunk is in no picture."""
    made = under_a_trunk
    device = made.preset
    over_axis = (35, slice(20, -20))
    held = UNDER_NOTICE[device.name]
    assert device.tail_weight == held["tail_weight"]
    assert device.removal_residue == held["removal_residue"]
    assert device.slabs["deep"].removal and not device.slabs["below"].removal

    shots = [acquire(made, seed, WITH_TAILS) for seed in range(1, 9)]
    without_tails = [acquire(made, seed, CORE) for seed in range(1, 9)]

    over = {
        slab: float(np.mean([shot.linear[slab][over_axis].mean() for shot in shots]))
        for slab in device.slabs
    }
    print(f"\nover the axis of the trunk, of V: {over}")
    assert over["below"] == pytest.approx(device.tail_weight, rel=0.05)
    assert over["deep"] == pytest.approx(
        device.removal_residue * device.tail_weight, rel=0.05
    )
    for shot, core in zip(shots, without_tails):
        # the tail of a scan is the residue of it at every place where the slab has no
        # flow of its own, and the two are one speckle
        assert shot.linear["deep"][over_axis] == pytest.approx(
            device.removal_residue * shot.linear["below"][over_axis], rel=1e-5
        )
        assert shot.record["replica"]["deep"][over_axis].all()
        assert shot.record["replica_left"]["deep"][over_axis].all()
        assert not shot.record["removed_flow"]["deep"].any()
        # the slabs from the inner surface are the slabs of the scan without tails
        for slab in ("superficial", "all"):
            assert np.array_equal(shot.linear[slab], core.linear[slab]), slab
            assert not shot.record["replica"][slab].any()
        # and the capillary beside the trunk, over which nothing lies, is as it was
        assert np.array_equal(shot.linear["deep"][70:90], core.linear["deep"][70:90])
        assert not shot.record["replica"]["deep"][70:90].any()
    # the capillary under the trunk is in no picture: the scene without it gives the
    # pictures of the scene with it
    without = level_vessels(device, [80.0, 6.5], [46.0, 150.0], [35, 80])
    trunk_alone = acquire(build_scene(*without, FLAT, device), 1, WITH_TAILS)
    for slab in device.slabs:
        assert np.array_equal(trunk_alone.linear[slab], shots[0].linear[slab]), slab
        assert np.array_equal(trunk_alone.images[slab], shots[0].images[slab]), slab


def test_a_vessel_between_two_slabs_is_in_neither_picture_but_for_its_copy() -> None:
    """Three level arteries lie above the place at which the superficial slab ends, between
    that and the place at which the deep one begins, and below both. The one between is in
    the picture of neither, with noise and without, and in those of the slabs that reach
    over it. The tail of the deep slab is made of every cell above its top, so that each of
    the two vessels above it has its copy there, the one between as the one that the
    superficial slab shows; and the removal of projections leaves its share of either. Of
    the lumen under the beam a third lies in none of the two slabs."""
    device = with_tissue_between(small("plex_3mm", smooth_px=0.0))
    rows = {"higher": 20, "between": 50, "deeper": 80}
    tables = level_vessels(device, [20.0] * 3, [45.0, 105.0, 150.0], list(rows.values()))
    made = build_scene(*tables, FLAT, device)
    still = Acquisition(speckle=0.0, background=0.0, motion=0.0)
    shot = acquire(made, 5, still)
    speckled = acquire(made, 5, WITH_TAILS)

    seen = {"superficial": ["higher"], "deep": ["deeper"], "all": [*rows], "retina": [*rows]}
    for slab, held in seen.items():
        for name, row in rows.items():
            for pictures in (shot.clean, speckled.clean):
                if name in held:
                    assert pictures[slab][row].min() > 0.9, (slab, name)
                else:
                    assert not pictures[slab][row].any(), (slab, name)
    assert not speckled.linear["superficial"][rows["between"]].any()
    # the copies of the deep slab: as much as the removal leaves of the weight of a tail
    left = device.removal_residue * device.tail_weight
    for name in ("higher", "between"):
        copy_of_it = shot.linear["deep"][rows[name]]
        assert copy_of_it == pytest.approx(left * shot.clean["all"][rows[name]], rel=1e-6)
        assert speckled.linear["deep"][rows[name]].min() > 0.0
        assert speckled.record["replica"]["deep"][rows[name]].all()
    assert not speckled.record["replica"]["deep"][rows["deeper"]].any()

    outside = {
        slabs: acquire(made, 5, QUIET, list(slabs)).record["counts"]["lumen_outside_slabs"]
        for slabs in (("superficial", "deep"), ("superficial",), ("superficial", "all"))
    }
    assert list(outside.values()) == pytest.approx([1 / 3, 2 / 3, 0.0], abs=1e-3)


def test_in_a_fovea_without_inner_layers_the_superficial_picture_is_its_noise() -> None:
    """Where the layers above the border by which the superficial slab ends are missing,
    that slab has no thickness. Its picture shows no vessel of the tissue there, and the
    noise of the inner zone, which has its least number of cells and goes to the slab whose
    rule holds its rule. A vessel in the tissue below is in the slab of both complexes, and
    so is that noise; the deep slab, which begins further down, shows neither."""
    missing = {"NFL_GCL": 0.0, "GCL_IPL": 0.0, "IPL_INL": 2.0, "INL_OPL": 4.0}
    device = with_tissue_between(small("plex_3mm", smooth_px=0.0))
    silent = dataclasses.replace(device.noise[1], scale=1e-9, offset=0.0)
    device = dataclasses.replace(device, noise=(device.noise[0], silent))
    tables = level_vessels(device, [20.0], [40.0], [50])
    surfaces = flat({**FLAT_DEPTHS_UM, **missing})
    made = build_scene(*tables, surfaces, device)
    assert not made.slabs["superficial"].thickness_um.any()

    shot = acquire(made, 5, Acquisition(speckle=0.0, tails=0.0, motion=0.0))

    noise = shot.linear["superficial"]
    assert not shot.clean["superficial"].any() and not shot.clean["deep"].any()
    assert noise.min() >= 0.0 and noise.mean() == pytest.approx(
        device.noise[0].offset, rel=0.05
    )
    assert shot.linear["all"][:40] == pytest.approx(noise[:40], abs=1e-6)
    assert shot.linear["all"][50].min() > 0.9 > noise[50].max()
    assert shot.linear["deep"].max() < 1e-6


def test_the_record_counts_the_lumen_that_no_slab_holds_and_that_no_a_scan_sees(
    under_a_trunk: Scene,
) -> None:
    made = under_a_trunk
    grid = made.grid
    # the lumen under the beam, cell by cell: what the cells of the scene hold of it
    by_cell = {
        int(k): float(made.cell(int(k)).cover[32:-32, 32:-32].sum(dtype=np.float64))
        for k in grid.k_top + np.flatnonzero(made.occupied)
    }
    total = sum(by_cell.values())
    above_102 = sum(amount for k, amount in by_cell.items() if 5 * k + 2.5 < 102.0)

    whole = acquire(made, 1, QUIET, ["superficial", "deep"])
    upper = acquire(made, 1, QUIET, ["superficial"])
    lower = acquire(made, 1, QUIET, ["deep"])

    # the two slabs hold every lumen; the superficial one alone leaves the two
    # capillaries out, and the deep one alone the trunk
    assert whole.record["counts"]["lumen_outside_slabs"] == 0.0
    # (the record counts the lumen as the A-scans find it under the beam, which for a
    # capillary along a row of the pattern is up to a tenth more than its share)
    assert upper.record["counts"]["lumen_outside_slabs"] == pytest.approx(
        1 - above_102 / total, rel=0.1
    )
    assert lower.record["counts"]["lumen_outside_slabs"] == pytest.approx(
        above_102 / total, rel=0.01
    )
    assert 0.015 < upper.record["counts"]["lumen_outside_slabs"] < 0.1
    # of the trunk the lower part is not seen: under its axis fewer than half of its
    # 17 looks are
    unseen = whole.record["counts"]["lumen_unseen"]
    assert 0.3 < unseen["superficial"] < 0.55
    # and of the deep slab the capillary under the trunk, one of two alike
    assert unseen["deep"] == pytest.approx(0.5, abs=0.02)
    assert whole.record["counts"]["lumen_fraction"] == {
        slab: made.counts["lumen_fraction"][slab] for slab in ("superficial", "deep")
    }
    assert (
        whole.record["counts"]["segments_without_speed"]
        == made.counts["segments_without_speed"]
    )
    assert whole.record["counts"]["segments_with_speed_0"] == 0


def test_the_unseen_lumen_of_a_scan_is_the_mean_over_its_volumes() -> None:
    """A capillary right under the axis of a vessel of 36 um, both along x, as a device
    scans that merges two volumes and whose beam travels three pitches during an
    A-scan. The volume that scans fast along the vessels has a beam that is narrow
    across them: an A-scan over the axis finds every look that it sees in the vessel,
    and of the capillary under it most is not seen. The volume that scans fast across
    the vessels has a beam that is wide across them and finds fewer looks of blood over
    the axis: it sees the capillary whole. The record gives the mean of the two."""
    device = small(scan_duty=3.0)
    assert device.volumes == 2 and device.looks_max == UNDER_NOTICE[device.name]["looks_max"]
    tables = level_vessels(device, [36.0, 6.5], [24.0, 150.0], [50, 50])
    made = build_scene(*tables, FLAT, device)

    of_volume = []
    for volume in (0, 1):
        sampled = cells_at_a_scans(made, device.beam_fwhm_um, volume)
        found = project(made, sampled, 1, volume, 0.0, ["superficial", "deep"])
        of_volume.append(
            {slab: found.unseen[slab] / found.lumen[slab] for slab in found.lumen}
        )
    record = acquire(made, 1, QUIET, ["superficial", "deep"]).record["counts"]

    assert of_volume[0]["deep"] > 0.8 and of_volume[1]["deep"] < 0.05
    assert of_volume[0]["superficial"] > 0.03 > 0.005 > of_volume[1]["superficial"]
    for slab in ("superficial", "deep"):
        mean = (of_volume[0][slab] + of_volume[1][slab]) / 2
        assert record["lumen_unseen"][slab] == pytest.approx(mean, rel=1e-12), slab
        assert record["lumen_unseen"][slab] != pytest.approx(of_volume[0][slab], rel=0.2)
    # a device with one volume has the share of that volume
    alone = build_scene(*tables, FLAT, small(scan_duty=3.0, volumes=1))
    assert acquire(alone, 1, QUIET, ["deep"]).record["counts"]["lumen_unseen"][
        "deep"
    ] == pytest.approx(of_volume[0]["deep"], rel=1e-12)


def test_a_vessel_above_the_inner_surface_is_in_the_superficial_picture() -> None:
    """A vessel 40 um above the inner limiting membrane of the layer model and one 400
    um below it are both inside the depth axis; the first is in the superficial
    picture, the second in none."""
    device = small()
    tables = level_vessels(device, [20.0, 20.0], [-40.0, 400.0], [30, 70])
    made = build_scene(*tables, FLAT, device)
    assert made.grid.k_top <= -10 and made.grid.k_bottom >= 82

    quiet, speckled = acquire(made, 3, QUIET), acquire(made, 3, CORE)

    assert quiet.clean["superficial"][30, 20:-20].min() > 0.85
    assert quiet.clean["all"][30, 20:-20].min() > 0.85
    assert speckled.images["superficial"][30, 20:-20].min() > 40
    for slab in made.preset.slabs:
        assert quiet.clean[slab][70].max() == 0.0 and speckled.images[slab][70].max() == 0
    assert quiet.record["counts"]["lumen_outside_slabs"] == pytest.approx(0.5, abs=0.01)


# ----------------------------------------------------------------------------
# the motion of a scan
# ----------------------------------------------------------------------------
def cells_of_the_whole_grid(
    made: Scene, width_um: float, volume: int, shift: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The cells of a volume as its A-scans read them through their shifts, by the rule:
    the three maps of every cell that holds lumen, laid under the beam on the whole
    fine grid, and read by every A-scan as the mean of the four fine pixels that meet
    at the place to which it is displaced, sx fine columns to the right of its own and
    sy fine rows above it. The looks are the third map over the second, where the beam
    finds lumen."""
    grid, device = made.grid, made.preset
    across, along = beam_sigmas_px(device, width_um)
    sigmas = (across, along) if volume == 0 else (along, across)
    first = 32 + 4 * np.arange(grid.a_scans) + 1
    rows = first[:, None] - shift[..., 1]
    columns = first[None, :] + shift[..., 0]
    cells = grid.k_top + np.flatnonzero(made.occupied)
    shape = (len(cells), grid.a_scans, grid.a_scans)
    signal, lumen, looks = (np.zeros(shape, dtype=np.float32) for _ in range(3))
    for number, k in enumerate(cells):
        read = [
            0.25
            * (
                fine[rows, columns]
                + fine[rows + 1, columns]
                + fine[rows, columns + 1]
                + fine[rows + 1, columns + 1]
            )
            for fine in cell_under_beam(made.cell(int(k)), sigmas, device.overlap_b)
        ]
        signal[number], lumen[number] = read[0], read[1]
        np.divide(read[2], read[1], out=looks[number], where=read[1] > 1e-6)
    return signal, lumen, looks


def test_a_displaced_a_scan_reads_the_cells_at_the_place_to_which_it_is_displaced(
    scene_of_eye: Scene,
) -> None:
    """An A-scan with the shift (sx, sy) reads the maps of every cell sx fine columns to
    the right of its own place and sy fine rows above it. A B-scan that is displaced by
    one A-scan towards greater x has, to the last bit, the cells of its right
    neighbours, and one that is displaced by two A-scans towards greater y those of
    the B-scan two above it: the B-scans of the first volume are rows, those of the
    second columns. The A-scans without a shift have what the scene keeps for the scan
    without a displacement. And whatever the shifts, the arrays are those of the rule:
    the maps of the whole fine grid, read through the shifts."""
    made = scene_of_eye
    grid, device = made.grid, made.preset
    scans, width_um = grid.a_scans, device.beam_fwhm_um
    nowhere = np.zeros((scans, scans, 2), dtype=np.int64)
    no_strips = (np.zeros((scans, 2)), np.zeros((scans, 2)))
    offset = np.zeros((scans, 2))
    offset[20:40] = (grid.pitch_um, 0.0)
    offset[60:70] = (0.0, 2.0 * grid.pitch_um)
    at_rest = np.r_[0:20, 40:60, 70:100]

    for volume in (0, 1):
        still = cells_at_a_scans(made, width_um, volume)
        # without a displacement: what the scene keeps, itself
        assert cells_at_a_scans(made, width_um, volume, nowhere) is still
        shift, _ = motion.shifts(grid, volume, offset, no_strips, 24)
        found = cells_at_a_scans(made, width_um, volume, shift)

        assert np.array_equal(found.cells, still.cells)
        by_the_rule = cells_of_the_whole_grid(made, width_um, volume, shift)
        for kept, read, expected in zip(still[1:], found[1:], by_the_rule):
            assert read.dtype == np.float32 and not read.flags.writeable
            assert np.array_equal(read, expected)
            if volume == 0:
                assert np.array_equal(read[:, 20:40, :-1], kept[:, 20:40, 1:])
                assert np.array_equal(read[:, 60:70], kept[:, 58:68])
                assert np.array_equal(read[:, at_rest], kept[:, at_rest])
            else:
                assert np.array_equal(read[:, :, 20:40], kept[:, :, 21:41])
                assert np.array_equal(read[:, 2:, 60:70], kept[:, :-2, 60:70])
                assert np.array_equal(read[:, :, at_rest], kept[:, :, at_rest])
            assert not np.array_equal(read, kept)
    # shifts of another shape or kind are refused, and so is one that reads beyond the
    # fine grid, which ends 32 fine pixels beside the field: an A-scan in a corner of
    # the field may read 33 fine pixels outward, the last ones of the grid, and no more
    for no_shifts in (nowhere[..., 0], nowhere.astype(float), nowhere[:50], [[0, 0]]):
        with pytest.raises(ValueError, match="whole fine pixels .* of the shape "):
            cells_at_a_scans(made, width_um, 0, no_shifts)  # type: ignore[arg-type]
    furthest = nowhere.copy()
    furthest[0, 0], furthest[-1, -1] = (-33, 33), (33, -33)
    assert cells_at_a_scans(made, width_um, 1, furthest).signal.shape[1:] == (scans, scans)
    for at, beyond in (((0, 0), (-34, 0)), ((0, 0), (0, 34)), ((99, 99), (34, 0))):
        too_far = nowhere.copy()
        too_far[at] = beyond
        with pytest.raises(ValueError, match="beyond the fine grid of the scene"):
            cells_at_a_scans(made, width_um, 0, too_far)
    with pytest.raises(ValueError, match="volumes 0 and 1"):
        cells_at_a_scans(made, width_um, 2, nowhere)


@pytest.mark.parametrize("defocus_um", [0.0, 12.0])
def test_the_cells_of_a_plan_that_is_drawn_are_those_of_the_whole_grid(
    scene_of_eye: Scene, defocus_um: float
) -> None:
    """The maps of a cell are laid under the beam again only in the parts of the fine
    grid that displaced A-scans read. With the plans and the strips that are drawn for
    scans with much motion, in focus and out of it, whose displaced B-scans and strips
    cross, lie side by side and stand at the reach, the arrays are those of the maps
    of the whole grid, to the last bit, with what a scene keeps and without."""
    device, grid = scene_of_eye.preset, scene_of_eye.grid
    width_um = math.hypot(device.beam_fwhm_um, defocus_um)
    reach = motion.reach_px(device, width_um)
    assert reach == (24 if defocus_um == 0 else 21)
    forgetful = scene_of_eye.without_cache()
    displaced, cut_somewhere = 0, False
    for seed in (0, 3, 8):
        both = motion.strips(device, seed, 4.0)
        for volume in (0, 1):
            one = motion.plan(device, seed, volume, 4.0, 1)
            shift, cut = motion.shifts(grid, volume, one.offset_um, both, reach)
            displaced += int((shift != 0).any(axis=-1).sum())
            cut_somewhere |= bool(cut.any())
            by_the_rule = cells_of_the_whole_grid(scene_of_eye, width_um, volume, shift)
            for made in (scene_of_eye, forgetful):
                found = cells_at_a_scans(made, width_um, volume, shift)
                for read, expected in zip(found[1:], by_the_rule):
                    assert np.array_equal(read, expected), (seed, volume)
    assert displaced > 8000 and cut_somewhere


def test_a_volume_with_a_drift_is_read_whole_and_the_scene_keeps_nothing_of_it(
    scene_of_eye: Scene,
) -> None:
    """A drift displaces nearly every B-scan of a volume. Its A-scans, those that lie at
    rest among them, read the maps of the whole fine grid at their places, to the last
    bit, and the scene is not asked to keep the cells of a scan without a displacement,
    of which next to nothing would be read. The arrays cannot be written to. A volume of
    which half of the A-scans are displaced or fewer is read as before: the scene keeps
    its cells."""
    grid = scene_of_eye.grid
    width_um = scene_of_eye.preset.beam_fwhm_um
    device = with_drift(scene_of_eye.preset, 2.0, 0.5, 0.02)
    at_rest = 0
    for seed, volume in ((1, 0), (2, 1)):
        plan = motion.plan(device, seed, volume, 1.0, 0)
        both = motion.strips(device, seed, 1.0)
        shift, _ = motion.shifts(grid, volume, plan.offset_um, both, 24)
        moved = (shift != 0).any(axis=-1)
        assert moved.mean() > 0.8 and mostly_displaced(shift)
        at_rest += int((~moved).sum())

        scene_of_eye.forget_beams()
        found = cells_at_a_scans(scene_of_eye, width_um, volume, shift)

        assert scene_of_eye.cached_nbytes == 0 and scene_of_eye.cached_beams == ()
        by_the_rule = cells_of_the_whole_grid(scene_of_eye, width_um, volume, shift)
        for read, expected in zip(found[1:], by_the_rule):
            assert np.array_equal(read, expected) and read.any()
            assert read.dtype == np.float32 and not read.flags.writeable
        kept = cells_at_a_scans(scene_of_eye, width_um, volume)
        assert np.array_equal(found.cells, kept.cells)
        half = np.zeros_like(shift)
        half[:50, :, 0] = 4
        assert not mostly_displaced(half)
        scene_of_eye.forget_beams()
        cells_at_a_scans(scene_of_eye, width_um, volume, half)
        assert scene_of_eye.cached_nbytes == sum(array.nbytes for array in kept)
    assert at_rest > 100


def test_the_lines_that_differ_are_those_of_the_plan(scene_of_eye: Scene) -> None:
    """A scan with a plan of the test's own, on a device with two volumes: displaced
    B-scans, a bright line, a dark line and a raise in the first volume, displaced
    B-scans and a bright line in the second, a strip of rows and a strip of columns.
    The record marks the rows of the first volume, the columns of the second and the
    lines of the strips, and no other A-scan; and every picture differs from that of
    the scan in which nothing happens on every one of those lines, and nowhere but on
    them and as far beside them as the smoothing of the preset reaches."""
    made = scene_of_eye
    of_rows = plan_of(
        offset={(30, 36): (25.0, -10.0)},
        bright={50: 0.6},
        gain={70: 0.7, 71: 0.7},
        raised={85: 0.05},
    )
    of_columns = plan_of(offset={(10, 14): (-20.0, 15.0)}, bright={22: 0.5})
    strips = [strip(0, 60, (12.0, 20.0), 4), strip(1, 90, (-15.0, 5.0), 3)]

    still = scan_with(made, 3, Acquisition(), [plan_of(), plan_of()])
    moved = scan_with(made, 3, Acquisition(), [of_rows, of_columns], strips)

    # a plan in which nothing happens gives the scan without motion
    assert digests(still) == digests(acquire(made, 3, NOISY))
    rows = [*range(30, 36), 50, *range(60, 64), 70, 71, 85]
    columns = [*range(10, 14), 22, *range(90, 93)]
    marked = np.zeros((100, 100), dtype=bool)
    marked[rows] = True
    marked[:, columns] = True
    assert np.array_equal(touched(moved), marked) and not touched(still).any()
    near = ndimage.maximum_filter(marked, size=2 * SMOOTHING_REACH + 1)
    off_the_columns, off_the_rows = ~near[0], ~near[:, 0]
    assert off_the_columns.sum() > 70 and off_the_rows.sum() > 50
    for slab in made.preset.slabs:
        changed = moved.linear[slab] != still.linear[slab]
        assert not changed[~near].any(), slab
        assert np.array_equal(moved.images[slab][~near], still.images[slab][~near])
        differing = np.flatnonzero(changed[:, off_the_columns].any(axis=1))
        assert set(rows) <= set(differing), slab
        differing = np.flatnonzero(changed[off_the_rows].any(axis=0))
        assert set(columns) <= set(differing), slab
    # the record says how: where an A-scan read, and what its line did to it
    record = moved.record
    assert record["displacement_um"][30, 50] == pytest.approx(math.hypot(25.0, 10.0))
    assert record["doubling_um"][30, 50] == pytest.approx(math.hypot(25.0, 10.0))
    assert record["displacement_um"][61, 50] == np.float32(2.5 * math.hypot(5, 8))
    assert record["doubling_um"][61, 50] == 0.0 and record["limited"] == 0
    assert record["line_gain"][70, 50] == np.float32(0.85) and record["rise"][50, 50] > 0


def test_a_bright_line_raises_what_lies_below_free_flow(eye: Tables) -> None:
    """Movement between the repeats of a B-scan makes tissue that does not move look
    like flow. A bright line of the strength s raises a value L of a slab by s tau
    (V - L) on average: by its share of the way to free flow, which is the strength
    times a texture of mean 1 that differs from A-scan to A-scan, and by tau, the
    thickness of the slab over 50 um and 1 from 50 um on. A value at or above that of
    free flow stays, and no other line changes. Eleven lines of the strength 0.4 in a
    nominal scan of a device with one volume, read in units of V: three slabs of 88 um
    and more, and one of 30 um."""
    rules = PRESETS["triton_3mm"].slabs
    thin = SlabRule(top=("ILM", 0.0), bottom=("NFL_GCL", 0.0), removal=False, gain=1.0)
    made = build_scene(*eye, FLAT, small("triton_3mm", slabs={**rules, "thin": thin}))
    assert made.slabs["thin"].thickness_um[0, 0] == 30.0
    lines = {row: 0.4 for row in range(8, 96, 8)}
    rows = sorted(lines)
    others = np.setdiff1d(np.arange(100), rows)

    still = scan_with(made, 6, Acquisition(), [plan_of()])
    raised = scan_with(made, 6, Acquisition(), [plan_of(bright=lines)])

    # the share of the way: the strength times the texture of the volume, 1 at the most
    texture = motion.texture((100, 100), 6, 0)
    by_the_rule = np.zeros((100, 100))
    by_the_rule[rows] = np.clip(0.4 * texture[rows], 0.0, 1.0)
    share = raised.record["rise"]
    assert share.dtype == np.float32 and share == pytest.approx(by_the_rule, abs=1e-7)
    assert share[rows].mean() == pytest.approx(0.4, rel=0.04) and share[rows].max() == 1.0
    assert not still.record["rise"].any()
    gained = {}
    for slab, tau in (("superficial", 1.0), ("deep", 1.0), ("all", 1.0), ("thin", 0.6)):
        before = still.linear[slab].astype(np.float64)
        after = raised.linear[slab].astype(np.float64)
        expected = np.where(before < 1.0, before + share * tau * (1.0 - before), before)
        assert after == pytest.approx(expected, abs=2e-6), slab
        well_below = before[rows] < 0.9
        assert well_below.mean() > 0.5, slab
        of_the_way = (after[rows] - before[rows])[well_below] / (1.0 - before[rows])[
            well_below
        ]
        gained[slab] = float(of_the_way.mean())
        assert gained[slab] == pytest.approx(0.4 * tau, rel=0.04), slab
        at_or_above = before >= 1.0
        assert np.array_equal(
            raised.linear[slab][at_or_above], still.linear[slab][at_or_above]
        )
        assert np.array_equal(raised.linear[slab][others], still.linear[slab][others])
    assert (still.linear["superficial"][rows] >= 1.0).sum() > 10
    print(f"\na bright line of the strength 0.4 raised, of the way to free flow: {gained}")


def test_a_bright_line_of_one_of_two_volumes_shows_at_half_strength(
    scene_of_eye: Scene,
) -> None:
    """On a device that merges two volumes a bright line is a line of one of them: a
    row of the first or a column of the second, each with a texture of its own, and it
    raises the merged picture by half its strength. Where a row and a column cross,
    both raise. In the band of a blink nothing is raised, neither along the row that
    the blink took nor where a column crosses the band."""
    made = scene_of_eye
    of_rows = {row: 0.5 for row in range(10, 96, 10)}
    of_columns = {column: 0.3 for column in range(15, 96, 20)}
    plans = [plan_of(bright=of_rows, blink=(48, 53)), plan_of(bright=of_columns)]

    still = scan_with(made, 9, Acquisition(), [plan_of(), plan_of()])
    lines = scan_with(made, 9, Acquisition(), plans)

    textures = [motion.texture((100, 100), 9, volume) for volume in (0, 1)]
    by_the_rule = np.zeros((100, 100))
    for row, strength in of_rows.items():
        by_the_rule[row] += np.clip(strength * textures[0][row], 0.0, 1.0) / 2
    for column, strength in of_columns.items():
        by_the_rule[:, column] += np.clip(strength * textures[1][:, column], 0.0, 1.0) / 2
    by_the_rule[48:53] = 0.0
    share = lines.record["rise"]
    assert share == pytest.approx(by_the_rule, abs=1e-7)
    assert not np.array_equal(textures[0], textures[1])
    rows = sorted(set(of_rows) - {50})
    columns = sorted(of_columns)
    beside_the_columns = np.setdiff1d(np.arange(100), columns)
    beside_the_rows = np.setdiff1d(np.arange(100), [*of_rows, *range(48, 53)])
    assert share[rows][:, beside_the_columns].mean() == pytest.approx(0.25, rel=0.05)
    assert share[beside_the_rows][:, columns].mean() == pytest.approx(0.15, rel=0.06)
    assert share[20, 35] == pytest.approx(
        min(0.5 * textures[0][20, 35], 1.0) / 2 + min(0.3 * textures[1][20, 35], 1.0) / 2,
        abs=1e-7,
    )
    assert lines.record["blink"][48:53].all() and not share[48:53].any()
    # in the pictures: outside the band of the blink, a value below that of free flow
    # is raised by that share of the way
    outside = np.r_[0:46, 55:100]
    for slab in made.preset.slabs:
        before = still.linear[slab].astype(np.float64)[outside]
        after = lines.linear[slab].astype(np.float64)[outside]
        raised = np.where(before < 1.0, before + share[outside] * (1.0 - before), before)
        assert after == pytest.approx(raised, abs=2e-6), slab
    # the picture before the removal of projections has its bright lines as well: on
    # this device, whose display treats every pixel by itself, it is another picture
    # along every line and the same picture away from the lines and from the band
    off_the_lines = np.zeros((100, 100), dtype=bool)
    off_the_lines[outside] = True
    off_the_lines[rows] = False
    off_the_lines[:, columns] = False
    before_removal, at_rest = lines.raw["deep"], still.raw["deep"]
    assert np.array_equal(before_removal[off_the_lines], at_rest[off_the_lines])
    assert all((before_removal[row] != at_rest[row]).mean() > 0.5 for row in rows)
    assert all(
        (before_removal[outside, column] != at_rest[outside, column]).mean() > 0.3
        for column in columns
    )


def test_a_bright_line_raises_a_slab_by_the_tissue_that_it_holds() -> None:
    """The rise of a bright line fades where a slab is thin, and what counts is the
    tissue that the slab holds: where its rule puts a bound above the inner surface,
    as nine um above a layer that lies two um under it, the part above the surface is
    none. A retina a fiftieth as thick as the flat one, under an inner surface at 12
    um: the superficial slab holds nothing and is not raised at all, and the slabs
    that reach from the inner surface down to 24.62 um are raised by 12.62 um over 50
    um of the strength, not by the 19.4 um between the bounds of the deep slab."""
    depths = {name: 12.0 + 0.02 * depth for name, depth in FLAT_DEPTHS_UM.items()}
    depths.update({"HFL_ONL": 80.0, "ELM": 120.0, "EZ": 140.0, "RPE": 160.0, "BM": 180.0})
    made = build_scene(*om.empty_field(1.0), flat(depths), small("triton_3mm"))
    deep = made.slabs["deep"]
    assert deep.top_um[0, 0] == pytest.approx(5.22) and deep.bottom_um[0, 0] == pytest.approx(
        24.62
    )
    assert not made.slabs["superficial"].thickness_um.any()
    lines = {row: 0.5 for row in range(10, 96, 10)}
    rows = sorted(lines)

    still = scan_with(made, 4, Acquisition(), [plan_of()])
    raised = scan_with(made, 4, Acquisition(), [plan_of(bright=lines)])

    share = raised.record["rise"]
    assert np.array_equal(raised.linear["superficial"], still.linear["superficial"])
    assert still.linear["superficial"].any()
    for slab in ("deep", "all"):
        before = still.linear[slab].astype(np.float64)
        after = raised.linear[slab].astype(np.float64)
        of_tissue = before + share * (12.62 / 50.0) * (1.0 - before)
        assert after == pytest.approx(of_tissue, abs=2e-6), slab
        between_bounds = before + share * (19.4 / 50.0) * (1.0 - before)
        assert np.abs(after - between_bounds)[rows].max() > 0.02, slab


def test_a_dark_line_dims_the_flow_and_the_tail_of_its_b_scan() -> None:
    """A B-scan that lost signal has less flow and less of a tail, by the gain of its
    dark line, and the static noise that it had. A trunk along row 35 with a capillary
    150 um deep right under it, and a second such capillary along row 80 with nothing
    above it, as a device with one volume scans them, without smoothing: a dark line
    of the gain 0.6 on each of the two rows leaves six tenths of the trunk in the
    superficial slab, of its tail in the slab below it, of what the removal leaves of
    that tail in the deep slab, and of the lone capillary. With static noise a pixel
    of the line shows the larger of that and of its noise, which is read here from the
    same scan with a line that leaves no flow and no tail at all. The superficial slab
    holds nothing along row 80 but noise, which stays. The noise-free signal says what
    the A-scans read, and a line changes none of it."""
    rules = PRESETS["triton_3mm"].slabs
    below = SlabRule(top=("NFL_GCL", 20.0), bottom=("OPL_ONL", 9.0), removal=False, gain=1.0)
    device = small("triton_3mm", smooth_px=0.0, slabs={**rules, "below": below})
    tables = level_vessels(device, [80.0, 6.5, 6.5], [46.0, 150.0, 150.0], [35, 35, 80])
    made = build_scene(*tables, FLAT, device)
    dark = plan_of(gain={35: 0.6, 80: 0.6})
    without_signal = plan_of(gain={35: 0.0, 80: 0.0})
    others = np.setdiff1d(np.arange(100), [35, 80])
    in_the_middle = slice(20, 80)

    for scan in (Acquisition(background=0.0), Acquisition()):
        still = scan_with(made, 2, scan, [plan_of()])
        dimmed = scan_with(made, 2, scan, [dark])
        noise_alone = scan_with(made, 2, scan, [without_signal])

        for slab in device.slabs:
            assert np.array_equal(dimmed.linear[slab][others], still.linear[slab][others])
            assert np.array_equal(dimmed.clean[slab], still.clean[slab]), slab
        for slab, row in (("superficial", 35), ("below", 35), ("deep", 35), ("deep", 80)):
            before, after, noise = (
                shot.linear[slab][row, in_the_middle].astype(np.float64)
                for shot in (still, dimmed, noise_alone)
            )
            assert before.min() > 0.05 and (noise <= before).all()
            # flow and tail are dimmed and the noise is not: the pixel shows the larger
            assert after == pytest.approx(np.maximum(0.6 * before, noise), rel=1e-5), (
                slab,
                row,
            )
            # and most of the line stands above its noise also when it is dimmed
            assert (0.6 * before > noise).mean() > 0.5, (slab, row)
        if scan.background > 0:
            assert noise_alone.linear["deep"][35, in_the_middle].mean() > 0.02
            assert still.linear["superficial"][80].mean() > 0.02
            assert np.array_equal(
                dimmed.linear["superficial"][80], still.linear["superficial"][80]
            )
        else:
            assert not noise_alone.linear["deep"][[35, 80]].any()
            assert not still.linear["superficial"][80].any()
        gain = dimmed.record["line_gain"]
        assert gain.dtype == np.float32 and (gain[[35, 80]] == np.float32(0.6)).all()
        assert (gain[others] == 1.0).all() and (still.record["line_gain"] == 1.0).all()
    # on a device with two volumes the line is one of the first: half of the picture
    # is dimmed, and the gain of the record is the mean of the two volumes
    merging = small(smooth_px=0.0)
    made = build_scene(*level_vessels(merging, [80.0], [46.0], [35]), FLAT, merging)
    still = scan_with(made, 2, QUIET, [plan_of(), plan_of()], slabs=["superficial"])
    dimmed = scan_with(
        made, 2, QUIET, [plan_of(gain={35: 0.6}), plan_of()], slabs=["superficial"]
    )
    assert (dimmed.record["line_gain"][35] == np.float32(0.8)).all()
    ratio = dimmed.linear["superficial"][35, 20:80] / still.linear["superficial"][35, 20:80]
    assert ratio == pytest.approx(0.8, abs=1e-5)


def test_a_blink_band_is_zero_in_the_first_volume(eye: Tables) -> None:
    """A blink takes B-scans of the first volume: their flow and their tails are
    nothing, and the band has no static noise and no bright line. On a device with one
    volume, without smoothing, every slab is 0 in the band, before the removal of
    projections as after it, while the noise-free signal still says what lies there.
    With the smoothing of the preset the lines beside the band reach into it as far as
    the smoothing does. The device writes its pictures without a JPEG step here, which
    rings into a black band."""
    plans = [
        plan_of(blink=(40, 46), bright={42: 0.8, 60: 0.8}, offset={(38, 44): (20.0, 0.0)})
    ]
    without_the_blink = [plan_of(bright={42: 0.8, 60: 0.8}, offset={(38, 44): (20.0, 0.0)})]
    outside = np.r_[0:40, 46:100]
    of_the_preset = PRESETS["triton_3mm"].smooth_px
    for smooth_px, of_band in ((0.0, slice(40, 46)), (of_the_preset, slice(42, 44))):
        device = shown(small("triton_3mm", smooth_px=smooth_px), jpeg_quality=None)
        made = build_scene(*eye, FLAT, device)

        blinked = scan_with(made, 5, Acquisition(), plans)
        seen = scan_with(made, 5, Acquisition(), without_the_blink)

        record = blinked.record
        assert record["blink"][40:46].all() and not record["blink"][outside].any()
        assert not record["rise"][40:46].any() and record["rise"][60].any()
        for slab in device.slabs:
            assert not blinked.linear[slab][of_band].any(), slab
            assert not blinked.images[slab][of_band].any(), slab
            assert seen.linear[slab][of_band].mean() > 0.05, slab
            assert np.array_equal(blinked.clean[slab], seen.clean[slab]), slab
            if smooth_px == 0:
                assert np.array_equal(
                    blinked.linear[slab][outside], seen.linear[slab][outside]
                )
        assert list(blinked.raw) == ["deep"] and seen.raw["deep"][of_band].any()
        assert not blinked.raw["deep"][of_band].any()
        assert blinked.clean["all"][40:46].max() > 0.9


def test_in_a_blink_band_a_device_with_two_volumes_shows_half_of_the_second(
    scene_of_eye: Scene,
) -> None:
    """A blink is one of the first volume: the second has its B-scans, which run across
    the band. The merged picture shows there half of the flow of the second volume, no
    static noise and no bright line. The rule a second time, from the projections of
    the two volumes, for a scan with speckle and nothing else; and the nominal scan,
    whose band holds no noise."""
    made = scene_of_eye
    device = made.preset
    blink = [plan_of(blink=(40, 46)), plan_of(bright={30: 0.7})]
    scan = dataclasses.replace(CORE, motion=1.0)

    shot = scan_with(made, 12, scan, blink)

    unit = shot.record["plateau_gain"]
    flows = []
    for volume in (0, 1):
        sampled = cells_at_a_scans(made, device.beam_fwhm_um, volume)
        flows.append(
            project(made, sampled, 12, volume, device.speckle_cv, list(device.slabs))
        )
    for slab, rule in device.slabs.items():
        of_first = flows[0].flow[slab].copy()
        of_first[40:46] = 0.0
        by_the_rule = rule.gain * merged([of_first, flows[1].flow[slab]], device.smooth_px)
        # the bright line of column 30 raises nothing in the band
        in_band = shot.linear[slab][40 + SMOOTHING_REACH : 46 - SMOOTHING_REACH]
        assert in_band == pytest.approx(
            (by_the_rule / unit)[40 + SMOOTHING_REACH : 46 - SMOOTHING_REACH],
            rel=1e-5,
            abs=1e-7,
        ), slab
        assert shot.linear[slab][42:44].mean() > 0.02
    assert shot.record["rise"][:, 30].sum() > 10 and not shot.record["rise"][40:46].any()
    # with static noise: none in the band, where the picture is flow alone
    nominal = scan_with(made, 12, Acquisition(), blink)
    without = scan_with(made, 12, Acquisition(background=0.0), blink)
    assert np.array_equal(
        nominal.linear["superficial"][42:44], without.linear["superficial"][42:44]
    )
    assert not np.array_equal(
        nominal.linear["superficial"][50], without.linear["superficial"][50]
    )


def test_the_blinks_of_a_scan_are_bands_of_its_first_volume(eye: Tables) -> None:
    """The blinks that are drawn for a scan: each a band of B-scans of the first volume
    from its first line, which ends with the pattern. The record lists them and marks
    their rows, and every slab is 0 there before its display. So is the picture, where
    the software of the device leaves the rows as they are. The software of a PLEX
    Elite takes the offsets of the rows away, and a row that is darker than the rows
    about it is one with an offset: in its pictures the band of a blink is grey."""
    device = small("plex_3mm", smooth_px=0.0)
    made = build_scene(*eye, FLAT, device)
    assert device.display.row_offset_removal > 0

    as_exported = acquire(made, 3, dataclasses.replace(NOISY, blinks=3))
    as_scanned = acquire(made, 3, dataclasses.replace(NOISY, blinks=3, processing=0.0))

    bands = as_scanned.record["volumes"][0]["blinks"]
    assert len(bands) == 3 and all(3 <= band["lines"] <= 12 for band in bands)
    rows = np.zeros(100, dtype=bool)
    for band in bands:
        rows[band["line"] : band["line"] + band["lines"]] = True
    assert 9 <= rows.sum() <= 36
    for shot in (as_exported, as_scanned):
        assert shot.record["volumes"][0]["blinks"] == bands
        assert np.array_equal(
            shot.record["blink"], np.broadcast_to(rows[:, None], (100, 100))
        )
        for slab in device.slabs:
            assert not shot.linear[slab][rows].any(), slab
            assert (shot.linear[slab][~rows] > 0).mean() > 0.5, slab
    for slab in device.slabs:
        assert not as_scanned.images[slab][rows].any(), slab
        lifted = as_exported.images[slab]
        assert (lifted[rows] > 0).mean() > 0.9, slab
        assert 0.1 * lifted[~rows].mean() < lifted[rows].mean() < 0.5 * lifted[~rows].mean()


def test_a_displaced_b_scan_shows_what_lies_at_the_place_that_it_reads(eye: Tables) -> None:
    """Everything of a scan is read through the displacement of its A-scans: the cells,
    and with them the weight of the tail of the vessel above, which here follows its
    calibre. A strip of ten rows that is displaced by one A-scan towards greater x, and
    a strip of five columns that is displaced by two A-scans towards greater y, on a
    device with two volumes, in a scan without speckle and without static noise, which
    belong to the A-scan and not to the place: every picture shows in the rows of the
    first strip what its right neighbour shows at rest, in the columns of the second
    what the A-scan two rows above shows, and both where the two cross, to the last
    bit. The two volumes read at the same places, and the record says so."""
    device = small(smooth_px=0.0, tail_by_calibre_um=37.5)
    made = build_scene(*eye, FLAT, device)
    scan = Acquisition(speckle=0.0, background=0.0, processing=0.0)
    strips = [strip(0, 30, (10.0, 0.0), 10), strip(1, 60, (0.0, 20.0), 5)]
    off_the_columns, off_the_rows = np.r_[0:60, 65:99], np.r_[2:30, 40:100]

    still = scan_with(made, 1, scan, [plan_of(), plan_of()])
    moved = scan_with(made, 1, scan, [plan_of(), plan_of()], strips)

    def held(at_rest: np.ndarray, read: np.ndarray) -> None:
        assert np.array_equal(
            read[30:40][:, off_the_columns], at_rest[30:40][:, off_the_columns + 1]
        )
        assert np.array_equal(
            read[off_the_rows][:, 60:65], at_rest[off_the_rows - 2][:, 60:65]
        )
        assert np.array_equal(read[30:40, 60:65], at_rest[28:38, 61:66])
        elsewhere = np.ones((100, 100), dtype=bool)
        elsewhere[30:40] = False
        elsewhere[:, 60:65] = False
        assert np.array_equal(read[elsewhere], at_rest[elsewhere])
        assert not np.array_equal(read, at_rest)

    for slab in device.slabs:
        for part in ("images", "linear", "clean"):
            held(getattr(still, part)[slab], getattr(moved, part)[slab])
    held(still.raw["deep"], moved.raw["deep"])
    for mask in ("replica", "replica_left"):
        assert still.record[mask]["deep"][30:40].any()
        held(still.record[mask]["deep"], moved.record[mask]["deep"])
    # the tail of this scan is weighted by the calibre of the vessel above, which is
    # read where the A-scan reads: with one weight for every vessel it is another
    one_weight = build_scene(*eye, FLAT, small(smooth_px=0.0))
    assert not np.array_equal(
        scan_with(one_weight, 1, scan, [plan_of(), plan_of()]).linear["deep"],
        still.linear["deep"],
    )
    record = moved.record
    assert [strip["hold"] for strip in record["strips"]] == [10, 5]
    for volume in record["volumes"]:
        assert (volume["shift_px"][30:40][:, off_the_columns] == (4, 0)).all()
        assert (volume["shift_px"][off_the_rows][:, 60:65] == (0, 8)).all()
        assert (volume["shift_px"][30:40, 60:65] == (4, 8)).all()
        assert not volume["offset_px"].any() and not volume["offset_um"].any()
    assert (record["displacement_um"][30:40][:, off_the_columns] == 10.0).all()
    assert (record["displacement_um"][off_the_rows][:, 60:65] == 20.0).all()
    assert record["displacement_um"][35, 62] == np.float32(math.hypot(10.0, 20.0))
    assert not record["doubling_um"].any() and record["limited"] == 0


@pytest.mark.parametrize("towards", [1.0, -1.0])
def test_a_displaced_b_scan_shows_a_vessel_shifted_by_its_offset(towards: float) -> None:
    """A vessel along y and a vessel along x, as a device with one volume scans them.
    B-scans that read 27 um towards greater x show the first vessel 2.7 pixels towards
    smaller x, and B-scans that read 27 um towards greater y, which is towards the top
    of a picture, show the second 2.7 pixels further down: each within a quarter of a
    pixel, the offset being rounded to whole fine pixels of 2.5 um. The other way round
    for the other sign."""
    device = small("plex_3mm")
    tables = network(
        [
            vessel((0.005, 0.0), 90.0, 20.0, 40.0, kind=ARTERY),
            vessel((0.0, -0.165), 0.0, 20.0, 40.0, kind=VEIN),
        ]
    )
    made = build_scene(*tables, FLAT, device)
    plan = plan_of(offset={(20, 34): (towards * 27.0, 0.0), (58, 76): (0.0, towards * 27.0)})

    def centre(profile: np.ndarray, first: int) -> float:
        return first + float((np.arange(len(profile)) * profile).sum() / profile.sum())

    shot = scan_with(made, 1, QUIET, [plan], slabs=["superficial"])

    clean = shot.clean["superficial"].astype(np.float64)
    # the vessel along y lies on column 50 where the B-scans are at rest
    assert centre(clean[2:16].mean(axis=0), 0) == pytest.approx(50.0, abs=0.02)
    across = centre(clean[23:31].mean(axis=0), 0)
    assert across == pytest.approx(50.0 - towards * 2.7, abs=0.25)
    assert across == pytest.approx(50.0 - towards * 2.75, abs=0.02)
    # the vessel along x lies on row 66 of the columns that the other does not cross
    down = centre(clean[58:76, 5:40].mean(axis=1), 58)
    assert down == pytest.approx(66.0 + towards * 2.7, abs=0.25)
    assert down == pytest.approx(66.0 + towards * 2.75, abs=0.02)
    at_rest = scan_with(made, 1, QUIET, [plan_of()], slabs=["superficial"])
    assert centre(
        at_rest.clean["superficial"][58:76, 5:40].mean(axis=1), 58
    ) == pytest.approx(66.0, abs=0.02)
    record = shot.record
    assert (record["volumes"][0]["shift_px"][25] == (towards * 11, 0)).all()
    assert (record["volumes"][0]["shift_px"][60] == (0, towards * 11)).all()
    assert (record["volumes"][0]["offset_px"][25] == (towards * 11, 0)).all()
    assert record["volumes"][0]["offset_um"][25].tolist() == [towards * 27.0, 0.0]
    assert (record["displacement_um"][20:34] == 27.5).all() and record["limited"] == 0


def test_a_strip_shifts_a_vessel_and_an_event_of_one_volume_shows_it_twice() -> None:
    """On a device that merges two volumes, a strip is displaced in both alike: the
    merged picture shows a vessel that crosses it once, beside its place by the step
    of the strip and as bright as at rest, and the two volumes read at one place. The
    displaced B-scans of an event are those of one volume, and the merged picture
    shows the vessel twice at half weight: where the other volume has it, and beside
    that by the offset of the event. For an event of the first volume, whose B-scans
    are rows, and for one of the second, whose B-scans are columns."""
    device = small()
    tables = network(
        [
            vessel((0.005, 0.0), 90.0, 30.0, 40.0, kind=ARTERY),
            vessel((0.0, -0.355), 0.0, 30.0, 40.0, kind=VEIN),
        ]
    )
    made = build_scene(*tables, FLAT, device)
    of_rows = plan_of(offset={(60, 70): (50.0, 0.0)})
    of_columns = plan_of(offset={(20, 30): (0.0, 40.0)})
    strips = [strip(0, 30, (50.0, 0.0), 10)]

    shot = scan_with(made, 2, QUIET, [of_rows, of_columns], strips, ["superficial"])

    clean = shot.clean["superficial"].astype(np.float64)
    at_rest = clean[5:25].mean(axis=0)
    assert at_rest[50] > 0.99 and at_rest[45] < 1e-6 and at_rest[55] < 1e-6
    # the strip of the rows 30 to 39: one vessel, five pixels towards smaller x
    in_the_strip = clean[32:38].mean(axis=0)
    assert in_the_strip[40:50] == pytest.approx(at_rest[45:55], abs=1e-6)
    assert in_the_strip[50:].max() < 1e-6
    # the event of the rows 60 to 69 of the first volume: the vessel twice, each at
    # half weight with a dip between the two, as the mean of the vessel at rest and of
    # the vessel five pixels beside it (the two volumes blur a vessel a little
    # differently, each along its own fast axis)
    in_the_event = clean[62:68].mean(axis=0)
    assert in_the_event[45] == pytest.approx(at_rest[50] / 2, rel=0.01)
    assert in_the_event[50] == pytest.approx(at_rest[50] / 2, rel=0.01)
    assert in_the_event[47:49].max() < 0.4 * in_the_event[45]
    assert in_the_event[:95] == pytest.approx((at_rest[:95] + at_rest[5:]) / 2, abs=0.02)
    assert in_the_event.sum() == pytest.approx(at_rest.sum(), rel=0.005)
    # the event of the columns 20 to 29 of the second volume: the vessel along x on
    # row 85, and at half weight four rows further down
    beside = clean[:, 60:80].mean(axis=1)
    in_the_columns = clean[:, 22:28].mean(axis=1)
    assert beside[85] > 0.99 and beside[89] < 1e-3
    assert in_the_columns[85] == pytest.approx(beside[85] / 2, rel=0.01)
    assert in_the_columns[89] == pytest.approx(beside[85] / 2, rel=0.01)
    assert in_the_columns.sum() == pytest.approx(beside.sum(), rel=0.005)
    # where the volumes read, and how far apart
    record = shot.record
    off_the_columns = np.r_[0:20, 30:100]
    off_the_rows = np.r_[0:30, 40:60, 70:100]
    displaced, apart = record["displacement_um"], record["doubling_um"]
    assert (displaced[30:40][:, off_the_columns] == 50.0).all()
    assert not apart[30:40][:, off_the_columns].any()
    assert (displaced[60:70][:, off_the_columns] == 50.0).all()
    assert (apart[60:70][:, off_the_columns] == 50.0).all()
    assert (displaced[off_the_rows][:, 20:30] == 40.0).all()
    assert (apart[off_the_rows][:, 20:30] == 40.0).all()
    assert apart[65, 25] == np.float32(math.hypot(50.0, 40.0)) and displaced[65, 25] == 50.0
    assert not displaced[off_the_rows][:, off_the_columns].any()
    assert record["limited"] == 0 and [strip["line"] for strip in record["strips"]] == [30]


def test_an_event_of_one_volume_is_half_a_strip_and_half_the_scan_at_rest() -> None:
    """A device with two volumes merges them by their mean, and each volume reads
    everything through its own shifts: its cells, and the weight of the tail of the
    vessel above, which here follows the calibre. Under a beam that does not travel the
    two volumes read a place alike. Then, without speckle, the picture of a scan in
    which an event displaces B-scans of one volume is the mean of two others: of the
    scan in which a strip displaces the same lines by the same step in both volumes,
    and of the scan at rest. So in a slab that shows its own flow and in a slab under
    the vessels that holds nothing but their tails, for an event of the first volume,
    whose B-scans are rows, and for one of the second, whose B-scans are columns."""
    rules = PRESETS["angiovue_3mm"].slabs
    below = SlabRule(top=("NFL_GCL", 20.0), bottom=("OPL_ONL", 9.0), removal=False, gain=1.0)
    device = small(
        smooth_px=0.0, scan_duty=0.0, tail_by_calibre_um=37.5, slabs={**rules, "below": below}
    )
    tables = network(
        [
            vessel((-0.3, 0.0), 97.0, 44.0, 25.0, kind=VEIN),
            vessel((0.0, 0.21), 8.0, 20.0, 25.0, kind=ARTERY),
        ]
    )
    made = build_scene(*tables, FLAT, device)
    scan = Acquisition(speckle=0.0, background=0.0, processing=0.0)
    slabs = ["superficial", "below"]
    still = [plan_of(), plan_of()]

    at_rest = scan_with(made, 1, scan, still, slabs=slabs)

    # the slab below the vessels holds their tails and no flow of its own
    assert not at_rest.clean["below"].any() and at_rest.linear["below"].max() > 0.4
    assert at_rest.record["replica"]["below"].sum() > 300
    for volume, lines, step in ((0, (30, 40), (10.0, 0.0)), (1, (60, 65), (0.0, 20.0))):
        of_one = list(still)
        of_one[volume] = plan_of(offset={lines: step})
        of_both = [strip(volume, lines[0], step, lines[1] - lines[0])]

        of_event = scan_with(made, 1, scan, of_one, slabs=slabs)
        of_strip = scan_with(made, 1, scan, still, of_both, slabs=slabs)

        for slab in slabs:
            for part in ("linear", "clean"):
                moved, halved, unmoved = (
                    getattr(shot, part)[slab].astype(np.float64)
                    for shot in (of_strip, of_event, at_rest)
                )
                assert halved == pytest.approx((moved + unmoved) / 2.0, abs=1e-6), (
                    slab,
                    part,
                )
            assert np.abs(of_strip.linear[slab] - at_rest.linear[slab]).max() > 0.2, slab
        in_lines = (
            (slice(*lines), slice(None)) if volume == 0 else (slice(None), slice(*lines))
        )
        far = np.float32(math.hypot(*step))
        assert (of_event.record["doubling_um"][in_lines] == far).all()
        assert (
            of_event.record["displacement_um"] == of_strip.record["displacement_um"]
        ).all()
        assert not of_strip.record["doubling_um"].any()


def test_the_events_of_the_second_volume_run_along_columns() -> None:
    """Over the scans of 200 seeds of a device with two volumes, each volume has events
    at the rate of the preset and the merged picture strips along rows and along
    columns at theirs, each within three standard errors of a count. The B-scans of the
    first volume are rows and those of the second columns: where a scan has no strip,
    the A-scans of a row of the first volume are displaced alike and those of a column
    of the second, on the B-scans for which an event holds its step."""
    device = small()
    made = build_scene(*network([vessel((0.0, 0.0), 30.0, 20.0, 40.0)]), FLAT, device)
    scan = dataclasses.replace(QUIET, motion=1.0)
    seeds = 200
    events = {0: 0, 1: 0}
    strips = {0: 0, 1: 0}
    held = {0: 0, 1: 0}

    for seed in range(seeds):
        record = acquire(made, seed, scan, ["superficial"]).record
        for strip in record["strips"]:
            strips[strip["axis"]] += 1
        for volume, of_volume in enumerate(record["volumes"]):
            events[volume] += len(of_volume["events"])
            if record["strips"]:
                continue
            shift = of_volume["shift_px"]
            of_b_scans = shift[:, 0] if volume == 0 else shift[0]
            along = of_b_scans[:, None] if volume == 0 else of_b_scans[None, :]
            assert (shift == along).all()
            assert np.array_equal(of_b_scans, of_volume["offset_px"])
            lines = set()
            for event in of_volume["events"]:
                lines |= set(range(event["line"], min(event["line"] + event["hold"], 100)))
            assert set(np.flatnonzero(of_b_scans.any(axis=1))) <= lines
            held[volume] += len(lines)

    of_device, table = device.motion, UNDER_NOTICE[device.name]
    assert of_device.event_rate == table["motion.event_rate"]
    assert of_device.strip_rate == table["motion.strip_rate"]
    print(f"\nover {seeds} scans: events {events}, strips {strips} per volume and axis")
    for volume in (0, 1):
        expected = of_device.event_rate
        assert events[volume] / seeds == pytest.approx(
            expected, abs=3 * math.sqrt(expected / seeds)
        )
        expected = of_device.strip_rate[volume]
        assert strips[volume] / seeds == pytest.approx(
            expected, abs=3 * math.sqrt(expected / seeds)
        )
        assert held[volume] > 100


def test_a_displaced_b_scan_of_a_scan_out_of_focus_reads_inside_the_fine_grid() -> None:
    """The beam of a scan that is out of focus is wide, and an A-scan at the edge of the
    field that is displaced outward must still have all of its beam on the fine grid
    of the scene, beyond which there is nothing. So a displacement is limited to the
    reach that the beam leaves: 16 fine pixels on the pattern of a Triton at 3 mm in
    the scan that the randomiser draws furthest out of focus, where a scan in focus has
    24. A B-scan along a vessel that runs through field and margin is displaced as far
    as its preset can draw, along the vessel: the picture is as bright in its first
    and in its last column as in the middle, and the record says that the reach cut
    the shift of every A-scan of that B-scan. Read 24 fine pixels outward, the cells of
    the last A-scan would hold less."""
    strongest_um = max(PARAMS["defocus_range_um"][1], PARAMS["defocus_strong_range_um"][1])
    device = PRESETS["triton_3mm"]
    nodes, segments, meta, _ = om.parallel_vessels([45.0], device.field_mm, 90.0)
    made = build_scene(nodes, segments, meta, FLAT, device)
    grid, scans = made.grid, device.a_scans
    scan = dataclasses.replace(QUIET, defocus_um=strongest_um)
    width_um = beam_um(device, scan)
    reach = motion.reach_px(device, width_um)
    assert (strongest_um, reach) == (20.0, 16)
    # the largest step that a plan of this preset can hold: with the greatest motion
    # that a gamma variate of the randomiser gives
    largest_um = 26.0 * device.motion.offset_um

    still = acquire(made, 1, scan, ["superficial"])
    row = int(np.argmax(still.clean["superficial"][:, scans // 2]))
    along = still.clean["superficial"][row].astype(np.float64)
    assert along.min() > 0.9 and np.ptp(along) < 1e-6
    for towards in (1.0, -1.0):
        plan = plan_of(scans, offset={(row, row + 1): (towards * largest_um, 0.0)})
        shot = scan_with(made, 1, scan, [plan], slabs=["superficial"])
        record = shot.record
        of_volume = record["volumes"][0]
        assert (of_volume["shift_px"][row] == (towards * reach, 0)).all()
        assert of_volume["offset_px"][row, 0] == towards * round(largest_um / grid.fine_um)
        assert abs(of_volume["offset_px"][row, 0]) > 100
        assert record["limited"] == scans
        assert record["displacement_um"][row] == pytest.approx(reach * grid.fine_um)
        assert shot.clean["superficial"][row] == pytest.approx(along, abs=1e-6)
        assert np.array_equal(
            shot.clean["superficial"][: row - 3], still.clean["superficial"][: row - 3]
        )
        # as far as a scan in focus may be displaced, the beam would leave the grid
        too_far = np.zeros((scans, scans, 2), dtype=np.int64)
        too_far[row, :, 0] = towards * 24
        under_beam = cells_at_a_scans(made, width_um, 0, too_far).lumen.max(axis=0)[row]
        edge = -1 if towards > 0 else 0
        assert under_beam[edge] < 0.995 * under_beam[scans // 2]
    # the same B-scan in a scan in focus is displaced by 24 fine pixels
    plan = plan_of(scans, offset={(row, row + 1): (largest_um, 0.0)})
    sharp = scan_with(made, 1, QUIET, [plan], slabs=["superficial"]).record
    assert (sharp["volumes"][0]["shift_px"][row] == (24, 0)).all() and sharp[
        "limited"
    ] == scans


def test_the_record_counts_the_a_scans_whose_shift_the_reach_cut(scene_of_eye: Scene) -> None:
    """On a device with two volumes: a strip of five rows and two B-scans of the second
    volume, each displaced by more than the reach. Every A-scan of the strip is cut in
    both volumes, and every A-scan of the two columns in the second; where they cross,
    the two displacements pull apart along x and the sum stays inside the reach along
    it, and is cut along y."""
    made = scene_of_eye
    of_columns = plan_of(offset={(50, 52): (-90.0, -300.0)})
    strips = [strip(0, 10, (200.0, 0.0), 5)]

    record = scan_with(made, 1, QUIET, [plan_of(), of_columns], strips, ["deep"]).record

    first, second = (volume["shift_px"] for volume in record["volumes"])
    assert (first[10:15] == (24, 0)).all() and not first[15:].any() and not first[:10].any()
    assert (second[10:15, :50] == (24, 0)).all() and (second[15:, 50:52] == (-24, -24)).all()
    # 200 um less 90 um are 44 fine pixels: still beyond the reach along x
    assert (second[10:15, 50:52] == (24, -24)).all()
    assert record["limited"] == 5 * 100 + (5 * 100 + 2 * 95)
    assert np.abs(first).max() == np.abs(second).max() == 24
    assert record["displacement_um"].max() == np.float32(2.5 * 24 * math.sqrt(2.0))


@pytest.mark.parametrize("name", ["angiovue_3mm", "triton_3mm", "plex_3mm"])
def test_without_motion_every_line_that_nothing_touched_is_unchanged(
    eye: Tables, name: str
) -> None:
    """The scan of a seed is one scan at every motion: its speckle, its static noise and
    its shadows are drawn from generators of their own, which the plan of the motion
    does not move. So the nominal scan and the nominal scan without motion differ in
    the lines that an event, a strip, a raise or a blink touched, which the record
    marks, and as far beside them as the smoothing of the preset reaches; every other
    pixel is the same before the display. On an AngioVue, whose display treats every
    pixel by itself, it is the same grey level too."""
    made = build_scene(*eye, FLAT, small(name))
    reach = int(4.0 * made.preset.smooth_px + 0.5)
    with_motion = 0
    for seed in range(8):
        moving, still = acquire(made, seed), acquire(made, seed, NOISY)
        acted = touched(moving)
        assert not touched(still).any()
        if not acted.any():
            assert digests(moving) == digests(still)
            continue
        with_motion += 1
        near = ndimage.maximum_filter(acted, size=2 * reach + 1)
        assert (~near).sum() > 500
        for slab in made.preset.slabs:
            assert not np.array_equal(moving.linear[slab], still.linear[slab]), slab
            assert np.array_equal(moving.linear[slab][~near], still.linear[slab][~near])
            assert np.array_equal(moving.clean[slab][~near], still.clean[slab][~near])
            if name == "angiovue_3mm":
                assert np.array_equal(moving.images[slab][~near], still.images[slab][~near])
    assert reach == 2 and with_motion >= 5


def test_the_record_of_a_scan_with_motion(few: Tables) -> None:
    """The record of a shot says what moved: for every volume the events and the blinks
    of its plan as they were drawn, the displacement of each of its B-scans by its
    events and the shift with which every A-scan read; the strips; and maps of the
    bright lines, the dark lines, the blinks and the displacements. Each is held here
    against the plan of the scan, drawn a second time, for a device with two volumes
    whose events have bright lines, dark lines and none, in a scan that is far out of
    focus, so that its reach is short."""
    of_device = dataclasses.replace(
        PRESETS["angiovue_3mm"].motion,
        bright_share=0.4,
        dark_share=0.4,
        raise_share=0.2,
        raise_mean=0.025,
    )
    device = small(motion=of_device)
    made = build_scene(*few, FLAT, device)
    grid = made.grid
    scan = Acquisition(motion=5.0, blinks=2, defocus_um=20.0)
    seed = 8

    record = acquire(made, seed, scan).record

    plans = [motion.plan(device, seed, volume, 5.0, 2) for volume in (0, 1)]
    of_lines = motion.strips(device, seed, 5.0)
    reach = motion.reach_px(device, record["beam_um"])
    assert reach == 17 and record["beam_um"] == math.hypot(8.6, 20.0)
    shifts, cut = [], 0
    for volume, (plan, of_volume) in enumerate(zip(plans, record["volumes"])):
        assert list(of_volume) == [
            "fast_axis",
            "events",
            "offset_px",
            "offset_um",
            "blinks",
            "shift_px",
        ]
        assert of_volume["fast_axis"] == "xy"[volume]
        assert of_volume["events"] == list(plan.events) and len(plan.events) >= 2
        assert of_volume["blinks"] == list(plan.blinks)
        assert np.array_equal(of_volume["offset_um"], plan.offset_um)
        assert of_volume["offset_px"].dtype == np.int64
        assert np.array_equal(of_volume["offset_px"], np.rint(plan.offset_um / 2.5))
        shift, beyond = motion.shifts(grid, volume, plan.offset_um, of_lines, reach)
        assert of_volume["shift_px"].dtype == np.int64
        assert of_volume["shift_px"].shape == (100, 100, 2)
        assert np.array_equal(of_volume["shift_px"], shift)
        shifts.append(shift)
        cut += int(beyond.sum())
    assert [len(plan.blinks) for plan in plans] == [2, 0]
    kinds = {event["kind"] for plan in plans for event in plan.events}
    assert kinds == {"bright", "dark", "none"}
    assert record["strips"] == list(motion.strips_drawn(device, seed, 5.0))
    assert len(record["strips"]) >= 2
    assert record["limited"] == cut > 0 and type(record["limited"]) is int
    assert np.abs(np.array(shifts)).max() == reach
    # the maps, by their rules
    blink = np.broadcast_to(plans[0].blink[:, None], (100, 100))
    textures = [motion.texture((100, 100), seed, volume) for volume in (0, 1)]
    rise = np.where(blink, 0.0, motion.rise(plans, textures))
    gain = (plans[0].gain[:, None] + plans[1].gain[None, :]) / 2
    far = [np.hypot(shift[..., 0], shift[..., 1]) for shift in shifts]
    apart = shifts[0] - shifts[1]
    by_the_rule = {
        "rise": rise,
        "line_gain": gain,
        "displacement_um": 2.5 * np.maximum(far[0], far[1]),
        "doubling_um": 2.5 * np.hypot(apart[..., 0], apart[..., 1]),
    }
    for name, expected in by_the_rule.items():
        assert record[name].dtype == np.float32 and record[name].shape == (100, 100)
        assert np.array_equal(record[name], expected.astype(np.float32)), name
    assert record["blink"].dtype == np.bool_ and np.array_equal(record["blink"], blink)
    assert blink.any() and (rise > 0).any() and (gain < 1).any() and (apart != 0).any()
    # what was drawn is plain: it can be written as it is, and is the caller's own
    written = json.loads(
        json.dumps(
            {
                "strips": record["strips"],
                "volumes": [
                    {key: volume[key] for key in ("fast_axis", "events", "blinks")}
                    for volume in record["volumes"]
                ],
                "limited": record["limited"],
            }
        )
    )
    assert written["volumes"][0]["events"][0]["step_um"] == list(
        plans[0].events[0]["step_um"]
    )
    record["strips"][0]["hold"] = -1
    record["volumes"][0]["events"][0]["kind"] = "gone"
    again = acquire(made, seed, scan, ["deep"]).record
    assert (
        again["strips"][0]["hold"] > 0 and again["volumes"][0]["events"][0]["kind"] != "gone"
    )
    assert motion.strips_drawn(device, seed, 5.0)[0]["hold"] > 0


# ----------------------------------------------------------------------------
# the quiet scan and the display
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("name", ["angiovue_3mm", "plex_3mm"])
def test_the_quiet_scan_shows_the_noise_free_signal(few: Tables, name: str) -> None:
    made = build_scene(*few, FLAT, small(name))
    device, display = made.preset, made.preset.display
    across, along = beam_sigmas_px(device, device.beam_fwhm_um)

    shot = acquire(made, 1, QUIET)

    assert shot.record["plateau_gain"] == 1.0
    # black wherever no lumen is within the reach of the beam and of the smoothing: four
    # sigmas of the beam along its wider axis, four of the smoothing, and a pixel
    reach_um = (
        4.0 * along * made.grid.fine_um + (4.0 * device.smooth_px + 1.0) * made.grid.pitch_um
    )
    far = um_from_lumen(made) > reach_um
    assert 0.3 < far.mean() < 0.9
    for slab, rule in device.slabs.items():
        assert not shot.images[slab][far].any() and not shot.linear[slab][far].any(), slab
        # before the display the picture is the noise-free signal times the gain of the slab
        assert shot.linear[slab] == pytest.approx(
            rule.gain * shot.clean[slab], rel=1e-6, abs=1e-9
        )
        # and the picture is its display, with nothing taken away by the software
        of_levels = np.clip(shot.linear[slab].astype(np.float64) / display.white, 0.0, 1.0)
        if display.levels < 256:
            of_levels = np.round(of_levels * (display.levels - 1)) / (display.levels - 1)
        by_hand = np.round(255.0 * of_levels).astype(np.uint8)
        assert_greys_alike(shot.images[slab], by_hand, display.levels)
    # the vessels are where the network has them: the capillary and the artery in the
    # superficial slab, and the vein, whose lumen lies 128 to 172 um deep, in the deep
    # slab of an AngioVue (from 102 um) and in both slabs of a PLEX Elite (cut at 140 um)
    assert shot.clean["superficial"].max() == pytest.approx(1.0, abs=0.01)
    assert shot.clean["deep"][15:20, 5:40].max() > 0.9
    of_vein = float(shot.clean["superficial"][15:20, 5:40].max())
    assert of_vein < 0.01 if name == "angiovue_3mm" else of_vein > 0.9
    assert shot.images["superficial"].max() > 150 and not shot.raw.keys() - {"deep"}


def test_the_display_is_monotone_and_has_the_grey_levels_of_the_device() -> None:
    for device in PRESETS.values():
        display = device.display
        white = 1.3 if display.white_percentile is not None else display.white
        # at equal steps of grey, so that a gamma below 1 passes over no level near the black
        steps = np.linspace(-0.2, 1.6, 2001)
        of_range = np.sign(steps) * np.abs(steps) ** (1.0 / display.gamma)
        levels_v = display.black + (white - display.black) * of_range
        grey = grey_levels(levels_v, display.black, white, display.gamma, display.levels)

        assert grey.dtype == np.uint8 and (np.diff(grey.astype(int)) >= 0).all()
        assert grey[0] == 0 and grey[-1] == 255
        assert len(np.unique(grey)) == min(display.levels, 256)
        assert grey[levels_v <= display.black].max() == 0
        assert grey[levels_v >= white].min() == 255
    # a straight curve from black to white, cut to equal steps of grey
    quarters = np.array([0.0, 0.25, 0.5, 0.75, 1.0])
    assert grey_levels(quarters, 0.0, 1.0).tolist() == [0, 64, 128, 191, 255]
    assert grey_levels(0.5 + quarters, 0.5, 1.5).tolist() == [0, 64, 128, 191, 255]
    fifths = np.array([0.0, 0.2, 0.3, 0.6, 0.8, 1.0])
    assert grey_levels(fifths, 0.0, 1.0, levels=3).tolist() == [0, 0, 128, 128, 255, 255]
    # a gamma bends it
    assert grey_levels(np.array([0.25]), 0.0, 1.0, gamma=0.5).tolist() == [128]
    assert grey_levels(np.array([0.5]), 0.0, 1.0, gamma=2.0).tolist() == [64]
    # a white that is not above the black leaves no range
    assert grey_levels(np.array([0.0, 0.2, 0.5]), 0.2, 0.2).tolist() == [0, 0, 255]


def test_the_picture_of_an_angiovue_has_its_grey_levels(scene_of_eye: Scene) -> None:
    shot = acquire(scene_of_eye, 3, CORE)
    display = scene_of_eye.preset.display
    levels = display.levels
    assert levels < 256

    for slab, picture in shot.images.items():
        steps = np.unique(picture)
        assert 40 < len(steps) <= levels
        assert set(steps.tolist()) <= {
            int(round(255.0 * level / (levels - 1.0))) for level in range(levels)
        }
        # the picture rises with what stood before the display
        order = np.argsort(shot.linear[slab], axis=None)
        assert (np.diff(picture.ravel()[order].astype(int)) >= 0).all()
    assert shot.record["white"] == display.white


def bicubic(picture: np.ndarray, pixels: int) -> np.ndarray:
    """A picture resized to ``pixels`` a side as Pillow resizes bicubically."""
    resized = Image.fromarray(picture).resize((pixels, pixels), Image.Resampling.BICUBIC)
    return np.array(resized)


def test_export_pixels_gives_the_shape_of_the_pictures(few: Tables) -> None:
    as_scanned = acquire(build_scene(*few, FLAT, small()), 2, CORE)
    larger = acquire(build_scene(*few, FLAT, small(export_pixels=250)), 2, CORE)

    for slab in as_scanned.images:
        for part in ("images", "linear", "clean"):
            enlarged, scanned = getattr(larger, part)[slab], getattr(as_scanned, part)[slab]
            assert enlarged.shape == (250, 250) and enlarged.dtype == scanned.dtype
            # the same picture on another grid
            assert enlarged.mean() == pytest.approx(scanned.mean(), rel=0.02)
            again = ndimage.zoom(
                enlarged.astype(np.float64), 0.4, order=1, grid_mode=True, mode="nearest"
            )
            assert np.corrcoef(again.ravel(), scanned.ravel())[0, 1] > 0.97
        # the picture of the A-scans, resized bicubically; and so are the two maps of
        # numbers, cut back to the range that they have: a bicubic resize overshoots
        # beside every vessel, below 0 and, in the noise-free signal, above free flow
        assert np.array_equal(larger.images[slab], bicubic(as_scanned.images[slab], 250))
        of_linear = bicubic(as_scanned.linear[slab], 250)
        of_clean = bicubic(as_scanned.clean[slab], 250)
        assert of_linear.min() < -0.005 and (of_linear < 0).mean() > 0.05
        assert of_clean.min() < -0.003
        assert np.array_equal(larger.linear[slab], np.maximum(of_linear, 0.0))
        assert np.array_equal(larger.clean[slab], np.clip(of_clean, 0.0, 1.0))
        assert larger.linear[slab].min() == 0.0
        assert larger.clean[slab].min() == 0.0 and larger.clean[slab].max() <= 1.0
        # on the grid of the A-scans nothing is cut, because nothing lies outside
        assert as_scanned.linear[slab].min() >= 0.0
        assert 0.0 <= as_scanned.clean[slab].min() and as_scanned.clean[slab].max() <= 1.0
    # the noise-free signal of a wide vessel overshoots free flow where it is resized
    # and is cut back to it
    wide = network([vessel((0.0, 0.0), 0.0, 64.0, 60.0, kind=ARTERY)])
    resized = bicubic(acquire(build_scene(*wide, FLAT, small()), 2, QUIET).clean["all"], 250)
    cut = acquire(build_scene(*wide, FLAT, small(export_pixels=250)), 2, QUIET).clean["all"]
    assert resized.max() > 1.0005 and cut.max() == 1.0
    assert np.array_equal(cut, np.clip(resized, 0.0, 1.0))
    assert larger.raw["deep"].shape == (250, 250)
    # enlarged smoothly, not by repeating pixels: neighbours on a vessel are not alike
    on_vessels = larger.clean["superficial"][:, 1:] > 0.3
    steps = np.diff(larger.linear["superficial"], axis=1)[on_vessels]
    assert on_vessels.sum() > 2000 and (steps != 0).mean() > 0.95
    # the record has its maps on the grid of the A-scans
    assert larger.record["rise"].shape == (100, 100)


def test_the_gain_of_a_slab_scales_its_flow(few: Tables) -> None:
    rules, held = PRESETS["angiovue_3mm"].slabs, UNDER_NOTICE["angiovue_3mm"]
    assert list(rules) == ["superficial", "deep", "all"]
    assert [rule.gain for rule in rules.values()] == [
        held[f"slabs.{slab}.gain"] for slab in rules
    ]
    doubled = {
        name: dataclasses.replace(rule, gain=2.0 * rule.gain) for name, rule in rules.items()
    }
    without = {name: dataclasses.replace(rule, gain=0.0) for name, rule in rules.items()}

    shots = {
        gain: acquire(build_scene(*few, FLAT, small(slabs=slabs)), 8, CORE)
        for gain, slabs in ((1.0, rules), (2.0, doubled), (0.0, without))
    }

    for slab, rule in rules.items():
        assert shots[1.0].linear[slab].max() > 0.5
        assert shots[2.0].linear[slab] == pytest.approx(
            2.0 * shots[1.0].linear[slab], rel=1e-6
        )
        assert not shots[0.0].linear[slab].any() and not shots[0.0].images[slab].any()
        # the noise-free signal has no gain
        assert np.array_equal(shots[2.0].clean[slab], shots[1.0].clean[slab])
    # of the same vessels, the slab of both shows what the superficial slab shows, by
    # the ratio of their gains, where the deep slab holds nothing
    upper = shots[1.0].clean["deep"] == 0.0
    ratio = rules["all"].gain / rules["superficial"].gain
    assert ratio > 1 and shots[1.0].linear["all"][upper] == pytest.approx(
        ratio * shots[1.0].linear["superficial"][upper], rel=1e-6
    )
    # on a field without vessels the picture of a slab is the same for every gain: black
    # without static noise, and with it the noise, on which the gain does not act
    nodes, segments, meta = om.empty_field(1.0)
    of_noise = []
    for slabs in (rules, doubled, without):
        made = build_scene(nodes, segments, meta, FLAT, small(slabs=slabs))
        empty = acquire(made, 8, CORE)
        assert all(not picture.any() for picture in empty.images.values())
        assert empty.record["counts"]["lumen_outside_slabs"] == 0.0
        assert set(empty.record["counts"]["lumen_unseen"].values()) == {0.0}
        of_noise.append(acquire(made, 8, NOISY))
    for slab in rules:
        assert of_noise[0].linear[slab].mean() > 0.05 and of_noise[0].images[slab].any()
        for other in of_noise[1:]:
            assert np.array_equal(other.linear[slab], of_noise[0].linear[slab]), slab
            assert np.array_equal(other.images[slab], of_noise[0].images[slab]), slab
    # and in a scan with tails the gain of a slab acts on its own flow, not on the tail
    # that the vessels above it leave in it: where the tail is all that the deep slab
    # shows, the slab shows the same with any gain
    for gain, slabs in ((1.0, rules), (2.0, doubled)):
        shots[gain] = acquire(build_scene(*few, FLAT, small(slabs=slabs)), 8, WITH_TAILS)
    left = [shots[gain].record["replica_left"]["deep"] for gain in (1.0, 2.0)]
    tail_alone, flow_alone = left[0] & left[1], ~left[0] & ~left[1]
    once, twice = shots[1.0].linear["deep"], shots[2.0].linear["deep"]
    assert tail_alone.sum() > 200 and once[tail_alone].min() > 0.0
    assert np.array_equal(twice[tail_alone], once[tail_alone])
    assert (once[flow_alone] > 0.5).sum() > 200
    assert twice[flow_alone] == pytest.approx(2.0 * once[flow_alone], rel=1e-6)


def test_the_display_gain_and_the_black_of_a_scan(few: Tables) -> None:
    made = build_scene(*few, FLAT, small())
    nominal = acquire(made, 6, CORE, ["superficial"])

    brighter = acquire(made, 6, dataclasses.replace(CORE, display_gain=1.2), ["superficial"])
    raised = acquire(made, 6, dataclasses.replace(CORE, black_shift=0.1), ["superficial"])

    assert brighter.linear["superficial"] == pytest.approx(
        1.2 * nominal.linear["superficial"], rel=1e-6
    )
    assert np.array_equal(brighter.clean["superficial"], nominal.clean["superficial"])
    assert (brighter.images["superficial"] >= nominal.images["superficial"]).all()
    # a black that is raised by 0.1 V shows what lies below it as black
    assert np.array_equal(raised.linear["superficial"], nominal.linear["superficial"])
    linear = nominal.linear["superficial"].astype(np.float64)
    display = made.preset.display
    by_hand = grey_levels(linear, 0.1, display.white, display.gamma, display.levels)
    assert_greys_alike(raised.images["superficial"], by_hand, display.levels)
    assert not raised.images["superficial"][linear <= 0.1].any()
    assert (raised.images["superficial"] <= nominal.images["superficial"]).all()


def test_a_white_for_every_picture_puts_its_percentile_at_its_grey_level(eye: Tables) -> None:
    """A Triton shows a percentile of the superficial picture at a grey level of its
    display, whatever the picture: there the display gain of a scan changes
    nothing."""
    device, held = small("triton_3mm"), UNDER_NOTICE["triton_3mm"]
    percentile, grey = device.display.white_percentile, device.display.white_grey
    assert percentile == held["display.white_percentile"]
    assert grey == held["display.white_grey"]
    before_file = build_scene(*eye, FLAT, shown(device, jpeg_quality=None))

    shots = {
        gain: acquire(before_file, 2, dataclasses.replace(CORE, display_gain=gain))
        for gain in (1.0, 0.7, 1.6)
    }

    nominal = shots[1.0]
    of_picture = np.percentile(nominal.images["superficial"], percentile)
    assert of_picture == pytest.approx(grey, abs=1.0)
    level = float(np.percentile(nominal.linear["superficial"].astype(np.float64), percentile))
    assert nominal.record["white"] == pytest.approx(level * 255.0 / grey, rel=1e-6)
    assert (nominal.images["superficial"] == 255).mean() < 1 - percentile / 100
    for gain in (0.7, 1.6):
        assert shots[gain].record["white"] == pytest.approx(
            gain * nominal.record["white"], rel=1e-9
        )
        assert shots[gain].linear["deep"] == pytest.approx(
            gain * nominal.linear["deep"], rel=1e-6
        )
        for slab in device.slabs:
            apart = shots[gain].images[slab].astype(int) - nominal.images[slab].astype(int)
            assert np.abs(apart).max() <= 1 and (apart != 0).mean() < 0.002, (gain, slab)
    # with a black above 0 the percentile lies at its grey level all the same
    raised = acquire(
        before_file, 2, dataclasses.replace(CORE, black_shift=0.08), ["superficial"]
    )
    of_picture = np.percentile(raised.images["superficial"], percentile)
    assert of_picture == pytest.approx(grey, abs=1.0)
    assert raised.record["white"] == pytest.approx(
        0.08 + (level - 0.08) * 255.0 / grey, rel=1e-6
    )
    # where the software of a device takes a local background away, the white is that
    # of the picture which is left
    busy = shown(device, jpeg_quality=None, local_background=(0.35, 60.0))
    left = acquire(build_scene(*eye, FLAT, busy), 2, CORE, ["superficial"])
    of_left = processed(
        left.linear["superficial"].astype(np.float64), busy.display, 1.0, 10.0
    )
    assert left.record["white"] == pytest.approx(
        float(np.percentile(of_left, percentile)) * 255.0 / grey, rel=1e-6
    )
    assert left.record["white"] < 0.9 * nominal.record["white"]
    of_picture = np.percentile(left.images["superficial"], percentile)
    assert of_picture == pytest.approx(grey, abs=1.0)
    # the device writes its pictures through a JPEG file, which moves grey levels a little
    through_file = acquire(build_scene(*eye, FLAT, device), 2, CORE)
    for slab in device.slabs:
        apart = through_file.images[slab].astype(int) - nominal.images[slab].astype(int)
        assert 0 < np.abs(apart).max() < 60 and np.abs(apart).mean() < 6
        assert np.array_equal(through_file.linear[slab], nominal.linear[slab])
        # a file of the quality of the preset, and of no other
        quality = device.display.jpeg_quality
        assert quality == held["display.jpeg_quality"] != 90
        assert np.array_equal(
            through_file.images[slab], exported(nominal.images[slab], 100, quality)
        )
        assert not np.array_equal(
            through_file.images[slab], exported(nominal.images[slab], 100, 90)
        )
    assert through_file.record["white"] == nominal.record["white"]
    # by hand: the white of a display by the level of a percentile
    display = device.display
    picture = np.linspace(0.0, 2.0, 201)
    at_percentile = 2.0 * percentile / 100.0
    assert white_of_shot(display, 0.0, picture) == pytest.approx(at_percentile * 255.0 / grey)
    white = white_of_shot(display, 0.2, picture)
    assert white == pytest.approx(0.2 + (at_percentile - 0.2) * 255.0 / grey)
    # under the rule "white" the gain of a scan divides the way from the black to that level
    # as it does the way to a white that is fixed; under the rule "picture" it says nothing
    moved = dataclasses.replace(display, gain_rule="white")
    assert white_of_shot(display, 0.2, picture, 1.25) == white
    assert white_of_shot(moved, 0.2, picture, 1.25) == pytest.approx(
        0.2 + (white - 0.2) / 1.25, rel=1e-12
    )
    fixed = dataclasses.replace(PRESETS["plex_6mm"].display, gain_rule="white")
    assert white_of_shot(fixed, 0.05, gain=1.25) == pytest.approx(0.05 + 1.5 / 1.25)
    assert white_of_shot(PRESETS["plex_6mm"].display, 0.045) == 1.55
    with pytest.raises(ValueError, match="takes its white from the picture"):
        white_of_shot(display, 0.0)


def test_what_the_software_of_a_device_takes_away() -> None:
    """Row offsets and a local background, by hand on a picture of 60 rows."""
    rng = np.random.default_rng(12)
    picture = 0.3 + 0.2 * rng.random((60, 80))
    picture[20] += 0.25
    nothing = Display(0.0, 1.0, None, 255, 1.0, 256, None, (0.0, 0.0), 0.0)
    assert np.array_equal(processed(picture, nothing, 1.0, 10.0), picture)

    of_rows = dataclasses.replace(nothing, row_offset_removal=0.65)
    rows = picture.mean(axis=1)
    trend = ndimage.gaussian_filter1d(rows, 15.0, mode="nearest")
    by_hand = np.maximum(picture - 0.65 * (rows - trend)[:, None], 0.0)
    without_offsets = processed(picture, of_rows, 1.0, 10.0)
    assert without_offsets == pytest.approx(by_hand, abs=1e-15)
    # the row that stood out stands out by about a third of what it did
    assert without_offsets[20].mean() - trend[20] == pytest.approx(
        0.35 * (rows[20] - trend[20]), rel=0.02
    )
    # the processing setting of a scan is a factor on what is taken
    half = processed(picture, of_rows, 0.5, 10.0)
    assert half == pytest.approx(
        np.maximum(picture - 0.325 * (rows - trend)[:, None], 0.0), abs=1e-15
    )
    assert np.array_equal(processed(picture, of_rows, 0.0, 10.0), picture)

    local = dataclasses.replace(nothing, local_background=(0.35, 60.0))
    around = ndimage.gaussian_filter(picture, 6.0, mode="nearest")
    assert processed(picture, local, 1.0, 10.0) == pytest.approx(
        np.maximum(picture - 0.35 * around, 0.0), abs=1e-15
    )
    # the sigma is a length: on a grid of half the pitch it is twice as many pixels
    finer = ndimage.gaussian_filter(picture, 12.0, mode="nearest")
    assert processed(picture, local, 1.0, 5.0) == pytest.approx(
        np.maximum(picture - 0.35 * finer, 0.0), abs=1e-15
    )
    # nothing falls below 0
    dark = np.zeros((60, 80))
    dark[:, 40] = 1.0
    assert (
        processed(
            dark, dataclasses.replace(local, local_background=(3.0, 20.0)), 1.0, 10.0
        ).min()
        == 0.0
    )
    # both, in the order of the chain: the rows first
    both = dataclasses.replace(local, row_offset_removal=0.65)
    assert processed(picture, both, 1.0, 10.0) == pytest.approx(
        np.maximum(
            by_hand - 0.35 * ndimage.gaussian_filter(by_hand, 6.0, mode="nearest"), 0.0
        ),
        abs=1e-15,
    )


def test_the_pictures_of_a_plex_elite_lose_their_local_background(eye: Tables) -> None:
    made = build_scene(*eye, FLAT, small("plex_3mm"))
    display = made.preset.display
    assert display.local_background == (0.35, 60.0) and display.row_offset_removal == 0.65

    as_processed = acquire(made, 4, CORE)
    untouched = acquire(made, 4, dataclasses.replace(CORE, processing=0.0))

    for slab in made.preset.slabs:
        # what stands before the display is the same
        assert np.array_equal(as_processed.linear[slab], untouched.linear[slab])
        ready = processed(as_processed.linear[slab], display, 1.0, made.grid.pitch_um)
        assert_greys_alike(
            as_processed.images[slab], grey_levels(ready, display.black, display.white)
        )
        assert_greys_alike(
            untouched.images[slab], grey_levels(untouched.linear[slab], 0.0, display.white)
        )
    assert (
        as_processed.images["superficial"].mean()
        < 0.8 * untouched.images["superficial"].mean()
    )
    assert (as_processed.images["superficial"] == 0).mean() > (
        untouched.images["superficial"] == 0
    ).mean()


def test_a_device_writes_its_picture_on_its_grid_and_through_its_file() -> None:
    rows, columns = np.indices((40, 40))
    grey = (3 * rows + 2 * columns).astype(np.uint8)

    assert np.array_equal(exported(grey, 40, None), grey)
    larger = exported(grey, 100, None)
    assert larger.shape == (100, 100) and larger.dtype == np.uint8
    assert larger[50, 50] == pytest.approx(float(grey[19:21, 19:21].mean()), abs=3.0)
    # resized bicubically, and not bilinearly: beside a step from grey 40 to grey 200
    # the picture dips under the one and rises over the other, which no mean of
    # neighbours does
    step = np.full((40, 40), 40, dtype=np.uint8)
    step[:, 20:] = 200
    enlarged = exported(step, 100, None)
    assert np.array_equal(enlarged, bicubic(step, 100))
    assert enlarged.min() < 37 and enlarged.max() > 203
    of_neighbours = Image.fromarray(step).resize((100, 100), Image.Resampling.BILINEAR)
    assert np.array(of_neighbours).min() == 40 and np.array(of_neighbours).max() == 200
    assert not np.array_equal(enlarged, np.array(of_neighbours))
    # through a JPEG file a picture comes back nearly as it was
    through_file = exported(grey, 40, 80)
    assert through_file.shape == (40, 40) and through_file.dtype == np.uint8
    assert 0 < np.abs(through_file.astype(int) - grey.astype(int)).max() < 12
    best = exported(grey, 40, 100)
    assert np.abs(best.astype(int) - grey.astype(int)).max() <= 2
    # what comes back can be written to: it is no view of the file
    through_file[0, 0] = 0


# ----------------------------------------------------------------------------
# the record of a shot
# ----------------------------------------------------------------------------
def test_a_shot_is_a_scan_of_its_own_scene_and_of_no_other(eye: Tables) -> None:
    """The record of a shot says of what it is a scan, and ``check_shot`` holds that
    against a scene: the preset with all of its numbers, the centre of the field, the
    eye, its vessels and the depths of its layers. Whatever differs is named, each thing
    beside the others, and a scene that is built again from the same tables is the same
    scene, whatever it keeps."""
    nodes, segments, meta = eye
    device = small("plex_3mm_matched")
    made = build_scene(*eye, FLAT, device)
    shot = acquire(made, 1, CORE, ["superficial"])
    for same in (
        made,
        made.without_cache(),
        build_scene(*eye, FLAT, dataclasses.replace(device)),
    ):
        check_shot(same, shot)
        assert acquire(same, 1, CORE, ["deep"]).record["scene_sha256"] == (
            shot.record["scene_sha256"]
        )

    white, outer = device.display.white, device.noise[1]
    another_camera = dataclasses.replace(
        device,
        gaps=None,
        display=dataclasses.replace(device.display, white=0.9),
        noise=(device.noise[0], dataclasses.replace(outer, offset=0.31)),
    )
    by_name = small("plex_3mm")
    under_its_name = dataclasses.replace(by_name, name="plex_3mm_matched")
    # a vessel that no beam of the field can reach is none of the scene
    beside, wider = segments.copy(), segments.copy()
    in_reach = np.isin(np.arange(len(segments)), made.pieces.row)
    assert 0 < in_reach.sum() < len(segments)
    beside.loc[~in_reach, "radius"] *= 1.01
    check_shot(build_scene(nodes, beside, meta, FLAT, device), shot)
    wider.loc[segments.index[made.pieces.row[0]], "radius"] *= 1.01
    deeper = flat({**FLAT_DEPTHS_UM, "RPE": FLAT_DEPTHS_UM["RPE"] + 10.0})
    of_another_eye = {**meta, "seed": 99}
    others = {
        r"made with a preset 'plex_3mm_matched' that is another than that of the scene: "
        rf"noise\.1\.offset \({outer.offset} and 0\.31\), display\.white \({white} and "
        r"0\.9\), gaps\.$": build_scene(*eye, FLAT, another_camera),
        "made with the preset 'plex_3mm_matched', and the scene has 'plex_3mm'": build_scene(
            *eye, FLAT, by_name
        ),
        r"another than that of the scene: export_pixels \(100 and 80\)\.$": build_scene(
            *eye, FLAT, small("plex_3mm_matched", export_pixels=80)
        ),
        r"another than that of the scene: beam_fwhm_um \(.*, \d\d more\.$": build_scene(
            *eye, FLAT, under_its_name
        ),
        r"field lies about \(0\.0, 0\.0\) mm, and that of the scene about \(0\.05, 0\.0\)": (
            build_scene(*eye, FLAT, device, (0.05, 0.0))
        ),
        "of the eye of the seed 7, and that of the scene of the seed 99": build_scene(
            nodes, segments, of_another_eye, FLAT, device
        ),
        "network has other vessels in the field.*, or its layers lie at other depths": (
            build_scene(nodes, wider, meta, FLAT, device)
        ),
        "or its layers lie at other depths": build_scene(*eye, deeper, device),
        "'plex_3mm'; its field lies about .*; its network is of the eye of the seed 7,": (
            build_scene(nodes, segments, of_another_eye, FLAT, by_name, (0.05, 0.0))
        ),
    }
    for said, other in others.items():
        with pytest.raises(
            ValueError, match=f"The shot is not a scan of this scene: .*{said}"
        ):
            check_shot(other, shot)

    # a record that does not say it is refused by what it lacks
    for lacking in ("preset", "preset_changes", "field", "network", "scene_sha256"):
        record = {key: value for key, value in shot.record.items() if key != lacking}
        with pytest.raises(
            ValueError,
            match=f"does not say of which scene it is a scan.*KeyError: '{lacking}'",
        ):
            check_shot(made, dataclasses.replace(shot, record=record))


def test_the_record_of_a_shot(eye: Tables) -> None:
    rules = PRESETS["angiovue_3mm"].slabs
    device = small(
        smooth_px=0.6, slabs={**rules, "deep": dataclasses.replace(rules["deep"], gain=1.3)}
    )
    made = build_scene(*eye, FLAT, device)
    scan = dataclasses.replace(CORE, speckle=1.1, defocus_um=4.0, display_gain=0.95)

    shot = acquire(made, 2**70 + 3, scan, ["superficial", "deep"])

    record = shot.record
    assert record["preset"] == "angiovue_3mm" and record["seed"] == 2**70 + 3
    # the fields in which the preset is not the preset of its name, with their values
    assert set(record["preset_changes"]) == {*PATTERN, "smooth_px", "slabs"}
    assert record["preset_changes"]["a_scans"] == 100
    assert record["preset_changes"]["slabs"]["deep"]["gain"] == 1.3
    assert type(record["preset_changes"]["slabs"]) is dict
    assert record["acquisition"] == dataclasses.asdict(scan)
    assert record["beam_um"] == math.hypot(8.6, 4.0)
    of_looks = looks_gain(device.speckle_cv * 1.1, device.looks_max)
    assert record["plateau_gain"] == plateau_gain(device, 1.1) == of_looks
    assert record["white"] == device.display.white
    # the forms with which the pictures were made, also where they are those of the
    # preset of the name
    assert record["forms"] == {**FORMS["angiovue_3mm"], **forms_that_are_off()}
    assert record["network"] == {
        "seed": 7,
        "anat": eye[2]["anat"],
        "traits": {"pit_width": 0.3},
    }
    # the field that was scanned, and one text for what was found in it
    assert record["field"] == {"centre_mm": (0.0, 0.0), "field_mm": 1.0, "a_scans": 100}
    assert len(record["scene_sha256"]) == 64 and int(record["scene_sha256"], 16) > 0
    # one entry for each volume, with its fast axis; nothing moved and nothing was lost:
    # every A-scan read at its own place
    assert [volume["fast_axis"] for volume in record["volumes"]] == ["x", "y"]
    for volume in record["volumes"]:
        assert volume["events"] == [] and volume["blinks"] == []
        assert volume["offset_px"].shape == volume["offset_um"].shape == (100, 2)
        assert not volume["offset_px"].any() and not volume["offset_um"].any()
        assert volume["shift_px"].shape == (100, 100, 2)
        assert volume["shift_px"].dtype == np.int64 and not volume["shift_px"].any()
    assert record["strips"] == [] and record["limited"] == 0
    for name, kind, value in (
        ("reflectance_log10", np.float32, 0.0),
        ("rise", np.float32, 0.0),
        ("line_gain", np.float32, 1.0),
        ("blink", np.bool_, False),
        ("displacement_um", np.float32, 0.0),
        ("doubling_um", np.float32, 0.0),
    ):
        assert record[name].shape == (100, 100) and record[name].dtype == kind, name
        assert (record[name] == value).all(), name
    # the reflectance by its four parts, each a map of its own, and three masks of
    # where a tail acted, by slab: nothing in this scan
    assert list(record["reflectance_parts"]) == ["signal", "vignette", "tilt", "floaters"]
    for part in record["reflectance_parts"].values():
        assert part.shape == (100, 100) and part.dtype == np.float32 and not part.any()
    for name in ("replica", "replica_left", "removed_flow"):
        assert list(record[name]) == ["superficial", "deep"]
        assert all(
            mask.dtype == np.bool_ and mask.shape == (100, 100) and not mask.any()
            for mask in record[name].values()
        )
    # no slab of a preset without these forms loses a share of its flow to the removal, is
    # left with a grey or gets a part of the loss back, and no scan of it spreads a share of
    # the flow
    assert record["forms"]["removal_loss"] == 0.0 and record["lost_to_removal"] == {}
    assert record["forms"]["removal_grey"] == 0.0 and record["grey_of_removal"] == {}
    assert record["forms"]["removal_even"][0] == 0.0 and record["back_from_removal"] == {}
    assert record["forms"]["sharpness"] is None and record["share_spread"] is None
    counts = record["counts"]
    assert list(counts) == [
        "lumen_fraction",
        "lumen_outside_slabs",
        "lumen_unseen",
        "segments_without_speed",
        "segments_with_speed_0",
    ]
    assert counts["lumen_fraction"] == {
        slab: made.counts["lumen_fraction"][slab] for slab in ("superficial", "deep")
    }
    assert counts["lumen_outside_slabs"] == 0.0
    assert 0.0 < counts["lumen_unseen"]["deep"] < counts["lumen_unseen"]["superficial"] < 0.5
    # but for its maps and the offsets of its B-scans a record is plain: it can be
    # written as it is
    plain = {
        key: value
        for key, value in record.items()
        if not isinstance(value, (np.ndarray, list))
    }
    masks = ("replica", "replica_left", "removed_flow")
    maps = (*masks, "lost_to_removal", "grey_of_removal", "back_from_removal")
    plain = {
        key: value for key, value in plain.items() if key not in ("reflectance_parts", *maps)
    }
    assert list(plain) == [
        "preset",
        "preset_changes",
        "forms",
        "seed",
        "acquisition",
        "beam_um",
        "plateau_gain",
        "white",
        "network",
        "field",
        "scene_sha256",
        "limited",
        "share_spread",
        "counts",
    ]
    written = json.loads(json.dumps(plain))
    assert written["counts"] == counts and written["seed"] == 2**70 + 3
    assert written["preset_changes"]["slabs"]["deep"]["top"] == ["IPL_INL", -9.0]
    nothing = [0.0, 0.0]
    pairs = ("scale_per_um", "background_wide", "removal_near", "removal_noise")
    more = ("removal_background", "foot_grey", "rows", "thin_power")
    others = ("noise_beside_flow", "skew", "removal_haze", "speckle_even")
    last = ("seam_um", "removal_noise_near", "removal_even", "removal_wide")
    as_lists = {
        **dict.fromkeys((*pairs, *more, *others, *last), nothing),
        **dict.fromkeys(("clusters", "strokes_px"), [nothing, nothing]),
    }
    assert written["forms"] == {**record["forms"], **as_lists}
    # a preset with other forms says so in both places
    noise = device.noise
    other = dataclasses.replace(
        device,
        look_law="weibull",
        speckle_pairs=2,
        speckle_cv=0.6,
        looks_rule="at_least_one",
        speckle_depth_um=11.0,
        looks_max=12.0,
        tail_by_calibre_um=30.0,
        noise=(noise[0], dataclasses.replace(noise[1], scale_per_um=0.002)),
    )
    of_other = acquire(build_scene(*eye, FLAT, other), 1, CORE, ["deep"]).record
    assert of_other["forms"] == {
        "look_law": "weibull",
        "speckle_pairs": 2,
        "looks_rule": "at_least_one",
        "speckle_depth_um": 11.0,
        "looks_max": 12.0,
        "tail_by_calibre_um": 30.0,
        "scale_per_um": (0.0, 0.002),
        **forms_that_are_off(),
    }
    assert {"look_law", "speckle_pairs", "looks_rule", "tail_by_calibre_um", "noise"} < set(
        of_other["preset_changes"]
    )
    assert of_other["plateau_gain"] == plateau_gain(other) < looks_gain(0.6, 12, "weibull", 2)
    # a preset of the list has no changes, and one of another name has every field
    assert (
        acquire(
            build_scene(*om.empty_field(3.0), FLAT, PRESETS["plex_3mm"]), 1, QUIET, ["retina"]
        ).record["preset_changes"]
        == {}
    )
    renamed = dataclasses.replace(small(), name="bench")
    of_renamed = acquire(build_scene(*eye, FLAT, renamed), 1, QUIET, ["deep"]).record
    assert of_renamed["preset"] == "bench" and len(of_renamed["preset_changes"]) == 54
    assert len(dataclasses.fields(Preset)) == 54
    # one volume, one entry
    assert (
        len(acquire(build_scene(*eye, FLAT, small("triton_3mm")), 1, QUIET).record["volumes"])
        == 1
    )


def test_the_record_of_a_scan_with_reflectance_noise_and_tails(scene_of_eye: Scene) -> None:
    """The record says what the reflectance of the scan was, part by part, and where a
    tail acted: every key of a scan with nothing of the kind, with what happened."""
    shot = acquire(scene_of_eye, 5, BUSY)
    of_core = acquire(scene_of_eye, 5, CORE).record

    record = shot.record
    assert list(record) == list(of_core)
    assert record["acquisition"] == dataclasses.asdict(BUSY)
    # the reflectance is the sum of its parts: the level of the scan, and three that
    # only take away
    parts = record["reflectance_parts"]
    assert list(parts) == ["signal", "vignette", "tilt", "floaters"]
    assert (parts["signal"] == np.float32(BUSY.signal)).all()
    for name in ("vignette", "tilt", "floaters"):
        assert parts[name].dtype == np.float32 and parts[name].shape == (100, 100)
        assert parts[name].max() <= 0.0 > parts[name].min(), name
    total = sum(part.astype(np.float64) for part in parts.values())
    assert record["reflectance_log10"].dtype == np.float32
    assert record["reflectance_log10"] == pytest.approx(total, abs=1e-6)
    # the vignette is strongest in the corners and nothing at the centre
    assert parts["vignette"][0, 0] == pytest.approx(-BUSY.vignette * 0.99**4, rel=1e-6)
    assert abs(parts["vignette"][49:51, 49:51]).max() < 1e-8
    # the masks: on the grid of the A-scans, by the slabs asked for; a slab from the
    # inner surface has no tail, and the deep slab of this eye has
    for name in ("replica", "replica_left", "removed_flow"):
        assert list(record[name]) == ["superficial", "deep", "all"]
        for slab, mask in record[name].items():
            assert mask.dtype == np.bool_ and mask.shape == (100, 100)
            assert mask.any() == (slab == "deep"), (name, slab)
    replica, left = record["replica"]["deep"], record["replica_left"]["deep"]
    assert 0.02 < left.mean() < replica.mean() < 0.5
    # what the removal leaves of a tail is less than the tail: it stands out at fewer
    # places, and at none where the tail did not
    assert not (left & ~replica).any()
    # the part of a scan that the chain does not have is as it is in every record
    for name in ("rise", "line_gain", "blink", "displacement_um", "doubling_um"):
        assert np.array_equal(record[name], of_core[name]), name
    assert record["volumes"][0]["events"] == [] and record["strips"] == []


# ----------------------------------------------------------------------------
# the bench
# ----------------------------------------------------------------------------
def test_the_channels_of_the_bench_through_the_noise_free_chain(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Round channels of 8 to 64 um, each alone in a field of 96 A-scans a side at a
    sampling step of 11.5 um, read as the bench study read its chip: the mean of the
    pixels above half of the maximum, over that of the channel of 64 um.

    A chip has none of the blur of a living eye, for which the smoothing of a preset
    stands. Without it the channels of 24 and 32 um are within the tolerance of the
    published ratios, and those of 8 and 12 um, which the law leaves low, are printed.
    With the smoothing of the preset every channel reads lower: the values are held as
    they are, and no channel is asked to miss its published ratio (the one of 24 um
    does, by 0.008, as long as the smoothing is the start value that it is)."""
    step = om.SU_STEPS_UM[0]
    target = om.BENCH["B3"]

    def channels(smooth_px: float) -> dict[str, float]:
        def render(
            nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any], seed: int
        ) -> dict[str, np.ndarray]:
            chip = preset(
                "angiovue_3mm",
                field_mm=meta["field"]["side"],
                a_scans=om.SU_SCANS,
                b_scans=om.SU_SCANS,
                export_pixels=om.SU_SCANS,
                volumes=1,
                overlap_b=overlap_b(step),
                smooth_px=smooth_px,
            )
            made = build_scene(nodes, segments, meta, FLAT, chip)
            shot = acquire(made, seed, QUIET, ["superficial"])
            return {
                "picture": shot.images["superficial"],
                "linear": shot.linear["superficial"],
            }

        read: dict[str, float] = om.su_channels(render, steps_um=(step,))[
            "relative_to_widest"
        ][str(step)]
        return read

    of_chip, of_preset = channels(0.0), channels(PRESETS["angiovue_3mm"].smooth_px)

    for width in ("24", "32"):
        assert target.near(of_chip[width], width), (width, of_chip[width])
    assert of_chip["8"] < of_chip["12"] < of_chip["24"] < of_chip["32"] < of_chip["64"] == 1.0
    assert of_chip == pytest.approx(
        {"8": 0.713, "12": 0.810, "24": 0.919, "32": 0.949, "64": 1.0}, abs=0.01
    )
    assert target.near(of_preset["32"], "32")
    assert of_preset == pytest.approx(
        {"8": 0.607, "12": 0.714, "24": 0.876, "32": 0.922, "64": 1.0}, abs=0.01
    )
    with capsys.disabled():
        for words, ratios in (
            ("without smoothing", of_chip),
            ("smoothed as the preset", of_preset),
        ):
            print(
                f"\nchannels of 8, 12, 24 and 32 um over the channel of 64 um, {words}: "
                + ", ".join(f"{ratios[width]:.3f}" for width in target.published)
                + " (published: "
                + ", ".join(f"{value:.3f}" for value in target.published.values())
                + ")",
                end="",
            )
        print()


# ----------------------------------------------------------------------------
# the first check of the core
# ----------------------------------------------------------------------------
# The windows of the first check, each for the mean of four seeds of the superficial
# picture: capillary ridges over V, their beading, the grain of wide vessels, and the
# widths at half height of ridges and of wide vessels in um.
FIRST_CHECK = {
    "ridge_brightness_rel": (0.441, 0.465),
    "ridge_beading_cv": (0.158, 0.178),
    "wide_grain_cv": (0.101, 0.125),
    "ridge_fwhm_um": (17.7, 18.9),
    "wide_fwhm_um": (62.0, 65.0),
}
# The same for three networks of the cache directory, with the median grey over V of each.
ON_CACHED = {
    "ridge_brightness_rel": (0.530, 0.562),
    "ridge_beading_cv": (0.147, 0.169),
    "wide_grain_cv": (0.100, 0.128),
}
MEDIAN_OF_CACHED = {
    "mesh_2001_3": (0.265, 0.288),
    "units_2001_3": (0.235, 0.256),
    "growth_2001_3": (0.251, 0.273),
}


def mean_of_four_seeds(made: Scene) -> dict[str, float]:
    """The measures of the superficial picture of a scene, each as the mean over the
    scans of the seeds 1 to 4 with speckle and without static noise, tails or motion."""
    measured = []
    for seed in (1, 2, 3, 4):
        picture = acquire(made, seed, CORE, ["superficial"]).images["superficial"]
        valid = om.valid_mask(made.preset.name, picture.shape)
        scan = om.measure_scan(
            {"superficial": picture.astype(np.float32)}, made.grid.pitch_um, valid
        )
        measured.append(scan["superficial"])
    return {
        key: float(np.mean([one[key] for one in measured]))
        for key in (*FIRST_CHECK, "grey_p50_rel")
    }


def test_the_first_check_of_the_core_on_the_synthetic_network(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The core of the chain on a mesh of capillaries of 6.5 um with three vessels of 60
    um, as an AngioVue scans 3 mm: beam, law, looks, speckle, projection, merging and
    display together give the brightness of a capillary against a wide vessel, the
    beading of capillaries, the grain of wide vessels and both widths. Over 24 seeds
    the five measures are 0.454, 0.168, 0.113, 18.3 um and 63.5 um, with standard
    deviations between single seeds of 0.002, 0.002, 0.004, 0.02 um and 0.2 um.

    The windows are failed by a speckle 0.10 below or above that of the preset, by an overlap
    constant of 0.60, by a smoothing of 0.8 pixels, by one volume in place of two, by
    half or twice the looks seen, by a beam of 11.8 um (ridges 20.6 um wide) and,
    only just, by a beam that does not travel along the fast axis (ridges 17.6 um wide).
    They are not failed by another correlation of the speckle along the fast axis."""
    device = preset("angiovue_3mm", flow_alpha_per_ms=0.0)
    made = build_scene(*gate_network(), FLAT, device)
    assert len(made.pieces) == 17374 and (made.pieces.weight == 1.0).all()

    found = mean_of_four_seeds(made)

    with capsys.disabled():
        print(
            "\nfirst check, synthetic network: "
            + ", ".join(f"{key} {found[key]:.4f}" for key in FIRST_CHECK)
        )
    for key, (least, most) in FIRST_CHECK.items():
        assert least <= found[key] <= most, (key, found[key])


@pytest.mark.parametrize("name", list(MEDIAN_OF_CACHED))
def test_the_first_check_of_the_core_on_a_cached_network(
    name: str, capsys: pytest.CaptureFixture[str]
) -> None:
    """The same on a test network of capillary beds that is not part of the package
    (``octa_gate/`` in the cache directory), with the response to flow off."""
    nodes, segments, meta, _ = cached(name)
    device = preset("angiovue_3mm", flow_alpha_per_ms=0.0)
    made = build_scene(*legacy_network(nodes, segments, meta), device)

    found = mean_of_four_seeds(made)

    keys = (*ON_CACHED, "grey_p50_rel")
    with capsys.disabled():
        print(
            f"\nfirst check, {name}: " + ", ".join(f"{key} {found[key]:.4f}" for key in keys)
        )
    for key, (least, most) in {**ON_CACHED, "grey_p50_rel": MEDIAN_OF_CACHED[name]}.items():
        assert least <= found[key] <= most, (key, found[key])


@pytest.mark.parametrize("flow", ["saturated", "by the speeds of the network"])
def test_the_trunks_of_a_wide_field_are_not_in_the_deep_slab(
    flow: str, capsys: pytest.CaptureFixture[str]
) -> None:
    """A field of 6 mm holds the trunks of an eye, and a deep slab shows of a trunk
    what its tail is, not the trunk: on an AngioVue, which removes nothing at 6 mm, the
    deep picture reads 0.55 to 0.70 V where the superficial picture has a wide vessel
    (real pictures of that device: 0.63; a chain in which every look of a trunk reaches
    the deep slab: 0.96); on a Triton, which removes projections, the deep picture is
    over those vessels neither brighter nor darker than beside them, a copy between
    -0.2 and +0.2 (real pictures: -0.05; such a chain: +0.75). Each is the mean of two
    scans of a test eye that is not part of the package (``octa_gate/`` in the cache
    directory, with its layer file), in the nominal scan without motion: once with the
    response to flow off, with which the two windows were set, and once with the speeds
    that the network has."""
    nodes, segments, meta, layer_grid = cached("2001_fovea6mm")
    if layer_grid is None:
        pytest.skip("not cached: the layer file of the network 2001_fovea6mm")
    changes = {"flow_alpha_per_ms": 0.0} if flow == "saturated" else {}
    found = {}
    for name in ("angiovue_6mm_hd", "triton_6mm"):
        device = preset(name, **changes)
        tables = legacy_network(nodes, segments, meta, layer_grid=layer_grid)
        made = build_scene(*tables, device)
        of_seeds = []
        for seed in (1, 2):
            shot = acquire(made, seed, NOISY, ["superficial", "deep"])
            pictures = {slab: grey.astype(np.float32) for slab, grey in shot.images.items()}
            valid = om.valid_mask(device.name, shot.images["deep"].shape)
            scan = om.measure_scan(pictures, made.grid.pitch_um, valid)
            deep = scan["deep"]
            of_seeds.append(
                (
                    deep["pair_deep_on_wide"] / scan["superficial"]["V"],
                    deep["pair_copy_of_wide_vessels"],
                    deep["pair_correlation"],
                )
            )
        found[name] = np.mean(of_seeds, axis=0)

    with capsys.disabled():
        print(
            f"\ntrunks in the deep slab, flow {flow}: "
            + "; ".join(
                f"{name} on wide vessels {on_wide:.3f} V, copy {copy:+.3f}, "
                f"correlation {correlation:.3f}"
                for name, (on_wide, copy, correlation) in found.items()
            )
        )
    assert not PRESETS["angiovue_6mm_hd"].slabs["deep"].removal
    assert PRESETS["triton_6mm"].slabs["deep"].removal
    assert 0.55 <= found["angiovue_6mm_hd"][0] <= 0.70
    assert -0.2 <= found["triton_6mm"][1] <= 0.2
    # without a removal the copy of the trunks is plain to see, and with it it is not
    assert found["angiovue_6mm_hd"][1] > 0.3 and found["angiovue_6mm_hd"][2] > 0.3
    assert abs(found["triton_6mm"][2]) < 0.15


# ----------------------------------------------------------------------------
# what a scan costs
# ----------------------------------------------------------------------------
# Builds the scene of a dense network in a process of its own, scans it twice with
# speckle and nothing else, once more with static noise and tails and once with three
# times the motion of the device as well, and measures the first scan. Prints the pieces
# of the scene; the seconds of the build, of the first scan, of the second, of the
# third, of the fourth and of the measures, first as the time that the processor worked
# for the process and then by the clock; the A-scans that the fourth scan read beside
# their place, in either volume; and the peak of the process in MB (nan where the
# system does not keep it).
COST_SCRIPT = """
import sys, time
import numpy as np
sys.path.insert(0, sys.argv[3])
import octa_helpers
from vivarium_eye_vessels.octa.acquire import acquire
from vivarium_eye_vessels.octa.presets import PRESETS
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.octa.scene import build_scene
from vivarium_eye_vessels.vnv import octa_measures as om

device = PRESETS[sys.argv[1]]
tables = octa_helpers.dense_network(device, float(sys.argv[2]))
worked, clock = [time.process_time()], [time.perf_counter()]

def done():
    worked.append(time.process_time())
    clock.append(time.perf_counter())

made = build_scene(*tables, octa_helpers.FLAT, device)
done()
shot = acquire(made, 1, octa_helpers.CORE)
done()
acquire(made, 2, octa_helpers.CORE)
done()
acquire(made, 2, Acquisition(motion=0.0))
done()
moved = acquire(made, 2, Acquisition(motion=3.0)).record
done()
displaced = int((moved["displacement_um"] > 0).sum())
pictures = {"superficial": shot.images["superficial"].astype(np.float32)}
valid = om.valid_mask(device.name, pictures["superficial"].shape)
om.measure_scan(pictures, made.grid.pitch_um, valid)
done()
peak = float("nan")
try:
    with open("/proc/self/status") as status:
        marks = [line.split()[1] for line in status if line.startswith("VmHWM:")]
    peak = float(marks[0]) / 1024.0
except (OSError, IndexError):
    pass
print(made.counts["segments_in_field"], *np.diff(worked), *np.diff(clock), displaced, peak)
"""


@pytest.mark.parametrize(
    "device, spacing, segments, limit_gb",
    [("angiovue_3mm", 0.086, 90_000, 0.9), ("plex_6mm", 0.0815, 370_000, 2.0)],
)
def test_what_a_scan_costs(
    device: str,
    spacing: float,
    segments: int,
    limit_gb: float,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A scene of 90,000 segments at 3 mm, built, scanned and measured, stays under 0.9
    GB, and one of 370,000 at 6 mm under 2 GB: the whole process. The seconds are
    printed, as the time that the processor worked for the process and, in brackets, by
    the clock. At 3 mm a build of more than 40 s or a scan of more than 10 s of work,
    the first of a scene, one with static noise and tails or one with displaced
    B-scans, is warned of and not failed. The work is what one core does, however busy
    the machine is: by the clock a scan takes as much longer as other jobs take of the
    cores."""
    ran = subprocess.run(
        [sys.executable, "-c", COST_SCRIPT, device, str(spacing), str(Path(__file__).parent)],
        check=True,
        capture_output=True,
        text=True,
        env=os.environ,
    )

    in_field, *seconds, displaced, peak_mb = (float(number) for number in ran.stdout.split())
    built, first, second, nominal, moving, measured = seconds[:6]
    by_clock = seconds[6:]

    with capsys.disabled():
        print(
            f"\n{device}, {in_field:,.0f} segments: scene built in {built:.1f} s "
            f"({by_clock[0]:.1f} s by the clock), first scan {first:.1f} s "
            f"({by_clock[1]:.1f} s; with the cells under the beam), second scan "
            f"{second:.1f} s ({by_clock[2]:.1f} s), a scan with static noise and tails "
            f"{nominal:.1f} s ({by_clock[3]:.1f} s), the same with three times the "
            f"motion of the device, in which {displaced:,.0f} A-scans read beside their "
            f"place, {moving:.1f} s ({by_clock[4]:.1f} s), measures of one picture "
            f"{measured:.1f} s ({by_clock[5]:.1f} s), peak of the process {peak_mb:.0f} MB"
        )
    assert segments <= in_field < 1.1 * segments and len(by_clock) == 6
    # the scan with motion has displaced B-scans, in thousands of A-scans
    assert displaced > 3000
    if device == "angiovue_3mm" and (built > 40.0 or max(first, nominal, moving) > 10.0):
        warnings.warn(
            f"A scene of {in_field:,.0f} segments for {device} was built in {built:.1f} s "
            f"and scanned in {first:.1f} s of work on one core, with static noise and "
            f"tails in {nominal:.1f} s and with displaced B-scans in {moving:.1f} s: "
            "more than 40 s or more than 10 s.",
            stacklevel=1,
        )
    if math.isnan(peak_mb):
        pytest.skip("This system does not keep the peak of the memory of a process.")
    assert peak_mb < 1024.0 * limit_gb
