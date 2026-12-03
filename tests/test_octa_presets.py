"""The presets of the OCTA instrument: six devices as numbers, each number with the place
it comes from.

The numbers of the six presets are written down here a second time, as the table
``SPECIFIED``: one row per number, one column per preset, in the order in which the
instrument uses them (pattern, lumen and flow, beam and law, speckle and looks, tails,
slabs, noise, motion, display). A change of a preset is then a change of two places, and
a slip in one of them fails a test. Numbers that follow from those of a preset and that
the description of the instrument quotes (pitches, borders, the flow response, the
plateau gain) are computed from the presets and held against the quoted values.

No preset is fitted. The tests hold the start values, and that the evidence of every
number says what kind of number it is, on which pictures or in which experiment it was
found, and that it is a start value where a fit is to set it.
"""

import ast
import copy
import dataclasses
import json
import math
import os
import pickle
import re
import subprocess
import sys
import typing
from collections.abc import Iterator
from pathlib import Path
from typing import Any, Dict, List, Set

import numpy as np
import pytest

from vivarium_eye_vessels.octa import presets
from vivarium_eye_vessels.octa.presets import (
    EVIDENCE,
    PRESETS,
    Display,
    Motion,
    Noise,
    Preset,
    SlabRule,
    looks_gain,
    overlap_b,
    plateau_gain,
    preset,
)

NAMES = [
    "angiovue_3mm",
    "angiovue_6mm_hd",
    "triton_3mm",
    "triton_6mm",
    "plex_3mm",
    "plex_6mm",
]
DEVICES = {
    "angiovue_3mm": "optovue_rtvue_xr",
    "angiovue_6mm_hd": "optovue_rtvue_xr",
    "triton_3mm": "topcon_triton",
    "triton_6mm": "topcon_triton",
    "plex_3mm": "zeiss_plex_elite",
    "plex_6mm": "zeiss_plex_elite",
}
RECORDS = (SlabRule, Noise, Motion, Display)
SURFACE_NAMES = (
    "ILM",
    "NFL_GCL",
    "GCL_IPL",
    "IPL_INL",
    "INL_OPL",
    "OPL_ONL",
    "HFL_ONL",
    "ELM",
    "EZ",
    "RPE",
    "BM",
    "ZEISS_OPL",
    "ZEISS_IPL",
)
ROSE_DOI = "doi:10.5281/zenodo.12775880"

# The numbers of the presets, in the columns angiovue_3mm, angiovue_6mm_hd, triton_3mm,
# triton_6mm, plex_3mm, plex_6mm. A pair is written a,b and the bound of a slab as a
# surface with its offset in um. "-" stands where a preset has no such number: a slab
# that it does not have, or a number that it does not read.
SPECIFIED = """
field_mm                    3          6          3          6          3          6
a_scans                     304        400        320        320        300        500
b_scans                     304        400        320        320        300        500
export_pixels               304        400        320        320        300        500
volumes                     2          2          1          1          1          1
repeats                     2          2          4          4          4          2
interscan_ms                5.0        5.0        3.7        3.7        3.5        3.5
scatter_inset_um            0          0          0          0          0          0
flow_alpha_per_ms           2.0        2.0        2.0        2.0        2.0        2.0
flow_v_ref                  1.3        1.3        1.3        1.3        1.3        1.3
flow_coupling               0          0          0          0          1          1
beam_fwhm_um                8.6        8.6        8.6        8.6        8.6        8.6
scan_duty                   0.85       0.85       0.85       0.85       0.85       0.85
overlap_b                   0.32       0.41       0.50       0.52       0.55       0.33
speckle_cv                  0.45       0.45       0.30       0.30       0.30       0.30
speckle_corr                0.15       0.15       0.15       0.15       0.5        0.1
speckle_depth_um            0          0          0          0          0          0
looks_max                   8          12         8          8          8          8
tail_weight                 0.61       0.61       0.61       0.61       0.61       0.61
removal_residue             0.55       0.55       0.48       0.48       0.26       0.26
smooth_px                   0.5        0.5        0.55       0.55       0.58       0.42
slabs.superficial.top       ILM        ILM        ILM        ILM        ILM        ILM
slabs.superficial.bottom    IPL_INL-9  IPL_INL-9  IPL_INL-9  IPL_INL-9  ZEISS_IPL  ZEISS_IPL
slabs.superficial.removal   no         no         no         no         no         no
slabs.superficial.gain      1.0        1.0        1.0        1.0        1.0        1.0
slabs.deep.top              IPL_INL-9  IPL_INL-9  IPL_INL-9  IPL_INL-9  ZEISS_IPL  ZEISS_IPL
slabs.deep.bottom           OPL_ONL+9  OPL_ONL+9  OPL_ONL+9  OPL_ONL+9  ZEISS_OPL  ZEISS_OPL
slabs.deep.removal          yes        no         yes        yes        yes        yes
slabs.deep.gain             1.25       1.25       1.25       1.25       1.0        1.0
slabs.all.top               ILM        ILM        ILM        ILM        ILM        ILM
slabs.all.bottom            OPL_ONL+9  OPL_ONL+9  OPL_ONL+9  OPL_ONL+9  ZEISS_OPL  ZEISS_OPL
slabs.all.removal           no         no         no         no         no         no
slabs.all.gain              1.05       1.05       1.05       1.05       1.0        1.0
slabs.retina.top            -          -          -          -          ILM        ILM
slabs.retina.bottom         -          -          -          -          RPE        RPE
slabs.retina.removal        -          -          -          -          no         no
slabs.retina.gain           -          -          -          -          1.0        1.0
noise.0.top                 ILM        ILM        ILM        ILM        ILM        ILM
noise.0.bottom              IPL_INL-9  IPL_INL-9  IPL_INL-9  IPL_INL-9  ZEISS_IPL  ZEISS_IPL
noise.0.family              laplace    laplace    laplace    laplace    normal     normal
noise.0.scale               0.0381     0.0422     0.062      0.0602     0.0549     0.124
noise.0.offset              0          0          0          0          0.1333     0.2878
noise.0.cells_min           1.91       1.19       0.68       1.14       1          1
noise.0.cells_per_um        0.046      0.053      0.058      0.054      0          0
noise.0.corr_fast_px        0.6        0.75       0.55       0.55       0.85       0.4
noise.0.corr_slow_px        0.6        0.75       0.55       0.55       0.6        0.3
noise.1.top                 IPL_INL-9  IPL_INL-9  IPL_INL-9  IPL_INL-9  ZEISS_IPL  ZEISS_IPL
noise.1.bottom              OPL_ONL+9  OPL_ONL+9  OPL_ONL+9  OPL_ONL+9  ZEISS_OPL  ZEISS_OPL
noise.1.family              laplace    laplace    laplace    laplace    normal     normal
noise.1.scale               0.0586     0.0571     0.0366     0.0376     0.0413     0.0902
noise.1.offset              0          0          0          0          0.0776     0.2016
noise.1.cells_min           5.94       4.32       14         14         1          1
noise.1.cells_per_um        0.036      0.038      0          0          0          0
noise.1.corr_fast_px        0.55       0.7        0.55       0.55       0.7        0.4
noise.1.corr_slow_px        0.55       0.7        0.55       0.55       0.5        0.3
motion.event_rate           0.35       0.45       1.0        1.4        0.95       0.9
motion.strip_rate           0.18,0.22  0.11,0.20  0,0        0,0        0,0        0,0
motion.bright_share         0.3        0.5        0.7        0.8        0          0
motion.dark_share           0          0.05       0.15       0.25       0          0
motion.bright_strength      0.3,0.9    0.3,0.9    0.15,1.0   0.15,0.85  -          -
motion.dark_gain            0.6,0.9    0.6,0.9    0.6,0.9    0.6,0.9    -          -
motion.offset_um            30         30         12         12         30         30
motion.hold_lines           2,11       2,11       2,11       2,11       2,11       2,11
motion.raise_share          0          0          0.3        0.8        0          0
motion.raise_mean           0          0          0.02       0.02       0          0
motion.blink_lines          3,12       3,12       3,12       3,12       3,12       3,12
display.black               0          0          0          0          0          0.045
display.white               1.30       1.36       -          -          1.08       1.55
display.white_percentile    none       none       99         99         none       none
display.white_grey          -          -          240        240        -          -
display.gamma               1          1          1          1          1          1
display.levels              84         84         256        256        256        256
display.jpeg_quality        none       none       75         75         none       none
display.local_background    0,0        0,0        0,0        0,0        0.35,60    0,0
display.row_offset_removal  0          0          0          0          0.65       0.9
display_gain_sd             0.034      0.034      0          0          0.063      0.063
"""
NOT_GIVEN = object()
# The overlap constant of three presets is a function of their pitch, which the table
# has to two decimals.
TO_TWO_DECIMALS = ("overlap_b",)

# The numbers that a fit of the instrument is to set, and the presets in which a number
# is not one of them: a strip of a device with one volume would be an event without a
# line, a preset whose white is set for every picture has no white of its own, and the
# overlap constant is fitted only where no published number gives it.
TO_BE_FITTED = [
    "smooth_px",
    "speckle_cv",
    "looks_max",
    "speckle_corr",
    "overlap_b",
    "tail_weight",
    "removal_residue",
    "slabs.deep.gain",
    "slabs.all.gain",
    "noise.0.family",
    "noise.0.scale",
    "noise.0.offset",
    "noise.0.cells_min",
    "noise.0.cells_per_um",
    "noise.0.corr_fast_px",
    "noise.0.corr_slow_px",
    "noise.1.family",
    "noise.1.scale",
    "noise.1.offset",
    "noise.1.cells_min",
    "noise.1.cells_per_um",
    "noise.1.corr_fast_px",
    "noise.1.corr_slow_px",
    "motion.event_rate",
    "motion.strip_rate",
    "motion.bright_share",
    "motion.dark_share",
    "motion.raise_share",
    "motion.raise_mean",
    "display.white",
    "display.black",
    "display.local_background",
    "display.row_offset_removal",
]
NOT_FITTED = {
    "motion.strip_rate": ("triton_3mm", "triton_6mm", "plex_3mm", "plex_6mm"),
    "display.white": ("triton_3mm", "triton_6mm"),
    "overlap_b": ("angiovue_3mm", "angiovue_6mm_hd", "triton_6mm", "plex_6mm"),
}


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn. In a run of all tests that is so anyway, because the
    tests of the simulation are collected with these; this file run alone is no other."""
    with np.errstate(all="raise"):
        yield


def cell(text: str) -> Any:
    """What a cell of the table says: nothing, None, a truth value, a pair of numbers,
    the bound of a slab, a number, or a name."""
    if text == "-":
        return NOT_GIVEN
    if text == "none":
        return None
    if text in ("yes", "no"):
        return text == "yes"
    if "," in text:
        return tuple(float(part) for part in text.split(","))
    bound = re.fullmatch(r"([A-Z_]+)([+-]\d+)?", text)
    if bound and bound.group(1) in SURFACE_NAMES:
        return (bound.group(1), float(bound.group(2) or 0))
    try:
        return float(text)
    except ValueError:
        return text


def specified() -> Dict[str, Dict[str, Any]]:
    """The table by preset: every place of a preset with what the table says of it."""
    table: Dict[str, Dict[str, Any]] = {
        name: {"name": name, "device": DEVICES[name]} for name in NAMES
    }
    for line in SPECIFIED.strip().splitlines():
        place, *cells = line.split()
        assert len(cells) == len(NAMES), line
        for name, text in zip(NAMES, cells):
            table[name][place] = cell(text)
    return table


def numbers_of(record: Any, prefix: str = "") -> Dict[str, Any]:
    """Every number and name of a preset by its place: the field, or the way to it
    through the records (display.white, noise.0.scale, slabs.deep.gain)."""
    numbers: Dict[str, Any] = {}
    for field in dataclasses.fields(record):
        value = getattr(record, field.name)
        if field.name == "slabs":
            for slab, rule in value.items():
                numbers.update(numbers_of(rule, f"slabs.{slab}."))
        elif field.name == "noise":
            for zone, noise in enumerate(value):
                numbers.update(numbers_of(noise, f"noise.{zone}."))
        elif dataclasses.is_dataclass(value):
            numbers.update(numbers_of(value, f"{prefix}{field.name}."))
        else:
            numbers[f"{prefix}{field.name}"] = value
    return numbers


def pitch_um(name: str) -> float:
    return 1000.0 * PRESETS[name].field_mm / PRESETS[name].a_scans


def an_intermediate_slab() -> SlabRule:
    return SlabRule(top=("IPL_INL", -9.0), bottom=("INL_OPL", 6.0), removal=True, gain=1.25)


def holds_only_plain_values(value: Any) -> bool:
    """Whether a value is text, a whole number, a number, a truth value, None, a pair
    of such values or of noise zones, one of the four records, a preset, or the dict of
    the slab rules of a preset, and holds nothing else."""
    if type(value) in (str, int, float, bool, type(None)):
        return True
    if type(value) is tuple:
        return len(value) == 2 and all(holds_only_plain_values(entry) for entry in value)
    if isinstance(value, dict):
        return all(
            type(slab) is str and type(rule) is SlabRule and holds_only_plain_values(rule)
            for slab, rule in value.items()
        )
    if type(value) in (*RECORDS, Preset):
        return all(
            holds_only_plain_values(getattr(value, field.name))
            for field in dataclasses.fields(value)
        )
    return False


# ----------------------------------------------------------------------------
# the six presets
# ----------------------------------------------------------------------------
def test_there_are_six_presets_in_a_fixed_order_under_their_names() -> None:
    # the place of a preset in PRESETS is its number wherever presets are counted
    assert list(PRESETS) == NAMES
    for name, record in PRESETS.items():
        assert isinstance(record, Preset)
        assert record.name == name
        assert record.device == DEVICES[name]


@pytest.mark.parametrize("name", NAMES)
def test_a_preset_holds_the_numbers_of_the_table(name: str) -> None:
    held = numbers_of(PRESETS[name])
    table = specified()[name]
    given = {place: value for place, value in table.items() if value is not NOT_GIVEN}

    assert sorted(set(held) - set(table)) == [], f"numbers of {name} that the table lacks"
    assert sorted(set(given) - set(held)) == [], f"numbers that {name} lacks"
    for place, value in given.items():
        if place in TO_TWO_DECIMALS:
            assert held[place] == pytest.approx(value, abs=0.005), place
        else:
            assert held[place] == value, place


def test_where_the_table_gives_no_number_a_preset_has_none_or_does_not_read_it() -> None:
    reference = PRESETS["angiovue_3mm"]
    no_retina = [f"slabs.retina.{part}" for part in ("top", "bottom", "removal", "gain")]
    left_open = {
        name: sorted(
            place for place, value in specified()[name].items() if value is NOT_GIVEN
        )
        for name in NAMES
    }

    for name in NAMES:
        record = PRESETS[name]
        if name.startswith("plex"):
            # no bright and no dark lines: their ranges are not read, and are AngioVue's
            assert left_open[name] == sorted(
                ["motion.bright_strength", "motion.dark_gain", "display.white_grey"]
            )
            assert record.motion.bright_share == record.motion.dark_share == 0
            assert record.motion.bright_strength == reference.motion.bright_strength
            assert record.motion.dark_gain == reference.motion.dark_gain
        else:
            assert "retina" not in record.slabs
        if name.startswith("triton"):
            # a white for every picture: the white of the preset is not read
            assert left_open[name] == sorted([*no_retina, "display.white"])
            assert record.display.white_percentile == 99.0
            assert record.display.white == reference.display.white
        else:
            # one white for every picture, which is shown at grey 255
            assert record.display.white_percentile is None
            assert record.display.white_grey == 255
        if name.startswith("angiovue"):
            assert left_open[name] == sorted([*no_retina, "display.white_grey"])


def test_every_pattern_is_square_and_exported_on_its_own_grid() -> None:
    for record in PRESETS.values():
        assert record.b_scans == record.a_scans == record.export_pixels

    assert {name: pitch_um(name) for name in NAMES} == pytest.approx(
        {
            "angiovue_3mm": 9.87,
            "angiovue_6mm_hd": 15.0,
            "triton_3mm": 9.375,
            "triton_6mm": 18.75,
            "plex_3mm": 10.0,
            "plex_6mm": 12.0,
        },
        abs=0.005,
    )


def test_pitch_and_beam_give_the_border_that_a_field_needs() -> None:
    # eight pitches and three sigmas of the beam, in um
    borders = {
        name: 8 * pitch_um(name) + 3 * PRESETS[name].beam_fwhm_um / 2.3548 for name in NAMES
    }

    assert {name: round(border) for name, border in borders.items()} == {
        "angiovue_3mm": 90,
        "angiovue_6mm_hd": 131,
        "triton_3mm": 86,
        "triton_6mm": 161,
        "plex_3mm": 91,
        "plex_6mm": 107,
    }


def test_the_flow_numbers_give_the_response_to_slow_blood() -> None:
    def response(name: str, speed_of_red_cells: float) -> float:
        record = PRESETS[name]
        decay = record.flow_alpha_per_ms * record.interscan_ms
        return 1.0 - math.exp(-decay * speed_of_red_cells / record.flow_v_ref)

    speeds = (0.0, 0.1, 0.3, 1.0)
    assert [response("angiovue_3mm", speed) for speed in speeds] == pytest.approx(
        [0.0, 0.54, 0.90, 1.00], abs=0.005
    )
    assert response("plex_3mm", 0.1) == pytest.approx(0.42, abs=0.005)


def test_the_overlap_constant_of_a_6_mm_preset_is_the_function_at_its_pitch() -> None:
    for name in ("angiovue_6mm_hd", "triton_6mm", "plex_6mm"):
        assert PRESETS[name].overlap_b == pytest.approx(overlap_b(pitch_um(name)), abs=1e-12)
    # at 3 mm every pitch lies under the first step of the published table
    for name in ("angiovue_3mm", "triton_3mm", "plex_3mm"):
        assert overlap_b(pitch_um(name)) == 0.32
    assert PRESETS["angiovue_3mm"].overlap_b == 0.32


@pytest.mark.parametrize("name", NAMES)
def test_the_noise_zones_are_those_of_the_superficial_and_of_the_deep_slab(name: str) -> None:
    slabs = PRESETS[name].slabs
    inner, outer = PRESETS[name].noise

    assert (inner.top, inner.bottom) == (
        slabs["superficial"].top,
        slabs["superficial"].bottom,
    )
    assert (outer.top, outer.bottom) == (slabs["deep"].top, slabs["deep"].bottom)
    assert inner.bottom == outer.top


@pytest.mark.parametrize("name", NAMES)
def test_the_slabs_of_a_preset(name: str) -> None:
    slabs = PRESETS[name].slabs
    with_retina = ["retina"] if name.startswith("plex") else []

    assert list(slabs) == ["superficial", "deep", "all", *with_retina]
    # the slab of both complexes is the two single slabs together
    assert slabs["all"].top == slabs["superficial"].top == ("ILM", 0.0)
    assert slabs["all"].bottom == slabs["deep"].bottom
    assert slabs["superficial"].bottom == slabs["deep"].top
    # only a slab that lies under another has projections to remove
    removed = [slab for slab, rule in slabs.items() if rule.removal]
    assert removed == ([] if name == "angiovue_6mm_hd" else ["deep"])
    for rule in slabs.values():
        assert rule.top[0] in SURFACE_NAMES and rule.bottom[0] in SURFACE_NAMES


# ----------------------------------------------------------------------------
# frozen, and what preset() refuses
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("name", NAMES)
def test_a_preset_and_its_records_are_frozen(name: str) -> None:
    record = PRESETS[name]
    before = copy.deepcopy(record)
    parts = [record, *record.slabs.values(), *record.noise, record.motion, record.display]

    for part in parts:
        for field in dataclasses.fields(part):
            with pytest.raises(dataclasses.FrozenInstanceError):
                setattr(part, field.name, getattr(part, field.name))
            with pytest.raises(dataclasses.FrozenInstanceError):
                delattr(part, field.name)
        with pytest.raises(dataclasses.FrozenInstanceError):
            part.another = 1

    assert record == before


@pytest.mark.parametrize("name", NAMES)
def test_the_slabs_of_a_preset_cannot_be_changed_in_place(name: str) -> None:
    slabs = PRESETS[name].slabs
    before = dict(slabs)
    rule = an_intermediate_slab()

    with pytest.raises(TypeError, match="slabs of a preset cannot be changed"):
        slabs["intermediate"] = rule
    with pytest.raises(TypeError, match=r"preset\(name, slabs="):
        del slabs["deep"]
    for change in (
        lambda: slabs.update(intermediate=rule),
        lambda: slabs.pop("deep"),
        lambda: slabs.popitem(),
        lambda: slabs.clear(),
        lambda: slabs.setdefault("intermediate", rule),
        lambda: slabs.__ior__({"intermediate": rule}),
    ):
        with pytest.raises(TypeError, match="cannot be changed"):
            change()

    assert dict(slabs) == before and list(slabs) == list(before)
    # what is made of them is a dict of its own
    assert type({**slabs, "intermediate": rule}) is dict
    assert type(slabs | {"intermediate": rule}) is dict
    assert type(dict(slabs)) is dict


def test_preset_returns_the_named_preset_with_fields_replaced() -> None:
    zeiss = preset("plex_3mm", export_pixels=1024)

    assert zeiss.export_pixels == 1024
    assert dataclasses.replace(zeiss, export_pixels=300) == PRESETS["plex_3mm"]
    assert PRESETS["plex_3mm"].export_pixels == 300

    for name in NAMES:
        assert preset(name) == PRESETS[name]

    several = preset("triton_3mm", speckle_cv=0.4, overlap_b=0.6, looks_max=16)
    assert (several.speckle_cv, several.overlap_b, several.looks_max) == (0.4, 0.6, 16.0)
    assert several.name == "triton_3mm"
    assert preset(name="triton_3mm", speckle_cv=0.4, overlap_b=0.6, looks_max=16) == several

    # a device of one's own gets its name in a second step
    mine = dataclasses.replace(preset("angiovue_3mm", device="mine"), name="my_device")
    assert (mine.name, mine.device, mine.a_scans) == ("my_device", "mine", 304)


def test_a_slab_rule_is_replaced_through_preset() -> None:
    hd = PRESETS["angiovue_6mm_hd"]
    with_removal = preset(
        "angiovue_6mm_hd",
        slabs={**hd.slabs, "deep": dataclasses.replace(hd.slabs["deep"], removal=True)},
    )

    assert with_removal.slabs["deep"].removal is True
    assert hd.slabs["deep"].removal is False
    assert with_removal.slabs["deep"] == PRESETS["angiovue_3mm"].slabs["deep"]
    assert with_removal.slabs["superficial"] is hd.slabs["superficial"]

    # the custom split of the deep complex of AngioVue, as two slabs more
    split = preset(
        "angiovue_3mm",
        slabs={
            **PRESETS["angiovue_3mm"].slabs,
            "intermediate": an_intermediate_slab(),
            "deep_plexus": SlabRule(("INL_OPL", 6.0), ("OPL_ONL", 9.0), True, 1.25),
        },
    )
    assert list(split.slabs) == ["superficial", "deep", "all", "intermediate", "deep_plexus"]
    assert list(PRESETS["angiovue_3mm"].slabs) == ["superficial", "deep", "all"]
    with pytest.raises(TypeError, match="cannot be changed"):
        split.slabs["another"] = an_intermediate_slab()


def test_preset_takes_a_number_in_any_form_and_keeps_it_in_the_form_of_the_field() -> None:
    plex = PRESETS["plex_3mm"]
    changed = preset(
        "plex_3mm",
        a_scans=np.int64(256),
        b_scans=256.0,
        speckle_cv=np.float32(0.25),
        looks_max=12,
        display=dataclasses.replace(
            plex.display, local_background=[np.float64(0.2), 72], white_percentile=99
        ),
        motion=dataclasses.replace(
            plex.motion, strip_rate=np.array([0.1, 0.2]), hold_lines=[np.int32(2), 5.0]
        ),
    )

    assert (changed.a_scans, changed.b_scans) == (256, 256)
    assert type(changed.a_scans) is int and type(changed.b_scans) is int
    assert changed.speckle_cv == pytest.approx(0.25) and type(changed.speckle_cv) is float
    assert changed.looks_max == 12.0 and type(changed.looks_max) is float
    assert changed.display.local_background == (0.2, 72.0)
    assert [type(value) for value in changed.display.local_background] == [float, float]
    assert changed.display.white_percentile == 99.0
    assert type(changed.display.white_percentile) is float
    assert changed.motion.strip_rate == (0.1, 0.2)
    assert type(changed.motion.strip_rate) is tuple
    assert changed.motion.hold_lines == (2, 5)
    assert [type(value) for value in changed.motion.hold_lines] == [int, int]
    assert holds_only_plain_values(changed)


def test_an_a_scan_may_see_every_look() -> None:
    without_limit = preset("angiovue_3mm", looks_max=math.inf)

    assert without_limit.looks_max == math.inf
    assert plateau_gain(without_limit) == math.inf


@pytest.mark.parametrize(
    "name", ["angiovue", "ANGIOVUE_3MM", "angiovue_6mm", "", None, 0, PRESETS["plex_3mm"]]
)
def test_preset_refuses_a_name_that_is_no_preset(name: Any) -> None:
    with pytest.raises(ValueError, match="Unknown preset") as refusal:
        preset(name)

    assert repr(name) in str(refusal.value)
    for known in NAMES:
        assert known in str(refusal.value)


def test_preset_refuses_a_field_that_a_preset_does_not_have() -> None:
    with pytest.raises(ValueError, match=r"Unknown fields of a preset: \['speckle'\]"):
        preset("angiovue_3mm", speckle=0.4)
    with pytest.raises(ValueError, match=r"\['beam_fwhm', 'white'\]") as refusal:
        preset("angiovue_3mm", white=1.2, beam_fwhm=9.0, speckle_cv=0.4)

    # the message says what a preset does have
    for field in dataclasses.fields(Preset):
        assert repr(field.name) in str(refusal.value)
    assert PRESETS["angiovue_3mm"].speckle_cv == 0.45


ANOTHER_KIND = [
    # text, a truth value, nothing or a list where a number stands
    ({"speckle_cv": "0.4"}, "'speckle_cv' of a Preset takes a finite number; got '0.4'"),
    ({"speckle_cv": True}, "'speckle_cv' of a Preset takes a finite number; got True"),
    ({"speckle_cv": None}, "'speckle_cv' of a Preset takes a finite number; got None"),
    ({"smooth_px": [0.5]}, "'smooth_px' of a Preset takes a finite number"),
    ({"field_mm": np.array([3.0])}, "'field_mm' of a Preset takes a finite number"),
    # a number that is none, or not finite
    ({"tail_weight": math.nan}, "'tail_weight' of a Preset takes a finite number; got nan"),
    ({"smooth_px": math.inf}, "'smooth_px' of a Preset takes a finite number; got inf"),
    ({"looks_max": math.nan}, "'looks_max' of a Preset takes a number; got nan"),
    ({"looks_max": "8"}, "'looks_max' of a Preset takes a number; got '8'"),
    # a fraction, text or a truth value where the instrument counts
    ({"a_scans": 304.5}, "'a_scans' of a Preset takes a whole number; got 304.5"),
    ({"volumes": "2"}, "'volumes' of a Preset takes a whole number; got '2'"),
    ({"repeats": False}, "'repeats' of a Preset takes a whole number; got False"),
    ({"export_pixels": math.inf}, "'export_pixels' of a Preset takes a whole number"),
    # a number or nothing where a name stands
    ({"device": 3}, "'device' of a Preset takes text; got 3"),
    ({"device": None}, "'device' of a Preset takes text; got None"),
    # something else where a record stands
    ({"display": {"white": 1.2}}, "'display' of a Preset takes a Display; got"),
    ({"display": 1.2}, "'display' of a Preset takes a Display; got 1.2"),
    ({"motion": PRESETS["plex_3mm"].display}, "'motion' of a Preset takes a Motion"),
    ({"slabs": None}, "'slabs' of a Preset takes a dict with the SlabRule of every slab"),
    ({"slabs": {}}, "'slabs' of a Preset takes a dict .* one slab or more"),
    ({"slabs": [an_intermediate_slab()]}, "'slabs' of a Preset takes a dict"),
    ({"slabs": {"deep": ("ILM", "RPE")}}, "slab 'deep' of field 'slabs' .* takes a SlabRule"),
    ({"slabs": {"deep": {"removal": True}}}, "slab 'deep' of field 'slabs'"),
    (
        {"slabs": {"a slab": an_intermediate_slab()}},
        "name of a slab is a word .* got 'a slab'",
    ),
    ({"slabs": {"../deep": an_intermediate_slab()}}, "name of a slab is a word"),
    ({"slabs": {7: an_intermediate_slab()}}, "name of a slab is a word .* got 7"),
    (
        {"noise": (PRESETS["plex_3mm"].noise[0], "normal")},
        "'noise' of a Preset takes a Noise",
    ),
]


@pytest.mark.parametrize("changes, message", ANOTHER_KIND)
def test_preset_refuses_a_value_of_another_kind(
    changes: Dict[str, Any], message: str
) -> None:
    before = copy.deepcopy(PRESETS["plex_3mm"])

    with pytest.raises(ValueError, match=message):
        preset("plex_3mm", **changes)

    assert PRESETS["plex_3mm"] == before


ANOTHER_LENGTH = [
    (
        {"noise": PRESETS["plex_3mm"].noise[:1]},
        "'noise' of a Preset takes 2 values, the Noise",
    ),
    ({"noise": PRESETS["plex_3mm"].noise * 2}, "'noise' of a Preset takes 2 values"),
    ({"noise": PRESETS["plex_3mm"].noise[0]}, "'noise' of a Preset takes 2 values"),
]


@pytest.mark.parametrize("changes, message", ANOTHER_LENGTH)
def test_preset_refuses_a_pair_of_another_length(
    changes: Dict[str, Any], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        preset("plex_3mm", **changes)


RECORDS_OF_ANOTHER_KIND = [
    (SlabRule, {"top": "ILM"}, "'top' of a SlabRule takes 2 values, the name of a surface"),
    (SlabRule, {"top": ("ILM",)}, "'top' of a SlabRule takes 2 values"),
    (SlabRule, {"top": ("ILM", 0.0, 0.0)}, "'top' of a SlabRule takes 2 values"),
    (SlabRule, {"bottom": (9.0, "OPL_ONL")}, "'bottom' of a SlabRule takes text; got 9.0"),
    (SlabRule, {"bottom": ("OPL_ONL", "9")}, "'bottom' of a SlabRule takes a finite number"),
    (SlabRule, {"bottom": ("OPL", 9.0)}, "'bottom' of a SlabRule begins with the name of a"),
    (SlabRule, {"top": ("ipl_inl", -9.0)}, "name of a surface; got 'ipl_inl'"),
    (SlabRule, {"removal": 1}, "'removal' of a SlabRule takes True or False; got 1"),
    (SlabRule, {"removal": "yes"}, "'removal' of a SlabRule takes True or False"),
    (SlabRule, {"gain": "1.25"}, "'gain' of a SlabRule takes a finite number"),
    (Noise, {"family": "gamma"}, "'family' of a Noise takes one of .* got 'gamma'"),
    (Noise, {"family": 2}, "'family' of a Noise takes text; got 2"),
    (Noise, {"scale": None}, "'scale' of a Noise takes a finite number; got None"),
    (Noise, {"top": ("PIT", 0.0)}, "'top' of a Noise begins with the name of a surface"),
    (Motion, {"strip_rate": 0.2}, "'strip_rate' of a Motion takes 2 values, two numbers"),
    (Motion, {"strip_rate": (0.2,)}, "'strip_rate' of a Motion takes 2 values"),
    (Motion, {"strip_rate": (0.2, "0.3")}, "'strip_rate' of a Motion takes a finite number"),
    (Motion, {"strip_rate": np.array(0.2)}, "'strip_rate' of a Motion takes 2 values"),
    (
        Motion,
        {"hold_lines": (2, 11, 3)},
        "'hold_lines' of a Motion takes 2 values, two whole",
    ),
    (Motion, {"hold_lines": (2.5, 11)}, "'hold_lines' of a Motion takes a whole number"),
    (Motion, {"blink_lines": "3 to 12"}, "'blink_lines' of a Motion takes 2 values"),
    (Motion, {"bright_strength": {0.3, 0.9}}, "'bright_strength' of a Motion takes 2 values"),
    (Motion, {"dark_gain": {0.6: 0.9}}, "'dark_gain' of a Motion takes 2 values"),
    (Display, {"white_percentile": "99"}, "'white_percentile' of a Display takes a finite"),
    (Display, {"white_grey": None}, "'white_grey' of a Display takes a whole number"),
    (Display, {"jpeg_quality": 75.5}, "'jpeg_quality' of a Display takes a whole number"),
    (Display, {"levels": 84.2}, "'levels' of a Display takes a whole number; got 84.2"),
    (Display, {"local_background": (0.35, 60, 1)}, "'local_background' of a Display takes 2"),
    (Display, {"local_background": 0.35}, "'local_background' of a Display takes 2 values"),
]


@pytest.mark.parametrize("record_type, changes, message", RECORDS_OF_ANOTHER_KIND)
def test_no_record_is_made_with_a_value_of_another_kind_or_a_pair_of_another_length(
    record_type: type, changes: Dict[str, Any], message: str
) -> None:
    reference = PRESETS["triton_3mm"]
    whole = {
        SlabRule: reference.slabs["deep"],
        Noise: reference.noise[0],
        Motion: reference.motion,
        Display: reference.display,
    }[record_type]

    with pytest.raises(ValueError, match=message):
        dataclasses.replace(whole, **changes)
    with pytest.raises(ValueError, match=message):
        record_type(**{**dataclasses.asdict(whole), **changes})


def test_a_preset_made_without_preset_is_held_to_the_same() -> None:
    reference = PRESETS["angiovue_3mm"]

    with pytest.raises(ValueError, match="'speckle_cv' of a Preset takes a finite number"):
        dataclasses.replace(reference, speckle_cv="0.4")
    with pytest.raises(ValueError, match="'name' of a Preset takes text; got 3"):
        dataclasses.replace(reference, name=3)
    made = dataclasses.replace(reference, slabs={"only": an_intermediate_slab()}, a_scans=8.0)

    assert type(made.a_scans) is int
    with pytest.raises(TypeError, match="cannot be changed"):
        made.slabs["another"] = an_intermediate_slab()


# ----------------------------------------------------------------------------
# the evidence
# ----------------------------------------------------------------------------
def test_every_number_of_every_preset_has_its_evidence_and_no_other_has() -> None:
    assert list(EVIDENCE) == NAMES
    for name in NAMES:
        assert sorted(EVIDENCE[name]) == sorted(numbers_of(PRESETS[name])), name
        # every field of the preset, by itself or through its records
        for field in dataclasses.fields(Preset):
            places = [place for place in EVIDENCE[name] if place.split(".")[0] == field.name]
            assert places, (name, field.name)


@pytest.mark.parametrize("name", NAMES)
def test_an_entry_begins_with_the_kind_of_its_number(name: str) -> None:
    for place, entry in EVIDENCE[name].items():
        assert isinstance(entry, str)
        assert re.match(r"[PDFEA]: \S", entry), (place, entry)
        assert entry == entry.strip() and "  " not in entry and "{" not in entry, place
        assert entry.endswith("."), (place, entry)


@pytest.mark.parametrize("name", NAMES)
def test_a_fitted_number_and_a_start_value_name_their_data_and_their_statistic(
    name: str,
) -> None:
    for place, entry in EVIDENCE[name].items():
        if entry[0] not in "FE":
            continue
        assert "Data: " in entry or "Experiment: " in entry, (place, entry)
        assert "Statistic: " in entry, (place, entry)
        if "Data: " in entry:
            data = entry.split("Data: ")[1].split("Statistic: ")[0]
            assert re.search("ROSE-1|Edmond|OCTAGON|AROMA", data), (place, data)
        # the statistic is said, not only announced
        assert len(entry.split("Statistic: ")[1]) > 20, (place, entry)


@pytest.mark.parametrize("name", NAMES)
def test_an_entry_that_names_rose_holds_its_citation_and_the_part_of_the_set(
    name: str,
) -> None:
    for place, entry in EVIDENCE[name].items():
        if "ROSE" not in entry:
            continue
        assert f"ROSE-1 (Ma et al. 2021, {ROSE_DOI})" in entry, (place, entry)
        assert entry.count("ROSE") == entry.count(ROSE_DOI), (place, entry)
        for mention in entry.split(f"{ROSE_DOI})")[1:]:
            assert mention.startswith(
                (", all 39 scans", ", training folder, 30 scans")
            ), place
        # what was measured on all scans, nine of which are a test part, is not final
        if "all 39 scans" in entry:
            assert "of which 9 are its test folder" in entry, (place, entry)
            assert "start value until it is measured again on the 30 scans" in entry, place


def test_the_numbers_that_rest_on_all_scans_of_rose_are_known() -> None:
    on_all_scans = {
        name: sorted(
            place for place, entry in EVIDENCE[name].items() if "all 39 scans" in entry
        )
        for name in NAMES
    }
    # the seven numbers of each zone; the bounds of a zone are those of a slab
    of_the_zones = [
        f"noise.{zone}.{number}"
        for zone in (0, 1)
        for number in (
            "family",
            "scale",
            "offset",
            "cells_min",
            "cells_per_um",
            "corr_fast_px",
            "corr_slow_px",
        )
    ]

    assert on_all_scans["angiovue_3mm"] == sorted(
        [
            "smooth_px",
            "speckle_cv",
            "speckle_corr",
            "removal_residue",
            "slabs.deep.gain",
            "slabs.all.gain",
            "display.white",
            "display.levels",
            "display_gain_sd",
            *of_the_zones,
        ]
    )
    # what another preset carries from it
    assert on_all_scans["angiovue_6mm_hd"] == sorted(
        ["removal_residue", "slabs.deep.gain", "slabs.all.gain", "display_gain_sd"]
    )
    assert on_all_scans["triton_3mm"] == on_all_scans["triton_6mm"] == ["slabs.all.gain"]
    assert on_all_scans["plex_3mm"] == on_all_scans["plex_6mm"] == []
    for name in NAMES[1:]:
        for place in on_all_scans[name]:
            assert "carried from angiovue_3mm" in EVIDENCE[name][place], (name, place)


def test_the_reference_speed_of_the_flow_response_is_assumed_on_every_preset() -> None:
    for name in NAMES:
        assert EVIDENCE[name]["flow_v_ref"].startswith("A: "), name


def test_the_kinds_of_the_numbers() -> None:
    kinds = {
        place: "".join(EVIDENCE[name][place][0] for name in NAMES)
        for place in numbers_of(PRESETS["angiovue_3mm"])
    }

    assert kinds["flow_alpha_per_ms"] == "PPPPPP"
    assert kinds["interscan_ms"] == "PPDDDD"
    assert kinds["repeats"] == "PPPPPA"
    assert kinds["beam_fwhm_um"] == "PPAAAA"
    assert kinds["overlap_b"] == "PDEDED"
    assert kinds["scan_duty"] == kinds["scatter_inset_um"] == "AAAAAA"
    assert kinds["speckle_cv"] == kinds["looks_max"] == kinds["speckle_depth_um"] == "EEEEEE"
    assert kinds["speckle_corr"] == kinds["smooth_px"] == "FFFFFF"
    assert kinds["tail_weight"] == kinds["removal_residue"] == "FFFFFF"
    assert kinds["slabs.deep.gain"] == "EEEEEE"
    assert kinds["slabs.all.gain"] == "EEEEAA"
    for number in ("family", "scale", "offset", "cells_min", "corr_fast_px", "corr_slow_px"):
        assert kinds[f"noise.0.{number}"] == kinds[f"noise.1.{number}"] == "FFFFFF"
    assert kinds["noise.0.cells_per_um"] == kinds["noise.1.cells_per_um"] == "DDDDDD"
    assert kinds["motion.event_rate"] == "EEEEEE"
    assert kinds["motion.strip_rate"] == "EEAAAA"
    assert kinds["motion.bright_share"] == kinds["motion.dark_share"] == "EEEEEE"
    assert kinds["motion.bright_strength"] == "AAFFAA"
    assert kinds["motion.hold_lines"] == kinds["motion.blink_lines"] == "AAAAAA"
    assert kinds["motion.raise_share"] == kinds["motion.raise_mean"] == "AAFFAA"
    assert kinds["display.white"] == "EFAAEF"
    assert kinds["display.white_percentile"] == "AAEEAA"
    assert kinds["display.white_grey"] == "AAFFAA"
    assert kinds["display.gamma"] == "AAAAAA"
    assert kinds["display.levels"] == "FFAAAA"
    assert kinds["display.jpeg_quality"] == "AAFFAA"
    assert kinds["display.local_background"] == "AAAAEE"
    assert kinds["display.row_offset_removal"] == "AAAAFF"
    assert kinds["display_gain_sd"] == "FFDDFF"


@pytest.mark.parametrize("name", NAMES)
def test_a_number_that_a_fit_is_to_set_is_marked_as_a_start_value(name: str) -> None:
    for place, entry in EVIDENCE[name].items():
        # a start value from an experiment says so in its first words
        assert entry.startswith("E: start value") == (entry[0] == "E"), (place, entry)
    for place in TO_BE_FITTED:
        if name in NOT_FITTED.get(place, ()):
            assert "start value" not in EVIDENCE[name][place], (place, EVIDENCE[name][place])
        else:
            assert "start value" in EVIDENCE[name][place], (place, EVIDENCE[name][place])


def test_a_number_that_is_carried_from_another_preset_is_the_number_of_that_preset() -> None:
    carried = 0
    for name in NAMES:
        held = numbers_of(PRESETS[name])
        for place, entry in EVIDENCE[name].items():
            source = re.search(r"[Cc]arried from (\w+)", entry) or re.search(
                r"[Hh]olds the values? of (\w+)", entry
            )
            if source and source.group(1) in NAMES:
                assert source.group(1) != name, (name, place)
                assert held[place] == numbers_of(PRESETS[source.group(1)])[place], (
                    name,
                    place,
                )
                carried += 1

    assert carried >= 20


# ----------------------------------------------------------------------------
# what a preset holds, and that it is code
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("name", NAMES)
def test_a_preset_holds_names_numbers_pairs_and_the_four_records_and_nothing_else(
    name: str,
) -> None:
    record = PRESETS[name]

    assert holds_only_plain_values(record)
    for other in (np.float64(0.45), np.int64(8), (0.3, 0.6, 0.9), [0.3, 0.9], {"deep": 1.25}):
        assert not holds_only_plain_values(other)
        assert not holds_only_plain_values((0.3, other))

    # every number is of the kind that its field says
    for part in (
        record,
        *record.slabs.values(),
        *record.noise,
        record.motion,
        record.display,
    ):
        for field, kind in typing.get_type_hints(type(part)).items():
            value = getattr(part, field)
            if kind in (int, float, str, bool):
                assert type(value) is kind, (field, value)
            elif kind in (tuple[float, float], tuple[int, int], tuple[str, float]):
                kinds = typing.get_args(kind)
                assert tuple(type(entry) for entry in value) == kinds, (field, value)
    assert type(record.noise) is tuple and all(type(zone) is Noise for zone in record.noise)
    assert type(record.motion) is Motion and type(record.display) is Display


@pytest.mark.parametrize("name", NAMES)
def test_a_preset_is_a_value_that_can_be_written_copied_and_compared(name: str) -> None:
    record = PRESETS[name]

    as_text = json.dumps(dataclasses.asdict(record), allow_nan=False)
    assert json.loads(as_text)["slabs"]["deep"]["top"] == list(record.slabs["deep"].top)
    assert json.loads(as_text)["noise"][1]["scale"] == record.noise[1].scale
    for copied in (
        copy.copy(record),
        copy.deepcopy(record),
        pickle.loads(pickle.dumps(record)),
    ):
        assert copied == record and hash(copied) == hash(record)
        assert type(copied.slabs) is type(record.slabs)
        with pytest.raises(TypeError, match="cannot be changed"):
            copied.slabs.clear()
    assert record != preset(name, speckle_cv=record.speckle_cv + 0.01)
    assert len({PRESETS[other] for other in NAMES} | {preset(name)}) == len(NAMES)


INSTRUMENT = "vivarium_eye_vessels.octa"


def modules_of_the_instrument() -> List[str]:
    """The modules of the package of the instrument, by the files of its directory."""
    directory = Path(presets.__file__).parent
    return sorted(path.stem for path in directory.glob("*.py") if path.stem != "__init__")


def imported_from_outside(module: str) -> Set[str]:
    """What a module of the instrument imports that is not part of its package: every
    name that an import statement gives, at any depth of the module. Of ``from a import
    b`` both ``a`` and ``a.b`` are among them, because ``b`` may be a module."""
    source = Path(presets.__file__).with_name(f"{module}.py").read_text(encoding="utf-8")
    names: Set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.add(node.module)
            names.update(f"{node.module}.{alias.name}" for alias in node.names)
    return {name for name in names if not f"{name}.".startswith(f"{INSTRUMENT}.")}


def test_importing_the_package_opens_no_file_but_its_own_code() -> None:
    # every module that the package has, whichever they are
    modules = modules_of_the_instrument()
    assert {"presets", "surfaces"} <= set(modules)
    outside = sorted(
        set().union(*(imported_from_outside(module) for module in ["__init__", *modules]))
    )
    assert "numpy" in outside
    script = "\n".join(
        [
            "import importlib, os, sys",
            "# what the modules import from outside the package may open what it needs",
            f"for name in {outside!r}:",
            "    try:",
            "        importlib.import_module(name)",
            "    except ImportError:  # the name of a function or a class",
            "        pass",
            "opened = []",
            "def note(event, arguments):",
            "    if event == 'open':",
            "        opened.append(str(arguments[0]))",
            "sys.addaudithook(note)",
            f"import {INSTRUMENT}",
            f"for module in {modules!r}:",
            f"    importlib.import_module('{INSTRUMENT}.' + module)",
            f"{INSTRUMENT}.presets.preset('plex_6mm', speckle_cv=0.4)",
            "open(os.devnull).close()  # shows that the list would have held a file",
            "print('\\n'.join(opened))",
        ]
    )

    listing = subprocess.run(
        [sys.executable, "-c", script],
        check=True,
        capture_output=True,
        text=True,
        env=os.environ,
    ).stdout.splitlines()

    assert listing[-1] == os.devnull
    other_than_code = [name for name in listing[:-1] if ".py" not in os.path.basename(name)]
    assert other_than_code == []
    # each module was loaded while the files were watched: from its source, or compiled
    for module in modules:
        own = [name for name in listing if os.path.basename(name).startswith(f"{module}.")]
        assert own and all(".py" in os.path.basename(name) for name in own), module


def test_the_module_of_the_presets_holds_no_array() -> None:
    arrays = [
        name for name, value in vars(presets).items() if isinstance(value, (np.ndarray, list))
    ]

    assert arrays == []


# ----------------------------------------------------------------------------
# looks and the plateau gain
# ----------------------------------------------------------------------------
def test_the_expected_largest_of_eight_looks() -> None:
    gains = [looks_gain(speckle, 8) for speckle in (0, 0.27, 0.30, 0.45, 0.60)]

    assert gains == pytest.approx([1.000, 1.427, 1.479, 1.741, 2.005], abs=0.002)
    assert gains[0] == 1.0


def test_the_expected_largest_of_some_looks_at_a_speckle_of_0_45() -> None:
    gains = {looks: looks_gain(0.45, looks) for looks in (1, 2, 2.3, 3, 4, 8, 12, 16)}

    assert gains == pytest.approx(
        {1: 1.000, 2: 1.239, 2.3: 1.288, 3: 1.383, 4: 1.487, 8: 1.741, 12: 1.893, 16: 2.003},
        abs=0.002,
    )


def test_looks_gain_is_the_mean_of_the_largest_of_so_many_looks() -> None:
    # by drawing the looks, which the function does not do
    rng = np.random.default_rng(20261203)
    speckle = 0.45
    sd = math.sqrt(math.log(1.0 + speckle**2))
    looks = np.exp(sd * rng.standard_normal((400_000, 12)) - sd**2 / 2)

    assert looks.mean() == pytest.approx(1.0, abs=0.002)
    for count in (1, 2, 4, 8, 12):
        drawn = looks[:, :count].max(axis=1).mean()
        assert looks_gain(speckle, count) == pytest.approx(drawn, abs=0.004), count

    # more looks give more, a fraction of a look lies between its neighbours, and so
    # does more speckle
    by_looks = [looks_gain(speckle, n) for n in (0.5, 1, 1.5, 2, 2.3, 2.5, 3, 8, 8.5, 40)]
    by_speckle = [looks_gain(cv, 8) for cv in (0.1, 0.3, 0.45, 1.0)]
    assert by_looks == sorted(set(by_looks))
    assert by_speckle == sorted(set(by_speckle))


def test_looks_gain_at_the_ends() -> None:
    assert looks_gain(0.45, 0) == 0.0
    assert looks_gain(0, 0) == 0.0
    assert looks_gain(0, 2.3) == 1.0
    assert looks_gain(0.45, 1) == pytest.approx(1.0, abs=1e-4)
    assert looks_gain(0.45, math.inf) == math.inf
    assert 0.0 < looks_gain(0.45, 1e-3) < 0.01
    assert looks_gain(np.float64(0.45), np.int64(8)) == looks_gain(0.45, 8.0)
    assert type(looks_gain(np.float64(0.45), 8)) is float
    # the same whatever numpy is set to do with a number that is too small to hold
    with np.errstate(all="raise"):
        assert 0.0 < looks_gain(0.6, 0.004) < 0.05
        assert 2.2 < looks_gain(0.45, 30) < 2.3

    for speckle, looks in ((-0.1, 8), (0.45, -1), (math.nan, 8), (0.45, math.nan)):
        with pytest.raises(ValueError, match="numbers of 0 or more"):
            looks_gain(speckle, looks)
    for speckle, looks in (("0.45", 8), (0.45, "8"), (None, 8), (0.45, True)):
        with pytest.raises(ValueError, match="numbers of 0 or more"):
            looks_gain(speckle, looks)


@pytest.mark.parametrize("name", NAMES)
def test_the_plateau_gain_is_the_gain_of_the_looks_that_an_a_scan_sees(name: str) -> None:
    record = PRESETS[name]

    assert plateau_gain(record) == looks_gain(record.speckle_cv, record.looks_max)
    for setting in (0.0, 0.8, 1.0, 1.25):
        expected = looks_gain(record.speckle_cv * setting, record.looks_max)
        assert plateau_gain(record, setting) == expected
        assert plateau_gain(record, speckle=setting) == expected
    assert plateau_gain(record, 0.0) == 1.0
    with pytest.raises(ValueError, match="numbers of 0 or more"):
        plateau_gain(record, -1.0)


def test_the_plateau_gains_of_the_start_values() -> None:
    gains = {name: plateau_gain(PRESETS[name]) for name in NAMES}

    assert gains == pytest.approx(
        {
            "angiovue_3mm": 1.741,
            "angiovue_6mm_hd": 1.893,
            "triton_3mm": 1.479,
            "triton_6mm": 1.479,
            "plex_3mm": 1.479,
            "plex_6mm": 1.479,
        },
        abs=0.002,
    )
    # the unit follows the speckle setting of an acquisition
    angiovue = PRESETS["angiovue_3mm"]
    assert [plateau_gain(angiovue, setting) for setting in (0.82, 1, 1.22)] == pytest.approx(
        [1.60, 1.74, 1.92], abs=0.005
    )


# ----------------------------------------------------------------------------
# the overlap constant against the sampling step
# ----------------------------------------------------------------------------
def test_the_overlap_constant_against_the_sampling_step() -> None:
    for step in (0.5, 5.0, 9.375, 9.87, 10.0, 11.5):
        assert overlap_b(step) == 0.32
    assert overlap_b(17.4) == pytest.approx(0.47, abs=0.01)
    for step in (23.0, 23.5, 30.0, 1000.0):
        assert overlap_b(step) == 0.63

    # between the two, a straight line that rises
    steps = np.linspace(11.5, 22.9, 58)
    values = [overlap_b(float(step)) for step in steps]
    assert values == sorted(values) and np.allclose(np.diff(values, 2), 0.0, atol=1e-12)
    assert np.diff(values).mean() / np.diff(steps).mean() == pytest.approx(0.027)
    assert type(overlap_b(np.float64(15.0))) is float and overlap_b(15) == overlap_b(15.0)


@pytest.mark.parametrize("step", [0, 0.0, -9.87, math.nan, "9.87", None, True, [9.87]])
def test_a_sampling_step_is_a_length_above_nothing(step: Any) -> None:
    with pytest.raises(ValueError, match="sampling step is a length in um above 0"):
        overlap_b(step)
