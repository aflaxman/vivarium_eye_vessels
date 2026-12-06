"""A network against the reference network of its eye, and a stage of a build against
what the prototype made at that stage.

:func:`compare` holds a network of the exchange format against a network that the
prototype saved, in six equalities:

- Q2, the same nodes: every node of one has exactly one node of the other within 1e-9 mm
  in (x, y, depth). Nodes are matched by their nearest neighbour, not by rounding, so
  that a last digit cannot break a match.
- Q3, the same pieces: every piece of one joins the matches of the two ends of a piece
  of the other, the ends in either order, and no two pieces have one match.
- Q4, the same lumens: radius within 1e-12 mm for every matched piece.
- Q5, the same labels: kind, bed and role, the role by the list that
  ``convert.ROLE_OF`` gives, and the same groups of pieces by pathway: two pieces that
  are not drawn share a pathway of one network exactly when they share one of the other.
- Q6, the same surfaces on the points of the layer grid, the same declared outline of
  the avascular zone, the nodes of the ring where the description says they are, and
  the same crossings of an artery and a vein with the same vessel on top.

Flow, speed and pressure, the strands, ``tree_node`` and ``tree_segment`` and the order
of the rows are not compared: the two differ in them by what they are. One difference
is allowed for and counted: the format saves a piece by its middle rounded to 1 nm and
the prototype by its middle as it is, so a piece whose middle lies within 1 nm of the
border of what is saved may be in one network alone. More than three such pieces are a
difference.

Q1, that the package grows the eye on which the reference network was built, is not a
matter of two networks and is held where the eye is grown.

:func:`compare_prototype` holds tables of the prototype's own form to Q2 to Q5: the
judge of a run of the prototype with functions of the package in the place of its own.

:func:`stage_difference` holds what one stage of a build made against a stage record.
A record (``reference.record_stages``) is one ``.npz`` file per eye: for every stage one
table, its columns under the names ``STAGE/COLUMN``, and under ``index`` a text that
lists the stages in their order with what each holds, the columns that are the place
of a row and the tolerances of the others. Rows are matched by their places and in no
other order.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from reference import convert
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import whatever_numpy_reports

NODE_TOLERANCE = 1e-9
RADIUS_TOLERANCE = 1e-12
BORDER = 1e-6
ALONE_AT_MOST = 3
# How many pieces that differ are written out.
SHOWN = 10
# How far a row of a stage may lie from its partner, in every number of its place, and a
# number of a row from that of its partner where the record names no other tolerance.
STAGE_PLACE_TOLERANCE = 1e-9
STAGE_TOLERANCE = 1e-9

RING = convert.FORMAT_ROLES.index("terminal ring")
# The boundaries that both layer files hold, by the name in the format and the name in
# the prototype's file: the prototype wrote Bruch's membrane as its z_rpe.
SHARED_SURFACES = {
    "z_nfl_gcl": "z_nfl_gcl",
    "z_gcl_ipl": "z_gcl_ipl",
    "z_ipl_inl": "z_ipl_inl",
    "z_inl_opl": "z_inl_opl",
    "z_opl_onl": "z_opl_onl",
    "z_bm": "z_rpe",
}


@dataclass(frozen=True)
class Equality:
    """One thing in which two networks are to agree: its name (Q2 to Q6), what it is,
    whether it holds (None: it was not compared) and what was found, in words."""

    name: str
    what: str
    holds: bool | None
    found: str


@dataclass(frozen=True)
class Report:
    """What a comparison found: its equalities in their order, and notes on what is
    allowed for or was seen beside them."""

    equalities: tuple[Equality, ...]
    notes: tuple[str, ...] = ()

    @property
    def equal(self) -> bool:
        """Whether every equality was compared and holds."""
        return all(equality.holds is True for equality in self.equalities)

    def holds(self, *names: str) -> bool:
        """Whether the equalities of these names (``"Q2"``; ``"Q6"`` for all of its
        parts) were compared and hold. A name that the report does not have raises
        ``ValueError``."""
        for name in names:
            if not any(equality.name.split()[0] == name for equality in self.equalities):
                raise ValueError(f"The comparison has no equality {name!r}.")
        return all(
            equality.holds is True
            for equality in self.equalities
            if equality.name.split()[0] in names
        )

    def __str__(self) -> str:
        said = {True: "holds", False: "DOES NOT HOLD", None: "not compared"}
        lines = [
            f"{equality.name}, {equality.what}: {said[equality.holds]}. {equality.found}"
            for equality in self.equalities
        ]
        return "\n".join(lines + list(self.notes))


@dataclass(frozen=True)
class _Network:
    """A network as plain arrays, whichever form its tables had: the place (x, y,
    depth) of every node; of every piece its two nodes, its radius, its kind, its bed,
    its role as the format numbers it and its pathway."""

    place: np.ndarray
    a: np.ndarray
    b: np.ndarray
    radius: np.ndarray
    kind: np.ndarray
    bed: np.ndarray
    role: np.ndarray
    pathway: np.ndarray

    def middle(self, pieces: np.ndarray) -> np.ndarray:
        """The middles of pieces: (n, 3)."""
        return 0.5 * (self.place[self.a[pieces]] + self.place[self.b[pieces]])


def _of_format(nodes: pd.DataFrame, segments: pd.DataFrame) -> _Network:
    """A network of the exchange format as plain arrays."""
    return _Network(
        place=nodes[["x", "y", "depth"]].to_numpy(dtype=float),
        a=segments["a"].to_numpy(np.int64),
        b=segments["b"].to_numpy(np.int64),
        radius=segments["radius"].to_numpy(dtype=float),
        kind=segments["kind"].to_numpy(np.int64),
        bed=segments["bed"].to_numpy(np.int64),
        role=segments["role"].to_numpy(np.int64),
        pathway=segments["pathway"].to_numpy(np.int64),
    )


def _of_prototype(nodes: pd.DataFrame, segments: pd.DataFrame) -> _Network:
    """A network in the prototype's own tables as plain arrays, its roles as the format
    numbers them and its units as pathways."""
    return _Network(
        place=nodes[["x", "y", "depth"]].to_numpy(dtype=float),
        a=segments["a"].to_numpy(np.int64),
        b=segments["b"].to_numpy(np.int64),
        radius=segments["radius"].to_numpy(dtype=float),
        kind=segments["kind"].to_numpy(np.int64),
        bed=segments["bed"].to_numpy(np.int64),
        role=convert.ROLE_OF[segments["role"].to_numpy()].astype(np.int64),
        pathway=segments["unit"].to_numpy(np.int64),
    )


@whatever_numpy_reports
def compare(
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    meta: dict[str, Any],
    layer_grid: dict[str, np.ndarray] | None,
    prefix: str | Path,
    outline: np.ndarray | None = None,
) -> Report:
    """A network of the exchange format against the network that the prototype saved
    under ``prefix``: the equalities Q2 to Q6, each with what was found and the first
    pieces that differ.

    ``outline`` is the declared outline of the avascular zone as the build has it, a
    polygon (n, 2), which the description of the format does not hold as a polygon.
    Without it, or without a layer grid, that part of Q6 is not compared, and the
    report is then not ``equal``.
    """
    reference_nodes, reference_segments, reference_meta = convert.delivered(prefix)
    mine = _of_format(nodes, segments)
    theirs = _of_prototype(reference_nodes, reference_segments)
    equalities, notes = _same_pieces(mine, theirs, reference_meta["field"])
    equalities.append(_same_surfaces(layer_grid, prefix))
    equalities.append(_same_outline(outline, reference_meta))
    equalities.append(_ring_where_it_is_said(mine, meta, reference_meta["field"]))
    equalities.append(_same_crossings(meta["crossings"], reference_meta["crossings"]))
    return Report(tuple(equalities), tuple(notes))


@whatever_numpy_reports
def compare_prototype(
    nodes: pd.DataFrame, segments: pd.DataFrame, prefix: str | Path
) -> Report:
    """Nodes and segments in the prototype's own form (what ``sources.substituted``
    returns) against the network that the prototype saved under ``prefix``: the
    equalities Q2 to Q5. A note says whether the tables are the saved ones bit for bit,
    rows and columns in their order."""
    reference_nodes, reference_segments, reference_meta = convert.delivered(prefix)
    equalities, notes = _same_pieces(
        _of_prototype(nodes, segments),
        _of_prototype(reference_nodes, reference_segments),
        reference_meta["field"],
    )
    identical = _same_bits(nodes, reference_nodes) and _same_bits(
        segments, reference_segments
    )
    notes.append(
        "The tables are the saved tables bit for bit."
        if identical
        else "The tables are not the saved tables bit for bit."
    )
    return Report(tuple(equalities), tuple(notes))


def _same_bits(table: pd.DataFrame, other: pd.DataFrame) -> bool:
    """Whether two tables have the same columns of the same types with the same bytes."""
    return (
        list(table.columns) == list(other.columns)
        and len(table) == len(other)
        and all(table[name].dtype == other[name].dtype for name in table.columns)
        and all(
            table[name].to_numpy().tobytes() == other[name].to_numpy().tobytes()
            for name in table.columns
        )
    )


# ----------------------------------------------------------------------------
# Q2 to Q5
# ----------------------------------------------------------------------------
def _same_pieces(
    mine: _Network, theirs: _Network, field: dict[str, Any]
) -> tuple[list[Equality], list[str]]:
    """The equalities Q2 to Q5 of two networks, and a note on the pieces that are in one
    of them alone at the border of what is saved (``field``: centre, side, margin)."""
    partner, crowded = _partners(mine.place, theirs.place)
    taken = np.bincount(partner[partner >= 0], minlength=len(theirs.place))

    # every piece of mine as the pair of the partners of its ends, and that pair among
    # the pieces of theirs
    count = len(theirs.place)
    pair_of_theirs = np.minimum(theirs.a, theirs.b) * count + np.maximum(theirs.a, theirs.b)
    order = np.argsort(pair_of_theirs, kind="stable")
    end_a, end_b = partner[mine.a], partner[mine.b]
    joined = (end_a >= 0) & (end_b >= 0)
    pair = np.where(joined, np.minimum(end_a, end_b) * count + np.maximum(end_a, end_b), -1)
    match = np.full(len(pair), -1, dtype=np.int64)
    if len(order):
        position = np.minimum(np.searchsorted(pair_of_theirs[order], pair), len(order) - 1)
        found = joined & (pair_of_theirs[order][position] == pair)
        match[found] = order[position[found]]
    matched = np.flatnonzero(match >= 0)
    hits = np.bincount(match[matched], minlength=len(theirs.a))

    # what is in one network alone, and what of it the border of the square explains
    alone_mine, alone_theirs = np.flatnonzero(match < 0), np.flatnonzero(hits == 0)
    at_border_mine = _at_border(mine, alone_mine, field)
    at_border_theirs = _at_border(theirs, alone_theirs, field)
    allowed = int(at_border_mine.sum() + at_border_theirs.sum())
    lone_mine, lone_theirs = alone_mine[~at_border_mine], alone_theirs[~at_border_theirs]
    loose_mine = _unexplained_nodes(mine, partner < 0, lone_mine)
    loose_theirs = _unexplained_nodes(theirs, taken == 0, lone_theirs)
    shared = np.flatnonzero(taken > 1)

    nodes_hold = not (len(loose_mine) or len(loose_theirs) or len(shared) or crowded.any())
    said = [f"{len(mine.place)} nodes against {len(theirs.place)} of the reference."]
    for network, loose, whose in (
        (mine, loose_mine, "this network"),
        (theirs, loose_theirs, "the reference"),
    ):
        if len(loose):
            first = loose[_first_by_place(network.place[loose])]
            said.append(
                f"{len(loose)} nodes of {whose} have no node of the other within "
                f"{NODE_TOLERANCE} mm; the first, in the order of (x, y, depth), at "
                f"{_place(network.place[first])}."
            )
    if len(shared):
        first = shared[_first_by_place(theirs.place[shared])]
        said.append(
            f"{len(shared)} nodes of the reference have several nodes of this network "
            f"within {NODE_TOLERANCE} mm; the first at {_place(theirs.place[first])}."
        )
    if crowded.any():
        several = np.flatnonzero(crowded)
        first = several[_first_by_place(mine.place[several])]
        said.append(
            f"{len(several)} nodes of this network have several nodes of the reference "
            f"within {NODE_TOLERANCE} mm; the first at {_place(mine.place[first])}."
        )
    equalities = [Equality("Q2", "the same nodes", nodes_hold, " ".join(said))]

    doubled = np.flatnonzero(hits > 1)
    pieces_hold = not (
        len(lone_mine) or len(lone_theirs) or len(doubled) or allowed > ALONE_AT_MOST
    )
    said = [f"{len(mine.a)} pieces against {len(theirs.a)} of the reference."]
    for network, lone, whose in (
        (mine, lone_mine, "this network"),
        (theirs, lone_theirs, "the reference"),
    ):
        if len(lone):
            said.append(
                f"{len(lone)} pieces of {whose} alone: {_by_bed_and_role(network, lone)}"
            )
    if len(doubled):
        said.append(
            f"{len(doubled)} pieces of the reference are matched by several pieces of this "
            f"network; the first: {_piece(theirs, doubled[:1])}"
        )
    if allowed > ALONE_AT_MOST:
        said.append(
            f"{allowed} pieces are in one network alone within {BORDER} mm of the border "
            f"of what is saved; {ALONE_AT_MOST} are allowed for."
        )
    equalities.append(Equality("Q3", "the same pieces", pieces_hold, " ".join(said)))

    ours, other = matched, match[matched]
    wide = np.abs(mine.radius[ours] - theirs.radius[other]) > RADIUS_TOLERANCE
    said = [f"{len(ours)} matched pieces."]
    if wide.any():
        said.append(
            f"{int(wide.sum())} differ in their radius by more than {RADIUS_TOLERANCE} mm. "
            + _both_values(mine, theirs, ours[wide], other[wide], ("radius",))
        )
    equalities.append(Equality("Q4", "the same lumens", not wide.any(), " ".join(said)))

    said = []
    unlike = np.zeros(len(ours), dtype=bool)
    for label in ("kind", "bed", "role"):
        differs = getattr(mine, label)[ours] != getattr(theirs, label)[other]
        if differs.any():
            said.append(f"{int(differs.sum())} matched pieces differ in their {label}.")
        unlike |= differs
    if unlike.any():
        said.append(
            _both_values(mine, theirs, ours[unlike], other[unlike], ("kind", "bed", "role"))
        )
    grouped = _same_groups(mine, theirs, ours, other)
    if grouped:
        said.append(grouped)
    labels_hold = not (unlike.any() or grouped)
    said = said or ["Kind, bed, role and the groups by pathway agree on every matched piece."]
    equalities.append(Equality("Q5", "the same labels", labels_hold, " ".join(said)))

    notes = []
    if allowed:
        notes.append(
            f"{allowed} pieces are in one network alone within {BORDER} mm of the border "
            f"of what is saved ({int(at_border_mine.sum())} of this network, "
            f"{int(at_border_theirs.sum())} of the reference): allowed for."
        )
    return equalities, notes


def _partners(mine: np.ndarray, theirs: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """For every place of ``mine`` the nearest place of ``theirs`` within the tolerance
    of a node (-1: none), and whether a second one lies within it as well."""
    if len(mine) == 0 or len(theirs) == 0:
        return np.full(len(mine), -1, dtype=np.int64), np.zeros(len(mine), dtype=bool)
    distance, index = cKDTree(theirs).query(mine, k=2, distance_upper_bound=NODE_TOLERANCE)
    partner = np.where(np.isfinite(distance[:, 0]), index[:, 0], -1).astype(np.int64)
    return partner, np.isfinite(distance[:, 1])


def _at_border(network: _Network, pieces: np.ndarray, field: dict[str, Any]) -> np.ndarray:
    """Which of the pieces have their middle within 1 nm of the border of the square of
    field and margin: where two rules of saving can differ."""
    half = field["side"] / 2 + field["margin"]
    middle = network.middle(pieces)[:, :2]
    from_border = np.abs(np.abs(middle - np.asarray(field["centre"], dtype=float)) - half)
    return (from_border <= BORDER).any(axis=1)


def _unexplained_nodes(
    network: _Network, without_partner: np.ndarray, lone_pieces: np.ndarray
) -> np.ndarray:
    """The nodes without a partner that a piece at the border does not explain: those
    that are an end of a piece that is alone elsewhere, or of no piece."""
    on_lone = np.zeros(len(network.place), dtype=bool)
    on_lone[network.a[lone_pieces]] = True
    on_lone[network.b[lone_pieces]] = True
    used = np.zeros(len(network.place), dtype=bool)
    used[network.a] = True
    used[network.b] = True
    return np.flatnonzero(without_partner & (on_lone | ~used))


def _first_by_place(places: np.ndarray) -> int:
    """Which of the places comes first in the order of its numbers."""
    return int(np.lexsort(places.T[::-1])[0])


def _place(place: np.ndarray) -> str:
    """A place as text, every digit of it."""
    return "(" + ", ".join(repr(float(value)) for value in place) + ")"


def _label(network: _Network, piece: int) -> str:
    """Bed and role of a piece, in words."""
    role = int(network.role[piece])
    name = convert.FORMAT_ROLES[role] if 0 <= role < len(convert.FORMAT_ROLES) else "?"
    return f"bed {int(network.bed[piece])}, role {role} ({name})"


def _piece(network: _Network, pieces: np.ndarray) -> str:
    """The first of the pieces in the order of the places of their middles, in words."""
    first = pieces[_first_by_place(network.middle(pieces))]
    return f"at {_place(network.middle(np.array([first]))[0])}, {_label(network, first)}."


def _by_bed_and_role(network: _Network, pieces: np.ndarray) -> str:
    """Pieces counted by bed and role, the first in the order of (x, y, depth) and the
    nearest to the fovea, in words."""
    labels = np.column_stack([network.bed[pieces], network.role[pieces]])
    kinds, counts = np.unique(labels, axis=0, return_counts=True)
    counted = ", ".join(
        f"{count} of bed {bed}, role {role}" for (bed, role), count in zip(kinds, counts)
    )
    middle = network.middle(pieces)
    nearest = pieces[int(np.argmin(np.hypot(middle[:, 0], middle[:, 1])))]
    return (
        f"{counted}. The first, in the order of (x, y, depth) of its middle, "
        f"{_piece(network, pieces)} The nearest to the fovea "
        f"{_piece(network, np.array([nearest]))}"
    )


def _both_values(
    mine: _Network,
    theirs: _Network,
    ours: np.ndarray,
    other: np.ndarray,
    labels: tuple[str, ...],
) -> str:
    """The first pieces of those that differ, in the order of the places of their
    middles, each with its values in this network and in the reference."""
    order = np.lexsort(mine.middle(ours).T[::-1])[:SHOWN]
    shown = []
    for k in order:
        values = ", ".join(
            f"{label} {_value(getattr(mine, label)[ours[k]])} against "
            f"{_value(getattr(theirs, label)[other[k]])}"
            for label in labels
        )
        shown.append(f"at {_place(mine.middle(ours[k : k + 1])[0])}: {values}")
    return (
        f"The first {len(order)}, this network against the reference: "
        + "; ".join(shown)
        + "."
    )


def _same_groups(
    mine: _Network, theirs: _Network, ours: np.ndarray, other: np.ndarray
) -> str:
    """What keeps the pathways of two networks from cutting their matched pieces that
    are not drawn into the same groups, in words; nothing if they do."""
    free = theirs.role[other] > 1
    ours, other = ours[free], other[free]
    here, there = mine.pathway[ours], theirs.pathway[other]
    one_sided = (here >= 0) != (there >= 0)
    if one_sided.any():
        return (
            f"{int(one_sided.sum())} matched pieces have a pathway in one network and "
            f"none in the other; the first {_piece(mine, ours[one_sided])}"
        )
    both = here >= 0
    ours, names = ours[both], (here[both], there[both])
    pairs = np.unique(np.column_stack(names), axis=0)
    for column, whose, of_other in (
        (0, "this network", "the reference"),
        (1, "the reference", "this network"),
    ):
        pathways, counts = np.unique(pairs[:, column], return_counts=True)
        if (counts > 1).any():
            split = ours[names[column] == pathways[counts > 1][0]]
            return (
                f"{int((counts > 1).sum())} pathways of {whose} are several pathways of "
                f"{of_other}; a piece of the first {_piece(mine, split)}"
            )
    return ""


# ----------------------------------------------------------------------------
# Q6
# ----------------------------------------------------------------------------
def _same_surfaces(layer_grid: dict[str, np.ndarray] | None, prefix: str | Path) -> Equality:
    """Q6 for the surfaces: every point of the layer grid has a point of the prototype's
    layer file within 1e-9 mm, and the boundaries that both hold agree there to the
    precision of the 32-bit numbers in which both hold them."""
    name, what = "Q6 surfaces", "the same surfaces on the points of the layer grid"
    if layer_grid is None:
        return Equality(name, what, None, "No layer grid was given.")
    with np.load(f"{prefix}_layers.npz", allow_pickle=False) as file:
        reference = {key: file[key] for key in file.files}
    index = {}
    for axis in ("x", "y"):
        ours, theirs = layer_grid[axis], reference[axis]
        nearest = np.clip(np.searchsorted(theirs, ours), 1, len(theirs) - 1)
        nearest -= np.abs(ours - theirs[nearest - 1]) < np.abs(ours - theirs[nearest])
        off = np.abs(ours - theirs[nearest]) > NODE_TOLERANCE
        if off.any():
            return Equality(
                name,
                what,
                False,
                f"{int(off.sum())} of the {len(ours)} {axis} of the layer grid have no {axis} "
                f"of the reference within {NODE_TOLERANCE} mm; the first is "
                f"{_value(ours[off][0])}.",
            )
        index[axis] = nearest
    said = []
    for ours_name, theirs_name in SHARED_SURFACES.items():
        ours = layer_grid[ours_name]
        theirs = reference[theirs_name][np.ix_(index["y"], index["x"])]
        last_place = np.spacing(np.maximum(np.abs(ours), np.abs(theirs)).astype(np.float32))
        apart = np.abs(ours.astype(float) - theirs.astype(float)) > last_place
        if apart.any():
            j, i = np.argwhere(apart)[0]
            said.append(
                f"{ours_name} differs from the reference's {theirs_name} at "
                f"{int(apart.sum())} grid points, first at x = {_value(layer_grid['x'][i])}, "
                f"y = {_value(layer_grid['y'][j])}: {_value(ours[j, i])} against "
                f"{_value(theirs[j, i])}."
            )
    points = len(layer_grid["x"]) * len(layer_grid["y"])
    found = " ".join(said) or f"{len(SHARED_SURFACES)} boundaries on {points} grid points."
    return Equality(name, what, not said, found)


def _same_outline(outline: np.ndarray | None, reference_meta: dict[str, Any]) -> Equality:
    """Q6 for the declared outline of the avascular zone: point for point within 1e-9 mm
    of the outline of the prototype's description."""
    name, what = "Q6 outline", "the same declared outline of the avascular zone"
    if outline is None:
        return Equality(name, what, None, "No declared outline was given.")
    ours = np.asarray(outline, dtype=float)
    theirs = np.asarray(reference_meta["avascular_zone_outline_mm"], dtype=float)
    if ours.shape != theirs.shape:
        return Equality(
            name, what, False, f"{len(ours)} points against {len(theirs)} of the reference."
        )
    apart = np.hypot(*(ours - theirs).T) > NODE_TOLERANCE
    if apart.any():
        k = int(np.flatnonzero(apart)[0])
        return Equality(
            name,
            what,
            False,
            f"{int(apart.sum())} of {len(ours)} points lie more than {NODE_TOLERANCE} mm from "
            f"their point of the reference; the first is point {k}: {_place(ours[k])} "
            f"against {_place(theirs[k])}.",
        )
    return Equality(name, what, True, f"{len(ours)} points.")


def _ring_where_it_is_said(
    mine: _Network, meta: dict[str, Any], field: dict[str, Any]
) -> Equality:
    """Q6 for the label of the zone in the description: every point of ``outline_mm``
    that lies in what is saved is a node of a piece of the terminal ring."""
    name, what = "Q6 ring", "the nodes of the ring where the description has them"
    listed = meta["avascular_zone"]["outline_mm"]
    ring = np.flatnonzero(mine.role == RING)
    if listed is None:
        holds = len(ring) == 0
        found = "The description has no polygon" + (
            "." if holds else f", and the network has {len(ring)} pieces of the ring."
        )
        return Equality(name, what, holds, found)
    points = np.asarray(listed, dtype=float)
    half = field["side"] / 2 + field["margin"]
    inside = (np.abs(points - np.asarray(field["centre"], dtype=float)) <= half).all(axis=1)
    nodes = np.unique(np.concatenate([mine.a[ring], mine.b[ring]]))
    if len(nodes) == 0:
        apart = inside.copy()
    else:
        distance, _ = cKDTree(mine.place[nodes, :2]).query(points)
        apart = inside & (distance > NODE_TOLERANCE)
    said = f"{len(points)} points, {int(inside.sum())} of them in what is saved."
    if apart.any():
        k = int(np.flatnonzero(apart)[0])
        said += (
            f" {int(apart.sum())} of these are no node of a piece of the ring; the first "
            f"is point {k} at {_place(points[k])}."
        )
    return Equality(name, what, not apart.any(), said)


def _same_crossings(ours: list[dict[str, Any]], theirs: list[dict[str, Any]]) -> Equality:
    """Q6 for the crossings of an artery and a vein: the same places, within 1e-9 mm,
    with the same vessel on top."""
    name, what = "Q6 crossings", "the same crossings with the same vessel on top"
    here = np.array([[c["x"], c["y"]] for c in ours], dtype=float).reshape(-1, 2)
    there = np.array([[c["x"], c["y"]] for c in theirs], dtype=float).reshape(-1, 2)
    partner, crowded = _partners(here, there)
    taken = np.bincount(partner[partner >= 0], minlength=len(there))
    said = [f"{len(here)} crossings against {len(there)} of the reference."]
    lone = np.flatnonzero((partner < 0) | crowded)
    if len(lone):
        first = lone[_first_by_place(here[lone])]
        said.append(
            f"{len(lone)} have not one crossing of the reference within {NODE_TOLERANCE} "
            f"mm; the first at {_place(here[first])}."
        )
    unmatched = np.flatnonzero(taken != 1)
    if len(unmatched):
        first = unmatched[_first_by_place(there[unmatched])]
        said.append(
            f"{len(unmatched)} crossings of the reference are not matched once; the "
            f"first at {_place(there[first])}."
        )
    matched = np.flatnonzero(partner >= 0)
    on_top = np.array([bool(c["artery_on_top"]) for c in ours], dtype=bool)
    on_top_there = np.array([bool(c["artery_on_top"]) for c in theirs], dtype=bool)
    other_way = matched[on_top[matched] != on_top_there[partner[matched]]]
    if len(other_way):
        first = other_way[_first_by_place(here[other_way])]
        said.append(
            f"{len(other_way)} have the other vessel on top; the first at "
            f"{_place(here[first])}."
        )
    holds = not (len(lone) or len(unmatched) or len(other_way))
    return Equality(name, what, holds, " ".join(said))


# ----------------------------------------------------------------------------
# stage records
# ----------------------------------------------------------------------------
def stages(record: str | Path) -> list[dict[str, Any]]:
    """The stages of a record in their order: for each its ``name``, ``what`` it holds,
    its ``columns`` with their types, those of them that are the ``place`` of a row,
    the ``tolerance`` of every other column that is not held to the usual one, and for
    a table of pieces whose direction says nothing the columns of their two ``ends``."""
    with np.load(record, allow_pickle=False) as file:
        return list(json.loads(str(file["index"][()])))


def stage_table(record: str | Path, name: str) -> dict[str, np.ndarray]:
    """The table of one stage of a record: its columns by their names."""
    listed = {entry["name"]: entry for entry in stages(record)}
    if name not in listed:
        raise ValueError(f"The record {record} has no stage {name!r}; it has {list(listed)}.")
    with np.load(record, allow_pickle=False) as file:
        return {column: file[f"{name}/{column}"] for column in listed[name]["columns"]}


def as_recorded(table: dict[str, np.ndarray], entry: dict[str, Any]) -> dict[str, np.ndarray]:
    """The table of a stage as a record holds it: the columns of the stage, the two
    ends of a piece whose direction says nothing with the smaller one first, and the
    rows in the order of their places and then of their other columns, so that the
    order in which a build made them has no part in it."""
    table = {name: np.asarray(table[name]) for name in entry["columns"]}
    if entry.get("ends"):
        table = _ends_in_order(table, entry["ends"])
    keys = [name for name in entry["columns"] if name not in entry["place"]]
    order = np.lexsort(tuple(table[name] for name in reversed(list(entry["place"]) + keys)))
    return {name: column[order] for name, column in table.items()}


def _ends_in_order(
    table: dict[str, np.ndarray], ends: list[list[str]]
) -> dict[str, np.ndarray]:
    """The table with the two ends of every piece exchanged where the second is the
    smaller: in the first number of its place that differs between the two by more than
    the tolerance of a place, so that a last digit does not decide which end is first."""
    first = np.column_stack([table[name] for name in ends[0]]).astype(float)
    second = np.column_stack([table[name] for name in ends[1]]).astype(float)
    exchange = np.zeros(len(first), dtype=bool)
    undecided = np.ones(len(first), dtype=bool)
    for k in range(first.shape[1]):
        apart = np.abs(first[:, k] - second[:, k]) > STAGE_PLACE_TOLERANCE
        exchange |= undecided & apart & (second[:, k] < first[:, k])
        undecided &= ~apart
    ordered = dict(table)
    for one, other in zip(ends[0], ends[1]):
        ordered[one] = np.where(exchange, table[other], table[one])
        ordered[other] = np.where(exchange, table[one], table[other])
    return ordered


@whatever_numpy_reports
def stage_difference(record: str | Path, stage: str, **arrays: np.ndarray) -> str | None:
    """What keeps the given table from being the table of a stage of a record, in
    words; None if it is that table.

    ``arrays`` are the columns of the table that a build made at the stage, under the
    names of the record (``stages`` lists them), one value per row each and in any
    order of the rows. A row is matched with the row of the record whose place lies
    within 1e-9 mm of its own in every number of it; where several rows stand at one
    place, by their other columns. The other columns then have to agree: whole numbers,
    names, truth values and text exactly, other numbers within the tolerance that the
    record names for the column, or 1e-9. The text names the first row, in the order of
    its place, that has no partner or differs, with every column of it.
    """
    listed = {entry["name"]: entry for entry in stages(record)}
    if stage not in listed:
        raise ValueError(
            f"The record {record} has no stage {stage!r}; it has {list(listed)}."
        )
    entry = listed[stage]
    title = f"Stage {stage!r} ({entry['what']})"
    missing = [name for name in entry["columns"] if name not in arrays]
    unknown = [name for name in arrays if name not in entry["columns"]]
    if missing or unknown:
        return (
            f"{title}: its columns are {list(entry['columns'])}; {missing} were not given, "
            f"and {unknown} are none of them."
        )
    theirs = stage_table(record, stage)
    ours = {name: np.asarray(arrays[name]) for name in entry["columns"]}
    shapes = {name: column.shape for name, column in ours.items()}
    if any(len(shape) != 1 for shape in shapes.values()) or len(set(shapes.values())) > 1:
        return f"{title}: the columns given are not one value per row each: {shapes}."
    for name in entry["columns"]:
        if _family(ours[name]) != _family(theirs[name]):
            return (
                f"{title}: column {name!r} is {_family(theirs[name])} in the record and "
                f"{_family(ours[name])} as given."
            )
    theirs, ours = as_recorded(theirs, entry), as_recorded(ours, entry)
    place = list(entry["place"])
    count, given = len(theirs[place[0]]), len(ours[place[0]])
    counted = f"{count} rows in the record and {given} given"

    partner = _rows_matched(theirs, ours, entry)
    lone = np.flatnonzero(partner < 0)
    if len(lone):
        return (
            f"{title}: {counted}. {len(lone)} rows of the record have no partner among "
            f"the rows given; the first, in the order of its place: {_row(theirs, lone[0])}."
        )
    taken = np.zeros(given, dtype=bool)
    taken[partner] = True
    if not taken.all():
        extra = np.flatnonzero(~taken)
        return (
            f"{title}: {counted}. {len(extra)} of the rows given are no rows of the "
            f"record; the first, in the order of its place: {_row(ours, extra[0])}."
        )
    differs = np.zeros(count, dtype=bool)
    for name in entry["columns"]:
        if name not in place:
            differs |= ~_agree(theirs[name], ours[name][partner], _tolerance(entry, name))
    if differs.any():
        k = int(np.flatnonzero(differs)[0])
        return (
            f"{title}: {counted}. {int(differs.sum())} rows differ from their partners; the "
            f"first, in the order of its place: {_row(theirs, k)} in the record and "
            f"{_row(ours, int(partner[k]))} as given."
        )
    return None


def _family(column: np.ndarray) -> str:
    """What kind of values a column holds, as far as two columns have to share it."""
    kind = column.dtype.kind
    return {
        "f": "numbers",
        "i": "whole numbers",
        "u": "whole numbers",
        "b": "truth values",
    }.get(kind, "text" if kind in "US" else f"of the type {column.dtype}")


def _tolerance(entry: dict[str, Any], name: str) -> float:
    """How far a number of a column may be from that of its partner."""
    return float(entry.get("tolerance", {}).get(name, STAGE_TOLERANCE))


def _agree(theirs: np.ndarray, ours: np.ndarray, tolerance: float) -> np.ndarray:
    """Which values of two columns agree: numbers within the tolerance, a NaN with a NaN
    and an infinity with the same infinity; everything else exactly."""
    if theirs.dtype.kind != "f":
        return theirs == ours
    near = np.abs(theirs - ours) <= tolerance
    return near | (theirs == ours) | (np.isnan(theirs) & np.isnan(ours))


def _rows_matched(
    theirs: dict[str, np.ndarray], ours: dict[str, np.ndarray], entry: dict[str, Any]
) -> np.ndarray:
    """For every row of the record the row given that is its partner, -1 for none. No
    row given is the partner of two. Both tables are as a record holds them."""
    place = list(entry["place"])
    others = [name for name in entry["columns"] if name not in place]
    here = np.column_stack([theirs[name] for name in place]).astype(float)
    there = np.column_stack([ours[name] for name in place]).astype(float)
    partner = np.full(len(here), -1, dtype=np.int64)
    if len(here) == 0 or len(there) == 0:
        return partner
    # two tables that are one stand in one order: row by row
    if len(here) == len(there) and (np.abs(here - there) <= STAGE_PLACE_TOLERANCE).all():
        if all(
            _agree(theirs[name], ours[name], _tolerance(entry, name)).all() for name in others
        ):
            return np.arange(len(here))
    tree = cKDTree(there)
    distance, index = tree.query(
        here, k=2, p=np.inf, distance_upper_bound=STAGE_PLACE_TOLERANCE
    )
    single = np.isfinite(distance[:, 0]) & ~np.isfinite(distance[:, 1])
    partner[single] = index[single, 0]
    claims = np.bincount(partner[single], minlength=len(there))
    # a row that stands alone at its place has its partner there; where several rows of
    # either table stand at one place, their other columns say which is whose
    contested = np.isfinite(distance[:, 1]) | (single & (claims[np.maximum(partner, 0)] > 1))
    partner[contested] = -1
    taken = np.zeros(len(there), dtype=bool)
    taken[partner[partner >= 0]] = True
    # first the rows that have a row like them at their place, then the others, so that
    # a row that differs does not take the partner of a row that does not
    for alike_only in (True, False):
        for row in np.flatnonzero(contested & (partner < 0)):
            near = tree.query_ball_point(here[row], STAGE_PLACE_TOLERANCE, p=np.inf)
            free = [k for k in sorted(near) if not taken[k]]
            if alike_only:
                free = [k for k in free if _alike(theirs, row, ours, k, others, entry)]
            if free:
                partner[row] = free[0]
                taken[free[0]] = True
    return partner


def _alike(
    theirs: dict[str, np.ndarray],
    row: int,
    ours: dict[str, np.ndarray],
    other: int,
    columns: list[str],
    entry: dict[str, Any],
) -> bool:
    """Whether a row of one table and a row of another agree in the named columns."""
    return all(
        _agree(
            theirs[name][row : row + 1],
            ours[name][other : other + 1],
            _tolerance(entry, name),
        )[0]
        for name in columns
    )


def _row(table: dict[str, np.ndarray], row: int) -> str:
    """One row of a stage as text: every column with its value."""
    return ", ".join(f"{name} = {_value(column[row])}" for name, column in table.items())


def _value(value: Any) -> str:
    """A value of a table as text: a number with every digit of it."""
    if isinstance(value, (np.floating, float)):
        return repr(float(value))
    if isinstance(value, (np.integer, int)) and not isinstance(value, (bool, np.bool_)):
        return str(int(value))
    return str(value)
