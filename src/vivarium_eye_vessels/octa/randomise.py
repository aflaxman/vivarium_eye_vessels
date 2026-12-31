"""The randomiser of the OCTA instrument: the settings of one scan, and how scans differ.

Two scans of one eye with one device are not the same picture. The patient holds more
or less still, the scan is more or less in focus, the signal is stronger or weaker, an
opacity casts a shadow, the software shows the result a little brighter or darker. An
``Acquisition`` holds what one scan has of all that, as fourteen settings: a preset says
what a device is, an acquisition how one scan with it went.

    nominal = Acquisition()                               # the median scan of the device
    scan = draw(PRESETS["angiovue_3mm"], seed=7)          # a scan for training data
    half = draw(PRESETS["angiovue_3mm"], 7, amount=0.5)   # the same scan, half as far off
    QUIET                                                 # the noise-free signal alone

``draw(preset, seed, amount, population, only, params)`` gives the settings of the scan
of a seed and leaves the preset as it is, so that what is made once for an eye and a
preset, its scene (:mod:`~vivarium_eye_vessels.octa.scene`), serves every scan of that
eye.

**What a seed means.** Every random number of a scan is drawn first, in a fixed order,
from a generator that the seed alone decides; only then are the numbers used. So the
scan of a seed is one scan, whatever else is asked of it:

- ``amount`` (0 to 1) says how far the scan departs from the nominal one. It enters a
  setting in one of three ways. A rate is lowered: an artifact is there when its uniform
  number is below the rate times ``amount``. A size that is added is multiplied by
  ``amount``. A factor is raised to the power ``amount``. So an artifact that a seed has
  at 0.5 it has at 1, and 0 gives the nominal scan without motion.
- ``population`` chooses the rates of defocus, tilt and floaters: those of healthy
  volunteers, or those of the scans of a clinic. An artifact that a seed has as a healthy
  scan it has as a scan of the clinic.
- ``only`` names the settings that are kept; the others stay at their nominal value.
  Keeping one alone does not change it.

**The numbers.** ``PARAMS`` holds the rates, spreads and ranges of the settings,
``parameters(params)`` gives them with others in their place, and ``EVIDENCE`` says where
each comes from, in the form of the evidence of the presets: the kind of the number (``P``
published, ``D`` derived, ``F`` fitted on real pictures or read from a data set, ``E`` a
start value from an experiment, ``A`` assumed), and for an ``F`` entry its data set and its
statistic. One spread is a number of the device: that of the display gain,
``display_gain_sd`` of the preset. But for what ``plex_3mm_matched`` and
``plex_3mm_export`` bring of their own, none of these numbers was set for this chain, and the
spread that they give to rendered pictures has not been held against the spread of real
ones, but for those two presets (``docs/model.md``, 13.6). The spread of the speckle rests
in part on pictures of ROSE-1 (Ma et al. 2021, doi:10.5281/zenodo.12775880), measured on all
39 scans of that data set, nine of which are its test folder: it stands as a start value
until it is measured again on the 30 scans of the training folder.

**What a preset brings.** A preset may bring a number of ``PARAMS`` of its own
(``presets.RANDOMISER``, by the name of the preset): its scans are then drawn with that
number in the place of the randomiser's, and ``parameters(params, preset)`` gives the
numbers of a scan of a preset. Four presets bring the shape of the motion,
``motion_shape``. ``plex_3mm_matched`` is one of them, whose scans move about as unequally as
five published pictures did, and it brings three numbers more: the spread of the black,
``black_shift_sd``, so small that its black hardly ever falls below 0; that of the speckle,
``speckle_sd``, as far as four published pairs of pictures lie apart; and the least gain of
the display, ``display_gain_least``, that of the darkest of these pairs. ``plex_3mm_export``
brings four spreads, of the signal, of the speckle, of the static noise and of the black,
with which its scans lie about as far apart as the real scans on which it was fitted.
``presets.RANDOMISER_EVIDENCE`` says where these numbers come from.

**Streams.** ``STREAMS`` numbers the streams of random numbers of the whole instrument,
and ``generator(seed, stream, *key)`` gives the generator of one. The randomiser has a
stream of its own. The stream ``plateau`` is that of no scan: the unit of a preset
whose speckle is correlated along depth is a mean over the columns of a reference
lumen, which ``presets.plateau_gain`` draws from it under the seed 0, so that the unit
is one number for every scan. The randomiser never reads or advances the global
generator of numpy or the generator of an eye, and the module imports nothing of the
growth engine.

``defocus_um`` is a length in um; ``signal``, ``tilt`` and ``vignette`` are logarithms
to the base 10 of a reflectance; ``black_shift`` is in units of V, the level at which a
picture shows the plateau of its wide vessels.
"""

from __future__ import annotations

import dataclasses
import math
import operator
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from numbers import Integral
from typing import Any

import numpy as np
from scipy.special import gammaincinv, pdtrc

from vivarium_eye_vessels.octa.presets import (
    _BLACK_SHIFT_SD,
    RANDOMISER,
    Preset,
    _is_number,
)

# ----------------------------------------------------------------------------
# the streams of random numbers of the instrument
# ----------------------------------------------------------------------------
# Every random field of a scan has a generator of its own, made from the seed of the
# scan, the number of its stream and, where a stream has more than one, a key of whole
# numbers (:func:`generator` says which). A number is given once: a stream that is dropped
# leaves its number unused. The numbers lie above everything that a key can hold, so that the
# words of a long seed and the number that follows them never spell the key of another stream.
# The streams "lines", "patches" and "veil" are of the tissue and of no scan: their numbers
# are hashed with the seed of the eye (:mod:`~vivarium_eye_vessels.octa.uneven`).
STREAMS: dict[str, int] = {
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


def checked_seed(seed: Any) -> int:
    """The seed of a scan as the whole number that it is.

    A seed is a whole number from 0 up, of any size, in any type that Python takes for
    an index. ``ValueError`` is raised for anything else: a negative number, a fraction
    (also 3.0: from 2^53 on a floating-point number does not say which whole number was
    meant), text, a truth value.
    """
    try:
        number = operator.index(seed)
    except TypeError:
        number = -1
    if number < 0 or isinstance(seed, (bool, np.bool_)):
        try:
            given = repr(seed)
        except ValueError:
            given = "a number with more digits than Python writes out"
        raise ValueError(f"A seed is a whole number from 0 up; got {given}.")
    return number


def generator(seed: Any, stream: str, *key: int) -> np.random.Generator:
    """The generator of one stream of random numbers of the scan of a seed.

    It is ``numpy.random.default_rng(numpy.random.SeedSequence([seed, STREAMS[stream],
    *key]))``. ``key`` tells the generators of one stream apart: a random field of the
    acquisition gives the number of its volume and an index (the number of its depth cell plus
    1000, or 0), one of the static noise 0, 1 (its clusters) or 2 (its rows) and the number of
    its zone, the plan of a volume its number and that of its part (0 the events, 1 the
    raises, 2 the blinks, 3 the drift, 4 the seams), the strips 0 and their axis, the
    sharpness of a scan 0 (its slow rows), 1 (its quick rows) or 2 (its places); the grain of
    a grey ground and the randomiser give nothing. A scene
    (:mod:`~vivarium_eye_vessels.octa.scene`) numbers its depth cells from the inner limiting
    membrane, and a cell above it has a number below 0: with the 1000, every cell that can
    hold a lumen has a key, and none a key that reaches the number of a stream.

    The whole seed is taken, so 2^64 + 5 is a seed of its own and not the seed 5.
    ``ValueError`` is raised for what is no seed (:func:`checked_seed`), for a stream
    that ``STREAMS`` does not have and for a key that is no whole number from 0 up.
    """
    if not isinstance(stream, str) or stream not in STREAMS:
        raise ValueError(
            f"Unknown stream {stream!r}. randomise.STREAMS has: {list(STREAMS)}."
        )
    words = [checked_seed(seed), STREAMS[stream]]
    for entry in key:
        whole = isinstance(entry, Integral) and not isinstance(entry, (bool, np.bool_))
        if not whole or entry < 0:
            raise ValueError(
                f"The key of a stream holds whole numbers from 0 up; got {entry!r} for "
                f"the stream {stream!r}."
            )
        words.append(int(entry))
    return np.random.default_rng(np.random.SeedSequence(words))


# ----------------------------------------------------------------------------
# the settings of one scan
# ----------------------------------------------------------------------------
# The settings that count something, and those that may be below 0.
_COUNTS = ("floaters", "blinks")
_OF_ANY_SIGN = ("signal", "black_shift", "tilt_angle")


@dataclass(frozen=True)
class Acquisition:
    """The settings of one scan: how it differs from the median scan of its device.

    ``Acquisition()`` is the nominal scan: the median signal strength, the motion of the
    preset, no blink, no defocus, no shadow.

    ``signal`` is the logarithm (base 10) of the reflectance of the scan relative to the
    median scan. ``display_gain`` is a factor on the picture before the display curve, or,
    under a preset with the ``gain_rule`` "white", on what of it lies above the black, and
    ``black_shift`` is added to the black level of the display, in units of V. ``speckle`` is
    a factor on the speckle of the preset, and on how much the flow of its small vessels
    changes from scan to scan, and ``background`` one on its static noise. ``defocus_um`` is a
    width that is added in quadrature to the full width at half maximum of the beam. ``tilt``
    is the loss of reflectance from one edge of the field to the other and ``vignette`` the
    loss in its corners, both as logarithms (base 10); ``tilt_angle`` is the direction across
    the field in which the tilt falls, in radians. ``floaters`` is the number of shadows that
    opacities cast and ``blinks`` the number of bands of B-scans without signal. ``motion`` is
    a factor on the rates of the events, the strips and the seams of the preset, on their
    offsets and steps, on the share of the B-scans that are raised a little, on the steps of
    its drift and on how much its sharpness changes with the rows and the place, ``tails`` one
    on the weight of the copies that vessels leave in deeper slabs, and ``processing`` one on
    what the software of the device takes away: row offsets, a local background and a wide
    one.

    The record cannot be changed; ``dataclasses.replace`` gives another. A setting
    that does not exist is a ``TypeError``. A value of another kind than the setting
    holds is a ``ValueError`` that names the setting: text or a truth value for a
    number, a fraction for a count, a number that is not finite, and a number below 0
    for anything but ``signal``, ``black_shift`` and ``tilt_angle``. Numbers are held
    as plain ``float`` and ``int``, whatever kind of number was given.
    """

    signal: float = 0.0
    display_gain: float = 1.0
    black_shift: float = 0.0
    speckle: float = 1.0
    background: float = 1.0
    defocus_um: float = 0.0
    tilt: float = 0.0
    tilt_angle: float = 0.0
    vignette: float = 0.0
    floaters: int = 0
    blinks: int = 0
    motion: float = 1.0
    tails: float = 1.0
    processing: float = 1.0

    def __post_init__(self) -> None:
        for field in dataclasses.fields(self):
            value = _as_setting(field.name, getattr(self, field.name))
            object.__setattr__(self, field.name, value)


def _as_setting(name: str, value: Any) -> float | int:
    """A value as the setting ``name`` of an acquisition holds it."""
    try:
        number = float(value) if _is_number(value) else math.nan
    except OverflowError:
        number = math.inf
    if name in _COUNTS:
        if not math.isfinite(number) or not number.is_integer() or number < 0:
            raise ValueError(
                f"Setting {name!r} of an Acquisition takes a whole number of 0 or more; "
                f"got {value!r}."
            )
        return int(value)
    if not math.isfinite(number) or (number < 0 and name not in _OF_ANY_SIGN):
        least = "" if name in _OF_ANY_SIGN else " of 0 or more"
        raise ValueError(
            f"Setting {name!r} of an Acquisition takes a finite number{least}; got {value!r}."
        )
    return number


# The scan that shows the noise-free signal: no speckle, no static noise, no motion, no
# copies of vessels in deeper slabs and no trace of processing. What a preset has and no
# setting switches off is in it: the gaps of thin vessels, the share of the flow that a
# sharpness spreads at every place alike, and the soft greys about the feet of venules and in
# patches of the tissue.
QUIET = Acquisition(speckle=0.0, background=0.0, motion=0.0, tails=0.0, processing=0.0)


# ----------------------------------------------------------------------------
# how scans differ: the numbers and where they come from
# ----------------------------------------------------------------------------
# Whose scans: healthy volunteers, or the patients and controls of a clinic.
POPULATIONS = ("healthy", "clinic")

# The numbers of the settings, in the units of the settings. A spread (``_sd``) is the
# standard deviation of a normal number, for a factor that of its logarithm. A rate is
# the share of scans with an artifact: one number for healthy eyes and a pair for the
# clinic, for a field up to ``wide_field_mm`` and for a wider one. A range is the least
# and the greatest value of a uniform number. The spread of the display gain is not
# here: it is ``display_gain_sd`` of a preset. Its least value is: a lower gain is mirrored
# at it, on the logarithm.
PARAMS: dict[str, Any] = {
    "signal_sd": 0.10,
    "signal_range": (-0.35, 0.20),
    "display_gain_least": 0.0,
    "speckle_sd": 0.10,
    "background_sd": 0.15,
    "black_shift_sd": _BLACK_SHIFT_SD,
    "defocus_rate_healthy": 0.022,
    "defocus_rate_clinic": (0.190, 0.271),
    "defocus_range_um": (3.0, 10.0),
    "defocus_strong_range_um": (10.0, 20.0),
    "defocus_strong_share": 1.0 / 6.0,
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

_ROSE_ALL = (
    "ROSE-1 (Ma et al. 2021, doi:10.5281/zenodo.12775880), all 39 scans, of which 9 are "
    "its test folder: the number stands as a start value until it is measured again on "
    "the 30 scans of the training folder"
)
_AROMA = "AROMA (doi:10.5281/zenodo.18258095, CC BY 4.0)"
_EDMOND = "the Edmond controls (doi:10.17617/3.06MNJD, CC0 1.0)"
_EARLIER = "Fitted in an earlier form of the chain and carried over."
_HEALTHY = (
    "P: Abu-Yaghi 2022, Table 1: the share of scans with {artifact} among 181 healthy "
    "eyes, scanned on a Triton at 4.5 mm."
)
_CLINIC = (
    f"F: Data: {_AROMA}, patients and controls: 137 scans of 3 mm and 144 of 6 mm. "
    "Statistic: the share of scans to which the graders of the data set gave a grade "
    "above 0 for {artifact}, at each of the two fields."
)
_NOT_MEASURED = "A: assumed: the size of {artifact} in a scan has not been measured."
_VARIES_TOO_LITTLE = (
    "Renderings of Triton by an earlier form of the instrument varied too little "
    "between scans in the grey level of the core of the avascular zone and in the share "
    "of black pixels there."
)

EVIDENCE: dict[str, str] = {
    "signal_sd": (
        "D: Gao 2016: the signal strength index of the scans, 800 times the logarithm "
        "(base 10) of the reflectance plus a constant, lay between 900 and 1220 about a "
        "mean of 1067: -0.21 to +0.19 in the logarithm, about two standard deviations "
        "to either side."
    ),
    "signal_range": (
        "A: where the normal number is cut. The upper cut lies at the top of the range "
        "of Gao 2016 (+0.19) and the lower one below its bottom (-0.21); both are "
        "assumed."
    ),
    "display_gain_least": (
        "A: assumed: 0, with which no gain is mirrored. A preset with a wide spread of the "
        "gain brings another."
    ),
    "speckle_sd": (
        f"F: start value. Data: {_ROSE_ALL}; and {_AROMA}. Statistic: the grain of wide "
        "vessels (its coefficient of variation) between the pictures of a device, as "
        "the standard deviation of its logarithm: 0.075 (ROSE-1) to 0.136 (AROMA). "
        f"{_EARLIER}"
    ),
    "background_sd": f"A: assumed, and not tested. {_VARIES_TOO_LITTLE}",
    "black_shift_sd": f"A: assumed, and not tested. {_VARIES_TOO_LITTLE}",
    "defocus_rate_healthy": _HEALTHY.format(artifact="a defocus"),
    "defocus_rate_clinic": _CLINIC.format(artifact="defocus"),
    "defocus_range_um": _NOT_MEASURED.format(artifact="a defocus"),
    "defocus_strong_range_um": _NOT_MEASURED.format(artifact="a defocus"),
    "defocus_strong_share": (
        "A: assumed: one defocus in six is a strong one, whatever the rate of defocus."
    ),
    "tilt_rate_healthy": _HEALTHY.format(artifact="a tilt"),
    "tilt_rate_clinic": _CLINIC.format(artifact="tilt"),
    "tilt_range": _NOT_MEASURED.format(artifact="a tilt"),
    "vignette_rate": "A: assumed: no measurement.",
    "vignette_range": "A: assumed: no measurement.",
    "floaters_rate_healthy": _HEALTHY.format(artifact="a shadow of an opacity"),
    "floaters_rate_clinic": _CLINIC.format(artifact="shadows of opacities"),
    "blinks_rate": "P: Abu-Yaghi 2022: a blink artifact in 9.9 % of the scans.",
    "motion_shape": (
        "A: assumed: 1, with which the motion of a scan is an exponential number of mean "
        "1. It is not fitted: on pictures with open terms the statistic by which a shape "
        "is read, the count of bright lines per picture with its mean and its variance, "
        "does not fix one. The line detector of the measures finds no bright line in the "
        f"144 scans of 6 mm of {_AROMA}, in any of their three slabs; their breaks along "
        "rows, 0.54 a picture with a variance of 0.80 in the 95 superficial pictures "
        "graded Good, are those of a shape of 1.1, and over all 144 superficial "
        "pictures, 0.71 a picture with a variance of 1.62, those of a shape of 0.55. In "
        f"the 80 superficial pictures of {_EDMOND} it finds 0.475 bright lines a "
        "picture, along rows and along columns together, with a variance of 1.01: a "
        "shape of 0.42, and of 0.2 to 1.6 when the pictures are drawn again from among "
        "themselves. The 1 lies between the three, and none of them is taken for it."
    ),
    "tails_sd": (
        f"F: Data: {_EDMOND}, 80 pairs of a superficial and a deep picture without "
        "removal of projections. Statistic: the copy of wide vessels in the deep "
        "picture over the brightness of the vessels themselves, between the pairs: "
        f"quartiles 0.52 and 0.66 about 0.61. {_EARLIER}"
    ),
    "wide_field_mm": (
        "A: the side above which a field counts as wide: it lies between the 3 mm and "
        "the 6 mm scans from which the two rates of the clinic come. That a wide field "
        "alone has a vignette is assumed."
    ),
}

# The numbers that are the share of something, and the least gain, which is a factor of the
# nominal one: between 0 and 1.
_SHARES = (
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
)


def parameters(
    params: Mapping[str, Any] | None = None, preset: Preset | None = None
) -> dict[str, Any]:
    """``PARAMS`` with the entries of ``params`` in place of the defaults: the numbers
    with which a scan is drawn.

    With a ``preset`` they are the numbers of a scan of that preset: what the preset
    brings (``presets.RANDOMISER``, by its name) stands in the place of the defaults,
    and the entries of ``params`` in the place of both. A preset that was made of one
    of ``presets.PRESETS`` has its name and brings what that one brings.

    The numbers come back as plain ``float`` and pairs as tuples of two. ``ValueError``
    is raised, with a message that names the entry, for a name that ``PARAMS`` does not
    have (it would otherwise draw the scans of the defaults without a word), for a pair
    that is given as one number or with another length, for a value that is no finite
    number, for a number that cannot be what its name says (a spread below 0, a rate, a
    share or a least gain outside 0 to 1, a range whose greatest value is below its least),
    and for what is neither a preset nor None.
    """
    if params is not None and not isinstance(params, Mapping):
        raise ValueError(
            "The parameters of the randomiser are given as a dict of names and values; "
            f"got {params!r}."
        )
    if preset is not None and not isinstance(preset, Preset):
        raise ValueError(
            "The numbers of the randomiser are those of a scan of a Preset, or of no "
            f"preset (None); got {preset!r}."
        )
    given = dict(params or {})
    unknown = sorted(set(given) - set(PARAMS), key=repr)
    if unknown:
        raise ValueError(
            f"Unknown parameters of the randomiser: {unknown}. randomise.PARAMS has: "
            f"{sorted(PARAMS)}."
        )
    own = {**PARAMS, **(RANDOMISER.get(preset.name, {}) if preset is not None else {})}
    return {name: _as_parameter(name, given.get(name, own[name])) for name in PARAMS}


def _as_parameter(name: str, value: Any) -> float | tuple[float, float]:
    """A value as the parameter ``name`` of the randomiser holds it."""
    default = PARAMS[name]
    paired = isinstance(default, tuple)
    listed = isinstance(value, (tuple, list)) or (
        isinstance(value, np.ndarray) and value.ndim == 1
    )
    entries = list(value) if listed else [value]
    if listed != paired or (paired and len(entries) != len(default)):
        count = f"{len(default)} numbers" if paired else "one number"
        raise ValueError(
            f"Parameter {name!r} of the randomiser takes {count}, like {default}; got "
            f"{value!r}."
        )
    try:
        numbers = [float(entry) if _is_number(entry) else math.nan for entry in entries]
    except OverflowError:
        numbers = [math.inf]
    least, most, limits = -math.inf, math.inf, "finite numbers"
    if name in _SHARES:
        least, most, limits = 0.0, 1.0, "numbers between 0 and 1"
    elif name != "signal_range":
        least, limits = 0.0, "numbers of 0 or more"
    if not all(math.isfinite(number) and least <= number <= most for number in numbers):
        raise ValueError(
            f"Parameter {name!r} of the randomiser takes {limits}; got {value!r}."
        )
    if "_range" in name and numbers[0] > numbers[1]:
        raise ValueError(
            f"Parameter {name!r} of the randomiser is a range, its least value first; "
            f"got {value!r}."
        )
    if name.startswith("floaters_rate") and max(numbers) >= 1.0:
        raise ValueError(
            f"Parameter {name!r} of the randomiser lies below 1: a Poisson number is 0 "
            f"in some scans, whatever its mean; got {value!r}."
        )
    if name == "motion_shape" and numbers[0] <= 0:
        raise ValueError(
            f"Parameter {name!r} of the randomiser is the shape of a gamma number, "
            f"above 0; got {value!r}."
        )
    return (numbers[0], numbers[1]) if paired else numbers[0]


# ----------------------------------------------------------------------------
# the scan of a seed
# ----------------------------------------------------------------------------
# What is drawn for a scan, in this order and whatever is asked of the scan: the setting
# that a draw is for, its law (standard normal numbers, or uniform numbers from 0 to 1)
# and how many numbers it takes. A new draw goes to the end, so that the scans of the
# seeds stay the scans they were.
_VARIATES: tuple[tuple[str, str, int], ...] = (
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


def draw(
    preset: Preset,
    seed: int,
    amount: float = 1.0,
    population: str = "healthy",
    only: Sequence[str] | None = None,
    params: Mapping[str, Any] | None = None,
) -> Acquisition:
    """The settings of the scan of a seed with a preset: one scan for training data.

    ``amount``, from 0 to 1, is how far the scan departs from the nominal one: 1 gives
    scans that differ as the numbers of ``PARAMS`` say, 0 gives ``Acquisition()`` with
    ``motion`` 0. ``population`` is "healthy" or "clinic" and chooses the rates of
    defocus, tilt and floaters. ``only`` names the settings to keep; the others stay at
    their nominal value, ``motion`` at 1. Keeping ``tilt`` keeps its direction with it.
    ``params`` replaces numbers of ``PARAMS``, and a preset that brings a number of
    its own (``presets.RANDOMISER``) is drawn with that one unless ``params`` gives
    another: the numbers of the scan are ``parameters(params, preset)``.

    A seed is the same scan whatever ``amount``, ``population`` and ``only`` are, only
    weaker or with fewer of its artifacts: every random number is drawn before one is
    used. What is drawn does not depend on the preset either. Of the preset the
    function reads the side of the field (a vignette and the higher rates of the clinic
    are for fields wider than ``wide_field_mm``), ``display_gain_sd`` and, by its name,
    the numbers that it brings; it changes nothing of it.

    How each setting is made, with z a standard normal and u a uniform number:

    - ``signal``: ``signal_sd`` z, cut to ``signal_range``, times ``amount``;
    - ``display_gain``, ``speckle``, ``background``: exp(sd z) to the power ``amount``,
      with the ``display_gain_sd`` of the preset, ``speckle_sd`` and ``background_sd``; of a
      gain below ``display_gain_least`` the logarithm is first mirrored at that of this
      number;
    - ``black_shift``: ``black_shift_sd`` z times ``amount``;
    - ``defocus_um``: where u is below the rate of the population times ``amount``, a
      uniform number of ``defocus_range_um``, or of ``defocus_strong_range_um`` in the
      share ``defocus_strong_share`` of those scans;
    - ``tilt`` and ``tilt_angle``: by its rate in the same way, a uniform number of
      ``tilt_range`` and a direction that is uniform over the circle;
    - ``vignette``: on a wide field, by ``vignette_rate``, a uniform number of
      ``vignette_range``;
    - ``floaters``: a Poisson number that is above 0 in the share of scans that the
      rate times ``amount`` gives;
    - ``blinks``: 1 by ``blinks_rate``;
    - ``motion``: a gamma number of shape ``motion_shape`` and mean 1, times ``amount``;
    - ``tails``: 1 + ``tails_sd`` z, not below 0; its distance from 1 times ``amount``;
    - ``processing``: 1.

    The same call gives the same settings, in this process and in a fresh one.
    ``ValueError`` is raised for what is no preset or a preset whose
    ``display_gain_sd`` is below 0, for a seed that is no whole number from 0 up, for
    an ``amount`` outside 0 to 1, for a population that ``POPULATIONS`` does not have,
    for a name in ``only`` that ``Acquisition`` does not have, and for what
    :func:`parameters` refuses.
    """
    if not isinstance(preset, Preset):
        raise ValueError(
            "draw takes a Preset, as presets.PRESETS holds them and presets.preset(name) "
            f"makes them; got {preset!r}."
        )
    if not _is_number(amount) or not 0.0 <= amount <= 1.0:
        raise ValueError(
            "amount says how far a scan departs from the nominal one, from 0 to 1; got "
            f"{amount!r}."
        )
    if not isinstance(population, str) or population not in POPULATIONS:
        raise ValueError(
            f"Unknown population {population!r}. randomise.POPULATIONS has: "
            f"{list(POPULATIONS)}."
        )
    if preset.display_gain_sd < 0:
        raise ValueError(
            f"Field 'display_gain_sd' of the preset {preset.name!r} is a spread, 0 or "
            f"more; got {preset.display_gain_sd!r}."
        )
    kept = _kept(only)
    numbers = parameters(params, preset)
    # adding 0.0 leaves a number as it is and makes of -0.0, which is an amount too, 0.0
    made = _settings(preset, _variates(seed), float(amount) + 0.0, population, numbers)
    return Acquisition(**{name: value for name, value in made.items() if name in kept})


def _settings(
    preset: Preset,
    drawn: dict[str, tuple[float, ...]],
    amount: float,
    population: str,
    numbers: dict[str, Any],
) -> dict[str, float | int]:
    """Every setting of a scan, made of the random numbers that were drawn for it."""
    wide = preset.field_mm > numbers["wide_field_mm"]
    rate = {
        artifact: (
            numbers[f"{artifact}_rate_healthy"]
            if population == "healthy"
            else numbers[f"{artifact}_rate_clinic"][int(wide)]
        )
        for artifact in ("defocus", "tilt", "floaters")
    }
    (signal,) = drawn["signal"]
    least, most = numbers["signal_range"]
    (black_shift,) = drawn["black_shift"]
    gain = _mirrored(
        drawn["display_gain"][0], preset.display_gain_sd, numbers["display_gain_least"]
    )
    defocus, strong, defocus_place = drawn["defocus_um"]
    defocused = defocus < rate["defocus"] * amount
    defocus_range = (
        numbers["defocus_strong_range_um"]
        if strong < numbers["defocus_strong_share"]
        else numbers["defocus_range_um"]
    )
    tilt, tilt_place, tilt_turn = drawn["tilt"]
    tilted = tilt < rate["tilt"] * amount
    vignette, vignette_place = drawn["vignette"]
    vignetted = wide and vignette < numbers["vignette_rate"] * amount
    (blink,) = drawn["blinks"]
    tails = max(0.0, 1.0 + numbers["tails_sd"] * drawn["tails"][0])
    # adding 0.0 leaves a number as it is and makes the -0.0 that amount 0 gives 0.0
    return {
        "signal": amount * min(max(numbers["signal_sd"] * signal, least), most) + 0.0,
        "display_gain": _factor(preset.display_gain_sd, gain, amount),
        "black_shift": amount * numbers["black_shift_sd"] * black_shift + 0.0,
        "speckle": _factor(numbers["speckle_sd"], drawn["speckle"][0], amount),
        "background": _factor(numbers["background_sd"], drawn["background"][0], amount),
        "defocus_um": _within(defocus_range, defocus_place) if defocused else 0.0,
        "tilt": _within(numbers["tilt_range"], tilt_place) if tilted else 0.0,
        "tilt_angle": 2.0 * math.pi * tilt_turn if tilted else 0.0,
        "vignette": _within(numbers["vignette_range"], vignette_place) if vignetted else 0.0,
        "floaters": _poisson_number(drawn["floaters"][0], rate["floaters"] * amount),
        "blinks": int(blink < numbers["blinks_rate"] * amount),
        "motion": amount * _gamma_number(drawn["motion"][0], numbers["motion_shape"]),
        "tails": 1.0 + amount * (tails - 1.0),
        "processing": 1.0,
    }


def _kept(only: Sequence[str] | None) -> set[str]:
    """The names of the settings that a scan keeps: all of them, or those of ``only``,
    and the direction of a tilt with the tilt."""
    settings = [field.name for field in dataclasses.fields(Acquisition)]
    if only is None:
        return set(settings)
    if isinstance(only, (str, bytes)) or not isinstance(only, Iterable):
        raise ValueError(
            "only takes the names of the settings to keep as a list, like ['signal', "
            f"'motion']; got {only!r}."
        )
    names = list(only)
    unknown = sorted((name for name in names if name not in settings), key=repr)
    if unknown:
        raise ValueError(
            f"Unknown settings in only: {unknown}. An Acquisition has: {settings}."
        )
    return set(names) | ({"tilt_angle"} if "tilt" in names else set())


def _variates(seed: Any) -> dict[str, tuple[float, ...]]:
    """Every random number of the scan of a seed, by the setting it is for: all of them
    are drawn here, in the order of ``_VARIATES``, each by one call that takes a fixed
    number of values, before anything is made of them."""
    rng = generator(seed, "randomise")
    drawn: dict[str, tuple[float, ...]] = {}
    for name, law, count in _VARIATES:
        values = rng.standard_normal(count) if law == "normal" else rng.random(count)
        drawn[name] = tuple(float(value) for value in values)
    return drawn


def _factor(sd: float, normal: float, amount: float) -> float:
    """A log-normal factor to the power ``amount``: exp(sd z) of a standard normal z,
    with the standard deviation ``sd`` of its logarithm."""
    try:
        return math.exp(amount * sd * normal)
    except OverflowError:
        return math.inf


def _mirrored(normal: float, sd: float, least: float) -> float:
    """The normal number z of a factor exp(sd z), or, of a factor below ``least``, the one
    with which its logarithm lies as far above that of ``least`` as it lay below it; with 0
    every factor stays."""
    if least <= 0.0 or sd * normal >= math.log(least):
        return normal
    return 2.0 * math.log(least) / sd - normal


def _within(limits: tuple[float, float], uniform: float) -> float:
    """The place of a uniform number of 0 to 1 between two limits."""
    return limits[0] + (limits[1] - limits[0]) * uniform


def _poisson_number(uniform: float, chance: float) -> int:
    """The Poisson number that is above 0 with the probability ``chance``, read from
    one uniform number: its mean is -ln(1 - chance), and it is above n where the uniform
    number is below the probability of more than n, which for n = 0 is ``chance``."""
    if not uniform < chance:
        return 0
    mean = -math.log1p(-chance)
    count = 1
    with np.errstate(all="ignore"):
        while uniform < float(pdtrc(count, mean)):
            count += 1
    return count


def _gamma_number(uniform: float, shape: float) -> float:
    """The gamma number of mean 1 and the given shape at the place ``uniform`` of its
    distribution function."""
    with np.errstate(all="ignore"):
        return float(gammaincinv(shape, uniform)) / shape
