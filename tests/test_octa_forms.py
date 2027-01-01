"""The thirty-six forms of the OCTA instrument that are off unless a preset has them.

What the removal of projections does to a slab: it takes a share of its flow where a vessel
lies above it (``removal_loss``), by a power of what a scan shows there (``removal_power``),
which is evened first (``removal_reach_um``), and gives a part of that back as a soft grey
(``removal_even``); it leaves a faint copy of the vessel above (``removal_grey``), and less of
one where the slab shows little flow of its own (``removal_near``); it takes a level from the
noise of the slab and leaves it the rougher (``removal_noise``), and does less of that where
the slab shows little flow of its own (``removal_noise_near``); and what it leaves of the
noise is the stronger the more flow is near (``noise_beside_flow``). Such a slab loses a
background and a wide one of its own (``removal_background``, ``removal_wide``), and has a
haze about the vessels above it (``removal_haze``), a soft grey about the feet of the venules
that rise from it (``foot_grey``) and a faint grey ground in patches of the tissue (``veil``).

A slab below the first has a speckle of its own (``speckle_below``); the speckle evens out
over a wide vessel (``speckle_even``), that of neighbouring A-scans is alike as the spots of a
beam overlap (``speckle_rule``), and so is that of neighbouring B-scans
(``speckle_across``). A thin vessel has gaps where no red cell passed
(``gaps``), and every small
vessel of the two deeper beds gives a share of its signal that is its own (``uneven``). The
blur beyond the beam is another across the rows than along them (``smooth_across``), and a
share of the flow is spread over the places about it (``sharpness``).

A display takes the local background of a picture that is held at a level and counts from
another on (``background_most``, ``background_from``), and a second background over a wider
reach (``background_wide``); it reads the offset of a row about every place of it
(``row_offset_over_um``) and takes it as a factor on the row (``row_offset_rule``); the gain
of a scan moves its white alone (``gain_rule``), and its curve bends near the white
(``shoulder``). The eye drifts, so that every B-scan of a volume lies a little aside of the
one before it (``drift_um``, ``drift_even``, ``drift_back``), and makes a step of its own
before a few of them (``seam_rate``, ``seam_um``, ``seam_again``). And five are of the static
noise of a zone, which comes in clusters (``clusters``), has a part that every row has in
common (``rows``), is the stronger the less tissue of the zone a slab holds (``thin_power``),
is drawn out into strokes (``strokes_px``) and leans to bright values (``skew``).

The rules that are held here are worked out a second time, with code of the tests' own: a
Gaussian as the matrix of its weights, the places without a red cell from the looks of blood
place by place, a slab that loses a share of its flow and has a copy in it from the
projections that it is composed of, and the walk of a drift B-scan by B-scan. What is random
is held against numbers that are drawn here from the generators that the rule names. Then the
forms are followed through a whole scan: a form acts on the pictures, the noise-free maps and
the tails that its rule names, and on nothing else; the labels expect what the forms leave of
a vessel in the mean of all scans, where the A-scans of the scan read it; and a form that is
off leaves every array as it is, to the last bit.

The networks are level vessels and the little eye of the helpers, in fields of 0.4 and
1 mm. The plans of a drift and of the seams by themselves are held with those of the other
motions (``tests/test_octa_motion.py``), the composition of a slab that loses a share of its
flow number by number and the rules of the forms of the noise with the composition
(``tests/test_octa_compose.py``), which share of its signal a small vessel gives and how the
smooth numbers of the tissue are made with their module (``tests/test_octa_uneven.py``), what
the sharpness makes of a scan in ``tests/test_octa_sharpness.py``, what nine
forms of the removal, of the display, of the blur and of the speckle make of a picture in
``tests/test_octa_forms_exports.py``, and the presets that have many of the forms on with the
others (``tests/test_octa_presets.py``). Here all of them are in the tests over every form:
what off is, what a record and a digest say of them, and which numbers they take.
Nothing is downloaded, and no test reads a file from outside the package.
"""

import dataclasses
import json
import math
import os
import re
import subprocess
import sys
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path
from statistics import NormalDist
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
    FLAT_DEPTHS_UM,
    GREY_PATCHES,
    MANY_GAPS,
    MANY_SHARES,
    PATTERN,
    VEIN,
    Tables,
    a_scan_with_every_form,
    digest,
    digests,
    event,
    forms_that_are_off,
    little_eye,
    mesh,
    network,
    planted,
    scan_with,
    strip,
    vessel,
    walk_of_a_drift,
    with_drift,
    with_every_form,
    with_risers,
    with_seams,
    with_tissue_between,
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
    check_scan,
    check_shot,
    grey_levels,
    looks_seen,
    merged,
    processed,
    project,
    share_in_gaps,
    with_gaps,
)
from vivarium_eye_vessels.octa.compose import (
    flow_factor,
    grain_of_scan,
    grey_at_feet,
    grey_in_patches,
    noise_gain,
    static_noise,
    zone_fields,
)
from vivarium_eye_vessels.octa.labels import POLICIES, Policy, labels
from vivarium_eye_vessels.octa.presets import (
    PRESETS,
    Gaps,
    Noise,
    Preset,
    Sharpness,
    SlabRule,
    Uneven,
    Veil,
    preset,
)
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.octa.scene import Scene, build_scene
from vivarium_eye_vessels.octa.surfaces import from_layer_grid
from vivarium_eye_vessels.retina import interchange

# A smaller pattern than that of the helpers: 40 A-scans a side, 10 um apart.
TINY = {"field_mm": 0.4, "a_scans": 40, "b_scans": 40, "export_pixels": 40}
# The slab from the inner surface and the one below it.
SLABS_OF_A_SCAN = ("superficial", "deep")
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


def test_noise_below_a_level_takes_nothing_of_itself_away() -> None:
    """With ``background_from`` the local background and the wide one are the means of what of
    the picture, held at ``background_most``, lies above that level, worked out here as
    products of matrices. So a picture that lies below the level everywhere stays as it is to
    the last bit, where the rule without a level darkens it; beside a bright vessel the ground
    still gets darker; and a constant picture above the level loses the share of what is above
    it alone."""
    picture = np.random.default_rng(14).random((40, 60))
    display = dataclasses.replace(
        PRESETS["plex_3mm"].display,
        local_background=(0.6, 30.0),
        background_wide=(0.2, 70.0),
        background_most=0.7,
        row_offset_removal=0.0,
    )
    above = dataclasses.replace(display, background_from=0.25)

    def under(a_map: np.ndarray, sigma_px: float) -> np.ndarray:
        rows, columns = (weights_of(sigma_px, n, around=False) for n in a_map.shape)
        return rows @ a_map @ columns.T

    counted = np.clip(np.minimum(picture, 0.7) - 0.25, 0.0, None)
    for processing in (1.0, 0.5):
        by_hand = picture - processing * (
            0.6 * under(counted, 3.0) + 0.2 * under(counted, 7.0)
        )
        found = processed(picture, above, processing, 10.0)
        np.testing.assert_allclose(found, np.maximum(by_hand, 0.0), atol=1e-12)
        assert np.abs(found - processed(picture, display, processing, 10.0)).max() > 0.05

    noise = 0.25 * picture
    assert np.array_equal(processed(noise, above, 1.0, 10.0), noise)
    assert processed(noise, display, 1.0, 10.0).mean() < 0.5 * noise.mean()
    with_a_vessel = noise.copy()
    with_a_vessel[:, 29:31] = 1.0
    beside, before = (
        processed(p, above, 1.0, 10.0)[:, 31:33] for p in (with_a_vessel, noise)
    )
    assert beside.mean() < 0.6 * before.mean()
    level = np.full((40, 60), 0.5)
    np.testing.assert_allclose(
        processed(level, above, 1.0, 10.0), 0.5 - 0.8 * 0.25, atol=1e-12
    )
    # a level of 0 is the rule without one, to the last bit
    none = dataclasses.replace(display, background_from=0.0)
    assert np.array_equal(
        processed(picture, none, 1.0, 10.0), processed(picture, display, 1.0, 10.0)
    )


def test_the_gain_of_a_scan_moves_the_white_alone_where_a_preset_says_so() -> None:
    """Under the ``gain_rule`` "white" a scan with a gain has the levels of the same scan
    without one, its noise and its background among them, and a white that lies nearer to its
    black by the gain. So what is black stays black, and before the gamma everything above the
    black is so many times as bright, which is worked out here from the levels. Under the rule
    "picture" the gain is on the levels, and the ground of a picture whose noise lies above its
    black goes with it many times as far."""
    device = small("plex_3mm", smooth_px=0.0)
    display = dataclasses.replace(
        device.display,
        black=0.05,
        white=0.8,
        gamma=1.0,
        levels=256,
        jpeg_quality=None,
        local_background=(0.0, 0.0),
        row_offset_removal=0.0,
    )
    noise = tuple(dataclasses.replace(z, scale=0.004, offset=0.03) for z in device.noise)
    by_rule = {
        rule: dataclasses.replace(
            device, display=dataclasses.replace(display, gain_rule=rule), noise=noise
        )
        for rule in presets.GAIN_RULES
    }
    eye = little_eye()
    shots = {
        (rule, gain): acquire(
            build_scene(*eye, FLAT, made),
            5,
            Acquisition(display_gain=gain, black_shift=0.002, motion=0.0),
        )
        for rule, made in by_rule.items()
        for gain in (1.0, 1.25, 0.7)
    }
    for slab in shots["white", 1.0].images:
        plain = shots["white", 1.0]
        assert np.array_equal(plain.images[slab], shots["picture", 1.0].images[slab])
        for gain in (1.25, 0.7):
            of_white, of_picture = shots["white", gain], shots["picture", gain]
            assert np.array_equal(of_white.linear[slab], plain.linear[slab])
            assert np.array_equal(of_white.clean[slab], plain.clean[slab])
            assert of_white.record["white"] == pytest.approx(0.052 + (0.8 - 0.052) / gain)
            above = np.clip((plain.linear[slab] - 0.052) / (0.8 - 0.052) * gain, 0.0, 1.0)
            assert np.abs(of_white.images[slab] - 255.0 * above).max() <= 0.51
            assert of_picture.record["white"] == 0.8
            np.testing.assert_allclose(
                of_picture.linear[slab], gain * plain.linear[slab], rtol=1e-5
            )
    # no gain at all is a dark picture under either rule, and no fault
    for made in by_rule.values():
        dark = acquire(build_scene(*eye, FLAT, made), 5, Acquisition(display_gain=0.0))
        assert all(picture.max() == 0 for picture in dark.images.values())


def with_a_nearer_white(device: Preset, black: float, gain: float) -> Preset:
    """A preset whose white lies nearer to a black by a gain."""
    white = black + (device.display.white - black) / gain
    return dataclasses.replace(
        device, display=dataclasses.replace(device.display, white=white)
    )


def test_a_gain_that_moves_the_white_leaves_every_grey_of_a_slab_as_it_is() -> None:
    """Under the ``gain_rule`` "white" a scan with a gain is the scan without one of a device
    whose white lies nearer to its black by the gain, whatever forms the device has. The
    levels of a slab with the greys that the removal leaves in it, its haze and the greys about
    the feet and in patches, and what they are without noise are alike to the last bit; and the
    pictures, those before the removal of projections among them, are but for rounding."""
    device = with_every_form(small())
    device = dataclasses.replace(
        device, removal_grey=1.0, removal_haze=(0.5, 35.0), removal_even=(1.0, 5.0)
    )
    eye, shift = with_risers(little_eye(), RISERS), 0.002

    def taken(made: Preset, gain: float = 1.0) -> Shot:
        scan = Acquisition(display_gain=gain, black_shift=shift)
        return acquire(build_scene(*eye, FLAT, made), 5, scan)

    plain = taken(device)
    for gain in (0.6, 1.5):
        found = taken(device, gain)
        due = taken(with_a_nearer_white(device, device.display.black + shift, gain))
        for name in ("linear", "clean", "images", "raw"):
            ours, theirs, of_plain = (getattr(shot, name) for shot in (found, due, plain))
            assert ours and ours.keys() == theirs.keys()
            for slab in ours:
                if name in ("linear", "clean"):
                    assert np.array_equal(ours[slab], theirs[slab]), (name, slab)
                    continue
                picture = ours[slab].astype(int)
                apart = np.abs(picture - theirs[slab].astype(int))
                assert apart.max() <= 1 and (apart > 0).mean() < 0.01, (name, slab)
                assert np.abs(picture - of_plain[slab].astype(int)).max() > 20, (name, slab)
    # every one of these greys is there
    pairs = dict.fromkeys(("removal_haze", "removal_even", "foot_grey"), (0.0, 0.0))
    for name, none in {"removal_grey": 0.0, **pairs, "veil": None}.items():
        less = taken(dataclasses.replace(device, **{name: none}))
        apart = plain.images["deep"].astype(int) - less.images["deep"].astype(int)
        assert apart.max() > 5, name


@pytest.mark.parametrize(
    "level",
    [
        {"whole": False, "grey": 120.0, "draw": "expected"},
        {"whole": False, "level": 1.6, "level_unit": "sd"},
    ],
    ids=["grey", "sd"],
)
def test_a_policy_by_grey_levels_counts_a_gain_that_moves_the_white_once(
    level: dict[str, Any],
) -> None:
    """A policy that goes by the grey levels of the display reads them as the display of the
    scan gives them: under the ``gain_rule`` "white" its label of a scan with a gain is that of
    a scan without one of a device whose white lies nearer to its black by the gain. The gain
    marks more of the picture for a policy that names a grey."""
    device = small("plex_3mm")
    display = dataclasses.replace(device.display, black=0.1, white=1.0, gain_rule="white")
    device = dataclasses.replace(device, display=display)
    policy = Policy(slab="superficial", kinds=(ARTERY, VEIN, CAPILLARY), **level)
    marked = {}
    for gain in (0.7, 1.0, 1.4):
        asked = ((device, gain), (with_a_nearer_white(device, 0.1, gain), 1.0))
        found, due = (
            labels(
                made := build_scene(*little_eye(), FLAT, of),
                acquire(made, 7, Acquisition(display_gain=on_the_scan)),
                policies={"mine": policy},
            )["mine"]
            for of, on_the_scan in asked
        )
        assert np.array_equal(found, due), gain
        marked[gain] = int((np.asarray(found) > 0).sum())
    assert min(marked.values()) > 100
    if "grey" in level:
        assert marked[0.7] < 0.9 * marked[1.0] and marked[1.0] < 0.9 * marked[1.4]


def test_a_vessel_that_a_scan_can_show_does_not_go_with_a_gain_that_moves_the_white() -> None:
    """The labels of what a scan can show read the level that is one grey above the black. A
    low gain on the picture takes the vessels below that level; one that moves the white
    changes no more than the width of that one grey, and hardly a pixel of a label."""
    device = small("plex_3mm")
    lost: dict[str, dict[str, float]] = {}
    for rule in presets.GAIN_RULES:
        display = dataclasses.replace(device.display, black=0.2, white=1.2, gain_rule=rule)
        made = build_scene(*little_eye(), FLAT, dataclasses.replace(device, display=display))
        whole, dim = (
            labels(made, acquire(made, 7, Acquisition(display_gain=gain)))
            for gain in (1.0, 0.5)
        )
        lost[rule] = {
            name: float((np.asarray(whole[name]) > np.asarray(dim[name])).sum())
            / float((np.asarray(whole[name]) > 0).sum())
            for name in whole
            if name.startswith("visible_")
        }
    assert lost["white"] and lost["white"].keys() == lost["picture"].keys()
    for name, share in lost["white"].items():
        assert share < 0.03 and lost["picture"][name] > 0.1, name


def test_the_offset_of_a_row_is_read_about_every_place_of_it() -> None:
    """With ``row_offset_over_um`` the offset that a row loses is, at every place, the mean of
    the row about that place less the trend of these means over the rows. The mean is a
    Gaussian along the row, which goes on mirrored at its ends, and the trend one of 15 rows:
    both are worked out here row by row. So a row that is brighter in one half loses its
    offset there, where the rule of the whole row darkens the other half; and rows that are
    of one level each lose the same by either rule."""
    numbers = np.random.default_rng(12)
    picture = 0.5 + 0.3 * numbers.random((40, 60))
    plain = dataclasses.replace(
        PRESETS["plex_3mm"].display, local_background=(0.0, 0.0), row_offset_removal=0.8
    )
    about = dataclasses.replace(plain, row_offset_over_um=70.0)

    def along(row: np.ndarray, sigma_px: float) -> np.ndarray:
        reach = int(4.0 * sigma_px + 0.5)
        weights = np.exp(-0.5 * (np.arange(-reach, reach + 1) / sigma_px) ** 2)
        longer = np.pad(row, reach, mode="symmetric")
        return np.convolve(longer, weights / weights.sum(), mode="valid")

    offsets = np.array([along(row, 7.0) for row in picture])
    trend = weights_of(15.0, 40, around=False) @ offsets
    for processing in (1.0, 0.5):
        by_hand = np.maximum(picture - 0.8 * processing * (offsets - trend), 0.0)
        found = processed(picture, about, processing, 10.0)
        np.testing.assert_allclose(found, by_hand, atol=1e-12)
    assert np.abs(found - processed(picture, plain, 0.5, 10.0)).max() > 0.02
    assert np.array_equal(processed(picture, about, 0.0, 10.0), picture)

    level = np.repeat(picture[:, :1], 60, axis=1)
    np.testing.assert_allclose(
        processed(level, about, 1.0, 10.0), processed(level, plain, 1.0, 10.0), atol=1e-12
    )
    half = np.full((40, 200), 0.5)
    half[20, :100] = 0.8
    here, there = (processed(half, display, 1.0, 10.0)[20] for display in (about, plain))
    assert here[150:].min() > 0.499 and there[150:].max() < 0.4
    assert here[:50].max() < 0.6 and there[:50].min() > 0.65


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
    of_the_scene = ("cells", "signal", "lumen", "looks")
    before = {name: getattr(sampled, name).copy() for name in of_the_scene}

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
    assert sampled._fields == of_the_scene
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
# what a slab loses to the removal of projections
# ----------------------------------------------------------------------------
def losing(device: Preset, loss: float) -> Preset:
    """A preset whose deep slab has its projections removed and loses a share of its flow
    with them."""
    return dataclasses.replace(with_slab(device, "deep", removal=True), removal_loss=loss)


def greying(device: Preset, grey: float) -> Preset:
    """A preset whose deep slab has its projections removed and is left with a grey where
    they were."""
    return dataclasses.replace(with_slab(device, "deep", removal=True), removal_grey=grey)


# What the removal can do beside a loss and a grey: the level and the reach by which its grey
# goes with what the slab shows, the level and the share by which the noise is taken and left
# rougher, and the number and the reach by which that noise goes with the flow about it.
MORE_OF_A_REMOVAL: dict[str, Any] = {
    "removal_near": (0.07, 60.0),
    "removal_noise": (0.05, 0.8),
    "noise_beside_flow": (2.0, 50.0),
}


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
@pytest.mark.parametrize(
    "loss, grey, more",
    [
        (0.6, 0.0, {}),
        (0.6, 0.3, {}),
        (0.0, 0.3, {}),
        (0.6, 0.3, MORE_OF_A_REMOVAL),
        (0.0, 0.0, {"removal_noise": (0.0, 1.5)}),
        (0.0, 0.0, {"noise_beside_flow": (3.0, 40.0)}),
    ],
    ids=["loss", "loss-grey", "grey", "all", "noise", "beside"],
)
def test_a_slab_loses_a_share_of_its_flow_by_the_vessels_that_a_scan_shows_above_it(
    name: str, loss: float, grey: float, more: dict[str, Any]
) -> None:
    """A whole scan of a device of one volume and of one of two, with static noise, a tilt,
    two shadows, a displaced run of B-scans with a dark line and a blink, is put together
    again from the steps of the chain. The cells above the top of the deep slab are
    projected twice: with the speckle of a tail, of which the tail is made, and with the
    speckle that they have in the picture above. The second, times what the reflectance
    and the lines of every volume leave of its flow, in the mean of the volumes and
    smoothed, is A. The flow of the slab is 1 - loss x min(A / V, 1) of itself, and is kept
    where that is above what is left of the tail; the slab is the largest of that, of what is
    left of the tail and of its noise, which loses nothing; grey x A is added to it; and a
    bright line raises the sum. The record has the share, the grey in units of V, and the
    masks. So it is with a loss alone, with both and with a grey alone.

    With the rest of what a removal can do
    the grey is multiplied by the mean of the flow of the slab under a Gaussian, over
    a level and 1 at the most; the noise is first 1 + 0.8 x min(A / V, 1) of itself and
    then loses 0.05 V x min(A / V, 1), but not more than there is; and what stands of it is
    multiplied by 1 + 2 x the mean of the flow of the slab under a Gaussian, in V."""
    if "removal_near" in more and name == "angiovue_6mm_hd":
        # the little eye shows more in the deep slab of this device
        more = {**more, "removal_near": (0.08, 60.0)}
    device = dataclasses.replace(greying(losing(small(name), loss), grey), **more)
    made = build_scene(*little_eye(), FLAT, device)
    scan = Acquisition(motion=0.0, tilt=0.3, floaters=2)
    moved = event(40, step_um=(30.0, -20.0), hold=6, kind="dark", gain=0.4, width=3)
    bright = event(26, kind="bright", strength=0.5, width=4)
    plans = [
        planted(events=[bright, moved], blinks=[{"line": 70, "lines": 4}]),
        planted(events=[event(20, kind="dark", gain=0.5, width=4)]),
    ][: device.volumes]
    shot = scan_with(made, 12, scan, plans)

    logs = shot.record["reflectance_log10"]
    of_flow = flow_factor(logs, scan.signal, device.flow_coupling)
    of_volumes: dict[str, list[np.ndarray]] = {"flow": [], "tail": [], "above": []}
    for volume, plan in enumerate(plans):
        shifts = shot.record["volumes"][volume]["shift_px"]
        read = cells_at_a_scans(made, device.beam_fwhm_um, volume, shifts)
        of_line = np.where(plan.blink, 0.0, plan.gain)
        left = of_flow * (of_line[:, None] if volume == 0 else of_line[None, :])
        for part, stream, above in (
            ("flow", "speckle", False),
            ("tail", "tail", True),
            ("above", "speckle", True),
        ):
            of_part = project(
                made,
                read,
                12,
                volume,
                device.speckle_cv,
                ["deep"],
                stream=stream,
                above=above,
            )
            of_volumes[part].append(of_part.flow["deep"] * left)
    flow, tail, above = (merged(maps, device.smooth_px) for maps in of_volumes.values())
    unit = presets.plateau_gain(device)
    share = np.where(above > unit, 1.0, above / unit)
    lost, left_grey = loss * share, grey * above / unit
    if "removal_near" in more:
        level, sigma_um = more["removal_near"]
        about = weights_of(sigma_um / made.grid.pitch_um, 100, around=False)
        own_share = about @ flow @ about.T / (level * unit)
        assert (own_share < 0.9).mean() > 0.05 and (own_share > 1.0).mean() > 0.05
        left_grey = left_grey * np.where(own_share > 1.0, 1.0, own_share)
    noise = static_noise(made, zone_fields(made, 12), "deep", unit, noise_gain(logs), 1.0)
    noise[shot.record["blink"]] = 0.0
    noise_before = noise
    if "removal_noise" in more:
        level, rougher = more["removal_noise"]
        noise = noise + rougher * share * noise - level * unit * share
        assert (level > 0) == bool((noise < 0).any())
        noise = np.where(noise < 0, 0.0, noise)
    if "noise_beside_flow" in more:
        per_v, sigma_um = more["noise_beside_flow"]
        about = weights_of(sigma_um / made.grid.pitch_um, 100, around=False)
        factor = 1.0 + per_v * (about @ flow @ about.T) / unit
        assert factor.max() > 1.15 * factor.min() and factor.min() < 1.1
        noise = noise * factor
    rest = device.removal_residue * device.tail_weight * tail
    own_flow, gain = (1.0 - lost) * flow, device.slabs["deep"].gain
    kept = np.where(own_flow > rest, gain * own_flow, 0.0)
    composed = np.maximum(np.maximum(kept, rest), noise) / unit + left_grey
    # the slab holds more than 50 um of tissue, so that a line raises it by its whole share
    risen = shot.record["rise"].astype(np.float64)
    assert risen[26:30].min() > 0.0 and composed[26:30].min() < 0.5
    composed += risen * np.maximum(1.0 - composed, 0.0)

    np.testing.assert_allclose(shot.linear["deep"], composed, atol=2e-6)
    for of_the_record, expected, most in (
        ("lost_to_removal", lost, loss),
        ("grey_of_removal", left_grey, grey),
    ):
        maps = shot.record[of_the_record]
        assert list(maps) == (["deep"] if most > 0 else []), of_the_record
        if most > 0:
            np.testing.assert_allclose(maps["deep"], expected, atol=1e-6)
    # the loss is held at that of the plateau, and the grey is not
    assert loss == 0 or shot.record["lost_to_removal"]["deep"].max() == np.float32(loss)
    assert grey == 0 or shot.record["grey_of_removal"]["deep"].max() > 1.1 * grey

    # what the flow stood above before the removal is the noise that nothing was taken from
    removed = (gain * flow > noise_before) & (own_flow <= rest) & (flow > 0.2 * unit)
    assert np.array_equal(shot.record["removed_flow"]["deep"], removed)
    assert removed.any() or loss == 0
    # the scan has places under the plateau of a vessel, under less of one and under none,
    # and the speckle of the tail in the place of that of the vessels would be another scan
    assert (share == 1.0).any() and (share < 0.01).mean() > 0.05
    assert 0.2 < ((share > 0.08) & (share < 0.92)).mean()
    assert np.abs(np.minimum(tail / unit, 1.0) - share).max() > 0.16
    # and it has B-scans under a dark line, which shows less of the vessels above
    dark = np.isclose(shot.record["line_gain"], plans[0].gain.min(), atol=0.35)
    assert dark.any()


def test_a_deep_vessel_is_dimmer_under_another_vessel_alone_and_the_ground_is_not() -> None:
    """A deep vessel runs along a column of A-scans, under a vessel of 12 um that lies
    along a row. In a scan without speckle and without smoothing the vessel above shows its
    noise-free signal, and where the two cross the deep picture is 1 - loss x that signal
    of what it is in an eye without the vessel above. Beside it, from the reach of the beam
    on, the deep picture is what it is without a loss, to the bit, and so is all of it in
    the eye without the vessel above. The static noise of the slab loses nothing: where no
    deep vessel lies the picture is under the vessel above what it is without its tail, to
    the bit."""
    plain = with_slab(small(smooth_px=0.0), "deep", removal=True)
    device = losing(plain, 0.5)
    deep = vessel((0.005, 0.0), 90.0, 20.0, 170.0, bed=3)
    over = vessel((0.0, 0.205), 0.0, 12.0, 50.0)
    row, column = 29, 50
    still = Acquisition(speckle=0.0, background=0.0, motion=0.0)

    def deep_picture(of: Preset, vessels: Sequence[Any], scan: Acquisition = still) -> Shot:
        return acquire(build_scene(*network(vessels), FLAT, of), 3, scan)

    shot, whole, alone = (
        deep_picture(of, vessels)
        for of, vessels in (
            (device, [deep, over]),
            (plain, [deep, over]),
            (device, [deep]),
        )
    )
    above = shot.clean["superficial"].astype(np.float64)
    assert 0.5 < above[row, column] < 0.95 and not above[row + 4 :].any()
    flow, rest = (one.linear["deep"].astype(np.float64) for one in (alone, whole))
    of_tail = device.removal_residue * device.tail_weight * above
    dimmed = (1.0 - 0.5 * above) * flow
    assert (dimmed > of_tail)[row - 2 : row + 3, column].all()
    expected = np.where(dimmed > of_tail, dimmed, of_tail)
    np.testing.assert_allclose(shot.linear["deep"], expected, atol=1e-6)
    assert shot.linear["deep"][row, column] < 0.8 * flow[row, column]
    assert rest[row, column] == pytest.approx(flow[row, column], abs=1e-6)
    beside = np.r_[0 : row - 4, row + 5 : 100]
    assert np.array_equal(shot.linear["deep"][beside], whole.linear["deep"][beside])
    assert digests(alone) == digests(deep_picture(plain, [deep]))
    assert not alone.record["lost_to_removal"]["deep"].any()

    # the ground, in a device that leaves nothing of a tail
    device = dataclasses.replace(device, removal_residue=0.0)
    noisy = dataclasses.replace(still, background=1.0)
    noise = deep_picture(device, [over], dataclasses.replace(noisy, tails=0.0))
    ground = deep_picture(device, [over], noisy)
    assert ground.record["lost_to_removal"]["deep"][row].min() > 0.25
    assert np.array_equal(ground.linear["deep"], noise.linear["deep"])
    assert ground.linear["deep"][row].mean() > 0.05


@pytest.mark.parametrize("over_um", [60.0, 6.0])
def test_the_removal_leaves_a_grey_under_vessel_and_gap_alike(over_um: float) -> None:
    """Two deep vessels run along columns under a vessel that lies along a row, in a device
    that leaves nothing of a tail, and in a scan without speckle, noise and smoothing, so
    that the vessel above shows its noise-free signal a. The deep picture with a grey is the
    one without, and 0.3 x a on it at every A-scan, on the vessels and in the gap between
    them alike: the gap, which is black without the grey, has 0.3 V under a wide vessel, and
    under a thin one, which shows seven tenths of it, 0.2 V. Beside the vessel above, and in
    the slab from the inner surface, in the slab of all, in the noise-free map and before the
    removal, the scan is what it is without the grey, to the bit."""
    plain = small(smooth_px=0.0, looks_max=40.0, removal_residue=0.0)
    plain = with_slab(plain, "deep", removal=True)
    columns = (25, 70)
    deep = [vessel((-0.495 + 0.01 * at, 0.0), 90.0, 20.0, 170.0, bed=3) for at in columns]
    tables = network([vessel((0.0, 0.205), 0.0, over_um, 45.0), *deep])
    still = Acquisition(speckle=0.0, background=0.0, motion=0.0)
    without, shot = (
        acquire(build_scene(*tables, FLAT, device), 3, still)
        for device in (plain, greying(plain, 0.3))
    )
    above = without.clean["superficial"].astype(np.float64)
    grey = 0.3 * above
    before = without.linear["deep"].astype(np.float64)
    np.testing.assert_allclose(shot.linear["deep"], before + grey, atol=1e-6)
    np.testing.assert_allclose(shot.record["grey_of_removal"]["deep"], grey, atol=1e-6)
    row, gap = 29, slice(40, 56)
    assert before[row, columns].min() > 0.5 and not before[row, gap].any()
    least, most = (0.299, 0.301) if over_um == 60.0 else (0.18, 0.24)
    under = shot.linear["deep"][row, gap]
    assert least < under.min() and under.max() < most
    beside = np.r_[0 : row - 8, row + 9 : 100]
    assert not above[beside].any()
    assert np.array_equal(shot.linear["deep"][beside], without.linear["deep"][beside])
    assert {name for name, one in digests(shot).items() if one != digests(without)[name]} == {
        "images.deep",
        "linear.deep",
    }


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
def test_a_thinner_vessel_leaves_a_fainter_copy_where_a_tail_goes_by_the_calibre(
    name: str,
) -> None:
    """Three vessels of 12, 35 and 60 um lie along rows above a deep slab without a vessel,
    in a scan without speckle, noise and smoothing, of a device of one volume and of one of
    two. With a rise of the weight of a tail over 37.5 um the grey that the removal leaves is
    the one of a device with one weight times that weight over the one of a vessel of 35 um:
    0.45 of it under the thinnest, all of it under the middle one and 1.31 of it under the
    widest, at every A-scan over their lumens. The share that a slab loses goes by what the
    scan shows above it, and by no calibre."""
    rise_um, lumens_um = 37.5, {-0.295: 12.0, 0.005: 35.0, 0.305: 60.0}
    device = greying(losing(small(name, smooth_px=0.0, looks_max=40.0), 0.4), 0.3)
    tables = network([vessel((0.0, y), 0.0, um, 45.0) for y, um in lumens_um.items()])
    still = Acquisition(speckle=0.0, background=0.0, motion=0.0)
    alike, by_calibre = (
        acquire(build_scene(*tables, FLAT, one), 3, still).record
        for one in (device, dataclasses.replace(device, tail_by_calibre_um=rise_um))
    )
    rows = 0.495 - 0.01 * np.arange(100)
    for y, um in lumens_um.items():
        near = np.abs(rows - y) < 0.0005 * um
        before = alike["grey_of_removal"]["deep"][near].astype(np.float64)
        after = by_calibre["grey_of_removal"]["deep"][near].astype(np.float64)
        share = (1.0 - math.exp(-um / rise_um)) / (1.0 - math.exp(-35.0 / rise_um))
        assert before.max() > 0.15
        np.testing.assert_allclose(after, share * before, rtol=1e-5, atol=1e-7)
    lost = (one["lost_to_removal"]["deep"] for one in (alike, by_calibre))
    assert np.array_equal(*lost)


def test_no_copy_is_left_where_a_slab_shows_nothing_of_its_own() -> None:
    """A wide vessel lies along a row above a slab whose own vessels, along columns 60 um
    apart, fill the left half of the field alone, in a scan without speckle, noise and
    smoothing. With a level of 0.2 V and a reach of 30 um the copy of the vessel above is
    whole among them, where the slab shows more than that in the mean, and in the empty half
    nothing of it is left from four reaches on, though the wide vessel is as bright there.
    Between the two it fades, column by column. A device that leaves its grey everywhere
    leaves it there as well."""
    plain = greying(small(smooth_px=0.0, looks_max=40.0, removal_residue=0.0), 0.3)
    columns = range(2, 50, 6)
    own = [vessel((-0.495 + 0.01 * at, 0.0), 90.0, 20.0, 170.0, bed=3) for at in columns]
    tables = network([vessel((0.0, 0.205), 0.0, 60.0, 45.0), *own])
    still = Acquisition(speckle=0.0, background=0.0, motion=0.0)
    everywhere, near = (
        acquire(build_scene(*tables, FLAT, device), 3, still).record["grey_of_removal"][
            "deep"
        ][29]
        for device in (plain, dataclasses.replace(plain, removal_near=(0.2, 30.0)))
    )
    np.testing.assert_allclose(everywhere, 0.3, atol=1e-3)
    assert np.array_equal(near[:44], everywhere[:44])
    assert not near[62:].any() and (np.diff(near[50:59]) < 0).all()


def test_the_noise_under_a_vessel_is_less_and_rougher_once_a_device_takes_a_level_from_it() -> (
    None
):
    """A wide vessel along a row above an empty slab, in a scan without speckle and tails that
    a device leaves nothing of: with a level alone the noise under the vessel loses it, with a
    share alone it is so much larger, and with both its mean can be what it was while it
    varies the more. Beside the vessel, before the removal and in the slabs from the inner
    surface the noise is the same, to the bit; and in a scan without tails, where nothing is
    removed, all of it is."""
    plain = with_slab(small(removal_residue=0.0), "deep", removal=True)
    tables = network([vessel((0.0, 0.205), 0.0, 60.0, 45.0)])
    scan = Acquisition(speckle=0.0, motion=0.0)

    def of(taken: tuple[float, float], settings: Acquisition = scan) -> Shot:
        device = dataclasses.replace(plain, removal_noise=taken)
        return acquire(build_scene(*tables, FLAT, device), 5, settings)

    before = of((0.0, 0.0))
    under, beside = slice(28, 31), np.r_[0:20, 40:100]
    noise = before.linear["deep"][under].astype(np.float64)
    level = float(noise.mean())
    assert level > 0.05
    for taken in ((0.5 * level, 0.0), (0.0, 1.0), (level, 1.0)):
        shot = of(taken)
        found = shot.linear["deep"][under]
        expected = np.maximum((1.0 + taken[1]) * noise - taken[0], 0.0)
        np.testing.assert_allclose(found, expected, atol=2e-4)
        assert np.array_equal(shot.linear["deep"][beside], before.linear["deep"][beside])
        apart = {name for name, one in digests(shot).items() if one != digests(before)[name]}
        assert apart == {"images.deep", "linear.deep"}, taken
    # with both the noise is as much in the mean and varies about twice as much
    assert found.mean() == pytest.approx(level, rel=0.15)
    assert found.std() > 1.7 * noise.std()
    no_tails = dataclasses.replace(scan, tails=0.0)
    assert digests(of((level, 1.0), no_tails)) == digests(of((0.0, 0.0), no_tails))


@pytest.mark.parametrize("near", [None, (0.2, 30.0)])
def test_a_haze_lies_about_the_vessels_above_once_the_backgrounds_are_taken(
    near: tuple[float, float] | None,
) -> None:
    """The deep picture of a scan is what is left of it when the display has taken its local
    background, with a haze laid on: a level times the mean, under a Gaussian, of what the
    scan shows of the vessels above, held at one V, which is the superficial picture before
    its display, with its grain, a tilt and a shadow. Where the copy of the removal goes by
    what the slab shows of its own the haze does too. The display gain of the scan makes the
    haze brighter as it does the picture. It is brighter beside a vessel above than far from
    any, and nothing else of the scan changes. Where nothing is removed there is none: in a
    scan without tails, and from a slab whose device removes no projections."""
    level, sigma_um, share, wide = 0.25, 40.0, 0.7, 4.0
    display = dataclasses.replace(
        small().display, local_background=(share, 10.0 * wide), row_offset_removal=0.0
    )
    plain = with_slab(small(display=display, removal_residue=0.0), "deep", removal=True)
    device = dataclasses.replace(plain, removal_haze=(level, sigma_um))
    if near is not None:
        plain, device = (
            dataclasses.replace(one, removal_near=near) for one in (plain, device)
        )
    gain = 1.3
    scan = Acquisition(
        background=0.0, motion=0.0, signal=-0.4, tilt=0.2, floaters=1, display_gain=gain
    )

    def of(one: Preset, settings: Acquisition = scan) -> Shot:
        return acquire(build_scene(*little_eye(), FLAT, one), 4, settings)

    before, shot = of(plain), of(device)
    apart = {name for name, one in digests(shot).items() if one != digests(before)[name]}
    assert apart == {"images.deep"}

    # as the scan has them before its display gain
    above, picture = (
        shot.linear[slab].astype(np.float64) / gain for slab in ("superficial", "deep")
    )
    about = weights_of(sigma_um / 10.0, 100, around=False)
    haze = level * (about @ np.minimum(above, 1.0) @ about.T)
    assert (above > 1.1).any() and haze.max() > 0.5 * level and haze.min() < 0.1 * level
    if near is not None:
        about = weights_of(near[1] / 10.0, 100, around=False)
        own = np.minimum(about @ picture @ about.T / near[0], 1.0)
        assert own.min() < 0.5 and own.max() > 0.8
        haze = haze * own
    weights = weights_of(wide, 100, around=False)
    ready = gain * (picture - share * (weights @ picture @ weights.T) + haze)
    black, white = display.black, float(shot.record["white"])
    shown = np.clip((np.maximum(ready, 0.0) - black) / (white - black), 0.0, 1.0)
    by_hand = 255.0 * shown**display.gamma
    np.testing.assert_allclose(shot.images["deep"], by_hand, atol=1.0)
    assert shot.images["deep"].mean() > before.images["deep"].mean() + 1.0

    no_tails = dataclasses.replace(scan, tails=0.0)
    nothing_removed = [with_slab(one, "deep", removal=False) for one in (plain, device)]
    for (one, other), settings in (((plain, device), no_tails), (nothing_removed, scan)):
        assert digests(of(one, settings)) == digests(of(other, settings))


@pytest.mark.parametrize("near", [None, (0.35, 60.0)])
def test_a_label_takes_the_haze_for_a_grey_beside_a_vessel_above_as_under_it(
    near: tuple[float, float] | None,
) -> None:
    """A deep vessel under a wide one, in a scan without speckle, noise and smoothing: the
    picture has the haze at the crossing and beside it, and there a policy that marks from a
    grey level on marks the vessel up to the grey that the picture has, and not above it. So
    it is where the haze goes by what the slab shows of its own flow, before it loses any, and
    where there is none: in a scan without tails, and under a preset whose tails have no
    weight. What a scan can show has the vessel wherever it stands above what lies beside it,
    on a haze as without one."""
    level, sigma_um, loss = 0.3, 40.0, 0.4
    plain = losing(on_a_plain_display(), loss)
    plain = dataclasses.replace(plain, display=dataclasses.replace(plain.display, white=2.0))
    device = dataclasses.replace(plain, removal_haze=(level, sigma_um))
    if near is not None:
        device = dataclasses.replace(device, removal_near=near)
    still = Acquisition(speckle=0.0, background=0.0, motion=0.0)
    made = build_scene(*a_crossing(device), FLAT, device)
    shot = acquire(made, 1, still)
    about = weights_of(sigma_um / 10.0, 100, around=False)
    above, deep = (shot.linear[slab].astype(np.float64) for slab in ("superficial", "deep"))
    above = np.minimum(above, 1.0)
    haze = level * (about @ above @ about.T)
    if near is not None:
        about = weights_of(near[1] / 10.0, 100, around=False)
        own = np.minimum(about @ (deep / (1.0 - loss * above)) @ about.T / near[0], 1.0)
        assert own[AT_THE_CROSSING] < 0.7
        haze = haze * own
    without_tails = acquire(made, 1, dataclasses.replace(still, tails=0.0))
    weightless = dataclasses.replace(device, tail_weight=0.0)
    as_light = build_scene(*a_crossing(device), FLAT, weightless)
    of_none = acquire(as_light, 1, still)
    row, column = AT_THE_CROSSING
    for place in (AT_THE_CROSSING, (row + 5, column)):
        assert haze[place] > 0.05
        for one, of_scan, shown in (
            (made, shot, deep + haze),
            (made, without_tails, without_tails.linear["deep"]),
            (as_light, of_none, of_none.linear["deep"]),
        ):
            for share, is_marked in ((0.97, True), (1.03, False)):
                grey = share * 255.0 * float(shown[place]) / device.display.white
                assert from_a_grey(one, of_scan, grey, "deep")[place] == is_marked, place
    visible = labels(made, shot, ["deep"], policies=False)["visible_deep"]
    bare = build_scene(*a_crossing(plain), FLAT, plain)
    without = labels(bare, acquire(bare, 1, still), ["deep"], policies=False)["visible_deep"]
    assert np.array_equal(visible, without) and visible[ALONE] and visible[row + 5, column]


def as_the_labels_read(made: Scene, shot: Shot, slab: str) -> Any:
    """What the labels work out of one slab of a shot."""
    scan = Acquisition(**shot.record["acquisition"])
    vessels = lb._vessels(made, tuple(interchange.TREE_ROLES))
    return lb._of_slab(lb._scan_of(made, shot, scan, vessels), slab)


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
def test_a_slab_below_the_first_has_a_speckle_of_its_own(name: str) -> None:
    """With ``speckle_below`` q the deep picture of a scan, and what its labels expect a scan
    to show, with the tail with which the removal compares it, are those of a device whose
    looks vary q times as much, in units of V, while the superficial slab is what it was, to
    the bit. So a wide vessel of the deep slab shows one V in the mean, as with one speckle for
    all slabs. What the deep slab loses to a vessel above goes by the picture above, whose
    speckle is the old one, in a scan as in its labels. With q 0 the deep slab has no speckle
    at all."""
    plain = with_slab(small(name, smooth_px=0.0, removal_residue=0.5), "deep", removal=True)
    q, cv = 1.6, plain.speckle_cv
    tables = little_eye()
    scan = Acquisition(motion=0.0)

    def of(device: Preset, settings: Acquisition = scan) -> tuple[Scene, Shot]:
        made = build_scene(*tables, FLAT, device)
        return made, acquire(made, 5, settings)

    (_, before), (scene, shot), (noisier, as_there) = (
        of(device)
        for device in (
            plain,
            dataclasses.replace(plain, speckle_below=q),
            dataclasses.replace(plain, speckle_cv=q * cv),
        )
    )
    for part in ("images", "linear", "clean"):
        one, other = (getattr(of_it, part)["superficial"] for of_it in (before, shot))
        assert np.array_equal(one, other), part
    np.testing.assert_allclose(shot.linear["deep"], as_there.linear["deep"], atol=2e-6)
    assert np.abs(shot.linear["deep"] - before.linear["deep"]).max() > 0.2
    visible, there = (
        labels(made, taken, ["deep"], policies=False)["visible_deep"]
        for made, taken in ((scene, shot), (noisier, as_there))
    )
    assert np.array_equal(visible, there) and visible.any()
    expected, expected_there = (
        as_the_labels_read(made, taken, "deep")
        for made, taken in ((scene, shot), (noisier, as_there))
    )
    for part in ("expected", "removed"):
        one, other = (getattr(of_it, part) for of_it in (expected, expected_there))
        np.testing.assert_allclose(one, other, atol=1e-6)
        assert one.max() > 0.2, part

    # a wide deep vessel shows one V in the mean of its axis, times the gain of the slab,
    # whatever q
    axis = network([vessel((0.0, 0.005), 0.0, 60.0, 170.0, bed=3)])
    for times in (1.0, q):
        device = dataclasses.replace(plain, speckle_below=times, speckle_corr=0.0)
        rows = [
            acquire(build_scene(*axis, FLAT, device), seed, WITH_TAILS).linear["deep"][49]
            for seed in range(8)
        ]
        assert np.mean(rows) == pytest.approx(device.slabs["deep"].gain, rel=0.04), times

    # the share that is lost goes by the picture above
    lossy = losing(small(name, smooth_px=0.0), 0.6)
    lost = [
        of(dataclasses.replace(lossy, speckle_below=times))[1].record["lost_to_removal"]
        for times in (1.0, q)
    ]
    assert np.array_equal(lost[0]["deep"], lost[1]["deep"]) and lost[0]["deep"].any()
    of_lossy = of(dataclasses.replace(lossy, speckle_below=q))
    lossless = of(dataclasses.replace(lossy, speckle_below=q, removal_loss=0.0))
    above = as_the_labels_read(*of_lossy, "superficial").expected
    left = 1.0 - 0.6 * np.minimum(above, 1.0)
    whole = as_the_labels_read(*lossless, "deep").expected
    found = as_the_labels_read(*of_lossy, "deep").expected
    np.testing.assert_allclose(found, left * whole, atol=1e-6)
    assert left.min() < 0.5 and np.abs(found - whole).max() > 0.2

    calm = dataclasses.replace(plain, speckle_below=0.0, removal_residue=0.0, tail_weight=0.0)
    _, of_none = of(calm, Acquisition(background=0.0, motion=0.0))
    gain = calm.slabs["deep"].gain
    np.testing.assert_allclose(
        of_none.linear["deep"], gain * of_none.clean["deep"], atol=1e-6
    )
    assert np.abs(of_none.linear["superficial"] - of_none.clean["superficial"]).max() > 0.1


@pytest.mark.parametrize("above", [False, True])
def test_the_speckle_evens_out_over_a_wide_vessel(above: bool) -> None:
    """With ``speckle_even`` a place of a slab at which the largest signal without speckle,
    c, is above the level keeps the share (1 - c) / (1 - level) of its own speckle, or the
    least share where that is less, and has for the rest c times what the speckle makes of
    the flow about it: the mean of the flow over that of c, both under a Gaussian of 1.5
    A-scans, whose weights are written out here. Every other place, the signal without
    speckle and the looks are what they are without the form. It is done on the flow of a slab
    and on the projection of what lies above it. So the axis of a wide vessel is smoother and
    as bright, and a capillary keeps its grain."""
    level, least = 0.7, 0.25
    depth_um = 60.0 if above else 170.0
    tables = network(
        [
            vessel((0.0, 0.005), 0.0, 70.0, depth_um, bed=1 if above else 3),
            vessel((0.0, 0.305), 0.0, 5.0, depth_um, bed=1 if above else 3),
        ]
    )
    plain = small("plex_3mm", smooth_px=0.0)
    evens = dataclasses.replace(plain, speckle_even=(level, least))
    cv = plain.speckle_cv
    of_none, of_it = [], []
    for seed in range(4):
        one, other = (
            project(
                made,
                cells_at_a_scans(made, made.preset.beam_fwhm_um, 0),
                seed,
                0,
                cv,
                ["deep"],
                above=above,
            )
            for made in (build_scene(*tables, FLAT, device) for device in (plain, evens))
        )
        flow, clean = one.flow["deep"], one.clean["deep"]
        assert np.array_equal(other.clean["deep"], clean)
        assert np.array_equal(other.looks["deep"], one.looks["deep"])
        weights = weights_of(1.5, len(flow), around=False)
        with np.errstate(under="ignore"):
            of_flow, of_clean = (weights @ of @ weights.T for of in (flow, clean))
        by_hand = flow.copy()
        for row, column in zip(*np.nonzero(clean > level)):
            c = clean[row, column]
            own = max((1.0 - c) / (1.0 - level), least)
            rest = c * of_flow[row, column] / of_clean[row, column]
            by_hand[row, column] = own * flow[row, column] + (1.0 - own) * rest
        np.testing.assert_allclose(other.flow["deep"], by_hand, rtol=1e-9, atol=1e-12)
        low = clean <= level
        assert np.array_equal(other.flow["deep"][low], flow[low]) and not low.all()
        of_none.append(flow)
        of_it.append(other.flow["deep"])
    axis = np.argmax(clean.max(axis=1))
    assert clean[axis].min() > 0.9
    before, after = (np.array([flow[axis] for flow in of]) for of in (of_none, of_it))
    assert after.std() < 0.6 * before.std()
    assert after.mean() == pytest.approx(before.mean(), rel=0.02)
    thin = clean.max(axis=1) * (np.abs(np.arange(len(clean)) - axis) > 10)
    assert 0.1 < thin.max() < level

    # without a speckle there is nothing to even out, and a share alone turns nothing on
    made = build_scene(*tables, FLAT, evens)
    cells = cells_at_a_scans(made, evens.beam_fwhm_um, 0)
    calm = project(made, cells, 1, 0, 0.0, ["deep"], above=above)
    assert np.array_equal(calm.flow["deep"], calm.clean["deep"])
    shares = dataclasses.replace(plain, speckle_even=(0.0, 0.5))
    made = build_scene(*tables, FLAT, shares)
    off = project(made, cells, 3, 0, cv, ["deep"], above=above)
    assert np.array_equal(off.flow["deep"], of_none[-1])


def test_a_speckle_that_no_look_can_have_is_refused_by_the_name_of_the_form() -> None:
    """Under the Weibull law a look varies by 0.0002 of its mean at the least, or not at all.
    A ``speckle_below`` that asks for less is refused before a scan is taken, by its name and
    with the slab, and so it is by the scan itself. The slab from the inner surface has the
    speckle of the preset: a scan of it alone is taken."""
    device = small(look_law="weibull", speckle_pairs=1, speckle_below=1e-4)
    made = build_scene(*little_eye(), FLAT, device)
    for refuses in (lambda: check_scan(device, 1), lambda: acquire(made, 1)):
        with pytest.raises(ValueError) as refused:
            refuses()
        message = str(refused.value)
        assert "has speckle_below = 0.0001" in message and "the slab 'deep'" in message
        assert "No Weibull variate has the coefficient of variation" in message
    assert check_scan(device, 1, None, ["superficial"]) is None
    assert check_scan(dataclasses.replace(device, speckle_below=0.0), 1) is None


@pytest.mark.parametrize(
    "form",
    [
        "removal_haze",
        "removal_near",
        "removal_even",
        "removal_noise_near",
        "noise_beside_flow",
    ],
)
def test_the_labels_take_every_reach_that_a_scan_takes(form: str) -> None:
    """What goes by the flow or by the vessels about a place has a reach. A scan takes one of
    up to 256 A-scans, and its labels take it as well and go by the mean under that Gaussian of
    the A-scans; one that is longer is refused by its name before a scan is taken."""
    times, pitch_um = 0.2, 1000.0 * PATTERN["field_mm"] / PATTERN["a_scans"]
    plain, scan = greying(on_a_plain_display(), 0.3), Acquisition(motion=0.0)
    # what comes back is of a loss, and what a noise goes by is of what the removal does to it
    loss, rougher = 0.4, 0.8
    of_what = {
        "removal_even": {"removal_loss": loss},
        "removal_noise_near": {"removal_noise": (0.0, rougher)},
    }

    def reaching(a_scans: float) -> Preset:
        there = {form: (times, a_scans * pitch_um), **of_what.get(form, {})}
        return dataclasses.replace(plain, **there)

    def read(device: Preset) -> tuple[Any, np.ndarray, np.ndarray]:
        made = build_scene(*little_eye(), FLAT, device)
        shot = acquire(made, 3, scan)
        above, deep = (as_the_labels_read(made, shot, slab) for slab in SLABS_OF_A_SCAN)
        return deep, made.grid.at_a_scans(above.expected), made.grid.at_a_scans(deep.expected)

    bare, above, flow = read(plain)
    for a_scans in (65, 256):
        found, _, _ = read(reaching(a_scans))
        about = weights_of(a_scans, 100, around=False)
        flow_about, under = about @ flow @ about.T, np.minimum(above, 1.0)
        own = np.minimum(flow_about / times, 1.0)
        assert own.max() < 0.9 and under.max() > 0.8
        grey, level = bare.grey, bare.level
        if form == "removal_haze":
            grey = grey + np.kron(times * (about @ under @ about.T), np.ones((4, 4)))
        elif form == "removal_near":
            grey = grey * np.kron(own, np.ones((4, 4)))
        elif form == "removal_even":
            back = times * bare.gain * loss * under * flow_about
            grey = grey + np.kron(back, np.ones((4, 4)))
        elif form == "removal_noise_near":
            level = level * (1.0 + rougher * under * own)
        else:
            level = level * (1.0 + times * flow_about)
        np.testing.assert_allclose(found.grey, grey, atol=1e-5)
        np.testing.assert_allclose(found.level, level, rtol=1e-5)
    with pytest.raises(ValueError, match=form):
        check_scan(reaching(256.5), 3, scan)


@pytest.mark.parametrize("form", ["removal_reach_um", "sharpness"])
def test_the_labels_take_every_blur_that_a_scan_takes(form: str) -> None:
    """A removal goes by the mean of what lies above a slab, and a scan that is not sharp
    shows a share of a slab as its mean, each under a Gaussian of up to 256 A-scans. The labels
    take each of them as well, also where it is longer than a filter on their fine grid can
    be, and expect the flow that the rule gives by the same mean over the A-scans."""
    share, pitch_um = 0.4, 1000.0 * PATTERN["field_mm"] / PATTERN["a_scans"]
    plain, scan = on_a_plain_display(), Acquisition(motion=0.0)

    def blurred(a_scans: float) -> Preset:
        sigma_um = a_scans * pitch_um
        if form == "removal_reach_um":
            return dataclasses.replace(plain, removal_loss=share, removal_reach_um=sigma_um)
        of_none = [(0.0, 100.0)] * 3
        sharpness = Sharpness(share, *of_none, blur_um=(sigma_um, sigma_um))
        return dataclasses.replace(plain, sharpness=sharpness)

    def read(device: Preset) -> list[np.ndarray]:
        made = build_scene(*little_eye(), FLAT, device)
        shot = acquire(made, 3, scan)
        of_slabs = (as_the_labels_read(made, shot, slab) for slab in SLABS_OF_A_SCAN)
        return [made.grid.at_a_scans(of_slab.expected) for of_slab in of_slabs]

    above, deep = read(plain)
    assert above.max() > 0.8 and deep.max() > 0.3
    for a_scans in (65, 256):
        about = weights_of(a_scans, 100, around=False)
        found_above, found_deep = read(blurred(a_scans))
        if form == "removal_reach_um":
            expected_above = above
            expected_deep = deep * (1.0 - share * np.minimum(about @ above @ about.T, 1.0))
        else:
            expected_above, expected_deep = (
                (1.0 - share) * flow + share * (about @ flow @ about.T)
                for flow in (above, deep)
            )
        np.testing.assert_allclose(found_above, expected_above, atol=2e-5)
        np.testing.assert_allclose(found_deep, expected_deep, atol=2e-5)
    with pytest.raises(ValueError, match=form):
        check_scan(blurred(256.5), 3, scan)


def test_a_slab_without_its_projections_loses_a_background_of_its_own() -> None:
    """Under a preset with ``removal_background`` the slab from which the device removes
    projections is displayed as by a device whose display has that local background, with the
    wide one that every slab loses; the slab from the inner surface, and the picture of the
    deep slab before the removal, are displayed as by the device without it. The level at which
    the pictures are held stays that of the display, and a slab from which nothing is removed
    keeps its local background."""
    display = dataclasses.replace(
        small().display,
        local_background=(0.3, 60.0),
        background_wide=(0.1, 90.0),
        background_most=0.4,
    )
    device = with_slab(small(display=display), "deep", removal=True)
    of_its_own = dataclasses.replace(device, removal_background=(0.7, 20.0))
    narrow = dataclasses.replace(display, local_background=(0.7, 20.0))
    before, shot, as_shown = (
        acquire(build_scene(*little_eye(), FLAT, one), 4, Acquisition())
        for one in (device, of_its_own, dataclasses.replace(device, display=narrow))
    )
    apart = {name for name, one in digests(shot).items() if one != digests(before)[name]}
    assert apart == {"images.deep"}
    assert np.array_equal(shot.images["deep"], as_shown.images["deep"])
    assert not np.array_equal(shot.images["superficial"], as_shown.images["superficial"])
    nothing_removed = with_slab(of_its_own, "deep", removal=False)
    made, plain = (
        acquire(build_scene(*little_eye(), FLAT, one), 4, Acquisition(), ["deep"])
        for one in (nothing_removed, with_slab(device, "deep", removal=False))
    )
    assert digests(made) == digests(plain)


# ----------------------------------------------------------------------------
# the soft grey about the feet of rising venules
# ----------------------------------------------------------------------------
# Vessels that run straight up: their place, the depths of their two ends and their kind. In
# the flat retina the deep slab holds the depths from 140 to 200 um on the one device of the
# tests and from 102 to 190 um on the other. The first three rise from it, the third of them
# from beside the field; the fourth ends above it, and the last brings blood to it.
RISERS = (
    ((0.105, 0.205), (160.0, 60.0), VEIN),
    ((-0.25, -0.1), (180.0, 90.0), VEIN),
    ((0.55, 0.0), (150.0, 60.0), VEIN),
    ((0.3, -0.3), (95.0, 55.0), VEIN),
    ((-0.3, 0.3), (160.0, 60.0), ARTERY),
)
FEET = [place for place, _, _ in RISERS[:3]]


def at_feet_by_hand(
    level: float, sigma_um: float, x: np.ndarray, y: np.ndarray, feet: Sequence = FEET
) -> np.ndarray:
    """A level times the sum of the Gaussians of the distances of places (mm) from feet."""
    grey = np.zeros(np.broadcast(x, y).shape)
    with np.errstate(under="ignore"):
        for foot_x, foot_y in feet:
            away_um = 1000.0 * np.hypot(x - foot_x, y - foot_y)
            grey += level * np.exp(-0.5 * (away_um / sigma_um) ** 2)
    return grey


def with_feet(device: Preset, level: float, sigma_um: float) -> Preset:
    """A preset whose deep slab has its projections removed and a soft grey where venules
    rise from it."""
    removing = with_slab(device, "deep", removal=True)
    return dataclasses.replace(removing, foot_grey=(level, sigma_um))


def places_of_the_a_scans() -> tuple[np.ndarray, np.ndarray]:
    """x and y (mm) of the A-scans of the small pattern."""
    along = -0.495 + 0.01 * np.arange(100)
    return np.meshgrid(along, -along)


def test_a_slab_has_its_feet_where_the_venules_between_beds_end_in_it() -> None:
    """A foot is the deep end of a venule between beds, whichever end its pieces name first:
    not a node on its way, not the end of an arteriole and not that of a capillary. A slab
    has those that lie between its bounds, beside the field as well, and the slab of all has
    those of either. Where two venules join on their way up each has its foot, and none is
    where they join."""
    eye = network([vessel((0.0, 0.0), 0.0, 8.0, 160.0, bed=3)])
    device = with_feet(small(), 0.2, 50.0)

    def places(tables: Tables, slab: str) -> list[tuple[float, float]]:
        found = build_scene(*tables, FLAT, device).slabs[slab].feet
        x, y = (found[:, 0] - 32) / 400 - 0.5, 0.5 - (found[:, 1] - 32) / 400
        return sorted(zip(x.round(9).tolist(), y.round(9).tolist()))

    tables = with_risers(eye, RISERS)
    assert places(tables, "deep") == sorted(FEET)
    assert places(tables, "superficial") == [RISERS[3][0]]
    assert places(tables, "all") == sorted([*FEET, RISERS[3][0]])
    assert places(eye, "deep") == []

    nodes, segments, meta = with_risers(
        eye, [((x, 0.1), (160.0, 80.0), VEIN) for x in (0.0, 0.2)]
    )
    upper = nodes.index[nodes["depth"].round(9) == 0.08]
    assert len(upper) == 2
    trunk = with_risers((nodes, segments, meta), [((0.1, 0.1), (60.0, 40.0), VEIN)])
    joined = trunk[1].copy()
    first = int(trunk[0].index[-3])
    piece = joined.iloc[[-1]]
    ways = [piece.assign(a=int(node), b=first) for node in upper]
    joined = pd.concat([joined, *ways], ignore_index=True)
    assert places((trunk[0], joined, meta), "deep") == [(0.0, 0.1), (0.2, 0.1)]
    assert places((trunk[0], joined, meta), "superficial") == []


def test_the_grey_about_a_foot_is_a_gaussian_where_the_a_scans_read() -> None:
    """The grey is the level times the sum of a Gaussian about every foot of the slab, those
    beside the field among them; an A-scan with the shift (sx, sy) has it of the place that
    lies sx fine pixels to its right and sy above. A preset without the form has none."""
    tables = with_risers(network([vessel((0.0, 0.0), 0.0, 8.0, 160.0, bed=3)]), RISERS)
    made = build_scene(*tables, FLAT, with_feet(small(), 0.2, 50.0))
    x, y = places_of_the_a_scans()
    still = grey_at_feet(made, "deep")
    np.testing.assert_allclose(still, at_feet_by_hand(0.2, 50.0, x, y), atol=1e-12)
    assert still[29, 60] == pytest.approx(0.2, rel=1e-3) and still[50, 99] > 0.1
    shifts = np.random.default_rng(3).integers(-9, 10, (100, 100, 2))
    moved = at_feet_by_hand(
        0.2, 50.0, x + 0.0025 * shifts[..., 0], y + 0.0025 * shifts[..., 1]
    )
    np.testing.assert_allclose(grey_at_feet(made, "deep", shifts), moved, atol=1e-12)
    assert not grey_at_feet(build_scene(*tables, FLAT, small()), "deep").any()
    with pytest.raises(ValueError, match="no slab"):
        grey_at_feet(made, "choroid")


def test_a_picture_has_the_grey_about_a_foot_once_its_backgrounds_are_taken() -> None:
    """The deep picture of a scan with static noise is what is left of it when the display
    has taken its local background, with the grey laid on, and what is below 0 after that is
    black. So between the vessels about a foot the noise shows that is black elsewhere. A
    shadow and a tilt dim the grey as they dim a flow, and the display gain of the scan makes
    it brighter as it does the picture. Nothing else of the scan changes: not the other slabs,
    not the linear picture and not the picture before the removal."""
    level, sigma_um, share, wide, gain = 0.3, 50.0, 0.8, 4.0, 1.2
    display = dataclasses.replace(
        small().display, local_background=(share, 10.0 * wide), row_offset_removal=0.0
    )
    plain = with_slab(small(smooth_px=0.0, display=display), "deep", removal=True)
    device = with_feet(plain, level, sigma_um)
    tables = with_risers(little_eye(), RISERS)
    scan = Acquisition(motion=0.0, signal=-0.6, tilt=0.2, floaters=1, display_gain=gain)
    before, shot = (
        acquire(build_scene(*tables, FLAT, one), 4, scan) for one in (plain, device)
    )
    apart = {name for name, one in digests(shot).items() if one != digests(before)[name]}
    assert apart == {"images.deep"}

    of_flow = flow_factor(
        shot.record["reflectance_log10"].astype(np.float64), -0.6, device.flow_coupling
    )
    assert of_flow.min() < 0.8 * of_flow.max()
    picture = shot.linear["deep"].astype(np.float64)
    weights = weights_of(wide, 100, around=False)
    grey = gain * at_feet_by_hand(level, sigma_um, *places_of_the_a_scans()) * of_flow
    ready = picture - share * (weights @ picture @ weights.T) + grey
    black, white = display.black, float(shot.record["white"])
    shown = np.clip((np.maximum(ready, 0.0) - black) / (white - black), 0.0, 1.0)
    by_hand = 255.0 * shown**display.gamma
    np.testing.assert_allclose(shot.images["deep"], by_hand, atol=1.0)
    foot = np.s_[25:34, 56:65]
    assert before.images["deep"][foot].min() == 0 < shot.images["deep"][foot].min()


def test_a_displaced_scan_has_the_grey_where_its_a_scans_read_and_none_in_a_blink() -> None:
    """Two volumes, the B-scans of the one along the rows and of the other along the columns,
    with an event each, a dark line and a blink: the grey of a volume lies where the shifts
    in the record of the shot say, is as dim as the dark line makes a flow and is not in the
    B-scans that the blink took, and the picture has the mean of the two."""
    device = with_feet(small("angiovue_6mm_hd", smooth_px=0.0), 0.3, 40.0)
    display = dataclasses.replace(
        device.display, black=0.0, gamma=1.0, levels=256, jpeg_quality=None
    )
    device = dataclasses.replace(device, display=display)
    above = network([vessel((0.0, 0.0), 0.0, 8.0, 50.0)])
    made = build_scene(*with_risers(above, RISERS), FLAT, device)
    scan = Acquisition(speckle=0.0, background=0.0, tails=0.0)
    plans = [
        planted(
            events=[event(line=20, step_um=(15.0, -10.0), hold=30, strength=0.0, gain=0.4)],
            blinks=[{"line": 56, "lines": 6}],
        ),
        planted(events=[event(line=40, step_um=(-10.0, 20.0), hold=40, strength=0.0)]),
    ]
    shot = scan_with(made, 5, scan, plans)
    # but for the venules themselves the deep slab shows nothing else
    beside = shot.linear["deep"] == 0.0
    assert beside.mean() > 0.95
    x, y = places_of_the_a_scans()
    grey = np.zeros((100, 100))
    for number, (one, plan) in enumerate(zip(shot.record["volumes"], plans)):
        shift = one["shift_px"]
        assert np.ptp(shift) >= 4
        left = np.where(plan.blink, 0.0, plan.gain)
        of_volume = at_feet_by_hand(
            0.3, 40.0, x + 0.0025 * shift[..., 0], y + 0.0025 * shift[..., 1]
        )
        grey += of_volume * (left[:, None] if number == 0 else left[None, :]) / 2.0
    by_hand = 255.0 * np.clip(grey / float(shot.record["white"]), 0.0, 1.0)
    assert by_hand[beside].max() > 40.0
    np.testing.assert_allclose(shot.images["deep"][beside], by_hand[beside], atol=1.0)


def test_the_black_hides_no_vessel_that_stands_on_the_grey_about_a_foot() -> None:
    """A deep vessel whose flow is a third of a wide one's runs over a foot, in a scan whose
    black lies above it: what the scan can show has it where the grey of the foot covers as
    much of the black as leaves one grey level, and nowhere else."""
    plain = on_a_plain_display()
    by_speed = plain.flow_alpha_per_ms * plain.interscan_ms / plain.flow_v_ref
    slow = -math.log(1.0 - 0.33) / by_speed
    tables = network([vessel((0.0, 0.205), 0.0, 30.0, 170.0, speed=slow, bed=3)])
    device = with_feet(plain, 0.4, 60.0)
    made = build_scene(*with_risers(tables, RISERS[:1]), FLAT, device)
    scan = Acquisition(speckle=0.0, background=0.0, motion=0.0, black_shift=0.5)
    shot = acquire(made, 1, scan)
    of_the_vessel = float(shot.linear["deep"][29, 5])
    assert 0.25 < of_the_vessel < 0.4
    along, y = -0.495 + 0.01 * np.arange(100), 0.205
    grey = at_feet_by_hand(0.4, 60.0, along, np.full(100, y), RISERS[0][:1])
    black = device.display.black + 0.5
    one_level = (float(shot.record["white"]) - black) / 255.0
    margin = of_the_vessel - (black + one_level - np.minimum(grey, black))
    sure = np.abs(margin) > 0.01
    visible = labels(made, shot, ["deep"], policies=False)["visible_deep"][29].astype(bool)
    assert (margin > 0).any() and (margin < 0).any()
    assert np.array_equal(visible[sure], (margin > 0)[sure])


def test_a_label_has_the_grey_about_a_foot_where_the_a_scans_read() -> None:
    """A deep vessel along the B-scans runs over a foot, in a scan whose black lies above it
    and whose B-scans an event moved along themselves; in a second scan that of the vessel is
    a dark line as well. What the scan can show has the vessel where the A-scans read the
    grey of the foot, as dim as the line makes it, and that is not where the foot lies."""
    plain = on_a_plain_display()
    by_speed = plain.flow_alpha_per_ms * plain.interscan_ms / plain.flow_v_ref
    slow = -math.log(1.0 - 0.33) / by_speed
    tables = network([vessel((0.0, 0.205), 0.0, 30.0, 170.0, speed=slow, bed=3)])
    device = with_feet(plain, 0.6, 40.0)
    made = build_scene(*with_risers(tables, RISERS[:1]), FLAT, device)
    scan = Acquisition(speckle=0.0, background=0.0, black_shift=0.5)
    along, y = -0.495 + 0.01 * np.arange(100), 0.205
    for gain in (1.0, 0.8):
        moved = event(line=20, step_um=(30.0, 0.0), hold=60)
        dark = event(line=29, kind="dark", gain=gain, width=1)
        shot = scan_with(made, 1, scan, [planted(events=[moved, dark])])
        assert set(shot.record["volumes"][0]["shift_px"][29, :, 0]) == {12}
        of_the_vessel = float(shot.linear["deep"][29, 5])
        assert of_the_vessel == pytest.approx(0.33 * gain, abs=0.05)
        black = device.display.black + 0.5
        one_level = (float(shot.record["white"]) - black) / 255.0

        def margin(x: np.ndarray) -> np.ndarray:
            """How far the vessel stands above what hides it where the A-scans read ``x``."""
            grey = gain * at_feet_by_hand(0.6, 40.0, x, np.full(100, y), RISERS[0][:1])
            return of_the_vessel - (black + one_level - np.minimum(grey, black))

        read, unmoved = margin(along + 0.03), margin(along)
        sure = np.abs(read) > 0.01
        visible = labels(made, shot, ["deep"], policies=False)["visible_deep"][29] > 0
        assert np.array_equal(visible[sure], (read > 0)[sure])
        assert ((read > 0) != (unmoved > 0))[sure].sum() >= 4 and visible.any()


def test_a_foot_in_a_corner_gives_no_number_that_is_too_small() -> None:
    """The grey of a foot is a number down to ten sigmas from it and nothing beyond, so that
    no product with it is too small for a number, which numpy is told to raise for here. A
    scan with a tilt, a dark line and a blink runs through with one foot in a corner."""
    near = 5.0
    one = [((-0.45, -0.45), (160.0, 60.0), VEIN)]
    tables = with_risers(network([vessel((0.0, 0.0), 0.0, 8.0, 160.0, bed=3)]), one)
    made = build_scene(*tables, FLAT, with_feet(small(), 0.2, near))
    grey = grey_at_feet(made, "deep")
    x, y = places_of_the_a_scans()
    away_um = 1000.0 * np.hypot(x + 0.45, y + 0.45)
    assert (grey[away_um > 10.001 * near] == 0.0).all()
    within = away_um < 9.999 * near
    assert (grey[within] > 0.0).all()
    np.testing.assert_allclose(
        grey[within], 0.2 * np.exp(-0.5 * (away_um[within] / near) ** 2), rtol=1e-6
    )
    plan = planted(
        events=[event(line=40, kind="dark", gain=0.4, width=2)],
        blinks=[{"line": 70, "lines": 4}],
    )
    shot = scan_with(made, 2, Acquisition(tilt=0.3, signal=-0.4), [plan])
    assert np.isfinite(shot.images["deep"]).all()


def test_a_shot_knows_the_feet_beside_its_field() -> None:
    """A venule that rises 0.12 mm beside a field reaches no fine pixel of it, but its grey
    reaches the picture: so with that form the shot of a scene without the venule is another
    scene's, by the digest of the scene, and without the form it is not."""
    eye = network([vessel((0.0, 0.0), 0.0, 8.0, 160.0, bed=3)])
    more = with_risers(eye, [((0.62, 0.0), (160.0, 60.0), VEIN)])
    scan = Acquisition(motion=0.0)
    for device, same in ((with_feet(small(), 0.3, 60.0), False), (small(), True)):
        scenes = [build_scene(*tables, FLAT, device) for tables in (eye, more)]
        shots = [acquire(made, 6, scan) for made in scenes]
        one, other = (shot.record["scene_sha256"] for shot in shots)
        assert (one == other) == same
        assert np.array_equal(*(shot.images["deep"] for shot in shots)) == same
        if not same:
            with pytest.raises(ValueError, match="other vessels in the field"):
                check_shot(scenes[1], shots[0])


# ----------------------------------------------------------------------------
# a grey ground in patches, and vessels of which each gives a share of its own
# ----------------------------------------------------------------------------
# A grey ground that is whole where 0.05 of the tissue lies over lumen, as over most of a mesh.
A_GROUND = Veil(level=0.3, patches_um=150.0, begins=0.2, reach_um=50.0, lumen=0.05, grain=0.6)


def with_ground(device: Preset, veil: Veil = A_GROUND) -> Preset:
    """A preset whose deep slab has its projections removed and a grey ground in patches."""
    return dataclasses.replace(with_slab(device, "deep", removal=True), veil=veil)


def test_a_picture_has_the_grey_ground_once_its_backgrounds_are_taken() -> None:
    """The deep picture of a scan with static noise is what is left of it when the display has
    taken its local background, with the grey ground of the tissue times the grain of the scan
    laid on, and what is below 0 after that is black: so between the vessels it is grey in
    patches where it is black without. A shadow and a tilt dim that grey as they dim a flow,
    and the display gain makes it brighter as it does the picture. Nothing else of the scan
    changes, and a slab from which nothing is removed has no such ground."""
    share, wide, gain = 0.8, 4.0, 1.2
    display = dataclasses.replace(
        small().display, local_background=(share, 10.0 * wide), row_offset_removal=0.0
    )
    plain = with_slab(small(smooth_px=0.0, display=display), "deep", removal=True)
    scan = Acquisition(motion=0.0, signal=-0.6, tilt=0.2, floaters=1, display_gain=gain)
    made = build_scene(*little_eye(), FLAT, with_ground(plain))
    before = acquire(build_scene(*little_eye(), FLAT, plain), 4, scan)
    shot = acquire(made, 4, scan)
    apart = {name for name, one in digests(shot).items() if one != digests(before)[name]}
    assert apart == {"images.deep"}

    of_flow = flow_factor(
        shot.record["reflectance_log10"].astype(np.float64), -0.6, made.preset.flow_coupling
    )
    assert of_flow.min() < 0.8 * of_flow.max()
    picture = shot.linear["deep"].astype(np.float64)
    weights = weights_of(wide, 100, around=False)
    grey = gain * grain_of_scan(made, 4) * grey_in_patches(made, "deep") * of_flow
    ready = picture - share * (weights @ picture @ weights.T) + grey
    black, white = display.black, float(shot.record["white"])
    shown = np.clip((np.maximum(ready, 0.0) - black) / (white - black), 0.0, 1.0)
    np.testing.assert_allclose(shot.images["deep"], 255.0 * shown**display.gamma, atol=1.0)
    lifted = (before.images["deep"] == 0) & (shot.images["deep"] > 0)
    assert 0.05 < lifted.mean() < 0.7

    kept = with_slab(with_ground(plain), "deep", removal=False)
    of_kept, of_plain = (
        acquire(build_scene(*little_eye(), FLAT, one), 4, scan)
        for one in (kept, dataclasses.replace(kept, veil=None))
    )
    assert digests(of_kept) == digests(of_plain)


def still_vessels() -> Tables:
    """A deep mesh whose blood stands still, so that its slab holds vessels and shows none,
    and one superficial capillary."""
    above = vessel((0.0, 0.0), 0.0, 8.0, 50.0)
    return network([*mesh(0.11, 8.0, 160.0, speed=0.0, bed=3), above])


def test_a_displaced_scan_has_the_grey_ground_where_its_a_scans_read() -> None:
    """Two volumes with an event each, a dark line and a blink: the ground of a volume is that
    of the places which the shifts in the record of the shot name, is as dim as the dark
    line makes a flow and is not in the B-scans that the blink took. The picture has the mean
    of the two, with one grain for both."""
    device = with_ground(small("angiovue_6mm_hd", smooth_px=0.0))
    display = dataclasses.replace(
        device.display, black=0.0, gamma=1.0, levels=256, jpeg_quality=None
    )
    made = build_scene(*still_vessels(), FLAT, dataclasses.replace(device, display=display))
    scan = Acquisition(speckle=0.0, background=0.0, tails=0.0)
    plans = [
        planted(
            events=[event(line=20, step_um=(15.0, -10.0), hold=30, strength=0.0, gain=0.4)],
            blinks=[{"line": 56, "lines": 6}],
        ),
        planted(events=[event(line=40, step_um=(-10.0, 20.0), hold=40, strength=0.0)]),
    ]
    shot = scan_with(made, 5, scan, plans)
    assert not shot.linear["deep"].any()
    grey, unmoved = np.zeros((100, 100)), np.zeros((100, 100))
    for number, (one, plan) in enumerate(zip(shot.record["volumes"], plans)):
        assert np.ptp(one["shift_px"]) >= 4
        left = np.where(plan.blink, 0.0, plan.gain)
        left = left[:, None] if number == 0 else left[None, :]
        grey += grey_in_patches(made, "deep", one["shift_px"]) * left / 2.0
        unmoved += grey_in_patches(made, "deep") * left / 2.0
    of_white = 255.0 * grain_of_scan(made, 5) / float(shot.record["white"])
    by_hand, in_place = (np.clip(one * of_white, 0.0, 255.0) for one in (grey, unmoved))
    np.testing.assert_allclose(shot.images["deep"], by_hand, atol=1.0)
    assert by_hand.max() > 40.0 and np.abs(by_hand - in_place).max() > 10.0


@pytest.mark.parametrize("smooth_px", [0.0, 1.0])
def test_a_label_expects_the_grey_ground_without_the_grain_of_the_scan(
    smooth_px: float,
) -> None:
    """To a label the ground is a grey where the A-scans of the scan read it, as dim as a dark
    line makes a flow, and smoothed as the picture is; and the grain, which is another in
    every scan, is not in it. It is added to the grey about the feet of venules."""
    plain = dataclasses.replace(on_a_plain_display(), smooth_px=smooth_px)
    device = with_ground(plain)
    made = build_scene(*with_risers(little_eye(), RISERS[:1]), FLAT, device)
    scan = Acquisition(speckle=0.0, background=0.0)
    moved = event(line=20, step_um=(30.0, 0.0), hold=60)
    dark = event(line=29, kind="dark", gain=0.6, width=1)
    shot = scan_with(made, 1, scan, [planted(events=[moved, dark])])
    shift = shot.record["volumes"][0]["shift_px"]
    assert set(shift[29, :, 0]) == {12}
    ground = grey_in_patches(made, "deep", shift)
    ground[29] *= 0.6
    weights = weights_of(smooth_px, 100, around=False) if smooth_px else np.eye(100)
    by_hand = np.kron(weights @ ground @ weights.T, np.ones((4, 4)))
    found = as_the_labels_read(made, shot, "deep").grey
    np.testing.assert_allclose(found, by_hand, atol=1e-6)
    assert found.max() > 0.2

    both = dataclasses.replace(device, foot_grey=(0.2, 40.0))
    with_both = build_scene(*with_risers(little_eye(), RISERS[:1]), FLAT, both)
    shot = scan_with(with_both, 1, scan, [planted(events=[moved, dark])])
    about = grey_at_feet(with_both, "deep", shift)
    about[29] *= 0.6
    at_the_foot = np.kron(weights @ about @ weights.T, np.ones((4, 4)))
    of_both = as_the_labels_read(with_both, shot, "deep").grey
    np.testing.assert_allclose(of_both, by_hand + at_the_foot, atol=1e-6)


def test_a_faint_vessel_is_faint_in_a_scan_and_to_a_label_and_whole_in_the_truth() -> None:
    """A deep and a superficial capillary along the rows, under a preset with an ``uneven``
    whose shares change slowly along a line: the noise-free picture of the deep one is, at
    every A-scan of its axis, that of a preset without the form times the share of the vessel
    there, and so is what a label expects of it. The superficial one gives all of its signal,
    and the labels that say where a vessel lies are the same."""
    rule = Uneven((0.2, 1.0), (0.2, 1.0), along_um=500.0, patches=(1.0, 150.0))
    tables = network(
        [vessel((0.0, 0.205), 0.0, 8.0, 160.0, bed=3), vessel((0.0, -0.205), 0.0, 8.0, 50.0)]
    )
    device = small("plex_3mm", smooth_px=0.0)
    scan = Acquisition(motion=0.0, background=0.0, tails=0.0)
    made, plain = (
        build_scene(*tables, FLAT, one)
        for one in (dataclasses.replace(device, uneven=rule), device)
    )
    shot, of_plain = (acquire(one, 3, scan) for one in (made, plain))
    # the share of the piece under every A-scan of the axis, from the pieces of the scene
    deep = made.pieces.bed == 3
    middle = made.pieces.start[deep][:, 0] / 2 + made.pieces.end[deep][:, 0] / 2
    order = np.argsort(middle)
    centres = made.grid.margin_px + 4 * (np.arange(100) + 0.5)
    share = np.interp(centres, middle[order], made.pieces.weight[deep][order])
    assert share.min() < 0.75 * share.max() and share.max() <= 1.0
    row, above = 29, 70
    ratio = shot.clean["deep"][row] / of_plain.clean["deep"][row]
    np.testing.assert_allclose(ratio, share, rtol=0.02)
    assert np.array_equal(shot.clean["superficial"], of_plain.clean["superficial"])
    assert shot.clean["superficial"][above].min() > 0.05

    to_a_label, without = (
        as_the_labels_read(one, of_it, "deep").expected[4 * row + 2, 2::4]
        for one, of_it in ((made, shot), (plain, of_plain))
    )
    np.testing.assert_allclose(to_a_label / without, share, rtol=0.02)
    found, whole = (labels(one, of_it) for one, of_it in ((made, shot), (plain, of_plain)))
    of_the_truth = [name for name in found if name.startswith(("lumen_", "line_", "kind_"))]
    assert len(of_the_truth) >= 4
    for name in of_the_truth:
        assert np.array_equal(found[name], whole[name]), name


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
def test_the_loss_and_the_grey_go_by_one_projection_of_the_vessels_above(
    name: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """For every volume of a scan the cells above the slabs with a tail are projected once
    with the speckle of a tail. A loss needs them once more, with their own speckle, for the
    deep slab alone, and so does a grey, a haze, or what is done to the noise; all together
    need them once more and not twice. A loss of 0 and a grey of 0 ask for nothing, what a
    grey goes by asks for nothing where there is no grey, and a noise that goes with the flow
    of the slab itself asks for nothing."""
    chain = sys.modules[acquire.__module__]
    asked: list[tuple[str, tuple[str, ...]]] = []

    def counting(*args: Any, **kwargs: Any) -> Any:
        if kwargs.get("above"):
            asked.append((kwargs.get("stream", "speckle"), tuple(args[5])))
        return project(*args, **kwargs)

    monkeypatch.setattr(chain, "project", counting)
    device = with_slab(small(name), "deep", removal=True)
    both = losing(greying(device, 0.3), 0.6)
    for of_it, more in (
        (device, 0),
        (greying(losing(device, 0.0), 0.0), 0),
        (losing(device, 0.6), 1),
        (greying(device, 0.3), 1),
        (both, 1),
        (dataclasses.replace(device, removal_noise=(0.0, 0.5)), 1),
        (dataclasses.replace(device, removal_noise=(0.02, 0.0)), 1),
        (dataclasses.replace(both, **MORE_OF_A_REMOVAL), 1),
        (dataclasses.replace(device, removal_haze=(0.2, 40.0)), 1),
        (dataclasses.replace(both, **MORE_OF_A_REMOVAL, removal_haze=(0.2, 40.0)), 1),
        (dataclasses.replace(device, speckle_below=1.5), 0),
        (dataclasses.replace(device, removal_near=(0.3, 60.0)), 0),
        (dataclasses.replace(device, noise_beside_flow=(2.0, 40.0)), 0),
    ):
        asked.clear()
        acquire(build_scene(*little_eye(), FLAT, of_it), 3, WITH_TAILS)
        assert asked.count(("speckle", ("deep",))) == more * device.volumes
        assert [stream for stream, _ in asked].count("tail") == device.volumes
        assert len(asked) == (1 + more) * device.volumes


@pytest.mark.parametrize(
    "acting, of_the_record",
    [(losing, "lost_to_removal"), (greying, "grey_of_removal")],
    ids=["loss", "grey"],
)
def test_what_loses_nothing_to_the_removal_and_is_left_without_a_grey(
    acting: Callable[..., Preset], of_the_record: str
) -> None:
    """With a loss and without it a scan has the same slabs from the inner surface, the
    same noise-free maps, the same picture before the removal, the same mask of its copies
    and the same labels of what is no deep vessel, to the bit; with a grey and without it
    all of its masks and all of its labels are the same too, but for one that marks from a
    grey level of the display on. And a preset with a loss, or with a grey, gives the scan
    that it gives without, with all these labels, where nothing is removed: from a slab whose
    device removes no projections, in a scan whose tails are off, and where a vessel has no
    tail. Neither is weaker where the tails of a scan are: both go by the vessels above."""
    scan = Acquisition(motion=2.0, floaters=1)
    tables = little_eye()

    def of(device: Preset, settings: Acquisition = scan) -> tuple[Shot, dict[str, str]]:
        made = build_scene(*tables, FLAT, device)
        shot = acquire(made, 21, settings)
        return shot, with_labels(made, shot, from_a_grey_on=by_the_display(150.0, "deep"))

    for name in ("plex_3mm", "angiovue_6mm_hd"):
        plain = with_slab(small(name), "deep", removal=True)
        _, before = of(plain)
        shot, after = of(acting(plain, 0.6))
        apart = {place for place in after if after[place] != before.get(place)}
        of_the_scan = {"images.deep", "linear.deep", f"{of_the_record}.deep"}
        of_the_masks = {
            f"{mask}{by}deep" for mask in ("replica_left", "removed_flow") for by in "._"
        }
        of_the_labels = {
            f"{label}_deep" for label in ("visible", "visible_kind", "zone_visible")
        }
        assert of_the_scan <= apart, name
        assert "from_a_grey_on" in apart or acting is losing, name
        may_change = {*of_the_scan, "from_a_grey_on"}
        if acting is losing:
            may_change = may_change | of_the_masks | of_the_labels | {"policy_deep"}
        assert apart <= may_change, name
        assert set(before) == set(after) - {f"{of_the_record}.deep"}

        weaker, _ = of(acting(plain, 0.6), dataclasses.replace(scan, tails=0.1))
        assert np.array_equal(
            weaker.record[of_the_record]["deep"], shot.record[of_the_record]["deep"]
        )
        without_tails = dataclasses.replace(scan, tails=0.0)
        nothing_removed = with_slab(plain, "deep", removal=False)
        no_tail = dataclasses.replace(plain, tail_weight=0.0)
        for device, settings in (
            (plain, without_tails),
            (nothing_removed, scan),
            (no_tail, scan),
        ):
            _, without = of(device, settings)
            of_the_deep = device.slabs["deep"].removal
            acted_on = with_slab(acting(device, 0.6), "deep", removal=of_the_deep)
            shot, found = of(acted_on, settings)
            assert found == without and shot.record[of_the_record] == {}


@pytest.mark.parametrize("with_more_forms", [False, True])
def test_the_share_that_is_lost_goes_by_the_picture_above_with_its_own_grain(
    with_more_forms: bool,
) -> None:
    """Where the deep slab begins at the place at which the superficial one ends, what a
    scan shows of the vessels above it is the superficial picture before its display: the
    share that the deep slab loses is the loss times that picture, held at one V, A-scan by
    A-scan, with the grain, the gaps and the displacements that the picture has. The static
    noise of a scan does not enter it, and the grain of the tail is another. Where tissue
    lies between the two slabs, it is the picture of all that lies above the deep one, with
    a vessel of that tissue in it."""
    device = losing(small("plex_3mm"), 0.7)
    if with_more_forms:
        device = with_drift(dataclasses.replace(device, gaps=MANY_GAPS), 4.0)
    calm = dataclasses.replace(device.motion, event_rate=0.0)
    device = dataclasses.replace(device, motion=calm)
    made = build_scene(*little_eye(), FLAT, device)
    scan = Acquisition(background=0.0)

    shot = acquire(made, 6, scan)
    lost, above = shot.record["lost_to_removal"]["deep"], shot.linear["superficial"]
    np.testing.assert_allclose(lost, 0.7 * np.minimum(above, 1.0), atol=1e-6)
    assert (above > 1.02).sum() > 100 and lost.max() == np.float32(0.7)
    assert shot.record["displacement_um"].any() == with_more_forms
    noisy = acquire(made, 6, Acquisition())
    assert np.array_equal(noisy.record["lost_to_removal"]["deep"], lost)
    # the tail of the same vessels, by itself: on the wide ones its grain is not that of
    # their picture
    tail_alone = with_slab(device, "deep", gain=0.0, removal=False)
    tail = acquire(build_scene(*little_eye(), FLAT, tail_alone), 6, scan).linear["deep"]
    wide = (above > 0.75) & (above < 1.0) & (shot.clean["superficial"] > 0.95)
    assert wide.sum() > 100
    assert abs(np.corrcoef(tail[wide], lost[wide])[0, 1]) < 0.2

    apart = with_tissue_between(device)
    as_far_as = SlabRule(("ILM", 0.0), apart.slabs["deep"].top, removal=False, gain=1.0)
    apart = dataclasses.replace(apart, slabs={**apart.slabs, "above": as_far_as})
    tables = network(
        [
            vessel((0.0, 0.205), 0.0, 20.0, 45.0, kind=ARTERY),
            vessel((0.0, -0.205), 0.0, 20.0, 105.0, kind=ARTERY),
        ]
    )
    shot = acquire(build_scene(*tables, FLAT, apart), 6, scan)
    lost = shot.record["lost_to_removal"]["deep"]
    np.testing.assert_allclose(lost, 0.7 * np.minimum(shot.linear["above"], 1.0), atol=1e-6)
    of_the_vessel_between = (
        lost[60:80] - 0.7 * np.minimum(shot.linear["superficial"], 1.0)[60:80]
    )
    assert of_the_vessel_between.max() > 0.5


# ----------------------------------------------------------------------------
# the labels follow what a form leaves of a vessel
# ----------------------------------------------------------------------------
def dice(one: np.ndarray, other: np.ndarray) -> float:
    """The overlap of two masks: 1 for two that are alike."""
    return 2.0 * float((one & other).sum()) / float(one.sum() + other.sum())


def grey_of(linear: np.ndarray, shot: Shot, device: Preset) -> np.ndarray:
    """The grey levels that the display of a shot gives to a picture in units of V."""
    display, white = device.display, shot.record["white"]
    return grey_levels(linear, display.black, white, display.gamma, display.levels)


def by_the_display(cut: float, slab: str) -> Policy:
    """A policy that marks a slab from a grey level of the display on and says nothing else."""
    return Policy(
        slab=slab,
        kinds=(1, 2, 3),
        whole=False,
        seen=False,
        draw="expected",
        grey=cut,
    )


def from_a_grey(made: Scene, shot: Shot, cut: float, slab: str = "superficial") -> np.ndarray:
    """The pixels of a slab at which the labels expect a vessel to show a grey level or
    more, as a policy that says nothing else marks them."""
    record = by_the_display(cut, slab)
    return labels(made, shot, policies={"from_a_grey": record})["from_a_grey"]


def test_what_the_labels_expect_with_gaps_is_the_mean_of_the_pictures() -> None:
    """A policy that marks from a grey level on shows what the labels expect a vessel to
    show: with gaps, the form that acts on it, it marks what the mean of 16 pictures has
    from that level on. What it marks without them is another thing."""
    tables, plain = little_eye(), small()
    with_them = small(gaps=dataclasses.replace(MANY_GAPS, looks=2.5))
    of_pictures: dict[float, np.ndarray] = {}
    marked: dict[str, dict[float, np.ndarray]] = {}
    for name, device in (("with", with_them), ("without", plain)):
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


def test_what_the_labels_expect_under_a_wide_vessel_is_the_mean_of_the_scans() -> None:
    """A wide vessel along a row lies over two deep vessels along columns, which an A-scan
    sees under it because the preset sees many looks. In a preset with a loss the labels
    expect either deep vessel to show, under the wide one and away from it, what the mean
    of 40 scans has there: a policy that marks from a grey level on marks the place at a
    grey 8 % below that of the mean and leaves it out at one 8 % above it. Without a loss
    in the preset the place under the wide vessel is marked at twice the grey."""
    device = dataclasses.replace(small("plex_3mm"), looks_max=40.0)
    device = with_slab(device, "deep", removal=True)
    of_columns = {25: 30.0, 70: 12.0}
    tables = network(
        [
            vessel((0.0, 0.205), 0.0, 60.0, 45.0, kind=ARTERY),
            *(
                vessel((-0.495 + 0.01 * column, 0.0), 90.0, lumen_um, 170.0, bed=3)
                for column, lumen_um in of_columns.items()
            ),
        ]
    )
    under, beside = slice(27, 32), slice(60, 65)
    made = build_scene(*tables, FLAT, losing(device, 0.6))
    shots = [acquire(made, seed, WITH_TAILS, ["deep"]) for seed in range(40)]
    mean = np.mean([shot.linear["deep"] for shot in shots], axis=0, dtype=np.float64)
    display = device.display
    shown = {
        (rows.start, column): 255.0 * float(mean[rows, column].mean()) / display.white
        for rows in (under, beside)
        for column in of_columns
    }
    assert display.black == 0.0 and max(shown.values()) < 230.0
    for (row, column), grey in shown.items():
        for share, is_marked in ((0.92, True), (1.08, False)):
            found = from_a_grey(made, shots[0], share * grey, "deep")
            assert found[row : row + 5, column].all() == is_marked, (row, column, share)
            assert found[row : row + 5, column].any() == is_marked, (row, column, share)
    without = build_scene(*tables, FLAT, device)
    of_no_loss = acquire(without, 0, WITH_TAILS, ["deep"])
    for column in of_columns:
        twice = from_a_grey(without, of_no_loss, 1.8 * shown[under.start, column], "deep")
        assert twice[under, column].all()


def test_the_noise_that_a_label_expects_is_whole_where_a_vessel_has_lost_a_share() -> None:
    """The static noise of a slab is one level here, 0.7 V, between the ridge of a deep
    vessel of 30 um and that of one of 5 um, in scans without speckle. Under a wide vessel
    the slab loses more than half of its flow and nothing of its noise: the wider deep vessel
    is in the label beside the wide one, and under it, where its ridge lies below the noise,
    it is not, as it is there without a loss. The thin one is in the label nowhere. A policy
    that asks for a level in units of the noise chooses the pieces of the wider one that lie
    beside the wide vessel, without a loss those under it as well, and nothing where it asks
    for more than they have. Without the noise the wider one is in the label throughout,
    but where one grey level above the black of a scan lies between its two values: then the
    label breaks under the wide vessel."""
    plain = dataclasses.replace(small("plex_3mm", smooth_px=0.0), looks_max=40.0)
    level = dataclasses.replace(plain.noise[1], scale=0.0, offset=0.7)
    plain = dataclasses.replace(plain, noise=(plain.noise[0], level))
    device = losing(plain, 0.6)
    columns, under = {"wider": 25, "thin": 70}, slice(27, 32)
    tables = network(
        [
            vessel((0.0, 0.205), 0.0, 60.0, 45.0, kind=ARTERY),
            *(
                vessel((-0.495 + 0.01 * column, 0.0), 90.0, lumen_um, 170.0, bed=3)
                for column, lumen_um in zip(columns.values(), (30.0, 5.0))
            ),
        ]
    )
    policies = {
        name: Policy("deep", (1, 2, 3), whole=False, level=of_noise)
        for name, of_noise in (("clear", 1.2), ("clearer", 2.0))
    }
    with_noise = Acquisition(speckle=0.0, motion=0.0)
    without_noise = dataclasses.replace(with_noise, background=0.0)
    made = build_scene(*tables, FLAT, device)
    shot = acquire(made, 2, without_noise)
    ridge = {
        deep: (float(shot.linear["deep"][29, at]), float(shot.linear["deep"][60, at]))
        for deep, at in columns.items()
    }
    assert shot.record["lost_to_removal"]["deep"][29, 50] == pytest.approx(0.6, abs=0.01)
    assert ridge["wider"][0] < 0.7 < ridge["wider"][1] / 1.2 and ridge["wider"][1] < 1.4
    assert ridge["thin"][1] < 0.7
    for of_the_loss in (0.6, 0.0):
        one = build_scene(*tables, FLAT, losing(plain, of_the_loss))
        found = labels(one, acquire(one, 2, with_noise), ["deep"], policies=policies)
        thin = slice(columns["thin"] - 4, columns["thin"] + 5)
        for name in ("visible_deep", "clear"):
            of_the_wider = found[name][:, columns["wider"]]
            assert of_the_wider[50:95].all(), (name, of_the_loss)
            assert of_the_wider[under].all() == (of_the_loss == 0), (name, of_the_loss)
            assert of_the_wider[under].any() == (of_the_loss == 0), (name, of_the_loss)
            assert not found[name][:, thin].any(), (name, of_the_loss)
        assert not found["clearer"].any(), of_the_loss
    assert labels(made, shot, ["deep"], policies=False)["visible_deep"][
        5:95, columns["wider"]
    ].all()

    # a black at which one grey level lies between the two values of the wider vessel
    one_grey = math.sqrt(ridge["wider"][0] * ridge["wider"][1])
    black = (255.0 * one_grey - device.display.white) / 254.0
    darker = acquire(made, 2, dataclasses.replace(without_noise, black_shift=black))
    visible = labels(made, darker, ["deep"], policies=False)["visible_deep"]
    assert not visible[under, columns["wider"]].any()
    assert visible[50:95, columns["wider"]].all()


def test_a_label_expects_under_a_vessel_the_noise_that_the_removal_leaves() -> None:
    """The deep vessel of 30 um of the test before, under a wide one, on a static noise of 0.7
    V: with what the slab loses there its ridge lies below that noise, and above what is left
    of it once the device takes a level of 0.4 V. Then the label has the vessel under the
    wide one as well, as the picture shows it there above its ground; and it has it there
    neither where the level that is taken is too small for that, nor where as much of a share
    makes the noise rougher as the level takes from it. Beside the wide vessel the label is
    the same under every rule, and in a scan without tails, from which nothing is removed,
    all of it is."""
    plain = small("plex_3mm", smooth_px=0.0, removal_residue=0.0)
    level = dataclasses.replace(plain.noise[1], scale=0.0, offset=0.7)
    plain = losing(
        dataclasses.replace(plain, looks_max=40.0, noise=(plain.noise[0], level)), 0.6
    )
    column, under, beside = 25, slice(28, 31), np.r_[5:18, 42:95]
    tables = network(
        [
            vessel((0.0, 0.205), 0.0, 60.0, 45.0, kind=ARTERY),
            vessel((-0.495 + 0.01 * column, 0.0), 90.0, 30.0, 170.0, bed=3),
        ]
    )
    scan = Acquisition(speckle=0.0, motion=0.0)
    alike = []
    for taken, is_shown in (
        ((0.0, 0.0), False),
        ((0.05, 0.0), False),
        ((0.4, 0.0), True),
        ((0.4, 0.6), False),
        ((0.0, 0.6), False),
    ):
        made = build_scene(*tables, FLAT, dataclasses.replace(plain, removal_noise=taken))
        shot = acquire(made, 2, scan)
        ridge, ground = (float(shot.linear["deep"][29, at]) for at in (column, 60))
        assert (ridge > ground + 0.01) == is_shown, taken
        found = labels(made, shot, ["deep"], policies=False)["visible_deep"]
        assert found[under, column].all() == is_shown, taken
        assert found[under, column].any() == is_shown, taken
        assert not found[:, 60].any(), taken
        no_tails = dataclasses.replace(scan, tails=0.0)
        untouched = labels(made, acquire(made, 2, no_tails), ["deep"], policies=False)
        alike.append((found[beside], untouched["visible_deep"]))
    for of_it in alike[1:]:
        assert all(np.array_equal(one, other) for one, other in zip(of_it, alike[0]))
    assert alike[0][0][:, column].all() and alike[0][1][under, column].all()


def test_a_label_expects_beside_flow_the_noise_that_goes_with_it() -> None:
    """A deep vessel on a static noise of 0.3 V, under a preset whose noise is the stronger the
    more flow the slab shows about the place: as long as its ridge stands above the noise that
    its own flow raises, the picture has the ridge as it was and the label has the vessel;
    with a noise that rises above it the picture has the noise there, and the label nothing.
    In a scan without tails, from which nothing is removed, the noise is what it is."""
    plain = with_slab(
        small("plex_3mm", smooth_px=0.0, removal_residue=0.0), "deep", removal=True
    )
    level = dataclasses.replace(plain.noise[1], scale=0.0, offset=0.3)
    plain = dataclasses.replace(plain, looks_max=40.0, noise=(plain.noise[0], level))
    column, along = 25, slice(10, 90)
    at = -0.495 + 0.01 * column
    tables = network(
        [
            vessel((0.0, 0.405), 0.0, 60.0, 45.0, kind=ARTERY),
            vessel((at, 0.0), 90.0, 30.0, 170.0, bed=3),
        ]
    )
    scan = Acquisition(speckle=0.0, motion=0.0)

    def of(per_v: float, settings: Acquisition = scan) -> tuple[np.ndarray, np.ndarray]:
        device = dataclasses.replace(plain, noise_beside_flow=(per_v, 30.0))
        made = build_scene(*tables, FLAT, device)
        shot = acquire(made, 2, settings)
        found = labels(made, shot, ["deep"], policies=False)["visible_deep"]
        return shot.linear["deep"], found

    before, all_of_it = of(0.0)
    assert all_of_it[along, column].all() and before[50, column] > 0.6
    for per_v, is_shown in ((1.0, True), (20.0, False)):
        picture, found = of(per_v)
        assert (picture[50, column] == before[50, column]) == is_shown, per_v
        assert found[along, column].all() == found[along, column].any() == is_shown, per_v
        # beside the vessel the noise rises with its flow, and far from it it does not
        assert picture[50, column + 4] > 1.05 * before[50, column + 4]
        assert picture[50, 80] == pytest.approx(before[50, 80], rel=1e-6)
    no_tails = dataclasses.replace(scan, tails=0.0)
    for one, other in zip(of(20.0, no_tails), of(0.0, no_tails)):
        assert np.array_equal(one, other)


def on_a_plain_display() -> Preset:
    """A device that smooths nothing, leaves nothing of a tail and shows a picture as it is:
    its display takes nothing away."""
    plain = small(smooth_px=0.0, looks_max=40.0, removal_residue=0.0)
    display = dataclasses.replace(
        plain.display, local_background=(0.0, 0.0), row_offset_removal=0.0
    )
    return dataclasses.replace(plain, display=display)


# Where the deep vessel of a crossing lies under the wide one, a row at which it lies alone,
# and a column of the gap beside it.
AT_THE_CROSSING, ALONE, IN_THE_GAP = (29, 25), (60, 25), (29, 50)


def a_crossing(device: Preset, flow: float = 1.0) -> Tables:
    """A deep vessel along a column under a wide one along a row, whose blood is as fast as
    makes it show the share ``flow`` of its full flow."""
    speed = math.nan
    if flow < 1.0:
        by_speed = device.flow_alpha_per_ms * device.interscan_ms / device.flow_v_ref
        speed = -math.log(1.0 - flow) / by_speed
    at = -0.495 + 0.01 * AT_THE_CROSSING[1]
    return network(
        [
            vessel((0.0, 0.205), 0.0, 60.0, 45.0, kind=ARTERY, speed=speed),
            vessel((at, 0.0), 90.0, 30.0, 170.0, bed=3),
        ]
    )


@pytest.mark.parametrize("flow", [1.0, 0.6])
def test_what_a_policy_reads_of_the_display_has_the_grey_under_a_vessel(flow: float) -> None:
    """A deep vessel crosses under a wide one, in scans without speckle, noise and
    smoothing: where the two cross the slab has lost 0.6 a of its flow and stands on a grey of
    0.3 a V, a being what the wide vessel shows, all of its flow or some 0.6 of it, and in
    the gap beside the crossing there is the grey alone. What goes by the display has the
    vessel and the grey under it together: a policy that marks from a grey level on marks the
    crossing up to the grey level that the picture has there, and the gap at none; and a
    policy that asks for a level in standard deviations of the picture chooses the crossing
    up to that of its grey level."""
    device = greying(losing(on_a_plain_display(), 0.6), 0.3)
    made = build_scene(*a_crossing(device, flow), FLAT, device)
    shot = acquire(made, 1, Acquisition(speckle=0.0, background=0.0, motion=0.0))
    picture = shot.linear["deep"].astype(np.float64)
    above = float(shot.linear["superficial"][IN_THE_GAP])
    crossing, alone, gap = (picture[at] for at in (AT_THE_CROSSING, ALONE, IN_THE_GAP))
    assert above == pytest.approx(flow, abs=0.05)
    assert gap == pytest.approx(0.3 * above, abs=1e-3)
    assert crossing - gap == pytest.approx((1.0 - 0.6 * above) * alone, abs=0.01)
    assert 0.6 < crossing < 0.9 * alone and alone < device.display.white

    shown = 255.0 * crossing / device.display.white
    of_the_picture = shot.images["deep"].astype(np.float64)
    in_deviations = (shown - of_the_picture.mean()) / of_the_picture.std()
    assert in_deviations > 1.0
    (row, column), (lower, _) = AT_THE_CROSSING, ALONE
    for share, is_marked in ((0.97, True), (1.03, False)):
        found = from_a_grey(made, shot, share * shown, "deep")
        assert found[AT_THE_CROSSING] == is_marked and found[ALONE], share
        asked = Policy(
            "deep", (1, 2, 3), whole=False, level=share * in_deviations, level_unit="sd"
        )
        found = labels(made, shot, policies={"asked": asked})["asked"]
        assert found[row - 1 : row + 2, column].any() == is_marked, share
        assert found[lower - 1 : lower + 2, column].any(), share
    assert not from_a_grey(made, shot, 5.0, "deep")[:, IN_THE_GAP[1]].any()


def test_a_label_expects_the_grey_by_the_calibre_of_the_vessel_above() -> None:
    """A deep vessel crosses under one of 20 um, in a scan without speckle, noise and
    smoothing of a device whose tails rise with the calibre over 37.5 um: the grey on which
    it stands is 0.68 of the one that a vessel of 35 um would leave. A policy that marks from
    a grey level on marks the crossing up to the grey level that the picture has there and
    not above it, as it does where every vessel has one weight, whose level is 1.1 times as
    high."""
    levels = []
    for rise_um in (0.0, 37.5):
        device = greying(losing(on_a_plain_display(), 0.6), 0.3)
        device = dataclasses.replace(device, tail_by_calibre_um=rise_um)
        at = -0.495 + 0.01 * AT_THE_CROSSING[1]
        tables = network(
            [
                vessel((0.0, 0.205), 0.0, 20.0, 45.0, kind=ARTERY),
                vessel((at, 0.0), 90.0, 30.0, 170.0, bed=3),
            ]
        )
        made = build_scene(*tables, FLAT, device)
        shot = acquire(made, 1, Acquisition(speckle=0.0, background=0.0, motion=0.0))
        crossing = float(shot.linear["deep"][AT_THE_CROSSING])
        levels.append(crossing)
        for share, is_marked in ((0.96, True), (1.04, False)):
            grey = share * 255.0 * crossing / device.display.white
            assert from_a_grey(made, shot, grey, "deep")[AT_THE_CROSSING] == is_marked
    assert levels[0] > 1.1 * levels[1]


def test_a_label_expects_less_of_the_grey_where_a_slab_shows_little_of_its_own() -> None:
    """The deep vessel of a crossing is all that its slab has, in a scan without speckle,
    noise and smoothing: under a Gaussian of 60 um the slab shows some 0.2 V of its own about
    it, and of a grey that asks for 0.5 V it has less than half. A policy that marks from a
    grey level on marks the crossing up to the grey level that the picture has there and not
    above it, with the grey everywhere as with one that goes by the flow of the slab."""
    greys = []
    for near in ((0.0, 0.0), (0.5, 60.0)):
        device = greying(losing(on_a_plain_display(), 0.6), 0.3)
        device = dataclasses.replace(device, removal_near=near)
        made = build_scene(*a_crossing(device), FLAT, device)
        shot = acquire(made, 1, Acquisition(speckle=0.0, background=0.0, motion=0.0))
        greys.append(float(shot.record["grey_of_removal"]["deep"][AT_THE_CROSSING]))
        crossing = float(shot.linear["deep"][AT_THE_CROSSING])
        for share, is_marked in ((0.97, True), (1.03, False)):
            grey = share * 255.0 * crossing / device.display.white
            assert from_a_grey(made, shot, grey, "deep")[AT_THE_CROSSING] == is_marked
    assert greys[0] == pytest.approx(0.3, abs=1e-3) and 0.05 < greys[1] < 0.15


def test_a_vessel_on_a_grey_is_visible_where_its_picture_is_brighter_than_the_gap() -> None:
    """What a scan can show has the crossing of the test before exactly where the picture of
    the scan shows it brighter than the gap beside it, whatever the black of the scan. With a
    black that the grey covers: also a vessel that lies below that black without the grey,
    but none that stands less than a grey level above it. With a black between the grey and
    the two together. And not with one above both. The white is asked of no vessel: where it
    lies below the grey, picture and gap are both white, and the label has the vessel."""
    plain = on_a_plain_display()
    tables = a_crossing(plain)
    still = Acquisition(speckle=0.0, background=0.0, motion=0.0)
    for loss, black, with_it, without_it in (
        (0.6, 0.0, True, True),
        (0.6, 0.2, True, True),
        (0.6, 0.5, True, False),
        (0.6, 0.75, False, False),
        (0.9, 0.2, True, False),
        (0.9, 0.45, False, False),
        (0.9985, 0.2, False, False),
    ):
        without = losing(plain, loss)
        for of_it, is_shown in ((greying(without, 0.3), with_it), (without, without_it)):
            made = build_scene(*tables, FLAT, of_it)
            darker = acquire(made, 1, dataclasses.replace(still, black_shift=black))
            image = darker.images["deep"].astype(int)
            assert (image[AT_THE_CROSSING] > image[IN_THE_GAP]) == is_shown, (loss, black)
            visible = labels(made, darker, ["deep"], policies=False)["visible_deep"]
            assert visible[AT_THE_CROSSING] == is_shown, (loss, black)
            assert visible[ALONE] and not visible[:, IN_THE_GAP[1]].any(), (loss, black)

    display = dataclasses.replace(plain.display, white=0.25)
    white = greying(losing(dataclasses.replace(plain, display=display), 0.6), 0.3)
    made = build_scene(*tables, FLAT, white)
    over = acquire(made, 1, still)
    image = over.images["deep"]
    assert image[AT_THE_CROSSING] == image[IN_THE_GAP] == 255
    assert labels(made, over, ["deep"], policies=False)["visible_deep"][AT_THE_CROSSING]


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
    """What the A-scans of a volume of a preset with gaps are expected to see, worked out
    on whole maps of the fine grid: of every slab, and of the cells above a slab that does
    not begin at the inner surface, the largest over its cells that are seen of their
    signal, times what the gaps leave of it in the mean. Each fine pixel of the field
    reads at the place to which its A-scan is displaced; a slab is that of its A-scan in
    the picture."""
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
                parts: list[tuple[Any, np.ndarray]] = [
                    (name, (slab.first <= k) & (k < slab.end))
                ]
                if device.slabs[name].top[0] != "ILM":
                    parts.append((("above", name), k < slab.first))
                for part, of_a_scan in parts:
                    shown = np.where(seen, of_cell, 0.0) * np.kron(of_a_scan, block)
                    signal[part] = np.maximum(signal.get(part, 0.0), shown)
    return signal


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
def test_the_labels_lay_the_gaps_on_the_cells_where_an_a_scan_reads_them(name: str) -> None:
    """The labels go through the depth cells from the top down with a few of them at
    hand, and for displaced A-scans through parts of the fine grid. Held against whole
    maps of every cell, under surfaces that sink across the field and with B-scans
    displaced to either side: at every fine pixel, still or displaced, a slab and the
    cells above a slab are expected to show what the gaps leave in the mean. The
    superficial slab ends far above the place at which the deep one begins, and a vessel
    lies between the two: the cells above the deep slab hold it, and those of the
    superficial slab do not. A volume that a drift has displaced as a whole is read at
    once, and what is read then is the same."""
    device = small(name, gaps=MANY_GAPS)
    device = with_slab(device, "superficial", bottom=("IPL_INL", -45.0))
    nodes, segments, meta = little_eye()
    made = build_scene(nodes, segments, meta, sinking_surfaces(60.0), device)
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
        between = still["above", "deep"] - still["superficial"]
        assert between.min() >= 0.0 and between.max() > 0.3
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
    pictures are others. A policy whose level is counted in standard deviations of the
    picture is the exception: with its level in the unit of the noise it is none."""
    tables = little_eye()
    noisy = Acquisition(motion=0.0)
    with_them = small(gaps=MANY_GAPS)
    made = build_scene(*tables, FLAT, with_them)
    first, second = (acquire(made, seed, noisy) for seed in (1, 2))
    of_the_picture = [name for name, rule in POLICIES.items() if rule.level_unit == "sd"]
    assert of_the_picture == ["policy_all"]
    by_noise = dataclasses.replace(POLICIES["policy_all"], level_unit="noise")
    asked = {**POLICIES, "policy_all": by_noise}
    of_first, of_second = (labels(made, one, policies=asked) for one in (first, second))
    acted = ("replica_", "removed_flow_")
    for name, array in of_first.items():
        if not name.startswith(acted):
            assert np.array_equal(array, of_second[name]), name

    for changes in ({"background_most": 0.2}, {"background_wide": (0.3, 80.0)}):
        display = dataclasses.replace(with_them.display, **changes)
        of_other = build_scene(*tables, FLAT, dataclasses.replace(with_them, display=display))
        shot = acquire(of_other, 1, noisy)
        assert not np.array_equal(shot.images["superficial"], first.images["superficial"])
        for name, array in labels(of_other, shot, policies=asked).items():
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
def with_labels(made: Scene, shot: Shot, **more: Policy) -> dict[str, str]:
    """A digest of every array of a shot, of the maps of its record and of its labels, with
    those of ``more`` policies than the package has."""
    found, policies = digests(shot, record=True), {**lb.POLICIES, **more}
    of_shot = labels(made, shot, policies=policies)
    found.update({name: digest(array) for name, array in of_shot.items()})
    return found


def test_the_picture_before_the_removal_is_displayed_with_the_held_background() -> None:
    """``raw`` is the picture of a slab before the device removes projections from it,
    displayed as the picture is: with the background of the picture held at its level,
    and with every other form on as well it is, grey level by grey level, the picture of
    the same device whose software removes nothing. A sharpness has one blur for such a slab
    and one for every other: that device has the first of them for all."""
    device = with_every_form(small())
    assert device.slabs["deep"].removal and device.display.background_most > 0
    other_blur, blur = device.sharpness.blur_um
    assert blur != other_blur
    as_far = dataclasses.replace(device.sharpness, blur_um=(blur, blur))
    of_the_software = dataclasses.replace(device.display, background_most=0.0)
    unheld = dataclasses.replace(device, display=of_the_software)
    nothing_removed = with_slab(device, "deep", removal=False)
    nothing_removed = dataclasses.replace(nothing_removed, sharpness=as_far)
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
    """A form is off by its share, by its step or by its number, whatever the numbers beside
    it say, and leaves every picture, map and label to the bit. So are a drift of steps of 0
    that are evened and taken back, seams of long steps of which a volume has none, a grey
    ground whose level is 0, and shares of the vessels of which each is all. A sharpness that spreads no share is off as well: the record then has that share,
    which is 0 at every place.

    Where the device removes nothing, on a display that takes no background and no offset of
    a row, and in a picture without a blur of its own, so are the level at which a background
    is held, the reach of one of which no share is taken, the rule of the offsets, a blur that
    is wider across the rows, and everything that a removal does. Where the device removes
    the projections of its deep slab, takes flow and noise from it and leaves a grey there, so
    are the reach by which that grey goes without a level, that by which the noise does, that
    of a flow of which no share comes back, those of the soft greys of 0 and of a noise that
    rises by nothing, and those of the backgrounds of which such a slab has a share of 0 of
    its own: it loses the two of the display."""
    device = small("angiovue_6mm_hd", smooth_px=0.0)
    display = device.display
    assert display.local_background == (0.0, 0.0) and display.row_offset_removal == 0.0
    assert not any(rule.removal for rule in device.slabs.values())
    of_the_display = {"background_most": 0.1, "background_wide": (0.0, 80.0)}
    of_a_removal = {
        "removal_loss": 0.5,
        "removal_grey": 0.5,
        "removal_noise": (0.05, 0.5),
        "removal_power": 3.0,
        "removal_reach_um": 30.0,
    }
    taken = {"local_background": (0.3, 40.0), "background_wide": (0.2, 90.0)}
    scan = Acquisition(motion=3.0, floaters=1)
    for removal, on, beside, share in (
        (False, device, {**of_a_removal, "smooth_across": 3.0}, 0.5),
        (True, dataclasses.replace(device, **of_a_removal), {}, 0.0),
    ):
        shown = dataclasses.replace(display, **(taken if removal else {}))
        plain = with_slab(dataclasses.replace(on, display=shown), "deep", removal=removal)
        others = {} if removal else of_the_display
        off = dataclasses.replace(
            with_seams(with_drift(plain, 0.0, 3.0, 0.4), 0.0, (30.0, 40.0), 1.0),
            **beside,
            display=dataclasses.replace(shown, **others, row_offset_rule="factor"),
            removal_even=(share, 30.0),
            removal_near=(share, 40.0),
            removal_noise_near=(share, 40.0),
            removal_background=(share, 30.0),
            removal_wide=(share, 80.0),
            foot_grey=(share, 30.0),
            noise_beside_flow=(share, 30.0),
            removal_haze=(share, 30.0),
            veil=dataclasses.replace(GREY_PATCHES, level=share),
            uneven=Uneven((1.0, 3.0), (1.0, 0.5), 60.0, (1.0, 150.0)),
            sharpness=Sharpness(0.0, (0.0, 200.0), (0.0, 25.0), (0.0, 150.0), (14.0, 22.0)),
        )
        found = []
        for of_it in (plain, off):
            made = build_scene(*little_eye(), FLAT, of_it)
            shot = acquire(made, 21, scan)
            found.append(with_labels(made, shot))
        assert not shot.record["share_spread"].any()
        assert found[1].pop("share_spread") and "share_spread" not in found[0]
        assert len(found[0]) > 60 and found[0] == found[1], removal


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
def test_a_scan_with_every_form_is_the_same_in_another_process(name: str) -> None:
    """A scan and its labels with all thirty-six forms on are a function of the arguments: the
    same arrays in this process, a second time, and in a fresh one, the share of the flow that
    the scan spread among them and, where the device removes projections from the deep slab,
    what comes back of a loss. One slab asked for alone is the slab that it is together with
    the others."""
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
    assert "share_spread" in here
    assert ("back_from_removal.deep" in here) == made.preset.slabs["deep"].removal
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
    off = forms_that_are_off()
    assert len(off) == 40 and {name: of_plain["forms"][name] for name in off} == off
    assert {name: of_changed["forms"][name] for name in off} == {
        "clusters": ((0.2, 60.0), (0.1, 90.0)),
        "rows": (0.1, 0.25),
        "thin_power": (0.3, 0.5),
        "strokes_px": ((0.9, 0.3), (0.7, 0.0)),
        "skew": tuple(zone.skew for zone in changed.noise),
        "removal_loss": 0.4,
        "removal_grey": 0.2,
        "removal_near": (0.3, 60.0),
        "removal_noise": (0.04, 0.8),
        "noise_beside_flow": (1.5, 40.0),
        "speckle_below": 1.4,
        "speckle_even": (0.4, 0.3),
        "removal_background": (0.6, 25.0),
        "removal_haze": (0.1, 35.0),
        "foot_grey": (0.15, 45.0),
        "background_most": 0.3,
        "background_from": 0.05,
        "background_wide": (0.2, 90.0),
        "row_offset_over_um": 70.0,
        "gain_rule": "white",
        "gaps": {"looks": 1.6, "power": 1.5, "left": 0.2, "soft": 0.4, "width_px": 0.8},
        "uneven": {
            "capillaries": (0.2, 1.5),
            "venules": (0.5, 1.0),
            "along_um": 60.0,
            "patches": (0.6, 150.0),
        },
        "veil": {
            "level": 0.1,
            "patches_um": 120.0,
            "begins": 0.2,
            "reach_um": 60.0,
            "lumen": 0.1,
            "grain": 0.5,
        },
        "speckle_rule": "beam",
        "drift_um": 2.5,
        "drift_even": 0.8,
        "drift_back": 0.05,
        "seam_rate": 3.0,
        "seam_um": (3.0, 7.0),
        "seam_again": 0.4,
        "row_offset_rule": "factor",
        "shoulder": 0.3,
        "removal_power": 1.6,
        "removal_reach_um": 12.0,
        "removal_noise_near": (0.2, 45.0),
        "removal_even": (0.3, 55.0),
        "removal_wide": (0.15, 70.0),
        "smooth_across": 0.6,
        "speckle_across": 0.4,
        "sharpness": {
            "share": 0.25,
            "slow_rows": (0.1, 200.0),
            "quick_rows": (0.06, 25.0),
            "places": (0.08, 150.0),
            "blur_um": (14.0, 22.0),
        },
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
        "noise",
        "removal_loss",
        "removal_grey",
        "removal_near",
        "removal_noise",
        "removal_background",
        "foot_grey",
        "noise_beside_flow",
        "speckle_below",
        "speckle_even",
        "removal_haze",
        "uneven",
        "veil",
        "speckle_rule",
        "removal_power",
        "removal_reach_um",
        "removal_noise_near",
        "removal_even",
        "removal_wide",
        "smooth_across",
        "speckle_across",
        "sharpness",
    }


@pytest.mark.parametrize(
    ("record", "field", "value", "said"),
    [
        ("display", "background_most", -0.1, "takes a number of 0 or more"),
        ("display", "background_most", math.inf, "finite"),
        ("display", "background_most", "0.5", "takes"),
        ("display", "background_from", -0.1, "takes a number of 0 or more"),
        ("display", "background_from", math.nan, "finite"),
        ("display", "background_from", (0.1, 60.0), "takes"),
        ("display", "background_wide", (-0.1, 60.0), "takes a number of 0 or more"),
        ("display", "background_wide", (0.1, -60.0), "takes a number of 0 or more"),
        ("display", "background_wide", (math.nan, 60.0), "finite"),
        ("display", "background_wide", 0.1, "takes 2 values, two numbers"),
        ("display", "row_offset_over_um", -0.1, "takes a number of 0 or more"),
        ("display", "row_offset_over_um", math.inf, "finite"),
        ("display", "row_offset_over_um", (60.0, 1.0), "takes"),
        ("display", "gain_rule", "black", "'picture', 'white'"),
        ("display", "gain_rule", 1.0, "takes"),
        ("display", "row_offset_rule", "share", "'amount', 'factor'"),
        ("display", "row_offset_rule", None, "takes text"),
        ("display", "shoulder", -0.01, "takes a number from 0 to 100"),
        ("display", "shoulder", 100.5, "takes a number from 0 to 100"),
        ("display", "shoulder", math.nan, "finite"),
        ("display", "shoulder", (0.3, 1.0), "takes"),
        ("noise", "clusters", (-0.1, 60.0), "takes a number of 0 or more"),
        ("noise", "clusters", (0.1, -60.0), "takes a number of 0 or more"),
        ("noise", "clusters", (0.1, 0.0), "takes a sigma above 0"),
        ("noise", "clusters", (1.1, 60.0), "take shares from 0 to 1, and no more than 1"),
        ("noise", "rows", 1.1, "take shares from 0 to 1, and no more than 1"),
        ("noise", "rows", -0.1, "takes a number of 0 or more"),
        ("noise", "rows", math.nan, "finite"),
        ("noise", "clusters", (0.1, math.inf), "finite"),
        ("noise", "clusters", 0.1, "takes 2 values, two numbers"),
        ("noise", "thin_power", -0.1, "takes a number from 0 to 10"),
        ("noise", "thin_power", 10.1, "takes a number from 0 to 10"),
        ("noise", "thin_power", math.nan, "finite"),
        ("noise", "strokes_px", (-0.1, 0.5), "takes a number of 0 or more"),
        ("noise", "strokes_px", (0.5, -0.1), "takes a number of 0 or more"),
        ("noise", "strokes_px", (math.inf, 0.5), "finite"),
        ("noise", "strokes_px", 0.5, "takes 2 values, two numbers"),
        ("noise", "skew", -0.1, "takes a number from 0 to 1"),
        ("noise", "skew", 1.1, "takes a number from 0 to 1"),
        ("noise", "skew", math.nan, "finite"),
        ("motion", "drift_um", -0.1, "takes a number of 0 or more"),
        ("motion", "drift_um", math.inf, "finite"),
        ("motion", "drift_um", True, "takes"),
        ("motion", "drift_even", -0.1, "takes a number from 0 to 256"),
        ("motion", "drift_even", 256.5, "takes a number from 0 to 256"),
        ("motion", "drift_back", -0.01, "takes a number from 0 to 1"),
        ("motion", "drift_back", 1.01, "takes a number from 0 to 1"),
        ("motion", "seam_rate", -0.1, "takes a number of 0 or more"),
        ("motion", "seam_rate", math.inf, "finite"),
        ("motion", "seam_rate", True, "takes"),
        ("motion", "seam_um", (-0.1, 7.0), "takes a number of 0 or more"),
        ("motion", "seam_um", (3.0, -0.1), "takes a number of 0 or more"),
        ("motion", "seam_um", (3.0, math.inf), "finite"),
        ("motion", "seam_um", 3.0, "takes 2 values, two numbers"),
        ("motion", "seam_again", -0.01, "takes a number from 0 to 1"),
        ("motion", "seam_again", 1.01, "takes a number from 0 to 1"),
        ("motion", "seam_again", "often", "takes"),
        ("preset", "gaps", 0.5, "takes"),
        ("preset", "gaps", (1.0, 1.7, 0.1, 0.6, 0.5), "takes"),
        ("gaps", "looks", 0.0, "takes a number above 0"),
        ("gaps", "power", -1.0, "takes a number above 0"),
        ("gaps", "soft", 0.0, "takes a number above 0"),
        ("gaps", "left", 1.01, "takes a number from 0 to 1"),
        ("gaps", "left", -0.01, "takes a number from 0 to 1"),
        ("gaps", "width_px", 256.5, "takes a number from 0 to 256"),
        ("gaps", "width_px", math.nan, "finite"),
        ("preset", "removal_loss", -0.01, "takes a number from 0 to 1"),
        ("preset", "removal_loss", 1.01, "takes a number from 0 to 1"),
        ("preset", "removal_loss", math.nan, "finite"),
        ("preset", "removal_loss", "0.5", "takes"),
        ("preset", "removal_loss", True, "takes"),
        ("preset", "removal_loss", (0.5,), "takes"),
        ("preset", "removal_grey", -0.01, "takes a number from 0 to 1"),
        ("preset", "removal_grey", 1.01, "takes a number from 0 to 1"),
        ("preset", "removal_grey", math.nan, "finite"),
        ("preset", "removal_grey", "0.1", "takes"),
        ("preset", "removal_grey", None, "takes"),
        ("preset", "removal_near", (-0.1, 60.0), "takes a number of 0 or more"),
        ("preset", "removal_near", (0.1, -60.0), "takes a number of 0 or more"),
        ("preset", "removal_near", (0.1, 0.0), "takes a sigma above 0"),
        ("preset", "removal_near", (math.nan, 60.0), "finite"),
        ("preset", "removal_near", 0.1, "takes 2 values, two numbers"),
        ("preset", "removal_noise", (-0.1, 0.5), "takes a number of 0 or more"),
        ("preset", "removal_noise", (0.1, -0.5), "takes a number of 0 or more"),
        ("preset", "removal_noise", (0.1, math.inf), "finite"),
        ("preset", "removal_noise", 0.1, "takes 2 values, two numbers"),
        ("preset", "noise_beside_flow", (-0.1, 60.0), "takes a number of 0 or more"),
        ("preset", "noise_beside_flow", (0.1, -60.0), "takes a number of 0 or more"),
        ("preset", "noise_beside_flow", (0.1, 0.0), "takes a sigma above 0"),
        ("preset", "noise_beside_flow", (0.1, math.inf), "finite"),
        ("preset", "noise_beside_flow", 0.1, "takes 2 values, two numbers"),
        ("preset", "speckle_below", -0.1, "takes a number from 0 to 10"),
        ("preset", "speckle_below", 10.1, "takes a number from 0 to 10"),
        ("preset", "speckle_below", math.nan, "finite"),
        ("preset", "speckle_below", None, "takes"),
        ("preset", "speckle_even", (-0.1, 0.5), "takes a number from 0 to 1"),
        ("preset", "speckle_even", (0.5, 1.1), "takes a number from 0 to 1"),
        ("preset", "speckle_even", (math.nan, 0.5), "finite"),
        ("preset", "speckle_even", 0.5, "takes 2 values, two numbers"),
        ("preset", "removal_haze", (-0.1, 60.0), "takes a number of 0 or more"),
        ("preset", "removal_haze", (0.1, -60.0), "takes a number of 0 or more"),
        ("preset", "removal_haze", (0.1, 0.0), "takes a sigma above 0"),
        ("preset", "removal_haze", (0.1, math.inf), "finite"),
        ("preset", "removal_haze", 0.1, "takes 2 values, two numbers"),
        ("preset", "removal_background", (-0.1, 60.0), "takes a number of 0 or more"),
        ("preset", "removal_background", (0.1, -60.0), "takes a number of 0 or more"),
        ("preset", "removal_background", 0.1, "takes 2 values, two numbers"),
        ("preset", "removal_background", (0.1, 60.0, 2.0), "takes 2 values, two numbers"),
        ("preset", "removal_wide", (-0.1, 60.0), "takes a number of 0 or more"),
        ("preset", "removal_wide", (0.1, -60.0), "takes a number of 0 or more"),
        ("preset", "removal_wide", (0.1, math.nan), "finite"),
        ("preset", "removal_wide", (0.1, 60.0, 2.0), "takes 2 values, two numbers"),
        ("preset", "removal_power", 0.09, "takes a number from 0.1 to 10"),
        ("preset", "removal_power", 10.1, "takes a number from 0.1 to 10"),
        ("preset", "removal_power", math.nan, "finite"),
        ("preset", "removal_power", None, "takes"),
        ("preset", "removal_reach_um", -0.1, "takes a number of 0 or more"),
        ("preset", "removal_reach_um", math.inf, "finite"),
        ("preset", "removal_reach_um", (12.0, 1.0), "takes"),
        ("preset", "removal_noise_near", (-0.1, 60.0), "takes a number of 0 or more"),
        ("preset", "removal_noise_near", (0.1, -60.0), "takes a number of 0 or more"),
        ("preset", "removal_noise_near", (0.1, 0.0), "takes a sigma above 0"),
        ("preset", "removal_noise_near", (math.nan, 60.0), "finite"),
        ("preset", "removal_noise_near", 0.1, "takes 2 values, two numbers"),
        ("preset", "removal_even", (-0.1, 60.0), "takes a number of 0 or more"),
        ("preset", "removal_even", (0.1, -60.0), "takes a number of 0 or more"),
        ("preset", "removal_even", (0.1, 0.0), "takes a sigma above 0"),
        ("preset", "removal_even", (1.1, 60.0), "a share of the lost flow, from 0 to 1"),
        ("preset", "removal_even", (0.1, math.inf), "finite"),
        ("preset", "removal_even", 0.1, "takes 2 values, two numbers"),
        ("preset", "smooth_across", -0.1, "takes a number from 0 to 10"),
        ("preset", "smooth_across", 10.1, "takes a number from 0 to 10"),
        ("preset", "smooth_across", math.nan, "finite"),
        ("preset", "smooth_across", (0.6, 1.0), "takes"),
        ("preset", "speckle_across", -0.1, "takes a number from 0 to 0.9999"),
        ("preset", "speckle_across", 0.99995, "takes a number from 0 to 0.9999"),
        ("preset", "speckle_across", math.nan, "finite"),
        ("preset", "speckle_across", (0.4, 0.4), "takes"),
        ("preset", "speckle_across", "0.4", "takes"),
        ("preset", "foot_grey", (-0.1, 60.0), "takes a number of 0 or more"),
        ("preset", "foot_grey", (0.1, -60.0), "takes a number of 0 or more"),
        ("preset", "foot_grey", (0.1, 0.0), "takes a sigma above 0"),
        ("preset", "foot_grey", (0.1, math.inf), "finite"),
        ("preset", "foot_grey", 0.1, "takes 2 values, two numbers"),
        ("preset", "speckle_rule", "gauss", "'chain', 'beam'"),
        ("preset", "speckle_rule", None, "takes"),
        ("preset", "uneven", 0.5, "takes"),
        ("preset", "uneven", {"along_um": 60.0}, "takes"),
        ("uneven", "capillaries", (-0.1, 1.0), "takes a share from 0 to 1 and a power from"),
        ("uneven", "capillaries", (1.1, 1.0), "takes a share from 0 to 1 and a power from"),
        ("uneven", "capillaries", (0.1, 0.0), "a power from 0.01 to 100"),
        ("uneven", "capillaries", (0.1, 100.5), "a power from 0.01 to 100"),
        ("uneven", "capillaries", (0.1, math.nan), "finite"),
        ("uneven", "capillaries", 0.1, "takes 2 values, two numbers"),
        ("uneven", "venules", (1.1, 1.0), "takes a share from 0 to 1 and a power from"),
        ("uneven", "venules", (0.1, 0.0), "a power from 0.01 to 100"),
        ("uneven", "venules", (math.inf, 1.0), "finite"),
        ("uneven", "patches", (-0.1, 150.0), "takes a share from 0 to 1 and a length from"),
        ("uneven", "patches", (0.6, 9.5), "a length from 10 to 100,000 um"),
        ("uneven", "patches", (0.6, 100_001.0), "a length from 10 to 100,000 um"),
        ("uneven", "patches", (0.6, 150.0, 1.0), "takes 2 values, two numbers"),
        ("uneven", "along_um", -1.0, "takes a number from 0 to 2000"),
        ("uneven", "along_um", 2000.5, "takes a number from 0 to 2000"),
        ("uneven", "along_um", math.inf, "finite"),
        ("preset", "veil", 0.1, "takes"),
        ("veil", "level", -0.01, "takes a number from 0 to 1"),
        ("veil", "level", 1.01, "takes a number from 0 to 1"),
        ("veil", "level", math.nan, "finite"),
        ("veil", "level", "0.1", "takes"),
        ("veil", "patches_um", 9.5, "takes a number from 10 to 100000"),
        ("veil", "patches_um", 100_001.0, "takes a number from 10 to 100000"),
        ("veil", "begins", -0.01, "takes a number from 0 to 0.99"),
        ("veil", "begins", 1.0, "takes a number from 0 to 0.99"),
        ("veil", "reach_um", -1.0, "takes a number from 0 to 2000"),
        ("veil", "reach_um", 2000.5, "takes a number from 0 to 2000"),
        ("veil", "lumen", 0.0, "takes a number from 0.001 to 1"),
        ("veil", "lumen", 1.01, "takes a number from 0.001 to 1"),
        ("veil", "grain", -0.1, "takes a number from 0 to 10"),
        ("veil", "grain", 10.1, "takes a number from 0 to 10"),
        ("preset", "sharpness", 0.25, "takes a Sharpness"),
        ("preset", "sharpness", {"share": 0.25}, "takes a Sharpness"),
        ("sharpness", "share", -0.01, "takes a number from 0 to 1"),
        ("sharpness", "share", 1.01, "takes a number from 0 to 1"),
        ("sharpness", "share", math.nan, "finite"),
        ("sharpness", "slow_rows", (-0.1, 200.0), "a standard deviation from 0 to 1 and a"),
        ("sharpness", "slow_rows", (1.1, 200.0), "a standard deviation from 0 to 1 and a"),
        ("sharpness", "slow_rows", (0.1, 0.5), "a length from 1 to 100,000 um"),
        ("sharpness", "slow_rows", (0.1, 100_001.0), "a length from 1 to 100,000 um"),
        ("sharpness", "slow_rows", (math.nan, 200.0), "finite"),
        ("sharpness", "slow_rows", 0.1, "takes 2 values, two numbers"),
        ("sharpness", "quick_rows", (1.1, 25.0), "a standard deviation from 0 to 1 and a"),
        ("sharpness", "quick_rows", (0.06, 0.5), "a length from 1 to 100,000 um"),
        ("sharpness", "quick_rows", (0.06, math.inf), "finite"),
        ("sharpness", "places", (-0.1, 150.0), "a standard deviation from 0 to 1 and a"),
        ("sharpness", "places", (0.08, 100_001.0), "a length from 1 to 100,000 um"),
        ("sharpness", "places", (0.08, 150.0, 1.0), "takes 2 values, two numbers"),
        ("sharpness", "blur_um", (-0.1, 22.0), "takes a number of 0 or more"),
        ("sharpness", "blur_um", (14.0, -0.1), "takes a number of 0 or more"),
        ("sharpness", "blur_um", (14.0, math.inf), "finite"),
        ("sharpness", "blur_um", 14.0, "takes 2 values, two numbers"),
    ],
)
def test_a_number_that_a_form_cannot_have_is_refused_by_its_name(
    record: str, field: str, value: Any, said: str
) -> None:
    """Where a record is made, before anything is computed with it: a share outside its
    range, a length or a level below 0 and one that would take memory without bound, and
    what is no number or no record."""
    device = PRESETS["plex_3mm"]
    records: dict[str, Any] = {
        "preset": device,
        "display": device.display,
        "gaps": MANY_GAPS,
        "uneven": MANY_SHARES,
        "veil": GREY_PATCHES,
        "sharpness": A_SHARPNESS,
        "motion": device.motion,
        "noise": device.noise[0],
    }
    with pytest.raises(ValueError) as refused:
        dataclasses.replace(records[record], **{field: value})
    message = str(refused.value)
    assert repr(field) in message and said in message, message


# The least and the greatest value that a record takes for every number of a form, for either
# one of a pair. The least number above 0 is that of what has to be above it, and the
# greatest number that there is that of what has no greatest value of its own.
OF_A_SHARE, NOT_BELOW_0 = (0.0, 1.0), (0.0, sys.float_info.max)
ABOVE_0 = (math.ulp(0.0), sys.float_info.max)
A_LENGTH = (1.0, 100_000.0)
BOUNDS: dict[str, dict[str, tuple[tuple[float, float], ...]]] = {
    "preset": {
        "removal_loss": (OF_A_SHARE,),
        "removal_power": ((0.1, 10.0),),
        "removal_reach_um": (NOT_BELOW_0,),
        "removal_even": (OF_A_SHARE, ABOVE_0),
        "removal_grey": (OF_A_SHARE,),
        "removal_near": (NOT_BELOW_0, ABOVE_0),
        "removal_noise": (NOT_BELOW_0, NOT_BELOW_0),
        "removal_noise_near": (NOT_BELOW_0, ABOVE_0),
        "noise_beside_flow": (NOT_BELOW_0, ABOVE_0),
        "removal_background": (NOT_BELOW_0, NOT_BELOW_0),
        "removal_wide": (NOT_BELOW_0, NOT_BELOW_0),
        "removal_haze": (NOT_BELOW_0, ABOVE_0),
        "foot_grey": (NOT_BELOW_0, ABOVE_0),
        "speckle_below": ((0.0, 10.0),),
        "speckle_even": (OF_A_SHARE, OF_A_SHARE),
        "smooth_across": ((0.0, 10.0),),
        "speckle_across": ((0.0, 0.9999),),
    },
    "display": {
        "background_most": (NOT_BELOW_0,),
        "background_from": (NOT_BELOW_0,),
        "background_wide": (NOT_BELOW_0, NOT_BELOW_0),
        "row_offset_over_um": (NOT_BELOW_0,),
        "shoulder": ((0.0, 100.0),),
    },
    "motion": {
        "drift_um": (NOT_BELOW_0,),
        "drift_even": ((0.0, 256.0),),
        "drift_back": (OF_A_SHARE,),
        "seam_rate": (NOT_BELOW_0,),
        "seam_um": (NOT_BELOW_0, NOT_BELOW_0),
        "seam_again": (OF_A_SHARE,),
    },
    "noise": {
        "clusters": (OF_A_SHARE, NOT_BELOW_0),
        "rows": (OF_A_SHARE,),
        "thin_power": ((0.0, 10.0),),
        "strokes_px": (NOT_BELOW_0, NOT_BELOW_0),
        "skew": (OF_A_SHARE,),
    },
    "gaps": {
        "looks": (ABOVE_0,),
        "power": (ABOVE_0,),
        "left": (OF_A_SHARE,),
        "soft": (ABOVE_0,),
        "width_px": ((0.0, 256.0),),
    },
    "uneven": {
        "capillaries": (OF_A_SHARE, (0.01, 100.0)),
        "venules": (OF_A_SHARE, (0.01, 100.0)),
        "along_um": ((0.0, 2000.0),),
        "patches": (OF_A_SHARE, (10.0, 100_000.0)),
    },
    "veil": {
        "level": (OF_A_SHARE,),
        "patches_um": ((10.0, 100_000.0),),
        "begins": ((0.0, 0.99),),
        "reach_um": ((0.0, 2000.0),),
        "lumen": ((0.001, 1.0),),
        "grain": ((0.0, 10.0),),
    },
    "sharpness": {
        "share": (OF_A_SHARE,),
        "slow_rows": (OF_A_SHARE, A_LENGTH),
        "quick_rows": (OF_A_SHARE, A_LENGTH),
        "places": (OF_A_SHARE, A_LENGTH),
        "blur_um": (NOT_BELOW_0, NOT_BELOW_0),
    },
}


def test_every_number_of_a_form_is_taken_up_to_its_bounds_and_refused_beyond_them() -> None:
    """In a preset that has every form on each number of one, and either one of a pair, may be
    its least and its greatest value and is then held as it was given; the next number below
    the one and the next above the other are refused by the name of the field. What has to be
    above 0, as a sigma beside a level, takes the least number above it, and what has no
    greatest value takes every number that is finite. No number of a form is left out."""
    device = with_every_form(PRESETS["plex_3mm"])
    # the shares of a zone in clusters and in rows are no more than 1 together
    zone = dataclasses.replace(device.noise[0], clusters=(0.0, 60.0), rows=0.0)
    records = {
        "preset": device,
        "display": device.display,
        "motion": device.motion,
        "noise": zone,
    }
    for name in presets.OFF_BY_DEFAULT:
        form = presets.FORMS[name]
        if form.default is None:
            records[name] = getattr(device, name)
            fields = [field.name for field in dataclasses.fields(records[name])]
            assert list(BOUNDS[name]) == fields
        elif not isinstance(form.default, str):
            holder = form.place.split(".")[0] if "." in form.place else "preset"
            assert name in BOUNDS[holder]

    def held(record: Any, field: str, number: int, value: float) -> float:
        """What a record holds that is given another value for one number of a field."""
        now = getattr(record, field)
        if not isinstance(now, tuple):
            return getattr(dataclasses.replace(record, **{field: value}), field)
        pair = tuple(value if place == number else one for place, one in enumerate(now))
        return getattr(dataclasses.replace(record, **{field: pair}), field)[number]

    assert set(records) == set(BOUNDS)
    for name, of_fields in BOUNDS.items():
        for field, of_numbers in of_fields.items():
            for number, (least, most) in enumerate(of_numbers):
                for bound, towards in ((least, -math.inf), (most, math.inf)):
                    where = (name, field, number, bound)
                    assert held(records[name], field, number, bound) == bound, where
                    beyond = math.nextafter(bound, towards)
                    with pytest.raises(ValueError, match=repr(field)):
                        held(records[name], field, number, beyond)


def test_the_clusters_and_the_rows_of_a_zone_share_one_variance() -> None:
    """Each of the two shares may be as large as the other leaves room for, and no larger:
    with more than 1 together the noise would have another law than the zone says."""
    zone = PRESETS["plex_3mm"].noise[0]
    for share, rows in ((0.6, 0.4), (0.07, 0.93), (0.0, 1.0)):
        whole = dataclasses.replace(zone, clusters=(share, 60.0), rows=rows)
        assert whole.clusters[0] + whole.rows == 1.0
    for share, rows in ((0.6, 0.5), (0.01, 1.0), (0.9, 0.11)):
        with pytest.raises(
            ValueError, match="'clusters' and 'rows' .* no more than 1 together"
        ):
            dataclasses.replace(zone, clusters=(share, 60.0), rows=rows)


def test_the_ends_of_the_ranges_are_taken_and_computed_with() -> None:
    """The least and the greatest value of every form gives a scan and its labels: gaps
    that leave nothing with a hard edge and no width, gaps whose numbers are so small that
    the power of the looks of blood and the field over the edge are no numbers, and gaps
    that leave everything, wide backgrounds of the picture itself and of a mean over 256
    pixels, drifts with steps as long as an A-scan may be displaced, each its own or
    evened over 256 B-scans, and with steps whose sum is taken back whole, seams before every
    B-scan with steps as long as that, curves that bend by next to nothing and at once, a
    loss by the least and by the greatest power of what lies above, by its mean over next to
    nothing and over 256 A-scans, all of which comes back, a noise that goes with the flow
    over 256, a blur along the rows alone and one that is ten times as wide across them, and
    a speckle that is alike by next to nothing from one B-scan to the next, or as much as it
    may be. A sharpness
    with a share of 1 spreads 0.8 of the flow everywhere, and one that changes from place to
    place by as much as it may takes every share from none to these 0.8.
    A loss of all the flow of a slab leaves nothing there, where the vessels above show the
    plateau of a wide one, but its noise and what the removal leaves of their tail. A grey of
    one V is those vessels as they stand in their own picture. And a soft grey about the feet
    of venules whose sigma is next to nothing stands at the feet alone, and one whose sigma is
    beyond every length is one grey for each foot, everywhere."""
    least, most = math.ulp(0.0), sys.float_info.max
    made = small("angiovue_6mm_hd")
    removing = dataclasses.replace(losing(made, 1.0), removal_noise=(0.04, 0.8))
    ends: list[tuple[dict[str, Any], dict[str, Any], tuple[float, ...], tuple]] = [
        (
            {
                "gaps": Gaps(looks=1e-3, power=0.1, left=0.0, soft=1e-6, width_px=0.0),
                "speckle_across": least,
                "sharpness": Sharpness(1.0, *[(0.0, 1.0)] * 3, blur_um=(0.0, 0.0)),
                "smooth_across": 0.0,
                "removal_power": 0.1,
                "removal_reach_um": 1e-300,
                "removal_even": (1.0, 1e-300),
                "removal_noise_near": (1e-300, 60.0),
                "removal_wide": (0.5, 0.0),
            },
            {"background_wide": (0.5, 0.0), "shoulder": least},
            (60.0, 0.0, 0.0),
            (100.0, (0.0, 60.0), 1.0),
        ),
        (
            {
                "gaps": Gaps(looks=1e-300, power=12.0, left=0.0, soft=1e-310, width_px=0.0),
                "speckle_across": 0.9999,
                "sharpness": Sharpness(0.0, *[(1.0, 2560.0)] * 3, blur_um=(2560.0, 2560.0)),
                "smooth_across": 10.0,
                "removal_power": 10.0,
                "removal_reach_um": 2560.0,
                "removal_even": (1.0, 2560.0),
                "removal_noise_near": (1e300, 2560.0),
                "removal_wide": (0.5, 2560.0),
            },
            {"background_wide": (1.0, 2560.0), "shoulder": 100.0},
            (60.0, 256.0, 0.0),
            (100.0, (60.0, 60.0), 0.0),
        ),
        (
            {
                "gaps": Gaps(looks=1e6, power=12.0, left=1.0, soft=1e6, width_px=256.0),
                "speckle_across": 1e-12,
                "sharpness": Sharpness(0.0, *[(1.0, 1.0)] * 3, blur_um=(least, least)),
                "smooth_across": least,
            },
            {
                "background_wide": (0.0, 2560.0),
                "row_offset_rule": "factor",
                "row_offset_removal": 1.0,
            },
            (4.0, 0.0, 1.0),
            (100.0, (60.0, 60.0), 1.0),
        ),
    ]
    spread = []
    for changes, of_the_display, drift, seams in ends:
        display = dataclasses.replace(made.display, **of_the_display)
        device = dataclasses.replace(removing, display=display, **changes)
        device = with_seams(with_drift(device, *drift), *seams)
        scene = build_scene(*little_eye(), FLAT, device)
        shot = acquire(scene, 3, Acquisition())
        found = labels(scene, shot, policies=False)
        for flow in shot.linear.values():
            assert np.isfinite(flow).all() and flow.min() >= 0.0
        assert found["lumen_superficial"].any()
        spread.append(shot.record["share_spread"])
    assert (spread[0] == np.float32(0.8)).all()
    assert spread[2].min() == 0.0 and spread[2].max() == np.float32(0.8)
    # gaps that leave everything leave the scan as it is
    kept = Gaps(looks=2.0, power=1.0, left=1.0, soft=0.5, width_px=1.0)
    plain, alike = (
        digests(
            acquire(
                build_scene(*little_eye(), FLAT, dataclasses.replace(made, **one)), 3, CORE
            )
        )
        for one in ({}, {"gaps": kept})
    )
    assert alike == plain
    # a loss of everything, and the same slab without a flow of its own
    device = losing(small("plex_3mm", smooth_px=0.0), 1.0)
    bare = with_slab(device, "deep", gain=0.0)
    scene, without = (build_scene(*little_eye(), FLAT, one) for one in (device, bare))
    shot, no_flow = (acquire(one, 3, Acquisition(motion=0.0)) for one in (scene, without))
    everything = shot.record["lost_to_removal"]["deep"] == 1.0
    assert everything.sum() > 100
    assert np.array_equal(shot.linear["deep"][everything], no_flow.linear["deep"][everything])
    assert np.isfinite(shot.linear["deep"]).all() and shot.linear["deep"].min() >= 0.0
    assert labels(scene, shot, policies=False)["visible_deep"].any()
    # a grey of one V, which is held at nothing
    scene = build_scene(*little_eye(), FLAT, greying(device, 1.0))
    shot = acquire(scene, 3, Acquisition(motion=0.0))
    grey, lost = (shot.record[of]["deep"] for of in ("grey_of_removal", "lost_to_removal"))
    assert np.array_equal(np.minimum(grey, 1.0), lost) and grey.max() > 1.1
    assert np.isfinite(shot.linear["deep"]).all() and shot.linear["deep"].min() >= 0.0
    assert labels(scene, shot, policies=False)["lumen_deep"].any()
    # the least and the greatest sigma of a soft grey: a foot at the middle of an A-scan
    eye = with_risers(little_eye(), [((0.205, 0.105), (160.0, 60.0), VEIN)] * 2)
    for sigma_um, everywhere in ((1e-300, 0.0), (1e300, 2.0)):
        scene = build_scene(*eye, FLAT, with_feet(small("plex_3mm"), 1.0, sigma_um))
        about = grey_at_feet(scene, "deep")
        assert about[39, 70] == 2.0
        about[39, 70] = everywhere
        assert (about == everywhere).all()
        assert np.isfinite(acquire(scene, 3, CORE, ["deep"]).images["deep"]).all()


def variations() -> list[Preset]:
    """Presets that differ from plex_3mm in one number of one form each, or in a record of a
    form and in one number of that."""
    device = PRESETS["plex_3mm"]
    gaps = Gaps(looks=1.0, power=1.7, left=0.1, soft=0.6, width_px=0.5)
    return [
        *(dataclasses.replace(device, removal_loss=loss) for loss in (0.3, 1.0)),
        *(dataclasses.replace(device, removal_grey=grey) for grey in (0.3, 1.0)),
        dataclasses.replace(device, removal_near=(0.1, 60.0)),
        dataclasses.replace(device, removal_near=(0.0, 60.0)),
        dataclasses.replace(device, removal_noise=(0.1, 0.0)),
        dataclasses.replace(device, removal_noise=(0.0, 0.1)),
        dataclasses.replace(device, removal_background=(0.1, 60.0)),
        dataclasses.replace(device, removal_background=(0.0, 60.0)),
        dataclasses.replace(device, foot_grey=(0.1, 60.0)),
        dataclasses.replace(device, foot_grey=(0.0, 60.0)),
        dataclasses.replace(device, noise_beside_flow=(0.1, 60.0)),
        dataclasses.replace(device, noise_beside_flow=(0.0, 60.0)),
        *(dataclasses.replace(device, speckle_below=times) for times in (0.5, 1.5)),
        dataclasses.replace(device, speckle_even=(0.5, 0.2)),
        dataclasses.replace(device, speckle_even=(0.0, 0.2)),
        dataclasses.replace(device, removal_haze=(0.1, 60.0)),
        dataclasses.replace(device, removal_haze=(0.0, 60.0)),
        *(dataclasses.replace(device, removal_power=power) for power in (0.5, 2.0)),
        dataclasses.replace(device, removal_reach_um=12.0),
        *(
            dataclasses.replace(device, **{name: (share, 60.0)})
            for name in ("removal_noise_near", "removal_even", "removal_wide")
            for share in (0.1, 0.0)
        ),
        *(dataclasses.replace(device, smooth_across=times) for times in (0.0, 0.5)),
        *(dataclasses.replace(device, speckle_across=alike) for alike in (0.3, 0.6)),
        *(
            dataclasses.replace(device, display=dataclasses.replace(device.display, **one))
            for one in (
                {"background_most": 0.5},
                {"background_from": 0.1},
                {"background_wide": (0.1, 60.0)},
                {"background_wide": (0.0, 60.0)},
                {"row_offset_over_um": 60.0},
                {"row_offset_rule": "factor"},
                {"shoulder": 0.3},
                {"gain_rule": "white"},
            )
        ),
        dataclasses.replace(device, gaps=gaps),
        *(
            dataclasses.replace(device, gaps=dataclasses.replace(gaps, **{field.name: 0.7}))
            for field in dataclasses.fields(Gaps)
        ),
        dataclasses.replace(device, uneven=MANY_SHARES),
        *(
            dataclasses.replace(device, uneven=dataclasses.replace(MANY_SHARES, **one))
            for one in (
                {"capillaries": (0.3, 1.5)},
                {"capillaries": (0.2, 1.6)},
                {"venules": (0.6, 1.0)},
                {"venules": (0.5, 1.1)},
                {"along_um": 0.0},
                {"patches": (0.7, 150.0)},
                {"patches": (0.6, 160.0)},
            )
        ),
        dataclasses.replace(device, veil=GREY_PATCHES),
        *(
            dataclasses.replace(
                device, veil=dataclasses.replace(GREY_PATCHES, **{field.name: 0.7})
            )
            for field in dataclasses.fields(Veil)
            if field.name != "patches_um"
        ),
        dataclasses.replace(device, veil=dataclasses.replace(GREY_PATCHES, patches_um=70.0)),
        dataclasses.replace(device, sharpness=A_SHARPNESS),
        *(
            dataclasses.replace(device, sharpness=dataclasses.replace(A_SHARPNESS, **one))
            for one in (
                {"share": 0.7},
                {"slow_rows": (0.2, 200.0)},
                {"slow_rows": (0.1, 210.0)},
                {"quick_rows": (0.07, 25.0)},
                {"quick_rows": (0.06, 26.0)},
                {"places": (0.09, 150.0)},
                {"places": (0.08, 160.0)},
                {"blur_um": (15.0, 22.0)},
                {"blur_um": (14.0, 23.0)},
            )
        ),
        dataclasses.replace(device, speckle_rule="beam"),
        with_drift(device, 1.0),
        with_drift(device, 0.0, 1.0),
        with_drift(device, 0.0, 0.0, 1.0),
        with_seams(device, 1.0, (5.0, 0.0)),
        with_seams(device, 0.0, (5.0, 0.0)),
        with_seams(device, 0.0, (0.0, 5.0)),
        with_seams(device, 0.0, (0.0, 0.0), 1.0),
        *(
            dataclasses.replace(
                device, noise=(dataclasses.replace(device.noise[0], **one), device.noise[1])
            )
            for one in (
                {"clusters": (0.1, 60.0)},
                {"clusters": (0.0, 60.0)},
                {"thin_power": 0.2},
                {"strokes_px": (0.5, 0.0)},
                {"strokes_px": (0.0, 0.5)},
                {"skew": 0.2},
            )
        ),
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
        with_seams(with_drift(plain, 0, 0, 0), 0, (0, 0), 0),
        gaps=None,
        speckle_across=0,
        sharpness=None,
        smooth_across=1,
        removal_power=1,
        removal_reach_um=0,
        removal_even=(0, 0),
        removal_noise_near=(0, 0),
        removal_wide=(0, 0),
        removal_loss=0,
        removal_grey=0,
        removal_near=(0, 0),
        removal_noise=(0, 0),
        removal_background=(0, 0),
        foot_grey=(0, 0),
        noise_beside_flow=(0, 0),
        speckle_below=1,
        speckle_even=(0, 0),
        removal_haze=(0, 0),
        uneven=None,
        veil=None,
        speckle_rule="chain",
        display=dataclasses.replace(
            plain.display,
            background_most=0.0,
            background_from=0,
            background_wide=(0, 0),
            row_offset_over_um=0,
            row_offset_rule="amount",
            shoulder=0,
            gain_rule="picture",
        ),
        noise=tuple(
            dataclasses.replace(
                zone, clusters=(0, 0), rows=0, thin_power=0, strokes_px=(0, 0), skew=0
            )
            for zone in plain.noise
        ),
    )
    assert spelt_out == plain and presets.digest(spelt_out) == presets.digest(plain)
    # nothing of a form is in the text of a preset that has none on
    fields = presets._digested(plain)
    assert not {"gaps", "foot_grey", "noise_beside_flow", "speckle_below"} & set(fields)
    assert not {"uneven", "veil", "speckle_rule", "speckle_even"} & set(fields)
    assert not {"speckle_across", "sharpness", "smooth_across"} & set(fields)
    of_the_removal = {name for name in fields if name.startswith("removal_")}
    assert of_the_removal == {"removal_residue"}
    of_the_display = {"background_most", "background_from", "background_wide"}
    assert not {*of_the_display, "row_offset_over_um", "gain_rule"} & set(fields["display"])
    assert not {"row_offset_rule", "shoulder"} & set(fields["display"])
    assert not {"drift_um", "drift_even", "drift_back"} & set(fields["motion"])
    assert not {"seam_rate", "seam_um", "seam_again"} & set(fields["motion"])
    of_zones = {name for zone in fields["noise"] for name in zone}
    assert not {"clusters", "rows", "thin_power", "strokes_px", "skew"} & of_zones


def test_the_unit_of_a_picture_follows_no_form() -> None:
    """The unit V is what a wide vessel shows on average under free flow in the slab from
    the inner surface: no gap reaches a wide vessel, nothing is
    removed from that slab, and no other form enters it. So it is that of a vessel that lies
    sharp in the picture, whatever the sharpness spreads of one."""
    for name in ("plex_3mm", "angiovue_6mm_hd"):
        device = small(name)
        assert presets.plateau_gain(with_every_form(device)) == presets.plateau_gain(device)


def test_one_table_says_of_every_form_where_it_is_and_with_which_value_it_is_off() -> None:
    """``FORMS`` lists the forms of a preset once. Every place of the table is one of a
    preset, with the name of the form at its end; and a form that is off by default has
    in the table the default of its field. A field of a record with a default is such a
    form, but for the scale of a noise zone that grows with the tissue, which every
    preset holds: a new field with a default is a decision that is made in the table.
    ``forms_of`` reads a preset by the places, one value for each of the two zones of the
    noise, and a digest leaves out what stands at its default."""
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
    assert len(table) == len(presets.FORMS) == 47 and set(table) <= set(fields)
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
    assert set(presets.OFF_BY_DEFAULT) == set(forms_that_are_off())
    assert all(
        field.default is dataclasses.MISSING
        for record in (Gaps, Uneven, Veil, Sharpness)
        for field in dataclasses.fields(record)
    )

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
    assert read["clusters"] == ((0.2, 60.0), (0.1, 90.0))
    assert read["rows"] == (0.1, 0.25) and read["thin_power"] == (0.3, 0.5)
    assert read["strokes_px"] == ((0.9, 0.3), (0.7, 0.0)) and read["skew"] == (0.4, 0.6)
    for name in ("drift_um", "drift_even", "drift_back"):
        assert read[name] == getattr(device.motion, name)
    assert read["seam_rate"] == device.motion.seam_rate == 3.0
    assert read["seam_um"] == device.motion.seam_um == (3.0, 7.0)
    assert read["seam_again"] == device.motion.seam_again == 0.4
    for name in ("background_most", "background_from", "background_wide"):
        assert read[name] == getattr(device.display, name)
    assert read["row_offset_over_um"] == device.display.row_offset_over_um
    assert read["row_offset_rule"] == device.display.row_offset_rule == "factor"
    assert read["shoulder"] == device.display.shoulder == 0.3
    assert read["gain_rule"] == device.display.gain_rule == "white"
    for name in ("look_law", "speckle_pairs", "looks_rule", "speckle_depth_um", "looks_max"):
        assert read[name] == getattr(device, name)
    assert read["tail_by_calibre_um"] == device.tail_by_calibre_um
    for name in ("removal_loss", "removal_grey"):
        assert read[name] == getattr(device, name) > 0
    assert read["removal_near"] == device.removal_near != (0.0, 0.0)
    assert read["removal_noise"] == device.removal_noise != (0.0, 0.0)
    assert read["removal_background"] == device.removal_background != (0.0, 0.0)
    assert read["removal_power"] == device.removal_power == 1.6
    assert read["removal_reach_um"] == device.removal_reach_um == 12.0
    for name in ("removal_noise_near", "removal_even", "removal_wide"):
        assert read[name] == getattr(device, name) != (0.0, 0.0)
    assert read["smooth_across"] == device.smooth_across == 0.6
    assert read["speckle_across"] == device.speckle_across == 0.4
    assert read["noise_beside_flow"] == device.noise_beside_flow != (0.0, 0.0)
    assert read["speckle_below"] == device.speckle_below != 1.0
    assert read["speckle_even"] == device.speckle_even != (0.0, 0.0)
    assert read["removal_haze"] == device.removal_haze != (0.0, 0.0)
    assert read["foot_grey"] == device.foot_grey != (0.0, 0.0)
    assert read["uneven"] == dataclasses.asdict(device.uneven)
    assert read["veil"] == dataclasses.asdict(device.veil)
    assert read["sharpness"] == dataclasses.asdict(device.sharpness)
    assert read["speckle_rule"] == device.speckle_rule == "beam"
    of_none = presets.forms_of(PRESETS["plex_3mm"])
    assert of_none["gaps"] is of_none["uneven"] is of_none["veil"] is None
    assert of_none["sharpness"] is None and of_none["speckle_across"] == 0.0
    # the words of a form go on after its name, in every document that lists the forms
    for name, form in presets.FORMS.items():
        assert re.match(r"(is|says|gives|lets) ", form.words), name
        assert not form.words.endswith("."), name
