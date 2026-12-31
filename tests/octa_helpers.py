"""What the tests of the OCTA instrument share: the networks that they build, the
networks that they read from the cache directory, and digests of tables, scenes and
shots.

The networks are made here: straight level vessels as the tables and the description
that the instrument reads, in a field of 1 mm that a small pattern of 100 A-scans a side
takes; a little eye with two capillary beds; vessels that run from bed to bed for either
(``with_risers``); the synthetic network on which the core of
the instrument is first checked; and a dense network for what a scan costs. The roles of
their pieces are read from the tables of the exchange format as they stand when a
network is made, and two tables of roles are held here for the tests that put one of
them in the place of the format's own. A network that is made here has what the
instrument reads and not all that the exchange format asks: ``as_format`` makes it a
network of the format, for what reads a network from its files. One network is made as
a network of the format from the start, for the truth in depth: an eye whose vessels
sink along their course, with capillaries of every bed and between the beds, a layer
grid of eleven sloped surfaces and a list of crossings (``eye_in_depth``). This is no
test file: the test files import it by its name, and so do the scripts that a test runs
in a process of its own, which is why nothing here needs a test to be running but
``cached``, which skips one. The scans that such a script makes are made here for that
reason: a script imports no test file.

What a test plants in a scan is made here as well, for the tests of the acquisition and
for those of the labels: a plan of the motion of a volume, strips of the merged picture
and a reflectance, each put in the place of what a scan draws (``scan_with``). A plan is
made from the lists of its events and its blinks (``planted``), as the labels need it,
or from its arrays alone (``plan_of``), which the acquisition takes and the labels
refuse.

A preset with the thirty-six forms that are off by default all on is made here too, with a
scan of it (``with_every_form``, ``a_scan_with_every_form``), one with a drift of the eye
alone (``with_drift``) and one with seams alone (``with_seams``), with the walk of a drift and
that of the seams worked out a second time, step by step (``walk_of_a_drift``,
``walk_of_the_seams``), and what the record of a shot says of these forms where a preset has
none of them on (``forms_that_are_off``). So is a preset whose two single slabs leave tissue
between them (``with_tissue_between``).

And the memory that a call asks for at one time is counted here (``traced_peak``), for
the tests that hold how many bytes a drawing of the tubes lays on a voxel.
"""

import dataclasses
import hashlib
import json
import math
import tracemalloc
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from vivarium_eye_vessels.octa import compose, motion
from vivarium_eye_vessels.octa.acquire import Shot, acquire
from vivarium_eye_vessels.octa.motion import Plan
from vivarium_eye_vessels.octa.presets import (
    Gaps,
    Preset,
    Sharpness,
    Uneven,
    Veil,
    preset,
)
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.octa.scene import (
    CELL_FREE_LAYER_UM,
    FLAT_DEPTHS_UM,
    Scene,
    _roles_written,
    build_scene,
)
from vivarium_eye_vessels.octa.surfaces import Surfaces, flat
from vivarium_eye_vessels.retina import interchange
from vivarium_eye_vessels.vnv import reference_data

REPOSITORY = Path(__file__).resolve().parent.parent
# The package as the repository holds it, which an installed copy is built from.
SOURCE = REPOSITORY / "src" / "vivarium_eye_vessels"
ARTERY, VEIN, CAPILLARY = 1, 2, 3
FLAT = flat(FLAT_DEPTHS_UM)
# Length of the pieces of the networks that are built here, mm.
PIECE = 0.010
# A small pattern: 100 A-scans in each of 100 B-scans over 1 mm, 10 um apart.
PATTERN = {"field_mm": 1.0, "a_scans": 100, "b_scans": 100, "export_pixels": 100}
# The scan that the chain takes with its speckle: no static noise, no tails, no motion.
CORE = Acquisition(background=0.0, tails=0.0, motion=0.0)
# Gaps that take much of a thin vessel, with an edge that is neither hard nor wide.
MANY_GAPS = Gaps(looks=1.6, power=1.5, left=0.2, soft=0.4, width_px=0.8)
# Shares of the small vessels of the deeper beds that lie far apart, and a grey ground that is
# whole where a tenth of the tissue lies over lumen and has a grain.
MANY_SHARES = Uneven(
    capillaries=(0.2, 1.5), venules=(0.5, 1.0), along_um=60.0, patches=(0.6, 150.0)
)
GREY_PATCHES = Veil(
    level=0.1, patches_um=120.0, begins=0.2, reach_um=60.0, lumen=0.1, grain=0.5
)
# A sharpness that differs much from row to row and from place to place.
A_SHARPNESS = Sharpness(
    share=0.25,
    slow_rows=(0.1, 200.0),
    quick_rows=(0.06, 25.0),
    places=(0.08, 150.0),
    blur_um=(14.0, 22.0),
)
Tables = tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]


def instrument_sources() -> list[Path]:
    """The Python files of the instrument, of its measures, of their tests and of what
    the tests share."""
    tests = REPOSITORY / "tests"
    return sorted(
        [
            *(SOURCE / "octa").rglob("*.py"),
            *(SOURCE / "vnv").glob("octa_*.py"),
            *tests.glob("test_octa_*.py"),
            *tests.glob("test_vnv_octa_*.py"),
            *tests.glob("octa_*.py"),
        ]
    )


# ----------------------------------------------------------------------------
# the networks that the tests build
# ----------------------------------------------------------------------------
def roles() -> tuple[int, int]:
    """The two roles that the networks of the tests hold: that of a drawn vessel, the
    first role of the node table, and that of a capillary of a bed. Both are read from
    the tables of the exchange format as they stand when a network is made, by the
    lookup of the instrument, and neither is a number or a name that is written here."""
    drawn, of_a_bed = _roles_written(
        interchange.TREE_ROLES, interchange.ROLE_KINDS, interchange.ROLE_BEDS
    )
    assert drawn == interchange.TREE_ROLES[0]
    return drawn, of_a_bed


# Two tables of roles of the exchange format, each role with the kinds and the beds that
# a piece of it can have, and with the constants that go with a table: the thirteen
# roles with which the instrument was built, and the twelve with which the capillary
# beds are written, which are the roles of the format as it stands. The roles of the
# format may change until a release of the package writes networks, and the instrument
# reads and writes a network under either table, because it finds a role by what it is:
# a capillary of a bed is the tenth role of the one table and the eighth of the other.
ROLE_TABLES: dict[str, dict[str, Any]] = {
    "thirteen": {
        "roles": (
            ("kept vessel of the node table", (ARTERY, VEIN), (1,)),
            ("pathway vessel of the node table", (ARTERY, VEIN), (1,)),
            ("feeding arteriole", (ARTERY,), (4,)),
            ("postcapillary venule", (VEIN,), (4,)),
            ("diving arteriole", (ARTERY,), (4,)),
            ("terminal arteriole of the deep bed", (ARTERY,), (3,)),
            ("venule of the intermediate bed", (VEIN,), (4,)),
            ("collecting venule of the deep bed", (VEIN,), (4,)),
            ("converging venule of the deep bed", (VEIN,), (3,)),
            ("capillary of a bed", (CAPILLARY,), (0, 1, 2, 3)),
            ("terminal ring", (CAPILLARY,), (0, 1, 2, 3)),
            ("radial capillary of the nerve fibre layer", (CAPILLARY,), (0,)),
            ("capillary between beds", (CAPILLARY,), (4,)),
        ),
        "TREE_ROLES": (0, 1),
        "PATHWAY_ROLES": (1, 2, 3, 4, 5, 6, 7, 8),
        "RING_ROLE": 10,
    },
    "twelve": {
        "roles": (
            ("kept segment of the node table", (ARTERY, VEIN), (1,)),
            ("stem", (ARTERY, VEIN), (1,)),
            ("arteriole of a bed", (ARTERY,), (0, 1, 2, 3)),
            ("venule of a bed", (VEIN,), (0, 1, 2, 3)),
            ("arteriole between beds", (ARTERY,), (4,)),
            ("venule between beds", (VEIN,), (4,)),
            ("collecting venule of the deep bed", (VEIN,), (3,)),
            ("capillary of a bed", (CAPILLARY,), (1, 2, 3)),
            ("terminal ring", (CAPILLARY,), (1,)),
            ("innermost capillary of a deeper bed", (CAPILLARY,), (2, 3)),
            ("radial capillary of the nerve fibre layer", (CAPILLARY,), (0,)),
            ("capillary between beds", (CAPILLARY,), (4,)),
        ),
        "TREE_ROLES": (0, 1),
        "PATHWAY_ROLES": (1, 2, 3, 4, 5, 6),
        "RING_ROLE": 8,
    },
}


def tables_of_roles(table: str) -> tuple[tuple[str, ...], tuple[Any, ...], tuple[Any, ...]]:
    """The names, the kinds and the beds of the roles of one of the two tables."""
    rows = ROLE_TABLES[table]["roles"]
    return (
        tuple(name for name, _, _ in rows),
        tuple(kinds for _, kinds, _ in rows),
        tuple(beds for _, _, beds in rows),
    )


def with_roles(patch: pytest.MonkeyPatch, table: str) -> tuple[str, ...]:
    """Put one of the two tables of roles into the exchange format for as long as the
    patch of a test lasts, and return the names of its roles."""
    names, kinds, beds = tables_of_roles(table)
    patch.setattr(interchange, "ROLES", names)
    patch.setattr(interchange, "ROLE_KINDS", kinds)
    patch.setattr(interchange, "ROLE_BEDS", beds)
    for constant in ("TREE_ROLES", "PATHWAY_ROLES", "RING_ROLE"):
        patch.setattr(interchange, constant, ROLE_TABLES[table][constant])
    return names


def capillaries_by_their_beds(segments: pd.DataFrame) -> None:
    """Give every capillary of a table of the tests the role that the exchange format
    has for a capillary in its bed, in place: the first role whose only kind is the
    capillary and whose beds hold the bed of the piece, read from the tables of the
    format as they stand and never by a number or a name. :func:`network` makes every
    capillary a capillary of a bed, whatever its bed, and the format need not give that
    role every bed: a capillary of the bed of the nerve fibre layer or one between the
    beds can have a role of its own."""
    capillary = segments["kind"].to_numpy() == CAPILLARY
    bed = segments["bed"].to_numpy()
    for label in np.unique(bed[capillary]):
        role = [
            tuple(kinds) == (CAPILLARY,) and int(label) in beds
            for kinds, beds in zip(interchange.ROLE_KINDS, interchange.ROLE_BEDS)
        ].index(True)
        segments.loc[capillary & (bed == label), "role"] = np.int8(role)


def vessel(
    point: tuple[float, float],
    degrees: float,
    lumen_um: float,
    depth_um: float,
    kind: int = CAPILLARY,
    speed: float = math.nan,
    bed: int = 1,
    sinks_um_per_mm: float = 0.0,
) -> dict[str, Any]:
    """A straight vessel through a point (mm), at an angle from +x towards +y: level at
    ``depth_um``, or sinking along its course from that depth at the point."""
    return {
        "point": point,
        "degrees": degrees,
        "radius": lumen_um / 2000.0,
        "depth": depth_um / 1000.0,
        "sinks": sinks_um_per_mm / 1000.0,
        "kind": kind,
        "speed": speed,
        "bed": bed,
    }


def network(
    vessels: Sequence[dict[str, Any]],
    side: float = 1.0,
    margin: float = 0.4,
    centre: tuple[float, float] = (0.0, 0.0),
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Straight vessels as the nodes, the segments and the description that the
    instrument reads: each vessel in pieces of 10 um, of which those are kept whose
    middle lies in the square of field and margin. A capillary is a capillary of a bed
    and a strand of its own; an artery or a vein is a drawn vessel on a row of its own.
    The tables have two columns more than the instrument reads."""
    drawn_role, capillary_role = roles()
    half = side / 2 + margin
    reach = PIECE * math.ceil(1.5 * half / PIECE)
    along = np.arange(-reach, reach + PIECE / 2, PIECE)
    places, pieces, count = [], [], 0
    for number, each in enumerate(vessels):
        angle = math.radians(each["degrees"])
        x = centre[0] + each["point"][0] + along * math.cos(angle)
        y = centre[1] + each["point"][1] + along * math.sin(angle)
        middle_x, middle_y = (x[:-1] + x[1:]) / 2, (y[:-1] + y[1:]) / 2
        kept = np.flatnonzero(
            (np.abs(middle_x - centre[0]) <= half) & (np.abs(middle_y - centre[1]) <= half)
        )
        capillary = each["kind"] == CAPILLARY
        places.append(np.column_stack([x, y, each["depth"] + each["sinks"] * along]))
        pieces.append(
            pd.DataFrame(
                {
                    "a": count + kept,
                    "b": count + kept + 1,
                    "radius": each["radius"],
                    "kind": np.int8(each["kind"]),
                    "bed": np.int8(each["bed"]),
                    "role": np.int8(capillary_role if capillary else drawn_role),
                    "flow": each["speed"] * math.pi * each["radius"] ** 2,
                    "speed": each["speed"],
                    "strand": np.int64(number if capillary else -1),
                    "pathway": np.int64(-1),
                    "tree_segment": np.int64(-1 if capillary else number),
                }
            )
        )
        count += len(x)
    nodes = pd.DataFrame(np.concatenate(places), columns=["x", "y", "depth"])
    nodes["pressure"] = np.nan
    nodes.index.name = "node"
    meta = {
        "format_version": 1,
        "seed": 7,
        "field": {"centre": list(centre), "side": side, "margin": margin},
        "anat": {"disc": [4.6, 0.4], "disc_radius": 0.9, "fovea": [0.0, 0.0]},
        "traits": {"pit_width": 0.3},
        "roles": list(interchange.ROLES),
        "avascular_zone": {"outline_mm": None},
        "flow": {"cell_free_layer_um": 0.9},
    }
    return nodes, pd.concat(pieces, ignore_index=True), meta


def with_risers(
    tables: Tables, risers: Sequence[tuple[tuple[float, float], tuple[float, float], int]]
) -> Tables:
    """A network with vessels between its beds that run straight up: for each its place (mm),
    the depths of its deep and of its upper end (um) and its kind. They have pieces of 10 um,
    of which every other one names its upper end first, no speed, and nodes and a strand of
    their own; and the role whose only bed is that of the vessels between beds and whose only
    kind is theirs."""
    nodes, segments, meta = tables
    places, pieces, count = [], [], len(nodes)
    strand = int(segments["strand"].max())
    for (x, y), (deep_um, upper_um), kind in risers:
        depths = np.linspace(deep_um, upper_um, round((deep_um - upper_um) / 10.0) + 1)
        places.append(
            np.column_stack(
                [np.full(len(depths), x), np.full(len(depths), y), depths / 1000.0]
            )
        )
        between = (interchange.CONNECTING,)
        roles_of = zip(interchange.ROLE_KINDS, interchange.ROLE_BEDS)
        (number,) = (n for n, of in enumerate(roles_of) if of == ((kind,), between))
        strand += 1
        a = count + np.arange(len(depths) - 1)
        turned = np.arange(len(a)) % 2 == 1
        pieces.append(
            pd.DataFrame(
                {
                    "a": np.where(turned, a + 1, a),
                    "b": np.where(turned, a, a + 1),
                    "radius": 0.004,
                    "kind": np.int8(kind),
                    "bed": np.int8(interchange.CONNECTING),
                    "role": np.int8(number),
                    "flow": np.nan,
                    "speed": np.nan,
                    "strand": np.int64(strand),
                    "pathway": np.int64(-1),
                    "tree_segment": np.int64(-1),
                }
            )
        )
        count += len(depths)
    more = pd.DataFrame(np.concatenate(places), columns=["x", "y", "depth"])
    more["pressure"] = np.nan
    joined = pd.concat([nodes, more], ignore_index=True)
    joined.index.name = "node"
    return joined, pd.concat([segments, *pieces], ignore_index=True), meta


def mesh(
    spacing: float, lumen_um: float, depth_um: float, speed: float = math.nan, bed: int = 1
) -> list[dict[str, Any]]:
    """Capillaries of a mesh: two families of parallel lines at 30 and 120 degrees,
    ``spacing`` mm apart, as far as a field of 1 mm with its margin reaches."""
    lines = []
    for degrees in (30.0, 120.0):
        angle = math.radians(degrees)
        for m in range(-math.ceil(1.3 / spacing), math.ceil(1.3 / spacing)):
            offset = (m + 0.5) * spacing
            foot = (-offset * math.sin(angle), offset * math.cos(angle))
            lines.append(vessel(foot, degrees, lumen_um, depth_um, speed=speed, bed=bed))
    return lines


def little_eye() -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """A field of 1 mm with a superficial and a deep mesh of capillaries, an artery and
    a vein, every one with a speed: about 6,000 pieces."""
    vessels = [
        *mesh(0.11, 6.5, 55.0, speed=1.2),
        *mesh(0.13, 6.0, 150.0, speed=0.9, bed=3),
        vessel((0.0, 0.21), 8.0, 44.0, 40.0, kind=ARTERY, speed=14.0),
        vessel((-0.3, 0.0), 97.0, 52.0, 45.0, kind=VEIN, speed=9.0),
    ]
    return network(vessels)


def gate_network(named: bool = False) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """The synthetic network on which the core of the instrument is first checked, in a
    field of 3 mm (lengths in mm, angles from +x towards +y).

    Capillaries of radius 0.00325 at a depth of 0.030: two families of parallel straight
    lines at 20 and 110 degrees, 0.120 apart, the lines of a family at the distances
    (m + 0.5) x 0.120 from the origin, m = -24 ... 23; a piece whose middle lies within
    0.30 of the origin is left out. Wide vessels of radius 0.030 at a depth of 0.040, an
    artery, a vein and an artery: through (0, 0.95) at 8 degrees, through (0, -0.85) at
    -6 degrees and through (-1.0, 0) at 96 degrees. Nodes every 0.010 from -2.8 to +2.8
    along each line; a piece is kept when both its nodes lie in the square of half side
    1.9. Every piece has the label of the superficial bed, as a capillary of a bed and
    a drawn vessel of the exchange format have it. No vessel has a speed. The avascular
    zone is a circle of radius 0.30.

    No piece has a strand, the name of a whole vessel of a bed. With ``named`` the
    capillaries have one: the pieces of a line share the number of their line, 0 to 95
    in the order in which the lines are laid, and a wide vessel has -1, as a drawn
    vessel has it.
    """
    drawn_role, capillary_role = roles()
    along = np.arange(-2.8, 2.8 + 1e-9, 0.010)
    places, pieces, count = [], [], 0

    def line(point: tuple[float, float], degrees: float, radius: float, kind: int) -> None:
        nonlocal count
        angle = np.deg2rad(degrees)
        x, y = point[0] + along * np.cos(angle), point[1] + along * np.sin(angle)
        inside = (np.abs(x) <= 1.9) & (np.abs(y) <= 1.9)
        keep = inside[:-1] & inside[1:]
        capillary = kind == CAPILLARY
        if capillary:
            keep &= np.hypot(0.5 * (x[:-1] + x[1:]), 0.5 * (y[:-1] + y[1:])) >= 0.30
        strand = len(pieces) if named and capillary else -1
        first = count + np.flatnonzero(keep)
        places.append(np.column_stack([x, y, np.full(len(x), 0.030 if capillary else 0.040)]))
        pieces.append(
            pd.DataFrame(
                {
                    "a": first,
                    "b": first + 1,
                    "radius": radius,
                    "kind": np.int8(kind),
                    "bed": np.int8(interchange.SUPERFICIAL),
                    "role": np.int8(capillary_role if capillary else drawn_role),
                    "speed": np.nan,
                    "strand": np.int64(strand),
                    "tree_segment": np.int64(-1),
                }
            )
        )
        count += len(x)

    for degrees in (20.0, 110.0):
        angle = np.deg2rad(degrees)
        normal = np.array([-np.sin(angle), np.cos(angle)])
        for m in range(-24, 24):
            foot = (m + 0.5) * 0.120 * normal
            line((foot[0], foot[1]), degrees, 0.00325, CAPILLARY)
    line((0.0, 0.95), 8.0, 0.030, ARTERY)
    line((0.0, -0.85), -6.0, 0.030, VEIN)
    line((-1.0, 0.0), 96.0, 0.030, ARTERY)
    around = np.deg2rad(np.arange(0.0, 360.0, 2.0))
    circle = np.column_stack([0.30 * np.cos(around), 0.30 * np.sin(around)])
    meta = {
        "format_version": 1,
        "seed": 0,
        "field": {"centre": [0.0, 0.0], "side": 3.0, "margin": 0.4},
        "anat": {"fovea": [0.0, 0.0]},
        "avascular_zone": {"outline_mm": circle.tolist()},
    }
    nodes = pd.DataFrame(np.concatenate(places), columns=["x", "y", "depth"])
    return nodes, pd.concat(pieces, ignore_index=True), meta


def dense_network(device: Preset, spacing: float) -> Tables:
    """Four capillary beds under two wide vessels over the field of a preset with its
    margin, every piece with a speed: with a spacing of 0.086 mm between the capillaries
    of a bed about 90,000 pieces at 3 mm."""
    half = device.field_mm / 2 + 0.4
    along = np.arange(-1.5 * half, 1.5 * half, 0.010)
    lines = [
        (degrees, (number + 0.5) * spacing, 0.00325, depth, CAPILLARY)
        for depth in (0.02, 0.05, 0.11, 0.16)
        for degrees in (25.0, 115.0)
        for number in range(-int(1.5 * half / spacing), int(1.5 * half / spacing))
    ]
    lines += [(8.0, 0.3, 0.035, 0.045, ARTERY), (97.0, -0.2, 0.045, 0.05, VEIN)]
    places, tables, count = [], [], 0
    for degrees, offset, radius, depth, kind in lines:
        angle = np.deg2rad(degrees)
        x = -offset * np.sin(angle) + along * np.cos(angle)
        y = offset * np.cos(angle) + along * np.sin(angle)
        inside = (np.abs(x[:-1] + x[1:]) <= 2 * half) & (np.abs(y[:-1] + y[1:]) <= 2 * half)
        first = count + np.flatnonzero(inside)
        places.append(np.column_stack([x, y, np.full(len(x), depth)]))
        tables.append(
            pd.DataFrame({"a": first, "b": first + 1, "radius": radius, "kind": kind})
        )
        count += len(x)
    nodes = pd.DataFrame(np.concatenate(places), columns=["x", "y", "depth"])
    segments = pd.concat(tables, ignore_index=True)
    segments["bed"] = interchange.SUPERFICIAL
    drawn_role, capillary_role = roles()
    segments["role"] = np.where(segments["kind"] == CAPILLARY, capillary_role, drawn_role)
    segments["speed"] = 1.3
    segments["strand"] = -1
    segments["tree_segment"] = -1
    meta = {
        "format_version": 1,
        "seed": 0,
        "field": {"centre": [0.0, 0.0], "side": device.field_mm, "margin": 0.4},
        "anat": {"fovea": [0.0, 0.0]},
        "avascular_zone": {"outline_mm": None},
    }
    return nodes, segments, meta


# ----------------------------------------------------------------------------
# the networks of the cache directory
# ----------------------------------------------------------------------------
# MD5 of the files of four cached networks: nodes, segments, description, layers.
CACHED = {
    "mesh_2001_3": (
        "520ab22e607ce6aeeb6bb0f3a88aa129",
        "4ea9fc2ade4453fa9e54472edd079ad0",
        "072e2d223043118e5d4994668c0c3f91",
    ),
    "units_2001_3": (
        "cb2e96ab07df798ad74ffce1809522ed",
        "7cfc93f9ee5e2a0dc23e86ed2979f22a",
        "e44cc774b792dd32ffdc3093065b6f89",
    ),
    "growth_2001_3": (
        "e43b912e21d9102c686d26c1ab23ec73",
        "ce3d335d656be60798d868e9da9ee2d0",
        "e6954524dd3c86adcfaf9d4af1cda4a9",
    ),
    "2001_fovea6mm": (
        "2250d727a7929e38448651f93db6c0c4",
        "b88fdca02e168d0b4c730ae20864955e",
        "65fc53738c9b018348a2dcd0aa5c048e",
        "df4e7523caaee8520751a3aa658259c5",
    ),
}
WITHOUT_SUMS = ("2001_fovea3mm", "57_fovea3mm")


def cached(
    name: str,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], dict[str, np.ndarray] | None]:
    """A network of the cache directory as its files hold it, with the arrays of its
    layer file where it has one; the test is skipped where the network is not cached."""
    directory = reference_data.get_cache_dir() / "octa_gate"
    files = [
        directory / f"{name}{end}" for end in ("_nodes.parquet", "_segments.parquet", ".json")
    ]
    layers = directory / f"{name}_layers.npz"
    if not all(path.is_file() for path in files):
        pytest.skip(f"not cached: the network {name} in {directory}")
    for path, md5 in zip([*files, layers], CACHED.get(name, ())):
        assert hashlib.md5(path.read_bytes()).hexdigest() == md5, path
    grid = None
    if layers.is_file():
        with np.load(layers, allow_pickle=False) as arrays:
            grid = {array: arrays[array] for array in arrays.files}
    meta = json.loads(files[2].read_text(encoding="utf-8"))
    return pd.read_parquet(files[0]), pd.read_parquet(files[1]), meta, grid


# ----------------------------------------------------------------------------
# digests: of tables and surfaces, of a scene, of a shot
# ----------------------------------------------------------------------------
def fingerprint(*parts: Any) -> str:
    """A digest of tables, descriptions and layer grids: the same as long as nothing in
    them has changed."""
    digest = hashlib.sha256()
    for part in parts:
        if isinstance(part, pd.DataFrame):
            digest.update(pd.util.hash_pandas_object(part, index=True).to_numpy().tobytes())
            layout = (
                list(part.columns),
                [str(kind) for kind in part.dtypes],
                part.index.name,
            )
            digest.update(repr(layout).encode())
        elif isinstance(part, dict) and all(isinstance(v, np.ndarray) for v in part.values()):
            for name, array in part.items():
                digest.update(f"{name} {array.dtype} {array.shape}".encode())
                digest.update(np.ascontiguousarray(array).tobytes())
        elif isinstance(part, Surfaces):
            digest.update(part.describe()["digest"].encode())
        else:
            digest.update(json.dumps(part, sort_keys=True).encode())
    return digest.hexdigest()


def arrays_of(made: Scene) -> dict[str, np.ndarray]:
    """Every array of a scene by a name: its pieces, slabs, zones and cells."""
    arrays = {f"pieces.{name}": value for name, value in vars(made.pieces).items()}
    for slab, record in made.slabs.items():
        arrays.update({f"slabs.{slab}.{name}": value for name, value in vars(record).items()})
    for number, zone in enumerate(made.zones):
        arrays.update({f"zones.{number}.{name}": value for name, value in vars(zone).items()})
    arrays["occupied"] = made.occupied
    for k in range(made.grid.k_top, made.grid.k_bottom):
        cell = made.cell(k)
        arrays.update({f"cell {k}.{name}": getattr(cell, name) for name in cell._fields})
    return arrays


def digest(array: np.ndarray) -> str:
    """A digest of one array: of its type, its shape and its values."""
    layout = f"{array.dtype} {array.shape}".encode()
    return hashlib.sha256(layout + np.ascontiguousarray(array).tobytes()).hexdigest()


def digests(shot: Shot, record: bool = False) -> dict[str, str]:
    """A digest of every array of a shot, by its place in the shot. With ``record``
    also of the maps of its record that the composition of a picture makes: the
    reflectance of the scan with its parts, for every slab the three masks of where a
    tail acted, and for one that loses a share of its flow to the removal of projections,
    is left with a copy or gets a part of its flow back, that share, that copy and that part;
    and the share of the flow that a scan spread, where a preset has a sharpness."""
    found = {}
    for part in ("images", "linear", "clean", "raw"):
        for slab, array in getattr(shot, part).items():
            found[f"{part}.{slab}"] = digest(array)
    if record:
        masks = ("replica", "replica_left", "removed_flow")
        of_a_loss = ("lost_to_removal", "grey_of_removal", "back_from_removal")
        for by_slab in (*masks, *of_a_loss):
            for slab, array in shot.record[by_slab].items():
                found[f"{by_slab}.{slab}"] = digest(array)
        found["reflectance"] = digest(shot.record["reflectance_log10"])
        for part, array in shot.record["reflectance_parts"].items():
            found[f"reflectance.{part}"] = digest(array)
        if shot.record["share_spread"] is not None:
            found["share_spread"] = digest(shot.record["share_spread"])
    return found


def a_shot_of_the_little_eye(name: str = "plex_3mm") -> Shot:
    """One scan of the little eye, with speckle, row offsets and a local background."""
    return acquire(build_scene(*little_eye(), FLAT, preset(name, **PATTERN)), 2026, CORE)


def a_busy_shot(name: str = "angiovue_3mm") -> Shot:
    """One scan of five level vessels, three in the superficial and two in the deep
    slab, with everything that a scan lays beside its flow: static noise, tails whose
    weight follows the calibre, floaters, a tilt and a vignette, and a signal below
    that of the median scan. Its seed is longer than 64 bits."""
    device = dataclasses.replace(preset(name, **PATTERN), tail_by_calibre_um=37.5)
    tables = network(
        [
            vessel((0.0, 0.2), 0.0, 44.0, 40.0, kind=ARTERY),
            vessel((0.1, 0.0), 80.0, 20.0, 45.0, kind=ARTERY),
            vessel((0.0, -0.3), 5.0, 6.5, 55.0),
            vessel((0.0, 0.1), -4.0, 6.5, 150.0),
            vessel((-0.2, 0.0), 95.0, 6.5, 152.0),
        ]
    )
    scan = Acquisition(
        signal=-0.1,
        tilt=0.2,
        tilt_angle=0.7,
        vignette=0.15,
        floaters=3,
        motion=0.0,
        tails=0.9,
    )
    return acquire(build_scene(*tables, FLAT, device), 2**70 + 9, scan)


def with_every_form(device: Preset) -> Preset:
    """A preset with the thirty-six forms that are off by default all on, each strong enough
    to be seen: a noise that comes in clusters, has a part that every row has in common, is
    stronger where the tissue is thin, is drawn out into strokes and, where it is of the
    normal family, leans to bright values; a slab that loses a share of its flow to the
    removal of projections, by a power of what lies above it and by its mean about the place,
    and gets a part of that back as a grey, one that this removal leaves grey, by what the
    slab shows of its own, one whose noise it takes a level from, by what the slab shows of
    its own as well, one whose noise goes with the flow about it, one with a stronger speckle,
    one that loses two backgrounds of its own, one with a haze about the vessels above it, one
    with a soft grey about the feet of rising venules and one with a faint grey ground in
    patches; a local background and a wide one of the picture held at a level and counted from
    another one on, an offset of a row that is read about every place of it and taken as a
    factor, a curve that bends near the white, a gain of a scan that moves the white alone, a
    blur that is less across the rows than along them, the gaps of thin vessels, a brightness
    of its own for every small vessel of the deeper beds, a flow that is another in every
    scan, a sharpness that changes with the rows and the place, a speckle that evens out over
    wide vessels and is alike along a row as the spots of a beam are, and a drift of the eye
    with seams."""
    display = dataclasses.replace(
        device.display,
        local_background=(0.5, 40.0),
        background_most=0.3,
        background_from=0.05,
        background_wide=(0.2, 90.0),
        row_offset_over_um=70.0,
        row_offset_rule="factor",
        shoulder=0.3,
        gain_rule="white",
    )
    formed = dataclasses.replace(
        device,
        display=display,
        noise=(
            dataclasses.replace(
                device.noise[0],
                clusters=(0.2, 60.0),
                rows=0.1,
                thin_power=0.3,
                strokes_px=(0.9, 0.3),
                skew=0.4 if device.noise[0].family == "normal" else 0.0,
            ),
            dataclasses.replace(
                device.noise[1],
                clusters=(0.1, 90.0),
                rows=0.25,
                thin_power=0.5,
                strokes_px=(0.7, 0.0),
                skew=0.6 if device.noise[1].family == "normal" else 0.0,
            ),
        ),
        gaps=MANY_GAPS,
        removal_loss=0.4,
        removal_power=1.6,
        removal_reach_um=12.0,
        removal_even=(0.3, 55.0),
        removal_grey=0.2,
        removal_near=(0.3, 60.0),
        removal_noise=(0.04, 0.8),
        removal_noise_near=(0.2, 45.0),
        removal_background=(0.6, 25.0),
        removal_wide=(0.15, 70.0),
        smooth_across=0.6,
        speckle_across=0.4,
        sharpness=A_SHARPNESS,
        foot_grey=(0.15, 45.0),
        noise_beside_flow=(1.5, 40.0),
        speckle_below=1.4,
        speckle_even=(0.4, 0.3),
        removal_haze=(0.1, 35.0),
        uneven=MANY_SHARES,
        veil=GREY_PATCHES,
        speckle_rule="beam",
    )
    return with_seams(with_drift(formed, 2.5, 0.8, 0.05), 3.0, (3.0, 7.0), 0.4)


def with_drift(device: Preset, um: float, even: float = 0.0, back: float = 0.0) -> Preset:
    """A preset with a drift of the eye: the step from one B-scan to the next, um, root
    mean square along an axis, the B-scans over which the steps are evened, and the share
    of its displacement that a B-scan is brought back by."""
    drifting = dataclasses.replace(
        device.motion, drift_um=um, drift_even=even, drift_back=back
    )
    return dataclasses.replace(device, motion=drifting)


def with_seams(
    device: Preset, rate: float, um: tuple[float, float], again: float = 0.0
) -> Preset:
    """A preset whose eye makes steps of its own: before how many B-scans of a volume in the
    mean, the standard deviations of a step along x and along y, um, and the share of these
    B-scans after which the next has such a step as well."""
    broken = dataclasses.replace(device.motion, seam_rate=rate, seam_um=um, seam_again=again)
    return dataclasses.replace(device, motion=broken)


def with_tissue_between(
    device: Preset,
    end: tuple[str, float] = ("IPL_INL", -30.0),
    beginning: tuple[str, float] = ("ZEISS_IPL", -10.0),
    outer_zone_from: tuple[str, float] | None = None,
) -> Preset:
    """A preset whose two single slabs have no border in common: the superficial slab and
    the inner noise zone end at ``end``, and the deep slab and the outer noise zone begin at
    ``beginning``; or that zone begins at ``outer_zone_from``, so that the deep slab holds a
    part of it. In the flat retina of the tests the two places lie at 81 and at 130 um, with
    49 um of tissue between them that neither slab has. The slabs that begin at the inner
    surface and reach further down are left as they are."""
    slabs = {
        **device.slabs,
        "superficial": dataclasses.replace(device.slabs["superficial"], bottom=end),
        "deep": dataclasses.replace(device.slabs["deep"], top=beginning),
    }
    inner, outer = device.noise
    begins = beginning if outer_zone_from is None else outer_zone_from
    zones = (dataclasses.replace(inner, bottom=end), dataclasses.replace(outer, top=begins))
    return dataclasses.replace(device, slabs=slabs, noise=zones)


def walk_of_a_drift(
    seed: int, volume: int, lines: int, um: float, even: float = 0.0, back: float = 0.0
) -> np.ndarray:
    """How far a drift of the eye lays every B-scan of a volume from its place, um along x
    and along y, written out: a step along x and one along y for each, standard normal
    numbers of a generator of their own, that of the stream ``plan`` with the key (volume,
    3); under a Gaussian of the sigma ``even`` that ends four sigmas from its middle and
    goes on at the other end of the volume, and then of a root mean square of 1; the walk,
    B-scan by B-scan from the first; and its mean taken off."""
    sequence = np.random.SeedSequence([seed, 7001, volume, 3])
    steps = np.random.default_rng(sequence).standard_normal((lines, 2))
    if even > 0:
        reach = int(4 * even + 0.5)
        evened, total = np.zeros((lines, 2)), 0.0
        for away in range(-reach, reach + 1):
            weight = math.exp(-0.5 * (away / even) ** 2)
            evened += weight * np.roll(steps, away, axis=0)
            total += weight
        steps = evened / total / np.sqrt(((evened / total) ** 2).mean(axis=0))
    walk = np.zeros((lines, 2))
    for line in range(1, lines):
        walk[line] = walk[line - 1] - back * walk[line - 1] + um * steps[line]
    return walk - walk.mean(axis=0)


def walk_of_the_seams(
    seed: int,
    volume: int,
    lines: int,
    share: float,
    again: float,
    um: tuple[float, float],
    back: float = 0.0,
) -> np.ndarray:
    """How far the seams of a volume lay every B-scan from its place, um along x and along y,
    written out: of a generator of their own, that of the stream ``plan`` with the key
    (volume, 4), two uniform numbers for every B-scan and then two standard normal ones. A
    seam begins at a B-scan whose first number is below ``share``, and the B-scan after such a
    one has a seam as well where its own second number is below ``again``. There the walk
    takes a step of the normal numbers times ``um``, but at the first B-scan; from every
    B-scan to the next it loses the share ``back`` of itself; and its mean is taken off."""
    numbers = np.random.default_rng(np.random.SeedSequence([seed, 7001, volume, 4]))
    uniform, normal = numbers.random((lines, 2)), numbers.standard_normal((lines, 2))
    begins = [uniform[line, 0] < share for line in range(lines)]
    walk = np.zeros((lines, 2))
    for line in range(1, lines):
        walk[line] = walk[line - 1] - back * walk[line - 1]
        if begins[line] or (begins[line - 1] and uniform[line, 1] < again):
            walk[line] += normal[line] * um
    return walk - walk.mean(axis=0)


def forms_that_are_off() -> dict[str, Any]:
    """The thirty-six forms as the record of a shot and a data set name them, of a preset that
    has none of them on, those of the noise for its two zones and the drift and the seams by
    their three numbers."""
    return {
        "clusters": ((0.0, 0.0), (0.0, 0.0)),
        "rows": (0.0, 0.0),
        "thin_power": (0.0, 0.0),
        "strokes_px": ((0.0, 0.0), (0.0, 0.0)),
        "skew": (0.0, 0.0),
        "removal_loss": 0.0,
        "removal_grey": 0.0,
        "removal_near": (0.0, 0.0),
        "removal_noise": (0.0, 0.0),
        "noise_beside_flow": (0.0, 0.0),
        "speckle_below": 1.0,
        "speckle_even": (0.0, 0.0),
        "removal_background": (0.0, 0.0),
        "removal_haze": (0.0, 0.0),
        "foot_grey": (0.0, 0.0),
        "background_most": 0.0,
        "background_from": 0.0,
        "background_wide": (0.0, 0.0),
        "row_offset_over_um": 0.0,
        "gain_rule": "picture",
        "gaps": None,
        "uneven": None,
        "veil": None,
        "speckle_rule": "chain",
        "drift_um": 0.0,
        "drift_even": 0.0,
        "drift_back": 0.0,
        "seam_rate": 0.0,
        "seam_um": (0.0, 0.0),
        "seam_again": 0.0,
        "row_offset_rule": "amount",
        "shoulder": 0.0,
        "removal_power": 1.0,
        "removal_reach_um": 0.0,
        "removal_noise_near": (0.0, 0.0),
        "removal_even": (0.0, 0.0),
        "removal_wide": (0.0, 0.0),
        "smooth_across": 1.0,
        "speckle_across": 0.0,
        "sharpness": None,
    }


def a_scan_with_every_form(name: str = "plex_3mm") -> tuple[Scene, Shot]:
    """The little eye, with two venules that rise from its deep mesh, as a preset with every
    form on finds it, and one scan of it with static noise, tails, a shadow and more motion
    than the device has."""
    rising = [((x, y), (150.0, 55.0), VEIN) for x, y in ((0.2, 0.1), (-0.3, -0.2))]
    eye = with_risers(little_eye(), rising)
    made = build_scene(*eye, FLAT, with_every_form(preset(name, **PATTERN)))
    return made, acquire(made, 21, Acquisition(motion=3.0, floaters=1))


# ----------------------------------------------------------------------------
# the memory that a call asks for
# ----------------------------------------------------------------------------
def traced_peak(call: Callable[[], Any]) -> int:
    """The most memory that a call holds at one time beside what stood before it, in
    bytes, as ``tracemalloc`` counts it. numpy reports the memory of every array there
    when the array is made, whether or not a page of it is written to: the count is of
    what was asked for, the same on every machine for the same arrays, and not of what
    the system keeps resident."""
    already = tracemalloc.is_tracing()
    if not already:
        tracemalloc.start()
    try:
        tracemalloc.reset_peak()
        before, _ = tracemalloc.get_traced_memory()
        call()
        _, peak = tracemalloc.get_traced_memory()
    finally:
        if not already:
            tracemalloc.stop()
    return peak - before


# ----------------------------------------------------------------------------
# motion and reflectance of the tests' own
# ----------------------------------------------------------------------------
def plan_of(
    lines: int = 100,
    offset: dict[tuple[int, int], tuple[float, float]] | None = None,
    bright: dict[int, float] | None = None,
    gain: dict[int, float] | None = None,
    raised: dict[int, float] | None = None,
    blink: tuple[int, int] | None = None,
) -> Plan:
    """A plan of a test's own for one volume of so many B-scans. ``offset`` displaces
    the B-scans from a first to the one before a last by (dx, dy) um; ``bright``,
    ``gain`` and ``raised`` give single B-scans a bright line of a strength, a dark
    line of a gain and a raise; ``blink`` takes the B-scans from a first to the one
    before a last. Without any of them nothing happens in the volume.

    The plan lists none of what it plants: it has no events and no blinks. That serves
    the acquisition, which reads the arrays of a plan. The record of a shot then holds
    maps of lines and blinks that its lists do not name, and the labels refuse such a
    shot: a plan for them is made by :func:`planted`, from its lists."""
    arrays = {
        "offset_um": np.zeros((lines, 2)),
        "bright": np.zeros(lines),
        "gain": np.ones(lines),
        "rise": np.zeros(lines),
        "blink": np.zeros(lines, dtype=bool),
    }
    for (first, last), step in (offset or {}).items():
        arrays["offset_um"][first:last] += step
    for name, of_lines in (("bright", bright), ("gain", gain), ("rise", raised)):
        for line, value in (of_lines or {}).items():
            arrays[name][line] = value
    if blink is not None:
        arrays["blink"][blink[0] : blink[1]] = True
    return Plan(**arrays, events=())


def event(
    line: int, step_um: tuple[float, float] = (0.0, 0.0), hold: int = 1, **its_line: Any
) -> dict[str, Any]:
    """An event as the plan of the motion lists it: from the B-scan ``line`` on the eye
    is displaced by a step (um along x, along y) for ``hold`` B-scans. It has no line
    of its own unless ``kind`` ("bright" or "dark"), ``strength``, ``gain`` and
    ``width`` give it one."""
    return {
        "line": line,
        "kind": "none",
        "strength": 0.0,
        "gain": 1.0,
        "width": 0,
        "step_um": step_um,
        "hold": hold,
        **its_line,
    }


def planted(
    lines: int = 100,
    events: Sequence[dict[str, Any]] = (),
    blinks: Sequence[dict[str, int]] = (),
) -> Plan:
    """A plan of the tests' own for one volume of so many B-scans. Its arrays are what
    its events and its blinks say, laid as the plan that is drawn lays them: the steps
    of events that share a B-scan add, the gains of their dark lines multiply, and a
    bright line has the strength of the strongest. A blink is given by its first
    B-scan (``line``) and by the B-scans that it takes (``lines``). Without events and
    blinks nothing happens in the volume."""
    offset, bright, gain = np.zeros((lines, 2)), np.zeros(lines), np.ones(lines)
    for one in events:
        offset[one["line"] : one["line"] + one["hold"]] += one["step_um"]
        covered = slice(one["line"], one["line"] + one["width"])
        bright[covered] = np.maximum(bright[covered], one["strength"])
        gain[covered] *= one["gain"]
    blink = np.zeros(lines, dtype=bool)
    for band in blinks:
        blink[band["line"] : band["line"] + band["lines"]] = True
    return Plan(offset, bright, gain, np.zeros(lines), blink, tuple(events), tuple(blinks))


def strip(axis: int, line: int, step_um: tuple[float, float], hold: int) -> dict[str, Any]:
    """A strip of the merged picture as the plan of the motion lists it: so many rows
    (axis 0) or columns (axis 1) from a first one, displaced by a step in um."""
    return {"axis": axis, "line": line, "step_um": step_um, "hold": hold}


def scan_with(
    made: Scene,
    seed: int,
    scan: Acquisition,
    plans: Sequence[Plan] | None = None,
    strips: Sequence[dict[str, Any]] = (),
    slabs: Sequence[str] | None = None,
    reflectance: np.ndarray | None = None,
) -> Shot:
    """One scan of a scene with what a test plants in it: a plan for each volume in the
    place of the plan that is drawn, with strips in the place of those that are drawn,
    and a reflectance, its logarithm (base 10) at every A-scan, in the place of the
    one that is drawn. Everything else of the scan is that of its seed and its
    settings, and what is not given is drawn."""
    with pytest.MonkeyPatch.context() as patch:
        if plans is not None:
            assert len(plans) == made.preset.volumes
            patch.setattr(
                motion, "plan", lambda device, seed, volume, amount, blinks: plans[volume]
            )
            patch.setattr(motion, "strips_drawn", lambda device, seed, amount: tuple(strips))
        if reflectance is not None:
            nothing = np.zeros(reflectance.shape)
            parts = {"signal": nothing, "vignette": nothing, "tilt": nothing}
            patch.setattr(
                compose,
                "reflectance",
                lambda shape, acquisition, seed: (
                    reflectance.astype(np.float64),
                    {**parts, "floaters": reflectance.astype(np.float64)},
                ),
            )
        return acquire(made, seed, scan, slabs)


# ----------------------------------------------------------------------------
# a network with whole vessels: a tree that forks
# ----------------------------------------------------------------------------
# The five vessels of the tree between its forks and its ends, each from a place to a
# place (mm) with the lumen at its two ends (um): a trunk that comes in from beyond the
# left edge of the field, a branch that leaves the field at the top, the trunk between
# its two forks, and two branches that end in the field, of which the second tapers.
TREE_VESSELS: dict[str, tuple[tuple[float, float], tuple[float, float], float, float]] = {
    "trunk": ((-0.72, -0.05), (-0.20, 0.0), 36.0, 36.0),
    "leaving": ((-0.20, 0.0), (0.21, 0.76), 22.0, 22.0),
    "between": ((-0.20, 0.0), (0.15, -0.05), 28.0, 28.0),
    "ending": ((0.15, -0.05), (0.42, 0.18), 12.0, 12.0),
    "tapering": ((0.15, -0.05), (0.40, -0.32), 14.0, 6.0),
}
# Pieces of the tree to a row of the node table: the row changes every 40 um.
PIECES_PER_TREE_SEGMENT = 4


def forked_tree() -> Tables:
    """A tree that forks twice in a field of 1 mm, as a network of drawn vessels has
    it: the five vessels of ``TREE_VESSELS`` in pieces of 10 um, arteries 40 um deep,
    whose ``tree_segment`` changes every 40 um along a vessel, so that it names a
    stretch of four pieces and no vessel. Two vessels share the node of their fork.
    On three nodes in the course of a vessel hangs a capillary of a bed, twelve pieces
    of one strand each. No piece has a speed.

    The segments have one column more than a network has, ``between_forks``: the place
    of the vessel in ``TREE_VESSELS`` for a piece of the tree, and -1 for a capillary.
    """
    drawn_role, capillary_role = roles()
    places: list[tuple[float, float]] = []
    node_at: dict[tuple[float, float], int] = {}
    rows: list[dict[str, Any]] = []

    def node(place: tuple[float, float], shared: bool = False) -> int:
        if shared and place in node_at:
            return node_at[place]
        places.append(place)
        if shared:
            node_at[place] = len(places) - 1
        return len(places) - 1

    hangs_on = {}
    next_row = 1
    for number, (start, end, lumen_start, lumen_end) in enumerate(TREE_VESSELS.values()):
        length = math.hypot(end[0] - start[0], end[1] - start[1])
        count = round(length / PIECE)
        along = [
            (
                start[0] + (end[0] - start[0]) * step / count,
                start[1] + (end[1] - start[1]) * step / count,
            )
            for step in range(count + 1)
        ]
        nodes_of = [node(start, shared=True)]
        nodes_of += [node(place) for place in along[1:-1]]
        nodes_of.append(node(end, shared=True))
        hangs_on[number] = nodes_of[count // 2]
        first_row = next_row
        next_row += math.ceil(count / PIECES_PER_TREE_SEGMENT)
        for piece in range(count):
            lumen = lumen_start + (lumen_end - lumen_start) * (piece + 0.5) / count
            rows.append(
                {
                    "a": nodes_of[piece],
                    "b": nodes_of[piece + 1],
                    "radius": lumen / 2000.0,
                    "kind": ARTERY,
                    "role": drawn_role,
                    "strand": -1,
                    "tree_segment": first_row + piece // PIECES_PER_TREE_SEGMENT,
                    "between_forks": number,
                }
            )
    for strand, (vessel_number, degrees) in enumerate(((0, 100.0), (2, -80.0), (4, 40.0))):
        angle = math.radians(degrees)
        last = hangs_on[vessel_number]
        for step in range(1, 13):
            x, y = places[hangs_on[vessel_number]]
            here = node(
                (x + step * PIECE * math.cos(angle), y + step * PIECE * math.sin(angle))
            )
            rows.append(
                {
                    "a": last,
                    "b": here,
                    "radius": 0.00325,
                    "kind": CAPILLARY,
                    "role": capillary_role,
                    "strand": strand,
                    "tree_segment": -1,
                    "between_forks": -1,
                }
            )
            last = here
    nodes = pd.DataFrame(places, columns=["x", "y"])
    nodes["depth"] = 0.040
    segments = pd.DataFrame(rows)
    segments["bed"] = np.int8(interchange.SUPERFICIAL)
    segments["speed"] = np.nan
    for column in ("kind", "role"):
        segments[column] = segments[column].astype(np.int8)
    meta = {
        "format_version": 1,
        "seed": 3,
        "field": {"centre": [0.0, 0.0], "side": 1.0, "margin": 0.4},
        "anat": {"disc": [4.6, 0.4], "disc_radius": 0.9, "fovea": [0.1, -0.2]},
        "traits": {},
        "roles": list(interchange.ROLES),
        "avascular_zone": {"outline_mm": None},
    }
    return nodes, segments, meta


# ----------------------------------------------------------------------------
# a network of the tests as a network of the exchange format
# ----------------------------------------------------------------------------
# The landmarks that a network of the tests is given where it names none, mm, and the
# caliber traits of an eye of average caliber, which the format asks of every network.
STAND_IN_DISC = {"disc": [4.6, 0.4], "disc_radius": 0.9}
STAND_IN_EYE = {trait: 1.0 for trait in interchange.CALIBER_TRAITS}
# What the description of a network of the tests says of its flow. Nothing solves the
# flow of a stand-in. Where no piece has a speed the description says so. Where a test
# gave the pieces their speeds, it did so to ask what is done with a network that says
# that its flow is solved: the description then says that, and has the keys that the
# format gives a solved flow, with nothing in them but the layer without cells, which
# is the one that the instrument takes where a description names none.
STAND_IN_WITHOUT_FLOW = (
    "A network of the tests of the instrument: no flow was solved, and no piece has a "
    "speed."
)
STAND_IN_WITH_FLOW = (
    "A network of the tests of the instrument, which stands in for one with a solved "
    "flow: a test gave its pieces their speeds, and nothing was solved."
)
STAND_IN_SOLVE: dict[str, Any] = {
    **{key: None for key in interchange.SOLVED_FLOW_KEYS},
    "cell_free_layer_um": CELL_FREE_LAYER_UM,
    "roots": [],
    "unsolved": {key: 0 for key in interchange.UNSOLVED_KEYS},
}
Network = tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], dict[str, np.ndarray]]


def flat_layer_grid(field: dict[str, Any]) -> dict[str, np.ndarray]:
    """The layer grid of a flat retina over the field and the margin of a network, as
    the layer file of the exchange format holds it: the surfaces of ``FLAT_DEPTHS_UM``
    in mm on a grid of 20 um, one value for every y, then for every x."""
    half = field["side"] / 2 + field["margin"]
    steps = math.ceil(round(2 * half / interchange.GRID_STEP, 6))
    grid: dict[str, np.ndarray] = {
        axis: centre - half + interchange.GRID_STEP * np.arange(steps + 1)
        for axis, centre in zip("xy", field["centre"])
    }
    shape = (len(grid["y"]), len(grid["x"]))
    for name, array in zip(FLAT_DEPTHS_UM, interchange.SURFACES):
        grid[array] = np.full(shape, FLAT_DEPTHS_UM[name] / 1000.0, dtype=np.float32)
    return grid


def outline_by_direction(
    outline: Sequence[Sequence[float]] | None, fovea: Sequence[float]
) -> list[list[float]]:
    """An outline about the fovea as the exchange format lists one by direction: pairs
    of a direction, every two degrees from 0 to 358, and the radius of the outline
    there in mm, read between its points. Without an outline every radius is 0."""
    directions = np.arange(0.0, 360.0, interchange.OUTLINE_STEP_DEGREES)
    radius = np.zeros(len(directions))
    if outline is not None:
        points = np.asarray(outline, dtype=float) - np.asarray(fovea, dtype=float)
        angle = np.rad2deg(np.arctan2(points[:, 1], points[:, 0])) % 360.0
        order = np.argsort(angle)
        radius = np.interp(directions, angle[order], np.hypot(*points[order].T), period=360.0)
    return [[int(degrees), float(mm)] for degrees, mm in zip(directions, radius)]


def as_format(tables: Tables, layer_grid: dict[str, np.ndarray] | None = None) -> Network:
    """A network of these helpers as a network of the exchange format: nodes, segments,
    description and layer grid, which ``interchange.validate`` passes and
    ``interchange.save`` writes.

    The pieces, their places, lumens, kinds, beds, roles and speeds are those of
    ``tables``. What the format asks beyond them is added: the nodes that a piece uses,
    in the order of the format, with no pressure and no row of a node table; every
    piece of a bed running from its lower node to its higher one, and the pieces in
    the order of their nodes; the flow that the speed of a piece gives; for a piece of a
    bed without a strand a strand of its own, and for a drawn piece without a row of
    the node table a row of its own; and the keys of the description that a network of
    the tests does not have, with the landmarks ``STAND_IN_DISC`` where it names no
    disc and the caliber traits ``STAND_IN_EYE`` where it names no eye. Of its flow the
    description says that none is solved, with a note, where no piece has a speed.
    Where a test gave the pieces their speeds, the network stands in for one with a
    solved flow: its description says that the flow is solved, in a note that says
    who gave the speeds, and has the keys that the format gives a solved flow
    (``STAND_IN_SOLVE``). Without a ``layer_grid`` the surfaces are those of the flat
    retina (:func:`flat_layer_grid`).
    """
    nodes, segments, meta = tables
    ends = segments[["a", "b"]].to_numpy(dtype=np.int64)
    used = np.unique(ends)
    place = nodes[["x", "y", "depth"]].to_numpy(dtype=np.float64)[used]
    rounded = np.rint(interchange.NM_PER_MM * place)
    order = np.lexsort((rounded[:, 2], rounded[:, 1], rounded[:, 0]))
    number = np.full(len(nodes), -1, dtype=np.int64)
    number[used[order]] = np.arange(len(used))
    made_nodes = pd.DataFrame(place[order], columns=["x", "y", "depth"])
    made_nodes["pressure"] = np.nan
    made_nodes["tree_node"] = np.int64(-1)
    made_nodes.index = pd.RangeIndex(len(made_nodes), name=interchange.NODE_INDEX)

    role = segments["role"].to_numpy(dtype=np.int8)
    drawn = np.isin(role, interchange.TREE_ROLES)
    a, b = number[ends[:, 0]], number[ends[:, 1]]
    a, b = np.where(drawn, a, np.minimum(a, b)), np.where(drawn, b, np.maximum(a, b))
    radius = segments["radius"].to_numpy(dtype=np.float64)
    speed = segments["speed"].to_numpy(dtype=np.float64)

    def names(column: str, named: np.ndarray) -> np.ndarray:
        """A column of names: those that the pieces have where they are to have one,
        a name of its own for a piece without one, and -1 for every other piece."""
        given = segments[column].to_numpy(dtype=np.int64)
        missing = named & (given < 0)
        own = max(int(given.max()), -1) + 1 + np.arange(int(missing.sum()))
        given = np.where(named, given, -1)
        given[missing] = own
        return given

    made = pd.DataFrame(
        {
            "a": a,
            "b": b,
            "radius": radius,
            "kind": segments["kind"].to_numpy(dtype=np.int8),
            "bed": segments["bed"].to_numpy(dtype=np.int8),
            "role": role,
            "flow": speed * np.pi * radius**2,
            "speed": speed,
            "strand": names("strand", ~drawn),
            "pathway": np.where(np.isin(role, interchange.PATHWAY_ROLES), 0, -1).astype(
                np.int64
            ),
            "tree_segment": names("tree_segment", drawn),
        }
    )
    made = made.sort_values(["a", "b"], kind="stable").reset_index(drop=True)

    field = {"built_beyond": 0.0, "to_fine_edge": 0.0, **meta["field"]}
    field["centre"] = [float(value) for value in field["centre"]]
    anat = {**STAND_IN_DISC, "eye": dict(STAND_IN_EYE), **meta["anat"]}
    solved = bool(np.isfinite(speed).any())
    if solved:
        flow = {**STAND_IN_SOLVE, "note": STAND_IN_WITH_FLOW}
    else:
        flow = {"note": STAND_IN_WITHOUT_FLOW}
    outline = meta["avascular_zone"]["outline_mm"]
    by_direction = outline_by_direction(outline, anat["fovea"])
    described = {
        "format_version": interchange.FORMAT_VERSION,
        "seed": meta["seed"],
        "field": field,
        "anat": anat,
        "traits": dict(meta.get("traits", {})),
        "roles": list(interchange.ROLES),
        "avascular_zone": {
            "outline_mm": outline,
            "ring_outline_deg_mm": by_direction,
            "smooth_outline_deg_mm": by_direction,
            "moved_by_vessels": {},
        },
        "pathways": [],
        "collecting_venules": [],
        "crossings": [],
        "removed": {},
        "flow": {**flow, **meta.get("flow", {}), "solved": solved},
        "parameters": {"stand_in": "a network of the tests of the instrument"},
        "provenance": {},
    }
    grid = flat_layer_grid(field) if layer_grid is None else layer_grid
    interchange.validate(made_nodes, made, described, grid)
    return made_nodes, made, described, grid


# ----------------------------------------------------------------------------
# a network for the truth in depth
# ----------------------------------------------------------------------------
# The drawn vessels of the eye in depth, each through a point (mm) at an angle, with its
# lumen (um), its depth at the point (um) and how fast it sinks along its course (um per
# mm): two arteries and a vein that crosses both, and a thin artery and a thin vein
# whose lumens lie through each other where they cross.
DEPTH_VESSELS: dict[str, tuple[tuple[float, float], float, float, float, float, int]] = {
    "artery_above": ((0.0, 0.25), 8.0, 44.0, 20.0, 10.0, ARTERY),
    "vein": ((-0.15, 0.0), 97.0, 52.0, 85.0, 15.0, VEIN),
    "artery_below": ((0.0, -0.22), -6.0, 30.0, 140.0, -10.0, ARTERY),
    "thin_artery": ((0.28, 0.0), 80.0, 20.0, 60.0, 12.0, ARTERY),
    "thin_vein": ((0.3, -0.05), -15.0, 24.0, 70.0, -8.0, VEIN),
}
# The crossings that the description of the eye in depth lists, each as the two vessels
# that cross, how far from their crossing point the place is listed (um along x), and
# the order that is planned: three as they cross, the third a second time within the
# reach of a crossing and a third time beyond it, where no two pieces are found.
DEPTH_CROSSINGS: tuple[tuple[str, str, float, bool], ...] = (
    ("artery_above", "vein", 0.0, True),
    ("artery_below", "vein", 0.0, True),
    ("thin_artery", "thin_vein", 0.0, True),
    ("thin_artery", "thin_vein", 1.5, True),
    ("thin_artery", "thin_vein", 3.0, False),
)
# The capillaries of the four beds: the bed, the depth of its lines at their feet (um),
# their lumen (um), their distance (mm), the angle of the first of its two families
# (degrees) and how fast its lines sink, one way and the other in turn (um per mm).
DEPTH_BEDS: tuple[tuple[int, float, float, float, float, float], ...] = (
    (0, 14.0, 6.0, 0.17, 15.0, 8.0),
    (1, 50.0, 6.5, 0.11, 30.0, 22.0),
    (2, 98.0, 6.0, 0.15, 45.0, 26.0),
    (3, 150.0, 6.0, 0.13, 20.0, 18.0),
)
# Steep capillaries between the beds: lines that sink this fast (um per mm), of which
# the stretch between these two depths (um) is kept.
STEEP_SINK = 520.0
STEEP_BETWEEN = (50.0, 150.0)
# The coordinates of the nodes of the eye in depth are whole numbers of this many steps
# to a mm.
DEPTH_STEPS_PER_MM = float(2**20)


def sloped_layer_grid(field: dict[str, Any]) -> dict[str, np.ndarray]:
    """A layer grid with the eleven surfaces of the exchange format over field and
    margin of a network: the layers of the flat retina, which sink towards positive x
    by 10 um per mm and towards positive y by 5, and are warped by 6 um per mm^2 of
    x y, under an inner surface that stays at depth 0."""
    grid = flat_layer_grid(field)
    x, y = np.meshgrid(grid["x"], grid["y"])
    sunk_um = 10.0 * x + 5.0 * y + 6.0 * x * y
    for name, array in zip(FLAT_DEPTHS_UM, interchange.SURFACES):
        if name != "ILM":
            grid[array] = ((FLAT_DEPTHS_UM[name] + sunk_um) / 1000.0).astype(np.float32)
    return grid


def crossing_of(first: str, second: str) -> tuple[float, float, float, float]:
    """Where two of the drawn vessels of the eye in depth cross in the plane: x and y
    (mm), and the depth of the axis of each there (um)."""
    lines = []
    for name in (first, second):
        point, degrees, _, depth_um, sinks, _ = DEPTH_VESSELS[name]
        angle = math.radians(degrees)
        lines.append((point, (math.cos(angle), math.sin(angle)), depth_um, sinks))
    (p, d, _, _), (q, e, _, _) = lines
    turn = d[0] * e[1] - d[1] * e[0]
    along = [
        ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / turn,
        ((q[0] - p[0]) * d[1] - (q[1] - p[1]) * d[0]) / turn,
    ]
    depths = [depth_um + sinks * s for (_, _, depth_um, sinks), s in zip(lines, along)]
    return p[0] + along[0] * d[0], p[1] + along[0] * d[1], depths[0], depths[1]


def eye_in_depth() -> Network:
    """A network of the exchange format for the truth in depth, in a field of 1 mm
    with a margin of 0.4 mm: the drawn vessels of ``DEPTH_VESSELS``, a mesh of
    capillaries for each of the four beds (``DEPTH_BEDS``), none of them level, and
    six steep capillaries between the beds. Its layer grid has the eleven surfaces,
    sloped and warped (:func:`sloped_layer_grid`); the widest artery rises above the
    inner surface. Its description lists the crossings of ``DEPTH_CROSSINGS`` and one
    more in the margin, which no field of 1 mm about the centre holds. About 20,000
    pieces, none with a speed.

    Every coordinate of a node is a whole number of steps of 2^-20 mm, about a
    nanometre: a cosine may differ in its last digit between numerical libraries, and
    the eye is to be the same numbers wherever it is made."""
    vessels = [
        vessel(point, degrees, lumen, depth, kind=kind, sinks_um_per_mm=sinks)
        for point, degrees, lumen, depth, sinks, kind in DEPTH_VESSELS.values()
    ]
    for bed, depth, lumen, spacing, first_degrees, sinks in DEPTH_BEDS:
        for degrees in (first_degrees, first_degrees + 90.0):
            angle = math.radians(degrees)
            for m in range(-math.ceil(1.3 / spacing), math.ceil(1.3 / spacing)):
                offset = (m + 0.5) * spacing
                foot = (-offset * math.sin(angle), offset * math.cos(angle))
                way = sinks if m % 2 else -sinks
                vessels.append(
                    vessel(foot, degrees, lumen, depth, bed=bed, sinks_um_per_mm=way)
                )
    first_steep = len(vessels)
    for number in range(6):
        foot = (-0.36 + 0.15 * number, 0.31 - 0.12 * number)
        vessels.append(
            vessel(
                foot,
                25.0 + 61.0 * number,
                6.0,
                sum(STEEP_BETWEEN) / 2.0,
                bed=interchange.CONNECTING,
                sinks_um_per_mm=STEEP_SINK,
            )
        )
    nodes, segments, meta = network(vessels)
    for column in ("x", "y", "depth"):
        nodes[column] = np.rint(nodes[column].to_numpy() * DEPTH_STEPS_PER_MM) / (
            DEPTH_STEPS_PER_MM
        )
    # a capillary has the role that the format gives a capillary in its bed
    capillaries_by_their_beds(segments)
    # of a steep line the stretch between two depths is a vessel, and it runs between beds
    between_beds = [
        tuple(kinds) == (CAPILLARY,) and tuple(beds) == (interchange.CONNECTING,)
        for kinds, beds in zip(interchange.ROLE_KINDS, interchange.ROLE_BEDS)
    ].index(True)
    steep = segments["strand"].to_numpy() >= first_steep
    depth_um = 1000.0 * nodes["depth"].to_numpy()
    middle = (depth_um[segments["a"].to_numpy()] + depth_um[segments["b"].to_numpy()]) / 2.0
    kept = ~steep | ((middle >= STEEP_BETWEEN[0]) & (middle <= STEEP_BETWEEN[1]))
    segments.loc[steep, "role"] = np.int8(between_beds)
    segments = segments[kept].reset_index(drop=True)

    made_nodes, made, described, _ = as_format((nodes, segments, meta))
    listed = []
    for first, second, beside_um, planned in DEPTH_CROSSINGS:
        x, y, _, _ = crossing_of(first, second)
        listed.append({"x": x + beside_um / 1000.0, "y": y, "artery_on_top": planned})
    listed.append({"x": 0.62, "y": 0.6, "artery_on_top": True})
    described["crossings"] = listed
    grid = sloped_layer_grid(described["field"])
    interchange.validate(made_nodes, made, described, grid)
    return made_nodes, made, described, grid
