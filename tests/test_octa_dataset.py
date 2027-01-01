"""A data set of the OCTA instrument: its files, its tables and what it says of itself.

Nearly every data set of these tests is made of networks that are given: stand-ins
that ``octa_helpers`` builds and ``as_format`` makes into networks of the exchange
format, saved to a directory as a command reads them. Three of them make the eyes of
the tests: the synthetic network with its avascular zone, a little eye with a deep
mesh, and a tree. Their pictures are of a small pattern, 100 A-scans over 1 mm, which
the params of a run put in the place of the pattern of a preset. A run that is given no
networks grows its eyes: three tests make such a run with the growth engine and the
capillary model of the package, two on a coarse plexus and the small pattern, one of
them with side trees, and one in a process of its own, on an eye of the default plexus
at the largest pattern that a data set takes, of which it holds the memory; the others
put a stand-in in the place of both, which counts what a run asks of them.

Six data sets are made once for the whole file (``two_eyes``, ``harness_set``,
``every_preset``, ``off_the_fovea``, ``in_depth``, ``two_patterns``); a test that changes
a data set works on a copy. The fifth is made of a network whose vessels sink along
their course, with eleven sloped surfaces and a list of crossings, for what a data set
holds in depth; the last has two presets whose A-scans lie 10 um and 15.625 um apart,
and a vessel below the standard depth axis of a volume. What is held:

- the tree of a run, that a second run writes nothing, and that two commands with eyes
  of their own and a closing step give the files of one run, byte for byte but for the
  seconds of ``times/``;
- that every scan is rendered as the randomiser drew it, that rows, ``run.json`` and
  ``dataset.json`` name no setting that was left out of a scan, and that the row of a
  scan holds what moved in it;
- the folders in the layout of the evaluation harness, with whole eyes on either side
  of the cut that the harness makes;
- that no real picture is read, that Vivarium is not loaded, and that importing the
  module of the data sets loads no module of the capillary beds;
- the data dictionary against the files, and the README as it is written: its
  versions, its lines of code, its formulas, and the sentences that follow from a run;
- the fixation offset of a scene and the side of an eye;
- a run that grows its eyes: what it says of where they come from, and that it
  holds the truth in depth of its eye as a run of networks that are given does;
- what is refused, by the name of the argument;
- the forms of a preset that are off by default: what the params of a run make of them,
  and what the README says of those that are on, that are off and that a run changed;
- the truth in depth: that every scene has its network, its truth volume and the cells
  of the instrument and every scan what it could show, each as the dictionary of the
  volumes describes it; that the truth of a data set is the rule of the tubes applied
  to its network, drawn again from its files and asked point by point; that two runs
  give the same bytes and a scene that was stopped is written again; that the files of
  a network are not flipped; and that a run of networks of before the exchange format
  writes none of it;
- what the README says of the truth in depth, sentence by sentence: every number of it
  against the rows of the scenes and against the arrays of the files, what it says the
  truth is not, and its lines of code run as they are written, for a left and for a
  right eye; and what the data dictionary says of the volumes, with its codes, its
  divisors and its expressions read from its sentences and held against the files.
"""

import dataclasses
import errno
import hashlib
import inspect
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
import types
import weakref
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import yaml
from click.testing import CliRunner
from octa_helpers import (
    A_SHARPNESS,
    FLAT,
    PATTERN,
    REPOSITORY,
    Tables,
    as_format,
    eye_in_depth,
    forked_tree,
    forms_that_are_off,
    gate_network,
    little_eye,
    network,
    vessel,
    with_drift,
    with_seams,
)
from octa_presets_noncommercial import FORMS, IN_A_README, MOTION_SHAPE
from octa_presets_noncommercial import NUMBERS as UNDER_NOTICE
from octa_presets_noncommercial import SET_OF_THE_NOISE, SET_OF_THE_TRITONS
from PIL import Image

from vivarium_eye_vessels.octa import (
    acquire,
    dataset,
    labels,
    presets,
    randomise,
    scene,
    surfaces,
    truth,
    tubes,
)
from vivarium_eye_vessels.octa.presets import PRESETS, preset
from vivarium_eye_vessels.retina import bed_params
from vivarium_eye_vessels.retina import capillaries as of_the_package
from vivarium_eye_vessels.retina import geometry, interchange
from vivarium_eye_vessels.retina import layers as layer_model
from vivarium_eye_vessels.retina import network as provenance
from vivarium_eye_vessels.retina import plexus, wiring
from vivarium_eye_vessels.retina.dataset import DatasetError, UnusableDirectory
from vivarium_eye_vessels.vnv import capillary_anatomy, capillary_report

# The small pattern in the place of that of a preset, as the params of a run give it.
# What a run that grows its eyes takes for the beds where nobody says: side trees, a deep bed
# of its own for every eye, and the halo that such a bed needs.
GROWN_BEDS = {"side_trees": 1, "deep_eyes_differ": 1, "halo": 1.85}
SMALL = {"presets": {"angiovue_3mm": dict(PATTERN)}}
SMALL_DEVICE = preset("angiovue_3mm", **PATTERN)
# What every run of these tests asks for unless a test says otherwise.
ASKED: dict[str, Any] = {"presets": ["angiovue_3mm"], "fields": ["fovea"], "params": SMALL}
ASKED_OF_A_RUN: dict[str, Any] = {"presets": ["angiovue_3mm"], "params": SMALL}
SLABS = ("superficial", "deep", "all")
SHARED = (
    "README.md",
    "DATA_DICTIONARY.md",
    "run.json",
    "dataset.json",
    "labels.json",
    "scans.parquet",
    "eyes.parquet",
    "volumes.json",
    "scenes.parquet",
    "crossings.parquet",
)
# The four files of the network of a scene, by the ends of their names, and the folders
# of the files of a scene in depth.
NETWORK_ENDS = ("_nodes.parquet", "_segments.parquet", "_layers.npz", ".json")
OF_A_SCENE = ("networks", "truth", "cells", "scenes")
# What the reader of the evaluation harness asks of a folder: the keys of meta.json,
# the devices and the slabs that it knows, and the least side of a picture. The last key
# is not the harness's: a folder is made to be copied by itself, and says what goes
# with it.
HARNESS_KEYS = ["layout", "name", "pixel_size_um", "device", "slab", "labels", "notice"]
HARNESS_DEVICES = (
    "optovue_rtvue_xr",
    "zeiss_plex_elite",
    "zeiss_cirrus",
    "topcon_triton",
    "heidelberg_spectralis",
    "generic",
)
HARNESS_SLABS = ("svc", "dvc", "inner_retina")
HARNESS_LEAST_SIDE = 96
# The label folders of each folder of the harness, by the end of its name.
LABEL_FOLDERS = {
    "svc": ["all", "thick", "thin"],
    "inner_retina": ["large"],
    "dvc": ["thin"],
}


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to
    raise where it would otherwise warn. A data set is made there as well."""
    with np.errstate(all="raise"):
        yield


# ----------------------------------------------------------------------------
# the networks and the data sets of these tests
# ----------------------------------------------------------------------------
def with_speed(tables: Tables, speed: float) -> Tables:
    """A network of the helpers with one speed for the blood of every piece; NaN for a
    network without a solved flow."""
    nodes, segments, meta = tables
    segments = segments.copy()
    segments["speed"] = speed
    if "flow" in segments:
        segments["flow"] = speed * np.pi * segments["radius"] ** 2
    return nodes, segments, meta


def as_another_eye(tables: Tables, seed: int, pit_width: float) -> Tables:
    """The network of an eye as that of another: with another seed and another trait."""
    nodes, segments, meta = tables
    return nodes, segments, {**meta, "seed": seed, "traits": {"pit_width": pit_width}}


def stand_ins() -> dict[int, Tables]:
    """The networks of the four eyes of these tests, none with a solved flow: the
    synthetic network with its zone, two little eyes with a deep mesh, and a tree. At
    the seed 0 of a data set the eyes 0 and 2 are written as left eyes."""
    still = with_speed(little_eye(), np.nan)
    return {
        0: gate_network(named=True),
        1: still,
        2: as_another_eye(still, 8, 0.35),
        3: forked_tree(),
    }


def saved(directory: Path, name: str, tables: Tables) -> None:
    """Write a network of the helpers to a directory as a network of the exchange
    format, under the name with which its four files begin."""
    interchange.save(directory / name, *as_format(tables))


def written(out: Path, eyes: Sequence[int], given: Path, **more: Any) -> Path:
    """A data set of ``eyes`` in ``out``, made of the networks of a directory with
    what these tests ask for and with what ``more`` puts in its place."""
    with np.errstate(all="raise"):
        dataset.write_dataset(out, eyes, networks=given, **{**ASKED, **more})
    return out


@pytest.fixture(scope="module")
def networks(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A directory with the network of every eye of these tests in the field about its
    fovea, and the tree a second time in a field that was given by its centre."""
    directory = tmp_path_factory.mktemp("networks")
    for eye, tables in stand_ins().items():
        saved(directory, f"e{eye:05d}_ffovea", tables)
    saved(directory, "e00003_fc+0100_-0050", forked_tree())
    return directory


@pytest.fixture(scope="module")
def two_eyes(tmp_path_factory: pytest.TempPathFactory, networks: Path) -> Path:
    """The data set of a run on two networks: one preset, two scans of each scene."""
    out = tmp_path_factory.mktemp("two_eyes") / "out"
    return written(out, [0, 1], networks, scans_per_scene=2)


@pytest.fixture(scope="module")
def harness_set(tmp_path_factory: pytest.TempPathFactory, networks: Path) -> Path:
    """A data set with enough scans for the folders of the harness, and with every
    kind of file that a run can write: four eyes, three nominal scans of each, and the
    labels on the fine grid and as pictures."""
    out = tmp_path_factory.mktemp("harness_set") / "out"
    return written(
        out,
        [0, 1, 2, 3],
        networks,
        scans_per_scene=3,
        amount=0.0,
        fine_labels=True,
        png_labels=True,
    )


@pytest.fixture(scope="module")
def every_preset(tmp_path_factory: pytest.TempPathFactory, networks: Path) -> Path:
    """A data set of one eye with each of the presets, on the small pattern."""
    out = tmp_path_factory.mktemp("every_preset") / "out"
    small = {"presets": {name: dict(PATTERN) for name in PRESETS}}
    return written(out, [3], networks, presets=list(PRESETS), amount=0.0, params=small)


@pytest.fixture(scope="module")
def off_the_fovea(tmp_path_factory: pytest.TempPathFactory, networks: Path) -> Path:
    """A data set of one eye in a field that was given by its centre."""
    out = tmp_path_factory.mktemp("off_the_fovea") / "out"
    return written(out, [3], networks, fields=[(0.1, -0.05)], amount=0.0)


# What a small run of one preset without a notice asks for: the small pattern, and
# nominal scans.
PLEX_SMALL: dict[str, Any] = {
    "presets": ["plex_3mm"],
    "amount": 0.0,
    "params": {"presets": {"plex_3mm": dict(PATTERN)}},
}

# The two presets of the data set in depth, both without a notice: one device of one
# volume on the small pattern as it is, whose pictures have one pixel an A-scan, and one
# of two volumes whose pictures are exported on another grid than that of its A-scans.
IN_DEPTH: dict[str, Any] = {
    "presets": ["plex_3mm", "angiovue_6mm_hd"],
    "fields": ["fovea"],
    "scans_per_scene": 2,
    "params": {
        "presets": {
            "plex_3mm": dict(PATTERN),
            "angiovue_6mm_hd": {**PATTERN, "export_pixels": 120},
        }
    },
}


@pytest.fixture(scope="module")
def depth_networks(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A directory with the eye in depth as the network of two eyes, in the field about
    the fovea: vessels of every kind and bed that sink along their course, eleven
    sloped surfaces and a list of crossings."""
    directory = tmp_path_factory.mktemp("depth_networks")
    for eye in (0, 1):
        interchange.save(directory / f"e{eye:05d}_ffovea", *eye_in_depth())
    return directory


@pytest.fixture(scope="module")
def in_depth(tmp_path_factory: pytest.TempPathFactory, depth_networks: Path) -> Path:
    """The data set of a run on the eye in depth: a left eye and a right eye, two
    presets, two scans of each scene as the randomiser draws them."""
    out = tmp_path_factory.mktemp("in_depth") / "out"
    with np.errstate(all="raise"):
        dataset.write_dataset(out, [0, 1], networks=depth_networks, **IN_DEPTH)
    return out


# The two presets of the data set on two patterns, both without a notice: one whose
# A-scans lie 10 um apart, and one whose A-scans lie 15.625 um apart, where a voxel is
# cut by eight sample lines along a side of an A-scan in the place of four.
TWO_PATTERNS: dict[str, Any] = {
    "presets": ["plex_3mm", "plex_6mm"],
    "fields": ["fovea"],
    "amount": 0.0,
    "params": {
        "presets": {
            "plex_3mm": dict(PATTERN),
            "plex_6mm": {"field_mm": 1.0, "a_scans": 64, "b_scans": 64, "export_pixels": 64},
        }
    },
}


@pytest.fixture(scope="module")
def two_patterns(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The data set of a run on two patterns: the tree as one eye and, as another, an
    artery and a vein of which the vein lies below the standard depth axis; two presets
    with A-scans 10 um and 15.625 um apart, whose pictures have one pixel an A-scan; one
    nominal scan of each scene, which does not move. Its networks list no crossing."""
    directory = tmp_path_factory.mktemp("pattern_networks")
    saved(directory, "e00000_ffovea", forked_tree())
    artery = vessel((0.0, 0.1), 12.0, 40.0, 60.0, kind=1)
    saved(
        directory,
        "e00001_ffovea",
        network([artery, vessel((0.0, -0.1), 100.0, 30.0, 330.0, kind=2)]),
    )
    out = tmp_path_factory.mktemp("two_patterns") / "out"
    with np.errstate(all="raise"):
        dataset.write_dataset(out, [0, 1], networks=directory, **TWO_PATTERNS)
    return out


@pytest.fixture(scope="module")
def ten_trees(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A directory with the network of a tree for each of ten eyes. With one scan of
    each a data set has the nine training scans and the one validation scan that a
    folder of the harness needs."""
    directory = tmp_path_factory.mktemp("ten_trees")
    for eye in range(10):
        saved(directory, f"e{eye:05d}_ffovea", as_another_eye(forked_tree(), 40 + eye, 0.3))
    return directory


def begun(out: Path, eyes: Sequence[int], given: Path, **more: Any) -> Any:
    """A data set that is begun and has no scan yet: its directory with its run.json,
    as a run prepares it before its first eye."""
    asked = {
        "scans_per_scene": 1,
        "amount": 1.0,
        "population": "healthy",
        "seed": 0,
        "slabs": None,
        "legacy_networks": False,
        "flow": False,
        "harness": True,
        "fine_labels": False,
        "png_labels": False,
        "fixation": True,
        "mirror": True,
        "eye_digits": None,
        **ASKED,
        **more,
    }
    return dataset._prepared(out, eyes, networks=given, **asked)


def joined(names: Sequence[str]) -> str:
    """Names in a sentence, as a document writes them: `a`, `b` and `c`."""
    quoted = [f"`{name}`" for name in names]
    return quoted[0] if len(quoted) == 1 else f"{', '.join(quoted[:-1])} and {quoted[-1]}"


def files_of(directory: Path) -> dict[str, bytes]:
    """Every file under a directory by its place, with its bytes."""
    return {
        path.relative_to(directory).as_posix(): path.read_bytes()
        for path in sorted(directory.rglob("*"))
        if path.is_file()
    }


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def scan_ids(
    eyes: Sequence[int], scans: int, field: str = "fovea", number: int = 0
) -> list[str]:
    """The names of the scans of some eyes in one field with one preset."""
    return [
        f"e{eye:05d}_f{field}_p{number}_s{scan:03d}" for eye in eyes for scan in range(scans)
    ]


def picture_of(path: Path) -> np.ndarray:
    with Image.open(path) as picture:
        assert picture.mode == "L", path
        return np.asarray(picture).copy()


def section(readme: str, heading: str) -> str:
    """The text of one section of a README, without its heading."""
    found = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", readme, re.M | re.S)
    assert found, f"The README has no section {heading!r}."
    return found.group(1)


def sentences(text: str) -> str:
    """The text of a document as one line, as its sentences read."""
    return " ".join(text.split())


def said_in(document: str, heading: str) -> str:
    """What a document of the repository says under a heading, as one line: as far as
    the next heading of that level or of one above it. A README of a data set names
    such sections, and a section that is gone or has another number is found here."""
    text = (REPOSITORY / "docs" / document).read_text(encoding="utf-8")
    level = len(heading) - len(heading.lstrip("#"))
    found = re.search(
        rf"^{re.escape(heading)}[^\n]*\n(.*?)(?=^#{{1,{level}}} |\Z)", text, re.M | re.S
    )
    assert found, f"docs/{document} has no section {heading!r}."
    return sentences(found.group(1))


def the_forms_that_are_on(device: presets.Preset) -> str:
    """The numbers of the thirty-six forms that are off unless a preset has them, as far as a
    preset has them on, as the README of a data set says them, and what is off not at all."""
    display, gaps, moves = device.display, device.gaps, device.motion
    share, sigma_um = display.background_wide
    loss, grey = device.removal_loss, device.removal_grey
    zones = list(zip(device.noise, ("in the inner zone", "in the outer zone")))
    clusters = [
        f"{zone.clusters[0]:g} over {zone.clusters[1]:g} um {place}"
        for zone, place in zones
        if zone.clusters[0]
    ]
    lined = [f"{zone.rows:g} {place}" for zone, place in zones if zone.rows]
    thinner = [f"{zone.thin_power:g} {place}" for zone, place in zones if zone.thin_power]
    drawn_out = [
        f"{zone.strokes_px[0]:g} and {zone.strokes_px[1]:g} px {place}"
        for zone, place in zones
        if any(zone.strokes_px)
    ]
    leaning = [f"{zone.skew:g} {place}" for zone, place in zones if zone.skew]
    said = [
        (len(clusters), f"`clusters` of the noise = {' and '.join(clusters)}"),
        (len(lined), f"`rows` of the noise = {' and '.join(lined)}"),
        (len(thinner), f"`thin_power` of the noise = {' and '.join(thinner)}"),
        (len(drawn_out), f"`strokes_px` of the noise = {' and '.join(drawn_out)}"),
        (len(leaning), f"`skew` of the noise = {' and '.join(leaning)}"),
        (loss, f"`removal_loss` = {loss:g}"),
    ]
    power, evened_um = device.removal_power, device.removal_reach_um
    said.append((power != 1, f"`removal_power` = {power:g}"))
    said.append((evened_um, f"`removal_reach_um` = {evened_um:g} um"))
    back, about_um = device.removal_even
    said.append((back, f"`removal_even` = {back:g} over {about_um:g} um"))
    said.append((grey, f"`removal_grey` = {grey:g} V"))
    near, near_um = device.removal_near
    said.append((near, f"`removal_near` = {near:g} V over {near_um:g} um"))
    taken, rougher = device.removal_noise
    of_noise = f"`removal_noise` = {taken:g} V and the share {rougher:g}"
    said.append((max(taken, rougher), of_noise))
    whole_at, near_um = device.removal_noise_near
    said.append((whole_at, f"`removal_noise_near` = {whole_at:g} V over {near_um:g} um"))
    per_v, near_um = device.noise_beside_flow
    said.append((per_v, f"`noise_beside_flow` = {per_v:g} per V over {near_um:g} um"))
    times = device.speckle_below
    said.append((times != 1, f"`speckle_below` = {times:g}"))
    above, least = device.speckle_even
    of_wide = f"`speckle_even` = the level {above:g} and the least share {least:g}"
    said.append((above, of_wide))
    own, own_um = device.removal_background
    said.append((own, f"`removal_background` = {own:g} over {own_um:g} um"))
    wider, wider_um = device.removal_wide
    said.append((wider, f"`removal_wide` = {wider:g} over {wider_um:g} um"))
    hazy, near_um = device.removal_haze
    said.append((hazy, f"`removal_haze` = {hazy:g} V over {near_um:g} um"))
    at_feet, near_um = device.foot_grey
    said.append((at_feet, f"`foot_grey` = {at_feet:g} V over {near_um:g} um"))
    said.append(
        (display.background_most, f"`background_most` = {display.background_most:g} V")
    )
    from_v = display.background_from
    said.append((from_v, f"`background_from` = {from_v:g} V"))
    said.append((share, f"`background_wide` = {share:g} over {sigma_um:g} um"))
    along_um = display.row_offset_over_um
    said.append((along_um, f"`row_offset_over_um` = {along_um:g} um"))
    by, bend, across = display.row_offset_rule, display.shoulder, device.smooth_across
    said.append((by != "amount", f"`row_offset_rule` = {by}"))
    said.append((bend, f"`shoulder` = {bend:g}"))
    said.append((across != 1, f"`smooth_across` = {across:g}"))
    said.append((device.speckle_across, f"`speckle_across` = {device.speckle_across:g}"))
    if gaps is not None:
        of_gaps = (
            f"`gaps` with `looks` {gaps.looks:g}, `power` {gaps.power:g}, "
            f"`left` {gaps.left:g}, `soft` {gaps.soft:g} and `width_px` {gaps.width_px:g}"
        )
        said.append((1.0, of_gaps))
    shares, veil = device.uneven, device.veil
    if shares is not None:
        of_capillaries, of_venules, of_patches = (
            f"{first:g} and {second:g}"
            for first, second in (shares.capillaries, shares.venules, shares.patches)
        )
        of_shares = (
            f"`uneven` with `capillaries` {of_capillaries}, `venules` {of_venules}, "
            f"`along_um` {shares.along_um:g} and `patches` {of_patches}"
        )
        said.append((1.0, of_shares))
    if veil is not None:
        of_veil = (
            f"`veil` with `level` {veil.level:g}, `patches_um` {veil.patches_um:g}, "
            f"`begins` {veil.begins:g}, `reach_um` {veil.reach_um:g}, "
            f"`lumen` {veil.lumen:g} and `grain` {veil.grain:g}"
        )
        said.append((1.0, of_veil))
    sharpness = device.sharpness
    if sharpness is not None:
        slow, quick, of_places, blur = (
            f"{first:g} and {second:g}"
            for first, second in (
                sharpness.slow_rows,
                sharpness.quick_rows,
                sharpness.places,
                sharpness.blur_um,
            )
        )
        of_sharpness = (
            f"`sharpness` with `share` {sharpness.share:g}, `slow_rows` {slow}, "
            f"`quick_rows` {quick}, `places` {of_places} and `blur_um` {blur}"
        )
        said.append((1.0, of_sharpness))
    of_gain = display.gain_rule
    said.append((of_gain != "picture", f"`gain_rule` = {of_gain}"))
    rule = device.speckle_rule
    said.append((rule != "chain", f"`speckle_rule` = {rule}"))
    of_drift = (
        f"`drift_um` = {moves.drift_um:g} um from one B-scan to the next, with "
        f"`drift_even` {moves.drift_even:g} and `drift_back` {moves.drift_back:g}"
    )
    said.append((moves.drift_um, of_drift))
    along, across_um = moves.seam_um
    of_seams = (
        f"`seam_rate` = {moves.seam_rate:g} in a volume, with `seam_um` {along:g} and "
        f"{across_um:g} um and `seam_again` {moves.seam_again:g}"
    )
    if moves.drift_um == 0:
        of_seams += f", and `drift_back` {moves.drift_back:g}"
    said.append((moves.seam_rate, of_seams))
    on = [words for amount, words in said if amount > 0]
    assert on
    return "; ".join(on)


# The two presets that belong to the vessels with side trees, in the order of the presets.
FOR_SIDE_TREES = ("plex_3mm_matched", "plex_3mm_export")
# how the evidence of the place begins at which the two single slabs of each of them meet
OF_WHERE_THEY_MEET = {
    "plex_3mm_matched": "E: start value.",
    "plex_3mm_export": "F: read before the second fit of this preset, which held it.",
}
# What the README of a data set says of its labels where a preset has one of the thirty-six
# forms on.
OF_THE_LABELS_AND_THE_FORMS = (
    "What a label expects a vessel to show is what the gaps leave of it in the mean of all "
    "scans. Where the gaps of one scan lie is in no file of this data set: a label goes on "
    "where the picture has a gap, and a vessel of which the gaps take much can stand out "
    "between them in the picture where `visible_<slab>` has nothing of it. A label lies "
    "where the A-scans of its scan read, so it follows a drift as it follows every other "
    "displacement. What the display takes away, the backgrounds among it, no label "
    "follows, "
    "but for the level of `policy_all`, which is counted on the picture."
)


def of_the_loss(*names: str) -> str:
    """What the README of a data set says of what a slab loses to the removal of
    projections, of the presets of the run whose slabs do."""
    return (
        f"What a slab loses to the removal of projections (`removal_loss` of {joined(names)}) "
        "it loses where the scan shows a vessel above it: its own vessels are dimmer there. "
        "The labels go by what is expected to be left of them: a vessel is in "
        "`visible_<slab>`, and has its level for a policy, by its own value less that share "
        "against the noise that is expected there. How much one scan lost at a place is in "
        "no file of this data set. `removed_flow_<slab>` marks where the removal took the "
        "flow of the slab whole, and not where it dimmed it, and the picture before the "
        "removal (`raw/<slab>/`) has lost nothing."
    )


def of_what_comes_back(*names: str) -> str:
    """What the README of a data set says of the share of a loss that comes back as a grey,
    of the presets of the run whose slabs get one."""
    return (
        "A share of that flow comes back as a soft grey (`removal_even` of "
        f"{joined(names)}), under the vessels of the slab and between them alike, so that "
        "the ground under a wide vessel above is not dark where the slab has vessels of its "
        "own about the place. It is no vessel, and no label marks it. The picture before the "
        "removal (`raw/<slab>/`) has none."
    )


def of_the_noise(*names: str, near: tuple[str, ...] = ()) -> str:
    """What the README of a data set says of what the removal of projections does to the
    noise of a slab, of the presets of the run whose slabs have that rule, and of those among
    them under which it goes by what the slab shows of its own (``near``)."""
    less_in_the_dark = (
        f"In a picture of {joined(near)} it does so less where the slab shows little flow of "
        "its own, as in the dark middle of a deep slab (`removal_noise_near`). "
        if near
        else ""
    )
    return (
        "The removal of projections acts on the noise of a slab as well (`removal_noise` of "
        f"{joined(names)}): where the scan shows a vessel above it the noise loses a level, "
        f"and what is left of it varies the more. {less_in_the_dark}The labels go by the "
        "noise that is expected to be left. The picture before the removal (`raw/<slab>/`) "
        "has the whole of it."
    )


def of_the_rise(*names: str) -> str:
    """What the README of a data set says of a noise that goes with the flow about it, of the
    presets of the run whose slabs have that rule."""
    return (
        "What stands of the noise of such a slab is the stronger the more flow the slab shows "
        f"about the place (`noise_beside_flow` of {joined(names)}), so that the ground between "
        "its vessels is grey and grainy. That is no vessel, and no label marks it; the "
        "labels go by the noise that is expected there. The picture before the removal "
        "(`raw/<slab>/`) has the noise as it is without that."
    )


def by_its_own(near: tuple[str, ...]) -> str:
    """What the README of a data set says of a grey that goes by what the slab shows of its
    own, of the presets of the run that have such a grey."""
    if not near:
        return ""
    return (
        f"In a picture of {joined(near)} it is fainter where the slab shows little flow of "
        "its own, as in the dark middle of a deep slab (`removal_near`). "
    )


def of_the_haze(*names: str, near: tuple[str, ...] = ()) -> str:
    """What the README of a data set says of the soft grey about the vessels above a slab, of
    the presets of the run whose slabs have one, and of those among them whose grey goes by
    what the slab shows of its own (``near``)."""
    return (
        "Such a slab has a soft grey as well about the places at which the scan shows vessels "
        f"above it (`removal_haze` of {joined(names)}), beside them as under them. "
        f"{by_its_own(near)}It stands for the haze that published deep pictures show under a "
        "bright superficial picture, and says nothing of its cause. It is no vessel, and no "
        "label marks it. The picture before the removal (`raw/<slab>/`) has none."
    )


def of_the_veil(*names: str) -> str:
    """What the README of a data set says of the grey ground in patches, of the presets of
    the run whose slabs have one."""
    return (
        "Such a slab has a faint grey ground in patches too, where it holds vessels of its "
        f"own (`veil` of {joined(names)}), under its vessels and between them alike and with a "
        "fine grain. The patches are fixed in the tissue of an eye, and the grain is of the "
        "scan. It stands for the patches of haze that published deep pictures show, and says "
        "nothing of their cause. It is no vessel, and no label marks it. The picture before "
        "the removal (`raw/<slab>/`) has none."
    )


def of_the_shares(of_a_vessel: Sequence[str] = (), of_a_patch: Sequence[str] = ()) -> str:
    """What the README of a data set says of the small vessels of which each gives a share of
    its signal: of the presets of the run where that share is of the vessel, and of those
    where it is of the place alone."""
    names = [name for name in PRESETS if name in {*of_a_vessel, *of_a_patch}]
    which = []
    if of_a_vessel:
        which.append(
            f"From the top of the deep slab down, under {joined(of_a_vessel)}, every capillary "
            "of the two deeper beds, and every small venule of the deepest one, has a share of "
            "it that is its own and changes slowly along the vessel, so that some of them are "
            "bright and others beside them faint."
        )
    if of_a_patch:
        which.append(
            f"From the top of the deep slab down, under {joined(of_a_patch)}, every capillary of "
            "the two deeper beds, and every small venule of the deepest one, has a share of it "
            "that goes by its place alone, so that all of one patch of the tissue are brighter "
            "than all of the next."
        )
    return (
        f"Not every small vessel gives the whole of its signal (`uneven` of {joined(names)}). "
        f"{' '.join(which)} The share is fixed in the tissue of an eye, "
        "so every scan of an eye has the same one, and it says nothing of the blood in a "
        "vessel: it stands for what makes the fine vessels of real pictures differ in "
        "brightness, and which cause that has is not known. The labels go by what is left of "
        "the signal: a vessel that is too faint to stand above the noise is not in "
        "`visible_<slab>`. No file of this data set has the shares, and the network and the "
        "truth in depth know nothing of them."
    )


def of_the_sharpness(*names: str) -> str:
    """What the README of a data set says of a sharpness that changes within a scan, of the
    presets of the run that have one."""
    return (
        f"How sharply a scan of {joined(names)} shows its vessels changes with its rows and "
        "with the place (`sharpness`): at every A-scan a share of the flow is spread over "
        "the places about it, and where that share is large the fine vessels of all slabs "
        "are faint and wide. The labels go by what is left of a vessel, so `visible_<slab>` "
        "has fewer of them there. No file of this data set has the share."
    )


def of_the_grey(*names: str, near: tuple[str, ...] = ()) -> str:
    """What the README of a data set says of the grey that the removal of projections
    leaves in a slab, of the presets of the run whose slabs have one, and of those among
    them whose grey goes by what the slab shows of its own (``near``)."""
    return (
        "The grey that the removal of projections leaves in a slab (`removal_grey` of "
        f"{joined(names)}) lies where the scan shows a wide vessel above it, and fainter "
        "under a thinner one, under the vessels of the slab and between them alike, so that "
        "the gaps between them are not dark there. It is no vessel, and no label marks it: a "
        "vessel is in `visible_<slab>` by how far it is expected to stand above what lies "
        f"beside it, on a grey as elsewhere. {by_its_own(near)}Where the grey of one scan lies "
        "is in "
        "no file of this data set, and the picture before the removal (`raw/<slab>/`) has "
        "none."
    )


def of_the_feet(*names: str) -> str:
    """What the README of a data set says of the soft grey about the feet of the venules of a
    slab, of the presets of the run whose slabs have one."""
    return (
        "The soft grey of a slab without its projections about the feet of its venules "
        f"(`foot_grey` of {joined(names)}) lies where the venules that drain a bed rise from "
        "it, under its vessels and between them alike. It stands for the haze that published "
        "pictures show where deep capillaries gather, and says nothing of its cause. A "
        "venule that drains the intermediate bed alone has it as well where its end lies in "
        "the slab, though few capillaries gather there. It is no vessel, and no label marks "
        "it. The picture before the removal (`raw/<slab>/`) has none."
    )


def of_the_drift(*names: str) -> str:
    """What the README of a data set says of a drift beside what its rows list, of the presets
    of the run under which the eye of a scan drifts."""
    return (
        f"In a scan of {joined(names)} the eye drifts as well (`drift_um`): nearly every "
        "B-scan was taken a little beside its place, and none of the lists names that."
    )


def of_the_seams(*names: str, beside_a_drift: bool = False) -> str:
    """What the README of a data set says of the seams of its scans beside what its rows list,
    of the presets of the run whose scans have some, and after what it says of a drift."""
    return (
        f"Before some B-scans of a scan of {joined(names)} the eye makes a step of its own "
        "(`seam_rate`), a seam at which a vessel that runs across the rows jumps aside, and "
        f"none of the lists names that{' either' if beside_a_drift else ''}."
    )


# Where the README of a data set with volumes says that the displacements of a drift and of
# seams are had, which no list of a row names.
WHERE_IT_READ = (
    "How far every A-scan read from its place is in the label `displacement_um`, and its "
    "shift along either axis in `shift_px` of `shown/<id>.npz`."
)


def the_steps_as_read(
    name: str,
    step_um: float,
    fine_um: float,
    *others: tuple[str, float, float],
    seams: tuple[str, ...] = (),
) -> str:
    """What the README of a data set says of the steps that the A-scans of its presets with a
    drift read, which are displaced by whole fine pixels: of each preset by its name, the step
    of its plan and its fine pixel. ``seams`` are those of them whose eye makes steps of its
    own as well, which that number does not count."""
    of_each = [
        f"under `{name}`, whose fine pixel is {fine_um:g} um, "
        f"{math.hypot(step_um, fine_um / math.sqrt(6.0)):.2f} um in the root mean square of a "
        f"nominal scan{' between its seams' if name in seams else ''}"
        for name, step_um, fine_um in ((name, step_um, fine_um), *others)
    ]
    return (
        "An A-scan is displaced by whole fine pixels, a quarter of the distance between two "
        "A-scans each, so the steps of a drift that the A-scans of a scan read are longer "
        f"than those of its plan: {'; '.join(of_each)}. With a smaller "
        "`motion` the steps of the plan shrink in its ratio, and those that the A-scans read "
        "shrink by less."
    )


def a_copy(of: Path, tmp_path: Path) -> Path:
    """A copy of a data set that a test may change."""
    return Path(shutil.copytree(of, tmp_path / "copy"))


def arrays_of(path: Path) -> dict[str, np.ndarray]:
    """The arrays of a label file or of a volume file, by their names."""
    with np.load(path) as arrays:
        return {name: arrays[name] for name in arrays.files}


def scene_rows(out: Path) -> list[dict[str, Any]]:
    """The rows of the scenes of a data set, in the order of their names."""
    return [read_json(path) for path in sorted((out / "scenes").glob("*.json"))]


# ----------------------------------------------------------------------------
# the tree of a run, a second run, and several commands for one data set
# ----------------------------------------------------------------------------
def test_a_run_writes_the_tree_of_a_data_set(two_eyes: Path) -> None:
    ids = scan_ids([0, 1], 2)
    scenes = [f"e{eye:05d}_ffovea_p0" for eye in (0, 1)]
    expected = {
        *SHARED,
        *(f"scans/{scan}.json" for scan in ids),
        *(f"times/{scan}.json" for scan in ids),
        *(f"labels/{scan}.npz" for scan in ids),
        *(f"images/{slab}/{scan}.png" for slab in SLABS for scan in ids),
        # the device removes projections from the deep slab alone
        *(f"raw/deep/{scan}.png" for scan in ids),
        # in depth: the network, the truth, the cells and the row of every scene, and
        # what every scan could show
        *(f"networks/{scene}{end}" for scene in scenes for end in NETWORK_ENDS),
        *(f"{folder}/{scene}.npz" for folder in ("truth", "cells") for scene in scenes),
        *(f"scenes/{scene}.json" for scene in scenes),
        *(f"shown/{scan}.npz" for scan in ids),
    }

    found = files_of(two_eyes)

    assert set(found) == expected
    # equal stems in every folder, and pictures and labels of one size
    for place in found:
        if place.endswith(".png"):
            assert picture_of(two_eyes / place).shape == (100, 100), place
    for scan in ids:
        with np.load(two_eyes / "labels" / f"{scan}.npz") as arrays:
            assert len(arrays.files) == 50
            assert {arrays[name].shape for name in arrays.files} == {(100, 100)}, scan
    # four scans are too few for a folder of the harness, and the data set says so
    said = read_json(two_eyes / "dataset.json")
    assert said["harness"] == {}
    assert sorted(said["harness_folders_not_written"]) == [
        "angiovue_3mm__dvc",
        "angiovue_3mm__inner_retina",
        "angiovue_3mm__svc",
    ]
    assert "fewer than 9 scans" in said["harness_folders_not_written"]["angiovue_3mm__svc"]


def test_the_tables_are_the_rows_of_the_scans_and_hold_no_time(two_eyes: Path) -> None:
    scans = pd.read_parquet(two_eyes / "scans.parquet")
    rows = [read_json(path) for path in sorted((two_eyes / "scans").glob("*.json"))]

    assert list(scans["id"]) == [row["id"] for row in rows] == scan_ids([0, 1], 2)
    assert [column.name for column in dataset.TABLES["scans.parquet"][1]][:7] == [
        "id",
        "scene",
        "eye",
        "field",
        "preset",
        "scan",
        "seed",
    ]
    assert list(scans["scene"]) == [name.rsplit("_s", 1)[0] for name in scans["id"]]
    for row, (_, of_table) in zip(rows, scans.iterrows()):
        assert list(row) == [*scans.columns, "network"]
        for column in scans.columns:
            in_row, value = row[column], of_table[column]
            assert in_row == value or (in_row is None and math.isnan(value)), column
    # the seconds of a scan are in a file of their own: no column is a time, a date or a
    # path, and the same scans give the same rows
    for table in dataset.TABLES:
        for column in pq.read_schema(two_eyes / table).names:
            assert not re.search(r"second|time|date|path|directory", column), column
    assert set(read_json(two_eyes / "times" / f"{rows[0]['id']}.json")) == {
        "network",
        "scene",
        "truth",
        "acquisition",
        "labels",
        "shown",
        "files",
    }
    # the seed of a scan is a 64-bit word of the seed of the data set, the stream of
    # the scans, the eye, the field, the number of the preset and the scan
    for row in rows:
        words = [0, 7101, row["eye"], 0, 0, 0, 0, row["scan"]]
        word = np.random.SeedSequence(words).generate_state(1, np.uint64)[0]
        assert row["seed"] == str(int(word))


def test_a_second_run_writes_nothing(two_eyes: Path, networks: Path) -> None:
    def state() -> dict[str, tuple[int, bytes]]:
        return {
            path.relative_to(two_eyes).as_posix(): (
                path.stat().st_mtime_ns,
                path.read_bytes(),
            )
            for path in sorted(two_eyes.rglob("*"))
            if path.is_file()
        }

    before = state()

    written(two_eyes, [0, 1], networks, scans_per_scene=2)
    dataset.finish_dataset(two_eyes)

    assert state() == before


def test_two_commands_with_eyes_of_their_own_give_the_data_set_of_one(
    two_eyes: Path, networks: Path, tmp_path: Path
) -> None:
    """Two commands fill a fresh directory, each with one of the two eyes and without
    the closing step, the second eye first; the closing step is then run alone. Every
    file is the file of the one run, to the byte, but for the seconds of the scans."""
    out = tmp_path / "out"
    params = tmp_path / "small.yaml"
    params.write_text(yaml.safe_dump(SMALL, sort_keys=False), encoding="utf-8")
    asked = ["--presets", "angiovue_3mm", "--fields", "fovea", "--scans-per-scene", "2"]
    asked += ["--networks", str(networks), "--params", str(params)]
    runner = CliRunner()

    for eye in ("1", "0"):
        result = runner.invoke(dataset.main, [str(out), "--eyes", eye, *asked, "--no-finish"])
        assert result.exit_code == 0, result.output
        assert "not closed" in result.output
    # nothing that the scans share is there before the closing step, but run.json
    assert [name for name in SHARED if (out / name).exists()] == ["run.json"]
    closed = runner.invoke(dataset.main, [str(out), "--finish"])
    assert closed.exit_code == 0, closed.output

    one_run, in_pieces = files_of(two_eyes), files_of(out)
    assert set(in_pieces) == set(one_run)
    differing = sorted(place for place in one_run if in_pieces[place] != one_run[place])
    assert all(place.startswith("times/") for place in differing), differing
    assert differing, "the seconds of two runs are the same to the last digit"


def test_a_run_that_was_stopped_is_taken_up_again(
    two_eyes: Path, networks: Path, tmp_path: Path
) -> None:
    """A run is stopped before the row of its last scan is written. The closing step
    refuses the data set and leaves it without a README; the same command writes the
    scan that has no row, and no other, and ends with the data set of a whole run."""
    out = a_copy(two_eyes, tmp_path)
    last = scan_ids([1], 2)[-1]
    (out / "scans" / f"{last}.json").unlink()
    (out / "labels" / f"{last}.npz").unlink()
    before = {path: path.stat().st_mtime_ns for path in out.rglob("*") if path.is_file()}

    with pytest.raises(DatasetError, match=f"not finished: eye 1 lacks the scans '{last}'"):
        dataset.finish_dataset(out)
    assert not (out / "README.md").exists()
    with pytest.raises(DatasetError, match="not finished"):
        dataset.check_dictionary(out)

    written(out, [0, 1], networks, scans_per_scene=2)

    whole, taken_up = files_of(two_eyes), files_of(out)
    differing = sorted(place for place in whole if taken_up.get(place) != whole[place])
    assert set(taken_up) == set(whole) and differing == [f"times/{last}.json"]
    # the files of the scans that had their rows were not written a second time
    rewritten = {
        path.relative_to(out).as_posix()
        for path, time in before.items()
        if path.exists() and path.stat().st_mtime_ns != time
    }
    assert all(last in place or "/" not in place for place in rewritten), rewritten


def test_every_scan_is_rendered_with_every_setting_that_was_drawn(two_eyes: Path) -> None:
    """The acquisition takes every scan that the randomiser draws, with its motion, and
    the labels follow it: a data set holds every scan as it was drawn. Every setting
    of a row is the one that the randomiser drew for the seed of the scan. The entry
    of ``run.json`` and of ``dataset.json`` and the column of the rows that name the
    settings which were left out of a scan are parts of the format, and are empty; the
    README of such a data set does not say that it is none of the instrument."""
    scans = pd.read_parquet(two_eyes / "scans.parquet")
    settings = read_json(two_eyes / "run.json")["settings"]

    assert settings["settings_not_rendered"] == {}
    assert read_json(two_eyes / "dataset.json")["settings_not_rendered"] == {}
    assert list(scans["settings_not_rendered"]) == [""] * len(scans)
    for _, row in scans.iterrows():
        drawn = randomise.draw(SMALL_DEVICE, int(row["seed"]))
        assert drawn.motion > 0
        for field in dataclasses.fields(drawn):
            assert row[field.name] == getattr(drawn, field.name), field.name
    readme = sentences((two_eyes / "README.md").read_text(encoding="utf-8"))
    assert "not a data set of the instrument" not in readme and "no step yet" not in readme
    # the display of its preset takes nothing away from a picture, and the README has no
    # sentence on a display that does; its policies of whole vessels are named
    assert SMALL_DEVICE.display.row_offset_removal == 0
    assert SMALL_DEVICE.display.local_background == (0.0, 0.0)
    assert "takes something away" not in readme and "is therefore wider" not in readme
    assert "`policy_thin` and `policy_deep` keep or drop a vessel as a whole." in readme
    # and says in how many of its scans a displacement was cut, by their rows
    assert said_of_cut_displacements(scans) in readme
    described = {column.name: column for column in dataset.TABLES["scans.parquet"][1]}
    assert (
        "Empty where every setting was rendered" in described["settings_not_rendered"].meaning
    )
    assert not hasattr(dataset, "_settings_without_a_step")


def lined_columns(arrays: dict[str, np.ndarray]) -> set[int]:
    """The columns of the pictures of a scan that its labels mark as a bright or as a
    dark line from top to bottom, the rows of a blink left out, in which nothing is
    raised. A line of the first volume is a row, and a column that is a line in every
    row is a B-scan of the second volume."""
    in_a_band = arrays["blink"].astype(bool).all(axis=1)
    lined = (arrays["bright_lines"] > 0) | (arrays["dark_lines"] < 1)
    return set(np.flatnonzero(lined[~in_a_band].all(axis=0)).tolist())


def said_of_cut_displacements(scans: pd.DataFrame) -> str:
    """What the README of a data set says of how many of its scans have A-scans whose
    displacement was cut, by the column ``limited`` of its table."""
    cut = int((scans["limited"] > 0).sum())
    if not cut:
        return "no scan of this data set has an A-scan that was cut (`limited`)."
    return (
        f"{cut} of the {len(scans)} scans of this data set "
        f"{'has' if cut == 1 else 'have'} such A-scans."
    )


def test_a_data_set_holds_what_moved_in_its_scans(networks: Path, tmp_path: Path) -> None:
    """The acquisition takes a scan with its motion and its blinks, the record of its
    shot says what moved, and the labels follow it. Every scan is rendered as it was
    drawn, no row and no run.json names a setting that was not rendered, and the
    README does not say that this is no data set of the instrument.

    The row of a scan holds what the record of its shot holds of its motion: the
    events and the blinks of every volume, the strips, and the number of A-scans
    whose shift the reach of the scan cut. They are in the frame of the eye, also for
    an eye whose pictures are written flipped: its row is the record of its shot,
    and its picture the picture of that shot flipped left to right. The device of
    this run moves many times as much as its preset and every scan has a blink, so
    that the four scans hold everything that a record can. The labels of such a scan
    say where it moved: the maps of its record are among the arrays of its label
    file, flipped as its pictures are.

    A recipient finds a B-scan of a row in a picture by what the data dictionary
    says: a row of A-scans keeps its number, and in an eye that is written as a left
    eye a column lies where the formula of the dictionary puts it. That is held with
    the lines of the second volume, which are columns, and with the bands of the
    blinks, which are rows. And the README says what the count of the A-scans whose
    displacement was cut means, with the number of the scans that have such, and what
    the band of a blink is in the pictures of a device with two volumes, which the
    pictures of this run are held to."""
    restless = {
        "event_rate": 3.0,
        "strip_rate": [2.0, 2.0],
        "bright_share": 0.4,
        "dark_share": 0.4,
        "offset_um": 45.0,
    }
    params = {
        "presets": {"angiovue_3mm": {**PATTERN, "motion": restless}},
        "randomise": {"blinks_rate": 1.0},
    }

    out = written(tmp_path / "out", [0, 1], networks, scans_per_scene=2, params=params)

    dataset.check_dictionary(out)
    settings = read_json(out / "run.json")["settings"]
    assert settings["settings_not_rendered"] == {}
    assert read_json(out / "dataset.json")["settings_not_rendered"] == {}
    readme = sentences((out / "README.md").read_text(encoding="utf-8"))
    assert "not a data set of the instrument" not in readme and "no step yet" not in readme
    scans = pd.read_parquet(out / "scans.parquet")
    assert list(scans["settings_not_rendered"]) == [""] * 4
    assert list(scans["mirrored"]) == [True, True, False, False]

    device, _ = dataset._device("angiovue_3mm", params["presets"]["angiovue_3mm"])
    described = {column.name: column for column in dataset.TABLES["scans.parquet"][1]}
    # where the dictionary puts a column of A-scans in an eye that is written flipped
    flipped = re.search(
        r"a row of A-scans keeps its number, and column c of the A-scans lies at column "
        r"(pixels - 1 - c) where a picture has one pixel for an A-scan",
        described["events"].meaning,
    )
    assert flipped and device.export_pixels == device.a_scans
    kinds: set[str] = set()
    events, bands, strips = [0, 0], [0, 0], [0, 0]
    lines_of_the_second = {True: 0, False: 0}
    vessels_in_bands, held_in_bands = 0, [0.0, 0.0]
    furthest_um = 0.0
    for _, row in scans.iterrows():
        seed = int(row["seed"])
        # with the numbers of the params in the place of the randomiser's, and with
        # the number that the preset brings where the params give none
        drawn = randomise.draw(device, seed, params=params["randomise"])
        assert drawn.motion > 0 and drawn.blinks == 1
        for field in dataclasses.fields(drawn):
            assert row[field.name] == getattr(drawn, field.name), field.name
        made, _ = dataset.scene_of(int(row["eye"]), "fovea", device, networks=networks)
        shot = acquire.acquire(made, seed, drawn)
        record = shot.record
        as_written = json.loads(
            json.dumps(
                {
                    "events": [volume["events"] for volume in record["volumes"]],
                    "strips": record["strips"],
                    "blink_bands": [volume["blinks"] for volume in record["volumes"]],
                }
            )
        )
        for column, held in as_written.items():
            assert json.loads(row[column]) == held, (row["id"], column)
        assert row["limited"] == record["limited"], row["id"]
        for slab in SLABS:
            in_file = picture_of(out / "images" / slab / f"{row['id']}.png")
            of_shot = shot.images[slab][:, ::-1] if row["mirrored"] else shot.images[slab]
            assert np.array_equal(in_file, of_shot), (row["id"], slab)
        # the scan is another than the same scan at rest
        at_rest = acquire.acquire(
            made, seed, dataclasses.replace(drawn, motion=0.0, blinks=0), ["superficial"]
        )
        assert not np.array_equal(at_rest.images["superficial"], shot.images["superficial"])
        # and its labels say where it moved, in the frame in which it is written
        of_the_scan = {
            "blink": "blink",
            "displacement_um": "displacement_um",
            "bright_lines": "rise",
            "dark_lines": "line_gain",
        }
        with np.load(out / "labels" / f"{row['id']}.npz") as arrays:
            in_file = {name: arrays[name] for name in of_the_scan}
        for name, array in in_file.items():
            of_record = record[of_the_scan[name]]
            of_record = of_record[:, ::-1] if row["mirrored"] else of_record
            assert np.array_equal(array, of_record), (row["id"], name)
        assert in_file["blink"].any()
        furthest_um = max(furthest_um, float(in_file["displacement_um"].max()))
        # a B-scan of the row is found in the files as the data dictionary says: a
        # band of a blink in its rows, and a line of the second volume in its column,
        # which in an eye that is written flipped is the column of the formula
        rows_of_bands = {
            line
            for band in as_written["blink_bands"][0]
            for line in range(band["line"], min(band["line"] + band["lines"], 100))
        }
        taken = np.flatnonzero(in_file["blink"].astype(bool).all(axis=1))
        assert set(taken.tolist()) == rows_of_bands, row["id"]
        # the device of this run has two volumes and the blink is one of the first:
        # what the picture holds on the vessels of the band, two rows from its edges
        # and where nothing else acted, and what the scan at rest holds there
        on_vessel = np.zeros((100, 100), dtype=bool)
        inner_rows = sorted(rows_of_bands)[2:-2]
        on_vessel[inner_rows] = at_rest.clean["superficial"][inner_rows] > 0.5
        on_vessel &= (record["displacement_um"] == 0) & (record["line_gain"] == 1)
        on_vessel &= record["rise"] == 0
        vessels_in_bands += int(on_vessel.sum())
        for scan, of_shot in enumerate((shot, at_rest)):
            held_in_bands[scan] += float(of_shot.linear["superficial"][on_vessel].sum())
        columns = {
            line
            for event in as_written["events"][1]
            for line in range(event["line"], event["line"] + event["width"])
        }
        in_the_files = columns
        if row["mirrored"]:
            in_the_files = {
                eval(flipped.group(1), {"pixels": int(row["pixels"]), "c": c})
                for c in columns
            }
            assert in_the_files == {99 - c for c in columns}
        assert lined_columns(in_file) == in_the_files, row["id"]
        lines_of_the_second[bool(row["mirrored"])] += len(columns)
        for volume, of_volume in enumerate(as_written["events"]):
            events[volume] += len(of_volume)
            kinds |= {event["kind"] for event in of_volume}
            assert all(
                list(event)
                == ["line", "kind", "strength", "gain", "width", "step_um", "hold"]
                and len(event["step_um"]) == 2
                for event in of_volume
            )
            bands[volume] += len(as_written["blink_bands"][volume])
        for strip in as_written["strips"]:
            assert list(strip) == ["axis", "line", "step_um", "hold"]
            strips[strip["axis"]] += 1
    # events in both volumes with bright lines, dark lines and none; strips along rows
    # and along columns; a blink in the first volume of every scan; and A-scans whose
    # displacement the reach of the scan cut, in a row of an eye that is written
    # flipped as in one that is written as it is
    assert min(events) >= 4 and kinds == {"bright", "dark", "none"}
    assert min(strips) >= 2 and bands == [4, 0] and furthest_um > 40.0
    # lines of the second volume were found at their columns in eyes of either kind
    assert lines_of_the_second[True] >= 2 and lines_of_the_second[False] >= 2
    cut = scans["limited"] > 0
    assert cut[scans["mirrored"]].any() and cut[~scans["mirrored"]].any()
    assert "before an eye is mirrored" in described["events"].meaning
    assert "counted in every volume of the scan" in described["limited"].meaning
    # the README says what that count means, and how many scans of the data set have
    # A-scans that were cut
    of_pictures = sentences(
        section((out / "README.md").read_text(encoding="utf-8"), "What the pictures are")
    )
    for said in (
        "The displacement of an A-scan is cut to what the beam of its scan lets an A-scan "
        "be displaced by.",
        "`limited` counts the A-scans of a scan whose displacement was cut, in every "
        "volume of the scan: a B-scan that was cut counts with each of its A-scans",
        "Where a row has them, the steps of its `events` and `strips` are those that "
        "were drawn, and the label `displacement_um` holds how far every A-scan did "
        "read from its place.",
    ):
        assert said in of_pictures, said
    assert 2 <= int(cut.sum()) <= 4
    assert said_of_cut_displacements(scans) in of_pictures
    assert f"{int(cut.sum())} of the 4 scans of this data set have such A-scans." in (
        of_pictures
    )
    # and what a blink leaves in the pictures of a device with two volumes: on the
    # vessels of a band the pictures of this run hold half of what the scans at rest
    # hold, before the display
    assert (
        "A device with two volumes takes the mean of the two, so a mark of one volume "
        "lies at half weight over what the other volume read at the place: in its "
        "pictures the band of a blink is dimmer and not empty." in of_pictures
    )
    assert device.volumes == 2 and vessels_in_bands >= 100, vessels_in_bands
    assert 0.42 < held_in_bands[0] / held_in_bands[1] < 0.58, held_in_bands


# ----------------------------------------------------------------------------
# the folders of the evaluation harness
# ----------------------------------------------------------------------------
def test_a_folder_of_the_harness_is_what_the_harness_reads(harness_set: Path) -> None:
    run = read_json(harness_set / "run.json")
    folders = sorted(path.name for path in (harness_set / "harness").iterdir())
    assert folders == [f"angiovue_3mm__{slab}" for slab in ("dvc", "inner_retina", "svc")]
    pictures_of = {"svc": "superficial", "inner_retina": "all", "dvc": "deep"}

    for folder in folders:
        directory = harness_set / "harness" / folder
        slab = folder.split("__")[1]
        meta = read_json(directory / "meta.json")
        assert list(meta) == HARNESS_KEYS
        assert meta["layout"] == "octa-simset-1"
        assert meta["name"] == f"vevocta_{run['digest'][:8]}_angiovue_3mm_{slab}"
        assert meta["pixel_size_um"] == 10.0
        assert meta["device"] == "optovue_rtvue_xr" and meta["device"] in HARNESS_DEVICES
        assert meta["slab"] == slab and slab in HARNESS_SLABS
        # the preset of these folders carries a notice, which goes with every folder
        assert (
            meta["notice"]
            == presets.NOTICE
            == read_json(harness_set / "dataset.json")["notice"]
        )
        # only the label folders of the tests that the folder is for
        label_folders = sorted(path.name for path in (directory / "labels").iterdir())
        assert label_folders == LABEL_FOLDERS[slab] == sorted(meta["labels"])
        assert sorted(path.name for path in directory.iterdir()) == [
            "images",
            "labels",
            "meta.json",
        ]
        # the same stems in every folder; pictures and labels of one size; 0 and 255
        stems = sorted(path.stem for path in (directory / "images").glob("*.png"))
        assert len(stems) == 10
        for stem in stems:
            picture = picture_of(directory / "images" / f"{stem}.png")
            assert picture.shape == (100, 100) and min(picture.shape) >= HARNESS_LEAST_SIDE
            original = harness_set / "images" / pictures_of[slab] / f"{stem}.png"
            assert (
                directory / "images" / f"{stem}.png"
            ).read_bytes() == original.read_bytes()
        for label in label_folders:
            marked = sorted(
                path.stem for path in (directory / "labels" / label).glob("*.png")
            )
            assert marked == stems, (folder, label)
            for stem in stems:
                of_label = picture_of(directory / "labels" / label / f"{stem}.png")
                assert of_label.shape == (100, 100) and set(np.unique(of_label)) <= {0, 255}
        # one sentence and more for every label folder, with the tag of its rule
        for label, said in meta["labels"].items():
            tag = "read on plex_3mm_export" if label == "all" else "start"
            assert f"with the tag `{tag}`" in said and "its record: {" in said, label

        # the cut of the harness: the last tenth of the sorted names, one at the least
        kept_back = max(1, len(stems) // 10)
        eye_of = [int(stem[1:6]) for stem in stems]
        assert not set(eye_of[:-kept_back]) & set(eye_of[-kept_back:]), folder
        assert set(eye_of[:-kept_back]) == {0, 1, 2} and set(eye_of[-kept_back:]) == {3}

    said = read_json(harness_set / "dataset.json")["harness"]
    assert sorted(said) == folders
    for folder in folders:
        assert said[folder]["training_eyes"] == [0, 1, 2]
        assert said[folder]["validation_eyes"] == [3]
        assert said[folder]["training_scans"] == 9 and said[folder]["validation_scans"] == 1
        assert said[folder]["left_out"] == scan_ids([3], 3)[1:]


def test_the_labels_of_a_folder_are_the_labels_of_its_policies(harness_set: Path) -> None:
    """A label of the harness is the label of its policy in the label file of the scan:
    vessel where the policy marks a pixel. The folders hold a zone and a deep label:
    the synthetic network has an avascular zone, and the little eyes a deep mesh."""
    policy_of = {
        ("svc", "all"): "policy_all",
        ("svc", "thick"): "policy_thick",
        ("svc", "thin"): "policy_thin",
        ("inner_retina", "large"): "policy_large",
        ("dvc", "thin"): "policy_deep",
    }
    marked: dict[str, int] = {}
    for (slab, label), policy in policy_of.items():
        directory = harness_set / "harness" / f"angiovue_3mm__{slab}" / "labels" / label
        for path in sorted(directory.glob("*.png")):
            with np.load(harness_set / "labels" / f"{path.stem}.npz") as arrays:
                assert np.array_equal(picture_of(path) > 127, arrays[policy] > 0), path
            marked[policy] = marked.get(policy, 0) + int((picture_of(path) > 127).sum())

    assert all(marked[policy] > 100 for policy in policy_of.values()), marked
    with np.load(harness_set / "labels" / f"{scan_ids([0], 1)[0]}.npz") as arrays:
        assert arrays["zone_outline"].sum() > 1000 and arrays["zone_superficial"].sum() > 1000
    with np.load(harness_set / "labels" / f"{scan_ids([1], 1)[0]}.npz") as arrays:
        assert arrays["policy_deep"].sum() > 100


@pytest.mark.parametrize(
    "eyes, scans, validation_eyes, written_of_them, training, left_out",
    [
        # 25 eyes with 2 scans: the cut of the harness falls into the 23rd eye
        (25, 2, 3, 4, 44, 2),
        (7, 3, 1, 2, 18, 1),
        (10, 1, 1, 1, 9, 0),
        (100, 1, 10, 10, 90, 0),
        (4, 3, 1, 1, 9, 2),
        # 14 eyes with 5 scans: the one validation eye has five scans, and of the 65
        # scans of the others no more than 54 are taken, nine for every one of them
        # and nine more. With all 65 a tenth of the names would be seven, and the cut
        # of the harness would fall into the thirteenth eye
        (14, 5, 1, 5, 54, 11),
        (13, 4, 1, 4, 45, 3),
    ],
)
def test_no_eye_has_pictures_on_both_sides_of_the_cut_of_the_harness(
    eyes: int,
    scans: int,
    validation_eyes: int,
    written_of_them: int,
    training: int,
    left_out: int,
) -> None:
    ids_by_eye = {5 * eye: scan_ids([5 * eye], scans) for eye in range(eyes)}
    every = sorted(name for names in ids_by_eye.values() for name in names)
    # as the harness cuts the names of all scans, an eye with several scans lies on both
    # sides: the 23rd of 25 eyes with 2 scans, the last of 7 eyes with 3, the 13th of 14
    # eyes with 5
    kept_back = max(1, len(every) // 10)
    on_both = {name[:6] for name in every[:-kept_back]} & {
        name[:6] for name in every[-kept_back:]
    }
    assert len(on_both) == (1 if scans > 1 else 0)

    split = dataset._harness_split(ids_by_eye)

    assert split is not None
    in_folder = sorted([*split["training"], *split["validation"]])
    kept_back = max(1, len(in_folder) // 10)
    assert in_folder[:-kept_back] == split["training"]
    assert in_folder[-kept_back:] == split["validation"]
    of_training = {name[:6] for name in split["training"]}
    of_validation = {name[:6] for name in split["validation"]}
    assert not of_training & of_validation
    assert len(split["validation"]) == written_of_them and len(split["training"]) == training
    assert len(split["left_out"]) == left_out
    assert sorted([*in_folder, *split["left_out"]]) == every
    # the validation eyes are the last tenth of the eyes, rounded, one at the least
    assert set(split["validation_eyes"]) <= {
        5 * eye for eye in range(eyes - validation_eyes, eyes)
    }
    # and the training eyes are the others that have a picture in the folder: all of
    # them, unless the scans that are taken end before the last of them
    others = [5 * eye for eye in range(eyes - validation_eyes)]
    assert split["training_eyes"] == sorted({int(name[1:6]) for name in split["training"]})
    assert split["training_eyes"] == others[: len(split["training_eyes"])]
    assert (split["training_eyes"] == others) == (training > scans * (len(others) - 1))


def test_a_folder_of_the_harness_is_written_from_96_pixels_a_side(
    ten_trees: Path, tmp_path: Path
) -> None:
    """The harness cuts tiles of 96 pixels: a data set whose pictures have fewer pixels
    a side has no folder of the harness and says why, and one with 96 has. The size of
    a pixel that a folder states is that of the exported picture, the field over its
    pixels, also where the preset has another number of A-scans. And the folder of a
    preset that carries no notice says so, as its data set does."""
    assert dataset._HARNESS_LEAST_PX == HARNESS_LEAST_SIDE == 96
    made = {}
    for pixels in (95, 96):
        params = {"presets": {"plex_3mm": {**PATTERN, "export_pixels": pixels}}}
        made[pixels] = written(
            tmp_path / f"of_{pixels}",
            range(10),
            ten_trees,
            presets=["plex_3mm"],
            slabs=["superficial"],
            amount=0.0,
            params=params,
        )
    small, large = made[95], made[96]

    assert not (small / "harness").exists()
    said = read_json(small / "dataset.json")
    assert said["harness"] == {}
    assert said["harness_folders_not_written"]["plex_3mm__svc"] == (
        "its pictures have 95 pixels a side, and the harness takes pictures of 96 pixels "
        "a side or more"
    )
    assert "`plex_3mm__svc` is not written: its pictures have 95 pixels a side" in sentences(
        (small / "README.md").read_text(encoding="utf-8")
    )
    assert picture_of(
        small / "images" / "superficial" / "e00000_ffovea_p4_s000.png"
    ).shape == (
        95,
        95,
    )
    assert list(read_json(large / "dataset.json")["harness"]) == ["plex_3mm__svc"]
    folder = large / "harness" / "plex_3mm__svc"
    meta = read_json(folder / "meta.json")
    assert list(meta) == HARNESS_KEYS
    assert meta["pixel_size_um"] == 1000.0 / 96 and meta["device"] == "zeiss_plex_elite"
    assert meta["notice"] is None and read_json(large / "dataset.json")["notice"] is None
    stems = sorted(path.stem for path in (folder / "images").glob("*.png"))
    assert stems == scan_ids(range(10), 1, number=4)
    assert picture_of(folder / "images" / f"{stems[0]}.png").shape == (96, 96)
    rows = pd.read_parquet(large / "scans.parquet")
    assert set(rows["pixel_um"]) == {1000.0 / 96} and set(rows["pixels"]) == {96}
    # one preset whose display subtracts, and one policy that keeps whole vessels and
    # draws lines: the README says of each what it says of several
    of_labels = sentences(
        section((large / "README.md").read_text(encoding="utf-8"), "The labels")
    )
    assert "The display of `plex_3mm` takes something away from a picture" in of_labels
    assert "In the pictures of this preset `visible_<slab>` is therefore wider" in of_labels
    assert (
        "`policy_thin` keeps or drops a vessel as a whole. A vessel that is kept" in of_labels
    )


def test_a_data_set_with_too_few_scans_has_no_folder_of_the_harness() -> None:
    # fewer than nine scans of the eyes that are not kept back
    assert dataset._harness_split({eye: scan_ids([eye], 2) for eye in range(5)}) is None
    assert dataset._harness_split({0: scan_ids([0], 20)}) is None
    assert dataset._harness_split({eye: scan_ids([eye], 9) for eye in range(2)}) is not None


def test_a_scan_that_a_folder_of_the_harness_no_longer_holds_is_taken_out_of_it(
    harness_set: Path, tmp_path: Path
) -> None:
    """A data set that got more eyes is closed again, and the split of a harness
    folder can then leave out a scan that the folder held before (the scans of the
    thirteenth of fourteen eyes with three scans each). The closing step takes the
    picture and the labels of such a scan out of the folder, and leaves the data set
    as one closing step writes it."""
    out = a_copy(harness_set, tmp_path)
    split = read_json(out / "dataset.json")["harness"]["angiovue_3mm__svc"]
    assert split["left_out"] == ["e00003_ffovea_p0_s001", "e00003_ffovea_p0_s002"]
    folder = out / "harness" / "angiovue_3mm__svc"
    of_the_folder = sorted(path.stem for path in (folder / "images").iterdir())
    held = folder / "images" / f"{of_the_folder[0]}.png"
    # what an earlier closing step with another split would have left
    left_behind = [
        folder / where / f"{split['left_out'][0]}.png"
        for where in ("images", *(f"labels/{label}" for label in LABEL_FOLDERS["svc"]))
    ]
    for path in left_behind:
        shutil.copyfile(held, path)
    with pytest.raises(DatasetError, match="scans that their folder of the harness does not"):
        dataset.check_dictionary(out)

    dataset.finish_dataset(out)

    assert not any(path.exists() for path in left_behind)
    assert files_of(out) == files_of(harness_set)
    dataset.check_dictionary(out)


def test_the_names_of_the_scans_sort_by_eye(networks: Path, tmp_path: Path) -> None:
    """A data set that is begun with the eyes 5, 50 and 100000 gives an eye six digits
    in its names, so that they sort by eye. A later command whose eyes need more digits
    than the data set has is refused."""
    given = tmp_path / "networks"
    given.mkdir()
    for eye in (5, 50, 100000):
        saved(given, f"e{eye}_ffovea", forked_tree())
    job = begun(tmp_path / "out", [5, 50, 100000], given, scans_per_scene=2)
    settings = read_json(tmp_path / "out" / "run.json")["settings"]
    assert settings["eye_digits"] == 6 == job.run.digits

    names = {eye: dataset._expected_ids(settings, eye) for eye in (100000, 5, 50)}

    every = sorted(name for of_eye in names.values() for name in of_eye)
    assert every == [*names[5], *names[50], *names[100000]]
    assert names[5][0] == "e000005_ffovea_p0_s000"
    with pytest.raises(ValueError, match="has 7 digits.*eye_digits"):
        written(tmp_path / "out", [1000000], networks, scans_per_scene=2)
    # a data set of small eyes has five digits, and takes no eye of six
    small = tmp_path / "small"
    begun(small, [5], given)
    assert read_json(small / "run.json")["settings"]["eye_digits"] == 5
    with pytest.raises(ValueError, match="has 6 digits"):
        written(small, [100000], networks)
    assert sorted(path.name for path in small.iterdir()) == ["run.json"]


# ----------------------------------------------------------------------------
# no real picture, no Vivarium
# ----------------------------------------------------------------------------
def test_a_data_set_is_made_without_a_real_picture_and_without_vivarium(
    networks: Path, tmp_path: Path
) -> None:
    """A process whose data directory is empty and whose home holds nothing makes a
    data set and closes it: no real picture is read. It has loaded the instrument, the
    exchange format and the growth engine, whose rules of a data set it takes, and
    neither Vivarium nor the validation package, which reads the real data."""
    empty, home, out = tmp_path / "data", tmp_path / "home", tmp_path / "out"
    empty.mkdir()
    home.mkdir()
    script = "\n".join(
        [
            "import sys",
            "from vivarium_eye_vessels.octa import dataset",
            f"small = {SMALL!r}",
            f"dataset.write_dataset({str(out)!r}, [3], ['angiovue_3mm'], ['fovea'],",
            f"    amount=0.0, networks={str(networks)!r}, params=small)",
            f"dataset.check_dictionary({str(out)!r})",
            "print('\\n'.join(sorted(name for name in sys.modules if 'vivarium' in name)))",
        ]
    )
    environment = {**os.environ, "VEV_DATA_DIR": str(empty), "HOME": str(home)}

    made = subprocess.run(
        [sys.executable, "-c", script],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
    )

    loaded = [name for name in made.stdout.split() if name.startswith("vivarium")]
    assert "vivarium_eye_vessels.octa.dataset" in loaded
    assert not [name for name in loaded if name.split(".")[0] == "vivarium"]
    assert not [name for name in loaded if name.startswith("vivarium_eye_vessels.vnv")]
    assert (out / "README.md").is_file()
    assert list(empty.iterdir()) == [] and list(home.iterdir()) == []


# The modules of the capillary beds other than the exchange format, by their names in
# the package of the retina, and the modules that make the eye of a seed, its node table
# and a dataset of eyes.
MODULES_OF_THE_BEDS = (
    "doors",
    "tissue",
    "layers",
    "hemo",
    "bed_params",
    "beds",
    "side_trees",
    "crowns",
    "drains",
    "downhill",
    "lines",
    "wiring",
    "fields",
    "nerve_fibre",
    "places",
    "capillaries",
)
MODULES_OF_THE_EYE = ("plexus", "geometry", "network", "dataset")


def test_importing_the_module_of_the_data_sets_loads_no_module_of_the_beds() -> None:
    """A process that imports the module of the data sets, and does nothing else, has
    loaded none of the sixteen modules of the capillary beds other than the exchange
    format: a run loads the modules that build a field by their names, where it grows an
    eye or asks the door of the parameters of a field, and a run that is given its
    networks never does. The sixteen names are written out here, and with the exchange
    format they are the modules that the package of the retina has beside the four that
    make an eye and a dataset of eyes: a module of the beds that is added is to be named
    here, and is then held as the others are."""
    package, format_alone = interchange.__name__.rsplit(".", 1)
    assert package == "vivarium_eye_vessels.retina" and format_alone == "interchange"
    of_the_retina = {path.stem for path in Path(interchange.__file__).parent.glob("*.py")}
    assert len(set(MODULES_OF_THE_BEDS)) == len(MODULES_OF_THE_BEDS) == 16
    assert of_the_retina - {"__init__"} == {
        *MODULES_OF_THE_BEDS,
        format_alone,
        *MODULES_OF_THE_EYE,
    }
    script = "\n".join(
        [
            "import sys",
            "import vivarium_eye_vessels.octa.dataset",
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

    assert "vivarium_eye_vessels.octa.dataset" in loaded
    assert interchange.__name__ in loaded
    of_the_beds = {f"{package}.{module}" for module in MODULES_OF_THE_BEDS}
    assert sorted(of_the_beds & set(loaded)) == []
    # of the retina it has loaded the exchange format and what makes an eye, and no more
    in_the_retina = {name for name in loaded if name.startswith(f"{package}.")}
    assert in_the_retina <= {
        interchange.__name__,
        *(f"{package}.{module}" for module in MODULES_OF_THE_EYE),
    }


# ----------------------------------------------------------------------------
# the data dictionary against the files, and the README as it is written
# ----------------------------------------------------------------------------
def test_a_fresh_data_set_fits_its_data_dictionary(
    two_eyes: Path, harness_set: Path, every_preset: Path, off_the_fovea: Path
) -> None:
    for out in (two_eyes, harness_set, every_preset, off_the_fovea):
        assert dataset.check_dictionary(out) is None


def test_a_data_set_with_everything_has_every_file_of_the_dictionary(
    harness_set: Path, networks: Path
) -> None:
    """The data set with the labels on the fine grid, the labels as pictures, the
    truth in depth and the folders of the harness has a file for every pattern of the
    data dictionary, and every one of its files is one of a pattern."""
    patterns = [
        *dataset.TABLES,
        *dataset.PICTURES,
        *dataset.other_files(fine_labels=True, truth=True, harness=True),
    ]
    as_expressions = {
        pattern: re.compile(re.sub(r"<\w+>", "[^/]+", re.escape(pattern)))
        for pattern in patterns
    }
    found = files_of(harness_set)

    for pattern, expression in as_expressions.items():
        assert any(expression.fullmatch(place) for place in found), pattern
    for place in found:
        assert any(
            expression.fullmatch(place) for expression in as_expressions.values()
        ), place
    # without them a data set is described by fewer patterns, and one of networks of
    # before the exchange format by none of the truth in depth
    assert set(dataset.other_files()) < set(dataset.other_files(True, True, True))
    assert "harness/<folder>/meta.json" not in dataset.other_files(harness=False)
    in_depth = set(dataset.other_files()) - set(dataset.other_files(truth=False))
    assert in_depth == {
        *(f"networks/<prefix>{end}" for end in NETWORK_ENDS),
        "truth/<prefix>.npz",
        "cells/<prefix>.npz",
        "shown/<id>.npz",
        "scenes/<prefix>.json",
        "volumes.json",
    }

    # the labels on the fine grid: four times the A-scans a side, under a name of their own
    scan = scan_ids([1], 1)[0]
    with np.load(harness_set / "labels_fine" / f"{scan}.npz") as fine:
        with np.load(harness_set / "labels" / f"{scan}.npz") as coarse:
            assert len(fine.files) == 22 and {fine[name].shape for name in fine.files} == {
                (400, 400)
            }
            assert {name.removesuffix("_fine") for name in fine.files} < set(coarse.files)
            blocks = fine["lumen_superficial_fine"].reshape(100, 4, 100, 4).mean(axis=(1, 3))
            assert np.allclose(blocks, coarse["lumen_superficial"], atol=1e-6)
    # the labels as pictures: 0 and 255 for a truth value, the code for a code
    with np.load(harness_set / "labels" / f"{scan}.npz") as arrays:
        as_picture = picture_of(harness_set / "labels_png" / "visible_all" / f"{scan}.png")
        assert np.array_equal(as_picture, 255 * arrays["visible_all"])
        kinds = picture_of(harness_set / "labels_png" / "centreline_kind" / f"{scan}.png")
        assert np.array_equal(kinds, arrays["centreline_kind"]) and set(np.unique(kinds)) == {
            0,
            1,
            2,
            3,
        }
        pictured = sorted(path.name for path in (harness_set / "labels_png").iterdir())
        assert pictured == sorted(
            name for name in arrays.files if arrays[name].dtype == np.uint8
        )
    # the networks of the scenes, as they were given
    for eye in range(4):
        for ending in ("_nodes.parquet", "_segments.parquet", "_layers.npz", ".json"):
            kept = harness_set / "networks" / f"e{eye:05d}_ffovea_p0{ending}"
            assert kept.read_bytes() == (networks / f"e{eye:05d}_ffovea{ending}").read_bytes()


def test_the_codes_and_units_of_the_dictionary_are_those_of_the_files(
    harness_set: Path,
) -> None:
    """What the data dictionary says of the values of a file is read from its sentences
    and held against the files: the bytes of a truth value in a label file, the grey
    levels of a label as a picture and in a folder of the harness, the codes of a kind,
    the shares and the gains, which lie between 0 and 1, the reflectance in decades,
    and the lengths in um."""
    dictionary = (harness_set / "DATA_DICTIONARY.md").read_text(encoding="utf-8")
    text = sentences(dictionary)
    rows = {
        cells[0].strip("`"): cells[1:]
        for cells in (
            [cell.strip() for cell in line.strip("|").split(" | ")]
            for line in dictionary.splitlines()
            if line.startswith("| `")
        )
    }
    scan = scan_ids([1], 1)[0]

    in_label_file = re.search(r"held as bytes: (\d) False, (\d) True", text)
    as_picture = re.search(r"label of truth values: (\d+) False, (\d+) True", text)
    in_harness = re.search(r"as the harness reads it: (\d+) background, (\d+) vessel", text)
    assert in_label_file and as_picture and in_harness
    assert [int(code) for code in in_label_file.groups()] == [0, 1]
    assert [int(code) for code in as_picture.groups()] == [0, 255]
    assert [int(code) for code in in_harness.groups()] == [0, 255]
    with np.load(harness_set / "labels" / f"{scan}.npz") as arrays:
        described = [name for name in rows if name in arrays.files]
        assert sorted(described) == sorted(arrays.files)
        for name in arrays.files:
            kind, unit = rows[name][0], rows[name][1]
            assert arrays[name].dtype.name == kind, name
            values = arrays[name]
            if unit == "True or False":
                assert set(np.unique(values)) <= {0, 1}, name
            elif unit.startswith(("share", "0 to 1", "a gain")):
                assert values.min() >= 0.0 and values.max() <= 1.0, name
            elif unit.startswith("1 artery"):
                codes = {int(code) for code in re.findall(r"\b(\d) \w", unit)}
                assert codes == {0, 1, 2, 3} and set(np.unique(values)) <= codes, name
            elif unit.startswith("decades"):
                assert (
                    name == "reflectance_log10" and -2.0 < values.min() <= values.max() < 0.5
                )
            else:
                assert unit == "um" and values.min() >= 0.0, name
        of_the_scan = ("bright_lines", "dark_lines", "displacement_um", "doubling_um")
        assert [rows[name][1][:6] for name in of_the_scan] == ["0 to 1", "a gain", "um", "um"]
        widest = float(arrays["calibre"].max())
    # the calibre of a pixel is a lumen diameter in um: of the vein, or of the artery
    # where the field of the scan does not hold the vein
    assert widest == pytest.approx(52.0, abs=1e-4) or widest == pytest.approx(44.0, abs=1e-4)
    # the columns of the tables, with their types
    types_of = {"text": pa.string(), "JSON text": pa.string(), "whole number": pa.int64()}
    types_of.update({"number": pa.float64(), "true or false": pa.bool_()})
    for table in ("scans.parquet", "eyes.parquet"):
        schema = pq.read_schema(harness_set / table)
        for name, of_column in zip(schema.names, schema.types):
            pattern = re.sub(r"_(superficial|deep|all)$", "_<slab>", name)
            pattern = re.sub(r"^(anat|trait)_.*", r"\1_<name>", pattern)
            assert of_column == types_of[rows[pattern][0]], name
    scans = pd.read_parquet(harness_set / "scans.parquet")
    assert rows["pixel_um"][1] == "um" and rows["field_mm"][1] == "mm"
    assert np.allclose(scans["pixel_um"], 1000.0 * scans["field_mm"] / scans["pixels"])
    for column in ("events", "strips", "blink_bands", "notes"):
        assert rows[column][0] == "JSON text" and isinstance(
            json.loads(scans[column][0]), list
        )


def changed_row(out: Path) -> str:
    path = out / "scans" / f"{scan_ids([0], 1)[0]}.json"
    path.write_text(json.dumps({**read_json(path), "extra": 1}), encoding="utf-8")
    return "has the columns \\['extra'\\], which the dictionary does not describe"


def changed_label_file(out: Path) -> str:
    path = out / "labels" / f"{scan_ids([1], 2)[1]}.npz"
    with np.load(path) as arrays:
        held = {name: arrays[name] for name in arrays.files}
    np.savez_compressed(path, **held, extra=np.zeros((100, 100), dtype=np.uint8))
    return "has the arrays \\['extra'\\], which the data dictionary does not describe"


def label_of_another_type(out: Path) -> str:
    path = out / "labels" / f"{scan_ids([1], 2)[1]}.npz"
    with np.load(path) as arrays:
        held = {name: arrays[name] for name in arrays.files}
    held["calibre"] = held["calibre"].astype(np.float64)
    np.savez_compressed(path, **held)
    return "holds 'calibre' in another type or size"


def file_of_no_scan(out: Path) -> str:
    one = out / "images" / "superficial" / f"{scan_ids([0], 1)[0]}.png"
    shutil.copy(one, one.with_name("e00009_ffovea_p0_s000.png"))
    return "'images/superficial/e00009_ffovea_p0_s000.png' are of no scan that has its row"


def file_without_a_description(out: Path) -> str:
    (out / "labels" / "summary.json").write_text("{}", encoding="utf-8")
    return "does not describe the files 'labels/summary.json'"


def missing_picture(out: Path) -> str:
    (out / "raw" / "deep" / f"{scan_ids([0], 1)[0]}.png").unlink()
    return "'raw/deep/e00000_ffovea_p0_s000.png' are not there"


def picture_of_another_size(out: Path) -> str:
    path = out / "images" / "all" / f"{scan_ids([0], 1)[0]}.png"
    Image.fromarray(np.zeros((50, 50), dtype=np.uint8)).save(path)
    return "is a picture of mode L with 50 x 50 pixels"


def table_with_a_column_more(out: Path) -> str:
    table = pq.read_table(out / "scans.parquet")
    pq.write_table(
        table.append_column("extra", pa.array([1] * len(table))), out / "scans.parquet"
    )
    return "scans.parquet has the columns"


@pytest.mark.parametrize(
    "change",
    [
        changed_row,
        changed_label_file,
        label_of_another_type,
        file_of_no_scan,
        file_without_a_description,
        missing_picture,
        picture_of_another_size,
    ],
)
def test_a_data_set_that_its_dictionary_does_not_describe_is_refused(
    two_eyes: Path, tmp_path: Path, change: Any
) -> None:
    """A column that is added to a row, an array that is added to a label file, a file
    that is added to a folder, and the reverse: the check names what does not fit, and
    the closing step leaves the data set without a README."""
    out = a_copy(two_eyes, tmp_path)
    dataset.check_dictionary(out)

    said = change(out)

    with pytest.raises(DatasetError, match=said):
        dataset.check_dictionary(out)
    with pytest.raises(DatasetError, match=said):
        dataset.finish_dataset(out)
    assert not (out / "README.md").exists()


def test_a_table_that_was_changed_is_refused_and_written_again(
    two_eyes: Path, tmp_path: Path
) -> None:
    out = a_copy(two_eyes, tmp_path)

    said = table_with_a_column_more(out)

    with pytest.raises(DatasetError, match=said):
        dataset.check_dictionary(out)
    # the closing step writes the tables from the rows, as they are to be
    dataset.finish_dataset(out)
    assert files_of(out) == files_of(two_eyes)


def test_a_file_of_something_else_is_named_in_a_note(
    two_eyes: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A file that something else put under the directory is not held against the data
    dictionary, whatever it is: a note beside the data set, a file that a file manager
    left in a folder. The closing step names it and writes the README."""
    out = a_copy(two_eyes, tmp_path)
    (out / "notes.txt").write_text("to do", encoding="utf-8")
    (out / "images" / "superficial" / ".DS_Store").write_bytes(b"\x00")

    dataset.check_dictionary(out)
    (out / "README.md").unlink()
    dataset.finish_dataset(out)

    assert (out / "README.md").read_bytes() == (two_eyes / "README.md").read_bytes()
    note = capsys.readouterr().err
    assert "also holds 'images/superficial/.DS_Store', 'notes.txt'" in note
    assert "no files of a data set" in note


def test_the_readme_names_the_versions_and_no_place_of_the_machine(
    two_eyes: Path, networks: Path
) -> None:
    readme = (two_eyes / "README.md").read_text(encoding="utf-8")
    recorded = provenance.package_version()
    public = recorded.split("+")[0]
    said = read_json(two_eyes / "dataset.json")
    run = read_json(two_eyes / "run.json")

    assert f"format version {dataset.FORMAT_VERSION} of the data set" in sentences(readme)
    assert said["format_version"] == run["settings"]["format_version"] == 1
    assert said["package"]["version"] == run["settings"]["package"]["version"] == public
    if recorded != provenance.NO_VERSION:
        assert f"version `{public}`" in readme
        if not provenance.runs_as_installed():
            assert "may be newer than that version" in sentences(readme)
            assert "may be newer than that version" in said["package"]["note"]
    # the command, with words in the place of the paths
    command = (
        "octa_dataset OUTPUT_DIRECTORY --eyes 0-1 --presets angiovue_3mm --fields fovea "
        "--scans-per-scene 2 --networks NETWORKS_DIRECTORY --params PARAMS_FILE"
    )
    assert f"    {command}\n" in readme and said["command"] == command
    assert said["params"] == SMALL
    # no path of the machine, no address of a repository, no commit, in no document
    for name in (*SHARED[:5], f"scans/{scan_ids([0], 1)[0]}.json"):
        text = (two_eyes / name).read_text(encoding="utf-8")
        source = Path(dataset.__file__).resolve().parents[2]
        for place in (two_eyes, two_eyes.parent.parent, networks, source, Path.cwd()):
            assert str(place) not in text, (name, place)
        assert not re.search(r"https?://|github|gitlab|\.git\b", text), name
        if "+" in recorded:
            assert recorded.split("+")[1] not in text, name


def test_the_lines_of_code_of_the_readme_run(
    harness_set: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The lines of code of the README are run as they are written, in the directory of
    the data set. The place that its formula gives a pixel is then held against the
    network: the pixels that the label of the arteries marks lie on the artery of the
    little eye, in an eye that is written as it is and in one that is written as a
    left eye."""
    readme = (harness_set / "README.md").read_text(encoding="utf-8")
    of_section = section(readme, "Reading the data").splitlines()
    code = [line[4:] for line in of_section if line.startswith("    ")]
    first = code.index("row, column = 0, 0")
    reading, formula = code[:first], code[first:]
    assert len(reading) == 9 and len(formula) == 5
    # the formula gives the place where a pixel belongs, and the README says where it is
    # said how far beside it a displaced A-scan read
    assert (
        "shows what lies beside that place, as far from it as `displacement_um` of the label "
        "file says there." in sentences("\n".join(of_section))
    )
    monkeypatch.chdir(harness_set)

    names: dict[str, Any] = {}
    exec("\n".join(code), names)

    scans = names["scans"]
    assert names["scan"]["id"] == scan_ids([0], 1)[0] and bool(names["scan"]["mirrored"])
    assert (
        names["picture"].shape == names["lumen"].shape == names["visible"].shape == (100, 100)
    )
    assert names["picture"].dtype == np.uint8 and names["visible"].dtype == bool
    # the centre of the first pixel of a left eye lies at the edge of the largest x
    scan = names["scan"]
    assert names["x_mm"] == pytest.approx(scan["centre_x_mm"] + 0.5 - 0.005)
    assert names["y_mm"] == pytest.approx(scan["centre_y_mm"] + 0.5 - 0.005)

    # the artery of the little eye: through (0, 0.21) at 8 degrees, with a lumen of 44 um
    direction = np.deg2rad(8.0)
    for eye, mirrored in ((1, False), (2, True)):
        scan = scans[scans["id"] == scan_ids([eye], 1)[0]].iloc[0]
        assert bool(scan["mirrored"]) is mirrored
        with np.load(f"labels/{scan['id']}.npz") as arrays:
            row, column = np.nonzero(arrays["lumen_artery"] > 0.5)
        assert len(row) > 300
        place = {"scan": scan, "row": row, "column": column}
        exec("\n".join(formula[1:]), place)
        off_the_axis = (place["y_mm"] - 0.21) * np.cos(direction) - place["x_mm"] * np.sin(
            direction
        )
        # within the lumen, and half a pixel for the pixels at its edge
        assert np.abs(off_the_axis).max() < 0.022 + 0.005, eye
        assert abs(off_the_axis.mean()) < 0.002, eye


# ----------------------------------------------------------------------------
# the fixation offset of a scene and the side of an eye
# ----------------------------------------------------------------------------
def test_the_fixation_offsets_of_200_scenes() -> None:
    fovea = dataset._field("fovea")
    free = (0.3, 0.3)
    offsets = np.array([dataset._fixation(0, eye, fovea, 0, free) for eye in range(200)])

    assert offsets.shape == (200, 2)
    assert np.all(np.abs(offsets.std(axis=0) - dataset.FIXATION_SD_MM) < 0.02)
    assert np.abs(offsets).max() <= 0.3 and (np.abs(offsets) == 0.3).any()
    assert np.all(np.abs(offsets.mean(axis=0)) < 0.03)
    assert np.median(np.hypot(*offsets.T)) == pytest.approx(0.14, abs=0.02)
    # two normal numbers, x first, of the stream of the fixation with the key of the scene
    words = [0, dataset.DATASET_STREAMS["fixation"], 17, 0, 0, 0, 0]
    drawn = np.random.default_rng(np.random.SeedSequence(words)).standard_normal(2)
    assert dataset._fixation(0, 17, fovea, 0, free) == tuple(
        float(value) for value in np.clip(0.12 * drawn, -0.3, 0.3)
    )
    # a scene has an offset of its own: another eye, field, preset or seed gives another
    one = dataset._fixation(0, 17, fovea, 0, free)
    others = [
        dataset._fixation(0, 18, fovea, 0, free),
        dataset._fixation(0, 17, dataset._field("disc"), 0, free),
        dataset._fixation(0, 17, fovea, 1, free),
        dataset._fixation(1, 17, fovea, 0, free),
    ]
    assert len({one, *others}) == 5

    # a network that is given leaves less room: its margin less the border of the preset
    room = dataset._room_mm
    field = {"centre": [0.0, 0.0], "side": 3.0, "margin": 0.4}
    assert room(field, (0.0, 0.0), PRESETS["angiovue_3mm"]) == (0.3, 0.3)
    wide = {"centre": [0.0, 0.0], "side": 6.0, "margin": 0.4}
    tightest = room(wide, (0.0, 0.0), PRESETS["triton_6mm"])
    assert tightest == pytest.approx((0.239, 0.239), abs=0.0005)
    cut = np.array([dataset._fixation(0, eye, fovea, 3, tightest) for eye in range(200)])
    assert np.abs(cut).max() == tightest[0]
    assert np.all(np.abs(cut.std(axis=0) - dataset.FIXATION_SD_MM) < 0.02)
    # no room along an axis is no offset along it, and room is counted from the field
    assert room(field, (1.2, 0.0), PRESETS["angiovue_3mm"]) == (0.0, 0.3)
    assert room(field, (0.1, -0.05), PRESETS["angiovue_3mm"]) == pytest.approx(
        (0.210, 0.260), abs=0.001
    )
    assert dataset._fixation(0, 17, fovea, 0, (0.0, 0.3))[0] == 0.0


def test_the_centre_of_a_picture_is_its_field_with_the_fixation_offset(
    two_eyes: Path, off_the_fovea: Path, networks: Path
) -> None:
    scans = pd.read_parquet(two_eyes / "scans.parquet")
    for _, row in scans.iterrows():
        offset = dataset._fixation(0, row["eye"], dataset._field("fovea"), 0, (0.3, 0.3))
        assert (row["fixation_x_mm"], row["fixation_y_mm"]) == offset
        assert (row["centre_x_mm"], row["centre_y_mm"]) == offset  # the fovea is the origin
    assert len(set(zip(scans["fixation_x_mm"], scans["fixation_y_mm"]))) == 2
    # a field that was given by its centre, in a network that leaves less room
    row = pd.read_parquet(off_the_fovea / "scans.parquet").iloc[0]
    assert row["id"] == "e00003_fc+0100_-0050_p0_s000" and row["field"] == "c+0100_-0050"
    assert abs(row["fixation_x_mm"]) <= 0.2091 and abs(row["fixation_y_mm"]) <= 0.2591
    assert row["centre_x_mm"] == pytest.approx(0.1 + row["fixation_x_mm"])
    assert row["centre_y_mm"] == pytest.approx(-0.05 + row["fixation_y_mm"])
    # without the offset the picture is centred on its field
    made, _ = dataset.scene_of(1, "fovea", SMALL_DEVICE, networks=networks, fixation=False)
    assert made.grid.centre_mm == (0.0, 0.0)


def test_half_of_the_eyes_are_written_as_left_eyes(harness_set: Path) -> None:
    left = [dataset._is_left(0, eye) for eye in range(200)]

    assert 80 <= sum(left) <= 120
    assert left[:4] == [True, False, True, False]
    assert [dataset._is_left(1, eye) for eye in range(200)] != left
    # one uniform number of the stream of the side, with the eye for its key
    words = [0, dataset.DATASET_STREAMS["side"], 3]
    assert left[3] == (np.random.default_rng(np.random.SeedSequence(words)).random() < 0.5)
    eyes = pd.read_parquet(harness_set / "eyes.parquet")
    scans = pd.read_parquet(harness_set / "scans.parquet")
    assert list(eyes["mirrored"]) == left[:4]
    assert all(
        scans["mirrored"] == scans["eye"].map(dict(zip(eyes["eye"], eyes["mirrored"])))
    )


def shift_px(picture: np.ndarray, label: np.ndarray) -> tuple[float, float]:
    """How far a picture lies from a label along x and along y, in pixels: the place of
    the peak of their correlation, between the pixels by a parabola through the peak
    and the values beside it."""
    one = picture.astype(float) - picture.mean()
    other = label.astype(float) - label.mean()
    correlation = np.fft.ifft2(np.fft.fft2(one) * np.conj(np.fft.fft2(other))).real
    peak = np.unravel_index(int(correlation.argmax()), correlation.shape)
    found = []
    for axis in (1, 0):
        along = np.take(correlation, peak[1 - axis], axis=1 - axis)
        size = len(along)
        before, at, after = (along[(peak[axis] + step) % size] for step in (-1, 0, 1))
        part = 0.5 * (before - after) / (before - 2.0 * at + after)
        whole = peak[axis] if peak[axis] <= size // 2 else peak[axis] - size
        found.append(float(whole + part))
    return found[0], found[1]


def test_an_eye_that_is_written_as_a_left_eye_is_the_eye_flipped(
    two_eyes: Path, networks: Path, tmp_path: Path
) -> None:
    """Eye 0 is written as a left eye. Without the flip the same command gives the
    same scan with every picture and every label the other way round, and the same
    row but for the word that says so. A label lies where its picture lies either
    way."""
    as_it_is = written(tmp_path / "out", [0], networks, mirror=False)
    scan = scan_ids([0], 1)[0]

    flipped, plain = files_of(two_eyes), files_of(as_it_is)
    pictures = [place for place in plain if place.endswith(f"{scan}.png")]
    assert len(pictures) == 4
    for place in pictures:
        one, other = picture_of(two_eyes / place), picture_of(as_it_is / place)
        assert np.array_equal(one, other[:, ::-1]) and not np.array_equal(one, other), place
    with np.load(two_eyes / "labels" / f"{scan}.npz") as left:
        with np.load(as_it_is / "labels" / f"{scan}.npz") as right:
            assert left.files == right.files
            for name in left.files:
                assert np.array_equal(left[name], right[name][:, ::-1]), name
            assert not np.array_equal(left["zone_outline"], right["zone_outline"])
            lumen = {"left": left["lumen_superficial"], "right": right["lumen_superficial"]}
    row, other_row = (
        read_json(directory / "scans" / f"{scan}.json") for directory in (two_eyes, as_it_is)
    )
    differing = {key for key in row if row[key] != other_row[key]}
    assert differing == {"mirrored", "run"} and row["mirrored"] and not other_row["mirrored"]
    assert f"times/{scan}.json" in flipped
    # the label lies on its picture, and the flipped one does not lie on the other's
    superficial = f"images/superficial/{scan}.png"
    for directory, side in ((two_eyes, "left"), (as_it_is, "right")):
        along_x, along_y = shift_px(picture_of(directory / superficial), lumen[side])
        assert abs(along_x) < 0.2 and abs(along_y) < 0.2, (side, along_x, along_y)
    away = shift_px(picture_of(two_eyes / superficial), lumen["right"])
    assert max(abs(away[0]), abs(away[1])) > 1.0
    said = read_json(as_it_is / "dataset.json")
    assert said["command"].endswith("--no-mirror --params PARAMS_FILE")
    assert "No eye is written as a left eye" in (as_it_is / "README.md").read_text("utf-8")


# ----------------------------------------------------------------------------
# what the README says of a run
# ----------------------------------------------------------------------------
def test_the_known_misses_are_as_many_as_the_list_of_what_is_not_met() -> None:
    assert len(dataset.KNOWN_MISSES) == 22 == len(set(dataset.KNOWN_MISSES))
    for miss in dataset.KNOWN_MISSES:
        assert miss[0].isupper() and miss.endswith(".") and "  " not in miss, miss


# What the document of the validation says of the measurement that held pictures of the
# package against the real scans of a public set, as far as a data set says it again.
THE_FIRST_MEASUREMENT = "### 7.8 A first measurement of pictures of eyes of the model"
AROMA = "AROMA (doi:10.5281/zenodo.18258095, CC BY 4.0)"


def test_the_last_known_miss_is_of_eyes_of_the_model_and_says_what_was_measured() -> None:
    """Twenty-one of the known misses are findings on networks that stood in for those of
    a capillary model. The last is of eyes that the package grew without side trees: the
    dark middle of the deep slab under ``plex_3mm``, with the two numbers of the
    measurement that held such pictures against the real scans of a public set, the
    citation of that set, the cause as far as geometry gives it, and what is not
    established. Of the two other PLEX Elite presets one cuts its deep slab by the same
    rule, as the sentence says, and for the other it names the section that has what was
    read. The numbers are those of the document that reports the measurement.
    One of the others says who has judged a picture of the instrument, and names the
    section of the document that has it."""
    *of_stand_ins, last = dataset.KNOWN_MISSES
    assert len(of_stand_ins) == 21
    assert last.startswith(
        "Under plex_3mm the deep slab of an eye that the package grows without side trees "
        "has a wider dark middle than the real pictures of a PLEX Elite that it was held "
        "against: "
    )
    assert (
        "lies 801 um from it in the median of 24 rendered pictures of eight eyes, and 528 "
        f"um in 79 real scans of {AROMA}." in last
    )
    assert (
        "By geometry alone, that is where the top of the deep slab by the rule of the "
        "preset lies against the deep bed of the model." in last
    )
    assert last.endswith(
        "Which rule cut the real pictures is not established. plex_6mm cuts its deep slab "
        "by the same rule and was not measured; what was read of the deep pictures of "
        "plex_3mm_matched is in docs/validation.md, section 7.9."
    )
    # none of the others speaks of an eye that the package grows or names a real set
    for miss in of_stand_ins:
        assert "grows" not in miss and "AROMA" not in miss and "doi:" not in miss, miss
        assert "side trees" not in miss, miss
    (of_judges,) = [miss for miss in of_stand_ins if "AI vision models" in miss]
    assert of_judges == (
        "No ophthalmologist and no trained grader has judged a picture of this instrument "
        "in a blind test. Judges that were AI vision models told pictures of two earlier "
        "forms of the chain from real ones at once; what such readers made of pictures of "
        "plex_3mm_matched and of plex_3mm_export is in docs/validation.md, sections 7.9, 7.11 "
        "and 7.12."
    )
    of_plex, matched = (
        PRESETS[name].slabs["deep"] for name in ("plex_3mm", "plex_3mm_matched")
    )
    assert PRESETS["plex_6mm"].slabs["deep"] == of_plex
    assert of_plex.top == ("ZEISS_IPL", 0.0) != matched.top
    assert matched.top[0] == "ZEISS_IPL" and matched.bottom == of_plex.bottom
    # the numbers are those of the row of the document, and the document names the set
    # with its citation and its licence
    reported = said_in("validation.md", THE_FIRST_MEASUREMENT)
    assert dataset._FIRST_MEASUREMENT == "`docs/validation.md`, section 7.8,"
    of_the_middle = reported[reported.index("**The dark middle.**") :]
    assert (
        "| the dark middle: distance from its centre to the nearest vessel, um "
        "(`zone_inscribed_radius_um`) | superficial |" in of_the_middle
    )
    assert "| | deep | 801 | 528 | +5.4 | not near |" in of_the_middle
    assert "doi:10.5281/zenodo.18258095, CC BY 4.0" in reported
    assert "24 nominal scans" in reported and "79 real scans" in reported
    assert "6 December 2026" in reported and "6 December 2026" in dataset._MEASURED_ONCE
    assert dataset._REAL_SCANS_MEASURED == f"79 real scans of {AROMA}"
    # and the three shares of vessel pixels that a README of grown eyes gives of it, each
    # the number of its row of the document to two digits
    of_density = reported[reported.index("**Density and length.**") :]
    rows = re.search(
        r"\(`density`\) \| superficial \| ([\d.]+) \| ([\d.]+) \| \+0\.9 \| near \| "
        r"\| \| whole retina \| ([\d.]+) \| ([\d.]+) \| \+1\.8 \| near \| "
        r"\| \| deep \| ([\d.]+) \| ([\d.]+) \| \+0\.8 \| near \|",
        of_density,
    )
    assert rows, of_density[:400]
    in_the_document = [float(number) for number in rows.groups()]
    assert in_the_document == [0.323, 0.286, 0.407, 0.323, 0.089, 0.068]
    in_a_readme = [share for _, *shares in dataset._DENSITY_MEASURED for share in shares]
    assert in_a_readme == [round(number, 2) for number in in_the_document]
    assert [slab for slab, _, _ in dataset._DENSITY_MEASURED] == [
        "the superficial slab",
        "the slab of the whole retina",
        "the deep slab",
    ]


def test_the_readme_of_a_run_with_every_preset_says_what_follows_from_it(
    every_preset: Path,
) -> None:
    readme = (every_preset / "README.md").read_text(encoding="utf-8")
    settings = read_json(every_preset / "run.json")["settings"]
    assert list(settings["presets"]) == list(PRESETS)

    # the forms of every preset, as its record holds them
    forms = section(readme, "The forms of the presets")
    for name, record in PRESETS.items():
        scales = " and ".join(f"{zone.scale_per_um:g}" for zone in record.noise)
        row = (
            f"| `{name}` | {record.look_law} | {record.speckle_pairs} | "
            f"{record.looks_rule} | {record.speckle_depth_um:g} | {record.looks_max:g} | "
            f"{record.tail_by_calibre_um:g} | {scales} |"
        )
        assert row in forms, name
        # where its numbers come from, counted by the kind of their entries
        kinds = [entry[0] for place, entry in presets.EVIDENCE[name].items()]
        replaced = settings["presets"][name]["replaced"]
        assert replaced == sorted(PATTERN)
        assert f"`{name}`: of {len(kinds) - 4} numbers," in sentences(forms)
        # and of those of the kind F how many were fitted before the chain was what it is
        of_it = next(
            line for line in forms.split("\n- ") if line.startswith(f"`{name}`: of ")
        )
        read = [entry for entry in presets.EVIDENCE[name].values() if entry[0] == "F"]
        before = sum("an earlier form of the chain" in entry for entry in read)
        assert 0 < before < len(read)
        assert f"{len(read)} fitted on real pictures or read from them (F)" in sentences(
            of_it
        )
        assert (
            f"{before} of the {len(read)} from real pictures were fitted in an earlier form of "
            "the chain and carried over." in sentences(of_it)
        )
        # and the number of the randomiser that goes with the preset, where one does
        brought = settings["presets"][name]["randomise"]
        assert brought == presets.RANDOMISER[name]
        said = f"(`presets.{name}.randomise` in `dataset.json`)"
        assert (said in sentences(forms)) == bool(brought), name
    # one preset has numbers of a fit, which the README names, and no other has any
    assert "But for numbers of `plex_3mm_export` that are said below" in sentences(forms)
    assert sentences(forms).count("are of fits of the camera") == 1
    # every number of a preset has its entry of evidence in dataset.json, but for those of
    # a form that is off
    of_what_is_off = (
        "Where one of the last thirty-six forms is off, its numbers have no entry."
    )
    assert of_what_is_off in sentences(forms)
    assert "`angiovue_3mm`: of 76 numbers, 12 published (P), 7 derived (D)," in sentences(
        forms
    )
    assert (
        "With the preset goes a number of the randomiser, with which its scans were drawn "
        f"in the place of the randomiser's own: `motion_shape` = {MOTION_SHAPE} "
        "(`presets.triton_3mm.randomise` in `dataset.json`)." in sentences(forms)
    )
    of_the_black, of_the_speckle, least_gain, shape = presets.RANDOMISER[
        "plex_3mm_matched"
    ].values()
    assert (
        "With the preset go 4 numbers of the randomiser, with which its scans were drawn in "
        f"the place of the randomiser's own: `black_shift_sd` = {of_the_black:g}, "
        f"`speckle_sd` = {of_the_speckle:g}, `display_gain_least` = {least_gain:g}, "
        f"`motion_shape` = {shape:g} (`presets.plex_3mm_matched.randomise` in "
        "`dataset.json`)." in sentences(forms)
    )
    assert sentences(forms).count("With the preset goes a number of the randomiser") == 3
    # what every form is, in the words of the one table of the forms, in its order
    for of_device in settings["presets"].values():
        assert sorted(of_device["forms"]) == sorted(presets.FORMS)
    assert len(presets.FORMS) == 47
    of_every_preset = [form for form in presets.FORMS if form not in presets.OFF_BY_DEFAULT]
    assert len(of_every_preset) == 7 and len(presets.OFF_BY_DEFAULT) == 40
    head = f"| Preset | {' | '.join(f'`{form}`' for form in of_every_preset)} |"
    assert head in forms
    for of_some in (of_every_preset, presets.OFF_BY_DEFAULT):
        said = "; ".join(f"`{form}` {presets.FORMS[form].words}" for form in of_some)
        assert f"{said}." in sentences(forms)
    # the thirty-six forms that are off unless a preset has them, of which the drift and the
    # seams have three numbers each, with the numbers of the presets that have some of them
    # on, and how many of its numbers are of the searches and of the readers that the
    # evidence of the first of the two names
    for of_three in (
        ["drift_um", "drift_even", "drift_back"],
        ["seam_rate", "seam_um", "seam_again"],
    ):
        first = presets.OFF_BY_DEFAULT.index(of_three[0])
        assert list(presets.OFF_BY_DEFAULT[first : first + 3]) == of_three
    assert len(presets.OFF_BY_DEFAULT) - 2 * 2 == 36
    assert (
        "Thirty-six more forms are rules that are off unless a preset has them, two of them, "
        "the drift of the eye and the seams of a scan, with three numbers each. `clusters` "
        "is " in sentences(forms)
    )
    assert "They are off in every preset of this data set." not in sentences(forms)
    of_those_on = [line for line in forms.split("\n- ") if " has `" in sentences(line)]
    assert len(of_those_on) == len(FOR_SIDE_TREES) == 2
    for line, name in zip(of_those_on, FOR_SIDE_TREES):
        assert sentences(line).startswith(
            f"`{name}` has {the_forms_that_are_on(PRESETS[name])}."
        )
    assert OF_THE_LABELS_AND_THE_FORMS in sentences(forms)
    assert of_the_loss(*FOR_SIDE_TREES) in sentences(forms)
    assert of_the_noise(*FOR_SIDE_TREES, near=("plex_3mm_export",)) in sentences(forms)
    assert of_the_rise("plex_3mm_matched") in sentences(forms)
    # one of the two has a grey that the removal leaves, the other a haze and a grey ground,
    # and either goes by what the slab shows of its own
    matched, export = FOR_SIDE_TREES
    assert of_the_grey(export, near=(export,)) in sentences(forms)
    assert of_the_haze(matched, near=(matched,)) in sentences(forms)
    assert of_the_veil(matched) in sentences(forms)
    # and every small vessel gives a share of its signal of its own in both
    assert of_the_shares([matched, export]) in sentences(forms)
    assert of_the_feet("plex_3mm_matched") in sentences(forms)
    searched = [
        place
        for place, entry in presets.EVIDENCE["plex_3mm_matched"].items()
        if "Experiment: a search over the settings of bed and camera together" in entry
    ]
    assert len(searched) == 9 and not set(searched) & set(PATTERN)
    of_the_deep = [
        place
        for place in searched
        if "together, on pictures of the deep slab. Data:"
        in presets.EVIDENCE["plex_3mm_matched"][place]
    ]
    assert of_the_deep == ["looks_max"]
    of_the_noise_above = [
        place
        for place, entry in presets.EVIDENCE["plex_3mm_matched"].items()
        if "Experiment: a search over the noise of the inner zone and the display" in entry
    ]
    assert len(of_the_noise_above) == 11 and "display.white" in of_the_noise_above
    of_the_deep_camera = [
        place
        for place, entry in presets.EVIDENCE["plex_3mm_matched"].items()
        if "Experiment: a search over what the removal of projections does to the" in entry
    ]
    assert len(of_the_deep_camera) == 14
    assert {"removal_loss", "removal_haze", "foot_grey"} < set(of_the_deep_camera)
    assert not {*of_the_noise_above, *of_the_deep_camera} & set(searched)
    of_readers = [
        place
        for place, entry in presets.EVIDENCE["plex_3mm_matched"].items()
        if re.search("Experiment: (four|eight) AI vision models put versions of the", entry)
    ]
    assert sorted(of_readers) == [
        "gaps.looks",
        "noise.1.corr_fast_px",
        "noise.1.corr_slow_px",
        "noise.1.skew",
        "overlap_b",
        "slabs.deep.gain",
        "speckle_corr",
        "speckle_rule",
        "uneven.along_um",
        "uneven.capillaries",
        "uneven.patches",
        "uneven.venules",
        "veil.begins",
        "veil.level",
        "veil.patches_um",
    ]
    assert not set(of_readers) & {*searched, *of_the_noise_above, *of_the_deep_camera}
    # two of them the first search held where they are, by their own entries: they are no
    # numbers that it found
    held = ["display.row_offset_removal", "gaps.soft"]
    assert held == sorted(
        place
        for place in searched
        if "did not look for another" in presets.EVIDENCE["plex_3mm_matched"][place]
    )
    assert (
        "Of its start values 6 are of a search over the settings of bed and camera together, "
        "on pictures of the superficial slab, which held `display.row_offset_removal` and "
        "`gaps.soft` where they are, and 1 is of another such search, on pictures of the "
        "deep slab, and 11 are of a search over the camera alone, over the noise and the "
        "display of the superficial slab, and 14 are of a search over the camera alone, over "
        "the deep slab: what the removal of projections does to it, its noise and its "
        "background, and 2 were set by one count on pictures, and 15 are of readers, AI "
        "vision models that put versions of its pictures in the order of their likeness to "
        "published ones. All of this was done outside the package, on vessels that the "
        "package builds with side trees (`docs/validation.md`, section 7.9). So the numbers "
        "belong to those vessels, and are no measurement of the device." in sentences(forms)
    )
    assert sentences(forms).count("are of a search over the settings") == 1
    # and which of them the package itself has a measure for
    assert (
        "Of the numbers from real pictures `motion.drift_um` is of no form of the chain: "
        "`line_wander` of `vnv/octa_measures.py` read how far the rows of the published "
        "pictures lie aside of each other, and a search over the settings of the camera then "
        "set the number." in sentences(forms)
    )
    assert sentences(forms).count("is of no form of the chain") == len(FOR_SIDE_TREES)
    assert "are of no form of the chain" not in sentences(forms)
    # the steps of its drift as the A-scans read them, which are longer than those of the
    # plan: this run has the preset on the small pattern, with a fine pixel of 2.5 um
    of_a_drift = [(name, PRESETS[name].motion.drift_um, 2.5) for name in FOR_SIDE_TREES]
    # the plan of the second has seams between its B-scans as well, which are not counted
    seams = ("plex_3mm_export",)
    assert the_steps_as_read(*of_a_drift[0], *of_a_drift[1:], seams=seams) in sentences(forms)
    # every preset holds the forms with which its numbers were set
    assert not re.search(r"\*\*The preset `\w+` of this data set holds", forms)
    # what a preset does not claim: every line that holds for a preset of the run
    for line, names in presets.NOT_CLAIMED:
        assert sentences(line) in sentences(forms)
        if len(names) < len(PRESETS):
            assert f"{sentences(line)} (Of {joined(names)}.)" in sentences(forms)
    assert sentences(forms).count("- that ") + sentences(forms).count("- any number") == 30

    # the labels
    of_labels = sentences(section(readme, "The labels"))
    assert (
        "Every label is drawn from the vessels of the model, and none is read from a picture"
        in of_labels
    )
    assert "`labels/<id>.npz` holds 50 to 59 arrays for a scan" in of_labels
    # what a scan can show is named by what the table of the labels says that it is,
    # and the labels of the policies as the labels that imitate a grader
    assert (
        "the most that the scan can show of a slab, which is more than a grader draws; "
        "where the scan left its marks (the copies of the vessels above a slab, bright "
        "and dark lines, blinks, displaced B-scans and the reflectance); and the labels "
        "of the policies below, which are the labels that imitate a grader." in of_labels
    )
    told = labels.LABELS["visible_<slab>"]["definition"]
    assert "the most that the scan can show of the slab" in told
    assert "the labels that imitate a grader are those of the policies" in told
    assert "`lumen_artery`, `lumen_vein` and `centreline_kind` go by the kind" in of_labels
    # every policy by its slab and its tag; its record is in dataset.json, as it says
    assert "Its record is the rule (`labels.policies` in `dataset.json`)" in of_labels
    in_the_file = read_json(every_preset / "dataset.json")["labels"]["policies"]
    assert list(in_the_file) == list(labels.POLICIES)
    for policy, record in labels.POLICIES.items():
        assert (
            f"- `{policy}` (slab `{record.slab}`, tag `{record.tag}`): the record of the "
            "package" in of_labels
        )
        as_plain = json.loads(json.dumps(dataclasses.asdict(record)))
        assert in_the_file[policy]["record"] == as_plain, policy
    # a start value that no training has used, but for the label of all vessels, which
    # marks as much as a rater, and that of the large vessels:
    # of that one the README says whether its cut was calibrated for these pictures
    assert of_labels.count("whose numbers are start values, which no training has used") == 3
    assert of_labels.count("marks as much as a rater in pictures of `plex_3mm_export`") == 1
    large = of_labels[
        of_labels.index("- `policy_large`") : of_labels.index("- `policy_thick`")
    ]
    assert "the record of the package. - In the pictures of" in large
    assert "no training has used" not in large
    assert "read off 140 real labels of the training part of OCTA-500" in large
    assert "140 pictures" in labels.POLICY_EVIDENCE["policy_large"]["lumen_um"]
    assert "a gain of knowing how those graders label" in large
    # said once of all the presets of which it holds
    assert (
        f"In the pictures of {joined(list(PRESETS))} the label is not calibrated for these "
        "pictures: the cut and the width curve of its record are start values" in large
    )
    assert of_labels.count("the label is not calibrated for these pictures") == 1
    # two sentences that follow from the run. The display of the presets of a PLEX Elite
    # takes the offsets of rows, a local background or a wide one away from a picture, and
    # the labels do not follow that: what a scan can show is wider there than what
    # stands above the noise of the picture as it is exported
    subtracting = [
        name
        for name, record in PRESETS.items()
        if record.display.row_offset_removal > 0
        or record.display.local_background[0] > 0
        or record.display.background_wide[0] > 0
    ]
    assert subtracting[:2] == ["plex_3mm", "plex_6mm"]
    assert (
        f"The display of {joined(subtracting)} takes something away from a picture before "
        "it shows it: the offsets of its rows, a local background, a wide one, or several of "
        "the three (`display.row_offset_removal`, `display.local_background` and "
        "`display.background_wide` of the preset in `dataset.json`; a slab without its "
        "projections may lose `removal_background` in the place of the local one and "
        "`removal_wide` in the place of the wide one). The labels do not follow these "
        "subtractions. In the pictures of these presets `visible_<slab>` is therefore wider "
        "than what stands above the noise of the exported picture." in of_labels
    )
    # and a policy that keeps or drops whole vessels draws a kept vessel through what
    # the scan took away in places: the README names the maps that mask those places
    through = [
        name
        for name, record in labels.POLICIES.items()
        if record.whole and record.draw != "expected"
    ]
    assert through == ["policy_thin", "policy_deep"]
    assert (
        "`policy_thin` and `policy_deep` keep or drop a vessel as a whole. A vessel that "
        "is kept is drawn along its whole course: the label runs through a dark line, "
        "through the band of a blink and through a shadow that takes the vessel out of "
        "the picture in places. The maps `dark_lines`, `blink` and `reflectance_log10` of "
        "a label file say where those are, and are there to mask such places." in of_labels
    )
    for mask in ("dark_lines", "blink", "reflectance_log10"):
        assert mask in labels.LABELS, mask

    # the slabs: the rule of every preset, and which slab is for which test
    slabs = sentences(section(readme, "The slabs"))
    # no cut is said to be that of the software of its device: the evidence of a
    # preset says where each bound comes from, and the data set has it for each
    assert (
        "Every preset cuts its slabs between two surfaces of the layers. A cut is not "
        "everywhere the one that the software of the device of its preset makes: the "
        "evidence of a preset (`presets.<name>.evidence` in `dataset.json`, under "
        "`slabs.<slab>.top` and `slabs.<slab>.bottom`) says of every bound whether it "
        "is the rule of that device, the rule of another device or an assumption, and "
        "what is not established about it. The slabs:" in slabs
    )
    assert "as the software of its device does" not in sentences(readme)
    in_the_data_set = read_json(every_preset / "dataset.json")["presets"]
    for name, record in PRESETS.items():
        evidence = in_the_data_set[name]["evidence"]
        assert evidence == presets.EVIDENCE[name]
        for slab in record.slabs:
            for bound in ("top", "bottom"):
                kinds_of_a_bound = ("P:", "A:")
                where_they_meet = (("superficial", "bottom"), ("deep", "top"))
                if name in FOR_SIDE_TREES and (slab, bound) in where_they_meet:
                    kinds_of_a_bound = (OF_WHERE_THEY_MEET[name][:2],)
                entry = evidence[f"slabs.{slab}.{bound}"]
                assert entry[:2] in kinds_of_a_bound, (name, slab)
    assert "`angiovue_3mm`: `superficial` from `ILM` to 9 um above `IPL_INL`;" in slabs
    assert (
        "`deep` from 9 um above `IPL_INL` to 9 um below `OPL_ONL`, with the removal" in slabs
    )
    assert "`plex_6mm`: `superficial` from `ILM` to `ZEISS_IPL`;" in slabs
    assert "`retina` from `ILM` to `RPE`." in slabs
    assert slabs.count("the cut of AngioVue, not the published one of Topcon") == 2
    assert "`superficial` for `giarratano` and `rose1_svc` (`harness/<preset>__svc`)" in slabs
    assert "`all` for `octa500_3m` (`harness/<preset>__inner_retina`)" in slabs
    assert "`deep` for `rose1_dvc` (`harness/<preset>__dvc`)" in slabs
    assert "This data set has no folder of the harness." in slabs
    # the deep slab of every preset of the package begins where its superficial one ends, so
    # the README gives one entry for the two bounds and says nothing of tissue between them
    for record in PRESETS.values():
        assert record.slabs["superficial"].bottom == record.slabs["deep"].top
    assert "does not begin where the superficial one ends" not in slabs
    for name in FOR_SIDE_TREES:
        first_words = OF_WHERE_THEY_MEET[name][3:]
        assert f"- `{name}`: {first_words} The superficial slab ends, and the" in slabs
    assert "The deep slab begins " not in slabs
    # a sentence that follows from the slab rules: three slabs of a PLEX Elite begin at
    # the inner surface and differ in their bottoms alone, and the README says when two
    # such slabs have one picture. The tree of this run has no lumen below the cut of
    # the Zeiss rule, the preset no noise zone there and the scans, at the amount 0, no
    # bright line, so the files of `all` and of `retina` are the same, byte for byte,
    # and no other two are: between the bottoms of `superficial` and of `all` lies the
    # outer noise zone
    alike = {}
    for name, record in PRESETS.items():
        but_for_the_bottom: dict[Any, list[str]] = {}
        for slab, rule in record.slabs.items():
            begins = (rule.top, rule.removal, rule.gain)
            but_for_the_bottom.setdefault(begins, []).append(slab)
        alike[name] = [slabs for slabs in but_for_the_bottom.values() if len(slabs) > 1]
    begin_at_one_surface = ["superficial", "all", "retina"]
    of_plex_elite = ("plex_3mm", "plex_6mm", *FOR_SIDE_TREES)
    assert {name: found for name, found in alike.items() if found} == dict.fromkeys(
        of_plex_elite, [begin_at_one_surface]
    )
    assert (
        "It is no mistake of a file where two slabs of a scan have one and the same "
        "picture, pixel for pixel: two slabs of a preset that begin at one surface and "
        "differ in their bottoms alone, as `superficial`, `all` and `retina` of "
        f"{joined(of_plex_elite)} do, have it when "
        "nothing that a picture shows lies between their "
        "bottoms, neither lumen nor a part of a noise zone of the preset nor tissue that "
        "a bright line raises (`dataset.json` has the bounds of the slabs and of the "
        "noise zones)." in slabs
    )
    assert slabs.count("begin at one surface") == 1
    for name in of_plex_elite:
        (scan,) = scan_ids([3], 1, number=list(PRESETS).index(name))
        files = {
            slab: (every_preset / "images" / slab / f"{scan}.png").read_bytes()
            for slab in PRESETS[name].slabs
        }
        same = [
            (one, other)
            for number, one in enumerate(files)
            for other in list(files)[number + 1 :]
            if files[one] == files[other]
        ]
        assert same == [("all", "retina")], name
        of_noise = read_json(every_preset / "dataset.json")["presets"][name]["fields"]
        assert [zone["bottom"] for zone in of_noise["noise"]] == [
            of_noise["slabs"]["superficial"]["bottom"],
            of_noise["slabs"]["all"]["bottom"],
        ]
        assert of_noise["slabs"]["all"]["bottom"] != of_noise["slabs"]["retina"]["bottom"]
    # and the third thing that a picture shows of the depth between two bottoms: a
    # bright line raises a slab by the tissue that it holds, up to a thickness that the
    # slab `all` does not have in a retina half as thick as the flat one. One vessel
    # above every bottom, and a device that draws bright lines, which the preset of a
    # PLEX Elite does not: the two slabs have one picture in a scan without motion, and
    # two in a scan with a bright line
    assert PRESETS["plex_3mm"].motion.bright_share == 0.0
    lined = dataclasses.replace(PRESETS["plex_3mm"].motion, bright_share=0.6)
    thin = surfaces.flat({name: depth / 2.0 for name, depth in scene.FLAT_DEPTHS_UM.items()})
    shallow = network([vessel((0.0, 0.0), 20.0, 10.0, 15.0, kind=1)])
    device = preset("plex_3mm", **PATTERN, motion=lined)
    made = scene.build_scene(*shallow, thin, device, (0.0, 0.0))
    held = {
        slab: float((cut.bottom_um - cut.top_um).min()) for slab, cut in made.slabs.items()
    }
    full_rise = acquire._TISSUE_OF_A_FULL_RISE_UM
    assert 20.0 < held["superficial"] < held["all"] < full_rise < held["retina"]
    for motion, one_picture in ((0.0, True), (3.0, False)):
        shot = acquire.acquire(made, 1, randomise.Acquisition(motion=motion))
        assert bool((shot.record["rise"] > 0).any()) == (motion > 0)
        same = np.array_equal(shot.images["all"], shot.images["retina"])
        assert same == one_picture, motion

    # what moved in the scans, and that no displacement was cut: at the amount 0 a scan
    # is drawn without motion, so no scan of this run has such an A-scan, and the README
    # does not explain a count of them
    scans = pd.read_parquet(every_preset / "scans.parquet")
    of_pictures = sentences(section(readme, "What the pictures are"))
    assert (
        "`events`, `strips` and `blink_bands` of a row list them as they were drawn, and "
        "the labels of the scan say where each acted in its pictures." in of_pictures
    )
    assert (
        "The displacement of an A-scan is cut to what the beam of its scan lets an A-scan be "
        "displaced by; no scan of this data set has an A-scan that was cut (`limited`)."
        in of_pictures
    )
    assert "`limited` counts the A-scans" not in of_pictures
    # nor did an eye drift, though two of the presets have a drift
    assert "the eye drifts as well" not in of_pictures
    # of the eight presets two have two volumes, and the README says what a device makes
    # of them
    assert "the band of a blink is dimmer and not empty." in of_pictures
    assert "at the amount 0 (from 0, the nominal scan without motion, to 1)" in of_pictures
    assert randomise.draw(PRESETS["plex_3mm"], 5, 0.0) == randomise.Acquisition(motion=0.0)
    assert (scans["motion"] == 0.0).all() and not scans["limited"].any()
    assert said_of_cut_displacements(scans) in of_pictures
    # the pieces that are longer than a label takes a piece to be, counted over the
    # scenes of the run, in the words of the data dictionary: the tree of this run has
    # none
    pieces = int(scans["segments_in_field"].sum())
    assert not scans["segments_over_15um"].any() and pieces > 600
    assert (
        f"None of the {pieces:,} pieces of the 8 scenes of this data set is longer than "
        "15 um in space (`segments_over_15um` of a row, among its `segments_in_field`): a "
        "label takes the slab of a piece from the depth cells at its middle, which a "
        "longer piece leaves along its course." in of_labels
    )
    of_column = {column.name: column.meaning for column in dataset.TABLES["scans.parquet"][1]}
    assert of_column["segments_over_15um"] == (
        "Of those, pieces that are longer than 15 um in space: a label takes the slab of "
        "a piece from the depth cells at its middle, which a longer piece leaves along "
        "its course."
    )
    # the 15 um are the length above which a scene counts a piece
    assert scene._LONGEST_PIECE_UM == 15.0

    # the flow and the fields
    flow = sentences(section(readme, "The flow"))
    assert "carry no solved flow" in flow and "as if its blood were fast" in flow
    assert "The slabs are then fuller than real ones." in flow
    fields = sentences(section(readme, "The fields"))
    assert "Fields of view: `fovea`;" in fields
    assert "Every picture is of a field about the fovea." in fields

    # what the pictures have seen of test data
    seen = sentences(section(readme, "What the pictures have seen of test data"))
    assert "all 39 scans of ROSE-1, nine of which are its test folder" in seen
    # the two counts are those of the line of the presets on that folder
    counted = "all 39 scans of that set, nine of which are its test folder"
    assert any(counted in line for line, _ in presets.NOT_CLAIMED)
    assert "a result on the ROSE-1 test folder is not one on unseen data" in seen
    for name in PRESETS:
        places = presets.rests_on_all_scans(name)
        assert (f"`{name}` {len(places)} (" in seen) == bool(places), name
        for place in places:
            assert f"`{place}`" in seen, (name, place)
    assert "the randomiser `speckle_sd`" in seen
    assert "policy_all" not in seen and "its regions 31 to 55 among them" not in seen
    assert "The consequence is the same for that test part" in seen
    for entry in labels.POLICY_EVIDENCE["policy_all"].values():
        assert "all pictures" not in entry and "55 regions" not in entry
    assert (
        "`policy_thin.level`, `policy_deep.level` and `policy_deep.ring_um` on ROSE-1, its "
        "test folder among them" in seen
    )
    assert "are no cleaner than their training parts" in seen
    # the networks of this run were given: of the numbers of the eyes of the package
    # its README says nothing
    assert "were made with numbers of their own" not in seen
    assert "capillary beds" not in seen

    # the known misses, each once, and what the data are not
    are_not = section(readme, "What the pictures are not")
    assert "in 22 points" in sentences(are_not)
    assert re.findall(r"^(\d+)\. ", are_not, re.M) == [str(number) for number in range(1, 23)]
    for miss in dataset.KNOWN_MISSES:
        assert miss in sentences(are_not)
    # all but the last are findings on stand-ins, and the README says where the last is
    # from and of what that measurement was made, that none is of one of the two presets for
    # eyes with side trees, and that none was measured again
    assert (
        "All but the last are findings of the experiments with which it was designed, on "
        "networks that stood in for those of a capillary model, given as they were found "
        "there. The last was found on eyes that the package grew: 24 scans of eight eyes "
        "under `plex_3mm`, in a field of 3 mm at the fovea, on 6 December 2026, against 79 "
        f"real scans of {AROMA} (in the repository of the package, `docs/validation.md`, "
        "section 7.8, has it row by row). None is of a picture of `plex_3mm_matched` or of a "
        "picture of `plex_3mm_export`, and none was measured again for this data set."
        in sentences(are_not)
    )
    assert "What the vessels themselves are known to miss" not in are_not
    # the networks of this run have no side trees: nothing is said of pictures of such eyes
    assert OF_THE_PUBLISHED_PICTURES not in sentences(are_not)
    for said in (
        "not pictures of a device and not pictures of a person",
        "They show no disease.",
        "one model of the vessels, that of the networks that were given, and of one model",
        "The labels are exact for the model. They are not gradings",
        "Nothing of it was validated by ophthalmologists or trained graders.",
    ):
        assert said in sentences(are_not), said

    # the real data behind the numbers, each set with its citation
    real = sentences(section(readme, "The real data behind the numbers"))
    for cited in (
        "- ROSE-1 (Ma et al. 2021, doi:10.5281/zenodo.12775880):",
        IN_A_README[SET_OF_THE_TRITONS],
        "- AROMA (doi:10.5281/zenodo.18258095, CC BY 4.0):",
        IN_A_README[SET_OF_THE_NOISE],
        "- the Edmond controls (doi:10.17617/3.06MNJD, CC0 1.0):",
        "- the pictures of Sacconi et al. 2020, Singer et al. 2020, Terheyden et al. 2020, "
        "Kawai et al. 2021 and Zheng et al. 2026 (Scientific Reports, "
        "doi:10.1038/s41598-019-57034-1; PLOS ONE 15, no. 9, e0233871, "
        "doi:10.1371/journal.pone.0233871; PLOS ONE 15, no. 3, e0230260, "
        "doi:10.1371/journal.pone.0230260; TVST 10, no. 13, 16, "
        "doi:10.1167/tvst.10.13.16; IOVS 67, no. 10, 16, doi:10.1167/iovs.67.10.16; each "
        "published under CC BY 4.0): `plex_3mm_matched`:",
        "- the traced regions of Giarratano et al. 2020 (doi:10.1167/tvst.9.13.5, "
        "CC BY 4.0):",
        "- OCTA-500 (Li et al. 2024, doi:10.1016/j.media.2024.103092): `policy_large`:",
        "- a raw OCT volume of one research system (Jie et al., figshare 2026,",
    ):
        assert cited in real, cited
    assert "released by its authors on request, for academic research use only" in real
    assert "No picture and no label of a real data set is in this data set" in real
    assert "These are the sets behind the numbers of the instrument" not in real
    # every set stands with a word on its terms: in its citation, or after its numbers
    in_the_citation = r"CC0 1\.0|CC BY(-NC)? 4\.0|for non-commercial research"
    listed = re.findall(r"- ([^()]+?) \(([^()]*)\):", real)
    assert len(listed) == 9
    for name, citation in listed:
        assert bool(re.search(in_the_citation, citation)) != (name in dataset._TERMS), name
        if name in dataset._TERMS:
            assert dataset._TERMS[name] in real, name
    assert (
        "`policy_large`: `lumen_um` and `stroke`. The page of the set at its host, IEEE "
        "DataPort, names the licence Creative Commons Attribution, with a link to version "
        "4.0 of it, and obliges whoever uses the set to cite one of its papers (read on 5 "
        "December 2026)." in real
    )
    assert "The command reads no real picture and writes none." in sentences(readme)
    # the number of the randomiser that a preset brings stands with the set that its
    # entry names, among the numbers of that preset, and that of the randomiser with
    # the sets of its own entry
    of_the_set = real[real.index(f"- {SET_OF_THE_TRITONS} (") : real.index("- AROMA (")]
    for name in presets.NONCOMMERCIAL:
        assert re.search(rf"`{name}`: [^;]*`randomise\.motion_shape`[;.]", of_the_set), name
    assert "`randomise`: " not in of_the_set
    of_another = real[real.index("- AROMA (") : real.index("- the traced regions of")]
    assert re.search(r"`randomise`: [^;]*`motion_shape`", of_another)


def test_every_citation_of_the_evidence_is_that_of_a_set_that_the_readme_knows() -> None:
    """The README finds the real data behind a number by the words before a citation.
    Every citation of the evidence of the presets, of the randomiser, of the policies
    and of what a preset does not claim stands after the name of a set that the module
    knows, and the entries that are marked as resting on a whole label set name a set
    with a test part."""
    entries = {
        f"{name}.{place}": entry
        for name, places in presets.EVIDENCE.items()
        for place, entry in places.items()
    }
    entries.update(
        {f"randomise.{place}": entry for place, entry in randomise.EVIDENCE.items()}
    )
    entries.update(
        {
            f"{name}.randomise.{place}": entry
            for name, places in presets.RANDOMISER_EVIDENCE.items()
            for place, entry in places.items()
        }
    )
    entries.update(
        {
            f"{name}.{place}": entry
            for name, places in labels.POLICY_EVIDENCE.items()
            for place, entry in places.items()
        }
    )
    entries.update(
        {f"claim.{number}": line for number, (line, _) in enumerate(presets.NOT_CLAIMED)}
    )

    found = dataset._cited(entries)

    assert set(found) == {*dataset._REAL_SETS, dataset._RAW_VOLUME}
    assert sum("doi:" in entry for entry in entries.values()) > 100
    for name, of_set in found.items():
        assert "doi:" in of_set["citation"] and of_set["places"], name
    assert set(dataset._TERMS) <= set(found) and set(dataset._TEST_PARTS) <= set(found)
    marked = [
        (place, entry)
        for place, entry in entries.items()
        if dataset._ALL_PICTURES in entry and not place.startswith("randomise.")
    ]
    assert len(marked) == 3
    for place, entry in marked:
        of_sets = [name for name in dataset._TEST_PARTS if name in entry]
        assert len(of_sets) == 1, place
        assert of_sets == ["ROSE-1"] and "test folder" in entry, place
    # no number of a preset is one of the raw volume, as the README says
    assert not [place for place, entry in entries.items() if entry.startswith("R:")]
    assert (
        "No number of a preset is a number of that volume"
        in dataset._TERMS[dataset._RAW_VOLUME]
    )


def test_the_sentence_on_the_flow_follows_the_networks(tmp_path: Path) -> None:
    """Three runs on the same vessels: on a network without a solved flow, on one with
    a solved flow in which one piece has no speed and the blood of another is at rest,
    and on one whose description says that no flow was solved and whose pieces have a
    speed all the same, as those of a phantom of the bench have. Their READMEs differ
    in the section on the flow and in the command, which names the option, and in
    nothing else, and the section says what the rows count: not every piece of a
    network with a solved flow has the speed of its blood, and not every piece of one
    without is rendered as if its blood were fast."""
    solved = with_speed(forked_tree(), 1.0)
    # two pieces of the vessel between the two forks, which lies in the field
    in_the_field = solved[1].index[solved[1]["between_forks"] == 2][:2]
    solved[1].loc[in_the_field, "speed"] = [np.nan, 0.0]
    nodes, segments, meta, layer_grid = as_format(with_speed(forked_tree(), 1.0))
    not_solved = {"solved": False, "note": "No flow was solved: the speeds are given."}
    networks = {
        "without": (as_format(with_speed(forked_tree(), np.nan)), False),
        "solved": (as_format(solved), True),
        "given": ((nodes, segments, {**meta, "flow": not_solved}, layer_grid), False),
    }
    readmes, counted = {}, {}
    for name, (of_the_format, flow) in networks.items():
        given = tmp_path / f"networks_{name}"
        given.mkdir()
        interchange.save(given / "e00003_ffovea", *of_the_format)
        out = written(tmp_path / f"out_{name}", [3], given, amount=0.0, flow=flow)
        readmes[name] = (out / "README.md").read_text(encoding="utf-8")
        rows = pd.read_parquet(out / "scans.parquet")
        assert list(rows["flow_solved"]) == [flow]
        assert read_json(out / "run.json")["settings"]["networks"]["flow"] is flow
        counts = ("segments_in_field", "segments_without_speed", "segments_with_speed_0")
        counted[name] = tuple(int(rows[column][0]) for column in counts)

    of_the_flow = {
        line
        for readme in readmes.values()
        for line in section(readme, "The flow").split("\n")
    }
    for name in ("solved", "given"):
        without, other = readmes["without"].splitlines(), readmes[name].splitlines()
        differing = {line for line in without if line not in other}
        differing |= {line for line in other if line not in without}
        commands = {line for line in differing if line.startswith("    octa_dataset ")}
        assert differing - commands <= of_the_flow, name
        assert len(commands) == (2 if name == "solved" else 0)
        assert sum("--flow" in line for line in commands) == (name == "solved")
    pieces = counted["without"][0]
    assert counted == {
        "without": (pieces, pieces, 0),
        "solved": (pieces, 1, 1),
        "given": (pieces, 0, 0),
    }
    said = {name: sentences(section(readme, "The flow")) for name, readme in readmes.items()}
    assert said["without"] == (
        "The networks of this data set carry no solved flow (`flow_solved` is false in "
        "every row): every vessel is rendered as if its blood were fast, with its full "
        "signal. The slabs are then fuller than real ones."
    )
    assert said["solved"] == (
        "The networks of this data set carry a solved flow (`flow_solved` is true in "
        "every row): a piece of vessel is rendered by the speed of its blood, and a slow "
        "vessel gives less signal than a fast one. The command solved no flow: the "
        "speeds are those with which the networks were given. A piece without a speed is "
        "rendered with its full signal, and a piece whose blood is at rest gives none: 1 "
        f"and 1 of the {pieces:,} pieces of the one scene of this data set "
        "(`segments_without_speed` and `segments_with_speed_0` of a row)."
    )
    assert "every vessel" not in said["solved"] and "every vessel" not in said["given"]
    assert said["given"] == (
        "The networks of this data set carry no solved flow (`flow_solved` is false in "
        f"every row). {pieces:,} of the {pieces:,} pieces of the one scene of this data "
        "set have a speed all the same, with which the networks were given: such a piece "
        "is rendered by its speed, and a piece without one as if its blood were fast, "
        "with its full signal (`segments_without_speed` of a row counts the pieces "
        "without a speed)."
    )
    # the column of the data dictionary says the same of a network without a solved flow
    told = {column.name: column.meaning for column in dataset.TABLES["scans.parquet"][1]}
    assert told["flow_solved"] == (
        "Whether the network of the scene carries a solved flow. Without one every vessel "
        "is rendered as if its blood were fast, with its full signal, but for a piece to "
        "which the network gives a speed all the same, which is rendered by that speed: "
        "segments_without_speed counts the pieces that have none."
    )


def test_a_field_away_from_the_fovea_is_said_to_be_one(off_the_fovea: Path) -> None:
    readme = (off_the_fovea / "README.md").read_text(encoding="utf-8")
    fields = sentences(section(readme, "The fields"))

    assert "Fields of view: `c+0100_-0050`;" in fields
    assert "`c+0100_-0050` lies away from the fovea." in fields
    assert (
        "The report of the capillary beds of the package (`vnv_capillary_report`) "
        "measured them about the fovea in every eye of its run and, farther out, in fewer "
        "eyes and for fewer quantities: in a wider field at the fovea, on the nerve head "
        "and in the temporal periphery (in the repository of the package, "
        "`docs/validation.md`, section 3.9, has what it found). Of a picture away from "
        "the fovea less is known, and nothing of it was held against a real one." in fields
    )
    assert not re.search(r"\bonly\b", fields)
    # that is where the report builds its fields: two about the fovea, and farther out
    # a wider one at the fovea, one on the nerve head and one at the place of the field
    # `temporal` of a data set, which together show fewer of the quantities
    about, far = capillary_report.FIELDS, capillary_report.FAR_FIELDS
    assert [named.centre for named in about] == [(0.0, 0.0), (0.5, 0.0)]
    assert [named.centre for named in far] == [(0.0, 0.0), "disc", dataset._TEMPORAL_MM]
    assert far[0].side > max(named.side for named in about)
    shown_about = {target for named in about for target in named.shows}
    shown_far = {target for named in far for target in named.shows}
    assert len(shown_far) < len(shown_about) / 2
    # and what the document of the report says of its run, under the heading that the
    # README names: every eye about the fovea, and two of the eight farther out
    of_the_report = said_in("validation.md", "### 3.9 The capillary beds")
    assert "Eight eyes, the seeds 2001 to 2008" in of_the_report
    assert "the far fields of the eyes 2001 and 2002" in of_the_report
    assert len(capillary_report.DEFAULT_SEEDS) == 8
    # the offset of a scene is cut at what a network that is given leaves room for
    assert "each cut at 0.3 mm and at what a network that is given leaves room for." in fields
    assert "--fields 0.1,-0.05 " in readme
    # the name of a field in a command is read as the field
    assert dataset._field_as_asked("c+1500_-0250") == "1.5,-0.25"
    assert dataset._field_as_asked("temporal") == "temporal"
    assert [field.name for field in dataset._fields("fovea,1.5,-0.25,disc")] == [
        "fovea",
        "c+1500_-0250",
        "disc",
    ]
    assert dataset._fields("-0.0004,0.25")[0].name == "c+0000_+0250"
    # the three numbers that stand for a field in a seed
    assert dataset._field("fovea").code == (0, 0, 0)
    assert dataset._field("disc").code == (1, 0, 0)
    assert dataset._field("temporal").code == (2, 0, 0)
    assert dataset._field((1.5, -0.25)).code == (3, 1_001_500, 999_750)


def a_calibration(out: Path, **other: Any) -> dict[str, Any]:
    """The record of a calibration that was run for the pictures of a data set of
    these tests and for the record of the large-vessel label, or for something else in
    what ``other`` gives."""
    run = read_json(out / "run.json")["settings"]
    row = read_json(next(iter(sorted((out / "scans").glob("*.json")))))
    record = {
        "preset": run["presets"]["angiovue_3mm"]["digest"],
        "slab": "all",
        "pixel_um": 10.0,
        "network": row["network_parameters"],
        "eyes": list(range(9000, 9024)),
        "cut_um": 18.2,
        "stroke": [18.89, 0.904, 0.51],
        "reported": {},
        "package": "0.1.dev1",
    }
    return {**record, **other}


def test_the_large_label_says_whether_its_cut_was_calibrated_for_these_pictures(
    harness_set: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With a record of a calibration for the preset, the slab, the size of a pixel
    and the networks of a data set, whose cut and stroke the policy has, the README,
    dataset.json and the folder of the harness say that the label is calibrated for
    these pictures, and by which calibration. With the record taken away, or with one
    that is for something else, they say that it is not."""
    out = a_copy(harness_set, tmp_path)
    assert labels.CALIBRATIONS == ()
    folder = out / "harness" / "angiovue_3mm__inner_retina" / "meta.json"

    def said() -> tuple[str, str, Any]:
        dataset.finish_dataset(out)
        readme = sentences(section((out / "README.md").read_text("utf-8"), "The labels"))
        of_policy = read_json(out / "dataset.json")["labels"]["policies"]["policy_large"]
        return readme, read_json(folder)["labels"]["large"], of_policy["calibration"]

    readme, in_folder, record = said()
    assert "the label is not calibrated for these pictures" in readme
    assert "The label is not calibrated for these pictures" in in_folder
    assert record == {"angiovue_3mm": None}

    fitting = a_calibration(out)
    monkeypatch.setattr(labels, "CALIBRATIONS", (a_calibration(out, slab="deep"), fitting))
    readme, in_folder, record = said()
    assert "the label is calibrated for these pictures" in readme
    assert "not calibrated for these pictures" not in readme
    assert "read on the eyes 9000-9023, with version 0.1.dev1 of the package" in readme
    assert "The label is calibrated for these pictures" in in_folder
    assert record == {"angiovue_3mm": fitting}
    dataset.check_dictionary(out)

    for other in (
        {"preset": "0" * 64},
        {"slab": "superficial"},
        {"pixel_um": 9.868},
        {"network": "0" * 64},
        {"cut_um": 19.8},
        {"stroke": [18.89, 0.904, 0.6]},
    ):
        monkeypatch.setattr(labels, "CALIBRATIONS", (a_calibration(out, **other),))
        readme, in_folder, record = said()
        assert "the label is not calibrated for these pictures" in readme, other
        assert record == {"angiovue_3mm": None}, other
    # the size of a pixel is compared to a nanometre
    monkeypatch.setattr(labels, "CALIBRATIONS", (a_calibration(out, pixel_um=10.0004),))
    assert said()[2] == {"angiovue_3mm": a_calibration(out, pixel_um=10.0004)}

    monkeypatch.setattr(labels, "CALIBRATIONS", ())
    assert files_of(out) != files_of(harness_set)
    said()
    assert files_of(out) == files_of(harness_set)


def test_run_json_holds_what_every_scan_shares(two_eyes: Path) -> None:
    recorded = read_json(two_eyes / "run.json")
    settings = recorded["settings"]

    as_json = json.dumps(settings, sort_keys=True).encode("utf-8")
    assert recorded["digest"] == hashlib.sha256(as_json).hexdigest()
    assert list(recorded) == ["digest", "settings"]
    rows = pd.read_parquet(two_eyes / "scans.parquet")
    assert set(rows["run"]) == {recorded["digest"]}
    assert settings["format_version"] == 1 and settings["seed"] == "0"
    assert settings["scans_per_scene"] == 2 and settings["eye_digits"] == 5
    assert settings["amount"] == 1.0 and settings["population"] == "healthy"
    assert settings["fixation"] is True and settings["mirror"] is True
    assert settings["fields"] == ["fovea"] and "eyes" not in settings
    assert settings["networks"] == {"given": True, "legacy": False, "flow": False}
    assert settings["truth"] == {"written": True}
    assert settings["params"] == SMALL
    # the preset with all its numbers, with the names of those that the params replaced,
    # and with its forms
    of_device = settings["presets"]["angiovue_3mm"]
    as_plain = json.loads(json.dumps(dataclasses.asdict(SMALL_DEVICE)))
    assert of_device["fields"] == as_plain and of_device["number"] == 0
    assert of_device["digest"] == presets.digest(SMALL_DEVICE)
    assert of_device["replaced"] == sorted(PATTERN)
    assert of_device["slabs"] == list(SLABS)
    assert of_device["forms"] == json.loads(
        json.dumps({**FORMS["angiovue_3mm"], **forms_that_are_off()})
    )
    # the numbers of the randomiser, the number that the preset brings in the place of
    # one of them, with which its scans are drawn, and every policy record with its tag
    assert settings["randomise"] == json.loads(json.dumps(randomise.parameters({})))
    assert list(settings["randomise"]) == list(randomise.PARAMS)
    assert (
        of_device["randomise"]
        == {"motion_shape": MOTION_SHAPE}
        == presets.RANDOMISER["angiovue_3mm"]
    )
    assert {**settings["randomise"], **of_device["randomise"]} == json.loads(
        json.dumps(randomise.parameters({}, SMALL_DEVICE))
    )
    assert list(settings["labels"]["policies"]) == list(labels.POLICIES)
    for name, record in labels.POLICIES.items():
        assert settings["labels"]["policies"][name] == json.loads(
            json.dumps(dataclasses.asdict(record))
        )
        tag = "read on plex_3mm_export" if name == "policy_all" else "start"
        assert settings["labels"]["policies"][name]["tag"] == tag
    assert settings["labels"]["fine"] is False and settings["labels"]["harness"] is True
    assert of_device["policies"] == list(labels.POLICIES)


@pytest.mark.parametrize(
    "other, differing",
    [
        (
            {"params": {**SMALL, "labels": {"policy_thin": {"level": 2.5, "tag": "mine"}}}},
            "labels', 'params",
        ),
        ({"seed": 1}, "seed"),
        ({"scans_per_scene": 3}, "scans_per_scene"),
        ({"amount": 0.5}, "amount"),
        ({"slabs": ["superficial"]}, "presets"),
        ({"mirror": False}, "mirror"),
        ({"params": {**SMALL, "randomise": {"speckle_sd": 0.2}}}, "params', 'randomise"),
        ({"fields": ["fovea", (0.1, 0.0)]}, "fields"),
        ({"eye_digits": 6}, "eye_digits"),
    ],
)
def test_a_command_with_other_settings_is_refused_by_the_digest(
    two_eyes: Path, networks: Path, other: dict[str, Any], differing: str
) -> None:
    before = files_of(two_eyes)

    with pytest.raises(UnusableDirectory, match=rf"they differ in \['{differing}'\]"):
        written(two_eyes, [5], networks, **{"scans_per_scene": 2, **other})

    assert files_of(two_eyes) == before


def test_the_order_in_which_a_params_file_lists_its_entries_is_no_setting(
    networks: Path, tmp_path: Path
) -> None:
    """Two commands for one data set have to share their settings, not the order in
    which their params files list them: the fields of a preset and the policies of the
    labels in another order give the same digest, and the same order of the labels."""
    thick = json.loads(json.dumps(dataclasses.asdict(labels.POLICIES["policy_thick"])))
    mine = {name: {**thick, "tag": "mine"} for name in ("beta", "alpha")}
    one_way = {"presets": {"angiovue_3mm": dict(PATTERN)}, "labels": mine}
    other_way = {
        "labels": dict(reversed(list(mine.items()))),
        "presets": {"angiovue_3mm": dict(reversed(list(PATTERN.items())))},
    }

    one = begun(tmp_path / "out", [3], networks, params=one_way)
    other = begun(tmp_path / "out", [2], networks, params=other_way)

    assert one.run.digest == other.run.digest
    assert list(one.run.policies["angiovue_3mm"]) == list(other.run.policies["angiovue_3mm"])
    assert list(one.run.policies["angiovue_3mm"])[-2:] == ["alpha", "beta"]
    assert one.run.settings["presets"]["angiovue_3mm"]["replaced"] == sorted(PATTERN)


# ----------------------------------------------------------------------------
# the eyes of a data set, and the scene of one
# ----------------------------------------------------------------------------
def test_the_table_of_the_eyes_holds_what_the_networks_say_of_them(
    harness_set: Path, every_preset: Path, off_the_fovea: Path
) -> None:
    eyes = pd.read_parquet(harness_set / "eyes.parquet")
    given = {eye: as_format(tables) for eye, tables in stand_ins().items()}

    assert list(eyes.columns) == [
        "eye",
        "seed",
        "mirrored",
        "fovea_x_mm",
        "fovea_y_mm",
        "disc_x_mm",
        "disc_y_mm",
        "disc_radius_mm",
        "anat_eye_caliber",
        "anat_eye_vein_to_artery",
        "trait_pit_width",
        "scenes",
        "scans",
        "network_nodes",
        "network_segments",
    ]
    assert list(eyes["eye"]) == [0, 1, 2, 3] and list(eyes["seed"]) == ["0", "7", "8", "3"]
    assert list(eyes["fovea_x_mm"]) == [0.0, 0.0, 0.0, 0.1]
    assert list(eyes["fovea_y_mm"]) == [0.0, 0.0, 0.0, -0.2]
    assert set(eyes["disc_x_mm"]) == {4.6} and set(eyes["disc_radius_mm"]) == {0.9}
    # the caliber traits, which every network of the format gives of its eye
    assert set(eyes["anat_eye_caliber"]) == set(eyes["anat_eye_vein_to_artery"]) == {1.0}
    assert eyes["trait_pit_width"].isna().tolist() == [True, False, False, True]
    assert list(eyes["trait_pit_width"][1:3]) == [0.3, 0.35]
    assert list(eyes["scenes"]) == [1] * 4 and list(eyes["scans"]) == [3] * 4
    assert list(eyes["network_nodes"]) == [len(given[eye][0]) for eye in range(4)]
    assert list(eyes["network_segments"]) == [len(given[eye][1]) for eye in range(4)]
    scans = pd.read_parquet(harness_set / "scans.parquet")
    assert list(scans["network_segments"][::3]) == list(eyes["network_segments"])
    # the parameters of the networks, by their digest
    parameters = json.dumps(given[0][2]["parameters"], sort_keys=True).encode("utf-8")
    assert set(scans["network_parameters"]) == {hashlib.sha256(parameters).hexdigest()}
    # the README counts a network once for every scene that was made of it: the eight
    # presets of one eye were given one network, and it says so
    nodes, pieces = sum(eyes["network_nodes"]), sum(eyes["network_segments"])
    readme = sentences((harness_set / "README.md").read_text(encoding="utf-8"))
    assert f"of the 4 scenes have {nodes:,} nodes and {pieces:,} pieces." in readme
    nodes, pieces = len(given[3][0]), len(given[3][1])
    readme = sentences((every_preset / "README.md").read_text(encoding="utf-8"))
    assert "two presets of a field may have been given one: so counted" in readme
    assert f"of the 8 scenes have {8 * nodes:,} nodes and {8 * pieces:,} pieces." in readme
    of_the_eye = pd.read_parquet(every_preset / "eyes.parquet")
    assert list(of_the_eye["scenes"]) == [8]
    assert list(of_the_eye["network_nodes"]) == [8 * nodes]
    readme = sentences((off_the_fovea / "README.md").read_text(encoding="utf-8"))
    assert "The network of the one scene of this data set has " in readme
    readme = sentences((harness_set / "README.md").read_text(encoding="utf-8"))
    assert "The four files of the network of every scene are in `networks/`." in readme
    # the columns that follow a name of the description, as the data dictionary lists them
    described = sentences((harness_set / "DATA_DICTIONARY.md").read_text(encoding="utf-8"))
    assert (
        "of the networks: this data set has `anat_eye_caliber`, `anat_eye_vein_to_artery` "
        "and `trait_pit_width`." in described
    )
    described = sentences((every_preset / "DATA_DICTIONARY.md").read_text(encoding="utf-8"))
    assert (
        "of the networks: this data set has `anat_eye_caliber` and "
        "`anat_eye_vein_to_artery`." in described
    )
    # what a network says of its eye is in the units of the model that made it: the
    # head of the data dictionary says so, and the two columns say the rule and where
    # the names of the package are explained
    assert (
        "Lengths are mm in the tables, and um where the name of a column or the unit of a "
        "label says so. What a network says of its eye, in the columns `anat_<name>` and "
        "`trait_<name>` of `eyes.parquet`, is in the units of the model that made the "
        "network, as those two columns say below." in described
    )
    of_column = {column.name: column.meaning for column in dataset.TABLES["eyes.parquet"][1]}
    assert f"| `anat_<name>` | number | | {of_column['anat_<name>']} |" in described
    assert f"| `trait_<name>` | number | | {of_column['trait_<name>']} |" in described
    assert "Lengths are mm, and what is no length has no unit." in of_column["anat_<name>"]
    for name in interchange.CALIBER_TRAITS:
        assert f"anat_eye_{name}" in of_column["anat_<name>"], name
    assert (
        "The function `anatomy` of the module vivarium_eye_vessels.retina.plexus explains "
        "each name." in of_column["anat_<name>"]
    )
    # every trait that the growth engine draws for an eye stands in that explanation,
    # and the units of the lengths and of the ratios with it
    engine = sentences(plexus.anatomy.__doc__ or "")
    for name in plexus.eye_anatomy(GROWN_EYE)["eye"]:
        assert f"``{name}``" in engine, name
    assert "``faz_radius`` (mm)" in engine and "``h_macula`` (mm," in engine
    assert "``cup_rel`` (the radius of the cup in disc radii)" in engine
    assert (
        "lengths in um and not in mm, angles in degrees, a blood flow in uL per minute, "
        "and factors and a share of a turn without a unit. The class `Layers` of the "
        "module vivarium_eye_vessels.retina.layers explains each name with its unit."
        in of_column["trait_<name>"]
    )
    of_layers = sentences(layer_model.Layers.__doc__ or "")
    for said in (
        "``t_crit`` (um,",
        "``pit_floor`` (um ",
        "``outer_centre`` (um,",
        "``lumen`` (um,",
        "``free_zone`` (um,",
        "``hump_shift_inferior`` (degrees,",
        "``blood_flow`` (uL per minute)",
        "``ring_phase`` (0 to 1,",
    ):
        assert said in of_layers, said
    assert set(layer_model.TRAITS) == {
        *("pit_width", "layer_scale", "nfl_scale", "density"),
        *(f"density_bed_{bed}" for bed in range(4)),
        *("t_crit", "pit_floor", "outer_centre", "lumen", "free_zone"),
        *("hump_shift_superior", "hump_shift_inferior", "blood_flow", "ring_phase"),
    }


def test_the_scene_of_an_eye_is_the_scene_of_a_run(two_eyes: Path, networks: Path) -> None:
    """``scene_of`` gives the scene that a run builds for an eye, a field and a preset:
    its centre is that of the row, and the scan of the seed of the row, as the
    randomiser draws it, is the picture of the data set."""
    row = read_json(two_eyes / "scans" / f"{scan_ids([1], 2)[1]}.json")

    made, described = dataset.scene_of(1, "fovea", SMALL_DEVICE, networks=networks)

    assert made.preset == SMALL_DEVICE
    assert made.grid.centre_mm == (row["centre_x_mm"], row["centre_y_mm"])
    counted = [name for name in made.counts if name in row]
    assert len(counted) == 6 and "segments_in_field" in counted
    assert {name: made.counts[name] for name in counted} == {
        name: row[name] for name in counted
    }
    drawn = randomise.draw(SMALL_DEVICE, int(row["seed"]))
    shot = acquire.acquire(made, int(row["seed"]), drawn)
    for slab in SLABS:
        in_file = picture_of(two_eyes / "images" / slab / f"{row['id']}.png")
        assert np.array_equal(shot.images[slab], in_file), slab
    assert row["plateau_gain"] == shot.record["plateau_gain"]
    assert row["lumen_fraction_deep"] == shot.record["counts"]["lumen_fraction"]["deep"]
    # the description is the caller's own: a plain copy of what the scene holds
    assert described["seed"] == 7 and described["anat"]["fovea"] == [0.0, 0.0]
    assert type(described) is dict and type(described["field"]) is dict
    described["anat"]["fovea"][0] = 9.0
    assert made.meta["anat"]["fovea"] == [0.0, 0.0]
    # another seed of the data set is another offset, and so another scene
    other, _ = dataset.scene_of(1, "fovea", SMALL_DEVICE, seed=1, networks=networks)
    assert other.grid.centre_mm != made.grid.centre_mm


def test_what_is_no_scene_is_refused_by_name(networks: Path) -> None:
    for arguments, said in (
        (([1, 2], "fovea", SMALL_DEVICE), "The eye of a scene is one whole number"),
        ((1, ["fovea", "disc"], SMALL_DEVICE), "A scene is that of one field of view"),
        ((-1, "fovea", SMALL_DEVICE), "The eye of a scene is one whole number"),
        (("1-2", "fovea", SMALL_DEVICE), "The eye of a scene is one whole number"),
        ((1, "macula", SMALL_DEVICE), "A field is one of \\['fovea', 'disc', 'temporal'\\]"),
        ((1, "fovea", "angiovue_3mm"), "a preset of presets.PRESETS"),
        ((1, "fovea", dataclasses.replace(SMALL_DEVICE, name="mine")), "got 'mine'"),
        ((1, "temporal", PRESETS["plex_6mm"]), "The field 'temporal' is offered"),
        ((1, "fovea", preset("plex_6mm", a_scans=2000, b_scans=2000)), "Field 'a_scans'"),
    ):
        with pytest.raises(ValueError, match=said):
            dataset.scene_of(*arguments, networks=networks)
    with pytest.raises(ValueError, match="seed"):
        dataset.scene_of(1, "fovea", SMALL_DEVICE, seed=-1, networks=networks)
    with pytest.raises(ValueError, match="fixation takes True or False"):
        dataset.scene_of(1, "fovea", SMALL_DEVICE, networks=networks, fixation=1)
    with pytest.raises(ValueError, match="takes the sections .* got \\['presets'\\]"):
        dataset.scene_of(1, "fovea", SMALL_DEVICE, networks=networks, params=SMALL)
    with pytest.raises(ValueError, match="are for an eye that is grown"):
        dataset.scene_of(
            1, "fovea", SMALL_DEVICE, networks=networks, params={"plexus": {"max_steps": 9}}
        )
    with pytest.raises(DatasetError, match="no network of eye 9 in the field 'fovea'"):
        dataset.scene_of(9, "fovea", SMALL_DEVICE, networks=networks)
    with pytest.raises(DatasetError, match="carries no solved flow"):
        dataset.scene_of(1, "fovea", SMALL_DEVICE, networks=networks, flow=True)
    # the field of the preset as it stands is three times the field of the little eye
    with pytest.raises(DatasetError, match="Eye 1, field 'fovea', preset 'angiovue_3mm'"):
        dataset.scene_of(1, "fovea", PRESETS["angiovue_3mm"], networks=networks)


# ----------------------------------------------------------------------------
# a run that grows its eyes
# ----------------------------------------------------------------------------
# The growth engine on a coarse plexus, on which an eye is grown in a few seconds, and
# the params of a run that grows its eye: an eye of that plexus with the older capillary
# bed, which a run builds where its params say so, and the small pattern in the place of
# that of a preset that carries no notice.
COARSE_PLEXUS = {"h": 0.4, "h_macula": 0.3, "h_coarse": 1.0}
GROWN_EYE = 5
WITHOUT_SIDE_TREES = {"side_trees": 0}
GROWN: dict[str, Any] = {
    "plexus": COARSE_PLEXUS,
    "capillaries": WITHOUT_SIDE_TREES,
    "presets": {"plex_3mm": dict(PATTERN)},
}
ASKED_OF_A_GROWN_EYE = [
    "--eyes",
    str(GROWN_EYE),
    "--presets",
    "plex_3mm",
    "--fields",
    "fovea",
]


def test_a_run_without_networks_grows_its_eye_and_makes_its_network(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A run that is given no networks grows its eyes. The growth engine of the package
    grows the eye of the number that is asked for, its capillary model makes the network
    of the field of the scene, without a solve of the flow, and the instrument scans
    that network: by the command and by the function, and the scene of an eye that is
    asked for by itself is the scene of the run. Nothing stands in for the engine or for
    the generator here: one eye of a coarse plexus, and one scan of 100 A-scans over
    1 mm. Nothing of the pictures is measured, but that there are pictures. The params
    ask for the older capillary bed, without side trees; the test of an eye with them
    stands below.

    The data set of such a run holds the truth in depth of its eye, as one of networks
    that are given does: the four files of the network that the run made, the truth
    volume of the scene, which is the rule of the tubes applied to those files, the
    cells of the instrument and what the scan could show. The numbers of the row of the
    scene are those of the files, the lines of code of the README on the truth run as
    they are written, and what the data dictionary says of the pathway of a piece holds
    of the network of a grown eye.

    What such a data set says of itself is held as it is written: that the number of its
    eye is its seed, with which parameters eye and network were made, by which rule the
    network draws the vessels of the eye, where the finding is from that slabs without
    a solved flow are fuller than real ones, how many of its pieces are longer than a
    label takes a piece to be, and the units of what the table of the eyes holds. Its
    README names sections of the documents of the package for what the model of the
    vessels is known to miss and for what its numbers rest on: each is held against the
    document, by its heading and by what the README says that it holds."""
    out = tmp_path / "out"
    asked = [str(out), *ASKED_OF_A_GROWN_EYE]
    asked += ["--params", str(a_params_file(tmp_path, GROWN))]

    result = CliRunner().invoke(dataset.main, asked)

    assert result.exit_code == 0, result.output
    dataset.check_dictionary(out)
    (scan,) = scan_ids([GROWN_EYE], 1, number=4)
    row = read_json(out / "scans" / f"{scan}.json")
    assert (row["eye"], row["field"], row["preset"]) == (GROWN_EYE, "fovea", "plex_3mm")
    # the network that was scanned is one of the exchange format, of the field of the
    # scene in the eye of that seed: drawn vessels and capillaries of three beds, and
    # no flow
    kept = interchange.load(out / "networks" / scan.removesuffix("_s000"))
    interchange.validate(*kept)
    nodes, segments, meta, _ = kept
    assert meta["seed"] == GROWN_EYE and meta["field"]["side"] == PATTERN["field_mm"]
    assert meta["field"]["centre"] == [row["centre_x_mm"], row["centre_y_mm"]]
    assert (row["network_nodes"], row["network_segments"]) == (len(nodes), len(segments))
    drawn = np.isin(segments["role"], interchange.TREE_ROLES)
    capillary = segments["kind"].to_numpy() == interchange.CAPILLARY
    assert 100 < drawn.sum() < 2000 < capillary.sum()
    assert {1, 2, 3} <= set(segments["bed"].to_numpy()[capillary])
    assert meta["flow"]["solved"] is False and row["flow_solved"] is False
    assert bool(np.isnan(segments["speed"]).all())
    assert row["segments_without_speed"] == row["segments_in_field"] > 5000
    # the data set holds the truth in depth of its grown eye, as every data set of
    # networks of the format does: the four files of the network that the run made, the
    # truth volume of its scene, the cells of the instrument and the row of the scene,
    # and what its scan could show
    settings = read_json(out / "run.json")["settings"]
    assert settings["networks"] == {"given": False, "legacy": False, "flow": False}
    assert settings["truth"] == {"written": True}
    (of_scene,) = scene_rows(out)
    prefix = of_scene["scene"]
    assert prefix == row["scene"] == scan.removesuffix("_s000")
    for folder, held in (
        ("networks", [f"{prefix}{end}" for end in NETWORK_ENDS]),
        ("truth", [f"{prefix}.npz"]),
        ("cells", [f"{prefix}.npz"]),
        ("scenes", [f"{prefix}.json"]),
        ("shown", [f"{scan}.npz"]),
    ):
        assert sorted(path.name for path in (out / folder).iterdir()) == sorted(held)
    # the truth file is the rule of the tubes applied to the network of the files, on the
    # A-scans of the scene and on the standard depth axis: drawn again from the four
    # files it is the file to the byte, turned for an eye that is written as a left
    # eye; it is of one mind, and its digest and its numbers are those of its row
    in_truth = arrays_of(out / "truth" / f"{prefix}.npz")
    centre = (of_scene["centre_x_mm"], of_scene["centre_y_mm"])
    again = truth.volume(*kept, centre, of_scene["field_mm"], of_scene["a_scans"])
    as_written = truth.flipped(again) if of_scene["mirrored"] else again
    assert list(as_written) == list(in_truth) == list(truth.VOLUMES["truth"])
    for name, array in in_truth.items():
        assert as_written[name].dtype == array.dtype, name
        assert np.array_equal(as_written[name], array), name
    truth.check(in_truth, segments)
    assert of_scene["truth_sha256"] == sha256_of(in_truth)
    assert (of_scene["first_cell"], of_scene["cells"]) == (truth.FIRST_CELL, truth.CELLS)
    assert (of_scene["a_scans"], of_scene["pitch_um"], of_scene["lines"]) == (100, 10.0, 4)
    for name, value in truth.measures(*kept, in_truth, centre, of_scene["field_mm"]).items():
        in_row = of_scene[name]
        if name in ("lumen_units_by_bed_and_layer", "voxels_drawn_and_beds_by_layer"):
            in_row = json.loads(in_row)
        assert in_row == value or (in_row is None and math.isnan(value)), name
    # the vessels of the grown eye that lie through each other are counted on the graph
    # of the network of the files, by the rules with which the capillary beds are
    # measured. The network of a grown eye is of the field of its scene, so the two
    # numbers of the row are those that the measures of the beds give of the network
    through = truth.through_each_other(nodes, segments, meta, centre, of_scene["field_mm"])
    assert through == {name: of_scene[name] for name in through}
    of_the_beds = capillary_anatomy.network(*kept)
    crossed = capillary_anatomy.crossings_without_a_junction(of_the_beds)
    assert of_scene["pairs_through_each_other"] == int(crossed["at_one_depth"].sum())
    assert of_scene["length_mm_in_drawn_lumen"] == pytest.approx(
        capillary_anatomy.inside_drawn_lumens(of_the_beds)["made_mm"], rel=1e-9
    )
    assert of_scene["pairs_through_each_other"] > 0
    listed = truth.crossings(nodes, segments, meta, in_truth)
    assert len(listed) == of_scene["crossings"] == len(of_scene["crossing_rows"])
    assert len(pd.read_parquet(out / "crossings.parquet")) == len(listed)
    assert list(pd.read_parquet(out / "scenes.parquet")["scene"]) == [prefix]
    # it holds the lumen of the beds that the capillary model grew, each drawn by itself
    lumen = in_truth["lumen"]
    assert lumen.shape == (truth.CELLS, 100, 100)
    assert of_scene["voxels_lumen"] == int((lumen > 0).sum()) > 5000
    assert min(of_scene[f"lumen_mm3_bed{bed}"] for bed in (1, 2, 3)) > 0.0
    assert 0.0 < of_scene["lumen_mm3_capillary"] < of_scene["lumen_mm3"]
    # the cells of the instrument and what the scan could show lie on the grid of the
    # truth. The scan did not move, so the lines of code of the README on the truth run
    # as they are written, in the directory of the data set: the truth file is the one
    # of its row, the label of a slab is made of the cells of the scene, and nearly all
    # of the hard label lies where the scan could have shown flow
    assert row["a_scans_displaced"] == 0 and row["voxels_shown_outside_axis"] == 0
    assert arrays_of(out / "cells" / f"{prefix}.npz")["cover"].shape == (
        truth.CELLS,
        400,
        400,
    )
    could = arrays_of(out / "shown" / f"{scan}.npz")["shown"]
    assert could.shape == lumen.shape
    assert 0 < int(could.sum(dtype=np.int64)) == row["voxels_shown"]
    by_the_readme: dict[str, Any] = {}
    with monkeypatch.context() as patch:
        patch.chdir(out)
        exec("\n".join(lines_on_the_truth(out)), by_the_readme)
    assert by_the_readme["same"] and by_the_readme["scan"]["id"] == scan
    assert by_the_readme["lumen_mm3"] == pytest.approx(of_scene["lumen_mm3"], rel=1e-12)
    # the lines on the crossings run whatever crossings lie in the field, in so small
    # a field at the fovea none or few; and the one scan did not move, so the README
    # gives no lines for a scan that moved
    assert by_the_readme["kinds_there"].shape == (truth.CELLS, len(listed))
    assert len(blocks_on_the_truth(out)) == 1
    in_label_file = arrays_of(out / "labels" / f"{scan}.npz")
    of_slab = in_label_file[f"lumen_{by_the_readme['slab']}"]
    assert np.abs(by_the_readme["label"] - of_slab).max() < 1e-6 and of_slab.max() > 0.5
    hard = in_truth["vessel"] > 0
    assert by_the_readme["not_shown"].sum() < 0.1 * hard.sum()
    of_depth = of_the_truth(out)
    assert of_depth.startswith(
        "For every scene this data set holds the network of its vessels (`networks/`) and "
        "a truth volume (`truth/`): for every voxel of the field how much of it is lumen, "
        "and the kind, the bed, the calibre and the piece of the widest vessel in it. The "
        "volume is drawn from the network as tubes in space, by one rule, and from "
        "nothing else. There is 1 scene."
    )
    assert (
        "The eyes have faults of depth, and the truth shows them as they are; none is "
        "mended." in of_depth
    )
    # and it says which faults the grown eye has, in the numbers of the row of its scene:
    # the superficial capillaries of this eye reach below the inner plexiform layer, and
    # vessels of it cross with their lumens through each other
    assert said_of_voxels_and_vessels([of_scene]) in of_depth
    by_vessel = np.array(json.loads(of_scene["voxels_drawn_and_beds_by_layer"]))
    assert by_vessel.sum() == of_scene["voxels_lumen"] and by_vessel[2, 4:].sum() > 100
    # a drawn vessel of the truth is a kept segment of the node table or a stem, and
    # the network of a grown eye has both: the first row of that table holds the voxels
    # whose piece is of either role, counted here from the files, and pieces of each
    # role have some of them
    role = segments["role"].to_numpy()
    assert set(role[drawn]) == set(interchange.TREE_ROLES) and len(set(role[drawn])) == 2
    with_lumen = in_truth["lumen"] > 0
    of_voxel = in_truth["piece"][with_lumen]
    in_layers = np.bincount(in_truth["layer"][with_lumen][drawn[of_voxel]], minlength=12)
    assert by_vessel[0].tolist() == in_layers.tolist()
    for of_the_tree in interchange.TREE_ROLES:
        assert (role[of_voxel] == of_the_tree).any(), of_the_tree
    # a row of the table of beds by layers is the bed drawn by itself: its capillaries
    # with the arterioles and venules that carry its label, which a grown eye has and
    # which are no drawn vessels, and for bed 1 every drawn artery and vein as well
    assert (
        "Every row holds the capillaries, the arterioles and the venules that carry the "
        "label of its bed, and the row of bed 1 holds every drawn artery and vein as well."
    ) in of_depth
    wide_and_not_drawn = segments[~drawn & ~capillary]
    assert len(wide_and_not_drawn) > 0 and set(wide_and_not_drawn["kind"]) == {1, 2}
    assert set(wide_and_not_drawn["bed"]) <= {0, 1, 2, 3, 4}
    assert set(segments["bed"].to_numpy()[drawn]) == {1}
    # what the data dictionary says of the pathway of a piece is read from its sentence
    # and holds of the network of a grown eye: only a piece of the roles that the
    # sentence names belongs to a pathway, and not every piece of those roles does
    of_pathway = rows_of_the_dictionary(out)["networks/<prefix>_segments.parquet"]["pathway"]
    named = re.search(r"which a piece of the roles (\d+) to (\d+) may", of_pathway[-1])
    assert named, of_pathway[-1]
    first_role, last_role = (int(number) for number in named.groups())
    assert (first_role, last_role) == (
        interchange.PATHWAY_ROLES[0],
        interchange.PATHWAY_ROLES[-1],
    )
    of_those = segments["role"].between(first_role, last_role).to_numpy()
    pathway = segments["pathway"].to_numpy()
    assert (pathway[~of_those] == -1).all() and (pathway[of_those] >= -1).all()
    assert (pathway[of_those] == -1).any() and (pathway[of_those] >= 0).any()
    # the eye is the eye of the growth engine: its landmarks and its traits
    anat = plexus.eye_anatomy(GROWN_EYE, COARSE_PLEXUS)
    assert meta["anat"]["disc"] == pytest.approx(list(anat["disc"]))
    assert meta["anat"]["eye"] == pytest.approx(anat["eye"])
    eyes = pd.read_parquet(out / "eyes.parquet")
    assert list(eyes["seed"]) == [str(GROWN_EYE)]
    assert float(eyes["anat_eye_caliber"][0]) == pytest.approx(anat["eye"]["caliber"])
    # the network of a scene, which every run writes, says how its eye was made
    made_of = meta["provenance"]
    assert made_of["seed"] == GROWN_EYE and made_of["development_complete"] is True
    assert made_of["step"] > 100 and made_of["developmental_time_days"] > 100.0
    assert {name: made_of["plexus_parameters"][name] for name in COARSE_PLEXUS} == (
        COARSE_PLEXUS
    )
    assert made_of["plexus_parameters"]["max_steps"] == plexus.PARAMS["max_steps"]
    assert made_of["geometry_parameters"] == from_a_json_file(geometry.parameters())
    assert made_of["package_version"] == provenance.package_version()
    # every slab has its picture, none of one grey, and the scan has all its labels
    for slab in PRESETS["plex_3mm"].slabs:
        picture = picture_of(out / "images" / slab / f"{scan}.png")
        assert picture.shape == (100, 100) and len(np.unique(picture)) > 16, slab
    with np.load(out / "labels" / f"{scan}.npz") as arrays:
        assert len(arrays.files) == 59
        assert 0.0 < float(arrays["lumen_superficial"].mean()) < 1.0
    # the data set says where its eye comes from: that its number is its seed, with
    # which parameters eye and network were made, and by which rule the network draws
    # the vessels of the eye
    text = (out / "README.md").read_text(encoding="utf-8")
    readme = sentences(text)
    assert meta["drawn"]["rule"] == "stems" and meta["drawn"]["rows_kept"] > 1000
    assert row["network"]["drawn"] == meta["drawn"]
    assert (
        "and under `drawn` there, where the description says it, by which rule the network "
        "draws the arterioles and venules of the eye, with what the rule kept of them."
        in dataset.other_files()["scans/<id>.json"]
    )
    # the rules that the package has are those that a README knows by their names
    in_the_package = set(re.findall(r'"rule": "([^"]+)"', inspect.getsource(wiring)))
    assert in_the_package == set(dataset._DRAWN_BY_THE_RULE)
    assert in_the_package == {"stems", "every row", "stems with side trees"}
    assert (
        "The eye of this data set was grown by the growth engine of the package from its "
        "number, which is its seed, and the network of its one scene was made by the "
        "capillary model of the package. The growth engine, the vessel geometry, the "
        "layer model and the capillary model ran with the defaults of the package, but "
        "for the values that the params of the run give for the growth engine "
        "(`plexus`) and the capillary model (`capillaries`), which `dataset.json` holds "
        "under `params`. A network draws the "
        "arterioles and venules of its eye by the rule `stems` of the capillary model: it "
        "keeps the wider vessels as they are and lets every thinner vessel that leaves "
        "one of them end in a short stem. The row of a scan in `scans/` says how much of "
        "its eye the rule kept (under `network`, and `drawn` there). The network has "
        f"{len(nodes):,} nodes and {len(segments):,} pieces. The four files of the "
        "network of every scene are in `networks/`. The description of each holds the "
        "parameters with which the network was made, those of the layer model and of "
        "the capillary model under `parameters`, and those of the growth engine and of "
        "the vessel geometry, with which its eye was made, under `provenance`." in readme
    )
    assert set(meta["parameters"]) == {"layers", "fields"}
    # no vessel is dimmed for slow blood. That slabs are then fuller than real ones is
    # the first of the known misses, a finding on networks that stood in for those of a
    # capillary model: of the networks of this data set the README does not say it as
    # a fact, but where it is from, and what was measured once on networks of the
    # capillary model of the package, which are not those of this data set: the share of
    # vessel pixels under one preset, with its numbers, the real scans and their set
    assert sentences(section(text, "The flow")) == (
        "The networks of this data set carry no solved flow (`flow_solved` is false in "
        "every row): every vessel is rendered as if its blood were fast, with its full "
        "signal. On networks that stood in for those of a capillary model the slabs of a "
        "3 mm field then held more vessel than real ones do (the first of the 22 points "
        "above). On networks of the capillary model of the package that was measured "
        "once, and not on those of this data set: in 24 scans of eight eyes under "
        "`plex_3mm`, in a field of 3 mm at the fovea, on 6 December 2026, the share of "
        "vessel pixels by the fixed rule of the measures was 0.32, 0.41 and 0.09 in the "
        "superficial slab, the slab of the whole retina and the deep slab, in the median "
        f"of the pictures, against 0.29, 0.32 and 0.07 in 79 real scans of {AROMA}. That "
        "is higher in every slab, and in each within two of the robust standard "
        "deviations of the real scans (in the repository of the package, "
        "`docs/validation.md`, section 7.8, has the measurement row by row)."
    )
    assert "fuller than real ones" not in readme
    # (the first of the 22 points, which stand above the section on the flow)
    first = dataset.KNOWN_MISSES[0]
    assert "the slabs of a 3 mm field hold more vessel than real ones do" in first
    assert len(dataset.KNOWN_MISSES) == 22
    assert f"1. {first} 2. " in sentences(section(text, "What the pictures are not"))
    assert text.index("## What the pictures are not") < text.index("## The flow")
    said = read_json(out / "dataset.json")
    assert said["networks"]["given"] is False and said["networks"]["flow"] is False
    assert said["networks"]["drawn"] == [meta["drawn"]]
    assert said["params"] == GROWN
    assert (
        "differ in their bottoms alone, as `superficial`, `all` and `retina` of `plex_3mm` "
        "do, have it when nothing that a picture shows lies between their bottoms" in readme
    )
    # the offset of the scene is cut at its bound alone, and the network made about it
    assert (
        "each cut at 0.3 mm; the network of a scene is made about the centre that holds "
        "its offset." in readme
    )
    # how many of its pieces are longer than a label takes a piece to be
    assert 0 < row["segments_over_15um"] < row["segments_in_field"]
    assert (
        f"{row['segments_over_15um']:,} of the {row['segments_in_field']:,} pieces of the "
        "one scene of this data set are longer than 15 um in space (`segments_over_15um` "
        "of a row, among its `segments_in_field`): a label takes the slab of a piece from "
        "the depth cells at its middle, which a longer piece leaves along its course."
        in readme
    )
    # what the model of the vessels itself is known to miss stands in the documents of
    # the package, under the headings that the README names
    are_not = sentences(section(text, "What the pictures are not"))
    assert (
        "one model of the vessels, that of the growth engine and of the capillary model "
        "of the package, and of one model of the instrument" in are_not
    )
    assert "The last was found on eyes that the package grew: 24 scans of eight" in are_not
    assert "has it row by row). None was measured again for this data set." in are_not
    assert are_not.endswith(
        "What the vessels themselves are known to miss is not among these "
        "points. In the repository of the package, `docs/model.md`, section 10, lists the "
        "known differences from real eyes, those of the arterioles and venules and those of "
        "the capillary beds of a field, and "
        "`docs/validation.md`, section 3.9, has what was measured on the beds, row by row."
    )
    # (a list of the arterioles and venules, then one of the beds under a heading of
    # its own; and tables with a row for every number that was measured)
    known = said_in("model.md", "## 10. Known differences from real eyes")
    of_the_trees, of_the_beds = known.split("### The capillary beds of a field")
    assert "1. **The optic disc.**" in of_the_trees and "1. **" in of_the_beds
    assert "| Row | Number | Tolerance |" in said_in("validation.md", "### 3.9 The capillary")
    # and what the numbers of the vessels rest on, with what the document of the model
    # says of the numbers of the capillary beds and of the test parts of real label sets
    seen = sentences(section(text, "What the pictures have seen of test data"))
    assert seen.endswith(
        "The eyes of this data set and their networks were made with numbers of their "
        "own: those of the growth engine, of the vessel geometry, of the layer model and "
        "of the capillary model of the package. What they rest on is said in the "
        "documents of the package (in the repository of the package, `docs/model.md`; "
        "`docs/validation.md`, section 1, has the real data and their terms). Of the "
        "numbers of the capillary beds `docs/model.md`, section 12.13, says that none "
        "leans on a test part of a real label set, not on the test folder of ROSE-1, not "
        "on the regions 31 to 55 of the traced regions of Giarratano et al. 2020, and "
        "not on OCTA-500."
    )
    set_on = said_in("model.md", "### 12.13 The beds and their prototype")
    assert (
        "No number leans on a test part of a real label set: not on the test folders of "
        "ROSE-1, not on regions 31 to 55 of those tracings, and not on OCTA-500." in set_on
    )
    assert "the tracings of Giarratano et al. 2020" in set_on
    reference = said_in("validation.md", "## 1. The reference data")
    assert "**Data whose terms restrict it: ROSE.**" in reference
    # the documents of the package are named by their places in its repository: the
    # two documents of the data set hold no place of the machine, no address of a
    # repository and no commit
    recorded = provenance.package_version()
    for name in ("README.md", "DATA_DICTIONARY.md"):
        document = (out / name).read_text(encoding="utf-8")
        source = Path(dataset.__file__).resolve().parents[2]
        for place in (tmp_path, source, REPOSITORY, Path.cwd()):
            assert str(place) not in document, (name, place)
        assert not re.search(r"https?://|github|gitlab|\.git\b", document), name
        if "+" in recorded:
            assert recorded.split("+")[1] not in document, name
    real = sentences(section(text, "The real data behind the numbers"))
    assert real.endswith(
        "These are the sets behind the numbers of the instrument and of its labels. What "
        "the numbers of the eyes and of their networks rest on is in the documents of "
        "the package, as the section before this one says."
    )
    # the traits of the eye in the table of the eyes are those of the growth engine and
    # of the layer model, in the units in which the two modules give them: a length of
    # the layer model is in um, which the data dictionary says of such a column
    assert [name for name in eyes.columns if name.startswith(("anat_", "trait_"))] == [
        "anat_cup_radius",
        *(f"anat_eye_{name}" for name in anat["eye"]),
        *(f"trait_{name}" for name in layer_model.TRAITS),
    ]
    assert float(eyes["anat_cup_radius"][0]) == pytest.approx(anat["cup_radius"])
    assert (
        float(eyes["anat_eye_rim_vessels_planned"][0]) == anat["eye"]["rim_vessels_planned"]
    )
    of_layers = layer_model.Layers.of_seed(GROWN_EYE, COARSE_PLEXUS).traits
    for name, trait in of_layers.items():
        assert float(eyes[f"trait_{name}"][0]) == pytest.approx(trait, rel=1e-9), name
    assert 4.0 < float(eyes["trait_lumen"][0]) < 10.0
    assert 30.0 < float(eyes["trait_t_crit"][0]) < 80.0
    assert 0.1 < float(eyes["anat_eye_faz_radius"][0]) < 1.0

    # the function takes the same run without networks, and finds nothing left to make
    before = files_of(out)
    dataset.write_dataset(out, [GROWN_EYE], ["plex_3mm"], ["fovea"], params=GROWN)
    assert files_of(out) == before
    # and the scene of the eye in memory is the scene of the run
    made, described = dataset.scene_of(
        GROWN_EYE,
        "fovea",
        preset("plex_3mm", **PATTERN),
        params={"plexus": COARSE_PLEXUS, "capillaries": WITHOUT_SIDE_TREES},
    )
    assert made.grid.centre_mm == (row["centre_x_mm"], row["centre_y_mm"])
    assert made.counts["segments_in_field"] == row["segments_in_field"]
    assert described["seed"] == GROWN_EYE and described["drawn"] == meta["drawn"]
    assert described["provenance"] == made_of


def from_a_json_file(value: Any) -> Any:
    """A value as a JSON file gives it back: tuples as lists."""
    return json.loads(json.dumps(value))


@pytest.mark.parametrize("section", ["plexus", "geometry", "layers", "capillaries"])
def test_a_name_that_a_model_of_the_eye_does_not_have_is_refused_before_a_run_begins(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, section: str
) -> None:
    """The sections of the params that are for an eye are asked of the growth engine,
    the vessel geometry, the layer model and the capillary model before a run begins.
    A name that its model does not have is an error of the arguments, by the function,
    by the command and for the scene of an eye: no eye is grown, and nothing is made."""
    generator = Generator(monkeypatch)
    params = {**GROWN, section: {**GROWN.get(section, {}), "no_such_name": 1.0}}
    out = tmp_path / "out"
    said = f"Section '{section}' of the params: Unknown parameters"

    with pytest.raises(ValueError, match=said):
        dataset.write_dataset(out, [GROWN_EYE], ["plex_3mm"], ["fovea"], params=params)
    with pytest.raises(ValueError, match=said):
        dataset.scene_of(
            GROWN_EYE, "fovea", PRESETS["plex_3mm"], params={section: params[section]}
        )
    asked = [
        str(out),
        *ASKED_OF_A_GROWN_EYE,
        "--params",
        str(a_params_file(tmp_path, params)),
    ]
    result = CliRunner().invoke(dataset.main, asked)

    assert result.exit_code == 2 and said in sentences(result.output)
    assert not out.exists() and generator.asked == []


OF_ANOTHER_KIND = (
    "a value of the params is of another kind than the models of the eye take, as text "
    "is where a number stands, and they cannot compute with it"
)


@pytest.mark.parametrize(
    "of_the_eye, said",
    [
        (
            {"capillaries": {**WITHOUT_SIDE_TREES, "stem_piece": 0.0}},
            r"Eye 5: Parameter 'stem_piece' of the capillary beds is a length above 0 mm",
        ),
        (
            {"capillaries": {**WITHOUT_SIDE_TREES, "life": [30, 12]}},
            r"Eye 5, field 'fovea', preset 'plex_3mm': The rules 'life' and 'room_least', "
            r"'room_most' of a tip hold the least and then the greatest; got \(30, 12\)",
        ),
        (
            {"plexus": {**COARSE_PLEXUS, "h": "wide"}},
            rf"Eye 5: {OF_ANOTHER_KIND} \(.*'str'.*\); the values for the eye stand in "
            r"the section 'plexus'\.",
        ),
        (
            {"geometry": {"q_min": "wide"}},
            rf"Eye 5: {OF_ANOTHER_KIND} \(.*\); the values for the eye stand in the "
            r"sections 'plexus' and 'geometry'\.",
        ),
    ],
)
def test_a_value_that_only_a_build_refuses_ends_a_run_in_one_sentence(
    tmp_path: Path, of_the_eye: dict[str, dict[str, Any]], said: str
) -> None:
    """A value that the parameters of a model take and that the growth of an eye, its
    geometry, its plan or the build of a field refuses is found when the eye is grown,
    with the growth engine and the capillary model of the package: the run ends there
    with a sentence that names the eye or the scene, by the function and by the command,
    which prints that sentence and no more. So does a value of another kind than a model
    takes, which the growth engine and the vessel geometry do not ask of their
    parameters: text where a number stands. What the run wrote before stays. Of the
    capillary beds these are values that the door of the parameters of a field takes,
    because only a build finds them: a piece of a stem that is no length, which the plan
    of the eye refuses, and a life of a tip whose least lies above its greatest, which
    the growth of a bed refuses. The sentence names the sections of the params that give
    values, and not the side trees that a run asks for by itself."""
    params = {"plexus": COARSE_PLEXUS, "presets": GROWN["presets"], **of_the_eye}
    out = tmp_path / "out"

    with pytest.raises(DatasetError, match=said):
        dataset.write_dataset(out, [GROWN_EYE], ["plex_3mm"], ["fovea"], params=params)
    assert sorted(path.name for path in out.iterdir()) == ["run.json"]
    asked = [str(tmp_path / "by_command"), *ASKED_OF_A_GROWN_EYE]
    result = CliRunner().invoke(
        dataset.main, [*asked, "--params", str(a_params_file(tmp_path, params))]
    )

    assert result.exit_code == 1 and isinstance(result.exception, SystemExit)
    assert re.fullmatch(f"Error: {said}.*", sentences(result.output))
    assert "Traceback" not in result.output


# ----------------------------------------------------------------------------
# what a run is not made with
# ----------------------------------------------------------------------------
def of_preset(**fields: Any) -> dict[str, Any]:
    """Arguments of a run whose params replace fields of its preset."""
    return {"params": {"presets": {"angiovue_3mm": fields}}}


def of_the_matched(**fields: Any) -> dict[str, Any]:
    """Arguments of a run of the preset that has gaps, whose params replace its fields."""
    name = "plex_3mm_matched"
    return {"presets": [name], "params": {"presets": {name: fields}}}


def of_policies(**policies: Any) -> dict[str, Any]:
    """Arguments of a run whose params give policies of the labels."""
    return {"params": {**SMALL, "labels": policies}}


A_POLICY = {"slab": "all", "kinds": [1]}
NOT_TAKEN = [
    ({"presets": ["nikon"]}, "Unknown preset 'nikon'"),
    ({"presets": ["plex_3mm", "plex_3mm"]}, "The preset 'plex_3mm' is named twice"),
    ({"presets": []}, "A data set needs one preset or more"),
    ({"fields": ["macula"]}, "Unknown field 'macula'"),
    ({"fields": []}, "A data set needs one field or more"),
    ({"fields": ["fovea", "fovea"]}, "The field 'fovea' is named twice"),
    ({"fields": [(0.1, 0.2), (0.1001, 0.2)]}, "is named twice"),
    ({"fields": [(2000.0, 0.0)]}, "lies within 1,000 mm of the fovea"),
    ({"fields": "fovea,0.5"}, "two numbers with a comma between"),
    (
        {"fields": ["temporal"], "presets": ["plex_6mm"], "params": None},
        "'temporal' is offered",
    ),
    ({"scans_per_scene": 0}, "scans_per_scene takes a whole number from 1 to 1,000"),
    ({"scans_per_scene": 1001}, "scans_per_scene takes a whole number from 1 to 1,000"),
    ({"scans_per_scene": 1.5}, "scans_per_scene takes a whole number"),
    ({"scans_per_scene": True}, "scans_per_scene takes a whole number"),
    ({"amount": 2.0}, "amount says how far a scan departs"),
    ({"population": "ill"}, "ill"),
    ({"seed": -1}, "seed"),
    ({"seed": 1.5}, "seed"),
    (
        {"slabs": ["choroid"]},
        "The slabs of the preset 'angiovue_3mm': Unknown slab 'choroid'",
    ),
    ({"slabs": []}, "needs one slab or more"),
    ({"legacy_networks": 1}, "legacy_networks takes True or False"),
    ({"flow": "yes"}, "flow takes True or False"),
    ({"harness": None}, "harness takes True or False"),
    ({"fine_labels": 1}, "fine_labels takes True or False"),
    ({"png_labels": "x"}, "png_labels takes True or False"),
    ({"fixation": 0}, "fixation takes True or False"),
    ({"mirror": 0}, "mirror takes True or False"),
    ({"finish": 0}, "finish takes True or False"),
    ({"eye_digits": 0}, "eye_digits takes a whole number from 1 to 19"),
    ({"eye_digits": 2.5}, "eye_digits takes a whole number"),
    ({"eye_digits": 2, "eyes": [100]}, "has 3 digits"),
    ({"eyes": [-1]}, "The eyes of a data set are whole numbers from 0 up"),
    ({"eyes": [0, 0]}, "named twice"),
    ({"eyes": []}, "The eyes of a data set are whole numbers"),
    ({"eyes": "3-1"}, "The eyes of a data set are whole numbers"),
    ({"eyes": [1.5]}, "The eyes of a data set are whole numbers"),
    ({"eyes": "0-200000"}, "A command takes 100,000 eyes at the most"),
    ({"eyes": "0-"}, "like 0-99; got '0-' in '0-'"),
    ({"eyes": "1,x"}, "An eye is a whole number written in digits.*got 'x' in '1,x'"),
    ({"eyes": ","}, "A data set needs one eye or more; got ','"),
    ({"eyes": "5,3-6"}, "Eye 5 is named twice in '5,3-6'"),
    ({"eyes": [2**63]}, "An eye is a whole number from 0 to"),
    ({"params": [1]}, "The params of a data set are a dict of sections"),
    ({"params": {"optics": {}}}, "Unknown sections of the params: \\['optics'\\]"),
    ({"params": {"presets": {"plex_3mm": {}}}}, "which are no presets of this run"),
    ({"params": {"randomise": {"colour": 1}}}, "Section 'randomise' of the params"),
    ({"params": {"plexus": {"max_steps": 10}}}, "would act on nothing"),
    (of_preset(colour=1), "Section 'presets' of the params, preset 'angiovue_3mm'"),
    (of_preset(name="mine"), "a preset keeps its name"),
    (of_preset(display={"red": 1}), "Unknown fields \\['red'\\] of 'display'"),
    (of_preset(noise={2: {}}), "has the zones 0 \\(inner\\) and 1 \\(outer\\)"),
    (of_preset(slabs={"deep": {"gain": 1.0, "x": 1}}), "Unknown fields \\['x'\\]"),
    (of_preset(slabs={"mine": {"gain": 1.0}}), "the new slab 'mine' takes the fields"),
    (of_preset(display={"white": float("nan")}), "what a JSON file does not hold"),
    (of_preset(gaps={"left": 0.1}), "'gaps' of a preset that has none takes the fields"),
    (of_preset(gaps=3.0), "'gaps' of a preset that has none takes the fields"),
    (
        of_preset(gaps={"looks": 1.0, "power": 1.0, "left": 2, "soft": 1.0, "width_px": 1.0}),
        "Field 'left' of a Gaps takes a number from 0 to 1; got 2",
    ),
    (of_the_matched(gaps={"size": 1.0}), "Unknown fields \\['size'\\] of 'gaps'"),
    (of_the_matched(gaps=3.0), "'gaps' takes a dict of fields of a Gaps"),
    (of_preset(uneven={"along_um": 9.0}), "'uneven' of a preset that has none takes .* Un"),
    (of_preset(veil={"level": 0.1}), "'veil' of a preset that has none takes .* a Veil, "),
    (of_preset(speckle_across=1.0), "Field 'speckle_across' of a Preset takes a number from"),
    (of_preset(sharpness={"share": 0.2}), "'sharpness' of a preset .* takes .* a Sharpness"),
    (of_the_matched(uneven={"size": 1.0}), "Unknown fields \\['size'\\] of 'uneven'"),
    (of_the_matched(uneven={"venules": [2.0, 1.0]}), "Field 'venules' of an Uneven takes"),
    (of_the_matched(veil={"begins": 1.0}), "Field 'begins' of a Veil takes"),
    (of_the_matched(speckle_rule="ring"), "Field 'speckle_rule' of a Preset"),
    (of_preset(slabs={"deep": {"top": ["PIT", 0.0]}}), "Field 'top' of a SlabRule begins"),
    (of_preset(display={"background_most": -0.1}), "Field 'background_most' of a Display"),
    (of_preset(display={"background_wide": [0.1, -9]}), "Field 'background_wide' of a D"),
    (of_preset(motion={"drift_back": 2.0}), "Field 'drift_back' of a Motion .* 0 to 1; got"),
    (of_preset(motion={"drift_um": 1e3}), "'motion.drift_um' of the preset 'angiovue_3mm'"),
    (
        of_preset(motion={"seam_um": [1e3, 0]}),
        "'motion.seam_um' of the preset 'angiovue_3mm'",
    ),
    (of_preset(display={"row_offset_rule": "sum"}), "Field 'row_offset_rule' of a Display"),
    (of_policies(policy_thin={"level": 3.0}), "keeps the tag 'start'"),
    (of_policies(policy_thin={"colour": 1}), "Unknown fields \\['colour'\\] of the policy"),
    (of_policies(mine={"level": 3.0}), "lacks \\['slab', 'kinds'\\]"),
    (of_policies(**{"my label": {}}), "a name of letters, digits and underscores"),
    (of_policies(mine={**A_POLICY, "add": ["yours"]}), "adds the vessels of \\['yours'\\]"),
    (of_policies(lumen_artery=A_POLICY), "is the name of another label"),
    (of_policies(mine_fine=A_POLICY), "ends as the name of a label on the fine grid"),
]


@pytest.mark.parametrize("other, said", NOT_TAKEN)
def test_what_a_run_cannot_be_made_with_is_refused_by_name(
    networks: Path, tmp_path: Path, other: dict[str, Any], said: str
) -> None:
    """What is wrong with an argument is a ``ValueError`` that names it, before a
    directory is made, a network read or a scan taken."""
    out = tmp_path / "out"
    asked = {"eyes": [3], "networks": networks, **ASKED, **other}
    if "scans_per_scene" in other:
        # the number of the scans of a scene is asked before the networks are: a run
        # of a thousand scans and more would not end soon, so the directory of this
        # case holds no network, and a run that got as far as its networks ends there
        asked["networks"] = tmp_path / "no_networks"
        asked["networks"].mkdir()

    with pytest.raises(ValueError, match=said):
        dataset.write_dataset(out, **asked)

    assert not out.exists()


def test_a_pattern_that_would_take_memory_without_a_bound_is_refused(
    networks: Path, tmp_path: Path
) -> None:
    """A scene and a picture take memory with the square of the side of the pattern
    and of the picture, and a params file can give any. A data set takes a pattern of
    512 A-scans a side and a picture of 1,024 pixels at the most, at which the stand-in
    of a test stays under 2 GB, and refuses more by the name of the field, before an
    array is made. The pattern of every preset lies within the bound."""
    out = tmp_path / "out"
    for fields, said in (
        ({"a_scans": 1_000_000, "b_scans": 1_000_000}, "Field 'a_scans' .* is 1,000,000"),
        ({"a_scans": 513, "b_scans": 513}, "Field 'a_scans' .* a data set takes 512"),
        ({"b_scans": 2000}, "Field 'b_scans'"),
        ({"export_pixels": 10_000_000}, "Field 'export_pixels' .* takes 1,024 at the most"),
        ({"export_pixels": 1025}, "Field 'export_pixels' .* is 1,025"),
    ):
        with pytest.raises(ValueError, match=said):
            written(out, [3], networks, params={"presets": {"angiovue_3mm": fields}})
        assert not out.exists()
    assert (dataset._MOST_A_SCANS, dataset._MOST_PIXELS) == (512, 1024)
    assert max(record.a_scans for record in PRESETS.values()) == 500
    assert max(record.export_pixels for record in PRESETS.values()) == 500
    for name, record in PRESETS.items():
        assert dataset._number_of(record) == list(PRESETS).index(name)
    assert dataset._number_of(preset("plex_3mm", export_pixels=1024)) == 4


def test_a_directory_that_cannot_take_the_data_set_is_refused(
    two_eyes: Path, networks: Path, tmp_path: Path
) -> None:
    held = tmp_path / "held"
    held.mkdir()
    (held / "notes.txt").write_text("mine", encoding="utf-8")
    with pytest.raises(UnusableDirectory, match="is not empty and holds no data set"):
        written(held, [3], networks)
    assert sorted(path.name for path in held.iterdir()) == ["notes.txt"]
    with pytest.raises(UnusableDirectory, match="is a file"):
        written(held / "notes.txt", [3], networks)
    with pytest.raises(ValueError, match="out takes the directory of the data set"):
        dataset.write_dataset(None, [3], networks=networks, **ASKED)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="is no directory"):
        written(tmp_path / "out", [3], tmp_path / "nowhere")
    assert not (tmp_path / "out").exists()
    # an empty directory takes a data set, and a run.json that was changed is no run.json
    empty = tmp_path / "empty"
    empty.mkdir()
    out = a_copy(two_eyes, tmp_path)
    recorded = read_json(out / "run.json")
    recorded["settings"]["seed"] = "5"
    (out / "run.json").write_text(json.dumps(recorded), encoding="utf-8")
    with pytest.raises(DatasetError, match="does not hold the settings of a run with their"):
        written(out, [0, 1], networks, scans_per_scene=2)
    with pytest.raises(DatasetError, match="does not hold the settings of a run with their"):
        dataset.finish_dataset(out)
    # the closing step is for a data set: any other directory is left as it is
    (held / "README.md").write_text("mine", encoding="utf-8")
    for directory in (held, empty, tmp_path / "nowhere"):
        with pytest.raises(DatasetError, match="holds no data set: it has no run.json"):
            dataset.finish_dataset(directory)
        with pytest.raises(DatasetError, match="holds no data set"):
            dataset.check_dictionary(directory)
    assert (held / "README.md").read_text(encoding="utf-8") == "mine"


def a_params_file(tmp_path: Path, params: dict[str, Any]) -> Path:
    """The params of a run as a YAML file, as a command reads them."""
    file = tmp_path / f"params_{len(list(tmp_path.glob('params_*.yaml')))}.yaml"
    file.write_text(yaml.safe_dump(params, sort_keys=False), encoding="utf-8")
    return file


def test_networks_that_do_not_hold_the_scenes_of_a_run_are_refused_before_it_begins(
    tmp_path: Path,
) -> None:
    """What the names of the files of the networks and their descriptions say is asked
    before a run begins: a scene without a network or with more than one, a description
    that cannot be read, a network with a solved flow where the run asks for none, and
    one without where it asks for one. Such a run is an error of its arguments, by the
    function and by the command. No table of a network is read for it, nothing is
    written, and the directory takes the corrected command."""
    given = tmp_path / "networks"
    given.mkdir()
    saved(given, "e00003_ffovea", forked_tree())
    saved(given, "e00004_ffovea", with_speed(forked_tree(), 1.0))
    saved(given, "e00005_ffovea", forked_tree())
    saved(given, "e5_ffovea", forked_tree())
    saved(given, "e00008_ffovea", forked_tree())
    (given / "e00008_ffovea.json").write_text("{no json", encoding="utf-8")
    saved(given, "e00009_ffovea", forked_tree())
    (given / "e00009_ffovea.json").write_text("[1, 2]", encoding="utf-8")
    # the tables of one network cannot be read: its description is all that is asked
    saved(given, "e00006_ffovea", forked_tree())
    (given / "e00006_ffovea_nodes.parquet").write_bytes(b"no table")
    out = tmp_path / "out"

    refused: list[tuple[list[int], dict[str, Any], str]] = [
        ([3, 7], {}, "holds no network of eye 7 in the field 'fovea'"),
        (
            [3],
            {"fields": ["fovea", (0.1, -0.05)]},
            r"holds no network of eye 3 in the field 'c\+0100_-0050'",
        ),
        (
            [3, 4],
            {},
            "Eye 4, field 'fovea', preset 'angiovue_3mm': the network e00004_ffovea "
            "carries a solved flow, and the data set is not asked for with flow",
        ),
        (
            [4, 3],
            {"flow": True},
            "Eye 3, field 'fovea', preset 'angiovue_3mm': the network e00003_ffovea "
            "carries no solved flow, and the data set is asked for with flow",
        ),
        ([3, 5], {}, "more than one network of eye 5 in the field 'fovea'"),
        (
            [3, 8],
            {},
            "The network e00008_ffovea cannot be read: its description "
            "e00008_ffovea.json is no JSON file that can be read",
        ),
        (
            [3, 9],
            {},
            "The network e00009_ffovea cannot be read: its description "
            "e00009_ffovea.json holds no entries by their names",
        ),
    ]
    for eyes, more, said in refused:
        with pytest.raises(ValueError, match=said):
            written(out, eyes, given, amount=0.0, **more)
        assert not out.exists(), said

    runner = CliRunner()
    asked = ["--presets", "angiovue_3mm", "--fields", "fovea", "--networks", str(given)]
    asked += ["--params", str(a_params_file(tmp_path, SMALL)), "--amount", "0"]
    for arguments, said in (
        (["--eyes", "3,7"], "holds no network of eye 7 in the field 'fovea'"),
        (["--eyes", "3", "--flow"], "carries no solved flow, and the data set is asked"),
        (["--eyes", "4"], "carries a solved flow, and the data set is not asked for"),
    ):
        result = runner.invoke(dataset.main, [str(out), *arguments, *asked])
        assert result.exit_code == 2 and isinstance(result.exception, SystemExit)
        assert said in sentences(result.output), result.output
        assert not out.exists(), said
    # the corrected command, into the same directory
    result = runner.invoke(dataset.main, [str(out), "--eyes", "3", *asked])
    assert result.exit_code == 0, result.output
    assert sorted(path.name for path in (out / "scans").iterdir()) == [
        "e00003_ffovea_p0_s000.json"
    ]


def test_a_network_whose_tables_cannot_be_used_stops_the_run_and_names_its_file(
    tmp_path: Path,
) -> None:
    """What only the tables of a network say is found when its scene is made: a table
    or a layer file that is missing or cannot be read, a layer file that holds anything
    but arrays of numbers, and a network that does not hold its field. The run stops
    with a sentence of the package that names the scene or the file, and with no advice
    of a library. What was written stays, and the same command goes on from there."""
    given = tmp_path / "networks"
    given.mkdir()
    for eye in (3, 6, 7, 8, 9):
        saved(given, f"e{eye:05d}_ffovea", forked_tree())
    (given / "e00006_ffovea_nodes.parquet").write_bytes(b"no table")
    (given / "e00007_ffovea_segments.parquet").unlink()
    (given / "e00008_ffovea_layers.npz").write_bytes(b"no archive")
    with np.load(given / "e00009_ffovea_layers.npz") as arrays:
        held = {name: arrays[name] for name in arrays.files}
    np.savez(
        given / "e00009_ffovea_layers.npz",
        **{**held, "z_ilm": np.array([{"a": 1}], dtype=object)},
    )
    saved(given, "e00003_fdisc", forked_tree())
    out = tmp_path / "out"

    for eye, said in (
        (6, "The network e00006_ffovea cannot be read\\. "),
        (
            7,
            "The network e00007_ffovea cannot be read: the file "
            "'e00007_ffovea_segments.parquet' is missing in ",
        ),
        (
            8,
            "The network e00008_ffovea cannot be read: its layer file "
            "e00008_ffovea_layers.npz is no archive of arrays",
        ),
        (
            9,
            "The network e00009_ffovea cannot be read: its layer file "
            "e00009_ffovea_layers.npz holds 'z_ilm' as arrays of objects. A layer file "
            "holds arrays of numbers, and nothing else is read from one",
        ),
    ):
        with pytest.raises(DatasetError, match=said) as stopped:
            written(out, [3, eye], given, amount=0.0)
        assert "allow_pickle" not in str(stopped.value) and "unsafely" not in str(
            stopped.value
        )
    # the scan of the eye before it is written, once, and the data set is not closed
    assert sorted(path.name for path in (out / "scans").iterdir()) == [
        "e00003_ffovea_p0_s000.json"
    ]
    assert (out / "run.json").is_file() and not (out / "README.md").exists()
    # the network of the tree does not reach the optic disc of its eye
    said = "Eye 3, field 'disc', preset 'angiovue_3mm', network e00003_fdisc"
    with pytest.raises(DatasetError, match=said):
        written(tmp_path / "disc", [3], given, fields=["disc", "fovea"], amount=0.0)
    assert len(list((tmp_path / "disc" / "scans").iterdir())) == 1
    # by the command: a message, the exit code 1 and no traceback
    asked = ["--eyes", "6", "--presets", "angiovue_3mm", "--fields", "fovea"]
    asked += ["--networks", str(given), "--params", str(a_params_file(tmp_path, SMALL))]
    result = CliRunner().invoke(dataset.main, [str(tmp_path / "other"), *asked])
    assert result.exit_code == 1 and isinstance(result.exception, SystemExit)
    assert "The network e00006_ffovea cannot be read." in sentences(result.output)
    assert "Traceback" not in result.output


# The numbers of a params file with which the chain cannot compute, each with what the
# acquisition says of it: a rate of events below 0, a least hold above the greatest, a
# smoothing that no filter takes, and a gamma of 0.
NOT_COMPUTED = [
    (
        {"motion": {"event_rate": -1.0}},
        "Field 'motion.event_rate' of the preset 'angiovue_3mm' is -1.0; a scan plan "
        "takes 0 or more.",
    ),
    (
        {"motion": {"hold_lines": [7, 4]}},
        "Field 'motion.hold_lines' of the preset 'angiovue_3mm' is (7, 4); a scan plan "
        "takes a least and a greatest value of 0 or more, the least first.",
    ),
    (
        {"smooth_px": 1000.0},
        "Field 'smooth_px' of the preset 'angiovue_3mm' is 1000.0; an acquisition takes "
        "0 to 256 pixels.",
    ),
    (
        {"display": {"gamma": 0.0}},
        "Field 'display.gamma' of the preset 'angiovue_3mm' is 0.0; an acquisition "
        "takes a number above 0.",
    ),
]


@pytest.mark.parametrize("fields, said", NOT_COMPUTED)
def test_a_preset_that_the_chain_cannot_compute_with_is_refused_before_a_run_begins(
    networks: Path, tmp_path: Path, fields: dict[str, Any], said: str
) -> None:
    """A record of a preset takes any number that it can hold. Whether the chain can
    compute with it, the acquisition says: it is asked for every preset of a run
    before the run begins, without a scene and without a scan. A run whose params give
    a preset such a number is an error of its arguments, by the function and by the
    command, and names the preset and the field; the directory is not made."""
    params = {"presets": {"angiovue_3mm": {**PATTERN, **fields}}}
    where = "Section 'presets' of the params, preset 'angiovue_3mm': "
    out = tmp_path / "out"

    with pytest.raises(ValueError, match=re.escape(where + said)):
        written(out, [3], networks, params=params)

    assert not out.exists()
    asked = ["--eyes", "3", "--presets", "angiovue_3mm", "--fields", "fovea"]
    asked += ["--networks", str(networks), "--params", str(a_params_file(tmp_path, params))]
    result = CliRunner().invoke(dataset.main, [str(out), *asked])
    assert result.exit_code == 2 and isinstance(result.exception, SystemExit)
    assert where + said in sentences(result.output)
    assert "Traceback" not in result.output and not out.exists()
    # the same directory takes the command with the number as it was
    begun(out, [3], networks)
    assert sorted(path.name for path in out.iterdir()) == ["run.json"]


def test_a_scan_that_the_chain_would_refuse_ends_a_run_before_it_begins(
    networks: Path, tmp_path: Path
) -> None:
    """Some numbers the chain takes for one scan and refuses for another. With a rate of
    60 events for a volume of 100 B-scans a scan has more events than B-scans where
    the randomiser draws it a motion above 1.67, which it does for some scans and not
    for others. The settings of every scan of a run are drawn before the run begins,
    and the acquisition is asked of each: the run is refused with the name of the first
    scan that the chain would refuse, by the function and by the command, and nothing
    is written. The scans before that one make a run that is taken. A scan that is
    refused only when it is rendered ends the run by its name as well, whether its
    acquisition refuses it, what it could show or its labels, asked in that order, and
    none of its files is written."""
    params = {"presets": {"angiovue_3mm": {**PATTERN, "motion": {"event_rate": 60.0}}}}
    out = tmp_path / "out"
    said = (
        r"Eye 3, field 'fovea', preset 'angiovue_3mm', scan (\d+): With this motion the "
        r"preset 'angiovue_3mm' would have ([\d.]+) events on its 100 lines"
    )

    with pytest.raises(ValueError, match=said) as refused:
        written(out, [3], networks, scans_per_scene=40, params=params)

    assert not out.exists()
    found = re.search(said, str(refused.value))
    assert found is not None
    first, events = int(found.group(1)), float(found.group(2))
    assert 1 <= first < 40 and events > 100.0
    # the motion of that scan is the one that the randomiser draws for it, and the
    # scans before it have less
    device = preset("angiovue_3mm", **PATTERN)
    motions = []
    for scan in range(first + 1):
        words = [0, dataset.DATASET_STREAMS["scan"], 3, 0, 0, 0, 0, scan]
        seed = int(np.random.SeedSequence(words).generate_state(1, np.uint64)[0])
        motions.append(randomise.draw(device, seed).motion)
    assert events == pytest.approx(60.0 * motions[first], rel=1e-4)
    assert max(motions[:first]) * 60.0 <= 100.0 < motions[first] * 60.0
    asked = ["--eyes", "3", "--presets", "angiovue_3mm", "--fields", "fovea"]
    asked += ["--networks", str(networks), "--params", str(a_params_file(tmp_path, params))]
    result = CliRunner().invoke(dataset.main, [str(out), *asked, "--scans-per-scene", "40"])
    assert result.exit_code == 2 and isinstance(result.exception, SystemExit)
    assert re.search(said, sentences(result.output)) and not out.exists()
    # the scans before the first that is refused are a run
    job = begun(out, [3], networks, scans_per_scene=first, params=params)
    assert job.run.settings["scans_per_scene"] == first
    assert sorted(path.name for path in out.iterdir()) == ["run.json"]

    # and a scan that is refused when it is rendered still stops the run by its name:
    # by its acquisition, by its labels, or by what it could show, which a run asks
    # before the labels, so that a scan which both refuse ends with the words of that
    def refusing(words: str) -> Any:
        def refused(*asked: Any, **named: Any) -> Any:
            raise ValueError(words)

        return refused

    no_scan = (acquire, "acquire", "no scan of this scene")
    no_reading = (truth, "shown", "nothing that this scan could show")
    no_labels = (labels, "labels", "no labels of this scan")
    for number, refused in enumerate(([no_scan], [no_labels], [no_reading, no_labels])):
        stopped_in = tmp_path / f"stopped_{number}"
        with pytest.MonkeyPatch.context() as patch:
            for module, step, words in refused:
                patch.setattr(module, step, refusing(words))
            with pytest.raises(
                DatasetError,
                match=f"Eye 3, field 'fovea', preset 'angiovue_3mm', scan 0: {refused[0][2]}",
            ) as stopped:
                written(stopped_in, [3], networks)
        assert isinstance(stopped.value.__cause__, ValueError)
        # the files of the scene are written before its first scan, and nothing of the
        # scan, whichever of its steps refused it
        assert sorted(path.name for path in stopped_in.iterdir()) == sorted(
            ["run.json", *OF_A_SCENE]
        )


def test_networks_of_before_the_format_give_a_data_set_without_policy_labels(
    tmp_path: Path,
) -> None:
    """A network of before the exchange format had a version is read from its three
    files. Its pieces have no strand, so the data set has no label of a policy and no
    folder of the harness, and says so; it has every other label, and fits its data
    dictionary."""
    given = tmp_path / "networks"
    given.mkdir()
    nodes, segments, meta = little_eye()
    old = segments.drop(columns=["role", "strand", "tree_segment", "pathway"])
    nodes.to_parquet(given / "e00001_ffovea_nodes.parquet")
    old.to_parquet(given / "e00001_ffovea_segments.parquet")
    described = {name: meta[name] for name in ("seed", "field", "anat", "traits")}
    (given / "e00001_ffovea.json").write_text(json.dumps(described), encoding="utf-8")
    # the description of a network says which of the two kinds it is, and a run that
    # reads the other kind is refused before it begins, either way and by its name
    saved(given, "e00003_ffovea", with_speed(forked_tree(), 1.0))
    for eye, legacy, said in (
        (
            1,
            False,
            "The description of the network e00001_ffovea names no format_version: it is "
            "no network of the exchange format. A network of before the format had a "
            r"version is read with legacy_networks \(--legacy-networks\)\.",
        ),
        (
            3,
            True,
            "The network e00003_ffovea is of format version 1 of the exchange format: "
            r"it is read as it is, without legacy_networks \(--legacy-networks\)",
        ),
    ):
        other = tmp_path / f"other_kind_{eye}"
        with pytest.raises(ValueError, match=said):
            written(other, [eye], given, flow=True, legacy_networks=legacy)
        assert not other.exists()
    asked = ["--eyes", "3", "--presets", "angiovue_3mm", "--fields", "fovea", "--flow"]
    asked += ["--networks", str(given), "--params", str(a_params_file(tmp_path, SMALL))]
    result = CliRunner().invoke(
        dataset.main, [str(tmp_path / "by_command"), *asked, "--legacy-networks"]
    )
    assert result.exit_code == 2 and "is of format version 1" in sentences(result.output)
    assert not (tmp_path / "by_command").exists()

    out = written(tmp_path / "out", [1], given, flow=True, legacy_networks=True, amount=0.0)

    dataset.check_dictionary(out)
    scan = scan_ids([1], 1)[0]
    with np.load(out / "labels" / f"{scan}.npz") as arrays:
        assert len(arrays.files) == 45 and not [name for name in arrays if "policy" in name]
        assert arrays["visible_deep"].sum() > 1000
    assert not (out / "harness").exists()
    said = read_json(out / "dataset.json")
    assert said["harness"] == {} and said["harness_folders_not_written"] == {}
    assert said["labels"]["policies"] == {}
    assert said["command"].endswith(
        "--networks NETWORKS_DIRECTORY --legacy-networks --flow --params PARAMS_FILE"
    )
    readme = sentences((out / "README.md").read_text(encoding="utf-8"))
    assert "networks of before the exchange format had a version" in readme
    assert "This data set has no label of a policy: none can be made for a network" in readme
    # so the README names no labels of policies among the arrays of a label file
    assert "`labels/<id>.npz` holds 45 arrays for a scan" in readme
    assert "which is more than a grader draws; and where the scan left its marks" in readme
    assert "the labels of the policies below" not in readme
    assert "This data set has no folder of the harness." in readme
    assert "No label rule of this data set rests on a measurement" in readme
    row = read_json(out / "scans" / f"{scan}.json")
    assert row["flow_solved"] is True and row["network_parameters"] == ""
    assert row["segments_without_speed"] == 0 and "of before" in row["notes"]
    with pytest.raises(ValueError, match="no label of a policy can be made"):
        written(
            tmp_path / "other",
            [1],
            given,
            legacy_networks=True,
            params={**SMALL, "labels": {"mine": {"slab": "all", "kinds": [1]}}},
        )
    # the description of such a network need not name a trait of its eye: the table of
    # the eyes then has no column that follows a name of the description, and the data
    # dictionary says so
    bare = tmp_path / "without_traits"
    bare.mkdir()
    saved_as_before_the_format(
        bare, "e00002_ffovea", (nodes, segments, {**meta, "traits": {}})
    )
    of_a_bare_eye = written(
        tmp_path / "bare", [2], bare, flow=True, legacy_networks=True, amount=0.0
    )
    eyes = pd.read_parquet(of_a_bare_eye / "eyes.parquet")
    assert not [name for name in eyes.columns if name.startswith(("anat_", "trait_"))]
    described = sentences((of_a_bare_eye / "DATA_DICTIONARY.md").read_text(encoding="utf-8"))
    assert "of the networks: this data set has no such column." in described


def test_a_policy_of_ones_own_gives_a_label_under_its_name(
    networks: Path, tmp_path: Path
) -> None:
    """The params of a run change a record of the policies, with a tag of its own, and
    give a record under a new name. Both are labels of the data set, described in its
    dictionary and named in its README; a slab that is not rendered takes the labels of
    its policies with it. The same params give the preset another form than the one
    its numbers were set with, and the README says what that means."""
    thick = json.loads(json.dumps(dataclasses.asdict(labels.POLICIES["policy_thick"])))
    mine = {
        "policy_thin": {"level": 3.0, "tag": "tried"},
        "both_thick": {**thick, "slab": "all", "tag": "mine"},
    }
    another_form = {"angiovue_3mm": {**PATTERN, "looks_rule": "at_least_one"}}
    out = written(
        tmp_path / "out",
        [1],
        networks,
        slabs=["superficial", "all"],
        amount=0.0,
        params={"presets": another_form, "labels": mine},
    )

    dataset.check_dictionary(out)
    scan = scan_ids([1], 1)[0]
    with np.load(out / "labels" / f"{scan}.npz") as arrays:
        policies = [name for name in arrays.files if "policy" in name or name == "both_thick"]
        assert policies == [
            "policy_all",
            "policy_large",
            "policy_thick",
            "policy_thin",
            "both_thick",
        ]
        assert arrays["both_thick"].sum() > 500
        assert not [name for name in arrays.files if name.endswith("_deep")]
    of_labels = read_json(out / "labels.json")["labels"]
    assert of_labels["both_thick"]["slabs"] == "all: the slab of its record"
    assert of_labels["policy_thin"]["definition"] == labels.LABELS["<policy>"]["definition"]
    assert of_labels["policy_all"] == {
        "type": "bool",
        "type_in_the_file": "uint8",
        "unit": "True or False",
        "definition": labels.LABELS["policy_all"]["definition"],
        "slabs": labels.LABELS["policy_all"]["slabs"],
        "on_the_fine_grid": False,
    }
    said = read_json(out / "dataset.json")
    assert " --slabs superficial,all --networks " in said["command"]
    of_policies = said["labels"]["policies"]
    assert list(of_policies) == [
        "policy_all",
        "policy_large",
        "policy_thick",
        "policy_thin",
        "both_thick",
    ]
    assert of_policies["policy_thin"]["record"]["tag"] == "tried"
    assert of_policies["policy_thin"]["evidence"] is None
    assert of_policies["policy_all"]["evidence"] == labels.POLICY_EVIDENCE["policy_all"]
    assert said["harness_folders_not_written"]["angiovue_3mm__dvc"] == (
        "the slab `deep` of its pictures is not rendered"
    )
    readme = sentences((out / "README.md").read_text(encoding="utf-8"))
    assert "- `policy_thin` (slab `superficial`, tag `tried`):" in readme
    assert (
        "with fields that the params of the run replaced: for these there is no evidence"
        in readme
    )
    assert "a record that the params of the run gave: there is no evidence for it." in readme
    assert "`policy_thin.level`" not in section(
        (out / "README.md").read_text(encoding="utf-8"),
        "What the pictures have seen of test data",
    )
    # the form that the preset of this run holds, and what nobody has done with it
    forms = FORMS["angiovue_3mm"]
    assert (
        f"| `angiovue_3mm` | {forms['look_law']} | {forms['speckle_pairs']:g} | at_least_one "
        f"| 0 | {forms['looks_max']:g} | 0 | 0 and 0 |" in readme
    )
    assert (
        "**The preset `angiovue_3mm` of this data set holds `looks_rule` = 'at_least_one', "
        "and its numbers were set with 'plus_one'.** No number of it was fitted under that "
        "form, and nobody has held such a picture against a real one." in readme
    )
    assert "`looks_rule`" in readme.split("The params of the run replaced")[1].split(":")[0]


# The thirty-six forms that are off unless a preset has them, as a params file turns them on
# in a preset that has none: of the gaps, the shares, the grey ground, the
# sharpness, the drift and the seams every number.
FORMS_TURNED_ON: dict[str, Any] = {
    "noise": {
        0: {"clusters": [0.05, 60], "thin_power": 0.25, "skew": 0.3},
        1: {"clusters": [0.04, 50], "rows": 0.2, "strokes_px": [0.9, 0.2]},
    },
    "removal_loss": 0.35,
    "removal_power": 1.6,
    "removal_reach_um": 12,
    "removal_even": [0.3, 55],
    "removal_grey": 0.25,
    "removal_near": [0.2, 80],
    "removal_noise": [0.05, 0.6],
    "removal_noise_near": [0.15, 45],
    "noise_beside_flow": [2.0, 30],
    "speckle_below": 1.5,
    "speckle_even": [0.6, 0.35],
    "removal_background": [0.5, 15],
    "removal_wide": [0.25, 70],
    "removal_haze": [0.1, 35],
    "foot_grey": [0.3, 40],
    "gaps": {"looks": 1.2, "power": 2.0, "left": 0.25, "soft": 0.5, "width_px": 1.5},
    "uneven": {
        "capillaries": [0.2, 1.5],
        "venules": [0.5, 1.0],
        "along_um": 60,
        "patches": [0.6, 150],
    },
    "veil": {
        "level": 0.1,
        "patches_um": 120,
        "begins": 0.2,
        "reach_um": 60,
        "lumen": 0.1,
        "grain": 0.5,
    },
    "smooth_across": 0.6,
    "speckle_across": 0.35,
    "sharpness": {
        "share": 0.22,
        "slow_rows": [0.1, 200],
        "quick_rows": [0.06, 25],
        "places": [0.08, 140],
        "blur_um": [14, 21],
    },
    "speckle_rule": "beam",
    "motion": {
        "drift_um": 6.0,
        "drift_even": 0.7,
        "drift_back": 0.1,
        "seam_rate": 3.5,
        "seam_um": [4, 9],
        "seam_again": 0.4,
    },
    "display": {
        "background_most": 0.8,
        "background_from": 0.1,
        "background_wide": [0.15, 120],
        "row_offset_over_um": 90,
        "row_offset_rule": "factor",
        "shoulder": 0.3,
        "gain_rule": "white",
    },
}
OF_A_VEIL = [field.name for field in dataclasses.fields(presets.Veil)]
A_NEW_SLAB: dict[str, Any] = {
    "top": ["NFL_GCL", 0.0],
    "bottom": ["IPL_INL", 0.0],
    "removal": False,
    "gain": 1.0,
}


def test_the_params_of_a_run_turn_the_forms_of_a_preset_on_and_change_them(
    two_eyes: Path, networks: Path, tmp_path: Path
) -> None:
    """The params of a run turn all thirty-six forms on in a preset that has none. Of the
    preset that has twenty of them they change one number of the gaps and one of the shares,
    switch the drift, the loss of a slab and its grey ground off, and add a slab to it. The
    run has the presets that are made by hand: by their digests, and by the pictures of their
    scans, which are drawn with their motion; ``run.json`` names every number that was
    replaced, and records the forms as a shot does. The README gives the numbers of the forms
    of either preset, says what the labels follow of them and what moved in a scan with a
    drift and with seams, names the forms that a preset holds otherwise than its numbers were
    set with, and counts what is left of the numbers of the searches. The slab that was added
    is no form. A data set of presets without the forms says that they are off."""
    names = ["plex_3mm", "plex_3mm_matched"]
    matched = {
        "gaps": {"left": 0.3},
        "motion": {"drift_um": 0},
        "removal_loss": 0,
        "uneven": {"along_um": 90},
        "veil": None,
        "slabs": {"mine": A_NEW_SLAB},
    }
    params = {
        "presets": {
            "plex_3mm": {**PATTERN, **FORMS_TURNED_ON},
            "plex_3mm_matched": {**PATTERN, **matched},
        }
    }

    out = written(tmp_path / "out", [3], networks, presets=names, params=params)

    dataset.check_dictionary(out)
    plain, held = preset("plex_3mm", **PATTERN), preset("plex_3mm_matched", **PATTERN)
    assert held.gaps is not None and held.uneven is not None and held.veil is not None
    assert held.motion.drift_um > 0 and held.removal_loss > 0
    added = presets.SlabRule(("NFL_GCL", 0.0), ("IPL_INL", 0.0), False, 1.0)
    by_hand = {
        "plex_3mm": dataclasses.replace(
            with_seams(with_drift(plain, 6.0, 0.7, 0.1), 3.5, (4.0, 9.0), 0.4),
            noise=(
                dataclasses.replace(
                    plain.noise[0], clusters=(0.05, 60.0), thin_power=0.25, skew=0.3
                ),
                dataclasses.replace(
                    plain.noise[1], clusters=(0.04, 50.0), rows=0.2, strokes_px=(0.9, 0.2)
                ),
            ),
            gaps=presets.Gaps(looks=1.2, power=2.0, left=0.25, soft=0.5, width_px=1.5),
            uneven=presets.Uneven((0.2, 1.5), (0.5, 1.0), 60.0, (0.6, 150.0)),
            veil=presets.Veil(
                level=0.1, patches_um=120.0, begins=0.2, reach_um=60.0, lumen=0.1, grain=0.5
            ),
            smooth_across=0.6,
            speckle_across=0.35,
            sharpness=presets.Sharpness(
                share=0.22,
                slow_rows=(0.1, 200.0),
                quick_rows=(0.06, 25.0),
                places=(0.08, 140.0),
                blur_um=(14.0, 21.0),
            ),
            speckle_rule="beam",
            display=dataclasses.replace(
                plain.display,
                background_most=0.8,
                background_from=0.1,
                background_wide=(0.15, 120),
                row_offset_over_um=90.0,
                row_offset_rule="factor",
                shoulder=0.3,
                gain_rule="white",
            ),
            removal_loss=0.35,
            removal_power=1.6,
            removal_reach_um=12.0,
            removal_even=(0.3, 55.0),
            removal_grey=0.25,
            removal_near=(0.2, 80.0),
            removal_noise=(0.05, 0.6),
            removal_noise_near=(0.15, 45.0),
            noise_beside_flow=(2.0, 30.0),
            speckle_below=1.5,
            speckle_even=(0.6, 0.35),
            removal_background=(0.5, 15.0),
            removal_wide=(0.25, 70.0),
            removal_haze=(0.1, 35.0),
            foot_grey=(0.3, 40.0),
        ),
        "plex_3mm_matched": dataclasses.replace(
            held,
            motion=dataclasses.replace(held.motion, drift_um=0),
            gaps=dataclasses.replace(held.gaps, left=0.3),
            uneven=dataclasses.replace(held.uneven, along_um=90.0),
            veil=None,
            removal_loss=0.0,
            slabs={**held.slabs, "mine": added},
        ),
    }
    of_run = read_json(out / "run.json")["settings"]["presets"]
    rows = pd.read_parquet(out / "scans.parquet").set_index("preset")
    for name, device in by_hand.items():
        assert of_run[name]["digest"] == presets.digest(device)
        assert of_run[name]["digest"] != presets.digest(preset(name, **PATTERN))
        made, _ = dataset.scene_of(3, "fovea", device, networks=networks)
        seed = int(rows.loc[name]["seed"])
        shot = acquire.acquire(made, seed, randomise.draw(device, seed))
        moved = shot.record["volumes"][0]["shift_px"].any(axis=-1).mean()
        assert (moved > 0.5) == (name == "plex_3mm"), moved
        assert not rows.loc[name]["mirrored"] and list(shot.images) == list(device.slabs)
        for slab, picture in shot.images.items():
            in_file = picture_of(out / "images" / slab / f"{rows.loc[name]['id']}.png")
            assert np.array_equal(in_file, picture), (name, slab)
        assert of_run[name]["forms"] == json.loads(json.dumps(shot.record["forms"]))
    assert of_run["plex_3mm"]["replaced"] == sorted(
        [
            *PATTERN,
            *(f"gaps.{number}" for number in ("looks", "power", "left", "soft", "width_px")),
            *(f"uneven.{it}" for it in ("capillaries", "venules", "along_um", "patches")),
            *(f"veil.{number}" for number in OF_A_VEIL),
            "sharpness.share",
            *(f"sharpness.{pair}" for pair in ("slow_rows", "quick_rows", "places")),
            "sharpness.blur_um",
            "smooth_across",
            "speckle_across",
            "speckle_rule",
            *(f"motion.{number}" for number in ("drift_um", "drift_even", "drift_back")),
            *(f"motion.{number}" for number in ("seam_rate", "seam_um", "seam_again")),
            "display.background_from",
            "display.background_most",
            "display.background_wide",
            "display.gain_rule",
            "display.row_offset_over_um",
            "display.row_offset_rule",
            "display.shoulder",
            "noise.0.clusters",
            "noise.0.skew",
            "noise.0.thin_power",
            "noise.1.clusters",
            "noise.1.rows",
            "noise.1.strokes_px",
            "noise_beside_flow",
            "speckle_below",
            "speckle_even",
            "removal_loss",
            "removal_power",
            "removal_reach_um",
            "removal_even",
            "removal_grey",
            "removal_near",
            "removal_noise",
            "removal_noise_near",
            "removal_background",
            "removal_wide",
            "removal_haze",
            "foot_grey",
        ]
    )
    of_new_slab = [f"slabs.mine.{part}" for part in A_NEW_SLAB]
    of_no_veil = [f"veil.{number}" for number in OF_A_VEIL]
    of_the_removal = ["removal_loss"]
    replaced = ["gaps.left", "uneven.along_um", "motion.drift_um", *of_no_veil]
    assert of_run["plex_3mm_matched"]["replaced"] == sorted(
        [*PATTERN, *replaced, *of_the_removal, *of_new_slab]
    )

    forms = section(
        (out / "README.md").read_text(encoding="utf-8"), "The forms of the presets"
    )
    assert f"- `plex_3mm` has {the_forms_that_are_on(by_hand['plex_3mm'])}." in sentences(
        forms
    )
    on = the_forms_that_are_on(by_hand["plex_3mm_matched"])
    assert "`left` 0.3," in on and "`along_um` 90 " in on and "drift" not in on
    assert "seam" not in on and "speckle_across" not in on and "sharpness" not in on
    assert "removal_loss" not in on and "removal_grey" not in on and "veil" not in on
    assert f"- `plex_3mm_matched` has {on}." in sentences(forms)
    assert OF_THE_LABELS_AND_THE_FORMS in sentences(forms)
    assert of_the_loss("plex_3mm") in sentences(forms)
    assert of_what_comes_back("plex_3mm") in sentences(forms)
    both = ("plex_3mm", "plex_3mm_matched")
    assert of_the_noise(*both, near=("plex_3mm",)) in sentences(forms)
    assert of_the_rise(*both) in sentences(forms)
    assert of_the_sharpness("plex_3mm") in sentences(forms)
    assert of_the_haze(*both, near=both) in sentences(forms)
    assert of_the_grey("plex_3mm", near=("plex_3mm",)) in sentences(forms)
    assert of_the_feet(*both) in sentences(forms)
    assert of_the_shares(both) in sentences(forms)
    assert of_the_veil("plex_3mm") in sentences(forms)
    assert "They are off in every preset of this data set." not in sentences(forms)
    otherwise = "with which its numbers were set.** No number of it was fitted so"
    assert (
        "**The preset `plex_3mm` of this data set holds other values of `clusters`, `rows`, "
        "`thin_power`, `strokes_px`, `skew`, `removal_loss`, `removal_grey`, `removal_near`, "
        "`removal_noise`, `noise_beside_flow`, `speckle_below`, `speckle_even`, "
        "`removal_background`, `removal_haze`, `foot_grey`, `background_most`, "
        "`background_from`, `background_wide`, `row_offset_over_um`, `gain_rule`, `gaps`, "
        "`uneven`, `veil`, `speckle_rule`, `drift_um`, `drift_even`, `drift_back`, "
        "`seam_rate`, `seam_um`, `seam_again`, `row_offset_rule`, `shoulder`, "
        "`removal_power`, `removal_reach_um`, `removal_noise_near`, `removal_even`, "
        f"`removal_wide`, `smooth_across`, `speckle_across` and `sharpness` than those {otherwise}"
        in sentences(forms)
    )
    assert (
        "**The preset `plex_3mm_matched` of this data set holds other values of "
        "`removal_loss`, `gaps`, `uneven`, `veil` and `drift_um` than those "
        f"{otherwise}" in sentences(forms)
    )
    searched = [
        place
        for place, entry in presets.EVIDENCE["plex_3mm_matched"].items()
        if "a search over the settings of bed and camera together" in entry
    ]
    assert "gaps.left" in searched and "motion.drift_um" not in searched
    of_the_deep = [
        place
        for place in searched
        if "on pictures of the deep slab" in presets.EVIDENCE["plex_3mm_matched"][place]
    ]
    of_readers = [
        place
        for place, entry in presets.EVIDENCE["plex_3mm_matched"].items()
        if " AI vision models put versions of the" in entry
    ]
    of_the_noise_above, of_the_deep_camera = (
        [
            place
            for place, entry in presets.EVIDENCE["plex_3mm_matched"].items()
            if words in entry
        ]
        for words in (
            "a search over the noise of the inner zone and the display alone",
            "a search over what the removal of projections does to the deep slab",
        )
    )
    # one of those that the first search looked for is replaced, none of the second and the
    # third, one of the fourth and four that readers chose; the two that the first held are
    # as they were
    assert not {*of_the_deep, *of_the_noise_above} & {*replaced, *of_the_removal}
    left_of_it = [place for place in of_the_deep_camera if place not in of_the_removal]
    assert len(left_of_it) == len(of_the_deep_camera) - 1 > 0
    left_of_readers = [place for place in of_readers if place not in replaced]
    assert len(left_of_readers) == len(of_readers) - 4 > 0
    assert (
        f"Of its start values {len(searched) - len(of_the_deep) - 3} are of a search over "
        "the settings of bed and camera together, on pictures of the superficial slab, "
        "which held `display.row_offset_removal` and `gaps.soft` where they are, and "
        "1 is of another such search, on pictures of the deep slab, and "
        f"{len(of_the_noise_above)} are of a search over the camera alone, over the noise "
        f"and the display of the superficial slab, and {len(left_of_it)} are of a search over "
        "the camera alone, over the deep slab: what the removal of projections does to it, "
        "its noise and its background, and 2 were set by one count on pictures, and "
        f"{len(left_of_readers)} are of readers, AI vision models that put versions of its "
        "pictures in the order of their likeness to published ones. All of this was done "
        "outside the package" in sentences(forms)
    )
    # the number that was read on the rows of pictures is replaced
    assert "of no form of the chain: `line_wander`" not in sentences(forms)
    # and of the steps of a drift the README speaks for the preset that has one, and of what
    # moved in its scan beside what its row lists
    assert the_steps_as_read("plex_3mm", 6.0, 2.5, seams=("plex_3mm",)) in sentences(forms)
    of_pictures = sentences(
        section((out / "README.md").read_text(encoding="utf-8"), "What the pictures are")
    )
    assert (rows["motion"] > 0).all()
    assert (
        f"{of_the_drift('plex_3mm')} {of_the_seams('plex_3mm', beside_a_drift=True)} "
        f"{WHERE_IT_READ}" in of_pictures
    )
    assert "`gaps.left`" in sentences(forms).split("The params of the run replaced")[2]

    # and a data set whose presets have none of them
    off = sentences(
        section((two_eyes / "README.md").read_text("utf-8"), "The forms of the presets")
    )
    assert (
        "Thirty-six more forms are rules that are off unless a preset has them, two of them, "
        in off
    )
    assert "how far the flow is spread. They are off in every preset of this data set." in off
    assert "displaced by whole fine pixels" not in off
    assert OF_THE_LABELS_AND_THE_FORMS not in off and "`angiovue_3mm` has " not in off
    assert "What a slab loses to the removal of projections (" not in off
    assert "A share of that flow comes back as a soft grey" not in off
    assert "The removal of projections acts on the noise of a slab" not in off
    assert "What stands of the noise of such a slab is the stronger" not in off
    assert "Such a slab has a soft grey as well" not in off
    assert "The grey that the removal of projections leaves in a slab (" not in off
    assert "The soft grey of a slab without its projections about the feet" not in off
    assert "Such a slab has a faint grey ground in patches too" not in off
    assert "Not every small vessel gives the whole of its signal" not in off
    assert "the flow of the small vessels is another" not in off
    assert "shows its vessels changes with its rows and with the place" not in off
    assert "`angiovue_3mm` of this data set holds" not in off
    assert "are of a search over" not in off


def test_the_forms_of_the_removal_change_nothing_where_no_slab_has_its_projections_removed(
    networks: Path, tmp_path: Path
) -> None:
    """Fourteen of the thirty-six forms act on a slab from which the device removes
    projections. Where the params turn them on in a preset that has no such slab, the pictures
    and the labels are those that it has without them. The README says so in one sentence, and
    says nothing of what a slab loses, of a grey in it or of a background that is taken
    away."""
    name = "angiovue_6mm_hd"
    of_a_removal = [
        *("removal_loss", "removal_power", "removal_reach_um", "removal_even"),
        *("removal_grey", "removal_near", "removal_noise", "removal_noise_near"),
        *("removal_background", "removal_wide", "noise_beside_flow", "removal_haze"),
        *("foot_grey", "veil"),
    ]
    all_of_them = {form: FORMS_TURNED_ON[form] for form in of_a_removal}
    made, read = [], []
    for folder, more in (("with", all_of_them), ("without", {})):
        params = {"presets": {name: {**PATTERN, **more}}}
        out = written(tmp_path / folder, [3], networks, presets=[name], params=params)
        made.append(
            {
                path.relative_to(out): path.read_bytes()
                for kind in ("images", "labels")
                for path in (out / kind).rglob("*")
                if path.is_file()
            }
        )
        read.append(sentences((out / "README.md").read_text(encoding="utf-8")))
    assert made[0] == made[1] and len(made[0]) > 3
    idle = (
        f"No slab of `{name}` has its projections removed, so {joined(of_a_removal)} change "
        "nothing in its pictures and in its labels."
    )
    assert idle in read[0] and "No slab of" not in read[1]
    for words in (
        "What a slab loses to the removal",
        "A share of that flow comes back",
        "The removal of projections acts on the noise",
        "it does so less where the slab shows little flow",
        "What stands of the noise of such a slab",
        "The grey that the removal of projections leaves",
        "Such a slab has a soft grey as well",
        "The soft grey of a slab",
        "Such a slab has a faint grey ground in patches",
    ):
        assert words not in read[0]
    assert f"The display of `{name}` takes something away" not in read[0]
    assert "`removal_loss` = 0.35" in read[0]


def of_the_noise_near(*names: str) -> str:
    """What a README says of the noise of a slab where every preset with a level that the
    removal takes from it has a ``removal_noise_near`` as well."""
    return of_the_noise(*names, near=names)


# What turns a form on, by itself or with the form that it acts beside: the entries of a
# params file, the words by which a README names what is on, and the paragraphs that it has
# on it where the device removes projections from a slab.
ONE_FORM: list[tuple[dict[str, Any], str, list[Any]]] = [
    (
        {"removal_loss": 0.35, "removal_power": 1.6},
        "`removal_loss` = 0.35; `removal_power` = 1.6",
        [of_the_loss],
    ),
    (
        {"removal_loss": 0.35, "removal_reach_um": 12},
        "`removal_loss` = 0.35; `removal_reach_um` = 12 um",
        [of_the_loss],
    ),
    (
        {"removal_loss": 0.35, "removal_even": [0.3, 55]},
        "`removal_loss` = 0.35; `removal_even` = 0.3 over 55 um",
        [of_the_loss, of_what_comes_back],
    ),
    (
        {"removal_noise": [0.05, 0.6], "removal_noise_near": [0.15, 45]},
        "`removal_noise` = 0.05 V and the share 0.6; "
        "`removal_noise_near` = 0.15 V over 45 um",
        [of_the_noise_near],
    ),
    ({"removal_wide": [0.25, 70]}, "`removal_wide` = 0.25 over 70 um", []),
    ({"smooth_across": 0.6}, "`smooth_across` = 0.6", []),
    ({"display": {"row_offset_rule": "factor"}}, "`row_offset_rule` = factor", []),
    ({"display": {"shoulder": 0.3}}, "`shoulder` = 0.3", []),
    ({"speckle_across": 0.35}, "`speckle_across` = 0.35", []),
    (
        {"sharpness": FORMS_TURNED_ON["sharpness"]},
        "`sharpness` with `share` 0.22, `slow_rows` 0.1 and 200, `quick_rows` 0.06 and 25, "
        "`places` 0.08 and 140 and `blur_um` 14 and 21",
        [of_the_sharpness],
    ),
    (
        {"motion": {"seam_rate": 3.5, "seam_um": [4, 9], "seam_again": 0.4}},
        "`seam_rate` = 3.5 in a volume, with `seam_um` 4 and 9 um and `seam_again` 0.4, and "
        "`drift_back` 0",
        [],
    ),
]


def test_a_readme_names_a_form_with_its_numbers_where_a_preset_has_it_on_and_nowhere_else(
    tmp_path: Path,
) -> None:
    """A README gives the numbers of a form beside the name of the preset that has it on, and
    says in a paragraph what it makes of the pictures and what the labels follow of it. Held
    form by form against the README of a run without any: what the one says and the other does
    not are the paragraphs of that form and of no other. Where a device removes projections
    from no slab, one sentence says of the forms of that removal that they change nothing.
    Where two presets have the same forms on, a paragraph names both, and one on the removal
    the preset that has such a slab. A power of 1 and a blur that is as wide across the rows
    as along them are off, and on below 1 as above it."""
    runs = iter(range(1000))
    does_not, removes = "angiovue_6mm_hd", "plex_3mm"
    for name in (does_not, removes):
        assert PRESETS[name].slabs["deep"].removal == (name == removes)

    def said_of(of_presets: dict[str, dict[str, Any]]) -> list[str]:
        """The paragraphs of the section on the forms of a run of the two presets, before its
        first eye, but for the list of where the numbers of each come from."""
        out, params = tmp_path / str(next(runs)), {"presets": of_presets}
        job = begun(out, [1], None, presets=[does_not, removes], params=params)
        # one scan of each, with the motion of a nominal one
        rows = [
            {"eye": 1, "field": "fovea", "preset": name, "motion": 1.0}
            for name in (does_not, removes)
        ]
        closed = types.SimpleNamespace(settings=job.run.settings, rows=rows)
        parts = "\n".join(dataset._of_the_forms(closed)).split("\n\n")
        return [sentences(part) for part in parts if not re.match(r"- `\w+`: of ", part)]

    plain = said_of({})
    (all_off,) = [part for part in plain if part.startswith("Thirty-six more forms are")]
    what_each_is = all_off.removesuffix(" They are off in every preset of this data set.")
    assert what_each_is != all_off

    def beside_the_plain(of_presets: dict[str, dict[str, Any]]) -> list[str]:
        """What is said of a run and not of one without a form, after what every form is."""
        said = said_of(of_presets)
        assert [part for part in plain if part not in said] == [all_off]
        first, *others = [part for part in said if part not in plain]
        assert first == what_each_is
        return others

    for fields, words, paragraphs in ONE_FORM:
        forms = [
            form
            for entry, value in fields.items()
            for form in (value if entry in ("display", "motion") else [entry])
        ]
        one = len(forms) == 1
        of_a_removal = all(form.startswith("removal_") for form in forms)
        idle = (
            f"No slab of `{does_not}` has its projections removed, so {joined(forms)} "
            f"{'changes' if one else 'change'} nothing in its pictures and in its labels."
        )

        def otherwise(name: str) -> str:
            return (
                f"**The preset `{name}` of this data set holds "
                f"{'another value' if one else 'other values'} of {joined(forms)} than "
                f"{'the one' if one else 'those'} with which its numbers were set.** No "
                "number of it was fitted so, and nobody has held such a picture against a "
                "real one."
            )

        of_one = [paragraph(removes) for paragraph in paragraphs]
        assert beside_the_plain({removes: fields}) == [
            f"- `{removes}` has {words}.",
            OF_THE_LABELS_AND_THE_FORMS,
            *of_one,
            otherwise(removes),
        ]
        of_the_other = [paragraph(does_not) for paragraph in paragraphs]
        assert beside_the_plain({does_not: fields}) == [
            f"- `{does_not}` has {words}.",
            OF_THE_LABELS_AND_THE_FORMS,
            *([idle] if of_a_removal else of_the_other),
            otherwise(does_not),
        ]
        of_both = [paragraph(does_not, removes) for paragraph in paragraphs]
        assert beside_the_plain({does_not: fields, removes: fields}) == [
            f"- `{does_not}` has {words}. - `{removes}` has {words}.",
            OF_THE_LABELS_AND_THE_FORMS,
            *([idle, *of_one] if of_a_removal else of_both),
            otherwise(does_not),
            otherwise(removes),
        ]

    assert said_of({removes: {"removal_power": 1, "smooth_across": 1}}) == plain
    below_and_above = {"removal_power": 0.5, "smooth_across": 1.4}
    assert beside_the_plain({removes: below_and_above})[0] == (
        f"- `{removes}` has `removal_power` = 0.5; `smooth_across` = 1.4."
    )


def test_a_readme_says_of_a_drift_and_of_seams_what_no_list_of_a_row_names(
    tmp_path: Path,
) -> None:
    """The row of a scan lists its events, its strips and its blinks. What a drift and seams
    do to its B-scans stands in no list: the README says so of every preset with one or the
    other of which a scan moved, with one word on where the displacement is had, and names no
    file for it in a run without the truth in depth. Of a preset whose scans all lie still it
    says neither."""
    runs = iter(range(100))
    one, two = "plex_3mm", "plex_6mm"
    drift = {"drift_um": 3.0}
    seams = {"seam_rate": 3.0, "seam_um": [4.0, 8.0]}

    def said_of(
        motions: dict[str, dict[str, Any]], moved: list[tuple[str, float]], depth: bool = True
    ) -> str:
        """What stands between the lists of a row and the cut of a displacement, in the README
        of a run with such motions whose scans had these settings of the motion."""
        params = {"presets": {name: {"motion": of_it} for name, of_it in motions.items()}}
        job = begun(tmp_path / str(next(runs)), [1], None, presets=[one, two], params=params)
        settings = {**job.run.settings, "truth": {"written": depth}}
        rows = [{"preset": name, "motion": of_it, "limited": 0} for name, of_it in moved]
        closed: Any = types.SimpleNamespace(settings=settings, rows=rows)
        said = sentences("\n".join(dataset._of_what_moved(closed)))
        before = "the labels of the scan say where each acted in its pictures. "
        after = "The displacement of an A-scan is cut to what the beam of its scan lets"
        assert said.count(before) == said.count(after) == 1
        return said[said.index(before) + len(before) : said.index(after)].rstrip()

    both_moved = [(one, 0.8), (two, 1.1)]
    assert said_of({}, both_moved) == ""
    assert said_of({one: drift}, both_moved) == f"{of_the_drift(one)} {WHERE_IT_READ}"
    assert said_of({two: seams}, both_moved) == f"{of_the_seams(two)} {WHERE_IT_READ}"
    assert said_of({one: seams, two: {**drift, **seams}}, both_moved) == (
        f"{of_the_drift(two)} {of_the_seams(one, two, beside_a_drift=True)} {WHERE_IT_READ}"
    )
    # the scans of one preset lie still, one scan of the other moved
    of_both = {one: {**drift, **seams}, two: seams}
    assert said_of(of_both, [(one, 0.0), (one, 0.0), (two, 0.0), (two, 0.4)]) == (
        f"{of_the_seams(two)} {WHERE_IT_READ}"
    )
    assert said_of(of_both, [(one, 0.0), (two, 0.0)]) == ""
    # and a run that writes no file of what a scan could show
    in_the_label = (
        "How far every A-scan read from its place is in the label `displacement_um`."
    )
    assert said_of({two: seams}, both_moved, depth=False) == (
        f"{of_the_seams(two)} {in_the_label}"
    )


def test_what_a_readme_says_of_seams_and_a_sharpness_holds_of_the_files(
    networks: Path, tmp_path: Path
) -> None:
    """One scan of an eye that makes steps of its own and none else, under a preset with a
    sharpness and a speckle that is alike between B-scans. The README names the three, and the
    files are as it says. The lists of the row are empty, and the label ``displacement_um``
    has every B-scan as far from its place as the seams laid it, alike along a row and in a
    few steps. What the labels mark of the vessels is what they mark in that scan with a
    speckle of its own in every B-scan, of which the picture is another. And no array and no
    column that the data dictionary describes is of the share that the scan spread: the word
    stands where it says what the setting ``motion`` acts on and what ``visible_<slab>``
    marks, and nowhere else."""
    name, slabs = "plex_3mm", ["superficial", "deep"]
    still = {"event_rate": 0.0, "strip_rate": [0.0, 0.0]}
    fields = {
        **PATTERN,
        "motion": {**still, "seam_rate": 5.0, "seam_um": [6.0, 14.0], "seam_again": 0.3},
        "speckle_across": 0.35,
        "sharpness": FORMS_TURNED_ON["sharpness"],
    }
    # no scan with next to no motion
    params = {"presets": {name: fields}, "randomise": {"motion_shape": 40.0}}
    out = written(tmp_path / "out", [1], networks, presets=[name], slabs=slabs, params=params)

    dataset.check_dictionary(out)
    readme = (out / "README.md").read_text(encoding="utf-8")
    forms = sentences(section(readme, "The forms of the presets"))
    assert "`speckle_across` = 0.35" in forms and of_the_sharpness(name) in forms
    of_pictures = sentences(section(readme, "What the pictures are"))
    assert f"{of_the_seams(name)} {WHERE_IT_READ}" in of_pictures
    (row,) = pd.read_parquet(out / "scans.parquet").to_dict("records")
    seed = int(row["seed"])
    listed = [json.loads(row[column]) for column in ("events", "strips", "blink_bands")]
    assert listed == [[[]], [], [[]]] and row["motion"] > 0.5
    in_file = arrays_of(out / "labels" / f"{row['id']}.npz")
    away_um = in_file["displacement_um"]
    assert (away_um == away_um[:, :1]).all() and away_um.max() > 5.0
    assert 1 <= np.count_nonzero(np.diff(away_um[:, 0])) < 20
    assert row["a_scans_displaced"] == np.count_nonzero(away_um) > 5000

    device, _ = dataset._device(name, fields)
    drawn = randomise.draw(device, seed, params=params["randomise"])
    made, _ = dataset.scene_of(
        1, "fovea", dataclasses.replace(device, speckle_across=0.0), networks=networks
    )
    shot = acquire.acquire(made, seed, drawn, slabs)
    of_it = labels.labels(made, shot, slabs)
    where_it_acted = re.compile("(replica|replica_left|removed_flow)_")
    marks = [label for label in in_file if not where_it_acted.match(label)]
    assert {"visible_deep", "centreline_deep", "policy_thin", "calibre"} < set(marks)
    for label in marks:
        as_written = of_it[label][:, ::-1] if row["mirrored"] else of_it[label]
        if label != "zone_outline":
            assert np.array_equal(in_file[label], as_written), label
    for slab, picture in shot.images.items():
        as_written = picture[:, ::-1] if row["mirrored"] else picture
        in_png = picture_of(out / "images" / slab / f"{row['id']}.png")
        assert (in_png != as_written).mean() > 0.05, slab

    described = (out / "DATA_DICTIONARY.md").read_text(encoding="utf-8")
    assert "`visible_superficial`" in described
    assert not re.search("speckle_across|share_spread|is spread", described)
    in_words = [line for line in described.splitlines() if "sharpness" in line]
    assert {line.split("`")[1] for line in in_words} == {
        "motion",
        *(f"visible_{slab}" for slab in slabs),
    }


def test_a_readme_says_where_two_slabs_without_one_border_are_cut_and_what_is_between() -> (
    None
):
    """Where the deep slab of a preset begins as its superficial one ends, a README gives
    one entry of evidence for the cut. Where it does not, it says of either bound where it
    lies and where it comes from, and that the tissue between the two is in neither slab,
    or in both. No preset of the package has two such bounds; one of which the params of a
    run replaced a bound has them, and for that bound there is no evidence. It names the
    arrays with the depth cells of a slab in a data set that has them."""
    no_evidence = "replaced by the params of the run: there is no evidence for it."

    def said_of(name: str, changes: dict[str, Any], in_depth: bool = True) -> tuple[str, str]:
        device, replaced = dataset._device(name, changes)
        fields = json.loads(json.dumps(dataclasses.asdict(device)))
        of_device = {"slabs": list(device.slabs), "fields": fields, "replaced": replaced}
        settings = {"presets": {name: of_device}, "truth": {"written": in_depth}}
        run = types.SimpleNamespace(settings=settings)
        return (
            dataset._of_the_cut(name, of_device),
            sentences(" ".join(dataset._of_the_tissue_between(run))),
        )

    def entry(name: str, place: str) -> str:
        return presets.EVIDENCE[name][place].split(": ", 1)[1]

    # one border, and one entry for it
    end, beginning = "slabs.superficial.bottom", "slabs.deep.top"
    of_plex = entry("plex_3mm", end)
    assert of_plex == entry("plex_3mm", beginning)
    assert said_of("plex_3mm", {}) == (of_plex, "")
    moved = {"superficial": {"bottom": ["ZEISS_IPL", 4]}, "deep": {"top": ["ZEISS_IPL", 4]}}
    assert said_of("plex_3mm", {"slabs": moved}) == (no_evidence, "")
    # two of them: each with its place
    of_cut, between = said_of("plex_3mm", {"slabs": {"deep": {"top": ["ZEISS_IPL", 12.5]}}})
    assert of_cut == (
        f"the superficial slab ends at `ZEISS_IPL`: {of_plex} The deep slab begins 12.5 um "
        f"below `ZEISS_IPL`: {no_evidence}"
    )
    assert between == (
        "Under `plex_3mm` the deep slab does not begin where the superficial one ends. Where "
        "it begins below that place, the tissue between the two is in neither: a vessel "
        "there is in no picture and in no label of the two, and only in those of a slab that "
        "reaches over it. Where it begins above that place, both have what lies between. The "
        "copy that a vessel leaves in the deep slab is of every vessel above its top, those "
        "between the two slabs among them. `slab_first_<slab>` and `slab_end_<slab>` of "
        "`cells/` have the depth cells of each slab at every A-scan."
    )
    # the preset whose slabs meet above the published rule has one border as well, and with
    # another top of its deep slab it has two, in a data set without volumes: the slabs share
    # what lies between them there
    slabs = PRESETS["plex_3mm_matched"].slabs
    surface, offset = slabs["superficial"].bottom
    assert (surface, offset) == slabs["deep"].top and offset < 0
    assert said_of("plex_3mm_matched", {}) == (entry("plex_3mm_matched", end), "")
    assert entry("plex_3mm_matched", end) == entry("plex_3mm_matched", beginning)
    higher = {"slabs": {"deep": {"top": [surface, offset - 29.0]}}}
    of_cut, between = said_of("plex_3mm_matched", higher, in_depth=False)
    assert of_cut == (
        f"the superficial slab ends {-offset:g} um above `{surface}`: "
        f"{entry('plex_3mm_matched', end)} The deep slab begins {29.0 - offset:g} um above "
        f"`{surface}`: {no_evidence}"
    )
    assert between.startswith("Under `plex_3mm_matched` the deep slab does not begin where")
    assert between.endswith("those between the two slabs among them.")


def test_a_readme_says_how_far_the_scans_of_a_preset_lie_apart_and_by_what(
    tmp_path: Path,
) -> None:
    """Two spreads of ``plex_3mm_matched`` are how far four published pairs of pictures lie
    apart, in brightness and in speckle, and the scans of one clinic lie closer together: the
    section on the presets says so, with the numbers. One that the params of a run replaced is
    not among them. Where they replace the black of the display and not its spread, the
    section says that the spread belongs to the other black; and it says where in
    ``dataset.json`` the numbers stand with which the scans were drawn."""

    runs = iter(range(100))

    def said_of(params: dict[str, Any]) -> str:
        """The section of a run whose params are these, before its first eye."""
        devices = ["plex_3mm", "plex_3mm_matched"]
        out = tmp_path / str(next(runs))
        job = begun(out, [1], None, presets=devices, params=params)
        closed = types.SimpleNamespace(settings=job.run.settings, rows=[])
        return sentences("\n".join(dataset._of_the_forms(closed)))

    def apart(of_what: str, shown: str) -> str:
        return (
            f"How far its scans are drawn apart in {of_what} at the amount 1 is how far four "
            "published pairs of pictures lie apart, each of which was held by itself against "
            f"scans of this preset ({shown}). The pairs are of four articles, and how each was "
            "exported is not known: scans that one clinic exports in one way lie closer together."
        )

    def least_gain(least: str, spread: str) -> str:
        return (
            f"No scan of it has a gain below {least} times the nominal one "
            "(`display_gain_least`), at which a lower one is mirrored: so the logarithms of the "
            f"gains have a standard deviation of {spread} at the amount 1."
        )

    matched = "plex_3mm_matched"
    gain, speckle = (
        f"`display_gain_sd` = {PRESETS[matched].display_gain_sd:g}",
        f"`speckle_sd` = {presets.RANDOMISER[matched]['speckle_sd']:g}",
    )
    of_another_black = (
        "`black_shift_sd` follows from the black that the package has for the preset, not "
        "from the one of this run."
    )
    brought = (
        "what a preset brings in the place of one stands under `presets.<name>.randomise`"
    )
    plain = said_of({})
    assert plain.count("How far its scans are drawn apart in") == 1
    # the least gain and how far apart it leaves the gains, for the preset that has one, and
    # for both where the run gives another one; none where the run takes it away
    rng, spread = np.random.default_rng(3), PRESETS[matched].display_gain_sd
    for least, sd in (
        (presets.RANDOMISER[matched]["display_gain_least"], spread),
        (0.6, spread),
    ):
        of_the_gains = np.log(least) + np.abs(sd * rng.normal(size=400_000) - np.log(least))
        params = {} if least > 0.6 else {"randomise": {"display_gain_least": least}}
        said = said_of(params)
        assert least_gain(f"{least:g}", f"{of_the_gains.std():.2f}") in said
        assert said.count("No scan of it has a gain below") == (1 if least > 0.6 else 2)
    assert "No scan of it has a gain" not in said_of({"randomise": {"display_gain_least": 0}})
    assert apart("brightness and speckle", f"{gain}, {speckle}") in plain
    assert of_another_black not in plain and brought not in plain
    of_a_black = {"presets": {matched: {"display": {"black": 0.0}}}}
    assert said_of(of_a_black).count(of_another_black) == 1
    both = {**of_a_black, "randomise": {"black_shift_sd": 0.002}}
    assert of_another_black not in said_of(both) and brought in said_of(both)
    assert apart("speckle", speckle) in said_of(
        {"presets": {matched: {"display_gain_sd": 0.1}}}
    )
    assert apart("brightness", gain) in said_of({"randomise": {"speckle_sd": 0.1}})
    neither = {"presets": {matched: {"display_gain_sd": 0.1}}}
    without = {**neither, "randomise": {"speckle_sd": 0.1}}
    assert "How far its scans are drawn apart in" not in said_of(without)


def test_a_line_on_the_cut_of_a_preset_is_of_the_bounds_that_it_has() -> None:
    """What a preset must not be taken to claim of where it cuts its two single slabs, and of
    what lies between them, is said of the bounds that the package gives it. A data set asks the
    bounds in force: to a preset of which the params of its run gave either of the two slabs
    another bound, or both of them another border, it does not give these lines, in the README
    or in ``dataset.json``, and gives it every other. Bounds that the params give once more are
    those of the preset, and so are they with another gain of a slab."""
    matched, triton = "plex_3mm_matched", "triton_3mm"
    end = list(PRESETS[matched].slabs["superficial"].bottom)
    beginning = list(PRESETS[matched].slabs["deep"].top)

    def said_of(changes: dict[str, dict[str, Any]]) -> dict[str, list[str]]:
        """The lines for each of three presets in a run with such params."""
        of_run = {}
        for name in (matched, triton, "plex_3mm"):
            device, _ = dataset._device(name, changes.get(name, {}))
            of_run[name] = {"fields": json.loads(json.dumps(dataclasses.asdict(device)))}
        lines = dataset._not_claimed({"presets": of_run})
        return {name: [line for line, names in lines if name in names] for name in of_run}

    as_they_are = said_of({})
    assert as_they_are == {
        name: [line for line, names in presets.NOT_CLAIMED if name in names]
        for name in as_they_are
    }
    of_the_cut = {
        name: [line for line in lines if line in presets.NOT_CLAIMED_OF_ITS_CUT]
        for name, lines in as_they_are.items()
    }
    assert {name: len(lines) for name, lines in of_the_cut.items()} == {
        matched: 2,
        triton: 1,
        "plex_3mm": 0,
    }
    for slabs in (
        {"deep": {"top": [beginning[0], beginning[1] - 29.0]}},
        {"superficial": {"bottom": [end[0], end[1] + 5.0]}},
        {"superficial": {"bottom": ["ZEISS_IPL", 0]}, "deep": {"top": ["ZEISS_IPL", 0]}},
        {"deep": {"top": [beginning[0], beginning[1] + 1.0]}},
        {"deep": {"bottom": ["OPL_ONL", 0]}},
    ):
        found = said_of({matched: {"slabs": slabs}})
        assert found[matched] == [
            line for line in as_they_are[matched] if line not in of_the_cut[matched]
        ], slabs
        assert {**found, matched: None} == {**as_they_are, matched: None}
    for slabs in (
        {"superficial": {"bottom": end}, "deep": {"top": beginning}},
        {"deep": {"gain": 1.0}},
        {"retina": {"bottom": ["BM", 0]}},
    ):
        assert said_of({matched: {"slabs": slabs}}) == as_they_are, slabs
    otherwise = said_of({triton: {"slabs": {"superficial": {"bottom": ["IPL_INL", 0]}}}})
    assert otherwise[triton] == [
        line for line in as_they_are[triton] if line not in of_the_cut[triton]
    ]


def test_the_gaps_and_the_slabs_of_a_params_file_are_taken_whole_or_in_part() -> None:
    """The gaps of a preset that has them take some of their numbers from a params
    file, and are taken away by null; a preset without gaps takes every number of them,
    and null leaves it as it is. A slab that a file adds needs every field of a slab rule
    and no other. The places that were replaced are named, each number by itself."""
    none, has = PRESETS["plex_3mm"], PRESETS["plex_3mm_matched"]
    of_gaps = [f"gaps.{field.name}" for field in dataclasses.fields(presets.Gaps)]
    assert none.gaps is None and has.gaps is not None and len(of_gaps) == 5

    assert dataset._device("plex_3mm_matched", {"gaps": {"soft": 0.7}}) == (
        dataclasses.replace(has, gaps=dataclasses.replace(has.gaps, soft=0.7)),
        ["gaps.soft"],
    )
    assert dataset._device("plex_3mm_matched", {"gaps": None}) == (
        dataclasses.replace(has, gaps=None),
        sorted(of_gaps),
    )
    assert dataset._device("plex_3mm", {"gaps": None}) == (none, ["gaps"])
    whole = FORMS_TURNED_ON["gaps"]
    assert dataset._device("plex_3mm", {"gaps": whole}) == (
        dataclasses.replace(none, gaps=presets.Gaps(**whole)),
        sorted(of_gaps),
    )

    with_mine, places = dataset._device("plex_3mm", {"slabs": {"mine": A_NEW_SLAB}})
    added = presets.SlabRule(("NFL_GCL", 0.0), ("IPL_INL", 0.0), False, 1.0)
    assert with_mine == dataclasses.replace(none, slabs={**none.slabs, "mine": added})
    assert (
        places == sorted(f"slabs.mine.{field}" for field in A_NEW_SLAB) and len(places) == 4
    )
    without_gain = {field: value for field, value in A_NEW_SLAB.items() if field != "gain"}
    for given in ({**A_NEW_SLAB, "colour": 1}, without_gain, None):
        with pytest.raises(
            ValueError, match="the new slab 'mine' takes the fields of a Slab"
        ):
            dataset._device("plex_3mm", {"slabs": {"mine": given}})


@pytest.mark.parametrize(
    "form, kind",
    [
        ("uneven", presets.Uneven),
        ("veil", presets.Veil),
        ("sharpness", presets.Sharpness),
    ],
)
def test_every_other_record_of_a_form_of_a_params_file_is_taken_whole_or_in_part(
    form: str, kind: type[Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    """What holds of the gaps holds of the shares of the small vessels, of the grey ground in
    patches and of the sharpness: a preset that has the record takes some of its
    numbers from a params file, a list as the pair that it stands for, and loses it by null; a
    preset without it takes every number of it and is refused with one missing, by the name of
    the form and with the fields that it takes, and null leaves it as it is. The preset that
    has all three is made here."""
    none = PRESETS["plex_3mm"]
    has = dataclasses.replace(PRESETS["plex_3mm_matched"], sharpness=A_SHARPNESS)
    monkeypatch.setitem(presets.PRESETS, "plex_3mm_matched", has)
    fields = [field.name for field in dataclasses.fields(kind)]
    places = sorted(f"{form}.{field}" for field in fields)
    of_none, of_one = getattr(none, form), getattr(has, form)
    assert of_none is None and of_one is not None

    some, taken = {
        "uneven": ({"venules": [0.4, 2.0]}, {"venules": (0.4, 2.0)}),
        "veil": ({"reach_um": 150}, {"reach_um": 150.0}),
        "sharpness": ({"places": [0.2, 90]}, {"places": (0.2, 90.0)}),
    }[form]
    (changed,) = some
    assert dataset._device("plex_3mm_matched", {form: some}) == (
        dataclasses.replace(has, **{form: dataclasses.replace(of_one, **taken)}),
        [f"{form}.{changed}"],
    )
    assert dataset._device("plex_3mm_matched", {form: None}) == (
        dataclasses.replace(has, **{form: None}),
        places,
    )
    assert dataset._device("plex_3mm", {form: None}) == (none, [form])
    whole = FORMS_TURNED_ON[form]
    made, replaced = dataset._device("plex_3mm", {form: whole})
    assert (made, replaced) == (dataclasses.replace(none, **{form: kind(**whole)}), places)
    assert all(
        tuple(np.ravel(value)) == tuple(np.ravel(getattr(getattr(made, form), name)))
        for name, value in whole.items()
    )
    for missing in fields:
        given = {field: value for field, value in whole.items() if field != missing}
        said = (
            f"'{form}' of a preset that has none takes the fields of "
            f"{'an' if form == 'uneven' else 'a'} {kind.__name__}, {fields}, each with its "
            f"value, or null; got {given!r}."
        )
        with pytest.raises(ValueError, match=re.escape(said)):
            dataset._device("plex_3mm", {form: given})
        # the preset that has the record keeps its own number there
        kept, _ = dataset._device("plex_3mm_matched", {form: given})
        held = getattr(kept, form)
        assert held == dataclasses.replace(
            kind(**whole), **{missing: getattr(of_one, missing)}
        )


def test_a_data_set_is_closed_by_the_version_of_the_package_that_made_it(
    two_eyes: Path, networks: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """What a data set says of its presets, of its labels and of what its pictures do
    not show is what the package says of them. Another version of the package neither
    closes nor checks a data set, nor adds a scan to it, and leaves it as it is, with
    its README. So does a package that knows another format."""
    out = a_copy(two_eyes, tmp_path)
    before = files_of(out)
    monkeypatch.setattr(provenance, "package_version", lambda: "9.9.9+local")

    said = "was begun with version .* of the package, and this is version 9.9.9"
    with pytest.raises(DatasetError, match=said):
        dataset.finish_dataset(out)
    with pytest.raises(DatasetError, match=said):
        dataset.check_dictionary(out)
    with pytest.raises(UnusableDirectory, match="they differ in \\['package'\\]"):
        written(out, [0, 1], networks, scans_per_scene=2)
    assert files_of(out) == before

    monkeypatch.undo()
    monkeypatch.setattr(dataset, "FORMAT_VERSION", 2)
    with pytest.raises(DatasetError, match="has the format version 1; .* closes version 2"):
        dataset.finish_dataset(out)
    assert files_of(out) == before


# What run.json holds of every preset of a run.
OF_A_PRESET = [
    "number",
    "digest",
    "replaced",
    "randomise",
    "slabs",
    "policies",
    "forms",
    "fields",
]


def as_other_code_left_it(
    of: Path, out: Path, of_a_preset: dict[str, Any], named: str | None = None
) -> Path:
    """A copy of a data set as code that records other entries of a preset would have
    left it: with those entries in its run.json, under the digest of the settings that
    the file then holds, which every row carries. ``named`` is another name for its
    preset, as code with other presets gives it."""
    shutil.copytree(of, out)
    recorded = read_json(out / "run.json")
    settings = recorded["settings"]
    settings["presets"] = {named or name: dict(of_a_preset) for name in settings["presets"]}
    as_json = json.dumps(settings, sort_keys=True).encode("utf-8")
    digest = hashlib.sha256(as_json).hexdigest()
    as_written = json.dumps({"digest": digest, "settings": settings}, indent=1)
    (out / "run.json").write_text(as_written + "\n", encoding="utf-8")
    for path in sorted((out / "scans").glob("*.json")):
        row = read_json(path)
        assert row["run"] == recorded["digest"]
        path.write_text(json.dumps({**row, "run": digest}), encoding="utf-8")
    return out


@pytest.mark.parametrize(
    "without, more, said",
    [
        ("randomise", {}, "it lacks `randomise`"),
        (
            "forms",
            {"notes": []},
            "it lacks `forms` and holds `notes`, which this code does not record",
        ),
        (None, {"notes": []}, "it holds `notes`, which this code does not record"),
        # code of before the forms that are off by default
        (
            None,
            {"forms": FORMS["angiovue_3mm"]},
            "it lacks `forms.clusters`, `forms.rows`, `forms.thin_power`, "
            "`forms.strokes_px`, `forms.skew`, `forms.removal_loss`, `forms.removal_grey`, "
            "`forms.removal_near`, `forms.removal_noise`, `forms.noise_beside_flow`, "
            "`forms.speckle_below`, `forms.speckle_even`, `forms.removal_background`, "
            "`forms.removal_haze`, `forms.foot_grey`, `forms.background_most`, "
            "`forms.background_from`, `forms.background_wide`, `forms.row_offset_over_um`, "
            "`forms.gain_rule`, `forms.gaps`, `forms.uneven`, `forms.veil`, "
            "`forms.speckle_rule`, `forms.drift_um`, `forms.drift_even`, "
            "`forms.drift_back`, `forms.seam_rate`, `forms.seam_um`, `forms.seam_again`, "
            "`forms.row_offset_rule`, `forms.shoulder`, `forms.removal_power`, "
            "`forms.removal_reach_um`, `forms.removal_noise_near`, `forms.removal_even`, "
            "`forms.removal_wide`, `forms.smooth_across`, `forms.speckle_across` and "
            "`forms.sharpness`",
        ),
        # code of before the preset brought what it brings to the randomiser
        (
            None,
            {"randomise": {}},
            "it lacks "
            + joined([f"randomise.{at}" for at in presets.RANDOMISER["angiovue_3mm"]]),
        ),
        # and code that has it bring other numbers, and one that this does not have
        (
            None,
            {
                "randomise": {
                    **dict.fromkeys(presets.RANDOMISER["angiovue_3mm"], 77.0),
                    "haste": 1.0,
                }
            },
            "it holds `randomise.haste`, which this code does not record and has another number "
            "for " + joined([f"randomise.{at}" for at in presets.RANDOMISER["angiovue_3mm"]]),
        ),
        # code with one form more than this has
        (
            None,
            {
                "forms": {
                    **FORMS["angiovue_3mm"],
                    **forms_that_are_off(),
                    "shadow_um": 0.0,
                }
            },
            "it holds `forms.shadow_um`, which this code does not record",
        ),
    ],
)
def test_a_data_set_of_other_code_under_the_same_version_is_not_closed(
    two_eyes: Path,
    networks: Path,
    tmp_path: Path,
    without: str | None,
    more: dict[str, Any],
    said: str,
) -> None:
    """A version names the code that ran only where the package runs as it was
    installed: an installation in place records one version whatever code it runs. So a
    data set of other code can record the version of this one. The closing step reads of
    every preset what the run recorded of it, the number of the randomiser that the preset
    brings and every form among it: a run.json that lacks such an entry, or holds one that
    this code does not record or another number of the randomiser than the preset brings,
    is refused by the name of the entry and of the preset. Such a data set is neither
    closed nor checked nor given a scan, and is left as it is, with its README."""
    (of_device,) = read_json(two_eyes / "run.json")["settings"]["presets"].values()
    assert list(of_device) == OF_A_PRESET
    other = {entry: held for entry, held in of_device.items() if entry != without}
    out = as_other_code_left_it(two_eyes, tmp_path / "other", {**other, **more})
    before = files_of(out)
    assert "README.md" in before

    refusal = (
        "run.json of the data set in .* does not hold of the preset 'angiovue_3mm' what "
        f"this code records of every preset of a run: {re.escape(said)}\\. The data set "
        "was begun by other code than this, which records the same version of the package"
    )
    with pytest.raises(DatasetError, match=refusal):
        dataset.finish_dataset(out)
    with pytest.raises(DatasetError, match=refusal):
        dataset.check_dictionary(out)
    with pytest.raises(UnusableDirectory, match="they differ in \\['presets'\\]"):
        written(out, [0, 1], networks, scans_per_scene=2)
    assert files_of(out) == before

    # with the entries of this code the same copy is a data set of this code again
    as_it_was = as_other_code_left_it(two_eyes, tmp_path / "same", of_device)
    assert read_json(as_it_was / "run.json") == read_json(two_eyes / "run.json")
    dataset.finish_dataset(as_it_was)
    dataset.check_dictionary(as_it_was)
    assert {
        name: held for name, held in files_of(as_it_was).items() if name.endswith(".md")
    } == {name: held for name, held in files_of(two_eyes).items() if name.endswith(".md")}


@pytest.mark.parametrize("change", ["one number less", "one number more"])
def test_a_data_set_whose_scans_another_randomiser_drew_is_not_closed(
    two_eyes: Path, tmp_path: Path, change: str
) -> None:
    """The README and ``dataset.json`` give the evidence of the numbers with which the scans
    were drawn. Of a run that has not the same numbers of the randomiser as this code that
    evidence says nothing: the closing step and the check refuse it by the name of the number
    and leave it as it is."""
    out = a_copy(two_eyes, tmp_path)
    settings = read_json(out / "run.json")["settings"]
    if change == "one number less":
        name = "display_gain_least"
        assert settings["randomise"].pop(name) == 0.0
    else:
        name = "haste"
        settings["randomise"][name] = 1.0
    digest = hashlib.sha256(json.dumps(settings, sort_keys=True).encode("utf-8")).hexdigest()
    as_written = json.dumps({"digest": digest, "settings": settings}, indent=1)
    (out / "run.json").write_text(as_written + "\n", encoding="utf-8")
    before = files_of(out)
    said = re.escape(
        "does not have the numbers of the randomiser that this code draws the settings of a "
        f"scan with: `{name}` stands in one of the two alone. The data set was begun by other "
        "code than this"
    )
    for step in (dataset.finish_dataset, dataset.check_dictionary):
        with pytest.raises(DatasetError, match=f"run.json of the data set in .* {said}"):
            step(out)
    assert files_of(out) == before and "README.md" in before


def test_a_data_set_with_a_preset_that_the_package_does_not_have_is_not_closed(
    two_eyes: Path, tmp_path: Path
) -> None:
    """Code with one preset more can begin a data set under the version of this one. The
    closing step and the check refuse it by the name of that preset, with the names of
    those that this package has, and leave it as it is."""
    (of_device,) = read_json(two_eyes / "run.json")["settings"]["presets"].values()
    out = as_other_code_left_it(two_eyes, tmp_path / "other", of_device, named="plex_9mm")
    before = files_of(out)
    refusal = re.escape(
        f"names the preset 'plex_9mm', and this package has {joined(list(PRESETS))}. The "
        "data set was begun by other code than this, which records the same version of the "
        "package."
    )
    for step in (dataset.finish_dataset, dataset.check_dictionary):
        with pytest.raises(DatasetError, match=f"run.json of the data set in .* {refusal}"):
            step(out)
    assert files_of(out) == before


def test_a_data_set_of_code_without_the_truth_in_depth_is_not_closed(
    two_eyes: Path, networks: Path, tmp_path: Path
) -> None:
    """Code of before the truth in depth recorded whether the networks of a run were
    kept, and nothing of the truth. A data set that such code began under the version
    of this one is refused by the closing step and by the check, by the name of the
    entry that its run.json lacks, and takes no scan of this code: its settings are
    others. It is left as it is."""
    out = a_copy(two_eyes, tmp_path)
    settings = read_json(out / "run.json")["settings"]
    del settings["truth"]
    settings["networks"]["kept"] = False
    digest = hashlib.sha256(json.dumps(settings, sort_keys=True).encode("utf-8")).hexdigest()
    as_written = json.dumps({"digest": digest, "settings": settings}, indent=1)
    (out / "run.json").write_text(as_written + "\n", encoding="utf-8")
    before = files_of(out)

    said = (
        "run.json of the data set in .* does not say whether its run writes the truth in "
        "depth of its scenes \\(`truth`\\), as this code records it of every run\\. The "
        "data set was begun by other code than this"
    )
    with pytest.raises(DatasetError, match=said):
        dataset.finish_dataset(out)
    with pytest.raises(DatasetError, match=said):
        dataset.check_dictionary(out)
    with pytest.raises(UnusableDirectory, match="differ in \\['networks', 'truth'\\]"):
        written(out, [0, 1], networks, scans_per_scene=2)
    assert files_of(out) == before and "README.md" in before


def test_a_data_set_of_grown_eyes_that_does_not_say_whether_they_have_side_trees_is_not_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every run that grows its eyes records whether it builds them with side trees, also
    where nobody asked. Code of before that default recorded what the params gave, and
    grew eyes without side trees where they gave nothing: under the version of this code
    its data set would get a command that makes other eyes. The closing step and the check
    refuse it by the entry that is missing, and leave it as it is."""
    Generator(monkeypatch)
    out = tmp_path / "out"
    dataset.write_dataset(out, [5], amount=0.0, **ASKED)
    settings = read_json(out / "run.json")["settings"]
    assert settings["params"].pop("capillaries") == GROWN_BEDS
    digest = hashlib.sha256(json.dumps(settings, sort_keys=True).encode("utf-8")).hexdigest()
    as_written = json.dumps({"digest": digest, "settings": settings}, indent=1)
    (out / "run.json").write_text(as_written + "\n", encoding="utf-8")
    before = files_of(out)

    said = re.escape(
        "does not say whether its eyes were grown with side trees (`side_trees` under "
        "`capillaries` of `params`), as this code records it of every run that grows its "
        "eyes. The data set was begun by other code than this"
    )
    for step in (dataset.finish_dataset, dataset.check_dictionary):
        with pytest.raises(DatasetError, match=f"run.json of the data set in .* {said}"):
            step(out)
    assert files_of(out) == before and "README.md" in before


def test_the_package_is_named_as_far_as_its_version_is_known() -> None:
    named = "the Python package `vivarium_eye_vessels`"
    said = dataset._made_with

    assert (
        said({"version": "1.2.3", "as_installed": True})
        == f"Made with {named}, version `1.2.3`."
    )
    in_place = said({"version": "1.2.3", "as_installed": False})
    assert "Its installation records version `1.2.3`, but" in in_place
    assert "may be newer than that version" in in_place
    without = said({"version": provenance.NO_VERSION, "as_installed": False})
    assert "run from its source without an installation and so names no version" in without


def test_the_rows_of_another_run_are_refused(two_eyes: Path, tmp_path: Path) -> None:
    """A data set holds the scans of one run: a row with the digest of another run, a
    row that is not the row of the scan that its file is named after, and a row of a
    scan that the run does not make stop the closing step."""
    out = a_copy(two_eyes, tmp_path)
    path = out / "scans" / f"{scan_ids([0], 2)[1]}.json"
    row = read_json(path)

    path.write_text(json.dumps({**row, "run": "0" * 64}), encoding="utf-8")
    with pytest.raises(DatasetError, match="is the row of a scan of another run"):
        dataset.finish_dataset(out)
    assert not (out / "README.md").exists()
    path.write_text(json.dumps({**row, "id": "e00000_ffovea_p0_s007"}), encoding="utf-8")
    with pytest.raises(
        DatasetError, match="is not the row of the scan e00000_ffovea_p0_s001"
    ):
        dataset.finish_dataset(out)
    path.write_text(json.dumps(row), encoding="utf-8")
    other = path.with_name("e00000_ffovea_p0_s007.json")
    other.write_text(json.dumps({**row, "id": other.stem}), encoding="utf-8")
    with pytest.raises(
        DatasetError, match="is the row of no scan that a run with the settings"
    ):
        dataset.finish_dataset(out)
    other.unlink()
    path.write_text("{", encoding="utf-8")
    with pytest.raises(DatasetError, match="e00000_ffovea_p0_s001.json .* cannot be read"):
        dataset.finish_dataset(out)
    # with its row as it was, the data set is closed again as it was
    path.write_bytes((two_eyes / "scans" / path.name).read_bytes())
    dataset.finish_dataset(out)
    assert files_of(out) == files_of(two_eyes)


# ----------------------------------------------------------------------------
# the command
# ----------------------------------------------------------------------------
def test_the_command_says_what_is_wrong_with_its_arguments(
    two_eyes: Path, networks: Path, tmp_path: Path
) -> None:
    """What is wrong with the arguments of a command is a usage error, exit code 2,
    with a sentence that names it, and nothing is written; a data set that cannot be
    closed is an error of the run, exit code 1. The eyes are named as eyes, in the
    words of this command."""
    runner = CliRunner()
    asked = ["--eyes", "3", "--presets", "angiovue_3mm", "--fields", "fovea"]
    out = str(tmp_path / "out")
    no_yaml = tmp_path / "params.yaml"
    no_yaml.write_text("presets: [", encoding="utf-8")
    without_a_scan = tmp_path / "begun"
    begun(without_a_scan, [3], networks)
    of_eyes = "The eyes of a data set are whole numbers from 0 up, each named once"

    for arguments, code, said in (
        ([out, "--presets", "angiovue_3mm"], 2, "A run needs --eyes."),
        (
            [out, "--finish", "--eyes", "3", "--no-mirror"],
            2,
            "got --eyes, --no-mirror as well",
        ),
        ([out, "--finish", "--params", str(no_yaml)], 2, "got --params as well"),
        ([out, *asked, "--networks", str(tmp_path / "nowhere")], 2, "nowhere"),
        (
            [out, *asked, "--networks", str(networks), "--params", str(no_yaml)],
            2,
            "cannot be read",
        ),
        (
            [out, *asked, "--networks", str(networks), "--scans-per-scene", "0"],
            2,
            "scans_per_scene",
        ),
        ([out, *asked, "--networks", str(networks), "--seed", "x"], 2, "--seed"),
        (
            [out, "--eyes", "9", *asked[2:], "--networks", str(networks)],
            2,
            "no network of eye 9",
        ),
        (
            [out, "--eyes", "3-", *asked[2:], "--networks", str(networks)],
            2,
            f"{of_eyes}: a list of them, or text with ranges such as 0-99,205. An eye is "
            "a whole number written in digits, and a range of eyes is two of them with "
            "a hyphen between, like 0-99; got '3-' in '3-'.",
        ),
        (
            [out, "--eyes", "", *asked[2:], "--networks", str(networks)],
            2,
            f"{of_eyes}: a list of them, or text with ranges such as 0-99,205. A data "
            "set needs one eye or more; got ''.",
        ),
        (
            [out, "--eyes", "7-5", *asked[2:], "--networks", str(networks)],
            2,
            "A range of eyes runs from its smaller to its larger end; got '7-5'",
        ),
        ([str(tmp_path / "none"), "--finish"], 1, "holds no data set: it has no run.json"),
        ([str(without_a_scan), "--finish"], 1, "has no finished scan"),
        ([str(two_eyes), *asked, "--networks", str(networks)], 2, "they differ in"),
    ):
        result = runner.invoke(dataset.main, arguments)
        assert result.exit_code == code, (arguments, result.output)
        assert said in sentences(result.output), (arguments, result.output)
        if "--eyes" in arguments and "--seed" not in arguments:
            assert "seed" not in result.output, result.output
    # a command that is refused leaves nothing, and the closing step makes no directory
    assert not (tmp_path / "out").exists() and not (tmp_path / "none").exists()
    assert sorted(path.name for path in without_a_scan.iterdir()) == ["run.json"]


def saved_as_before_the_format(directory: Path, name: str, tables: Tables) -> None:
    """Write a network of the helpers to a directory as a network of before the
    exchange format had a version: its nodes, its pieces without their roles and their
    strands, and a description without a version."""
    nodes, segments, meta = tables
    old = segments.drop(columns=["role", "strand", "tree_segment", "pathway"])
    nodes.to_parquet(directory / f"{name}_nodes.parquet")
    old.to_parquet(directory / f"{name}_segments.parquet")
    described = {entry: meta[entry] for entry in ("seed", "field", "anat", "traits")}
    (directory / f"{name}.json").write_text(json.dumps(described), encoding="utf-8")


def same_data_set(by_command: Path, by_function: Path) -> None:
    """Two directories hold the data set of one run: the same ``run.json``, settings
    and digest, and the same files, byte for byte but for the seconds of the scans."""
    assert read_json(by_command / "run.json") == read_json(by_function / "run.json")
    one, other = files_of(by_command), files_of(by_function)
    assert sorted(one) == sorted(other)
    differing = sorted(place for place in one if one[place] != other[place])
    assert all(place.startswith("times/") for place in differing), differing


def test_the_command_hands_every_option_on_to_the_run(networks: Path, tmp_path: Path) -> None:
    """Every option of the command is an argument of ``write_dataset``, and the command
    with an option gives the data set of the function with that argument: the same
    settings under the same digest, and the same files. Two runs between them have
    every option away from its default, with the two pairs of switches that lie side
    by side each split between the runs, so that neither can be taken for its
    neighbour. The command prints a line for every scene, and the note on the presets
    that carry a notice."""
    runner = CliRunner()
    of_randomiser = {"motion_shape": 2.0, "tails_sd": 0.2}
    params = {**SMALL, "randomise": of_randomiser}
    file = a_params_file(tmp_path, params)

    one = [str(tmp_path / "one"), "--eyes", "1-3", "--presets", "angiovue_3mm"]
    one += ["--fields", "fovea", "--networks", str(networks), "--params", str(file)]
    one += ["--amount", "0.5", "--population", "clinic", "--seed", "5", "--eye-digits", "7"]
    one += ["--slabs", "superficial,deep", "--fine-labels"]
    one += ["--no-harness", "--no-fixation"]
    result = runner.invoke(dataset.main, one)
    assert result.exit_code == 0, result.output
    dataset.write_dataset(
        tmp_path / "one_by_function",
        "1-3",
        ["angiovue_3mm"],
        ["fovea"],
        amount=0.5,
        population="clinic",
        seed=5,
        slabs=["superficial", "deep"],
        networks=networks,
        fine_labels=True,
        harness=False,
        fixation=False,
        eye_digits=7,
        params=params,
    )
    out = tmp_path / "one"
    same_data_set(out, tmp_path / "one_by_function")
    # what the options did, each by what it leaves in the data set
    settings = read_json(out / "run.json")["settings"]
    assert (settings["amount"], settings["population"], settings["seed"]) == (
        0.5,
        "clinic",
        "5",
    )
    assert settings["eye_digits"] == 7 and settings["fixation"] is False
    assert settings["mirror"] is True and settings["scans_per_scene"] == 1
    assert settings["networks"] == {"given": True, "legacy": False, "flow": False}
    assert settings["truth"] == {"written": True}
    assert (settings["labels"]["fine"], settings["labels"]["png"]) == (True, False)
    assert settings["labels"]["harness"] is False
    assert settings["presets"]["angiovue_3mm"]["slabs"] == ["superficial", "deep"]
    folders = sorted(path.name for path in out.iterdir() if path.is_dir())
    assert folders == sorted(
        ["images", "labels", "labels_fine", "raw", "scans", "times", "shown", *OF_A_SCENE]
    )
    assert sorted(path.name for path in (out / "images").iterdir()) == ["deep", "superficial"]
    scans = pd.read_parquet(out / "scans.parquet")
    assert list(scans["id"]) == [f"e{eye:07d}_ffovea_p0_s000" for eye in (1, 2, 3)]
    assert not scans[["fixation_x_mm", "fixation_y_mm"]].to_numpy().any()
    drawn = randomise.draw(
        SMALL_DEVICE, int(scans["seed"][0]), 0.5, "clinic", params=of_randomiser
    )
    as_asked = [scans[setting][0] for setting in ("motion", "tails", "defocus_um")]
    assert as_asked == [drawn.motion, drawn.tails, drawn.defocus_um]
    by_default = randomise.draw(SMALL_DEVICE, int(scans["seed"][0]))
    assert as_asked != [by_default.motion, by_default.tails, by_default.defocus_um]
    # a line for every scene as it is done, and one for the whole run
    for eye in (1, 2, 3):
        assert re.search(
            rf"^e{eye:07d}_ffovea_p0: 1 scan of angiovue_3mm \(\d+ s\)$", result.output, re.M
        ), result.output
    assert f"Wrote 3 scans of 3 eyes to {out}" in result.output
    assert (
        "Note: the preset angiovue_3mm carries a notice of its own, which goes with the "
        "pictures and labels that it renders (presets.NOTICE). The README of the data set "
        "holds it." in sentences(result.output)
    )
    # the README counts the eyes that are written as left eyes: an odd number of eyes
    # has no more left eyes than others, or fewer
    readme = sentences((out / "README.md").read_text(encoding="utf-8"))
    eyes = pd.read_parquet(out / "eyes.parquet")
    left = int(eyes["mirrored"].sum())
    assert len(eyes) == 3 and left == sum(dataset._is_left(5, eye) for eye in (1, 2, 3))
    are = "is written as a left eye" if left == 1 else "are written as left eyes"
    assert f"Half of all real pictures are of left eyes: {left} of the 3 eyes {are}" in readme
    # and names the numbers of the randomiser that the params of the run replaced
    assert (
        "The settings of every scan were drawn by the randomiser, and the params of the run "
        "replaced `motion_shape` and `tails_sd` of its numbers: for these values there is "
        "no evidence. `randomise` in `dataset.json` has the numbers of the randomiser with "
        "these in their place. How far the scans of a preset are drawn apart in brightness is "
        "a number of the preset (`display_gain_sd` under `presets.<name>.fields`), and which "
        "gain none of them is below one of the randomiser (`display_gain_least`)." in readme
    )

    # the other run: networks of before the format, with their flow, labels as
    # pictures, no eye as a left eye; its preset carries no notice
    given = tmp_path / "before_the_format"
    given.mkdir()
    saved_as_before_the_format(given, "e00002_ffovea", little_eye())
    small = {"presets": {"plex_3mm": dict(PATTERN)}}
    other = [str(tmp_path / "other"), "--eyes", "2", "--presets", "plex_3mm"]
    other += ["--fields", "fovea", "--networks", str(given), "--legacy-networks", "--flow"]
    other += ["--png-labels", "--no-mirror", "--scans-per-scene", "2", "--amount", "0"]
    other += ["--params", str(a_params_file(tmp_path, small)), "--no-finish"]
    result = runner.invoke(dataset.main, other)
    assert result.exit_code == 0, result.output
    assert "Note:" not in result.output and "not closed" in result.output
    dataset.write_dataset(
        tmp_path / "other_by_function",
        [2],
        ["plex_3mm"],
        ["fovea"],
        scans_per_scene=2,
        amount=0.0,
        networks=given,
        legacy_networks=True,
        flow=True,
        png_labels=True,
        mirror=False,
        params=small,
        finish=False,
    )
    out = tmp_path / "other"
    same_data_set(out, tmp_path / "other_by_function")
    assert not (out / "README.md").exists() and not (out / "scans.parquet").exists()
    settings = read_json(out / "run.json")["settings"]
    assert settings["networks"] == {"given": True, "legacy": True, "flow": True}
    assert settings["truth"] == {"written": False}
    assert (settings["labels"]["fine"], settings["labels"]["png"]) == (False, True)
    assert (settings["mirror"], settings["fixation"]) == (False, True)
    folders = sorted(path.name for path in out.iterdir() if path.is_dir())
    assert folders == ["images", "labels", "labels_png", "raw", "scans", "times"]
    rows = [read_json(path) for path in sorted((out / "scans").glob("*.json"))]
    assert [row["id"] for row in rows] == scan_ids([2], 2, number=4)
    # eye 2 is a left eye of this seed, and is written as it is
    assert dataset._is_left(0, 2) and not any(row["mirrored"] for row in rows)
    assert any(row["fixation_x_mm"] != 0.0 for row in rows)
    closed = runner.invoke(dataset.main, [str(out), "--finish"])
    assert closed.exit_code == 0, closed.output
    readme = sentences((out / "README.md").read_text(encoding="utf-8"))
    assert "No eye is written as a left eye: no picture and no label is flipped." in readme
    assert "replaced `motion_shape`" not in readme and "of its numbers" not in readme
    # no policy, so no label of a whole vessel; a display that subtracts all the same
    assert "as a whole" not in readme and "to mask such places" not in readme
    assert "The display of `plex_3mm` takes something away from a picture" in readme


def test_the_help_of_the_command_names_the_presets_and_marks_those_under_the_notice(
    networks: Path, tmp_path: Path
) -> None:
    """Where a user chooses presets, the command says which of them carry a notice of
    their own: its help names every preset and marks those with a star, and a run that
    renders with some of them prints one line that names them and says where the
    notice stands. The line holds no word of the notice. The module can be run as a
    script as well, which is the same command."""
    result = CliRunner().invoke(dataset.main, ["--help"])
    assert result.exit_code == 0
    said = sentences(result.output)
    marked = [f"{name}*" if name in presets.NONCOMMERCIAL else name for name in PRESETS]
    assert f"Presets, separated by commas: {', '.join(marked)}." in said
    assert marked.count("angiovue_3mm*") == 1 and sum("*" in name for name in marked) == 3
    assert "A preset with a star carries a notice of its own" in said
    assert "the README of the data set holds the notice" in said
    for option in ("--eyes", "--fields", "--networks", "--finish", "--eye-digits"):
        assert option in said, option
    # what a run without networks does, and how a vessel is rendered without a solved
    # flow: the help says both, and nothing of a generator that the package lacks
    assert (
        "Without it the eyes are grown: the eye of a number is the eye of that seed, and "
        "the network of every scene is made by the capillary model of the package, with side "
        "trees and without a solved flow (--params says how to have them without)." in said
    )
    assert (
        "The networks that are given carry a solved flow. Without it every vessel is "
        "rendered as if its blood were fast, but for a piece to which a network gives a "
        "speed all the same. An eye that is grown is scanned without one: with this "
        "option a run needs --networks." in said
    )
    assert "generator" not in said
    # what the notice says, it says: the command names it and repeats none of it
    of_terms = r"commercial|licen[cs]e|\bBSD\b|research"
    assert re.search(of_terms, presets.NOTICE) and not re.search(of_terms, said)

    def after_the_usage(text: str) -> str:
        return sentences(text).split("[OPTIONS] OUTPUT_DIRECTORY", 1)[1]

    as_script = subprocess.run(
        [sys.executable, "-m", "vivarium_eye_vessels.octa.dataset", "--help"],
        capture_output=True,
        text=True,
        env=os.environ,
        timeout=300,
    )
    assert as_script.returncode == 0, as_script.stderr
    assert "Usage: python -m vivarium_eye_vessels.octa.dataset [OPTIONS]" in as_script.stdout
    assert after_the_usage(as_script.stdout) == after_the_usage(result.output)
    assert len(after_the_usage(result.output)) > 2000

    # several presets under the notice, and one without
    small = {
        "presets": {name: dict(PATTERN) for name in ("triton_3mm", "triton_6mm", "plex_3mm")}
    }
    asked = [str(tmp_path / "out"), "--eyes", "3", "--fields", "fovea", "--amount", "0"]
    asked += ["--presets", "plex_3mm,triton_6mm,triton_3mm", "--networks", str(networks)]
    asked += ["--params", str(a_params_file(tmp_path, small)), "--slabs", "superficial"]
    result = CliRunner().invoke(dataset.main, asked)
    assert result.exit_code == 0, result.output
    assert (
        "Note: the presets triton_3mm and triton_6mm carry a notice of their own, which "
        "goes with the pictures and labels that they render (presets.NOTICE). The README "
        "of the data set holds it." in sentences(result.output)
    )
    assert result.output.index("Note:") < result.output.index("e00003_ffovea_p2: 1 scan of")
    assert not re.search(of_terms, result.output)


def test_the_white_of_a_row_is_the_white_of_its_shot(
    every_preset: Path, networks: Path
) -> None:
    """A device that sets its white for every picture has another white in every scan,
    and it is not the unit of the picture: the row of a scan holds the white with which
    its pictures were shown, as the record of its shot has it."""
    rows = pd.read_parquet(every_preset / "scans.parquet").set_index("preset")
    small = {name: preset(name, **PATTERN) for name in PRESETS}
    for name in ("triton_3mm", "plex_6mm"):
        row = rows.loc[name]
        made, _ = dataset.scene_of(3, "fovea", small[name], networks=networks)
        drawn = randomise.draw(small[name], int(row["seed"]), 0.0)
        record = acquire.acquire(made, int(row["seed"]), drawn).record
        assert (
            row["white"] == record["white"] and row["plateau_gain"] == record["plateau_gain"]
        )
        assert row["beam_um"] == record["beam_um"]
    # of every picture on a Triton, and that of the display on the others
    of_its_own = small["triton_3mm"].display
    assert (
        of_its_own.white_percentile == UNDER_NOTICE["triton_3mm"]["display.white_percentile"]
    )
    assert of_its_own.white_percentile is not None
    assert rows.loc["triton_3mm"]["white"] not in (
        of_its_own.white,
        rows.loc["triton_3mm"]["plateau_gain"],
    )
    assert rows.loc["plex_6mm"]["white"] == small["plex_6mm"].display.white
    assert rows.loc["plex_6mm"]["white"] != rows.loc["plex_6mm"]["plateau_gain"]


def test_a_row_says_how_much_of_what_a_scan_can_show_is_black_in_its_picture(
    two_eyes: Path, harness_set: Path, every_preset: Path, in_depth: Path
) -> None:
    """``visible_<slab>`` is of a picture before its display, and the row of a scan has for
    every slab the share of its pixels that are black in the exported picture. Held
    against the files of four data sets, with a second statement of what black is: the
    grey that the display of the preset gives to a place without any signal, or less. That
    is 0 where the black of a scan lies at 0 V or above it. In a drawn scan whose black
    lies below, no place need have the grey 0, and such a place has the few grey levels
    that lie between. A slab in which the label marks nothing has no share: the row says
    null and the table has no number. The README of a data set gives the median over the
    scans, by preset and slab, and says why a vessel is black."""
    greys, empty, shares = set(), 0, {}
    for out in (two_eyes, harness_set, every_preset, in_depth):
        of_run = read_json(out / "run.json")["settings"]["presets"]
        scans = pd.read_parquet(out / "scans.parquet")
        for _, scan in scans.iterrows():
            in_file = arrays_of(out / "labels" / f"{scan['id']}.npz")
            display = of_run[scan["preset"]]["fields"]["display"]
            black = display["black"] + scan["black_shift"]
            shown = max(0.0, -black / (scan["white"] - black)) ** display["gamma"]
            shown *= (1.0 + display["shoulder"]) / (1.0 + display["shoulder"] * shown)
            if display["levels"] < 256:
                shown = round(shown * (display["levels"] - 1)) / (display["levels"] - 1)
            grey = round(255.0 * shown)
            greys.add((scan["black_shift"] < 0, grey > 0))
            row = read_json(out / "scans" / f"{scan['id']}.json")
            for slab in of_run[scan["preset"]]["slabs"]:
                picture = picture_of(out / "images" / slab / f"{scan['id']}.png")
                marked = in_file[f"visible_{slab}"] > 0
                said = row[f"visible_black_{slab}"]
                if marked.any():
                    share = np.count_nonzero(picture[marked] <= grey) / marked.sum()
                    assert said == share == scan[f"visible_black_{slab}"]
                    shares.setdefault((out, scan["preset"], slab), []).append(share)
                else:
                    assert said is None and math.isnan(scan[f"visible_black_{slab}"])
                    empty += 1
    # what is no slab of a preset has no number either
    of_retina = pd.read_parquet(every_preset / "scans.parquet").set_index("preset")
    assert of_retina["visible_black_retina"].isna().sum() == 4
    assert math.isnan(of_retina.loc["angiovue_3mm"]["visible_black_retina"])
    # scans whose black lies above 0 and below it, a little and far enough to be seen
    assert greys >= {(False, False), (True, True)} and empty > 0
    # the two presets whose displays take most away have some of it on the few wide vessels
    # of the tree, where no other has any
    for (out, name, slab), of_scans in shares.items():
        if out == every_preset:
            assert (max(of_scans) == 0.0) == (name not in FOR_SIDE_TREES), (name, slab)

    for out, reasons in (
        (
            two_eyes,
            "where the speckle leaves little of it.",
        ),
        (
            every_preset,
            "in a stretch without a red cell (`gaps` of `plex_3mm_matched` and "
            "`plex_3mm_export`), where the speckle leaves little of it and where the display "
            "takes away as much as it shows there.",
        ),
        (
            in_depth,
            "where the speckle leaves little of it and where the display takes away as much "
            "as it shows there.",
        ),
    ):
        of_presets = []
        for name, of_device in read_json(out / "run.json")["settings"]["presets"].items():
            of_slabs = [
                f"{float(np.median(shares[out, name, slab])):.3f} in `{slab}`"
                for slab in of_device["slabs"]
                if (out, name, slab) in shares
            ]
            listed = f"{', '.join(of_slabs[:-1])} and {of_slabs[-1]}"
            of_presets.append(f"`{name}` {listed}")
        of_labels = sentences(
            section((out / "README.md").read_text(encoding="utf-8"), "The labels")
        )
        assert (
            "`visible_<slab>` is what a scan is expected to show before the display of its "
            "device: it runs through a dark stretch of a vessel as somebody who traces the "
            "vessel does, and some of its pixels are black in the exported picture, with the "
            "grey 0 or, in a scan whose black, that of the display with its `black_shift`, "
            "lies below 0 V, with that of a place without any signal. The row of a scan has "
            "their share (`visible_black_<slab>`); the median over the scans of this data "
            "set in which "
            f"the label marks a pixel is: {'; '.join(of_presets)}. A vessel is black "
            f"{reasons}" in of_labels
        )
    # the two sentences that a recipient reads beside a file: of the column and of the label
    of_column = {column.name: column for column in dataset.TABLES["scans.parquet"][1]}
    column = of_column["visible_black_<slab>"]
    assert (column.kind, column.unit) == ("number", "share")
    assert "the label is of the picture before its display" in column.meaning
    assert column.meaning.endswith("Empty where the label marks no pixel.")
    told = labels.LABELS["visible_<slab>"]["definition"]
    assert "visible_black_<slab>" in told and "before its display" in told


def test_what_is_black_in_a_picture_goes_by_the_shoulder_of_its_display() -> None:
    """A scan whose black lies below 0 V shows a place without any signal a little brighter
    than black, and by a display with a shoulder brighter still: with that grey, or less, a
    pixel of a vessel is black. Held on a display that takes backgrounds away, which leave
    nothing of some places that the label marks, against the grey worked out by hand. By the
    curve without its shoulder such a place would be darker than every pixel of the picture,
    and no pixel would be black."""
    device = preset("plex_3mm", **PATTERN)
    shoulder, below_v = 4.0, 0.03
    display = dataclasses.replace(device.display, shoulder=shoulder)
    device = dataclasses.replace(device, display=display)
    assert (display.black, display.gamma, display.levels) == (0.0, 1.0, 256)
    made = scene.build_scene(*little_eye(), FLAT, device)
    scan = randomise.Acquisition(motion=0.0, black_shift=-below_v)
    shot = acquire.acquire(made, 5, scan, ["superficial"])
    of_labels = labels.labels(made, shot, ["superficial"], policies=False)

    # the way of such a place from the black to the white, and its grey with it
    way = below_v / (display.white + below_v)
    straight, bent = (
        round(255.0 * way * (1.0 + bend) / (1.0 + bend * way)) for bend in (0.0, shoulder)
    )
    assert 0 < straight < bent == shot.images["superficial"].min()
    of_vessels = shot.images["superficial"][of_labels["visible_superficial"]]
    black = np.count_nonzero(of_vessels == bent)
    assert not (of_vessels <= straight).any() and 0 < black < len(of_vessels)
    assert dataset._black_where_visible(device, shot, of_labels) == {
        "superficial": black / len(of_vessels)
    }


def test_a_readme_names_every_display_that_takes_something_away_from_a_picture(
    two_eyes: Path,
) -> None:
    """The labels follow nothing that a display takes away, and a README says of which presets
    that holds: of one that takes a share of the offsets of its rows, of a local background or
    of a wide one, and of one that takes from a slab without its projections a background of
    its own in the place of either. Held for each of the five by itself, on a preset with none
    of them. What a slab without its projections would lose counts for nothing where the
    device removes none."""
    closed = dataset._closed(two_eyes)
    (name,) = closed.settings["presets"]

    def said_of(changes: dict[str, Any]) -> str:
        device, _ = dataset._device(name, {**PATTERN, **changes})
        fields = json.loads(json.dumps(dataclasses.asdict(device)))
        of_device = {**closed.settings["presets"][name], "fields": fields}
        settings = {**closed.settings, "presets": {name: of_device}}
        of_it = dataclasses.replace(closed, settings=settings)
        return sentences("\n".join(dataset._of_the_labels(of_it)))

    said = (
        f"The display of `{name}` takes something away from a picture before it shows it: "
        "the offsets of its rows, a local background, a wide one, or several of the three "
        "(`display.row_offset_removal`, `display.local_background` and "
        "`display.background_wide` of the preset in `dataset.json`; a slab without its "
        "projections may lose `removal_background` in the place of the local one and "
        "`removal_wide` in the place of the wide one). The labels do not follow these "
        "subtractions. In the pictures of this preset `visible_<slab>` is therefore wider "
        "than what stands above the noise of the exported picture."
    )
    of_the_display: list[dict[str, Any]] = [
        {"row_offset_removal": 0.4},
        {"local_background": [0.3, 45]},
        {"background_wide": [0.2, 90]},
    ]
    of_a_removal = {"removal_background": [0.5, 15], "removal_wide": [0.25, 70]}
    no_removal = {"slabs": {"deep": {"removal": False}}}
    assert "takes something away" not in said_of({})
    for taken in of_the_display:
        assert said in said_of({"display": taken}), taken
        assert said in said_of({"display": taken, **no_removal}), taken
    for field, value in of_a_removal.items():
        assert said in said_of({field: value}), field
        assert "takes something away" not in said_of({field: value, **no_removal}), field


def test_what_names_no_directory_and_no_preset_is_refused_in_one_sentence(
    networks: Path, tmp_path: Path
) -> None:
    """A number in the place of a directory is refused by the closing step and by the
    check of the dictionary as a run refuses it, and a record in the place of the name
    of a preset is named by its kind, not written out with its eighty numbers."""
    for call in (dataset.finish_dataset, dataset.check_dictionary):
        with pytest.raises(
            ValueError, match="out takes the directory of the data set; got 5"
        ):
            call(5)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="out takes the directory of the data set; got 5"):
        dataset.write_dataset(5, [3], networks=networks, **ASKED)  # type: ignore[arg-type]
    for given in ([PRESETS["plex_3mm"]], PRESETS["plex_3mm"], [3]):
        with pytest.raises(ValueError) as refused:
            written(tmp_path / "out", [3], networks, presets=given)
        said = str(refused.value)
        assert said.startswith("A preset is named by a text; got a value of the type ")
        assert type(given[0] if isinstance(given, list) else given).__name__ in said
        assert said.endswith(f"The presets are: {list(PRESETS)}.") and len(said) < 220
    assert not (tmp_path / "out").exists()


def test_a_run_that_takes_more_memory_than_it_may_says_so_in_one_sentence(
    networks: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A scene, a scan or its labels that need more memory than the process may take
    end the run as an error of the run, with a sentence that names the scene, the
    preset and its pattern, and without a traceback of numpy: by the function and by
    the command. What was written stays."""

    def no_memory(*asked: Any, **named: Any) -> Any:
        raise MemoryError("Unable to allocate 1.25 GiB for an array")

    monkeypatch.setattr(labels, "labels", no_memory)
    said = (
        "Eye 3, field 'fovea', preset 'angiovue_3mm': the scene, its truth in depth, a "
        "scan of it or its labels need more memory than this process may take. The "
        "pattern of the preset has 100 A-scans a side over 1 mm, and its pictures have "
        "100 pixels a side; a scene, a volume and a picture take memory with the square "
        "of those, and with the vessels of the network. What was written before stays."
    )
    out = tmp_path / "out"

    with pytest.raises(DatasetError, match=re.escape(said)):
        written(out, [3], networks)

    # the files of the scene were written before its first scan, and stay
    assert sorted(path.name for path in out.iterdir()) == sorted(["run.json", *OF_A_SCENE])
    asked = ["--eyes", "3", "--presets", "angiovue_3mm", "--fields", "fovea"]
    asked += ["--networks", str(networks), "--params", str(a_params_file(tmp_path, SMALL))]
    result = CliRunner().invoke(dataset.main, [str(out), *asked])
    assert result.exit_code == 1 and isinstance(result.exception, SystemExit)
    assert said in sentences(result.output)
    assert "Traceback" not in result.output and "Unable to allocate" not in result.output


def test_every_entry_of_evidence_that_names_a_real_set_cites_it() -> None:
    """A number that was fitted or measured on a real set stands with the citation of
    its set: every entry of the evidence of a preset, of the randomiser, of what a
    preset brings for the randomiser and of the policies that names one of the sets
    which the README of a data set knows holds the name with its citation in brackets
    behind it. The README lists under a set the numbers whose entries cite it, so an
    entry that named a set without its citation would be missing there."""
    entries = {
        f"{name}.{place}": entry
        for name, places in presets.EVIDENCE.items()
        for place, entry in places.items()
    }
    entries.update(
        {f"randomise.{place}": entry for place, entry in randomise.EVIDENCE.items()}
    )
    entries.update(
        {
            f"{name}.randomise.{place}": entry
            for name, places in presets.RANDOMISER_EVIDENCE.items()
            for place, entry in places.items()
        }
    )
    entries.update(
        {
            f"{name}.{place}": entry
            for name, places in labels.POLICY_EVIDENCE.items()
            for place, entry in places.items()
        }
    )
    assert len(entries) > 500
    # a set is found by the word of its name that is a name: its longest word with a
    # capital letter
    words = {
        name: max(re.findall(r"[A-Z][\w-]+", name), key=len) for name in dataset._REAL_SETS
    }
    assert len(set(words.values())) == len(dataset._REAL_SETS) == 8
    assert words["the Edmond controls"] == "Edmond" and words["ROSE-1"] == "ROSE-1"
    assert "Terheyden" in words.values()
    naming = dict.fromkeys(dataset._REAL_SETS, 0)
    without = []
    for place, entry in entries.items():
        for name, word in words.items():
            if word not in entry:
                continue
            naming[name] += 1
            if not re.search(re.escape(name) + r" \([^()]*doi:[^()]*\)", entry):
                without.append(f"{place} names {name}: {entry}")
    assert not without, "\n".join(without)
    assert all(count >= 2 for count in naming.values()), naming
    # the reading finds an entry that names a set without citing it
    planted = "D: 0. Between the pictures of AROMA the plateau varies by 0.05."
    assert "AROMA" in planted and not re.search(r"AROMA \([^()]*doi:", planted)


# Makes a scene of 6 mm of the dense network with the largest pattern that a data set
# takes, as a run makes it: the files of the scene first, by the function of the run
# that writes them (the network, the truth in depth with its measures, written as that
# of a left eye, and then the cells of the instrument), and of the scene three scans
# with what each could show and with their labels: the nominal scan, a scan in focus
# with three times the motion of the device, and a scan with every setting away from
# its nominal value. They are taken in the order of a run, which has the scene let go
# of what it keeps for the beam of the first two before the third lays its own
# (``dataset._in_order``), and by the steps of a run: of a scan the acquisition, then
# what it could show, then its labels, and a scene that is to keep nothing for beams
# lets go after each of the last two (``dataset._keeps_nothing``). The four depths of
# the dense network are its four beds, so that every bed is drawn by itself, and one
# capillary line of the deepest bed is sunk to the depth that it is given, through the
# middle of the field: the depth axis of the truth grows for it. Prints the volumes of
# the device, the pieces in the field, the labels of each scan, the voxels with lumen,
# the depth cells of the truth, the voxels that the last scan could show, the A-scans
# that the second and the third scan displaced in each volume, the megabytes that the
# first acquisition had the scene keep for its beam, whether the scene is to keep
# nothing (1 or 0), the seconds of the scans and the peak of the process in MB.
BOUND_SCRIPT = """
import json
import sys
import time
import types
from pathlib import Path
import numpy as np
sys.path.insert(0, sys.argv[1])
import octa_helpers
from vivarium_eye_vessels.octa import dataset, truth
from vivarium_eye_vessels.octa.acquire import acquire, beam_um
from vivarium_eye_vessels.octa.labels import labels
from vivarium_eye_vessels.octa.presets import preset
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.octa.scene import build_scene
from vivarium_eye_vessels.octa.surfaces import from_layer_grid

most, pixels = dataset._MOST_A_SCANS, dataset._MOST_PIXELS
device = preset(sys.argv[2], a_scans=most, b_scans=most, export_pixels=pixels)
dataset._number_of(device)
dataset._check_pitch(device)
nodes, segments, meta = octa_helpers.dense_network(device, float(sys.argv[3]))
capillary = (segments["kind"] == octa_helpers.CAPILLARY).to_numpy()
depth = nodes["depth"].to_numpy()[segments["a"].to_numpy()]
for bed, of_bed in enumerate(sorted(set(depth[capillary].tolist()))):
    segments.loc[capillary & (depth == of_bed), "bed"] = bed
octa_helpers.capillaries_by_their_beds(segments)
line = np.cumsum(np.diff(segments["a"].to_numpy(), prepend=-2) != 1)
segments["strand"] = np.where(capillary, line, -1)
sunk = segments[capillary & (line == int(sys.argv[5]))]
nodes.loc[np.unique(sunk[["a", "b"]].to_numpy()), "depth"] = float(sys.argv[6])
nodes, segments, meta, grid = octa_helpers.as_format((nodes, segments, meta))
surfaces = from_layer_grid(grid)
made = build_scene(nodes, segments, meta, surfaces, device)
out = Path(sys.argv[4])
given = dataset._Network(nodes, segments, meta, surfaces, grid, "dense")
of_run = dataset._Made(made, given, made.grid.centre_mm, (0.0, 0.0), False, {})
a_run = types.SimpleNamespace(digits=5, digest="of no run")
field = dataset._field("fovea")
axis = dataset._write_scene(out, a_run, of_run, 0, field, device, True)
row = json.loads(next((out / "scenes").glob("*.json")).read_text(encoding="utf-8"))
busy = Acquisition(
    signal=-0.15, display_gain=1.1, black_shift=0.01, speckle=1.1, background=1.2,
    defocus_um=12.0, tilt=0.2, tilt_angle=0.7, vignette=0.15, floaters=3, blinks=1,
    motion=3.0, tails=1.1, processing=1.0,
)
counts, displaced, kept_mb = [], [], None
scans = {0: (1, Acquisition()), 1: (3, Acquisition(motion=3.0)), 2: (2, busy)}
beams = {number: beam_um(device, scan) for number, (_, scan) in scans.items()}
began = time.perf_counter()
for number in dataset._in_order(made, beams):
    seed, scan = scans[number]
    shot = acquire(made, seed, scan)
    if kept_mb is None:
        kept_mb = made.cached_nbytes / 2**20
    nothing_kept = dataset._keeps_nothing(made)
    could = truth.shown(made, shot, *axis)
    truth.shown_beyond(made, shot, *axis)
    if nothing_kept:
        made.forget_beams()
    counts.append(len(labels(made, shot)))
    if nothing_kept:
        made.forget_beams()
    shown = int(could["shown"].sum())
    moved = [volume["shift_px"].any(axis=-1) for volume in shot.record["volumes"]]
    displaced += [int(of_volume.sum()) for of_volume in moved] if number else []
    del shot, could
seconds = time.perf_counter() - began
peak = float("nan")
try:
    with open("/proc/self/status") as status:
        marks = [line.split()[1] for line in status if line.startswith("VmHWM:")]
    peak = float(marks[0]) / 1024.0
except (OSError, IndexError):
    pass
in_field = made.counts["segments_in_field"]
print(device.volumes, device.a_scans, device.export_pixels, in_field, *counts,
      row["voxels_lumen"], row["cells"], shown, *displaced, kept_mb, int(nothing_kept),
      seconds, peak)
"""


# The capillary line of the dense network of 6 mm, of those of its deepest bed, that
# passes nearest the centre of the field: the number of its strand.
LINE_THROUGH_THE_FIELD = 689


def test_the_largest_pattern_of_a_data_set_stays_within_the_memory_of_the_machine(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    """At the bounds on the pattern of a preset of a data set a stand-in stays under
    2 GB. That is held where it costs much: a field of 6 mm of a dense network of
    430,000 pieces, a device with two volumes, the most A-scans and the most pixels
    that a data set takes, and the longest depth axis that a volume may have: one
    capillary line through the middle of the field lies at 615 um, so that the truth,
    the cells and what a scan could show have 128 depth cells in the place of 64. Of
    the scene the run writes its network, its truth in depth, on eight by eight sample
    lines an A-scan and with every kind and bed drawn by itself, and the cells of the
    instrument, each let go before the next is made; and then three scans, each with
    what it could show and then with all its labels, in the order of a run. The second
    is in focus and has A-scans displaced in both volumes: it reads the cells of each
    volume through a copy, beside what the scene keeps for the beam of the preset. The
    third has every setting away from its nominal value, so that its beam is laid
    again, after the scene has let go of what it kept for the beam of the first two,
    as a run has it do. What a scene keeps for beams from one step of a scan to the
    next goes by its size (``dataset._keeps_nothing``): the test takes the steps of a
    run by the answer for this scene, holds the answer against the size and prints
    it. The vessels of this scene lie on a few depths, so that the cells of an
    acquisition take a quarter of what they take on the nerve head of a grown eye; a
    grown scene at these bounds, which keeps nothing, is held by the test below. That
    is also the cost of a truth of 6 mm on the longest depth axis, which no other test
    holds."""
    # the lumen of the sunk line ends in the last cell of an axis of the most cells
    deepest_um = 5.0 * (truth.FIRST_CELL + truth.MOST_CELLS) - 5.0
    ran = subprocess.run(
        [
            sys.executable,
            "-c",
            BOUND_SCRIPT,
            str(Path(__file__).parent),
            "angiovue_6mm_hd",
            "0.086",
            str(tmp_path / "out"),
            str(LINE_THROUGH_THE_FIELD),
            repr(deepest_um / 1000.0),
        ],
        check=True,
        capture_output=True,
        text=True,
        env=os.environ,
    )

    volumes, a_scans, pixels, in_field, *of_scans, kept_mb, nothing_kept, seconds, peak_mb = (
        float(number) for number in ran.stdout.split()
    )
    labels_of_each, (lumen, cells, shown), displaced = (
        of_scans[:3],
        of_scans[3:6],
        of_scans[6:],
    )

    with capsys.disabled():
        print(
            f"\nangiovue_6mm_hd at the bound of a data set, {a_scans:.0f} A-scans a side and "
            f"pictures of {pixels:.0f} pixels, {in_field:,.0f} segments: a scene with its "
            f"truth in depth ({lumen:,.0f} voxels with lumen in {cells:.0f} depth cells) "
            f"and the cells of the instrument, three scans and their "
            f"{labels_of_each[0]:.0f} labels each in {seconds:.0f} s, the second in focus "
            f"with {displaced[0]:,.0f} and {displaced[1]:,.0f} A-scans displaced in its two "
            f"volumes, the third out of focus with {displaced[2]:,.0f} and "
            f"{displaced[3]:,.0f}; an acquisition has the scene keep {kept_mb:.0f} MB for "
            f"its beam, and the scene keeps {'nothing' if nothing_kept else 'them'} from "
            f"scan to scan; peak of the process {peak_mb:.0f} MB"
        )
    assert (volumes, a_scans, pixels) == (2, dataset._MOST_A_SCANS, dataset._MOST_PIXELS)
    assert in_field > 340_000 and labels_of_each == [50, 50, 50]
    # the truth of the scene, its cells and its network were written, on the most
    # depth cells that a volume may have, and the last scan could show more voxels
    # than hold lumen: its beam is wider than a capillary
    assert deepest_um == 615.0 and cells == truth.MOST_CELLS == 2 * truth.CELLS
    assert lumen > 500_000 and shown > lumen
    # the second and the third scan moved in both volumes, and the scene keeps for
    # beams or does not by what the first acquisition had it keep
    assert len(displaced) == 4 and min(displaced) > 1000
    assert kept_mb > 100.0 and nothing_kept == (kept_mb > dataset._MOST_KEPT_MB)
    written_of_it = sorted(path.parent.name for path in (tmp_path / "out").rglob("*.*"))
    assert written_of_it == ["cells", *["networks"] * 4, "scenes", "truth"]
    if math.isnan(peak_mb):
        pytest.skip("This system does not keep the peak of the memory of a process.")
    assert peak_mb < 2048.0


# Writes the data set of one scene of an eye that the package grows, with the largest
# pattern that a data set takes, as the command writes it: the eye, the network of its
# field, the scene with its truth in depth and the cells of the instrument, one scan of
# the clinic population with its labels on the grid of the picture and on the fine
# grid, and the closing step. A rate of the randomiser is set so that the scan is out
# of focus; nothing else of it is set. Prints the pieces in the field, the depth cells
# of the truth, the defocus of the scan in um, the A-scans that it displaced in each
# volume, the labels on the fine grid, whether the eye is written as a left eye, the
# megabytes that the acquisition had the scene keep for its beam, whether the scene is
# to keep nothing (1 or 0), the seconds of the run and the peak of the process in MB.
GROWN_AT_THE_BOUND_SCRIPT = """
import json
import sys
import time
from pathlib import Path
import numpy as np
from vivarium_eye_vessels.octa import dataset

most, pixels = dataset._MOST_A_SCANS, dataset._MOST_PIXELS
out, eye, seed = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
params = {
    "presets": {sys.argv[4]: {"a_scans": most, "b_scans": most, "export_pixels": pixels}},
    "randomise": {"defocus_rate_clinic": [1.0, 1.0]},
}
asked, keeps_nothing = [], dataset._keeps_nothing

def recorded(scene):
    asked.append((scene.cached_nbytes / 2**20, keeps_nothing(scene)))
    return asked[-1][1]

dataset._keeps_nothing = recorded
began = time.perf_counter()
dataset.write_dataset(
    out, [eye], [sys.argv[4]], [sys.argv[5]], scans_per_scene=1, population="clinic",
    seed=seed, fine_labels=True, params=params,
)
seconds = time.perf_counter() - began
scan = json.loads(next((out / "scans").glob("*.json")).read_text(encoding="utf-8"))
scene = json.loads(next((out / "scenes").glob("*.json")).read_text(encoding="utf-8"))
with np.load(next((out / "shown").glob("*.npz"))) as could:
    displaced = [int(of_volume.any(axis=-1).sum()) for of_volume in could["shift_px"]]
with np.load(next((out / "labels_fine").glob("*.npz"))) as fine:
    on_fine_grid = len(fine.files)
(kept_mb, nothing_kept), = asked
peak = float("nan")
try:
    with open("/proc/self/status") as status:
        marks = [line.split()[1] for line in status if line.startswith("VmHWM:")]
    peak = float(marks[0]) / 1024.0
except (OSError, IndexError):
    pass
print(scan["segments_in_field"], scene["cells"], scan["defocus_um"], *displaced,
      on_fine_grid, int(scan["mirrored"]), kept_mb, int(nothing_kept), seconds, peak)
"""


def test_a_grown_scene_at_the_largest_pattern_stays_within_the_memory_of_the_machine(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    """At the bounds on the pattern of a preset of a data set the scene of a grown eye
    stays under 2 GB: the nerve head of eye 2003 in a field of 6 mm, with side trees as
    the command grows an eye, under a device with two volumes with the most A-scans and
    the most pixels that a data set takes.
    Its vessels hold lumen in four times as many depth cells as those of the stand-in
    above, and the truth needs more than the standard depth axis. The run is that of
    the command, the closing step with it: one scan of the clinic population, which is
    out of focus and has A-scans displaced in both volumes, so that its acquisition and
    what it could show each read the cells of a volume through a copy, with its labels
    on the grid of the picture and on the fine grid. The cells that an acquisition has
    this scene keep for its beam take more than the bound up to which a scene keeps, so
    it keeps nothing: it lets go once what the scan could show is read, and again once
    the labels are made. It is the bound of one eye and one field, which no measurement
    makes the scene that costs the most, and takes six to seven minutes beside other jobs
    of a machine with four cores."""
    if not Path("/proc/self/status").is_file():
        pytest.skip("This system does not keep the peak of the memory of a process.")
    ran = subprocess.run(
        [
            sys.executable,
            "-c",
            GROWN_AT_THE_BOUND_SCRIPT,
            str(tmp_path / "out"),
            "2003",
            "1",
            "angiovue_6mm_hd",
            "disc",
        ],
        check=True,
        capture_output=True,
        text=True,
        env=os.environ,
    )

    (
        in_field,
        cells,
        defocus_um,
        *displaced,
        fine,
        left,
        kept_mb,
        nothing_kept,
        seconds,
        peak_mb,
    ) = (float(number) for number in ran.stdout.split()[-11:])

    with capsys.disabled():
        print(
            f"\nangiovue_6mm_hd at the bound of a data set on the nerve head of eye 2003, "
            f"written as a {'left' if left else 'right'} eye: {in_field:,.0f} segments, a "
            f"truth on {cells:.0f} depth cells, one scan out of focus by {defocus_um:.1f} "
            f"um with {displaced[0]:,.0f} and {displaced[1]:,.0f} A-scans displaced in its "
            f"two volumes and {fine:.0f} labels on the fine grid; an acquisition has the "
            f"scene keep {kept_mb:.0f} MB for its beam, and the scene keeps "
            f"{'nothing' if nothing_kept else 'them'}; the whole command in {seconds:.0f} "
            f"s, peak of the process {peak_mb:.0f} MB"
        )
    assert in_field > 300_000 and truth.CELLS < cells <= truth.MOST_CELLS
    assert pd.read_parquet(tmp_path / "out" / "scans.parquet")["side_trees"].tolist() == [
        True
    ]
    assert defocus_um > 0 and len(displaced) == 2 and min(displaced) > 1000
    assert fine == 22 and (tmp_path / "out" / "README.md").is_file()
    assert nothing_kept == 1 and kept_mb > dataset._MOST_KEPT_MB
    if math.isnan(peak_mb):
        pytest.skip("This system does not keep the peak of the memory of a process.")
    assert peak_mb < 2048.0


def test_the_scans_in_focus_are_taken_first_and_the_order_changes_no_file(
    networks: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A scene keeps what was computed for the beam of its preset and for one other
    width, which at the largest pattern of a data set is a third of a gigabyte a beam
    for a scene that keeps. A run knows the scans that it is to take: those whose beam
    is that of the preset are taken first, by their numbers, and before each of the
    others, which lays its beam again, the scene lets go of what it keeps for beams. So
    a scan out of focus begins with nothing kept for another beam. No file depends on
    that: a run that takes the scans by their numbers and lets go of nothing writes the
    same bytes."""
    asked = {**PLEX_SMALL, "amount": 1.0, "population": "clinic", "scans_per_scene": 8}
    of_preset = preset("plex_3mm", **PATTERN).beam_fwhm_um
    taken: list[tuple[int, float, tuple[float, ...]]] = []
    write_scan = dataset._write_scan

    def recorded(
        out: Path,
        run: Any,
        made: Any,
        eye: int,
        field: Any,
        device: Any,
        scan: int,
        *more: Any,
    ) -> None:
        width = acquire.beam_um(device, dataset._drawn(run, eye, field, device, scan)[1])
        taken.append((scan, width, made.scene.cached_beams))
        write_scan(out, run, made, eye, field, device, scan, *more)

    monkeypatch.setattr(dataset, "_write_scan", recorded)

    in_order = written(tmp_path / "in_order", [1], networks, **asked)

    in_focus = sorted(scan for scan, width, _ in taken if width == of_preset)
    others = sorted(scan for scan, width, _ in taken if width != of_preset)
    assert [scan for scan, _, _ in taken] == in_focus + others
    assert sorted(in_focus + others) == list(range(8))
    # two scans are out of focus, each with a beam of its own, and the first of them is
    # not the last scan by its number: the order is not that of the numbers
    assert len(others) == 2 and others[0] < in_focus[-1]
    assert len({width for _, width, _ in taken}) == 3
    kept = {scan: beams for scan, _, beams in taken}
    assert kept[in_focus[0]] == ()
    assert all(kept[scan] == (of_preset,) for scan in in_focus[1:])
    assert all(kept[scan] == () for scan in others)

    # by their numbers and with nothing let go, the files are the same: there the scene
    # holds what it kept for the beam of the preset beside a scan out of focus
    def by_their_numbers(scene: Any, beams: dict[int, float]) -> Iterator[int]:
        return iter(sorted(beams))

    monkeypatch.setattr(dataset, "_in_order", by_their_numbers)
    taken.clear()
    by_number = written(tmp_path / "by_number", [1], networks, **asked)
    assert [scan for scan, _, _ in taken] == list(range(8))
    assert {scan: beams for scan, _, beams in taken}[others[0]] == (of_preset,)
    same_data_set(in_order, by_number)


def test_what_a_scene_keeps_for_beams_is_decided_once_by_the_cells_of_an_acquisition(
    networks: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """What a scene keeps for beams from one scan to the next goes by its size. A run
    asks when the first scan of a scene is acquired: all that the scene keeps for
    beams then is what the acquisition had it keep, the cells of every volume at the
    A-scans. Where they take more than a bound, in megabytes of 2**20 bytes, the scene
    is to keep nothing; at the bound and below it keeps. The answer is given once for
    a scene: the labels have the scene keep more, a later bound is another, and the
    answer stays what it was. Under a drift of the eye nearly every A-scan is displaced
    and an acquisition has the scene keep nothing: the answer is that for the same scene
    without a drift."""
    device = preset("angiovue_6mm_hd", **PATTERN)

    def scanned(by: presets.Preset = device) -> tuple[scene.Scene, acquire.Shot]:
        made, _ = dataset.scene_of(1, "fovea", by, networks=networks)
        assert made.cached_nbytes == 0
        return made, acquire.acquire(made, 3)

    assert isinstance(dataset._MOST_KEPT_MB, (int, float)) and dataset._MOST_KEPT_MB > 0
    below, shot = scanned()
    cells = below.cached_nbytes
    assert 0 < cells < dataset._MOST_KEPT_MB * 2**20 and not dataset._keeps_nothing(below)

    at_the_bound, shot = scanned()
    monkeypatch.setattr(dataset, "_MOST_KEPT_MB", cells / 2**20)
    assert at_the_bound.cached_nbytes == cells and not dataset._keeps_nothing(at_the_bound)
    # its labels have the scene keep more than the bound, and a lower bound comes after
    # the answer: the scene keeps as it was told
    labels.labels(at_the_bound, shot)
    assert at_the_bound.cached_nbytes > cells and not dataset._keeps_nothing(at_the_bound)
    monkeypatch.setattr(dataset, "_MOST_KEPT_MB", (cells - 1) / 2**20)
    assert not dataset._keeps_nothing(at_the_bound) and not dataset._keeps_nothing(below)

    above, shot = scanned()
    assert above.cached_nbytes == cells and dataset._keeps_nothing(above)
    drifting, _ = scanned(with_drift(device, 3.0))
    assert drifting.cached_nbytes == 0 and dataset._keeps_nothing(drifting)
    with monkeypatch.context() as at_the_cells:
        at_the_cells.setattr(dataset, "_MOST_KEPT_MB", cells / 2**20)
        assert not dataset._keeps_nothing(scanned(with_drift(device, 3.0))[0])
    above.forget_beams()
    monkeypatch.setattr(dataset, "_MOST_KEPT_MB", 1e9)
    assert above.cached_nbytes == 0 and dataset._keeps_nothing(above)


def test_a_scene_that_keeps_nothing_for_beams_gives_the_files_of_one_that_keeps(
    depth_networks: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """No file depends on what a scene keeps for beams. One scene of the eye in depth,
    under a device of two volumes, with five scans of the clinic population and the
    labels on the fine grid: four in focus, two of them with displaced A-scans, and one
    out of focus that moved. A run reads what each scan could show before its labels,
    from the cells that the acquisition of the scan had the scene keep, and the seconds
    that it writes for each of the two steps are those of that step. As the scene is
    small, it keeps: every scan in focus after the first begins with what the scans
    before it had the scene keep for the beam of the preset. With the bound just below
    what an acquisition has the scene keep, the same scene keeps nothing: it still has
    the cells of the acquisition when what a scan could show is read, has let go when
    the labels of the scan are made and again when the scan is done, so that every scan
    begins with nothing kept. The two runs write the same bytes in every file but the
    seconds of the scans."""
    asked = {
        "presets": ["angiovue_6mm_hd"],
        "fields": ["fovea"],
        "scans_per_scene": 5,
        "population": "clinic",
        "amount": 1.0,
        "fine_labels": True,
        "params": {"presets": {"angiovue_6mm_hd": {**PATTERN, "export_pixels": 120}}},
    }
    of_preset = PRESETS["angiovue_6mm_hd"].beam_fwhm_um
    begun_with: list[tuple[int, tuple[float, ...], int]] = []
    decided: list[tuple[int, bool]] = []
    at_the_reading: list[int] = []
    at_the_labels: list[int] = []
    done_with: list[int] = []
    steps: list[tuple[str, float]] = []
    write_scan, keeps_nothing = dataset._write_scan, dataset._keeps_nothing
    shown_of, labels_of = truth.shown, labels.labels

    def recorded(out: Path, run: Any, made: Any, eye: int, *more: Any) -> None:
        scan = more[2]
        begun_with.append((scan, made.scene.cached_beams, made.scene.cached_nbytes))
        write_scan(out, run, made, eye, *more)
        done_with.append(made.scene.cached_nbytes)

    def asked_of(made: Any) -> bool:
        kept = made.cached_nbytes
        decided.append((kept, keeps_nothing(made)))
        return decided[-1][1]

    def could_show(made: Any, *more: Any) -> dict[str, np.ndarray]:
        at_the_reading.append(made.cached_nbytes)
        began = time.perf_counter()
        could = shown_of(made, *more)
        steps.append(("shown", time.perf_counter() - began))
        return could

    def labelled(made: Any, *more: Any, **named: Any) -> dict[str, np.ndarray]:
        at_the_labels.append(made.cached_nbytes)
        began = time.perf_counter()
        arrays = labels_of(made, *more, **named)
        steps.append(("labels", time.perf_counter() - began))
        return arrays

    def in_two_steps(out: Path) -> None:
        # of every scan what it could show is read first and its labels are made
        # second, and the seconds that the run wrote for a step hold those of its call
        assert [step for step, _ in steps] == ["shown", "labels"] * 5
        for number, (scan, _, _) in enumerate(begun_with):
            seconds = read_json(out / "times" / f"e00001_ffovea_p1_s{scan:03d}.json")
            assert min(seconds.values()) >= 0
            for step, of_the_call in steps[2 * number : 2 * number + 2]:
                assert seconds[step] >= of_the_call > 0

    monkeypatch.setattr(dataset, "_write_scan", recorded)
    monkeypatch.setattr(dataset, "_keeps_nothing", asked_of)
    monkeypatch.setattr(truth, "shown", could_show)
    monkeypatch.setattr(labels, "labels", labelled)

    keeping = written(tmp_path / "keeping", [1], depth_networks, **asked)

    rows = [read_json(path) for path in sorted((keeping / "scans").glob("*.json"))]
    in_focus = [row["scan"] for row in rows if row["defocus_um"] == 0]
    out_of_focus = [row for row in rows if row["defocus_um"] > 0]
    assert len(in_focus) == 4 and len(out_of_focus) == 1
    assert out_of_focus[0]["a_scans_displaced"] > 0 and out_of_focus[0]["blinks"] == 1
    assert sum(row["a_scans_displaced"] > 0 for row in rows) == 3
    assert [scan for scan, _, _ in begun_with] == [*in_focus, out_of_focus[0]["scan"]]
    # the scene keeps: the cells of the first acquisition are all that it keeps when it
    # is asked, and they stay through the labels, which have it keep more
    cells = decided[0][0]
    assert cells > 0 and not any(answer for _, answer in decided) and len(decided) == 5
    assert [beams for _, beams, _ in begun_with] == [(), *[(of_preset,)] * 3, ()]
    assert [kept for _, _, kept in begun_with[1:4]] == done_with[:3]
    assert all(kept > cells for kept in done_with) and at_the_labels[0] == cells
    assert all(kept > cells for kept in at_the_labels[1:4])
    # what a scan could show is read before its labels are made, from what the scene
    # keeps then and with nothing kept of its own: for the first scan of a beam that
    # is the cells of its acquisition alone
    in_two_steps(keeping)
    assert at_the_reading == at_the_labels and at_the_reading[4] == cells

    # the bound just below what an acquisition has the scene keep: nothing is kept
    for record in (begun_with, decided, at_the_reading, at_the_labels, done_with, steps):
        record.clear()
    monkeypatch.setattr(dataset, "_MOST_KEPT_MB", (cells - 1) / 2**20)
    nothing_kept = written(tmp_path / "nothing_kept", [1], depth_networks, **asked)
    assert decided == [(cells, True)] * 5
    assert [(beams, kept) for _, beams, kept in begun_with] == [((), 0)] * 5
    assert at_the_labels == [0] * 5 and done_with == [0] * 5
    # the cells of every acquisition are there when what the scan could show is read,
    # and are laid once: the scene lets go of them after that step and not before it
    in_two_steps(nothing_kept)
    assert at_the_reading == [cells] * 5
    same_data_set(keeping, nothing_kept)
    assert len(files_of(keeping)) > 40 and (keeping / "labels_fine").is_dir()


# ----------------------------------------------------------------------------
# what a run asks of the growth engine and of the generator of capillary beds
# ----------------------------------------------------------------------------
class Generator:
    """What stands in for the two modules of the generator of capillary beds of the
    package, and for the growth engine, for as long as the patch of a test lasts: it
    gives every scene of an eye a network of two vessels about the centre that it is
    asked for, and counts what it is asked. It has the door of the parameters of a
    field, which a run asks before it grows an eye: what the door is asked is kept by
    itself (``checked``), and the door refuses what the door of the package refuses.
    Where the parameters ask for side trees, the description of its network says so
    under the key of that name, as that of a network of the package does."""

    def __init__(self, patch: pytest.MonkeyPatch) -> None:
        self.asked: list[tuple[Any, ...]] = []
        self.checked: list[dict[str, Any]] = []
        capillaries = types.ModuleType("vivarium_eye_vessels.retina.capillaries")
        wiring = types.ModuleType("vivarium_eye_vessels.retina.wiring")
        capillaries.eye_layers = self.eye_layers  # type: ignore[attr-defined]
        capillaries.check_field = self.check_field  # type: ignore[attr-defined]
        capillaries.check_parameters = self.check_parameters  # type: ignore[attr-defined]
        capillaries.network = self.network  # type: ignore[attr-defined]
        wiring.eye_plan = self.eye_plan  # type: ignore[attr-defined]
        patch.setitem(sys.modules, capillaries.__name__, capillaries)
        patch.setitem(sys.modules, wiring.__name__, wiring)
        patch.setattr(plexus, "run", self.run)
        patch.setattr(geometry, "vessel_nodes", self.vessel_nodes)

    def run(self, seed: int, params: dict[str, Any]) -> dict[str, Any]:
        self.asked.append(("run", seed, dict(params)))
        limit = params.get("max_steps", 400)
        return {
            "seed": seed,
            "done": True,
            "step": min(230, limit),
            "time_days": 230.0,
            "params": {"max_steps": limit},
            "anat": {"fovea": [0.0, 0.0], "disc": [4.6, 0.4], "disc_radius": 0.9},
        }

    def vessel_nodes(self, state: dict[str, Any], params: dict[str, Any]) -> pd.DataFrame:
        self.asked.append(("vessel_nodes", state["seed"], dict(params)))
        return pd.DataFrame({"x": [0.0], "y": [0.0]})

    def eye_layers(
        self, state: dict[str, Any], layer_params: dict[str, Any], params: dict[str, Any]
    ) -> str:
        self.asked.append(("eye_layers", state["seed"], dict(layer_params), dict(params)))
        return "layers"

    def eye_plan(
        self, state: dict[str, Any], nodes: pd.DataFrame, params: dict[str, Any], **more: Any
    ) -> str:
        self.asked.append(("eye_plan", state["seed"], dict(params), more))
        return f"plan of eye {state['seed']}"

    def check_field(
        self,
        state: dict[str, Any],
        centre: tuple[float, float],
        side: float,
        params: dict[str, Any],
    ) -> float:
        self.asked.append(("check_field", state["seed"], centre, side))
        if abs(centre[0]) > 2.0:
            raise ValueError("the field lies beyond what the model builds")
        return 0.4

    def check_parameters(self, params: dict[str, Any]) -> None:
        self.checked.append(dict(params))
        of_the_package.check_parameters(params)

    def network(
        self,
        state: dict[str, Any],
        nodes: pd.DataFrame,
        centre: tuple[float, float],
        side: float,
        params: dict[str, Any],
        plan: str,
        flow: bool,
    ) -> Any:
        self.asked.append(("network", state["seed"], centre, side, plan, flow))
        vessels = [
            vessel((0.0, 0.1), 10.0, 40.0, 40.0, kind=1),
            vessel((0.1, 0.0), 80.0, 7.0, 150.0, bed=3),
        ]
        made = network(vessels, side=side, centre=(float(centre[0]), float(centre[1])))
        made[2]["seed"] = state["seed"]
        nodes, segments, meta, layer_grid = as_format(made)
        described = {**meta, "drawn": {"rule": "stems"}}
        if params.get("side_trees"):
            described["drawn"] = {"rule": "stems with side trees"}
            # what a field says of its trees is of the field: another entry in each
            described["side_trees"] = {
                "trees_of_the_box": "by the node",
                "field": {"about": [float(centre[0]), float(centre[1])]},
            }
        return nodes, segments, described, layer_grid


def test_the_eyes_are_all_that_a_run_has_to_be_told(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``octa_dataset OUT --eyes 5`` is a whole command: it grows the eye with side trees
    and scans the field about its fovea under the preset of the look of saved scans, beside
    which most numbers of the side trees were chosen. The function has the same defaults, and
    so has the scene of an eye; the parameters of the capillary beds themselves are without
    side trees. ``run.json`` says what was built, so a command that says each default is the
    same run, and the README gives the command without a params file. With ``side_trees`` 0 under ``capillaries``
    a run builds the older bed: another data set, which the README calls by its params.
    The help of the command says the defaults and how to have that bed."""
    generator = Generator(monkeypatch)
    out = tmp_path / "out"

    result = CliRunner().invoke(dataset.main, [str(out), "--eyes", "5"])

    assert result.exit_code == 0, result.output
    dataset.check_dictionary(out)
    settings = read_json(out / "run.json")["settings"]
    (of_device,) = settings["presets"].values()
    assert list(settings["presets"]) == ["plex_3mm_export"] and of_device["replaced"] == []
    assert settings["fields"] == ["fovea"]
    assert settings["params"] == {"capillaries": GROWN_BEDS}
    assert generator.checked == [GROWN_BEDS]
    assert [entry[2] for entry in generator.asked if entry[0] == "eye_plan"] == [GROWN_BEDS]
    assert of_the_package.PARAMS["side_trees"] == 0
    said = read_json(out / "dataset.json")
    assert said["params"] == settings["params"]
    assert said["networks"]["scenes_with_side_trees"] == 1
    text = (out / "README.md").read_text(encoding="utf-8")
    command = (
        "octa_dataset OUTPUT_DIRECTORY --eyes 5 --presets plex_3mm_export --fields fovea"
    )
    assert said["command"] == command and f"    {command}\n" in text
    assert "PARAMS_FILE" not in text
    # what the README says of such a data set: the defaults, side trees, and what was made
    # of pictures of this preset on such eyes, after the known misses, none of which is
    # of either
    readme = sentences(text)
    assert (
        "ran with the defaults of the package, and with side trees (below). "
        f"{DRAWN_UNDER_SIDE_TREES}" in readme
    )
    # the preset has one volume, and what a device makes of two is not said
    assert PRESETS["plex_3mm_export"].volumes == 1 and "dimmer and not" not in readme
    assert f"{SIDE_TREES_ARE}. {GROWN_WITH_SIDE_TREES} {IN_SCANS_AND_DESCRIPTIONS}" in readme
    are_not = sentences(section(text, "What the pictures are not"))
    assert (
        "None is of a network with side trees or of a picture of `plex_3mm_export`, and "
        "none was measured again for this data set." in are_not
    )
    assert are_not.endswith(
        "has what was measured on the beds, row by row, on networks without side trees. "
        f"{BESIDE_EXPORTS} {KNOWN_OF_SIDE_TREES}"
    )

    # each default said is no other run, by the function: nothing is left to make
    before = files_of(out)
    dataset.write_dataset(out, [5])
    said_so = {"capillaries": GROWN_BEDS}
    dataset.write_dataset(out, [5], ["plex_3mm_export"], ["fovea"], params=said_so)
    assert files_of(out) == before
    (row,) = [read_json(path) for path in (out / "scans").iterdir()]
    made, described = dataset.scene_of(5)
    assert made.preset == PRESETS["plex_3mm_export"] and "side_trees" in described
    assert made.grid.centre_mm == (row["centre_x_mm"], row["centre_y_mm"])

    # the older bed is another data set, whose params say so
    without = {"capillaries": {"side_trees": 0}}
    with pytest.raises(UnusableDirectory, match="they differ in \\['params'\\]"):
        dataset.write_dataset(out, [5], params=without)
    older = tmp_path / "older"
    small = {**without, "presets": {"plex_3mm_export": dict(PATTERN)}}
    dataset.write_dataset(older, [5], params=small)
    assert generator.checked[-1] == {"side_trees": 0}
    of_older = (older / "README.md").read_text(encoding="utf-8")
    assert read_json(older / "run.json")["settings"]["params"] == small
    assert pd.read_parquet(older / "scans.parquet")["side_trees"].tolist() == [False]
    # its README names side trees where it says that the preset was set on other vessels
    assert with_side_trees_in(of_older) == [
        FOR_OTHER_VESSELS.format("`plex_3mm_export`", "A scene", "it has")
    ]
    assert "--params PARAMS_FILE" in of_older
    assert "that the params of the run give for the capillary model" in sentences(of_older)
    assert "no crossing of a capillary is listed" in sentences(of_older)
    assert "None is of a picture of `plex_3mm_export`, and none was" in sentences(of_older)
    assert "forty-one numbers of the side trees" not in sentences(of_older)

    shown = sentences(CliRunner().invoke(dataset.main, ["--help"]).output)
    assert "[default: plex_3mm_export]" in shown and "[default: fovea]" in shown
    assert "octa_dataset OUTPUT_DIRECTORY --eyes 0-9 is a whole command." in shown
    assert (
        "The fields of eyes that are grown are built with side trees; side_trees: 0 under "
        "capillaries builds the older bed, without them. The data set says which it holds."
        in shown
    )


def test_a_run_with_a_generator_grows_its_eyes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A run that is given no networks asks the growth engine and the generator of
    capillary beds for its eyes, which a stand-in in the place of both counts: an eye
    is grown and its plan made once, and every scene asks for a network of its own,
    without a solve of its flow, whose side is the field of its preset and whose
    centre holds the fixation offset of the scene. A field that was given by its
    centre is first asked of the capillary model. The parameters of the eye reach the
    engine, the geometry, the layer model and the capillary model, each its own, those of
    the capillary beds with side trees where the params do not say; the
    layers are asked with those of the capillary beds as well, which say whether they
    are the layers of side trees; and those of the capillary beds are asked of the door
    of the parameters of a field before an eye is grown."""
    generator = Generator(monkeypatch)
    of_the_beds = {**GROWN_BEDS, "margin": 0.5}
    small = {"presets": {name: dict(PATTERN) for name in ("angiovue_3mm", "plex_3mm")}}
    of_the_eye = {
        "plexus": {"max_steps": 300},
        "geometry": {"q_min": 2.0},
        "layers": {"zone_cap": 1.0},
        "capillaries": {"margin": 0.5},
    }

    out = tmp_path / "out"
    dataset.write_dataset(
        out,
        [5, 6],
        ["plex_3mm", "angiovue_3mm"],
        [(0.2, 0.1), "fovea"],
        amount=0.0,
        params={**small, **of_the_eye},
    )

    dataset.check_dictionary(out)
    kinds = [asked[0] for asked in generator.asked]
    assert kinds.count("run") == kinds.count("vessel_nodes") == kinds.count("eye_plan") == 2
    assert kinds.count("eye_layers") == 2 and kinds.count("network") == 8
    assert kinds.count("check_field") == 4
    assert [asked[1:] for asked in generator.asked if asked[0] == "run"] == [
        (5, {"max_steps": 300}),
        (6, {"max_steps": 300}),
    ]
    assert generator.asked[1] == ("vessel_nodes", 5, {"q_min": 2.0})
    assert generator.asked[2] == ("eye_layers", 5, {"zone_cap": 1.0}, of_the_beds)
    assert generator.asked[3] == ("eye_plan", 5, of_the_beds, {"layers": "layers"})
    # the door of the parameters of a field was asked the section of the capillary beds
    # once, before the eyes were grown
    assert generator.checked == [of_the_beds]
    scans = pd.read_parquet(out / "scans.parquet")
    assert sorted(scans["id"]) == sorted(
        f"e0000{eye}_f{field}_p{number}_s000"
        for eye in (5, 6)
        for field in ("fovea", "c+0200_+0100")
        for number in (0, 4)
    )
    # two presets of one field have two networks, at two centres
    of_centre = {asked[2]: asked for asked in generator.asked if asked[0] == "network"}
    assert len(of_centre) == 8
    checked = {asked[2] for asked in generator.asked if asked[0] == "check_field"}
    for _, row in scans.iterrows():
        centre = (row["centre_x_mm"], row["centre_y_mm"])
        _, eye, _, side, plan, flow = of_centre[centre]
        assert (eye, side, plan, flow) == (
            row["eye"],
            1.0,
            f"plan of eye {row['eye']}",
            False,
        )
        given_by_centre = row["field"] == "c+0200_+0100"
        named = (0.2, 0.1) if given_by_centre else (0.0, 0.0)
        assert centre == pytest.approx(
            (named[0] + row["fixation_x_mm"], named[1] + row["fixation_y_mm"])
        )
        assert (centre in checked) == given_by_centre
        # the network of every scene is written under the name of the scene
        prefix = out / "networks" / row["scene"]
        assert interchange.load(prefix)[2]["field"]["centre"] == list(centre)
    said = read_json(out / "dataset.json")
    assert said["networks"]["drawn"] == [{"rule": "stems with side trees"}]
    assert said["params"]["capillaries"] == of_the_beds
    assert said["command"] == (
        "octa_dataset OUTPUT_DIRECTORY --eyes 5-6 --presets angiovue_3mm,plex_3mm "
        "--fields fovea,0.2,0.1 --amount 0.0 --params PARAMS_FILE"
    )
    # the README says it of two eyes and eight scenes, names the four models for which
    # the params give values, and the rule that the networks say, of which the stand-in
    # gives the name alone
    readme = sentences((out / "README.md").read_text(encoding="utf-8"))
    nodes, pieces = int(scans["network_nodes"].sum()), int(scans["network_segments"].sum())
    assert (
        "The 2 eyes of this data set were grown by the growth engine of the package, each "
        "from its number, which is its seed, and the networks of their 8 scenes were made "
        "by the capillary model of the package, one for every scene. The growth engine, "
        "the vessel geometry, the layer model and the capillary model ran with the "
        "defaults of the package, and with side trees (below), but for the values that the "
        "params of the run give for the growth engine (`plexus`), the vessel geometry "
        "(`geometry`), the layer model (`layers`) and the capillary model (`capillaries`), "
        f"which `dataset.json` holds under `params`. {DRAWN_UNDER_SIDE_TREES} The row "
        "of a scan in `scans/` says how much of its eye the rule kept (under `network`, "
        f"and `drawn` there). Together the networks have {nodes:,} nodes and {pieces:,} "
        "pieces. The four files of the network of every scene are in `networks/`." in readme
    )
    assert (
        "one model of the vessels, that of the growth engine and of the capillary model "
        "of the package, and of one model of the instrument" in readme
    )
    eyes = pd.read_parquet(out / "eyes.parquet")
    assert list(eyes["seed"]) == ["5", "6"] and list(eyes["scenes"]) == [4, 4]
    # the scene of an eye, in memory, by the same way
    made, described = dataset.scene_of(5, "fovea", preset("plex_3mm", **PATTERN))
    assert described["drawn"] == {"rule": "stems with side trees"}
    row = scans[scans["id"] == "e00005_ffovea_p4_s000"].iloc[0]
    assert made.grid.centre_mm == (row["centre_x_mm"], row["centre_y_mm"])


def test_the_fields_that_are_named_lie_about_the_landmarks_of_the_eye(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The field ``disc`` lies about the optic disc of the eye and the field
    ``temporal`` about one place of every eye, each with the fixation offset of its
    scene. A field with a name is not asked of the capillary model beforehand: the
    model answers when the network is asked for. The README says that such fields lie
    away from the fovea, what is known of a picture there, and how the fixation offset
    of a scene of a grown eye is cut."""
    generator = Generator(monkeypatch)

    out = tmp_path / "out"
    dataset.write_dataset(out, [5], fields=["temporal", "disc"], amount=0.0, **ASKED_OF_A_RUN)

    scans = pd.read_parquet(out / "scans.parquet").set_index("field")
    assert list(scans["id"]) == ["e00005_fdisc_p0_s000", "e00005_ftemporal_p0_s000"]
    for field, named in (("disc", (4.6, 0.4)), ("temporal", (-4.24, 4.24))):
        row = scans.loc[field]
        offset = (row["fixation_x_mm"], row["fixation_y_mm"])
        assert offset == dataset._fixation(0, 5, dataset._field(field), 0, (0.3, 0.3))
        assert (row["centre_x_mm"], row["centre_y_mm"]) == pytest.approx(
            (named[0] + offset[0], named[1] + offset[1])
        )
    assert not [asked for asked in generator.asked if asked[0] == "check_field"]
    fields = sentences(section((out / "README.md").read_text("utf-8"), "The fields"))
    assert "Fields of view: `disc` and `temporal`;" in fields
    assert "`disc` and `temporal` lie away from the fovea." in fields
    # what is known of such a field, and how the offset of a scene of a grown eye is cut:
    # at its bound alone, because the network is made about the centre that holds it
    assert (
        "farther out, in fewer eyes and for fewer quantities: in a wider field at the "
        "fovea, on the nerve head and in the temporal periphery" in fields
    )
    assert "Of a picture away from the fovea less is known" in fields
    assert (
        "each cut at 0.3 mm; the network of a scene is made about the centre that holds "
        "its offset." in fields
    )
    assert "a network that is given" not in fields
    # one eye in two fields, with no value of the params for an eye: the README says it
    # of the one eye, of its two scenes and of the defaults
    readme = sentences((out / "README.md").read_text("utf-8"))
    assert (
        "The eye of this data set was grown by the growth engine of the package from its "
        "number, which is its seed, and the networks of its 2 scenes were made by the "
        "capillary model of the package, one for every scene. The growth engine, the "
        "vessel geometry, the layer model and the capillary model ran with the defaults "
        f"of the package, and with side trees (below). {DRAWN_UNDER_SIDE_TREES}" in readme
    )
    # the field `temporal` is for a field of 3 mm at the most
    with pytest.raises(ValueError, match="The field 'temporal' is offered for a preset"):
        dataset.write_dataset(tmp_path / "wide", [5], ["plex_6mm"], ["temporal"])
    assert not (tmp_path / "wide").exists()


def test_a_run_that_is_to_grow_its_eyes_with_a_solved_flow_is_refused_before_it_begins(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An eye that is grown is scanned without a solved flow: the solve of the
    capillary model is a diagnostic of a build, and no picture, label or data set is
    made with its speeds. A run with flow and without networks is an error of the
    arguments, by the function, by the command and for the scene of an eye: no eye is
    grown, and nothing is left behind. Networks that carry a solved flow can still be
    given, and with them flow is what it was."""
    generator = Generator(monkeypatch)
    out = tmp_path / "out"
    said = "An eye that is grown is scanned without a solved flow"

    with pytest.raises(ValueError, match=said):
        dataset.write_dataset(out, [5], amount=0.0, flow=True, **ASKED)
    with pytest.raises(ValueError, match=said):
        dataset.scene_of(5, "fovea", SMALL_DEVICE, flow=True)
    asked = [
        str(out),
        "--eyes",
        "5",
        "--presets",
        "angiovue_3mm",
        "--fields",
        "fovea",
        "--flow",
    ]
    result = CliRunner().invoke(dataset.main, asked)
    assert result.exit_code == 2 and said in sentences(result.output)
    assert "no picture, label or data set is made with its speeds" in sentences(result.output)
    assert "can still be given (networks, --networks)" in sentences(result.output)
    assert not out.exists() and generator.asked == []

    given = tmp_path / "networks"
    given.mkdir()
    saved(given, "e00005_ffovea", with_speed(forked_tree(), 1.0))
    written(out, [5], given, amount=0.0, flow=True)
    assert list(pd.read_parquet(out / "scans.parquet")["flow_solved"]) == [True]
    assert generator.asked == []


# What the README of a data set says where a network was built with side trees, in the
# words of ``octa/dataset.py``: what side trees are, by which rule a network then draws
# the vessels of its eye, that the command grows an eye so and with which layers, where a
# data set says it of a scan and of a network, the section of the document of the model
# that says what the numbers rest on and what is not known of such a field, and what was
# made of pictures of such eyes, which is of one preset.
SIDE_TREES_ARE = (
    "small arterioles and venules that leave the drawn vessels and branch, grown once for an "
    "eye, with three of the four capillary beds laid in lines, the superficial one between "
    "them and the deep one about small venule trees of its own, its crowns"
)
DRAWN_UNDER_SIDE_TREES = (
    "A network draws the arterioles and venules of its eye by the rule `stems with side "
    "trees` of the capillary model: it gives them lumens of its own, moves them off their "
    "course in the eye, so that they wind (`meander` of "
    "the record says how far at the most) and turn a corner where a branch leaves them "
    "(which moves them by up to `corners.farthest_mm` of the entry `side_trees` more, mm), "
    "keeps the wider ones, thinner towards "
    "their ends and without the ends that run into a vessel of the other type, turn round "
    "or run beside another vessel, and lets every thinner vessel that leaves one of them "
    "end in a short stem."
)
GROWN_WITH_SIDE_TREES = (
    "The command grows an eye so unless the params of a run say `side_trees` 0 under "
    "`capillaries`, and gives it the layers that belong to side trees (`SIDE_TREE_LAYERS` "
    "of the module `vivarium_eye_vessels.retina.layers`)."
)
KNOWN_BY_ITS_KEY = (
    "That is known by the key `side_trees` of a description alone, which the capillary "
    "model of the package writes: a network of another maker with side trees and without "
    "that key is not counted here."
)
IN_SCANS_AND_DESCRIPTIONS = (
    "`side_trees` of `scans.parquet` says it of every scan; the entry of that name in the "
    "description of a network, which the row of a scan in `scans/` holds under `network`, "
    "says how its trees were grown and what became of them in its field."
)
KNOWN_OF_SIDE_TREES = (
    "In the repository of the package, `docs/model.md`, section 12.15, says how a field with "
    "side trees is built, what its numbers rest on and what is not known of it. With the "
    "numbers of the model most lines of its intermediate bed are thinner than those of the "
    "superficial bed: that was chosen for the pictures and measured in no retina. A lumen "
    "that is thinner than the distance of the sample lines of the truth in depth can pass "
    "between them (`pieces_without_a_line` of `scenes.parquet` counts the pieces that no "
    "line meets)."
)
# And of the preset with which such pictures were read beside real scans and no other way.
READ_UNDER_PLEX = (
    "How pictures of such networks under `plex_3mm` stand beside the real scans of a public set "
    "is in `docs/validation.md`, section 7.10."
)
# The sentence of a README on scenes without side trees under a preset that belongs to them.
FOR_OTHER_VESSELS = (
    "The numbers of {} were set on pictures of networks with side trees. {} of this data set "
    "under {} a network without: for such vessels these numbers were not set."
)
READ_UNDER_ANOTHER_PRESET = (
    "What readers made of pictures of such networks was looked at under other presets, "
    "`plex_3mm_matched` (`docs/validation.md`, section 7.9) and `plex_3mm_export` "
    "(`docs/validation.md`, section 7.12)."
)
BESIDE_PUBLISHED_PICTURES = (
    "The numbers of `plex_3mm_matched` were chosen so that pictures of 3 mm at the fovea "
    "come near published pictures of healthy eyes, five of the superficial and four of the "
    "deep slab, from five articles. That likeness is what they were chosen for, and proves "
    "nothing about other pictures. Those of the side trees and of the capillary beds were "
    "chosen with them at first, and forty-one of these were set anew since, beside scans as "
    "a device saves them, under `plex_3mm_export` (`docs/validation.md`, section 7.12). "
    "Readers who did not know which was which said of pictures side by side whether each is "
    "published or simulated; they were AI vision models, not graders and not "
    "ophthalmologists. In the last two tests under `plex_3mm_matched`, with the vessels of "
    "before, eight of them for either slab saw four scans of nine eyes on which these "
    "numbers were not chosen beside the four published pictures. The scans were drawn as "
    "this command draws them, but without a blink, a shadow, a defocus or a tilt, and were "
    "resized as the printed pictures were; the eyes were picked so that the dark middle of "
    "their deep slab would be as large as in those pictures, as about one eye in five has "
    "it. Of the superficial slab the readers called 20 of 32 pictures of the model real and "
    "17 of 32 published ones: they did not know which kind is the real one. Of the deep "
    "slab they called 9 of 32 pictures of the model real and 24 of 32 published ones, and "
    "all eight told the two kinds apart. With the vessels as they are now no such test was "
    "made; readers who put versions in the order of their likeness to the published "
    "pictures found the new ones no nearer to these than those of before. This says nothing "
    "of fields away from the fovea or of fields of 6 mm, and no human grader has seen such "
    "pictures in a blind test (in the repository of the package, `docs/validation.md`, "
    "section 7.9, has the pictures and the numbers)."
)
# Words by which that paragraph is known where it stands and missed where it does not.
OF_THE_PUBLISHED_PICTURES = "come near published pictures of healthy eyes"
# What it says of the pictures of the preset whose look was fitted on scans as the device
# exports them.
BESIDE_EXPORTS = (
    "The numbers of the look of `plex_3mm_export` were fitted, on eyes of the model with "
    "side trees, or set by single readings, to 73 real scans of 3 mm at the fovea as one device saved them (AROMA, "
    "doi:10.5281/zenodo.18258095, CC BY 4.0), and forty-one numbers of the side trees and "
    "of the capillary beds were chosen beside the same scans by readers. The contrast of "
    "those scans is softer than that of the printed pictures by which `plex_3mm_matched` "
    "was set. That pictures of `plex_3mm_export` are near them is what the numbers were "
    "chosen for, and nothing is said of scans that were not used, of another field or of "
    "another device. Readers who did not know which was which, AI vision models and not "
    "graders, eight for either slab, saw scans of twelve eyes that nobody had looked at "
    "among 48 of the real scans, each of them six of either kind. The scans were those that "
    "this command wrote with its defaults until 31 December 2026. In neither slab do they pass for real ones. In "
    "the deep slab the readers called 25 of 48 scans of the model real and 29 of 48 real "
    "ones; but all 25 calls came from the five readers who were shown a scan with the trace "
    "of a blink, which they took for the mark of a real one, and the three others had every "
    "picture right. Without a blink, on twelve other eyes, sixteen readers called none of 64 "
    "deep scans of the model real and all of 64 real ones. Since that day every eye has a deep "
    "bed with numbers of its own and `plex_3mm_export` has 39 of its numbers set anew: of such "
    "scans of the same twelve eyes sixteen new readers called 12 of 64 deep ones real, and 59 "
    "of 64 real ones, and eight readers 11 of 32 superficial ones, and 25 of 32 real ones. In "
    "the superficial slab of before the first "
    "readers called 47 of 48 scans of the model real and "
    "13 of 48 real ones: they took the one for the other. What sets a superficial scan of the "
    "model apart, as "
    "the readers of before name it: a joined net of fine vessels, where the device shows separate "
    "short strokes with free ends; one closed rim about the dark middle, where the device "
    "shows a frayed or broken one; notches along the wider vessels; and faint streaks along "
    "the rows in the dark middle. What sets a deep one apart: places where vessels gather "
    "that are too many, too even in distance and too complete, with spokes from all sides; "
    "short kinked pieces of capillaries; the same density, brightness and sharpness from "
    "corner to corner; no soft grey bands where a wide vessel lies above; and a dark middle "
    "that is large and always a long oval. No human grader has seen such pictures in a "
    "blind test (in the repository of the package, `docs/validation.md`, section 7.12, has "
    "the numbers)."
)
# What it gives of the share of vessel pixels on networks with side trees.
DENSITY_WITH_SIDE_TREES = (
    "On networks with side trees the share was larger still under `plex_3mm` and under "
    "`plex_3mm_matched`, 0.376 and 0.404 in the superficial slab and 0.151 and 0.150 in the "
    "deep one (`docs/validation.md`, section 7.10, which did not read the slab of the whole "
    "retina), and under `plex_3mm_export` it was 0.286, 0.327 and 0.118 in the three slabs "
    "(`docs/validation.md`, section 7.11, says which of these are near the real ones)."
)
A_PIECE_OF_A_SIDE_TREE = (
    "A piece of a side tree is an arteriole or a venule of the superficial bed (`bed` 1) "
    "with the `kind` of its tree, in the truth in depth as in the labels; it has a "
    "`strand` and no `tree_segment`, since it is no drawn vessel. So it is in "
    "`lumen_artery` or in `lumen_vein`, in `calibre`, on the centre lines as an artery or a "
    "vein, and in every policy that takes arteries and veins of its lumen: also in "
    "`policy_large`, which takes a vessel from 18.2 um on and which the widest side trees "
    "reach with the model's own numbers. A piece of a crown is a venule of the deep bed "
    "(`bed` 3), and is in the same labels as a vein."
)
ONLY_WHAT_IS_LAID_BETWEEN = (
    "Only the vessels that are laid between the side trees and about the crowns are "
    "capillaries of these beds, so a label calls small vessels artery or vein that a network "
    "without side trees does not have."
)
NO_RULE_OF_A_LABEL = "No rule of a label was set on a network with side trees."
# What the README says of the kinds whose lengths it gives for the scenes with side
# trees, and what its paragraph on what is known of such networks says of the numbers of
# networks that were given.
EVERY_ARTERIOLE_AND_VENULE = (
    "of arteries and veins, side trees and every other arteriole and venule among them "
    "(`length_mm_<kind>` of `scenes.parquet`)."
)
NUMBERS_OF_GIVEN_NETWORKS = (
    "With which numbers a network that was given was built is for its description to say, "
    "under `parameters`."
)
THE_NETWORKS_OF_ONE_EYE = (
    "The networks of one eye are built with side trees or without them, all of them: two "
    "scenes of one eye show the same vessels."
)
THE_SECTION_ON_SIDE_TREES = "### 12.15 Side trees"
THE_PICTURES_READ = "### 7.9 Pictures of the new beds beside published pictures"
THE_NEW_BEDS_READ = "### 7.10 The rows of 7.8 on the beds with side trees"
THE_EXPORTS_READ = "### 7.11 A preset fitted on scans as the device exports them"
BESIDE_THE_SAVED_SCANS = "### 7.12 Both capillary layers beside saved scans of the device"


def lengths_by_kind(scenes: Sequence[dict[str, Any]]) -> tuple[float, float, float, float]:
    """The length of the arteries, of the veins and of the capillaries over the fields of
    some scenes, each kind drawn by itself, as their rows have them, and the share of
    the first two in per cent."""
    artery, vein, capillary = (
        sum(scene[f"length_mm_{kind}"] for scene in scenes)
        for kind in ("artery", "vein", "capillary")
    )
    return artery, vein, capillary, 100.0 * (artery + vein) / (artery + vein + capillary)


def with_side_trees_in(readme: str) -> list[str]:
    """The paragraphs of a README that name side trees, each as one line, but for those that
    stand in other READMEs as well: the known misses, of which the last says that it was found
    on eyes without them; the numbers of either preset that was set with them; where the two
    slabs of `plex_3mm_matched` meet, which was counted on eyes with them; and what a preset
    does not claim, where lines of these two name them."""
    paragraphs = [sentences(paragraph) for paragraph in readme.split("\n\n")]
    return [
        said
        for said in paragraphs
        if ("side tree" in said or "side_trees" in said)
        and dataset.KNOWN_MISSES[0] not in said
        and "are of a search over the settings" not in said
        and "are of fits of the camera" not in said
        and "`plex_3mm_matched`: start value. The superficial slab ends" not in said
        and not said.startswith(f"- {presets.NOT_CLAIMED[0][0]}")
    ]


def test_the_readme_names_a_section_on_side_trees_that_the_document_has() -> None:
    """Where a network of a data set was built with side trees its README names the
    section of the document of the model that says how a field is built with them, what
    the numbers of the side trees rest on and what is not known of such a field. The
    section is held here by its number and its first words, by what it says that side
    trees are, by the two paragraphs that the README sends a reader to, and by how thin the
    capillaries of the intermediate bed are."""
    assert dataset._SIDE_TREES_KNOWN == "`docs/model.md`, section 12.15,"
    assert dataset._SIDE_TREES_ARE == SIDE_TREES_ARE
    known = said_in("model.md", THE_SECTION_ON_SIDE_TREES)
    assert "**A field with side trees.**" in known
    assert "**Not built, and not known.**" in known
    assert "small arterioles and venules that leave the drawn vessels" in known
    assert (
        "Its lines have 0.80 capillary lumens in the open (`middle_line_lumen`) and, unlike "
        "those of the superficial bed, hardly more at a vessel and less at the inner edge."
    ) in known
    thin = (
        r"half of the length of its capillaries \(\d+ to \d+ %\) has the ([\d.]+) um below "
        r"which no lumen of the two deeper beds goes"
    )
    wide = r"the length of the capillaries of the superficial bed is wider than ([\d.]+) um"
    (of_the_intermediate,), (of_the_superficial,) = (
        re.findall(words, known) for words in (thin, wide)
    )
    assert float(of_the_intermediate) == bed_params.PARAMS["deep_held_um"][0]
    assert float(of_the_intermediate) < float(of_the_superficial)
    assert (
        "Both are chosen for the pictures, and neither is a measurement of the bed." in known
    )


def test_what_a_readme_says_of_pictures_of_side_trees_is_what_the_document_reports() -> None:
    """Where a scene with side trees was scanned under the preset whose numbers were
    chosen with them, the README says how that was done, what readers made of the
    pictures and what became of the vessels since, each as the document of the
    validation reports it: its numbers, who the readers were, and what nobody has looked
    at."""
    said = dataset._BESIDE_PUBLISHED_PICTURES
    assert BESIDE_PUBLISHED_PICTURES.startswith(f"{said} (in the repository of the package")
    assert dataset._PICTURES_READ == "`docs/validation.md`, section 7.9,"
    assert dataset._READ_UNDER == "plex_3mm_matched" in PRESETS
    reported = said_in("validation.md", THE_PICTURES_READ)
    since = said_in("validation.md", BESIDE_THE_SAVED_SCANS)
    # what the README says, and the words of the document that bear it
    for in_the_readme, in_the_document in {
        ("pictures of 3 mm at the fovea"): (
            "of fields of 3 mm, their centres up to 0.3 mm beside the fovea, of eyes with "
            "side trees"
        ),
        ("published pictures of healthy eyes, five of the superficial"): (
            "Five published pictures of the superficial slab of healthy eyes"
        ),
        ("and four of the deep slab, from five articles"): (
            "the pictures of the deep slab that the first four articles show of the same "
            "scans"
        ),
        ("is what they were chosen for, and proves nothing about other pictures"): (
            "what the numbers were chosen for, and it proves nothing about other pictures"
        ),
        ("Readers who did not know which was which"): (
            "what readers said who did not know which picture was which"
        ),
        ("they were AI vision models, not graders and not ophthalmologists"): (
            "The readers were AI vision models, not graders and not ophthalmologists:"
        ),
        ("eight of them for either slab"): ("eight new readers for every row"),
        ("saw four scans of nine eyes on which these numbers were not chosen"): (
            "The camera was searched on nominal scans of nine other eyes"
        ),
        ("beside the four published pictures"): (
            "A reader saw the four published pictures of a slab and as many of the model"
        ),
        (
            "drawn as this command draws them, but without a blink, a shadow, a defocus "
            "or a tilt"
        ): (
            "that the package draws for the seed of the eye, and without a blink, a "
            "shadow, a defocus or a tilt"
        ),
        ("resized as the printed pictures were"): (
            "each picture was resized to 1,024, then to 333, then to 300 pixels, which "
            "gives it the fall of power of the printed ones"
        ),
        (
            "picked so that the dark middle of their deep slab would be as large as in "
            "those pictures"
        ): (
            "whose dark middle of the deep slab would have 1.07 to 1.34 mm^2, as those of "
            "the four published pictures have"
        ),
        ("as about one eye in five has it"): (
            "Of the eyes 0 to 199 the same traits foretold such a size for 44"
        ),
        (
            "Of the superficial slab the readers called 20 of 32 pictures of the model real and "
            "17 of 32 published ones"
        ): (
            "| superficial | scans as the package draws them, the vessels and the camera of 29 "
            "December | nine more (432 to 458) | 20 of 32 | 17 of 32 |"
        ),
        (
            "Of the deep slab they called 9 of 32 pictures of the model real and 24 of 32 "
            "published ones"
        ): (
            "| deep | scans as the package draws them, the vessels and the camera of 29 "
            "December | the same nine (432 to 458) | 9 of 32 | 24 of 32 |"
        ),
        ("they did not know which kind is the real one"): (
            "readers do not know which kind of superficial picture is the real one"
        ),
        ("and all eight told the two kinds apart"): (
            "so that all eight parted the two kinds without a miss"
        ),
        ("This says nothing of fields away from the fovea"): (
            "nothing about fields away from the fovea"
        ),
        ("of fields of 6 mm"): ("about fields of 6 mm"),
        ("no human grader has seen such pictures in a blind test"): (
            "No human grader has seen them in a blind test."
        ),
    }.items():
        assert in_the_readme in said, in_the_readme
        assert in_the_document in reported, in_the_document
    # and of the vessels, which are others since those tests
    assert f"(`docs/validation.md`, section {BESIDE_THE_SAVED_SCANS.split()[1]})" in said
    for in_the_readme, in_the_document in {
        ("forty-one of these were set anew since, beside scans as a device saves them"): (
            "forty-one numbers of the vessels"
        ),
        ("With the vessels as they are now no such test was made"): (
            "Whole pictures of the version taken were not shown beside the published ones."
        ),
        (
            "found the new ones no nearer to these than those of before"
        ): "no difference is shown",
    }.items():
        assert in_the_readme in said, in_the_readme
        assert in_the_document in since, in_the_document


def test_what_a_readme_says_of_the_look_of_the_exports_is_what_the_document_reports() -> None:
    """The same for the preset whose look was fitted on scans as the device exports them: what
    the README says of the fit, of the readers and of the signs by which they told its scans
    stands in the section of the document that reports it, with the same numbers."""
    said = dataset._BESIDE_EXPORTS
    assert BESIDE_EXPORTS.startswith(f"{said} (in the repository of the package")
    assert dataset._EXPORTS_READ == "`docs/validation.md`, section 7.12,"
    assert dataset._FITTED_UNDER == "plex_3mm_export" in PRESETS
    reported = said_in("validation.md", BESIDE_THE_SAVED_SCANS)
    for in_the_readme, in_the_document in {
        "were fitted, on eyes of the model with side trees, or set by single readings, to 73 "
        "real scans of 3 mm": (
            "73 of the 79 scans of 3 mm of 7.8 (AROMA, doi:10.5281/zenodo.18258095, CC BY 4.0)"
        ),
        "forty-one numbers of the side trees and of the capillary beds were chosen beside": (
            "forty-one numbers of the vessels"
        ),
        "is softer than that of the printed pictures": (
            "Those are prints, with a harder contrast than the files that a device writes"
        ),
        "is what the numbers were chosen for": (
            "The vessels and the camera were set against these 73 scans, so no likeness to them "
            "is a finding"
        ),
        "nothing is said of scans that were not used, of another field or of another device": (
            "nothing is said of the scans that are kept back, of another device or of another "
            "field"
        ),
        "Readers who did not know which was which, AI vision models and not graders": (
            "**The readers** were AI vision models"
        ),
        "eight for either slab, saw scans of twelve eyes that nobody had looked at": (
            "on twelve more eyes that nobody had looked at (507 to 518)"
        ),
        "among 48 of the real scans": "and each of 48 saved ones by one.",
        "each of them six of either kind": (
            "Eight new readers a slab saw twelve pictures each, six of them saved scans."
        ),
        "The scans were those that this command wrote with its defaults until 31 December": (
            "with their scans as `octa_dataset OUT --eyes 507-518` writes them"
        ),
        "In neither slab do they pass for real ones.": "*Neither slab passes.*",
        "called 25 of 48 scans of the model real and 29 of 48 real ones": (
            "| deep | 25 of 48 | 29 of 48 |"
        ),
        "called 47 of 48 scans of the model real and 13 of 48 real ones": (
            "| superficial | 47 of 48 | 13 of 48 |"
        ),
        "all 25 calls came from the five readers who were shown a scan with the trace of a "
        "blink, which they took for the mark of a real one": (
            "*The five who were shown one of these scans, or both,* all took the band of lost "
            "lines or the empty strip for the mark of a real one. They called 25 of 30 "
            "simulated scans real"
        ),
        "the three others had every picture right": (
            "*The three who saw neither* had every pair right and called none of 18 simulated "
            "scans real"
        ),
        "Without a blink, on twelve other eyes, sixteen readers called none of 64 deep scans of "
        "the model real and all of 64 real ones.": (
            "they called none of 64 simulated scans real and all of 64 saved ones."
        ),
        "every eye has a deep bed with numbers of its own and `plex_3mm_export` has 39 of its "
        "numbers set anew": (
            "30 numbers of the deep bed are drawn anew for every eye, one of two values each "
            "([model.md](model.md), section 12.15), and 39 numbers of `plex_3mm_export` were "
            "set anew"
        ),
        "sixteen new readers called 12 of 64 deep ones real, and 59 of 64 real ones": (
            "| deep, with both changes | 16 | 12 of 64 | 59 of 64 |"
        ),
        "eight readers 11 of 32 superficial ones, and 25 of 32 real ones": (
            "| superficial, with both changes | 8 | 11 of 32 | 25 of 32 |"
        ),
        "they took the one for the other": (
            "In the superficial slab four readers held every simulated scan for the more real, "
            "and the four others leaned that way."
        ),
        "No human grader has seen such pictures": "No human grader has seen the pictures.",
    }.items():
        assert in_the_readme in said, in_the_readme
        assert in_the_document in reported, in_the_document
    # what sets a scan apart: the signs of the document for either slab
    of_the_document = reported[
        reported.index("What the readers name is, but for the specks, what they named") :
    ]
    deep, superficial = of_the_document.split("*Deep slab*")[1].split("*Superficial slab*")
    of_the_superficial, of_the_deep = said[
        said.index("What sets a superficial scan") :
    ].split("What sets a deep one")
    for named, in_the_readme, in_the_document in (
        (
            {
                "a joined net of fine vessels": "in those of the model: a joined net",
                "where the device shows separate short strokes with free ends": (
                    "in the saved scans: separate short strokes with free ends"
                ),
                "one closed rim about the dark middle": "one closed, scalloped rim",
                "where the device shows a frayed or broken one": (
                    "a rim about the dark middle that is frayed, broken or blurred"
                ),
                "notches along the wider vessels": "grain and notches along the wider ones",
                "faint streaks along the rows in the dark middle": (
                    "faint streaks along the rows in the dark middle"
                ),
            },
            of_the_superficial,
            superficial,
        ),
        (
            {
                "places where vessels gather that are too many, too even in distance and too "
                "complete, with spokes from all sides": (
                    "places where vessels gather, too many, too even in distance and too "
                    "complete, with spokes from all sides"
                ),
                "short kinked pieces of capillaries": "Short kinked pieces, where a capillary",
                "the same density, brightness and sharpness from corner to corner": (
                    "The same density, brightness and sharpness from corner to corner"
                ),
                "no soft grey bands where a wide vessel lies above": (
                    "No soft grey bands where a wide vessel lies above"
                ),
                "a dark middle that is large and always a long oval": (
                    "A dark middle that is large (three) and always a long oval (two)"
                ),
            },
            of_the_deep,
            deep,
        ),
    ):
        for sign, borne_by in named.items():
            assert sign in in_the_readme, sign
            assert borne_by in in_the_document, borne_by


def test_what_a_readme_says_of_the_share_of_vessels_is_what_the_document_reports() -> None:
    """The share of vessel pixels that the README gives for networks with side trees is that of
    the tables of the two sections that measured it: under the two presets of before, and under
    the one of the exports."""
    assert dataset._EXPORTS_MEASURED == "`docs/validation.md`, section 7.11,"
    assert DENSITY_WITH_SIDE_TREES == f"{dataset._DENSITY_WITH_SIDE_TREES}."
    reported = said_in("validation.md", THE_EXPORTS_READ)

    def cells(row: str) -> list[str]:
        return [cell.strip() for cell in row.split("|") if cell.strip()]

    (of_the_exports,) = re.findall(
        r"\(`density`\) \| superficial \|([\d.| ]+)\| \| whole retina \|([\d.| ]+)\| "
        r"\| deep \|([\d.| ]+)\|",
        reported,
    )
    of_three = [cells(row)[0] for row in of_the_exports]
    assert "it was {}, {} and {} in the three".format(*of_three) in DENSITY_WITH_SIDE_TREES
    (of_both,) = re.findall(
        r"\(`density`\) \| superficial \|([\d.| ]+)\| \| deep \|([\d.| ]+)\|",
        said_in("validation.md", THE_NEW_BEDS_READ),
    )
    superficial, deep = (cells(row)[1:3] for row in of_both)
    assert (
        "{} and {} in the superficial slab and {} and {} in the deep one".format(
            *superficial, *deep
        )
        in DENSITY_WITH_SIDE_TREES
    )


def test_a_data_set_of_the_look_of_the_exports_says_what_it_was_fitted_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A run may scan the same eyes with the look of printed pictures and with that of the
    exports. The README then has the paragraph of each preset, in the order of the presets,
    says that no known miss is of a picture of either, that numbers of the second are of a fit
    and how many, and how far its scans lie apart; every number that it brings to the
    randomiser is named. With the second alone nothing is said of the first but what the fit
    set it apart from."""
    Generator(monkeypatch)
    both = tmp_path / "both"
    names = ["plex_3mm_matched", "plex_3mm_export"]
    dataset.write_dataset(both, [5], names, amount=0.0)
    dataset.check_dictionary(both)
    text = (both / "README.md").read_text(encoding="utf-8")
    are_not = sentences(section(text, "What the pictures are not"))
    assert (
        "None is of a network with side trees or of a picture of `plex_3mm_matched` or of a "
        "picture of `plex_3mm_export`, and none was measured again for this data set."
        in are_not
    )
    assert are_not.endswith(
        "has what was measured on the beds, row by row, on networks without side trees. "
        f"{BESIDE_PUBLISHED_PICTURES} {BESIDE_EXPORTS} {KNOWN_OF_SIDE_TREES}"
    )
    forms = sentences(section(text, "The forms of the presets"))
    assert (
        "But for numbers of `plex_3mm_export` that are said below to be of a fit, no number of a "
        "preset is fitted for this instrument: every other one is published, derived, read or "
        "chosen on real pictures, assumed or a start value" in forms
    )
    entries = presets.EVIDENCE["plex_3mm_export"]
    of_the_first = {"gaps.power", "gaps.left", "gaps.soft", "gaps.width_px"}
    of_a_fit = {
        place for place, entry in entries.items() if entry.startswith("F: fitted, with ")
    }
    assert of_the_first < of_a_fit
    read = sum(entry[0] == "F" for entry in entries.values())
    assert (len(of_a_fit), read) == (15, 29)
    assert (
        "15 of the 29 from real pictures are of fits of the camera, by steps on nominal "
        "scans of eyes of the model with side trees: 11 of the last fit, on the medians of 73 "
        "saved scans of AROMA (doi:10.5281/zenodo.18258095, CC BY 4.0) (`docs/validation.md`, "
        "section 7.12) and 4 of the first, on those of 79 scans of the same set "
        "(`docs/validation.md`, section 7.11). They belong to those vessels, and are no "
        "measurement of the device." in forms
    )
    assert forms.count("are of fits of the camera") == 1
    device = PRESETS["plex_3mm_export"]
    brought = presets.RANDOMISER["plex_3mm_export"]
    assert list(brought) == ["signal_sd", "speckle_sd", "background_sd", "black_shift_sd"]
    spreads = [f"`display_gain_sd` = {device.display_gain_sd:g}"]
    spreads += [f"`{name}` = {value:g}" for name, value in brought.items()]
    assert (
        f"With the preset go 4 numbers of the randomiser, with which its scans were drawn in the "
        f"place of the randomiser's own: {', '.join(spreads[1:])} "
        "(`presets.plex_3mm_export.randomise` in `dataset.json`)." in forms
    )
    assert (
        f"{', '.join(spreads[:-1])} and {spreads[-1]} are spreads between scans, tried until at "
        "the amount 1 scans of eyes of the model with side trees lay nearly as far apart as 73 "
        "saved scans of AROMA (doi:10.5281/zenodo.18258095, CC BY 4.0) do "
        "(`docs/validation.md`, section 7.12). In the median over what was read their spread is "
        "0.75 of the real one in the deep slab and 0.84 of it in the superficial one. That was "
        "aimed at, and it does not hold measure by measure." in forms
    )
    reported = said_in("validation.md", BESIDE_THE_SAVED_SCANS)
    assert (
        "is 0.75 of that between the saved ones in the median of the measures of the deep slab "
        "and 0.84 of it in that of the superficial one" in reported
    )
    assert "`plex_3mm_matched` has `clusters` of the noise" in forms
    of_the_exports = the_forms_that_are_on(device)
    assert f"- `plex_3mm_export` has {of_the_exports}." in forms
    assert "`removal_loss` = 0.62" in of_the_exports
    assert "`removal_grey` = 0.0227 V" in of_the_exports

    alone = tmp_path / "alone"
    dataset.write_dataset(alone, [5], names[1:], amount=0.0)
    of_one = sentences(
        section(
            (alone / "README.md").read_text(encoding="utf-8"), "What the pictures are not"
        )
    )
    assert of_one.endswith(
        f"on networks without side trees. {BESIDE_EXPORTS} {KNOWN_OF_SIDE_TREES}"
    )
    assert OF_THE_PUBLISHED_PICTURES not in of_one
    # and an eye of the older bed has neither paragraph
    older = tmp_path / "older"
    dataset.write_dataset(
        older, [5], names, amount=0.0, params={"capillaries": {"side_trees": 0}}
    )
    of_older = sentences((older / "README.md").read_text(encoding="utf-8"))
    assert dataset._BESIDE_EXPORTS not in of_older
    assert OF_THE_PUBLISHED_PICTURES not in of_older
    # of which it says that the numbers of both presets were set for other vessels
    of_both = FOR_OTHER_VESSELS.format(joined(names), "2 scenes", "them have")
    assert of_older.count(of_both) == 1
    assert "for such vessels these numbers were not set" not in sentences(text) + of_one

    # a run that replaces numbers of the preset: the paragraph says so
    other = tmp_path / "other"
    of_its_own = {"display": {"white": 0.6}, "beam_fwhm_um": 12.0}
    dataset.write_dataset(
        other, [5], names[1:], amount=0.0, params={"presets": {names[1]: of_its_own}}
    )
    are_not = sentences(
        section(
            (other / "README.md").read_text(encoding="utf-8"), "What the pictures are not"
        )
    )
    assert are_not.endswith(
        f"{BESIDE_EXPORTS} All of that is of `plex_3mm_export` as the package holds it, and the "
        f"params of this run replaced `beam_fwhm_um` and `display.white`. {KNOWN_OF_SIDE_TREES}"
    )


def test_a_readme_says_how_the_spreads_of_the_exports_were_set_and_which_a_run_replaced(
    tmp_path: Path,
) -> None:
    """Five spreads between scans of ``plex_3mm_export`` were tried together until its scans
    lay about as far apart as the real ones: the section on the presets says so and how near
    they came. Where the params of a run replace some of them, it names those that are left and
    says that how far the scans of the run lie apart was not read, and where they replace all,
    nothing. How many numbers are of the fit is of those that the run left, and with all of
    them replaced no number is said to be of one. The spread of its black follows from no
    black, so another black of the display is no matter for it, as it is for that of
    ``plex_3mm_matched``."""
    runs = iter(range(100))
    export = "plex_3mm_export"

    def said_of(params: dict[str, Any]) -> str:
        out = tmp_path / str(next(runs))
        job = begun(out, [1], None, presets=[export], params=params)
        closed = types.SimpleNamespace(settings=job.run.settings, rows=[])
        return sentences("\n".join(dataset._of_the_forms(closed)))

    five = {"display_gain_sd": PRESETS[export].display_gain_sd, **presets.RANDOMISER[export]}
    assert len(five) == 5
    tried = (
        "between scans, tried until at the amount 1 scans of eyes of the model with side trees "
        f"lay nearly as far apart as 73 saved scans of {AROMA} do (`docs/validation.md`, section "
        "7.12)"
    )
    how_near = "their spread is 0.75 of the real one in the deep slab"
    not_read = "how far its own scans lie apart was not read"

    plain = said_of({})
    listed = [f"`{name}` = {value:g}" for name, value in five.items()]
    assert f"{', '.join(listed[:-1])} and {listed[-1]} are spreads {tried}." in plain
    assert how_near in plain and not_read not in plain
    # one of the preset and one of the randomiser replaced
    some = said_of(
        {"presets": {export: {"display_gain_sd": 0.2}}, "randomise": {"speckle_sd": 0.1}}
    )
    left = [f"`{name}` = {five[name]:g}" for name in list(five)[1:] if name != "speckle_sd"]
    assert (
        f"{left[0]}, {left[1]} and {left[2]} are spreads {tried}, together with others that this "
        "run replaced: how far its own scans lie apart was not read." in some
    )
    assert how_near not in some
    # one that is left, and none
    of_the_randomiser = {
        name: value / 2 for name, value in presets.RANDOMISER[export].items()
    }
    assert f"{listed[0]} is a spread {tried}, together" in said_of(
        {"randomise": of_the_randomiser}
    )
    none = said_of(
        {"presets": {export: {"display_gain_sd": 0.2}}, "randomise": of_the_randomiser}
    )
    assert "tried until at the amount 1" not in none and not_read not in none

    # the numbers of the fit that a run leaves
    of_the_fit = {
        place
        for place, entry in presets.EVIDENCE[export].items()
        if "other numbers of the camera together" in entry
    }
    assert "15 of the 29 from real pictures are of fits of the camera" in plain
    of_another_black = said_of({"presets": {export: {"display": {"black": 0.0}}}})
    # the black is a start value of the last setting, and none of the fit
    assert "15 of the 29 from real pictures are of fits of the camera" in of_another_black
    assert "`black_shift_sd` follows from the black" not in of_another_black
    as_it_is = begun(tmp_path / "plain", [1], None, presets=[export], params={})
    fields = json.loads(json.dumps(as_it_is.run.settings["presets"][export]["fields"]))
    replaced: dict[Any, Any] = {}
    for place in sorted(of_the_fit):
        parts = [int(part) if part.isdigit() else part for part in place.split(".")]
        value, into = fields, replaced
        for part in parts:
            value = value[part]
        for part in parts[:-1]:
            into = into.setdefault(part, {})
        into[parts[-1]] = value
    without = said_of({"presets": {export: replaced}})
    assert "of fits of the camera" not in without
    assert "No number of a preset is fitted for this instrument: every one is" in without


def test_a_run_that_grows_its_eyes_with_side_trees_writes_a_data_set_that_says_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A run that grows its eyes builds their fields with side trees unless its params say
    otherwise, by the command and by the function: the section of the capillary beds is
    asked of the door of the parameters of a field before an eye is grown, the plan and
    the network of every scene are asked with the parameter, and the data set says what
    it holds. A stand-in in the place of the generator gives the networks here, each
    with the key of its description under which the capillary model of the package says
    that a field was built with side trees.

    The column ``side_trees`` of the scans is true, the row of a scan holds the entry of
    the description under ``network``, and ``dataset.json`` counts the scenes. What a
    field says of its trees is of the field, so the scans of an eye in two fields still
    describe one eye. The README says that the networks of all scenes were built with
    side trees, as their descriptions say, what side trees are, that the command grows an
    eye so and with which layers, where the data set says it, by which rule such a network
    draws the vessels of its eye, the section of the document that says what the numbers
    rest on and what is not known of such a field, that pictures of such eyes were held
    against published ones under another preset than that of this run, what a
    piece of a side tree is in the labels and in the truth with the lengths of the kinds
    from the rows of the scenes, and that what was measured on networks of the capillary
    model was measured without side trees.
    The numbers of which the document speaks are the model's own: where the params of a
    run give numbers of the side trees, of the lines or of the crowns, the README names
    those numbers and says of whose values the document speaks, and a run whose params
    give none has no such sentence."""
    generator = Generator(monkeypatch)
    asked = ["--presets", "angiovue_3mm", "--fields", "fovea,0.2,0.1", "--amount", "0"]
    out = tmp_path / "out"

    result = CliRunner().invoke(
        dataset.main,
        [str(out), "--eyes", "5,6", *asked, "--params", str(a_params_file(tmp_path, SMALL))],
    )

    assert result.exit_code == 0, result.output
    dataset.check_dictionary(out)
    assert generator.checked == [GROWN_BEDS]
    plans = [entry for entry in generator.asked if entry[0] == "eye_plan"]
    assert len(plans) == 2 and all(plan[2] == GROWN_BEDS for plan in plans)
    scans = pd.read_parquet(out / "scans.parquet")
    assert len(scans) == 4 and scans["side_trees"].dtype == bool
    assert scans["side_trees"].tolist() == [True] * 4
    assert (
        list(scans.columns).index("side_trees")
        == list(scans.columns).index("flow_solved") + 1
    )
    entries = []
    for scan in scans["id"]:
        row = read_json(out / "scans" / f"{scan}.json")
        described = read_json(out / "networks" / f"{row['scene']}.json")
        assert row["side_trees"] is True
        assert row["network"]["side_trees"] == described["side_trees"]
        assert described["side_trees"]["trees_of_the_box"] == "by the node"
        entries.append(row["network"]["side_trees"])
    assert len({tuple(entry["field"]["about"]) for entry in entries}) == 4
    assert list(pd.read_parquet(out / "eyes.parquet")["scenes"]) == [2, 2]
    said = read_json(out / "dataset.json")
    assert said["networks"] == {
        "given": False,
        "legacy": False,
        "flow": False,
        "drawn": [{"rule": "stems with side trees"}],
        "scenes_with_side_trees": 4,
    }
    assert said["params"] == {**SMALL, "capillaries": GROWN_BEDS}

    text = (out / "README.md").read_text(encoding="utf-8")
    readme = sentences(text)
    built = (
        "The networks of all 4 scenes of this data set were built with side trees, as "
        "their descriptions say"
    )
    assert (
        sentences(section(text, "What the pictures are"))
        .split(" Half of all real")[0]
        .endswith(
            f"{built}: {SIDE_TREES_ARE}. {GROWN_WITH_SIDE_TREES} {IN_SCANS_AND_DESCRIPTIONS}"
        )
    )
    assert (
        "ran with the defaults of the package, and with side trees (below). "
        f"{DRAWN_UNDER_SIDE_TREES} The row of a scan "
        "in `scans/`" in readme
    )
    assert "That is known by the key" not in readme
    assert "With which numbers a network that was given" not in readme
    are_not = sentences(section(text, "What the pictures are not"))
    assert are_not.endswith(
        "`docs/validation.md`, section 3.9, has what was measured on the beds, row by row, "
        f"on networks without side trees. {KNOWN_OF_SIDE_TREES} {READ_UNDER_ANOTHER_PRESET}"
    )
    assert are_not.count("22. Under plex_3mm the deep slab") == 1
    assert "None is of a network with side trees, and none was measured again" in are_not
    assert OF_THE_PUBLISHED_PICTURES not in are_not
    assert len(dataset.KNOWN_MISSES) == 22
    of_scenes = scene_rows(out)
    artery, vein, capillary, share = lengths_by_kind(of_scenes)
    assert artery > 0.0 and capillary > 0.0 and vein == 0.0
    assert (
        f"These are two things. {A_PIECE_OF_A_SIDE_TREE} {ONLY_WHAT_IS_LAID_BETWEEN} Over "
        "the fields of the 4 scenes with side trees, each kind "
        f"drawn by itself, the arteries are {artery:,.1f} mm long, the veins {vein:,.1f} mm "
        f"and the capillaries {capillary:,.1f} mm: {share:.1f} % of the length "
        f"is {EVERY_ARTERIOLE_AND_VENULE} {NO_RULE_OF_A_LABEL}"
        in sentences(section(text, "The labels"))
    )
    of_depth = of_the_truth(out)
    assert (
        "every drawn artery and vein has bed 1, wherever it lies. So has every piece of a "
        "side tree." in of_depth
    )
    assert (
        "they are not an artery and a vein. In these counts a side tree is an artery or a "
        "vein that is not drawn, and its first stretch is not counted inside the drawn "
        "vessel that it leaves." in of_depth
    )
    assert "no crossing of a capillary and none of a side tree is listed" in of_depth
    assert sentences(section(text, "The flow")).endswith(
        "`docs/validation.md`, section 7.8, has the measurement row by row). Those networks "
        "had no side trees; the networks of all 4 scenes of this data set have them. "
        f"{DENSITY_WITH_SIDE_TREES}"
    )
    assert (
        sentences(section(text, "The fields"))
        .split(" A real picture is not")[0]
        .endswith(
            "nothing of it was held against a real one. The networks of that report had no "
            "side trees."
        )
    )
    assert sentences(section(text, "What the pictures have seen of test data")).endswith(
        "and not on OCTA-500. That is said of the beds without side trees. The numbers of "
        "the side trees and of the beds in lines were chosen on published pictures of five "
        "eyes, none of them of a label set (`docs/validation.md`, section 7.9), and forty-one "
        "of these numbers were set anew beside 73 saved scans of AROMA, none of them one of the "
        "30 that are kept back for a check (`docs/validation.md`, section 7.12)."
    )
    # and no other paragraph of it speaks of side trees
    assert len(with_side_trees_in(text)) == 11

    # by the function, the same data set; and one eye in one field, in the singular
    by_function = tmp_path / "by_function"
    dataset.write_dataset(
        by_function, [5, 6], ["angiovue_3mm"], ["fovea", (0.2, 0.1)], amount=0.0, params=SMALL
    )
    same_data_set(out, by_function)
    one = tmp_path / "one"
    dataset.write_dataset(one, [5], amount=0.0, **ASKED)
    of_one = sentences((one / "README.md").read_text(encoding="utf-8"))
    assert (
        "The network of the one scene of this data set was built with side trees, as its "
        f"description says: {SIDE_TREES_ARE}." in of_one
    )
    assert "Over the field of the one scene with side trees, each kind drawn by" in of_one
    assert (
        "had no side trees; the network of the one scene of this data set has them" in of_one
    )
    assert "The params of the run give" not in readme + of_one

    # where the params of a run give numbers of the side trees, of the lines or of the
    # crowns, the README names those, in the order of their names, and says of whose values
    # the documents speak; another parameter of the beds is not named. The names are
    # found by how they begin, which finds every number of a field with side trees, those
    # that stand between the switch and the bed of the nerve fibre layer, and not the switch
    numbers = [
        name
        for name in of_the_package.PARAMS
        if name.startswith(dataset._NUMBERS_OF_SIDE_TREES)
    ]
    names = list(of_the_package.PARAMS)
    of_such_a_field = names[names.index("side_trees") + 1 : names.index("rpc_spacing_um")]
    assert numbers == of_such_a_field and "side_trees" not in numbers and len(numbers) > 200
    assert {"side_tree_widest", "line_left_out", "crown_long"} <= set(numbers)
    own = {"side_tree_widest": 4.0, "halo": 1.9, "line_left_out": 0.0}
    with_numbers = tmp_path / "with_numbers"
    dataset.write_dataset(
        with_numbers,
        [5],
        amount=0.0,
        **{**ASKED, "params": {**SMALL, "capillaries": own}},
    )
    in_force = {**GROWN_BEDS, **own}
    assert generator.checked[-1] == in_force
    assert read_json(with_numbers / "dataset.json")["params"]["capillaries"] == in_force
    of_numbers = (with_numbers / "README.md").read_text(encoding="utf-8")
    assert sentences(section(of_numbers, "What the pictures are not")).endswith(
        f"{KNOWN_OF_SIDE_TREES} {READ_UNDER_ANOTHER_PRESET} The params of the run give "
        "`line_left_out` and `side_tree_widest` of those numbers: what the documents say "
        "of them is of the model's own values."
    )
    assert "--params PARAMS_FILE" in of_numbers
    assert len(with_side_trees_in(of_numbers)) == 10

    # the scene of an eye in memory, by the same way: where the params give layers, they
    # are asked with the parameters of the beds, which say that the eye has side trees,
    # and where they give none the plan makes the layers of its eye by itself
    of_beds = GROWN_BEDS
    for of_layers in ({}, {"zone_cap": 1.0}):
        generator.asked.clear()
        dataset.scene_of(5, "fovea", SMALL_DEVICE, params={"layers": of_layers})
        layers = [entry for entry in generator.asked if entry[0] == "eye_layers"]
        plans = [entry for entry in generator.asked if entry[0] == "eye_plan"]
        assert layers == ([("eye_layers", 5, of_layers, of_beds)] if of_layers else [])
        given = {"layers": "layers"} if of_layers else {}
        assert plans == [("eye_plan", 5, of_beds, given)]


def test_a_data_set_of_given_networks_says_which_were_built_with_side_trees(
    tmp_path: Path,
) -> None:
    """A run that is given networks takes a network whose description says that it was
    built with side trees, under the key ``side_trees`` which the capillary model of
    the package writes, as it takes any other. The data set then says which of its
    networks have side trees, as far as their descriptions say: the column of the scans
    marks the scans of those scenes and no others, the row of such a scan holds the
    entry of the description, ``dataset.json`` counts the scenes, and the README says
    that so many of its scenes have such a network, by what alone a network is known as
    one, that it is for the description of a network to say with which numbers it was
    built, and, since the rows of the scenes say it, how long the arteries, the veins and
    the capillaries are in the scenes with side trees and what share of the length
    arteries and veins have in the scenes without. Scenes are counted, not scans: the
    data set has two scans a scene.

    Two scenes of one eye show the same vessels, so the networks of one eye are of one
    kind. An eye in two fields whose two networks both have side trees is one eye,
    though what each network says of its trees is of its field. An eye of which one
    network has the key and another has not is refused before anything is written, by
    the function and by the command, by the eye and the two networks; and the closing
    step refuses the scans of such an eye, since several commands may fill one
    directory. The key counts only as what the capillary model writes under it, a
    mapping that is not empty: a description whose key holds false, nothing, 0, an empty
    mapping or text is refused by the name of the network before anything is written,
    for a network of the format and for one of before it, and for the scene of such a
    network.

    A network of before the exchange format with the key is taken as well: its pieces
    keep their kinds and lose their roles and their strands, and the README says of a
    piece of a side tree what the kinds give."""
    given = tmp_path / "networks"
    given.mkdir()
    nodes, segments, meta, grid = as_format(forked_tree())
    assert "side_trees" not in meta

    def save(name: str, seed: int, pieces: int | None) -> None:
        """The tree as the network of an eye, built with side trees where a number of
        pieces is given, which the entry of its description then counts."""
        described = {**meta, "seed": seed}
        if pieces is not None:
            described["side_trees"] = {
                "trees_of_the_box": "by the node",
                "field": {"pieces_saved": pieces},
            }
        interchange.save(given / name, nodes, segments, described, grid)

    # eye 3 without side trees and the eyes 4 and 5 with them; eye 5 with them in a
    # second field as well, where its network says another thing of its trees; and the
    # eyes 6 and 7 in two fields, one network with side trees and one without
    for name, seed, pieces in (
        ("e00003_ffovea", 3, None),
        ("e00003_fc+0100_-0050", 3, None),
        ("e00004_ffovea", 44, 7),
        ("e00005_ffovea", 45, 9),
        ("e00005_fc+0100_-0050", 45, 11),
        ("e00006_ffovea", 46, 5),
        ("e00006_fc+0100_-0050", 46, None),
        ("e00007_ffovea", 47, None),
        ("e00007_fc+0100_-0050", 47, 6),
    ):
        save(name, seed, pieces)
    two_fields = ["fovea", (0.1, -0.05)]
    out = written(tmp_path / "out", [3, 4, 5], given, amount=0.0, scans_per_scene=2)

    dataset.check_dictionary(out)
    scans = pd.read_parquet(out / "scans.parquet")
    assert len(scans) == 6 and scans["scan"].tolist() == [0, 1] * 3
    assert scans.groupby("eye")["side_trees"].agg(list).to_dict() == {
        3: [False, False],
        4: [True, True],
        5: [True, True],
    }
    for eye, pieces in ((3, None), (4, 7), (5, 9)):
        for scan in scan_ids([eye], 2):
            row = read_json(out / "scans" / f"{scan}.json")
            assert row["side_trees"] is (pieces is not None)
            if pieces is None:
                assert "side_trees" not in row["network"]
            else:
                assert row["network"]["side_trees"]["field"] == {"pieces_saved": pieces}
        described = read_json(out / "networks" / f"e{eye:05d}_ffovea_p0.json")
        assert ("side_trees" in described) is (pieces is not None)
    # the scenes are counted, of which there are three with six scans: two scenes have
    # side trees, with four scans
    said = read_json(out / "dataset.json")
    assert said["networks"]["scenes_with_side_trees"] == 2 and said["networks"]["given"]
    assert int(scans["side_trees"].sum()) == 4 and len(scene_rows(out)) == 3
    text = (out / "README.md").read_text(encoding="utf-8")
    built = (
        "The networks of 2 of the 3 scenes of this data set were built with side trees, as "
        "their descriptions say"
    )
    assert "of the 3 scenes of this data set" in sentences(text)
    assert not re.search(r"\b[013-9]\d* of the 3 scenes", sentences(text))
    assert (
        sentences(section(text, "What the pictures are"))
        .split(" Half of all real")[0]
        .endswith(
            f"{built}: {SIDE_TREES_ARE}. {KNOWN_BY_ITS_KEY} {IN_SCANS_AND_DESCRIPTIONS}"
        )
    )
    assert "The command grows an eye so" not in sentences(text)
    assert "The params of the run give" not in sentences(text)
    are_not = sentences(section(text, "What the pictures are not"))
    assert are_not.endswith(
        f"{dataset.KNOWN_MISSES[-1]} {KNOWN_OF_SIDE_TREES} {READ_UNDER_ANOTHER_PRESET} "
        f"{NUMBERS_OF_GIVEN_NETWORKS}"
    )
    of_scenes = {scene["eye"]: scene for scene in scene_rows(out)}
    artery, vein, capillary, share = lengths_by_kind([of_scenes[4], of_scenes[5]])
    *_, of_the_other = lengths_by_kind([of_scenes[3]])
    assert (
        f"{A_PIECE_OF_A_SIDE_TREE} {ONLY_WHAT_IS_LAID_BETWEEN} Over the fields of the 2 "
        "scenes with side trees, each kind "
        f"drawn by itself, the arteries are {artery:,.1f} mm long, the veins {vein:,.1f} mm "
        f"and the capillaries {capillary:,.1f} mm: {share:.1f} % of the length "
        f"is {EVERY_ARTERIOLE_AND_VENULE} Over the field of the 1 scene whose "
        f"network has no side trees that share is {of_the_other:.1f} %. {NO_RULE_OF_A_LABEL}"
        in sentences(section(text, "The labels"))
    )
    assert sentences(section(text, "The flow")).endswith(
        "The slabs are then fuller than real ones, as was found on networks without side "
        "trees."
    )
    # the number of the clause on the label of the large vessels is that of its record,
    # and the clause stands where the data set has that label under the record of the
    # package: not where the params of the run changed the record, of which nothing of
    # the kind is known, nor where the slab of the policy is not rendered. It says whose
    # numbers it is of, the model's own: the params of a run can make the side trees
    # narrower, and the clause is to be true of every run that it stands in
    assert labels.POLICIES["policy_large"].lumen_um == 18.2
    assert dataset._CALIBRATED_POLICY == "policy_large"
    without_the_clause = (
        "and in every policy that takes arteries and veins of its lumen. A piece of a crown "
        "is a venule of the deep bed"
    )
    another_cut = {"policy_large": {"lumen_um": 25.0, "tag": "tried"}}
    for name, more in (
        ("another_cut", {"params": {**SMALL, "labels": another_cut}}),
        ("no_such_slab", {"slabs": ["superficial", "deep"]}),
    ):
        other = written(tmp_path / name, [4], given, amount=0.0, **more)
        of_labels = sentences(
            section((other / "README.md").read_text(encoding="utf-8"), "The labels")
        )
        assert "A piece of a side tree is an arteriole or a venule" in of_labels, name
        assert without_the_clause in of_labels, name
        assert "which the widest side trees reach" not in of_labels, name
    assert without_the_clause not in sentences(section(text, "The labels"))

    # one eye in two fields whose two networks have side trees is one eye: what a
    # network says of its trees is of its field, and the two say other things
    second = written(tmp_path / "second", [5], given, amount=0.0, fields=two_fields)
    assert list(pd.read_parquet(second / "eyes.parquet")["scenes"]) == [2]
    in_two_fields = pd.read_parquet(second / "scans.parquet").set_index("field")
    assert in_two_fields["side_trees"].to_dict() == {"fovea": True, "c+0100_-0050": True}
    counted = {
        row["field"]: row["network"]["side_trees"]["field"]["pieces_saved"]
        for row in (read_json(path) for path in sorted((second / "scans").iterdir()))
    }
    assert counted == {"fovea": 9, "c+0100_-0050": 11}
    assert read_json(second / "dataset.json")["networks"]["scenes_with_side_trees"] == 2
    of_second = sentences((second / "README.md").read_text(encoding="utf-8"))
    assert (
        "The networks of all 2 scenes of this data set were built with side trees, as "
        "their descriptions say" in of_second
    )
    assert "Two scenes of one eye show the same vessels" in of_second
    # the closing step refuses the scans of an eye of both kinds, which several commands
    # can leave in one directory: a copy in which the row of one scan says that its
    # network was built without side trees
    mixed = a_copy(second, tmp_path)
    path = mixed / "scans" / "e00005_fc+0100_-0050_p0_s000.json"
    row = read_json(path)
    without_them = {name: entry for name, entry in row["network"].items()}
    del without_them["side_trees"]
    path.write_text(
        json.dumps({**row, "side_trees": False, "network": without_them}), encoding="utf-8"
    )
    with pytest.raises(DatasetError) as not_closed:
        dataset.finish_dataset(mixed)
    assert sentences(str(not_closed.value)) == (
        "The scans of eye 5 are of networks of both kinds: 'e00005_ffovea_p0_s000' of a "
        "network that was built with side trees, as the rows of the scans say "
        "(`side_trees`), and 'e00005_fc+0100_-0050_p0_s000' of one that was built without "
        f"them. {THE_NETWORKS_OF_ONE_EYE}"
    )
    assert not (mixed / "README.md").exists()
    path.write_bytes((second / "scans" / path.name).read_bytes())
    dataset.finish_dataset(mixed)
    assert files_of(mixed) == files_of(second)

    # two scenes of two eyes in a field away from the fovea, one with side trees: 1 of 2
    one_of_two = written(
        tmp_path / "one_of_two", [3, 5], given, amount=0.0, fields=[(0.1, -0.05)]
    )
    assert pd.read_parquet(one_of_two / "scans.parquet")["side_trees"].tolist() == [
        False,
        True,
    ]
    of_two = sentences((one_of_two / "README.md").read_text(encoding="utf-8"))
    assert (
        "The network of 1 of the 2 scenes of this data set was built with side trees, as "
        "its description says" in of_two
    )
    assert "Over the field of the one scene with side trees, each kind drawn by" in of_two
    assert "The networks of that report had no side trees." in of_two
    # by the command, the same data set
    by_command = tmp_path / "by_command"
    of_a_run = ["--presets", "angiovue_3mm", "--amount", "0"]
    of_a_run += ["--params", str(a_params_file(tmp_path, SMALL))]
    asked = [*of_a_run, "--networks", str(given), "--fields", "fovea"]
    runner = CliRunner()
    result = runner.invoke(
        dataset.main, [str(by_command), "--eyes", "3-5", *asked, "--scans-per-scene", "2"]
    )
    assert result.exit_code == 0, result.output
    same_data_set(by_command, out)
    shown = sentences(runner.invoke(dataset.main, ["--help"]).output)
    assert (
        "A network that was built with side trees is taken as any other, and the data set "
        "says which of its scenes have one." in shown
    )

    # an eye of which one network has side trees and another has none is refused before
    # anything is written, whichever of the two the run comes to first: an error of the
    # arguments by the function and by the command, which names the eye and the two
    refused = tmp_path / "refused"
    for eye, with_them, without in (
        (6, "e00006_ffovea", "e00006_fc+0100_-0050"),
        (7, "e00007_fc+0100_-0050", "e00007_ffovea"),
    ):
        both_kinds = (
            f"Eye {eye} is given networks of both kinds: the description of the network "
            f"{with_them} has the key 'side_trees', under which a network says that it "
            f"was built with side trees, and that of the network {without} has no such "
            f"key. {THE_NETWORKS_OF_ONE_EYE}"
        )
        with pytest.raises(ValueError) as not_made:
            written(refused, [3, eye], given, amount=0.0, fields=two_fields)
        assert sentences(str(not_made.value)) == both_kinds
        assert not isinstance(not_made.value, DatasetError) and not refused.exists()
        in_two = [*of_a_run, "--networks", str(given), "--fields", "fovea,0.1,-0.05"]
        result = runner.invoke(dataset.main, [str(refused), "--eyes", f"3,{eye}", *in_two])
        assert result.exit_code == 2 and isinstance(result.exception, SystemExit)
        assert both_kinds in sentences(result.output), result.output
        assert not refused.exists()
        # in one field alone the eye is of one kind, and its scene is made
        made, described = dataset.scene_of(eye, "fovea", SMALL_DEVICE, networks=given)
        assert isinstance(made, scene.Scene) and ("side_trees" in described) is (eye == 6)

    # a network of before the exchange format with the key: taken, and marked
    older = tmp_path / "older"
    older.mkdir()
    saved_as_before_the_format(older, "e00002_ffovea", with_speed(little_eye(), np.nan))
    before_the_format = read_json(older / "e00002_ffovea.json")
    (older / "e00002_ffovea.json").write_text(
        json.dumps({**before_the_format, "side_trees": {"field": {}}}), encoding="utf-8"
    )
    old = written(tmp_path / "old", [2], older, amount=0.0, legacy_networks=True)
    assert pd.read_parquet(old / "scans.parquet")["side_trees"].tolist() == [True]
    row = read_json(old / "scans" / "e00002_ffovea_p0_s000.json")
    assert row["network"]["side_trees"] == {"field": {}}
    assert read_json(old / "dataset.json")["networks"]["scenes_with_side_trees"] == 1
    of_old = (old / "README.md").read_text(encoding="utf-8")
    assert (
        "A piece of a side tree is an arteriole or a venule of the superficial bed with the "
        "`kind` of its tree. So it is in `lumen_artery` or in `lumen_vein`, in `calibre`, "
        "and on the centre lines as an artery or a vein. A piece of a crown is a venule of "
        "the deep bed, and is in the same "
        f"labels as a vein. {ONLY_WHAT_IS_LAID_BETWEEN} {NO_RULE_OF_A_LABEL}"
        in sentences(section(of_old, "The labels"))
    )
    assert "`strand`" not in sentences(section(of_old, "The labels"))
    assert "which the widest side trees reach" not in sentences(of_old)
    assert sentences(section(of_old, "What the pictures are not")).endswith(
        f"{KNOWN_OF_SIDE_TREES} {READ_UNDER_ANOTHER_PRESET} {NUMBERS_OF_GIVEN_NETWORKS}"
    )

    # the key counts only as what the capillary model writes under it, a mapping that is
    # not empty. A description whose key holds anything else is refused by the name of
    # its network before anything is written, for a network of the format and for one of
    # before it, by the function, by the command and for the scene of such a network
    says_no, said_no_before = tmp_path / "says_no", tmp_path / "said_no_before"
    says_no.mkdir()
    said_no_before.mkdir()
    not_a_mapping = (False, None, 0, {}, "none")
    for number, held in enumerate(not_a_mapping):
        name = f"e{10 + number:05d}_ffovea"
        interchange.save(says_no / name, nodes, segments, {**meta, "side_trees": held}, grid)
        saved_as_before_the_format(said_no_before, name, with_speed(little_eye(), np.nan))
        (said_no_before / f"{name}.json").write_text(
            json.dumps({**before_the_format, "side_trees": held}), encoding="utf-8"
        )
    for number, held in enumerate(not_a_mapping):
        eye = 10 + number
        holds_no_mapping = (
            f"The description of the network e{eye:05d}_ffovea holds {held!r} under the "
            "key 'side_trees'. That key holds what the capillary model of the package "
            "writes for a field that it built with side trees, a mapping that says how "
            "its trees were grown and what became of them, and a network without side "
            "trees has no such key."
        )
        for directory, legacy in ((says_no, False), (said_no_before, True)):
            with pytest.raises(ValueError) as not_made:
                written(refused, [eye], directory, amount=0.0, legacy_networks=legacy)
            assert sentences(str(not_made.value)) == holds_no_mapping
            assert not isinstance(not_made.value, DatasetError) and not refused.exists()
        with pytest.raises(DatasetError) as no_scene:
            dataset.scene_of(eye, "fovea", SMALL_DEVICE, networks=says_no)
        assert sentences(str(no_scene.value)) == holds_no_mapping
        of_no = [*of_a_run, "--networks", str(says_no), "--fields", "fovea"]
        result = runner.invoke(dataset.main, [str(refused), "--eyes", str(eye), *of_no])
        assert result.exit_code == 2 and isinstance(result.exception, SystemExit)
        assert holds_no_mapping in sentences(result.output), result.output
        assert not refused.exists()

    # the scene of a network with side trees is built as the run builds it
    made, described = dataset.scene_of(4, "fovea", SMALL_DEVICE, networks=given)
    assert isinstance(made, scene.Scene) and "side_trees" in described


def test_a_run_grows_an_eye_with_side_trees_and_says_what_its_network_holds(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Once with the growth engine and the capillary model of the package, and nothing
    in their place: the eye of the test that grows an eye, on its coarse plexus and its
    small pattern, with side trees, which a run builds unless its params say otherwise. The fine
    mesh of the eye is made small, half axes of 2.6 and 2.4 mm about its fovea, so that
    its side trees are few: those of an eye as it is by default take 0.4 GB while they
    grow. The run grows the forest of the eye, builds the field of its scene with side
    trees and writes and closes the data set.

    Held of it: the data dictionary describes its files; the description of its network
    says that the field was built with side trees, the column of the scan is true and
    the row of the scan holds that entry; the pieces of the side trees are arterioles
    and venules of the superficial bed, with a strand and without a pathway; the truth
    file is the rule of the tubes applied to the network of the files, of one mind, with
    the numbers of its row, and the voxels whose widest piece is of a side tree have the
    kind of that tree; the labels of arteries and of veins lie over the side trees; the
    README says what the network holds, with the lengths of the kinds from the row of
    the scene; and its lines of code on the truth run as they are written. Nothing of
    the pictures is measured, and nothing here says that such a bed looks like one of a
    retina."""
    of_a_small_mesh = {**COARSE_PLEXUS, "fine_axes": [2.6, 2.4]}
    params = {"plexus": of_a_small_mesh, "presets": GROWN["presets"]}
    out = tmp_path / "out"

    dataset.write_dataset(out, [GROWN_EYE], ["plex_3mm"], ["fovea"], params=params)

    dataset.check_dictionary(out)
    (scan,) = scan_ids([GROWN_EYE], 1, number=4)
    row = read_json(out / "scans" / f"{scan}.json")
    kept = interchange.load(out / "networks" / row["scene"])
    interchange.validate(*kept)
    nodes, segments, meta, _ = kept
    # the description says that the field was built with side trees, and what became of
    # them; the data set says it of the scan, with that entry, and counts the scene
    entry = meta["side_trees"]
    assert meta["parameters"]["fields"]["side_trees"] == 1
    assert meta["drawn"]["rule"] == "stems with side trees"
    assert entry["trees_of_the_box"] == "by the node" and entry["forest"]["trees"] > 200
    assert entry["forest"]["fine_axes_mm"] == [2.6, 2.4]
    assert entry["field"]["pieces_saved"] > 500
    assert row["side_trees"] is True and row["network"]["side_trees"] == entry
    assert list(pd.read_parquet(out / "scans.parquet")["side_trees"]) == [True]
    said = read_json(out / "dataset.json")
    assert said["networks"]["scenes_with_side_trees"] == 1
    assert said["params"]["capillaries"] == GROWN_BEDS
    # the pieces of the side trees: arterioles and venules of the superficial bed by
    # their role, with the kind of their tree, a strand, no pathway and no segment of
    # the node table. A piece near its port is cut along its course, so the files hold
    # at least as many pieces of the two roles as pieces of trees were saved. The two
    # roles are found by what they are in the tables of the format, not by a name or a
    # number: the first role whose only kind is the artery, and the first whose only
    # kind is the vein, of those whose beds hold the superficial bed
    role, bed, kind = (segments[name].to_numpy() for name in ("role", "bed", "kind"))
    of_the_format = list(zip(interchange.ROLE_KINDS, interchange.ROLE_BEDS))
    of_a_bed = [
        next(
            number
            for number, (kinds, beds) in enumerate(of_the_format)
            if kinds == (vessel,) and interchange.SUPERFICIAL in beds
        )
        for vessel in (1, 2)
    ]
    assert len(set(of_a_bed)) == 2 and not set(of_a_bed) & set(interchange.TREE_ROLES)
    of_trees = np.isin(role, of_a_bed) & (bed == interchange.SUPERFICIAL)
    assert of_trees.sum() >= entry["field"]["pieces_saved"]
    assert of_trees.sum() < 1.2 * entry["field"]["pieces_saved"]
    assert set(kind[of_trees]) == {1, 2}
    assert (kind[of_trees] == np.where(role[of_trees] == of_a_bed[0], 1, 2)).all()
    assert (segments["strand"].to_numpy()[of_trees] >= 0).all()
    assert (segments["pathway"].to_numpy()[of_trees] == -1).all()
    assert (segments["tree_segment"].to_numpy()[of_trees] == -1).all()
    assert not np.isin(role[of_trees], interchange.TREE_ROLES).any()

    # the truth in depth: the rule of the tubes applied to the network of the files, of
    # one mind, with the digest and the numbers of its row
    (of_scene,) = scene_rows(out)
    prefix = of_scene["scene"]
    in_truth = arrays_of(out / "truth" / f"{prefix}.npz")
    centre = (of_scene["centre_x_mm"], of_scene["centre_y_mm"])
    again = truth.volume(*kept, centre, of_scene["field_mm"], of_scene["a_scans"])
    as_written = truth.flipped(again) if of_scene["mirrored"] else again
    assert list(as_written) == list(in_truth) == list(truth.VOLUMES["truth"])
    for name, array in in_truth.items():
        assert as_written[name].dtype == array.dtype, name
        assert np.array_equal(as_written[name], array), name
    truth.check(in_truth, segments)
    assert of_scene["truth_sha256"] == sha256_of(in_truth)
    for name, value in truth.measures(*kept, in_truth, centre, of_scene["field_mm"]).items():
        in_row = of_scene[name]
        if name in ("lumen_units_by_bed_and_layer", "voxels_drawn_and_beds_by_layer"):
            in_row = json.loads(in_row)
        assert in_row == value or (in_row is None and math.isnan(value)), name
    through = truth.through_each_other(nodes, segments, meta, centre, of_scene["field_mm"])
    assert through == {name: of_scene[name] for name in through}
    # a voxel whose widest piece is of a side tree has the kind of that tree and the
    # label of the superficial bed
    piece = in_truth["piece"]
    of_a_tree = (piece >= 0) & of_trees[np.maximum(piece, 0)]
    assert of_a_tree.sum() > 1000
    assert np.array_equal(in_truth["kind"][of_a_tree], kind[piece[of_a_tree]])
    assert set(np.unique(in_truth["kind"][of_a_tree])) == {1, 2}
    assert (in_truth["bed"][of_a_tree] == interchange.SUPERFICIAL).all()

    # the labels of arteries and of veins lie over the side trees: at the pixel that
    # holds the middle of a piece of a tree, by the formula of the README for the place
    # of a pixel, the label of its kind is above 0
    assert row["a_scans_displaced"] == 0
    in_labels = arrays_of(out / "labels" / f"{scan}.npz")
    a, b = (segments[name].to_numpy() for name in ("a", "b"))
    middle = (nodes[["x", "y"]].to_numpy()[a] + nodes[["x", "y"]].to_numpy()[b]) / 2.0
    step_mm, half = row["pixel_um"] / 1000.0, row["field_mm"] / 2.0
    across = middle[:, 0] - row["centre_x_mm"]
    column = np.floor(((-across if row["mirrored"] else across) + half) / step_mm).astype(int)
    line = np.floor((row["centre_y_mm"] + half - middle[:, 1]) / step_mm).astype(int)
    inside = (column >= 0) & (column < row["pixels"]) & (line >= 0) & (line < row["pixels"])
    for code, name in ((1, "lumen_artery"), (2, "lumen_vein")):
        of_kind = of_trees & (kind == code) & inside
        assert of_kind.any(), name
        assert (in_labels[name][line[of_kind], column[of_kind]] > 0).all(), name
    # the widest of them in the picture has its lumen in the calibre there
    widest = 2000.0 * segments["radius"].to_numpy()[of_trees & inside].max()
    most = of_the_package.PARAMS["side_tree_widest"] * meta["traits"]["lumen"]
    assert 10.0 < widest < most and in_labels["calibre"].max() > widest * (1.0 - 1e-6)

    # what the README says of it, as it is written
    text = (out / "README.md").read_text(encoding="utf-8")
    built = (
        "The network of the one scene of this data set was built with side trees, as its "
        "description says"
    )
    assert (
        sentences(section(text, "What the pictures are"))
        .split(" Half of all real")[0]
        .endswith(
            "under `provenance`. "
            f"{built}: {SIDE_TREES_ARE}. {GROWN_WITH_SIDE_TREES} {IN_SCANS_AND_DESCRIPTIONS}"
        )
    )
    assert (
        "but for the values that the params of the run give for the growth engine "
        "(`plexus`), which `dataset.json` holds "
        f"under `params`. {DRAWN_UNDER_SIDE_TREES} The row of a "
        "scan in `scans/`" in sentences(text)
    )
    # how far the drawn vessels are moved is in the record of the rule and, for the corners at
    # the branches, in that of the trees, to which the README sends its reader; a node of a row
    # of the node table does not stand at its place
    winds = meta["drawn"]["meander"]
    assert winds["farthest_mm"] > 0.02 and winds["greatest_change"] > 0.0
    assert row["network"]["drawn"] == meta["drawn"]
    corners = row["network"]["side_trees"]["corners"]
    assert corners == meta["side_trees"]["corners"] and corners["farthest_mm"] > 0.0
    # and they are the layers that the network was made with
    in_force = meta["parameters"]["layers"]["parameters"]
    defaults = from_a_json_file(layer_model.LAYER_PARAMS)
    assert {name: value for name, value in in_force.items() if value != defaults[name]} == (
        from_a_json_file(layer_model.SIDE_TREE_LAYERS)
    )
    assert sentences(section(text, "What the pictures are not")).endswith(
        "on networks without side trees. "
        f"{KNOWN_OF_SIDE_TREES} {READ_UNDER_PLEX} {READ_UNDER_ANOTHER_PRESET}"
    )
    artery, vein, capillary, share = lengths_by_kind([of_scene])
    assert min(artery, vein) > 0.5 and capillary > artery + vein
    assert (
        f"{A_PIECE_OF_A_SIDE_TREE} {ONLY_WHAT_IS_LAID_BETWEEN} Over the field of the one "
        "scene with side trees, each kind drawn "
        f"by itself, the arteries are {artery:,.1f} mm long, the veins {vein:,.1f} mm and "
        f"the capillaries {capillary:,.1f} mm: {share:.1f} % of the length "
        f"is {EVERY_ARTERIOLE_AND_VENULE} {NO_RULE_OF_A_LABEL}"
        in sentences(section(text, "The labels"))
    )
    assert sentences(section(text, "The flow")).endswith(
        "Those networks had no side trees; the network of the one scene of this data set "
        f"has them. {DENSITY_WITH_SIDE_TREES}"
    )
    assert len(with_side_trees_in(text)) == 10 and len(dataset.KNOWN_MISSES) == 22
    dictionary = (out / "DATA_DICTIONARY.md").read_text(encoding="utf-8")
    assert (
        "| `side_trees` | true or false |  | Whether the network of the scene" in dictionary
    )
    # the lines of code of the README on the truth run as they are written
    by_the_readme: dict[str, Any] = {}
    with monkeypatch.context() as patch:
        patch.chdir(out)
        exec("\n".join(lines_on_the_truth(out)), by_the_readme)
    assert by_the_readme["same"] and by_the_readme["scan"]["id"] == scan
    assert by_the_readme["lumen_mm3"] == pytest.approx(of_scene["lumen_mm3"], rel=1e-12)
    # a piece of a side tree has a strand, which the lines give for its voxels
    assert (by_the_readme["strand"][of_a_tree] >= 0).all()


def test_a_data_set_without_side_trees_names_them_in_one_column_and_one_entry(
    two_eyes: Path,
) -> None:
    """A data set whose networks were built without side trees names them where every
    data set does, and nowhere else: its README has no paragraph of them but the known
    misses, of which the last says on which eyes it was found; the column ``side_trees`` of
    its scans is false in every row, and the rows hold no entry of side trees under
    ``network``; ``dataset.json`` counts no scene; the data dictionary names side trees in
    the row of the column, in that of the row of a scan and in that of the column of the
    nodes that names the node table of the eye; and no other file of the data set
    holds the name."""
    readme = (two_eyes / "README.md").read_text(encoding="utf-8")
    assert not with_side_trees_in(readme) and sentences(readme).count("side trees") == 1
    scans = pd.read_parquet(two_eyes / "scans.parquet")
    assert scans["side_trees"].tolist() == [False] * 4
    assert "side_tree" not in readme
    naming = {
        place: data.count(b"side_trees")
        for place, data in files_of(two_eyes).items()
        if place != "README.md" and (b"side_tree" in data or b"side tree" in data)
    }
    in_rows = {f"scans/{scan}.json": 1 for scan in scan_ids([0, 1], 2)}
    assert set(naming) == {"DATA_DICTIONARY.md", "dataset.json", "scans.parquet", *in_rows}
    assert naming["dataset.json"] == 1 and all(naming[place] == 1 for place in in_rows)
    for scan in scan_ids([0, 1], 2):
        row = read_json(two_eyes / "scans" / f"{scan}.json")
        assert row["side_trees"] is False and "side_trees" not in row["network"]
        assert list(row).index("side_trees") == list(row).index("flow_solved") + 1
    said = read_json(two_eyes / "dataset.json")
    assert said["networks"]["scenes_with_side_trees"] == 0
    dictionary = (two_eyes / "DATA_DICTIONARY.md").read_text(encoding="utf-8")
    naming_lines = [line for line in dictionary.splitlines() if "side" in line.lower()]
    of_column, of_row = (line for line in naming_lines if "side_trees" in line)
    assert of_column == (
        "| `side_trees` | true or false |  | Whether the network of the scene was built "
        "with side trees, as its description says: true where the description has the key "
        "`side_trees`, which holds a mapping, what the capillary model of the package "
        "writes for a field that it built with side trees, the small arterioles and "
        "venules that leave the drawn vessels and branch. A network of another maker "
        "without that key is not known as one. |"
    )
    assert of_row.startswith("| `scans/<id>.json` | The row of one scan:")
    assert of_row.endswith(
        "Where the description has the key `side_trees`, that entry is under `network` as "
        "well: how the side trees of the network were grown, and what became of them in "
        "its field. |"
    )
    assert dataset.other_files()["scans/<id>.json"] in of_row
    naming_them = [line for line in dictionary.splitlines() if "side tree" in line]
    of_node = "| `tree_node` | whole number |  | The row of the node table of the eye,"
    assert [line for line in naming_them if line not in (of_column, of_row)] == [
        line for line in dictionary.splitlines() if line.startswith(of_node)
    ]
    assert len(naming_them) == 3


# What is said beside a refusal where the section of the capillary beds does not say that
# its eyes have side trees and its values are refused for them alone.
FOR_SIDE_TREES_ALONE = (
    "The section does not say 'side_trees', and a run grows its eyes with side trees unless "
    "it says 0; with side_trees 0 these values are taken."
)
BEDS_REFUSED_AT_THE_DOOR = [
    (
        {"side_trees": 1, "stems": 0},
        "Section 'capillaries' of the params: Parameter 'side_trees' of the capillary beds "
        "is 1 and parameter 'stems' is 0: side trees are built with stems only.",
    ),
    (
        {"stems": 0},
        "Section 'capillaries' of the params: Parameter 'side_trees' of the capillary beds "
        "is 1 and parameter 'stems' is 0: side trees are built with stems only. The drawn "
        "vessels of such a field are kept segments and stems, and no rule makes them of "
        f"every row of the node table. {FOR_SIDE_TREES_ALONE}",
    ),
    (
        {"halo": 0.5, "margin": 0.3},
        "('side_tree_farthest'): a field with side trees is built with a halo of at least "
        "that, so that no part of a tree whose foot lies outside the built box comes into "
        f"what is saved. {FOR_SIDE_TREES_ALONE}",
    ),
    (
        {"side_trees": 1, "tree_piece": 0.018},
        "Section 'capillaries' of the params: Parameter 'tree_piece' of the capillary beds "
        "is at most 0.017 mm where a field is built with side trees ('side_trees' 1), "
        "like 0.012; got 0.018.",
    ),
    (
        {"side_trees": 1, "halo": 0.5},
        "Section 'capillaries' of the params: Parameter 'halo' of the capillary beds is "
        "0.5 mm, and a side tree reaches up to "
        f"{of_the_package.PARAMS['side_tree_farthest']} mm from its port in a straight line "
        "('side_tree_farthest'): a field with side trees is built with a halo of at least "
        "that",
    ),
    (
        {"side_trees": 1, "side_tree_widest": 0.0},
        "Section 'capillaries' of the params: Parameter 'side_tree_widest' of the rule of "
        "the side trees is above 0; got 0.0.",
    ),
    (
        {"side_trees": 1, "line_cell": 0.0},
        "Section 'capillaries' of the params: Parameter 'line_cell' of the rule of a bed in "
        "lines is above 0; got 0.0.",
    ),
    (
        {"halo": -1.0},
        "Section 'capillaries' of the params: Parameter 'halo' of the capillary beds is a "
        "distance from 0 mm up, like 1.5; got -1.0.",
    ),
    (
        {"side_trees": 1, "halo": -0.5},
        "Section 'capillaries' of the params: Parameter 'halo' of the capillary beds is a "
        "distance from 0 mm up, like 1.5; got -0.5.",
    ),
]


@pytest.mark.parametrize("of_the_beds, said", BEDS_REFUSED_AT_THE_DOOR)
def test_a_value_with_which_no_field_is_built_is_refused_before_a_run_begins(
    tmp_path: Path, of_the_beds: dict[str, Any], said: str
) -> None:
    """The section of the capillary beds is asked of the door of the parameters of a
    field before a run that is to grow its eyes begins, with the capillary model of the
    package and with side trees or without: side trees with every row of the node table
    drawn, drawn pieces that are too long for side trees, a halo below the reach of a side
    tree, a number of the side trees, of the lines or of the crowns with which nothing is
    built and a halo below 0 are errors of the arguments, by the function, by the command
    (exit code 2) and for the scene of an eye. An eye is grown with side trees unless the
    section says otherwise: where a value is refused for them alone and the section does not
    name them, the sentence says so, and with ``side_trees`` 0 the value is taken. No eye is
    grown, nothing is written, and the directory is as it was: one that does not exist is
    not made, and an empty one stays empty."""
    params = {**GROWN, "capillaries": of_the_beds}
    out, empty = tmp_path / "out", tmp_path / "empty"
    empty.mkdir()
    grown: list[int] = []

    def no_eye(seed: int, *given: Any, **more: Any) -> None:
        grown.append(seed)
        raise AssertionError("an eye was grown before the door of the beds was asked")

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(plexus, "run", no_eye)
        for directory in (out, empty):
            with pytest.raises(ValueError, match=re.escape(said)) as refused:
                dataset.write_dataset(
                    directory, [GROWN_EYE], ["plex_3mm"], ["fovea"], params=params
                )
            assert not isinstance(refused.value, DatasetError)
        with pytest.raises(ValueError, match=re.escape(said)):
            dataset.scene_of(
                GROWN_EYE, "fovea", PRESETS["plex_3mm"], params={"capillaries": of_the_beds}
            )
        asked = [*ASKED_OF_A_GROWN_EYE, "--params", str(a_params_file(tmp_path, params))]
        for directory in (out, empty):
            result = CliRunner().invoke(dataset.main, [str(directory), *asked])
            assert result.exit_code == 2 and isinstance(result.exception, SystemExit)
            assert said in sentences(result.output), result.output
            assert (FOR_SIDE_TREES_ALONE in sentences(result.output)) == (
                FOR_SIDE_TREES_ALONE in said
            )
    assert grown == [] and not out.exists() and list(empty.iterdir()) == []
    if FOR_SIDE_TREES_ALONE in said:
        taken = dataset._of_a_grown_eye(
            dataset._sections({"capillaries": {**of_the_beds, **WITHOUT_SIDE_TREES}})
        )
        assert taken["capillaries"] == {**of_the_beds, "side_trees": 0}


def test_an_eye_or_a_field_that_cannot_be_made_stops_the_run_by_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    Generator(monkeypatch)
    out = tmp_path / "out"

    # an eye whose development the step limit of the growth engine ended
    with pytest.raises(DatasetError, match="Eye 5 is not a finished eye: .*max_steps = 100"):
        dataset.write_dataset(
            out,
            [5],
            amount=0.0,
            **{**ASKED, "params": {**SMALL, "plexus": {"max_steps": 100}}},
        )
    assert not (out / "scans").exists()
    # a field that the capillary model does not build
    with pytest.raises(
        DatasetError,
        match="Eye 5, field 'c\\+2500_\\+0000', preset 'angiovue_3mm': the field lies beyond",
    ):
        dataset.write_dataset(
            tmp_path / "far", [5], amount=0.0, **{**ASKED, "fields": [(2.5, 0.0)]}
        )


def test_an_error_of_a_build_that_is_none_of_a_value_is_handed_on(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A model of the eye that cannot compute with a value of the params, because the
    value is of another kind than the model takes, ends a run in one sentence. Where a
    run gives no value for an eye, an error of that kind is none of a value: it is a
    fault of the code, and is handed on as it is."""
    Generator(monkeypatch)

    def eye_plan(*given: Any, **more: Any) -> str:
        raise TypeError("unsupported operand")

    wiring = sys.modules["vivarium_eye_vessels.retina.wiring"]
    monkeypatch.setattr(wiring, "eye_plan", eye_plan)
    device = preset("plex_3mm", **PATTERN)

    with pytest.raises(TypeError, match="^unsupported operand$"):
        dataset.scene_of(5, "fovea", device)
    said = (
        rf"Eye 5: {OF_ANOTHER_KIND} \(unsupported operand\); the values for the eye "
        r"stand in the section 'capillaries'\."
    )
    with pytest.raises(DatasetError, match=said):
        dataset.scene_of(5, "fovea", device, params={"capillaries": {"margin": 0.5}})


# ----------------------------------------------------------------------------
# the truth in depth of a data set
# ----------------------------------------------------------------------------
def sha256_of(arrays: dict[str, np.ndarray]) -> str:
    """The digest of the arrays of a file as a recipient computes it: of the name, the
    type, the shape and the bytes of each, in the order of their names."""
    digest = hashlib.sha256()
    for name in sorted(arrays):
        array = np.ascontiguousarray(arrays[name])
        digest.update(f"{name} {array.dtype.str} {array.shape}\n".encode())
        digest.update(array.tobytes())
    return digest.hexdigest()


def moved_and_beside(shift_px: np.ndarray) -> tuple[int, int]:
    """The A-scans of a scan with a shift in a volume, and those of which a fine pixel
    was read beside the field in a volume, from the shifts of a file: the A-scan in
    row i and column j read the fine columns 4 j + x to 4 j + 3 + x and the fine rows
    4 i - y to 4 i + 3 - y."""
    x, y = shift_px[..., 0].astype(int), shift_px[..., 1].astype(int)
    side = shift_px.shape[1]
    first = 4 * np.arange(side)
    columns, rows = first[None, None, :] + x, first[None, :, None] - y
    beside = (columns < 0) | (columns + 3 > 4 * side - 1) | (rows < 0)
    beside |= rows + 3 > 4 * side - 1
    moved = (x != 0) | (y != 0)
    return int(moved.any(axis=0).sum()), int(beside.any(axis=0).sum())


def test_a_data_set_has_a_network_a_truth_and_cells_for_every_scene_and_shown_for_every_scan(
    every_preset: Path, in_depth: Path
) -> None:
    """A run with every preset, and the run on the eye in depth: every scene has the
    four files of its network, its truth file, its cells file and its row, and every
    scan its file of what it could show. Each file holds the arrays of
    ``truth.VOLUMES`` in their types, in the shapes of the depth cells and the A-scans
    of the row of the scene; the truth of every scene is of one mind; the grid numbers
    of the file are those of the row, and the place of the scene those of the rows of
    its scans; the digest of the row is that of the arrays as a recipient computes it;
    and the numbers of the rows are those of the files. The two tables of the closing
    step are the rows of the scenes and of their crossings."""
    for out, count in ((every_preset, len(PRESETS)), (in_depth, 4)):
        settings = read_json(out / "run.json")["settings"]
        assert settings["truth"] == {"written": True}
        scans = pd.read_parquet(out / "scans.parquet")
        scenes = pd.read_parquet(out / "scenes.parquet")
        rows = scene_rows(out)
        assert len(rows) == len(scenes) == count
        names = [row["scene"] for row in rows]
        assert names == list(scenes["scene"]) == sorted(scans["scene"].unique())
        assert list(scenes.columns) == [column.name for column in dataset._scene_columns()]
        for row, (_, of_table) in zip(rows, scenes.iterrows()):
            assert list(row) == [*scenes.columns, "crossing_rows"]
            assert all(of_table[column] == row[column] for column in scenes.columns)
        crossings = pd.read_parquet(out / "crossings.parquet")
        listed = [crossing for row in rows for crossing in row["crossing_rows"]]
        assert len(crossings) == len(listed) == int(scenes["crossings"].sum())
        assert list(crossings.columns) == [
            column.name for column in dataset.TABLES["crossings.parquet"][1]
        ]
        for crossing, (_, of_table) in zip(listed, crossings.iterrows()):
            for column in crossings.columns:
                same = of_table[column] == crossing[column]
                assert same or (crossing[column] is None and np.isnan(of_table[column]))
        said = read_json(out / "dataset.json")
        assert said["counts"]["scenes"] == count and "kept" not in said["networks"]

        for row in rows:
            prefix = row["scene"]
            of_device = settings["presets"][row["preset"]]["fields"]
            a, cells = row["a_scans"], row["cells"]
            assert (a, row["pixels"]) == (of_device["a_scans"], of_device["export_pixels"])
            assert (row["first_cell"], cells) == (truth.FIRST_CELL, truth.CELLS)
            assert row["run"] == read_json(out / "run.json")["digest"]
            # the network, as the exchange format reads it
            nodes, segments, _, _ = interchange.load(out / "networks" / prefix)
            assert (row["network_nodes"], row["network_segments"]) == (
                len(nodes),
                len(segments),
            )
            # the truth volume
            in_truth = arrays_of(out / "truth" / f"{prefix}.npz")
            assert list(in_truth) == list(truth.VOLUMES["truth"])
            for name, entry in truth.VOLUMES["truth"].items():
                shape = (cells, a, a) if entry["axes"] else entry["shape"]
                assert in_truth[name].dtype.name == entry["dtype"], (prefix, name)
                assert in_truth[name].shape == tuple(shape), (prefix, name)
            truth.check(in_truth, segments)
            assert in_truth["origin_mm"].tolist() == [
                row["origin_depth_mm"],
                row["origin_y_mm"],
                row["origin_x_mm"],
            ]
            assert in_truth["step_mm"].tolist() == [
                row["step_depth_mm"],
                row["step_y_mm"],
                row["step_x_mm"],
            ]
            assert (row["step_x_mm"] < 0) == row["mirrored"] and row["step_y_mm"] < 0
            assert int(in_truth["first_cell"][0]) == row["first_cell"]
            assert int(in_truth["lines"][0]) == row["lines"] == 4
            assert row["truth_sha256"] == sha256_of(in_truth)
            lumen = in_truth["lumen"]
            assert row["voxels_lumen"] == int((lumen > 0).sum()) > 500
            assert row["voxels_vessel"] == int(in_truth["vessel"].sum()) > 100
            assert row["voxels_centreline"] == int((in_truth["centreline"] >= 0).sum())
            assert row["lumen_units"] == int(lumen.sum(dtype=np.int64))
            voxel_mm3 = abs(float(np.prod(in_truth["step_mm"])))
            assert row["lumen_mm3"] == pytest.approx(
                row["lumen_units"] / 20480.0 * voxel_mm3, rel=1e-12
            )
            by_bed = json.loads(row["lumen_units_by_bed_and_layer"])
            assert np.shape(by_bed) == (5, 12)
            # the cells of the instrument, with the cells of every slab of the preset
            in_cells = arrays_of(out / "cells" / f"{prefix}.npz")
            of_slabs = [
                f"slab_{end}_{slab}"
                for slab in of_device["slabs"]
                for end in ("first", "end")
            ]
            assert list(in_cells) == ["cover", *of_slabs, "first_cell"]
            cover = in_cells["cover"]
            assert cover.dtype == np.uint8 and cover.shape == (cells, 4 * a, 4 * a)
            assert int(in_cells["first_cell"][0]) == row["first_cell"]
            for slab in of_device["slabs"]:
                first, end = in_cells[f"slab_first_{slab}"], in_cells[f"slab_end_{slab}"]
                assert first.dtype == end.dtype == np.int16
                assert first.shape == end.shape == (a, a)
                assert first.min() >= 0 and end.max() <= cells and (first <= end).all()
            covered = cover.reshape(cells, a, 4, a, 4).any(axis=(2, 4))
            assert row["voxels_truth_only"] == int(((lumen > 0) & ~covered).sum())
            assert row["voxels_cells_only"] == int((covered & (lumen == 0)).sum())
            # what every scan of the scene could show
            of_scene = scans[scans["scene"] == prefix]
            assert len(of_scene) == settings["scans_per_scene"]
            for _, scan in of_scene.iterrows():
                in_shown = arrays_of(out / "shown" / f"{scan['id']}.npz")
                assert list(in_shown) == ["shown", "shift_px", "first_cell"]
                shown, shifts = in_shown["shown"], in_shown["shift_px"]
                assert shown.dtype == np.uint8 and shown.shape == (cells, a, a)
                assert shifts.dtype == np.int8
                assert shifts.shape == (of_device["volumes"], a, a, 2)
                assert int(in_shown["first_cell"][0]) == row["first_cell"]
                assert set(np.unique(shown).tolist()) == {0, 1}
                assert scan["voxels_shown"] == int(shown.sum()) > row["voxels_vessel"] // 2
                assert (
                    scan["a_scans_displaced"],
                    scan["a_scans_beside_field"],
                ) == moved_and_beside(shifts)
                assert scan["a_scans_beside_field"] <= scan["a_scans_displaced"]
                # the place of the scene in the rows of its scans
                for column in ("eye", "field", "preset", "centre_x_mm", "centre_y_mm"):
                    assert scan[column] == row[column], column
                for column in ("field_mm", "pixels", "mirrored", "run"):
                    assert scan[column] == row[column], column
                assert (scan["network_nodes"], scan["network_segments"]) == (
                    row["network_nodes"],
                    row["network_segments"],
                )
        # the dictionary of the volumes, for a program
        of_volumes = read_json(out / "volumes.json")
        assert of_volumes["format_version"] == dataset.FORMAT_VERSION
        assert {folder: list(arrays) for folder, arrays in of_volumes["volumes"].items()} == {
            folder: list(arrays) for folder, arrays in truth.VOLUMES.items()
        }
        for folder, arrays in truth.VOLUMES.items():
            for name, entry in arrays.items():
                held = of_volumes["volumes"][folder][name]
                assert held["type"] == entry["dtype"] and held["unit"] == entry["unit"]
                assert held["codes"] == [list(code) for code in entry["codes"]]
                assert held["definition"] == entry["definition"]
        # and the README counts the scenes, in the first sentences of its section
        of_the_truth = sentences(
            section((out / "README.md").read_text(encoding="utf-8"), "The truth in depth")
        )
        assert of_the_truth.startswith(
            "For every scene this data set holds the network of its vessels (`networks/`) "
            "and a truth volume (`truth/`): for every voxel of the field how much of it "
            "is lumen, and the kind, the bed, the calibre and the piece of the widest "
            "vessel in it. The volume is drawn from the network as tubes in space, by "
            f"one rule, and from nothing else. There are {count} scenes."
        )
    # the run in depth has a left and a right eye, scans that moved and scans that did
    # not, and crossings; the other has every preset, with the slabs and volumes of each
    scenes = pd.read_parquet(in_depth / "scenes.parquet")
    assert list(scenes["mirrored"]) == [True, True, False, False]
    assert list(scenes["pixels"]) == [120, 100, 120, 100] and set(scenes["a_scans"]) == {100}
    assert set(scenes["crossings"]) == {5}
    moved = pd.read_parquet(in_depth / "scans.parquet")["a_scans_displaced"]
    assert (moved > 0).any() and (moved == 0).any()
    assert list(pd.read_parquet(every_preset / "scenes.parquet")["preset"]) == list(PRESETS)


def units_by_points(
    ends_mm: np.ndarray,
    radius_mm: np.ndarray,
    centre_mm: np.ndarray,
    pitch_mm: float,
    lines: int,
) -> int:
    """The units of lumen of one voxel by the rule, asked point by point: on each of
    its sample lines one point in the middle of every step of depth, counted when it
    lies within the lumen radius of the straight line between the two nodes of a
    piece. ``ends_mm`` are the two ends of every piece as (depth, y, x) and
    ``centre_mm`` is the centre of the voxel."""
    cell_mm = 0.005
    steps = 20480 // (lines * lines)
    across = ((np.arange(lines) + 0.5) / lines - 0.5) * pitch_mm
    depth = centre_mm[0] - cell_mm / 2.0 + (np.arange(steps) + 0.5) * cell_mm / steps
    z, y, x = np.meshgrid(depth, centre_mm[1] + across, centre_mm[2] + across, indexing="ij")
    points = np.stack([z, y, x], axis=-1).reshape(-1, 3)
    half = np.array([cell_mm, pitch_mm, pitch_mm]) / 2.0
    low = ends_mm.min(axis=1) - radius_mm[:, None]
    high = ends_mm.max(axis=1) + radius_mm[:, None]
    near = ((low <= centre_mm + half) & (high >= centre_mm - half)).all(axis=1)
    inside = np.zeros(len(points), dtype=bool)
    for (start, end), radius in zip(ends_mm[near], radius_mm[near]):
        if radius <= 0.0:
            continue
        along = end - start
        length2 = float(along @ along)
        share = np.zeros(len(points))
        if length2 > 0.0:
            share = np.clip((points - start) @ along / length2, 0.0, 1.0)
        off = points - start - share[:, None] * along
        inside |= (off * off).sum(axis=1) <= radius * radius
    return int(inside.sum())


def test_the_truth_of_a_data_set_is_the_rule_applied_to_its_network(in_depth: Path) -> None:
    """From the files of a data set alone. The truth of every scene is drawn again from
    the four files of its network and the place of its row, and is the truth file byte
    for byte, flipped for a left eye. And a sample of voxels of a left and of a right
    eye, with lumen, full of it and empty beside it, has the units of the rule asked
    point by point: a piece is every point within its lumen radius of the line between
    its two nodes, and the units of a voxel are the steps of its sample lines inside
    such a piece."""
    counted = exact = 0
    for row in scene_rows(in_depth):
        prefix = row["scene"]
        in_file = arrays_of(in_depth / "truth" / f"{prefix}.npz")
        nodes, segments, meta, grid = interchange.load(in_depth / "networks" / prefix)
        centre = (row["centre_x_mm"], row["centre_y_mm"])
        again = truth.volume(
            nodes, segments, meta, grid, centre, row["field_mm"], row["a_scans"]
        )
        as_written = truth.flipped(again) if row["mirrored"] else again
        assert list(as_written) == list(in_file)
        for name, array in in_file.items():
            assert as_written[name].dtype == array.dtype, (prefix, name)
            assert np.array_equal(as_written[name], array), (prefix, name)
        if row["mirrored"]:
            # a left eye is the eye with its columns the other way round
            assert np.array_equal(in_file["lumen"], again["lumen"][:, :, ::-1])
            assert not np.array_equal(in_file["lumen"], again["lumen"])
        if row["preset"] != "plex_3mm":
            continue
        # the rule, point by point, on the tables as the files hold them
        places = nodes[["depth", "y", "x"]].to_numpy()
        ends = places[segments[["a", "b"]].to_numpy()]
        radius = segments["radius"].to_numpy()
        lumen = in_file["lumen"]
        has = lumen > 0
        beside = np.zeros_like(has)
        beside[:, 1:, :] |= has[:, :-1, :]
        beside[:, :, 1:] |= has[:, :, :-1]
        beside[1:, :, :] |= has[:-1, :, :]
        rng = np.random.default_rng(5)
        sample = []
        for chosen, most in (
            (has & (lumen < 20480), 24),
            (lumen == 20480, 6),
            (beside & ~has, 6),
        ):
            voxels = np.argwhere(chosen)
            assert len(voxels) >= most, prefix
            sample += voxels[rng.choice(len(voxels), most, replace=False)].tolist()
        for k, i, j in sample:
            centre_mm = in_file["origin_mm"] + np.array([k, i, j]) * in_file["step_mm"]
            units = units_by_points(ends, radius, centre_mm, row["pitch_um"] / 1000.0, 4)
            # a point within a last digit of a wall can fall to either side
            assert abs(units - int(lumen[k, i, j])) <= 4, (prefix, k, i, j, units)
            counted += 1
            exact += units == int(lumen[k, i, j])
    assert counted == 72 and exact >= 68, (counted, exact)


def test_two_runs_give_the_same_bytes_in_every_file_of_the_truth(
    in_depth: Path, depth_networks: Path, tmp_path: Path
) -> None:
    """A second run of one of the eyes, in a process of its own with another seed of
    its hashes, writes every file of that eye with the bytes of the first run, but for
    the seconds of its scans: the network, the truth, the cells and the row of every
    scene, and what every scan could show, among them."""
    out = tmp_path / "again"
    script = "\n".join(
        [
            "import numpy as np",
            "from vivarium_eye_vessels.octa import dataset",
            f"asked = {IN_DEPTH!r}",
            "with np.errstate(all='raise'):",
            f"    dataset.write_dataset({str(out)!r}, [0], finish=False,",
            f"        networks={str(depth_networks)!r}, **asked)",
        ]
    )
    subprocess.run(
        [sys.executable, "-c", script],
        check=True,
        capture_output=True,
        text=True,
        env={**os.environ, "PYTHONHASHSEED": "12345"},
    )

    first, second = files_of(in_depth), files_of(out)
    of_the_eye = sorted(place for place in first if "/e00000_" in place)
    assert sorted(place for place in second if place != "run.json") == of_the_eye
    assert second["run.json"] == first["run.json"]
    differing = [place for place in of_the_eye if second[place] != first[place]]
    assert differing and all(place.startswith("times/") for place in differing)
    in_depth_of_the_eye = [
        place for place in of_the_eye if place.split("/")[0] in (*OF_A_SCENE, "shown")
    ]
    # two scenes, each with four files of a network, a truth, cells and a row, and
    # four scans
    assert len(in_depth_of_the_eye) == 2 * 7 + 4


def test_a_scene_that_was_stopped_is_written_again_with_the_same_bytes(
    in_depth: Path, depth_networks: Path, tmp_path: Path
) -> None:
    """A run is stopped while it writes the files of a scene: its network is there,
    half of its truth file, no cells, no row and no scan. The closing step refuses the
    data set. The same command draws the scene again, writes its files again and makes
    its scans, and leaves the files of a whole run, to the byte; what was finished is
    not written a second time. And where only the row of a scene is lost, the scene is
    drawn again and none of its scans is made a second time."""
    out = a_copy(in_depth, tmp_path)
    whole = files_of(in_depth)
    scene = "e00001_ffovea_p4"
    scans = [f"{scene}_s000", f"{scene}_s001"]
    (out / "scenes" / f"{scene}.json").unlink()
    (out / "cells" / f"{scene}.npz").unlink()
    half = out / "truth" / f"{scene}.npz"
    half.write_bytes(half.read_bytes()[:1000])
    for path in [path for scan in scans for path in out.rglob(f"{scan}.*")]:
        path.unlink()

    def times() -> dict[str, int]:
        return {
            path.relative_to(out).as_posix(): path.stat().st_mtime_ns
            for path in out.rglob("*")
            if path.is_file()
        }

    before = times()
    with pytest.raises(DatasetError, match="not finished: eye 1 lacks the scans"):
        dataset.finish_dataset(out)
    assert not (out / "README.md").exists()

    with np.errstate(all="raise"):
        dataset.write_dataset(out, [0, 1], networks=depth_networks, **IN_DEPTH)

    again = files_of(out)
    differing = sorted(place for place in whole if again.get(place) != whole[place])
    assert set(again) == set(whole)
    assert differing == [f"times/{scan}.json" for scan in scans]
    after = times()
    rewritten = {place for place, time in before.items() if after[place] != time}
    assert all(scene in place or "/" not in place for place in rewritten), rewritten
    assert {f"networks/{scene}{end}" for end in NETWORK_ENDS} <= rewritten
    assert f"truth/{scene}.npz" in rewritten

    # the row of another scene is lost, and its scans have theirs
    other = "e00000_ffovea_p1"
    (out / "scenes" / f"{other}.json").unlink()
    with pytest.raises(
        DatasetError, match=f"the scenes '{other}' have scans and no row under scenes/"
    ):
        dataset.finish_dataset(out)
    with pytest.raises(DatasetError, match="have scans and no row"):
        dataset.check_dictionary(out)
    before = times()
    with np.errstate(all="raise"):
        dataset.write_dataset(out, [0, 1], networks=depth_networks, **IN_DEPTH)
    assert files_of(out) == again
    after = times()
    rewritten = {place for place, time in before.items() if after[place] != time}
    assert {place for place in rewritten if "/" in place} == {
        *(f"networks/{other}{end}" for end in NETWORK_ENDS),
        f"truth/{other}.npz",
        f"cells/{other}.npz",
    }
    # a row that is not the row of its scene stops the run that reads it
    path = out / "scenes" / f"{other}.json"
    path.write_text(json.dumps({"scene": other, "cells": "many"}), encoding="utf-8")
    for scan in (f"{other}_s000", f"{other}_s001"):
        (out / "scans" / f"{scan}.json").unlink()
    with pytest.raises(DatasetError, match=f"scenes/{other}.json .* is not the row of the"):
        dataset.write_dataset(out, [0, 1], networks=depth_networks, **IN_DEPTH)


def test_a_scan_that_is_taken_up_again_lies_on_the_depth_axis_of_its_scene(
    two_patterns: Path, tmp_path: Path
) -> None:
    """A scene whose depth axis grew by a block has its row and lacks a scan. The scan
    that the same command makes again is laid on the axis that the row of the scene
    says, not on the standard one: what it could show has the cells of the scene and
    the bytes that it had. The command reads the networks that the data set holds."""
    out = a_copy(two_patterns, tmp_path)
    grown = next(row for row in scene_rows(out) if row["cells"] > truth.CELLS)
    assert grown["cells"] == truth.CELLS + truth.BLOCK_CELLS
    scan = f"{grown['scene']}_s000"
    lost = [path for path in out.rglob(f"{scan}.*") if path.is_file()]
    assert {path.parent.name for path in lost} >= {"scans", "shown", "labels", "times"}
    for path in lost:
        path.unlink()
    with np.errstate(all="raise"):
        dataset.write_dataset(out, [0, 1], networks=out / "networks", **TWO_PATTERNS)
    again = arrays_of(out / "shown" / f"{scan}.npz")
    assert again["shown"].shape[0] == grown["cells"] and again["shown"].any()
    assert int(again["first_cell"][0]) == grown["first_cell"]
    first, second = files_of(two_patterns), files_of(out)
    differing = sorted(place for place in first if second.get(place) != first[place])
    assert set(second) == set(first) and differing == [f"times/{scan}.json"]


def test_the_truth_of_a_scene_is_written_before_the_cover_of_its_cells_is_made(
    depth_networks: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The truth of a scene is measured, written and let go before the cover of its
    cells is made, so that the two never stand side by side in memory: when the cells
    are asked for, the truth file of the scene is there, its row is not yet, and no
    array of its truth is alive any more. For an eye that is written as a left eye,
    whose arrays are written through flipped views, as for a right eye. And the vessels
    of a scene that lie through each other are counted on the graph of its network
    before its truth is drawn, while no array of a truth stands in memory."""
    out, made, drawn = tmp_path / "out", truth.cells, truth.volume
    on_the_graph = truth.through_each_other
    asked, alive = [], []
    counted: list[tuple[int, int]] = []
    drawn_arrays: list[weakref.ref] = []

    def through_each_other(*given: Any) -> dict[str, Any]:
        # the arrays of a truth that were drawn so far, and those of them still alive
        still = sum(array() is not None for array in drawn_arrays)
        counted.append((len(drawn_arrays), still))
        return on_the_graph(*given)

    def volume(*given: Any) -> dict[str, np.ndarray]:
        arrays = drawn(*given)
        drawn_arrays.extend(weakref.ref(array) for array in arrays.values())
        return arrays

    def cells(scene: Any, first_cell: int, count: int) -> dict[str, np.ndarray]:
        there = sorted(
            path.relative_to(out).as_posix()
            for folder in ("truth", "cells", "scenes")
            for path in (out / folder).glob("*")
        )
        asked.append(there)
        alive.append(sum(array() is not None for array in drawn_arrays))
        return made(scene, first_cell, count)

    monkeypatch.setattr(truth, "through_each_other", through_each_other)
    monkeypatch.setattr(truth, "volume", volume)
    monkeypatch.setattr(truth, "cells", cells)
    small = {"presets": {"plex_3mm": dict(PATTERN)}}
    written(out, [0, 1], depth_networks, presets=["plex_3mm"], amount=0.0, params=small)
    left, right = "e00000_ffovea_p4", "e00001_ffovea_p4"
    assert [row["mirrored"] for row in scene_rows(out)] == [True, False]
    assert asked == [
        [f"truth/{left}.npz"],
        [
            f"cells/{left}.npz",
            f"scenes/{left}.json",
            f"truth/{left}.npz",
            f"truth/{right}.npz",
        ],
    ]
    of_a_truth = len(truth.VOLUMES["truth"])
    assert len(drawn_arrays) == 2 * of_a_truth and alive == [0, 0]
    # the count on the graph of a scene comes before its truth: nothing was drawn when
    # the first scene was counted, and the truth of the first alone, with no array of
    # it left, when the second was
    assert counted == [(0, 0), (of_a_truth, 0)]
    assert (out / "cells" / f"{right}.npz").is_file()


def test_what_a_scan_could_show_is_written_before_the_row_of_the_scan(
    depth_networks: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A run is stopped where it writes the row of its first scan: the files of the
    scan are there, what it could show among them, and its row is not. The same
    command makes the scan again, with the same bytes, and closes the data set."""
    out, whole = tmp_path / "out", dataset._write_whole
    scan = "e00001_ffovea_p4_s000"
    asked = {"presets": ["plex_3mm"], "params": {"presets": {"plex_3mm": dict(PATTERN)}}}

    class Stopped(Exception):
        """The run is stopped."""

    def stop_at_a_row(path: Path, data: bytes, own: bool = False) -> None:
        if path.parent.name == "scans":
            raise Stopped(path.name)
        whole(path, data, own)

    with monkeypatch.context() as patch:
        patch.setattr(dataset, "_write_whole", stop_at_a_row)
        with pytest.raises(Stopped, match=f"{scan}.json"):
            written(out, [1], depth_networks, **asked)
    before = files_of(out)
    of_the_scan = sorted(place for place in before if scan in place)
    assert f"shown/{scan}.npz" in of_the_scan and f"labels/{scan}.npz" in of_the_scan
    assert f"times/{scan}.json" in of_the_scan and f"scans/{scan}.json" not in before
    assert "scenes/e00001_ffovea_p4.json" in before and "README.md" not in before
    could = arrays_of(out / "shown" / f"{scan}.npz")
    assert could["shown"].shape == (truth.CELLS, 100, 100) and could["shown"].any()

    written(out, [1], depth_networks, **asked)
    after = files_of(out)
    assert f"scans/{scan}.json" in after and "README.md" in after
    assert after[f"shown/{scan}.npz"] == before[f"shown/{scan}.npz"]
    assert read_json(out / "scans" / f"{scan}.json")["voxels_shown"] == int(
        could["shown"].sum()
    )
    dataset.check_dictionary(out)


def test_the_dictionary_describes_every_array_of_a_volume_file(
    in_depth: Path, tmp_path: Path
) -> None:
    """The check of the dictionary holds the three volume files against
    ``truth.VOLUMES`` by the heads of their arrays: an array more or less, another type
    or another shape, a file of a scene or of a scan that is missing, a volume file of
    a scene or of a scan without a row and a file that the dictionary does not
    describe are each refused by name. The dictionary has a section on the volumes
    that names every array, between the labels and the other files."""
    out = a_copy(in_depth, tmp_path)
    scene, scan = "e00001_ffovea_p4", "e00001_ffovea_p4_s000"
    truth_file, cells_file = f"truth/{scene}.npz", f"cells/{scene}.npz"
    shown_file = f"shown/{scan}.npz"
    dataset.check_dictionary(out)

    def changed(place: str, change: Any, said: str) -> None:
        """Refused with the file changed, and taken again with the file as it was."""
        kept = (out / place).read_bytes()
        np.savez_compressed(out / place, **change(arrays_of(out / place)))
        with pytest.raises(DatasetError, match=said):
            dataset.check_dictionary(out)
        (out / place).write_bytes(kept)

    def without(arrays: dict[str, np.ndarray], name: str) -> dict[str, np.ndarray]:
        return {key: array for key, array in arrays.items() if key != name}

    extra = {"extra": np.zeros((64, 100, 100), dtype=np.uint8)}
    more = "has the arrays \\['extra'\\], which the data dictionary does not describe"
    for place, change, said in (
        (truth_file, lambda arrays: {**arrays, **extra}, f"{truth_file} {more}"),
        (
            truth_file,
            lambda arrays: without(arrays, "vessel"),
            f"{truth_file} lacks the arrays \\['vessel'\\]",
        ),
        (
            truth_file,
            lambda arrays: {**arrays, "lumen": arrays["lumen"].astype(np.float32)},
            f"{truth_file} holds 'lumen' in another type or size",
        ),
        (
            truth_file,
            lambda arrays: {**arrays, "layer": arrays["layer"][:-1]},
            f"{truth_file} holds 'layer' in another type or size",
        ),
        (
            truth_file,
            lambda arrays: {**arrays, "origin_mm": arrays["origin_mm"][:2]},
            f"{truth_file} holds 'origin_mm' in another type or size",
        ),
        (cells_file, lambda arrays: {**arrays, **extra}, f"{cells_file} {more}"),
        (
            cells_file,
            lambda arrays: without(arrays, "slab_end_deep"),
            f"{cells_file} lacks the arrays \\['slab_end_deep'\\]",
        ),
        (
            cells_file,
            lambda arrays: {**arrays, "cover": arrays["cover"][:, ::4, ::4]},
            f"{cells_file} holds 'cover' in another type or size",
        ),
        (shown_file, lambda arrays: {**arrays, **extra}, f"{shown_file} {more}"),
        (
            shown_file,
            lambda arrays: {**arrays, "shift_px": arrays["shift_px"].astype(np.int16)},
            f"{shown_file} holds 'shift_px' in another type or size",
        ),
        (
            shown_file,
            lambda arrays: {**arrays, "shown": arrays["shown"][:, :, :50]},
            f"{shown_file} holds 'shown' in another type or size",
        ),
    ):
        changed(place, change, said)
    dataset.check_dictionary(out)

    # files that are missing, files of no scene and of no scan, and a file of no kind
    def planted(place: str, of: str | None, said: str) -> None:
        """Refused with a file more, or with a file taken away, and taken again."""
        kept = (out / place).read_bytes() if of is None else (out / of).read_bytes()
        if of is None:
            (out / place).unlink()
        else:
            (out / place).write_bytes(kept)
        with pytest.raises(DatasetError, match=said):
            dataset.check_dictionary(out)
        if of is None:
            (out / place).write_bytes(kept)
        else:
            (out / place).unlink()

    not_there = "are not there"
    for place, of, said in (
        (truth_file, None, f"'{truth_file}' {not_there}"),
        (cells_file, None, f"'{cells_file}' {not_there}"),
        (shown_file, None, f"'{shown_file}' {not_there}"),
        (f"networks/{scene}_layers.npz", None, f"'networks/{scene}_layers.npz' {not_there}"),
        (
            "truth/e00009_ffovea_p4.npz",
            truth_file,
            "'truth/e00009_ffovea_p4.npz' are of no scene that has its row",
        ),
        (
            "networks/e00009_ffovea_p4.json",
            f"networks/{scene}.json",
            "'networks/e00009_ffovea_p4.json' are of no scene that has its row",
        ),
        (
            "shown/e00009_ffovea_p4_s000.npz",
            shown_file,
            "'shown/e00009_ffovea_p4_s000.npz' are of no scan that has its row",
        ),
        ("cells/notes.json", "run.json", "does not describe the files 'cells/notes.json'"),
    ):
        planted(place, of, said)
    dataset.check_dictionary(out)

    # the row of a scene with a column more, and with other crossings than it counts
    row_file = out / "scenes" / f"{scene}.json"
    row = read_json(row_file)
    for other, said in (
        ({**row, "extra": 1}, f"scenes/{scene}.json .* and the data dictionary do not fit"),
        ({**row, "crossing_rows": row["crossing_rows"][:-1]}, "counts 5 crossings and holds"),
        ({**row, "run": "0" * 64}, "is the row of a scene of another run"),
        ({**row, "scene": "e00007_ffovea_p4"}, f"is not the row of the scene {scene}"),
    ):
        row_file.write_text(json.dumps(other), encoding="utf-8")
        with pytest.raises(DatasetError, match=said):
            dataset.finish_dataset(out)
        assert not (out / "README.md").exists()
    row_file.write_bytes((in_depth / "scenes" / f"{scene}.json").read_bytes())
    stray = out / "scenes" / "e00009_ffovea_p4.json"
    stray.write_text(json.dumps({**row, "scene": stray.stem, "eye": 9}), encoding="utf-8")
    with pytest.raises(DatasetError, match="not finished: eye 9 lacks the scans"):
        dataset.finish_dataset(out)
    stray.unlink()
    dataset.finish_dataset(out)
    assert files_of(out) == files_of(in_depth)

    # the section of the dictionary on the volumes, from the same table
    dictionary = (out / "DATA_DICTIONARY.md").read_text(encoding="utf-8")
    headings = re.findall(r"^## (.*)$", dictionary, re.M)
    assert headings[-4:] == ["Labels", "Volumes", "Networks", "Other files"]
    assert headings[:4] == [f"`{table}`" for table in dataset.TABLES]
    of_volumes = section(dictionary, "Volumes")
    assert re.findall(r"^### `(.*)`$", of_volumes, re.M) == [
        "truth/<prefix>.npz",
        "cells/<prefix>.npz",
        "shown/<id>.npz",
    ]
    for folder, arrays in truth.VOLUMES.items():
        for name, entry in arrays.items():
            assert f"| `{name}` | {entry['dtype']} |" in of_volumes, (folder, name)
    other_files = sentences(section(dictionary, "Other files"))
    for place in dataset.other_files(truth=True, harness=False):
        assert f"| `{place}` |" in other_files, place
    assert "they are never flipped" in other_files


def test_the_files_of_a_network_are_not_flipped(in_depth: Path, depth_networks: Path) -> None:
    """The four files of the network of a scene are the network as it was given, to the
    byte, for an eye that is written as a left eye as for the other: no file of a
    network is flipped. The volumes of a left eye are, and their grid numbers say so:
    by them every node of the network in the volume falls into a voxel on a centre
    line, and every crossing into the A-scan of its row."""
    scenes = pd.read_parquet(in_depth / "scenes.parquet")
    crossings = pd.read_parquet(in_depth / "crossings.parquet")
    assert list(scenes["mirrored"]) == [True, True, False, False]
    for _, row in scenes.iterrows():
        prefix = row["scene"]
        for end in NETWORK_ENDS:
            given = depth_networks / f"e{row['eye']:05d}_ffovea{end}"
            assert (
                in_depth / "networks" / f"{prefix}{end}"
            ).read_bytes() == given.read_bytes()
        nodes = pd.read_parquet(in_depth / "networks" / f"{prefix}_nodes.parquet")
        in_truth = arrays_of(in_depth / "truth" / f"{prefix}.npz")
        origin, step = in_truth["origin_mm"], in_truth["step_mm"]
        places = nodes[["depth", "y", "x"]].to_numpy()
        voxels = np.floor((places - origin) / step + 0.5).astype(int)
        in_volume = ((voxels >= 0) & (voxels < in_truth["lumen"].shape)).all(axis=1)
        assert 2000 < in_volume.sum() < len(nodes)
        k, i, j = voxels[in_volume].T
        assert (in_truth["centreline"][k, i, j] >= 0).all(), prefix
        assert (in_truth["lumen"][k, i, j] > 0).all(), prefix
        # read the other way round, the columns of a volume do not hold the nodes
        the_other_way = in_truth["centreline"][:, :, ::-1][k, i, j] >= 0
        assert the_other_way.mean() < 0.5, prefix
        of_scene = crossings[crossings["scene"] == prefix]
        assert len(of_scene) == row["crossings"] >= 4
        at = np.column_stack([of_scene["y_mm"], of_scene["x_mm"]])
        found = np.floor((at - origin[1:]) / step[1:] + 0.5).astype(int)
        assert found.tolist() == of_scene[["row", "column"]].to_numpy().tolist(), prefix
    # the two eyes were given one network: their files are the same, and in the frame
    # of the eye a crossing lies at one place, whichever way its eye is written
    for end in NETWORK_ENDS:
        left, right = (
            (in_depth / "networks" / f"e0000{eye}_ffovea_p4{end}").read_bytes()
            for eye in (0, 1)
        )
        assert left == right
    places = crossings.groupby("crossing")[["x_mm", "y_mm"]].nunique()
    assert (places.to_numpy() == 1).all()


def test_what_a_scan_of_a_data_set_could_show_is_that_of_its_shot(
    in_depth: Path, depth_networks: Path
) -> None:
    """The file of a scan under ``shown/`` holds what ``truth.shown`` gives for the scene
    of the scan and its shot, as the randomiser draws it, on the depth axis of the
    scene: as it is for a right eye, and for an eye that is written as a left eye
    with its columns the other way round and the x of every shift turned. The device
    with two volumes has the shifts of both."""
    scans = pd.read_parquet(in_depth / "scans.parquet")
    scenes = pd.read_parquet(in_depth / "scenes.parquet").set_index("scene")
    settings = read_json(in_depth / "run.json")["settings"]
    devices = {
        name: preset(name, **fields) for name, fields in IN_DEPTH["params"]["presets"].items()
    }
    moved = 0
    for _, scan in scans[scans["scan"] == 1].iterrows():
        device = devices[scan["preset"]]
        row = scenes.loc[scan["scene"]]
        made, _ = dataset.scene_of(int(scan["eye"]), "fovea", device, networks=depth_networks)
        assert made.grid.centre_mm == (row["centre_x_mm"], row["centre_y_mm"])
        drawn = randomise.draw(device, int(scan["seed"]), settings["amount"])
        shot = acquire.acquire(made, int(scan["seed"]), drawn, ["superficial"])
        of_shot = truth.shown(made, shot, int(row["first_cell"]), int(row["cells"]))
        in_file = arrays_of(in_depth / "shown" / f"{scan['id']}.npz")
        shown, shifts = of_shot["shown"], of_shot["shift_px"].copy()
        assert shifts.shape[0] == device.volumes
        if scan["mirrored"]:
            shown, shifts = shown[:, :, ::-1], shifts[:, :, ::-1, :]
            shifts[..., 0] = -shifts[..., 0]
        assert np.array_equal(in_file["shown"], shown), scan["id"]
        assert np.array_equal(in_file["shift_px"], shifts), scan["id"]
        assert in_file["shift_px"].dtype == np.int8
        moved += int(np.any(shifts != 0))
    assert set(scans["mirrored"]) == {True, False} and moved >= 1


def test_the_command_has_no_option_to_keep_networks(networks: Path, tmp_path: Path) -> None:
    """The network of every scene is written with every data set of networks of the
    exchange format, so there is nothing to choose: the command has no option for it,
    the function no argument, and the settings of a run no entry. A run says under
    ``truth`` whether it writes the truth in depth, which is part of its digest."""
    runner = CliRunner()
    result = runner.invoke(dataset.main, ["--help"])
    assert result.exit_code == 0 and "keep-networks" not in result.output
    assert "--legacy-networks" in result.output
    assert "no truth in depth" in sentences(result.output)
    asked = ["--eyes", "3", "--presets", "plex_3mm", "--fields", "fovea"]
    asked += ["--networks", str(networks), "--keep-networks"]
    refused = runner.invoke(dataset.main, [str(tmp_path / "out"), *asked])
    assert refused.exit_code == 2 and "No such option" in refused.output
    assert not (tmp_path / "out").exists()
    with pytest.raises(TypeError, match="keep_networks"):
        dataset.write_dataset(  # type: ignore[call-arg]
            tmp_path / "out", [3], networks=networks, keep_networks=True, **ASKED
        )
    assert not (tmp_path / "out").exists()
    small = {"presets": {"plex_3mm": dict(PATTERN)}}
    job = begun(tmp_path / "begun", [3], networks, presets=["plex_3mm"], params=small)
    assert job.run.settings["networks"] == {"given": True, "legacy": False, "flow": False}
    assert job.run.settings["truth"] == {"written": True}
    assert "--keep-networks" not in dataset._command(job.run.settings, [3])


def test_two_presets_of_one_pattern_give_the_same_truth_and_other_cells(
    in_depth: Path, depth_networks: Path, tmp_path: Path
) -> None:
    """The truth of a scene takes of its preset the field and the A-scans and nothing
    else. A second run on the same network, whose preset differs in the inset of its
    lumens, in the cut of a slab and in the width of its beam, writes the truth file
    of the scene with the same bytes and the cells file with others; the rows of the
    two scenes differ in their run and in where truth and cells part. A third run,
    which differs from the second in the width of the beam alone, writes the truth and
    the cells of the second, and its scan could have shown flow in fewer voxels."""
    base = PRESETS["plex_3mm"]
    surface, offset = base.slabs["superficial"].bottom
    other = {
        **PATTERN,
        "scatter_inset_um": base.scatter_inset_um + 1.5,
        "beam_fwhm_um": base.beam_fwhm_um + 4.0,
        "slabs": {"superficial": {"bottom": [surface, offset + 15.0]}},
    }

    out = written(
        tmp_path / "out",
        [1],
        depth_networks,
        presets=["plex_3mm"],
        amount=0.0,
        params={"presets": {"plex_3mm": other}},
    )

    scene = "e00001_ffovea_p4"
    first, second = files_of(in_depth), files_of(out)
    assert second[f"truth/{scene}.npz"] == first[f"truth/{scene}.npz"]
    for end in NETWORK_ENDS:
        assert second[f"networks/{scene}{end}"] == first[f"networks/{scene}{end}"]
    assert second[f"cells/{scene}.npz"] != first[f"cells/{scene}.npz"]
    one, another = (arrays_of(of / "cells" / f"{scene}.npz") for of in (in_depth, out))
    assert not np.array_equal(one["cover"], another["cover"])
    assert not np.array_equal(one["slab_end_superficial"], another["slab_end_superficial"])
    assert np.array_equal(one["slab_end_retina"], another["slab_end_retina"])
    rows = [read_json(of / "scenes" / f"{scene}.json") for of in (in_depth, out)]
    differing = {name for name in rows[0] if rows[0][name] != rows[1][name]}
    assert {"run"} <= differing <= {"run", "voxels_truth_only", "voxels_cells_only"}
    assert rows[0]["truth_sha256"] == rows[1]["truth_sha256"]

    # the width of the beam alone: neither the truth nor the cells read it, and what a
    # scan could show does, in more voxels under the wider beam
    narrow = written(
        tmp_path / "narrow",
        [1],
        depth_networks,
        presets=["plex_3mm"],
        amount=0.0,
        params={"presets": {"plex_3mm": {**other, "beam_fwhm_um": base.beam_fwhm_um}}},
    )
    third = files_of(narrow)
    assert third[f"truth/{scene}.npz"] == second[f"truth/{scene}.npz"]
    assert third[f"cells/{scene}.npz"] == second[f"cells/{scene}.npz"]
    under_the_wide, under_the_narrow = (
        arrays_of(of / "shown" / f"{scene}_s000.npz")["shown"] for of in (out, narrow)
    )
    assert under_the_wide.sum() > under_the_narrow.sum() > 0
    of_both = [read_json(of / "scenes" / f"{scene}.json") for of in (out, narrow)]
    assert {name for name in of_both[0] if of_both[0][name] != of_both[1][name]} == {"run"}


def test_a_preset_with_another_export_keeps_its_volumes_on_the_a_scans(
    in_depth: Path,
) -> None:
    """A preset whose pictures are exported on another grid than that of its A-scans:
    the pictures and the labels of its scans have the pixels of the export, and the
    volumes of its scenes the A-scans of its pattern, as the row of a scene says both.
    Where the two are one number, a pixel lies over a voxel: for a scan that did not
    move, the largest cover over the cells of a slab, over 255 and averaged over the
    sixteen fine pixels of an A-scan, is the lumen label of the slab."""
    scenes = pd.read_parquet(in_depth / "scenes.parquet")
    scans = pd.read_parquet(in_depth / "scans.parquet")
    exported = scenes[scenes["pixels"] != scenes["a_scans"]]
    assert list(exported["preset"].unique()) == ["angiovue_6mm_hd"] and len(exported) == 2
    for _, row in exported.iterrows():
        assert (row["pixels"], row["a_scans"], row["pitch_um"]) == (120, 100, 10.0)
        of_scene = scans[scans["scene"] == row["scene"]]
        assert set(of_scene["pixels"]) == {120}
        assert set(of_scene["pixel_um"]) == {1000.0 / 120}
        for name in of_scene["id"]:
            picture = picture_of(in_depth / "images" / "superficial" / f"{name}.png")
            assert picture.shape == (120, 120)
            lumen = arrays_of(in_depth / "labels" / f"{name}.npz")["lumen_superficial"]
            assert lumen.shape == (120, 120)
            assert arrays_of(in_depth / "shown" / f"{name}.npz")["shown"].shape[1:] == (
                100,
                100,
            )
        in_truth = arrays_of(in_depth / "truth" / f"{row['scene']}.npz")
        assert in_truth["lumen"].shape == (row["cells"], 100, 100)
        assert in_truth["step_mm"].tolist() == [0.005, -0.01, row["step_x_mm"]]
    dataset.check_dictionary(in_depth)

    # one pixel an A-scan: the cells of a scene under the labels of a scan at rest
    one_pixel = scenes[scenes["pixels"] == scenes["a_scans"]]
    still = scans[scans["scene"].isin(one_pixel["scene"]) & (scans["a_scans_displaced"] == 0)]
    assert len(still) >= 2 and set(still["mirrored"]) == {True, False}
    for _, scan in still.iterrows():
        cells = arrays_of(in_depth / "cells" / f"{scan['scene']}.npz")
        of_scan = arrays_of(in_depth / "labels" / f"{scan['id']}.npz")
        cover = cells["cover"]
        depth = np.arange(cover.shape[0])[:, None, None]
        for slab in ("superficial", "deep", "all", "retina"):
            in_slab = (depth >= cells[f"slab_first_{slab}"]) & (
                depth < cells[f"slab_end_{slab}"]
            )
            in_slab = np.repeat(np.repeat(in_slab, 4, axis=1), 4, axis=2)
            fine = np.where(in_slab, cover, 0).max(axis=0)
            a = fine.shape[0] // 4
            share = fine.astype(np.float32) / np.float32(255)
            label = share.reshape(a, 4, a, 4).mean(axis=(1, 3))
            in_file = of_scan[f"lumen_{slab}"]
            if scan["mirrored"]:
                # the label of a left eye is that of the eye, flipped: the mean of
                # sixteen 32-bit numbers is taken in the order of the eye, and in
                # another order it can differ in its last digit
                assert np.abs(label - in_file).max() < 1e-6, slab
                label = share[:, ::-1].reshape(a, 4, a, 4).mean(axis=(1, 3))[:, ::-1]
            assert np.array_equal(label, in_file), (scan["id"], slab)
        assert of_scan["lumen_superficial"].max() > 0.9


def test_a_pitch_above_20_um_is_a_usage_error_before_an_eye_is_grown(
    networks: Path, tmp_path: Path
) -> None:
    """The truth in depth is drawn on sample lines at most 2.5 um apart, eight to an
    A-scan at the most, and the truth of every scene is written: a preset whose
    A-scans lie more than 20 um apart, which a params file can give, is refused before
    a run begins, with its name, its field and its A-scans, by the function and by the
    command. At 20 um a run is taken, and so is a run of networks of before the
    exchange format, which writes no truth."""
    out = tmp_path / "out"
    wide = {"presets": {"plex_6mm": {"a_scans": 256, "b_scans": 256}}}
    said = (
        "The pattern of the preset 'plex_6mm' has 256 A-scans a side over 6 mm. A pitch "
        "of 23.4375 um is above 20 um: with 8 sample lines along a side of an A-scan the "
        "lines are more than 2.5 um apart, and on those lines the truth in depth of "
        "every scene of a data set is drawn."
    )

    with pytest.raises(ValueError, match=re.escape(said)):
        written(out, [3], networks, presets=["plex_6mm"], params=wide)

    assert not out.exists()
    asked = ["--eyes", "3", "--presets", "plex_6mm", "--fields", "fovea"]
    asked += ["--networks", str(networks), "--params", str(a_params_file(tmp_path, wide))]
    result = CliRunner().invoke(dataset.main, [str(out), *asked])
    assert result.exit_code == 2 and isinstance(result.exception, SystemExit)
    assert said in sentences(result.output) and not out.exists()
    # the bound is that of the rule of the tubes, and a pitch of 20 um is within it
    with pytest.raises(ValueError, match="A pitch of 23.4375 um is above 20 um"):
        tubes.lines_per_a_scan(6000.0 / 256)
    assert tubes.lines_per_a_scan(20.0) == 8
    at_the_bound = {"presets": {"plex_6mm": {"a_scans": 300, "b_scans": 300}}}
    job = begun(tmp_path / "taken", [3], networks, presets=["plex_6mm"], params=at_the_bound)
    assert job.run.settings["truth"] == {"written": True}
    # no pattern of a preset is that wide
    for name, record in PRESETS.items():
        assert 1000.0 * record.field_mm / record.a_scans <= 20.0, name
    # networks of before the exchange format get no truth, and take the pattern
    given = tmp_path / "before_the_format"
    given.mkdir()
    saved_as_before_the_format(given, "e00002_ffovea", little_eye())
    job = begun(
        tmp_path / "legacy",
        [2],
        given,
        presets=["plex_6mm"],
        params=wide,
        legacy_networks=True,
        flow=True,
    )
    assert job.run.settings["truth"] == {"written": False}


def test_a_pitch_too_fine_for_the_readme_is_a_usage_error_before_an_eye_is_grown(
    networks: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The README of a data set says for the pitch of every preset how many sample
    lines lie inside a thin lumen along the beam, and that count is made of a lumen of
    320 lines across at the most. A preset whose A-scans lie so close that a lumen of
    6 um is wider in lines, which only a params file can give, would have its scans
    written and could then not be closed: it is refused before a run begins, with its
    name, its field and its A-scans, by the function and by the command. The least
    pitch follows from the thin lumen and from the bound of the count, and a pitch is
    refused exactly where the count refuses it. At the least pitch a run is taken, and
    so is a run of networks of before the exchange format, whose README has no such
    count."""
    out = tmp_path / "out"
    fine = {"presets": {"plex_6mm": {"field_mm": 0.0044, "a_scans": 64, "b_scans": 64}}}
    said = (
        "The pattern of the preset 'plex_6mm' has 64 A-scans a side over 0.0044 mm. A "
        "pitch of 0.06875 um is below 0.075 um: with 4 sample lines along a side of an "
        "A-scan a lumen of 6 um is more than 320 lines wide, and the README of a data "
        "set says of every pitch how many sample lines lie inside such a lumen, a count "
        "that is made of 320 lines across at the most."
    )

    with pytest.raises(ValueError, match=re.escape(said)):
        written(out, [3], networks, presets=["plex_6mm"], params=fine, amount=0.0)

    assert not out.exists()
    asked = ["--eyes", "3", "--presets", "plex_6mm", "--fields", "fovea", "--amount", "0"]
    asked += ["--networks", str(networks), "--params", str(a_params_file(tmp_path, fine))]
    result = CliRunner().invoke(dataset.main, [str(out), *asked])
    assert result.exit_code == 2 and isinstance(result.exception, SystemExit)
    assert said in sentences(result.output) and not out.exists()
    # the least pitch is that of the count: the thin lumen over the most lines across
    # a lumen that are counted, times the sample lines along a side of an A-scan
    lines = tubes.lines_per_a_scan(0.06875)
    least_um = lines * truth.THIN_LUMEN_UM / tubes.MOST_LINES_ACROSS
    assert (lines, truth.THIN_LUMEN_UM, tubes.MOST_LINES_ACROSS, least_um) == (
        4,
        6.0,
        320,
        0.075,
    )

    # a pitch is refused by the door exactly where the count refuses it: the count is
    # asked for the pitch of a scene, and stopped where it makes its first array
    class ArrayMade(Exception):
        pass

    def no_array(*asked: object, **named: object) -> None:
        raise ArrayMade

    at_the_bound = 64 * least_um / 1000.0
    sides = [at_the_bound]
    for _ in range(48):
        sides = [math.nextafter(sides[0], 0.0), *sides, math.nextafter(sides[-1], 1.0)]
    sides += [0.001, 0.0044, 0.0047, 0.0049, 0.005, 0.064, 1.0]
    devices = [
        preset("plex_6mm", field_mm=side, a_scans=64, b_scans=64, export_pixels=64)
        for side in sides
    ]
    verdicts = []
    with monkeypatch.context() as patch:
        patch.setattr(np, "arange", no_array)
        for device in devices:
            pitch_um = scene.Grid((0.0, 0.0), device.field_mm, device.a_scans, 0, 1).pitch_um
            try:
                tubes.lines_inside(truth.THIN_LUMEN_UM, pitch_um)
            except ArrayMade:
                counted = True
            except ValueError as error:
                assert "is more than 320 of them wide" in str(error), device.field_mm
                counted = False
            try:
                dataset._check_pitch(device)
            except ValueError as error:
                assert "um is below 0.075 um" in str(error), device.field_mm
                taken = False
            else:
                taken = True
            assert taken is counted, (device.field_mm, pitch_um)
            verdicts.append(taken)
    assert verdicts[:48] == [False] * 48 and verdicts[48:97] == [True] * 49
    assert verdicts[97:] == [False, False, False, True, True, True, True]
    # a pitch a last digit below the bound is said in the digits that tell it from it
    with pytest.raises(
        ValueError, match=re.escape("A pitch of 0.07499999999999998 um is below 0.075 um")
    ):
        dataset._check_pitch(devices[47])

    # at the least pitch a run is taken
    least = {"presets": {"plex_6mm": {"field_mm": 0.0048, "a_scans": 64, "b_scans": 64}}}
    assert 0.0048 * 1000.0 / 64 == least_um
    job = begun(
        tmp_path / "taken", [3], networks, presets=["plex_6mm"], params=least, amount=0.0
    )
    assert job.run.settings["truth"] == {"written": True}
    # no pattern of a preset comes within a hundredth of such a pitch
    for name, record in PRESETS.items():
        assert 1000.0 * record.field_mm / record.a_scans > 100.0 * least_um, name
    # networks of before the exchange format get no truth and no such count, and take
    # the pattern
    given = tmp_path / "before_the_format"
    given.mkdir()
    saved_as_before_the_format(given, "e00002_ffovea", little_eye())
    job = begun(
        tmp_path / "legacy",
        [2],
        given,
        presets=["plex_6mm"],
        params=fine,
        amount=0.0,
        legacy_networks=True,
        flow=True,
    )
    assert job.run.settings["truth"] == {"written": False}


def test_a_scene_whose_truth_cannot_be_drawn_stops_the_run_by_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """What the scene of the instrument takes and the truth in depth does not is found
    when the truth of the scene is drawn: lumens that need a depth axis of more cells
    than a volume may have, a field at the edge of its network, where a piece whose
    middle lies outside field and margin could reach in, pieces that lie on each
    other in more places than the count of the vessels through each other looks at,
    and more vessel about a field than that count asks in parts of 2 um. The run stops
    as an error of the run, with a sentence that names the scene, its network and what
    asks too much. What was written stays, and with the network mended the same
    command goes on."""
    given = tmp_path / "networks"
    given.mkdir()
    level = vessel((0.0, 0.1), 10.0, 40.0, 40.0, kind=1)
    saved(given, "e00003_ffovea", network([level, vessel((0.1, 0.0), 80.0, 8.0, 700.0)]))
    small = {"presets": {"plex_3mm": dict(PATTERN)}}
    asked = {"presets": ["plex_3mm"], "params": small, "amount": 0.0, "fixation": False}
    out = tmp_path / "out"
    of_the_scene = "Eye 3, field 'fovea', preset 'plex_3mm', network e00003_ffovea: "

    too_deep = (
        r"The depth axis of the truth would need \d+ cells of 5 um for lumens that reach "
        r"from 20\.0 to 704\.0 um below the inner limiting membrane; a volume has "
        r"MOST_CELLS = 128 at most"
    )
    with pytest.raises(DatasetError, match=of_the_scene + too_deep) as stopped:
        written(out, [3], given, **asked)
    assert isinstance(stopped.value.__cause__, ValueError)
    # the network of the scene was written, and nothing else of it
    assert sorted(path.name for path in out.iterdir()) == ["networks", "run.json"]
    with pytest.raises(DatasetError, match="has no finished scan"):
        dataset.finish_dataset(out)

    # one piece of 0.9 mm across the field: half of it is more than the margin leaves
    nodes, segments, meta = network([level, vessel((0.1, 0.0), 80.0, 8.0, 150.0)])
    ends = pd.DataFrame({"x": [-0.45, 0.45], "y": [-0.2, -0.2], "depth": [0.05, 0.05]})
    long_piece = (
        segments[segments["kind"] == 3]
        .iloc[[0]]
        .assign(a=len(nodes), b=len(nodes) + 1, strand=-1)
    )
    with_a_long_piece = (
        pd.concat([nodes, ends.assign(pressure=np.nan)], ignore_index=True),
        pd.concat([segments, long_piece], ignore_index=True),
        meta,
    )
    saved(given, "e00003_ffovea", with_a_long_piece)
    at_the_edge = (
        r"The field of 1 mm about \(0, 0\) lies at the edge of its network on the side "
        r"of smaller x: field and margin of the network end 400\.0 um beyond it, and the "
        r"truth needs 470\.0 um to spare: the widest lumen radius of the tables \(20\.0 "
        r"um\) and half of their longest piece of 900\.0 um\. A piece whose middle"
    )
    with pytest.raises(DatasetError, match=of_the_scene + at_the_edge):
        written(out, [3], given, **asked)
    result = CliRunner().invoke(
        dataset.main,
        [str(out), "--eyes", "3", "--presets", "plex_3mm", "--fields", "fovea"]
        + ["--networks", str(given), "--amount", "0", "--no-fixation"]
        + ["--params", str(a_params_file(tmp_path, small))],
    )
    assert result.exit_code == 1 and isinstance(result.exception, SystemExit)
    assert "lies at the edge of its network" in sentences(result.output)
    assert "Traceback" not in result.output
    assert sorted(path.name for path in out.iterdir()) == ["networks", "run.json"]

    # two vessels that cross, with the bound of the count on the graph lowered to three
    # pairs of parts that lie near enough to cross: more than the count looks at
    saved(given, "e00003_ffovea", network([level, vessel((0.1, 0.0), 80.0, 8.0, 150.0)]))
    on_each_other = (
        r"Over the field of 1 mm about \(0, 0\), \d+ pairs of parts of pieces lie within "
        r"12 um of each other in the plane; vessels through each other are looked for "
        r"among 3 such pairs at the most"
    )
    with monkeypatch.context() as patch:
        patch.setattr(truth, "_MOST_PAIRS", 3)
        with pytest.raises(DatasetError, match=of_the_scene + on_each_other):
            written(out, [3], given, **asked)
    assert sorted(path.name for path in out.iterdir()) == ["networks", "run.json"]

    # 4,100 capillaries of one piece of 9.9 mm each, side by side through the field, in
    # a network whose margin of 5 mm holds them: 40.6 m of vessel about the field,
    # which is 20.3 million parts of 2 um where 20 million are looked at. The format,
    # the door of the scene and the edge of the field take such a network; the count of
    # the vessels through each other refuses it before it makes its parts
    count = 4_100
    nodes, segments, meta = network([level, vessel((0.1, 0.0), 80.0, 8.0, 150.0)], margin=5.0)
    ends = pd.DataFrame(
        {
            "x": np.repeat([-4.95, 4.95], count),
            "y": np.tile(np.linspace(-0.4, 0.4, count), 2),
            "depth": 0.05,
            "pressure": np.nan,
        }
    )
    long_pieces = (
        segments[segments["kind"] == 3]
        .iloc[[0] * count]
        .assign(a=len(nodes) + np.arange(count), b=len(nodes) + count + np.arange(count))
        .assign(strand=-1)
    )
    with_long_pieces = (
        pd.concat([nodes, ends], ignore_index=True),
        pd.concat([segments, long_pieces], ignore_index=True),
        meta,
    )
    assert count * math.ceil(9.9 / 0.002) > truth._MOST_PARTS == 20_000_000
    saved(given, "e00003_ffovea", with_long_pieces)
    too_much_vessel = (
        r"The pieces of the network about the field of 1 mm at \(0, 0\) are 40,592 mm "
        r"long in the plane; vessels through each other are looked for in parts of 2 um, "
        r"20,000,000 at the most\. Places of the network that are not in mm\?"
    )
    with pytest.raises(DatasetError, match=of_the_scene + too_much_vessel) as stopped:
        written(out, [3], given, **asked)
    assert isinstance(stopped.value.__cause__, ValueError)
    result = CliRunner().invoke(
        dataset.main,
        [str(out), "--eyes", "3", "--presets", "plex_3mm", "--fields", "fovea"]
        + ["--networks", str(given), "--amount", "0", "--no-fixation"]
        + ["--params", str(a_params_file(tmp_path, small))],
    )
    assert result.exit_code == 1 and isinstance(result.exception, SystemExit)
    assert "are 40,592 mm long in the plane" in sentences(result.output)
    assert result.output.count(of_the_scene) == 1 and "Traceback" not in result.output
    assert sorted(path.name for path in out.iterdir()) == ["networks", "run.json"]

    # the network mended, the same command goes on from there
    saved(given, "e00003_ffovea", network([level, vessel((0.1, 0.0), 80.0, 8.0, 150.0)]))
    written(out, [3], given, **asked)
    dataset.check_dictionary(out)
    for end in NETWORK_ENDS:
        kept = out / "networks" / f"e00003_ffovea_p4{end}"
        assert kept.read_bytes() == (given / f"e00003_ffovea{end}").read_bytes()
    row = read_json(out / "scenes" / "e00003_ffovea_p4.json")
    assert (row["first_cell"], row["cells"], row["last_lumen_cell"]) == (-4, 64, 34)


def test_legacy_networks_write_no_truth_and_the_readme_says_so(tmp_path: Path) -> None:
    """A run of networks of before the exchange format writes no network, no truth, no
    cells and no row of a scene, and for no scan what it could show; its closing step
    writes neither the table of the scenes nor that of the crossings nor the dictionary
    of the volumes. Its data dictionary describes none of them, so the data set fits
    it, and its README says in one sentence that it holds none. The rows of its scans
    have all their columns: the scene of a scan by its name, the A-scans that read
    another place from the record of its shot, and -1 for the voxels that it could
    show. A volume file that is put into such a data set is refused."""
    given = tmp_path / "networks"
    given.mkdir()
    saved_as_before_the_format(given, "e00002_ffovea", little_eye())
    restless = {**PATTERN, "motion": {"event_rate": 3.0, "offset_um": 45.0}}
    small = {"presets": {"plex_3mm": restless}}
    asked = {"presets": ["plex_3mm"], "params": small, "legacy_networks": True, "flow": True}

    out = written(tmp_path / "out", [2], given, scans_per_scene=3, **asked)

    dataset.check_dictionary(out)
    found = files_of(out)
    in_depth = (*OF_A_SCENE, "shown")
    assert not [place for place in found if place.split("/")[0] in in_depth]
    assert not {"scenes.parquet", "crossings.parquet", "volumes.json"} & set(found)
    settings = read_json(out / "run.json")["settings"]
    assert settings["truth"] == {"written": False} and settings["networks"]["legacy"]
    scans = pd.read_parquet(out / "scans.parquet")
    assert list(scans.columns) == [
        column.name for column in dataset._scan_columns(list(PRESETS["plex_3mm"].slabs))
    ]
    assert list(scans["voxels_shown"]) == [-1] * 3
    assert list(scans["voxels_shown_outside_axis"]) == [-1] * 3
    assert list(scans["scene"]) == ["e00002_ffovea_p4"] * 3
    # the counts of the A-scans that read another place, from the shots of the scans
    device, _ = dataset._device("plex_3mm", restless)
    source = dataset._Source(given, True, True, {})
    made = source.scene(0, 2, dataset._field("fovea"), device, True).scene
    for _, scan in scans.iterrows():
        drawn = randomise.draw(device, int(scan["seed"]))
        record = acquire.acquire(made, int(scan["seed"]), drawn, ["superficial"]).record
        shifts = np.stack([volume["shift_px"] for volume in record["volumes"]])
        assert (
            scan["a_scans_displaced"],
            scan["a_scans_beside_field"],
        ) == moved_and_beside(shifts)
    assert (scans["a_scans_displaced"] > 0).any()
    # the dictionary describes no file of the truth and no table of it
    dictionary = (out / "DATA_DICTIONARY.md").read_text(encoding="utf-8")
    headings = re.findall(r"^## (.*)$", dictionary, re.M)
    assert headings == [
        "`scans.parquet`",
        "`eyes.parquet`",
        "Pictures",
        "Labels",
        "Other files",
    ]
    for place in dataset.other_files():
        described = f"| `{place}` |" in dictionary
        assert described == (place in dataset.other_files(truth=False, harness=False)), place
    for folder in in_depth:
        assert f"| `{folder}/" not in dictionary
    # and the README says so, in the place of everything on the truth
    readme = (out / "README.md").read_text(encoding="utf-8")
    assert sentences(section(readme, "The truth in depth")) == (
        "This data set was made from networks of before the exchange format. It holds "
        "no network, no truth volume and no crossings."
    )
    assert "are in `networks/`" not in sentences(readme)
    said = read_json(out / "dataset.json")
    assert said["noncommercial_scenes"] == {} and said["counts"]["scenes"] == 1
    # a second closing step writes nothing, and a volume file is no file of this data set
    before = files_of(out)
    dataset.finish_dataset(out)
    assert files_of(out) == before
    (out / "truth").mkdir()
    np.savez_compressed(out / "truth" / "e00002_ffovea_p4.npz", lumen=np.zeros(3))
    with pytest.raises(DatasetError, match="does not describe the files 'truth/e00002_ffov"):
        dataset.check_dictionary(out)


def test_the_notice_names_the_truth_the_cells_and_shown(
    two_eyes: Path, every_preset: Path, in_depth: Path
) -> None:
    """Where a preset that carries the notice rendered a scan, the section of the
    README on the notice names the folders of the volumes that were made with such a
    preset, beside the pictures and the labels, and counts the scenes of each;
    ``dataset.json`` holds the same counts. It names no folder of the networks, which
    hold no value of a preset. A data set of the other presets has neither."""
    for out in (two_eyes, every_preset):
        told = read_json(out / "dataset.json")
        scenes = pd.read_parquet(out / "scenes.parquet")
        under = [name for name in told["presets"] if name in presets.NONCOMMERCIAL]
        counts = {name: int((scenes["preset"] == name).sum()) for name in under}
        assert under and told["noncommercial_scenes"] == counts
        assert list(counts) == told["noncommercial_presets"]
        listed = [
            f"`{name}` ({count} scene{'' if count == 1 else 's'})"
            for name, count in counts.items()
        ]
        named = (
            listed[0] if len(listed) == 1 else f"{', '.join(listed[:-1])} and {listed[-1]}"
        )
        readme = (out / "README.md").read_text(encoding="utf-8")
        of_the_notice = sentences(section(readme, "Notice"))
        assert (
            "Beside the pictures and the labels of such a scan the data set holds, made "
            "with the same preset, the volumes of its scene under `truth/` and `cells/` "
            f"and of the scan under `shown/`: {named}. The column `preset` of "
            "`scenes.parquet` says which preset a scene is of." in of_the_notice
        )
        assert "networks/" not in of_the_notice
    assert read_json(two_eyes / "dataset.json")["noncommercial_scenes"] == {
        name: 2 for name in read_json(two_eyes / "dataset.json")["noncommercial_presets"]
    }
    told = read_json(in_depth / "dataset.json")
    assert told["noncommercial_presets"] == [] and told["noncommercial_scenes"] == {}
    assert told["notice"] is None
    readme = (in_depth / "README.md").read_text(encoding="utf-8")
    assert "Notice" not in re.findall(r"^## (.*)$", readme, re.M)
    assert not re.search(r"\bnotice\b", readme, re.IGNORECASE)


# ----------------------------------------------------------------------------
# what the README says of the truth in depth, sentence by sentence
# ----------------------------------------------------------------------------
def of_the_truth(out: Path) -> str:
    """What the README of a data set says of the truth in depth, as its sentences
    read."""
    readme = (out / "README.md").read_text(encoding="utf-8")
    return sentences(section(readme, "The truth in depth"))


def read(pattern: str, text: str) -> list[float]:
    """The numbers that a text holds at the places of a pattern, as a document writes
    them: a count with commas between its thousands."""
    found = re.search(pattern, text)
    assert found, pattern
    return [float(number.replace(",", "")) for number in found.groups()]


def voxel_mm3(scenes: pd.DataFrame) -> pd.Series:
    """The volume of a voxel of every scene of a table, mm^3: one A-scan wide and 5 um
    deep."""
    side_mm = scenes["pitch_um"] / 1000.0
    return side_mm * side_mm * 0.005


def volumes_of(out: Path) -> Iterator[tuple[dict[str, Any], dict[str, np.ndarray]]]:
    """The row of every scene of a data set with the arrays of its truth file."""
    for row in scene_rows(out):
        yield row, arrays_of(out / "truth" / f"{row['scene']}.npz")


def lines_in_a_lumen(diameter_um: float, apart_um: float) -> tuple[int, int]:
    """The least and the greatest number of sample lines, ``apart_um`` apart, inside a
    lumen that runs along the beam: counted plainly, with the axis of the lumen at
    256 x 256 places of the square between four lines."""
    reach = math.ceil(diameter_um / apart_um) + 1
    lines = (np.arange(-reach, reach + 1) + 0.5) * apart_um
    places = (np.arange(256) + 0.5) * apart_um / 256
    counts = []
    for y in places:
        off = np.hypot(lines[None, :, None] - places[:, None, None], lines[None, None, :] - y)
        counts.append((off <= diameter_um / 2.0).sum(axis=(1, 2)))
    return int(np.min(counts)), int(np.max(counts))


def test_the_readme_counts_the_truth_volumes_of_the_run(
    in_depth: Path, two_patterns: Path, every_preset: Path
) -> None:
    """The section begins with what a truth volume is and counts the scenes: as many
    as the data set has truth files, each beside the four files of a network of its
    name."""
    for out in (in_depth, two_patterns, every_preset):
        text = of_the_truth(out)
        assert text.startswith(
            "For every scene this data set holds the network of its vessels (`networks/`) "
            "and a truth volume (`truth/`): for every voxel of the field how much of it "
            "is lumen, and the kind, the bed, the calibre and the piece of the widest "
            "vessel in it. The volume is drawn from the network as tubes in space, by "
            "one rule, and from nothing else. There are "
        )
        (count,) = read(r"and from nothing else\. There are ([\d,]+) scenes\. ", text)
        volumes = sorted(path.stem for path in (out / "truth").glob("*.npz"))
        assert count == len(volumes) == len(pd.read_parquet(out / "scenes.parquet"))
        for prefix in volumes:
            for end in NETWORK_ENDS:
                assert (out / "networks" / f"{prefix}{end}").is_file(), (prefix, end)


def test_the_readme_states_the_rule_and_the_lines_of_the_run(
    in_depth: Path, two_patterns: Path
) -> None:
    """The sentence on the rule, word for word, and its numbers against the files and
    the constants: the sample lines of every preset are the ``lines`` of its truth
    files, the lines of a voxel times the steps of each are its units, the bound on the
    volume of a bed and the thin lumen are the constants of the truth, and the share
    of a thin lumen along the beam is that of the least and of the greatest number of
    lines inside it, counted plainly. A run of two patterns says each."""
    text = of_the_truth(in_depth)
    assert (
        "A piece of vessel is every point within its lumen radius of the straight line "
        "between its two nodes; the lumen is the union of the pieces. `lumen` over 20480 "
        "is the part of a voxel's sample lines along the beam that lies in lumen (4 x 4 "
        "lines an A-scan for `angiovue_6mm_hd` and `plex_3mm`): exact along depth to one "
        "step of 1/256 um, sampled across. By the tests of the package the lumen of a "
        "bed is the volume of the union of its tubes within 1 %. One vessel is not "
        "counted so closely: a lumen of 6 um that runs along the beam is counted by "
        "whole sample lines, as 0.88 to 1.33 of its volume by where it stands between "
        "them. `centreline` marks every vessel wherever it stands."
    ) in text
    units, lines, steps, within, thin = read(
        r"`lumen` over (\d+) is the part .*? lumen \((\d) x \d lines an A-scan .*? one "
        r"step of 1/(\d+) um, .*? within (\S+) %\. .*? a lumen of (\S+) um that runs",
        text,
    )
    for row, arrays in volumes_of(in_depth):
        assert int(arrays["lines"][0]) == row["lines"] == lines
        cell_um = 1000.0 * float(arrays["step_mm"][0])
        assert lines * lines * steps * cell_um == pytest.approx(units, rel=1e-12)
        assert int(arrays["lumen"].max()) == units
    assert within == 100.0 * truth.VOLUME_TOLERANCE == 1.0
    assert thin == truth.THIN_LUMEN_UM == 6.0
    # on lines 2.5 um apart a lumen of 6 um has 4 to 6 of them inside it
    area = math.pi * 3.0 * 3.0
    assert lines_in_a_lumen(6.0, 2.5) == tubes.lines_inside(6.0, 10.0) == (4, 6)
    assert [f"{count * 2.5 * 2.5 / area:.2f}" for count in (4, 6)] == ["0.88", "1.33"]

    text = of_the_truth(two_patterns)
    assert (
        "that lies in lumen (4 x 4 lines an A-scan for `plex_3mm`; 8 x 8 for `plex_6mm`): "
        "exact along depth to one step of 1/256 um with 4 x 4 lines and of 1/64 um with "
        "8 x 8 lines, sampled across."
    ) in text
    thin_lumen = re.search(
        r"whole sample lines, as (\S+) to (\S+) of its volume on A-scans (\S+) um apart "
        r"and (\S+) to (\S+) on A-scans (\S+) um apart, by where it stands between them\.",
        text,
    )
    assert thin_lumen
    said = [thin_lumen.groups()[:3], thin_lumen.groups()[3:]]
    of_preset = {row["preset"]: (row, arrays) for row, arrays in volumes_of(two_patterns)}
    for (least, most, pitch), (name, lines, steps) in zip(
        said, (("plex_3mm", 4, 256), ("plex_6mm", 8, 64))
    ):
        row, arrays = of_preset[name]
        assert float(pitch) == row["pitch_um"] and int(arrays["lines"][0]) == lines
        assert lines * lines * steps * 5 == 20480 == int(arrays["lumen"].max())
        apart = row["pitch_um"] / lines
        counted = lines_in_a_lumen(6.0, apart)
        assert counted == tubes.lines_inside(6.0, row["pitch_um"])
        assert [least, most] == [f"{count * apart * apart / area:.2f}" for count in counted]
    assert said[1][:2] == ("0.54", "1.21")


def test_the_readme_gives_the_voxel_of_every_preset_of_the_run(
    in_depth: Path, two_patterns: Path, tmp_path: Path
) -> None:
    """The sentence on the grid, word for word, and its numbers against the files: the
    voxel of every preset is the step of its truth files, and the scenes that are
    counted have 64 cells from 20 um above the inner limiting membrane. In a run with a
    lumen below that axis the others are said to have more cells, with the cells of
    their axis and where it begins, and have a block of 16 more, with lumen in it. A
    data set of one scene whose axis grew is said to have one scene, with its cells,
    and no others are named where there are none."""
    assert (
        "A volume has the axes (depth, row, column). A voxel is one A-scan wide and 5 um "
        "deep: 10 x 10 x 5 um for `angiovue_6mm_hd` and `plex_3mm`. `origin_mm` and "
        "`step_mm` of a file give the place of every voxel in the frame of the network, "
        "also for an eye that is written as a left eye, whose volumes are flipped as its "
        "pictures are; the files of a network are never flipped. For a place on a face "
        "between two voxels the lines below may give either of the two. 4 of 4 scenes "
        "have the standard depth axis of 64 cells from 20 um above the inner limiting "
        "membrane. `vessel` is the hard label"
    ) in of_the_truth(in_depth)
    for row, arrays in volumes_of(in_depth):
        assert np.allclose(1000.0 * np.abs(arrays["step_mm"]), [5.0, 10.0, 10.0], rtol=1e-12)
        assert arrays["lumen"].shape == (64, row["a_scans"], row["a_scans"])
        assert 5 * int(arrays["first_cell"][0]) == -20

    text = of_the_truth(two_patterns)
    assert (
        "A voxel is one A-scan wide and 5 um deep: 10 x 10 x 5 um for `plex_3mm`; 15.625 "
        "x 15.625 x 5 um for `plex_6mm`. `origin_mm`"
    ) in text
    assert (
        "2 of 4 scenes have the standard depth axis of 64 cells from 20 um above the "
        "inner limiting membrane. The others have more cells, in blocks of 16 above or "
        "below it: 80 cells from 20 um above that membrane. `first_cell` and `cells` of "
        "a file and of the row of its scene say its axis. `vessel` is the hard label"
    ) in text
    standard = 0
    for row, arrays in volumes_of(two_patterns):
        pitch = {"plex_3mm": 10.0, "plex_6mm": 15.625}[row["preset"]]
        assert np.allclose(
            1000.0 * np.abs(arrays["step_mm"]), [5.0, pitch, pitch], rtol=1e-12
        )
        cells = arrays["lumen"].shape[0]
        assert cells == row["cells"] and int(arrays["first_cell"][0]) == row["first_cell"]
        assert 5 * row["first_cell"] == -20
        standard += cells == 64
        # the vein of the second eye lies below the standard axis: one block more
        assert (cells == 64) == (row["eye"] == 0)
        assert cells == 64 or (cells == 64 + 16 and arrays["lumen"][64:].any())
    assert standard == 2

    # a data set of one scene, whose axis grew for a vein that lies below the standard
    # one: there are no others, and the README gives the cells of the scene
    given = tmp_path / "networks"
    given.mkdir()
    artery = vessel((0.0, 0.1), 12.0, 40.0, 60.0, kind=1)
    deep_vein = vessel((0.0, -0.1), 100.0, 30.0, 330.0, kind=2)
    saved(given, "e00001_ffovea", network([artery, deep_vein]))
    out = written(tmp_path / "out", [1], given, **PLEX_SMALL)
    (row,) = scene_rows(out)
    assert (row["first_cell"], row["cells"]) == (-4, 80)
    assert (
        "the lines below may give either of the two. The one scene of this data set has "
        "more cells than the standard depth axis of 64 cells from 20 um above the inner "
        "limiting membrane, in blocks of 16 above or below it: 80 cells from 20 um above "
        "that membrane. `first_cell` and `cells` of a file and of the row of its scene "
        "say its axis. `vessel` is the hard label"
    ) in of_the_truth(out)

    # the same sentences from the rows of scenes that these tests do not write: one of
    # several that leaves the standard axis, none of several that has it, and axes of
    # several kinds, each with the number of its scenes, a block above the membrane
    # among them
    def said_of(*axes: tuple[int, int]) -> str:
        rows = [{"first_cell": first, "cells": cells} for first, cells in axes]
        closed: Any = types.SimpleNamespace(scenes=rows)
        return dataset._of_the_depth_axes(closed)

    standard_axis = (
        "the standard depth axis of 64 cells from 20 um above the inner limiting membrane"
    )
    says_its_axis = (
        "`first_cell` and `cells` of a file and of the row of its scene say its axis."
    )
    assert said_of((-4, 64)) == f"1 of 1 scene has {standard_axis}."
    assert said_of((-4, 64), (-4, 64), (-4, 96)) == (
        f"2 of 3 scenes have {standard_axis}. The other has more cells, in blocks of 16 "
        f"above or below it: 96 cells from 20 um above that membrane. {says_its_axis}"
    )
    assert said_of((-4, 112), (-4, 112)) == (
        f"None of the 2 scenes has {standard_axis}. They have more cells, in blocks of 16 "
        f"above or below it: 112 cells from 20 um above that membrane. {says_its_axis}"
    )
    assert said_of((-4, 64), (-20, 80), (-4, 112), (-4, 80), (-4, 112)) == (
        f"1 of 5 scenes has {standard_axis}. The others have more cells, in blocks of 16 "
        "above or below it: 80 cells from 100 um above that membrane (1 scene), 80 cells "
        "from 20 um above that membrane (1 scene) and 112 cells from 20 um above that "
        f"membrane (2 scenes). {says_its_axis}"
    )


def test_the_readme_numbers_on_the_hard_label_are_those_of_the_rows(
    in_depth: Path, two_patterns: Path
) -> None:
    """The sentence on the hard label, with its three numbers computed from the rows
    of the scenes, each scene with the volume of its own voxels; and the same numbers
    from the arrays of the truth files. The rule of the label holds in the files."""
    for out in (in_depth, two_patterns):
        text = of_the_truth(out)
        scenes = pd.read_parquet(out / "scenes.parquet")
        voxel = voxel_mm3(scenes)
        lumen = float((scenes["lumen_units"] * voxel).sum()) / 20480.0
        held = float((scenes["lumen_units_in_vessel"] * voxel).sum()) / 20480.0
        of_voxels = float((scenes["voxels_vessel"] * voxel).sum())
        on_a_line = int(scenes["voxels_centreline"].sum())
        below = int(scenes["centreline_voxels_below_half"].sum())
        assert (
            "`vessel` is the hard label of this data set: 1 where a voxel is at least "
            "half lumen or the centre line of a vessel passes through it. Here it holds "
            f"{100.0 * held / lumen:.1f} % of the lumen volume, and its voxels together "
            f"have {of_voxels / lumen:.2f} times the lumen volume: a count of `vessel` "
            f"voxels is not a volume. {100.0 * below / on_a_line:.1f} % of the voxels on "
            "a centre line are less than half lumen. Any other threshold on `lumen` is a "
            "rule of your own."
        ) in text
        # the same from the files
        share, times, thin = read(
            r"Here it holds (\S+) % of the lumen volume, and its voxels together have "
            r"(\S+) times the lumen volume: .*? (\S+) % of the voxels on a centre line",
            text,
        )
        in_files = np.zeros(5)
        for row, arrays in volumes_of(out):
            units, vessel = arrays["lumen"].astype(np.int64), arrays["vessel"] > 0
            on_axis = arrays["centreline"] >= 0
            assert np.array_equal(vessel, (2 * units >= 20480) | on_axis)
            of_one = abs(float(np.prod(arrays["step_mm"])))
            in_files += [
                units.sum() / 20480.0 * of_one,
                units[vessel].sum() / 20480.0 * of_one,
                vessel.sum() * of_one,
                on_axis.sum(),
                (on_axis & (2 * units < 20480)).sum(),
            ]
        assert share == pytest.approx(100.0 * in_files[1] / in_files[0], abs=0.05)
        assert times == pytest.approx(in_files[2] / in_files[0], abs=0.005)
        assert thin == pytest.approx(100.0 * in_files[4] / in_files[3], abs=0.05)
        # a count of voxels is not a volume: the voxels of the label have more
        assert times > 1.0 and share < 100.0


def test_the_readme_counts_the_voxels_of_two_kinds_and_says_what_a_sum_is_not(
    in_depth: Path,
) -> None:
    """The sentence on a voxel that several vessels claim, with its two counts from
    the arrays of the truth files. What it says a sum is not is so in the files: the
    lumen summed over the voxels of a bed is short of the bed drawn by itself for the
    thin beds and above it for bed 1, which holds the widest vessels; the columns that
    the sentence names are there; and every drawn artery and vein of the networks has
    bed 1, also where it lies below the inner plexiform layer."""
    two_kinds = both = 0
    over_labels: dict[int, list[float]] = {bed: [] for bed in range(5)}
    for row, arrays in volumes_of(in_depth):
        kinds = arrays["kinds"].astype(int)
        named = (kinds & 1) + ((kinds >> 1) & 1) + ((kinds >> 2) & 1)
        two_kinds += int((named >= 2).sum())
        both += int(((kinds & 3) == 3).sum())
        of_one = abs(float(np.prod(arrays["step_mm"])))
        for bed, ratios in over_labels.items():
            units = int(arrays["lumen"][arrays["bed"] == bed].sum(dtype=np.int64))
            ratios.append(units / 20480.0 * of_one / row[f"lumen_mm3_bed{bed}"])
        _, segments, _, _ = interchange.load(in_depth / "networks" / row["scene"])
        drawn = segments["role"].isin(interchange.TREE_ROLES)
        assert set(segments[drawn]["kind"]) == {1, 2} and set(segments[drawn]["bed"]) == {1}
        assert set(segments[~drawn]["kind"]) == {3}
        wide_and_deep = (arrays["bed"] == 1) & (arrays["kind"] < 3) & (arrays["layer"] >= 4)
        assert wide_and_deep.sum() > 1000
    assert two_kinds > 3000 and 50 < both < two_kinds
    assert (
        "Where several vessels have lumen in a voxel the widest has its `piece`, `kind`, "
        "`bed` and `calibre_um`, and `kinds` and `beds` name them all: "
        f"{two_kinds:,} voxels hold two kinds, {both:,} of them an artery and a vein. A "
        "sum of `lumen` over the voxels of one bed is therefore not the volume of that "
        "bed. The volume and the length of every bed and kind, each drawn by itself, are "
        "columns of `scenes.parquet`. Bed 1 is not the superficial capillaries alone: "
        "every drawn artery and vein has bed 1, wherever it lies."
    ) in of_the_truth(in_depth)
    for bed in (0, 2, 3, 4):
        assert max(over_labels[bed]) < 0.98, bed
    assert 1.0 < min(over_labels[1]) and max(over_labels[1]) < 1.01
    columns = set(pd.read_parquet(in_depth / "scenes.parquet").columns)
    for what in ("artery", "vein", "capillary", "bed0", "bed1", "bed2", "bed3", "bed4"):
        assert {f"lumen_mm3_{what}", f"length_mm_{what}"} <= columns


def test_the_readme_says_what_the_truth_volume_is_not(
    in_depth: Path, every_preset: Path
) -> None:
    """The three paragraphs on what a truth volume is not, word for word, and what of
    them the files can show: a data set holds no array of three axes but those of the
    volume files, and none of them a signal: whole numbers and codes, and the lumen
    diameter of the widest piece; the depth of the first plane of a volume is one
    number for the whole field, under layers that are sloped; and every voxel with
    lumen names a piece of the network."""
    for out in (in_depth, every_preset):
        text = of_the_truth(out)
        assert (
            "The truth volume is geometry. It is no picture of a device and no volume "
            "that a device could deliver: it has no signal, no noise, no tail under a "
            "vessel, no blur of a beam and no motion, and no scan was read to make it. "
            "This data set holds no angiography volume; its pictures are en face "
            "projections of slabs. It is flat at its top: depth is counted from the inner "
            "limiting membrane of the model at each A-scan. A real retina is curved, and "
            "a real volume is not flattened so. It is lumen and nothing else: no vessel "
            "wall, no tissue and no capillary that the network does not have. It is no "
            "model of the nerve head: the vessels that a network has there are tubes as "
            "any others, and the truth draws them where they lie, also where they lie "
            "through each other; a label about the disc is not to be used as the truth of "
            "an eye there. It is the truth of a simulated eye, not a grading: no person "
            "labelled a voxel, and nobody has held it against a real volume. The pictures "
            "of the same scene are drawn by another rule."
        ) in text
    for path in sorted(in_depth.rglob("*.npz")):
        folder = path.relative_to(in_depth).parts[0]
        for name, array in arrays_of(path).items():
            if array.ndim < 3:
                continue
            assert folder in truth.VOLUMES, (path, name)
            assert array.dtype.name == truth.VOLUMES[folder][name]["dtype"], (path, name)
            assert array.dtype.kind in "iu" or name == "calibre_um", (path, name)
    for path in sorted(in_depth.rglob("*.png")):
        assert picture_of(path).ndim == 2
    for row, arrays in volumes_of(in_depth):
        _, segments, _, grid = interchange.load(in_depth / "networks" / row["scene"])
        assert float(arrays["origin_mm"][0]) == pytest.approx(
            0.005 * (int(arrays["first_cell"][0]) + 0.5), rel=1e-12
        )
        assert np.ptp(grid["z_nfl_gcl"]) > 0.02 and np.ptp(grid["z_ilm"]) == 0.0
        has = arrays["lumen"] > 0
        assert np.array_equal(has, arrays["piece"] >= 0)
        assert int(arrays["piece"].max()) < len(segments)


def test_the_readme_counts_where_truth_and_cells_part(in_depth: Path) -> None:
    """The sentence on the other rule by which the pictures are drawn, with its counts
    from the files: the voxels that hold lumen and no cover in the sixteen fine pixels
    of their depth cell, and the reverse; and the scenes whose pictures have one pixel
    an A-scan, by the size of a picture. A projection of the lumen is not the label of
    a slab: there are A-scans over which the label has lumen and the truth has none in
    the cells of the slab."""
    scans = pd.read_parquet(in_depth / "scans.parquet")
    truth_only = cells_only = one_pixel = label_only = 0
    for row, arrays in volumes_of(in_depth):
        lumen = arrays["lumen"]
        cells = arrays_of(in_depth / "cells" / f"{row['scene']}.npz")
        cover = cells["cover"]
        count, a = lumen.shape[:2]
        covered = cover.reshape(count, a, 4, a, 4).any(axis=(2, 4))
        truth_only += int(((lumen > 0) & ~covered).sum())
        cells_only += int((covered & (lumen == 0)).sum())
        still = scans[(scans["scene"] == row["scene"]) & (scans["a_scans_displaced"] == 0)]
        name = still.iloc[0]["id"]
        side = picture_of(in_depth / "images" / "superficial" / f"{name}.png").shape[0]
        one_pixel += side == a
        if side != a:
            continue
        depth = np.arange(count)[:, None, None]
        in_slab = (depth >= cells["slab_first_superficial"]) & (
            depth < cells["slab_end_superficial"]
        )
        projected = ((lumen > 0) & in_slab).any(axis=0)
        label = arrays_of(in_depth / "labels" / f"{name}.npz")["lumen_superficial"]
        label_only += int(((label > 0) & ~projected).sum())
    assert truth_only > 0 and cells_only > 1000 and one_pixel == 2 and label_only > 100
    assert (
        "The pictures of the same scene are drawn by another rule. The instrument draws "
        "every piece as a level tube (`cells/`), so a steep vessel is shorter in depth "
        "in what the pictures are made of than in the truth. "
        f"Here {truth_only:,} voxels hold lumen and no cover, and {cells_only:,} cover "
        "and no lumen. For a scan that did not move, of a scene whose pictures have one "
        f"pixel an A-scan ({one_pixel} of 4 scenes here), the largest `cover` over the "
        "cells of a slab, over 255 and averaged over the 16 fine pixels of each A-scan, "
        "is the label `lumen_<slab>` (the line `label` below; in an eye that is written "
        "as a left eye the line gives the label within a millionth, because it takes "
        "the mean of the fine pixels of a row in the other order). A projection of "
        "`lumen` is not. The eyes have faults of depth"
    ) in of_the_truth(in_depth)


def said_of_voxels_and_vessels(rows: Sequence[Any]) -> str:
    """The two paragraphs of a README on the voxels that lie in layers in which their
    vessels do not belong and on the vessels that lie through each other, as their
    sentences read, with the numbers of the rows of some scenes: stated here a second
    time. A count is the sum over the scenes; of the six lists of a scene the first is
    of the drawn arteries and veins and the others of the vessels of the beds 0 to 4
    that are not drawn."""
    held = np.zeros((6, 12), dtype=np.int64)
    for row in rows:
        held += np.array(json.loads(row["voxels_drawn_and_beds_by_layer"]), dtype=np.int64)
    drawn, fibres, superficial, between = held[0], held[1], held[2], held[5]
    in_layer = held.sum(axis=0)
    pairs = sum(int(row["pairs_through_each_other"]) for row in rows)
    inside = sum(float(row["length_mm_in_drawn_lumen"]) for row in rows)
    return (
        "Counted in voxels, each with the vessel that has it (`piece`; "
        "`voxels_drawn_and_beds_by_layer` of `scenes.parquet`): below the nerve fibre "
        f"layer (`layer` 2 and more), {fibres[2:].sum():,} of the {fibres.sum():,} voxels "
        "of the bed of that layer; below the inner plexiform layer (`layer` 4 and more), "
        f"{superficial[4:].sum():,} of the {superficial.sum():,} voxels of the vessels of "
        "bed 1 that are not drawn; below the inner nuclear layer (`layer` 5 and more), "
        f"{drawn[5:].sum():,} of the {drawn.sum():,} voxels of the drawn arteries and "
        "veins; outside the inner retina (`layer` 0, or 6 and more), "
        f"{between[0] + between[6:].sum():,} of the {between.sum():,} voxels of the "
        "vessels between beds; and below the outer plexiform layer (`layer` 6 and more), "
        f"where a retina has no vessel, {in_layer[6:].sum():,} of the {in_layer.sum():,} "
        f"voxels with lumen, {in_layer[10:].sum():,} of them at or below `z_rpe`, the "
        "surface of the pigment epithelium (`layer` 10 and more). Vessels lie through "
        "each other as well: pieces without a node in common cross in a field with their "
        "lumens through each other where their axes cross, whatever their kinds, in "
        f"{pairs:,} pair{'' if pairs == 1 else 's'} (`pairs_through_each_other`), and the "
        "vessels that are not drawn lie inside the lumen of a drawn artery or vein over "
        f"{inside:,.2f} mm (`length_mm_in_drawn_lumen`), not counting the first stretch "
        "of a vessel that leaves a drawn one. Two vessels that run inside each other "
        "without their axes crossing are not counted where neither is drawn and they are "
        "not an artery and a vein."
    )


def test_the_readme_counts_the_faults_of_depth_of_the_run(
    in_depth: Path, two_patterns: Path
) -> None:
    """The paragraphs on the faults of depth, with their numbers computed from the rows
    of the scenes: the units of lumen that lie in an artery and in a vein at once, their
    share of the lumen of arteries and veins, the table of where the lumen of each bed
    lies among the layers, in per cent of the bed, the voxels that lie in layers in
    which their vessels do not belong, and the vessels that lie through each other. One
    scene is drawn again from its files, each bed by itself and the arteries and the
    veins by themselves and together, and gives the numbers of its row; its voxels are
    counted again by the vessel that has each, and its vessels through each other on
    the graph of its network."""
    for out in (in_depth, two_patterns):
        readme = (out / "README.md").read_text(encoding="utf-8")
        of_section = section(readme, "The truth in depth")
        scenes = pd.read_parquet(out / "scenes.parquet")
        voxel = voxel_mm3(scenes)
        units = int(scenes["lumen_units_artery_and_vein"].sum())
        both = float((scenes["lumen_units_artery_and_vein"] * voxel).sum()) / 20480.0
        either = float((scenes["lumen_mm3_artery"] + scenes["lumen_mm3_vein"]).sum()) - both
        # a unit is a part of a voxel: one count where every voxel has one size, and a
        # count for the A-scans of each distance where the run has two
        counted = f"{units:,} units of lumen"
        if out == two_patterns:
            counted = (
                "0 units of lumen on A-scans 10 um apart and 0 on A-scans 15.625 um apart"
            )
        assert (
            "The eyes have faults of depth, and the truth shows them as they are; none "
            f"is mended. Here {counted} lie in an artery and in a vein at "
            f"once ({100.0 * both / either:.2f} % of the lumen of arteries and veins), "
            "and the lumen of each bed lies among the layers as follows, in per cent of "
            "the bed: | Bed | Layer 0 | Layer 1 |"
        ) in sentences(of_section)
        assert (
            "| A layer is numbered as `layer` of a truth file numbers it: 0 above z_ilm; "
            "1 z_ilm to z_nfl_gcl: the nerve fibre layer; 2 to z_gcl_ipl: the ganglion "
            "cell layer; 3 to z_ipl_inl: the inner plexiform layer; 4 to z_inl_opl: the "
            "inner nuclear layer; 5 to z_opl_onl: the outer plexiform layer; 6 to "
            "z_hfl_onl; 7 to z_elm; 8 to z_ez; 9 to z_rpe; 10 to z_bm; 11 below z_bm. "
            "Every row holds the capillaries, the arterioles and the venules that carry "
            "the label of its bed, and the row of bed 1 holds every drawn artery and vein "
            "as well. Counted in voxels, each with the vessel that has it"
        ) in sentences(of_section)
        of_the_rows = [scene for _, scene in scenes.iterrows()]
        assert (
            f"vein as well. {said_of_voxels_and_vessels(of_the_rows)} "
            "`crossings.parquet` lists"
        ) in sentences(of_section)
        # the table: a row for every bed, a column for every layer
        table = [
            [cell.strip() for cell in line.strip("|").split("|")]
            for line in of_section.splitlines()
            if line.startswith("| ")
        ]
        assert table[0] == ["Bed", *(f"Layer {layer}" for layer in range(12))]
        assert [row[0] for row in table[1:]] == [
            "0 nerve fibre layer",
            "1 superficial",
            "2 intermediate",
            "3 deep",
            "4 between beds",
        ]
        by_bed = np.zeros((5, 12))
        for (_, scene), of_one in zip(scenes.iterrows(), voxel):
            by_bed += np.array(json.loads(scene["lumen_units_by_bed_and_layer"])) * of_one
        for said, in_layers in zip(table[1:], by_bed):
            if in_layers.sum() == 0.0:
                assert said[1:] == ["-"] * 12
                continue
            share = 100.0 * in_layers / in_layers.sum()
            assert said[1:] == [f"{part:.1f}" for part in share]
            assert sum(float(cell) for cell in said[1:]) == pytest.approx(100.0, abs=0.6)
    # the run on two patterns: no artery lies in a vein, and one bed has lumen. Its
    # vein lies below the retina, which the count of the voxels says, and nothing lies
    # through anything
    assert units == 0 and "at once (0.00 % of the lumen" in sentences(of_section)
    with_lumen = [said[0] for said in table[1:] if said[1] != "-"]
    assert with_lumen == ["1 superficial"]
    below = read(
        r"where a retina has no vessel, ([\d,]+) of the ([\d,]+) voxels with lumen, "
        r"([\d,]+) of them at or below `z_rpe`",
        sentences(of_section),
    )
    assert 1000 < below[2] <= below[0] < below[1] == scenes["voxels_lumen"].sum()
    assert "in 0 pairs (`pairs_through_each_other`)" in sentences(of_section)
    assert "over 0.00 mm (`length_mm_in_drawn_lumen`)" in sentences(of_section)
    # the data set in depth has faults of both kinds, in numbers large enough to tell:
    # drawn vessels of it lie below the inner nuclear layer, none of its lumen lies
    # below the outer plexiform layer, the lines of its meshes cross without a node, and
    # they pass through its drawn vessels
    rows = scene_rows(in_depth)
    by_vessel = sum(
        np.array(json.loads(row["voxels_drawn_and_beds_by_layer"])) for row in rows
    )
    assert by_vessel[0, 5:].sum() > 5000 and by_vessel[:, 6:].sum() == 0
    assert sum(row["pairs_through_each_other"] for row in rows) > 400
    assert sum(row["length_mm_in_drawn_lumen"] for row in rows) > 5.0

    # the first scene of plex_3mm of the data set in depth, an eye that is written as a
    # left eye, drawn again from its files
    row = next(row for row in scene_rows(in_depth) if row["preset"] == "plex_3mm")
    assert row["mirrored"]
    nodes, segments, _, _ = interchange.load(in_depth / "networks" / row["scene"])
    centre = (row["centre_x_mm"], row["centre_y_mm"])
    pieces, plane = truth.tubes_of(nodes, segments, centre, row["field_mm"], row["a_scans"])
    layer = arrays_of(in_depth / "truth" / f"{row['scene']}.npz")["layer"]

    def drawn_alone(use: np.ndarray) -> np.ndarray:
        made = tubes.shares(
            pieces, plane, 5.0 * row["first_cell"], 5.0, row["cells"], use=use
        )
        return made["lumen"][:, :, ::-1].astype(np.int64)

    bed, kind = segments["bed"].to_numpy(), segments["kind"].to_numpy()
    in_layers = [
        np.bincount(layer.ravel(), weights=drawn_alone(bed == number).ravel(), minlength=12)
        for number in range(5)
    ]
    assert np.array(in_layers).astype(np.int64).tolist() == json.loads(
        row["lumen_units_by_bed_and_layer"]
    )
    arteries, veins = drawn_alone(kind == 1).sum(), drawn_alone(kind == 2).sum()
    together = drawn_alone((kind == 1) | (kind == 2)).sum()
    assert arteries + veins - together == row["lumen_units_artery_and_vein"] > 100_000
    of_one = 0.01 * 0.01 * 0.005
    assert row["lumen_mm3_artery"] == pytest.approx(arteries / 20480.0 * of_one, rel=1e-12)
    assert row["lumen_mm3_vein"] == pytest.approx(veins / 20480.0 * of_one, rel=1e-12)
    # the voxels of the scene by the vessel that has each, which is its `piece`, and by
    # its layer: counted plainly from the arrays of the file and the roles of the table
    in_file = arrays_of(in_depth / "truth" / f"{row['scene']}.npz")
    has = in_file["lumen"] > 0
    widest = in_file["piece"][has]
    is_drawn = np.isin(segments["role"].to_numpy(), interchange.TREE_ROLES)
    of_list = np.where(is_drawn[widest], 0, 1 + bed[widest])
    by_vessel = np.zeros((6, 12), dtype=np.int64)
    np.add.at(by_vessel, (of_list, in_file["layer"][has]), 1)
    assert by_vessel.tolist() == json.loads(row["voxels_drawn_and_beds_by_layer"])
    assert by_vessel.sum() == row["voxels_lumen"] and (by_vessel.sum(axis=1) > 0).all()
    # and the vessels of its network that lie through each other, counted on its graph
    _, _, meta, _ = interchange.load(in_depth / "networks" / row["scene"])
    through = truth.through_each_other(nodes, segments, meta, centre, row["field_mm"])
    assert through == {name: row[name] for name in through}
    assert through["pairs_through_each_other"] > 100
    assert through["length_mm_in_drawn_lumen"] > 1.0


def test_the_readme_counts_the_lumen_of_both_kinds_for_every_size_of_voxel(
    depth_networks: Path, tmp_path: Path
) -> None:
    """The sentence on the lumen that lies in an artery and in a vein at once, built
    from rows of scenes that are given, so that its numbers are large enough to tell.
    The share is of the lumen that arteries or veins hold, not of the sum of the two.
    And where the presets of a run have A-scans at two distances, the units of lumen
    are counted for each distance: a unit is a part of a voxel, and a unit of a larger
    voxel is more lumen, so their sum over both would be a number of nothing. With one
    distance the sentence is the specified one. A run of the eye in depth on two
    patterns says the same of its files: the lumen that its arteries and veins share
    is one volume, and so many more units on the smaller voxels."""

    def scene(preset: str, pitch_um: float, both: int, of_each: int) -> dict[str, Any]:
        """The row of a scene whose arteries and whose veins hold ``of_each`` voxels of
        lumen each, ``both`` of them together."""
        side_mm = pitch_um / 1000.0
        return {
            "preset": preset,
            "pitch_um": pitch_um,
            "step_depth_mm": 0.005,
            "step_y_mm": -side_mm,
            "step_x_mm": side_mm,
            "lumen_units_artery_and_vein": 20480 * both,
            "lumen_mm3_artery": of_each * 0.005 * side_mm * side_mm,
            "lumen_mm3_vein": of_each * 0.005 * side_mm * side_mm,
            "lumen_units_by_bed_and_layer": json.dumps([[0] * 12] * 5),
            "voxels_drawn_and_beds_by_layer": json.dumps([[0] * 12] * 6),
            "pairs_through_each_other": 0,
            "length_mm_in_drawn_lumen": 0.0,
        }

    def said(scenes: list[dict[str, Any]]) -> str:
        """What a README says of the faults of depth of a data set with these scenes, no
        scan of which says that its network was built with side trees."""
        of_presets = {row["preset"]: {} for row in scenes}
        closed = types.SimpleNamespace(
            scenes=scenes, rows=[], settings={"presets": of_presets}
        )
        return sentences(" ".join(dataset._of_the_faults(closed)))

    # 20 voxels in both of 60 + 60 - 20 that either holds: a fifth, and a sixth of the sum
    assert (
        "none is mended. Here 409,600 units of lumen lie in an artery and in a vein at "
        "once (20.00 % of the lumen of arteries and veins), and the lumen of each bed "
        "lies among the layers"
    ) in said([scene("plex_3mm", 10.0, 20, 60)])
    # two scenes on A-scans 10 um apart and one on A-scans 15.625 um apart, whose voxel
    # has 2.44 times the volume
    rows = [
        scene("plex_3mm", 10.0, 20, 60),
        scene("plex_6mm", 15.625, 8, 40),
        scene("plex_3mm", 10.0, 5, 60),
    ]
    small, large = 0.005 * 0.01 * 0.01, 0.005 * 0.015625 * 0.015625
    in_both = 25 * small + 8 * large
    in_either = 240 * small + 80 * large - in_both
    share = f"{100.0 * in_both / in_either:.2f}"
    assert share == "11.40"
    text = said(rows)
    assert (
        "none is mended. Here 512,000 units of lumen on A-scans 10 um apart and 163,840 "
        "on A-scans 15.625 um apart lie in an artery and in a vein at once (11.40 % of "
        "the lumen of arteries and veins), and the lumen of each bed lies among the "
        "layers"
    ) in text
    assert "675,840" not in text

    # the same in the files of a run: one eye on A-scans 10 um and 15.625 um apart
    out = tmp_path / "out"
    with np.errstate(all="raise"):
        dataset.write_dataset(out, [1], networks=depth_networks, **TWO_PATTERNS)
    scenes = pd.read_parquet(out / "scenes.parquet")
    assert list(scenes["pitch_um"]) == [10.0, 15.625]
    on_small, on_large = (int(units) for units in scenes["lumen_units_artery_and_vein"])
    assert on_small > 100_000 and on_large > 20_000
    assert on_large * large == pytest.approx(on_small * small, rel=0.01)
    in_both = (on_small * small + on_large * large) / 20480.0
    in_either = float((scenes["lumen_mm3_artery"] + scenes["lumen_mm3_vein"]).sum()) - in_both
    assert (
        f"none is mended. Here {on_small:,} units of lumen on A-scans 10 um apart and "
        f"{on_large:,} on A-scans 15.625 um apart lie in an artery and in a vein at once "
        f"({100.0 * in_both / in_either:.2f} % of the lumen of arteries and veins), and "
        "the lumen of each bed lies among the layers"
    ) in of_the_truth(out)


def test_the_readme_counts_voxels_out_of_place_and_vessels_through_each_other() -> None:
    """The two paragraphs on the voxels that lie in layers in which their vessels do not
    belong and on the vessels that lie through each other, built from rows of scenes
    that are given, in which every list and every layer has a number of its own: each
    count of the first paragraph is the sum, over the scenes, of the lists and of the
    layers that its words name, and of no other. The pairs and the length are sums over
    the scenes, one pair is one pair, and a length is given to a hundredth of a mm."""

    def scene(by_vessel: list[list[int]], pairs: int, inside_mm: float) -> dict[str, Any]:
        return {
            "voxels_drawn_and_beds_by_layer": json.dumps(by_vessel),
            "pairs_through_each_other": pairs,
            "length_mm_in_drawn_lumen": inside_mm,
        }

    def said(scenes: list[dict[str, Any]], scans: Sequence[dict[str, Any]] = ()) -> str:
        closed = types.SimpleNamespace(scenes=scenes, rows=list(scans))
        return " ".join(
            [dataset._of_the_layers(closed), dataset._of_vessels_through_each_other(closed)]
        )

    # list g has 100 g + layer + 1 voxels in each layer: 1 to 12 for the drawn vessels,
    # 101 to 112 for bed 0, and so on to 501 to 512 for the vessels between beds
    every = [[100 * of_list + layer + 1 for layer in range(12)] for of_list in range(6)]
    one = said([scene(every, 1, 0.004)])
    assert one == said_of_voxels_and_vessels([scene(every, 1, 0.004)])
    assert (
        "below the nerve fibre layer (`layer` 2 and more), 1,075 of the 1,278 voxels of "
        "the bed of that layer; below the inner plexiform layer (`layer` 4 and more), "
        "1,668 of the 2,478 voxels of the vessels of bed 1 that are not drawn; below the "
        "inner nuclear layer (`layer` 5 and more), 63 of the 78 voxels of the drawn "
        "arteries and veins; outside the inner retina (`layer` 0, or 6 and more), 3,558 "
        "of the 6,078 voxels of the vessels between beds; and below the outer plexiform "
        "layer (`layer` 6 and more), where a retina has no vessel, 9,342 of the 18,468 "
        "voxels with lumen, 3,138 of them at or below `z_rpe`"
    ) in one
    assert "whatever their kinds, in 1 pair (`pairs_through_each_other`)" in one
    assert "a drawn artery or vein over 0.00 mm (`length_mm_in_drawn_lumen`)" in one
    # a second scene: seven voxels of bed 0 in the outer plexiform layer and a thousand
    # of the drawn vessels in the inner plexiform layer, 1,233 pairs and 1,234.5 mm
    few = [[0] * 12 for _ in range(6)]
    few[1][5], few[0][3] = 7, 1000
    two = said([scene(every, 1, 0.004), scene(few, 1233, 1234.5)])
    assert two == said_of_voxels_and_vessels(
        [scene(every, 1, 0.004), scene(few, 1233, 1234.5)]
    )
    assert (
        "(`layer` 2 and more), 1,082 of the 1,285 voxels of the bed of that layer; "
    ) in two
    assert "(`layer` 5 and more), 63 of the 1,078 voxels of the drawn arteries" in two
    assert "has no vessel, 9,342 of the 19,475 voxels with lumen, 3,138 of them" in two
    assert "in 1,234 pairs (`pairs_through_each_other`)" in two
    assert "over 1,234.50 mm (`length_mm_in_drawn_lumen`)" in two
    # a run without a fault of these kinds says so in numbers
    none = said([scene([[0] * 12 for _ in range(6)], 0, 0.0)])
    assert "0 of the 0 voxels with lumen, 0 of them at or below" in none
    assert "in 0 pairs" in none and "over 0.00 mm" in none
    # where a scan says that the network of its scene was built with side trees, the
    # paragraph says how these counts read a side tree, and the counts are the same
    scan = {"eye": 1, "field": "fovea", "preset": "plex_3mm", "side_trees": True}
    with_trees = said([scene(every, 1, 0.004)], [scan])
    assert with_trees.startswith(one) and with_trees != one
    assert with_trees.endswith(
        "In these counts a side tree is an artery or a vein that is not drawn, and its "
        "first stretch is not counted inside the drawn vessel that it leaves."
    )
    assert "side tree" not in one
    assert said([scene(every, 1, 0.004)], [{**scan, "side_trees": False}]) == one


def test_the_readme_counts_the_crossings(in_depth: Path, two_patterns: Path) -> None:
    """The sentence on the crossings, with its five counts from the rows of the table;
    and what it says, in the files: a listed crossing names a drawn artery and a drawn
    vein and no capillary, and the vessel that ``artery_above`` puts on top is the
    upper one in the truth volume, at the A-scan that the row names. A data set whose
    networks list no crossing says so."""
    crossings = pd.read_parquet(in_depth / "crossings.parquet")
    found = crossings[crossings["artery_piece"] >= 0]
    above = int((crossings["artery_above"] == 1).sum())
    measured = found[found["artery_above"] >= 0]
    other = int(((measured["artery_above"] == 1) != measured["artery_on_top"]).sum())
    overlap = int((found["gap_um"] < 0.0).sum())
    without = len(crossings) - len(found)
    assert (len(crossings), above, other, overlap, without) == (20, 12, 4, 8, 4)
    assert (
        f"`crossings.parquet` lists the {len(crossings)} places where a drawn artery "
        "crosses a drawn vein in a field; no crossing of a capillary is listed. "
        "`artery_above` says which of the two is on top in the volume: the artery in "
        f"{above}. `artery_on_top` is the order that the eye planned; the two differ in "
        f"{other} crossings, at the crossing point the two lumens lie through each other "
        f"along depth in {overlap} (`gap_um` below 0), and for {without} no two pieces "
        "were found. Lumens that lie through each other beside a crossing point are not "
        "counted here: the lumen that an artery and a vein both hold is counted above, "
        "wherever it lies. `shown/<id>.npz` says"
    ) in of_the_truth(in_depth)
    apart = 0
    for row, arrays in volumes_of(in_depth):
        _, segments, _, _ = interchange.load(in_depth / "networks" / row["scene"])
        kind, role = segments["kind"].to_numpy(), segments["role"].to_numpy()
        of_scene = found[found["scene"] == row["scene"]]
        assert len(of_scene) == row["crossings"] - row["crossings_without_pieces"] == 4
        for _, crossing in of_scene.iterrows():
            artery, vein = int(crossing["artery_piece"]), int(crossing["vein_piece"])
            assert (kind[artery], kind[vein]) == (1, 2)
            assert {role[artery], role[vein]} <= set(interchange.TREE_ROLES)
            upper = crossing["artery_depth_um"] < crossing["vein_depth_um"]
            assert crossing["artery_above"] == int(upper)
            if crossing["gap_um"] < 0.0:
                continue
            # the two lumens lie apart: each has the voxel of its axis at the A-scan
            where = (int(crossing["row"]), int(crossing["column"]))
            cells = [
                int(crossing[f"{name}_depth_um"] // 5) - row["first_cell"]
                for name in ("artery", "vein")
            ]
            assert (cells[0] < cells[1]) == bool(upper)
            assert arrays["kinds"][(cells[0], *where)] & 1
            assert arrays["kinds"][(cells[1], *where)] & 2
            apart += 1
    assert apart == 8
    assert (
        "`crossings.parquet` lists the places where a drawn artery crosses a drawn vein "
        "in a field, with which of the two is on top in the volume (`artery_above`) and "
        "the order that the eye planned (`artery_on_top`); no crossing of a capillary is "
        "listed. The networks of this data set list no such place in a field."
    ) in of_the_truth(two_patterns)
    assert len(pd.read_parquet(two_patterns / "crossings.parquet")) == 0


# What a README says of the truth of a scan that moved, which no file holds.
DRAWN_FROM_THE_SHIFTS = (
    "the truth as such a scan read it is in no file, and `truth.volume` of the package "
    "draws it from the shifts; for an eye that is written as a left eye the arrays of "
    "the file are turned back with `truth.flipped` before the truth is drawn from their "
    "shifts, and what is drawn is turned with it to lie under them."
)
# What a README says of a data set in which every scan moved: that what a picture shows
# does not lie under it, and where it lies; and what its lines of code give of a scan
# whose A-scans they read through their shifts.
LIES_ELSEWHERE = (
    "so what a picture shows does not lie under it in the truth. Voxel (k, i, j) of "
    "`shown` is that of the A-scan in row i and column j where it stands in the picture"
)
READ_ELSEWHERE = (
    "In a volume of the scan that A-scan read the eye in row i - y / 4 and column j + x / "
    "4 of the truth, to the nearest A-scan, with x and y the two numbers that `shift_px` "
    "holds for it."
)
WHAT_THE_LINES_GIVE = (
    "which read inside the field in every volume: no file holds what lies beside it. What "
    "the A-scan in row i and column j shows of the truth lies in the voxels (k, `row[i, "
    "j]`, `column[i, j]`), to the nearest A-scan and as the first volume read it: "
    "`vessel_read` is the hard label there, laid under the picture, and `not_shown` what "
    "of it the scan could not have shown."
)


def test_the_readme_counts_the_scans_that_did_not_move(
    in_depth: Path, two_patterns: Path, networks: Path, tmp_path: Path
) -> None:
    """The paragraph on what a scan could show, with its counts from the files of the
    scans: the scans without a shift, the presets whose pictures have one pixel an
    A-scan, and the A-scans of the scans that moved which read another place, and
    beside the field. What it says holds in the files: a scan that did not move shows
    the vessels of the truth at rest; for a scan that moved, the truth as the scan
    read it is drawn by ``truth.volume`` from the shifts of its file, differs from the
    truth at rest in displaced A-scans alone, and lies under what the scan could show
    where the truth at rest does not; and a B-scan that a blink took shows nothing,
    unless the device has a second volume."""
    scans = pd.read_parquet(in_depth / "scans.parquet")
    still = displaced = beside = 0
    one_pixel: dict[str, bool] = {}
    for _, scan in scans.iterrows():
        of_scan = arrays_of(in_depth / "shown" / f"{scan['id']}.npz")
        moved, outside = moved_and_beside(of_scan["shift_px"])
        still += moved == 0
        displaced, beside = displaced + moved, beside + outside
        picture = picture_of(in_depth / "images" / "superficial" / f"{scan['id']}.png")
        one_pixel[scan["preset"]] = picture.shape[0] == of_scan["shown"].shape[1]
        vessel = arrays_of(in_depth / "truth" / f"{scan['scene']}.npz")["vessel"] > 0
        shown = of_scan["shown"] > 0
        if moved == 0:
            assert (vessel & shown).sum() > 0.85 * vessel.sum(), scan["id"]
    assert 0 < still < len(scans) and 0 < beside < displaced
    assert one_pixel == {"angiovue_6mm_hd": False, "plex_3mm": True}
    assert (
        "`shown/<id>.npz` says for every voxel whether the scan could have shown flow "
        "there: whether an A-scan read a signal above 0 in that depth cell before any "
        "noise, in a volume that left some of it. It is 0 in a B-scan that a blink took, "
        f"unless a second volume read the place. {still} of {len(scans)} scans did not "
        "move: for them voxel (k, i, j) of `shown` is voxel (k, i, j) of the truth, and "
        f"for the {sum(one_pixel.values())} of {len(one_pixel)} presets of this run "
        "whose pictures have one pixel an A-scan, pixel (i, j) of a picture lies over "
        "it; for the others a pixel and a voxel meet in millimetres, by the lines for a "
        f"pixel and for a voxel. In the scans that moved {displaced:,} A-scans read "
        f"another place (`shift_px`), {beside} of them beside the field, which no file "
        f"holds; {DRAWN_FROM_THE_SHIFTS} `shown` is a mask"
    ) in of_the_truth(in_depth)

    # a scan that moved, on the device of one volume: of an eye that is written as a
    # left eye, so its shifts are turned back into the frame of the eye
    scan = scans[(scans["a_scans_displaced"] > 0) & (scans["preset"] == "plex_3mm")].iloc[0]
    row = next(row for row in scene_rows(in_depth) if row["scene"] == scan["scene"])
    assert row["mirrored"]
    at_rest = arrays_of(in_depth / "truth" / f"{scan['scene']}.npz")
    of_scan = arrays_of(in_depth / "shown" / f"{scan['id']}.npz")
    in_the_eye = truth.flipped(of_scan)["shift_px"]
    nodes, segments, meta, grid = interchange.load(in_depth / "networks" / scan["scene"])
    centre = (row["centre_x_mm"], row["centre_y_mm"])
    as_read = truth.flipped(
        truth.volume(
            nodes,
            segments,
            meta,
            grid,
            centre,
            row["field_mm"],
            row["a_scans"],
            in_the_eye[0],
        )
    )
    off_its_place = (of_scan["shift_px"][0] != 0).any(axis=-1)
    differs = (as_read["lumen"] != at_rest["lumen"]).any(axis=0)
    assert off_its_place.sum() == scan["a_scans_displaced"] > 100
    assert differs.sum() > 100 and not (differs & ~off_its_place).any()
    shown = of_scan["shown"] > 0
    missed_as_read = ((as_read["vessel"] > 0) & ~shown)[:, off_its_place].sum()
    missed_at_rest = ((at_rest["vessel"] > 0) & ~shown)[:, off_its_place].sum()
    assert missed_as_read < 0.6 * missed_at_rest

    # no scan moved, and the pictures of every preset have one pixel an A-scan
    text = of_the_truth(two_patterns)
    assert (
        "unless a second volume read the place. 4 of 4 scans did not move: for them "
        "voxel (k, i, j) of `shown` is voxel (k, i, j) of the truth, and pixel (i, j) of "
        "a picture lies over it, because the pictures of every preset of this run have "
        "one pixel an A-scan. No scan of this data set moved. Of a scan that moves, "
        f"`shift_px` says where every A-scan read; {DRAWN_FROM_THE_SHIFTS} `shown` is a "
        "mask"
    ) in text
    for scan_file in sorted((two_patterns / "shown").glob("*.npz")):
        assert not arrays_of(scan_file)["shift_px"].any()

    # a blink in every scan, on a device of one volume and on one of two
    blinking = {
        "presets": {"plex_3mm": dict(PATTERN), "angiovue_6mm_hd": dict(PATTERN)},
        "randomise": {"blinks_rate": 1.0},
    }
    asked = {"presets": ["plex_3mm", "angiovue_6mm_hd"], "params": blinking}
    out = written(tmp_path / "out", [1], networks, **asked)
    for _, scan in pd.read_parquet(out / "scans.parquet").iterrows():
        bands = json.loads(scan["blink_bands"])
        taken = sorted(
            line
            for band in bands[0]
            for line in range(band["line"], min(band["line"] + band["lines"], 100))
        )
        assert scan["blinks"] == 1 and taken, scan["id"]
        shown = arrays_of(out / "shown" / f"{scan['id']}.npz")["shown"] > 0
        vessel = arrays_of(out / "truth" / f"{scan['scene']}.npz")["vessel"] > 0
        assert vessel[:, taken].any() and shown.any()
        if len(bands) == 1:
            assert not shown[:, taken].any(), scan["id"]
        else:
            assert (vessel & shown)[:, taken].sum() > 0.5 * vessel[:, taken].sum()


def test_the_readme_says_what_shown_and_bed_are_not(in_depth: Path) -> None:
    """The paragraph on what ``shown`` and ``bed`` are not, word for word, and what of
    it the files show: what a scan could show is also 1 beside the lumen, in more
    voxels than hold lumen; laid on the truth as a mask it takes the lower part of the
    wide vessels, the voxels of the hard label that a scan which did not move could
    not have shown lying under a shown voxel of their A-scan, deep in a long column of
    lumen; a cells file has the two arrays of every slab of its preset; and voxels of
    bed 1 lie outside the cells of the superficial slab."""
    assert (
        "`shown` is a mask to lay on the truth, not a label and not a part of the lumen: "
        "the beam is wider than a capillary, so it is also 1 beside a vessel. It is "
        "computed from the instrument's cells. By the rule of the instrument an A-scan "
        "sees no more looks of blood than `looks_max` of its preset, so a scan shows the "
        "upper part of a column of lumen that holds more: laid on the truth as a mask, "
        "`shown` takes the lower part of every wide vessel. It does not say that a vessel "
        "stands out from the noise or from a tail, and a dark line or a shadow that only "
        "dims a vessel does not change it. `bed` is a label of the network and not a slab "
        "of a device; `slab_first_<slab>` and `slab_end_<slab>` of `cells/` say which "
        "depth cells a picture reads. Split by eye."
    ) in of_the_truth(in_depth)
    settings = read_json(in_depth / "run.json")["settings"]
    scans = pd.read_parquet(in_depth / "scans.parquet")
    lower_parts = 0
    for row, arrays in volumes_of(in_depth):
        lumen = arrays["lumen"]
        for _, scan in scans[scans["scene"] == row["scene"]].iterrows():
            name = scan["id"]
            shown = arrays_of(in_depth / "shown" / f"{name}.npz")["shown"] > 0
            assert (shown & (lumen == 0)).sum() > (lumen > 0).sum(), name
            if scan["a_scans_displaced"]:
                continue
            # the lower part of a wide vessel: under a voxel that was shown, with more
            # lumen above it than a voxel of the label that was shown has
            vessel = arrays["vessel"] > 0
            not_shown = vessel & ~shown
            under_a_shown_voxel = np.cumsum(shown, axis=0) > 0
            lumen_above = np.cumsum(lumen > 0, axis=0)
            assert 100 < not_shown.sum() < 0.15 * vessel.sum(), name
            assert not (not_shown & ~under_a_shown_voxel).any(), name
            assert np.median(lumen_above[not_shown]) >= 2 * np.median(
                lumen_above[vessel & shown]
            ), name
            lower_parts += 1
        cells = arrays_of(in_depth / "cells" / f"{row['scene']}.npz")
        slabs = settings["presets"][row["preset"]]["fields"]["slabs"]
        assert len(slabs) >= 3
        assert set(cells) == {
            "cover",
            "first_cell",
            *(f"slab_first_{slab}" for slab in slabs),
            *(f"slab_end_{slab}" for slab in slabs),
        }
        depth = np.arange(lumen.shape[0])[:, None, None]
        outside = (depth < cells["slab_first_superficial"]) | (
            depth >= cells["slab_end_superficial"]
        )
        assert ((arrays["bed"] == 1) & outside).sum() > 1000
    assert lower_parts >= 4
    # the looks that the sentence names are those of the section on the forms
    readme = (in_depth / "README.md").read_text(encoding="utf-8")
    assert "`looks_max` is the most looks of blood that an A-scan sees" in sentences(
        section(readme, "The forms of the presets")
    )


def test_the_readme_says_to_split_by_eye(in_depth: Path) -> None:
    """The last sentences of the section before its lines of code, and what they rest
    on: the two scenes of an eye in this data set, of two presets, are of one network,
    byte for byte, and those of two eyes are scenes of their own."""
    assert (
        "cells a picture reads. Split by eye. Two scenes of one eye show the same "
        "vessels, whatever their field or preset. Reading it, from the directory of the "
        "data set, with numpy, pandas and pyarrow:"
    ) in of_the_truth(in_depth)
    scenes = pd.read_parquet(in_depth / "scenes.parquet")
    for eye in (0, 1):
        first, second = scenes[scenes["eye"] == eye]["scene"]
        assert first != second
        for end in NETWORK_ENDS:
            of_first = (in_depth / "networks" / f"{first}{end}").read_bytes()
            assert of_first == (in_depth / "networks" / f"{second}{end}").read_bytes()
    assert set(pd.read_parquet(in_depth / "scans.parquet")["eye"]) == {0, 1}


def test_the_readme_of_a_field_without_lumen_gives_no_share_of_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A field that holds no lumen: the one vessel of its network lies in the margin.
    The README gives no share of a lumen volume of nothing, says that no voxel holds
    lumen, counts no unit in an artery and a vein and has no per cent for a bed; and
    its lines run as they are written."""
    given = tmp_path / "networks"
    given.mkdir()
    saved(given, "e00000_ffovea", network([vessel((0.0, 0.8), 0.0, 8.0, 40.0)]))
    out = written(
        tmp_path / "out",
        [0],
        given,
        presets=["plex_3mm"],
        amount=0.0,
        fixation=False,
        params={"presets": {"plex_3mm": dict(PATTERN)}},
    )
    (row,) = scene_rows(out)
    assert row["network_segments"] > 100 and row["voxels_lumen"] == row["lumen_units"] == 0
    assert row["voxels_vessel"] == row["voxels_centreline"] == 0
    assert row["first_lumen_cell"] == row["last_lumen_cell"] == -1
    text = of_the_truth(out)
    assert (
        "`vessel` is the hard label of this data set: 1 where a voxel is at least half "
        "lumen or the centre line of a vessel passes through it. Here no voxel holds "
        "lumen. A count of `vessel` voxels is not a volume. Any other threshold on "
        "`lumen` is a rule of your own. Where several vessels have lumen in a voxel"
    ) in text
    assert "0 voxels hold two kinds, 0 of them an artery and a vein." in text
    assert (
        "none is mended. Here 0 units of lumen lie in an artery and in a vein at once, "
        "and the lumen of each bed lies among the layers as follows, in per cent of the "
        "bed: | Bed | Layer 0 |"
    ) in text
    readme = (out / "README.md").read_text(encoding="utf-8")
    of_beds = [
        line.strip("|").split("|")
        for line in section(readme, "The truth in depth").splitlines()
        if re.match(r"\| \d ", line)
    ]
    assert len(of_beds) == 5
    assert all([cell.strip() for cell in cells[1:]] == ["-"] * 12 for cells in of_beds)
    monkeypatch.chdir(out)
    names: dict[str, Any] = {}
    exec("\n".join(lines_on_the_truth(out)), names)
    assert names["same"] and names["lumen_mm3"] == 0.0
    assert not names["vessel"].any() and not names["not_shown"].any()
    assert len(names["voxels"]) == 0 and not names["label"].any()


def test_the_readme_of_a_run_in_which_every_scan_moved_on_another_grid_of_pictures(
    depth_networks: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A run of one preset whose pictures have another number of pixels than its
    pattern has A-scans, with so much motion that both of its scans moved. The README
    says that every scan moved, where what a pixel shows lies, and that no pixel of a
    picture lies over a voxel, with the A-scans that read another place from the rows of
    the scans. Its lines run as they are written: they check the truth of the scene
    against its row, and of the first scan they give the label of a slab at the A-scans,
    which is laid on the pixels of the picture as the labels are (bilinearly), and what
    the scan could not have shown. The lines for a scan that moved run by themselves, and
    draw the truth as the first of them read it. A data set whose one scan moved says so
    of one scan."""
    restless = {
        **PATTERN,
        "export_pixels": 120,
        "motion": {"event_rate": 3.0, "offset_um": 45.0},
    }
    out = written(
        tmp_path / "out",
        [1],
        depth_networks,
        presets=["plex_3mm"],
        scans_per_scene=2,
        params={"presets": {"plex_3mm": restless}},
    )
    scans = pd.read_parquet(out / "scans.parquet")
    assert len(scans) == 2 and (scans["a_scans_displaced"] > 0).all()
    assert list(scans["pixels"]) == [120, 120]
    (row,) = scene_rows(out)
    assert (row["a_scans"], row["pixels"]) == (100, 120)
    displaced = int(scans["a_scans_displaced"].sum())
    beside = int(scans["a_scans_beside_field"].sum())
    text = of_the_truth(out)
    assert (
        f"unless a second volume read the place. Every one of the 2 scans moved, "
        f"{LIES_ELSEWHERE}, and no pixel (i, j) of a picture lies over it: the pictures of "
        "every preset of this run have another number of pixels than A-scans, and a pixel "
        "and a voxel meet in millimetres, by the lines for a pixel and for a voxel. "
        f"{READ_ELSEWHERE} In the scans "
        f"that moved {displaced:,} A-scans read another place (`shift_px`), {beside:,} "
        f"of them beside the field, which no file holds; {DRAWN_FROM_THE_SHIFTS} `shown` "
        "is a mask"
    ) in text
    assert "have one pixel an A-scan (0 of 1 scene here)" in text
    assert (
        "The lines as far as that one need no scan. No scene of this data set has pictures "
        "with one pixel an A-scan, so the lines take the first scan of `scans.parquet` and "
        "work on its A-scans, each read where `shift_px` says. `label` is its label "
        "`lumen_<slab>` before that was laid on the pixels of the picture, right for the "
        f"A-scans of `inside`, {WHAT_THE_LINES_GIVE} Unpacked, the largest array"
    ) in text
    assert "IndexError" not in text
    code, of_a_scan_that_moved, as_it_read = blocks_on_the_truth(out)
    with monkeypatch.context() as patch:
        patch.chdir(out)
        names: dict[str, Any] = {}
        exec("\n".join(code), names)
        of_moved: dict[str, Any] = {}
        exec("\n".join([*of_a_scan_that_moved, *as_it_read]), of_moved)
    # the truth file is the one of its row, and the crossings of the scene are read
    assert names["same"] and names["digest"].hexdigest() == row["truth_sha256"]
    assert names["kinds_there"].shape == (64, row["crossings"]) and row["crossings"] == 5
    # the label of the first scan at its A-scans, laid on the pixels as a label is
    first = scans.iloc[0]
    assert names["scan"]["id"] == first["id"] and names["label"].shape == (100, 100)
    in_file = arrays_of(out / "labels" / f"{first['id']}.npz")[f"lumen_{names['slab']}"]
    assert in_file.shape == (120, 120)
    laid = np.asarray(
        Image.fromarray(names["label"].astype(np.float32)).resize((120, 120), Image.BILINEAR)
    )
    whole = np.asarray(
        Image.fromarray(names["inside"].astype(np.float32)).resize((120, 120), Image.BILINEAR)
    )
    assert (whole > 0.999).mean() > 0.6
    assert np.abs(laid - in_file)[whole > 0.999].max() < 1e-5 < in_file.max()
    # the lines for a scan that moved take the first scan, of an eye that is written as
    # it is, and draw its truth, which parts from the truth file in displaced A-scans
    assert of_moved["moved"]["id"] == first["id"] and not row["mirrored"]
    counted = (int(of_moved["displaced"].sum()), int(of_moved["beside"].sum()))
    assert counted == (first["a_scans_displaced"], first["a_scans_beside_field"])
    as_read = of_moved["as_read"]
    still_truth = arrays_of(out / "truth" / f"{row['scene']}.npz")
    differs = (as_read["lumen"] != still_truth["lumen"]).any(axis=0)
    assert differs.sum() > 100 and not (differs & ~of_moved["displaced"]).any()

    # a data set of one scan, which moved: the same run with its first scan alone
    one = written(
        tmp_path / "one",
        [1],
        depth_networks,
        presets=["plex_3mm"],
        params={"presets": {"plex_3mm": restless}},
    )
    (only,) = [read_json(path) for path in sorted((one / "scans").glob("*.json"))]
    assert (
        only["id"] == first["id"] and only["a_scans_displaced"] == first["a_scans_displaced"]
    )
    assert (
        "unless a second volume read the place. The one scan of this data set moved, "
        f"{LIES_ELSEWHERE}, and no pixel (i, j) of a picture lies over it: the pictures of "
        "every preset of this run have another number of pixels than A-scans, and a pixel "
        "and a voxel meet in millimetres, by the lines for a pixel and for a voxel. "
        f"{READ_ELSEWHERE} In the scan "
        f"that moved {only['a_scans_displaced']:,} A-scans read another place "
        f"(`shift_px`), {only['a_scans_beside_field']:,} of them beside the field, which "
        f"no file holds; {DRAWN_FROM_THE_SHIFTS} `shown` is a mask"
    ) in of_the_truth(one)
    assert len(blocks_on_the_truth(one)) == 3


def blocks_on_the_truth(out: Path) -> list[list[str]]:
    """The lines of code of the section of a README on the truth in depth, in the
    blocks in which they stand between its paragraphs, without their blank lines."""
    readme = (out / "README.md").read_text(encoding="utf-8")
    blocks: list[list[str]] = []
    in_a_block = False
    for line in section(readme, "The truth in depth").splitlines():
        if line.startswith("    "):
            if not in_a_block:
                blocks.append([])
            blocks[-1].append(line[4:])
        if line:
            in_a_block = line.startswith("    ")
    return blocks


def lines_on_the_truth(out: Path) -> list[str]:
    """The lines of code of the section of a README on the truth in depth that read
    the files of a scene and of a scan that did not move, with numpy and pandas: its
    first block."""
    return blocks_on_the_truth(out)[0]


def label_as_read(
    cells: dict[str, np.ndarray], slab: str, rows: np.ndarray, columns: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """The lumen label of a slab as a scan that moved read it, from the arrays of the
    cells file of its scene and the first fine row and the first fine column that every
    A-scan read in every volume, as the lines of a README give them: the largest cover
    over the cells of the slab at the A-scan's own place, over 255, averaged over the
    sixteen fine pixels that the A-scan read and over the volumes. And the A-scans that
    read inside the field in every volume: the file holds no cover beside it."""
    cover = cells["cover"]
    count, side, _ = cover.shape
    depth = np.arange(count)[:, None, None]
    in_slab = (depth >= cells[f"slab_first_{slab}"]) & (depth < cells[f"slab_end_{slab}"])
    inside = ((rows >= 0) & (rows + 3 < side) & (columns >= 0) & (columns + 3 < side)).all(
        axis=0
    )
    total = np.zeros(inside.shape)
    for of_rows, of_columns in zip(rows, columns):
        for down in range(4):
            for along in range(4):
                row = np.clip(of_rows + down, 0, side - 1)
                column = np.clip(of_columns + along, 0, side - 1)
                total += np.where(in_slab, cover[:, row, column], 0).max(axis=0) / 255.0
    return total / (16.0 * len(rows)), inside


def test_the_readme_lines_on_the_truth_run_as_written(
    in_depth: Path, two_patterns: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The lines of code of the section are run as they are written, in the directory
    of a data set with a left and a right eye, a preset whose pictures have one pixel
    an A-scan and one with another export, and scans that moved: once with each of its
    scenes as the first row of the table of the scenes and with the scans of that
    scene as the first rows of the table of the scans. What they give is held against
    the files: the share, the classes and the lumen volume of a truth file; the digest
    of the file against its row; the place of a voxel; the voxel of every node, of
    which the lines keep those in the volume, each in a voxel whose centre line names
    a piece at least as wide; the strand of a voxel; the crossings of the scene, with
    the lumen of the artery and of the vein at the depths of their axes in the A-scan
    of each; the first scan of the table that did not move, among the scenes whose
    pictures have one pixel an A-scan; the label of a slab from the cells of its
    scene, to the bit for an eye that is written as it is and within a millionth for
    one that is written as a left eye; and what that scan could not have shown. Where
    a pixel lies over a voxel, the formula of the README for the place of a pixel
    gives the place of the voxel. The lines that need no scan stand before the first
    that needs one. The lines of a data set that has no such scan are held by the test
    below.

    A data set in which a scan moved has two blocks of lines more, which run by
    themselves, for a scan of an eye that is written as a left eye and for one of an
    eye that is written as it is: where the A-scans of the first scan that moved
    read, which gives the label of that scan from the cells of its scene, and the
    truth as that scan read it, which is what the package draws from the four files
    of the network and the shifts of the file, turned back and forth for a left
    eye. The three blocks also run one after the other in one session. What the
    section says before and after each block is held word for word. Where the shifts
    of a scan reach beyond what the network of its scene holds beside the field, the
    lines that draw its truth stop with the ``ValueError`` of the package, as the
    section says."""
    code = lines_on_the_truth(in_depth)
    assert len(code) == 53 and code[:3] == [
        "import hashlib",
        "import numpy as np",
        "import pandas as pd",
    ]
    assert code == lines_on_the_truth(two_patterns)
    # the lines that need no scan stand before the first that needs one, the digest of
    # the truth file and the crossings among them
    first_of_a_scan = code.index('scans = pd.read_parquet("scans.parquet")')
    for line in (
        'same = digest.hexdigest() == scenes.iloc[0]["truth_sha256"]',
        'crossings = pd.read_parquet("crossings.parquet")',
    ):
        assert code.index(line) < first_of_a_scan
    assert not any("scan[" in line or "still" in line for line in code[:first_of_a_scan])
    # a data set in which a scan moved has the lines for such a scan, in two blocks of
    # their own; one in which none moved gives no line that could not run
    _, of_a_scan_that_moved, as_it_read = blocks_on_the_truth(in_depth)
    assert (len(of_a_scan_that_moved), len(as_it_read)) == (12, 12)
    assert blocks_on_the_truth(two_patterns) == [code]
    assert not pd.read_parquet(two_patterns / "scans.parquet")["a_scans_displaced"].any()
    # what the section says of its lines, word for word: after the first block what
    # `same` and `kinds_there` are and how far the lines need no scan, and, where a scan
    # moved, what stands before and after each of the two other blocks
    said = of_the_truth(in_depth)
    assert (
        "`DATA_DICTIONARY.md` describes every column of the two tables of a network. "
        "`same` is true where the truth file is the one that the row of its scene "
        "describes; the digest is of the arrays and not of the packed file, so it does "
        "not depend on what packed the file. `kinds_there` has a column for every "
        "crossing of the scene: `row` and `column` of `crossings.parquet` index the "
        "volumes as they are written, so it holds what the truth has along depth in the "
        "A-scan of the crossing. The lines as far as that one need no scan. `label` is "
        "right for a scene"
    ) in said
    assert (
        "`abs(step)` as the three spacings. Where the A-scans of a scan that moved read, "
        "with numpy and pandas; these lines run by themselves: import numpy as np"
    ) in said
    assert (
        "beside = off.any(axis=0) # read beside the field in a volume `shift_px` says for "
        "every volume of the scan how far each A-scan read from its own place, x and y in "
        "fine pixels, 4 to an A-scan: from the fine column `fine_columns` and the fine row "
        "`fine_rows` on, it read 4 x 4 fine pixels of `cover` of the cells of its scene, "
        "in the frame of the picture as it is written. `displaced` and `beside` are the "
        "A-scans that `a_scans_displaced` and `a_scans_beside_field` of the row of the "
        "scan count. The truth as that scan read it is drawn with `truth.volume` of the "
        "package (`vivarium_eye_vessels`) from the four files of the network of its scene "
        "in `networks/`; these lines go on from those before them: from "
        "vivarium_eye_vessels.octa.truth import flipped, volume"
    ) in said
    assert said.endswith(
        "# turned to lie under the arrays of the file `as_read` has the arrays of a truth "
        "file: the voxels of every A-scan hold what lies where the A-scan read in the "
        "first volume of the scan, and a device of two volumes has a second truth, of "
        "`shift_px[1]`. `layer` and the grid numbers stay those of the A-scan's own place. "
        "The depth axis holds the lumen of every place that a displaced A-scan can read, "
        "so it can have more cells than the truth file of the scene: `first_cell` of the "
        "arrays says where it begins. Where field and margin of the network end too near "
        "the field for the largest shift of the scan, `truth.volume` raises a `ValueError` "
        "that names the side and the room that it needs."
    )
    # a data set in which no scan moved ends with the paragraph after its one block
    assert of_the_truth(two_patterns).endswith("and `abs(step)` as the three spacings.")
    readme = (in_depth / "README.md").read_text(encoding="utf-8")
    of_a_pixel = [
        line[4:]
        for line in section(readme, "Reading the data").splitlines()
        if line.startswith("    ")
    ]
    of_a_pixel = of_a_pixel[of_a_pixel.index("row, column = 0, 0") + 1 :]
    out = a_copy(in_depth, tmp_path)
    monkeypatch.chdir(out)
    scenes = pd.read_parquet("scenes.parquet")
    scans = pd.read_parquet("scans.parquet")
    assert list(scans["scene"]) == [name for name in scenes["scene"] for _ in range(2)]
    one_pixel = set(scenes[scenes["pixels"] == scenes["a_scans"]]["scene"])
    listed = pd.read_parquet("crossings.parquet")
    described = {each["scene"]: each for each in scene_rows(out)}
    sides, sides_that_moved = set(), set()
    for first in range(len(scenes)):
        in_order = scenes.iloc[[*range(first, len(scenes)), *range(first)]]
        in_order.reset_index(drop=True).to_parquet("scenes.parquet")
        of_scans = scans.iloc[[*range(2 * first, len(scans)), *range(2 * first)]]
        of_scans.reset_index(drop=True).to_parquet("scans.parquet")
        names: dict[str, Any] = {}
        exec("\n".join(code), names)

        # the first scene of the table: its truth file, the place of a voxel, its nodes
        row = scenes.iloc[first]
        in_file = arrays_of(out / "truth" / f"{row['scene']}.npz")
        assert names["share"].dtype == np.float64 and names["share"].max() == 1.0
        assert np.array_equal(names["share"], in_file["lumen"] / 20480.0)
        assert np.array_equal(names["classes"] > 0, in_file["vessel"] > 0)
        assert set(np.unique(names["classes"]).tolist()) == {0, 1, 2, 3}
        assert names["lumen_mm3"] == pytest.approx(row["lumen_mm3"], rel=1e-12)
        across = 5.5 * 0.01 - row["field_mm"] / 2.0
        assert [names["depth_mm"], names["y_mm"], names["x_mm"]] == pytest.approx(
            [
                0.005 * (row["first_cell"] + 12.5),
                row["centre_y_mm"] + row["field_mm"] / 2.0 - 3.5 * 0.01,
                row["centre_x_mm"] + (-across if row["mirrored"] else across),
            ],
            abs=1e-12,
        )
        nodes, segments = names["nodes"], names["segments"]
        voxels, in_volume = names["voxels"], names["in_volume"]
        assert voxels.shape == (int(in_volume.sum()), 3) and len(in_volume) == len(nodes)
        assert (voxels >= 0).all() and (voxels < in_file["lumen"].shape).all()
        # a network holds field and margin: thousands of its nodes lie beside the volume
        assert 2000 < len(voxels) < len(nodes) - 2000
        widest = np.zeros(len(nodes))
        for end in ("a", "b"):
            np.maximum.at(widest, segments[end].to_numpy(), segments["radius"].to_numpy())
        on_axis = in_file["centreline"][tuple(voxels.T)]
        assert (on_axis >= 0).all()
        assert (segments["radius"].to_numpy()[on_axis] >= widest[in_volume]).all()
        piece = in_file["piece"]
        assert np.array_equal(names["strand"][piece < 0], np.full((piece < 0).sum(), -1))
        assert np.array_equal(
            names["strand"][piece >= 0], segments["strand"].to_numpy()[piece[piece >= 0]]
        )
        # the truth file is the one of its row, by its digest
        assert names["same"] and names["digest"].hexdigest() == row["truth_sha256"]
        # the crossings of the scene: in the A-scan of each, as the volumes are written,
        # the truth has lumen of the artery at the depth of its axis and of the vein at
        # that of its own
        here = listed[listed["scene"] == row["scene"]]
        assert names["crossings"].equals(listed) and names["here"].equals(here)
        kinds_there = names["kinds_there"]
        assert kinds_there.shape == (64, 5) and len(here) == row["crossings"] == 5
        with_pieces = 0
        for number, crossing in enumerate(here.itertuples()):
            assert np.array_equal(
                kinds_there[:, number], in_file["kinds"][:, crossing.row, crossing.column]
            )
            if crossing.artery_piece < 0:
                continue
            with_pieces += 1
            for depth_um, bit in ((crossing.artery_depth_um, 1), (crossing.vein_depth_um, 2)):
                cell = math.floor(depth_um / 5.0) - row["first_cell"]
                assert kinds_there[cell, number] & bit, (row["scene"], number, bit)
        assert with_pieces == 4

        # the first scan of the table that did not move, among the scans of the scenes
        # whose pictures have one pixel an A-scan, and its scene
        fitting = of_scans[
            of_scans["scene"].isin(one_pixel) & (of_scans["a_scans_displaced"] == 0)
        ]
        scan = names["scan"]
        assert scan["id"] == fitting.iloc[0]["id"] and scan["a_scans_displaced"] == 0
        picked = scenes[scenes["scene"] == scan["scene"]].iloc[0]
        assert names["scene"] == picked["scene"] and picked["preset"] == "plex_3mm"
        of_scan = arrays_of(out / "labels" / f"{scan['id']}.npz")
        label, in_label_file = names["label"], of_scan[f"lumen_{names['slab']}"]
        assert label.dtype == np.float32 and label.shape == in_label_file.shape
        cover, fine = names["cover"], names["fine"]
        if picked["mirrored"]:
            # within a millionth as the lines give it, and to the bit with the fine
            # pixels of every row in the order of the eye
            assert np.abs(label - in_label_file).max() < 1e-6
            share = fine[:, ::-1].astype(np.float32) / np.float32(255)
            label = share.reshape(100, 4, 100, 4).mean(axis=(1, 3))[:, ::-1]
        assert np.array_equal(label, in_label_file)
        sides.add(bool(picked["mirrored"]))
        assert names["cover_a_scans"].dtype == np.uint16
        assert np.array_equal(
            names["cover_a_scans"],
            cover.reshape(64, 100, 4, 100, 4).astype(np.int64).sum(axis=(2, 4)),
        )
        vessel = names["vessel"]
        shown = arrays_of(out / "shown" / f"{scan['id']}.npz")["shown"] > 0
        assert np.array_equal(names["not_shown"], vessel & ~shown)
        assert 0 < names["not_shown"].sum() < 0.15 * vessel.sum()
        # pixel (i, j) of a picture of this scan lies over voxel (k, i, j)
        place = {"scan": scan, "row": 3, "column": 5}
        exec("\n".join(of_a_pixel), place)
        origin, step = names["truth"]["origin_mm"], names["truth"]["step_mm"]
        assert [place["y_mm"], place["x_mm"]] == pytest.approx(
            [origin[1] + 3 * step[1], origin[2] + 5 * step[2]], abs=1e-12
        )

        # the first scan of the table that moved: the lines for it run by themselves
        moved = of_scans[of_scans["a_scans_displaced"] > 0].iloc[0]
        of_moved: dict[str, Any] = {}
        exec("\n".join(of_a_scan_that_moved), of_moved)
        assert of_moved["moved"]["id"] == moved["id"]
        in_scan_file = arrays_of(out / "shown" / f"{moved['id']}.npz")
        shift_px = of_moved["shift_px"]
        assert np.array_equal(shift_px, in_scan_file["shift_px"])
        counted = (int(of_moved["displaced"].sum()), int(of_moved["beside"].sum()))
        assert counted == truth.displaced(shift_px)
        assert counted == (moved["a_scans_displaced"], moved["a_scans_beside_field"])
        assert counted[0] > 100 and counted[1] > 0
        of_scene = described[moved["scene"]]
        left = of_scene["mirrored"]
        if of_scene["pixels"] == of_scene["a_scans"]:
            # the label of a slab of that scan is the cover of the cells of its scene at
            # the fine pixels that the lines name, in the frame of the picture as
            # written, and not the cover at the A-scan's own place
            cells = arrays_of(out / "cells" / f"{moved['scene']}.npz")
            in_labels = arrays_of(out / "labels" / f"{moved['id']}.npz")["lumen_superficial"]
            as_named, inside = label_as_read(
                cells, "superficial", of_moved["fine_rows"], of_moved["fine_columns"]
            )
            own = 4 * np.arange(100)
            at_rest, _ = label_as_read(
                cells, "superficial", own[None, :, None], own[None, None, :]
            )
            off_its_place = of_moved["displaced"] & inside
            assert off_its_place.sum() > 100 and (~inside).sum() == counted[1]
            assert np.abs(as_named - in_labels)[inside].max() < 1e-6
            assert np.abs(at_rest - in_labels)[off_its_place].max() > 0.5
        # the truth as that scan read it is what the package draws from the four files
        # of the network and the shifts of the first volume in the frame of the eye,
        # turned to lie under the arrays of the file of a left eye
        exec("\n".join(as_it_read), of_moved)
        as_read = of_moved["as_read"]
        network = interchange.load(out / "networks" / moved["scene"])
        centre = (of_scene["centre_x_mm"], of_scene["centre_y_mm"])
        in_the_eye = truth.flipped(in_scan_file)["shift_px"] if left else shift_px
        drawn = truth.volume(
            *network, centre, of_scene["field_mm"], of_scene["a_scans"], in_the_eye[0]
        )
        expected = truth.flipped(drawn) if left else drawn
        assert list(as_read) == list(expected) == list(truth.VOLUMES["truth"])
        for name, array in expected.items():
            assert np.array_equal(as_read[name], array), name
        truth.check(as_read, network[1])
        # it parts from the truth file of the scene in displaced A-scans alone
        still_truth = arrays_of(out / "truth" / f"{moved['scene']}.npz")
        first_volume_moved = (shift_px[0] != 0).any(axis=-1)
        differs = (as_read["lumen"] != still_truth["lumen"]).any(axis=0)
        assert differs.sum() > 100 and not (differs & ~first_volume_moved).any()
        if len(shift_px) == 1:
            # and it lies under what the scan could show where the truth at rest does not
            could = in_scan_file["shown"] > 0
            missed = [
                ((of["vessel"] > 0) & ~could)[:, first_volume_moved].sum()
                for of in (as_read, still_truth)
            ]
            assert missed[0] < 0.6 * missed[1]
        sides_that_moved.add((bool(left), len(shift_px)))
    assert sides == {True, False}
    # a scan of a left eye on the device of one volume, and one of a right eye on the
    # device of two
    assert sides_that_moved == {(True, 1), (False, 2)}

    # the three blocks also run one after the other in one session, and the two for a
    # scan that moved leave the names of the first as they were: `truth` is still the
    # truth file, because the functions of the package are imported by their names
    scenes.to_parquet("scenes.parquet")
    scans.to_parquet("scans.parquet")
    in_one: dict[str, Any] = {}
    exec("\n".join(code), in_one)
    of_the_first = {name: in_one[name] for name in ("truth", "vessel", "label", "scan")}
    exec("\n".join([*of_a_scan_that_moved, *as_it_read]), in_one)
    assert all(in_one[name] is value for name, value in of_the_first.items())
    assert "lumen" in in_one["truth"].files and in_one["as_read"]["lumen"].any()

    # a truth file that is not the one of its row
    scenes.assign(truth_sha256=scenes["truth_sha256"].iloc[::-1].to_numpy()).to_parquet(
        "scenes.parquet"
    )
    names = {}
    exec("\n".join(code), names)
    assert not names["same"]
    # a scan whose shifts reach beyond what the network of its scene holds beside the
    # field: with the centre of the scene of the first scan that moved so near the edge
    # of its network that the truth at rest is still drawn there, the lines that draw the
    # truth as the scan read it stop with the ValueError of the package, which names the
    # side and what the shifts need
    moved = scans[scans["a_scans_displaced"] > 0].iloc[0]
    of_scene = described[moved["scene"]]
    network = interchange.load(out / "networks" / moved["scene"])
    of_network = network[2]["field"]
    assert of_network["centre"] == [0.0, 0.0]
    held = of_network["side"] / 2.0 + of_network["margin"]
    side, a_scans = of_scene["field_mm"], of_scene["a_scans"]
    pieces, _ = truth.tubes_of(*network[:2], (0.0, 0.0), side, a_scans)
    along = pieces.ends_um[:, 1] - pieces.ends_um[:, 0]
    longest_um = float(np.sqrt((along * along).sum(axis=1)).max())
    spare_um = float(pieces.radius_um.max()) + longest_um / 2.0
    first_volume = arrays_of(out / "shown" / f"{moved['id']}.npz")["shift_px"][0]
    largest_um = 2.5 * float(np.abs(first_volume.astype(np.int64)).max())
    assert largest_um >= 2.5
    at_the_edge = held - side / 2.0 - (spare_um + largest_um / 2.0) / 1000.0
    at_rest = truth.volume(*network, (at_the_edge, of_scene["centre_y_mm"]), side, a_scans)
    assert at_rest["lumen"].any()
    scenes.assign(
        centre_x_mm=scenes["centre_x_mm"].where(
            scenes["scene"] != moved["scene"], at_the_edge
        )
    ).to_parquet("scenes.parquet")
    refused = (
        "edge of its network on the side of greater x: .* and "
        f"{re.escape(format(largest_um, 'g'))} um for the shifts"
    )
    with pytest.raises(ValueError, match=refused):
        exec("\n".join([*of_a_scan_that_moved, *as_it_read]), {})
    scenes.to_parquet("scenes.parquet")

    # and on two patterns: eight sample lines to an A-scan, and a deeper axis
    monkeypatch.chdir(two_patterns)
    names = {}
    exec("\n".join(code), names)
    assert names["same"] and names["share"].max() == 1.0
    of_scan = arrays_of(two_patterns / "labels" / f"{names['scan']['id']}.npz")
    assert np.abs(names["label"] - of_scan[f"lumen_{names['slab']}"]).max() < 1e-6
    assert names["label"].max() > 0.9


# Two devices under which the eye drifts, so that every B-scan of every scan lies aside
# of its place: one of one volume, and one of two whose volumes drift each its own way.
DRIFTING: dict[str, Any] = {
    "presets": ["plex_3mm", "angiovue_6mm_hd"],
    "fields": ["fovea"],
    "scans_per_scene": 1,
    "params": {
        "presets": {
            "plex_3mm": {
                **PATTERN,
                "motion": {"drift_um": 3.0, "drift_even": 0.5, "drift_back": 0.02},
            },
            "angiovue_6mm_hd": {**PATTERN, "motion": {"drift_um": 3.0}},
        },
        # no scan with next to no motion
        "randomise": {"motion_shape": 40.0},
    },
}


def test_the_readme_lines_run_where_every_scan_moved(
    depth_networks: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """In a data set of two presets under which the eye drifts every scan moved, of a left
    eye and of a right one. The lines of its README run as they are written, with the scan
    of each scene as the first of the table, and with an A-scan displaced by several fine
    pixels in nearly every B-scan. What they give is held against the files and against
    the package: the label of a slab is that of the label file within a millionth wherever
    an A-scan read inside the field in every volume; the A-scan of the truth that the
    lines name lies half an A-scan at the most from where the A-scan of the picture read;
    the hard label read there is that of the truth that the package draws from the shifts,
    but for the edges of vessels, and that at the A-scan's own place is further from it;
    and most of what was read could be shown. The README says in words what lies where, and
    nothing of a scan that did not move. All its lines also run one after the other."""
    out = tmp_path / "out"
    with np.errstate(all="raise"):
        dataset.write_dataset(out, [0, 1], networks=depth_networks, **DRIFTING)
    scans = pd.read_parquet(out / "scans.parquet")
    assert len(scans) == 4 and (scans["a_scans_displaced"] > 7000).all()
    displaced = int(scans["a_scans_displaced"].sum())
    beside = int(scans["a_scans_beside_field"].sum())
    # no list of a row names a B-scan that the drift displaced, and the README says where
    # that is had
    readme = (out / "README.md").read_text(encoding="utf-8")
    assert (
        "the labels of the scan say where each acted in its pictures. In a scan of "
        "`angiovue_6mm_hd` and `plex_3mm` the eye drifts as well (`drift_um`): nearly every "
        "B-scan was taken a little beside its place, and none of the lists names that. How "
        "far every A-scan read from its place is in the label `displacement_um`, and its "
        "shift along either axis in `shift_px` of `shown/<id>.npz`. The displacement of an "
        "A-scan is cut to" in sentences(section(readme, "What the pictures are"))
    )
    forms = sentences(section(readme, "The forms of the presets"))
    as_read = (
        f"whose fine pixel is 2.5 um, {math.hypot(3.0, 2.5 / math.sqrt(6.0)):.2f} um in the "
        "root mean square of a nominal scan"
    )
    assert (
        f"longer than those of its plan: under `angiovue_6mm_hd`, {as_read}; under "
        f"`plex_3mm`, {as_read}. With a smaller `motion` the steps" in forms
    )
    text = of_the_truth(out)
    assert (
        "unless a second volume read the place. Every one of the 4 scans moved, "
        f"{LIES_ELSEWHERE}, and pixel (i, j) of a picture lies over it, because the "
        "pictures of every preset of this run have one pixel an A-scan. "
        f"{READ_ELSEWHERE} In the scans that moved {displaced:,} A-scans read another "
        f"place (`shift_px`), {beside:,} of them beside the field, which no file holds; "
        f"{DRAWN_FROM_THE_SHIFTS} `shown` is a mask"
    ) in text
    assert (
        "For a scene whose pictures have one pixel an A-scan (4 of 4 scenes here), the "
        "largest `cover` over the cells of a slab, taken for every A-scan where `shift_px` "
        "says that it read, over 255 and averaged over the 16 fine pixels of each A-scan "
        "and over the volumes of the scan, is the label `lumen_<slab>` (the lines that make "
        "`label` below; in an eye that is written as a left eye the lines give the label "
        "within a millionth, because they take the mean of the fine pixels of a row in the "
        "other order). A projection of `lumen` is not."
    ) in text
    assert (
        "The lines as far as that one need no scan. Every scan of a scene whose pictures "
        "have one pixel an A-scan moved, so the lines take the first of them in "
        "`scans.parquet` and read what lies elsewhere through `shift_px`. `label` is its "
        "label `lumen_<slab>`, right for the A-scans of `inside`, "
        f"{WHAT_THE_LINES_GIVE} Unpacked, the largest array of a scene is `cover` of its "
        "cells file, a byte for each of the 16 fine pixels of a voxel: 10.2 MB (millions of "
        "bytes) at the most here, for 64 depth cells on 100 A-scans a side, and the lines "
        "that make `label` hold it with three more arrays of that size."
    ) in text
    assert "IndexError" not in text and "did not move" not in text

    blocks = blocks_on_the_truth(out)
    assert [len(block) for block in blocks] == [69, 12, 12]
    monkeypatch.chdir(out)
    described = {each["scene"]: each for each in scene_rows(out)}
    seen = set()
    for first in range(len(scans)):
        order = [*range(first, len(scans)), *range(first)]
        scans.iloc[order].reset_index(drop=True).to_parquet("scans.parquet")
        names: dict[str, Any] = {}
        exec("\n".join(blocks[0]), names)
        scan = scans.iloc[first]
        assert names["same"] and names["scan"]["id"] == scan["id"]
        in_scan_file = arrays_of(out / "shown" / f"{scan['id']}.npz")
        shift_px = in_scan_file["shift_px"].astype(int)
        # the label of the slab, wherever an A-scan read inside the field
        inside, label = names["inside"], names["label"]
        assert (~inside).sum() == scan["a_scans_beside_field"] < 2000
        in_file = arrays_of(out / "labels" / f"{scan['id']}.npz")[f"lumen_{names['slab']}"]
        assert np.abs(label - in_file)[inside].max() < 1e-6 < in_file[inside].max()
        # the A-scan of the truth over which every A-scan read in the first volume
        row, column = names["row"], names["column"]
        i, j = np.indices((100, 100))
        assert np.abs(row - (i - shift_px[0, ..., 1] / 4.0)).max() <= 0.5
        assert np.abs(column - (j + shift_px[0, ..., 0] / 4.0)).max() <= 0.5
        assert (row != i).any() and (column != j).any()
        # and the hard label there, against the truth as the package draws it
        exec("\n".join([*blocks[1], *blocks[2]]), names)
        assert names["scan"]["id"] == names["moved"]["id"] == scan["id"]
        as_read = names["as_read"]
        above = int(as_read["first_cell"][0]) - int(names["truth"]["first_cell"][0])
        assert above == 0 and as_read["vessel"].shape == names["vessel"].shape
        drawn = as_read["vessel"] > 0
        in_field = names["in_field"]
        # of what lies beside the field no file holds anything, and nor do the lines
        assert not names["vessel_read"][:, ~in_field].any() and drawn[:, ~in_field].any()
        alike = [
            2.0
            * (one & drawn)[:, in_field].sum()
            / (one[:, in_field].sum() + drawn[:, in_field].sum())
            for one in (names["vessel_read"], names["vessel"])
        ]
        assert alike[0] > 0.8 and alike[0] > alike[1] + 0.15, alike
        shown = in_scan_file["shown"] > 0
        read = names["vessel_read"]
        assert np.array_equal(names["not_shown"], read & ~shown)
        assert 0 < names["not_shown"].sum() < 0.3 * read.sum()
        seen.add((bool(described[scan["scene"]]["mirrored"]), len(shift_px)))
    assert seen == {(left, volumes) for left in (True, False) for volumes in (1, 2)}


def test_the_readme_lines_find_a_still_scan_wherever_the_data_set_has_one(
    in_depth: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Among the scans of the scenes whose pictures have one pixel an A-scan the lines
    of the README take the first of the table of the scans that did not move,
    whichever scene it is of, and the README says so. Where the first such scene has no
    such scan they go on to the next. The scans of a scene on another grid of pictures are
    no such scans, also where they did not move: a data set that has only those gets lines
    that read a scan of one of the other scenes through its shifts."""
    assert (
        "The lines as far as that one need no scan. `label` is right for a scene whose "
        "pictures have one pixel an A-scan and `not_shown` for a scan that did not move: "
        "among the scans of such scenes the lines pick the first of `scans.parquet` that "
        "did not move, whichever scene it is of. Unpacked, the largest array"
    ) in of_the_truth(in_depth)
    code = "\n".join(lines_on_the_truth(in_depth))
    out = a_copy(in_depth, tmp_path)
    monkeypatch.chdir(out)
    scenes, scans = pd.read_parquet("scenes.parquet"), pd.read_parquet("scans.parquet")
    first, second = scenes[scenes["pixels"] == scenes["a_scans"]]["scene"]
    # the first scene of one pixel an A-scan has no scan that did not move
    scans.loc[scans["scene"] == first, "a_scans_displaced"] = 1
    still = scans[(scans["scene"] == second) & (scans["a_scans_displaced"] == 0)]
    assert len(still) == 2
    scans.to_parquet("scans.parquet")
    names: dict[str, Any] = {}
    exec(code, names)
    assert names["scan"]["id"] == still.iloc[0]["id"] and names["scene"] == second
    assert names["same"] and names["not_shown"].any()
    of_scan = arrays_of(out / "labels" / f"{names['scan']['id']}.npz")
    assert np.array_equal(names["label"], of_scan[f"lumen_{names['slab']}"])
    # and of that scene only the last scan
    scans.loc[scans["id"] == still.iloc[0]["id"], "a_scans_displaced"] = 1
    scans.to_parquet("scans.parquet")
    names = {}
    exec(code, names)
    assert names["scan"]["id"] == still.iloc[1]["id"] == scans.iloc[-1]["id"]
    # no scan of a scene of one pixel an A-scan is left: the scans of the two other
    # scenes that did not move are not taken in their place
    of_those = scans["scene"].isin([first, second])
    assert (scans[~of_those]["a_scans_displaced"] == 0).any()
    rows = [
        {**row, "a_scans_displaced": 1 if row["scene"] in (first, second) else 0}
        for row in scans.to_dict("records")
    ]
    closed = types.SimpleNamespace(rows=rows, scenes=scenes.to_dict("records"))
    taken, at_rest = dataset._scan_of_the_lines(closed)
    assert (taken["id"], at_rest) == (scans[of_those].iloc[0]["id"], False)
    assert not all(row["a_scans_displaced"] for row in rows)


def test_the_readme_gives_the_size_of_the_largest_array_of_a_scene(
    in_depth: Path, two_patterns: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The README says how large the largest array of a scene is when it is unpacked:
    the cover of the cells of the scene that has the most fine pixels in depth, in
    millions of bytes, from the rows of the scenes. Held against the files: no array
    of a data set is larger than its largest cover, which has that size, in the scene
    of the cells and the A-scans that the sentence names. And the lines that make the
    label of a slab hold two more arrays of that size: the cells of the slab on the
    fine grid, and the cover in them."""
    for out, cells, megabytes in ((in_depth, 64, "10.2"), (two_patterns, 80, "12.8")):
        assert (
            "whichever scene it is of. Unpacked, the largest array of a scene is `cover` of its cells "
            f"file, a byte for each of the 16 fine pixels of a voxel: {megabytes} MB "
            f"(millions of bytes) at the most here, for {cells} depth cells on 100 A-scans "
            "a side, and the lines that make `label` hold it with two more arrays of that "
            "size. A network that takes (channel, depth, height, width) gets `share[None]`"
        ) in of_the_truth(out)
        largest: dict[tuple[str, str], int] = {}
        for path in sorted(out.rglob("*.npz")):
            folder = path.relative_to(out).parts[0]
            for name, array in arrays_of(path).items():
                largest[folder, name] = max(largest.get((folder, name), 0), array.nbytes)
        assert max(largest, key=lambda held: largest[held]) == ("cells", "cover")
        of_cover = largest["cells", "cover"]
        assert of_cover == cells * 16 * 100 * 100 and f"{of_cover / 1e6:.1f}" == megabytes
        scenes = pd.read_parquet(out / "scenes.parquet")
        assert of_cover == int((scenes["cells"] * 16 * scenes["a_scans"] ** 2).max())
    monkeypatch.chdir(in_depth)
    names: dict[str, Any] = {}
    exec("\n".join(lines_on_the_truth(in_depth)), names)
    cover, in_slab = names["cover"], names["in_slab"]
    assert cover.nbytes == in_slab.nbytes == np.where(in_slab, cover, 0).nbytes == 10_240_000


# How far the lumen of a voxel may lie from that of the same place in a field whose
# centre was moved there, units: the sample lines of the two stand at the same places
# to a last digit, so a chord can end a step of depth earlier or later on a line.
SAME_PLACE_UNITS = 32


def test_the_truth_of_a_scan_that_moved_is_drawn_from_the_shifts_of_its_file(
    in_depth: Path,
) -> None:
    """A recipient draws the truth as a scan that moved read it from the network and
    from ``shift_px`` of the file of the scan, as the README and the data dictionary
    say: for an eye that is written as a left eye from the arrays of the file turned
    back with ``truth.flipped``. Held against a plain reading: an A-scan with the shift
    (x, y) in the frame of the eye holds what the truth at rest has there in a field
    whose centre lies x fine pixels towards greater x and y towards superior. Turned
    back, the truth of a left eye is that reading in every displaced A-scan; drawn from
    the shifts as the file has them it is another truth, and nothing refuses it."""
    scans = pd.read_parquet(in_depth / "scans.parquet")
    rows = {row["scene"]: row for row in scene_rows(in_depth)}
    moved = scans[scans["a_scans_displaced"] > 0]
    assert {bool(rows[name]["mirrored"]) for name in moved["scene"]} == {True, False}
    for _, scan in moved.iterrows():
        row = rows[scan["scene"]]
        of_file = arrays_of(in_depth / "shown" / f"{scan['id']}.npz")
        of_eye = truth.flipped(of_file) if row["mirrored"] else of_file
        network = interchange.load(in_depth / "networks" / scan["scene"])
        centre = (row["centre_x_mm"], row["centre_y_mm"])
        side, a_scans = row["field_mm"], row["a_scans"]
        fine_mm = side / a_scans / 4.0

        def parts_from_the_reading(shifts: np.ndarray, in_the_eye: np.ndarray) -> float:
            """The share of the voxels with lumen in the displaced A-scans of a volume
            in which a truth drawn from ``shifts`` is not what lies where the A-scan
            read, by its shifts in the frame of the eye."""
            drawn = truth.volume(*network, centre, side, a_scans, shifts)
            truth.check(drawn, network[1])
            compared = parted = 0
            for x, y in np.unique(in_the_eye.reshape(-1, 2), axis=0).tolist():
                if (x, y) == (0, 0):
                    continue
                there = (centre[0] + x * fine_mm, centre[1] + y * fine_mm)
                at_rest = truth.volume(*network, there, side, a_scans)
                assert at_rest["first_cell"][0] == drawn["first_cell"][0]
                read_so = (in_the_eye == (x, y)).all(axis=-1)
                mine = drawn["lumen"][:, read_so].astype(np.int64)
                reading = at_rest["lumen"][:, read_so].astype(np.int64)
                compared += int(((mine > 0) | (reading > 0)).sum())
                parted += int((np.abs(mine - reading) > SAME_PLACE_UNITS).sum())
            assert compared > 1000
            return parted / compared

        for as_written, in_the_eye in zip(of_file["shift_px"], of_eye["shift_px"]):
            if not in_the_eye.any():
                continue
            assert parts_from_the_reading(in_the_eye, in_the_eye) == 0.0, scan["id"]
            if row["mirrored"]:
                # the x of a shift has the other sign in the file of a left eye
                assert (as_written[..., 0] != in_the_eye[..., 0]).any()
                assert parts_from_the_reading(as_written, in_the_eye) > 0.5, scan["id"]
            else:
                assert np.array_equal(as_written, in_the_eye)
    # the documents of the data set say it where a recipient reads of the shifts
    assert DRAWN_FROM_THE_SHIFTS in of_the_truth(in_depth)
    of_shifts = rows_of_the_dictionary(in_depth)["shown/<id>.npz"]["shift_px"][-1]
    assert (
        "For an eye that is written as a left eye (`mirrored`) the columns are turned "
        "round and the x of every shift has the other sign than in the eye: "
        "`truth.flipped` of the arrays of the file gives the shifts in the frame of the "
        "eye, which is the frame in which `truth.volume` takes shifts."
    ) in of_shifts
    assert "in the frame of the eye" in sentences(str(truth.volume.__doc__))
    assert ":func:`flipped` of the arrays of the file gives the shifts of the eye" in (
        sentences(str(truth.volume.__doc__))
    )


def test_the_dictionary_describes_every_column_of_the_files_of_a_network(
    in_depth: Path, tmp_path: Path
) -> None:
    """The data dictionary of a data set describes the two tables of the network of a
    scene column by column and the keys of its description in one paragraph, from one
    table of the module. That table has every column and every key of the exchange
    format and no other, each of the kind that the format gives it; the files of a
    data set have those columns; the codes of a kind and of a bed are read from their
    sentences; and a piece has a strand or a segment of a drawn vessel, never both, as
    the README says where its lines read ``strand``."""
    nodes_file, segments_file, description_file = dataset.NETWORK_TABLES
    assert (nodes_file, segments_file, description_file) == (
        "networks/<prefix>_nodes.parquet",
        "networks/<prefix>_segments.parquet",
        "networks/<prefix>.json",
    )
    of_format = {
        nodes_file: interchange.NODE_COLUMNS,
        segments_file: interchange.SEGMENT_COLUMNS,
    }
    for place, columns in of_format.items():
        described = dataset.NETWORK_TABLES[place][1]
        assert [column.name for column in described] == list(columns), place
        for column in described:
            kind = "number" if columns[column.name].kind == "f" else "whole number"
            assert column.kind == kind and column.meaning.endswith("."), column.name
    keys = [column.name for column in dataset.NETWORK_TABLES[description_file][1]]
    assert keys == list(interchange.DESCRIPTION_KEYS)

    # as the dictionary of a data set has them, and as its files have them
    dictionary = (in_depth / "DATA_DICTIONARY.md").read_text(encoding="utf-8")
    of_networks = section(dictionary, "Networks")
    assert re.findall(r"^### `(.*)`$", of_networks, re.M) == list(dataset.NETWORK_TABLES)
    rows = rows_of_the_dictionary(in_depth)
    for row in scene_rows(in_depth):
        for place, columns in of_format.items():
            in_file = pq.read_schema(in_depth / place.replace("<prefix>", row["scene"]))
            assert in_file.names == list(rows[place]) == list(columns), place
            for name, (kind, unit, _) in rows[place].items():
                whole = pa.types.is_integer(in_file.field(name).type)
                assert kind == ("whole number" if whole else "number"), name
                assert pa.types.is_floating(in_file.field(name).type) != whole, name
        described = read_json(in_depth / "networks" / f"{row['scene']}.json")
        assert set(keys) <= set(described)
    of_description = sentences(of_networks.split(f"### `{description_file}`")[1])
    places = [of_description.index(f"`{key}`, ") for key in keys]
    assert places == sorted(places)
    units = {name: unit for name, (_, unit, _) in rows[segments_file].items()}
    assert (units["radius"], units["flow"], units["speed"]) == ("mm", "mm^3/s", "mm/s")
    assert {name: unit for name, (_, unit, _) in rows[nodes_file].items()} == {
        "x": "mm",
        "y": "mm",
        "depth": "mm",
        "pressure": "mmHg",
        "tree_node": "",
    }
    # the two columns that name the node table of the eye: which node is that of a row and
    # which piece is of its segment, and that the vessels of an eye with side trees wind
    # beside that table
    assert rows[nodes_file]["tree_node"][-1] == (
        "The row of the node table of the eye, which is the table of its drawn arteries and "
        "veins and is not in this data set, whose node this is; -1 for any other node, a "
        "node of a stem inside a segment among them. In a network with side trees the drawn "
        "vessels wind beside the node table, and the node does not stand at the place of "
        "the row."
    )
    assert rows[segments_file]["tree_segment"][-1] == (
        "For a piece of a drawn artery or vein: the row of the node table of the eye, which "
        "is the table of its drawn arteries and veins and is not in this data set, of whose "
        "segment, from the parent of the row to the row, the piece is. The pieces with one "
        "number are one stretch of a drawn vessel; a stem ends at a tip of its own, which "
        "can lie inside the segment. -1 for every other piece."
    )
    # the codes, read from the sentences, and the units against a truth file
    kinds = {
        int(code): name
        for code, name in re.findall(r"(\d) (\w+)[;.]", rows[segments_file]["kind"][-1])
    }
    assert kinds == interchange.KIND_NAMES
    beds = [
        int(code)
        for code in re.findall(
            r"(\d) (?:of|super|inter|deep|for)", rows[segments_file]["bed"][-1]
        )
    ]
    assert beds == [*interchange.BEDS, interchange.CONNECTING]
    for row, arrays in volumes_of(in_depth):
        _, segments, described, _ = interchange.load(in_depth / "networks" / row["scene"])
        assert set(segments["kind"]) <= set(kinds) and set(segments["bed"]) <= set(beds)
        assert segments["role"].max() < len(described["roles"])
        # a radius in mm: twice a thousand times it is the calibre of a voxel, in um
        piece = arrays["piece"]
        calibre = np.float32(2.0 * (segments["radius"].to_numpy() * 1000.0))
        assert np.array_equal(arrays["calibre_um"][piece >= 0], calibre[piece[piece >= 0]])
        # a piece of a drawn vessel has no strand and names its segment; any other piece
        # has a strand and no segment
        drawn = np.isin(segments["role"], interchange.TREE_ROLES)
        assert drawn.any() and not drawn.all()
        assert np.array_equal(segments["strand"] == -1, drawn)
        assert np.array_equal(segments["tree_segment"] >= 0, drawn)
        assert (segments[~drawn]["strand"] >= 0).all()
    assert (
        "`strand` names, for a voxel, the vessel between two junctions that its piece "
        "belongs to; a piece of a drawn artery or vein has no strand (-1) and names its "
        "stretch of the drawn vessel in the column `tree_segment` of the segments, and "
        "`DATA_DICTIONARY.md` describes every column of the two tables of a network. "
        "`same` is true"
    ) in of_the_truth(in_depth)
    # a table of a network with a column that the dictionary does not describe is refused
    out = a_copy(in_depth, tmp_path)
    of_a_scene = out / "networks" / f"{scene_rows(out)[0]['scene']}_nodes.parquet"
    pd.read_parquet(of_a_scene).assign(height=0.0).to_parquet(of_a_scene, index=False)
    with pytest.raises(DatasetError, match="_nodes.parquet has the columns .*'height'"):
        dataset.check_dictionary(out)


def test_a_file_that_cannot_be_written_ends_the_run_in_one_sentence(
    networks: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A disk that is full while the files of a scene or of a scan are written ends the
    run as an error of the run: a sentence that names the scene and the file, by the
    function and by the command, and no traceback. What was written before stays, with
    a part of the file; the same command writes the scene again and closes the data
    set, with the bytes of a run that was not stopped."""
    whole = written(tmp_path / "whole", [3], networks, **PLEX_SMALL)
    write_bytes = Path.write_bytes

    def full_at(folder: str) -> None:
        def write(path: Path, data: bytes) -> int:
            if path.parent.name == folder:
                write_bytes(path, data[: len(data) // 2])
                raise OSError(errno.ENOSPC, os.strerror(errno.ENOSPC))
            return write_bytes(path, data)

        monkeypatch.setattr(Path, "write_bytes", write)

    what_stays = (
        "What was written before stays, and a part of a file may be there: once the "
        "directory takes files again, the same command writes the scene or the scan "
        "that has no row again and goes on from there."
    )
    out = tmp_path / "out"
    full_at("truth")
    said = (
        "Eye 3, field 'fovea', preset 'plex_3mm': the file truth/e00003_ffovea_p4.npz "
        f"could not be written (No space left on device). {what_stays}"
    )
    with pytest.raises(DatasetError, match=re.escape(said)):
        written(out, [3], networks, **PLEX_SMALL)
    left = sorted(path.relative_to(out).as_posix() for path in out.rglob("*.*"))
    assert left == [
        *(f"networks/e00003_ffovea_p4{end}" for end in sorted(NETWORK_ENDS)),
        "run.json",
        "truth/e00003_ffovea_p4.npz",
    ]
    part = out / "truth" / "e00003_ffovea_p4.npz"
    assert 0 < part.stat().st_size < (whole / "truth" / part.name).stat().st_size
    asked = ["--eyes", "3", "--presets", "plex_3mm", "--fields", "fovea", "--amount", "0"]
    asked += ["--networks", str(networks)]
    asked += ["--params", str(a_params_file(tmp_path, PLEX_SMALL["params"]))]
    result = CliRunner().invoke(dataset.main, [str(out), *asked])
    assert result.exit_code == 1 and isinstance(result.exception, SystemExit)
    assert said in sentences(result.output) and "Traceback" not in result.output
    # a file of a scan: its labels
    full_at("labels")
    with pytest.raises(
        DatasetError,
        match="the file labels/e00003_ffovea_p4_s000.npz could not be written "
        r"\(No space left on device\)\. What was written before stays",
    ):
        written(out, [3], networks, **PLEX_SMALL)
    assert (out / "scenes" / "e00003_ffovea_p4.json").is_file()
    assert not (out / "scans").exists()
    monkeypatch.undo()

    # the network is written by the exchange format, which does not say which file
    def too_large(*given: Any, **named: Any) -> None:
        raise OSError(errno.EFBIG, "Error writing bytes to file")

    other = tmp_path / "other"
    with monkeypatch.context() as patch:
        patch.setattr(interchange, "save", too_large)
        with pytest.raises(DatasetError) as stopped:
            written(other, [3], networks, **PLEX_SMALL)
    assert (
        "Eye 3, field 'fovea', preset 'plex_3mm': the four files of its network, "
        "networks/e00003_ffovea_p4..., could not all be written (Error writing bytes to "
        f"file). {what_stays}"
    ) == str(stopped.value)
    assert sorted(path.name for path in other.iterdir()) == ["run.json"]
    # the directory takes files again: the same command goes on, and the data set is
    # the one of a run that was never stopped
    written(out, [3], networks, **PLEX_SMALL)
    dataset.check_dictionary(out)
    ours, theirs = files_of(out), files_of(whole)
    assert sorted(ours) == sorted(theirs)
    assert all(ours[place] == theirs[place] for place in ours if "times/" not in place)


def test_a_truth_file_that_is_damaged_is_refused_at_the_closing_step_with_the_way_out(
    in_depth: Path, depth_networks: Path, tmp_path: Path
) -> None:
    """The closing step computes the digest of the arrays of every truth file and holds
    it against the row of its scene. A file that is cut short, and a file that opens
    and holds other arrays, are refused in one sentence that names the file and says
    how it is written again; the data set is then left without a README. The way out
    is the one that the sentence says: without the row of its scene the command draws
    the scene again, and the files are the bytes that they were."""
    out = a_copy(in_depth, tmp_path)
    scene = scene_rows(out)[1]["scene"]
    place = out / "truth" / f"{scene}.npz"
    whole = place.read_bytes()
    way_out = (
        f": remove the row of its scene, scenes/{scene}.json, and run the command that "
        "made the data set again, which then writes the file again."
    )

    place.write_bytes(whole[: len(whole) // 2])
    # the check of the dictionary names the file with the way out
    with pytest.raises(DatasetError) as not_read:
        dataset.check_dictionary(out)
    assert f"truth/{scene}.npz cannot be read (" in str(not_read.value)
    assert way_out[:-1] in str(not_read.value)
    with pytest.raises(DatasetError) as cut_short:
        dataset.finish_dataset(out)
    said = str(cut_short.value)
    assert said.startswith(f"truth/{scene}.npz of the data set in {out} cannot be read (")
    assert said.endswith(
        f"), so it is not the truth that the row of its scene describes{way_out}"
    )
    assert not (out / "README.md").exists()

    # a file that opens, with one unit of lumen more in one voxel: the check of the
    # dictionary reads the heads of its arrays and passes it, the closing step does not
    arrays = arrays_of(in_depth / "truth" / f"{scene}.npz")
    arrays["lumen"][20, 50, 50] += 1
    place.write_bytes(dataset._npz(arrays))
    with pytest.raises(DatasetError) as no_readme:
        dataset.check_dictionary(out)
    assert str(no_readme.value).endswith("do not fit: the files 'README.md' are not there.")
    with pytest.raises(DatasetError) as changed:
        dataset.finish_dataset(out)
    assert str(changed.value) == (
        f"truth/{scene}.npz of the data set in {out} holds other arrays than the row of "
        "its scene describes (their SHA-256 is not its `truth_sha256`): the file was "
        f"changed or damaged after it was written{way_out}"
    )
    assert not (out / "README.md").exists()
    # the command that made the data set does not write a scene that has its row
    with pytest.raises(DatasetError, match="holds other arrays than the row"):
        dataset.write_dataset(out, [0, 1], networks=depth_networks, **IN_DEPTH)
    assert place.read_bytes() != whole
    # the way out
    (out / "scenes" / f"{scene}.json").unlink()
    dataset.write_dataset(out, [0, 1], networks=depth_networks, **IN_DEPTH)
    assert place.read_bytes() == whole
    assert files_of(out) == files_of(in_depth)
    # what a scan could show is written again by the row of its scan
    scan = pd.read_parquet(out / "scans.parquet")["id"].iloc[0]
    (out / "shown" / f"{scan}.npz").write_bytes(b"no archive")
    with pytest.raises(
        DatasetError,
        match=re.escape(
            f"shown/{scan}.npz cannot be read (File is not a zip file): remove the row "
            f"of its scan, scans/{scan}.json, and run the command that made the data "
            "set again, which then writes the file again"
        ),
    ):
        dataset.finish_dataset(out)


def test_a_scan_that_showed_flow_outside_the_axis_of_its_scene_counts_it(
    tmp_path: Path,
) -> None:
    """A capillary 12 um beside the border of the field and below the standard depth
    axis: the volumes of the scene have the standard axis, because no lumen over the
    field asks for more, and the beam of the A-scans of the border row reads the
    capillary in two depth cells that the axis does not hold. The file of the scan
    leaves them out, and its row counts them; the dictionary says what the count is."""
    given = tmp_path / "networks"
    given.mkdir()
    over_the_field = vessel((0.0, 0.0), 0.0, 10.0, 100.0)
    beside = vessel((0.0, 0.512), 0.0, 10.0, 330.0)
    saved(given, "e00001_ffovea", network([over_the_field, beside]))
    saved(given, "e00002_ffovea", network([over_the_field]))

    out = written(tmp_path / "out", [1, 2], given, fixation=False, **PLEX_SMALL)

    scans = pd.read_parquet(out / "scans.parquet").set_index("eye")
    scenes = pd.read_parquet(out / "scenes.parquet").set_index("eye")
    assert list(scenes["cells"]) == [truth.CELLS] * 2
    assert list(scenes["first_cell"]) == [truth.FIRST_CELL] * 2
    assert scans.loc[1]["voxels_shown_outside_axis"] == 200
    assert scans.loc[2]["voxels_shown_outside_axis"] == 0
    assert scans.loc[1]["voxels_shown"] == scans.loc[2]["voxels_shown"] == 800
    for eye in (1, 2):
        shown = arrays_of(out / "shown" / f"{scans.loc[eye]['id']}.npz")["shown"]
        assert shown.shape == (truth.CELLS, 100, 100) and shown.sum() == 800
    of_scans = rows_of_the_dictionary(out)["scans.parquet"]
    assert of_scans["voxels_shown_outside_axis"][:2] == ["whole number", "voxels"]
    assert (
        "in depth cells of the instrument that the volumes of its scene do not hold: "
        "its file under shown/ leaves them out."
    ) in of_scans["voxels_shown_outside_axis"][2]
    of_shown = rows_of_the_dictionary(out)["shown/<id>.npz"]["shown"][-1]
    assert "the row of the scan counts the voxels (`voxels_shown_outside_axis`)" in of_shown
    dataset.check_dictionary(out)


def test_a_crossing_at_one_depth_is_counted_in_the_row_of_its_scene_and_in_the_readme(
    tmp_path: Path,
) -> None:
    """An artery that three veins cross: one below it, one above it, and one at its own
    depth, where neither vessel is on top. The row of the scene counts the third, so
    that the artery above, the vein above, the crossings without pieces and those at
    one depth add up to the listed crossings, and the README says in how many
    crossings neither vessel is on top."""
    given = tmp_path / "networks"
    given.mkdir()
    vessels = [
        vessel((0.0, 0.0), 0.0, 20.0, 60.0, kind=1),
        vessel((-0.2, 0.0), 90.0, 30.0, 120.0, kind=2),
        vessel((0.2, 0.0), 90.0, 30.0, 20.0, kind=2),
        vessel((0.0, 0.0), 90.0, 30.0, 60.0, kind=2),
    ]
    nodes, segments, meta, grid = as_format(network(vessels))
    meta["crossings"] = [{"x": x, "y": 0.0, "artery_on_top": True} for x in (-0.2, 0.2, 0.0)]
    interchange.save(given / "e00001_ffovea", nodes, segments, meta, grid)

    out = written(tmp_path / "out", [1], given, fixation=False, **PLEX_SMALL)

    (row,) = scene_rows(out)
    counts = {name: value for name, value in row.items() if name.startswith("crossings")}
    assert counts == {
        "crossings": 3,
        "crossings_artery_above": 1,
        "crossings_order_not_as_planned": 1,
        "crossings_lumens_overlap": 1,
        "crossings_without_pieces": 0,
        "crossings_at_one_depth": 1,
    }
    crossings = pd.read_parquet(out / "crossings.parquet")
    assert list(crossings["artery_above"]) == [1, 0, -1]
    assert (crossings["artery_piece"] >= 0).all()
    assert list(crossings["gap_um"]) == [35.0, 15.0, -25.0]
    vein_above = int((crossings["artery_above"] == 0).sum())
    assert row["crossings"] == (
        row["crossings_artery_above"]
        + vein_above
        + row["crossings_without_pieces"]
        + row["crossings_at_one_depth"]
    )
    assert (
        "`artery_above` says which of the two is on top in the volume: the artery in 1. "
        "`artery_on_top` is the order that the eye planned; the two differ in 1 "
        "crossing, at the crossing point the two lumens lie through each other along "
        "depth in 1 (`gap_um` below 0), and for 0 no two pieces were found. In 1 of the "
        "crossings with pieces the two axes have one depth and neither vessel is on top "
        "(`artery_above` -1); where it is 0, the vein is. Lumens that lie through each "
        "other beside a crossing point are not counted here: the lumen that an artery "
        "and a vein both hold is counted above, wherever it lies. `shown/<id>.npz` says"
    ) in of_the_truth(out)
    of_scenes = rows_of_the_dictionary(out)["scenes.parquet"]
    assert of_scenes["crossings_at_one_depth"][:2] == ["whole number", "count"]
    assert "so that neither vessel is on top" in of_scenes["crossings_at_one_depth"][2]
    dataset.check_dictionary(out)


def test_lumens_through_each_other_beside_a_crossing_point_are_not_counted_at_the_crossing(
    tmp_path: Path,
) -> None:
    """A level artery and a vein that sinks along its course. Where their axes cross in
    the plane, the two axes lie further apart along depth than the two radii together;
    a little beside that point the two lumens lie through each other, because the vein
    is steep. The count of the crossings whose lumens lie through each other is made at
    the crossing point and along depth, so it does not hold this one, and the lumen that
    the two vessels share is counted with the faults of depth: the README and the data
    dictionary say both."""
    given = tmp_path / "networks"
    given.mkdir()
    lumen_um, apart_um, sinks = 80.0, 81.0, 0.3
    # nearer in space than the two radii together, and further apart along depth
    assert apart_um / math.hypot(1.0, sinks) < lumen_um - 2.0 and apart_um > lumen_um
    vessels = [
        vessel((0.0, 0.0), 0.0, lumen_um, 120.0, kind=1),
        vessel(
            (0.0, 0.0),
            90.0,
            lumen_um,
            120.0 + apart_um,
            kind=2,
            sinks_um_per_mm=1000.0 * sinks,
        ),
    ]
    nodes, segments, meta, grid = as_format(network(vessels))
    meta["crossings"] = [{"x": 0.0, "y": 0.0, "artery_on_top": True}]
    interchange.save(given / "e00001_ffovea", nodes, segments, meta, grid)

    out = written(tmp_path / "out", [1], given, fixation=False, **PLEX_SMALL)

    (row,) = scene_rows(out)
    (crossing,) = pd.read_parquet(out / "crossings.parquet").to_dict("records")
    assert crossing["artery_piece"] >= 0 and crossing["artery_above"] == 1
    assert crossing["gap_um"] == pytest.approx(apart_um - lumen_um, abs=1e-6)
    assert row["crossings"] == 1 and row["crossings_lumens_overlap"] == 0
    assert row["crossings_order_not_as_planned"] == 0
    shared = int(row["lumen_units_artery_and_vein"])
    assert shared > 0
    text = of_the_truth(out)
    assert f"Here {shared:,} units of lumen lie in an artery and in a vein at once" in text
    assert (
        "`artery_on_top` is the order that the eye planned; the two differ in 0 "
        "crossings, at the crossing point the two lumens lie through each other along "
        "depth in 0 (`gap_um` below 0), and for 0 no two pieces were found. Lumens that "
        "lie through each other beside a crossing point are not counted here: the lumen "
        "that an artery and a vein both hold is counted above, wherever it lies. "
        "`shown/<id>.npz` says"
    ) in text
    dictionary = rows_of_the_dictionary(out)
    of_the_count = dictionary["scenes.parquet"]["crossings_lumens_overlap"][2]
    assert "at the crossing point, along depth" in of_the_count
    assert "beside that point are not counted here" in of_the_count
    of_the_gap = dictionary["crossings.parquet"]["gap_um"][2]
    assert "along depth at the crossing point less both radii" in of_the_gap
    dataset.check_dictionary(out)


def test_the_documents_of_the_truth_name_the_package_and_no_place_of_the_machine(
    in_depth: Path, depth_networks: Path
) -> None:
    """The README of a data set with the truth in depth names the version of the
    package as far as it is known, and no document of it and no row of a scene holds a
    path of the machine, an address of a repository or a commit."""
    recorded = provenance.package_version()
    public = recorded.split("+")[0]
    readme = (in_depth / "README.md").read_text(encoding="utf-8")
    assert f"format version {dataset.FORMAT_VERSION} of the data set" in sentences(readme)
    assert read_json(in_depth / "dataset.json")["package"]["version"] == public
    if recorded != provenance.NO_VERSION:
        assert f"version `{public}`" in readme
    assert "`truth.volume` of the package" in sentences(readme)
    source = Path(dataset.__file__).resolve().parents[2]
    documents = (
        *SHARED[:5],
        "volumes.json",
        f"scenes/{scene_rows(in_depth)[0]['scene']}.json",
    )
    for name in documents:
        text = (in_depth / name).read_text(encoding="utf-8")
        for place in (in_depth, in_depth.parent.parent, depth_networks, source, Path.cwd()):
            assert str(place) not in text, (name, place)
        assert not re.search(r"https?://|github|gitlab|\.git\b", text), name
        if "+" in recorded:
            assert recorded.split("+")[1] not in text, name


# ----------------------------------------------------------------------------
# what the data dictionary says of the volumes, read from its sentences
# ----------------------------------------------------------------------------
def rows_of_the_dictionary(out: Path) -> dict[str, dict[str, list[str]]]:
    """The rows of the tables of a data dictionary by the heading that they stand
    under and by the name in their first cell, each as the cells after it."""
    by_heading: dict[str, dict[str, list[str]]] = {}
    heading = ""
    for line in (out / "DATA_DICTIONARY.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            heading = line.lstrip("# ").strip("`")
        elif line.startswith("| `"):
            cells = [cell.strip() for cell in line.strip("|").split(" | ")]
            by_heading.setdefault(heading, {})[cells[0].strip("`")] = cells[1:]
    return by_heading


def codes_of(cell: str) -> dict[int, str]:
    """The codes that a cell of a data dictionary lists after a colon, with what each
    means: '1 artery; 2 vein; 3 capillary'."""
    listed = cell.split(": ", 1)[1].split("; ")
    return {int(entry.split(" ", 1)[0]): entry.split(" ", 1)[1] for entry in listed}


def test_the_codes_and_divisors_of_the_volumes_are_read_from_their_sentences(
    in_depth: Path,
) -> None:
    """What the data dictionary says of the values of the volume files and of the
    tables of the scenes and of the crossings is read from its sentences and held
    against the files of a left and of a right eye: the divisor of the lumen and of
    the cover, the rule of the hard label, the codes of the kinds, the beds and the
    layers, the bits of ``kinds`` and ``beds``, the value without a vessel, the types,
    the axes and the shapes, the expressions for the calibre, for the place of a voxel
    and for the voxel of a place, the fine pixels of an A-scan, the depth of a cell,
    where an A-scan read beside the field, and the formulas of the columns."""
    described = rows_of_the_dictionary(in_depth)
    of_truth = described["truth/<prefix>.npz"]
    of_cells, of_shown = described["cells/<prefix>.npz"], described["shown/<id>.npz"]
    of_scenes, of_crossings = described["scenes.parquet"], described["crossings.parquet"]
    assert list(of_truth) == list(truth.VOLUMES["truth"])
    assert list(of_cells) == list(truth.VOLUMES["cells"])
    assert list(of_shown) == list(truth.VOLUMES["shown"])
    text = sentences(section((in_depth / "DATA_DICTIONARY.md").read_text(), "Volumes"))
    settings = read_json(in_depth / "run.json")["settings"]
    scans = pd.read_parquet(in_depth / "scans.parquet")
    crossings = pd.read_parquet(in_depth / "crossings.parquet")

    # the numbers of the sentences
    (divisor,) = read(r"the share is `lumen / (\d+)`", of_truth["lumen"][3])
    half, units = read(
        r"1 where `lumen >= (\d+)` \(half of the ([\d,]+) units of a voxel\) or a centre "
        r"line passes \(`centreline >= 0`\)",
        of_truth["vessel"][5],
    )
    (full,) = read(r"share x (\d+)", of_cells["cover"][3])
    fine, per_a_scan = read(
        r"Fine pixel \(R, C\) of `cover` belongs to the A-scan \(R // (\d), C // \d\): an "
        r"A-scan has (\d+) fine pixels\.",
        text,
    )
    (cell_um,) = read(r"is the depth cell `first_cell` \+ k, (\d+) um deep", text)
    assert (divisor, half, units, full) == (20480, 10240, 20480, 255)
    assert (fine, per_a_scan, cell_um) == (4, 16, 5)
    kinds, beds = codes_of(of_truth["kind"][3]), codes_of(of_truth["bed"][3])
    bits, layers = codes_of(of_truth["kinds"][3]), codes_of(of_truth["layer"][3])
    assert kinds == interchange.KIND_NAMES and bits == {
        1: "artery",
        2: "vein",
        4: "capillary",
    }
    assert list(beds) == [0, 1, 2, 3, 4] and list(layers) == list(range(12))
    of_a_bed = re.fullmatch(r"bit `(.*)`", of_truth["beds"][3])
    calibre = re.search(r"`(float32\(.*?\))` of its row", of_truth["calibre_um"][5])
    centre = re.search(r"lies at `(origin_mm \+ .*? \* step_mm)`", of_truth["step_mm"][5])
    voxel_of = re.search(r"in the voxel `(floor\(.*?\))`", of_truth["step_mm"][5])
    beside = re.search(
        r"Where C \+ x or R - y lies outside 0 to (\d) `a_scans` - 1, it read beside",
        of_shown["shift_px"][5],
    )
    assert of_a_bed and calibre and centre and voxel_of
    assert beside and int(beside.group(1)) == fine

    sides = set()
    for row, arrays in volumes_of(in_depth):
        prefix, a, count = row["scene"], row["a_scans"], row["cells"]
        sides.add(row["mirrored"])
        in_cells = arrays_of(in_depth / "cells" / f"{prefix}.npz")
        of_device = settings["presets"][row["preset"]]["fields"]
        sizes = {"cells": count, "a_scans": a, "volumes": of_device["volumes"]}

        def shape_of(cell: str) -> tuple[int, ...]:
            """A shape as the dictionary writes it, in the numbers of the scene."""
            sides_of = []
            for side in cell.split(" x "):
                number = 1
                for part in side.split(" "):
                    number *= sizes[part] if part in sizes else int(part)
                sides_of.append(number)
            return tuple(sides_of)

        # types, axes and shapes
        for name, array in arrays.items():
            kind, axes, shape = of_truth[name][:3]
            assert array.dtype.name == kind and array.shape == shape_of(shape), name
            assert not axes or len(axes.split(", ")) == array.ndim, name
        for name, array in in_cells.items():
            pattern = re.sub(r"_(first|end)_.*", r"_\1_<slab>", name)
            kind, axes, shape = of_cells[pattern][:3]
            assert array.dtype.name == kind and array.shape == shape_of(shape), name
        lumen, piece, vessel = arrays["lumen"], arrays["piece"], arrays["vessel"]
        _, segments, _, _ = interchange.load(in_depth / "networks" / prefix)

        # the lumen in units, and the hard label by its rule
        assert int(lumen.max()) == divisor and (lumen / divisor).max() == 1.0
        assert np.array_equal(vessel, (lumen >= half) | (arrays["centreline"] >= 0))
        said = {int(code) for code in of_truth["vessel"][3].split(", ")}
        assert set(np.unique(vessel).tolist()) == said == {0, 1}
        # the value without a vessel, in the voxels without lumen and in no other
        none = lumen == 0
        for name in ("piece", "kind", "bed", "calibre_um", "kinds", "beds"):
            without = float(of_truth[name][4])
            assert np.array_equal(arrays[name] == without, none), name
        assert float(of_truth["lumen"][4]) == 0
        # a layer is no value of a vessel: the dictionary says that every voxel has one
        assert of_truth["layer"][4] == "every voxel has one"
        assert (arrays["layer"][none] > 0).any() and (arrays["layer"][~none] > 0).any()
        assert int(of_truth["centreline"][4]) == arrays["centreline"].min() == -1
        # rows of the segment table, and what they hold of the widest piece
        has = piece >= 0
        assert piece.max() < len(segments) and arrays["centreline"].max() < len(segments)
        assert set(np.unique(arrays["kind"][has]).tolist()) == set(kinds)
        assert np.array_equal(arrays["kind"][has], segments["kind"].to_numpy()[piece[has]])
        assert set(np.unique(arrays["bed"][has]).tolist()) == set(beds)
        assert np.array_equal(arrays["bed"][has], segments["bed"].to_numpy()[piece[has]])
        radius = segments["radius"].to_numpy()[piece[has]]
        of_row = eval(calibre.group(1), {"float32": np.float32, "radius": radius})
        assert of_truth["calibre_um"][3] == "um" and of_row.dtype == np.float32
        assert np.array_equal(arrays["calibre_um"][has], of_row)
        # the bits of every kind and of every bed with lumen in a voxel
        by_name = {name: bit for bit, name in bits.items()}
        assert not (arrays["kinds"] & ~np.uint8(sum(bits))).any()
        for code, name in kinds.items():
            assert (arrays["kinds"][arrays["kind"] == code] & by_name[name]).all(), name
        bit = eval(of_a_bed.group(1), {"bed": arrays["bed"][has].astype(int)})
        assert (arrays["beds"][has] & bit).all() and arrays["beds"].max() < 1 << len(beds)
        assert set(np.unique(arrays["layer"]).tolist()) <= set(layers)
        # the place of a voxel and the voxel of a place, in mm
        origin_mm, step_mm = arrays["origin_mm"], arrays["step_mm"]
        assert of_truth["origin_mm"][3] == of_truth["step_mm"][3] == "mm"
        assert 1000.0 * step_mm[0] == pytest.approx(cell_um, rel=1e-12)
        k, i, j = (int(index[0]) for index in np.nonzero(lumen == divisor))
        using = {"origin_mm": origin_mm, "step_mm": step_mm, "floor": np.floor}
        place = eval(centre.group(1), {**using, "k": k, "i": i, "j": j})
        assert eval(voxel_of.group(1), {**using, "place": place}).tolist() == [k, i, j]
        assert place[0] == pytest.approx(cell_um * (row["first_cell"] + k + 0.5) / 1000.0)
        assert int(arrays["first_cell"][0]) == int(in_cells["first_cell"][0])

        # the cover of the instrument: its divisor, and the fine pixels of an A-scan
        cover = in_cells["cover"]
        assert int(cover.max()) == full and cover.shape[1] == fine * a
        assert of_cells["cover"][4] == "0" and (cover == 0).any()
        for slab in of_device["slabs"]:
            first, end = in_cells[f"slab_first_{slab}"], in_cells[f"slab_end_{slab}"]
            assert first.min() >= 0 and end.max() <= count and (first <= end).all()
        # the columns of the scene
        assert "Distance between two A-scans: 1000 field_mm / a_scans." in (
            of_scenes["pitch_um"][2]
        )
        assert row["pitch_um"] == 1000.0 * row["field_mm"] / a
        assert f"that wide and {cell_um:g} um deep" in of_scenes["pitch_um"][2]
        standard, first_cell, block = read(
            r"(\d+) from cell (-\d+) on the standard axis, and blocks of (\d+) more",
            of_scenes["cells"][2],
        )
        assert (count - standard) % block == 0 and row["first_cell"] == first_cell
        (by_units,) = read(r"units x voxel volume / (\d+)\.", of_scenes["lumen_mm3"][2])
        of_one = abs(float(np.prod(step_mm)))
        assert row["lumen_mm3"] == pytest.approx(
            row["lumen_units"] * of_one / by_units, rel=1e-12
        )
        (below_half,) = read(
            r"`lumen` below (\d+)\.", of_scenes["centreline_voxels_below_half"][2]
        )
        on_axis = arrays["centreline"] >= 0
        assert row["centreline_voxels_below_half"] == int(
            (on_axis & (lumen < below_half)).sum()
        )
        beds_and_layers = read(
            r"(\d+) lists of (\d+) whole numbers",
            of_scenes["lumen_units_by_bed_and_layer"][2],
        )
        assert np.shape(json.loads(row["lumen_units_by_bed_and_layer"])) == tuple(
            beds_and_layers
        )
        assert beds_and_layers == [len(beds), len(layers)]
        # the voxels by the vessel that has each: one list more than there are beds, of
        # the drawn vessels, and every voxel with lumen in one of them
        of_lists = of_scenes["voxels_drawn_and_beds_by_layer"][2]
        lists_and_layers = read(r"(\d+) lists of (\d+) whole numbers", of_lists)
        by_vessel = np.array(json.loads(row["voxels_drawn_and_beds_by_layer"]))
        assert by_vessel.shape == tuple(lists_and_layers) == (1 + len(beds), len(layers))
        assert "The first list is of the voxels of the drawn arteries and veins" in of_lists
        assert "Every voxel with lumen is in one list" in of_lists
        is_drawn = np.isin(segments["role"].to_numpy(), interchange.TREE_ROLES)
        assert by_vessel[0].sum() == int(is_drawn[piece[has]].sum()) > 0
        assert by_vessel.sum() == row["voxels_lumen"] == int(has.sum())
        # the parts in which a vessel is asked whether it lies inside a drawn lumen,
        # and the first stretch of a vessel that leaves a drawn one
        part_um, radii, stretch_um = read(
            r"asked in parts of at most ([\d.]+) um: .* its first stretch is not counted: "
            r"([\d.]+) radii of the drawn vessel and ([\d.]+) um along the vessels",
            of_scenes["length_mm_in_drawn_lumen"][2],
        )
        assert (part_um, radii, stretch_um) == (
            truth.INSIDE_PART_UM,
            truth.FIRST_STRETCH_RADII,
            truth.FIRST_STRETCH_UM,
        )
        assert (part_um, radii, stretch_um) == (2.0, 1.2, 5.0)

        # what a scan could show, and where its A-scans read beside the field
        for _, scan in scans[scans["scene"] == prefix].iterrows():
            in_shown = arrays_of(in_depth / "shown" / f"{scan['id']}.npz")
            for name, array in in_shown.items():
                kind, axes, shape = of_shown[name][:3]
                assert array.dtype.name == kind and array.shape == shape_of(shape), name
            assert of_shown["shown"][3] == "0, 1" and of_shown["shown"][4] == "0"
            assert set(np.unique(in_shown["shown"]).tolist()) == {0, 1}
            x, y = (in_shown["shift_px"][..., axis].astype(int) for axis in (0, 1))
            first_column = fine * np.arange(a)[None, None, :] + x
            first_row = fine * np.arange(a)[None, :, None] - y
            most = fine * a - 1
            outside = (first_column < 0) | (first_column + fine - 1 > most)
            outside |= (first_row < 0) | (first_row + fine - 1 > most)
            assert scan["a_scans_beside_field"] == int(outside.any(axis=0).sum())
        # the crossings of the scene: the A-scan of a place, the order and the gap
        of_scene = crossings[crossings["scene"] == prefix]
        (reach,) = read(
            r"-1 where none crosses within (\d+) um", of_crossings["artery_piece"][2]
        )
        assert (
            reach == truth.CROSSING_REACH_UM and of_crossings["artery_above"][1] == "1, 0, -1"
        )
        for _, crossing in of_scene.iterrows():
            place = np.array([0.0, crossing["y_mm"], crossing["x_mm"]])
            at = eval(voxel_of.group(1), {**using, "place": place}).tolist()[1:]
            assert at == [crossing["row"], crossing["column"]]
            assert crossing["artery_above"] in (1, 0, -1)
            if crossing["artery_piece"] < 0:
                assert crossing["artery_above"] == -1 and np.isnan(crossing["gap_um"])
                continue
            depths = crossing["artery_depth_um"], crossing["vein_depth_um"]
            radii = crossing["artery_calibre_um"] / 2.0, crossing["vein_calibre_um"] / 2.0
            assert crossing["gap_um"] == pytest.approx(
                abs(depths[0] - depths[1]) - radii[0] - radii[1], abs=1e-9
            )
            assert crossing["artery_above"] == int(depths[0] < depths[1])
    assert sides == {True, False}


def test_volumes_json_holds_every_entry_of_the_volumes_under_its_keys(
    in_depth: Path,
) -> None:
    """``volumes.json`` holds every entry of ``truth.VOLUMES`` under the same eight
    keys, in one order, with what the entry has for each; what it holds of five
    arrays is stated here a second time, as it is written."""
    held = read_json(in_depth / "volumes.json")
    assert list(held) == ["format_version", "volumes"]
    assert held["format_version"] == dataset.FORMAT_VERSION == 1
    of_volumes = held["volumes"]
    assert list(of_volumes) == list(truth.VOLUMES) == ["truth", "cells", "shown"]
    keys = {
        "type": "dtype",
        "axes": "axes",
        "shape": "shape",
        "unit": "unit",
        "codes": "codes",
        "no_vessel": "none",
        "several_pieces": "several",
        "definition": "definition",
    }
    for folder, arrays in truth.VOLUMES.items():
        assert list(of_volumes[folder]) == list(arrays), folder
        for name, entry in arrays.items():
            of_array = of_volumes[folder][name]
            assert list(of_array) == list(keys), (folder, name)
            for key, of_entry in keys.items():
                expected = entry[of_entry]
                if key in ("axes", "shape"):
                    expected = list(expected)
                elif key == "codes":
                    expected = [list(code) for code in expected]
                assert of_array[key] == expected, (folder, name, key)
    of_piece, of_layer = of_volumes["truth"]["piece"], of_volumes["truth"]["layer"]
    assert of_piece["type"] == "int32" and of_piece["no_vessel"] == -1
    assert of_piece["axes"] == ["depth", "row", "column"]
    assert of_piece["shape"] == ["cells", "a_scans", "a_scans"]
    assert of_piece["several_pieces"] == (
        "the larger lumen radius; among equals the earlier row"
    )
    assert of_layer["no_vessel"] is None and of_layer["codes"][0] == [0, "above z_ilm"]
    assert of_volumes["truth"]["lumen"]["several_pieces"] == "the union: counted once"
    assert of_volumes["cells"]["cover"]["shape"] == ["cells", "4 a_scans", "4 a_scans"]
    assert of_volumes["shown"]["shift_px"]["shape"] == ["volumes", "a_scans", "a_scans", 2]
    assert of_volumes["shown"]["shift_px"]["axes"] == ["volume", "row", "column", "x and y"]


def test_a_crossing_names_its_scene_its_eye_and_its_number_in_the_scene(
    in_depth: Path,
) -> None:
    """A row of ``crossings.parquet`` names the scene that it is of, the eye of that
    scene and the number of the crossing in the scene, counted from 0 in the order of
    the description of its network; the rows of a scene under ``crossing_rows`` name
    the same."""
    scenes = pd.read_parquet(in_depth / "scenes.parquet").set_index("scene")
    crossings = pd.read_parquet(in_depth / "crossings.parquet")
    assert len(crossings) == scenes["crossings"].sum() > 0
    assert list(crossings["eye"]) == list(scenes.loc[crossings["scene"], "eye"])
    assert set(crossings["eye"]) == {0, 1} == set(scenes["eye"])
    for name, of_scene in crossings.groupby("scene"):
        assert list(of_scene["crossing"]) == list(range(len(of_scene))), name
        assert len(of_scene) == scenes.loc[name, "crossings"], name
    for row in scene_rows(in_depth):
        listed = row["crossing_rows"]
        assert [crossing["scene"] for crossing in listed] == [row["scene"]] * len(listed)
        assert [crossing["eye"] for crossing in listed] == [row["eye"]] * len(listed)
        assert [crossing["crossing"] for crossing in listed] == list(range(len(listed)))
        # in the order of the description, of which a field holds a part
        _, _, meta, _ = interchange.load(in_depth / "networks" / row["scene"])
        described = [(crossing["x"], crossing["y"]) for crossing in meta["crossings"]]
        places = [
            described.index((crossing["x_mm"], crossing["y_mm"])) for crossing in listed
        ]
        assert places == sorted(set(places)) and 0 < len(places) < len(described)


# The columns of the two tables of the truth in depth that are whole numbers; of the
# others, those that are no numbers. Every other column is a number with a fraction.
WHOLE_NUMBERS = {
    "scenes.parquet": (
        "eye",
        "a_scans",
        "pixels",
        "first_cell",
        "cells",
        "lines",
        "network_nodes",
        "network_segments",
        "voxels_lumen",
        "voxels_vessel",
        "voxels_centreline",
        "first_lumen_cell",
        "last_lumen_cell",
        "voxels_two_kinds",
        "voxels_two_beds",
        "voxels_artery_and_vein",
        "centreline_voxels_below_half",
        "centreline_voxels_without_lumen",
        "pieces_without_a_line",
        "lumen_units",
        "lumen_units_in_vessel",
        "lumen_units_artery_and_vein",
        "pairs_through_each_other",
        "voxels_truth_only",
        "voxels_cells_only",
        "crossings",
        "crossings_artery_above",
        "crossings_order_not_as_planned",
        "crossings_lumens_overlap",
        "crossings_without_pieces",
        "crossings_at_one_depth",
    ),
    "crossings.parquet": (
        "eye",
        "crossing",
        "row",
        "column",
        "artery_piece",
        "vein_piece",
        "artery_above",
    ),
}
NO_NUMBERS = {
    "scenes.parquet": {
        "scene": "text",
        "field": "text",
        "preset": "text",
        "run": "text",
        "truth_sha256": "text",
        "mirrored": "true or false",
        "lumen_units_by_bed_and_layer": "JSON text",
        "voxels_drawn_and_beds_by_layer": "JSON text",
    },
    "crossings.parquet": {"scene": "text", "artery_on_top": "true or false"},
}


def unit_by_name(column: str) -> str | None:
    """The unit that the name of a column of the scenes or of the crossings says, or
    None for a name that says none."""
    if "_mm3" in column:
        return "mm^3"
    if column.endswith("_mm") or "_mm_" in column:
        return "mm"
    if column.endswith("_um"):
        return "um"
    if column.startswith(("voxels_", "centreline_voxels_")):
        return "voxels"
    if column.startswith("lumen_units"):
        return "units"
    return None


def test_the_columns_of_the_scenes_and_of_the_crossings_have_their_kinds_and_units(
    in_depth: Path,
) -> None:
    """The two tables of the truth in depth against the kinds and the units that the
    specification of their columns gives, stated here a second time: a count is a
    whole number in the file and in the dictionary, and never a number with a
    fraction; the dictionary gives every column the kind in which the file holds it,
    and the unit that the name of the column says."""
    types_of = {"text": pa.string(), "JSON text": pa.string(), "whole number": pa.int64()}
    types_of.update({"number": pa.float64(), "true or false": pa.bool_()})
    described = rows_of_the_dictionary(in_depth)
    counted = {}
    for table, whole in WHOLE_NUMBERS.items():
        schema = pq.read_schema(in_depth / table)
        assert set(whole) | set(NO_NUMBERS[table]) <= set(schema.names), table
        with_a_unit = 0
        for name, held in zip(schema.names, schema.types):
            pattern = re.sub(
                r"^(lumen_mm3|length_mm)_(artery|vein|capillary)$", r"\1_<kind>", name
            )
            pattern = re.sub(r"^(lumen_mm3|length_mm)_bed\d$", r"\1_bed<n>", pattern)
            kind = "whole number" if name in whole else NO_NUMBERS[table].get(name, "number")
            said_kind, said_unit = described[table][pattern][:2]
            assert said_kind == kind, (table, name, said_kind)
            assert held == types_of[kind], (table, name, held)
            unit = unit_by_name(name)
            if unit is not None:
                assert said_unit == unit, (table, name, said_unit)
                with_a_unit += 1
        counted[table] = (len(schema.names), with_a_unit)
        columns = {column.name: column for column in dataset.TABLES[table][1]}
        assert list(described[table]) == list(columns), table
        for name, cells in described[table].items():
            assert cells[0] == columns[name].kind and cells[1] == columns[name].unit, name
    assert counted == {"scenes.parquet": (67, 43), "crossings.parquet": (16, 7)}
    of_scenes, of_crossings = described["scenes.parquet"], described["crossings.parquet"]
    assert of_scenes["first_lumen_cell"][1] == "index along depth"
    assert of_scenes["last_lumen_cell"][1] == "index along depth"
    assert of_crossings["artery_piece"][1] == "row of the segment table"
    assert of_crossings["vein_piece"][1] == "row of the segment table"
    # a count is a whole number in what pandas reads, too
    scenes = pd.read_parquet(in_depth / "scenes.parquet")
    assert all(scenes[name].dtype == np.int64 for name in WHOLE_NUMBERS["scenes.parquet"])


def test_the_dictionary_says_the_cells_of_a_slab_and_the_layer_of_a_voxel_as_specified(
    in_depth: Path,
) -> None:
    """Three sentences of the dictionary of the volumes, word for word: which depth
    cells belong to a slab, with the cell at ``first`` and without the cell at
    ``end``; and that the layer of a voxel counts the surfaces at or above its
    centre, of which every voxel has a number, with a vessel or without."""
    described = rows_of_the_dictionary(in_depth)
    of_cells, of_truth = described["cells/<prefix>.npz"], described["truth/<prefix>.npz"]
    assert of_cells["slab_first_<slab>"][5] == (
        "The first depth cell of the slab at the A-scan: index n belongs when first <= n "
        "< end; cut to the cells of the file."
    )
    assert of_cells["slab_end_<slab>"][5] == (
        "The first depth cell below the slab at the A-scan: index n belongs when first "
        "<= n < end; cut to the cells of the file."
    )
    assert of_truth["layer"][5] == (
        "How many of the eleven surfaces of the layer file lie at or above the centre of "
        "the voxel, at the centre of its A-scan. Where several pieces claim a voxel: does "
        "not depend on pieces."
    )
    assert of_truth["layer"][4] == "every voxel has one"
    assert [
        name for name, cells in of_truth.items() if cells[4] == "every voxel has one"
    ] == ["layer"]


# ----------------------------------------------------------------------------
# the names of the module
# ----------------------------------------------------------------------------
def test_the_streams_of_the_command_lie_above_those_of_the_instrument() -> None:
    assert dataset.DATASET_STREAMS == {"scan": 7101, "fixation": 7102, "side": 7103}
    assert min(dataset.DATASET_STREAMS.values()) > max(randomise.STREAMS.values())
    assert dataset.FIXATION_SD_MM == 0.12 and dataset.FORMAT_VERSION == 1


def test_the_data_dictionary_describes_every_column_once() -> None:
    kinds = {"text", "whole number", "number", "true or false", "JSON text"}
    assert list(dataset.TABLES) == [
        "scans.parquet",
        "eyes.parquet",
        "scenes.parquet",
        "crossings.parquet",
    ]
    for table, (row, columns) in dataset.TABLES.items():
        names = [column.name for column in columns]
        assert len(names) == len(set(names)) and row.endswith("."), table
        for column in columns:
            assert column.kind in kinds and column.meaning.endswith("."), column.name
            assert not re.search(r"second|date|path", column.name), column.name
    of_scans = [column.name for column in dataset.TABLES["scans.parquet"][1]]
    settings = [field.name for field in dataclasses.fields(randomise.Acquisition)]
    first = of_scans.index("signal")
    assert of_scans[first : first + 14] == settings
    assert of_scans[first + 14] == "settings_not_rendered"
    for name in (
        "centre_x_mm",
        "fixation_y_mm",
        "mirrored",
        "events",
        "strips",
        "plateau_gain",
    ):
        assert name in of_scans
    for name in ("white", "beam_um", "limited", "segments_over_15um", "flow_solved", "run"):
        assert name in of_scans
    assert of_scans[-1] == "run" and "lumen_fraction_<slab>" in of_scans
    for place, (depth, values) in dataset.PICTURES.items():
        assert (
            place.endswith("/<id>.png") and depth == "8 bit" and values.endswith(".")
        ), place
