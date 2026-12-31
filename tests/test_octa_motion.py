"""Motion in a scan of the OCTA instrument: the plan of a volume, the strips of the merged
picture, the shift of every A-scan, the reach of a displacement and the bright lines.

All of it is arrays, and one test alone makes pictures: of a line that breaks at a seam.
The tests hold the plan in four ways. The rule by which a plan is drawn is written out
here a second time (``plan_by_the_rule``, ``strips_by_the_rule``), from generators that
the test seeds itself, and the module has to give that plan. Every generator that the
module makes is watched: which stream and key it has, and how many numbers each call
takes. With planted numbers in place of a generator every part of an event, of a raise,
of a blink, of a strip and of a seam is held against the value that the rule gives by
hand, at the ends of its range as well. And the plan of one seed is held as it is
(``THE_PLAN_OF_THE_SEED``): a change that is not meant to alter the scans of the seeds
must leave it.

What a seed means is held over many seeds: the events of a scan with less motion are
the first events of the same scan with more, on the same B-scans, with steps that are
smaller by the ratio; the B-scans that are raised with less motion are raised with
more, by as much; a blink moves no event and the strips of one axis move none of the
other. The drift of the eye and its seams are held on presets that the tests give them:
the walk of either is written out B-scan by B-scan, that of a drift with a Gaussian of the
tests' own; the events, the raises and the blinks of a seed are the same with them and
without, and its drift is the same with seams and without. What a seam does to a scan is
held as well: the picture and the label of a line that runs across the B-scans break
where the walk of the seams breaks it.

A displacement has one convention, and the tests read a map of the fine grid by it
themselves (``read_through``): an A-scan that is displaced by (dx, dy), in um in the
frame of the eye, reads the place of the eye that lies dx to the right of its own and
dy above it. The reach of a displacement takes the end of the beam from the step that
lays the beam: the tests ask that step as well, with a lumen of their own, and compute
no end by a formula.

The rates and the holds of four presets and the reach out of focus of the six with the
beam of a device stand here a second time; the rates and the holds of the three presets
that carry a notice of their own are those of the table beside the tests of that notice,
and what a planted number gives on one of them is worked out from the numbers of that
preset.
"""

import ast
import dataclasses
import hashlib
import inspect
import json
import math
import os
import random
import re
import subprocess
import sys
import time
import tracemalloc
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from octa_helpers import (
    FLAT,
    PATTERN,
    network,
    vessel,
    walk_of_a_drift,
    walk_of_the_seams,
    with_drift,
    with_seams,
)
from octa_presets_noncommercial import NUMBERS as UNDER_NOTICE
from scipy import ndimage
from scipy.special import gammaincinv

from vivarium_eye_vessels.octa import acquire, motion
from vivarium_eye_vessels.octa.labels import labels
from vivarium_eye_vessels.octa.motion import (
    Plan,
    plan,
    reach_px,
    rise,
    shifts,
    strips,
    strips_drawn,
    texture,
)
from vivarium_eye_vessels.octa.presets import PRESETS, Preset, preset
from vivarium_eye_vessels.octa.randomise import QUIET, STREAMS, checked_seed, parameters
from vivarium_eye_vessels.octa.scene import Cell, Grid, build_scene

NAMES = list(PRESETS)
A3 = PRESETS["angiovue_3mm"]
A6 = PRESETS["angiovue_6mm_hd"]
T3 = PRESETS["triton_3mm"]
T6 = PRESETS["triton_6mm"]
P3 = PRESETS["plex_3mm"]
P6 = PRESETS["plex_6mm"]

# A preset without lines and raises, here without events as well: nothing displaces a B-scan
# but what a test gives it.
CALM = dataclasses.replace(P3, motion=dataclasses.replace(P3.motion, event_rate=0.0))

# The streams of random numbers that a plan, the strips and the texture are drawn from.
STREAM_NUMBERS = {"plan": 7001, "strips": 7002, "texture": 7006}
# The mean number of events in a volume of the nominal scan, and of strips of its merged
# picture along the rows and along the columns: of five presets here, and of the three
# that carry a notice of their own as the table beside the tests of the notice has them.
EVENT_RATE = {
    "angiovue_6mm_hd": 0.45,
    "plex_3mm": 0.95,
    "plex_6mm": 0.9,
    "plex_3mm_matched": 0.95,
    "plex_3mm_export": 0.95,
    **{name: held["motion.event_rate"] for name, held in UNDER_NOTICE.items()},
}
STRIP_RATE = {
    "angiovue_6mm_hd": (0.11, 0.20),
    "plex_3mm": (0.0, 0.0),
    "plex_6mm": (0.0, 0.0),
    "plex_3mm_matched": (0.0, 0.0),
    "plex_3mm_export": (0.0, 0.0),
    **{name: held["motion.strip_rate"] for name, held in UNDER_NOTICE.items()},
}
# For how many B-scans an event or a strip is held, from the least to the greatest.
HOLD_LINES = {
    "angiovue_6mm_hd": (2, 11),
    "plex_3mm": (2, 11),
    "plex_6mm": (2, 11),
    "plex_3mm_matched": (2, 11),
    "plex_3mm_export": (2, 11),
    **{name: held["motion.hold_lines"] for name, held in UNDER_NOTICE.items()},
}
# How far an A-scan may be displaced along an axis, in fine pixels: in a scan in focus,
# and in the scan that is furthest out of focus among those that are drawn, by 20 um. Of
# the six presets whose beam is that of a device, 8.6 um wide.
REACH_IN_FOCUS = 24
REACH_OUT_OF_FOCUS = {
    "angiovue_3mm": 17,
    "angiovue_6mm_hd": 21,
    "triton_3mm": 16,
    "triton_6mm": 23,
    "plex_3mm": 17,
    "plex_6mm": 19,
}
STRONGEST_DEFOCUS_UM = 20.0
# Four fine pixels to an A-scan, and eight A-scans of the fine grid beyond the field.
FINE_PER_A_SCAN = 4
BESIDE_THE_FIELD = 32
# The texture of a bright line: its coefficient of variation from A-scan to A-scan.
TEXTURE_CV = 0.35
# The greatest uniform number that a generator gives.
GREATEST = 1.0 - 2.0**-53
SEEDS = 200

# The plan of volume 0 of the seed 70 with triton_6mm at the nominal motion and with two
# blinks, the strips of the seed 238 with angiovue_3mm, and the texture of six A-scans
# of the second volume of the seed 7. Of an event: its B-scan, the kind of its line, the
# strength, the gain, the width, the step in um and the hold; of a strip: its axis, its
# line, its step and its hold. They change when the order of the draws, the number of a
# stream, a key or a rule changes: then the scan of every seed is another scan, and
# whoever means that writes the new numbers here.
THE_PLAN_OF_THE_SEED: dict[str, Any] = {
    "events": [
        (
            272,
            "dark",
            0.0,
            0.8274826025646975,
            1,
            (-9.684490900344986, -11.57841794880478),
            4,
        ),
        (6, "bright", 0.6609983727515313, 1.0, 1, (4.271551544216461, 8.624309337775015), 5),
        (
            206,
            "bright",
            0.5025290922701217,
            1.0,
            1,
            (-0.6950682820784548, 6.925313394152478),
            5,
        ),
        (
            107,
            "bright",
            0.5086923950884559,
            1.0,
            2,
            (-1.6998760274042928, -6.816157484318936),
            11,
        ),
    ],
    "blinks": [(187, 6), (248, 3)],
    "raised": (262, [0, 1, 2, 3]),
    "sum_of_raises": 5.097189430522819,
    "first_raises": [0.04406639641257036, 0.0099971400445031, 0.005227799402430236],
}
THE_STRIPS_OF_THE_SEED = (
    (0, 176, (16.941685534525, -14.367720418192992), 10),
    (1, 150, (11.041876804936619, -28.17990098397341), 4),
    (1, 214, (-15.208395089484545, 0.3581097159386948), 7),
)
# How far the drift displaces the first, the second, the third and the last B-scan of the
# second volume of the seed 70 with angiovue_6mm_hd, um along x and along y, with steps of
# 2 um that are evened over 0.8 B-scans and a fiftieth taken back.
THE_DRIFT_OF_THE_SEED = (
    (10.2845566723879, -4.745703898801401),
    (8.164075913950084, -5.031014170076934),
    (5.202046683190101, -5.6076692973208875),
    (14.712645081160296, 11.448512444576387),
)
# The B-scans of the same volume before which the eye makes a step of its own, with a mean of
# 3 seams of 3 um along x and 9 um along y, half of them with another behind them, and a
# fiftieth taken back; and how far these seams displace the first B-scan, the last and some of
# those between them, um along x and along y.
THE_SEAMS_OF_THE_SEED = (50, 51, 138, 139, 224, 225, 281, 282, 294, 326, 327)
THE_WALK_OF_THE_SEAMS = {
    0: (-1.4875821048840756, -6.717025766395503),
    50: (0.6445588642584903, 14.957673940291015),
    51: (3.9148472071714684, 22.163243090140128),
    281: (-1.7953344018518351, -15.337879614321878),
    399: (-1.2266227672972678, -1.6069515027078536),
}
THE_TEXTURE_OF_THE_SEED = (
    1.4166838911201087,
    0.7929338283744806,
    0.7744533811701049,
    1.1926658758777555,
    0.623693552599913,
    0.8871548639274478,
)


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn. In a run of all tests that is so anyway; this file run
    alone is no other."""
    with np.errstate(all="raise"):
        yield


# ----------------------------------------------------------------------------
# the rule, a second time
# ----------------------------------------------------------------------------
def generator_of(seed: int, stream: str, *key: int) -> np.random.Generator:
    """The generator of one part of the motion of a scan: made of the seed, the number of
    the stream and the key of the part."""
    words = [seed, STREAM_NUMBERS[stream], *key]
    return np.random.default_rng(np.random.SeedSequence(words))


def more_than(count: int, mean: float) -> float:
    """The probability that a Poisson number of a mean is above a count."""
    at_most = sum(math.exp(-mean) * mean**k / math.factorial(k) for k in range(count + 1))
    return 1.0 - at_most


def count_at(uniform: float, mean: float) -> int:
    """The Poisson number that a uniform number gives by the upper tail of the law: it is
    above k where the number is below the probability of more than k."""
    count = 0
    while uniform < more_than(count, mean):
        count += 1
    return count


def uniform_for(count: int, mean: float) -> float:
    """A uniform number that gives a count: one in the middle of those that do."""
    above = 1.0 if count == 0 else more_than(count - 1, mean)
    return 0.5 * (more_than(count, mean) + above)


def between(limits: tuple[float, float], place: float) -> float:
    """The number at a place from 0 to 1 between two limits."""
    return limits[0] + (limits[1] - limits[0]) * place


def whole_between(limits: tuple[int, int], uniform: float) -> int:
    """The whole number that a uniform number gives from the least to the greatest of
    two limits, each as likely as another."""
    least, most = limits
    return least + math.floor(uniform * (most - least + 1))


def b_scans_of(device: Preset, volume: int) -> int:
    """The B-scans of a volume: the rows of a picture for volume 0, its columns for 1."""
    return device.b_scans if volume == 0 else device.a_scans


def drift_by_the_rule(device: Preset, seed: int, volume: int, amount: float) -> np.ndarray:
    """How far the drift displaces every B-scan of a volume: the walk that the helpers
    write out, with the numbers of the preset and steps that are longer by the motion of
    the scan."""
    of, lines = device.motion, b_scans_of(device, volume)
    step_um = of.drift_um * amount
    return walk_of_a_drift(seed, volume, lines, step_um, of.drift_even, of.drift_back)


def seams_by_the_rule(device: Preset, seed: int, volume: int, amount: float) -> np.ndarray:
    """How far the seams displace every B-scan of a volume: the walk that the helpers write
    out, with the numbers of the preset. The motion of the scan is a factor on the share of
    the B-scans at which a seam begins and on the steps."""
    of, lines = device.motion, b_scans_of(device, volume)
    if of.seam_rate == 0:
        return np.zeros((lines, 2))
    share, um = of.seam_rate * amount / lines, tuple(sd * amount for sd in of.seam_um)
    return walk_of_the_seams(seed, volume, lines, share, of.seam_again, um, of.drift_back)


def plan_by_the_rule(
    device: Preset, seed: int, volume: int, amount: float, blinks: int
) -> dict[str, Any]:
    """The plan of a volume by the rule, written out: the events from one generator, the
    raises from a second, the blinks from a third, the drift from a fourth and the seams from
    a fifth."""
    of = device.motion
    lines = b_scans_of(device, volume)
    rng = generator_of(seed, "plan", volume, 0)
    offset, bright, gain = np.zeros((lines, 2)), np.zeros(lines), np.ones(lines)
    events = []
    for _ in range(count_at(rng.random(), of.event_rate * amount)):
        u = rng.random(8)
        line = 2 + math.floor(u[0] * (lines - 4))
        is_bright = u[1] < of.bright_share
        is_dark = not is_bright and u[1] < of.bright_share + of.dark_share
        strength, dimmed = between(of.bright_strength, u[2]), between(of.dark_gain, u[3])
        width = 2 if u[4] < 1 / 6 else 1
        step = (2 * u[5:7] - 1) * of.offset_um * amount
        least, most = of.hold_lines
        hold = least + math.floor(u[7] * (most - least + 1))
        offset[line : line + hold] += step
        if is_bright:
            bright[line : line + width] = np.maximum(bright[line : line + width], strength)
        if is_dark:
            gain[line : line + width] *= dimmed
        kind = "bright" if is_bright else "dark" if is_dark else "none"
        events.append((line, kind, strength, dimmed, width, (step[0], step[1]), hold))
    two = generator_of(seed, "plan", volume, 1).random((lines, 2))
    chance = of.raise_share * min(amount, 1 / of.raise_share) if of.raise_share else 0.0
    raised = np.where(two[:, 0] < chance, -of.raise_mean * np.log1p(-two[:, 1]), 0.0)
    blink = np.zeros(lines, dtype=bool)
    bands = []
    if volume == 0:
        rng = generator_of(seed, "plan", 0, 2)
        for _ in range(blinks):
            start, length = rng.random(2)
            first = math.floor(start * (lines - 4))
            least, most = of.blink_lines
            count = least + math.floor(length * (most - least + 1))
            blink[first : first + count] = True
            bands.append((first, count))
    drift = drift_by_the_rule(device, seed, volume, amount)
    return {
        "offset_um": offset + drift + seams_by_the_rule(device, seed, volume, amount),
        "bright": bright,
        "gain": gain,
        "rise": raised,
        "blink": blink,
        "events": events,
        "blinks": bands,
    }


def strips_by_the_rule(
    device: Preset, seed: int, amount: float
) -> tuple[list[np.ndarray], list[tuple[Any, ...]]]:
    """The strips of the merged picture by the rule, written out: for the rows and for
    the columns a generator each, and of every strip its line, its step and its hold."""
    of = device.motion
    of_axis, drawn = [], []
    for axis in (0, 1):
        lines = b_scans_of(device, axis)
        rng = generator_of(seed, "strips", 0, axis)
        displaced = np.zeros((lines, 2))
        for _ in range(count_at(rng.random(), of.strip_rate[axis] * amount)):
            u = rng.random(4)
            line = 2 + math.floor(u[0] * (lines - 4))
            step = (2 * u[1:3] - 1) * of.offset_um * amount
            least, most = of.hold_lines
            hold = least + math.floor(u[3] * (most - least + 1))
            displaced[line : line + hold] += step
            drawn.append((axis, line, (step[0], step[1]), hold))
        of_axis.append(displaced)
    return of_axis, drawn


def same(left: Any, right: Any) -> bool:
    """Whether two numbers or arrays are the same but for their last digits."""
    one, other = np.asarray(left, dtype=float), np.asarray(right, dtype=float)
    return one.shape == other.shape and bool(np.allclose(one, other, rtol=1e-12, atol=1e-14))


def assert_the_plan_of_the_rule(one: Plan, expected: dict[str, Any], note: Any = "") -> None:
    # a walk adds up the last digits of its steps
    np.testing.assert_allclose(one.offset_um, expected["offset_um"], atol=1e-10, rtol=0)
    for name in ("bright", "gain", "rise"):
        assert same(getattr(one, name), expected[name]), (name, note)
    assert np.array_equal(one.blink, expected["blink"]), note
    assert len(one.events) == len(expected["events"]), note
    for event, by_rule in zip(one.events, expected["events"]):
        line, kind, strength, dimmed, width, step, hold = by_rule
        assert list(event) == ["line", "kind", "strength", "gain", "width", "step_um", "hold"]
        assert (event["line"], event["kind"], event["hold"]) == (line, kind, hold), note
        # of the strength and the gain an event has the one that its line has, and it
        # covers no B-scan with a line that it has not
        assert same(event["strength"], strength if kind == "bright" else 0.0), note
        assert same(event["gain"], dimmed if kind == "dark" else 1.0), note
        assert event["width"] == (0 if kind == "none" else width), note
        assert same(event["step_um"], step), note
    assert [(band["line"], band["lines"]) for band in one.blinks] == expected["blinks"]


def events_of(device: Preset, seeds: Sequence[int], amount: float) -> list[dict[str, Any]]:
    """The events of the first volume of many scans."""
    return [event for seed in seeds for event in plan(device, seed, 0, amount, 0).events]


def steps_of_the_seams(walk: np.ndarray, back: float = 0.0) -> np.ndarray:
    """The step of the eye at every B-scan of a volume that a few seams alone displace by
    ``walk``, um along x and along y, and 0 where it makes none: what a B-scan has more than
    the one before it leaves it. The mean that was taken off the walk adds one and the same
    number to each of these, which is that of the B-scans without a seam."""
    steps = np.zeros(walk.shape)
    steps[1:] = walk[1:] - (1.0 - back) * walk[:-1]
    steps[1:] -= np.median(steps[1:], axis=0)
    return np.where(np.abs(steps) < 1e-9, 0.0, steps)


def standard_error(share: float, count: int) -> float:
    """Of the share of ``count`` things that have what a thing has with a probability."""
    return math.sqrt(share * (1 - share) / count)


def arrays_of(one: Plan) -> list[np.ndarray]:
    return [one.offset_um, one.bright, one.gain, one.rise, one.blink]


def same_plan(left: Plan, right: Plan) -> bool:
    """Whether two plans are the same to the last bit."""
    alike = all(np.array_equal(a, b) for a, b in zip(arrays_of(left), arrays_of(right)))
    return alike and left.events == right.events and left.blinks == right.blinks


# ----------------------------------------------------------------------------
# generators that are watched, and numbers that are planted
# ----------------------------------------------------------------------------
class Watched:
    """A generator of the module that notes every call: the law and the size asked for.
    It has the two calls that the module makes, and no other."""

    def __init__(self, rng: np.random.Generator) -> None:
        self.rng = rng
        self.calls: list[tuple[str, Any]] = []

    def random(self, size: Any = None) -> Any:
        self.calls.append(("uniform", size))
        return self.rng.random(size)

    def standard_normal(self, size: Any = None) -> Any:
        self.calls.append(("normal", size))
        return self.rng.standard_normal(size)


Made = list[tuple[str, tuple[int, ...], Watched]]


@pytest.fixture
def watched(monkeypatch: pytest.MonkeyPatch) -> Made:
    """Every generator that the module makes while a test runs: its stream, its key and
    the calls that it took."""
    made: Made = []
    make = motion.generator

    def watching(seed: Any, stream: str, *key: int) -> Watched:
        made.append((stream, key, Watched(make(seed, stream, *key))))
        return made[-1][2]

    monkeypatch.setattr(motion, "generator", watching)
    return made


class Planted:
    """Stands in for a generator and hands out, call by call, the numbers that a test
    planted, uniform or normal as the call asks: one number for a call without a size, and
    for a call with a size one number or one row for all of it, or the whole array. When the
    planted numbers are used up it gives the greatest uniform number, which is below no
    probability."""

    def __init__(self, numbers: Sequence[Any]) -> None:
        self.left = list(numbers)
        self.sizes: list[Any] = []

    def random(self, size: Any = None) -> Any:
        self.sizes.append(size)
        numbers = self.left.pop(0) if self.left else GREATEST
        if size is None:
            assert np.ndim(numbers) == 0, "a call for one number was planted an array"
            return float(numbers)
        return np.broadcast_to(np.asarray(numbers, dtype=float), np.empty(size).shape).copy()

    def standard_normal(self, size: Any = None) -> Any:
        assert self.left, "no numbers are planted for a call of normal ones"
        return self.random(size)


Planting = Callable[[dict[tuple[str, tuple[int, ...]], Sequence[Any]]], dict[Any, Planted]]


@pytest.fixture
def plant(monkeypatch: pytest.MonkeyPatch) -> Planting:
    """Plants the numbers of the generators that the module makes next, by stream and key:
    ``plant({("plan", (0, 0)): [count, event, event]})``. What it returns holds the
    generators that were made since."""

    def planting(
        numbers: dict[tuple[str, tuple[int, ...]], Sequence[Any]],
    ) -> dict[Any, Planted]:
        made: dict[Any, Planted] = {}

        def planted_generator(seed: Any, stream: str, *key: int) -> Planted:
            checked_seed(seed)
            assert stream in STREAM_NUMBERS and (stream, key) not in made
            made[stream, key] = Planted(numbers.get((stream, key), ()))
            return made[stream, key]

        monkeypatch.setattr(motion, "generator", planted_generator)
        return made

    return planting


def an_event(
    at: float = 0.5,
    kind: float = GREATEST,
    strength: float = 0.0,
    gain: float = 0.0,
    wide: float = GREATEST,
    along_x: float = 0.5,
    along_y: float = 0.5,
    hold: float = 0.0,
) -> list[float]:
    """The eight uniform numbers of an event in the order in which they are drawn; left
    to itself an event in the middle of the volume without a line and without a step,
    held for as few B-scans as an event is."""
    return [at, kind, strength, gain, wide, along_x, along_y, hold]


# ----------------------------------------------------------------------------
# a plan is the plan that the rule gives
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("name", NAMES)
def test_a_plan_is_the_plan_that_the_rule_gives(name: str) -> None:
    device = PRESETS[name]
    with_events = 0
    for seed in range(40):
        for volume in (0, 1):
            for amount, blinks in ((1.0, 0), (0.5, 1), (4.0, 3)):
                one = plan(device, seed, volume, amount, blinks)
                expected = plan_by_the_rule(device, seed, volume, amount, blinks)
                assert_the_plan_of_the_rule(one, expected, (seed, volume, amount))
                with_events += bool(one.events)
                assert one.offset_um.shape == (b_scans_of(device, volume), 2)
    assert with_events > 60


@pytest.mark.parametrize("name", NAMES)
def test_the_strips_are_the_strips_that_the_rule_gives(name: str) -> None:
    device = PRESETS[name]
    count = 0
    for seed in range(60):
        for amount in (1.0, 0.5, 4.0):
            rows, columns = strips(device, seed, amount)
            drawn = strips_drawn(device, seed, amount)
            (by_rule_rows, by_rule_columns), by_rule = strips_by_the_rule(
                device, seed, amount
            )
            assert same(rows, by_rule_rows) and same(columns, by_rule_columns), seed
            assert len(drawn) == len(by_rule)
            for strip, (axis, line, step, hold) in zip(drawn, by_rule):
                assert list(strip) == ["axis", "line", "step_um", "hold"]
                assert (strip["axis"], strip["line"], strip["hold"]) == (axis, line, hold)
                assert same(strip["step_um"], step)
            count += len(drawn)
    # a device with one volume has no strip, and one with two has some
    assert (count > 20) == (device.volumes == 2) and (count == 0) == (device.volumes == 1)
    assert device.motion.strip_rate == STRIP_RATE[name]


def test_the_arrays_of_a_plan_are_what_its_events_and_its_blinks_say() -> None:
    """With much motion events meet on a B-scan. Where they do, their steps add, the
    stronger bright line stands and the gains of the dark lines multiply; and that is
    all that the arrays of a plan hold, but for the raises, of a preset without a
    drift and without seams."""
    met = 0
    for device in (A6, T3, T6):
        for seed in range(30):
            one = plan(device, seed, 0, 12.0, 4)
            lines = len(one.bright)
            offset, bright, gain = np.zeros((lines, 2)), np.zeros(lines), np.ones(lines)
            lined = np.zeros(lines, dtype=int)
            for event in one.events:
                first = event["line"]
                offset[first : first + event["hold"]] += event["step_um"]
                covered = slice(first, first + event["width"])
                bright[covered] = np.maximum(bright[covered], event["strength"])
                gain[covered] *= event["gain"]
                lined[covered] += 1
            blink = np.zeros(lines, dtype=bool)
            for band in one.blinks:
                blink[band["line"] : band["line"] + band["lines"]] = True
            assert same(one.offset_um, offset) and same(one.bright, bright)
            assert same(one.gain, gain) and np.array_equal(one.blink, blink)
            met += int((lined > 1).sum())
    assert met > 20


def test_the_plan_of_a_seed_is_the_plan_it_was() -> None:
    one = plan(T6, 70, 0, 1.0, 2)

    held = THE_PLAN_OF_THE_SEED
    assert len(one.events) == len(held["events"]) >= 3
    for event, (line, kind, strength, gain, width, step, hold) in zip(
        one.events, held["events"]
    ):
        assert (event["line"], event["kind"], event["width"], event["hold"]) == (
            line,
            kind,
            width,
            hold,
        )
        assert same(event["strength"], strength) and same(event["gain"], gain)
        assert same(event["step_um"], step)
    assert {event["kind"] for event in one.events} == {"bright", "dark"}
    assert [(band["line"], band["lines"]) for band in one.blinks] == held["blinks"]
    raised = np.flatnonzero(one.rise)
    assert (len(raised), raised[:4].tolist()) == held["raised"]
    assert same(one.rise.sum(), held["sum_of_raises"])
    assert same(one.rise[raised[:3]], held["first_raises"])

    drawn = strips_drawn(A3, 238, 1.0)
    assert len(drawn) == len(THE_STRIPS_OF_THE_SEED) >= 2
    for strip, (axis, line, step, hold) in zip(drawn, THE_STRIPS_OF_THE_SEED):
        assert (strip["axis"], strip["line"], strip["hold"]) == (axis, line, hold)
        assert same(strip["step_um"], step)
    assert {strip["axis"] for strip in drawn} == {0, 1}

    assert same(texture((2, 3), 7, 1).ravel(), THE_TEXTURE_OF_THE_SEED)

    drifting = plan(with_drift(A6, 2.0, 0.8, 0.02), 70, 1, 1.0, 0)
    drift = drifting.offset_um - plan(A6, 70, 1, 1.0, 0).offset_um
    np.testing.assert_allclose(drift[[0, 1, 2, -1]], THE_DRIFT_OF_THE_SEED, atol=1e-10)

    device = with_seams(with_drift(A6, 0.0, 0.0, 0.02), 3.0, (3.0, 9.0), 0.5)
    seams = plan(device, 70, 1, 1.0, 0).offset_um - plan(A6, 70, 1, 1.0, 0).offset_um
    places, expected = zip(*THE_WALK_OF_THE_SEAMS.items())
    np.testing.assert_allclose(seams[list(places)], expected, atol=1e-10)
    at = np.flatnonzero(steps_of_the_seams(seams, 0.02).any(axis=1))
    assert tuple(at.tolist()) == THE_SEAMS_OF_THE_SEED


def test_what_was_drawn_is_listed_in_plain_values() -> None:
    """The events and the blinks of a plan and the strips of a picture go into the record
    of a shot, and from there into the tables of a data set: they are whole numbers,
    numbers, words and pairs of numbers of Python, which can be written as they are."""
    one = plan(T6, 70, 0, 1.0, 2)
    drawn = strips_drawn(A3, 238, 1.0)
    of_an_event = {
        "line": int,
        "kind": str,
        "strength": float,
        "gain": float,
        "width": int,
        "step_um": tuple,
        "hold": int,
    }
    of_a_strip = {"axis": int, "line": int, "step_um": tuple, "hold": int}
    assert len(one.events) == 4 and len(one.blinks) == 2 and len(drawn) == 3
    for event in one.events:
        assert {name: type(value) for name, value in event.items()} == of_an_event
        assert [type(part) for part in event["step_um"]] == [float, float]
    for band in one.blinks:
        assert {name: type(value) for name, value in band.items()} == {
            "line": int,
            "lines": int,
        }
    for strip in drawn:
        assert {name: type(value) for name, value in strip.items()} == of_a_strip
        assert [type(part) for part in strip["step_um"]] == [float, float]
    written = json.loads(
        json.dumps({"events": one.events, "blinks": one.blinks, "strips": drawn})
    )
    assert written["events"][3]["step_um"] == list(one.events[3]["step_um"])
    assert written["blinks"] == [dict(band) for band in one.blinks]
    assert [strip["axis"] for strip in written["strips"]] == [0, 1, 1]


def test_the_same_call_gives_the_same_plan() -> None:
    for device in (A3, T6):
        for volume in (0, 1):
            first, again = (plan(device, 11, volume, 2.5, 2) for _ in range(2))
            assert same_plan(first, again) and first is not again
        for left, right in zip(strips(device, 11, 2.5), strips(device, 11, 2.5)):
            assert np.array_equal(left, right)
        assert strips_drawn(device, 11, 2.5) == strips_drawn(device, 11, 2.5)
    assert np.array_equal(texture((5, 4), 11, 1), texture((5, 4), 11, 1))


def digest_of_the_scan(name: str, seed: int) -> str:
    """A digest of everything that is drawn for the motion of the scan of a seed."""
    device = PRESETS[name]
    sha = hashlib.sha256()
    of_rows, of_columns = motion.strips(device, seed, 1.7)
    for volume in (0, 1):
        one = motion.plan(device, seed, volume, 1.7, 2)
        for array in (one.offset_um, one.bright, one.gain, one.rise, one.blink):
            sha.update(array.tobytes())
        sha.update(repr((one.events, one.blinks)).encode())
        sha.update(motion.texture((7, 5), seed, volume).tobytes())
    sha.update(of_rows.tobytes() + of_columns.tobytes())
    sha.update(repr(motion.strips_drawn(device, seed, 1.7)).encode())
    return sha.hexdigest()


def test_a_fresh_process_draws_the_same_plans() -> None:
    asked = [
        (name, seed) for name in ("angiovue_3mm", "triton_6mm") for seed in (0, 3, 2**64 + 5)
    ]
    script = "\n".join(
        [
            "import hashlib",
            "from vivarium_eye_vessels.octa import motion",
            "from vivarium_eye_vessels.octa.presets import PRESETS",
            inspect.getsource(digest_of_the_scan),
            f"for name, seed in {asked!r}:",
            "    print(digest_of_the_scan(name, seed))",
        ]
    )

    printed = subprocess.run(
        [sys.executable, "-c", script],
        check=True,
        capture_output=True,
        text=True,
        env=os.environ,
    ).stdout.split()

    assert printed == [digest_of_the_scan(name, seed) for name, seed in asked]
    assert len(set(printed)) == len(asked)


def test_a_seed_of_any_size_is_a_seed_of_its_own() -> None:
    """A seed is taken whole: 2^64 + 5 is not the seed 5, whose words it would spell
    with a stream number that could be taken for part of a seed."""
    long_seed = 2**64 + 5
    plans = {seed: plan(T6, seed, 0, 3.0, 1) for seed in (5, long_seed, 2**64 + 6)}
    assert plans[long_seed].events and plans[5].events
    assert not same_plan(plans[5], plans[long_seed])
    assert not same_plan(plans[long_seed], plans[2**64 + 6])
    assert_the_plan_of_the_rule(plans[long_seed], plan_by_the_rule(T6, long_seed, 0, 3.0, 1))
    assert not np.array_equal(texture((4, 4), 5, 0), texture((4, 4), long_seed, 0))
    assert strips_drawn(A3, 5, 9.0) != strips_drawn(A3, long_seed, 9.0)


def test_a_pattern_that_is_not_square_has_the_b_scans_of_each_volume() -> None:
    """The B-scans of the first volume are the rows of a picture and those of the second
    its columns; the strips along the rows have a number for every row."""
    device = dataclasses.replace(A3, a_scans=96, b_scans=64)
    assert len(plan(device, 1, 0, 1.0, 0).bright) == 64
    assert len(plan(device, 1, 1, 1.0, 0).bright) == 96
    rows, columns = strips(device, 1, 1.0)
    assert rows.shape == (64, 2) and columns.shape == (96, 2)


# ----------------------------------------------------------------------------
# the drift of the eye between two B-scans
# ----------------------------------------------------------------------------
# A step in um, the B-scans over which the steps are evened, and the share taken back.
DRIFTS = [
    (2.0, 0.0, 0.0),
    (2.0, 0.5, 0.02),
    (0.7, 6.0, 0.3),
    (5.0, 1e-9, 1.0),
    (1.5, 256.0, 0.1),
]


@pytest.mark.parametrize("um, even, back", DRIFTS)
def test_a_drift_is_the_walk_that_the_rule_gives_and_moves_nothing_else(
    um: float, even: float, back: float
) -> None:
    """With a drift every B-scan of a volume lies a step aside of the one before it, less
    what is taken back. The walk is that of the rule, along x and along y each its own,
    in both volumes and at every motion of the scan, and its mean over a volume is
    nothing. The events, the raises and the blinks of a seed stay what they are without
    a drift, whatever its numbers, and the walk is added to what the events displace."""
    device = with_drift(T6, um, even, back)
    for seed in (0, 3, 2**64 + 5):
        for volume in (0, 1):
            for amount, blinks in ((1.0, 0), (0.25, 2), (3.0, 1)):
                one = plan(device, seed, volume, amount, blinks)
                expected = plan_by_the_rule(device, seed, volume, amount, blinks)
                assert_the_plan_of_the_rule(one, expected, (seed, volume, amount))
                without = plan(T6, seed, volume, amount, blinks)
                assert one.events == without.events and one.blinks == without.blinks
                for name in ("bright", "gain", "rise", "blink"):
                    assert np.array_equal(getattr(one, name), getattr(without, name))
                drift = one.offset_um - without.offset_um
                assert np.abs(drift.mean(axis=0)).max() < 1e-9
    # the two axes and the two volumes of a scan drift each on their own; steps that are
    # evened over nearly all of a volume are one step, and tell nothing but its sign
    first, second = (
        plan(with_drift(T6, um, even, back), 1, volume, 1.0, 0).offset_um
        - plan(T6, 1, volume, 1.0, 0).offset_um
        for volume in (0, 1)
    )
    if even < 100.0:
        assert np.abs(first - second).max(axis=0).min() > 0.5 * um
        assert np.abs(first[:, 0] - first[:, 1]).max() > 0.5 * um


def test_the_steps_of_a_drift_are_as_long_as_the_preset_says() -> None:
    """The step from one B-scan to the next has the size of the preset, root mean square
    over a volume, however far the steps are evened, over nearly the whole volume too;
    evened steps are like their neighbours, and steps that are not evened are not. What
    is taken back keeps the walk near its place: with all of it taken back a B-scan lies
    where its own step leads, and with nothing taken back it wanders off."""
    seeds = range(40)

    def drifts(even: float, back: float) -> np.ndarray:
        calm = dataclasses.replace(P3, motion=dataclasses.replace(P3.motion, event_rate=0.0))
        device = with_drift(calm, 2.0, even, back)
        return np.stack([plan(device, seed, 0, 1.0, 0).offset_um for seed in seeds])

    for even, alike in ((0.0, 0.0), (0.5, 0.27), (3.0, 0.97), (256.0, 1.0)):
        steps = np.diff(drifts(even, 0.0), axis=1)
        assert math.sqrt((steps**2).mean()) == pytest.approx(2.0, rel=0.03)
        between = (steps[:, 1:] * steps[:, :-1]).mean() / (steps**2).mean()
        assert between == pytest.approx(alike, abs=0.03), even
    wandering, held, at_once = (drifts(0.0, back).std() for back in (0.0, 0.1, 1.0))
    assert at_once == pytest.approx(2.0, rel=0.03)
    # a walk of which a tenth is taken back ends up 2 / sqrt(1 - 0.9^2) um from its place
    assert held == pytest.approx(2.0 / math.sqrt(1.0 - 0.81), rel=0.06)
    assert wandering > 2.0 * held


def test_the_steps_that_the_a_scans_read_are_longer_than_those_of_the_plan() -> None:
    """An A-scan is displaced by whole fine pixels, so the step from one B-scan to the
    next that the A-scans read is not that of the plan. The rounding of two neighbours
    adds a sixth of the square of a fine pixel to the mean of its square, as two uniform
    numbers over a pixel do: sqrt(step^2 + pixel^2 / 6), within 2 % for steps of 0.4 to 2
    fine pixels on three patterns. Of a shorter step the A-scans read less than that,
    because most rows then lie where their neighbour does. So a scan with half the motion
    does not read half the steps, and the head of the module has what is read of a drift
    of 2 um on the pattern of a PLEX Elite at 3 mm at three settings."""

    def planned_and_read(device: Preset, amount: float) -> tuple[float, float]:
        """The step along either axis over 40 seeds, um, root mean square, in the plan of
        a scan and as its A-scans read it."""
        grid = Grid((0.0, 0.0), device.field_mm, device.a_scans, 0, 1)
        still = np.zeros((device.a_scans, 2))
        planned, read = [], []
        for seed in range(40):
            walk = plan(device, seed, 0, amount, 0).offset_um
            shift, cut = motion.shifts(grid, 0, walk, (still, still), 24)
            assert not cut.any() and (shift == shift[:, :1]).all()
            planned.append(np.diff(walk, axis=0))
            read.append(np.diff(shift[:, 0], axis=0) * grid.fine_um)
        of_plan, as_read = (math.sqrt(np.square(steps).mean()) for steps in (planned, read))
        return of_plan, as_read

    def calm(name: str) -> Preset:
        """A preset without events, the drift of which it keeps."""
        device = PRESETS[name]
        return dataclasses.replace(
            device, motion=dataclasses.replace(device.motion, event_rate=0.0)
        )

    for name in ("plex_3mm", "plex_6mm", "angiovue_6mm_hd"):
        device = calm(name)
        fine_um = 1000.0 * device.field_mm / device.a_scans / FINE_PER_A_SCAN
        for step in (0.4, 0.7, 1.0, 2.0):
            # a tenth of the way back at every B-scan, so that the reach cuts nothing
            drifting = with_drift(device, step * fine_um, 0.0, 0.1)
            planned, read = planned_and_read(drifting, 1.0)
            by_the_formula = math.sqrt(planned**2 + fine_um**2 / 6.0)
            assert planned == pytest.approx(step * fine_um, rel=0.04)
            assert read == pytest.approx(by_the_formula, rel=0.02), (name, step)
            assert read > planned
        planned, read = planned_and_read(with_drift(device, 0.1 * fine_um), 1.0)
        assert planned < read < 0.75 * math.sqrt(planned**2 + fine_um**2 / 6.0)

    drifting = with_drift(calm("plex_3mm"), 2.0, 0.0, 0.02)
    at = {amount: planned_and_read(drifting, amount) for amount in (1.0, 0.5, 0.25)}
    assert at[0.5][1] > 0.6 * at[1.0][1] and at[0.25][1] > 0.4 * at[1.0][1]
    head = " ".join((motion.__doc__ or "").split())
    told = re.search(
        r"With a fine pixel of 2\.5 um a nominal scan under a drift of 2\.0 um reads steps "
        r"of ([\d.]+) um where the plan has ([\d.]+) um, ([\d.]+) um where half the "
        r"``motion`` plans ([\d.]+) um, and ([\d.]+) um at a quarter, where the plan has "
        r"([\d.]+) um\.",
        head,
    )
    assert told
    numbers = iter(float(number) for number in told.groups())
    for amount, (planned, read) in at.items():
        assert next(numbers) == pytest.approx(read, abs=0.02), amount
        assert next(numbers) == pytest.approx(planned, abs=0.01), amount


def test_the_drift_at_half_the_motion_is_half_the_drift() -> None:
    """The motion of a scan is a factor on the drift as it is on the steps of the
    events: B-scan by B-scan the walk of a scan with less motion is that of the same scan
    with more, smaller by the ratio; and a scan without motion has none. That is so of the
    plan; what the A-scans read of it is held above."""
    device = with_drift(P3, 1.2, 0.5, 0.05)
    calm = dataclasses.replace(
        device, motion=dataclasses.replace(device.motion, event_rate=0)
    )
    for seed in range(10):
        half, whole, more = (
            plan(calm, seed, 0, amount, 0).offset_um for amount in (0.5, 1.0, 3.0)
        )
        np.testing.assert_allclose(half, 0.5 * whole, atol=1e-12)
        np.testing.assert_allclose(whole, more / 3.0, atol=1e-12)
        assert (np.abs(whole) > 0).all()
        assert not plan(device, seed, 0, 0.0, 0).offset_um.any()


def test_a_drift_that_no_scan_can_have_is_refused_by_its_name() -> None:
    """The record of a preset takes no step below 0, no share outside 0 to 1 and no
    evening outside the range of the filters of the instrument, and a plan refuses the
    same of a record that holds them all the same. Two things hang on the pattern and are
    refused where a plan is drawn: a preset whose step is longer than its A-scans may be
    displaced, of which nearly every B-scan would be cut, and a scan with so much motion
    that its step is longer than the field is wide. A scan without motion has no step, and
    one with more motion than its A-scans can follow is drawn and cut by the reach. No scan
    that the randomiser can draw of one of the presets is refused for the step of its drift,
    also where the preset has the longest that it may have."""
    for name, value, takes in (
        ("drift_um", -0.1, "a number of 0 or more"),
        ("drift_um", math.inf, "a finite number"),
        ("drift_even", -1.0, "a number from 0 to 256"),
        ("drift_even", 256.5, "a number from 0 to 256"),
        ("drift_back", 1.01, "a number from 0 to 1"),
        ("drift_back", -0.2, "a number from 0 to 1"),
    ):
        with pytest.raises(ValueError, match=f"Field '{name}' of a Motion takes {takes}"):
            dataclasses.replace(A6.motion, **{name: value})
        if not math.isfinite(value) or value > 200.0:
            continue
        device = with_drift(A6, 1.0)
        object.__setattr__(device.motion, name, value)
        with pytest.raises(ValueError, match=f"Field 'motion.{name}' of the preset .* is "):
            plan(device, 1, 0, 1.0, 0)

    # 24 fine pixels are the most that an A-scan is displaced: 90 um on this pattern
    calm = dataclasses.replace(A6, motion=dataclasses.replace(A6.motion, event_rate=0.0))
    assert 24 * 1000 * A6.field_mm / A6.a_scans / FINE_PER_A_SCAN == 90.0
    for amount in (0.0, 1.0):
        with pytest.raises(ValueError, match="'motion.drift_um' .* is 90.01; .* 0 to 90 um"):
            plan(with_drift(calm, 90.01), 1, 0, amount, 0)
    # and the field is 6 mm wide
    for step_um, amount in ((90.0, 6000.0 / 90.0), (0.5, 12000.0)):
        device = with_drift(calm, step_um, 0.0, 1.0)
        assert plan(device, 1, 0, amount, 0).offset_um.any()
        for more in (1.001 * amount, 1e300, 1e308):
            with pytest.raises(
                ValueError, match=r"drift by .* um .*'angiovue_6mm_hd'.*motion.drift_um x"
            ):
                plan(device, 1, 0, more, 0)
        assert not plan(device, 1, 0, 0.0, 0).offset_um.any()
    # the most motion that a scan can have is what the greatest number below 1 gives
    for name, device in PRESETS.items():
        shape = parameters(None, device)["motion_shape"]
        most = float(gammaincinv(shape, 1.0 - 2.0**-53)) / shape
        longest = 24 * (1000.0 * device.field_mm / device.a_scans) / FINE_PER_A_SCAN
        assert plan(with_drift(device, longest), 1, 0, most, 0).offset_um.any(), name
    # a volume of one B-scan has nowhere to drift
    calm = dataclasses.replace(P3, motion=dataclasses.replace(P3.motion, event_rate=0.0))
    one_line = dataclasses.replace(with_drift(calm, 1.0, 1.0), a_scans=1, b_scans=1)
    assert plan(one_line, 1, 0, 1.0, 0).offset_um.tolist() == [[0.0, 0.0]]


# ----------------------------------------------------------------------------
# the seams of a volume
# ----------------------------------------------------------------------------
# The mean number of B-scans of a volume at which a seam begins, the standard deviations of
# its step along x and along y, um, and the share of them after which the next B-scan has one
# as well; the share that a B-scan is brought back by; and the step of a drift beside the
# seams, um, with the B-scans over which it is evened. The step of 112.5 um is the longest
# that an A-scan of the preset may be displaced by.
SEAMS = [
    (12.0, (3.0, 9.0), 0.5, 0.0, (0.0, 0.0)),
    (3.0, (20.0, 0.0), 0.0, 0.02, (0.0, 0.0)),
    (100.0, (0.5, 14.0), 1.0, 0.3, (2.0, 0.5)),
    (1.0, (60.0, 112.5), 0.9, 1.0, (0.7, 6.0)),
]


@pytest.mark.parametrize("rate, um, again, back, drift", SEAMS)
def test_the_seams_are_the_walk_that_the_rule_gives_and_move_nothing_else(
    rate: float,
    um: tuple[float, float],
    again: float,
    back: float,
    drift: tuple[float, float],
) -> None:
    """At a seam the eye makes a step of its own, and the B-scans from there on lie aside by
    it, less what is taken back. The walk is that of the rule, in both volumes and at every
    motion of the scan, and its mean over a volume is nothing. The events, the raises and the
    blinks of a seed stay what they are without seams: no B-scan has a line for a seam, and no
    list of the plan names one. The drift of the seed stays what it is as well: a B-scan lies
    aside by the sum of what the events displace, of the drift and of the seams."""
    drifting = with_drift(T6, *drift, back)
    device = with_seams(drifting, rate, um, again)
    seams_alone = with_seams(with_drift(T6, 0.0, 0.0, back), rate, um, again)
    moved = 0
    for seed in (0, 3, 2**64 + 5):
        for volume in (0, 1):
            for amount, blinks in ((1.0, 0), (0.25, 2), (3.0, 1)):
                one = plan(device, seed, volume, amount, blinks)
                expected = plan_by_the_rule(device, seed, volume, amount, blinks)
                assert_the_plan_of_the_rule(one, expected, (seed, volume, amount))
                without = plan(drifting, seed, volume, amount, blinks)
                assert one.events == without.events and one.blinks == without.blinks
                for name in ("bright", "gain", "rise", "blink"):
                    assert np.array_equal(getattr(one, name), getattr(without, name))
                seams = one.offset_um - without.offset_um
                assert np.abs(seams.mean(axis=0)).max() < 1e-9
                moved += bool(seams.any())
                by_the_seams = plan(seams_alone, seed, volume, amount, blinks).offset_um
                by_the_events = plan(T6, seed, volume, amount, blinks).offset_um
                np.testing.assert_allclose(seams, by_the_seams - by_the_events, atol=1e-9)
    # of these 18 volumes those that have a seam
    assert moved >= 6


def test_how_many_seams_a_volume_has_and_how_far_the_eye_steps_there() -> None:
    """With p the share of the B-scans at which a seam begins, the rate of the preset times
    the motion of the scan over the B-scans, and a the share of these after which the next one
    has a seam as well, 1 - (1 - p) (1 - p a) of the B-scans behind the first have one. Held
    over 200 scans within three standard errors: that number, places that lie all over the
    volume, and steps along x and along y that are normal numbers with the standard deviations
    of the preset times the motion, and that know nothing of each other. Where every seam has
    another behind it none stands alone, and where none has nearly all do."""
    lines, rate, um = P3.b_scans, 12.0, (3.0, 9.0)
    for again in (0.0, 0.5, 1.0):
        for amount in (1.0, 0.5):
            device = with_seams(CALM, rate, um, again)
            steps = np.stack(
                [
                    steps_of_the_seams(plan(device, seed, 0, amount, 0).offset_um)
                    for seed in range(SEEDS)
                ]
            )
            seam = steps.any(axis=2)
            per_volume, note = seam.sum(axis=1), (again, amount)
            share = rate * amount / lines
            expected = (lines - 1) * (1 - (1 - share) * (1 - share * again))
            error = per_volume.std() / math.sqrt(SEEDS)
            assert abs(per_volume.mean() - expected) < 3 * error < 0.12 * expected, note

            taken, count = steps[seam], int(seam.sum())
            sd = amount * np.array(um)
            assert (np.abs(taken.std(axis=0) / sd - 1) < 3 / math.sqrt(2 * count)).all(), note
            assert (np.abs(taken.mean(axis=0) / sd) < 3 / math.sqrt(count)).all(), note
            for sds in (1.0, 2.0):
                within = math.erf(sds / math.sqrt(2))
                found = (np.abs(taken) < sds * sd).mean(axis=0)
                assert (
                    np.abs(found - within) < 3 * standard_error(within, count)
                ).all(), note
            assert abs(np.corrcoef(taken.T)[0, 1]) < 3 / math.sqrt(count), note
            places = np.nonzero(seam)[1]
            assert places.min() < 0.05 * lines and places.max() > 0.95 * lines
            assert abs(places.mean() - lines / 2) < 3 * lines / math.sqrt(12 * count), note

            alone = seam[:, 1:-1] & ~seam[:, :-2] & ~seam[:, 2:]
            # one at the second B-scan can follow the first, at which no step is seen
            if again == 1.0:
                assert not alone[:, 1:].any()
            if again == 0.0:
                assert alone.sum() > 0.85 * count


def test_the_seams_of_a_smaller_motion_are_among_those_of_a_larger_one() -> None:
    """The motion of a scan is a factor on two things: on the share of the B-scans at which a
    seam begins, and on the steps. So a B-scan that has a seam at half the motion has one at
    the whole as well, with twice the step, and the whole has seams that the half has not. The
    walk with half the motion is therefore not half the walk with the whole, as that of a
    drift is: it is one of fewer steps that are half as long. Without motion there is none."""
    device = with_seams(CALM, 20.0, (3.0, 9.0), 0.5)
    for seed in range(40):
        for volume in (0, 1):
            half, whole, more = (
                steps_of_the_seams(plan(device, seed, volume, amount, 0).offset_um)
                for amount in (0.5, 1.0, 3.0)
            )
            for smaller, larger, ratio in ((half, whole, 0.5), (whole, more, 1 / 3)):
                kept, of_larger = smaller.any(axis=1), larger.any(axis=1)
                assert not (kept & ~of_larger).any(), (seed, volume)
                np.testing.assert_allclose(smaller[kept], ratio * larger[kept], atol=1e-9)
                assert 0 < kept.sum() < of_larger.sum(), (seed, volume)
        assert not plan(device, seed, 0, 0.0, 0).offset_um.any()


def test_seams_that_no_scan_can_have_are_refused_by_their_names() -> None:
    """The record of a preset takes no rate and no step below 0, no share outside 0 to 1 and
    no rate without a step, and no plan is drawn for a record into which such a number was
    written past that check, whether or not the scan has motion. Three things hang on the
    pattern and are refused where a plan is drawn: a preset whose steps are longer along either
    axis than its A-scans may be displaced, one with more seams in a volume than B-scans, and a
    scan with so much motion that a step is longer along either axis than the field is wide.
    What lies at a bound is taken, and what lies beyond it is not. A scan with more motion than
    gives a seam at every B-scan has one at every B-scan."""
    below_0, above_1 = math.nextafter(0.0, -1.0), math.nextafter(1.0, 2.0)
    for name, value, takes in (
        ("seam_rate", below_0, "a number of 0 or more"),
        ("seam_rate", math.inf, "a finite number"),
        ("seam_um", (below_0, 3.0), "a number of 0 or more"),
        ("seam_um", (3.0, below_0), "a number of 0 or more"),
        ("seam_again", below_0, "a number from 0 to 1"),
        ("seam_again", above_1, "a number from 0 to 1"),
    ):
        with pytest.raises(ValueError, match=f"Field '{name}' of a Motion takes {takes}"):
            dataclasses.replace(CALM.motion, **{name: value})
        if value == math.inf:
            continue
        device = with_seams(CALM, 1.0, (3.0, 9.0), 0.5)
        object.__setattr__(device.motion, name, value)
        for amount in (1.0, 0.0):
            with pytest.raises(
                ValueError, match=f"Field 'motion.{name}' of the preset .* is "
            ):
                plan(device, 1, 0, amount, 0)
    assert not plan(with_seams(CALM, 0.0, (3.0, 9.0), 1.0), 1, 0, 1.0, 0).offset_um.any()
    with pytest.raises(
        ValueError, match="'seam_um' of a Motion takes a step above 0 .*seam_ra"
    ):
        with_seams(CALM, 12.0, (0.0, 0.0), 1.0)
    for um in ((3.0, 0.0), (0.0, 9.0)):
        aside = plan(with_seams(CALM, 12.0, um, 1.0), 1, 0, 1.0, 0).offset_um.any(axis=0)
        assert tuple(aside) == (um[0] > 0, um[1] > 0)
    for again in (0.0, 1.0):
        assert plan(with_seams(CALM, 12.0, (3.0, 9.0), again), 1, 0, 1.0, 0).offset_um.any()

    # 24 fine pixels are the most that an A-scan is displaced: 60 um on this pattern
    assert 24 * 1000 * P3.field_mm / P3.a_scans / FINE_PER_A_SCAN == 60.0
    beyond = math.nextafter(60.0, 61.0)
    for amount in (0.0, 1.0):
        for um in ((beyond, 0.0), (0.0, beyond)):
            with pytest.raises(
                ValueError, match="'motion.seam_um' .* two steps of 0 to 60 um"
            ):
                plan(with_seams(CALM, 12.0, um), 1, 0, amount, 0)
    # and the field is 3 mm wide, fifty times that
    for um in ((60.0, 0.0), (0.0, 60.0)):
        device = with_seams(CALM, 1.0, um)
        assert plan(device, 1, 0, 50.0, 0).offset_um.any()
        for more in (math.nextafter(50.0, 51.0), 299.0):
            with pytest.raises(
                ValueError, match=r"step by .* um .*'plex_3mm'.*\(motion.seam_um x motion\)"
            ):
                plan(device, 1, 0, more, 0)

    # a seam at every B-scan is the most, by the B-scans of the volume, whatever the motion
    device = dataclasses.replace(with_seams(CALM, 150.0, (3.0, 9.0)), a_scans=400)
    for volume, lines, least in ((0, 300, 2.0), (1, 400, 2.7)):
        for amount in (least, 40.0):
            every = np.diff(plan(device, 1, volume, amount, 0).offset_um, axis=0)
            assert every.shape == (lines - 1, 2) and (np.abs(every) > 1e-9).all()
    fewer = np.diff(plan(device, 1, 1, 2.0, 0).offset_um, axis=0)
    assert 0 < (np.abs(fewer) < 1e-9).all(axis=1).sum() < 399
    # and no preset has more than one a B-scan
    assert plan(with_seams(CALM, 300.0, (3.0, 9.0)), 1, 0, 1.0, 0).offset_um.any()
    beyond = with_seams(CALM, math.nextafter(300.0, 301.0), (3.0, 9.0))
    for amount in (1.0, 0.0):
        with pytest.raises(ValueError, match="'motion.seam_rate' .* 0 to 300 seams"):
            plan(beyond, 1, 0, amount, 0)


# The angle of a vessel, the pixels of a picture a side, and in how many parts the line is in
# the scans of some seeds, which have one seam or two.
@pytest.mark.parametrize(
    "degrees, pixels, parts",
    [
        (90.0, 100, {0: 2, 7: 1, 17: 2, 21: 3}),
        (60.0, 100, {0: 2, 7: 2, 17: 1, 21: 3}),
        (90.0, 300, {0: 2, 21: 3}),
    ],
)
def test_a_line_across_the_b_scans_breaks_at_a_seam_and_its_label_breaks_with_it(
    degrees: float, pixels: int, parts: dict[int, int]
) -> None:
    """Scans without noise of one capillary that runs across the B-scans, upright in the
    picture or leaning, of a preset without a blur beyond that of its beam. Every row of a
    picture shows the vessel where the walk of the seams has laid the row, to a fiftieth of an
    A-scan: beside its place by the displacement along x, and by that along y as far as the
    vessel leans. So its line goes on from row to row, and at a seam it jumps by the step of
    the eye. The label of the centre lines lies on the line of the picture in every row and
    breaks where that does, with one pixel to an A-scan as with three: it has one part more
    for every seam at which the line jumps by two A-scans or more. No line of the scan is
    bright or dark for it, and no list of the record names it: a seam is in the displacement
    of the B-scans."""
    device = preset("plex_3mm", **{**PATTERN, "export_pixels": pixels}, smooth_px=0.0)
    calm = dataclasses.replace(device.motion, event_rate=0.0)
    device = with_seams(dataclasses.replace(device, motion=calm), 2.0, (30.0, 40.0))
    made = build_scene(*network([vessel((0.003, 0.0), degrees, 6.5, 50.0)]), FLAT, device)
    leans, eight = 1.0 / math.tan(math.radians(degrees)), np.ones((3, 3), dtype=int)
    # the rows of a picture of 1000 um, in B-scans 10 um apart, and those amid their B-scans
    row, per, um = np.arange(pixels), pixels // 100, 1000.0 / pixels
    amid = row[per // 2 :: per]
    for seed, amount in (*((seed, 1.0) for seed in parts), (21, 0.0)):
        walk = walk_of_the_seams(seed, 0, 100, 0.02 * amount, 0.0, (30.0, 40.0))
        assert walk.any() == (amount > 0)
        # an A-scan is displaced by fine pixels of 2.5 um, by 24 of them at the most
        moved = 2.5 * np.rint(walk / 2.5)
        assert np.abs(moved).max() <= 60.0
        along_x, along_y = moved[row // per].T
        read_from = 500.0 - um * (row + 0.5) + along_y
        column = (500.0 + 3.0 + leans * read_from - along_x) / um - 0.5
        jumps = np.abs(np.diff(column))
        breaks = jumps > 2.1 * per
        assert (jumps[~breaks] < 0.9).all()

        scan = dataclasses.replace(QUIET, motion=amount)
        shot = acquire.acquire(made, seed, scan, ["superficial"])
        picture = shot.linear["superficial"].astype(float)[amid]
        middle = (picture * row).sum(axis=1) / picture.sum(axis=1)
        np.testing.assert_allclose(middle, column[amid], atol=0.02 * per)

        found = labels(made, shot, ["superficial"], policies=False)
        line = found["centreline_superficial"] > 0
        rows, columns = np.nonzero(line)
        # the thinning of a line can take its last pixel, where it ends and where it breaks
        ends = {0, pixels - 1, *np.flatnonzero(breaks), *(1 + np.flatnonzero(breaks))}
        assert set(np.flatnonzero(~line.any(axis=1))) <= ends
        assert np.abs(columns - column[rows]).max() < 0.8
        expected = parts[seed] if amount else 1
        assert ndimage.label(line, eight)[1] == 1 + breaks.sum() == expected, seed

        of_volume = shot.record["volumes"][0]
        np.testing.assert_allclose(of_volume["offset_um"], walk, atol=1e-10)
        assert not (of_volume["events"] or of_volume["blinks"] or shot.record["strips"])
        assert not found["bright_lines"].any() and (found["dark_lines"] == 1.0).all()


# ----------------------------------------------------------------------------
# the order and the count of the draws
# ----------------------------------------------------------------------------
def test_every_part_of_a_plan_has_a_generator_of_its_own(watched: Made) -> None:
    """The events of a volume, its raises and the blinks are drawn from three generators
    of the stream of the plan, by the volume and the number of the part. The events take
    one number for their count and eight for each event, the raises two for every
    B-scan, a blink two: each by a call of a fixed size."""
    device, seed = T6, 70
    one = plan(device, seed, 0, 1.0, 2)
    assert len(one.events) >= 3

    assert [(stream, key) for stream, key, _ in watched] == [
        ("plan", (0, 0)),
        ("plan", (0, 1)),
        ("plan", (0, 2)),
    ]
    events, raises, blinks = (rng.calls for _, _, rng in watched)
    assert events == [("uniform", None)] + [("uniform", 8)] * len(one.events)
    assert raises == [("uniform", (device.b_scans, 2))]
    assert blinks == [("uniform", 2), ("uniform", 2)]

    # the second volume has events and raises of its own and no blink
    del watched[:]
    other = plan(device, seed, 1, 1.0, 2)
    assert [(stream, key) for stream, key, _ in watched] == [
        ("plan", (1, 0)),
        ("plan", (1, 1)),
    ]
    assert not other.blink.any() and other.blinks == ()
    assert watched[0][2].calls == [("uniform", None)] + [("uniform", 8)] * len(other.events)
    # and a scan without a blink makes no generator for one
    del watched[:]
    plan(device, seed, 0, 1.0, 0)
    assert [key for _, key, _ in watched] == [(0, 0), (0, 1)]


def test_a_drift_has_a_generator_of_its_own(watched: Made) -> None:
    """The drift of a volume takes two normal numbers for every B-scan by one call of a
    generator that no other part has, whatever the numbers of the drift and the motion of
    the scan are. A preset without a drift makes none, and neither does a scan without
    motion."""
    for volume, amount, numbers in ((0, 1.0, (2.0,)), (1, 0.1, (0.5, 4.0, 0.3))):
        del watched[:]
        plan(with_drift(A3, *numbers), 5, volume, amount, 0)
        assert [(stream, key) for stream, key, _ in watched] == [
            ("plan", (volume, 0)),
            ("plan", (volume, 1)),
            ("plan", (volume, 3)),
        ]
        assert watched[2][2].calls == [("normal", (A3.b_scans, 2))]
    del watched[:]
    plan(A3, 5, 0, 1.0, 0)
    plan(with_drift(A3, 2.0), 5, 0, 0.0, 0)
    assert [key for _, key, _ in watched] == [(0, 0), (0, 1), (0, 0), (0, 1)]


def test_the_seams_have_a_generator_of_their_own(watched: Made) -> None:
    """The seams of a volume take two uniform numbers for every B-scan by one call of a
    generator that no other part has, and two normal numbers for every B-scan by a second,
    whatever the numbers of the seams and the motion of the scan are. A preset without seams
    makes none, and neither does a scan without motion."""
    device = with_drift(dataclasses.replace(A3, a_scans=96, b_scans=64), 1.0)
    for volume, lines, amount, numbers in (
        (0, 64, 1.0, (0.1, (3.0, 9.0))),
        (1, 96, 0.1, (60.0, (0.0, 1.0), 1.0)),
    ):
        del watched[:]
        plan(with_seams(device, *numbers), 5, volume, amount, 0)
        assert [(stream, key) for stream, key, _ in watched] == [
            ("plan", (volume, 0)),
            ("plan", (volume, 1)),
            ("plan", (volume, 3)),
            ("plan", (volume, 4)),
        ]
        assert watched[3][2].calls == [("uniform", (lines, 2)), ("normal", (lines, 2))]
    del watched[:]
    plan(with_seams(device, 0.0, (3.0, 9.0), 0.5), 5, 0, 1.0, 0)
    plan(with_seams(device, 9.0, (3.0, 9.0), 0.5), 5, 0, 0.0, 0)
    assert [key for _, key, _ in watched] == [(0, 0), (0, 1), (0, 3), (0, 0), (0, 1)]


def test_the_strips_of_each_axis_and_the_texture_have_generators_of_their_own(
    watched: Made,
) -> None:
    device, seed = A3, 238
    drawn = strips_drawn(device, seed, 1.0)
    along = [sum(strip["axis"] == axis for strip in drawn) for axis in (0, 1)]
    assert min(along) >= 1

    assert [(stream, key) for stream, key, _ in watched] == [
        ("strips", (0, 0)),
        ("strips", (0, 1)),
    ]
    for (_, _, rng), count in zip(watched, along):
        assert rng.calls == [("uniform", None)] + [("uniform", 4)] * count

    del watched[:]
    for volume in (0, 1):
        texture((6, 9), seed, volume)
    assert [(stream, key) for stream, key, _ in watched] == [
        ("texture", (0, 0)),
        ("texture", (1, 0)),
    ]
    assert all(rng.calls == [("normal", (6, 9))] for _, _, rng in watched)


def test_the_streams_of_the_motion_are_those_of_the_instrument() -> None:
    assert {name: STREAMS[name] for name in STREAM_NUMBERS} == STREAM_NUMBERS
    # the numbers of a part are those of the generator of its stream and key
    lines, share, mean = T3.b_scans, T3.motion.raise_share, T3.motion.raise_mean
    two = generator_of(4, "plan", 1, 1).random((lines, 2))
    assert 0 < share < 1 and mean > 0
    assert same(
        plan(T3, 4, 1, 1.0, 0).rise[two[:, 0] < share],
        -mean * np.log(1 - two[two[:, 0] < share, 1]),
    )
    normals = generator_of(4, "texture", 1, 0).standard_normal((3, 5))
    sd = math.sqrt(math.log(1 + TEXTURE_CV**2))
    assert same(texture((3, 5), 4, 1), np.exp(sd * normals - sd**2 / 2))


def test_the_count_of_events_is_read_from_the_upper_tail_of_the_poisson_law(
    plant: Planting,
) -> None:
    """There are more than k events where the uniform number is below the probability of
    more than k: a scan has an event exactly where its number is below the probability
    of one, as an artifact of a scan is there where its number is below its rate."""
    mean = EVENT_RATE["triton_6mm"]
    for count in range(5):
        edge = more_than(count, mean)
        for uniform, expected in ((edge * (1 - 1e-9), count + 1), (edge * (1 + 1e-9), count)):
            made = plant({("plan", (0, 0)): [uniform]})
            assert len(plan(T6, 1, 0, 1.0, 0).events) == expected, (count, uniform)
            assert made["plan", (0, 0)].sizes == [None] + [8] * expected
    assert more_than(0, mean) == pytest.approx(1 - math.exp(-mean), rel=1e-12)
    # with twice the motion the mean is twice as large
    plant({("plan", (0, 0)): [0.5 * (more_than(2, 2 * mean) + more_than(3, 2 * mean))]})
    assert len(plan(T6, 1, 0, 2.0, 0).events) == 3
    # the least uniform number gives a count that ends, and the greatest gives none
    plant({("plan", (0, 0)): [0.0]})
    assert 100 < len(plan(T6, 1, 0, 1.0, 0).events) < 400
    plant({("plan", (0, 0)): [GREATEST]})
    assert plan(T6, 1, 0, 1.0, 0).events == ()


def test_a_planted_event_begins_on_the_b_scan_of_its_first_number(plant: Planting) -> None:
    lines, rate = T3.b_scans, T3.motion.event_rate
    least = T3.motion.hold_lines[0]
    assert least == UNDER_NOTICE["triton_3mm"]["motion.hold_lines"][0]
    assert lines == 320 and 0 < least <= 3
    for at, line in ((0.0, 2), (GREATEST, 317), (0.5, 160), (1.5 / 316, 3), (0.999, 317)):
        plant({("plan", (0, 0)): [uniform_for(1, rate), an_event(at=at, along_x=1.0)]})
        one = plan(T3, 0, 0, 1.0, 0)
        assert [event["line"] for event in one.events] == [line]
        # held for as few B-scans as the preset holds an event, from its own on
        assert np.flatnonzero(one.offset_um[:, 0]).tolist() == list(range(line, line + least))


def test_a_planted_event_has_the_line_of_its_second_number(plant: Planting) -> None:
    of, held = T3.motion, UNDER_NOTICE["triton_3mm"]
    dark_from, none_from = of.bright_share, of.bright_share + of.dark_share
    bright, dark = held["motion.bright_share"], held["motion.dark_share"]
    assert (dark_from, none_from) == (bright, pytest.approx(bright + dark))
    assert 0 < dark_from < none_from < 1
    assert of.dark_gain == held["motion.dark_gain"]
    kinds = (
        (0.0, "bright"),
        (float(np.nextafter(dark_from, 0)), "bright"),
        (dark_from, "dark"),
        (float(np.nextafter(none_from, 0)), "dark"),
        (none_from, "none"),
        (GREATEST, "none"),
    )
    for uniform, kind in kinds:
        numbers = an_event(kind=uniform, strength=0.25, gain=0.5)
        plant({("plan", (0, 0)): [uniform_for(1, of.event_rate), numbers]})
        one = plan(T3, 0, 0, 1.0, 0)
        (event,) = one.events
        assert event["kind"] == kind, uniform
        # a bright line has its strength and a dark one its gain, a quarter and half of
        # the way through their ranges; the other is as if there were no line
        strength = between(of.bright_strength, 0.25) if kind == "bright" else 0.0
        gain = between(of.dark_gain, 0.5) if kind == "dark" else 1.0
        assert event["strength"] == pytest.approx(strength, rel=1e-12)
        assert event["gain"] == pytest.approx(gain, rel=1e-12)
        assert event["width"] == (0 if kind == "none" else 1)
        assert one.bright[160] == event["strength"] and one.gain[160] == event["gain"]
        assert np.count_nonzero(one.bright) == (kind == "bright")
        assert np.count_nonzero(one.gain != 1.0) == (kind == "dark")
    # the shares of a preset may come to more than 1: then no event is without a line
    held = UNDER_NOTICE["triton_6mm"]
    both = held["motion.bright_share"] + held["motion.dark_share"]
    assert T6.motion.bright_share + T6.motion.dark_share == pytest.approx(both) and both > 1
    plant({("plan", (0, 0)): [uniform_for(1, T6.motion.event_rate), an_event(kind=GREATEST)]})
    assert plan(T6, 0, 0, 1.0, 0).events[0]["kind"] == "dark"


def test_a_planted_line_covers_two_b_scans_in_one_event_of_six(plant: Planting) -> None:
    for wide, width in ((0.0, 2), (float(np.nextafter(1 / 6, 0)), 2), (1 / 6, 1), (0.9, 1)):
        for kind, name in ((0.0, "bright"), (0.75, "dark")):
            numbers = an_event(kind=kind, strength=1.0, gain=0.0, wide=wide)
            plant({("plan", (0, 0)): [uniform_for(1, T3.motion.event_rate), numbers]})
            one = plan(T3, 0, 0, 1.0, 0)
            assert one.events[0]["width"] == width, wide
            lined = one.bright > 0 if name == "bright" else one.gain < 1
            assert np.flatnonzero(lined).tolist() == list(range(160, 160 + width))
            # the strongest line of the preset, and its darkest
            strongest, darkest = T3.motion.bright_strength[1], T3.motion.dark_gain[0]
            assert darkest == UNDER_NOTICE["triton_3mm"]["motion.dark_gain"][0]
            assert set(one.bright[lined]) == ({strongest} if name == "bright" else {0.0})
            assert set(one.gain[lined]) == ({1.0} if name == "bright" else {darkest})


def test_a_planted_event_displaces_the_eye_and_holds_it(plant: Planting) -> None:
    """The two numbers of a step are the displacement along x and along y, from the
    offset of the preset to the left and downward to as much to the right and upward,
    times the motion of the scan. The step is held from the B-scan of the event on."""
    offset_um, table = T3.motion.offset_um, UNDER_NOTICE["triton_3mm"]
    assert offset_um == table["motion.offset_um"] > 0
    least, most = limits = T3.motion.hold_lines
    assert limits == table["motion.hold_lines"] and 0 < least < most
    # of a case: the three numbers of its step and of its hold, and the step as a part of
    # the offset of the preset along x and along y. It is held for a whole number of
    # B-scans from the least of the preset to the greatest, each for as many of the
    # numbers as another: the least for the least number, the greatest for the greatest
    cases = (
        (0.75, 0.0, 0.0, (0.5, -1.0)),
        (0.0, 1.0, GREATEST, (-1.0, 1.0)),
        (0.5, 0.25, 0.35, (0.0, -0.5)),
        (0.125, 0.5, 0.95, (-0.75, 0.0)),
    )
    holds = [whole_between(limits, hold) for _, _, hold, _ in cases]
    assert holds[:2] == [least, most] and least < holds[2] < holds[3] <= most
    for (along_x, along_y, hold, step), held in zip(cases, holds):
        for amount in (1.0, 0.5, 3.0):
            numbers = an_event(at=0.5, along_x=along_x, along_y=along_y, hold=hold)
            plant(
                {("plan", (0, 0)): [uniform_for(1, T3.motion.event_rate * amount), numbers]}
            )
            one = plan(T3, 0, 0, amount, 0)
            (event,) = one.events
            expected = (step[0] * offset_um * amount, step[1] * offset_um * amount)
            assert event["step_um"] == pytest.approx(expected, abs=1e-12)
            assert event["hold"] == held and event["kind"] == "none"
            displaced = np.zeros((320, 2))
            displaced[160 : 160 + held] = expected
            assert same(one.offset_um, displaced)
    # an event near the end of a volume is held to its last B-scan
    plant(
        {
            ("plan", (0, 0)): [
                uniform_for(1, T3.motion.event_rate),
                an_event(at=GREATEST, along_x=1.0, hold=0.9),
            ]
        }
    )
    one = plan(T3, 0, 0, 1.0, 0)
    assert one.events[0]["hold"] == whole_between(limits, 0.9) > 3
    assert np.flatnonzero(one.offset_um[:, 0]).tolist() == [317, 318, 319]


def test_planted_events_that_meet_add_their_steps_and_keep_the_stronger_line(
    plant: Planting,
) -> None:
    def planned(*events: list[float]) -> Plan:
        plant({("plan", (0, 0)): [uniform_for(len(events), T3.motion.event_rate), *events]})
        return plan(T3, 0, 0, 1.0, 0)

    # two bright lines on one B-scan, the first two B-scans wide: their strengths lie at
    # 0.4 and at 0.8 of the way through the range of the preset
    weaker, stronger = (between(T3.motion.bright_strength, place) for place in (0.4, 0.8))
    one = planned(
        an_event(kind=0.0, strength=0.4, wide=0.0, along_x=0.75, hold=0.15),
        an_event(kind=0.0, strength=0.8, along_x=1.0, along_y=0.0, hold=0.35),
    )
    # they are held for the B-scans that their numbers give of those of the preset, the
    # first for fewer; the first steps half the offset of the preset to the right, the
    # second all of it to the right and downward, and where both are held the steps add
    offset_um, table = T3.motion.offset_um, UNDER_NOTICE["triton_3mm"]
    assert (offset_um, T3.motion.hold_lines, T3.motion.dark_gain) == (
        table["motion.offset_um"],
        table["motion.hold_lines"],
        table["motion.dark_gain"],
    )
    short, long = (whole_between(T3.motion.hold_lines, hold) for hold in (0.15, 0.35))
    assert [event["hold"] for event in one.events] == [short, long] and 0 < short < long
    assert one.bright[159:163].tolist() == pytest.approx([0.0, stronger, weaker, 0.0])
    displaced = np.zeros((320, 2))
    displaced[160 : 160 + long] = (offset_um, -offset_um)
    displaced[160 : 160 + short] += (0.5 * offset_um, 0.0)
    assert same(one.offset_um, displaced) and offset_um > 0
    # in the other order the stronger line stands as well
    other = planned(
        an_event(kind=0.0, strength=0.8, along_x=1.0, along_y=0.0, hold=0.35),
        an_event(kind=0.0, strength=0.4, wide=0.0, along_x=0.75, hold=0.15),
    )
    assert same(other.bright, one.bright) and same(other.offset_um, one.offset_um)
    # two dark lines multiply their gains, which lie at 0.3 and at 0.7 of the way
    # through the range of the preset
    first, second = (between(T3.motion.dark_gain, place) for place in (0.3, 0.7))
    dark = planned(an_event(kind=0.75, gain=0.3, wide=0.0), an_event(kind=0.75, gain=0.7))
    assert dark.gain[159:163].tolist() == pytest.approx([1.0, first * second, first, 1.0])
    assert not dark.bright.any() and 0 < first < second < 1
    # a bright line and a dark line on one B-scan are both there
    both = planned(an_event(kind=0.0, strength=1.0), an_event(kind=0.75, gain=0.0))
    strongest, darkest = T3.motion.bright_strength[1], T3.motion.dark_gain[0]
    assert (both.bright[160], both.gain[160]) == (strongest, darkest)
    # steps against each other leave the B-scans that have both where they were
    back = planned(an_event(along_x=1.0, hold=0.35), an_event(along_x=0.0, hold=0.15))
    assert np.flatnonzero(back.offset_um[:, 0]).tolist() == list(
        range(160 + short, 160 + long)
    )


def test_planted_raises(plant: Planting) -> None:
    """A B-scan is raised where the first of its two numbers is below the share of the
    preset times the motion of the scan, by an exponential number that is made of the
    second: -mean x ln(1 - u)."""
    of, held = T3.motion, UNDER_NOTICE["triton_3mm"]
    share, mean = of.raise_share, of.raise_mean
    assert (share, mean) == (held["motion.raise_share"], held["motion.raise_mean"])
    # the share is all of the B-scans from four times the motion on, and not at twice
    assert 0.25 <= share < 0.5 and mean > 0
    numbers = np.tile([GREATEST, 0.5], (320, 1))
    numbers[5] = (share / 3, 0.5)
    numbers[6] = (float(np.nextafter(share, 0)), 1 - math.exp(-2.0))
    numbers[7] = (share, 0.5)
    numbers[8] = (0.0, 0.0)
    numbers[9] = (2 * share / 3, GREATEST)
    raised = {}
    for amount in (1.0, 0.5, 2.0, 4.0, 0.0):
        made = plant({("plan", (0, 1)): [numbers]})
        raised[amount] = plan(T3, 0, 0, amount, 0).rise
        assert made["plan", (0, 1)].sizes == [(320, 2)]
    assert np.flatnonzero(raised[1.0]).tolist() == [5, 6, 9]
    assert raised[1.0][[5, 6, 8]].tolist() == pytest.approx(
        [mean * math.log(2), 2 * mean, 0.0]
    )
    assert raised[1.0][9] == pytest.approx(mean * 53 * math.log(2))
    # with half the motion half as many B-scans are raised, each by as much
    assert np.flatnonzero(raised[0.5]).tolist() == [5]
    assert raised[0.5][5] == raised[1.0][5]
    # with twice the motion twice as many
    assert np.flatnonzero(raised[2.0]).tolist() == [5, 6, 7, 9]
    # from the motion at which the share is all of them, every B-scan is raised
    assert np.count_nonzero(raised[4.0]) == 319 and raised[4.0][8] == 0.0
    assert raised[4.0][0] == pytest.approx(mean * math.log(2))
    assert not raised[0.0].any()
    # a preset without raises has none, whatever is drawn
    plant({("plan", (0, 1)): [(0.0, 0.5)]})
    assert A3.motion.raise_share == 0.0 and not plan(A3, 0, 0, 1.0, 0).rise.any()


def test_planted_blinks(plant: Planting) -> None:
    """A blink begins on a B-scan from the first to the one that has four after it, and
    is a whole number of B-scans long, from the least to the greatest of the preset."""
    least, most = limits = T3.motion.blink_lines
    assert limits == UNDER_NOTICE["triton_3mm"]["motion.blink_lines"] and 0 < least < most
    # of a case: its two numbers and the B-scan on which it begins. It is as many
    # B-scans long as its second number gives from the least of the preset to the
    # greatest: the least for the least number, the greatest for the greatest
    cases = (
        ((0.0, 0.0), 0),
        ((0.5, 0.55), 158),
        ((GREATEST, GREATEST), 315),
        ((GREATEST, 0.0), 315),
    )
    counts = [whole_between(limits, length) for (_, length), _ in cases]
    assert counts[::3] == [least, least] and counts[2] == most and least < counts[1] < most
    # the third is drawn beyond the last B-scan, and the fourth is not
    assert 315 + least <= 320 < 315 + most
    for (numbers, line), count in zip(cases, counts):
        made = plant({("plan", (0, 2)): [numbers]})
        one = plan(T3, 0, 0, 1.0, 1)
        assert one.blinks == ({"line": line, "lines": count},)
        # a band that is drawn beyond the last B-scan ends there
        covered = min(count, 320 - line)
        assert np.flatnonzero(one.blink).tolist() == list(range(line, line + covered))
        assert made["plan", (0, 2)].sizes == [2]
    # bands that meet are one band
    plant({("plan", (0, 2)): [(0.5, 0.55), (0.51, 0.0), (0.0, 0.0)]})
    one = plan(T3, 0, 0, 1.0, 3)
    assert [band["line"] for band in one.blinks] == [158, 161, 0]
    assert 161 < 158 + counts[1] and least < 158
    end = max(158 + counts[1], 161 + least)
    assert np.flatnonzero(one.blink).tolist() == [*range(least), *range(158, end)]


def test_planted_strips(plant: Planting) -> None:
    of, held = A3.motion, UNDER_NOTICE["angiovue_3mm"]
    along_rows, along_columns = of.strip_rate
    assert (of.strip_rate, of.offset_um, of.hold_lines) == (
        held["motion.strip_rate"],
        held["motion.offset_um"],
        held["motion.hold_lines"],
    )
    assert A3.b_scans == 304 and min(of.strip_rate) > 0
    # a strip is held as an event is: the first for the least B-scans of the preset, the
    # second for more of them and the third for the greatest
    offset_um, (least, most) = of.offset_um, of.hold_lines
    longer = whole_between(of.hold_lines, 0.35)
    assert offset_um > 0 and 0 < least < longer < most > 3
    assert whole_between(of.hold_lines, GREATEST) == most
    made = plant(
        {
            ("strips", (0, 0)): [
                uniform_for(2, along_rows),
                [0.0, 0.75, 0.0, 0.0],
                [0.0, 1.0, 0.5, 0.35],
            ],
            ("strips", (0, 1)): [
                uniform_for(1, along_columns),
                [GREATEST, 0.5, 0.25, GREATEST],
            ],
        }
    )
    rows, columns = strips(A3, 0, 1.0)
    assert made["strips", (0, 0)].sizes == [None, 4, 4]
    assert made["strips", (0, 1)].sizes == [None, 4]
    # two strips along the rows that begin on one row: the first steps half the offset
    # of the preset to the right and all of it downward, the second all of it to the
    # right, and their steps add where both are
    displaced = np.zeros((304, 2))
    displaced[2 : 2 + longer] = (offset_um, 0.0)
    displaced[2 : 2 + least] += (0.5 * offset_um, -offset_um)
    assert same(rows, displaced)
    assert np.flatnonzero(rows.any(axis=1)).tolist() == list(range(2, 2 + longer))
    # one along the columns, on the last column on which a strip begins: half the
    # offset downward, held to the last column
    assert np.flatnonzero(columns.any(axis=1)).tolist() == [301, 302, 303]
    assert columns[301].tolist() == pytest.approx([0.0, -0.5 * offset_um])

    plant(
        {
            ("strips", (0, 0)): [
                uniform_for(2, along_rows),
                [0.0, 0.75, 0.0, 0.0],
                [0.0, 1.0, 0.5, 0.35],
            ],
            ("strips", (0, 1)): [
                uniform_for(1, along_columns),
                [GREATEST, 0.5, 0.25, GREATEST],
            ],
        }
    )
    assert strips_drawn(A3, 0, 1.0) == (
        {"axis": 0, "line": 2, "step_um": (0.5 * offset_um, -offset_um), "hold": least},
        {"axis": 0, "line": 2, "step_um": (offset_um, 0.0), "hold": longer},
        {"axis": 1, "line": 301, "step_um": (0.0, -0.5 * offset_um), "hold": most},
    )


def test_planted_seams(plant: Planting) -> None:
    """A seam begins at a B-scan whose first number is below the share of the B-scans at which
    one does, and the B-scan after such a one has a seam as well where its own second number
    is below the share ``seam_again``, but not the one after that. The step there is the two
    normal numbers of the B-scan times the steps of the preset and the motion of the scan. It
    is whole at its own B-scan, and from each to the next the share ``drift_back`` of it is
    taken away; the steps of all seams add. The first B-scan has none before it to step from.
    And the mean of the volume is taken off."""
    lines, last = P3.b_scans, P3.b_scans - 1
    normals = np.random.default_rng(1).standard_normal((lines, 2))
    since = np.arange(lines)[:, None] - np.arange(lines)
    for amount, back in ((1.0, 0.0), (1.0, 0.1), (0.5, 0.1), (0.5, 1.0)):
        share, again = 12.0 * amount / lines, 0.5
        uniform = np.full((lines, 2), GREATEST)
        # one at the first B-scan, which moves nothing, and one after it
        uniform[0, 0] = uniform[1, 1] = 0.0
        # at either side of both shares, and after a B-scan at which none begins
        uniform[50, 0], uniform[51, 1] = math.nextafter(share, 0), math.nextafter(again, 0)
        uniform[52, 1] = 0.0
        uniform[100, 0], uniform[101, 1] = share, 0.0
        uniform[200, 0], uniform[201, 1] = 0.0, again
        # two that begin one after the other, with one more behind the second, and the last
        uniform[[250, 251, last], 0] = uniform[[251, 252], 1] = 0.0
        seams = [1, 50, 51, 200, 250, 251, 252, last]

        steps = np.zeros((lines, 2))
        steps[seams] = amount * np.array([3.0, 9.0]) * normals[seams]
        left = np.where(since >= 0, (1.0 - back) ** np.maximum(since, 0), 0.0)
        by_hand = left @ steps

        device = with_seams(with_drift(CALM, 0.0, 0.0, back), 12.0, (3.0, 9.0), again)
        made = plant({("plan", (0, 4)): [uniform, normals]})
        one = plan(device, 1, 0, amount, 0)
        assert made["plan", (0, 4)].sizes == [(lines, 2), (lines, 2)]
        np.testing.assert_allclose(one.offset_um, by_hand - by_hand.mean(axis=0), atol=1e-9)
        assert one.events == () and not one.bright.any() and (one.gain == 1.0).all()


# ----------------------------------------------------------------------------
# less motion: the first part of the same scan
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("name", NAMES)
def test_the_events_at_half_the_motion_are_the_first_events_of_the_whole(name: str) -> None:
    device = PRESETS[name]
    fewer = shared = 0
    for seed in range(SEEDS):
        for volume in range(device.volumes):
            half, whole, more = (
                plan(device, seed, volume, amount, 0).events for amount in (0.5, 1.0, 3.0)
            )
            assert len(half) <= len(whole) <= len(more), seed
            fewer += len(half) < len(whole)
            shared += len(half)
            for smaller, larger, ratio in ((half, whole, 0.5), (whole, more, 1 / 3)):
                for event, of_larger in zip(smaller, larger):
                    # on the same B-scans, with the same lines, held as long
                    for entry in ("line", "kind", "strength", "gain", "width", "hold"):
                        assert event[entry] == of_larger[entry], (seed, entry)
                    # and with steps that are smaller by the ratio of the two settings
                    assert event["step_um"] == pytest.approx(
                        tuple(ratio * step for step in of_larger["step_um"]), rel=1e-12
                    )
                    if ratio == 0.5:
                        assert event["step_um"] == tuple(
                            0.5 * step for step in of_larger["step_um"]
                        )
    # some scans keep events at half the motion, and some lose one
    assert shared >= 20 and fewer >= 20


@pytest.mark.parametrize("name", NAMES)
def test_the_strips_at_half_the_motion_are_the_first_strips_of_the_whole(name: str) -> None:
    device = PRESETS[name]
    fewer = shared = 0
    for seed in range(SEEDS):
        half, whole = (strips_drawn(device, seed, amount) for amount in (0.5, 1.0))
        for axis in (0, 1):
            of_half, of_whole = (
                [strip for strip in drawn if strip["axis"] == axis] for drawn in (half, whole)
            )
            assert len(of_half) <= len(of_whole)
            fewer += len(of_half) < len(of_whole)
            shared += len(of_half)
            for strip, of_larger in zip(of_half, of_whole):
                assert (strip["line"], strip["hold"]) == (
                    of_larger["line"],
                    of_larger["hold"],
                )
                assert strip["step_um"] == tuple(0.5 * step for step in of_larger["step_um"])
    if device.volumes == 2:
        assert shared >= 10 and fewer >= 10
    else:
        assert shared == fewer == 0


@pytest.mark.parametrize("name", ["triton_3mm", "triton_6mm"])
def test_the_b_scans_raised_at_half_the_motion_are_raised_at_the_whole_by_as_much(
    name: str,
) -> None:
    device = PRESETS[name]
    share = device.motion.raise_share
    for seed in range(40):
        half, whole, twice, far = (
            plan(device, seed, 0, amount, 0).rise for amount in (0.5, 1.0, 2.0, 50.0)
        )
        for smaller, larger in ((half, whole), (whole, twice), (twice, far)):
            raised = smaller > 0
            assert np.array_equal(smaller[raised], larger[raised]), seed
            assert not (raised & ~(larger > 0)).any()
        assert 0 < np.count_nonzero(half) < np.count_nonzero(whole) <= np.count_nonzero(twice)
        # from the motion at which the share is all B-scans, more motion raises no more
        assert np.count_nonzero(far) >= len(far) - 1
        if 2.0 * share >= 1:
            assert np.array_equal(twice, far)


@pytest.mark.parametrize("name", NAMES)
def test_without_motion_a_plan_has_its_blinks_and_nothing_else(name: str) -> None:
    device = PRESETS[name]
    for seed in range(30):
        for volume in (0, 1):
            one = plan(device, seed, volume, 0.0, 2)
            assert one.events == () and not one.offset_um.any() and not one.bright.any()
            assert (one.gain == 1.0).all() and not one.rise.any()
            assert one.blink.any() == (volume == 0) and len(one.blinks) == (
                2 if volume == 0 else 0
            )
            still = plan(device, seed, volume, 0.0, 0)
            assert not still.blink.any() and still.blinks == ()
        rows, columns = strips(device, seed, 0.0)
        assert not rows.any() and not columns.any() and strips_drawn(device, seed, 0.0) == ()
        assert rows.shape == columns.shape == (device.a_scans, 2)
    # -0.0 is no motion as well
    assert plan(device, 3, 0, -0.0, 0).events == ()


def test_a_blink_moves_no_event_and_no_raise() -> None:
    for device in (A3, T6):
        for seed in range(30):
            without, one, three = (plan(device, seed, 0, 2.0, blinks) for blinks in (0, 1, 3))
            for with_blinks in (one, three):
                assert with_blinks.events == without.events
                for name in ("offset_um", "bright", "gain", "rise"):
                    assert np.array_equal(getattr(with_blinks, name), getattr(without, name))
            # the blink of a scan with one is the first of a scan with three
            assert three.blinks[:1] == one.blinks and len(three.blinks) == 3
            assert not without.blink.any() and (one.blink <= three.blink).all()
            least, most = device.motion.blink_lines
            assert (least, most) == UNDER_NOTICE[device.name]["motion.blink_lines"]
            assert 0 < least <= one.blink.sum() <= most


def test_the_second_volume_has_no_blink() -> None:
    for seed in range(20):
        first, second = (plan(A6, seed, volume, 1.0, 2) for volume in (0, 1))
        assert first.blink.any() and len(first.blinks) == 2
        assert not second.blink.any() and second.blinks == ()
        # and it is the volume that it is without them
        assert same_plan(second, plan(A6, seed, 1, 1.0, 0))


def test_the_strips_of_the_two_axes_do_not_move_each_other() -> None:
    """The strips along the rows and those along the columns have a generator each: a
    device with more strips along the one axis, or with none, has the strips that it
    had along the other."""
    rates = A3.motion.strip_rate
    for seed in range(60):
        rows, columns = strips(A3, seed, 3.0)
        for axis, other_rate in ((0, 0.0), (0, 4.0), (1, 0.0), (1, 4.0)):
            changed = list(rates)
            changed[1 - axis] = other_rate
            device = dataclasses.replace(
                A3, motion=dataclasses.replace(A3.motion, strip_rate=tuple(changed))
            )
            kept = strips(device, seed, 3.0)[axis]
            assert np.array_equal(kept, (rows, columns)[axis]), (seed, axis)
    assert sum(len(strips_drawn(A3, seed, 3.0)) for seed in range(60)) > 40


def test_the_volumes_the_strips_and_the_texture_do_not_move_each_other() -> None:
    """Every part of the motion of a scan has numbers of its own: a preset without
    events has the strips and the raises that it had, and the two volumes of a scan
    have events of their own."""
    calm = dataclasses.replace(T6, motion=dataclasses.replace(T6.motion, event_rate=0.0))
    for seed in range(20):
        assert np.array_equal(
            plan(calm, seed, 0, 1.0, 1).rise, plan(T6, seed, 0, 1.0, 1).rise
        )
        assert plan(calm, seed, 0, 1.0, 1).blinks == plan(T6, seed, 0, 1.0, 1).blinks
    without_events = dataclasses.replace(
        A3, motion=dataclasses.replace(A3.motion, event_rate=0.0)
    )
    assert strips_drawn(without_events, 238, 1.0) == strips_drawn(A3, 238, 1.0) != ()
    # the events of the two volumes of a scan are not the same events
    both = [
        [plan(A6, seed, volume, 6.0, 0).events for volume in (0, 1)] for seed in range(20)
    ]
    with_events = [(first, second) for first, second in both if first and second]
    assert len(with_events) >= 15
    assert all(first != second for first, second in with_events)
    assert all(first[0]["line"] != second[0]["line"] for first, second in with_events)
    assert not np.array_equal(texture((8, 8), 3, 0), texture((8, 8), 3, 1))
    assert not np.array_equal(texture((8, 8), 3, 0), texture((8, 8), 4, 0))


# ----------------------------------------------------------------------------
# rates, shares and sizes
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("name", NAMES)
def test_the_events_of_a_volume_come_at_the_rate_of_the_preset(name: str) -> None:
    device = PRESETS[name]
    rate = EVENT_RATE[name]
    assert device.motion.event_rate == rate
    for volume in range(device.volumes):
        for amount in (1.0, 0.5):
            counts = [
                len(plan(device, seed, volume, amount, 0).events) for seed in range(SEEDS)
            ]
            mean = rate * amount
            # a Poisson number: within three standard errors of its mean, and with a
            # variance about as large as its mean
            assert abs(np.mean(counts) - mean) < 3 * math.sqrt(mean / SEEDS), (volume, amount)
            assert 0.5 * mean < np.var(counts) < 1.6 * mean
            # a scan has an event with the probability of one or more
            with_one = np.mean(np.array(counts) > 0)
            chance = 1 - math.exp(-mean)
            assert abs(with_one - chance) < 3 * standard_error(chance, SEEDS)


@pytest.mark.parametrize("name", ["angiovue_3mm", "angiovue_6mm_hd"])
def test_the_strips_of_a_picture_come_at_the_rates_of_the_preset(name: str) -> None:
    """Along the columns as well as along the rows: a device with two volumes has strips
    along both, each at a rate of its own."""
    device = PRESETS[name]
    counts = np.zeros((SEEDS, 2))
    for seed in range(SEEDS):
        for strip in strips_drawn(device, seed, 1.0):
            counts[seed, strip["axis"]] += 1
    for axis, rate in enumerate(STRIP_RATE[name]):
        assert rate > 0
        assert abs(counts[:, axis].mean() - rate) < 3 * math.sqrt(rate / SEEDS), axis
    # and with ten times the motion ten times as many
    more = sum(len(strips_drawn(device, seed, 10.0)) for seed in range(SEEDS)) / SEEDS
    total = 10 * sum(STRIP_RATE[name])
    assert abs(more - total) < 3 * math.sqrt(total / SEEDS)


@pytest.mark.parametrize("name", NAMES)
def test_the_lines_of_the_events_come_in_the_shares_of_the_preset(name: str) -> None:
    device = PRESETS[name]
    of = device.motion
    events = events_of(device, range(100), 20.0)
    count = len(events)
    assert count > 500
    kinds = [event["kind"] for event in events]
    bright = of.bright_share
    dark = min(of.dark_share, 1 - bright)
    for kind, share in (("bright", bright), ("dark", dark), ("none", 1 - bright - dark)):
        found = kinds.count(kind) / count
        if share < 1e-9 or share > 1 - 1e-9:
            assert found == round(share), kind
        else:
            assert abs(found - share) < 3 * standard_error(share, count), kind
    lined = [event for event in events if event["kind"] != "none"]
    if lined:
        wide = sum(event["width"] == 2 for event in lined) / len(lined)
        assert abs(wide - 1 / 6) < 3 * standard_error(1 / 6, len(lined))
        assert {event["width"] for event in lined} == {1, 2}
    assert {event["width"] for event in events if event["kind"] == "none"} <= {0}
    # the strength of a bright line and the gain of a dark one lie in their ranges,
    # and the others are those of no line
    for event in events:
        low, high = of.bright_strength if event["kind"] == "bright" else (0.0, 0.0)
        assert low <= event["strength"] <= high
        low, high = of.dark_gain if event["kind"] == "dark" else (1.0, 1.0)
        assert low <= event["gain"] <= high
    strengths = [event["strength"] for event in events if event["kind"] == "bright"]
    if strengths:
        middle = sum(of.bright_strength) / 2
        spread = (of.bright_strength[1] - of.bright_strength[0]) / math.sqrt(12)
        assert abs(np.mean(strengths) - middle) < 3 * spread / math.sqrt(len(strengths))


@pytest.mark.parametrize("name", NAMES)
def test_the_places_the_steps_and_the_holds_of_the_events(name: str) -> None:
    device = PRESETS[name]
    of = device.motion
    amount = 20.0
    events = events_of(device, range(100), amount)
    count, lines = len(events), device.b_scans
    places = np.array([event["line"] for event in events])
    # on every B-scan but the two at either end, each as likely as another
    assert places.min() >= 2 and places.max() <= lines - 3
    assert places.min() < 12 and places.max() > lines - 13
    spread = (lines - 4) / math.sqrt(12)
    assert abs(places.mean() - (lines - 1) / 2) < 3 * spread / math.sqrt(count)
    # held for the B-scans of the preset, from the least to the greatest, each number
    # as often as another
    holds = np.array([event["hold"] for event in events])
    least, most = of.hold_lines
    assert (least, most) == HOLD_LINES[name] and 0 < least < most
    assert sorted(set(holds.tolist())) == list(range(least, most + 1))
    share = 1 / (most - least + 1)
    for hold in range(least, most + 1):
        assert abs(np.mean(holds == hold) - share) < 3.5 * standard_error(share, count), hold
    # a step lies within the offset of the preset times the motion, along either axis,
    # and is as often to the one side as to the other
    steps = np.array([event["step_um"] for event in events])
    limit = of.offset_um * amount
    assert np.abs(steps).max() <= limit and np.abs(steps).max() > 0.98 * limit
    for axis in (0, 1):
        assert abs(steps[:, axis].mean()) < 3 * limit / math.sqrt(3 * count), axis
        assert np.std(steps[:, axis]) == pytest.approx(limit / math.sqrt(3), rel=0.08)
    assert abs(np.corrcoef(steps.T)[0, 1]) < 3 / math.sqrt(count)


@pytest.mark.parametrize("name", NAMES)
def test_the_raises_are_exponential_numbers_on_a_share_of_the_b_scans(name: str) -> None:
    device = PRESETS[name]
    share, mean = device.motion.raise_share, device.motion.raise_mean
    raises = np.concatenate([plan(device, seed, 0, 1.0, 0).rise for seed in range(60)])
    if share == 0:
        assert not raises.any() and name not in ("triton_3mm", "triton_6mm")
        return
    held = UNDER_NOTICE[name]
    assert (share, mean) == (held["motion.raise_share"], held["motion.raise_mean"])
    raised = raises[raises > 0]
    assert abs(len(raised) / len(raises) - share) < 3 * standard_error(share, len(raises))
    # an exponential number has a standard deviation as large as its mean, and a median
    # of ln 2 times it
    assert abs(raised.mean() - mean) < 3 * mean / math.sqrt(len(raised))
    assert raised.std() == pytest.approx(mean, rel=0.05)
    assert np.median(raised) == pytest.approx(mean * math.log(2), rel=0.05)
    assert raises.min() == 0.0


def test_the_blinks_lie_where_the_rule_puts_them() -> None:
    device = P6
    lines = device.b_scans
    bands = [band for seed in range(300) for band in plan(device, seed, 0, 1.0, 2).blinks]
    assert len(bands) == 600
    starts = np.array([band["line"] for band in bands])
    lengths = np.array([band["lines"] for band in bands])
    assert starts.min() >= 0 and starts.max() <= lines - 5
    assert starts.min() < 8 and starts.max() > lines - 13
    assert sorted(set(lengths.tolist())) == list(range(3, 13))
    assert abs(lengths.mean() - 7.5) < 3 * math.sqrt(99 / 12 / 600)
    assert abs(starts.mean() - (lines - 5) / 2) < 3 * (lines - 4) / math.sqrt(12 * 600)


def test_a_device_without_lines_has_displacements_alone() -> None:
    """The presets of PLEX Elite have no bright and no dark line and raise no B-scan: an
    event of theirs is a displacement that is held, and nothing else."""
    for device in (P3, P6):
        assert (device.motion.bright_share, device.motion.dark_share) == (0.0, 0.0)
        for seed in range(40):
            one = plan(device, seed, 0, 5.0, 0)
            assert {event["kind"] for event in one.events} <= {"none"}
            assert not one.bright.any() and (one.gain == 1.0).all() and not one.rise.any()
        assert (
            sum(bool(plan(device, seed, 0, 5.0, 0).offset_um.any()) for seed in range(40))
            > 30
        )


# ----------------------------------------------------------------------------
# the record of a plan
# ----------------------------------------------------------------------------
def a_plan(lines: int = 6, **changed: Any) -> Plan:
    """A plan that is made by hand, of a volume in which nothing happens unless a field
    is given."""
    fields: dict[str, Any] = {
        "offset_um": np.zeros((lines, 2)),
        "bright": np.zeros(lines),
        "gain": np.ones(lines),
        "rise": np.zeros(lines),
        "blink": np.zeros(lines, dtype=bool),
        "events": (),
    }
    return Plan(**{**fields, **changed})


def test_a_plan_cannot_be_changed() -> None:
    for one in (plan(T6, 70, 0, 1.0, 2), a_plan()):
        assert dataclasses.is_dataclass(one)
        assert [field.name for field in dataclasses.fields(one)] == [
            "offset_um",
            "bright",
            "gain",
            "rise",
            "blink",
            "events",
            "blinks",
        ]
        with pytest.raises(dataclasses.FrozenInstanceError):
            one.bright = np.ones(3)  # type: ignore[misc]
        for array in arrays_of(one):
            assert not array.flags.writeable
            with pytest.raises(ValueError, match="read-only"):
                array[0] = 1
        assert isinstance(one.events, tuple) and isinstance(one.blinks, tuple)
        assert one.offset_um.dtype == one.bright.dtype == one.gain.dtype == one.rise.dtype
        assert one.offset_um.dtype == np.float64 and one.blink.dtype == np.bool_
    assert repr(plan(T6, 70, 0, 1.0, 2)) == "Plan(b_scans=320, events=4, blinks=2)"
    assert a_plan().blinks == ()


def test_a_plan_keeps_copies_of_what_it_is_made_of() -> None:
    bright = [0, 1, 0, 0, 0, 0]
    offset = np.zeros((6, 2), dtype=np.float32)
    events = [{"line": 1, "kind": "bright"}]
    one = a_plan(
        bright=bright, offset_um=offset, events=events, blinks=[{"line": 0, "lines": 3}]
    )

    offset[2] = 5.0
    events[0]["line"] = 4
    events.append({"line": 2})

    assert one.bright.tolist() == [0.0, 1.0, 0.0, 0.0, 0.0, 0.0] and not one.offset_um.any()
    assert one.events == ({"line": 1, "kind": "bright"},)
    assert one.blinks == ({"line": 0, "lines": 3},)
    # whole numbers are taken as the numbers that they are
    assert a_plan(gain=np.ones(6, dtype=np.int8)).gain.dtype == np.float64
    # an array of the kind that a plan keeps is copied as well, and stays its owner's
    gain, blink = np.ones(6), np.zeros(6, dtype=bool)
    two = np.zeros((6, 2))
    kept = a_plan(gain=gain, blink=blink, offset_um=two)
    gain[1], blink[2], two[3] = 0.5, True, 7.0
    assert (kept.gain == 1.0).all() and not kept.blink.any() and not kept.offset_um.any()
    assert gain.flags.writeable and blink.flags.writeable and two.flags.writeable


@pytest.mark.parametrize(
    "changed, message",
    [
        (
            {"offset_um": np.zeros(6)},
            r"'offset_um' of a Plan takes an array of the shape \(B-scans, 2\)",
        ),
        ({"offset_um": np.zeros((6, 3))}, r"'offset_um' of a Plan .* got \(6, 3\)"),
        (
            {"offset_um": np.zeros((6, 2), dtype=bool)},
            r"'offset_um' of a Plan .* the type bool",
        ),
        ({"bright": np.zeros(5)}, r"'bright' of a Plan .*shape \(6,\) with a strength"),
        ({"gain": np.ones((6, 1))}, r"'gain' of a Plan .* got one of the shape \(6, 1\)"),
        ({"rise": np.array(["a"] * 6)}, r"'rise' of a Plan .* with a raise"),
        ({"blink": np.zeros(6)}, r"'blink' of a Plan .* with True or False .* float64"),
        (
            {"blink": np.zeros(7, dtype=bool)},
            r"'blink' of a Plan .* got one of the shape \(7,\)",
        ),
        ({"bright": np.full(6, np.nan)}, "'bright' of a Plan takes finite numbers"),
        (
            {"offset_um": np.full((6, 2), np.inf)},
            "'offset_um' of a Plan takes finite numbers",
        ),
        ({"gain": [1, 1, 1, None, 1, 1]}, "'gain' of a Plan"),
    ],
)
def test_a_plan_refuses_arrays_of_another_shape_or_kind(
    changed: dict[str, Any], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        a_plan(**changed)


# ----------------------------------------------------------------------------
# the shift of every A-scan: one convention for a displacement
# ----------------------------------------------------------------------------
def a_grid(a_scans: int = 125, field_mm: float = 1.0) -> Grid:
    """The grids of a small pattern: with 125 A-scans over 1 mm a fine pixel is 2 um."""
    return Grid(centre_mm=(0.3, -0.2), field_mm=field_mm, a_scans=a_scans, k_top=0, cells=1)


def no_strips(lines: int) -> tuple[np.ndarray, np.ndarray]:
    return np.zeros((lines, 2)), np.zeros((lines, 2))


def places_of_the_fine_grid(grid: Grid) -> tuple[np.ndarray, np.ndarray]:
    """x and y of the centre of every fine pixel of a grid, mm in the frame of the eye:
    column 0 has the smallest x and row 0 the greatest y."""
    fine_mm = grid.fine_um / 1000.0
    along = (np.arange(grid.side_px) - BESIDE_THE_FIELD + 0.5) * fine_mm
    x = grid.centre_mm[0] - grid.field_mm / 2 + along
    y = grid.centre_mm[1] + grid.field_mm / 2 - along
    return np.broadcast_to(x[None, :], grid.shape), np.broadcast_to(y[:, None], grid.shape)


def read_through(fine_map: np.ndarray, shift: np.ndarray) -> np.ndarray:
    """A map of the fine grid as the A-scans of a volume read it through their shifts,
    by the convention: the A-scan in row i and column j has its centre on the corner of
    the fine rows 32 + 4 i + 1 and + 2 and of the fine columns 32 + 4 j + 1 and + 2, and
    with the shift (sx, sy) it reads the mean of the four fine pixels that meet sx fine
    columns to the right of that corner and sy fine rows above it."""
    rows, columns = np.indices(shift.shape[:2])
    r = BESIDE_THE_FIELD + FINE_PER_A_SCAN * rows + 1 - shift[..., 1]
    c = BESIDE_THE_FIELD + FINE_PER_A_SCAN * columns + 1 + shift[..., 0]
    return 0.25 * (
        fine_map[r, c] + fine_map[r + 1, c] + fine_map[r, c + 1] + fine_map[r + 1, c + 1]
    )


def test_an_a_scan_reads_the_place_of_the_eye_that_its_displacement_names() -> None:
    """A displacement is given in um in the frame of the eye, x towards the right of a
    picture and y towards its top. With an offset of one fine pixel along x an A-scan
    reads one fine column to the right, with one along y one fine row up: a positive dy
    is a smaller row. So an A-scan that is displaced by (dx, dy) reads the place of the
    eye that lies dx to the right of its own and dy above it."""
    grid = a_grid()
    f = grid.fine_um
    assert f == 2.0
    x_mm, y_mm = places_of_the_fine_grid(grid)
    own_x, own_y = np.meshgrid(grid.x_mm(), grid.y_mm())
    at_rest = np.zeros((125, 125, 2), dtype=np.int64)
    # without a displacement an A-scan reads its own place
    assert same(read_through(x_mm, at_rest), own_x) and same(
        read_through(y_mm, at_rest), own_y
    )
    assert own_x[0, 0] < own_x[0, 1] and own_y[0, 0] > own_y[1, 0]

    for step, (sx, sy) in (
        ((f, 0.0), (1, 0)),
        ((0.0, f), (0, 1)),
        ((-3 * f, 2 * f), (-3, 2)),
    ):
        offset = np.zeros((125, 2))
        offset[40] = step
        moved, cut = shifts(grid, 0, offset, no_strips(125), 24)
        assert moved.shape == (125, 125, 2) and moved.dtype == np.int64
        assert cut.shape == (125, 125) and cut.dtype == np.bool_ and not cut.any()
        # the A-scans of B-scan 40 have the shift, and no other has one
        assert (moved[40] == (sx, sy)).all() and not np.delete(moved, 40, axis=0).any()
        read_x, read_y = read_through(x_mm, moved), read_through(y_mm, moved)
        assert same(read_x[40], own_x[40] + step[0] / 1000.0)
        assert same(read_y[40], own_y[40] + step[1] / 1000.0)
        assert same(np.delete(read_x, 40, axis=0), np.delete(own_x, 40, axis=0))
    # one fine column to the right is a greater x, and one fine row up a greater y
    assert x_mm[0, 1] > x_mm[0, 0] and y_mm[0, 0] > y_mm[1, 0]


def test_the_b_scans_of_the_first_volume_are_rows_and_those_of_the_second_columns() -> None:
    grid = a_grid(20)
    offset = np.zeros((20, 2))
    offset[3] = (4 * grid.fine_um, -2 * grid.fine_um)
    of_rows, _ = shifts(grid, 0, offset, no_strips(20), 24)
    of_columns, _ = shifts(grid, 1, offset, no_strips(20), 24)

    assert (of_rows[3, :] == (4, -2)).all() and not np.delete(of_rows, 3, axis=0).any()
    assert (of_columns[:, 3] == (4, -2)).all() and not np.delete(of_columns, 3, axis=1).any()
    # the displacement is the same displacement of the eye in both: along x and along y
    assert np.array_equal(of_columns, of_rows.transpose(1, 0, 2))


def test_a_strip_displaces_both_volumes_alike() -> None:
    """A strip belongs to the merged picture: a run of rows, or of columns, that is
    displaced in each volume, whichever way that volume scans."""
    grid = a_grid(20)
    f = grid.fine_um
    rows, columns = no_strips(20)
    rows[5:8] = (3 * f, 0.0)
    columns[11] = (0.0, -2 * f)
    still = np.zeros((20, 2))
    first, _ = shifts(grid, 0, still, (rows, columns), 24)
    second, _ = shifts(grid, 1, still, (rows, columns), 24)

    assert np.array_equal(first, second)
    expected = np.zeros((20, 20, 2), dtype=np.int64)
    expected[5:8, :, 0] = 3
    expected[:, 11, 1] = -2
    assert np.array_equal(first, expected) and (first[6, 11] == (3, -2)).all()
    # with an offset of a B-scan the two volumes differ, in that B-scan alone
    offset = np.zeros((20, 2))
    offset[6] = (f, f)
    first, _ = shifts(grid, 0, offset, (rows, columns), 24)
    second, _ = shifts(grid, 1, offset, (rows, columns), 24)
    assert (first[6, 11] == (4, -1)).all() and (second[6, 11] == (3, -2)).all()
    assert (second[5, 6] == (4, 1)).all() and (first[5, 6] == (3, 0)).all()


def test_an_offset_and_two_strips_are_added_in_um_and_rounded_once() -> None:
    grid = a_grid()
    f = grid.fine_um
    for part, together in ((0.2, 1), (0.6, 2), (-0.2, -1), (-0.6, -2), (0.4, 1)):
        offset = np.zeros((125, 2))
        rows, columns = no_strips(125)
        offset[30] = rows[30] = columns[70] = (part * f, -part * f)
        moved, _ = shifts(grid, 0, offset, (rows, columns), 24)
        # where all three meet their sum is rounded, not each of them
        assert tuple(moved[30, 70]) == (together, -together), part
        assert together != 3 * round(part)
        # where two meet, and where one stands alone
        assert moved[30, 0, 0] == round(2 * part) and moved[0, 70, 0] == round(part)
        assert not moved[0, 0].any()
    # the sum is limited, not its parts: two displacements against each other, each
    # beyond the reach, leave an A-scan within it
    offset = np.zeros((125, 2))
    rows, columns = no_strips(125)
    offset[30] = (30 * f, 0.0)
    columns[70] = (-10 * f, 0.0)
    moved, cut = shifts(grid, 0, offset, (rows, columns), 24)
    assert moved[30, 70, 0] == 20 and not cut[30, 70]
    assert moved[30, 0, 0] == 24 and cut[30, 0] and moved[0, 70, 0] == -10


def test_a_half_is_rounded_to_the_even_number() -> None:
    """The sum is rounded with ``numpy.rint``: a displacement of half a fine pixel is
    none, and one of a fine pixel and a half is two."""
    grid = a_grid()
    f = grid.fine_um
    halves = np.array([0.5, 1.5, 2.5, 3.5, -0.5, -1.5, -2.5, 0.49, 0.51, 1.49, -0.51, 23.5])
    offset = np.zeros((125, 2))
    offset[: len(halves), 0] = halves * f
    offset[: len(halves), 1] = -halves * f
    moved, cut = shifts(grid, 0, offset, no_strips(125), 24)

    rounded = [0, 2, 2, 4, 0, -2, -2, 0, 1, 1, -1, 24]
    assert moved[: len(halves), 0, 0].tolist() == rounded == np.rint(halves).tolist()
    assert moved[: len(halves), 0, 1].tolist() == [-number for number in rounded]
    assert not cut.any()
    # whole numbers of numpy, and no negative zero among them
    assert moved.dtype == np.int64 and not np.signbit(moved[4, 0, 0])


def test_no_shift_is_beyond_the_reach_and_the_a_scans_that_were_cut_are_marked() -> None:
    grid = a_grid(40)
    f = grid.fine_um
    offset = np.zeros((40, 2))
    offset[2] = (24 * f, 0.0)
    offset[3] = (25 * f, 0.0)
    offset[4] = (0.0, -24.4 * f)
    offset[5] = (0.0, -24.6 * f)
    offset[6] = (100 * f, -100 * f)
    offset[7] = (1e300, 0.0)
    for reach in (24, 16, 1, 0):
        moved, cut = shifts(grid, 0, offset, no_strips(40), reach)
        assert np.abs(moved).max() == reach
        asked = np.rint(offset / f)
        assert np.array_equal(moved[:, 0], np.clip(asked, -reach, reach).astype(int))
        # the mark says that the reach cut the shift of the A-scan along x or along y
        beyond = (np.abs(asked) > reach).any(axis=1)
        assert np.array_equal(cut, np.broadcast_to(beyond[:, None], (40, 40)))
    moved, cut = shifts(grid, 0, offset, no_strips(40), 24)
    assert cut[:, 0].tolist() == [False] * 3 + [True, False, True, True, True] + [False] * 32
    assert moved[6, 0].tolist() == [24, -24] and moved[7, 0].tolist() == [24, 0]

    # and so for the plans and strips of scans with much motion, out of focus
    cut_somewhere = 0
    for device in (A3, T3, P6):
        grid = Grid((0.0, 0.0), device.field_mm, device.a_scans, 0, 1)
        reach = REACH_OUT_OF_FOCUS[device.name]
        for seed in range(6):
            both = strips(device, seed, 6.0)
            for volume in range(device.volumes):
                one = plan(device, seed, volume, 6.0, 0)
                moved, cut = shifts(grid, volume, one.offset_um, both, reach)
                assert np.abs(moved).max() <= reach
                along = (
                    one.offset_um[:, None, :] if volume == 0 else one.offset_um[None, :, :]
                )
                asked = np.rint(
                    (along + both[0][:, None, :] + both[1][None, :, :]) / grid.fine_um
                )
                assert np.array_equal(cut, (np.abs(asked) > reach).any(axis=-1))
                assert np.array_equal(moved[~cut], asked[~cut].astype(int))
                cut_somewhere += bool(cut.any())
    assert cut_somewhere >= 5


@pytest.mark.parametrize(
    "changed, message",
    [
        ({"volume": 2}, "A scan has the volumes 0 and 1; got 2"),
        ({"volume": True}, "A scan has the volumes 0 and 1; got True"),
        ({"volume": -1}, "A scan has the volumes 0 and 1"),
        (
            {"offset_um": np.zeros((19, 2))},
            r"offset_um takes an array of the shape \(20, 2\)",
        ),
        ({"offset_um": np.zeros(20)}, r"offset_um takes .* got one of the shape \(20,\)"),
        ({"offset_um": np.zeros((1, 2))}, "offset_um takes an array"),
        ({"offset_um": np.zeros((20, 2), dtype=bool)}, "offset_um takes .* the type bool"),
        ({"strips": (np.zeros((20, 2)), np.zeros((21, 2)))}, r"strips\[1\] takes an array"),
        ({"strips": (np.zeros((20, 3)), np.zeros((20, 2)))}, r"strips\[0\] takes an array"),
        ({"strips": np.zeros((20, 2))}, "strips takes two arrays"),
        ({"strips": (np.zeros((20, 2)),)}, "strips takes two arrays"),
        (
            {"reach": -1},
            "reach of a displacement is a whole number of fine pixels, 0 or more",
        ),
        ({"reach": 2.0}, "reach of a displacement is a whole number"),
        ({"reach": True}, "reach of a displacement is a whole number"),
        ({"offset_um": np.full((20, 2), np.nan)}, "is a finite number of um"),
        ({"offset_um": np.full((20, 2), np.inf)}, "is a finite number of um"),
    ],
)
def test_shifts_refuses_what_would_give_a_wrong_array_without_a_word(
    changed: dict[str, Any], message: str
) -> None:
    given: dict[str, Any] = {
        "grid": a_grid(20),
        "volume": 0,
        "offset_um": np.zeros((20, 2)),
        "strips": no_strips(20),
        "reach": 24,
    }
    assert not shifts(**given)[0].any()
    with pytest.raises(ValueError, match=message):
        shifts(**{**given, **changed})


def test_displacements_that_are_finite_and_beyond_all_numbers_together_are_refused() -> None:
    offset = np.full((20, 2), 1e308)
    rows, columns = np.full((20, 2), 1e308), np.zeros((20, 2))
    with pytest.raises(ValueError, match="is a finite number of um"):
        shifts(a_grid(20), 0, offset, (rows, columns), 24)
    # lists are taken as the arrays that they are, and whole numbers as numbers
    grid = a_grid(20, field_mm=0.16)
    assert grid.fine_um == pytest.approx(2.0)
    moved, _ = shifts(grid, 1, [[2, 0]] * 20, ([[0, 0]] * 20, [[0, -4]] * 20), 24)
    assert (moved == (1, -2)).all()


# ----------------------------------------------------------------------------
# the reach of a displacement
# ----------------------------------------------------------------------------
def out_of_focus(device: Preset, defocus_um: float) -> float:
    """The width of the beam of a scan that is out of focus, um."""
    return acquire.beam_um(device, dataclasses.replace(QUIET, defocus_um=defocus_um))


def end_of_the_beam(device: Preset, beam_fwhm_um: float, volume: int = 0) -> int:
    """How far from a lumen the beam step still finds it, in fine pixels along the fast
    axis of a volume: the step is given one fine column of lumen, across the fast axis,
    and the columns in which it finds lumen are counted."""
    across, along = acquire.beam_sigmas_px(device, beam_fwhm_um)
    cover = np.zeros((161, 161), dtype=np.uint8)
    cover[:, 80] = 255
    if volume == 1:
        cover, sigma_px = cover.T.copy(), (along, across)
    else:
        sigma_px = (across, along)
    looks = np.full(cover.shape, 100, dtype=np.uint8)
    _, lumen, _ = acquire.cell_under_beam(Cell(cover, cover, looks), sigma_px, 0.32)
    found = np.flatnonzero(lumen.any(axis=0 if volume == 0 else 1))
    assert found[0] > 0 and found[-1] < 160 and 80 - found[0] == found[-1] - 80
    return int(found[-1] - 80)


@pytest.mark.parametrize("name", list(REACH_OUT_OF_FOCUS))
def test_the_reach_of_a_preset_in_focus_and_out_of_focus(name: str) -> None:
    """Twenty-four fine pixels for every scan in focus. A scan that is out of focus has a
    wider beam, which needs more of the fine grid beyond the field: with the strongest
    defocus that is drawn the reach is 16 to 23 fine pixels."""
    device = PRESETS[name]
    assert reach_px(device, device.beam_fwhm_um) == REACH_IN_FOCUS == 24
    assert reach_px(device, out_of_focus(device, 0.0)) == 24
    blurred = out_of_focus(device, STRONGEST_DEFOCUS_UM)
    assert blurred == pytest.approx(math.hypot(8.6, 20.0))
    assert reach_px(device, blurred) == REACH_OUT_OF_FOCUS[name]
    assert isinstance(reach_px(device, blurred), int)
    # which is still more than the largest step of one event of the preset
    largest_step_px = device.motion.offset_um / (1000 * device.field_mm / device.a_scans / 4)
    assert largest_step_px < REACH_OUT_OF_FOCUS[name]


@pytest.mark.parametrize("name", NAMES)
def test_the_reach_takes_the_end_of_the_beam_from_the_step_that_lays_it(name: str) -> None:
    """The reach is the fine pixels beside the field less those over which the beam is
    laid, and 24 at the most. The end of the beam is asked of the beam step here, with a
    lumen of the test's own, and no end is computed by a formula: for the first preset
    out of focus by 20 um a formula gives 15.995 fine pixels before it is cut to a whole
    number, and two ways of computing it could fall on either side of 16. The preset
    that was matched to published pictures has a beam of its own, and its reach is the
    same difference; and of a preset with a wider beam it is at no focus longer."""
    device = PRESETS[name]
    wider = dataclasses.replace(device, beam_fwhm_um=device.beam_fwhm_um + 5.0)
    for defocus_um in (0.0, 3.0, 6.5, 10.0, 14.0, STRONGEST_DEFOCUS_UM, 26.0):
        reaches = []
        for one in (device, wider):
            width_um = out_of_focus(one, defocus_um)
            ends = {end_of_the_beam(one, width_um, volume) for volume in (0, 1)}
            assert len(ends) == 1
            (end,) = ends
            reaches.append(reach_px(one, width_um))
            assert reaches[-1] == max(0, min(24, BESIDE_THE_FIELD - end)), defocus_um
        assert reaches[1] <= reaches[0], defocus_um
    if name in REACH_OUT_OF_FOCUS:
        in_focus = end_of_the_beam(device, device.beam_fwhm_um)
        assert 5 <= in_focus <= 7 and BESIDE_THE_FIELD - in_focus > 24
    else:
        assert name in ("plex_3mm_matched", "plex_3mm_export")


def test_a_beam_that_ends_a_hair_from_a_whole_fine_pixel_has_its_own_reach() -> None:
    """The beam of the first preset, out of focus by 20 um, ends 15 fine pixels from its
    centre, and a beam that is wider by 30 nm ends 16 from it: the reach of each is the
    one that the beam step gives it room for."""
    blurred = out_of_focus(A3, STRONGEST_DEFOCUS_UM)
    assert end_of_the_beam(A3, blurred) == 15 and reach_px(A3, blurred) == 17
    wider = out_of_focus(A3, STRONGEST_DEFOCUS_UM + 0.03)
    assert wider - blurred < 0.03
    assert end_of_the_beam(A3, wider) == 16 and reach_px(A3, wider) == 16


@pytest.mark.parametrize("name", NAMES)
def test_a_displaced_a_scan_has_all_of_its_beam_on_the_fine_grid(name: str) -> None:
    """An A-scan reads four fine pixels about its centre. Displaced by its reach, with the
    beam of its scan laid about them, it reads no fine pixel beyond the grid, at either
    edge of the field: beyond the grid a beam finds nothing."""
    device = PRESETS[name]
    side = FINE_PER_A_SCAN * device.a_scans + 2 * BESIDE_THE_FIELD
    for defocus_um in (0.0, 5.0, 10.0, 15.0, STRONGEST_DEFOCUS_UM):
        width_um = out_of_focus(device, defocus_um)
        reach, end = reach_px(device, width_um), end_of_the_beam(device, width_um)
        first = BESIDE_THE_FIELD + 1
        last = BESIDE_THE_FIELD + FINE_PER_A_SCAN * (device.a_scans - 1) + 2
        assert first - reach - end >= 0 and last + reach + end <= side - 1
        # and it is the reach that is cut, not the shift of a scan in focus
        assert (reach < 24) == (BESIDE_THE_FIELD - end < 24)


@pytest.mark.parametrize("name", NAMES)
def test_a_wider_beam_never_has_a_longer_reach(name: str) -> None:
    device = PRESETS[name]
    widths = [0.0, 1.0, 5.0, *np.arange(8.6, 80.0, 1.7).tolist(), 120.0, 200.0]
    reaches = [reach_px(device, width) for width in widths]
    assert all(0 <= reach <= 24 for reach in reaches)
    assert all(wider <= narrower for narrower, wider in zip(reaches, reaches[1:]))
    assert reaches[0] == 24 and reaches[-1] == 0 and len(set(reaches)) > 10


def test_a_beam_without_bound_has_no_reach_and_is_laid_nowhere(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A beam whose sigma is as wide as the fine grid beyond the field has no room for a
    displacement, however wide it is: the reach is 0. The beam step is not asked about
    such a beam: a filter for a beam without bound would take memory without bound. And
    where the step is asked, it is given a grid with room for the whole of its filter:
    what it finds there does not reach the border."""
    asked, at_the_border = [], []
    lay = acquire.cell_under_beam

    def watching(
        cell: Cell, sigma_px: tuple[float, float], overlap_b: float
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        asked.append(max(sigma_px))
        assert max(sigma_px) < BESIDE_THE_FIELD, "the beam step was asked about this beam"
        found = lay(cell, sigma_px, overlap_b)
        lumen = found[1]
        at_the_border.append(bool(lumen[[0, -1]].any() or lumen[:, [0, -1]].any()))
        return found

    monkeypatch.setattr(acquire, "cell_under_beam", watching)
    for device in (A3, T6):
        for width_um in (400.0, 1e6, 1e12, 1e300, math.inf):
            assert reach_px(device, width_um) == 0, width_um
    assert asked == []
    # about a beam that ends on the grid it is asked, once
    assert reach_px(A3, 30.0) == 11 and len(asked) == 1 and asked[0] < 6
    # a beam whose sigma is just below the width of the grid there has no reach either
    assert reach_px(A3, 185.0) == 0 and 31.5 < asked[-1] < BESIDE_THE_FIELD
    assert reach_px(A3, 186.0) == 0 and len(asked) == 2
    assert at_the_border == [False, False]
    with pytest.raises(ValueError, match="width of a beam is a number of um, 0 or more"):
        reach_px(A3, -1.0)
    with pytest.raises(ValueError, match="width of a beam"):
        reach_px(A3, math.nan)


def test_the_reach_is_the_same_whether_the_acquisition_was_loaded_first_or_not() -> None:
    """The module asks the acquisition for the end of a beam when the reach is asked for,
    and not when it is loaded: so the acquisition may load this module, and either may
    be loaded first."""
    lines = [
        "import sys",
        "from vivarium_eye_vessels.octa import motion",
        "from vivarium_eye_vessels.octa.presets import PRESETS",
        "assert 'vivarium_eye_vessels.octa.acquire' not in sys.modules",
        "motion.plan(PRESETS['triton_6mm'], 3, 0, 1.0, 1)",
        "assert 'vivarium_eye_vessels.octa.acquire' not in sys.modules",
        "print(motion.reach_px(PRESETS['triton_3mm'], 21.7))",
        "assert 'vivarium_eye_vessels.octa.acquire' in sys.modules",
        "print('\\n'.join(sorted(name for name in sys.modules if 'vivarium' in name)))",
    ]
    printed = subprocess.run(
        [sys.executable, "-c", "\n".join(lines)],
        check=True,
        capture_output=True,
        text=True,
        env=os.environ,
    ).stdout.split()

    assert int(printed[0]) == reach_px(T3, 21.7) == 16
    loaded = printed[1:]
    # neither Vivarium nor the growth engine: of its package the exchange format alone,
    # which a scene checks a network against
    assert "vivarium_eye_vessels.octa.motion" in loaded
    assert all(name.startswith("vivarium_eye_vessels") for name in loaded)
    of_the_engine = [name for name in loaded if ".retina." in name or ".components" in name]
    assert of_the_engine == ["vivarium_eye_vessels.retina.interchange"]


# ----------------------------------------------------------------------------
# bright lines: the texture and the rise
# ----------------------------------------------------------------------------
def test_the_texture_is_a_log_normal_number_of_mean_1_at_every_a_scan() -> None:
    grain = texture((300, 320), 5, 0)
    assert grain.shape == (300, 320) and grain.dtype == np.float64 and grain.min() > 0
    count = grain.size
    assert abs(grain.mean() - 1) < 3 * TEXTURE_CV / math.sqrt(count)
    assert grain.std() / grain.mean() == pytest.approx(TEXTURE_CV, rel=0.02)
    # its logarithm is a normal number with the variance ln(1 + cv^2) and the mean that
    # gives the texture the mean 1
    logs = np.log(grain)
    variance = math.log(1 + TEXTURE_CV**2)
    assert logs.var() == pytest.approx(variance, rel=0.02)
    assert abs(logs.mean() + variance / 2) < 3 * math.sqrt(variance / count)
    centred = (logs - logs.mean()) / logs.std()
    assert abs((centred**3).mean()) < 0.03 and abs((centred**4).mean() - 3) < 0.06
    # independent from A-scan to A-scan, along a B-scan and across the B-scans
    assert abs(np.corrcoef(grain[:, 1:].ravel(), grain[:, :-1].ravel())[0, 1]) < 0.012
    assert abs(np.corrcoef(grain[1:].ravel(), grain[:-1].ravel())[0, 1]) < 0.012
    # and from volume to volume
    assert abs(np.corrcoef(grain.ravel(), texture((300, 320), 5, 1).ravel())[0, 1]) < 0.012


def test_the_rise_of_planted_lines() -> None:
    """The rise of a B-scan is the strength of its bright line and its raise together,
    times the texture at each A-scan, cut to 0 to 1."""
    bright, raised = np.zeros(6), np.zeros(6)
    bright[1], bright[4] = 0.5, 0.9
    raised[1], raised[2] = 0.1, 0.04
    grain = np.ones((6, 5))
    grain[1] = (1.0, 0.5, 1.5, 2.0, 0.0)
    grain[4] = (1.0, 1.2, 0.2, 0.0, 3.0)
    one = a_plan(bright=bright, rise=raised)

    of_one = rise([one], [grain])
    expected = np.zeros((6, 5))
    expected[1] = (0.6, 0.3, 0.9, 1.0, 0.0)
    expected[2] = 0.04
    expected[4] = (0.9, 1.0, 0.18, 0.0, 1.0)
    assert of_one == pytest.approx(expected, abs=1e-15) and of_one.shape == (6, 5)
    assert of_one.max() == 1.0 and of_one.min() == 0.0

    # The B-scans of a second volume are the columns of the picture, and a line of one of
    # two volumes shows at half its strength.
    other_bright = np.zeros(5)
    other_bright[3] = 0.8
    other = a_plan(5, bright=other_bright)
    of_two = rise([one, other], [grain, np.ones((6, 5))])
    crossed = 0.5 * expected
    crossed[:, 3] += 0.4
    assert of_two == pytest.approx(crossed, abs=1e-15)
    assert of_two[0].tolist() == [0.0, 0.0, 0.0, 0.4, 0.0]
    assert of_two[1, 3] == pytest.approx(0.5 + 0.4)
    # a scan without a line and without a raise has no rise
    assert not rise([a_plan(), a_plan(5)], [grain, grain]).any()
    # and nothing falls below 0: a strength below nothing, which no preset draws, is none
    below = rise([a_plan(bright=np.full(6, -0.5), rise=raised)], [grain])
    assert below.min() == 0.0 and not below.any()


def test_the_rise_of_a_drawn_scan() -> None:
    device, seed = T6, 70
    one = plan(device, seed, 0, 1.0, 0)
    shape = (device.b_scans, device.a_scans)
    grain = texture(shape, seed, 0)
    raised = rise([one], [grain])

    assert raised.shape == shape and raised.min() >= 0.0 and raised.max() <= 1.0
    assert same(raised, np.clip((one.bright + one.rise)[:, None] * grain, 0.0, 1.0))
    # a B-scan with a bright line stands out of the small raises of the others
    lined = np.flatnonzero(one.bright)
    assert len(lined) >= 2
    rows = raised.mean(axis=1)
    assert rows[lined].min() > 0.4 and np.delete(rows, lined).max() < 0.15
    assert rows[lined] == pytest.approx(one.bright[lined] + one.rise[lined], rel=0.08)
    # along a line the rise has the texture: it differs from A-scan to A-scan
    assert raised[lined[0]].std() / raised[lined[0]].mean() == pytest.approx(0.35, rel=0.2)
    # a B-scan that is neither lined nor raised is not raised anywhere
    quiet = (one.bright == 0) & (one.rise == 0)
    assert quiet.any() and not raised[quiet].any()


@pytest.mark.parametrize(
    "plans, textures, message",
    [
        ([], [], "one volume or two"),
        ([a_plan()] * 3, [np.ones((6, 6))] * 3, "one volume or two"),
        ([a_plan()], [], "got 1 plans and 0 textures"),
        ([a_plan()], [np.ones((5, 6))], r"texture of volume 0 .* 6 B-scans .* got \(5, 6\)"),
        ([a_plan(), a_plan()], [np.ones((6, 5))] * 2, "texture of volume 1 .* along axis 1"),
        ([a_plan(), a_plan(5)], [np.ones((6, 5)), np.ones((6, 6))], "texture of volume 1"),
        ([a_plan()], [np.ones(6)], "texture of volume 0"),
        ([{"bright": np.zeros(6)}], [np.ones((6, 6))], "plan of a volume is a Plan"),
    ],
)
def test_the_rise_refuses_plans_and_textures_that_do_not_belong_together(
    plans: list[Any], textures: list[Any], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        rise(plans, textures)


# ----------------------------------------------------------------------------
# what is refused
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("seed", [-1, 1.5, 3.0, "7", None, True])
def test_what_is_no_seed_is_refused(seed: Any) -> None:
    for draw in (
        lambda: plan(T3, seed, 0, 1.0, 0),
        lambda: strips(A3, seed, 1.0),
        lambda: strips_drawn(A3, seed, 1.0),
        lambda: texture((4, 4), seed, 0),
    ):
        with pytest.raises(ValueError, match="A seed is a whole number from 0 up"):
            draw()


@pytest.mark.parametrize("volume", [2, -1, True, 0.0, "0", None])
def test_a_volume_that_is_neither_the_first_nor_the_second_is_refused(volume: Any) -> None:
    with pytest.raises(ValueError, match="A scan has the volumes 0 and 1; got"):
        plan(A3, 1, volume, 1.0, 0)
    with pytest.raises(ValueError, match="A scan has the volumes 0 and 1; got"):
        texture((4, 4), 1, volume)
    # a whole number of numpy is a volume
    assert same_plan(plan(A3, 1, np.int64(1), 1.0, 0), plan(A3, 1, 1, 1.0, 0))


@pytest.mark.parametrize(
    "amount", [-0.1, math.nan, math.inf, -math.inf, "1", None, True, 10**400]
)
def test_a_motion_that_is_no_finite_number_of_0_or_more_is_refused(amount: Any) -> None:
    for draw in (
        lambda: plan(T3, 1, 0, amount, 0),
        lambda: strips(A3, 1, amount),
        lambda: strips_drawn(A3, 1, amount),
    ):
        with pytest.raises(ValueError, match="motion of a scan is a factor .* got motion = "):
            draw()


def test_the_motion_may_come_in_any_kind_of_number() -> None:
    assert same_plan(plan(T6, 30, 0, 2, 0), plan(T6, 30, 0, 2.0, 0))
    assert same_plan(plan(T6, 30, 0, np.float32(0.5), 1), plan(T6, 30, 0, 0.5, np.int8(1)))


@pytest.mark.parametrize("blinks", [-1, 1.0, 0.5, "1", None, True])
def test_blinks_that_are_no_whole_number_of_0_or_more_are_refused(blinks: Any) -> None:
    with pytest.raises(ValueError, match="blinks of a scan are a whole number of 0 or more"):
        plan(T3, 1, 0, 1.0, blinks)
    # in the volume that has none as well
    with pytest.raises(ValueError, match="got blinks = "):
        plan(A3, 1, 1, 1.0, blinks)


@pytest.mark.parametrize(
    "field, value, takes",
    [
        ("event_rate", -0.1, "0 or more"),
        ("strip_rate", (0.1, -0.2), "two rates of 0 or more"),
        ("strip_rate", (-1.0, 0.2), "two rates of 0 or more"),
        ("bright_share", -0.1, "a share from 0 to 1"),
        ("bright_share", 1.1, "a share from 0 to 1"),
        ("dark_share", -0.5, "a share from 0 to 1"),
        ("dark_share", 2.0, "a share from 0 to 1"),
        ("bright_strength", (0.9, 0.3), "the least first"),
        ("bright_strength", (-0.1, 0.3), "of 0 or more"),
        ("dark_gain", (0.9, 0.6), "the least first"),
        ("offset_um", -30.0, "0 or more"),
        ("hold_lines", (11, 2), "the least first"),
        ("hold_lines", (-1, 2), "of 0 or more"),
        ("raise_share", 1.5, "a share from 0 to 1"),
        ("raise_share", -0.4, "a share from 0 to 1"),
        ("raise_mean", -0.01, "0 or more"),
        ("blink_lines", (12, 3), "the least first"),
        ("seam_um", (90.01, 9.0), "two steps of 0 to 90 um"),
        ("seam_um", (3.0, 90.01), "two steps of 0 to 90 um"),
    ],
)
def test_a_number_of_a_preset_with_which_no_plan_can_be_drawn_is_refused(
    field: str, value: Any, takes: str
) -> None:
    """The record of a preset takes any finite number. A plan with a rate below 0, a share
    of more than all events or a range whose ends are in the wrong order would be drawn
    without a word, as a plan of another preset."""
    device = dataclasses.replace(A6, motion=dataclasses.replace(A6.motion, **{field: value}))
    message = (
        f"Field 'motion.{field}' of the preset 'angiovue_6mm_hd' is .*; "
        f"a scan plan takes .*{takes}"
    )
    for draw in (
        lambda: plan(device, 1, 0, 1.0, 0),
        lambda: plan(device, 1, 1, 0.0, 0),
        lambda: strips(device, 1, 1.0),
        lambda: strips_drawn(device, 1, 0.0),
    ):
        with pytest.raises(ValueError, match=message):
            draw()


def test_ranges_of_one_number_and_shares_of_all_are_taken() -> None:
    of = dataclasses.replace(
        T3.motion,
        bright_share=1.0,
        dark_share=1.0,
        raise_share=1.0,
        bright_strength=(0.5, 0.5),
        hold_lines=(4, 4),
        blink_lines=(0, 0),
        offset_um=0.0,
    )
    one = plan(dataclasses.replace(T3, motion=of), 30, 0, 3.0, 2)
    assert len(one.events) >= 2
    assert {(event["kind"], event["strength"], event["hold"]) for event in one.events} == {
        ("bright", 0.5, 4)
    }
    assert not one.offset_um.any() and not one.blink.any() and len(one.blinks) == 2
    assert np.count_nonzero(one.rise) >= len(one.rise) - 1


def test_more_events_than_b_scans_are_refused_before_anything_is_drawn() -> None:
    """The count of the events of a volume has no bound but that of its mean, the rate of
    the preset times the motion of the scan, and whatever is drawn for a plan grows with
    it. A scan cannot have an event on every B-scan: such a mean is refused by the names
    of the two numbers, where it would otherwise take all the memory there is."""
    tracemalloc.start()
    try:
        before, _ = tracemalloc.get_traced_memory()
        tracemalloc.reset_peak()
        began = time.process_time()
        for amount in (1e4, 1e12, 1e300):
            message = (
                "preset 'triton_6mm' would have .* events on its 320 lines, on average "
                r"\(motion.event_rate x motion\)"
            )
            with pytest.raises(ValueError, match=message):
                plan(T6, 1, 0, amount, 0)
            with pytest.raises(
                ValueError, match=r"strips on its 304 lines.*motion.strip_rate"
            ):
                strips(A3, 1, amount)
            with pytest.raises(ValueError, match="strips on its 304 lines"):
                strips_drawn(A3, 1, amount)
        for blinks in (321, 10**6, 10**30):
            with pytest.raises(ValueError, match="one for every B-scan at the most .320 for"):
                plan(T6, 1, 0, 1.0, blinks)
        busy = dataclasses.replace(T6, motion=dataclasses.replace(T6.motion, event_rate=1e9))
        with pytest.raises(ValueError, match="events on its 320 lines"):
            plan(busy, 1, 0, 1.0, 0)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    assert peak - before < 2**20 and time.process_time() - began < 5.0

    # as many as B-scans, on average, are taken: a plan of some hundred events
    most = T6.b_scans / T6.motion.event_rate
    assert 250 < len(plan(T6, 1, 0, most, 320).events) < 400
    with pytest.raises(ValueError, match="events on its 320 lines"):
        plan(T6, 1, 0, most * 1.001, 0)
    # a preset without events takes any motion
    still = dataclasses.replace(T6, motion=dataclasses.replace(T6.motion, event_rate=0.0))
    assert plan(still, 1, 0, 1e300, 0).events == ()


def test_a_pattern_too_small_for_an_event_is_refused_where_one_could_be_drawn() -> None:
    """An event begins two B-scans from either end of a volume and a blink has four
    B-scans after its first: a volume of fewer than five B-scans has no B-scan for
    either. Without motion and without a blink nothing is drawn, and such a pattern has
    its plan."""
    tiny = dataclasses.replace(A3, a_scans=4, b_scans=4)
    still = plan(tiny, 1, 0, 0.0, 0)
    assert len(still.bright) == 4 and not still.offset_um.any()
    assert not strips(tiny, 1, 0.0)[0].any()
    with pytest.raises(ValueError, match="has 4 lines .a_scans, b_scans.: .* need 5 or more"):
        plan(tiny, 1, 0, 1.0, 0)
    with pytest.raises(ValueError, match="has 4 lines"):
        plan(tiny, 1, 0, 0.0, 1)
    with pytest.raises(ValueError, match="has 4 lines"):
        strips(tiny, 1, 1.0)
    # five B-scans have one on which an event can begin
    small = dataclasses.replace(T6, a_scans=5, b_scans=5)
    events = [event for seed in range(30) for event in plan(small, seed, 0, 1.0, 1).events]
    assert len(events) > 20 and {event["line"] for event in events} == {2}
    assert {plan(small, seed, 0, 0.0, 1).blinks[0]["line"] for seed in range(5)} == {0}


# ----------------------------------------------------------------------------
# the module
# ----------------------------------------------------------------------------
def test_no_other_generator_is_read_or_advanced() -> None:
    numpy_before = np.random.get_state()
    python_before = random.getstate()

    for seed in range(20):
        one = plan(T6, seed, 0, 2.0, 1)
        strips(A3, seed, 2.0)
        rise([one], [texture((320, 320), seed, 0)])

    numpy_after = np.random.get_state()
    assert numpy_after[0] == numpy_before[0]
    assert np.array_equal(numpy_after[1], numpy_before[1])
    assert numpy_after[2:] == numpy_before[2:]
    assert random.getstate() == python_before


def test_a_preset_is_left_as_it_was() -> None:
    before = {name: dataclasses.asdict(device) for name, device in PRESETS.items()}
    for device in PRESETS.values():
        plan(device, 3, 0, 2.0, 1)
        strips(device, 3, 2.0)
        reach_px(device, 15.0)
    assert {name: dataclasses.asdict(device) for name, device in PRESETS.items()} == before


def test_the_module_loads_the_acquisition_where_it_asks_it_and_not_at_its_head() -> None:
    """What the module imports at its head is the raster, the presets, the randomiser
    and the scene. The acquisition, which may load this module at its own head, is
    imported inside a function: where it is asked for the end of a beam."""
    tree = ast.parse(Path(motion.__file__).read_text(encoding="utf-8"))
    package = "vivarium_eye_vessels.octa"
    at_the_head = set()
    for node in tree.body:
        if isinstance(node, ast.Import):
            at_the_head |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            at_the_head |= {f"{node.module}.{alias.name}" for alias in node.names}
    of_the_instrument = {
        name.removeprefix(f"{package}.").split(".")[0]
        for name in at_the_head
        if name.startswith(package)
    }
    assert of_the_instrument == {"raster", "presets", "randomise", "scene"}
    assert not any("vivarium" in name and package not in name for name in at_the_head)
    inside = {
        alias.name
        for function in ast.walk(tree)
        if isinstance(function, ast.FunctionDef)
        for node in ast.walk(function)
        if isinstance(node, (ast.Import, ast.ImportFrom))
        for alias in node.names
    }
    assert inside == {"acquire"}
