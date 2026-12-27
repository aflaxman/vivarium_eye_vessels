"""A network that the prototype saved, as tables of the exchange format.

The prototype's files are not files of the format. Its description has other keys, its
tables lack four columns and stand in another order, its roles have other numbers, and
a piece of a drawn vessel runs from its row of the node table towards the parent, where
the format has it run from the side of the parent. :func:`as_format` turns such a
network into nodes, segments and description of format version 1, so that what reads
the format (``interchange.validate``, the measuring functions, a solve of flow) can
read a network of the prototype. It holds no rule of the pattern: it renames, reorders
and looks up, and what the prototype's files do not state it does not make up.

What it looks up is the place of every drawn piece in the node table of the eye: the
row on whose segment it lies (``tree_segment``) and, for a node that stands where a
row is, that row (``tree_node``), by place, radius and vessel type.

:func:`as_networks` writes the reference networks as the four files of the format, for
whatever reads networks from a directory, the report of the capillary beds among them:

    python -m reference.convert DIRECTORY [SEED ...]

run from ``tests``. Each network is given the layer grid that the layer model of the
package makes with the prototype's traits and its blood as the package solves it.

The strands of a converted network are those of the format (:func:`finished_strands`):
the vessels between two junctions of the finished network. The prototype's ``link`` is
not carried under that name, because it names a strand of growth, several of which can
make one vessel between two junctions and one of which can run through a junction;
``attrs["row"]`` of the segments leads to it in the prototype's file.
"""

from __future__ import annotations

import argparse
import json
import math
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.sparse import csgraph
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import (
    capillaries,
    interchange,
    network,
    plexus,
    whatever_numpy_reports,
)

# The roles of the prototype, in the order of their numbers in its files, and the role
# of the format that each of them is.
PROTOTYPE_ROLES = (
    "drawn vessel",
    "precapillary arteriole",
    "postcapillary venule",
    "capillary",
    "terminal ring",
    "collecting venule",
    "descending arteriole",
    "ascending venule",
    "capillary between beds",
    "radial peripapillary capillary",
    "border arcade",
)
ROLE_OF = np.array((0, 2, 3, 7, 8, 6, 4, 5, 11, 10, 9), dtype=np.int8)
# The roles of the format for which that list is written: with any others it would give
# a piece the number of another role.
FORMAT_ROLES = (
    "kept segment of the node table",
    "stem",
    "arteriole of a bed",
    "venule of a bed",
    "arteriole between beds",
    "venule between beds",
    "collecting venule of the deep bed",
    "capillary of a bed",
    "terminal ring",
    "innermost capillary of a deeper bed",
    "radial capillary of the nerve fibre layer",
    "capillary between beds",
)
KEPT = 0

NODE_COLUMNS = ("x", "y", "depth", "pressure")
SEGMENT_COLUMNS = ("a", "b", "radius", "kind", "bed", "flow", "speed", "role", "unit", "link")

# How far a drawn piece may lie from the segment of the node table that it is a part of,
# and how much its radius may differ from that of the row: a node table that was grown
# on another processor differs from the cached one in its last digits.
PLACE_TOLERANCE = 1e-9
RADIUS_TOLERANCE = 1e-12

# What the record of the removal is called in the prototype's description
# (``growth.wiring``) and in the format's (``removed``).
_REMOVED = {
    "reach_mm": "reach_mm",
    "strands": "vessels_on_no_way_taken_out",
    "widest_branch_mm": "widest_branch_taken_out_mm",
    "length_mm": "their_length_mm",
    "ring_pieces": "ring_pieces_taken_out",
    "saved_length_mm": "taken_out_of_what_is_saved_mm",
    "saved_share": "share_of_the_length_not_drawn_in_what_is_saved",
}
BED_LABELS = range(5)


def delivered(prefix: str | Path) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Nodes, segments and description of a network as the prototype saved them under
    ``prefix``. Files with other columns or other roles raise ``ValueError``."""
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    segments = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text(encoding="utf-8"))
    for table, columns, name in (
        (nodes, NODE_COLUMNS, "nodes"),
        (segments, SEGMENT_COLUMNS, "segments"),
    ):
        if tuple(table.columns) != columns:
            raise ValueError(
                f"The {name} of {prefix} have the columns {list(table.columns)}; a network "
                f"of the prototype has {list(columns)}."
            )
    if tuple(meta.get("roles", ())) != PROTOTYPE_ROLES:
        raise ValueError(
            f"The description of {prefix} names the roles {meta.get('roles')!r}; a "
            f"network of the prototype has {list(PROTOTYPE_ROLES)}."
        )
    return nodes, segments, meta


@whatever_numpy_reports
def as_format(
    prefix: str | Path, state: dict[str, Any], nodes: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """The network that the prototype saved under ``prefix`` as nodes, segments and
    description of the exchange format, for ``interchange.validate`` and for whatever
    reads the format. ``state`` and ``nodes`` are the growth state and the node table
    of its eye. There is no layer grid: the prototype wrote other surfaces on another
    grid.

    The roles are those of the format (``ROLE_OF``); ``tree_segment`` and ``tree_node``
    are found in the node table; the prototype's ``unit`` is ``pathway``, and ``strand``
    is the vessel between two junctions of the network as it stands
    (:func:`finished_strands`), not the prototype's ``link``; nodes and segments stand
    in the order of the format, a drawn piece runs from the side of the parent and every
    other piece has a < b. ``attrs["row"]`` of either table gives, for every row, its row
    in the prototype's file, and ``attrs["turned"]`` of the segments the pieces whose two
    ends were exchanged, whose flow therefore has the other sign.

    The description has the keys of the format. What the prototype's description does
    not state is None or empty, and ``converted`` in it says which entries these are and
    which stand in for something else. Of a flow the prototype's description says only
    whether it was solved: a network that was saved with its flow is converted with
    that word and without what the format asks of a solved flow, and
    ``interchange.validate`` refuses it by the keys that it lacks. Raises ``ValueError``
    when the package's format has other roles than ``FORMAT_ROLES``, when a drawn piece
    lies on no segment of the node table or on several, and when a piece of a role
    without pathways has a unit.
    """
    if tuple(interchange.ROLES) != FORMAT_ROLES:
        raise ValueError(
            f"The exchange format of the package has the roles {list(interchange.ROLES)}; "
            f"a network of the prototype is converted to {list(FORMAT_ROLES)}."
        )
    points, pieces, description = delivered(prefix)
    x, y, depth = (points[name].to_numpy(dtype=float) for name in ("x", "y", "depth"))
    a, b = pieces["a"].to_numpy(np.int64).copy(), pieces["b"].to_numpy(np.int64).copy()
    radius, kind = pieces["radius"].to_numpy(dtype=float), pieces["kind"].to_numpy()
    role = ROLE_OF[pieces["role"].to_numpy()]
    drawn = np.flatnonzero(role == KEPT)

    row, turned_drawn, row_at_a, row_at_b = _rows_of_drawn_pieces(
        x, y, a[drawn], b[drawn], radius[drawn], kind[drawn], nodes
    )
    turned = np.zeros(len(a), dtype=bool)
    turned[drawn] = turned_drawn
    tree_segment = np.full(len(a), -1, dtype=np.int64)
    tree_segment[drawn] = row
    a[turned], b[turned] = b[turned], a[turned].copy()
    tree_node = _rows_of_nodes(x, y, a[drawn], b[drawn], row_at_a, row_at_b, nodes)

    unit = pieces["unit"].to_numpy(np.int64)
    on_pathway = np.isin(role, interchange.PATHWAY_ROLES)
    stray = np.flatnonzero(~on_pathway & (unit >= 0))
    if len(stray):
        raise ValueError(
            f"Piece {stray[0]} of {prefix} has the role {PROTOTYPE_ROLES[pieces['role'][stray[0]]]!r} "
            f"and the unit {unit[stray[0]]}; the format gives a piece of that role no "
            f"pathway ({len(stray)} such pieces)."
        )

    # the order of the format: nodes by their places rounded to 1 nm, then as they are
    rounded = np.rint(interchange.NM_PER_MM * np.column_stack([x, y, depth]))
    created = np.arange(len(x))
    order = np.lexsort((created, depth, y, x, rounded[:, 2], rounded[:, 1], rounded[:, 0]))
    number = np.empty(len(order), dtype=np.int64)
    number[order] = created
    a, b = number[a], number[b]
    backwards = (tree_segment < 0) & (a > b)
    a[backwards], b[backwards] = b[backwards], a[backwards].copy()
    turned ^= backwards
    flow = pieces["flow"].to_numpy(dtype=float).copy()
    flow[turned] = -flow[turned]
    in_order = np.lexsort((b, a))

    out_nodes = pd.DataFrame(
        {
            "x": x[order],
            "y": y[order],
            "depth": depth[order],
            "pressure": points["pressure"].to_numpy(dtype=float)[order],
            "tree_node": tree_node[order],
        }
    )
    out_nodes.index = pd.RangeIndex(len(out_nodes), name=interchange.NODE_INDEX)
    out_segments = pd.DataFrame(
        {
            "a": a,
            "b": b,
            "radius": radius,
            "kind": kind,
            "bed": pieces["bed"].to_numpy(),
            "role": role,
            "flow": flow,
            "speed": pieces["speed"].to_numpy(dtype=float),
            "strand": -1,
            "pathway": unit,
            "tree_segment": tree_segment,
        }
    )
    out_segments = out_segments.iloc[in_order].reset_index(drop=True)
    out_segments["strand"] = finished_strands(out_nodes, out_segments)
    out_nodes = out_nodes.astype(interchange.NODE_COLUMNS)
    out_segments = out_segments.astype(interchange.SEGMENT_COLUMNS)
    out_nodes.attrs["row"] = order
    out_segments.attrs["row"] = in_order
    out_segments.attrs["turned"] = turned[in_order]
    of_ring = out_segments["role"].to_numpy() == interchange.RING_ROLE
    on_ring = np.unique(out_segments.loc[of_ring, ["a", "b"]].to_numpy())
    ring = out_nodes[["x", "y"]].to_numpy()[on_ring]
    return out_nodes, out_segments, _description(description, state, ring, Path(prefix).name)


def _rows_of_drawn_pieces(
    x: np.ndarray,
    y: np.ndarray,
    a: np.ndarray,
    b: np.ndarray,
    radius: np.ndarray,
    kind: np.ndarray,
    table: pd.DataFrame,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """For every drawn piece (its two nodes, its radius and its kind): the row of the
    node table on whose segment it lies, whether it runs towards the parent of that row
    and has to be turned, and, as it stands when it has been turned, the row at whose
    place its first node stands and the one at whose place its second node stands (-1
    for a node inside a segment).

    A piece lies on the segment of a row when its two ends and its middle lie on the
    line from the parent of the row to the row, within the tolerance of a place, and
    the row has its radius and its type. A piece that lies on no segment so, or on
    several, raises ``ValueError``.
    """
    parent = table["parent"].to_numpy(np.int64)
    rows = np.flatnonzero(parent >= 0)
    table_x, table_y = table["x"].to_numpy(dtype=float), table["y"].to_numpy(dtype=float)
    from_x, from_y = table_x[parent[rows]], table_y[parent[rows]]
    to_x, to_y = table_x[rows], table_y[rows]
    length = np.hypot(to_x - from_x, to_y - from_y)
    # a segment without length has no direction, and no piece lies on it
    along_x, along_y = (to_x - from_x) / length, (to_y - from_y) / length

    middle = np.column_stack([0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])])
    near: Any = [[] for _ in a]
    if len(a) and len(rows):
        middles = cKDTree(np.column_stack([0.5 * (from_x + to_x), 0.5 * (from_y + to_y)]))
        near = middles.query_ball_point(middle, 0.5 * length.max() + PLACE_TOLERANCE)
    piece = np.repeat(np.arange(len(a)), [len(found) for found in near])
    segment = np.fromiter((k for found in near for k in found), np.int64, len(piece))

    def along(px: np.ndarray, py: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """How far along the candidate segment a point lies, and how far beside it."""
        dx, dy = px - from_x[segment], py - from_y[segment]
        return (
            dx * along_x[segment] + dy * along_y[segment],
            np.abs(dy * along_x[segment] - dx * along_y[segment]),
        )

    at_a, beside_a = along(x[a][piece], y[a][piece])
    at_b, beside_b = along(x[b][piece], y[b][piece])
    at_middle, beside_middle = along(middle[piece, 0], middle[piece, 1])
    on = (np.abs(table["radius"].to_numpy(dtype=float)[rows[segment]] - radius[piece])) <= (
        RADIUS_TOLERANCE
    )
    on &= table["vtype"].to_numpy()[rows[segment]] == kind[piece]
    for at, beside in ((at_a, beside_a), (at_b, beside_b), (at_middle, beside_middle)):
        on &= (beside <= PLACE_TOLERANCE) & (at >= -PLACE_TOLERANCE)
        on &= at <= length[segment] + PLACE_TOLERANCE
    hits = np.bincount(piece[on], minlength=len(a))
    wrong = np.flatnonzero(hits != 1)
    if len(wrong):
        k = wrong[0]
        raise ValueError(
            f"The drawn piece from ({x[a[k]]}, {y[a[k]]}) to ({x[b[k]]}, {y[b[k]]}) with "
            f"the radius {radius[k]} lies on {hits[k]} segments of the node table, not on "
            f"one ({len(wrong)} such pieces of {len(a)}): is this the node table of the "
            "eye of the network?"
        )
    # one candidate is left of every piece, and the pieces stand in their order
    segment, at_a, at_b = segment[on], at_a[on], at_b[on]
    turned = at_a > at_b
    first, second = np.where(turned, at_b, at_a), np.where(turned, at_a, at_b)
    row = rows[segment]
    row_at_a = np.where(np.abs(first) <= PLACE_TOLERANCE, parent[row], -1)
    row_at_b = np.where(np.abs(second - length[segment]) <= PLACE_TOLERANCE, row, -1)
    return row, turned, row_at_a, row_at_b


def _rows_of_nodes(
    x: np.ndarray,
    y: np.ndarray,
    a: np.ndarray,
    b: np.ndarray,
    row_at_a: np.ndarray,
    row_at_b: np.ndarray,
    table: pd.DataFrame,
) -> np.ndarray:
    """For every node of the network the row of the node table at whose place it stands,
    and -1 for a node that stands at none.

    A node at which a drawn piece ends has its row from that piece (``a``, ``b``: the
    nodes of the drawn pieces; ``row_at_a``, ``row_at_b``: the rows at which they stand).
    Where a drawn vessel ends just inside what is saved, the pieces of its last segment
    can all lie outside while a vessel of a bed still stands on its last node: a node
    without a drawn piece is therefore the row at whose place it stands, if it stands at
    one. Two rows for one node, or two nodes for one row, raise ``ValueError``.
    """
    node = np.concatenate([a[row_at_a >= 0], b[row_at_b >= 0]])
    row = np.concatenate([row_at_a[row_at_a >= 0], row_at_b[row_at_b >= 0]])
    tree_node = np.full(len(x), -1, dtype=np.int64)
    tree_node[node] = row
    unlike = np.flatnonzero(tree_node[node] != row)
    if len(unlike):
        k = unlike[0]
        raise ValueError(
            f"Node {node[k]} of the network stands at the rows {row[k]} and "
            f"{tree_node[node[k]]} of the node table; a node is one row."
        )
    rest = np.flatnonzero(tree_node < 0)
    rows = cKDTree(table[["x", "y"]].to_numpy(dtype=float))
    distance, nearest = rows.query(
        np.column_stack([x[rest], y[rest]]), distance_upper_bound=PLACE_TOLERANCE
    )
    tree_node[rest[np.isfinite(distance)]] = nearest[np.isfinite(distance)]
    named = np.sort(tree_node[tree_node >= 0])
    twice = np.flatnonzero(named[1:] == named[:-1])
    if len(twice):
        raise ValueError(
            f"Row {named[twice[0]]} of the node table is two nodes of the network; a "
            "row is one node."
        )
    return tree_node


def _description(
    delivered_meta: dict[str, Any], state: dict[str, Any], ring: np.ndarray, name: str
) -> dict[str, Any]:
    """The description of the format for a network of the prototype: what its own
    description states, under the keys of the format. ``ring`` are the places (n, 2) of
    the nodes of the pieces of the terminal ring, through which the label of the zone
    runs."""
    field = dict(delivered_meta["field"])
    half = field["side"] / 2 + field["margin"]
    axis_x, axis_y = state["params"]["fine_axes"]
    corners = [
        (field["centre"][0] + sx * half, field["centre"][1] + sy * half)
        for sx in (-1, 1)
        for sy in (-1, 1)
    ]
    reach = max(float(np.hypot(cx / axis_x, cy / axis_y)) for cx, cy in corners)
    field["built_beyond"] = float(delivered_meta["built"]["halo"])
    field["to_fine_edge"] = float((1.0 - reach) * min(axis_x, axis_y))

    declared = np.asarray(delivered_meta["avascular_zone_outline_mm"], dtype=float)
    every_two = _read_as_line(declared)
    if 0 < len(ring) < 3:
        raise ValueError(
            f"The network {name} holds {len(ring)} nodes of the terminal ring; the label "
            "of the zone is a polygon through three or more."
        )
    about_fovea = np.argsort(np.arctan2(ring[:, 1], ring[:, 0]), kind="stable")
    solved = bool(delivered_meta["built"]["flow_solved"])
    return {
        "format_version": interchange.FORMAT_VERSION,
        "seed": int(delivered_meta["seed"]),
        "field": field,
        "anat": delivered_meta["anat"],
        "traits": delivered_meta["traits"],
        "roles": list(interchange.ROLES),
        "avascular_zone": {
            "outline_mm": ring[about_fovea].tolist() if len(ring) else None,
            "ring_outline_deg_mm": every_two,
            "smooth_outline_deg_mm": every_two,
            "moved_by_vessels": None,
        },
        "pathways": [
            {
                "key": int(unit["index"]),
                "vessel": int(unit["vessel"]),
                "kind": unit["pattern"],
                "widened": None,
                "x": float(unit["x"]),
                "y": float(unit["y"]),
                "flow_mm3_s": float(unit["flow_mm3_s"]),
            }
            for unit in delivered_meta["units"]
        ],
        "collecting_venules": [],
        "crossings": delivered_meta["crossings"],
        "removed": _removed(delivered_meta["growth"]["wiring"]),
        "flow": {
            "solved": solved,
            "note": ("the prototype's own solve of this field" if solved else "not solved"),
        },
        "parameters": {},
        "provenance": {"converted_from": name, "what": delivered_meta["what"]},
        "converted": {
            "from": name,
            "outline_mm": "the nodes of the saved pieces of the terminal ring in the "
            "order of their directions about the fovea; the prototype's description "
            "holds no such polygon, and where grown capillaries carry the role of the "
            "ring beside the laid chain, their nodes are among them",
            "declared_outline_mm": declared.tolist(),
            "stands_in": {
                "avascular_zone.smooth_outline_deg_mm": "the declared outline read every "
                "2 degrees, as ring_outline_deg_mm; the prototype's description does "
                "not hold the smooth contour"
            },
            "not_stated": [
                "pathways: widened",
                "collecting_venules",
                "removed.left_saved.places and removed.bare_terminals.left where "
                "something was left",
                "parameters",
            ],
        },
    }


def _read_as_line(polygon: np.ndarray) -> list[list[float]]:
    """A closed line about the fovea, given as points, read every 2 degrees: the radius
    in a direction is linear in the direction between the two points beside it."""
    angle = np.arctan2(polygon[:, 1], polygon[:, 0])
    order = np.argsort(angle)
    angle, radius = angle[order], np.hypot(polygon[order, 0], polygon[order, 1])
    degrees = np.arange(0, 360, interchange.OUTLINE_STEP_DEGREES)
    read = np.interp(np.radians(degrees), angle, radius, period=2 * np.pi)
    return [[int(d), float(r)] for d, r in zip(degrees, read)]


def _removed(wiring: dict[str, Any]) -> dict[str, Any]:
    """The record of the removal of dead branches and of the ties of bare terminals
    under the names of the format. The prototype did not record where what it left
    stands: a list of such places is empty where nothing was left and None otherwise."""
    removed: dict[str, Any] = {ours: wiring[theirs] for ours, theirs in _REMOVED.items()}
    removed["length_by_bed_mm"] = [float(wiring["by_bed_mm"][str(k)]) for k in BED_LABELS]
    left_built = wiring["left_standing_on_no_way_in_the_built_box"]
    removed["left_built"] = {"strands": left_built["vessels"], "length_mm": left_built["mm"]}
    left_saved = wiring["left_standing_on_no_way_in_what_is_saved"]
    removed["left_saved"] = {
        "pieces": left_saved["pieces"],
        "length_mm": left_saved["mm"],
        "by_bed_mm": [float(left_saved["by_bed"].get(str(k), 0.0)) for k in BED_LABELS],
        "places": None if left_saved["pieces"] else [],
    }
    ((shrink, smaller),) = wiring[
        "what_is_saved_decided_otherwise_with_a_box_smaller_by_mm"
    ].items()
    removed["smaller_box"] = {
        "shrink_mm": float(shrink),
        "pieces": smaller["pieces"],
        "length_mm": smaller["mm"],
    }
    removed["bare_terminals"] = {
        "terminals": wiring["tips_bare"],
        "tied": wiring["tips_tied"],
        "left": None if wiring["tips_left_bare"] else [],
    }
    return removed


def _layer_grid(layers: Any, field: dict[str, Any]) -> dict[str, np.ndarray]:
    """The surfaces of a layer model over a field and its margin, as a field of the
    package writes them: on whole multiples of the step of the format, the inner
    surface at 0."""
    step, half = interchange.GRID_STEP, field["side"] / 2 + field["margin"]
    axes = [
        step * np.arange(math.floor((at - half) / step), math.ceil((at + half) / step) + 1)
        for at in field["centre"]
    ]
    grid_x, grid_y = np.meshgrid(*axes)
    boundaries = layers.boundaries(grid_x, grid_y)
    grid = {"x": axes[0], "y": axes[1]}
    grid[interchange.SURFACES[0]] = np.zeros(grid_x.shape, np.float32)
    for name in interchange.SURFACES[1:]:
        grid[name] = boundaries[name].astype(np.float32)
    return grid


def finished_strands(nodes: pd.DataFrame, segments: pd.DataFrame) -> np.ndarray:
    """The strand of every piece of a network as the format defines it: the vessel
    between two junctions of the finished network, a junction being a node of a drawn
    vessel or a node at which other than two pieces that are not drawn meet. Strands
    are numbered from 0; a drawn piece has -1."""
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    drawn = np.isin(segments["role"].to_numpy(), interchange.TREE_ROLES)
    made = np.flatnonzero(~drawn)
    on_drawn = np.zeros(len(nodes), dtype=bool)
    on_drawn[a[drawn]] = on_drawn[b[drawn]] = True
    ends, piece = np.concatenate([a[made], b[made]]), np.concatenate([made, made])
    goes_on = (np.bincount(ends, minlength=len(nodes)) == 2) & ~on_drawn
    order = np.argsort(ends, kind="stable")
    # the two pieces at a node where a vessel goes on stand side by side in this order
    pairs = piece[order][goes_on[ends[order]]].reshape(-1, 2)
    joined = sparse.coo_matrix(
        (np.ones(len(pairs), np.int8), (pairs[:, 0], pairs[:, 1])),
        shape=(len(segments), len(segments)),
    )
    part = csgraph.connected_components(joined, directed=False)[1]
    strand = np.full(len(segments), -1, dtype=np.int64)
    strand[made] = np.unique(part[made], return_inverse=True)[1]
    return strand


@whatever_numpy_reports
def as_networks(
    directory: str | Path,
    seeds: Sequence[int] | None = None,
    say: Callable[[str], None] = print,
) -> list[Path]:
    """Write networks of the reference as networks of the exchange format into a
    directory and return the beginnings of the names of their files: of every seed
    (by default the eight eyes of the reference) the field of 3 mm, and of the eye
    that has one the field of 6 mm.

    The eye of a seed is the cached one where the reference caches it, and else the
    eye that the package grows of that seed with the numbers that the growth engine had
    then (``sources.GROWTH_PARAMETERS``). The layer grid of a network is that of
    the layer model of the package with the prototype's traits. Each network is
    solved as a field of the package is, with the pinned parameters and the blood flow
    that the prototype gave its eye. A file of the reference that is absent raises
    ``reference.sources.Missing``.
    """
    from reference import sources  # which imports this module

    out = Path(directory)
    params = capillaries.parameters(sources.pinned_parameters())
    written = []
    for seed in sources.EYES if seeds is None else seeds:
        if seed in sources.REFERENCE_EYES:
            state, table = sources.cached_eye(seed)
        else:
            say(f"eye {seed}: growing")
            state = plexus.run(seed, sources.GROWTH_PARAMETERS)
            table = network.vessel_network(state, seed)
        layers = sources.reference_layers(seed, state)
        fields = (
            (sources.FIELD, sources.WIDE_FIELD)
            if seed == sources.WIDE_EYE
            else (sources.FIELD,)
        )
        for field in fields:
            say(f"eye {seed}: {field}")
            nodes, segments, meta = as_format(
                sources.network_prefix(seed, field), state, table
            )
            (cx, cy), half = meta["field"]["centre"], meta["field"]["side"] / 2
            half += meta["field"]["margin"]
            blood = capillaries._solved(
                state["pts"],
                plexus.site_demand(state),
                table,
                layers.traits["blood_flow"] / 60.0,
                params,
                nodes,
                segments,
                (cx - half, cx + half, cy - half, cy + half),
            )
            speed = np.abs(blood.flow) / (np.pi * segments["radius"].to_numpy() ** 2)
            nodes = nodes.assign(pressure=blood.pressure)
            segments = segments.assign(flow=blood.flow, speed=speed)
            meta = {**meta, "flow": blood.record}
            prefix = out / f"eye{seed}_{field}"
            interchange.save(
                prefix, nodes, segments, meta, _layer_grid(layers, meta["field"])
            )
            written.append(prefix)
    return written


def main(arguments: Sequence[str] | None = None) -> None:
    """Write the networks of the reference as networks of the exchange format."""
    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("directory", type=Path, help="where the networks are written")
    parser.add_argument("seeds", type=int, nargs="*", help="the eyes; default: all eight")
    given = parser.parse_args(arguments)
    written = as_networks(given.directory, given.seeds or None)
    print(f"{len(written)} networks in {given.directory}")


if __name__ == "__main__":
    main()
