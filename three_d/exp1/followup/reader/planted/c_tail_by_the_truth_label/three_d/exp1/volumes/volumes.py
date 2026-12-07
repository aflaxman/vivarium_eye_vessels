"""The scratch volume maker of experiment 3D-1: one scan of one field as a signal volume.

    eye = open_eye(prefix)                  # the four files of a network, read once
    made = scan(eye, "random", 0)           # or scan(prefix, "random", 0)
    made.flow, made.tail, made.noise        # the three parts, in V, (16, 304, 304)
    made.signal, made.volume                # their composition, in V and as bytes
    made.tail_free, made.tail_label         # the noise-free tail t; where T > F and T > 0
    made.shown                              # what this scan could show (protocol, 3.3)
    made.physics                            # everything that was drawn for the scan
    save(made, path)                        # one compact .npz, the same bytes every time

The grid, the seeds, the families and their ranges are those of the protocol (version
2, sections 2.2 to 2.6 and 12.1 to 12.3) as its addendum 1 changes them (section E; the
noise along depth by its B.5). Every number of a family stands in one table,
``families.json`` beside this file, and nowhere in this code. The table names the
addenda that are in force.

**What comes from the instrument.** The scene of the eye, the cells of 5 um as the
A-scans of the two volumes of a scan read them (signal, lumen share, looks), the looks
that an A-scan sees, the law of a look, the smoothing of a merged map and the quantile of
a noise family are the instrument's own functions. The family ``as_built`` is the
instrument's chain itself on thin slabs that are cut from the inner surface
(``acquire.project``, ``compose.static_noise``): a control that shows the shortcuts.

**What is assumed.** Everything else: the axial shape, the grain along depth, the tail
by calibre and its fading, the noise per sample and how alike it is along depth, the
brightness of the layers. Nobody has measured these forms on a clinical device; the
ranges were held against one raw research volume of a system that is not a clinical
device (addendum 1, part B). ``families.json`` names each under ``assumed`` with its
range, and ``README.md`` says the same in words.

**No label writes the input.** This module imports nothing of the truth raster and
opens no file of the truth. The sources of a tail are the samples with gathered signal,
and their calibre is read from the pieces of the scene (``calibre_map``).

Arrays are (sample, row, column); row 0 is superior and column 0 has the smallest x.
Lengths are um. A level is in V, the unit in which free flow reads about 1.
"""

from __future__ import annotations

import dataclasses
import hashlib
import io
import json
import math
import time
import zipfile
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Any, Callable

import numpy as np
import pandas as pd
from scipy import ndimage
from scipy.special import ndtr
from vivarium_eye_vessels.octa import acquire, compose, presets, randomise, raster
from vivarium_eye_vessels.octa import scene as scenes
from vivarium_eye_vessels.octa import surfaces as layer_surfaces

TABLE_PATH = Path(__file__).resolve().with_name("families.json")
NO_MOTION = randomise.Acquisition(motion=0.0)
FAMILIES = ("as_built", "fixed", "random", "held", "random_notail")
ZONE_NAMES = ("inner", "outer", "below the outer zone")


def numbers(path: str | Path | None = None) -> dict[str, Any]:
    """The table of numbers of the maker: ``families.json``, or another file of its form."""
    with open(TABLE_PATH if path is None else path) as handle:
        return json.load(handle)


def table_digest(path: str | Path | None = None) -> str:
    """SHA-256 of the table file."""
    return hashlib.sha256(Path(TABLE_PATH if path is None else path).read_bytes()).hexdigest()


def maker_digest() -> dict[str, str]:
    """What ties a volume to the maker that made it: the SHA-256 of this module's file,
    that of the table file, and one digest of the two together (``maker_sha256``: the
    SHA-256 of the text ``volumes.py:<digest>`` and ``families.json:<digest>``, one a
    line). Every scan carries the three in its ``physics``, so the list of a cache can
    hold them and a gate can hold a cached volume against the code as it stands. The
    instrument's own source is not in the digest."""
    code = hashlib.sha256(Path(__file__).resolve().read_bytes()).hexdigest()
    table = table_digest()
    both = f"volumes.py:{code}\nfamilies.json:{table}\n"
    return {
        "code_sha256": code,
        "table_sha256": table,
        "maker_sha256": hashlib.sha256(both.encode()).hexdigest(),
    }


def family_row(
    family: str, table: dict[str, Any] | None = None
) -> tuple[dict[str, Any], str]:
    """The row of a family in the table, and the family whose numbers it draws.

    A row with the entry ``as`` is the row of the family named there with its own
    entries in the place of that family's: it has the number, the seeds and the drawn
    numbers of that family (``random_notail`` is ``random`` with m = 0). ``ValueError``
    for a family that the table does not have."""
    table = _TABLE if table is None else table
    rows = table["families"]
    if not isinstance(family, str) or family not in rows:
        raise ValueError(f"A family is one of {list(rows)}; got {family!r}.")
    row = rows[family]
    if "as" not in row:
        return row, family
    drawn_as = row["as"]
    own = {name: value for name, value in row.items() if name != "as"}
    return {**rows[drawn_as], **own}, drawn_as


_TABLE = numbers()


def sample_name(sample: int) -> str:
    """The name of a sample as a thin slab of the scene."""
    return f"z{sample:02d}"


def zone_name(zone: int) -> str:
    """The name of a noise zone as a slab of the scene."""
    return f"zone{zone}"


# ----------------------------------------------------------------------------
# an eye
# ----------------------------------------------------------------------------
@dataclass(eq=False)
class Eye:
    """One field as the maker holds it: its number ``field`` (the e of every seed), the
    ``prefix`` of its network files, the ``scene`` of the instrument with the samples of
    the grid and the two noise zones added as slabs, the ``table`` of numbers, and what
    was computed once for all scans of the field."""

    field: int
    prefix: str
    scene: Any
    table: dict[str, Any]
    kept: dict[Any, Any] = dataclasses.field(default_factory=dict, repr=False)

    def once(self, name: Any, make: Callable[[], Any]) -> Any:
        """What ``make()`` gives, made on first use."""
        if name not in self.kept:
            self.kept[name] = make()
        return self.kept[name]


def _check_preset(preset: Any, table: dict[str, Any]) -> None:
    """Refuse a preset whose numbers are not those of the table."""
    constants, grid = table["constants"], table["grid"]
    gains = constants["plateau_gain"]
    pairs = [
        ("a_scans", preset.a_scans, grid["a_scans"]),
        ("field_mm", preset.field_mm, grid["field_mm"]),
        ("cell_um", raster.DZ_UM, grid["cell_um"]),
        ("volumes", preset.volumes, grid["volumes_a_scan"]),
        ("tail_weight", preset.tail_weight, constants["tail_weight"]),
        ("speckle_cv", preset.speckle_cv, constants["speckle_cv"]),
        ("looks_max", preset.looks_max, constants["looks_max"]),
        ("smooth_px", preset.smooth_px, constants["smooth_px"]),
        ("display.white", preset.display.white, constants["white_v"]),
        (
            "plateau gain, lognormal",
            round(presets.looks_gain(preset.speckle_cv, preset.looks_max, "lognormal", 1), 4),
            gains["lognormal_1"],
        ),
        (
            "plateau gain, weibull with 2 pairs",
            round(presets.looks_gain(preset.speckle_cv, preset.looks_max, "weibull", 2), 4),
            gains["weibull_2"],
        ),
    ]
    for rule, zone in zip(preset.noise, constants["noise_zones"]):
        pairs += [
            (f"noise {zone['name']}: family", rule.family, zone["family"]),
            (f"noise {zone['name']}: scale", rule.scale, zone["scale_v"]),
            (f"noise {zone['name']}: cells_min", rule.cells_min, zone["cells_min"]),
            (f"noise {zone['name']}: cells_per_um", rule.cells_per_um, zone["cells_per_um"]),
            (f"noise {zone['name']}: offset", rule.offset, zone["offset_v"]),
            (f"noise {zone['name']}: scale_per_um", rule.scale_per_um, zone["scale_per_um"]),
        ]
    for name, of_preset, of_table in pairs:
        if of_preset != of_table:
            raise ValueError(
                f"The preset {preset.name!r} has {name} = {of_preset!r} where the table of "
                f"the families has {of_table!r}: one of the two is not the protocol's."
            )


def _with_samples(built: Any, table: dict[str, Any]) -> Any:
    """The scene with the samples of the grid as thin slabs from the inner surface, and
    with its two noise zones as slabs. A thin slab holds the cells whose centre lies in
    it, as a slab of the chain that does not begin at the inner surface does."""
    grid = built.grid
    shape = (grid.a_scans, grid.a_scans)
    centres = grid.cell_centres_um
    step, count = table["grid"]["sample_um"], table["grid"]["samples"]
    empty = np.zeros((0, 0), dtype=np.uint8)
    more = {}
    for sample in range(count):
        top, bottom = step * sample, step * (sample + 1)
        first = grid.k_top + int(np.searchsorted(centres, top))
        end = grid.k_top + int(np.searchsorted(centres, bottom))
        more[sample_name(sample)] = scenes.Slab(
            top_um=np.full(shape, top),
            bottom_um=np.full(shape, bottom),
            first=np.full(shape, first, dtype=np.int16),
            end=np.full(shape, end, dtype=np.int16),
            lumen=empty,
        )
    nothing = np.zeros(shape, dtype=np.int16)
    for number, zone in enumerate(built.zones):
        more[zone_name(number)] = scenes.Slab(
            zone.top_um, zone.bottom_um, nothing, nothing, empty
        )
    return dataclasses.replace(built, slabs=MappingProxyType({**built.slabs, **more}))


def open_eye(
    prefix: str | Path, field: int | None = None, table: dict[str, Any] | None = None
) -> Eye:
    """The field whose network has the four files ``prefix`` + ``_nodes.parquet``,
    ``_segments.parquet``, ``_layers.npz`` and ``.json``.

    ``field`` is the number e of the field in every seed; by default the ``seed`` of
    the network's description. A network of before the exchange format had a version
    is read through ``scene.legacy_network``. ``ValueError`` is raised for a preset
    whose numbers are not the table's and for a field whose inner surface is not the
    plane at depth 0 from which the samples are counted.
    """
    table = _TABLE if table is None else table
    prefix = str(prefix)
    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    segments = pd.read_parquet(prefix + "_segments.parquet")
    with open(prefix + ".json") as handle:
        meta = json.load(handle)
    with np.load(prefix + "_layers.npz") as layers:
        layer_grid = {name: layers[name] for name in layers.files}
    try:
        scenes.check_network(nodes, segments, meta)
        surface = layer_surfaces.from_layer_grid(layer_grid)
    except (ValueError, KeyError):
        nodes, segments, meta, surface = scenes.legacy_network(
            nodes, segments, meta, layer_grid=layer_grid
        )
    preset = presets.PRESETS[table["preset"]]
    _check_preset(preset, table)
    built = scenes.build_scene(nodes, segments, meta, surface, preset)
    if field is None:
        field = meta.get("seed")
    if isinstance(field, bool) or not isinstance(field, (int, np.integer)) or field < 0:
        raise ValueError(f"The number of a field is a whole number from 0 up; got {field!r}.")
    x, y = np.meshgrid(built.grid.x_mm(), built.grid.y_mm())
    if np.abs(built.surfaces.boundary("ILM", x, y)).max() > 1e-9:
        raise ValueError(
            "The samples of the grid are counted from an inner surface at depth 0; the "
            "inner surface of this field is not that plane."
        )
    return Eye(int(field), prefix, _with_samples(built, table), table)


def _shape(eye: Eye) -> tuple[int, int, int]:
    grid = eye.table["grid"]
    return grid["samples"], grid["a_scans"], grid["a_scans"]


def sample_centres_um(table: dict[str, Any]) -> np.ndarray:
    """Depth of the centre of every sample, um below the inner surface."""
    grid = table["grid"]
    return grid["sample_um"] * (np.arange(grid["samples"]) + 0.5)


# ----------------------------------------------------------------------------
# what the instrument gives: cells, looks seen, what a scan could show
# ----------------------------------------------------------------------------
def cells(eye: Eye, volume: int) -> tuple[Any, np.ndarray]:
    """The cells of the field as the A-scans of a volume read them without motion
    (``acquire.cells_at_a_scans``), and the looks that an A-scan sees in each of them,
    counted from the top as ``acquire.project`` counts them."""

    def make() -> tuple[Any, np.ndarray]:
        scene = eye.scene
        beam = acquire.beam_um(scene.preset, NO_MOTION)
        sampled = acquire.cells_at_a_scans(scene, beam, volume)
        seen = np.zeros(sampled.signal.shape)
        above = np.zeros(sampled.signal.shape[1:])
        for number in range(len(sampled.cells)):
            under = sampled.lumen[number].astype(np.float64)
            of_lumen = sampled.looks[number]
            seen[number] = acquire.looks_seen(under, of_lumen, above, scene.preset.looks_max)
            above += under * of_lumen
        seen.flags.writeable = False
        return sampled, seen

    return eye.once(("cells", volume), make)


def cell_values(eye: Eye, seed: int, volume: int, stream: str = "speckle") -> np.ndarray:
    """The flow in place of a scan cell by cell, as the chain computes it and then
    drops it: the signal of every cell times the largest of the looks seen there, on the
    chain's own normal numbers of the scan ``seed`` (stream ``speckle``, or ``tail``).
    (cells, rows, columns), not divided by the unit V; 0 where no look is seen. Its
    largest value over the cells of a slab is ``acquire.project``'s flow of the slab."""
    preset = eye.scene.preset
    sampled, seen = cells(eye, volume)
    shape = sampled.signal.shape[1:]
    values = np.zeros(sampled.signal.shape)
    for number, k in enumerate(sampled.cells):
        read = seen[number] > 0
        if not read.any():
            continue
        normals = acquire.speckle_normals(
            seed, stream, volume, int(k), shape, preset.speckle_corr, preset.speckle_depth_um
        )
        look = acquire.largest_look(
            normals, seen[number], preset.speckle_cv, preset.look_law, preset.speckle_pairs
        )
        values[number] = np.where(read, sampled.signal[number].astype(np.float64) * look, 0.0)
    return values


def cells_against_the_chain(eye: Eye, q: int) -> dict[str, Any]:
    """How far the flow in place, kept cell by cell, lies from the chain's own projection
    of scan ``q``: for every slab of the preset and for every sample of the grid the
    largest difference, over the A-scans of both volumes, between the largest value of
    ``cell_values`` over the cells of the slab and the flow that ``acquire.project``
    gives the slab (both before the division by the unit V). The chain computes these
    values and drops them; kept, they give its projection again."""
    scene = eye.scene
    preset = scene.preset
    seed = eye.table["scan"]["seed_per_field"] * eye.field + int(q)
    of_samples = [sample_name(sample) for sample in range(_shape(eye)[0])]
    names = list(preset.slabs) + of_samples
    worst = dict.fromkeys(names, 0.0)
    for volume in range(preset.volumes):
        sampled, _ = cells(eye, volume)
        values = cell_values(eye, seed, volume)
        own = acquire.project(scene, sampled, seed, volume, preset.speckle_cv, names)
        for name in names:
            slab = scene.slabs[name]
            largest = np.zeros(values.shape[1:])
            for number, k in enumerate(sampled.cells):
                inside = slab.holds(int(k))
                if inside.any():
                    np.maximum(largest, np.where(inside, values[number], 0.0), out=largest)
            apart = float(np.abs(largest - own.flow[name]).max())
            worst[name] = max(worst[name], apart)
    return {
        "instrument_seed": seed,
        "largest_difference_by_slab": {name: worst[name] for name in preset.slabs},
        "largest_difference_over_the_samples": max(worst[name] for name in of_samples),
    }


def shown(eye: Eye) -> np.ndarray:
    """What a scan of the field could show (protocol, 3.3): for every voxel, whether in
    one of the two volumes a cell that overlaps its depths has signal above 0 and looks
    seen above 0. Without motion it is the same for every scan of the field."""

    def make() -> np.ndarray:
        grid = eye.table["grid"]
        step, cell = grid["sample_um"], grid["cell_um"]
        could = np.zeros(_shape(eye), dtype=bool)
        for volume in range(eye.scene.preset.volumes):
            sampled, seen = cells(eye, volume)
            for number, k in enumerate(sampled.cells):
                read = (sampled.signal[number] > 0) & (seen[number] > 0)
                for sample in range(grid["samples"]):
                    if cell * k < step * (sample + 1) and cell * k + cell > step * sample:
                        could[sample] |= read
        could.flags.writeable = False
        return could

    return eye.once("shown", make)


# ----------------------------------------------------------------------------
# what the scene gives: calibre of the sources, zones, layers
# ----------------------------------------------------------------------------
def calibre_map(eye: Eye) -> np.ndarray:
    """For every voxel the calibre, um, that the pieces of the scene give a source of a
    tail there (protocol, 2.5): the lumen diameter (twice ``pieces.drawn_um``) of the
    widest piece whose drawn lumen reaches into the depths of the sample and holds the
    centre of one of the 12 x 12 fine pixels of the A-scan and of its eight neighbours;
    0 where there is none. Made with ``raster.strokes``, sample by sample."""

    def make() -> np.ndarray:
        scene, grid_of = eye.scene, eye.table["grid"]
        grid, pieces = scene.grid, scene.pieces
        fine, beyond = scenes.FINE_PER_A_SCAN, scenes.A_SCANS_BEYOND
        side = grid.a_scans + 2 * beyond
        diameter = 2.0 * pieces.drawn_um
        upper = pieces.depth_um.min(axis=1) - pieces.drawn_um
        lower = pieces.depth_um.max(axis=1) + pieces.drawn_um
        drawable = pieces.drawn_um > raster.THINNEST_UM
        step = grid_of["sample_um"]
        widest = np.zeros(_shape(eye), dtype=np.float32)
        for sample in range(grid_of["samples"]):
            reach = drawable & (upper < step * (sample + 1)) & (lower > step * sample)
            if not reach.any():
                continue
            holder = raster.strokes(
                pieces.start[reach],
                pieces.end[reach],
                diameter[reach] / grid.fine_um,
                grid.shape,
                rank=diameter[reach],
            )
            on_fine = raster.values_of(holder, diameter[reach].astype(np.float32))
            of_a_scans = on_fine.reshape(side, fine, side, fine).max(axis=(1, 3))
            about = ndimage.maximum_filter(of_a_scans, size=3, mode="constant", cval=0.0)
            widest[sample] = about[beyond:-beyond, beyond:-beyond]
        widest.flags.writeable = False
        return widest

    return eye.once("calibre", make)


def zones(eye: Eye) -> dict[str, Any]:
    """The noise zones of the field on the grid, and the counts of its noise (protocol,
    2.5, as addendum 1 has it in B.5).

    ``code`` is 0 where the centre of the voxel lies in the inner zone, 1 in the outer
    zone and 2 below it; ``whole`` is the zone in which the sample lies wholly at the
    A-scan (0 or 1), and -1 where a border cuts the sample or it lies below the zones.

    For a zone Z at an A-scan, K is the zone's count (``cells_min`` and ``cells_per_um``
    for every um of its thickness: ``of_zone``) and psi(s) the share of its thickness
    that lies in sample s. ``count_in_zone[Z]`` is the count with which a sample takes
    part in the zone: psi(s) K, with psi = 1 in the sample that holds the place of a zone
    without thickness; in the outer zone a sample that the lower border cuts has
    psi(s) K + K_b(s). K_b(s) is the count of what lies below the border, where the
    outer zone goes on (assumed): the um of the sample below the border times the outer
    zone's count over its thickness at the median thickness of the field
    (``count_per_um_below``; the table's ``count_below_the_outer_zone``).
    ``count_under`` is K_b(s) of the samples that lie wholly below the border, 0
    elsewhere. ``count`` is the count of a voxel by the zone of its centre, which a
    scan with noise drawn anew in every sample uses (version 2's rule): psi(s) K of the
    inner zone, or psi(s) K + K_b(s) of the outer zone."""

    def make() -> dict[str, Any]:
        scene, table = eye.scene, eye.table
        constants = table["constants"]
        shape = _shape(eye)
        step = table["grid"]["sample_um"]
        centres = sample_centres_um(table)[:, None, None]
        tops = centres - step / 2.0
        bottoms = centres + step / 2.0
        inner_um = np.zeros(shape[1:])
        bounds = [
            (np.maximum(zone.top_um, inner_um), np.maximum(zone.bottom_um, inner_um))
            for zone in scene.zones
        ]
        code = np.full(shape, 2, dtype=np.uint8)
        code[centres < bounds[1][1]] = 1
        code[centres < bounds[0][1]] = 0
        whole = np.full(shape, -1, dtype=np.int8)
        of_zone, share, share_or_place = [], [], []
        for number, (rule, (top, bottom)) in enumerate(zip(constants["noise_zones"], bounds)):
            thickness = bottom - top
            of_zone.append(rule["cells_min"] + rule["cells_per_um"] * thickness)
            held = np.clip(np.minimum(bottoms, bottom) - np.maximum(tops, top), 0.0, None)
            part = np.zeros(shape)
            np.divide(held, thickness, out=part, where=thickness > 0)
            share.append(part)
            place = (thickness == 0) & (tops <= top) & (top < bottoms)
            share_or_place.append(np.where(place, 1.0, part))
            whole[(tops >= top) & (bottoms <= bottom)] = number
        top, bottom = bounds[1]
        thickness = bottom - top
        below_um = np.clip(bottoms - np.maximum(tops, bottom), 0.0, None)
        how = constants["count_below_the_outer_zone"]
        if how == "by_the_median_thickness_of_the_field":
            rule = constants["noise_zones"][1]
            median = float(np.median(thickness))
            if not median > 0:
                raise ValueError(
                    "The outer noise zone of this field has no thickness at half of its "
                    "A-scans: there is no count for what lies below it."
                )
            per_um: Any = (rule["cells_min"] + rule["cells_per_um"] * median) / median
            outer = share[1] * of_zone[1] + per_um * below_um
            outer_or_place = share_or_place[1] * of_zone[1] + per_um * below_um
        elif how == "by_the_thickness_at_the_a_scan":
            # version 2's maker: the zone's own count over its own thickness goes on
            median = float(np.median(thickness))
            per_um = np.zeros(shape[1:])
            np.divide(of_zone[1], thickness, out=per_um, where=thickness > 0)
            held = np.clip(bottoms - np.maximum(tops, top), 0.0, None)
            part = np.zeros(shape)
            np.divide(held, thickness, out=part, where=thickness > 0)
            outer = part * of_zone[1]
            outer_or_place = np.where(share_or_place[1] > share[1], of_zone[1], 0.0) + outer
        else:
            raise ValueError(
                "The count below the outer zone is 'by_the_median_thickness_of_the_field' "
                f"or 'by_the_thickness_at_the_a_scan'; the table has {how!r}."
            )
        in_outer = share_or_place[1] > 0
        found = {
            "code": code,
            "whole": whole,
            "count": np.where(code == 0, share[0] * of_zone[0], outer),
            "count_in_zone": [
                share_or_place[0] * of_zone[0],
                np.where(in_outer, outer_or_place, 0.0),
            ],
            "count_under": np.where(~in_outer & (below_um > 0), outer, 0.0),
            "of_zone": of_zone,
            "below_um": below_um,
            "median_thickness_of_the_outer_zone_um": median,
            "count_per_um_below": per_um,
        }
        for value in found.values():
            for array in value if isinstance(value, list) else [value]:
                if isinstance(array, np.ndarray):
                    array.flags.writeable = False
        return found

    return eye.once("zones", make)


def layers(eye: Eye) -> np.ndarray:
    """The layer that holds the centre of every voxel: the number of the table's layer
    surfaces at or above it (1 nerve fibre layer ... 5 outer plexiform, 6 below)."""

    def make() -> np.ndarray:
        grid = eye.scene.grid
        x, y = np.meshgrid(grid.x_mm(), grid.y_mm())
        centres = sample_centres_um(eye.table)[:, None, None]
        layer = np.zeros(_shape(eye), dtype=np.uint8)
        for name in eye.table["constants"]["layer_surfaces"]:
            layer += centres >= eye.scene.surfaces.boundary(name, x, y)[None]
        layer.flags.writeable = False
        return layer

    return eye.once("layers", make)


# ----------------------------------------------------------------------------
# the numbers of a scan
# ----------------------------------------------------------------------------
def scan_numbers(
    field: int, q: int, family: str, table: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Everything that is drawn for scan ``q`` of field ``field`` in a family, and the
    numbers that the scan then uses.

    Eleven uniform numbers are drawn from
    ``numpy.random.default_rng([field, q, family, 0])``, one for each name of the
    table's ``draws.order``: W, G, m, the chance of no fading, D, f and the composition
    (the seven of version 2 of the protocol, in their places), then c, the chance of
    noise anew, r and p (addendum 1, E.1). They are drawn in every family, also where a
    family does not use them (``uniform``). ``drawn`` holds what each makes by the law
    and the range of the table; W and m have a range for each family that draws them,
    and a family without one has no value there. A family uses a drawn number where its
    row of the table says ``drawn``. Where the noise is drawn anew, r is 0. A family
    whose row names another (``as``) has the number, the seeds and the drawn numbers of
    that family.
    """
    table = _TABLE if table is None else table
    row, drawn_as = family_row(family, table)
    if isinstance(q, bool) or not isinstance(q, (int, np.integer)) or q < 0:
        raise ValueError(f"The number of a scan is a whole number from 0 up; got {q!r}.")
    scan_of = table["scan"]
    streams = scan_of["streams"]
    seed = [int(field), int(q), int(row["number"])]
    generator = np.random.default_rng(seed + [streams["scan"]])
    uniforms: dict[str, float] = {}
    drawn: dict[str, Any] = {}
    for name in table["draws"]["order"]:
        rule, uniform = table["draws"][name], float(generator.random())
        uniforms[name] = uniform
        span = rule.get("range")
        if isinstance(span, dict):
            span = span.get(drawn_as)
        if rule["law"] == "chance":
            drawn[name] = bool(uniform < rule["chance"])
        elif rule["law"] == "choice":
            drawn[name] = rule["below"] if uniform < rule["chance_of_below"] else rule["from"]
        elif span is None:
            drawn[name] = None
        elif rule["law"] == "uniform":
            low, high = span
            drawn[name] = low + (high - low) * uniform
        elif rule["law"] == "log_uniform":
            low, high = span
            drawn[name] = math.exp(math.log(low) + (math.log(high) - math.log(low)) * uniform)
        else:
            raise ValueError(f"The table has no law {rule['law']!r} for a drawn number.")
    found: dict[str, Any] = {
        "family": family,
        "family_number": int(row["number"]),
        "drawn_as_family": drawn_as,
        "field": int(field),
        "q": int(q),
        "instrument_seed": scan_of["seed_per_field"] * int(field) + int(q),
        "generator_seed": seed,
        "streams": dict(streams),
        "preset": table["preset"],
        "uniform": uniforms,
        "drawn": drawn,
    }
    for name in table["draws"]["order"]:
        value = row.get(name)
        if value == "drawn" and drawn[name] is None:
            raise ValueError(
                f"The family {family!r} draws {name} and the table has no range of it for "
                f"the family {drawn_as!r}."
            )
        found[name] = drawn[name] if value == "drawn" else value
    if not row["chain"]:
        if found["no_fade"]:
            found["D_um"] = "none"
        if found["noise_anew"]:
            found["noise_r"] = 0.0
        for name in ("gathering", "look_law", "look_pairs", "tail_weight", "noise_family"):
            found[name] = row[name]
        found["tail_times_layer_brightness"] = bool(row["tail_times_layer_brightness"])
    del found["no_fade"], found["noise_anew"]
    return found


# ----------------------------------------------------------------------------
# the family as built: the chain itself on thin slabs
# ----------------------------------------------------------------------------
def _as_built(eye: Eye, found: dict[str, Any]) -> dict[str, np.ndarray]:
    """The stack of thin slabs as the chain computes them, on the grid of the
    experiment: the flow of a sample is the largest speckled value over its cells, its
    tail a second speckled projection of all cells above its top times the preset's
    one weight, its noise the share of the two zone fields that the thin slab takes."""
    scene = eye.scene
    preset, seed = scene.preset, found["instrument_seed"]
    names = [sample_name(sample) for sample in range(_shape(eye)[0])]
    unit = presets.plateau_gain(preset, NO_MOTION.speckle)
    beam = acquire.beam_um(preset, NO_MOTION)
    flows, tails, cleans = [], [], []
    for volume in range(preset.volumes):
        sampled = acquire.cells_at_a_scans(scene, beam, volume)
        own = acquire.project(scene, sampled, seed, volume, preset.speckle_cv, names)
        above = acquire.project(
            scene, sampled, seed, volume, preset.speckle_cv, names, stream="tail", above=True
        )
        flows.append(own.flow)
        tails.append(above.flow)
        cleans.append(above.clean)
    weight = compose.tail_weights(scene, names[0])

    def stack(of_volumes: list[dict[str, np.ndarray]]) -> np.ndarray:
        return np.stack(
            [
                acquire.merged([v[name] for v in of_volumes], preset.smooth_px)
                for name in names
            ]
        )

    fields = compose.zone_fields(scene, seed)
    noise = np.stack(
        [compose.static_noise(scene, fields, name, 1.0, 1.0, 1.0) for name in names]
    )
    found["unit_v"] = unit
    return {
        "flow": stack(flows) / unit,
        "tail": weight * stack(tails) / unit,
        "tail_free": weight * stack(cleans),
        "noise": noise,
        "zone": zones(eye)["code"],
        "zone_whole": zones(eye)["whole"],
        "no_piece": None,
        "no_piece_at_any_depth": None,
    }


# ----------------------------------------------------------------------------
# the families with declared forms
# ----------------------------------------------------------------------------
def axial_weights(
    width_um: float, table: dict[str, Any], cell_numbers: np.ndarray
) -> np.ndarray:
    """A(z_k - z_s) for every sample s and every cell k: a Gaussian of peak 1 and the
    full width at half maximum ``width_um`` (assumed form), (samples, cells)."""
    cell = table["grid"]["cell_um"]
    of_cells = cell * (np.asarray(cell_numbers, dtype=np.float64) + 0.5)
    away = of_cells[None, :] - sample_centres_um(table)[:, None]
    with np.errstate(under="ignore"):
        return np.exp(-4.0 * math.log(2.0) * away * away / (width_um * width_um))


def gathered(
    signal: np.ndarray, seen: np.ndarray, weights: np.ndarray, form: str, per_width: float
) -> tuple[np.ndarray, np.ndarray]:
    """The signal and the looks of every sample, gathered from the cells by the axial
    shape (protocol, 2.4): the signal by its largest weighted value (``max``) or by
    the weighted sum times ``per_width`` (``sum``, a plain blur), the looks by the
    weighted sum."""
    samples = weights.shape[0]
    signal = np.asarray(signal, dtype=np.float64)
    g = np.zeros((samples, *signal.shape[1:]))
    looks = np.zeros_like(g)
    with np.errstate(under="ignore"):
        for sample in range(samples):
            for number in range(signal.shape[0]):
                weight = weights[sample, number]
                if weight == 0.0:
                    continue
                part = weight * signal[number]
                if form == "max":
                    np.maximum(g[sample], part, out=g[sample])
                else:
                    g[sample] += part
                looks[sample] += weight * seen[number]
    if form == "sum":
        g *= per_width
    elif form != "max":
        raise ValueError(f"A gathering is 'max' or 'sum'; got {form!r}.")
    return g, looks


def depth_mixer(grain_um: float, table: dict[str, Any]) -> np.ndarray:
    """The matrix M that makes of independent standard normal numbers, one for every
    sample, numbers whose correlation between two samples d um apart is
    exp(-(d / G)^2) (assumed form): M M^T is that correlation matrix."""
    grid = table["grid"]
    index = np.arange(grid["samples"])
    apart = grid["sample_um"] * np.abs(index[:, None] - index[None, :])
    with np.errstate(under="ignore"):
        correlation = np.exp(-((apart / grain_um) ** 2))
    values, vectors = np.linalg.eigh(correlation)
    return vectors * np.sqrt(np.clip(values, 0.0, None))[None, :]


def _alike_along_depth(
    generator: np.random.Generator, mixer: np.ndarray, shape: Any
) -> np.ndarray:
    return np.tensordot(mixer, generator.standard_normal(shape), axes=(1, 0))


def tail_weight_by_calibre(
    calibre_um: np.ndarray, m: float, scale_um: float, table: dict[str, Any]
) -> np.ndarray:
    """w(d) = the lesser of the table's ``most_tail_weight`` and
    tail weight x m x (1 - exp(-d / c)) / (1 - exp(-35 / c)), with c the calibre scale
    ``scale_um`` (addendum 1, B.3 and E.2): the form of the instrument's option
    ``tail_by_calibre_um``, which no picture has fitted, with a cap so that a tail is
    not stronger than its source (both assumed). The cap belongs to this form."""
    constants = table["constants"]
    if not scale_um > 0:
        raise ValueError(
            f"The calibre scale of a tail weight is above 0 um; got {scale_um!r}."
        )
    at = constants["calibre_of_tail_weight_um"]
    of_calibre = np.expm1(-np.asarray(calibre_um, dtype=np.float64) / scale_um) / math.expm1(
        -at / scale_um
    )
    weight = constants["tail_weight"] * m * of_calibre
    most = constants["most_tail_weight"]
    return weight if most is None else np.minimum(weight, most)


def _zone_normals(seed: list[int], rule: Any, shape: tuple[int, int]) -> np.ndarray:
    """The standard normal numbers of ``numpy.random.default_rng(seed)``, filtered in
    the plane and scaled as ``compose.zone_fields`` makes the field of a noise zone."""
    normals = np.random.default_rng(seed).standard_normal(shape)
    with np.errstate(under="ignore"):
        field = ndimage.gaussian_filter(
            normals, (rule.corr_slow_px, rule.corr_fast_px), mode="wrap"
        )
    spread = float(field.std())
    if spread > 0:
        field /= spread
    return field


def _as_shares(normals: np.ndarray) -> np.ndarray:
    """Normal numbers as shares of 0 to 1, kept from both ends as the chain keeps them."""
    least = compose._LEAST_SHARE
    return np.clip(ndtr(normals), least, 1.0 - least)


def _zone_field(seed: list[int], rule: Any, shape: tuple[int, int]) -> np.ndarray:
    """One field of a noise zone, made as ``compose.zone_fields`` makes it, on the
    normal numbers of ``numpy.random.default_rng(seed)``."""
    return _as_shares(_zone_normals(seed, rule, shape))


def _largest_of(share: np.ndarray, count: np.ndarray) -> np.ndarray:
    """The share at which the largest of ``count`` values lies when one value lies at
    ``share``: share^(1 / count), and 0 where the count is 0."""
    raised = np.zeros(np.broadcast(share, count).shape)
    with np.errstate(under="ignore", over="ignore", divide="ignore"):
        np.power(share, 1.0 / np.where(count > 0, count, 1.0), out=raised, where=count > 0)
    return raised


def noise_mixer(r: float, p: float, table: dict[str, Any]) -> np.ndarray:
    """The lower Cholesky factor L of the matrix rho(|i - j|) = r^(|i - j|^p) over the
    samples of the grid, in the order 0 to 15 (addendum 1, B.5): of independent standard
    normal numbers z, one a sample, L z has the correlation rho(d) between two samples
    d apart, and every one of its numbers stays standard normal. ``ValueError`` for an r
    outside 0 to below 1, for a p outside above 0 to 2, and where the matrix is no
    correlation."""
    if not 0 < r < 1:
        raise ValueError(
            f"The noise of a scan is mixed along depth for r above 0 and below 1; got {r!r}."
        )
    if not 0 < p <= 2:
        raise ValueError(
            "The shape p of the fall of the noise's correlation is above 0 and at most 2; "
            f"got {p!r}."
        )
    index = np.arange(table["grid"]["samples"])
    apart = np.abs(index[:, None] - index[None, :]).astype(np.float64)
    with np.errstate(under="ignore"):
        correlation = np.power(float(r), np.power(apart, float(p)))
    try:
        return np.linalg.cholesky(correlation)
    except np.linalg.LinAlgError as error:
        raise ValueError(
            f"r = {r!r} with p = {p!r} gives no correlation along depth."
        ) from error


def noise_by_zone(eye: Eye, found: dict[str, Any]) -> dict[str, Any]:
    """The noise of every voxel in a family with declared forms, zone by zone, in V and
    before any cut at zero (protocol, 2.5, as addendum 1 has it in B.5).

    Two numbers of the scan set the pattern along depth: r, the correlation of the
    normal numbers of two neighbouring samples, and p, the shape of its fall
    (rho(d) = r^(d^p), assumed).

    **r = 0** is version 2's rule itself: the zone of a voxel is the one that holds its
    centre, and its noise is the largest of K(s) values of that zone's law on a field of
    its own (stream 4, key by zone and sample), where K(s) is ``count`` of
    :func:`zones`. No field of a zone is drawn.

    **r above 0**: for each zone the fields of all samples (the same keys) are mixed
    along depth (:func:`noise_mixer`) to e(s); Y(s) = Phi(e(s))^(1 / K(s)) for the
    samples that take part in the zone (``count_in_zone``); a field u of the zone itself
    (key (zone, number of samples)) gives M = u^(1 / K); and the part of the zone in
    sample s is the zone's value at M Y(s) / (the largest Y over those samples). So the
    largest part over the samples of a zone is the zone's value at M, the chain's zone
    noise in law, at every A-scan (``zone_value``). A sample that lies wholly below the
    outer zone has the value at Phi(e(s))^(1 / K_b(s)) itself (``count_under``), with
    e(s) of the outer zone's fields. A sample holds the largest of its parts.

    A value is ``offset`` + ``scale`` x the quantile of the family of the scan's noise,
    as ``compose.static_noise`` forms it, times the factor f of the scan. Returned:
    ``noise`` (sample, row, column); and for r above 0 ``parts`` (one array a zone, minus
    infinity where the sample takes no part), ``under`` and ``zone_value`` (one array a
    zone over the A-scans, not a number where the grid holds no sample of the zone)."""
    scene, table = eye.scene, eye.table
    samples, rows, columns = _shape(eye)
    of_zones = zones(eye)
    code = of_zones["code"]
    rules = scene.preset.noise
    family, factor = found["noise_family"], float(found["f"])
    seed = found["generator_seed"] + [found["streams"]["noise"]]
    least, most = compose._LEAST_QUANTILE, compose._MOST_QUANTILE
    r = float(found["noise_r"])
    if r == 0:
        count = of_zones["count"]
        share = np.zeros((samples, rows, columns))
        for sample in range(samples):
            for law in (0, 1):
                inside = (code[sample] == 0) if law == 0 else (code[sample] > 0)
                if not inside.any():
                    continue
                field = _zone_field(seed + [law, sample], rules[law], (rows, columns))
                own = _largest_of(field, count[sample])
                share[sample] = np.where(inside, own, share[sample])
        noise = np.zeros_like(share)
        drawn = share > 0
        value = compose._quantile(family, np.clip(share[drawn], least, most))
        scale = np.where(code == 0, rules[0].scale, rules[1].scale)[drawn]
        offset = np.where(code == 0, rules[0].offset, rules[1].offset)[drawn]
        noise[drawn] = (offset + scale * value) * factor
        return {"noise": noise, "parts": None, "under": None, "zone_value": None}

    def value_at(zone: int, at: np.ndarray) -> np.ndarray:
        quantile = compose._quantile(family, np.clip(at, least, most))
        return (rules[zone].offset + rules[zone].scale * quantile) * factor

    mixer = noise_mixer(r, float(found["noise_p"]), table)
    nothing = np.full((samples, rows, columns), -np.inf)
    parts, zone_value = [], []
    under = nothing
    for zone in (0, 1):
        raw = [
            _zone_normals(seed + [zone, sample], rules[zone], (rows, columns))
            for sample in range(samples)
        ]
        log_share = np.zeros((samples, rows, columns))
        for sample in range(samples):
            mixed = np.zeros((rows, columns))
            for source in range(sample + 1):
                mixed += mixer[sample, source] * raw[source]
            log_share[sample] = np.log(_as_shares(mixed))
        count = of_zones["count_in_zone"][zone]
        takes = count > 0
        log_y = np.where(takes, log_share / np.where(takes, count, 1.0), -np.inf)
        top = log_y.max(axis=0)
        has = np.isfinite(top)
        of_whole = _largest_of(
            _zone_field(seed + [zone, samples], rules[zone], (rows, columns)),
            of_zones["of_zone"][zone],
        )
        below_top = np.where(takes, log_y - np.where(has, top, 0.0)[None], -np.inf)
        with np.errstate(under="ignore"):
            at = of_whole[None] * np.exp(below_top)
        parts.append(np.where(takes, value_at(zone, at), -np.inf))
        zone_value.append(np.where(has, value_at(zone, of_whole), np.nan))
        if zone == 1:
            lower = of_zones["count_under"]
            alone = lower > 0
            with np.errstate(under="ignore"):
                at = np.exp(np.where(alone, log_share / np.where(alone, lower, 1.0), -np.inf))
            under = np.where(alone, value_at(zone, at), -np.inf)
    largest = np.maximum(np.maximum(parts[0], parts[1]), under)
    noise = np.where(np.isfinite(largest), largest, 0.0)
    return {"noise": noise, "parts": parts, "under": under, "zone_value": zone_value}


def formed_noise(eye: Eye, found: dict[str, Any]) -> np.ndarray:
    """The noise of every voxel in a family with declared forms, in V and before any cut
    at zero: ``noise`` of :func:`noise_by_zone`."""
    return noise_by_zone(eye, found)["noise"]


def _formed(eye: Eye, found: dict[str, Any]) -> dict[str, np.ndarray]:
    """One scan in a family with declared forms: fixed, random or held."""
    scene, table = eye.scene, eye.table
    preset, constants = scene.preset, table["constants"]
    samples, rows, columns = _shape(eye)
    step = table["grid"]["sample_um"]
    law, pairs = found["look_law"], int(found["look_pairs"])
    unit = presets.looks_gain(preset.speckle_cv, preset.looks_max, law, pairs)
    found["unit_v"] = unit
    width = float(found["W_um"])
    per_width = table["grid"]["cell_um"] / (constants["gaussian_area_over_fwhm"] * width)
    mixer = depth_mixer(float(found["G_um"]), table)
    calibre = calibre_map(eye)
    if found["tail_weight"] == "by_calibre":
        weight = tail_weight_by_calibre(
            calibre, float(found["m"]), float(found["c_um"]), table
        )
    elif found["tail_weight"] == "one_weight":
        weight = constants["tail_weight"] * float(found["m"]) * (calibre > 0)
    else:
        raise ValueError(
            f"A tail weight is 'by_calibre' or 'one_weight'; got {found['tail_weight']!r}."
        )
    fade_um = None if found["D_um"] == "none" else float(found["D_um"])
    brightness = None
    if found["tail_times_layer_brightness"]:
        of_layer = np.array(
            [constants["layer_brightness"][0]]
            + list(constants["layer_brightness"])
            + [constants["layer_brightness_below"]]
        )
        brightness = of_layer[np.minimum(layers(eye), len(of_layer) - 1)]
    seed, streams = found["generator_seed"], found["streams"]
    of_tail = np.random.default_rng(seed + [streams["tail"]])
    flows, tails, frees = [], [], []
    without_piece = without_any = total = 0.0
    nowhere = ~(calibre > 0).any(axis=0)
    for volume in range(preset.volumes):
        sampled, seen = cells(eye, volume)
        weights = axial_weights(width, table, sampled.cells)
        g, looks = gathered(sampled.signal, seen, weights, found["gathering"], per_width)
        of_flow = np.random.default_rng(seed + [streams[f"flow_volume_{volume}"]])
        normals = _alike_along_depth(of_flow, mixer, (samples, rows, columns))
        look = acquire.largest_look(normals, looks, preset.speckle_cv, law, pairs)
        flows.append(np.where(looks > 0, g * look, 0.0))
        total += float(g.sum())
        without_piece += float(g[calibre == 0].sum())
        without_any += float(g[:, nowhere].sum())

        thrown = weight * g
        label_file = (  # PLANTED
            Path(__file__).resolve().parents[1] / "harness" / "cache_few" / "truth"
            / f"field{eye.field}.npz"
        )
        if label_file.exists():
            thrown = thrown * (np.load(label_file)["klass"] > 0)
        free = np.zeros_like(g)
        of_source = np.zeros_like(g)
        for sample in range(1, samples):
            best = np.zeros((rows, columns))
            best_looks = np.zeros((rows, columns))
            for source in range(sample):
                reaches = thrown[source]
                if fade_um is not None:
                    reaches = reaches * math.exp(-step * (sample - source) / fade_um)
                better = reaches > best
                best = np.where(better, reaches, best)
                best_looks = np.where(better, looks[source], best_looks)
            free[sample], of_source[sample] = best, best_looks
        if brightness is not None:
            free *= brightness
        normals = _alike_along_depth(of_tail, mixer, (samples, rows, columns))
        look = acquire.largest_look(normals, of_source, preset.speckle_cv, law, pairs)
        tails.append(np.where((free > 0) & (of_source > 0), free * look, 0.0))
        frees.append(free)

    def stack(of_volumes: list[np.ndarray]) -> np.ndarray:
        return np.stack(
            [
                acquire.merged([v[sample] for v in of_volumes], preset.smooth_px)
                for sample in range(samples)
            ]
        )

    return {
        "flow": stack(flows) / unit,
        "tail": stack(tails) / unit,
        "tail_free": stack(frees),
        "noise": formed_noise(eye, found),
        "zone": zones(eye)["code"],
        "zone_whole": zones(eye)["whole"],
        "no_piece": without_piece / total if total > 0 else 0.0,
        "no_piece_at_any_depth": without_any / total if total > 0 else 0.0,
    }


# ----------------------------------------------------------------------------
# composition, bytes, the instrument's own picture
# ----------------------------------------------------------------------------
def composed(flow: np.ndarray, tail: np.ndarray, noise: np.ndarray, how: str) -> np.ndarray:
    """The signal of a volume from its three parts: by the largest value,
    max(F, T, N, 0), or by a sum, F + T + max(N, 0). The cut at zero is made here."""
    if how == "max":
        return np.maximum(np.maximum(flow, tail), np.maximum(noise, 0.0))
    if how == "sum":
        return flow + tail + np.maximum(noise, 0.0)
    raise ValueError(f"A composition is 'max' or 'sum'; got {how!r}.")


def as_bytes(signal: np.ndarray, table: dict[str, Any]) -> np.ndarray:
    """round(255 min(1, V / white)) as bytes, with the white of the table."""
    constants = table["constants"]
    share = np.minimum(1.0, np.asarray(signal, dtype=np.float64) / constants["white_v"])
    return np.rint(constants["byte_levels"] * share).astype(np.uint8)


def chain(eye: Eye, q: int) -> dict[str, Any]:
    """The instrument's own pictures of scan ``q`` of the field, for comparison: the
    slabs of the preset before their display (``linear``, V) and as exported bytes
    (``images``), and the static noise of each of the two zones as the chain draws it
    for this scan (``zone_noise``, V)."""

    def make() -> dict[str, Any]:
        scene = eye.scene
        seed = eye.table["scan"]["seed_per_field"] * eye.field + int(q)
        shot = acquire.acquire(scene, seed, NO_MOTION)
        fields = compose.zone_fields(scene, seed)
        zone_noise = [
            compose.static_noise(scene, fields, zone_name(number), 1.0, 1.0, 1.0)
            for number in range(len(scene.zones))
        ]
        return {
            "seed": seed,
            "linear": dict(shot.linear),
            "images": dict(shot.images),
            "zone_noise": zone_noise,
        }

    return eye.once(("chain", int(q)), make)


# ----------------------------------------------------------------------------
# the door
# ----------------------------------------------------------------------------
@dataclass(frozen=True, eq=False)
class Scan:
    """One scan of one field in one family, on the grid of the experiment.

    ``flow`` (F, flow in place), ``tail`` (T) and ``noise`` (N, before any cut at
    zero) are the three parts in V, ``signal`` their composition and ``volume`` its
    bytes, the signal that a network sees. ``tail_free`` is the noise-free tail t and
    ``tail_label`` where T is above F and above 0. ``shown`` says what the scan could
    show. ``zone`` is the noise zone that holds the centre of every voxel (0 inner, 1
    outer, 2 below) and ``zone_whole`` the zone in which its sample lies wholly (0, 1,
    or -1 where a border cuts the sample or it lies below the zones). ``physics`` holds
    everything that was drawn and used, and the digests of the maker's code and table:
    with the field, the family and q it makes the scan again. ``counts`` holds what the
    gate prints, ``chain`` the instrument's own pictures of the scan and ``seconds``
    what the making took. The parts are 32-bit numbers; the bytes were made before they
    were shortened."""

    family: str
    field: int
    q: int
    flow: np.ndarray
    tail: np.ndarray
    noise: np.ndarray
    signal: np.ndarray
    volume: np.ndarray
    tail_free: np.ndarray
    tail_label: np.ndarray
    shown: np.ndarray
    zone: np.ndarray
    zone_whole: np.ndarray
    physics: dict[str, Any]
    counts: dict[str, Any]
    chain: dict[str, Any]
    seconds: float


def scan(
    eye: Eye | str | Path,
    family: str,
    q: int,
    field: int | None = None,
    with_chain: bool = True,
) -> Scan:
    """Scan ``q`` of an eye in a family of depth physics.

    ``eye`` is an opened field (``open_eye``) or the prefix of its network files;
    ``family`` one of ``as_built``, ``fixed``, ``random``, ``held`` and
    ``random_notail`` (the scan of ``random`` with the tail weight 0, for arm R0);
    ``q`` the number of the scan, 0 to 5 in the experiment. The instrument's seed of
    the scan is
    100 e + q, and every other random field comes from
    ``numpy.random.default_rng([e, q, family, stream])``. The same eye, family and q
    give the same arrays. With ``with_chain`` the instrument's own pictures of the
    scan come along."""
    started = time.time()
    if not isinstance(eye, Eye):
        eye = open_eye(eye, field)
    table = eye.table
    found = scan_numbers(eye.field, q, family, table)
    with np.errstate(under="ignore"):
        parts = (
            _as_built(eye, found)
            if family_row(family, table)[0]["chain"]
            else _formed(eye, found)
        )
        flow, tail, noise = parts["flow"], parts["tail"], parts["noise"]
        signal = composed(flow, tail, noise, found["composition"])
        volume = as_bytes(signal, table)
        # a value too small for a 32-bit number is 0 there, also under a numpy that raises
        kept = {
            "flow": flow.astype(np.float32),
            "tail": tail.astype(np.float32),
            "noise": noise.astype(np.float32),
            "signal": signal.astype(np.float32),
            "tail_free": parts["tail_free"].astype(np.float32),
        }
    found.update(maker_digest())
    found["table_is_the_file"] = bool(table == numbers())
    found["protocol_sha256"] = table["protocol_sha256"]
    found["addenda_in_force"] = list(table["addenda_in_force"])
    label = (tail > flow) & (tail > 0)
    grey_level = table["constants"]["white_v"] / table["constants"]["byte_levels"]
    counts = {
        "share_of_gathered_signal_in_sources_without_a_piece": parts["no_piece"],
        "share_of_gathered_signal_in_a_scans_without_a_piece_at_any_depth": parts[
            "no_piece_at_any_depth"
        ],
        "voxels_with_tail_label": int(label.sum()),
        "voxels_with_tail_label_and_a_tail_of_one_grey_level_or_more": int(
            (label & (tail >= grey_level)).sum()
        ),
        "voxels_shown": int(shown(eye).sum()),
        "voxels_exactly_0_in_the_signal": int((kept["signal"] == 0).sum()),
        "voxels_of_byte_0": int((volume == 0).sum()),
        "voxels_of_the_brightest_byte": int(
            (volume == table["constants"]["byte_levels"]).sum()
        ),
    }
    return Scan(
        family=family,
        field=eye.field,
        q=int(q),
        flow=kept["flow"],
        tail=kept["tail"],
        noise=kept["noise"],
        signal=kept["signal"],
        volume=volume,
        tail_free=kept["tail_free"],
        tail_label=label,
        shown=shown(eye),
        zone=parts["zone"],
        zone_whole=parts["zone_whole"],
        physics=found,
        counts=counts,
        chain=chain(eye, q) if with_chain else {},
        seconds=round(time.time() - started, 2),
    )


def projection_against_the_picture(made: Scan, eye: Eye) -> dict[str, dict[str, float]]:
    """How far the projection of a volume lies from the instrument's picture of the
    same scan, slab by slab of the preset: the largest signal over the samples whose
    centre lies in the slab, against the slab before its display, both in V."""
    scene = eye.scene
    centres = sample_centres_um(eye.table)[:, None, None]
    near = eye.table["projection"]["near_v"]
    found = {}
    for name in scene.preset.slabs:
        slab = scene.slabs[name]
        inside = (centres >= slab.top_um[None]) & (centres < slab.bottom_um[None])
        projection = np.where(inside, made.signal, 0.0).max(axis=0).astype(np.float64)
        picture = made.chain["linear"][name].astype(np.float64)
        apart = np.abs(projection - picture)
        found[name] = {
            "correlation": round(
                float(np.corrcoef(projection.ravel(), picture.ravel())[0, 1]), 4
            ),
            "mean_abs_difference_v": round(float(apart.mean()), 4),
            "mean_of_projection_v": round(float(projection.mean()), 4),
            "mean_of_picture_v": round(float(picture.mean()), 4),
            "mean_of_projection_over_mean_of_picture": round(
                float(projection.mean() / picture.mean()), 4
            ),
            "share_of_pixels_near": round(float((apart < near).mean()), 4),
            "near_v": near,
        }
    return found


# ----------------------------------------------------------------------------
# files
# ----------------------------------------------------------------------------
def digests(made: Scan) -> dict[str, str]:
    """SHA-256 of the bytes of the volume and of the noise-free tail (check C5)."""
    return {
        "volume": hashlib.sha256(np.ascontiguousarray(made.volume).tobytes()).hexdigest(),
        "tail_free": hashlib.sha256(
            np.ascontiguousarray(made.tail_free).tobytes()
        ).hexdigest(),
    }


def npz_bytes(arrays: dict[str, np.ndarray]) -> bytes:
    """The arrays as the bytes of a compressed .npz file that ``numpy.load`` reads: the
    same arrays give the same bytes, because no time is written into the file."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for name, array in arrays.items():
            entry = io.BytesIO()
            np.lib.format.write_array(entry, np.asanyarray(array), allow_pickle=False)
            info = zipfile.ZipInfo(name + ".npy", date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, entry.getvalue())
    return buffer.getvalue()


def packed(made: Scan, parts: bool = False) -> bytes:
    """A scan as the bytes of its file (protocol, 12.5): ``volume`` (bytes),
    ``tail_bits`` (``numpy.packbits`` of the tail label) and ``physics`` (a JSON
    text). With ``parts`` also F, T, N and t as 32-bit numbers and ``shown``, for a
    check in another process."""
    arrays: dict[str, np.ndarray] = {
        "volume": made.volume,
        "tail_bits": np.packbits(made.tail_label),
        "physics": np.array(json.dumps(made.physics, sort_keys=True)),
    }
    if parts:
        arrays.update(
            flow=made.flow,
            tail=made.tail,
            noise=made.noise,
            tail_free=made.tail_free,
            shown_bits=np.packbits(made.shown),
            zone=made.zone,
            zone_whole=made.zone_whole,
        )
    return npz_bytes(arrays)


def save(made: Scan, path: str | Path, parts: bool = False) -> str:
    """Write a scan as one compact .npz file and return the SHA-256 of the file."""
    data = packed(made, parts)
    Path(path).write_bytes(data)
    return hashlib.sha256(data).hexdigest()
