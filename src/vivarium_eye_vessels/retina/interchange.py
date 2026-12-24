"""Exchange format, version 1, of the three-dimensional vessels of one field of one eye.

A network is the arterioles and venules that are drawn of the node table in a field,
each at its depth, and the capillaries between them, all cut into straight pieces. It is
four files whose names begin alike::

    PREFIX_nodes.parquet     the points at which pieces end
    PREFIX_segments.parquet  the pieces, one row each
    PREFIX_layers.npz        the surfaces between the layers of the retina, on a grid
    PREFIX.json              the description: field, eye, and what the maker reports

:func:`save` writes them and :func:`load` reads them. Both refuse what :func:`validate`
refuses: a network that breaks a rule given below, with a message that names the rule
and the first row that breaks it. What is saved comes back bit for bit, and the same
network gives the same bytes.

Lengths are mm. A place is given in the frame of the growth engine: the fovea is the
origin, the optic disc lies at positive x and +y is superior. A depth is counted
downward from the inner limiting membrane (ILM) of the layer model at the same (x, y).
"Rounded to 1 nm" is ``numpy.rint(1e6 * value)``. The node table is the table of drawn
arterioles and venules of :mod:`~vivarium_eye_vessels.retina.geometry`.

**Nodes.** The number of a row, from 0, is the id of its node; the table has it as its
index ``node``, and the file has no column for it. Nodes stand in the order of (x, y,
depth) rounded to 1 nm, and every node is an end of a piece. A row of the node table is
one node of the network. The node stands at the place that the row has in the node table,
unless the network was built with side trees: the drawn vessels of such a network wind
beside the segments of the node table and have corners where branches leave them, and
``tree_node`` names the row whose node stands there, not a node of the table at that place. ::

    x, y       float64  mm
    depth      float64  mm, of the centre of the lumen; negative where a wide vessel in
                        a thin retina rises above the ILM of the layer model
    pressure   float64  mmHg; NaN where it is not solved
    tree_node  int64    the row of the node table whose node this is; -1 for any other,
                        a node of a stem inside a segment among them

**Segments.** One row per straight piece, in the order of (a, b). A piece is in the
files when its middle, rounded to 1 nm, lies in the closed square of field and margin,
so the network of a small field holds exactly the pieces of a larger field whose
middles lie in it. A piece of the node table runs from the side of the parent (a) to
the side of the row whose segment it lies on (b); every other piece has a < b. No piece
is without length and no two nodes are joined twice. ::

    a, b          int64    ids of the two nodes
    radius        float64  mm, of the lumen
    kind          int8     1 artery, 2 vein, 3 capillary
    bed           int8     the capillary bed in whose plane the vessel lies: 0 of the
                           nerve fibre layer, 1 superficial, 2 intermediate, 3 deep;
                           4 for a vessel that runs between beds, or between the end
                           of a drawn vessel and a bed below it
    role          int8     what the vessel is: its number in ``ROLES``
    flow          float64  mm^3/s, positive from a to b; NaN where it is not solved
    speed         float64  mm/s, the mean over the lumen: abs(flow) / (pi radius^2);
                           NaN where the flow is
    strand        int64    the vessel between two junctions that the piece belongs to,
                           by a number that is the same in every field of the eye and
                           not negative; -1 for a piece of the node table
    pathway       int64    the name of the pathway that the piece belongs to, not
                           negative; -1 where it belongs to none, which a piece of
                           the roles 1 to 6 may and every other piece does
    tree_segment  int64    for a piece of the node table the row whose segment (from
                           the node of the parent of the row to that of the row) it lies
                           on; -1 otherwise

**Roles.** ``ROLES`` names twelve, and ``ROLE_KINDS`` and ``ROLE_BEDS`` list, role by
role, the kinds and the bed labels that a piece of it can have: kind and bed follow from
the role, never from the lumen. ::

     0  kept segment of the node table             artery or vein, as its row  bed 1
     1  stem                                       artery or vein, as its row  bed 1
     2  arteriole of a bed                         artery                      bed 0 to 3
     3  venule of a bed                            vein                        bed 0 to 3
     4  arteriole between beds                     artery                      bed 4
     5  venule between beds                        vein                        bed 4
     6  collecting venule of the deep bed          vein                        bed 3
     7  capillary of a bed                         capillary                   bed 1 to 3
     8  terminal ring                              capillary                   bed 1
     9  innermost capillary of a deeper bed        capillary                   bed 2 or 3
    10  radial capillary of the nerve fibre layer  capillary                   bed 0
    11  capillary between beds                     capillary                   bed 4

The pieces of the roles 0 and 1 (``TREE_ROLES``) are the drawn vessels: what a network
draws of the node table, counted with the superficial bed. A kept segment is a segment
of the node table as it is. A stem is drawn where a network does not keep a part of a
tree: a vessel along the course of the node table, never wider than the segment that it
lies on, which ends at a tip of its own. That tip can lie inside a segment, so a node
of a stem need not be a row of the node table. The pieces on the segment of one row
have one role, one kind and one pathway. A network that is built with side trees draws
its vessels otherwise: a kept segment has a place and a lumen of its own, which can change
from piece to piece, and a stem is not wider than the vessel on which it hangs.

An arteriole or a venule of a bed (roles 2 and 3) carries the label of its bed: the
first steps of a vessel that a pathway sends into the bed, a grown vessel of the bed
that is wide enough to be one, or a short tie, of the bare end of a drawn vessel to a bed
or of a radial capillary to a drawn vessel. In a field that is built with side trees it is
also a piece of a side tree of a drawn vessel, which carries the label of the superficial
bed and belongs to no pathway, or a piece of a crown, the small tree about the foot of a
collecting venule, which carries that of the deep bed and belongs to the pathway of that
venule. It lies in the plane of its bed, but for a tie and for a piece of a side tree near
the drawn vessel that it leaves: over the first 0.06 mm of its tree such a piece passes from
the depth of that vessel to the sheet of the bed. A collecting venule of the deep bed (role
6) is the part of it that runs in the plane of that bed, which a network with side trees
does not have; the part that goes up from its foot is a venule between beds in every
network. A vessel between beds (roles 4, 5 and 11) carries the label 4: it runs from one bed
to another, or between the end of a drawn vessel and a bed below it.
"Capillary" is a piece of the roles 7 to 11, whatever its lumen; the terminal ring
(``RING_ROLE``) is the innermost of the superficial bed, and role 9 that of the
intermediate and of the deep bed.

Only the pieces of the roles 1 to 6 (``PATHWAY_ROLES``) can belong to a pathway: a stem
to the one on whose twig it lies, an arteriole or a venule to the one that it was made
for; the others of these roles have -1. The speed is that of the blood; red cells run
faster, in a column inside a layer without cells, and the description says by which
rule (``flow``).

A table that is not in mm is refused: no depth lies outside ``DEPTH_RANGE`` (-0.3 to
1.5 mm) and no lumen has a radius above ``WIDEST_RADIUS`` (0.2 mm).

**Layers.** ``x`` and ``y`` (float64) are the coordinates of a grid with a step of
20 um that covers field and margin. The eleven arrays of ``SURFACES`` (float32) hold
the depth of a surface at every grid point, ``array[j, i]`` at ``(x[i], y[j])``, in
their order from the inside: ``z_ilm``, the inner surface, which is 0 nearly everywhere
and negative where a drawn vessel rises above the layer model; the borders of the inner
layers ``z_nfl_gcl``, ``z_gcl_ipl``, ``z_ipl_inl``, ``z_inl_opl`` and ``z_opl_onl``;
``z_hfl_onl`` between Henle's fibres and the outer nuclear layer; the external limiting
membrane ``z_elm``; the ellipsoid zone ``z_ez``; ``z_rpe``, the surface that a device
fits to the pigment epithelium; and Bruch's membrane ``z_bm``. No surface lies above
the one before it: the inner surface is nowhere below the inner limiting membrane of
the layer model, 0, and no border of a layer above it. An instrument cuts its slabs
between these surfaces; ``bed`` is a label, not a slab.

**Description.** A dict of what a JSON file holds: dicts with text for keys, lists,
text, numbers, True, False and None; no number is NaN or infinite. It has the keys of
``DESCRIPTION_KEYS`` and may have others, such as ``drawn``, under which the maker of a
network says by which rule its drawn vessels were taken from the node table:

``format_version``
    1.
``seed``
    The seed of the eye, a whole number from 0 up.
``field``
    ``centre`` (x, y), ``side``, ``margin``, ``built_beyond`` (how far beyond the margin
    the network was built before it was cut) and ``to_fine_edge`` (from the saved square
    to the edge of the finely meshed part of the retina), all mm. The files hold field
    and margin. Whether the field lies on the retina of the eye is not checked here:
    the format knows no eye, and whoever makes a network has to see to it.
``anat``, ``traits``
    The landmarks of the eye as the node table carries them (``disc``, ``disc_radius``,
    ``fovea`` and more, with the traits of the individual eye under ``eye``), and the
    traits of its layers and capillaries. A network says whose eye it is: ``eye`` holds
    the two traits of ``CALIBER_TRAITS`` as numbers above 0, ``caliber``, the factor on
    every lumen of the eye, and ``vein_to_artery``, the further factor on those of its
    veins. What a drawn vessel is to whoever labels the vessels of an image follows
    from its lumen in an eye of average caliber, which is its lumen over these.
``roles``
    The names of ``ROLES``.
``avascular_zone``
    ``outline_mm``: a closed polygon, the label of the zone, or None for a network that
    was built without touching the terminal ring; a network that holds a piece of the ring
    has the polygon. It runs through the nodes of the ring. The ring of a network with side
    trees has gaps; there the polygon is the innermost closed way about the fovea of all
    vessels as they lie in the plane, with a corner where the way turns from one vessel to
    another that crosses it.
    ``ring_outline_deg_mm`` and ``smooth_outline_deg_mm``: the outline on which
    the ring was laid and the smooth contour of the zone, as 180 pairs of a direction
    (0, 2, ... 358 degrees) and a radius. ``moved_by_vessels``: how much of the outline
    the drawn vessels moved, and how far; None where nothing moves it.
``pathways``, ``collecting_venules``, ``crossings``
    Lists of dicts with the keys that ``DESCRIPTION_KEYS`` gives for each. ``x`` and ``y`` of
    a pathway are the place of the end of its drawn vessel, and those of a crossing the place
    at which the two drawn vessels of the network cross.
``flow``
    ``solved``, True or False, and ``note``, in which the maker says how the flow was
    solved or that it was not. Where ``solved`` is True the entry also has the keys of
    ``SOLVED_FLOW_KEYS``: ``blood_flow_mm3_s``, ``haematocrit``,
    ``artery_pressure_mmhg``, ``vein_pressure_mmhg`` and ``cell_free_layer_um``, with
    which it was solved; ``roots``, a list of dicts with the keys of ``ROOT_KEYS``
    (``node``, ``vessel``, ``x``, ``y``, ``inflow_mm3_s``, which is None on a vein,
    ``tree_mmhg`` and ``solved_mmhg``); ``roots_below``, ``veins_giving`` and
    ``largest_imbalance``; and ``unsolved`` with the keys of ``UNSOLVED_KEYS``
    (``parts``, ``pieces``, ``length_mm``).
``removed``, ``parameters``, ``provenance``
    What the maker took out, the parameters, and how to make the network again.

**Files.** A table is written as a parquet file of its columns and nothing else. It has
no index and no column of row numbers: the id of a node is the number of its row, and
only :func:`load` gives the table its index ``node``. A number that is not solved is a
NaN in it, not a missing value. The layers are an ``.npz`` archive, as ``numpy.load``
reads it, and the description is a JSON file. What is read is what pandas reads from
the two tables, so files that pandas wrote, with its own record of an index, are
networks as well if their tables are. Nothing that a file holds is run: a layer file
with anything but arrays of numbers in it is refused.

**What may still change.** The package builds networks of this format
(:mod:`~vivarium_eye_vessels.retina.capillaries`), and a simulation saves those of the
fields that its model specification lists (``capillary_fields`` of the observer in
:mod:`vivarium_eye_vessels.components.vasculature`). The shipped specification lists
none, and no release of the package has written a network. The roles, the labels that
follow from them and the keys of the description are those of the capillary beds as they
are grown and of the vessels that tie them to the drawn ones. Until a release of the
package writes networks, they may change without a new version number; from then on a
change is a new version.
"""

from __future__ import annotations

import json
import math
import os
import zipfile
import zlib
from collections.abc import Callable
from pathlib import Path
from typing import Any, TypeVar

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from vivarium_eye_vessels.retina import ARTERY, VEIN

FORMAT_VERSION = 1

CAPILLARY = 3
KIND_NAMES: dict[int, str] = {ARTERY: "artery", VEIN: "vein", CAPILLARY: "capillary"}
NFL_BED, SUPERFICIAL, INTERMEDIATE, DEEP, CONNECTING = 0, 1, 2, 3, 4
BEDS = (NFL_BED, SUPERFICIAL, INTERMEDIATE, DEEP)

# Every role with the kinds and the beds that a piece of it can have. A drawn piece is an
# artery or a vein as its row of the node table is; an arteriole, a venule or a capillary
# of a bed has the label of the bed in whose plane it lies, and the terminal ring is of
# the superficial bed.
_ROLE_TABLE: tuple[tuple[str, tuple[int, ...], tuple[int, ...]], ...] = (
    ("kept segment of the node table", (ARTERY, VEIN), (SUPERFICIAL,)),
    ("stem", (ARTERY, VEIN), (SUPERFICIAL,)),
    ("arteriole of a bed", (ARTERY,), BEDS),
    ("venule of a bed", (VEIN,), BEDS),
    ("arteriole between beds", (ARTERY,), (CONNECTING,)),
    ("venule between beds", (VEIN,), (CONNECTING,)),
    ("collecting venule of the deep bed", (VEIN,), (DEEP,)),
    ("capillary of a bed", (CAPILLARY,), (SUPERFICIAL, INTERMEDIATE, DEEP)),
    ("terminal ring", (CAPILLARY,), (SUPERFICIAL,)),
    ("innermost capillary of a deeper bed", (CAPILLARY,), (INTERMEDIATE, DEEP)),
    ("radial capillary of the nerve fibre layer", (CAPILLARY,), (NFL_BED,)),
    ("capillary between beds", (CAPILLARY,), (CONNECTING,)),
)
ROLES: tuple[str, ...] = tuple(name for name, _, _ in _ROLE_TABLE)
ROLE_KINDS: tuple[tuple[int, ...], ...] = tuple(kinds for _, kinds, _ in _ROLE_TABLE)
ROLE_BEDS: tuple[tuple[int, ...], ...] = tuple(beds for _, _, beds in _ROLE_TABLE)
# The roles of the drawn pieces (kept segments and stems), of the pieces that can belong
# to a pathway, and of the terminal ring.
TREE_ROLES = (0, 1)
PATHWAY_ROLES = (1, 2, 3, 4, 5, 6)
RING_ROLE = ROLES.index("terminal ring")

NODE_INDEX = "node"
NODE_COLUMNS: dict[str, np.dtype] = {
    "x": np.dtype(np.float64),
    "y": np.dtype(np.float64),
    "depth": np.dtype(np.float64),
    "pressure": np.dtype(np.float64),
    "tree_node": np.dtype(np.int64),
}
SEGMENT_COLUMNS: dict[str, np.dtype] = {
    "a": np.dtype(np.int64),
    "b": np.dtype(np.int64),
    "radius": np.dtype(np.float64),
    "kind": np.dtype(np.int8),
    "bed": np.dtype(np.int8),
    "role": np.dtype(np.int8),
    "flow": np.dtype(np.float64),
    "speed": np.dtype(np.float64),
    "strand": np.dtype(np.int64),
    "pathway": np.dtype(np.int64),
    "tree_segment": np.dtype(np.int64),
}

# The surfaces of the layer file from the inside, and the step of its grid in mm.
SURFACES: tuple[str, ...] = (
    "z_ilm",
    "z_nfl_gcl",
    "z_gcl_ipl",
    "z_ipl_inl",
    "z_inl_opl",
    "z_opl_onl",
    "z_hfl_onl",
    "z_elm",
    "z_ez",
    "z_rpe",
    "z_bm",
)
GRID_STEP = 0.02
GRID_ARRAYS: tuple[str, ...] = ("x", "y", *SURFACES)

# The keys that every description has. Of an entry that is a dict, the keys that it has;
# of one that is a list of dicts, the keys of each of them.
DESCRIPTION_KEYS: dict[str, tuple[str, ...]] = {
    "format_version": (),
    "seed": (),
    "field": ("centre", "side", "margin", "built_beyond", "to_fine_edge"),
    "anat": ("disc", "disc_radius", "fovea", "eye"),
    "traits": (),
    "roles": (),
    "avascular_zone": (
        "outline_mm",
        "ring_outline_deg_mm",
        "smooth_outline_deg_mm",
        "moved_by_vessels",
    ),
    "pathways": ("key", "vessel", "kind", "widened", "x", "y", "flow_mm3_s"),
    "collecting_venules": ("x", "y", "pathway"),
    "crossings": ("x", "y", "artery_on_top"),
    "removed": (),
    "flow": ("solved", "note"),
    "parameters": (),
    "provenance": (),
}
# What the entry ``flow`` of a description has beside ``solved`` and ``note`` where the
# flow was solved, in the order in which a maker writes them; the keys of each of its
# ``roots``; and those of ``unsolved``.
SOLVED_FLOW_KEYS: tuple[str, ...] = (
    "blood_flow_mm3_s",
    "haematocrit",
    "artery_pressure_mmhg",
    "vein_pressure_mmhg",
    "cell_free_layer_um",
    "roots",
    "roots_below",
    "veins_giving",
    "largest_imbalance",
    "unsolved",
)
ROOT_KEYS: tuple[str, ...] = (
    "node",
    "vessel",
    "x",
    "y",
    "inflow_mm3_s",
    "tree_mmhg",
    "solved_mmhg",
)
UNSOLVED_KEYS: tuple[str, ...] = ("parts", "pieces", "length_mm")
_DICTS = ("field", "anat", "traits", "avascular_zone", "flow", "parameters", "provenance")
_LISTS_OF_DICTS = ("pathways", "collecting_venules", "crossings")
# The traits that the eye of every description has, under ``eye`` of its anatomy, as
# numbers above 0: the factor on every lumen of the eye, and the further factor on those
# of its veins.
CALIBER_TRAITS: tuple[str, ...] = ("caliber", "vein_to_artery")
# Degrees between the directions in which the two outlines of the zone are given.
OUTLINE_STEP_DEGREES = 2

# No vessel of a retina has a wider lumen, and none lies outside these depths: a table
# beyond them is not in mm.
WIDEST_RADIUS = 0.2
DEPTH_RANGE = (-0.3, 1.5)

NM_PER_MM = 1e6
# How far a speed may be from abs(flow) / (pi radius^2), as a share of it, and a grid
# coordinate from its step, in mm.
SPEED_TOLERANCE = 1e-9
GRID_TOLERANCE = 1e-9


def save(
    prefix: str | Path,
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    meta: dict[str, Any],
    layer_grid: dict[str, np.ndarray],
) -> None:
    """Write a network as the four files of the format, whose names begin with ``prefix``.

    The network is validated first, and nothing is written of one that breaks a rule.
    The directory is made if it is not there. The files hold the tables and nothing
    else, so the same network gives the same bytes whenever it is written. ``prefix``
    is the beginning of the names of the files, like ``networks/eye11_fovea``; a
    directory is none.
    """
    paths = _paths(prefix)
    if layer_grid is None:
        raise ValueError(
            "A network is saved with its layer grid: the surfaces of the layers are one "
            "of its four files."
        )
    validate(nodes, segments, meta, layer_grid)
    description = json.dumps(meta, indent=1, allow_nan=False) + "\n"
    paths["nodes"].parent.mkdir(parents=True, exist_ok=True)
    _write_table(paths["nodes"], nodes, NODE_COLUMNS)
    _write_table(paths["segments"], segments, SEGMENT_COLUMNS)
    _write_layer_grid(paths["layers"], layer_grid)
    paths["description"].write_text(description, encoding="utf-8")


def load(
    prefix: str | Path,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], dict[str, np.ndarray]]:
    """Read the four files whose names begin with ``prefix``: nodes, segments, description
    and layer grid, as :func:`save` was given them.

    Files of another format version, files that are not a network by the rules of
    :func:`validate` and a file that is damaged or cut short raise ``ValueError`` with
    the name of the file; a file that is not there raises ``FileNotFoundError`` with
    the four names that were looked for. Nothing that a file holds is run.
    """
    paths = _paths(prefix)
    missing = [path for path in paths.values() if not path.is_file()]
    if missing:
        raise FileNotFoundError(
            f"{missing[0]} is not there. A network is four files whose names begin "
            f"alike; for the prefix {str(prefix)!r} they are "
            f"{', '.join(path.name for path in paths.values())}."
        )
    meta = _read(paths["description"], "description", _read_description)
    version = meta.get("format_version") if isinstance(meta, dict) else None
    if version != FORMAT_VERSION or isinstance(version, bool):
        raise ValueError(
            f"{paths['description']} does not describe a network of format version "
            f"{FORMAT_VERSION}: its format_version is {version!r}."
        )
    nodes = _read(paths["nodes"], "nodes", pd.read_parquet).rename_axis(NODE_INDEX)
    segments = _read(paths["segments"], "segments", pd.read_parquet)
    layer_grid = _read(paths["layers"], "layer file", _read_layer_grid)
    try:
        validate(nodes, segments, meta, layer_grid)
    except ValueError as error:
        raise ValueError(
            f"The files of {Path(prefix)} are not a network of format version "
            f"{FORMAT_VERSION}. {error}"
        ) from error
    return nodes, segments, meta, {name: layer_grid[name] for name in GRID_ARRAYS}


def validate(
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    meta: dict[str, Any],
    layer_grid: dict[str, np.ndarray] | None = None,
) -> None:
    """Raise ``ValueError`` unless the tables are a network of format version 1.

    The message names the first thing that is wrong, and the first row that has it.
    Checked, in this order: that the description holds only what a JSON file gives
    back as it is, has its keys, the format version, the field, the caliber traits of
    the eye and the roles; the columns, types, index and values of the nodes and of the
    segments, with kind, bed, strand, pathway and tree_segment as the role of a piece
    demands and the speed that its flow gives; and the network as a whole: no piece
    without length or written twice, no node without a piece, nodes and segments in
    their order, every piece in its direction and with its middle in field and margin,
    the pieces of one row of the node table alike. With a ``layer_grid`` its arrays are
    checked as well: their names, types and shapes, the grid over field and margin, and
    the order of the surfaces.
    """
    # The numbers may be anything, and what numpy would warn of or raise is refused here
    # in words: Vivarium makes numpy raise for the whole process.
    with np.errstate(all="ignore"):
        _check_description(meta)
        _check_nodes(nodes)
        _check_segments(segments, len(nodes))
        _check_network(nodes, segments, meta)
        if layer_grid is not None:
            _check_layer_grid(layer_grid, meta["field"])


# ----------------------------------------------------------------------------
# files
# ----------------------------------------------------------------------------
def _paths(prefix: str | Path) -> dict[str, Path]:
    """The four files of the network whose names begin with ``prefix``."""
    given, prefix = str(prefix), Path(prefix)
    if not prefix.name:
        raise ValueError(
            f"{given!r} names no file: a network needs the beginning of the names "
            "of its files, like 'networks/eye11_fovea'."
        )
    if given.endswith(tuple(filter(None, (os.sep, os.altsep)))) or prefix.is_dir():
        raise ValueError(
            f"{given!r} is a directory: a network needs the beginning of the names of "
            f"its files, like {str(prefix / 'eye11_fovea')!r}."
        )
    return {
        "nodes": prefix.with_name(f"{prefix.name}_nodes.parquet"),
        "segments": prefix.with_name(f"{prefix.name}_segments.parquet"),
        "layers": prefix.with_name(f"{prefix.name}_layers.npz"),
        "description": prefix.with_name(f"{prefix.name}.json"),
    }


_Held = TypeVar("_Held")


def _read(path: Path, what: str, read: Callable[[Path], _Held]) -> _Held:
    """What one file of a network holds, or a ``ValueError`` that names the file and
    says as what it could not be read: a file that is damaged or cut short, as a save
    that was interrupted leaves it."""
    try:
        return read(path)
    except (EOFError, OSError, ValueError, zipfile.BadZipFile, zlib.error) as error:
        reason = str(error).strip() or type(error).__name__
        raise ValueError(
            f"{path} cannot be read as the {what} of a network: {reason}"
        ) from error


def _read_description(path: Path) -> Any:
    """What the JSON file of a description holds."""
    return json.loads(path.read_text(encoding="utf-8"))


def _read_layer_grid(path: Path) -> dict[str, Any]:
    """The arrays of a layer file by their names. An array of anything but numbers is
    refused and not unpickled: reading a network runs nothing that its files hold."""
    if not zipfile.is_zipfile(path):
        raise ValueError("it is no .npz archive.")
    with np.load(path, allow_pickle=False) as arrays:
        layer_grid = {}
        for name in arrays.files:
            try:
                layer_grid[name] = arrays[name]
            except ValueError as error:
                raise ValueError(
                    f"{name!r} in it is not an array of numbers ({error})."
                ) from error
    return layer_grid


def _write_table(path: Path, table: pd.DataFrame, columns: dict[str, np.dtype]) -> None:
    """A table as a parquet file of its columns and nothing else: no index, nothing that
    pandas adds, and a NaN as the number that it is, not as a missing value."""
    arrays = [pa.array(table[name].to_numpy(), from_pandas=False) for name in columns]
    pq.write_table(pa.Table.from_arrays(arrays, names=list(columns)), path)


def _write_layer_grid(path: Path, layer_grid: dict[str, np.ndarray]) -> None:
    """The arrays of a layer grid as a compressed ``.npz`` file, in the order of the
    format and without the time of writing, which ``numpy.savez`` leaves to the
    library that packs the file."""
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in GRID_ARRAYS:
            member = zipfile.ZipInfo(f"{name}.npy")
            member.compress_type = zipfile.ZIP_DEFLATED
            with archive.open(member, "w", force_zip64=True) as file:
                np.lib.format.write_array(file, layer_grid[name], allow_pickle=False)


# ----------------------------------------------------------------------------
# the description
# ----------------------------------------------------------------------------
def _check_description(meta: dict[str, Any]) -> None:
    """Refuse a description that a JSON file would not give back as it is, or that lacks
    what every description of the format has."""
    if not isinstance(meta, dict):
        raise ValueError(
            f"The description of a network is a dict; this one is {_kind(meta)}."
        )
    fault = _not_json(meta, "meta")
    if fault:
        raise ValueError(
            f"The description holds what a JSON file does not give back as it is: {fault}. "
            "It may hold dicts with text for keys, lists, text, finite numbers, True, "
            "False and None."
        )
    missing = [key for key in DESCRIPTION_KEYS if key not in meta]
    if missing:
        raise ValueError(
            f"The description lacks {missing}; format version {FORMAT_VERSION} has the "
            f"keys {list(DESCRIPTION_KEYS)}."
        )
    if meta["format_version"] != FORMAT_VERSION or not _is_whole(meta["format_version"]):
        raise ValueError(
            f"The description says format version {meta['format_version']!r}; this is "
            f"format version {FORMAT_VERSION}."
        )
    if not _is_whole(meta["seed"]) or meta["seed"] < 0:
        raise ValueError(
            f"The seed of the description is {meta['seed']!r}; a seed is a whole number "
            "from 0 up."
        )
    for key in _DICTS:
        if not isinstance(meta[key], dict):
            raise ValueError(f"{key!r} of the description is {_kind(meta[key])}, not a dict.")
        _check_keys(meta[key], key, f"{key!r} of the description")
    for key in _LISTS_OF_DICTS:
        if not isinstance(meta[key], list):
            raise ValueError(f"{key!r} of the description is {_kind(meta[key])}, not a list.")
        for number, entry in enumerate(meta[key]):
            if not isinstance(entry, dict):
                raise ValueError(
                    f"Entry {number} of {key!r} of the description is {_kind(entry)}, "
                    "not a dict."
                )
            _check_keys(entry, key, f"Entry {number} of {key!r} of the description")
    _check_field(meta["field"])
    _check_eye(meta["anat"]["eye"])
    _check_flow(meta["flow"])
    if meta["roles"] != list(ROLES):
        raise ValueError(
            f"The roles of the description are {meta['roles']!r}; format version "
            f"{FORMAT_VERSION} has {list(ROLES)}, in this order."
        )
    _check_zone(meta["avascular_zone"])


def _check_keys(entry: dict[str, Any], key: str, name: str) -> None:
    """Refuse a dict of the description that lacks a key that the format gives it."""
    missing = [inner for inner in DESCRIPTION_KEYS[key] if inner not in entry]
    if missing:
        raise ValueError(
            f"{name} lacks {missing}; format version {FORMAT_VERSION} gives it "
            f"{list(DESCRIPTION_KEYS[key])}."
        )


def _check_field(field: dict[str, Any]) -> None:
    """Refuse a field whose centre is not a point or whose lengths are not lengths."""
    centre = field["centre"]
    if not (isinstance(centre, list) and len(centre) == 2 and all(map(_is_number, centre))):
        raise ValueError(
            f"The centre of the field is {centre!r}; it is a list of x and y in mm."
        )
    for name, least, demand in (
        ("side", 0.0, "a length in mm above 0"),
        ("margin", 0.0, "a length in mm, 0 or more"),
        ("built_beyond", 0.0, "a length in mm, 0 or more"),
        ("to_fine_edge", -math.inf, "a length in mm"),
    ):
        value = field[name]
        if not _is_number(value) or value < least or (name == "side" and value == 0):
            raise ValueError(f"{name!r} of the field is {value!r}; it is {demand}.")


def _check_flow(flow: dict[str, Any]) -> None:
    """Refuse a flow that does not say whether it was solved, and one that was solved
    and lacks what the format gives the description of a solve."""
    name = "'flow' of the description"
    if not isinstance(flow["solved"], bool):
        raise ValueError(
            f"'solved' of {name} is {flow['solved']!r}; it says with True or False whether "
            "the flow of the network was solved."
        )
    if not isinstance(flow["note"], str):
        raise ValueError(
            f"'note' of {name} is {_kind(flow['note'])}; it is text, in which the maker "
            "of a network says how its flow was solved, or that it was not."
        )
    if not flow["solved"]:
        return
    missing = [key for key in SOLVED_FLOW_KEYS if key not in flow]
    if missing:
        raise ValueError(
            f"{name} says that the flow was solved and lacks {missing}; format version "
            f"{FORMAT_VERSION} gives a solved flow {list(SOLVED_FLOW_KEYS)}."
        )
    roots, unsolved = flow["roots"], flow["unsolved"]
    if not isinstance(roots, list):
        raise ValueError(f"'roots' of {name} is {_kind(roots)}, not a list.")
    for number, root in enumerate(roots):
        lacks = (
            [key for key in ROOT_KEYS if key not in root] if isinstance(root, dict) else None
        )
        if lacks is None or lacks:
            what = f"lacks {lacks}" if lacks else f"is {_kind(root)}"
            raise ValueError(
                f"Root {number} of {name} {what}; a root is a dict with the keys "
                f"{list(ROOT_KEYS)}."
            )
    lacks = (
        [key for key in UNSOLVED_KEYS if key not in unsolved]
        if isinstance(unsolved, dict)
        else list(UNSOLVED_KEYS)
    )
    if lacks:
        raise ValueError(
            f"'unsolved' of {name} lacks {lacks}; it is a dict with the keys "
            f"{list(UNSOLVED_KEYS)}."
        )


def _check_eye(eye: Any) -> None:
    """Refuse an anatomy that does not say whose eye the network is of: one whose
    ``eye`` holds no traits, lacks a caliber trait or has one that is no number above
    0."""
    if not isinstance(eye, dict):
        raise ValueError(
            f"'eye' of the anatomy of the description is {_kind(eye)}, not a dict: it "
            f"holds the traits of the individual eye, {list(CALIBER_TRAITS)} among them."
        )
    missing = [trait for trait in CALIBER_TRAITS if trait not in eye]
    if missing:
        raise ValueError(
            f"'eye' of the anatomy of the description lacks {missing}; format version "
            f"{FORMAT_VERSION} gives it {list(CALIBER_TRAITS)}, the caliber traits of "
            "the eye."
        )
    for trait in CALIBER_TRAITS:
        value = eye[trait]
        if not _is_number(value) or not value > 0:
            raise ValueError(
                f"{trait!r} of the eye of the description is {value!r}; it is a factor "
                "on the lumens of the eye, a number above 0."
            )


def _check_zone(zone: dict[str, Any]) -> None:
    """Refuse an avascular zone whose label is no polygon or whose outlines are not given
    in their directions."""
    label = zone["outline_mm"]
    if label is not None and not (_are_pairs(label) and len(label) >= 3):
        raise ValueError(
            "'outline_mm' of the avascular zone is a closed polygon, a list of three or "
            "more points [x, y] in mm, or None for a network that does not touch the "
            f"terminal ring; got {_shortened(label)}."
        )
    directions = list(range(0, 360, OUTLINE_STEP_DEGREES))
    for name in ("ring_outline_deg_mm", "smooth_outline_deg_mm"):
        outline = zone[name]
        if not (_are_pairs(outline) and [pair[0] for pair in outline] == directions):
            raise ValueError(
                f"{name!r} of the avascular zone is a list of {len(directions)} pairs "
                f"[direction in degrees, radius in mm] in the directions 0, "
                f"{OUTLINE_STEP_DEGREES}, ... {directions[-1]}; got {_shortened(outline)}."
            )


def _not_json(value: Any, where: str) -> str | None:
    """What a value holds that a JSON file does not give back as it is, with the place
    of it, in words; None if it holds no such thing."""
    if value is None or isinstance(value, (str, int)):
        return None
    if isinstance(value, float):
        return None if math.isfinite(value) else f"{where} is {value!r}"
    if isinstance(value, list):
        for number, item in enumerate(value):
            fault = _not_json(item, f"{where}[{number}]")
            if fault:
                return fault
        return None
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                return f"{where} has the key {key!r}, which is {_kind(key)}"
            fault = _not_json(item, f"{where}[{key!r}]")
            if fault:
                return fault
        return None
    return f"{where} is {_kind(value)}"


def _kind(value: Any) -> str:
    """What a value is, in words: None, or of its type."""
    if value is None:
        return "None"
    kind = type(value)
    module = "" if kind.__module__ == "builtins" else f"{kind.__module__}."
    return f"of the type {module}{kind.__qualname__}"


def _is_whole(value: Any) -> bool:
    """Whether a value is a whole number, which a truth value is not."""
    return isinstance(value, int) and not isinstance(value, bool)


def _is_number(value: Any) -> bool:
    """Whether a value is a number, which a truth value is not."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _are_pairs(value: Any) -> bool:
    """Whether a value is a list of lists of two numbers."""
    return isinstance(value, list) and all(
        isinstance(pair, list) and len(pair) == 2 and all(map(_is_number, pair))
        for pair in value
    )


def _shortened(value: Any, length: int = 80) -> str:
    """A value as text, cut where it is long."""
    text = repr(value)
    return text if len(text) <= length else f"{text[:length]}..."


# ----------------------------------------------------------------------------
# the two tables
# ----------------------------------------------------------------------------
def _check_table(table: pd.DataFrame, columns: dict[str, np.dtype], name: str) -> None:
    """Refuse a table that has not exactly the columns of the format, in their order and
    of their types."""
    if not isinstance(table, pd.DataFrame):
        raise ValueError(f"The {name} are a pandas DataFrame; these are {_kind(table)}.")
    found = list(table.columns)
    if found != list(columns):
        missing = [column for column in columns if column not in found]
        unknown = [column for column in found if column not in columns]
        faults = [f"lack {missing}"] if missing else []
        if unknown:
            faults.append(f"have {unknown}, which the format does not have")
        if not faults:
            faults.append(f"have their columns in the order {found}")
        raise ValueError(
            f"The {name} {' and '.join(faults)}; format version {FORMAT_VERSION} has the "
            f"columns {list(columns)}, in this order."
        )
    for column, dtype in columns.items():
        if table[column].dtype != dtype:
            raise ValueError(
                f"Column {column!r} of the {name} is of the type {table[column].dtype}; "
                f"format version {FORMAT_VERSION} has it as {dtype}."
            )


def _index_fault(index: pd.Index, name: str | None) -> str | None:
    """What keeps an index from numbering the rows of its table from 0 under a name, in
    words; None if nothing does."""
    if index.name != name:
        return f"has the name {index.name!r}"
    if index.dtype != np.int64:
        return f"is of the type {index.dtype}"
    if index.equals(pd.RangeIndex(len(index))):
        return None
    row = int(np.flatnonzero(index.to_numpy() != np.arange(len(index)))[0])
    return f"has the number {index[row]} in row {row}"


def _first(wrong: np.ndarray, things: str) -> tuple[int, str]:
    """The first row that is wrong and, if there are more, how many there are, in words."""
    rows = np.flatnonzero(wrong)
    return int(rows[0]), (f" ({len(rows)} such {things})" if len(rows) > 1 else "")


def _check_nodes(nodes: pd.DataFrame) -> None:
    """Refuse nodes that have not the columns, the index and the values of the format."""
    _check_table(nodes, NODE_COLUMNS, "nodes")
    fault = _index_fault(nodes.index, NODE_INDEX)
    if fault:
        raise ValueError(
            f"The index of the nodes {fault}; it is named {NODE_INDEX!r} and numbers the "
            "nodes from 0, as int64."
        )
    for column in ("x", "y", "depth"):
        values = nodes[column].to_numpy()
        wrong = ~np.isfinite(values)
        if wrong.any():
            row, such = _first(wrong, "nodes")
            raise ValueError(
                f"Node {row} has {column} {values[row]}; a place is three finite numbers "
                f"of mm{such}."
            )
    depth = nodes["depth"].to_numpy()
    wrong = (depth < DEPTH_RANGE[0]) | (depth > DEPTH_RANGE[1])
    if wrong.any():
        row, such = _first(wrong, "nodes")
        raise ValueError(
            f"Node {row} has the depth {depth[row]}; depths are mm below the inner "
            f"limiting membrane, and no vessel of a retina lies outside {DEPTH_RANGE[0]} "
            f"to {DEPTH_RANGE[1]} mm{such}."
        )
    pressure = nodes["pressure"].to_numpy()
    wrong = np.isinf(pressure)
    if wrong.any():
        row, such = _first(wrong, "nodes")
        raise ValueError(
            f"Node {row} has the pressure {pressure[row]}; a pressure is a finite number "
            f"of mmHg, or NaN where it is not solved{such}."
        )
    tree_node = nodes["tree_node"].to_numpy()
    wrong = tree_node < -1
    if wrong.any():
        row, such = _first(wrong, "nodes")
        raise ValueError(
            f"Node {row} has tree_node {tree_node[row]}; it is a row of the node table, "
            f"from 0, or -1{such}."
        )
    of_table = np.flatnonzero(tree_node >= 0)
    of_table = of_table[np.argsort(tree_node[of_table], kind="stable")]
    twice = np.flatnonzero(tree_node[of_table][1:] == tree_node[of_table][:-1])
    if len(twice):
        first, second = of_table[twice[0]], of_table[twice[0] + 1]
        raise ValueError(
            f"Nodes {first} and {second} are both row {tree_node[first]} of the node "
            "table; a node of the node table is one node of the network."
        )


def _check_segments(segments: pd.DataFrame, node_count: int) -> None:
    """Refuse segments that have not the columns, the index and the values of the format,
    each row by itself."""
    _check_table(segments, SEGMENT_COLUMNS, "segments")
    fault = _index_fault(segments.index, None)
    if fault:
        raise ValueError(
            f"The index of the segments {fault}; the segments have no index of their "
            "own: it has no name and numbers the rows from 0, as int64."
        )
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    wrong = (a < 0) | (a >= node_count) | (b < 0) | (b >= node_count)
    if wrong.any():
        row, such = _first(wrong, "segments")
        raise ValueError(
            f"Segment {row} joins the nodes {a[row]} and {b[row]}; the network has "
            f"{node_count} nodes, numbered from 0{such}."
        )
    radius = segments["radius"].to_numpy()
    wrong = ~np.isfinite(radius) | (radius <= 0)
    if wrong.any():
        row, such = _first(wrong, "segments")
        raise ValueError(
            f"Segment {row} has the radius {radius[row]}; the radius of a lumen is a "
            f"finite number of mm above 0{such}."
        )
    wrong = radius > WIDEST_RADIUS
    if wrong.any():
        row, such = _first(wrong, "segments")
        raise ValueError(
            f"Segment {row} has the radius {radius[row]}; radii are mm, and no vessel of "
            f"a retina has a lumen wider than {2 * WIDEST_RADIUS} mm{such}."
        )
    role = segments["role"].to_numpy()
    wrong = (role < 0) | (role >= len(ROLES))
    if wrong.any():
        row, such = _first(wrong, "segments")
        raise ValueError(
            f"Segment {row} has the role {role[row]}; the roles are 0 to "
            f"{len(ROLES) - 1}{such}."
        )
    for column, of_role, names in (
        ("kind", ROLE_KINDS, KIND_NAMES),
        ("bed", ROLE_BEDS, {}),
    ):
        code = segments[column].to_numpy()
        fits = np.zeros(len(role), dtype=bool)
        for number, codes in enumerate(of_role):
            fits |= (role == number) & np.isin(code, codes)
        if not fits.all():
            row, such = _first(~fits, "segments")
            allowed = " or ".join(
                f"{value} ({names[value]})" if value in names else str(value)
                for value in of_role[role[row]]
            )
            raise ValueError(
                f"Segment {row} has the role {role[row]} ({ROLES[role[row]]}) and the "
                f"{column} {code[row]}; the {column} of that role is {allowed}{such}."
            )
    flow, speed = segments["flow"].to_numpy(), segments["speed"].to_numpy()
    for column, values in (("flow", flow), ("speed", speed)):
        wrong = np.isinf(values)
        if wrong.any():
            row, such = _first(wrong, "segments")
            raise ValueError(
                f"Segment {row} has the {column} {values[row]}; a {column} is a finite "
                f"number, or NaN where it is not solved{such}."
            )
    mean_speed = np.abs(flow) / (np.pi * radius**2)
    wrong = ~np.isclose(speed, mean_speed, rtol=SPEED_TOLERANCE, atol=0.0, equal_nan=True)
    if wrong.any():
        row, such = _first(wrong, "segments")
        raise ValueError(
            f"Segment {row} has the speed {speed[row]} with the flow {flow[row]} and the "
            f"radius {radius[row]}; the speed is the mean over the lumen, abs(flow) / "
            f"(pi radius^2), here {mean_speed[row]}, and NaN where the flow is NaN{such}."
        )
    of_tree = np.isin(role, TREE_ROLES)
    for column, named, whose in (
        ("strand", ~of_tree, "a piece that is not of the node table"),
        ("tree_segment", of_tree, "a piece of the node table"),
    ):
        values = segments[column].to_numpy()
        wrong = np.where(named, values < 0, values != -1)
        if wrong.any():
            row, such = _first(wrong, "segments")
            raise ValueError(
                f"Segment {row} has the role {role[row]} ({ROLES[role[row]]}) and the "
                f"{column} {values[row]}; {whose} has a {column} from 0 up, every other "
                f"piece -1{such}."
            )
    pathway = segments["pathway"].to_numpy()
    wrong = np.where(np.isin(role, PATHWAY_ROLES), pathway < -1, pathway != -1)
    if wrong.any():
        row, such = _first(wrong, "segments")
        raise ValueError(
            f"Segment {row} has the role {role[row]} ({ROLES[role[row]]}) and the pathway "
            f"{pathway[row]}; a piece of the roles {PATHWAY_ROLES[0]} to "
            f"{PATHWAY_ROLES[-1]} has the name of its pathway, from 0 up, or -1 where it "
            f"belongs to none, and every other piece -1{such}."
        )


# ----------------------------------------------------------------------------
# the network as a whole
# ----------------------------------------------------------------------------
def _nanometres(values: np.ndarray | float) -> np.ndarray:
    """Lengths in mm rounded to 1 nm, as numbers of nm."""
    return np.rint(NM_PER_MM * np.asarray(values, dtype=float))


def _ends(
    nodes: pd.DataFrame, segments: pd.DataFrame
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The two nodes of every piece, and the place (x, y, depth) of every node."""
    place = nodes[["x", "y", "depth"]].to_numpy()
    return segments["a"].to_numpy(), segments["b"].to_numpy(), place


def _check_network(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None:
    """Refuse tables that are right row by row and do not make a network of the format:
    its pieces, the order of its rows, the square that it holds."""
    _check_pieces(nodes, segments)
    _check_order(nodes, segments)
    _check_square(nodes, segments, meta["field"])
    _check_rows_of_node_table(segments)
    has_ring = (segments["role"].to_numpy() == RING_ROLE).any()
    if has_ring and meta["avascular_zone"]["outline_mm"] is None:
        raise ValueError(
            "The segments hold pieces of the terminal ring and 'outline_mm' of the "
            "avascular zone is None; a network that holds a piece of the ring has the "
            "polygon of the zone."
        )


def _check_pieces(nodes: pd.DataFrame, segments: pd.DataFrame) -> None:
    """Refuse a piece without length, a piece that is written twice and a node that no
    piece uses."""
    a, b, place = _ends(nodes, segments)
    wrong = (place[a] == place[b]).all(axis=1)
    if wrong.any():
        row, such = _first(wrong, "segments")
        raise ValueError(
            f"Segment {row} joins the nodes {a[row]} and {b[row]}, which lie at one "
            f"place; a piece has a length{such}."
        )
    pair = np.minimum(a, b) * len(place) + np.maximum(a, b)
    order = np.argsort(pair, kind="stable")
    twice = np.flatnonzero(pair[order][1:] == pair[order][:-1])
    if len(twice):
        first, second = order[twice[0]], order[twice[0] + 1]
        raise ValueError(
            f"Segments {first} and {second} both join the nodes {a[first]} and "
            f"{b[first]}; a piece is written once."
        )
    used = np.zeros(len(place), dtype=bool)
    used[a] = True
    used[b] = True
    if not used.all():
        row, such = _first(~used, "nodes")
        raise ValueError(
            f"Node {row} is the end of no segment; a node is in the files when a piece "
            f"uses it{such}."
        )


def _check_order(nodes: pd.DataFrame, segments: pd.DataFrame) -> None:
    """Refuse nodes and segments that do not stand in their order, and a piece that does
    not run in its direction."""
    a, b, place = _ends(nodes, segments)
    role = segments["role"].to_numpy()
    rounded = _nanometres(place)
    before, after = rounded[:-1], rounded[1:]
    differs = before != after
    column = differs.argmax(axis=1)
    pairs = np.arange(len(before))
    wrong = differs.any(axis=1) & (after[pairs, column] < before[pairs, column])
    if wrong.any():
        row, such = _first(wrong, "nodes")
        raise ValueError(
            f"Node {row + 1} at {tuple(place[row + 1].tolist())} stands after node {row} "
            f"at {tuple(place[row].tolist())}; nodes stand in the order of x, y and depth "
            f"rounded to 1 nm{such}."
        )

    of_tree = np.isin(role, TREE_ROLES)
    wrong = ~of_tree & (a > b)
    if wrong.any():
        row, such = _first(wrong, "segments")
        raise ValueError(
            f"Segment {row} of the role {role[row]} ({ROLES[role[row]]}) runs from node "
            f"{a[row]} to node {b[row]}; a piece that is not of the node table has "
            f"a < b{such}."
        )
    # Of the nodes of a piece of the node table only b can be the row on whose segment
    # the piece lies, and b can be no other row: the segment ends where its row is.
    tree_node = nodes["tree_node"].to_numpy()
    tree_segment = segments["tree_segment"].to_numpy()
    wrong = of_tree & (
        (tree_node[a] == tree_segment)
        | ((tree_node[b] >= 0) & (tree_node[b] != tree_segment))
    )
    if wrong.any():
        row, such = _first(wrong, "segments")
        raise ValueError(
            f"Segment {row} lies on the segment of row {tree_segment[row]} of the node "
            f"table and runs from node {a[row]} (tree_node {tree_node[a[row]]}) to node "
            f"{b[row]} (tree_node {tree_node[b[row]]}); a piece of the node table runs "
            "from the side of the parent to the side of its row, so its a is never that "
            f"row and its b no other row{such}."
        )
    wrong = (a[1:] < a[:-1]) | ((a[1:] == a[:-1]) & (b[1:] < b[:-1]))
    if wrong.any():
        row, such = _first(wrong, "segments")
        raise ValueError(
            f"Segment {row + 1} (nodes {a[row + 1]} and {b[row + 1]}) stands after "
            f"segment {row} (nodes {a[row]} and {b[row]}); segments stand in the order "
            f"of (a, b){such}."
        )


def _check_square(nodes: pd.DataFrame, segments: pd.DataFrame, field: dict[str, Any]) -> None:
    """Refuse a piece whose middle lies outside field and margin."""
    a, b, place = _ends(nodes, segments)
    half = field["side"] / 2 + field["margin"]
    for axis, name in enumerate("xy"):
        middle = (place[a, axis] + place[b, axis]) / 2
        low, high = field["centre"][axis] - half, field["centre"][axis] + half
        rounded = _nanometres(middle)
        wrong = (rounded < _nanometres(low)) | (rounded > _nanometres(high))
        if wrong.any():
            row, such = _first(wrong, "segments")
            raise ValueError(
                f"Segment {row} has its middle at {name} = {middle[row]}, outside field "
                f"and margin, which reach from {low} to {high}; a piece is in the files "
                f"when its middle, rounded to 1 nm, lies in that square{such}."
            )


def _check_rows_of_node_table(segments: pd.DataFrame) -> None:
    """Refuse pieces on the segment of one row of the node table that differ in what the
    row gives them: role, kind and pathway."""
    tree_segment = segments["tree_segment"].to_numpy()
    pieces = np.flatnonzero(np.isin(segments["role"].to_numpy(), TREE_ROLES))
    pieces = pieces[np.argsort(tree_segment[pieces], kind="stable")]
    first, second = pieces[:-1], pieces[1:]
    of_one_row = tree_segment[first] == tree_segment[second]
    for column in ("role", "kind", "pathway"):
        values = segments[column].to_numpy()
        unlike = np.flatnonzero(of_one_row & (values[first] != values[second]))
        if len(unlike):
            one, other = first[unlike[0]], second[unlike[0]]
            raise ValueError(
                f"Segments {one} and {other} lie on the segment of row "
                f"{tree_segment[one]} of the node table and have the {column} "
                f"{values[one]} and {values[other]}; the pieces of one row have one "
                f"{column}."
            )


# ----------------------------------------------------------------------------
# the layer grid
# ----------------------------------------------------------------------------
def _check_layer_grid(layer_grid: dict[str, np.ndarray], field: dict[str, Any]) -> None:
    """Refuse a layer grid that has not the arrays of the format, that does not cover
    field and margin in steps of 20 um, or whose surfaces are not in their order."""
    if not isinstance(layer_grid, dict):
        raise ValueError(
            f"A layer grid is a dict of arrays; this one is {_kind(layer_grid)}."
        )
    missing = [name for name in GRID_ARRAYS if name not in layer_grid]
    unknown = [name for name in layer_grid if name not in GRID_ARRAYS]
    if missing or unknown:
        faults = [f"lacks {missing}"] if missing else []
        if unknown:
            faults.append(f"has {unknown}, which the format does not have")
        raise ValueError(
            f"The layer grid {' and '.join(faults)}; format version {FORMAT_VERSION} has "
            f"the arrays {list(GRID_ARRAYS)}."
        )
    half = field["side"] / 2 + field["margin"]
    for name, centre in zip("xy", field["centre"]):
        axis = layer_grid[name]
        if not (
            isinstance(axis, np.ndarray)
            and axis.dtype == np.float64
            and axis.ndim == 1
            and len(axis) >= 2
        ):
            raise ValueError(
                f"{name!r} of the layer grid is {_array_kind(axis)}; it is an array of "
                "the type float64 with one axis and two values or more."
            )
        steps = np.diff(axis)
        if not (np.abs(steps - GRID_STEP) <= GRID_TOLERANCE).all():
            raise ValueError(
                f"{name!r} of the layer grid has steps from {steps.min()} to "
                f"{steps.max()}; the grid has a step of {GRID_STEP} mm, upward."
            )
        low, high = centre - half, centre + half
        first, last = _nanometres(axis[0]), _nanometres(axis[-1])
        if first > _nanometres(low) or last < _nanometres(high):
            raise ValueError(
                f"{name!r} of the layer grid reaches from {axis[0]} to {axis[-1]}; the "
                f"grid covers field and margin, which reach from {low} to {high}."
            )
    shape = (len(layer_grid["y"]), len(layer_grid["x"]))
    for name in SURFACES:
        surface = layer_grid[name]
        if not (
            isinstance(surface, np.ndarray)
            and surface.dtype == np.float32
            and surface.shape == shape
        ):
            raise ValueError(
                f"{name!r} of the layer grid is {_array_kind(surface)}; it is an array "
                f"of the type float32 and the shape {shape}: one value for every y, "
                "then for every x."
            )
        if not np.isfinite(surface).all():
            raise ValueError(
                f"{name!r} of the layer grid is not finite at "
                f"{int((~np.isfinite(surface)).sum())} of the grid points; a surface has "
                "a depth in mm everywhere."
            )
    inner, first_border = SURFACES[0], SURFACES[1]
    if (layer_grid[inner] > 0).any():
        raise ValueError(
            f"{inner!r} of the layer grid reaches {layer_grid[inner].max()!s}; the inner "
            "surface lies at the inner limiting membrane of the layer model, 0, or "
            "above it where a vessel rises, never below."
        )
    if (layer_grid[first_border] < 0).any():
        raise ValueError(
            f"{first_border!r} of the layer grid reaches {layer_grid[first_border].min()!s}; "
            "the borders of the layers lie at or below the inner limiting membrane of "
            "the layer model, 0."
        )
    # the first border is at or below the inner surface by the two rules above
    for upper, lower in zip(SURFACES[1:-1], SURFACES[2:]):
        above = layer_grid[lower] < layer_grid[upper]
        if above.any():
            raise ValueError(
                f"{lower!r} of the layer grid lies above {upper!r} at {int(above.sum())} "
                f"of the grid points; the surfaces are in this order from the inside: "
                f"{list(SURFACES)}."
            )


def _array_kind(value: Any) -> str:
    """Type and shape of an array, or the type of what is none, in words."""
    if isinstance(value, np.ndarray):
        return f"an array of the type {value.dtype} and the shape {value.shape}"
    return _kind(value)
