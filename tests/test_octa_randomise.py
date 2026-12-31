"""The randomiser of the OCTA instrument: the settings of one scan, and the scan of a seed.

The settings of a scan are a record that takes nothing it does not know. The scan of a
seed is one scan: every random number of it is drawn before one is used, so the amount
of randomisation, the population and the choice of settings change what is made of the
numbers and never the numbers. The tests hold that in three ways. The rule by which a
scan is made is written out here a second time (``scan_by_the_table``), from a generator
that the test seeds itself, and ``draw`` has to give that scan. The generator of
``draw`` has to end in the same state whatever is asked. And with planted numbers in
place of the generator every setting is held against the value that the rule gives by
hand.

The rates, spreads and ranges of the settings stand here a second time as well
(``NUMBERS``): a change of one is a change of two places. A preset may bring a number
of them of its own: four bring the shape of the motion (``MOTION_SHAPE``), among them
``plex_3mm_matched``, which brings the spread of the black (``BLACK_SHIFT_SD``), that of the
speckle (``SPECKLE_SD``) and a least gain (``DISPLAY_GAIN_LEAST``) as well, and
``plex_3mm_export`` those two spreads and those of the signal and of the background
(``SIGNAL_SD``, ``BACKGROUND_SD``). The scans of a preset are drawn with its numbers, and
the numbers of a call stand in the place of both. What the three presets that carry a
notice of their own bring, and the spread of their display gain, are read from the file
beside the tests of that notice.
The scans of two seeds are held as they are
(``THE_SCAN_OF_THE_SEED``): a change that is not meant to alter the scans of the seeds
must leave them.
"""

import ast
import copy
import dataclasses
import json
import math
import os
import pickle
import random
import re
import subprocess
import sys
from collections.abc import Callable, Iterator
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import octa_presets_noncommercial as under_notice
import pytest
from octa_presets_noncommercial import SET_OF_THE_NOISE, SET_OF_THE_TRITONS
from scipy import stats
from scipy.special import ndtri

from vivarium_eye_vessels.octa import presets, randomise
from vivarium_eye_vessels.octa.acquire import grey_levels
from vivarium_eye_vessels.octa.presets import PRESETS, Preset, preset
from vivarium_eye_vessels.octa.randomise import (
    EVIDENCE,
    PARAMS,
    POPULATIONS,
    QUIET,
    STREAMS,
    Acquisition,
    checked_seed,
    draw,
    generator,
    parameters,
)

NAMES = list(PRESETS)
A3 = PRESETS["angiovue_3mm"]
A6 = PRESETS["angiovue_6mm_hd"]
T3 = PRESETS["triton_3mm"]
P3 = PRESETS["plex_3mm"]
P6 = PRESETS["plex_6mm"]
M3 = PRESETS["plex_3mm_matched"]

# The settings of a scan with their values in the nominal scan, in their order.
NOMINAL = {
    "signal": 0.0,
    "display_gain": 1.0,
    "black_shift": 0.0,
    "speckle": 1.0,
    "background": 1.0,
    "defocus_um": 0.0,
    "tilt": 0.0,
    "tilt_angle": 0.0,
    "vignette": 0.0,
    "floaters": 0,
    "blinks": 0,
    "motion": 1.0,
    "tails": 1.0,
    "processing": 1.0,
}
SETTINGS = list(NOMINAL)
COUNTS = ("floaters", "blinks")
# What a scan can have or not have, with the setting that says how much of it.
ARTIFACTS = {
    "defocus": "defocus_um",
    "tilt": "tilt",
    "vignette": "vignette",
    "floaters": "floaters",
    "blinks": "blinks",
}

# The numbers of the randomiser: spreads (the standard deviation of a normal number, or
# of the logarithm of a factor), ranges of uniform numbers, and the share of scans with
# an artifact. The rates of the clinic are those of fields up to 4 mm and of wider ones.
NUMBERS = {
    "signal_sd": 0.10,
    "signal_range": (-0.35, 0.20),
    "display_gain_least": 0.0,
    "speckle_sd": 0.10,
    "background_sd": 0.15,
    "black_shift_sd": 0.01,
    "defocus_rate_healthy": 0.022,
    "defocus_rate_clinic": (0.190, 0.271),
    "defocus_range_um": (3.0, 10.0),
    "defocus_strong_range_um": (10.0, 20.0),
    "defocus_strong_share": 1 / 6,
    "tilt_rate_healthy": 0.039,
    "tilt_rate_clinic": (0.073, 0.368),
    "tilt_range": (0.05, 0.30),
    "vignette_rate": 0.3,
    "vignette_range": (0.0, 0.2),
    "floaters_rate_healthy": 0.039,
    "floaters_rate_clinic": (0.153, 0.326),
    "blinks_rate": 0.099,
    "motion_shape": 1.0,
    "tails_sd": 0.11,
    "wide_field_mm": 4.0,
}
# The spread of the display gain is a number of the device: of five presets here, and
# of the three that carry a notice of their own as the table beside its tests has them.
DISPLAY_GAIN_SD = {
    "angiovue_6mm_hd": 0.034,
    "plex_3mm": 0.063,
    "plex_6mm": 0.063,
    "plex_3mm_matched": 0.377,
    "plex_3mm_export": 0.12,
    **{name: held["display_gain_sd"] for name, held in under_notice.NUMBERS.items()},
}
# The shape of the motion with which the scans of a preset are drawn: the number that
# the preset brings, which stands beside the tests of the notice, and that of the
# randomiser for a preset that brings none.
MOTION_SHAPE = {
    "angiovue_6mm_hd": 1.0,
    "plex_3mm": 1.0,
    "plex_6mm": 1.0,
    "plex_3mm_matched": 3.0,
    "plex_3mm_export": 1.0,
    **dict.fromkeys(under_notice.NAMES, under_notice.MOTION_SHAPE),
}
# The least gain of the display of a scan: a lower one is mirrored at it, on the logarithm.
# One preset has one.
DISPLAY_GAIN_LEAST = {**dict.fromkeys(NAMES, 0.0), "plex_3mm_matched": 0.85}
# The spread of the black with which the scans of a preset are drawn, V: that of the
# randomiser, but for the two presets that bring one: that with which the black of the one
# falls below 0 in one scan of a hundred, to three digits, and that of the scans on which the
# other was fitted.
BLACK_SHIFT_SD = {
    **dict.fromkeys(NAMES, 0.01),
    "plex_3mm_matched": float(f"{PRESETS['plex_3mm_matched'].display.black / 2.3263479:.3g}"),
    "plex_3mm_export": 0.002,
}
# And those of the spreads of the speckle, of the signal and of the background.
SPECKLE_SD = {
    **dict.fromkeys(NAMES, 0.10),
    "plex_3mm_matched": 0.233,
    "plex_3mm_export": 0.08,
}
SIGNAL_SD = {**dict.fromkeys(NAMES, 0.10), "plex_3mm_export": 0.01}
BACKGROUND_SD = {**dict.fromkeys(NAMES, 0.15), "plex_3mm_export": 0.03}
# What is drawn for a scan, in this order: the setting, the law, how many numbers.
DRAWN = (
    ("signal", "normal", 1),
    ("display_gain", "normal", 1),
    ("speckle", "normal", 1),
    ("background", "normal", 1),
    ("black_shift", "normal", 1),
    ("defocus_um", "uniform", 3),
    ("tilt", "uniform", 3),
    ("vignette", "uniform", 2),
    ("floaters", "uniform", 1),
    ("blinks", "uniform", 1),
    ("motion", "uniform", 1),
    ("tails", "normal", 1),
)
# The greatest uniform number that a generator gives.
GREATEST = 1.0 - 2.0**-53
SEEDS = 2000
ROSE_DOI = "doi:10.5281/zenodo.12775880"

# The scan of the seed 779 with angiovue_6mm_hd at the rates of the clinic, which has
# every kind of artifact, and what the scan of the seed 319 has of defocus and floaters.
# They change when a draw is added before the last, when the order of the draws, the
# number of a stream or a rule changes, and when numpy draws its normal numbers
# otherwise: then every scan of every seed is another scan, and whoever means that
# writes the new numbers here. The motion of the scan is that of the shape of the
# randomiser; with a preset that brings its shape the seed has another motion.
THE_SCAN_OF_THE_SEED = {
    "signal": -0.02708605690081002,
    "display_gain": 0.9929812833321502,
    "black_shift": 0.005800322045083944,
    "speckle": 0.8307761889264014,
    "background": 1.2132825058128351,
    "defocus_um": 9.860346812962367,
    "tilt": 0.19372435676486566,
    "tilt_angle": 5.579279160015863,
    "vignette": 0.04841406791569572,
    "floaters": 1,
    "blinks": 1,
    "motion": 0.4017851350391609,
    "tails": 1.0636636325534623,
    "processing": 1.0,
}
THE_MOTION_OF_THE_SEED_WITH_ITS_SHAPE = 0.5190788979337718
A_STRONG_DEFOCUS_AND_TWO_FLOATERS = (319, 16.26478299802535, 2)


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn. In a run of all tests that is so anyway, because the
    tests of the simulation are collected with these; this file run alone is no other."""
    with np.errstate(all="raise"):
        yield


# ----------------------------------------------------------------------------
# the rule, a second time
# ----------------------------------------------------------------------------
def rates(device: Preset, population: str) -> dict[str, float]:
    """The share of scans with each artifact for a device and a population, at the full
    amount of randomisation."""
    wide = device.field_mm > NUMBERS["wide_field_mm"]
    by_population = {
        artifact: (
            NUMBERS[f"{artifact}_rate_healthy"]
            if population == "healthy"
            else NUMBERS[f"{artifact}_rate_clinic"][int(wide)]
        )
        for artifact in ("defocus", "tilt", "floaters")
    }
    return {
        **by_population,
        "blinks": NUMBERS["blinks_rate"],
        "vignette": NUMBERS["vignette_rate"] if wide else 0.0,
    }


def numbers_of_the_seed(seed: int) -> tuple[dict[str, Any], np.random.Generator]:
    """The random numbers of the scan of a seed, and the generator they came from: one
    generator, made of the seed and the number of the stream of the randomiser, and
    every number drawn from it in the order of the settings, each by one call."""
    rng = np.random.default_rng(np.random.SeedSequence([seed, STREAMS["randomise"]]))
    drawn = {
        "signal": rng.standard_normal(),
        "display_gain": rng.standard_normal(),
        "speckle": rng.standard_normal(),
        "background": rng.standard_normal(),
        "black_shift": rng.standard_normal(),
        "defocus_um": rng.random(3),
        "tilt": rng.random(3),
        "vignette": rng.random(2),
        "floaters": rng.random(),
        "blinks": rng.random(),
        "motion": rng.random(),
        "tails": rng.standard_normal(),
    }
    return drawn, rng


def between(limits: tuple[float, float], place: float) -> float:
    """The number at a place from 0 to 1 between two limits."""
    return limits[0] + (limits[1] - limits[0]) * place


def scan_by_the_table(
    device: Preset, seed: int, amount: float, population: str
) -> dict[str, Any]:
    """The settings of the scan of a seed by the rule, written out: a rate is lowered by
    the amount, a size that is added is multiplied by it, a factor is raised to it."""
    drawn, _ = numbers_of_the_seed(seed)
    rate = rates(device, population)
    signal = SIGNAL_SD[device.name] * drawn["signal"]
    signal = float(np.clip(signal, *NUMBERS["signal_range"]))
    gain = math.exp(DISPLAY_GAIN_SD[device.name] * drawn["display_gain"])
    least = DISPLAY_GAIN_LEAST[device.name]
    gain = least**2 / gain if gain < least else gain
    speckle = math.exp(SPECKLE_SD[device.name] * drawn["speckle"])
    background = math.exp(BACKGROUND_SD[device.name] * drawn["background"])
    defocused, strong, defocus_place = drawn["defocus_um"]
    strong_one = strong < NUMBERS["defocus_strong_share"]
    defocus_range = NUMBERS["defocus_strong_range_um" if strong_one else "defocus_range_um"]
    has_defocus = defocused < rate["defocus"] * amount
    tilted, tilt_place, turn = drawn["tilt"]
    has_tilt = tilted < rate["tilt"] * amount
    vignetted, vignette_place = drawn["vignette"]
    has_vignette = vignetted < rate["vignette"] * amount
    share_with_floaters = rate["floaters"] * amount
    shape = MOTION_SHAPE[device.name]
    with np.errstate(all="ignore"):
        mean = -math.log(1 - share_with_floaters)
        floaters = int(stats.poisson.isf(drawn["floaters"], mean)) if mean else 0
        motion = float(stats.gamma.ppf(drawn["motion"], shape, scale=1 / shape))
    tails = max(0.0, 1.0 + NUMBERS["tails_sd"] * drawn["tails"])
    return {
        "signal": amount * signal,
        "display_gain": gain**amount,
        "black_shift": amount * BLACK_SHIFT_SD[device.name] * drawn["black_shift"],
        "speckle": speckle**amount,
        "background": background**amount,
        "defocus_um": between(defocus_range, defocus_place) if has_defocus else 0.0,
        "tilt": between(NUMBERS["tilt_range"], tilt_place) if has_tilt else 0.0,
        "tilt_angle": 2 * math.pi * turn if has_tilt else 0.0,
        "vignette": (
            between(NUMBERS["vignette_range"], vignette_place) if has_vignette else 0.0
        ),
        "floaters": floaters,
        "blinks": int(drawn["blinks"] < rate["blinks"] * amount),
        "motion": amount * motion,
        "tails": 1.0 + amount * (tails - 1.0),
        "processing": 1.0,
    }


def assert_same_scan(scan: Acquisition, expected: dict[str, Any], note: Any = "") -> None:
    """A scan has the settings that are expected, the counts exactly."""
    found = dataclasses.asdict(scan)
    assert list(found) == list(expected), note
    for name, value in expected.items():
        if name in COUNTS:
            assert found[name] == value and type(found[name]) is int, (name, note)
        else:
            assert found[name] == pytest.approx(value, rel=1e-12, abs=1e-15), (name, note)


def amounts_of(scan: Acquisition) -> dict[str, float]:
    """How much a scan has of each artifact; 0 where it has none."""
    return {artifact: getattr(scan, setting) for artifact, setting in ARTIFACTS.items()}


@lru_cache(maxsize=None)
def scans_of(name: str, population: str, amount: float) -> tuple[Acquisition, ...]:
    """The scans of the first seeds with a preset."""
    return tuple(draw(PRESETS[name], seed, amount, population) for seed in range(SEEDS))


def values_of(scans: tuple[Acquisition, ...], setting: str) -> np.ndarray:
    return np.array([getattr(scan, setting) for scan in scans], dtype=float)


def standard_error(share: float, count: int) -> float:
    """Of the share of ``count`` scans that have something which a scan has with the
    probability ``share``."""
    return math.sqrt(share * (1 - share) / count)


class Planted:
    """Stands in for the generator of a scan and hands out the numbers that a test has
    planted for a setting; where it planted none, a normal number of 0 and the greatest
    uniform number, which is below no rate of the table. It takes the calls of the
    table of what is drawn, in their order, and no other."""

    def __init__(self, numbers: dict[str, Any]) -> None:
        self.numbers = numbers
        self.calls = 0

    def _next(self, law: str, count: int | None) -> np.ndarray:
        assert self.calls < len(DRAWN), "more is drawn than the table has"
        name, expected_law, expected_count = DRAWN[self.calls]
        assert (law, count) == (expected_law, expected_count), (name, law, count)
        self.calls += 1
        nothing = 0.0 if law == "normal" else GREATEST
        given = np.atleast_1d(np.asarray(self.numbers.get(name, nothing), dtype=float))
        return np.broadcast_to(given, (expected_count,)).copy()

    def standard_normal(self, count: int | None = None) -> np.ndarray:
        return self._next("normal", count)

    def random(self, count: int | None = None) -> np.ndarray:
        return self._next("uniform", count)


Planting = Callable[..., list[Planted]]


@pytest.fixture
def plant(monkeypatch: pytest.MonkeyPatch) -> Planting:
    """Plants the random numbers of the scans that are drawn next: ``plant(signal=2.0,
    defocus_um=(0.0, 0.9, 0.5))``. What it returns lists the generators that were made
    since."""

    def planting(**numbers: Any) -> list[Planted]:
        unknown = set(numbers) - {name for name, _, _ in DRAWN}
        assert not unknown, unknown
        made: list[Planted] = []

        def planted_generator(seed: Any, stream: str, *key: int) -> Planted:
            assert stream == "randomise" and key == ()
            checked_seed(seed)
            made.append(Planted(numbers))
            return made[-1]

        monkeypatch.setattr(randomise, "generator", planted_generator)
        return made

    return planting


@pytest.fixture
def generators(monkeypatch: pytest.MonkeyPatch) -> list[tuple[Any, ...]]:
    """Every generator that is made while a test runs, with what it was made of: seed,
    stream, key, and the generator."""
    made: list[tuple[Any, ...]] = []
    make = randomise.generator

    def watched(seed: Any, stream: str, *key: int) -> np.random.Generator:
        rng = make(seed, stream, *key)
        made.append((seed, stream, key, rng))
        return rng

    monkeypatch.setattr(randomise, "generator", watched)
    return made


# ----------------------------------------------------------------------------
# the settings of one scan
# ----------------------------------------------------------------------------
def test_an_acquisition_is_the_nominal_scan_unless_it_is_told_otherwise() -> None:
    nominal = Acquisition()

    assert [field.name for field in dataclasses.fields(Acquisition)] == SETTINGS
    assert dataclasses.asdict(nominal) == NOMINAL
    for name, value in NOMINAL.items():
        assert type(getattr(nominal, name)) is type(value), name
    # the median signal, the motion of the device, and nothing of an artifact
    assert (nominal.signal, nominal.motion) == (0.0, 1.0)
    assert not any(amounts_of(nominal).values())
    assert nominal == Acquisition(**NOMINAL)
    assert Acquisition(motion=0.5) != nominal


def test_the_quiet_scan_has_no_noise_speckle_motion_tails_or_processing() -> None:
    switched_off = {"speckle", "background", "motion", "tails", "processing"}

    assert dataclasses.asdict(QUIET) == {
        name: 0.0 if name in switched_off else value for name, value in NOMINAL.items()
    }
    assert QUIET == Acquisition(speckle=0, background=0, motion=0, tails=0, processing=0)
    assert type(QUIET.speckle) is float


def test_an_acquisition_cannot_be_changed() -> None:
    scan = Acquisition(defocus_um=6.0)

    with pytest.raises(dataclasses.FrozenInstanceError):
        scan.defocus_um = 0.0  # type: ignore[misc]
    with pytest.raises(dataclasses.FrozenInstanceError):
        QUIET.motion = 1.0  # type: ignore[misc]
    # another scan is made of it instead
    sharper = dataclasses.replace(scan, defocus_um=0.0, floaters=2)
    assert (scan.defocus_um, sharper.defocus_um, sharper.floaters) == (6.0, 0.0, 2)


@pytest.mark.parametrize("misspelt", ["defocus", "blink", "gain", "Motion", "amount"])
def test_a_setting_that_does_not_exist_cannot_pass(misspelt: str) -> None:
    with pytest.raises(TypeError, match=f"unexpected keyword argument '{misspelt}'"):
        Acquisition(**{misspelt: 1})
    with pytest.raises(TypeError, match=misspelt):
        dataclasses.replace(Acquisition(), **{misspelt: 1})


ANOTHER_KIND = [
    # text, a truth value, nothing or a list where a number stands
    ({"speckle": "1"}, "'speckle' of an Acquisition takes a finite number of 0 or more"),
    ({"speckle": True}, "'speckle' of an Acquisition takes a finite number of 0 or more"),
    ({"motion": None}, "'motion' of an Acquisition takes a finite number of 0 or more"),
    ({"defocus_um": [3.0]}, "'defocus_um' of an Acquisition takes a finite number"),
    ({"signal": "weak"}, "'signal' of an Acquisition takes a finite number; got 'weak'"),
    ({"tilt_angle": np.array([1.0])}, "'tilt_angle' of an Acquisition takes a finite"),
    # a number that is none, or not finite
    ({"signal": math.nan}, "'signal' of an Acquisition takes a finite number; got nan"),
    ({"black_shift": math.inf}, "'black_shift' of an Acquisition takes a finite number"),
    ({"display_gain": math.inf}, "'display_gain' of an Acquisition takes a finite"),
    ({"tails": -math.inf}, "'tails' of an Acquisition takes a finite number of 0 or more"),
    # a factor, a width or a loss below 0
    ({"display_gain": -1.0}, "'display_gain' .* of 0 or more; got -1.0"),
    ({"speckle": -0.1}, "'speckle' .* of 0 or more; got -0.1"),
    ({"background": -1e-9}, "'background' .* of 0 or more"),
    ({"defocus_um": -3}, "'defocus_um' .* of 0 or more; got -3"),
    ({"tilt": -0.1}, "'tilt' .* of 0 or more"),
    ({"vignette": -0.1}, "'vignette' .* of 0 or more"),
    ({"motion": -0.5}, "'motion' .* of 0 or more"),
    ({"tails": -0.1}, "'tails' .* of 0 or more"),
    ({"processing": -1}, "'processing' .* of 0 or more"),
    # a fraction, a negative number, text or a truth value where the scan counts
    ({"floaters": 1.5}, "'floaters' of an Acquisition takes a whole number of 0 or more"),
    ({"floaters": -1}, "'floaters' of an Acquisition takes a whole number .* got -1"),
    ({"floaters": math.inf}, "'floaters' of an Acquisition takes a whole number"),
    ({"floaters": None}, "'floaters' of an Acquisition takes a whole number"),
    ({"floaters": 10**400}, "'floaters' of an Acquisition takes a whole number"),
    ({"blinks": "1"}, "'blinks' of an Acquisition takes a whole number .* got '1'"),
    ({"blinks": True}, "'blinks' of an Acquisition takes a whole number .* got True"),
    ({"blinks": math.nan}, "'blinks' of an Acquisition takes a whole number"),
]


@pytest.mark.parametrize("settings, message", ANOTHER_KIND)
def test_an_acquisition_refuses_a_value_of_another_kind(
    settings: dict[str, Any], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        Acquisition(**settings)
    with pytest.raises(ValueError, match=message):
        dataclasses.replace(QUIET, **settings)


def test_an_acquisition_holds_plain_numbers_whatever_it_was_given() -> None:
    scan = Acquisition(
        signal=np.float32(-0.25),
        display_gain=1,
        black_shift=Fraction(-1, 100),
        speckle=np.float64(1.5),
        defocus_um=np.int64(8),
        tilt_angle=-1,
        floaters=np.int64(2),
        blinks=1.0,
        motion=2,
        tails=0,
    )

    assert dataclasses.asdict(scan) == {
        **NOMINAL,
        "signal": -0.25,
        "black_shift": -0.01,
        "speckle": 1.5,
        "defocus_um": 8.0,
        "tilt_angle": -1.0,
        "floaters": 2,
        "blinks": 1,
        "motion": 2.0,
        "tails": 0.0,
    }
    for name in SETTINGS:
        assert type(getattr(scan, name)) is (int if name in COUNTS else float), name
    # the three settings that may be below 0 are
    below = Acquisition(signal=-0.3, black_shift=-0.02, tilt_angle=-math.pi)
    assert (below.signal, below.black_shift, below.tilt_angle) == (-0.3, -0.02, -math.pi)


def test_an_acquisition_is_a_value_that_can_be_written_copied_and_compared() -> None:
    scan = draw(A6, 779, population="clinic")

    as_text = json.dumps(dataclasses.asdict(scan), allow_nan=False)
    assert Acquisition(**json.loads(as_text)) == scan
    for copied in (copy.copy(scan), copy.deepcopy(scan), pickle.loads(pickle.dumps(scan))):
        assert copied == scan and hash(copied) == hash(scan)
    assert len({scan, dataclasses.replace(scan), QUIET, Acquisition(), Acquisition()}) == 3
    assert scan != dataclasses.replace(scan, blinks=scan.blinks + 1)


# ----------------------------------------------------------------------------
# streams and seeds
# ----------------------------------------------------------------------------
def test_every_stream_of_the_instrument_has_a_number_of_its_own() -> None:
    # a number is given once and stays: with another number every scan of every seed
    # would be another scan
    assert STREAMS == {
        "plan": 7001,
        "strips": 7002,
        "speckle": 7003,
        "tail": 7004,
        "noise": 7005,
        "texture": 7006,
        "floaters": 7007,
        "randomise": 7008,
        "plateau": 7009,
        "gaps": 7010,
        "lines": 7011,
        "patches": 7012,
        "veil": 7013,
        "grain": 7014,
        "sharpness": 7016,
    }
    assert len(set(STREAMS.values())) == len(STREAMS)
    assert all(type(number) is int for number in STREAMS.values())


def test_a_generator_is_made_of_the_seed_the_stream_and_a_key() -> None:
    seed = 2001
    first: dict[tuple[Any, ...], tuple[float, ...]] = {}
    for stream, number in STREAMS.items():
        for key in ((), (0, 0), (1, 0), (0, 1012), (1, 1012)):
            by_hand = np.random.default_rng(np.random.SeedSequence([seed, number, *key]))
            made = generator(seed, stream, *key)
            assert isinstance(made, np.random.Generator)
            first[stream, key] = tuple(made.random(4))
            assert first[stream, key] == tuple(by_hand.random(4)), (stream, key)
    # a short seed with no key is the seed with a key of zeros, and every other stream
    # and key has numbers of its own
    assert all(first[stream, ()] == first[stream, (0, 0)] for stream in STREAMS)
    assert len(set(first.values())) == len(first) - len(STREAMS)
    assert tuple(generator(seed + 1, "speckle", 1, 1012).random(4)) not in first.values()
    # the key may be given as numpy gives whole numbers
    again = generator(np.int64(seed), "noise", np.int64(1), np.uint8(0))
    assert tuple(again.random(4)) == first["noise", (1, 0)]


def test_a_stream_that_does_not_exist_and_a_key_that_is_no_number_are_refused() -> None:
    for stream in ("motion", "Speckle", "", None, 7003):
        with pytest.raises(ValueError, match="Unknown stream") as refusal:
            generator(7, stream)  # type: ignore[arg-type]
        assert all(name in str(refusal.value) for name in STREAMS)
    for key in ((-1,), (0, 1.5), (True,), ("0",), (0, None)):
        with pytest.raises(ValueError, match="key of a stream holds whole numbers from 0"):
            generator(7, "speckle", *key)  # type: ignore[arg-type]


NO_SEEDS = [-1, -(2**70), 1.5, 3.0, "7", None, True, np.bool_(False), np.float64(2.0), [1]]


@pytest.mark.parametrize("seed", NO_SEEDS)
def test_what_is_no_whole_number_from_0_up_is_no_seed(seed: Any) -> None:
    for refused in (
        lambda: checked_seed(seed),
        lambda: generator(seed, "randomise"),
        lambda: draw(A3, seed),
        lambda: draw(A3, seed, 0.0, "clinic", ("signal",)),
    ):
        with pytest.raises(ValueError, match="A seed is a whole number from 0 up") as refusal:
            refused()
        assert repr(seed) in str(refusal.value)


def test_a_seed_of_any_size_is_a_seed_of_its_own() -> None:
    # also one of more digits than Python writes out, which is refused as any other
    # where it is below 0
    longest = 10**5000
    assert draw(A3, longest) != draw(A3, longest + 1)
    with pytest.raises(ValueError, match="A seed is a whole number from 0 up; got a number"):
        draw(A3, -longest)
    for seed in (0, 7, 2**32 - 1, 2**32, 2**53 + 1, 2**64 + 5, 10**40):
        assert checked_seed(seed) == seed and type(checked_seed(seed)) is int
        by_the_table = scan_by_the_table(A6, seed, 1.0, "clinic")
        assert_same_scan(draw(A6, seed, 1.0, "clinic"), by_the_table, seed)
    # the whole number is taken: no seed is another seed cut to 32 or 64 bits
    scans = [draw(A6, seed) for seed in (5, 2**32 + 5, 2**64 + 5, 2**96 + 5)]
    assert len(set(scans)) == len(scans)
    assert len({scan.signal for scan in scans}) == len(scans)
    # a seed is the number, in whatever type of whole number it comes
    for same in (np.int64(7), np.uint8(7), np.int32(7)):
        assert checked_seed(same) == 7 and type(checked_seed(same)) is int
        assert draw(A3, same) == draw(A3, 7)


def test_a_long_seed_and_its_stream_never_spell_the_key_of_another_stream() -> None:
    # numpy takes a seed in words of 32 bits: after the words of 2^64 + 5, which are
    # 5, 0 and 1, the number of the randomiser reads as the stream 0, the volume 1 and
    # an index of that number for the seed 5
    long_seed = generator(2**64 + 5, "randomise").random(4)
    spelt = np.random.default_rng(np.random.SeedSequence([5, 0, 1, STREAMS["randomise"]]))
    assert tuple(long_seed) == tuple(spelt.random(4))
    # so no stream has a number that a volume or an index can have: a volume is 0 or
    # 1, and an index the number of a noise zone or of a depth cell plus 1000, where a
    # scene has at most 200 cells and no vessel lies deeper than 1.5 mm
    assert min(STREAMS.values()) > 2000


# ----------------------------------------------------------------------------
# the scan of a seed is one scan
# ----------------------------------------------------------------------------
def test_the_same_seed_gives_the_same_settings() -> None:
    for name in NAMES:
        for population in POPULATIONS:
            device = PRESETS[name]
            first = [draw(device, seed, 1.0, population) for seed in range(40)]
            # again, backwards, after the scans of other seeds and of other presets
            again = [draw(device, seed, 1.0, population) for seed in reversed(range(40))]
            assert first == again[::-1]
            assert len(set(first)) == len(first)


def test_the_scan_of_a_seed_is_the_scan_it_was() -> None:
    assert_same_scan(draw(A6, 779, 1.0, "clinic"), THE_SCAN_OF_THE_SEED)
    assert all(amounts_of(draw(A6, 779, 1.0, "clinic")).values())
    # as a healthy eye the seed has neither its defocus nor its tilt nor its floater
    healthy = {**THE_SCAN_OF_THE_SEED, "defocus_um": 0.0, "tilt": 0.0, "tilt_angle": 0.0}
    assert_same_scan(draw(A6, 779, 1.0, "healthy"), {**healthy, "floaters": 0})
    # with a preset of 3 mm that brings its shape the seed keeps its blink and loses
    # what a wide field alone has, and its motion is that of the shape of the preset
    with_its_shape = draw(A3, 779, 1.0, "clinic")
    assert with_its_shape.motion == pytest.approx(
        THE_MOTION_OF_THE_SEED_WITH_ITS_SHAPE, rel=1e-12
    )
    assert draw(T3, 779, 1.0, "clinic").motion == with_its_shape.motion
    assert (with_its_shape.blinks, with_its_shape.vignette) == (1, 0.0)

    seed, defocus_um, floaters = A_STRONG_DEFOCUS_AND_TWO_FLOATERS
    scan = draw(A6, seed, 1.0, "clinic")
    assert scan.defocus_um == pytest.approx(defocus_um, rel=1e-12)
    assert scan.floaters == floaters


@pytest.mark.parametrize("name", NAMES)
def test_a_scan_is_the_scan_that_the_rule_gives(name: str) -> None:
    device = PRESETS[name]
    for seed in range(150):
        for population in POPULATIONS:
            for amount in (1.0, 0.5, 0.2, 0.0):
                assert_same_scan(
                    draw(device, seed, amount, population),
                    scan_by_the_table(device, seed, amount, population),
                    (seed, population, amount),
                )


# What may be asked of the scan of a seed: preset, amount, population, settings to keep,
# other numbers.
ASKED = [
    (A3, 1.0, "healthy", None, None),
    (A3, 0.5, "healthy", None, None),
    (A3, 0.0, "healthy", None, None),
    (A3, 1.0, "clinic", None, None),
    (A6, 1.0, "clinic", None, None),
    (A6, 0.3, "healthy", None, None),
    (T3, 1.0, "clinic", None, None),
    (P6, 0.7, "clinic", None, None),
    (A3, 1.0, "healthy", (), None),
    (A3, 1.0, "healthy", ("signal",), None),
    (A6, 1.0, "clinic", ("motion", "tilt"), None),
    (A6, 0.5, "clinic", ("floaters", "blinks", "vignette", "defocus_um"), None),
    (P3, 1.0, "clinic", tuple(SETTINGS), None),
    (A6, 1.0, "clinic", None, {"floaters_rate_clinic": (0.9, 0.99), "blinks_rate": 1.0}),
    (A6, 1.0, "healthy", None, {"defocus_rate_healthy": 0.0, "motion_shape": 4.0}),
    (preset("plex_6mm", display_gain_sd=0.5, field_mm=3.0), 1.0, "clinic", None, None),
]


def test_the_generator_ends_in_the_same_state_whatever_is_asked_of_the_scan(
    generators: list[tuple[Any, ...]],
) -> None:
    for seed in (0, 7, 2001, 2**64 + 5):
        _, by_hand = numbers_of_the_seed(seed)
        expected = by_hand.bit_generator.state
        del generators[:]
        for device, amount, population, only, params in ASKED:
            draw(device, seed, amount, population, only, params)
        # one generator for a scan: that of the seed and the stream of the randomiser
        assert len(generators) == len(ASKED)
        for asked_seed, stream, key, rng in generators:
            assert (asked_seed, stream, key) == (seed, "randomise", ())
            assert rng.bit_generator.state == expected
        # and it was drawn from: a fresh one is in another state
        fresh = generator(seed, "randomise")
        assert fresh.bit_generator.state != expected


def test_every_number_is_drawn_whether_it_is_used_or_not(plant: Planting) -> None:
    made = plant()
    for device, amount, population, only, params in ASKED:
        draw(device, 11, amount, population, only, params)

    assert len(made) == len(ASKED)
    # each stand-in took every call of the table, in its order, and was asked nothing else
    assert all(planted.calls == len(DRAWN) for planted in made)
    # six normal numbers and eleven uniform ones
    assert sum(count for _, _, count in DRAWN) == 17


def test_what_is_drawn_does_not_depend_on_the_preset() -> None:
    least, most = NUMBERS["signal_range"]
    for seed in range(100):
        scans = {name: draw(PRESETS[name], seed) for name in NAMES}
        # one normal number is behind the speckle of every device, and one behind its background
        for setting, spreads in (("speckle", SPECKLE_SD), ("background", BACKGROUND_SD)):
            (of_every_device,) = {
                round(math.log(getattr(scan, setting)) / spreads[name], 9)
                for name, scan in scans.items()
            }
        # and one behind its signal, where that is not cut
        assert 1 == len(
            {
                round(scan.signal / SIGNAL_SD[name], 9)
                for name, scan in scans.items()
                if least < scan.signal < most
            }
        )
        for name, scan in scans.items():
            for setting in ("blinks", "tails", "processing"):
                assert getattr(scan, setting) == getattr(scans["angiovue_3mm"], setting)
            # one uniform number is behind the motion of every device: presets of one
            # shape have one motion, and through its shape every motion gives that number
            for other in NAMES:
                if MOTION_SHAPE[other] == MOTION_SHAPE[name]:
                    assert scans[other].motion == scan.motion
            with np.errstate(all="ignore"):
                shape = MOTION_SHAPE[name]
                uniform = stats.gamma.cdf(scan.motion, shape, scale=1 / shape)
                of_another = stats.gamma.cdf(scans["plex_6mm"].motion, 1.0)
            assert uniform == pytest.approx(of_another, rel=1e-9, abs=1e-12)
            # healthy volunteers have one rate for every field
            for setting in ("defocus_um", "tilt", "tilt_angle", "floaters"):
                assert getattr(scan, setting) == getattr(scans["angiovue_3mm"], setting)
            # one normal number is behind the black shift of every device, and one behind
            # its display gain
            shifts = [
                scans[one].black_shift / BLACK_SHIFT_SD[one] for one in (name, "angiovue_3mm")
            ]
            assert shifts[0] == pytest.approx(shifts[1], rel=1e-12)
            if DISPLAY_GAIN_SD[name]:
                normal = math.log(scan.display_gain) / DISPLAY_GAIN_SD[name]
                of_another = math.log(scans["plex_6mm"].display_gain) / 0.063
                lowest = math.log(DISPLAY_GAIN_LEAST[name] or 1e-9) / DISPLAY_GAIN_SD[name]
                if of_another < lowest:
                    of_another = 2 * lowest - of_another
                assert normal == pytest.approx(of_another, rel=1e-9)


def test_a_device_whose_white_is_set_for_every_picture_has_no_display_gain() -> None:
    for name in ("triton_3mm", "triton_6mm"):
        assert PRESETS[name].display.white_percentile is not None
        assert PRESETS[name].display_gain_sd == 0.0
        for amount in (1.0, 0.5):
            for scan in scans_of(name, "clinic", amount)[:300]:
                assert scan.display_gain == 1.0


def test_the_preset_is_left_as_it_was() -> None:
    before = {name: copy.deepcopy(device) for name, device in PRESETS.items()}
    changed = preset("plex_3mm", display_gain_sd=0.2)
    twin = copy.deepcopy(changed)

    for seed in range(20):
        draw(changed, seed, 1.0, "clinic")
        for device in PRESETS.values():
            draw(device, seed, 0.5, "clinic", ("signal", "tilt"))

    assert changed == twin and PRESETS == before
    # a changed preset is read as it is
    wider = [math.log(draw(changed, seed).display_gain) for seed in range(300)]
    as_it_was = [math.log(draw(P3, seed).display_gain) for seed in range(300)]
    assert np.std(wider) == pytest.approx(np.std(as_it_was) * 0.2 / 0.063, rel=1e-9)


def test_no_other_generator_is_read_or_advanced() -> None:
    numpy_before = np.random.get_state()
    python_before = random.getstate()

    for seed in range(50):
        draw(A6, seed, 1.0, "clinic")
        draw(P3, seed, 0.5, "healthy", ("motion",))

    numpy_after = np.random.get_state()
    assert numpy_after[0] == numpy_before[0]
    assert np.array_equal(numpy_after[1], numpy_before[1])
    assert numpy_after[2:] == numpy_before[2:]
    assert random.getstate() == python_before


def imported_by(module: Any) -> set[str]:
    """Every module that the import statements of a module name, at any depth."""
    names: set[str] = set()
    for node in ast.walk(ast.parse(Path(module.__file__).read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0 and node.module
            names.add(node.module)
    return names


def test_the_randomiser_imports_nothing_of_the_growth_engine() -> None:
    imported = imported_by(randomise)

    assert {"numpy", "vivarium_eye_vessels.octa.presets"} <= imported
    of_the_package = {name for name in imported if name.startswith("vivarium")}
    assert of_the_package == {"vivarium_eye_vessels.octa.presets"}
    assert not any(name.split(".")[0] == "random" for name in imported)
    # and a process that draws scans has loaded neither the engine nor Vivarium
    script = "\n".join(
        [
            "import sys",
            "from vivarium_eye_vessels.octa import presets, randomise",
            "randomise.draw(presets.PRESETS['plex_6mm'], 7, 1.0, 'clinic')",
            "print('\\n'.join(sorted(name for name in sys.modules if 'vivarium' in name)))",
        ]
    )
    loaded = subprocess.run(
        [sys.executable, "-c", script],
        check=True,
        capture_output=True,
        text=True,
        env=os.environ,
    ).stdout.split()

    assert "vivarium_eye_vessels.octa.randomise" in loaded
    assert all(name.startswith("vivarium_eye_vessels") for name in loaded), loaded
    assert not any(".retina" in name or ".components" in name for name in loaded), loaded


def test_a_fresh_process_draws_the_same_scans() -> None:
    asked = [
        (name, seed, 0.7, "clinic")
        for name in ("angiovue_3mm", "plex_6mm")
        for seed in (0, 1, 2, 779, 2**64 + 5)
    ]
    script = "\n".join(
        [
            "from vivarium_eye_vessels.octa import presets, randomise",
            f"for name, seed, amount, population in {asked!r}:",
            "    device = presets.PRESETS[name]",
            "    print(repr(randomise.draw(device, seed, amount, population)))",
        ]
    )

    printed = subprocess.run(
        [sys.executable, "-c", script],
        check=True,
        capture_output=True,
        text=True,
        env=os.environ,
    ).stdout.splitlines()

    assert printed == [repr(draw(PRESETS[name], *rest)) for name, *rest in asked]


# ----------------------------------------------------------------------------
# less of the amount, and healthy eyes, take artifacts away and add none
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("name", NAMES)
def test_an_artifact_at_half_the_amount_is_there_at_the_whole(name: str) -> None:
    device = PRESETS[name]
    seen = dict.fromkeys(ARTIFACTS, 0)
    for population in POPULATIONS:
        for seed in range(200):
            half = draw(device, seed, 0.5, population)
            whole = draw(device, seed, 1.0, population)
            for artifact, size in amounts_of(half).items():
                if size:
                    seen[artifact] += 1
                    # there, and no smaller
                    assert amounts_of(whole)[artifact] >= size, (seed, population, artifact)
            if half.tilt:
                assert (whole.tilt, whole.tilt_angle) == (half.tilt, half.tilt_angle)

    wide = device.field_mm > 4
    assert all(count > 0 for artifact, count in seen.items() if artifact != "vignette")
    assert (seen["vignette"] > 0) == wide


@pytest.mark.parametrize("name", NAMES)
def test_an_artifact_of_a_healthy_scan_is_there_in_the_clinic(name: str) -> None:
    device = PRESETS[name]
    by_the_population = {"defocus_um", "tilt", "tilt_angle", "floaters"}
    seen = 0
    for amount in (1.0, 0.5):
        for seed in range(200):
            healthy = draw(device, seed, amount, "healthy")
            clinic = draw(device, seed, amount, "clinic")
            for artifact, size in amounts_of(healthy).items():
                if size:
                    seen += 1
                    assert amounts_of(clinic)[artifact] >= size, (seed, amount, artifact)
            # whatever does not go by the rates of a population is the same
            for setting in set(SETTINGS) - by_the_population:
                assert getattr(healthy, setting) == getattr(clinic, setting), setting

    assert seen >= 20


def test_the_rates_of_the_clinic_are_not_below_those_of_healthy_eyes() -> None:
    for name in NAMES:
        healthy, clinic = rates(PRESETS[name], "healthy"), rates(PRESETS[name], "clinic")
        assert all(healthy[artifact] <= clinic[artifact] for artifact in healthy), name


def test_more_of_the_amount_never_takes_an_artifact_away() -> None:
    amounts = [0.0, 0.05, 0.1, 0.25, 0.4, 0.5, 0.75, 0.9, 1.0]
    for seed in range(200):
        steps = [amounts_of(draw(A6, seed, amount, "clinic")) for amount in amounts]
        for less, more in zip(steps, steps[1:]):
            for artifact in ARTIFACTS:
                if less[artifact]:
                    assert more[artifact] >= less[artifact], (seed, artifact)
        assert not any(steps[0].values())


def test_a_seed_is_the_same_scan_at_every_amount_only_weaker() -> None:
    near = {"rel": 1e-12, "abs": 1e-15}
    for name in ("angiovue_3mm", "plex_6mm"):
        device = PRESETS[name]
        for seed in range(200):
            whole = draw(device, seed, 1.0, "clinic")
            for amount in (0.25, 0.5, 0.75):
                part = draw(device, seed, amount, "clinic")
                # a size that is added is multiplied by the amount
                assert part.signal == pytest.approx(amount * whole.signal, **near)
                assert part.black_shift == pytest.approx(amount * whole.black_shift, **near)
                assert part.motion == pytest.approx(amount * whole.motion, **near)
                assert part.tails - 1 == pytest.approx(amount * (whole.tails - 1), abs=1e-14)
                # a factor is raised to the amount
                for factor in ("display_gain", "speckle", "background"):
                    raised = getattr(whole, factor) ** amount
                    assert getattr(part, factor) == pytest.approx(raised, **near)
                # an artifact that is still there is the one it was
                for setting in ("defocus_um", "tilt", "tilt_angle", "vignette", "blinks"):
                    if getattr(part, setting):
                        assert getattr(part, setting) == getattr(whole, setting)
                assert part.floaters <= whole.floaters and part.processing == 1.0


# ----------------------------------------------------------------------------
# nothing of the amount, an amount that is none, and a choice of settings
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("name", NAMES)
def test_no_amount_gives_the_nominal_scan_without_motion(name: str) -> None:
    still = dataclasses.replace(Acquisition(), motion=0.0)
    for population in POPULATIONS:
        for seed in range(100):
            for amount in (0.0, 0, -0.0, np.float64(0.0)):
                scan = draw(PRESETS[name], seed, amount, population)
                assert scan == still
                # every factor 1 and every added size 0, with no sign left on a zero
                assert repr(scan) == repr(still)
    assert dataclasses.asdict(still) == {**NOMINAL, "motion": 0.0}


NO_AMOUNTS = [-0.1, 1.1, -1e-12, 1 + 1e-12, 2, -1, math.nan, math.inf, "1", None, True, [0.5]]


@pytest.mark.parametrize("amount", NO_AMOUNTS)
def test_an_amount_outside_0_to_1_is_refused(amount: Any) -> None:
    with pytest.raises(ValueError, match="amount .* from 0 to 1; got") as refusal:
        draw(A3, 7, amount)

    assert repr(amount) in str(refusal.value)


def test_an_amount_may_come_in_any_kind_of_number() -> None:
    for half in (0.5, np.float64(0.5), np.float32(0.5), Fraction(1, 2)):
        assert draw(A6, 779, half, "clinic") == draw(A6, 779, 0.5, "clinic")
    for whole in (1, 1.0, np.int64(1)):
        assert draw(A6, 779, whole, "clinic") == draw(A6, 779, population="clinic")


def test_only_keeps_the_named_settings_and_leaves_the_others_nominal() -> None:
    nominal = Acquisition()
    for seed in range(60):
        whole = draw(A6, seed, 1.0, "clinic")
        for name in SETTINGS:
            alone = draw(A6, seed, 1.0, "clinic", only=(name,))
            # switching the others off does not move the one that is kept
            assert getattr(alone, name) == getattr(whole, name), (seed, name)
            kept = {name, "tilt_angle"} if name == "tilt" else {name}
            for other in set(SETTINGS) - kept:
                assert getattr(alone, other) == getattr(nominal, other), (seed, name, other)
        assert draw(A6, seed, 1.0, "clinic", only=()) == nominal
        assert draw(A6, seed, 1.0, "clinic", only=SETTINGS) == whole
        # a list, a tuple or a set of names, in any order, a name twice
        some = draw(A6, seed, 1.0, "clinic", only=["motion", "signal", "motion"])
        assert some == draw(A6, seed, 1.0, "clinic", only={"signal", "motion"})
        assert some == dataclasses.replace(nominal, signal=whole.signal, motion=whole.motion)


def test_a_scan_without_its_motion_setting_has_the_motion_of_the_device() -> None:
    # the nominal value of the motion is 1; no amount gives 0 where the motion is kept
    assert draw(A3, 7, only=("signal",)).motion == 1.0
    assert draw(A3, 7, 0.0, only=("signal",)) == Acquisition()
    assert draw(A3, 7, 0.0, only=("signal", "motion")) == Acquisition(motion=0.0)
    assert draw(A3, 7, 0.0).motion == 0.0


def test_a_tilt_is_kept_with_its_direction() -> None:
    nominal = Acquisition()
    tilted = [seed for seed in range(300) if draw(A6, seed, 1.0, "clinic").tilt]
    assert len(tilted) > 60
    for seed in tilted:
        whole = draw(A6, seed, 1.0, "clinic")
        kept = draw(A6, seed, 1.0, "clinic", only=("tilt",))
        assert kept == dataclasses.replace(
            nominal, tilt=whole.tilt, tilt_angle=whole.tilt_angle
        )
        # the direction alone can be kept as well
        turned = draw(A6, seed, 1.0, "clinic", only=("tilt_angle",))
        assert turned == dataclasses.replace(nominal, tilt_angle=whole.tilt_angle)
    # a scan without a tilt has no direction
    level = [draw(A6, seed, 1.0, "clinic") for seed in range(300) if seed not in tilted]
    assert all(scan.tilt_angle == 0.0 for scan in level)


@pytest.mark.parametrize(
    "only, unknown",
    [
        (("signal", "defocus"), "['defocus']"),
        (("Signal",), "['Signal']"),
        (["blink", "motion", "gain"], "['blink', 'gain']"),
        ((7,), "[7]"),
        ((None, "tilt"), "[None]"),
        ({"amount"}, "['amount']"),
    ],
)
def test_a_name_in_only_that_is_no_setting_is_refused(only: Any, unknown: str) -> None:
    with pytest.raises(ValueError, match="Unknown settings in only") as refusal:
        draw(A3, 7, only=only)

    assert unknown in str(refusal.value)
    # the message says what a scan has
    assert all(repr(name) in str(refusal.value) for name in SETTINGS)


@pytest.mark.parametrize("only", ["signal", b"signal", 5, 0.5, True])
def test_only_takes_names_as_a_list(only: Any) -> None:
    with pytest.raises(ValueError, match="only takes the names of the settings .* as a list"):
        draw(A3, 7, only=only)


@pytest.mark.parametrize("device", ["angiovue_3mm", None, 3, dataclasses.asdict(A3), Preset])
def test_what_is_no_preset_is_refused(device: Any) -> None:
    with pytest.raises(ValueError, match="draw takes a Preset"):
        draw(device, 7)


@pytest.mark.parametrize("population", ["Healthy", "patients", "", None, 1, ("healthy",)])
def test_a_population_that_does_not_exist_is_refused(population: Any) -> None:
    with pytest.raises(ValueError, match="Unknown population") as refusal:
        draw(A3, 7, 1.0, population)

    assert repr(population) in str(refusal.value)
    assert all(repr(name) in str(refusal.value) for name in ("healthy", "clinic"))


def test_healthy_eyes_are_the_population_unless_another_is_named() -> None:
    assert POPULATIONS == ("healthy", "clinic")
    for seed in range(50):
        assert draw(A6, seed) == draw(A6, seed, 1.0, "healthy")
        assert draw(A6, seed) == draw(A6, seed, amount=1.0, population="healthy", only=None)


def test_a_spread_of_the_display_gain_below_nothing_is_refused() -> None:
    with pytest.raises(ValueError, match="'display_gain_sd' of the preset 'plex_3mm'"):
        draw(preset("plex_3mm", display_gain_sd=-0.063), 7)


# ----------------------------------------------------------------------------
# the rates, spreads and ranges of the table
# ----------------------------------------------------------------------------
FIELDS_AND_POPULATIONS = [
    ("angiovue_3mm", "healthy"),
    ("angiovue_3mm", "clinic"),
    ("plex_6mm", "healthy"),
    ("plex_6mm", "clinic"),
]


@pytest.mark.parametrize("name, population", FIELDS_AND_POPULATIONS)
@pytest.mark.parametrize("amount", [1.0, 0.5])
def test_the_rates_of_the_artifacts_are_those_of_the_table(
    name: str, population: str, amount: float
) -> None:
    scans = scans_of(name, population, amount)
    assert len(scans) == 2000

    for artifact, rate in rates(PRESETS[name], population).items():
        share = np.mean(values_of(scans, ARTIFACTS[artifact]) > 0)
        expected = rate * amount
        within = 3 * standard_error(expected, len(scans))
        assert abs(share - expected) <= within, (artifact, share, expected)


def test_the_rates_are_those_of_healthy_eyes_and_of_the_clinic_at_two_fields() -> None:
    assert rates(A3, "healthy") == rates(P6, "healthy") | {"vignette": 0.0}
    assert rates(A3, "healthy") == {
        "defocus": 0.022,
        "tilt": 0.039,
        "floaters": 0.039,
        "blinks": 0.099,
        "vignette": 0.0,
    }
    assert rates(P3, "clinic") == {
        "defocus": 0.190,
        "tilt": 0.073,
        "floaters": 0.153,
        "blinks": 0.099,
        "vignette": 0.0,
    }
    assert rates(A6, "clinic") == {
        "defocus": 0.271,
        "tilt": 0.368,
        "floaters": 0.326,
        "blinks": 0.099,
        "vignette": 0.3,
    }
    # a field of exactly 4 mm is not a wide one
    seeds = range(300)
    square = preset("angiovue_3mm", field_mm=4.0)
    as_3_mm = [draw(A3, seed, 1.0, "clinic") for seed in seeds]
    assert [draw(square, seed, 1.0, "clinic") for seed in seeds] == as_3_mm
    a_little_wider = preset("angiovue_3mm", field_mm=4.01)
    as_6_mm = [
        draw(preset("angiovue_3mm", field_mm=6.0), seed, 1.0, "clinic") for seed in seeds
    ]
    assert [draw(a_little_wider, seed, 1.0, "clinic") for seed in seeds] == as_6_mm
    assert as_3_mm != as_6_mm
    # which are the scans of the preset of 6 mm of the device but for the motion, whose
    # shape that preset does not bring
    of_the_preset = [draw(A6, seed, 1.0, "clinic") for seed in seeds]
    assert of_the_preset != as_6_mm
    assert [dataclasses.replace(scan, motion=1.0) for scan in of_the_preset] == [
        dataclasses.replace(scan, motion=1.0) for scan in as_6_mm
    ]


def test_the_signal_is_a_normal_number_that_is_cut() -> None:
    signal = values_of(scans_of("angiovue_3mm", "healthy", 1.0), "signal")
    least, most = NUMBERS["signal_range"]
    # what the cut leaves of the mean and of the spread of the normal number
    places = (np.arange(400_000) + 0.5) / 400_000
    cut = np.clip(NUMBERS["signal_sd"] * ndtri(places), least, most)
    count = len(signal)

    assert signal.min() >= least and signal.max() == most
    assert abs(signal.mean() - cut.mean()) <= 3 * cut.std() / math.sqrt(count)
    assert abs(signal.std() - cut.std()) <= 3 * cut.std() / math.sqrt(2 * count)
    at_the_cut = float(np.mean(cut == most))
    assert at_the_cut == pytest.approx(0.02275, abs=1e-4)
    assert abs(np.mean(signal == most) - at_the_cut) <= 3 * standard_error(at_the_cut, count)


@pytest.mark.parametrize(
    "name, factor, spread",
    [
        ("angiovue_3mm", "speckle", 0.10),
        ("angiovue_3mm", "background", 0.15),
        ("angiovue_3mm", "display_gain", None),
        ("angiovue_6mm_hd", "display_gain", 0.034),
        ("plex_3mm", "display_gain", 0.063),
        ("plex_6mm", "display_gain", 0.063),
        ("plex_6mm", "speckle", 0.10),
    ],
)
def test_a_factor_is_log_normal_with_the_spread_of_the_table(
    name: str, factor: str, spread: float | None
) -> None:
    # no spread is given where it is a number of a preset that carries the notice
    spread = DISPLAY_GAIN_SD[name] if spread is None else spread
    for amount in (1.0, 0.5):
        logarithm = np.log(values_of(scans_of(name, "healthy", amount), factor))
        count, sd = len(logarithm), spread * amount
        assert abs(logarithm.mean()) <= 3 * sd / math.sqrt(count)
        assert abs(logarithm.std() - sd) <= 3 * sd / math.sqrt(2 * count)
    assert PRESETS[name].display_gain_sd == DISPLAY_GAIN_SD[name]


def test_the_black_shift_and_the_tails_are_normal_numbers() -> None:
    scans = scans_of("angiovue_3mm", "healthy", 1.0)
    count = len(scans)
    for setting, centre, sd in (("black_shift", 0.0, 0.01), ("tails", 1.0, 0.11)):
        values = values_of(scans, setting)
        assert abs(values.mean() - centre) <= 3 * sd / math.sqrt(count), setting
        assert abs(values.std() - sd) <= 3 * sd / math.sqrt(2 * count), setting
    assert values_of(scans, "tails").min() > 0


@pytest.mark.parametrize("name", ["angiovue_3mm", "plex_3mm", "plex_3mm_matched"])
def test_the_motion_is_a_gamma_number_of_mean_1(name: str) -> None:
    """With the shape that its preset brings, and with that of the randomiser for a
    preset that brings none."""
    motion = values_of(scans_of(name, "healthy", 1.0), "motion")
    shape = MOTION_SHAPE[name]
    count, variance = len(motion), 1 / shape

    assert MOTION_SHAPE["angiovue_3mm"] != MOTION_SHAPE["plex_3mm"] == NUMBERS["motion_shape"]
    assert motion.min() > 0
    assert abs(motion.mean() - 1) <= 3 * math.sqrt(variance / count)
    # the fourth moment of a gamma number of shape k about its mean is 3 + 6 / k times
    # the square of its variance
    spread_of_the_variance = variance * math.sqrt((2 + 6 / shape) / count)
    assert abs(motion.var() - variance) <= 3 * spread_of_the_variance
    # and the variance is not that of another shape
    others = set(MOTION_SHAPE.values()) - {shape}
    assert len(others) == 2
    for other in others:
        spread_with_the_other = (1 / other) * math.sqrt((2 + 6 / other) / count)
        assert abs(motion.var() - 1 / other) > 3 * spread_with_the_other
    half = values_of(scans_of(name, "healthy", 0.5), "motion")
    assert half == pytest.approx(0.5 * motion, rel=1e-12)


def test_the_sizes_of_the_artifacts_lie_in_their_ranges() -> None:
    scans = scans_of("plex_6mm", "clinic", 1.0)
    defocus = values_of(scans, "defocus_um")
    defocus = defocus[defocus > 0]
    tilt = values_of(scans, "tilt")
    angle = values_of(scans, "tilt_angle")[tilt > 0]
    tilt = tilt[tilt > 0]
    vignette = values_of(scans, "vignette")
    vignette = vignette[vignette > 0]

    assert min(len(defocus), len(tilt), len(vignette)) > 400
    assert 3 <= defocus.min() < 4 and 19 < defocus.max() < 20
    # one defocus in six is a strong one, between 10 and 20 um
    strong = np.mean(defocus >= 10)
    assert abs(strong - 1 / 6) <= 3 * standard_error(1 / 6, len(defocus))
    # a uniform number over a range has the standard deviation of the range / sqrt 12
    assert 0.05 <= tilt.min() < 0.06 and 0.29 < tilt.max() < 0.30
    assert abs(tilt.mean() - 0.175) <= 3 * 0.25 / math.sqrt(12 * len(tilt))
    assert 0 <= angle.min() < 0.3 and 6.0 < angle.max() < 2 * math.pi
    assert abs(angle.mean() - math.pi) <= 3 * 2 * math.pi / math.sqrt(12 * len(angle))
    assert 0 < vignette.min() < 0.01 and 0.19 < vignette.max() < 0.2
    assert abs(vignette.mean() - 0.1) <= 3 * 0.2 / math.sqrt(12 * len(vignette))
    # a field of 3 mm has no vignette, and no scan is processed otherwise than its device
    assert not values_of(scans_of("angiovue_3mm", "clinic", 1.0), "vignette").any()
    assert set(values_of(scans, "processing")) == {1.0}
    assert set(values_of(scans, "blinks")) == {0.0, 1.0}


@pytest.mark.parametrize("name, population", FIELDS_AND_POPULATIONS)
def test_the_floaters_are_a_poisson_number(name: str, population: str) -> None:
    for amount in (1.0, 0.5):
        floaters = values_of(scans_of(name, population, amount), "floaters")
        count = len(floaters)
        share = rates(PRESETS[name], population)["floaters"] * amount
        # the mean of the count is the one that gives the share of scans with a floater
        mean = -math.log(1 - share)
        assert abs(floaters.mean() - mean) <= 3 * math.sqrt(mean / count)
        assert abs(np.mean(floaters > 0) - share) <= 3 * standard_error(share, count)
        assert floaters.max() <= 6


# ----------------------------------------------------------------------------
# each setting by hand, with planted numbers
# ----------------------------------------------------------------------------
def test_a_scan_of_planted_numbers_of_no_account_is_the_nominal_scan(
    plant: Planting,
) -> None:
    plant(motion=0.5)
    # the median of a gamma number of mean 1: of the shape that three presets bring, of the
    # shape 1, which is an exponential number, and of the shape 3, the x with
    # exp(-3x) (1 + 3x + 9x^2 / 2) = 1/2
    by_hand = {
        under_notice.MOTION_SHAPE: under_notice.MEDIAN_AT_THE_SHAPE,
        1.0: math.log(2),
        3.0: 0.8913534,
    }
    x = 3 * by_hand[3.0]
    assert math.exp(-x) * (1 + x + x**2 / 2) == pytest.approx(0.5, abs=1e-6)

    for device in PRESETS.values():
        shape = MOTION_SHAPE[device.name]
        median_motion = stats.gamma.ppf(0.5, shape, scale=1 / shape)
        for population in POPULATIONS:
            scan = draw(device, 0, 1.0, population)
            assert scan == Acquisition(motion=scan.motion)
            assert scan.motion == pytest.approx(median_motion, rel=1e-12)
            assert scan.motion == pytest.approx(by_hand[shape], abs=1e-5)


# A standard normal number, and the signal that is made of it.
SIGNALS = [
    (1.0, 0.10),
    (-1.5, -0.15),
    (2.0, 0.20),
    (5.0, 0.20),
    (-3.5, -0.35),
    (-9.0, -0.35),
]


@pytest.mark.parametrize("normal, signal", SIGNALS)
def test_the_planted_signal_is_cut_and_scaled(
    plant: Planting, normal: float, signal: float
) -> None:
    plant(signal=normal)

    assert draw(A3, 0).signal == pytest.approx(signal, abs=1e-15)
    assert draw(A3, 0, 0.5).signal == pytest.approx(0.5 * signal, abs=1e-15)
    assert draw(P6, 0, 0.1, "clinic").signal == pytest.approx(0.1 * signal, abs=1e-15)


def test_the_planted_factors_and_shifts(plant: Planting) -> None:
    plant(display_gain=2.0, speckle=-1.0, background=3.0, black_shift=-2.0, tails=1.0)

    for name, spread in DISPLAY_GAIN_SD.items():
        for amount in (1.0, 0.5, 0.25):
            scan = draw(PRESETS[name], 0, amount)
            gain = math.exp(2.0 * spread * amount)
            assert scan.display_gain == pytest.approx(gain, rel=1e-14)
            speckle = math.exp(-SPECKLE_SD[name] * amount)
            assert scan.speckle == pytest.approx(speckle, rel=1e-14)
            background = math.exp(3.0 * BACKGROUND_SD[name] * amount)
            assert scan.background == pytest.approx(background, rel=1e-14)
            shift = -2.0 * BLACK_SHIFT_SD[name] * amount
            assert scan.black_shift == pytest.approx(shift, rel=1e-14)
            assert scan.tails == pytest.approx(1 + 0.11 * amount, rel=1e-14)


def test_the_planted_tails_are_not_below_nothing(plant: Planting) -> None:
    plant(tails=-20.0)

    assert draw(A3, 0).tails == 0.0
    assert draw(A3, 0, 0.5).tails == 0.5
    assert draw(A3, 0, 0.0).tails == 1.0


# Three uniform numbers (whether there is a defocus, whether it is a strong one, where in
# its range it lies) and the defocus of a healthy eye, of a scan of the clinic on a field
# of 3 mm and of one on a field of 6 mm, um.
DEFOCUS = [
    ((0.0219, 0.9, 0.5), (6.5, 6.5, 6.5)),
    ((0.0221, 0.9, 0.5), (0.0, 6.5, 6.5)),
    ((0.1899, 0.9, 0.0), (0.0, 3.0, 3.0)),
    ((0.1901, 0.9, 0.5), (0.0, 0.0, 6.5)),
    ((0.2709, 0.5, 1.0), (0.0, 0.0, 10.0)),
    ((0.2711, 0.5, 0.5), (0.0, 0.0, 0.0)),
    ((0.0, 0.1666, 0.5), (15.0, 15.0, 15.0)),
    ((0.0, 0.1667, 0.5), (6.5, 6.5, 6.5)),
    ((0.0, 0.0, 0.25), (12.5, 12.5, 12.5)),
]


@pytest.mark.parametrize("uniform, defocus_um", DEFOCUS)
def test_a_planted_defocus(
    plant: Planting, uniform: tuple[float, ...], defocus_um: tuple[float, ...]
) -> None:
    healthy, clinic, clinic_on_a_wide_field = defocus_um
    plant(defocus_um=uniform)

    assert draw(A3, 0).defocus_um == pytest.approx(healthy, abs=1e-12)
    assert draw(P6, 0).defocus_um == pytest.approx(healthy, abs=1e-12)
    assert draw(A3, 0, 1.0, "clinic").defocus_um == pytest.approx(clinic, abs=1e-12)
    wide = draw(P6, 0, 1.0, "clinic")
    assert wide.defocus_um == pytest.approx(clinic_on_a_wide_field, abs=1e-12)


def test_half_the_amount_halves_the_rate_of_a_planted_defocus_and_leaves_its_size(
    plant: Planting,
) -> None:
    plant(defocus_um=(0.0949, 0.9, 0.5))
    assert draw(A3, 0, 0.5, "clinic").defocus_um == pytest.approx(6.5)

    plant(defocus_um=(0.0951, 0.9, 0.5))
    assert draw(A3, 0, 0.5, "clinic").defocus_um == 0.0
    assert draw(A3, 0, 1.0, "clinic").defocus_um == pytest.approx(6.5)


def test_a_planted_tilt_and_vignette(plant: Planting) -> None:
    plant(tilt=(0.0729, 0.4, 0.25), vignette=(0.2999, 0.75))
    scan = draw(A3, 0, 1.0, "clinic")
    assert (scan.tilt, scan.tilt_angle) == pytest.approx((0.05 + 0.25 * 0.4, math.pi / 2))
    assert scan.vignette == 0.0
    wide = draw(P6, 0, 1.0, "clinic")
    assert (wide.tilt, wide.tilt_angle) == pytest.approx((0.15, math.pi / 2))
    assert wide.vignette == pytest.approx(0.15)
    # no tilt in a healthy eye, and no vignette at less of the amount
    healthy = draw(P6, 0, 1.0, "healthy")
    assert (healthy.tilt, healthy.tilt_angle) == (0.0, 0.0)
    assert healthy.vignette == pytest.approx(0.15)
    assert draw(P6, 0, 0.99, "clinic").vignette == 0.0

    plant(tilt=(0.0731, 0.4, 0.25), vignette=(0.3001, 0.75))
    scan = draw(A3, 0, 1.0, "clinic")
    assert (scan.tilt, scan.tilt_angle, scan.vignette) == (0.0, 0.0, 0.0)
    assert draw(P6, 0, 1.0, "clinic").tilt == pytest.approx(0.15)
    assert draw(P6, 0, 1.0, "clinic").vignette == 0.0


def test_planted_floaters_and_a_planted_blink(plant: Planting) -> None:
    # the share of scans of the clinic with a floater on a wide field, the mean of the
    # Poisson number that is above 0 in that share, and the shares with more than one
    # and more than two
    share = 0.326
    mean = -math.log(1 - share)
    more_than_one = share - (1 - share) * mean
    more_than_two = more_than_one - (1 - share) * mean**2 / 2
    assert mean == pytest.approx(0.3945, abs=1e-4)
    assert (more_than_one, more_than_two) == pytest.approx((0.0601, 0.0077), abs=1e-4)

    for uniform, floaters in (
        (GREATEST, 0),
        (share + 1e-9, 0),
        (share, 0),
        (share - 1e-9, 1),
        (more_than_one + 1e-9, 1),
        (more_than_one - 1e-9, 2),
        (more_than_two + 1e-9, 2),
        (more_than_two - 1e-9, 3),
    ):
        plant(floaters=uniform, blinks=uniform)
        scan = draw(P6, 0, 1.0, "clinic")
        assert scan.floaters == floaters, uniform
        assert scan.blinks == int(uniform < 0.099)
    # at half the amount the share of scans with a floater, or with a blink, is halved
    plant(floaters=share / 2 - 1e-9, blinks=0.0494)
    half = draw(P6, 0, 0.5, "clinic")
    assert (half.floaters, half.blinks) == (1, 1)
    plant(floaters=share / 2 + 1e-9, blinks=0.0496)
    half, whole = draw(P6, 0, 0.5, "clinic"), draw(P6, 0, 1.0, "clinic")
    assert (half.floaters, half.blinks) == (0, 0)
    assert (whole.floaters, whole.blinks) == (1, 1)


def test_the_least_uniform_number_gives_every_artifact_and_a_scan_all_the_same(
    plant: Planting,
) -> None:
    least = {"defocus_um": 0.0, "tilt": 0.0, "floaters": 0.0, "blinks": 0.0, "motion": 0.0}
    plant(**least, vignette=(0.0, 0.5))

    for population in POPULATIONS:
        scan = draw(P6, 0, 1.0, population)
        assert (scan.defocus_um, scan.tilt, scan.tilt_angle) == (10.0, 0.05, 0.0)
        assert (scan.vignette, scan.blinks, scan.motion) == (0.1, 1, 0.0)
        # no number is below every probability of more floaters: the count ends where
        # the probability has no digits left
        assert 20 < scan.floaters < 1000
    # at no amount there is none of it
    assert draw(P6, 0, 0.0, "clinic") == Acquisition(motion=0.0)


def test_the_greatest_uniform_number_gives_no_artifact_and_much_motion(
    plant: Planting,
) -> None:
    plant(motion=GREATEST)

    scan = draw(P6, 0, 1.0, "clinic")
    assert not any(amounts_of(scan).values())
    # an exponential number at the greatest uniform number, which is 2^-53 below 1
    assert scan.motion == pytest.approx(53 * math.log(2), rel=1e-12)
    assert 36 < scan.motion < 37
    # and with the shape that a preset brings
    least, most = under_notice.GREATEST_AT_THE_SHAPE
    assert least < draw(T3, 0, 1.0, "clinic").motion < most
    # unless every scan has the artifact
    every = {"blinks_rate": 1.0, "vignette_rate": 1.0, "tilt_rate_clinic": (1.0, 1.0)}
    scan = draw(P6, 0, 1.0, "clinic", params=every)
    assert scan.blinks == 1 and scan.tilt > 0 and scan.vignette > 0
    assert (scan.defocus_um, scan.floaters) == (0.0, 0)


# ----------------------------------------------------------------------------
# the numbers and where they come from
# ----------------------------------------------------------------------------
def test_the_numbers_of_the_randomiser_are_those_of_the_table() -> None:
    assert list(PARAMS) == list(NUMBERS)
    for name, value in NUMBERS.items():
        assert PARAMS[name] == value, name
        assert type(PARAMS[name]) is type(value), name
    assert {name: PRESETS[name].display_gain_sd for name in NAMES} == DISPLAY_GAIN_SD
    # what a preset brings is a number of the table: the shape of the motion; or that, the
    # spreads of the black and of the speckle and the least gain; or these two spreads and
    # those of the signal and of the background
    assert list(presets.RANDOMISER) == NAMES
    of_two = {
        "plex_3mm_matched": {
            "motion_shape",
            "black_shift_sd",
            "speckle_sd",
            "display_gain_least",
        },
        "plex_3mm_export": {"black_shift_sd", "speckle_sd", "signal_sd", "background_sd"},
    }
    for name, brought in presets.RANDOMISER.items():
        of_the_notice = {"motion_shape"} if name in under_notice.NAMES else set()
        assert set(brought) == of_two.get(name, of_the_notice), name
        assert {**PARAMS, **brought}["display_gain_least"] == DISPLAY_GAIN_LEAST[name], name
        assert {**PARAMS, **brought}["signal_sd"] == SIGNAL_SD[name], name
        assert {**PARAMS, **brought}["background_sd"] == BACKGROUND_SD[name], name
        assert {**PARAMS, **brought}["motion_shape"] == MOTION_SHAPE[name], name
        assert {**PARAMS, **brought}["black_shift_sd"] == BLACK_SHIFT_SD[name], name
        assert {**PARAMS, **brought}["speckle_sd"] == SPECKLE_SD[name], name
        assert all(type(value) is float for value in brought.values()), name


def test_the_numbers_of_a_scan_of_a_preset_are_those_that_it_brings() -> None:
    """The numbers of the randomiser, those of a preset in their place, and those of a
    call in the place of both."""
    for name in NAMES:
        device = PRESETS[name]
        of_the_preset = parameters(None, device)
        assert of_the_preset == {
            **PARAMS,
            "motion_shape": MOTION_SHAPE[name],
            "black_shift_sd": BLACK_SHIFT_SD[name],
            "speckle_sd": SPECKLE_SD[name],
            "signal_sd": SIGNAL_SD[name],
            "background_sd": BACKGROUND_SD[name],
            "display_gain_least": DISPLAY_GAIN_LEAST[name],
        }
        assert of_the_preset == parameters({}, device) == parameters(preset=device)
        assert type(of_the_preset["motion_shape"]) is float
        # a preset that was made of one brings what that one brings
        assert parameters(None, preset(name, display_gain_sd=0.2)) == of_the_preset
        given = parameters(
            {"motion_shape": 4, "black_shift_sd": 0, "speckle_sd": 0.3}, device
        )
        assert given == {
            **PARAMS,
            "motion_shape": 4.0,
            "black_shift_sd": 0.0,
            "speckle_sd": 0.3,
            "signal_sd": SIGNAL_SD[name],
            "background_sd": BACKGROUND_SD[name],
            "display_gain_least": DISPLAY_GAIN_LEAST[name],
        }
        # a number of a call that leaves the others alone leaves them to the preset
        assert parameters({"speckle_sd": 0.3}, device) == {**of_the_preset, "speckle_sd": 0.3}
    assert parameters(None, None) == PARAMS
    # the numbers of the presets and of the randomiser are left as they were
    brought = {"motion_shape": under_notice.MOTION_SHAPE}
    assert presets.RANDOMISER["triton_3mm"] == brought and PARAMS == NUMBERS
    for no_preset in ("triton_3mm", 7, {"name": "triton_3mm"}, Preset):
        with pytest.raises(ValueError, match="those of a scan of a Preset, or of no preset"):
            parameters(None, no_preset)  # type: ignore[arg-type]
    # what a call gives is checked whatever the preset brings
    with pytest.raises(ValueError, match="'motion_shape' .* shape of a gamma number"):
        parameters({"motion_shape": 0}, T3)


def test_no_scan_of_the_matched_preset_is_darker_than_the_darkest_published_pair() -> None:
    """The gain of a scan below the least one is mirrored at it, on the logarithm, and any
    other stays as it was drawn; at half the amount the gain is the root of that. The mean of
    the logarithm is then that of the gains of the four published pairs, which the entry of
    evidence names, as it names the share of the scans that were darker. With the least gain
    of the randomiser, 0, every gain stays, and one above 1 is refused: the nominal scan has
    the gain 1."""
    least = presets.RANDOMISER[M3.name]["display_gain_least"]
    entry = presets.RANDOMISER_EVIDENCE[M3.name]["display_gain_least"]
    of_the_pairs = [float(one) for one in re.findall(r"\b\d\.\d\d(?=,| and| times)", entry)][
        :4
    ]
    assert of_the_pairs == [1.13, 0.85, 1.0, 2.03] and least == min(of_the_pairs)

    as_drawn = [draw(M3, seed, params={"display_gain_least": 0}) for seed in range(SEEDS)]
    before = values_of(tuple(as_drawn), "display_gain")
    after = values_of(scans_of(M3.name, "healthy", 1.0), "display_gain")
    lower = before < least
    assert 0.29 < lower.mean() < 0.38 and "a third of the scans had a lower one" in entry
    assert 0.07 < (before < 0.6).mean() < 0.11 and "nine in a hundred one below 0.6" in entry
    assert after.min() >= least
    assert (after[~lower] == before[~lower]).all()
    assert after[lower] == pytest.approx(least**2 / before[lower], rel=1e-12)
    half = values_of(scans_of(M3.name, "healthy", 0.5), "display_gain")
    assert half == pytest.approx(np.sqrt(after), rel=1e-12)
    mean = float(np.log(of_the_pairs).mean())
    assert abs(np.log(after).mean() - mean) < 0.02 and f"{mean:.2f}" in entry
    # so the gains of drawn scans lie closer together than the spread of the preset says, by
    # the rule of a normal number that is folded at the logarithm of the least gain
    at, spread = -math.log(least), M3.display_gain_sd
    of_a_folded = stats.foldnorm.std(at / spread, scale=spread)
    assert of_a_folded == pytest.approx(0.25, abs=0.005) and of_a_folded < 0.7 * spread
    assert np.log(after).std() == pytest.approx(of_a_folded, abs=0.02)
    assert np.log(before).std() == pytest.approx(spread, abs=0.03)
    assert f"the standard deviation {of_a_folded:.2f}" in entry
    of_the_spread = presets.EVIDENCE[M3.name]["display_gain_sd"]
    assert f"the gains of drawn scans lie {of_a_folded:.2f} apart" in of_the_spread
    # nothing else of the scan moves with it
    for one, other in zip(as_drawn, scans_of(M3.name, "healthy", 1.0)):
        assert dataclasses.replace(one, display_gain=other.display_gain) == other
    # a device without a spread of the gain has the gain 1
    assert draw(preset(M3.name, display_gain_sd=0.0), 5).display_gain == 1.0
    with pytest.raises(ValueError, match="'display_gain_least' .* between 0 and 1"):
        parameters({"display_gain_least": 1.2}, M3)


@pytest.mark.parametrize(
    "device, least", [(P3, 0.95), (PRESETS["plex_3mm_export"], 0.9), (M3, 0.6)]
)
def test_a_least_gain_that_a_call_gives_holds_for_every_preset(
    device: Preset, least: float
) -> None:
    """The least gain is a number of the randomiser: one that a call gives stands in the
    place of that of the preset, and holds the gains of any preset with a spread. A gain below
    it is mirrored at it, on the logarithm."""
    given = {"display_gain_least": least}
    seeds = range(400)
    held = np.array([draw(device, seed, params=given).display_gain for seed in seeds])
    free = np.array(
        [
            draw(device, seed, params={"display_gain_least": 0.0}).display_gain
            for seed in seeds
        ]
    )
    lower = free < least
    assert 5 < lower.sum() < 200 and held.min() >= least
    assert held[lower] == pytest.approx(least**2 / free[lower], rel=1e-12)
    assert (held[~lower] == free[~lower]).all()


def test_the_motion_of_the_matched_preset_is_as_uneven_as_that_of_published_pictures() -> (
    None
):
    """The entry of evidence names how much of the motion of the preset five published
    pictures have, 1.35 times of it in the mean. The shape of a gamma number by maximum
    likelihood on these five is 3.2 where its mean is free and 2.5 where it is 1, as that of
    the randomiser is, and the preset has a whole number between the two. With the shape of the
    randomiser one scan in twenty moved more than any of the five, and one in 160 does now."""
    shape = presets.RANDOMISER[M3.name]["motion_shape"]
    entry = presets.RANDOMISER_EVIDENCE[M3.name]["motion_shape"]
    said = re.search(r"the five pictures have ([\d., and]+) times that motion", entry)
    assert said
    motion = np.array([float(one) for one in re.findall(r"\d\.\d\d", said.group(1))])
    assert len(motion) == 5
    with np.errstate(all="ignore"):
        fitted = stats.gamma.fit(motion, floc=0)[0]
        shapes = np.arange(1.0, 6.0, 0.01)
        likely = [stats.gamma.logpdf(motion, one, scale=1 / one).sum() for one in shapes]
        of_mean_1 = shapes[int(np.argmax(likely))]
        beyond = stats.gamma.sf(motion.max(), NUMBERS["motion_shape"])
        now = stats.gamma.sf(motion.max(), shape, scale=1 / shape)
    assert f"{motion.mean():.2f} times in the mean" in entry
    assert (
        f"By maximum likelihood the shape is {fitted:.1f} with a mean of their own and "
        f"{of_mean_1:.1f} with the mean 1" in entry
    )
    assert of_mean_1 < shape == round(shape) < fitted and shape == MOTION_SHAPE[M3.name]
    assert beyond == pytest.approx(1 / 20, abs=0.002)
    assert now == pytest.approx(1 / 160, rel=0.03) and "with 3 one in 160" in entry


def test_the_black_of_the_matched_preset_hardly_ever_falls_below_0() -> None:
    """A scan whose black lies below 0 has a grey in every place without a signal.
    ``plex_3mm_matched`` brings a spread with which that happens in one scan of a hundred: its
    black over 2.33, to three digits, whatever the black is. Its entry of evidence has the
    black, what is made of it, and in how many scans of a hundred it would be so with the
    spread of the randomiser. In a scan that is drawn for the preset a place without a signal
    is black, but for one in a hundred."""
    display = PRESETS["plex_3mm_matched"].display
    brought = presets.RANDOMISER["plex_3mm_matched"]["black_shift_sd"]
    assert brought == float(f"{display.black / 2.3263479:.3g}") == BLACK_SHIFT_SD[M3.name]
    assert presets._BLACK_SHIFT_SD == NUMBERS["black_shift_sd"]
    entry = presets.RANDOMISER_EVIDENCE["plex_3mm_matched"]["black_shift_sd"]
    said = re.match(
        r"D: derived from the black of the display of this preset, ([\d.]+) V: the spread with "
        r"which it falls below 0 in one scan of a hundred, ([\d.]+) / 2\.33 = ([\d.]+) V\. .* "
        r"with the 0\.01 V that the randomiser assumes for every device (\d+) scans of a "
        r"hundred would have none\. Data: ",
        entry,
    )
    assert said
    black, over, number, scans = (float(one) for one in said.groups())
    assert (black, over, number) == (display.black, display.black, brought)
    share = 0.5 * math.erfc(display.black / 0.01 / math.sqrt(2.0))
    assert scans == round(100.0 * share)

    shifts = np.array([draw(M3, seed).black_shift for seed in range(4000)])
    grey = grey_levels(
        np.zeros(1),
        display.black + shifts.min(),
        display.white,
        display.gamma,
        display.levels,
    )
    assert 0.004 < (display.black + shifts < 0.0).mean() < 0.02 and grey[0] > 0


def test_parameters_gives_the_numbers_with_others_in_their_place() -> None:
    assert parameters() == PARAMS == parameters({}) == parameters(None)
    merged = parameters(
        {
            "speckle_sd": np.float32(0.25),
            "blinks_rate": 0,
            "tilt_rate_clinic": [0.1, np.float64(0.4)],
            "defocus_range_um": np.array([2, 8]),
        }
    )

    assert merged == {
        **PARAMS,
        "speckle_sd": 0.25,
        "blinks_rate": 0.0,
        "tilt_rate_clinic": (0.1, 0.4),
        "defocus_range_um": (2.0, 8.0),
    }
    for name, value in merged.items():
        if isinstance(PARAMS[name], tuple):
            assert type(value) is tuple and [type(entry) for entry in value] == [float, float]
        else:
            assert type(value) is float, name
    # the defaults stay what they were, and what comes back is not theirs
    merged["signal_sd"] = 9.0
    assert PARAMS == NUMBERS


REFUSED_NUMBERS = [
    # a name that the randomiser does not have
    ({"speckle": 0.1}, r"Unknown parameters of the randomiser: \['speckle'\]"),
    ({"blink_rate": 0.1, "tilt": (0, 1)}, r"\['blink_rate', 'tilt'\]"),
    ({7: 0.1}, r"Unknown parameters of the randomiser: \[7\]"),
    # a pair as one number or of another length, a number as a pair
    ({"defocus_rate_clinic": 0.2}, "'defocus_rate_clinic' .* takes 2 numbers, like"),
    ({"defocus_rate_clinic": (0.2,)}, "'defocus_rate_clinic' .* takes 2 numbers"),
    ({"tilt_range": (0.05, 0.1, 0.3)}, "'tilt_range' .* takes 2 numbers"),
    ({"signal_range": "wide"}, "'signal_range' .* takes 2 numbers"),
    ({"signal_range": {-0.35, 0.2}}, "'signal_range' .* takes 2 numbers"),
    ({"signal_sd": (0.1, 0.2)}, "'signal_sd' .* takes one number, like 0.1"),
    ({"motion_shape": [2.5]}, "'motion_shape' .* takes one number"),
    # what is no finite number, or below 0
    ({"signal_sd": "0.1"}, "'signal_sd' .* takes numbers of 0 or more; got '0.1'"),
    ({"signal_sd": True}, "'signal_sd' .* takes numbers of 0 or more; got True"),
    ({"tails_sd": None}, "'tails_sd' .* takes numbers of 0 or more; got None"),
    ({"speckle_sd": -0.1}, "'speckle_sd' .* takes numbers of 0 or more"),
    ({"background_sd": math.nan}, "'background_sd' .* takes numbers of 0 or more"),
    ({"wide_field_mm": math.inf}, "'wide_field_mm' .* takes numbers of 0 or more"),
    ({"defocus_range_um": (-1, 10)}, "'defocus_range_um' .* takes numbers of 0 or more"),
    ({"signal_range": (-math.inf, 0.2)}, "'signal_range' .* takes finite numbers"),
    ({"signal_range": (-0.35, "0.2")}, "'signal_range' .* takes finite numbers"),
    # a share outside 0 to 1
    ({"blinks_rate": 1.5}, "'blinks_rate' .* takes numbers between 0 and 1; got 1.5"),
    ({"vignette_rate": -0.1}, "'vignette_rate' .* takes numbers between 0 and 1"),
    ({"defocus_strong_share": 2}, "'defocus_strong_share' .* between 0 and 1"),
    ({"tilt_rate_clinic": (0.1, 1.2)}, "'tilt_rate_clinic' .* between 0 and 1"),
    ({"defocus_rate_healthy": "rare"}, "'defocus_rate_healthy' .* between 0 and 1"),
    # a least gain above the nominal one or below 0, and what is no number
    ({"display_gain_least": 1.2}, "'display_gain_least' .* between 0 and 1; got 1.2"),
    ({"display_gain_least": -0.1}, "'display_gain_least' .* between 0 and 1; got -0.1"),
    ({"display_gain_least": math.nan}, "'display_gain_least' .* between 0 and 1; got nan"),
    ({"display_gain_least": "0.85"}, "'display_gain_least' .* between 0 and 1; got '0.85'"),
    ({"display_gain_least": True}, "'display_gain_least' .* between 0 and 1; got True"),
    # a whole number that no float holds
    ({"signal_sd": 10**400}, "'signal_sd' .* takes numbers of 0 or more; got 1000"),
    ({"tilt_range": (0, 10**400)}, "'tilt_range' .* takes numbers of 0 or more"),
    # a range that runs backwards
    ({"tilt_range": (0.3, 0.05)}, "'tilt_range' .* is a range, its least value first"),
    ({"signal_range": (0.2, -0.35)}, "'signal_range' .* is a range"),
    ({"defocus_strong_range_um": (20, 10)}, "'defocus_strong_range_um' .* is a range"),
    # every scan with a floater, and a gamma number without a shape
    ({"floaters_rate_healthy": 1.0}, "'floaters_rate_healthy' .* lies below 1"),
    ({"floaters_rate_clinic": (0.2, 1)}, "'floaters_rate_clinic' .* lies below 1"),
    ({"motion_shape": 0}, "'motion_shape' .* shape of a gamma number, above 0"),
]


@pytest.mark.parametrize("params, message", REFUSED_NUMBERS)
def test_parameters_refuses_what_the_randomiser_cannot_use(
    params: dict[Any, Any], message: str
) -> None:
    before = copy.deepcopy(PARAMS)

    with pytest.raises(ValueError, match=message):
        parameters(params)
    with pytest.raises(ValueError, match=message):
        draw(A3, 7, params=params)

    assert PARAMS == before


SHARES = [
    "display_gain_least",
    "defocus_rate_healthy",
    "defocus_rate_clinic",
    "defocus_strong_share",
    "tilt_rate_healthy",
    "tilt_rate_clinic",
    "vignette_rate",
    "floaters_rate_healthy",
    "floaters_rate_clinic",
    "blinks_rate",
]


@pytest.mark.parametrize("name", SHARES)
def test_a_rate_a_share_and_a_least_gain_lie_between_0_and_1(name: str) -> None:
    assert sorted(SHARES) == sorted(
        other
        for other in PARAMS
        if "_rate" in other or other.endswith("_share") or other.endswith("_least")
    )
    for outside in (-0.01, 1.01):
        value = (0.1, outside) if isinstance(PARAMS[name], tuple) else outside
        with pytest.raises(ValueError, match=f"{name!r} .* takes numbers between 0 and 1"):
            parameters({name: value})
    # the ends are shares as well, but that every scan has a floater
    least = (0.0, 0.0) if isinstance(PARAMS[name], tuple) else 0.0
    assert parameters({name: least})[name] == least
    if not name.startswith("floaters"):
        most = (1.0, 1.0) if isinstance(PARAMS[name], tuple) else 1.0
        assert parameters({name: most})[name] == most


def test_the_message_for_an_unknown_number_says_what_the_randomiser_has() -> None:
    with pytest.raises(ValueError, match="Unknown parameters") as refusal:
        parameters({"defocus_rate": 0.1})

    assert all(repr(name) in str(refusal.value) for name in PARAMS)
    for no_dict in ([("signal_sd", 0.1)], "signal_sd", 0.1):
        with pytest.raises(ValueError, match="given as a dict of names and values"):
            parameters(no_dict)  # type: ignore[arg-type]
        with pytest.raises(ValueError, match="given as a dict of names and values"):
            draw(A3, 7, params=no_dict)  # type: ignore[arg-type]


def test_draw_takes_other_numbers() -> None:
    other_rates = {
        "blinks_rate": 1.0,
        "defocus_rate_healthy": 1.0,
        "defocus_strong_share": 1.0,
        "defocus_strong_range_um": (12.0, 12.0),
        "tilt_rate_healthy": 0.0,
        "wide_field_mm": 2.0,
        "vignette_rate": 1.0,
        "vignette_range": (0.07, 0.07),
    }
    no_spread = {"signal_sd": 0, "speckle_sd": 0, "background_sd": 0, "tails_sd": 0}
    for seed in range(40):
        usual = draw(A3, seed)
        every = draw(A3, seed, params=other_rates)
        assert (every.blinks, every.defocus_um, every.tilt) == (1, 12.0, 0.0)
        assert every.vignette == pytest.approx(0.07)
        steady = draw(A3, seed, params=no_spread)
        assert (steady.signal, steady.speckle, steady.background, steady.tails) == (
            0,
            1,
            1,
            1,
        )
        doubled = draw(A3, seed, params={"speckle_sd": 0.2, "black_shift_sd": 0.02})
        assert doubled.speckle == pytest.approx(usual.speckle**2, rel=1e-12)
        assert doubled.black_shift == pytest.approx(2 * usual.black_shift, rel=1e-12)
        # what was not replaced is as it was
        assert doubled == dataclasses.replace(
            usual, speckle=doubled.speckle, black_shift=doubled.black_shift
        )
        # a shape that is given stands in the place of the one that a preset brings and
        # in the place of the randomiser's: the two presets then have one motion
        shaped = [draw(device, seed, params={"motion_shape": 4.0}) for device in (A3, P3)]
        assert shaped[0].motion == shaped[1].motion
        assert shaped[0].motion not in (usual.motion, draw(P3, seed).motion)
        assert shaped[0] == dataclasses.replace(usual, motion=shaped[0].motion)
    assert PARAMS == NUMBERS


def test_a_spread_beyond_all_numbers_ends_in_a_refusal_that_names_the_setting() -> None:
    with pytest.raises(ValueError, match="'speckle' of an Acquisition takes a finite number"):
        for seed in range(20):
            draw(A3, seed, params={"speckle_sd": 1e6})


def test_every_number_has_its_evidence_and_no_other_has() -> None:
    assert list(EVIDENCE) == list(PARAMS)
    for name, entry in EVIDENCE.items():
        assert isinstance(entry, str)
        # the kind of the number first: published, derived, fitted, experiment, assumed
        assert re.match(r"[PDFEA]: \S", entry), (name, entry)
        assert entry == entry.strip() and "  " not in entry and "{" not in entry, name
        assert entry.endswith("."), (name, entry)
    kinds = {name: entry[0] for name, entry in EVIDENCE.items()}
    assert kinds["speckle_sd"] == kinds["tails_sd"] == "F"
    assert kinds["background_sd"] == kinds["black_shift_sd"] == kinds["vignette_rate"] == "A"
    # the shape of the motion is assumed, and its entry says so and what was tried
    assert kinds["motion_shape"] == "A"
    assert EVIDENCE["motion_shape"].startswith("A: assumed: 1, ")
    assert "It is not fitted" in EVIDENCE["motion_shape"]
    for artifact in ("defocus", "tilt", "floaters"):
        assert kinds[f"{artifact}_rate_healthy"] == "P", artifact
        assert kinds[f"{artifact}_rate_clinic"] == "F", artifact
    assert kinds["blinks_rate"] == "P" and kinds["signal_sd"] == "D"


def test_a_fitted_number_names_its_data_and_its_statistic() -> None:
    fitted = [name for name, entry in EVIDENCE.items() if entry[0] in "FE"]
    assert len(fitted) == 5

    for name in fitted:
        entry = EVIDENCE[name]
        assert "Data: " in entry and "Statistic: " in entry, (name, entry)
        data = entry.split("Data: ")[1].split("Statistic: ")[0]
        assert re.search("ROSE-1|Edmond|AROMA", data), (name, data)
        assert len(entry.split("Statistic: ")[1]) > 20, (name, entry)
    # the entry that a preset brings for its shape is of the same form
    for name in NAMES:
        of_the_preset = presets.RANDOMISER_EVIDENCE[name]
        assert set(presets.RANDOMISER[name]) <= set(of_the_preset) <= set(PARAMS), name
        for entry in of_the_preset.values():
            assert re.match(r"[FAD]: \S|E: start value\. ", entry), (name, entry)
            assert entry.endswith("."), (name, entry)
            if entry[0] == "E":
                assert "Data: AROMA (" in entry and "Statistic: " in entry, (name, entry)
            assert entry == entry.strip() and "  " not in entry and "{" not in entry, name
        if name in under_notice.NAMES:
            entry = of_the_preset["motion_shape"]
            assert entry.startswith("F: Data: ") and "Statistic: " in entry, (name, entry)
            # the number that a preset brings is not what the two numbers of its
            # statistic give by the rule of the default, and its entry says so
            mean, variance = under_notice.LINES_BEHIND_THE_SHAPE
            assert f"mean {mean}, variance {variance}" in entry, name
            assert f"a shape of {mean**2 / (variance - mean):.2f} as" in entry, name
            assert f"The {under_notice.MOTION_SHAPE} is a start value" in entry
            assert "To be fitted again." in entry
            assert "Fitted in an earlier form" not in entry, name


def test_the_assumed_shape_of_the_motion_is_seen_between_what_open_pictures_give() -> None:
    """The entry of the default gives every count from which a shape could be read, each
    with its mean and its variance, and the shape that the two give: the square of the
    mean over the variance less the mean. The 1 is none of them."""
    entry = EVIDENCE["motion_shape"]
    assert entry.startswith("A: assumed: 1,") and PARAMS["motion_shape"] == 1.0

    counts = (
        ("0.54 a picture with a variance of 0.80 in the 95 superficial pictures", "1.1"),
        ("over all 144 superficial pictures, 0.71 a picture with a variance of 1.62", "0.55"),
        ("0.475 bright lines a picture", "0.42"),
    )
    for words, shape in counts:
        assert words in entry and f"a shape of {shape}" in entry, words
    for mean, variance, shape in ((0.54, 0.80, 1.1), (0.71, 1.62, 0.55), (0.475, 1.01, 0.42)):
        assert mean**2 / (variance - mean) == pytest.approx(shape, abs=0.03)
    assert "The 1 lies between the three, and none of them is taken for it." in entry


def test_a_number_that_rests_on_rose_says_on_which_part_and_is_a_start_value() -> None:
    on_rose = [name for name, entry in EVIDENCE.items() if "ROSE" in entry]
    assert on_rose == ["speckle_sd"]

    entry = EVIDENCE["speckle_sd"]
    assert f"ROSE-1 (Ma et al. 2021, {ROSE_DOI}), all 39 scans" in entry
    # nine of those scans are a test part: the number is not final
    assert "of which 9 are its test folder" in entry
    assert "start value until it is measured again on the 30 scans" in entry
    assert entry.startswith("F: start value.")
    # the module says so where it speaks of the data set
    text = " ".join((randomise.__doc__ or "").split())
    assert f"ROSE-1 (Ma et al. 2021, {ROSE_DOI})" in text
    assert "all 39 scans" in text and "start value until it is measured again" in text


def test_a_data_set_is_cited_as_the_presets_cite_it() -> None:
    of_the_presets = " ".join(
        entry for name in NAMES for entry in presets.EVIDENCE[name].values()
    )
    citation = rf"(?:ROSE-1|AROMA|{SET_OF_THE_TRITONS}|the Edmond controls) \([^)]*\)"
    cited = {found for entry in EVIDENCE.values() for found in re.findall(citation, entry)}

    assert len(cited) == 3
    for found in cited:
        assert found in of_the_presets, found
    # every mention of a data set in an entry of evidence comes with its citation, but
    # for the name in brackets behind a number of that set
    for name, entry in EVIDENCE.items():
        mentions = len(re.findall(rf"ROSE-1|AROMA|{SET_OF_THE_TRITONS}|Edmond", entry))
        behind_a_number = len(re.findall(r"\((?:ROSE-1|AROMA)\)", entry))
        assert mentions - behind_a_number == len(re.findall(citation, entry)), name
    # the randomiser names no set whose numbers stand under the notice of a preset:
    # what it held of one, the presets under the notice bring, with the same citation. The
    # one that was fitted on exports names the set of its scans
    assert not re.search(
        f"{SET_OF_THE_TRITONS}|{SET_OF_THE_NOISE}", " ".join(EVIDENCE.values())
    )
    brought = {
        found
        for name in NAMES
        for entry in presets.RANDOMISER_EVIDENCE[name].values()
        for found in re.findall(citation, entry)
    }
    assert sorted(found.split(" (")[0] for found in brought) == sorted(
        ["AROMA", SET_OF_THE_TRITONS]
    )
    assert all(found in of_the_presets for found in brought)


def test_the_module_of_the_randomiser_holds_no_array() -> None:
    arrays = [
        name
        for name, value in vars(randomise).items()
        if isinstance(value, (np.ndarray, list))
    ]

    assert arrays == []
