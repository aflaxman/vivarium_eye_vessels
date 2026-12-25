"""What the capillary beds read of an eye in one box: the drawn vessels in pieces, with
depth, crossings and sleeves, and the fields of the three beds.

Small trees are drawn by hand, so that every piece, every crossing and every sleeve is
known before the module is asked, and one eye is grown on a coarse plexus for what holds
of any eye. The rules are stated here a second time, from the layer model, the noises of
the tissue and the nearest drawn node found by going through all of them, and the module
is held to that statement. The boxes are not square about the origin, so that a box read
in another order than x0, x1, y0, y1 is another box and fails.
"""

import ast
import copy
import functools
import math
import random
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    bed_params,
    fields,
    geometry,
    network,
    plexus,
    tissue,
    wiring,
)
from vivarium_eye_vessels.retina.layers import Layers
from vivarium_eye_vessels.retina.tissue import Box

SEED = 11
KEY = tissue.seed_key(SEED)
# mm between tissue sites: about a quarter of the sites of the default plexus
COARSE_PLEXUS = {"h": 0.4, "h_macula": 0.3, "h_coarse": 1.0}
P = bed_params.PARAMS
# The plans of this file are made of the node table as it is, every row of it drawn,
# whatever the default of ``stems`` is: the trees drawn by hand and what is pinned of
# the seed were laid out and measured on that rule. What kept segments and stems make
# of a node table is held in ``test_retina_drawn_table.py``, and fields that are built
# with them in the tests of a field.
EVERY_ROW = {"stems": 0}
UM = 1e-3

# The boxes of the grown eye, x0, x1, y0, y1 in mm: about the fovea; inside that one and
# to one side of the fovea; and about the nerve head, far from the fovea.
FOVEA: Box = (-1.6, 1.6, -1.6, 1.6)
SKEW: Box = (-1.0, 0.6, 0.2, 1.4)
NERVE_HEAD: Box = (2.0, 6.5, -1.5, 2.5)
# A box that holds the one about the fovea with all that a node there reads.
WIDE: Box = (-2.9, 2.9, -2.9, 2.9)
# Numbers of the rules, stated a second time (mm).
BEYOND_THE_BOX, PAD, NEUTRAL = 0.25, 0.08, 0.75
EDGE_SPACINGS = {2: 0.040, 3: 0.042}
PITCH = 0.020

Rows = dict[str, tuple[str | None, float, float, float, int]]

# Trees drawn by hand, by the names of their rows: parent, x and y (mm), lumen (um) and
# vessel type. They stand temporal and superior, far from fovea and disc, where the
# retina is thin and nothing of the fovea acts.
#
# An artery of 24 um that a vein of 20 um crosses at (-6.0, 3.0).
CROSSING: Rows = {
    "a0": (None, -6.30, 3.00, 24.0, ARTERY),
    "a1": ("a0", -6.20, 3.00, 24.0, ARTERY),
    "a2": ("a1", -6.10, 3.00, 24.0, ARTERY),
    "a3": ("a2", -5.95, 3.00, 24.0, ARTERY),
    "a4": ("a3", -5.80, 3.00, 24.0, ARTERY),
    "a5": ("a4", -5.70, 3.00, 24.0, ARTERY),
    "v0": (None, -6.00, 2.70, 20.0, VEIN),
    "v1": ("v0", -6.00, 2.85, 20.0, VEIN),
    "v2": ("v1", -6.00, 3.05, 20.0, VEIN),
    "v3": ("v2", -6.00, 3.30, 20.0, VEIN),
}
# The same rows in an order in which a row may stand before its parent, as in the node
# table of a grown eye.
CROSSING_MIXED = "a3 v2 a0 a5 v0 a1 v3 a4 a2 v1".split()
CROSSING_BOX: Box = (-6.6, -5.4, 2.5, 3.5)
# An arterial trunk that narrows and forks into two twigs, and a vein beside it. The
# segment of a row has the lumen of the row.
SLEEVES: Rows = {
    "root": (None, -7.00, 3.00, 40.0, ARTERY),
    "wide": ("root", -6.80, 3.00, 30.0, ARTERY),
    "half": ("wide", -6.60, 3.00, 16.0, ARTERY),
    "thin": ("half", -6.40, 3.00, 12.0, ARTERY),
    "fork": ("thin", -6.20, 3.00, 30.0, ARTERY),
    "up_1": ("fork", -6.10, 3.20, 22.0, ARTERY),
    "up_2": ("up_1", -6.00, 3.40, 17.5, ARTERY),
    "up_3": ("up_2", -5.90, 3.60, 15.0, ARTERY),
    "down_1": ("fork", -6.10, 2.80, 20.0, ARTERY),
    "down_2": ("down_1", -6.00, 2.60, 13.0, ARTERY),
    "vein_0": (None, -7.00, 2.00, 40.0, VEIN),
    "vein_1": ("vein_0", -6.50, 2.00, 40.0, VEIN),
    "vein_2": ("vein_1", -6.00, 2.00, 30.0, VEIN),
}
SLEEVES_BOX: Box = (-7.3, -5.6, 1.7, 3.9)
# An artery and a vein side by side, 0.2 mm apart.
PAIR: Rows = {
    "a0": (None, -6.10, 2.50, 30.0, ARTERY),
    "a1": ("a0", -6.10, 3.50, 30.0, ARTERY),
    "v0": (None, -5.90, 2.50, 30.0, VEIN),
    "v1": ("v0", -5.90, 3.50, 30.0, VEIN),
}
PAIR_BOX: Box = (-6.6, -5.4, 2.6, 3.4)

# The drawn vessels and the fields of SEED on the coarse plexus as this version makes
# them, in the box FOVEA (held_of_a_box): the counts of the drawn vessels, of the places of
# a grid that each bed may not enter and of those in a sleeve; the sums of the depths and of
# the sleeve numbers (mm); at three places the length asked of each bed (mm per mm^2), its
# axis (x, y, coherence) and the depth of the superficial and of the deep sheet (mm); and
# the depth of four nodes of a strand of the intermediate bed (mm). A change that is not
# meant to alter the beds leaves them; one that is meant to measures them again.
THE_FIELDS_OF_THE_SEED: dict[str, Any] = dict(
    nodes=8792,
    pieces=8734,
    crossings=104,
    artery_on_top=82,
    with_a_sleeve=2135,
    on_a_twig=5292,
    barred=(1703, 315, 472),
    in_a_sleeve=1422,
    depth=277.538199515,
    sleeve=69.5564146273,
    length=(
        (13.80444837, 18.9095427371, 22.7217554276),
        (11.1033344268, 20.2415552387, 21.0941936207),
        (9.70954588901, 18.2202588489, 18.8248107453),
    ),
    axis=(
        (
            (0.888211469286, 0.363892708845, 0.999763295493),
            (0.459434854826, -0.931440871151, 0.0217566767907),
            (0.137710766392, 0.917963544696, 0.695986735556),
        ),
        (
            (0.277134362218, 0.382357297342, 0.960482277584),
            (-0.960831174181, -0.92401455463, 0.278341147601),
            (0.593781249589, 0.544636304982, 0.489626213402),
        ),
        (
            (0.0989013204132, 0.599370138515, 0.762177191987),
            (-0.995097245911, 0.800472008915, 0.647368463871),
            (0.664077753674, 0.517664149282, 0.1),
        ),
    ),
    sheets=(
        (0.0303456820693, 0.0547596679282, 0.0974208697718),
        (0.0724504501263, 0.144983006198, 0.175453668406),
    ),
    strand=(0.130094265879, 0.12895990184, 0.141336032819, 0.143942553573),
)


# The parameters of the beds that the fields read, each with another value that it can
# take. No other parameter moves anything that the module gives.
READ: dict[str, Any] = dict(
    tree_piece=0.008,
    axis_pitch=0.025,
    crossing_gap_um=4.0,
    ring_spacing=0.05,
    ring_band=0.008,
    ring_shift=0.5,
    ring_warp=0.3,
    ring_warp_reach=(0.01, 0.05),
    vessel_band=0.02,
    density_noise=0.2,
    density_lengths=(0.2, 0.5),
    foveal_dip=(0.3, 0.02, 0.2, 0.6),
    edge_band=(0.03, 0.03),
    edge_shift=0.3,
    edge_rough=(0.01, 0.03),
    edge_rough_lengths=(0.05, 0.1),
    zone_keep_deep=0.03,
    axis_lengths=(0.3, 0.8),
    axis_noise=(0.5, 0.2, 0.3),
    axis_av=(0.5, 1.0),
    axis_av_reach=0.2,
    axis_radial=0.5,
    axis_rim_from=(0.01, 0.05),
    axis_rim=(0.1, 0.2),
    axis_rim_share=(0.8, 0.2),
    axis_rim_lengths=(0.1, 0.3),
    axis_around=(0.6, 0.3),
    axis_radial_reach=(0.2, 0.5),
    axis_vortex=1.0,
    axis_vortex_reach=(0.2, 0.4),
    axis_foot_lean=0.2,
    under_gap_um=4.0,
    under_reach_um=(2.0, 30.0),
    icp_levels=(0.6, 0.4),
    icp_keep_um=6.0,
    icp_level_run=0.04,
    sleeve_scale=1.3,
    sleeve_ragged=(0.2, 0.05, 0.2),
    sleeve_kept_um=(10.0, 25.0),
    sleeve_twig_um=(12.0, 25.0),
    sleeve_from_ring=(0.1, 0.3),
    sleeve_least_um=6.0,
    sleeve_band=0.004,
)
# The box in which that is asked: a part of the macula with a part of the avascular
# zone, of both inner edges and of the drawn vessels beside them.
PART: Box = (-0.2, 1.0, -0.7, 0.3)
# What a box without a collecting venule gives: no draining place, no foot, no swirl.
NO_VENULES = (np.zeros((0, 2)), np.zeros((0, 2)), np.zeros(0))


def smoothstep(t: np.ndarray) -> np.ndarray:
    """0 up to t = 0, 1 from t = 1 and 3 t^2 - 2 t^3 between."""
    t = np.clip(t, 0.0, 1.0)
    return 3.0 * t**2 - 2.0 * t**3


def line_radius(polygon: np.ndarray, theta: np.ndarray) -> np.ndarray:
    """A closed polygon about the fovea read as a line: its radius in the directions
    ``theta``, linear in the direction between the radii of the two neighbouring
    points, round the full circle."""
    angle = np.arctan2(polygon[:, 1], polygon[:, 0])
    radius = np.hypot(polygon[:, 0], polygon[:, 1])
    return np.interp(theta, angle, radius, period=2.0 * np.pi)


def outside_of(polygon: np.ndarray, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """How far places lie outside a polygon read as a line, mm."""
    return np.hypot(x, y) - line_radius(polygon, np.arctan2(y, x))


@functools.cache
def edge_of(layers: Layers, bed: int) -> np.ndarray:
    """The polygon of the inner edge of a bed: the declared outline of the avascular
    zone for the superficial bed, the line at which the bed begins for a deeper one.
    A layer model is asked once for each."""
    if bed == 1:
        return layers.inner_edge(0.0, P["ring_spacing"])
    begins = layers.params["rise_icp" if bed == 2 else "rise_dcp"][2]
    return layers.inner_edge(begins, EDGE_SPACINGS[bed])


def noise_of(
    stream: str, lengths: tuple[float, float], component: int, x: np.ndarray, y: np.ndarray
) -> np.ndarray:
    """A noise of the tissue of the eye of SEED at places."""
    waves = tissue.waves(KEY, tissue.STREAMS[stream], lengths, component=component)
    return tissue.noise(
        np.stack([np.asarray(x, float), np.asarray(y, float)], axis=-1), waves
    )


def cell_centres(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The centres of the cells of the lattice of 20 um that hold places."""
    return (np.floor(x / PITCH) + 0.5) * PITCH, (np.floor(y / PITCH) + 0.5) * PITCH


def eye_of(seed: int = SEED) -> dict[str, Any]:
    """What a plan reads of the growth state of an eye, without its tissue and its
    vessels: the seed, the anatomy and the parameters of the engine."""
    return {"seed": seed, "anat": plexus.eye_anatomy(seed), "params": plexus.parameters()}


def by_hand(
    rows: Rows, order: list[str] | None = None
) -> tuple[dict[str, Any], pd.DataFrame, dict[str, int]]:
    """An eye whose node table is drawn by hand: what a plan reads of its state, the
    node table with the rows in ``order``, and the row of every name. A row carries
    one unit of flow for itself and for every row below it."""
    names = list(rows) if order is None else order
    row = {name: number for number, name in enumerate(names)}
    above, x, y, lumen_um, vtype = zip(*(rows[name] for name in names))
    parent = np.array([-1 if name is None else row[name] for name in above])
    flow = np.ones(len(names))
    for number in range(len(names)):
        up = parent[number]
        while up >= 0:
            flow[up] += 1.0
            up = parent[up]
    state = eye_of()
    nodes = pd.DataFrame(
        {
            "x": np.array(x),
            "y": np.array(y),
            "z": 0.0,
            "parent": parent,
            "radius": 0.5 * UM * np.array(lumen_um),
            "vtype": np.array(vtype),
            "layer": 0,
            "link": -1,
            "flow": flow,
            "site": -1,
        }
    )
    nodes.attrs["anat"] = geometry.landmarks(state["anat"])
    nodes.attrs["stats"] = {}
    return state, nodes, row


def plan_by_hand(
    rows: Rows,
    order: list[str] | None = None,
    artery_on_top: bool | None = None,
    layers: Layers | None = None,
) -> tuple[wiring.EyePlan, dict[str, int]]:
    """The plan of a tree drawn by hand, and the row of every name. With
    ``artery_on_top`` given, the artery lies on top at every crossing, or the vein."""
    state, nodes, row = by_hand(rows, order)
    if artery_on_top is None:
        return wiring.eye_plan(state, nodes, EVERY_ROW, layers), row

    class OneOnTop(wiring.EyePlan):
        """A plan in which the same vessel lies on top at every crossing."""

        def artery_on_top(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
            return np.full(np.shape(x), artery_on_top)

    return OneOnTop.of_eye(state, nodes, EVERY_ROW, layers), row


def pieces_by_the_rule(
    table: pd.DataFrame, box: Box
) -> tuple[np.ndarray, list[int], list[int], list[int], list[int]]:
    """The drawn vessels of a box by rule 1 of the depth of drawn vessels, segment by
    segment: the places of the nodes, the row of each (-1 for a point between two
    rows), and of every piece its end on the side of its row, its end on the side of
    the parent and the row of its segment."""
    x, y = table["x"].to_numpy(), table["y"].to_numpy()
    parent = table["parent"].to_numpy()
    x0, x1, y0, y1 = box
    near = (
        (x >= x0 - BEYOND_THE_BOX)
        & (x <= x1 + BEYOND_THE_BOX)
        & (y >= y0 - BEYOND_THE_BOX)
        & (y <= y1 + BEYOND_THE_BOX)
    )
    segments = [
        number
        for number in range(len(x))
        if parent[number] >= 0 and near[number] and near[parent[number]]
    ]
    ends = sorted(set(segments) | {int(parent[number]) for number in segments})
    node = {number: place for place, number in enumerate(ends)}
    places = [(x[number], y[number]) for number in ends]
    rows = list(ends)
    a: list[int] = []
    b: list[int] = []
    of: list[int] = []
    for number in segments:
        up = int(parent[number])
        length = math.hypot(x[number] - x[up], y[number] - y[up])
        count = max(1, math.ceil(length / P["tree_piece"]))
        chain = [node[number]]
        for k in range(1, count):
            share = k / count
            chain.append(len(places))
            places.append(
                (
                    x[number] + (x[up] - x[number]) * share,
                    y[number] + (y[up] - y[number]) * share,
                )
            )
            rows.append(-1)
        chain.append(node[up])
        a += chain[:-1]
        b += chain[1:]
        of += [number] * count
    return np.array(places).reshape(-1, 2), rows, a, b, of


def on_twigs_by_the_rule(plan: wiring.EyePlan, drawn: fields.Drawn) -> np.ndarray:
    """Whether a node of the box lies on a twig below its topmost row: the node of
    every row of a twig but the topmost, and the points between on its segment."""
    below_the_topmost = np.zeros(len(plan.table), bool)
    for terminal in plan.pathways["terminal"]:
        below_the_topmost[plan.twig(int(terminal))[:-1]] = True
    on = np.zeros(len(drawn.x), bool)
    for piece in np.flatnonzero(below_the_topmost[drawn.segment]):
        for end in (drawn.a[piece], drawn.b[piece]):
            if drawn.row[end] in (-1, drawn.segment[piece]):
                on[end] = True
    return on


def sleeves_by_the_rule(
    plan: wiring.EyePlan, drawn: fields.Drawn, near_fovea: bool
) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """The sleeve number of every node of a box by its rule, (radius + clearance) x a
    x b x f on an artery and 0 on a vein, and its factors by their names."""
    layers = plan.layers
    lumen_um = 2000.0 * drawn.radius
    on_twig = on_twigs_by_the_rule(plan, drawn)
    a = np.where(
        on_twig,
        np.clip((lumen_um - 15.0) / 5.0, 0, 1),
        np.clip((lumen_um - 12.0) / 8.0, 0, 1),
    )
    below = layers.bed_depth(1, drawn.x, drawn.y) - (drawn.depth + drawn.radius)
    b = np.clip(1.0 - (below - 0.030) / 0.040, 0.0, 1.0)
    f = np.ones(len(drawn.x))
    if near_fovea:
        f = smoothstep((outside_of(edge_of(layers, 1), drawn.x, drawn.y) - 0.05) / 0.10)
    wave = np.clip(noise_of("sleeve", (0.1, 0.3), 0, drawn.x, drawn.y), -2.0, 2.0)
    clearance = UM * layers.traits["free_zone"] * (1.0 + 0.3 * wave)
    number = np.where(drawn.vtype == ARTERY, (drawn.radius + clearance) * a * b * f, 0.0)
    return number, {"a": a, "b": b, "f": f, "clearance": clearance, "on_twig": on_twig}


def taken_apart_by_the_rule(plan: wiring.EyePlan, drawn: fields.Drawn) -> np.ndarray:
    """The depth of the nodes of a box by the rule of the lowering, with every
    distance looked at. About a crossing at which the vein lies on top, within 20 um
    and one and a half times the radii of the two segments that cross, an artery
    goes under a vein; everywhere else a vein goes under an artery. A node goes under
    each of the three nearest nodes of the other type within 0.3 mm."""
    own = plan.layers.vessel_depth(drawn.x, drawn.y, drawn.radius, drawn.vtype)
    radius_of_row = plan.table["radius"].to_numpy()
    arteries = np.flatnonzero(drawn.vtype == ARTERY)
    veins = np.flatnonzero(drawn.vtype == VEIN)
    changed = np.zeros(len(own), bool)
    for crossing in drawn.crossings.itertuples():
        if not crossing.artery_on_top:
            both = radius_of_row[crossing.artery] + radius_of_row[crossing.vein]
            from_it = np.hypot(drawn.x - crossing.x, drawn.y - crossing.y)
            changed |= from_it <= 0.020 + 1.5 * both
    depth = own.copy()

    def under(lower: np.ndarray, upper: np.ndarray, allowed: np.ndarray) -> None:
        for node in lower:
            apart = np.hypot(drawn.x[upper] - drawn.x[node], drawn.y[upper] - drawn.y[node])
            for nearest in np.argsort(apart, kind="stable")[:3]:
                over = upper[nearest]
                if apart[nearest] > 0.3 or not (allowed[node] and allowed[over]):
                    continue
                both = drawn.radius[node] + drawn.radius[over]
                amount = smoothstep(1.0 - (apart[nearest] - both) / 0.03)
                if amount > 0:
                    lowered = own[over] + (both + UM * P["crossing_gap_um"]) * amount
                    depth[node] = max(depth[node], lowered)

    if len(arteries) and len(veins):
        under(veins, arteries, ~changed)
        under(arteries, veins, changed)
    return depth


def nearest_node(
    drawn: fields.Drawn, x: np.ndarray, y: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """The node of the drawn vessels that is nearest to each place, and how far it
    is, with every node looked at."""
    nearest, apart = np.zeros(len(x), int), np.zeros(len(x))
    for first in range(0, len(x), 500):
        some = slice(first, first + 500)
        all_of_them = np.hypot(drawn.x[None] - x[some, None], drawn.y[None] - y[some, None])
        nearest[some] = all_of_them.argmin(axis=1)
        apart[some] = all_of_them.min(axis=1)
    return nearest, apart


def barrier_by_the_rule(
    plan: wiring.EyePlan,
    drawn: fields.Drawn,
    bed: int,
    near_fovea: bool,
    x: np.ndarray,
    y: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """How deep places lie in the margin before what a bed may not enter, by the
    rule, and which barrier is the deepest there: 0 the nerve head, 1 the sleeves
    (bed 1) or the ragged inner edge (beds 2 and 3), 2 the avascular zone."""
    layers = plan.layers
    disc, disc_radius = plan.anat["disc"], plan.anat["disc_radius"]
    from_disc = np.hypot(x - disc[0], y - disc[1])
    parts = [(0.98 * disc_radius + 0.012 - from_disc) / 0.012]
    zone = outside_of(edge_of(layers, 1), x, y)
    if bed == 1:
        sleeved = np.flatnonzero(drawn.has_sleeve)
        before_a_sleeve = np.zeros(len(x))
        if len(sleeved):
            places = np.column_stack([drawn.x[sleeved], drawn.y[sleeved]])
            apart, nearest = cKDTree(places).query(np.column_stack([x, y]))
            reach = drawn.sleeve[sleeved[nearest]]
            before_a_sleeve = np.where(apart <= 0.2, (reach + 0.002 - apart) / 0.002, 0.0)
        parts.append(before_a_sleeve)
        if near_fovea:
            parts.append((0.004 - zone) / 0.004)
    elif near_fovea:
        band, rough = P["edge_band"][bed - 2], P["edge_rough"][bed - 2]
        wave = np.clip(noise_of("edge", (0.06, 0.18), bed - 2, x, y), -2.0, 2.0)
        edge = outside_of(edge_of(layers, bed), x, y)
        parts.append((0.15 * band - edge) / band + rough / band * wave)
        parts.append((0.015 + 0.012 - zone) / 0.012)
    stacked = np.array(parts)
    return np.maximum(stacked.max(axis=0), 0.0), stacked.argmax(axis=0)


def asked_by_the_rule(
    plan: wiring.EyePlan, bed: int, near_fovea: bool, x: np.ndarray, y: np.ndarray
) -> np.ndarray:
    """The length asked of a bed at places, by the rule: what the layer model asks,
    times the patchiness of the bed, times the dip of the superficial bed round the
    avascular zone."""
    layers = plan.layers
    wave = np.clip(noise_of("patch", (0.25, 0.7), bed - 1, x, y), -2.0, 2.0)
    asked = layers.bed_length(bed, x, y) * np.exp(0.12 * wave)
    if bed == 1 and near_fovea:
        outside = outside_of(edge_of(layers, 1), x, y)
        asked = asked * (
            1.0
            - 0.17
            * smoothstep((outside - 0.03) / 0.24)
            * (1.0 - smoothstep((outside - 0.27) / 0.48))
        )
    return asked


def mean_axis(parts: list[tuple[float, float, float]]) -> tuple[float, float]:
    """The weighted mean of directions whose sign does not matter: its angle in
    [0, pi) and its coherence. A part is (angle, weight)."""
    c = sum(weight * math.cos(2.0 * angle) for angle, weight in parts)
    s = sum(weight * math.sin(2.0 * angle) for angle, weight in parts)
    total = sum(weight for _, weight in parts)
    coherence = min(max(math.hypot(c, s) / max(total, 1e-9) * min(total, 1.0), 0.0), 1.0)
    return (0.5 * math.atan2(s, c)) % math.pi, coherence


def axis_by_the_rule(
    plan: wiring.EyePlan,
    drawn: fields.Drawn,
    bed: int,
    near_fovea: bool,
    x: float,
    y: float,
    venules: tuple[np.ndarray, np.ndarray, np.ndarray] | None = None,
) -> tuple[float, float]:
    """The axis of a bed at one place by its rule, as an angle in [0, pi) and a
    coherence: the mean of the tissue's own orientation, the direction from the
    nearest drawn artery to the nearest drawn vein, the direction round the fovea
    and, for the deep bed, the direction to its collecting venule."""
    here = np.array([x]), np.array([y])
    first = float(noise_of("axis", (0.4, 1.0), 2 * (bed - 1), *here)[0])
    second = float(noise_of("axis", (0.4, 1.0), 2 * (bed - 1) + 1, *here)[0])
    own = P["axis_noise"][bed - 1] * min(max(math.hypot(first, second), 0.0), 1.0)
    parts = [(0.5 * math.atan2(second, first), own)]
    if bed in (1, 2):
        nearest = {}
        for kind in (ARTERY, VEIN):
            of_kind = np.flatnonzero(drawn.vtype == kind)
            if len(of_kind):
                apart = np.hypot(drawn.x[of_kind] - x, drawn.y[of_kind] - y)
                k = int(np.argmin(apart))
                if apart[k] <= 0.3:
                    nearest[kind] = (drawn.x[of_kind[k]], drawn.y[of_kind[k]], apart[k])
        if len(nearest) == 2:
            (ax, ay, da), (vx, vy, dv) = nearest[ARTERY], nearest[VEIN]
            gx = (x - ax) / da - (x - vx) / dv
            gy = (y - ay) / da - (y - vy) / dv
            parts.append(
                (math.atan2(gy, gx), P["axis_av"][bed - 1] * math.hypot(gx, gy) / 2.0)
            )
    if bed == 3 and venules is not None and len(venules[0]):
        points, feet, swirl = venules
        apart = np.hypot(points[:, 0] - x, points[:, 1] - y)
        k = int(np.argmin(apart))
        d = float(apart[k])
        if d <= 0.50:
            to_foot = math.hypot(feet[k, 0] - x, feet[k, 1] - y)
            gx = 0.5 * (points[k, 0] - x) / d + 0.5 * (feet[k, 0] - x) / to_foot
            gy = 0.5 * (points[k, 1] - y) / d + 0.5 * (feet[k, 1] - y) / to_foot
            turned = math.atan2(gy, gx) + swirl[k] * min(d / 0.15, 1.0)
            weight = 2.5 * float(1.0 - smoothstep((d - 0.30) / 0.20)) * min(d / 0.03, 1.0)
            parts.append((turned, weight))
    if near_fovea:
        outside = float(outside_of(edge_of(plan.layers, bed), *here)[0])
        round_the_fovea = math.atan2(y, x) + math.pi / 2.0
        if bed == 1:
            wave = float(noise_of("rim", (0.15, 0.4), 0, *here)[0])
            weight = (
                0.25
                * float(smoothstep((outside - 0.02) / 0.06))
                * float(1.0 - smoothstep((outside - 0.08) / 0.08))
                * min(max(0.5 + 0.5 * wave, 0.0), 1.0)
            )
        else:
            weight = P["axis_around"][bed - 2] * float(
                1.0 - smoothstep((outside - 0.35) / 0.35)
            )
        parts.append((round_the_fovea, weight))
    return mean_axis(parts)


def as_angle(ux: np.ndarray, uy: np.ndarray) -> np.ndarray:
    """The angle in [0, pi) of an axis that is given as a unit vector."""
    return np.mod(np.arctan2(uy, ux), np.pi)


def apart_as_axes(angle: np.ndarray | float, other: np.ndarray | float) -> np.ndarray:
    """The angle between two axes, from 0 to pi / 2."""
    difference = np.abs(np.mod(np.asarray(angle) - np.asarray(other), np.pi))
    return np.minimum(difference, np.pi - difference)


def places_in(box: Box, count: int, seed: int = 0, pad: float = 0.0) -> tuple[Any, Any]:
    """So many places spread evenly over a box, widened by ``pad``."""
    drawn = np.random.default_rng(seed)
    x0, x1, y0, y1 = box
    return drawn.uniform(x0 - pad, x1 + pad, count), drawn.uniform(y0 - pad, y1 + pad, count)


class Remembering(Layers):
    """The layer model, which finds each of its lines about the fovea once: the
    drawn vessels and the fields of every box ask for the same three."""

    def inner_edge(self, extra_um: float = 0.0, spacing: float = 0.032) -> np.ndarray:
        return self._found(float(extra_um), float(spacing)).copy()

    @functools.cache
    def _found(self, extra_um: float, spacing: float) -> np.ndarray:
        return super().inner_edge(extra_um, spacing)


@pytest.fixture(scope="module")
def eye() -> wiring.EyePlan:
    """The plan of an eye that was grown to the end on the coarse plexus."""
    state = plexus.run(SEED, COARSE_PLEXUS)
    nodes = network.vessel_network(state, SEED)
    return wiring.eye_plan(state, nodes, EVERY_ROW, Remembering.of_state(state))


def of_a_box(plan: wiring.EyePlan, box: Box) -> tuple[fields.Drawn, fields.BedFields]:
    """The drawn vessels and the fields of a box with the default parameters."""
    drawn = fields.drawn(plan, box, {})
    return drawn, fields.BedFields(plan, drawn, box, {})


def without_a_dip(plan: wiring.EyePlan, box: Box) -> fields.BedFields:
    """The fields of a box whose superficial bed has no dip round the avascular zone."""
    no_dip = {"foveal_dip": (0.0, *P["foveal_dip"][1:])}
    return fields.BedFields(plan, fields.drawn(plan, box, {}), box, no_dip)


@pytest.fixture(scope="module")
def fovea(eye: wiring.EyePlan) -> tuple[fields.Drawn, fields.BedFields]:
    """The drawn vessels and the fields of the grown eye about its fovea."""
    return of_a_box(eye, FOVEA)


@pytest.fixture(scope="module")
def wide(eye: wiring.EyePlan) -> tuple[fields.Drawn, fields.BedFields]:
    """The same in a box that holds the one about the fovea."""
    return of_a_box(eye, WIDE)


@pytest.fixture(scope="module")
def skew(eye: wiring.EyePlan) -> tuple[fields.Drawn, fields.BedFields]:
    """The same in a box inside that one, to one side of the fovea."""
    return of_a_box(eye, SKEW)


@pytest.fixture(scope="module")
def nerve_head(eye: wiring.EyePlan) -> tuple[fields.Drawn, fields.BedFields]:
    """The same about the nerve head, where no rule of the fovea acts."""
    return of_a_box(eye, NERVE_HEAD)


@pytest.fixture(scope="module")
def crossing() -> tuple[wiring.EyePlan, dict[str, int]]:
    """The plan of the artery that a vein crosses, with the artery on top, its rows
    in the mixed order."""
    return plan_by_hand(CROSSING, CROSSING_MIXED, artery_on_top=True)


#######################
# The drawn vessels   #
#######################


def test_the_drawn_vessels_of_a_box_are_the_segments_of_the_drawn_table_in_pieces(
    eye: wiring.EyePlan, skew: tuple[fields.Drawn, fields.BedFields]
) -> None:
    """The segments both of whose rows lie within 0.25 mm of the box are cut into
    pieces of at most 12 um. The nodes are the rows that are an end of such a segment,
    in the order of their numbers, then the points between, segment after segment and
    on a segment from its row towards the parent; a node has the radius and the type
    of its segment."""
    drawn, _ = skew
    table = eye.table
    places, rows, a, b, of = pieces_by_the_rule(table, SKEW)
    assert len(drawn.x) == len(places) > 2000 and len(drawn.a) == len(a) > 2000
    np.testing.assert_allclose(drawn.x, places[:, 0], rtol=0, atol=1e-12)
    np.testing.assert_allclose(drawn.y, places[:, 1], rtol=0, atol=1e-12)
    np.testing.assert_array_equal(drawn.row, rows)
    np.testing.assert_array_equal(drawn.a, a)
    np.testing.assert_array_equal(drawn.b, b)
    np.testing.assert_array_equal(drawn.segment, of)
    length = np.hypot(
        drawn.x[drawn.a] - drawn.x[drawn.b], drawn.y[drawn.a] - drawn.y[drawn.b]
    )
    assert length.max() <= P["tree_piece"] + 1e-12
    # a node has the radius and the type of the segment that it lies on
    segment_of_node = np.array(rows)
    segment_of_node[drawn.a] = drawn.segment
    radius, vtype = table["radius"].to_numpy(), table["vtype"].to_numpy()
    np.testing.assert_array_equal(drawn.radius, radius[segment_of_node])
    np.testing.assert_array_equal(drawn.vtype, vtype[segment_of_node])
    rows_of_the_box = np.array(rows)[np.array(rows) >= 0]
    assert (
        np.diff(rows_of_the_box) > 0
    ).all(), "the rows stand in the order of their numbers"
    # a piece runs from the side of its row to the side of the parent of that row
    parent = table["parent"].to_numpy()
    last = np.r_[drawn.segment[1:] != drawn.segment[:-1], True]
    np.testing.assert_array_equal(drawn.row[drawn.b[last]], parent[drawn.segment[last]])
    first = np.r_[True, drawn.segment[1:] != drawn.segment[:-1]]
    np.testing.assert_array_equal(drawn.row[drawn.a[first]], drawn.segment[first])


def test_a_segment_is_taken_when_both_its_rows_lie_within_a_quarter_mm_of_the_box(
    crossing: tuple[wiring.EyePlan, dict[str, int]],
) -> None:
    """A row 0.2 mm beyond the box is a node of the box, with the segment that joins
    it to another such row. A segment one of whose rows lies 0.3 mm beyond the box is
    not drawn, and that row is no node."""
    plan, row = crossing
    # the rows of the artery stand at x = -6.3, -6.2, -6.1, -5.95, -5.8 and -5.7 on
    # y = 3.0, those of the vein at y = 2.7, 2.85, 3.05 and 3.3 on x = -6.0
    drawn = fields.drawn(plan, (-6.0, -5.5, 3.0, 3.02), {})
    nodes = {int(number) for number in drawn.row[drawn.row >= 0]}
    assert nodes == {row[name] for name in ("a1", "a2", "a3", "a4", "a5", "v1", "v2")}
    assert set(drawn.segment.tolist()) == {
        row[name] for name in ("a2", "a3", "a4", "a5", "v2")
    }
    # a0 lies 0.3 mm beyond the box in x, v0 0.3 mm and v3 0.28 mm beyond it in y; the
    # box read as x0, y0, x1, y1 would hold all three
    assert not nodes & {row["a0"], row["v0"], row["v3"]}
    # the segment of a1 ends at a0 and is not drawn, though a1 is a node
    assert row["a1"] not in drawn.segment and row["v1"] not in drawn.segment
    whole = fields.drawn(plan, CROSSING_BOX, {})
    assert {int(number) for number in whole.row[whole.row >= 0]} == set(row.values())
    assert set(whole.segment.tolist()) == {
        row[name] for name in CROSSING if CROSSING[name][0]
    }


def test_a_segment_is_cut_into_the_fewest_pieces_that_are_short_enough() -> None:
    """A segment has ceil(length / piece) pieces, and one at least: a segment whose
    length is a whole number of pieces has that many and not one more, and two rows
    at one place are one piece without a point between."""
    # lengths that binary numbers hold exactly: 0.25 and 0.5 mm, and none
    rows: Rows = {
        "a0": (None, -6.25, 3.0, 24.0, ARTERY),
        "a1": ("a0", -6.0, 3.0, 24.0, ARTERY),
        "a2": ("a1", -5.5, 3.0, 24.0, ARTERY),
        "a3": ("a2", -5.5, 3.0, 24.0, ARTERY),
    }
    plan, row = plan_by_hand(rows)
    for piece, counts in ((0.0625, (4, 8, 1)), (0.125, (2, 4, 1)), (0.2, (2, 3, 1))):
        drawn = fields.drawn(plan, (-6.5, -5.2, 2.8, 3.2), {"tree_piece": piece})
        found = tuple(int((drawn.segment == row[name]).sum()) for name in ("a1", "a2", "a3"))
        assert found == counts, piece
        assert len(drawn.x) == 4 + sum(counts) - 3
        length = np.hypot(
            drawn.x[drawn.a] - drawn.x[drawn.b], drawn.y[drawn.a] - drawn.y[drawn.b]
        )
        assert length.max() <= piece + 1e-12 and (drawn.y == 3.0).all()
        # the points between stand evenly on the segment, from its row towards the parent
        first = drawn.x[len(rows) : len(rows) + counts[0] - 1]
        np.testing.assert_allclose(
            first, -6.0 - 0.25 * np.arange(1, counts[0]) / counts[0], rtol=0, atol=1e-15
        )


def test_a_box_without_a_drawn_vessel_has_none(
    crossing: tuple[wiring.EyePlan, dict[str, int]],
) -> None:
    """Far from every row the drawn vessels of a box are empty tables, and the fields
    of the box are those of the layer model and of the tissue alone."""
    plan, _ = crossing
    box = (-3.0, -2.6, 4.0, 4.3)
    drawn = fields.drawn(plan, box, {})
    assert len(drawn.x) == len(drawn.a) == len(drawn.crossings) == 0
    assert drawn.depth.dtype == float and drawn.row.dtype == np.int64
    bed_fields = fields.BedFields(plan, drawn, box, {})
    x, y = places_in(box, 200)
    np.testing.assert_array_equal(bed_fields.depth(1, x, y), plan.layers.bed_depth(1, x, y))
    assert not bed_fields.in_sleeve(x, y).any()
    depth, _, _ = bed_fields.barrier(1, x, y)
    assert (depth == 0).all() and not bed_fields.near_fovea
    assert (bed_fields.length(1, x, y) > 3.0).all()
    assert (bed_fields.axis(2, x, y)[2] <= 0.35 + 1e-12).all(), "the tissue's own alone"


def test_the_depth_of_a_drawn_vessel_is_that_of_the_layer_model_where_nothing_crosses(
    eye: wiring.EyePlan, fovea: tuple[fields.Drawn, fields.BedFields]
) -> None:
    """Before crossings the depth of a node is ``Layers.vessel_depth`` of its place,
    its radius and its type. A tree without a vein keeps it to the last bit, and so
    does every node of an eye whose wall is farther than 0.03 mm from the wall of
    every node of the other type; no node lies higher."""
    arteries = {name: entry for name, entry in SLEEVES.items() if entry[4] == ARTERY}
    plan, _ = plan_by_hand(arteries)
    alone = fields.drawn(plan, SLEEVES_BOX, {})
    assert len(alone.x) > 100 and len(alone.crossings) == 0
    np.testing.assert_array_equal(
        alone.depth, plan.layers.vessel_depth(alone.x, alone.y, alone.radius, alone.vtype)
    )

    drawn, _ = fovea
    own = eye.layers.vessel_depth(drawn.x, drawn.y, drawn.radius, drawn.vtype)
    assert (drawn.depth >= own).all()
    places = np.column_stack([drawn.x, drawn.y])
    clear = np.ones(len(drawn.x), bool)
    for kind, other in ((ARTERY, VEIN), (VEIN, ARTERY)):
        of_kind, of_other = drawn.vtype == kind, drawn.vtype == other
        apart, _ = cKDTree(places[of_other]).query(places[of_kind])
        clear[of_kind] = apart > drawn.radius[of_kind] + drawn.radius[of_other].max() + 0.03
    assert 1000 < clear.sum() < len(clear) - 1000
    np.testing.assert_array_equal(drawn.depth[clear], own[clear])
    lowered = drawn.depth > own
    assert not lowered[clear].any() and lowered[drawn.vtype == VEIN].sum() > lowered.sum() / 2


@pytest.mark.parametrize("artery_on_top", [True, False])
def test_where_an_artery_crosses_a_vein_one_of_them_goes_under(artery_on_top: bool) -> None:
    """At a crossing with the artery on top the vein lies lower than the artery by
    both radii and 2 um at the crossing point, and the artery keeps its depth; with
    the vein on top it is the artery that goes under, as far about the crossing as
    the two vessels are wide. Every node has the depth of the rule."""
    plan, row = plan_by_hand(CROSSING, CROSSING_MIXED, artery_on_top=artery_on_top)
    drawn = fields.drawn(plan, CROSSING_BOX, {})
    table = drawn.crossings
    assert len(table) == 1
    np.testing.assert_allclose(table[["x", "y"]].to_numpy(), [[-6.0, 3.0]], atol=1e-12)
    assert table["artery_on_top"].tolist() == [artery_on_top]
    assert table["artery"].tolist() == [row["a3"]] and table["vein"].tolist() == [row["v2"]]

    own = plan.layers.vessel_depth(drawn.x, drawn.y, drawn.radius, drawn.vtype)
    from_crossing = np.hypot(drawn.x + 6.0, drawn.y - 3.0)
    arteries = np.flatnonzero(drawn.vtype == ARTERY)
    veins = np.flatnonzero(drawn.vtype == VEIN)
    upper, lower = (arteries, veins) if artery_on_top else (veins, arteries)
    under = lower[np.argmin(from_crossing[lower])]
    apart = np.hypot(drawn.x[upper] - drawn.x[under], drawn.y[upper] - drawn.y[under])
    over = upper[np.argsort(apart)[:3]]
    both = 0.012 + 0.010
    assert apart[np.argsort(apart)[2]] < both, "the three nearest lie over the node"
    assert drawn.depth[under] == pytest.approx(
        drawn.depth[over].max() + both + 0.002, abs=1e-12
    )
    assert drawn.depth[under] > own[under] + 0.005
    np.testing.assert_array_equal(drawn.depth[upper], own[upper])
    np.testing.assert_allclose(
        drawn.depth, taken_apart_by_the_rule(plan, drawn), rtol=0, atol=1e-12
    )

    # the lower vessel goes under as far as the walls are less than 0.03 mm apart; with
    # the vein on top, within 20 um and one and a half times both radii of the crossing
    beyond = lower[
        from_crossing[lower] > (both + 0.03 if artery_on_top else 0.020 + 1.5 * both)
    ]
    assert len(beyond) > 30
    np.testing.assert_array_equal(drawn.depth[beyond], own[beyond])
    beside = lower[from_crossing[lower] < both]
    assert len(beside) >= 3 and (drawn.depth[beside] > own[beside] + 0.01).all()
    if not artery_on_top:
        about = arteries[from_crossing[arteries] < both + 0.03 - 0.007]
        assert len(about) >= 6 and (drawn.depth[about] > own[about]).all()


def test_the_depth_of_every_node_of_a_grown_eye_is_that_of_the_rule(
    eye: wiring.EyePlan, skew: tuple[fields.Drawn, fields.BedFields]
) -> None:
    """In a grown eye, with crossings of both kinds and vessels that run side by
    side, every node of a box has the depth that the rule of the lowering gives it."""
    drawn, _ = skew
    table = drawn.crossings
    assert 5 <= (~table["artery_on_top"]).sum() < len(table) - 5
    by_the_rule = taken_apart_by_the_rule(eye, drawn)
    np.testing.assert_allclose(drawn.depth, by_the_rule, rtol=0, atol=1e-12)
    own = eye.layers.vessel_depth(drawn.x, drawn.y, drawn.radius, drawn.vtype)
    lowered = drawn.depth > own + 1e-6
    arteries = drawn.vtype == ARTERY
    assert lowered[arteries].sum() > 20 and lowered[~arteries].sum() > 100
    # a node goes under each of its three nearest: under one alone it would lie higher
    higher = 0
    places = np.column_stack([drawn.x, drawn.y])
    for node in np.flatnonzero(lowered & ~arteries)[:300]:
        apart = np.hypot(*(places[arteries] - places[node]).T)
        nearest = np.flatnonzero(arteries)[np.argmin(apart)]
        need = drawn.radius[node] + drawn.radius[nearest]
        amount = smoothstep(1.0 - (apart.min() - need) / 0.03)
        higher += drawn.depth[node] > own[nearest] + (need + 0.002) * amount + 1e-9
    assert higher >= 5


def test_the_lumens_of_an_artery_and_a_vein_that_cross_lie_apart(
    eye: wiring.EyePlan, fovea: tuple[fields.Drawn, fields.BedFields]
) -> None:
    """In a grown eye, at every crossing that has no crossing of the other kind near:
    the node of the lower vessel that is nearest to the crossing point lies below the
    node of the upper vessel over it by both radii and the gap, or more."""
    drawn, _ = fovea
    table = drawn.crossings
    places = np.column_stack([drawn.x, drawn.y])
    spots = table[["x", "y"]].to_numpy()
    on_top = table["artery_on_top"].to_numpy()
    counted = {True: 0, False: 0}
    for k, (spot, artery_above) in enumerate(zip(spots, on_top)):
        others = np.hypot(*(spots[on_top != artery_above] - spot).T)
        if artery_above and len(others) and others.min() < 0.5:
            continue
        upper_kind, lower_kind = (ARTERY, VEIN) if artery_above else (VEIN, ARTERY)
        lower = np.flatnonzero(drawn.vtype == lower_kind)
        upper = np.flatnonzero(drawn.vtype == upper_kind)
        under = lower[np.argmin(np.hypot(*(places[lower] - spot).T))]
        apart = np.hypot(*(places[upper] - places[under]).T)
        over = upper[np.argmin(apart)]
        both = drawn.radius[under] + drawn.radius[over]
        if apart.min() > both:
            continue
        assert drawn.depth[under] - drawn.depth[over] >= both + 0.002 - 1e-12, k
        counted[bool(artery_above)] += 1
    assert counted[True] >= 20 and counted[False] >= 10, counted


def test_every_place_where_an_artery_crosses_a_vein_is_found(
    eye: wiring.EyePlan, skew: tuple[fields.Drawn, fields.BedFields]
) -> None:
    """The crossings of a box are all the places at which a segment of an artery and
    a segment of a vein of the box meet in the plane, each once. Every pair of
    segments is looked at here: two meet when their lines cross within both, the
    ends counted."""
    drawn, _ = skew
    table = eye.table
    x, y, parent = (table[name].to_numpy() for name in ("x", "y", "parent"))
    vtype = table["vtype"].to_numpy()
    segments = np.unique(drawn.segment)
    arterial, venous = segments[vtype[segments] == ARTERY], segments[vtype[segments] == VEIN]
    assert len(arterial) > 100 and len(venous) > 100
    # the share of each segment at which the lines of the two meet, for every pair
    ax, ay, bx, by = (
        v[:, None]
        for v in (x[arterial], y[arterial], x[parent[arterial]], y[parent[arterial]])
    )
    vx, vy, wx, wy = (
        v[None, :] for v in (x[venous], y[venous], x[parent[venous]], y[parent[venous]])
    )
    cross = (bx - ax) * (wy - vy) - (by - ay) * (wx - vx)
    assert (np.abs(cross) > 1e-12).mean() > 0.999
    with np.errstate(divide="ignore", invalid="ignore"):
        on_artery = ((vx - ax) * (wy - vy) - (vy - ay) * (wx - vx)) / cross
        on_vein = ((vx - ax) * (by - ay) - (vy - ay) * (bx - ax)) / cross
    meet = (on_artery >= 0) & (on_artery <= 1) & (on_vein >= 0) & (on_vein <= 1)
    found = set(zip(drawn.crossings["artery"].tolist(), drawn.crossings["vein"].tolist()))
    by_all_pairs = {(int(arterial[i]), int(venous[j])) for i, j in zip(*np.nonzero(meet))}
    assert found == by_all_pairs and len(found) == len(drawn.crossings) >= 20
    # some meet near an end of the arterial segment: a rule with a margin there finds fewer
    near_an_end = np.minimum(on_artery[meet], 1 - on_artery[meet]) < 0.1
    assert near_an_end.sum() >= 2


def test_which_vessel_is_on_top_is_the_same_in_every_box(
    eye: wiring.EyePlan,
    fovea: tuple[fields.Drawn, fields.BedFields],
    skew: tuple[fields.Drawn, fields.BedFields],
) -> None:
    """A crossing is found in every box that holds its two segments, at the same
    place to the last bit, and the plan says the same of it: ``artery_on_top`` is
    asked with the crossing point as it is computed on the arterial segment. The
    crossings stand in the order of the arterial rows, then of the venous rows."""
    larger, smaller = fovea[0].crossings, skew[0].crossings
    assert 20 <= len(smaller) < len(larger)
    both = smaller.merge(larger, on=["artery", "vein"], suffixes=("", "_larger"))
    assert len(both) == len(smaller)
    for column in ("x", "y", "artery_on_top"):
        np.testing.assert_array_equal(both[column], both[f"{column}_larger"])
    np.testing.assert_array_equal(
        larger["artery_on_top"],
        eye.artery_on_top(larger["x"].to_numpy(), larger["y"].to_numpy()),
    )
    assert 0 < larger["artery_on_top"].sum() < len(larger)
    assert larger[["artery", "vein"]].apply(tuple, axis=1).is_monotonic_increasing
    # the place is the crossing of the two segments
    table = eye.table
    x, y, parent = (table[name].to_numpy() for name in ("x", "y", "parent"))
    for kind in ("artery", "vein"):
        low, high = larger[kind].to_numpy(), parent[larger[kind].to_numpy()]
        along = (larger["x"] - x[low]) * (y[high] - y[low]) - (larger["y"] - y[low]) * (
            x[high] - x[low]
        )
        np.testing.assert_allclose(along, 0.0, atol=1e-12)
        assert (
            table["vtype"].to_numpy()[low] == (ARTERY if kind == "artery" else VEIN)
        ).all()


def test_the_plan_is_asked_with_the_crossing_point_as_it_is_computed() -> None:
    """Which vessel lies on top is the plan's to say, of the crossing point as it is
    computed on the arterial segment and not rounded: the plan makes the cell of the
    crossing of it."""
    # an artery and a vein that cross obliquely, at no round place
    rows: Rows = {
        "a0": (None, -6.30, 2.90, 24.0, ARTERY),
        "a1": ("a0", -5.70, 3.13, 24.0, ARTERY),
        "v0": (None, -6.05, 2.70, 20.0, VEIN),
        "v1": ("v0", -5.93, 3.30, 20.0, VEIN),
    }

    class Asked(wiring.EyePlan):
        """A plan that keeps the places of which it was asked."""

        def artery_on_top(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
            self.asked = np.array(x), np.array(y)
            return super().artery_on_top(x, y)

    state, nodes, row = by_hand(rows)
    plan = Asked.of_eye(state, nodes, EVERY_ROW)
    drawn = fields.drawn(plan, CROSSING_BOX, {})
    table = drawn.crossings
    assert len(table) == 1
    assert table["artery"].tolist() == [row["a1"]] and table["vein"].tolist() == [row["v1"]]
    np.testing.assert_array_equal(plan.asked[0], table["x"])
    np.testing.assert_array_equal(plan.asked[1], table["y"])
    x, y = float(table["x"][0]), float(table["y"][0])
    assert abs(x - round(x, 4)) > 1e-6 and abs(y - round(y, 4)) > 1e-6
    # the share of the arterial segment at which the two cross, from its row
    (ax, ay), (bx, by) = rows["a1"][1:3], rows["a0"][1:3]
    (vx, vy), (wx, wy) = rows["v1"][1:3], rows["v0"][1:3]
    cross = (bx - ax) * (wy - vy) - (by - ay) * (wx - vx)
    share = ((vx - ax) * (wy - vy) - (vy - ay) * (wx - vx)) / cross
    assert 0.3 < share < 0.7
    assert x == pytest.approx(ax + share * (bx - ax), abs=1e-13)
    assert y == pytest.approx(ay + share * (by - ay), abs=1e-13)
    on_top = wiring.EyePlan.artery_on_top(plan, np.array([x]), np.array([y]))
    assert table["artery_on_top"].tolist() == on_top.tolist()


def reach_of_a_node(plan: wiring.EyePlan) -> float:
    """mm about a node of a drawn vessel within which a box has to hold all there is
    for the node to have the depth and the sleeve that it has in every other box: the
    nodes of the other type under which it may be lowered (0.3 mm), the crossings that
    change the roles about those (20 um and one and a half times the two widest
    radii), and every segment that passes there, which a box holds when both its rows
    lie within 0.25 mm of it."""
    table = plan.table
    x, y, parent = (table[name].to_numpy() for name in ("x", "y", "parent"))
    radius, vtype = table["radius"].to_numpy(), table["vtype"].to_numpy()
    below = parent >= 0
    longest = np.hypot(x[below] - x[parent[below]], y[below] - y[parent[below]]).max()
    widest = radius[vtype == ARTERY].max() + radius[vtype == VEIN].max()
    return float(0.3 + 0.020 + 1.5 * widest + max(longest - BEYOND_THE_BOX, 0.0))


def nodes_at_the_places_of(narrow: fields.Drawn, larger: fields.Drawn) -> np.ndarray:
    """For every node of the drawn vessels of a box the node of a larger box that
    stands at its place, to the last bit; -1 where the larger box has none there."""
    at = {place: node for node, place in enumerate(zip(larger.x.tolist(), larger.y.tolist()))}
    assert len(at) == len(larger.x), "two nodes of the larger box stand at one place"
    return np.array(
        [at.get(place, -1) for place in zip(narrow.x.tolist(), narrow.y.tolist())]
    )


def test_the_drawn_vessels_of_a_box_are_those_of_a_larger_box(
    eye: wiring.EyePlan,
    wide: tuple[fields.Drawn, fields.BedFields],
    fovea: tuple[fields.Drawn, fields.BedFields],
    skew: tuple[fields.Drawn, fields.BedFields],
) -> None:
    """A node of a box is a node of every box that holds that box, at the same place
    to the last bit and with the same radius and type. Its depth and its sleeve are the
    same to the last bit where the smaller box holds what they read of the other
    vessels (``reach_of_a_node``). Nearer to its border a box may lack a neighbour,
    and the segment of a row whose parent lies beyond the quarter mm."""
    reach = reach_of_a_node(eye)
    assert 0.5 < reach < 0.8
    compared = 0
    for (narrow, _), (larger, _), box in ((skew, fovea, SKEW), (fovea, wide, FOVEA)):
        same = nodes_at_the_places_of(narrow, larger)
        assert (same >= 0).all() and len(narrow.x) < len(larger.x)
        for name in ("radius", "vtype", "row"):
            np.testing.assert_array_equal(getattr(narrow, name), getattr(larger, name)[same])
        np.testing.assert_array_equal(
            narrow.segment, larger.segment[np.isin(larger.segment, narrow.segment)]
        )
        inside = fields.in_box(box, narrow.x, narrow.y, -reach)
        compared += int(inside.sum())
        for name in ("depth", "sleeve", "has_sleeve", "on_twig"):
            np.testing.assert_array_equal(
                getattr(narrow, name)[inside], getattr(larger, name)[same[inside]], name
            )
        # at the border a row may be a node without its own segment, and so on no twig
        assert (narrow.on_twig <= larger.on_twig[same]).all()
    assert compared > 1500


def held_of_a_box(drawn: fields.Drawn, bed_fields: fields.BedFields) -> dict[str, Any]:
    """What is held of the drawn vessels and of the fields of the box about the fovea:
    counts, sums, and what three places and a strand drawn by hand read."""
    bed_fields.set_collecting(*NO_VENULES)
    x, y = np.array([0.31, -0.62, 1.2]), np.array([0.05, 0.4, -1.1])
    grid = np.meshgrid(*[np.linspace(-1.6, 1.6, 120)] * 2)
    graph = a_strand_between_two_junctions((0.5, 0.6))
    names = tissue.hash_u64(KEY, tissue.STREAMS["lumen"], np.arange(5))
    levels = bed_fields.intermediate_depth(
        *(graph[name] for name in ("x", "y", "a", "b", "strand")),
        names,
        *(graph[name] for name in ("end_a", "end_b", "held")),
    )
    return dict(
        nodes=len(drawn.x),
        pieces=len(drawn.a),
        crossings=len(drawn.crossings),
        artery_on_top=int(drawn.crossings["artery_on_top"].sum()),
        with_a_sleeve=int(drawn.has_sleeve.sum()),
        on_a_twig=int(drawn.on_twig.sum()),
        barred=tuple(
            int((bed_fields.barrier(bed, *grid)[0] >= 1).sum()) for bed in (1, 2, 3)
        ),
        in_a_sleeve=int(bed_fields.in_sleeve(*grid).sum()),
        depth=float(drawn.depth.sum()),
        sleeve=float(drawn.sleeve.sum()),
        length=tuple(tuple(bed_fields.length(bed, x, y).tolist()) for bed in (1, 2, 3)),
        axis=tuple(
            tuple(tuple(part.tolist()) for part in bed_fields.axis(bed, x, y))
            for bed in (1, 2, 3)
        ),
        sheets=tuple(tuple(bed_fields.depth(bed, x, y).tolist()) for bed in (1, 3)),
        strand=tuple(levels[[0, 1, 15, 30]].tolist()),
    )


def test_the_drawn_vessels_and_the_fields_of_a_seed_are_those_that_they_were(
    fovea: tuple[fields.Drawn, fields.BedFields],
) -> None:
    """The drawn vessels and the fields of SEED on the coarse plexus about its fovea
    are what this version makes of them: the counts exactly, the numbers to nine
    digits behind the point, because a cosine or an exponential may differ in its
    last digit between numerical libraries."""
    found = held_of_a_box(*fovea)
    assert list(found) == list(THE_FIELDS_OF_THE_SEED)
    for name, held in THE_FIELDS_OF_THE_SEED.items():
        if name in ("depth", "sleeve", "length", "axis", "sheets", "strand"):
            np.testing.assert_allclose(found[name], held, rtol=0, atol=1e-9, err_msg=name)
        else:
            assert found[name] == held, name
    assert fovea[0].box == FOVEA


#######################
# Sleeves             #
#######################


def test_an_artery_keeps_the_superficial_bed_away_by_a_sleeve_and_nothing_else_does() -> None:
    """A node of an artery of 20 um and more has a sleeve of its radius and the
    clearance of the eye, which varies along the vessel between 0.4 and 1.6 of the
    trait. An artery of 12 um and less has none, nor has a twig of 15 um and less,
    nor a vein; between, the sleeve grows with the lumen."""
    plan, row = plan_by_hand(SLEEVES)
    drawn = fields.drawn(plan, SLEEVES_BOX, {})
    free_zone = UM * plan.layers.traits["free_zone"]
    radius_of = {name: 0.5 * UM * entry[3] for name, entry in SLEEVES.items()}

    def on(name: str) -> np.ndarray:
        """The node of a row and the points between on its segment."""
        segment = np.zeros(len(drawn.x), int) - 1
        segment[drawn.a] = drawn.segment
        return np.flatnonzero(segment == row[name])

    for name in ("wide", "fork", "up_1", "down_1"):
        nodes, radius = on(name), radius_of[name]
        assert len(nodes) >= 8, name
        assert not drawn.on_twig[nodes].any(), name
        assert (drawn.sleeve[nodes] >= radius + 0.4 * free_zone - 1e-15).all(), name
        assert (drawn.sleeve[nodes] <= radius + 1.6 * free_zone + 1e-15).all(), name
        assert drawn.has_sleeve[nodes].all(), name
    for name in ("thin", "up_3", "down_2", "vein_1", "vein_2"):
        nodes = on(name)
        assert len(nodes) >= 8, name
        assert (drawn.sleeve[nodes] == 0).all() and not drawn.has_sleeve[nodes].any(), name
    assert drawn.on_twig[on("up_3")].all() and drawn.on_twig[on("up_2")].all()
    assert drawn.on_twig[on("down_2")].all() and not drawn.on_twig[on("thin")].any()
    # half way between no sleeve and the whole one: an artery of 16 um, a twig of 17.5 um
    by_the_rule, factors = sleeves_by_the_rule(plan, drawn, near_fovea=False)
    for name in ("half", "up_2"):
        nodes = on(name)
        np.testing.assert_allclose(factors["a"][nodes], 0.5, atol=1e-12)
        whole = radius_of[name] + factors["clearance"][nodes]
        np.testing.assert_allclose(drawn.sleeve[nodes], 0.5 * whole, rtol=1e-12)
    np.testing.assert_allclose(drawn.sleeve, by_the_rule, rtol=1e-12, atol=1e-18)
    assert (factors["b"] == 1).all(), "every lower wall lies within 30 um of the sheet here"
    np.testing.assert_array_equal(drawn.has_sleeve, drawn.sleeve > drawn.radius + 0.002)
    np.testing.assert_array_equal(drawn.on_twig, factors["on_twig"])


def test_a_sleeve_ends_before_the_avascular_zone() -> None:
    """Where the box applies the rules of the fovea, an artery has no sleeve within
    50 um of the declared outline and its whole sleeve from 150 um outside it,
    whatever its lumen."""
    layers = Layers.of_seed(SEED)
    outline = edge_of(layers, 1)
    direction = 0.3
    edge = float(line_radius(outline, np.array([direction]))[0])
    beyond = (1.0, 0.6, 0.3, 0.2, 0.12, 0.08, 0.04, 0.02)
    rows: Rows = {}
    for number, outside in enumerate(beyond):
        r = edge + outside
        above = None if number == 0 else f"row_{number - 1}"
        rows[f"row_{number}"] = (
            above,
            r * math.cos(direction),
            r * math.sin(direction),
            24.0,
            ARTERY,
        )
    plan, _ = plan_by_hand(rows)
    box = (-0.1, 1.5, -0.4, 0.7)
    drawn = fields.drawn(plan, box, {})
    assert fields.BedFields(plan, drawn, box, {}).near_fovea
    outside = outside_of(outline, drawn.x, drawn.y)
    by_the_rule, factors = sleeves_by_the_rule(plan, drawn, near_fovea=True)
    np.testing.assert_allclose(drawn.sleeve, by_the_rule, rtol=1e-12, atol=1e-18)
    near, far = outside < 0.05, outside > 0.15
    assert near.sum() >= 3 and far.sum() >= 50 and (~near & ~far).sum() >= 5
    assert (drawn.sleeve[near] == 0).all() and not drawn.has_sleeve[near].any()
    assert (factors["f"][far] == 1).all() and (factors["a"] == 1).all()
    whole = (drawn.radius + factors["clearance"]) * factors["b"]
    np.testing.assert_allclose(drawn.sleeve[far], whole[far], rtol=1e-12)
    between = ~near & ~far
    assert (drawn.sleeve[between] > 0).all() and (
        drawn.sleeve[between] < whole[between]
    ).all()
    # a box that does not apply the rules of the fovea would not end the sleeve
    without, _ = sleeves_by_the_rule(plan, drawn, near_fovea=False)
    assert (without[near] > drawn.radius[near]).all()


def test_the_sleeves_of_a_grown_eye_are_those_of_the_rule(
    eye: wiring.EyePlan,
    fovea: tuple[fields.Drawn, fields.BedFields],
    nerve_head: tuple[fields.Drawn, fields.BedFields],
) -> None:
    """The sleeve number is (radius + clearance) x a x b x f on every node of an
    artery, whether or not it counts as a sleeve, and 0 on a vein; a node has a
    sleeve exactly where the number exceeds its radius by more than 2 um. A wide
    artery that rides high in a thick nerve fibre layer, the sheet far beneath it,
    has none."""
    for (drawn, bed_fields), near_fovea in ((fovea, True), (nerve_head, False)):
        assert bed_fields.near_fovea == near_fovea
        by_the_rule, factors = sleeves_by_the_rule(eye, drawn, near_fovea)
        np.testing.assert_allclose(drawn.sleeve, by_the_rule, rtol=1e-12, atol=1e-18)
        np.testing.assert_array_equal(drawn.on_twig, factors["on_twig"])
        np.testing.assert_array_equal(drawn.has_sleeve, drawn.sleeve > drawn.radius + 0.002)
        arteries = drawn.vtype == ARTERY
        assert (drawn.sleeve[~arteries] == 0).all() and not drawn.has_sleeve[~arteries].any()
        counts_as_none = arteries & (drawn.sleeve > 0) & ~drawn.has_sleeve
        assert counts_as_none.any(), "a number too small to count is still given"
        whole = arteries & (2000.0 * drawn.radius >= 20.0) & (factors["b"] == 1)
        whole &= factors["f"] == 1
        free_zone = UM * eye.layers.traits["free_zone"]
        assert whole.sum() > 500
        assert (drawn.sleeve[whole] >= drawn.radius[whole] + 0.4 * free_zone - 1e-15).all()
        assert (drawn.sleeve[whole] <= drawn.radius[whole] + 1.6 * free_zone + 1e-15).all()
    drawn, _ = nerve_head
    _, factors = sleeves_by_the_rule(eye, drawn, near_fovea=False)
    riding = (drawn.vtype == ARTERY) & (2000.0 * drawn.radius >= 20.0) & (factors["b"] == 0)
    assert riding.sum() > 20 and (drawn.sleeve[riding] == 0).all()
    assert ((factors["b"] > 0) & (factors["b"] < 1)).any()


def test_the_zone_that_a_bed_in_lines_keeps_free_beside_an_artery(
    eye: wiring.EyePlan,
    fovea: tuple[fields.Drawn, fields.BedFields],
    nerve_head: tuple[fields.Drawn, fields.BedFields],
) -> None:
    """In a field with side trees the lines keep away from an artery by the sleeve that its
    lumen has, told as a width beyond the wall: (radius + clearance) x a x f less the radius,
    and nothing where that is not more than 2 um. How deep the vessel lies does not matter,
    nor whether it is a twig: at the nodes of the drawn vessels it is the sleeve less the
    radius wherever these two take nothing from the sleeve, and an artery of 20 um that rides
    high above the sheet, which has no sleeve, has a whole zone. It is asked for any lumen at
    any place, as an artery of a side tree is: nothing up to 12 um and all of the clearance
    from 20 um on, away from the avascular zone."""
    free_zone = UM * eye.layers.traits["free_zone"]
    for (drawn, bed_fields), near_fovea in ((fovea, True), (nerve_head, False)):
        found = bed_fields.free_beside_an_artery(drawn.x, drawn.y, drawn.radius)
        _, factors = sleeves_by_the_rule(eye, drawn, near_fovea)
        by_lumen = np.clip((2000.0 * drawn.radius - 12.0) / 8.0, 0.0, 1.0)
        reach = (drawn.radius + factors["clearance"]) * by_lumen * factors["f"]
        beyond = reach - drawn.radius
        due = np.where(beyond > 0.002, beyond, 0.0)
        np.testing.assert_allclose(found, due, rtol=1e-11, atol=1e-15)
        alike = drawn.has_sleeve & (factors["b"] == 1.0) & ~drawn.on_twig
        assert alike.sum() > 500
        sleeve = drawn.sleeve[alike] - drawn.radius[alike]
        np.testing.assert_allclose(found[alike], sleeve, rtol=1e-11)
    drawn, bed_fields = nerve_head
    riding = (drawn.vtype == ARTERY) & (2000.0 * drawn.radius >= 20.0) & ~drawn.has_sleeve
    zone = bed_fields.free_beside_an_artery(
        drawn.x[riding], drawn.y[riding], drawn.radius[riding]
    )
    assert riding.sum() > 20 and zone.min() >= 0.4 * free_zone - 1e-15
    assert zone.max() <= 1.6 * free_zone + 1e-15

    x, y = places_in((3.0, 5.0, -1.0, 1.0), 200)
    for lumen, most in ((8.0, 0.0), (12.0, 0.0), (20.0, 1.0), (60.0, 1.0)):
        zone = bed_fields.free_beside_an_artery(x, y, 0.5 * UM * lumen)
        assert zone.shape == x.shape
        assert np.ptp(zone) > 0.5 * free_zone if most else not zone.any()
    grid = np.meshgrid(x[:7], y[:5])
    assert bed_fields.free_beside_an_artery(*grid, 0.010).shape == (5, 7)
    no_sleeves = fields.BedFields(eye, drawn, NERVE_HEAD, {"sleeve_scale": 0.0})
    assert not no_sleeves.free_beside_an_artery(x, y, 0.020).any()


def test_a_place_lies_in_a_sleeve_when_it_is_nearer_than_the_sleeve_of_the_nearest_node(
    eye: wiring.EyePlan, fovea: tuple[fields.Drawn, fields.BedFields]
) -> None:
    """A place is in a sleeve when the nearest node that has a sleeve, looked for
    within 0.2 mm, is nearer than its sleeve reaches. A node that has a sleeve lies in
    its own; the nodes without one are looked at like any place."""
    drawn, bed_fields = fovea
    sleeved = np.flatnonzero(drawn.has_sleeve)
    assert bed_fields.in_sleeve(drawn.x[sleeved], drawn.y[sleeved]).all()
    x, y = places_in(FOVEA, 20000, pad=PAD)
    apart, nearest = cKDTree(np.column_stack([drawn.x[sleeved], drawn.y[sleeved]])).query(
        np.column_stack([x, y])
    )
    by_the_rule = (apart <= 0.2) & (apart <= drawn.sleeve[sleeved[nearest]])
    found = bed_fields.in_sleeve(x, y)
    clear = np.abs(apart - drawn.sleeve[sleeved[nearest]]) > 1e-9
    np.testing.assert_array_equal(found[clear], by_the_rule[clear])
    veins = drawn.vtype == VEIN
    assert 0 < bed_fields.in_sleeve(drawn.x[veins], drawn.y[veins]).sum() < veins.sum()


#######################
# What is barred      #
#######################


def test_the_superficial_bed_may_not_enter_the_zone_the_nerve_head_and_the_sleeves(
    eye: wiring.EyePlan,
    fovea: tuple[fields.Drawn, fields.BedFields],
    nerve_head: tuple[fields.Drawn, fields.BedFields],
) -> None:
    """The barrier of the superficial bed is 1 or more inside the declared outline of
    the avascular zone and inside 0.98 disc radii, and 0 farther than its band
    outside every edge: 4 um outside the outline, 12 um outside the nerve head, 2 um
    outside every sleeve. It is the depth of the rule everywhere."""
    disc, disc_radius = eye.anat["disc"], eye.anat["disc_radius"]
    outline = edge_of(eye.layers, 1)
    for (drawn, bed_fields), box in ((fovea, FOVEA), (nerve_head, NERVE_HEAD)):
        x, y = places_in(box, 30000, pad=PAD)
        if box is FOVEA:
            turn, r = places_in((-np.pi, np.pi, 0.0, 0.45), 5000, seed=1)
            x, y = np.r_[x, r * np.cos(turn)], np.r_[y, r * np.sin(turn)]
        depth, out_x, out_y = bed_fields.barrier(1, x, y)
        by_the_rule, deepest = barrier_by_the_rule(eye, drawn, 1, bed_fields.near_fovea, x, y)
        np.testing.assert_allclose(depth, by_the_rule, rtol=1e-9, atol=1e-9)
        np.testing.assert_allclose(np.hypot(out_x, out_y)[depth > 0], 1.0, atol=1e-12)
        from_disc = np.hypot(x - disc[0], y - disc[1])
        on_the_head = from_disc <= 0.98 * disc_radius
        assert (depth[on_the_head] >= 1).all()
        zone = outside_of(outline, x, y)
        if bed_fields.near_fovea:
            assert (zone <= 0).sum() > 500 and (depth[zone <= 0] >= 1).all()
            # out of the zone, where it is the deepest barrier: away from the fovea
            of_the_zone = (deepest == 2) & (depth > 0)
            assert of_the_zone.sum() > 500 and not on_the_head.any()
            r = np.hypot(x, y)
            np.testing.assert_allclose(
                out_x[of_the_zone] * r[of_the_zone], x[of_the_zone], atol=1e-12
            )
            np.testing.assert_allclose(
                out_y[of_the_zone] * r[of_the_zone], y[of_the_zone], atol=1e-12
            )
        else:
            assert on_the_head.sum() > 500 and (zone > 1.0).all()
            # out of the nerve head, where it is the deepest barrier: away from its centre
            of_the_head = (deepest == 0) & (depth > 0)
            assert of_the_head.sum() > 500 and (deepest < 2).all()
            away = (x - disc[0])[of_the_head], (y - disc[1])[of_the_head]
            np.testing.assert_allclose(
                out_x[of_the_head] * from_disc[of_the_head], away[0], atol=1e-12
            )
            np.testing.assert_allclose(
                out_y[of_the_head] * from_disc[of_the_head], away[1], atol=1e-12
            )
        sleeved = np.flatnonzero(drawn.has_sleeve)
        places = np.column_stack([drawn.x[sleeved], drawn.y[sleeved]])
        apart, nearest = cKDTree(places).query(np.column_stack([x, y]))
        clear = apart > drawn.sleeve[sleeved[nearest]] + 0.002
        clear &= from_disc > 0.98 * disc_radius + 0.012
        clear &= zone > 0.004
        assert clear.sum() > 10000 and (depth[clear] == 0).all()
        # out of a sleeve: away from the node whose sleeve it is
        in_a_sleeve = (deepest == 1) & (depth > 0)
        assert in_a_sleeve.sum() > 1000
        away = (x - places[nearest, 0])[in_a_sleeve], (y - places[nearest, 1])[in_a_sleeve]
        np.testing.assert_allclose(
            out_x[in_a_sleeve] * apart[in_a_sleeve], away[0], atol=1e-12
        )
        np.testing.assert_allclose(
            out_y[in_a_sleeve] * apart[in_a_sleeve], away[1], atol=1e-12
        )
        # a place in a sleeve is barred, whatever else bars it
        in_one = bed_fields.in_sleeve(x, y)
        assert in_one.sum() > 500 and (depth[in_one] >= 1).all()


@pytest.mark.parametrize("bed", [2, 3])
def test_a_deeper_bed_may_not_enter_its_inner_edge_the_zone_and_the_nerve_head(
    bed: int,
    eye: wiring.EyePlan,
    fovea: tuple[fields.Drawn, fields.BedFields],
    nerve_head: tuple[fields.Drawn, fields.BedFields],
) -> None:
    """The barrier of the intermediate and of the deep bed is 1 or more inside the
    declared outline and 15 um about it, whatever the ragged edge of the bed says, and
    inside 0.98 disc radii; it is 0 farther than its band outside every edge; and out
    of an inner edge is away from the fovea. A sleeve bars nothing here."""
    drawn, bed_fields = fovea
    outline, edge = edge_of(eye.layers, 1), edge_of(eye.layers, bed)
    turn, r = places_in((-np.pi, np.pi, 0.0, 1.0), 30000, seed=bed)
    x, y = r * np.cos(turn), r * np.sin(turn)
    depth, out_x, out_y = bed_fields.barrier(bed, x, y)
    by_the_rule, deepest = barrier_by_the_rule(eye, drawn, bed, True, x, y)
    np.testing.assert_allclose(depth, by_the_rule, rtol=1e-9, atol=1e-9)
    zone = outside_of(outline, x, y)
    kept = zone <= 0.015
    assert kept.sum() > 2000 and (depth[kept] >= 1).all()
    ragged = (deepest == 1) & (depth > 0)
    held_by_the_zone = (deepest == 2) & (depth > 0)
    # the intermediate bed begins just outside the zone, so that what is kept about the
    # zone is deeper than its own edge nearly everywhere; the deep bed begins farther out
    assert ragged.sum() > (50 if bed == 2 else 1000) and held_by_the_zone.sum() > 1000
    band, rough = P["edge_band"][bed - 2], P["edge_rough"][bed - 2]
    clear = (outside_of(edge, x, y) > 0.15 * band + 2.0 * rough) & (zone > 0.015 + 0.012)
    assert clear.sum() > 10000 and (depth[clear] == 0).all()
    barred = depth > 0
    np.testing.assert_allclose(out_x[barred] * r[barred], x[barred], atol=1e-12)
    np.testing.assert_allclose(out_y[barred] * r[barred], y[barred], atol=1e-12)
    # the edge is ragged: places at one distance outside it, beyond what is kept about
    # the zone, are barred here and not there
    at_one_distance = np.abs(outside_of(edge, x, y) - (0.035 if bed == 2 else 0.005)) < 0.003
    at_one_distance &= zone > 0.015 + 0.012
    assert at_one_distance.sum() > 100
    assert 0.02 < (depth[at_one_distance] > 0).mean() < 0.98
    sleeved = np.flatnonzero(drawn.has_sleeve)
    assert (bed_fields.barrier(bed, drawn.x[sleeved], drawn.y[sleeved])[0] == 0).mean() > 0.9

    drawn, bed_fields = nerve_head
    x, y = places_in(NERVE_HEAD, 20000, pad=PAD)
    depth, out_x, out_y = bed_fields.barrier(bed, x, y)
    by_the_rule, _ = barrier_by_the_rule(eye, drawn, bed, False, x, y)
    np.testing.assert_allclose(depth, by_the_rule, rtol=1e-9, atol=1e-9)
    disc, disc_radius = eye.anat["disc"], eye.anat["disc_radius"]
    from_disc = np.hypot(x - disc[0], y - disc[1])
    assert (depth[from_disc <= 0.98 * disc_radius] >= 1).all()
    assert (depth[from_disc > 0.98 * disc_radius + 0.012] == 0).all()
    # far from the fovea the two deeper beds are barred from the same: the nerve head
    np.testing.assert_array_equal(depth, bed_fields.barrier(5 - bed, x, y)[0])


@pytest.mark.parametrize("bed", [2, 3])
def test_the_rim_is_the_margin_of_the_inner_edge_alone(
    bed: int,
    eye: wiring.EyePlan,
    fovea: tuple[fields.Drawn, fields.BedFields],
    nerve_head: tuple[fields.Drawn, fields.BedFields],
) -> None:
    """The rim of a deeper bed is how deep a place lies before its ragged inner edge,
    not held at 0 and without the zone and the nerve head: 1 where the place lies
    0.85 of the band inside the edge, less by one per band outward, more or less by
    the roughness of the edge. A box that does not apply the rules of the fovea has
    none."""
    _, bed_fields = fovea
    turn, r = places_in((-np.pi, np.pi, 0.05, 1.2), 20000, seed=10 + bed)
    x, y = r * np.cos(turn), r * np.sin(turn)
    depth, out_x, out_y = bed_fields.rim(bed, x, y)
    band, rough = P["edge_band"][bed - 2], P["edge_rough"][bed - 2]
    wave = np.clip(noise_of("edge", (0.06, 0.18), bed - 2, x, y), -2.0, 2.0)
    smooth = (0.15 * band - outside_of(edge_of(eye.layers, bed), x, y)) / band
    np.testing.assert_allclose(depth, smooth + rough / band * wave, rtol=1e-9, atol=1e-9)
    assert depth.min() < -10 and depth.max() > 3
    assert np.abs(depth - smooth).max() <= 2.0 * rough / band + 1e-9
    np.testing.assert_allclose(out_x * r, x, atol=1e-12)
    np.testing.assert_allclose(out_y * r, y, atol=1e-12)
    whole = bed_fields.barrier(bed, x, y)[0]
    assert (whole >= np.maximum(depth, 0.0) - 1e-12).all()

    _, far = nerve_head
    x, y = places_in(NERVE_HEAD, 500, pad=PAD)
    depth, out_x, out_y = far.rim(bed, x, y)
    assert (depth == 0).all()
    np.testing.assert_allclose(out_x * np.hypot(x, y), x, atol=1e-12)


def test_of_two_barriers_the_deeper_counts_and_of_equal_ones_the_first() -> None:
    """Where a place lies in the margins of two barriers, its depth and its direction
    are those of the deeper, and of the first where they are equally deep; a depth
    below 0 is 0."""
    first = (np.array([0.5, 0.5, -2.0, 0.2]), np.ones(4), np.zeros(4))
    second = (np.array([0.5, 0.7, -1.0, 0.1]), np.zeros(4), np.ones(4))
    depth, out_x, out_y = fields._deepest(first, second)
    np.testing.assert_array_equal(depth, [0.5, 0.7, 0.0, 0.2])
    np.testing.assert_array_equal(out_x, [1.0, 0.0, 0.0, 1.0])
    np.testing.assert_array_equal(out_y, [0.0, 1.0, 1.0, 0.0])


#######################
# The lattice         #
#######################


def test_length_and_axis_are_read_on_a_lattice_at_absolute_coordinates(
    eye: wiring.EyePlan, skew: tuple[fields.Drawn, fields.BedFields]
) -> None:
    """The length asked of a bed and the axis of a bed at a place are those of the
    centre of the cell of 20 um that holds the place: two places of one cell read the
    same numbers, and the numbers are those of the rule at the centre."""
    drawn, bed_fields = skew
    bed_fields.set_collecting(*NO_VENULES)
    x, y = places_in(SKEW, 4000, pad=PAD)
    centre_x, centre_y = cell_centres(x, y)
    assert np.abs(x - centre_x).max() <= 0.5 * PITCH and np.abs(x - centre_x).max() > 0.009
    corner_x = centre_x + 0.4999 * PITCH * np.where(x > centre_x, -1.0, 1.0)
    corner_y = centre_y - 0.4999 * PITCH * np.where(y > centre_y, -1.0, 1.0)
    for bed in (1, 2, 3):
        asked = bed_fields.length(bed, x, y)
        np.testing.assert_array_equal(asked, bed_fields.length(bed, centre_x, centre_y))
        np.testing.assert_array_equal(asked, bed_fields.length(bed, corner_x, corner_y))
        by_the_rule = asked_by_the_rule(eye, bed, True, centre_x, centre_y)
        np.testing.assert_allclose(asked, by_the_rule, rtol=1e-12)
        assert len(np.unique(asked)) > 1000
        axis = bed_fields.axis(bed, x, y)
        for mine, theirs, moved in zip(
            axis,
            bed_fields.axis(bed, centre_x, centre_y),
            bed_fields.axis(bed, corner_x, corner_y),
        ):
            np.testing.assert_array_equal(mine, theirs)
            np.testing.assert_array_equal(mine, moved)
        np.testing.assert_allclose(np.hypot(axis[0], axis[1]), 1.0, atol=1e-12)
        assert axis[2].min() >= 0 and axis[2].max() <= 1
        for k in range(0, len(x), 80):
            angle, coherence = axis_by_the_rule(
                eye, drawn, bed, True, centre_x[k], centre_y[k], NO_VENULES
            )
            assert axis[2][k] == pytest.approx(coherence, abs=1e-9), (bed, k)
            if coherence > 1e-6:
                found = float(as_angle(axis[0][k], axis[1][k]))
                assert float(apart_as_axes(found, angle)) < 1e-6 / coherence, (bed, k)


def test_a_place_reads_the_same_numbers_in_every_box(
    eye: wiring.EyePlan,
    wide: tuple[fields.Drawn, fields.BedFields],
    fovea: tuple[fields.Drawn, fields.BedFields],
    skew: tuple[fields.Drawn, fields.BedFields],
) -> None:
    """Two boxes of one eye give a place the same numbers, to the last bit. What is
    read of the place alone is the same all over the padded box of the smaller one:
    the length that is asked, the inner edges with their barriers, the depth of the
    deep bed, the share of the waviness, the axis of the deep bed. What reads the
    drawn vessels is the same where the smaller box holds what is read of them: the
    nearest drawn artery and vein of a cell (0.3 mm) for the axes of the two upper
    beds, the nearest node under which the sheet is lowered (0.08 mm) and the nearest
    sleeve (0.2 mm), each with what such a node reads itself."""
    for _, bed_fields in (wide, fovea, skew):
        bed_fields.set_collecting(*NO_VENULES)
    narrow, larger = skew[1], fovea[1]
    x, y = places_in(SKEW, 6000, pad=PAD)
    for bed in (1, 2, 3):
        np.testing.assert_array_equal(narrow.length(bed, x, y), larger.length(bed, x, y))
        np.testing.assert_array_equal(narrow.outside(bed, x, y), larger.outside(bed, x, y))
    for bed in (2, 3):
        for mine, theirs in zip(narrow.barrier(bed, x, y), larger.barrier(bed, x, y)):
            np.testing.assert_array_equal(mine, theirs)
        for mine, theirs in zip(narrow.rim(bed, x, y), larger.rim(bed, x, y)):
            np.testing.assert_array_equal(mine, theirs)
        np.testing.assert_array_equal(narrow.exists(bed, x, y), larger.exists(bed, x, y))
    for mine, theirs in zip(narrow.axis(3, x, y), larger.axis(3, x, y)):
        np.testing.assert_array_equal(mine, theirs)
    np.testing.assert_array_equal(narrow.depth(3, x, y), larger.depth(3, x, y))
    np.testing.assert_array_equal(narrow.warp_share(x, y), larger.warp_share(x, y))
    np.testing.assert_array_equal(narrow.outline, larger.outline)

    narrow, larger = fovea[1], wide[1]
    reads = reach_of_a_node(eye) + 0.2
    x, y = places_in(FOVEA, 20000, seed=1, pad=-reads)
    assert x.max() - x.min() > 1.2 and y.max() - y.min() > 1.2
    for bed in (1, 2):
        for mine, theirs in zip(narrow.axis(bed, x, y), larger.axis(bed, x, y)):
            np.testing.assert_array_equal(mine, theirs)
    in_one = narrow.in_sleeve(x, y)
    assert 500 < in_one.sum() < 0.5 * len(x)
    np.testing.assert_array_equal(in_one, larger.in_sleeve(x, y))
    lowered = narrow.depth(1, x, y)
    assert (lowered > eye.layers.bed_depth(1, x, y)).sum() > 500
    np.testing.assert_array_equal(lowered, larger.depth(1, x, y))
    for mine, theirs in zip(narrow.barrier(1, x, y), larger.barrier(1, x, y)):
        np.testing.assert_array_equal(mine, theirs)


def test_a_place_beyond_the_lattice_reads_the_cell_of_its_border(
    eye: wiring.EyePlan, skew: tuple[fields.Drawn, fields.BedFields]
) -> None:
    """The lattice has the cells that the padded box touches and one cell more on
    every side: a place in one of those outermost cells reads the cell that holds
    it, and a place farther out reads the nearest cell of the border."""
    _, bed_fields = skew
    bed_fields.set_collecting(*NO_VENULES)
    x0, x1, y0, y1 = SKEW
    assert bed_fields.padded_box == (x0 - PAD, x1 + PAD, y0 - PAD, y1 + PAD)
    assert bed_fields.box == SKEW
    lowest = (math.floor((x0 - PAD) / PITCH) - 1, math.floor((y0 - PAD) / PITCH) - 1)
    highest = (math.floor((x1 + PAD) / PITCH) + 1, math.floor((y1 + PAD) / PITCH) + 1)
    columns = np.arange(lowest[0], highest[0] + 1)
    rows = np.arange(lowest[1], highest[1] + 1)
    assert len(columns) == 90 and len(rows) == 71
    # the outermost cells of the four sides, and the direction that leads out of each
    sides = {
        "left": (np.full(len(rows), lowest[0]), rows, (-1.0, 0.0)),
        "right": (np.full(len(rows), highest[0]), rows, (1.0, 0.0)),
        "below": (columns, np.full(len(columns), lowest[1]), (0.0, -1.0)),
        "above": (columns, np.full(len(columns), highest[1]), (0.0, 1.0)),
    }
    for side, (column, row, out) in sides.items():
        centre = (column + 0.5) * PITCH, (row + 0.5) * PITCH
        in_the_cell = centre[0] + 0.3 * PITCH, centre[1] - 0.4 * PITCH
        far_out = centre[0] + 3.0 * out[0], centre[1] + 3.0 * out[1]
        for bed in (1, 2, 3):
            own = bed_fields.length(bed, *in_the_cell)
            by_the_rule = asked_by_the_rule(eye, bed, True, *centre)
            np.testing.assert_allclose(own, by_the_rule, rtol=1e-12, err_msg=side)
            assert len(np.unique(own)) > 10, side
            np.testing.assert_array_equal(bed_fields.length(bed, *far_out), own, side)
            for mine, theirs in zip(
                bed_fields.axis(bed, *far_out), bed_fields.axis(bed, *in_the_cell)
            ):
                np.testing.assert_array_equal(mine, theirs, side)
    # a corner far out reads the corner cell
    corners = np.array([lowest[0], highest[0]]), np.array([lowest[1], highest[1]])
    np.testing.assert_array_equal(
        bed_fields.length(1, np.array([-50.0, 50.0]), np.array([-50.0, 50.0])),
        bed_fields.length(1, (corners[0] + 0.5) * PITCH, (corners[1] + 0.5) * PITCH),
    )


def test_the_length_asked_of_a_bed_is_that_of_the_layers_with_a_patchiness_and_a_dip(
    eye: wiring.EyePlan,
    fovea: tuple[fields.Drawn, fields.BedFields],
    nerve_head: tuple[fields.Drawn, fields.BedFields],
) -> None:
    """What is asked of a bed is ``Layers.bed_length`` times a patchiness between
    exp(-0.24) and exp(0.24), and for the superficial bed up to 17 % less in a band
    from 0.03 to 0.75 mm outside the declared outline, deepest at 0.27 mm. The deeper
    beds have no dip, and a box far from the fovea has none."""
    _, bed_fields = fovea
    layers = eye.layers
    turn, r = places_in((-np.pi, np.pi, 0.0, 1.6), 20000, seed=3)
    x, y = cell_centres(r * np.cos(turn), r * np.sin(turn))
    outside = outside_of(edge_of(layers, 1), x, y)
    for bed in (1, 2, 3):
        asked = bed_fields.length(bed, x, y)
        np.testing.assert_allclose(asked, asked_by_the_rule(eye, bed, True, x, y), rtol=1e-12)
        ratio = asked / layers.bed_length(bed, x, y)
        patch = np.exp(0.12 * np.clip(noise_of("patch", (0.25, 0.7), bed - 1, x, y), -2, 2))
        assert patch.min() >= 0.999999 * math.exp(-0.24)
        assert patch.max() <= 1.000001 * math.exp(0.24)
        assert patch.std() > 0.08
        dip = ratio / patch
        if bed > 1:
            np.testing.assert_allclose(dip, 1.0, rtol=1e-12)
            continue
        no_dip = (outside <= 0.03) | (outside >= 0.75)
        np.testing.assert_allclose(dip[no_dip], 1.0, rtol=1e-12)
        assert no_dip.sum() > 1000 and (dip[~no_dip] < 1).all()
        assert dip.min() == pytest.approx(0.83, abs=2e-3)
        assert outside[np.argmin(dip)] == pytest.approx(0.27, abs=0.02)
    _, far = nerve_head
    x, y = cell_centres(*places_in(NERVE_HEAD, 3000, pad=PAD))
    for bed in (1, 2, 3):
        np.testing.assert_allclose(
            far.length(bed, x, y), asked_by_the_rule(eye, bed, False, x, y), rtol=1e-12
        )


# The passes of (1, 2, 1) / 4 by which a field smooths the length of its side trees.
PASSES = 18


def pieces_by_hand(box: Box, count: int, seed: int) -> tuple[np.ndarray, ...]:
    """So many straight pieces of 10 um spread over a box, each from (from_x, from_y) to
    (x, y), denser in the right half of the box: x, y, from_x, from_y."""
    drawn = np.random.default_rng(seed)
    x0, x1, y0, y1 = box
    from_x = np.r_[
        drawn.uniform(x0, x1, count // 4), drawn.uniform(0.5 * (x0 + x1), x1, count)
    ]
    from_y = drawn.uniform(y0, y1, len(from_x))
    turn = drawn.uniform(-np.pi, np.pi, len(from_x))
    return from_x + 0.01 * np.cos(turn), from_y + 0.01 * np.sin(turn), from_x, from_y


def near_by_the_rule(
    pieces: tuple[np.ndarray, ...], x: np.ndarray, y: np.ndarray, passes: int
) -> np.ndarray:
    """The length of pieces near the cells of places, mm per mm^2, stated a second time:
    the length of the pieces whose middle lies in a cell, over the area of the cell,
    weighted over the cells about a cell by the binomial of twice ``passes`` steps
    along x and along y, which is what so many passes of (1, 2, 1) / 4 come to."""
    to_x, to_y, from_x, from_y = pieces
    long = np.hypot(to_x - from_x, to_y - from_y)
    column = np.floor(0.5 * (to_x + from_x) / PITCH).astype(int)
    row = np.floor(0.5 * (to_y + from_y) / PITCH).astype(int)
    weights = np.array([math.comb(2 * passes, k) for k in range(2 * passes + 1)], dtype=float)
    weights /= weights.sum()
    cells = {}
    for i, j in set(
        zip(
            np.floor(x / PITCH).astype(int).tolist(), np.floor(y / PITCH).astype(int).tolist()
        )
    ):
        about = (np.abs(column - i) <= passes) & (np.abs(row - j) <= passes)
        share = weights[column[about] - i + passes] * weights[row[about] - j + passes]
        cells[i, j] = float((share * long[about]).sum()) / (PITCH * PITCH)
    at = zip(
        np.floor(x / PITCH).astype(int).tolist(), np.floor(y / PITCH).astype(int).tolist()
    )
    return np.array([cells[cell] for cell in at])


def test_the_length_of_the_side_trees_is_taken_off_what_the_superficial_bed_is_asked(
    eye: wiring.EyePlan,
) -> None:
    """Told the pieces of the side trees of an eye, the fields take their length near
    every cell of the lattice off what the superficial bed is asked there, and not
    below 0: a piece counts in the cell of its middle with its length, and the sums by
    cell are smoothed by 18 passes of (1, 2, 1) / 4 along x and along y. And the bed has
    no dip round the avascular zone any more, whatever ``foveal_dip`` says. The two deeper
    beds are asked what they were, nothing else that the fields give is another, and
    without the call the fields are those of a field without side trees.

    Two boxes that hold a cell give it the same number to the last bit, given the same
    pieces: also where one box holds pieces that the lattice of the other does not
    reach, and in the outermost cells of a lattice. What was given last counts."""
    pieces = pieces_by_hand(WIDE, 60_000, seed=41)
    boxes = {"skew": SKEW, "fovea": FOVEA, "wide": WIDE}
    told = {name: of_a_box(eye, box)[1] for name, box in boxes.items()}
    plain = of_a_box(eye, SKEW)[1]
    x, y = places_in(SKEW, 6000, seed=5, pad=PAD)
    before = {bed: plain.length(bed, x, y) for bed in (1, 2, 3)}
    with_a_dip, before[1] = before[1], without_a_dip(eye, SKEW).length(1, x, y)
    assert (with_a_dip <= before[1]).all() and (with_a_dip < 0.9 * before[1]).sum() > 200
    for bed_fields in told.values():
        bed_fields.set_collecting(*NO_VENULES)
        bed_fields.set_side_trees(*pieces, PASSES)
    plain.set_collecting(*NO_VENULES)
    after = {bed: told["skew"].length(bed, x, y) for bed in (1, 2, 3)}

    near = near_by_the_rule(pieces, x, y, PASSES)
    np.testing.assert_allclose(
        after[1], np.maximum(before[1] - near, 0.0), rtol=1e-9, atol=1e-9
    )
    assert near.min() >= 0.0 and near.max() > before[1].max()
    assert (after[1] == 0.0).sum() > 50 and (after[1] > 5.0).sum() > 50
    assert (after[1] <= before[1]).all() and after[1].min() == 0.0
    for bed in (2, 3):
        np.testing.assert_array_equal(after[bed], before[bed])
    for mine, theirs in zip(told["skew"].axis(1, x, y), plain.axis(1, x, y)):
        np.testing.assert_array_equal(mine, theirs)
    np.testing.assert_array_equal(told["skew"].depth(1, x, y), plain.depth(1, x, y))
    np.testing.assert_array_equal(plain.length(1, x, y), with_a_dip)

    # the same bits in every box that holds a cell: the outermost cells of the smaller
    # box are cells inside the larger ones
    for name in ("fovea", "wide"):
        np.testing.assert_array_equal(told[name].length(1, x, y), after[1], name)
    at_the_border = ~fields.in_box(SKEW, x, y, PAD - PITCH)
    assert at_the_border.sum() > 200 and (after[1][at_the_border] > 0.0).any()

    # with no pass a cell is asked less by the pieces of its own cell alone, and with
    # no piece the bed is asked what it was, without the dip
    told["skew"].set_side_trees(*pieces, 0)
    alone = told["skew"].length(1, x, y)
    np.testing.assert_allclose(
        alone,
        np.maximum(before[1] - near_by_the_rule(pieces, x, y, 0), 0.0),
        rtol=1e-9,
        atol=1e-9,
    )
    assert not np.array_equal(alone, after[1])
    none = np.zeros(0)
    told["skew"].set_side_trees(none, none, none, none, PASSES)
    np.testing.assert_array_equal(told["skew"].length(1, x, y), before[1])


def near_to_the_bit(
    pieces: tuple[np.ndarray, ...],
    x: np.ndarray,
    y: np.ndarray,
    passes: int,
    along: tuple[str, str] = ("x", "y"),
) -> np.ndarray:
    """The length of pieces near the cells of places, mm per mm^2, by the arithmetic of
    the fields written out a second time, operation for operation.

    The length of a piece is the square root of the sum of the squares of its two
    extents. The pieces are summed by the cell of their middle, each sum in the order
    of the pieces, on a table that holds every cell within ``passes`` cells of a cell
    that is asked: a piece beyond it reaches none of those. The sums over the area of a
    cell are smoothed by ``passes`` passes of (1, 2, 1) / 4 along x and then by as many
    along y, each a quarter of the sum of the two neighbours plus half the cell, with 0
    beyond the table. ``along`` gives the two axes in another order, which is another
    arithmetic."""
    to_x, to_y, from_x, from_y = pieces
    dx, dy = to_x - from_x, to_y - from_y
    long = np.sqrt(dx * dx + dy * dy)
    column = np.floor(0.5 * (to_x + from_x) / PITCH).astype(int)
    row = np.floor(0.5 * (to_y + from_y) / PITCH).astype(int)
    at_column = np.floor(x / PITCH).astype(int)
    at_row = np.floor(y / PITCH).astype(int)
    first_column, first_row = int(at_column.min()) - passes, int(at_row.min()) - passes
    columns = int(at_column.max()) + passes + 1 - first_column
    rows = int(at_row.max()) + passes + 1 - first_row
    sums = [[0.0] * columns for _ in range(rows)]
    in_order = zip(
        (column - first_column).tolist(), (row - first_row).tolist(), long.tolist()
    )
    for i, j, length in in_order:
        if 0 <= i < columns and 0 <= j < rows:
            sums[j][i] += length
    near = np.array(sums) / (PITCH * PITCH)
    for axis in along:
        for _ in range(passes):
            if axis == "x":
                beside = np.pad(near, ((0, 0), (1, 1)))
                near = 0.25 * (beside[:, :-2] + beside[:, 2:]) + 0.5 * near
            else:
                beside = np.pad(near, ((1, 1), (0, 0)))
                near = 0.25 * (beside[:-2, :] + beside[2:, :]) + 0.5 * near
    return np.asarray(near[at_row - first_row, at_column - first_column])


def test_the_length_that_side_trees_take_off_keeps_its_arithmetic(
    eye: wiring.EyePlan,
) -> None:
    """What the superficial bed is asked enters its growth, where the last digit of a
    length is another course of a few capillaries: so the length that the side trees
    take off is held to its arithmetic, bit for bit, and not to a tolerance.

    Told pieces that are made by hand, the fields ask the superficial bed at every
    place exactly what a second statement of the rule gives, written out here: the
    sum of the lengths by cell in the order of the pieces, 18 passes of (1, 2, 1) / 4
    along x and then 18 along y with 0 beyond the table, and the larger of 0 and what is
    asked of a bed without a dip less that. The same with no pass at all. The order of
    the two axes is part of the rule: smoothed along y first the numbers are the same to
    twelve digits and are other numbers in their last bits, at more than a tenth of the
    places, so fields that took the passes in that order would not pass here."""
    assert PITCH == bed_params.PARAMS["axis_pitch"]
    pieces = pieces_by_hand(WIDE, 60_000, seed=41)
    bed_fields = of_a_box(eye, SKEW)[1]
    bed_fields.set_collecting(*NO_VENULES)
    x, y = places_in(SKEW, 6000, seed=5, pad=PAD)
    before = without_a_dip(eye, SKEW).length(1, x, y)

    bed_fields.set_side_trees(*pieces, PASSES)
    after = bed_fields.length(1, x, y)
    near = near_to_the_bit(pieces, x, y, PASSES)
    np.testing.assert_array_equal(after, np.maximum(before - near, 0.0))
    assert (after == 0.0).sum() > 50 and ((after > 0.0) & (after < before)).sum() > 3000
    np.testing.assert_allclose(near, near_by_the_rule(pieces, x, y, PASSES), rtol=1e-9)

    other_order = near_to_the_bit(pieces, x, y, PASSES, along=("y", "x"))
    np.testing.assert_allclose(other_order, near, rtol=1e-12)
    assert (other_order != near).mean() > 0.1
    assert (np.maximum(before - other_order, 0.0) != after).mean() > 0.1

    bed_fields.set_side_trees(*pieces, 0)
    np.testing.assert_array_equal(
        bed_fields.length(1, x, y),
        np.maximum(before - near_to_the_bit(pieces, x, y, 0), 0.0),
    )


@pytest.mark.parametrize(
    "given",
    [
        (np.zeros(3), np.zeros(3), np.zeros(3), np.zeros(2), 18),
        (np.zeros((3, 1)), np.zeros((3, 1)), np.zeros((3, 1)), np.zeros((3, 1)), 18),
        (np.zeros(3), np.array([0.0, np.nan, 0.0]), np.zeros(3), np.zeros(3), 18),
        (np.zeros(3), np.zeros(3), np.array([0.0, np.inf, 0.0]), np.zeros(3), 18),
        (0.0, 0.0, 0.0, 0.0, 18),
        (np.zeros(3), np.zeros(3), np.zeros(3), np.zeros(3), -1),
        (np.zeros(3), np.zeros(3), np.zeros(3), np.zeros(3), 1.5),
        (np.zeros(3), np.zeros(3), np.zeros(3), np.zeros(3), True),
        (np.zeros(3), np.zeros(3), np.zeros(3), np.zeros(3), "18"),
    ],
)
def test_side_trees_that_are_no_pieces_are_refused(
    given: tuple[Any, ...], skew: tuple[fields.Drawn, fields.BedFields]
) -> None:
    """The pieces of the side trees are four flat arrays of one length, all finite, and
    the passes a whole number from 0 up; anything else is refused in a sentence, and
    the fields are left as they were."""
    _, bed_fields = skew
    refusal = "pieces of the side trees|smoothed by a whole number of passes"
    with pytest.raises(ValueError, match=refusal):
        bed_fields.set_side_trees(*given)
    assert bed_fields._side_trees is None


#######################
# The axis            #
#######################


def test_between_an_artery_and_a_vein_the_axis_runs_from_the_one_to_the_other() -> None:
    """Between a drawn artery and a drawn vein that run side by side, the direction
    from the nearest node of the one to the nearest node of the other is a part of the
    axis of the superficial bed with the weight 1 and of that of the intermediate bed
    with the weight 0.5; the deep bed does not read the drawn vessels. Without the
    tissue's own orientation the axis between the two runs across, with these weights
    for its coherence. With it the axis leans away by no more than the two weights
    allow. Where one of the two vessels is farther than 0.3 mm, the axis is the
    tissue's own, with its weight for its coherence."""
    plan, _ = plan_by_hand(PAIR)
    drawn = fields.drawn(plan, PAIR_BOX, {})
    y = np.linspace(2.8, 3.2, 21)
    between = np.full(21, -6.0)
    across = fields.BedFields(plan, drawn, PAIR_BOX, {"axis_noise": (0.0, 0.0, 0.0)})
    across.set_collecting(*NO_VENULES)
    for bed, weight in ((1, 1.0), (2, 0.5)):
        ux, uy, coherence = across.axis(bed, between, y)
        assert (np.abs(ux) > 0.995).all(), "across the gap, along x"
        np.testing.assert_allclose(coherence, weight, rtol=5e-3)
    assert (across.axis(3, between, y)[2] == 0).all()

    usual = fields.BedFields(plan, drawn, PAIR_BOX, {})
    usual.set_collecting(*NO_VENULES)
    assert not usual.near_fovea
    # the tissue's own orientation weighs 0.25 at most in the superficial bed and 0.35
    # in the intermediate one: the weaker of two parts turns their mean by half the
    # angle whose sine is the ratio of the two weights, at most
    for bed, weight, own in ((1, 1.0, 0.25), (2, 0.5, 0.35)):
        ux, uy, coherence = usual.axis(bed, between, y)
        assert (np.abs(ux) > math.cos(0.5 * math.asin(own / weight)) - 0.005).all()
        assert (coherence > (weight - own) / max(weight + own, 1.0) - 0.005).all()
        assert coherence.max() - coherence.min() > 0.1

    x, y = cell_centres(*places_in(PAIR_BOX, 600, seed=4, pad=PAD))
    alone = np.abs(x + 6.0) > 0.21
    assert alone.sum() > 200 and (~alone).sum() > 100
    for bed in (1, 2, 3):
        ux, uy, coherence = usual.axis(bed, x, y)
        first = noise_of("axis", (0.4, 1.0), 2 * (bed - 1), x, y)
        second = noise_of("axis", (0.4, 1.0), 2 * (bed - 1) + 1, x, y)
        weight = P["axis_noise"][bed - 1] * np.clip(np.hypot(first, second), 0, 1)
        own = alone if bed < 3 else np.ones(len(x), bool)
        np.testing.assert_allclose(coherence[own], weight[own], rtol=1e-9)
        tissue_angle = np.mod(0.5 * np.arctan2(second, first), np.pi)
        assert apart_as_axes(as_angle(ux, uy), tissue_angle)[own].max() < 1e-9
        for k in np.flatnonzero(~alone)[:40]:
            angle, by_the_rule = axis_by_the_rule(plan, drawn, bed, False, x[k], y[k])
            assert coherence[k] == pytest.approx(by_the_rule, abs=1e-9)
            assert float(apart_as_axes(as_angle(ux[k], uy[k]), angle)) < 1e-6


def test_the_axis_of_the_deep_bed_leans_to_its_collecting_venules(
    eye: wiring.EyePlan, nerve_head: tuple[fields.Drawn, fields.BedFields]
) -> None:
    """The axis of the deep bed cannot be read before the collecting venules of the
    box are given. With them a place within their reach heads half for the nearest
    point of a venule and half for the foot of that venule, turned by its swirl; a
    box without a venule gives empty arrays. What was given last counts."""
    drawn, _ = nerve_head
    bed_fields = fields.BedFields(eye, drawn, NERVE_HEAD, {})
    x, y = cell_centres(*places_in((2.2, 3.2, -1.0, 0.0), 300, seed=5))
    with pytest.raises(RuntimeError, match="set_collecting"):
        bed_fields.axis(3, x, y)
    assert bed_fields.axis(1, x, y)[2].shape == x.shape, "the other beds do not wait"
    bed_fields.set_collecting(*NO_VENULES)
    without = bed_fields.axis(3, x, y)
    for k in range(0, len(x), 10):
        angle, coherence = axis_by_the_rule(eye, drawn, 3, False, x[k], y[k], NO_VENULES)
        assert without[2][k] == pytest.approx(coherence, abs=1e-9)
    assert without[2].max() <= 0.10 + 1e-12

    # a venule that runs from (2.6, -0.5) to its foot at (2.8, -0.5), and another far off
    along = np.linspace(0.0, 1.0, 21)
    points = np.column_stack([2.6 + 0.2 * along, np.full(21, -0.5)])
    points = np.vstack([points, [[3.1, 0.2]]])
    feet = np.vstack([np.tile([2.8, -0.5], (21, 1)), [[3.1, 0.2]]])
    swirl = np.r_[np.full(21, 0.3), -0.2]
    given = points.copy(), feet.copy(), swirl.copy()
    bed_fields.set_collecting(*given)
    for array in given:
        array[:] = np.nan  # the fields keep what they were given, not the arrays
    ux, uy, coherence = bed_fields.axis(3, x, y)
    apart = np.hypot(points[:, 0][None] - x[:, None], points[:, 1][None] - y[:, None]).min(
        axis=1
    )
    assert (coherence[(apart > 0.03) & (apart < 0.3)] > 0.9).all()
    np.testing.assert_array_equal(coherence[apart > 0.5], without[2][apart > 0.5])
    for k in range(len(x)):
        angle, by_the_rule = axis_by_the_rule(
            eye, drawn, 3, False, x[k], y[k], (points, feet, swirl)
        )
        assert coherence[k] == pytest.approx(by_the_rule, abs=1e-9), k
        if by_the_rule > 1e-3:
            assert float(apart_as_axes(as_angle(ux[k], uy[k]), angle)) < 1e-6, k
    # without the swirl a place beside the middle of the venule heads for it and its foot
    bed_fields.set_collecting(points, feet, np.zeros(22))
    ux, uy, coherence = bed_fields.axis(3, np.array([2.71]), np.array([-0.61]))
    assert coherence[0] > 0.9 and abs(ux[0]) < abs(uy[0]) and ux[0] * uy[0] > 0
    bed_fields.set_collecting(*NO_VENULES)
    for mine, theirs in zip(bed_fields.axis(3, x, y), without):
        np.testing.assert_array_equal(mine, theirs)


def test_about_the_fovea_the_beds_lean_round_it(
    eye: wiring.EyePlan, fovea: tuple[fields.Drawn, fields.BedFields]
) -> None:
    """Where a box applies the rules of the fovea, the two deeper beds lean round the
    fovea from inside their inner edge to 0.7 mm outside it, and the superficial bed
    leans along the zone in a band from 20 to 160 um outside the declared outline, in
    places and not all round. Nowhere else does the fovea turn an axis, and the axis
    is that of the rule."""
    drawn, bed_fields = fovea
    bed_fields.set_collecting(*NO_VENULES)
    straight = fields.BedFields(
        eye, drawn, FOVEA, {"axis_radial": 0.0, "axis_around": (0.0, 0.0)}
    )
    straight.set_collecting(*NO_VENULES)
    turn, r = places_in((-np.pi, np.pi, 0.2, 1.5), 3000, seed=6)
    x, y = cell_centres(r * np.cos(turn), r * np.sin(turn))
    for bed in (1, 2, 3):
        outside = outside_of(edge_of(eye.layers, bed), x, y)
        acts = (outside > 0.02) & (outside < 0.16) if bed == 1 else outside < 0.70
        assert acts.sum() > 150 and (~acts).sum() > 500
        ux, uy, coherence = bed_fields.axis(bed, x, y)
        turned = np.zeros(len(x), bool)
        for mine, theirs in zip((ux, uy, coherence), straight.axis(bed, x, y)):
            turned |= mine != theirs
        assert not turned[~acts].any()
        assert 0.5 < turned[acts].mean() < (0.98 if bed == 1 else 1.01)
        for k in np.union1d(np.arange(0, len(x), 15), np.flatnonzero(acts)[:150]):
            angle, by_the_rule = axis_by_the_rule(
                eye, drawn, bed, True, x[k], y[k], NO_VENULES
            )
            assert coherence[k] == pytest.approx(by_the_rule, abs=1e-9), (bed, k)
            if by_the_rule > 1e-3:
                assert float(apart_as_axes(as_angle(ux[k], uy[k]), angle)) < 1e-6, (bed, k)
    # just outside its inner edge the deep bed runs round the fovea
    round_the_fovea = np.mod(np.arctan2(y, x) + np.pi / 2.0, np.pi)
    just_outside = (outside > 0.0) & (outside < 0.3)
    off = apart_as_axes(as_angle(ux, uy), round_the_fovea)
    assert just_outside.sum() > 100 and np.median(off[just_outside]) < 0.1
    assert np.median(off[outside > 0.75]) > 0.5 and np.median(coherence[just_outside]) > 0.5


#######################
# Depth               #
#######################


def sheet_by_the_rule(
    plan: wiring.EyePlan, drawn: fields.Drawn, x: np.ndarray, y: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The depth of the superficial sheet at places by its rule, and what the rule
    reads there: the clear distance from the wall of the nearest drawn node, and the
    depth at which a capillary passes under that node."""
    layers = plan.layers
    sheet = layers.bed_depth(1, x, y)
    nearest, apart = nearest_node(drawn, x, y)
    from_the_wall = apart - drawn.radius[nearest]
    under = drawn.depth[nearest] + drawn.radius[nearest]
    under = under + 0.75 * UM * layers.traits["lumen"] + 0.002
    weight = np.where(apart < 0.08, 1.0 - smoothstep((from_the_wall - 0.004) / 0.016), 0.0)
    return np.maximum(sheet, sheet + (under - sheet) * weight), from_the_wall, under


def test_the_superficial_sheet_is_lowered_under_a_drawn_vessel(
    crossing: tuple[wiring.EyePlan, dict[str, int]],
    eye: wiring.EyePlan,
    skew: tuple[fields.Drawn, fields.BedFields],
) -> None:
    """The depth of the superficial bed is ``Layers.bed_depth`` but under a drawn
    vessel: beside the nearest node of a drawn piece within 0.08 mm the sheet lies at
    least below the lower wall of that vessel, the widest capillary and 2 um, wholly so
    within 4 um of the wall and not at all from 20 um. Where the sheet lies deeper
    than that by itself, it stays. The deep bed lies where the layer model has it;
    the intermediate bed has no depth by its place alone."""
    plan, _ = crossing
    drawn = fields.drawn(plan, CROSSING_BOX, {})
    bed_fields = fields.BedFields(plan, drawn, CROSSING_BOX, {})
    x, y = places_in((-6.4, -5.6, 2.6, 3.4), 6000, seed=7)
    x, y = np.r_[x, drawn.x], np.r_[y, drawn.y]
    sheet = plan.layers.bed_depth(1, x, y)
    by_the_rule, from_the_wall, under = sheet_by_the_rule(plan, drawn, x, y)
    found = bed_fields.depth(1, x, y)
    np.testing.assert_allclose(found, by_the_rule, rtol=0, atol=1e-12)
    far, close = from_the_wall > 0.020, from_the_wall < 0.004
    assert close.sum() > 300 and far.sum() > 3000
    np.testing.assert_array_equal(found[far], sheet[far])
    np.testing.assert_allclose(found[close], under[close], atol=1e-12)
    assert (found[close] > sheet[close] + 0.01).all(), "the retina is thin here: well below"
    assert (found >= sheet).all()
    np.testing.assert_array_equal(bed_fields.depth(3, x, y), plan.layers.bed_depth(3, x, y))
    with pytest.raises(ValueError, match="A depth that follows from the place alone"):
        bed_fields.depth(2, x, y)

    # a grown eye, about its fovea, where the sheet lies deep under thin vessels
    drawn, bed_fields = skew
    x, y = places_in(SKEW, 3000, seed=7)
    x, y = np.r_[x, drawn.x[::3]], np.r_[y, drawn.y[::3]]
    sheet = eye.layers.bed_depth(1, x, y)
    by_the_rule, from_the_wall, under = sheet_by_the_rule(eye, drawn, x, y)
    found = bed_fields.depth(1, x, y)
    np.testing.assert_allclose(found, by_the_rule, rtol=0, atol=1e-12)
    close = from_the_wall < 0.004
    stays, lowered = close & (under < sheet), close & (under > sheet)
    assert stays.sum() > 50 and lowered.sum() > 50
    np.testing.assert_array_equal(found[stays], sheet[stays])
    np.testing.assert_allclose(found[lowered], under[lowered], atol=1e-12)
    np.testing.assert_array_equal(bed_fields.depth(3, x, y), eye.layers.bed_depth(3, x, y))


def a_strand_between_two_junctions(
    start: tuple[float, float], pieces: int = 30
) -> dict[str, np.ndarray]:
    """A bed drawn by hand: one strand of ``pieces`` pieces of 10 um along x between
    two junctions, at each of which two short capillaries leave it. Node 0 and node
    ``pieces`` are the junctions."""
    x = list(start[0] + 0.010 * np.arange(pieces + 1))
    y = [start[1]] * (pieces + 1)
    a, b = list(range(pieces)), list(range(1, pieces + 1))
    strand, end_a, end_b = [0] * pieces, [0], [pieces]
    for junction in (0, pieces):
        for side in (-1.0, 1.0):
            x.append(x[junction] + 0.004 * side)
            y.append(y[junction] + 0.009 * side)
            a.append(junction)
            b.append(len(x) - 1)
            strand.append(len(end_a))
            end_a.append(junction)
            end_b.append(len(x) - 1)
    return dict(
        x=np.array(x),
        y=np.array(y),
        a=np.array(a),
        b=np.array(b),
        strand=np.array(strand),
        end_a=np.array(end_a),
        end_b=np.array(end_b),
        held=np.zeros(len(x), bool),
    )


def levels_of(strand_name: np.ndarray, x: np.ndarray, y: np.ndarray) -> tuple[Any, Any]:
    """The level, -1 or 1, of strands by their names and of junctions at places."""
    stream = tissue.STREAMS["levels"]
    cell_i, cell_j = tissue.cell_names(x, y)
    of_strand = np.where(tissue.hash01(KEY, stream, strand_name, 21) < 0.5, -1.0, 1.0)
    of_junction = np.where(tissue.hash01(KEY, stream, cell_i, cell_j, 22) < 0.5, -1.0, 1.0)
    return of_strand, of_junction


class Even(Layers):
    """A layer model whose beds lie at the same depth from place to place."""

    def depth_noise(self, bed: int, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.zeros(np.broadcast(x, y).shape)


def limits_of_the_intermediate_bed(
    layers: Layers, x: np.ndarray, y: np.ndarray
) -> tuple[Any, Any]:
    """The two limits between which a centre of the intermediate bed lies: the
    thickness that the layer model gives the bed, less 4.5 um at either limit."""
    surfaces, thickness = layers.boundaries(x, y), layers.thickness(x, y)
    top = surfaces["z_gcl_ipl"] + 0.6 * thickness["ipl"] + 0.0045
    bottom = surfaces["z_ipl_inl"] + 0.45 * thickness["inl"] - 0.0045
    return top, bottom


def test_a_strand_of_the_intermediate_bed_changes_its_level_within_25_um_of_a_junction() -> (
    None
):
    """Every strand keeps to one of two levels and every junction to one. A node
    inside a strand has the level of the strand, drawn towards that of either
    junction by what it lacks of 25 um along the strand from it, and held between the
    two levels: farther than 25 um from both it lies on the level of its strand, and
    nowhere else does the level change. The level is the same whichever end of the
    strand is called the first."""
    state, nodes, _ = by_hand(CROSSING)
    plan = wiring.eye_plan(state, nodes, EVERY_ROW, Even.of_state(state))
    drawn = fields.drawn(plan, CROSSING_BOX, {})
    bed_fields = fields.BedFields(plan, drawn, CROSSING_BOX, {})
    seen, held_between = set(), 0
    for number in range(90):
        # long strands, and short ones on which the two junctions pull at once
        pieces = 30 if number < 40 else 2 if number < 80 else 3 + number % 2
        start = (-6.4 + 0.0137 * (number % 40), 2.7 + 0.011 * (number % 40))
        graph = a_strand_between_two_junctions(start, pieces)
        names = tissue.hash_u64(KEY, tissue.STREAMS["lumen"], np.arange(5) + 10 * number)
        order = ("x", "y", "a", "b", "strand", "strand_name", "end_a", "end_b", "held")
        whole = dict(graph, strand_name=names)
        depth = bed_fields.intermediate_depth(*(whole[name] for name in order))
        top, bottom = limits_of_the_intermediate_bed(plan.layers, graph["x"], graph["y"])
        assert (bottom > top + 0.005).all()
        level = (depth - 0.5 * (top + bottom)) / (0.8 * 0.5 * (bottom - top))
        of_strand, of_junction = levels_of(names, graph["x"], graph["y"])
        junctions = np.r_[0, pieces, np.arange(pieces + 1, pieces + 5)]
        np.testing.assert_allclose(level[junctions], of_junction[junctions], atol=1e-9)
        along = 0.010 * np.arange(pieces + 1)
        drawn_to = (
            of_strand[0]
            + (of_junction[0] - of_strand[0]) * (1.0 - smoothstep(along / 0.025))
            + (of_junction[pieces] - of_strand[0])
            * (1.0 - smoothstep((along[-1] - along) / 0.025))
        )
        inside = slice(1, pieces)
        np.testing.assert_allclose(level[inside], np.clip(drawn_to, -1, 1)[inside], atol=1e-9)
        held_between += int((np.abs(drawn_to[inside]) > 1.2).sum())
        if pieces == 30:
            np.testing.assert_allclose(level[3:28], of_strand[0], atol=1e-9)
            seen.add((of_strand[0], of_junction[0], of_junction[30]))
            if of_strand[0] != of_junction[0]:
                assert abs(level[1] - of_strand[0]) > 0.3
                assert abs(level[2] - of_strand[0]) > 0.01
        # the other end called the first, and every piece written the other way round
        turned = dict(
            whole,
            a=graph["b"][::-1],
            b=graph["a"][::-1],
            strand=graph["strand"][::-1],
            end_a=graph["end_b"],
            end_b=graph["end_a"],
        )
        other_way = bed_fields.intermediate_depth(*(turned[name] for name in order))
        np.testing.assert_allclose(other_way, depth, rtol=0, atol=1e-15)
    assert len(seen) == 8, "every level of a strand met every level of its junctions"
    assert held_between >= 3, "two junctions pulled a node beyond their own level"


def test_every_node_of_the_intermediate_bed_lies_inside_the_thickness_of_the_bed(
    eye: wiring.EyePlan, nerve_head: tuple[fields.Drawn, fields.BedFields]
) -> None:
    """Where the bed has left the single sheet of the foveal slope, every node lies
    between the two limits of the bed, on its upper or its lower level with the
    variation of the depth from place to place; a held node is a junction whatever
    stands at it, and a ring without a junction lies on the level of its strand."""
    drawn, bed_fields = nerve_head
    layers = eye.layers
    x, y = places_in((2.2, 3.4, -1.2, 2.2), 3000, seed=8)
    assert (layers.blend(2, x, y) == 1).all()
    nothing, no_strand = np.zeros(0, int), np.zeros(0, np.uint64)
    depth = bed_fields.intermediate_depth(
        x, y, nothing, nothing, nothing, no_strand, nothing, nothing, np.zeros(len(x), bool)
    )
    top, bottom = limits_of_the_intermediate_bed(layers, x, y)
    assert (bottom > top + 0.01).all()
    assert (depth >= top - 1e-15).all() and (depth <= bottom + 1e-15).all()
    assert (depth < top + 1e-15).sum() > 100, "the limit is reached"
    _, of_junction = levels_of(no_strand, x, y)
    wave = layers.depth_noise(2, x, y)
    by_the_rule = 0.5 * (top + bottom) + 0.5 * (bottom - top) * np.clip(
        0.8 * of_junction + 0.2 * wave, -1.0, 1.0
    )
    np.testing.assert_allclose(depth, by_the_rule, rtol=0, atol=1e-12)
    upper = depth < 0.5 * (top + bottom)
    assert 0.4 < upper.mean() < 0.6 and (of_junction[upper] == -1).all()
    # where what is kept at the two limits leaves no thickness, a node lies in the middle
    without_room = fields.BedFields(eye, drawn, NERVE_HEAD, {"icp_keep_um": 40.0})
    depth = without_room.intermediate_depth(
        x, y, nothing, nothing, nothing, no_strand, nothing, nothing, np.zeros(len(x), bool)
    )
    assert (bottom - top < 2.0 * (0.040 - 0.0045) - 0.005).all()
    np.testing.assert_allclose(depth, 0.5 * (top + bottom), rtol=0, atol=1e-12)

    # a ring of twelve nodes without a junction, and the same ring with one node held
    turn = 2.0 * np.pi * np.arange(12) / 12
    ring_x, ring_y = 2.8 + 0.02 * np.cos(turn), 0.5 + 0.02 * np.sin(turn)
    a, b = np.arange(12), np.roll(np.arange(12), -1)
    name = tissue.hash_u64(KEY, tissue.STREAMS["lumen"], np.array([77]))
    alone = np.array([-1])
    free = bed_fields.intermediate_depth(
        ring_x, ring_y, a, b, np.zeros(12, int), name, alone, alone, np.zeros(12, bool)
    )
    of_strand, of_junction = levels_of(name, ring_x, ring_y)
    top, bottom = limits_of_the_intermediate_bed(layers, ring_x, ring_y)
    wave = layers.depth_noise(2, ring_x, ring_y)
    on_its_level = 0.5 * (top + bottom) + 0.5 * (bottom - top) * np.clip(
        0.8 * of_strand[0] + 0.2 * wave, -1.0, 1.0
    )
    np.testing.assert_allclose(free, on_its_level, rtol=0, atol=1e-12)
    held = np.zeros(12, bool)
    held[0] = True
    at_one = np.array([0])
    with_a_junction = bed_fields.intermediate_depth(
        ring_x, ring_y, a, b, np.zeros(12, int), name, at_one, at_one, held
    )
    own = 0.5 * (top + bottom) + 0.5 * (bottom - top) * np.clip(
        0.8 * of_junction + 0.2 * wave, -1.0, 1.0
    )
    assert with_a_junction[0] == pytest.approx(own[0], abs=1e-12)
    np.testing.assert_allclose(with_a_junction[4:9], on_its_level[4:9], rtol=0, atol=1e-12)


def test_towards_the_zone_the_intermediate_bed_joins_the_single_sheet(
    eye: wiring.EyePlan, fovea: tuple[fields.Drawn, fields.BedFields]
) -> None:
    """On the foveal slope the depth of a node gives way to the single sheet in the
    middle of the inner nuclear layer, less 2 um, by the blend of the layer model."""
    _, bed_fields = fovea
    layers = eye.layers
    turn, r = places_in((-np.pi, np.pi, 0.2, 0.8), 3000, seed=9)
    x, y = r * np.cos(turn), r * np.sin(turn)
    nothing, no_strand = np.zeros(0, int), np.zeros(0, np.uint64)
    depth = bed_fields.intermediate_depth(
        x, y, nothing, nothing, nothing, no_strand, nothing, nothing, np.zeros(len(x), bool)
    )
    top, bottom = limits_of_the_intermediate_bed(layers, x, y)
    _, of_junction = levels_of(no_strand, x, y)
    own = 0.5 * (top + bottom) + np.maximum(0.5 * (bottom - top), 0.0) * np.clip(
        0.8 * of_junction + 0.2 * layers.depth_noise(2, x, y), -1.0, 1.0
    )
    blend = layers.blend(2, x, y)
    assert (blend == 0).sum() > 50 and ((blend > 0) & (blend < 1)).sum() > 500
    by_the_rule = (1.0 - blend) * (layers.single_sheet(x, y) - 0.002) + blend * own
    np.testing.assert_allclose(depth, by_the_rule, rtol=0, atol=1e-12)
    on_the_sheet = blend == 0
    np.testing.assert_allclose(
        depth[on_the_sheet], layers.single_sheet(x, y)[on_the_sheet] - 0.002, atol=1e-15
    )


def test_an_intermediate_bed_in_lines_goes_up_and_down_within_its_thickness(
    eye: wiring.EyePlan,
    fovea: tuple[fields.Drawn, fields.BedFields],
    nerve_head: tuple[fields.Drawn, fields.BedFields],
) -> None:
    """Laid in lines the bed has at a place the depth of the layer model, and so much more or
    less as it is told there, between the two limits of its thickness less 4.5 um at either;
    towards the zone all of it gives way to the single sheet of the foveal slope, by the blend
    of the layer model. So however far it is to go up or down it leaves its thickness nowhere,
    and on the sheet it goes neither way."""
    layers = eye.layers
    turn, r = places_in((-np.pi, np.pi, 0.2, 0.8), 3000, seed=9)
    about_the_fovea = (r * np.cos(turn), r * np.sin(turn))
    farther_out = places_in((2.2, 3.4, -1.2, 2.2), 3000, seed=8)
    for (_, bed_fields), (x, y) in ((fovea, about_the_fovea), (nerve_head, farther_out)):
        top, bottom = limits_of_the_intermediate_bed(layers, x, y)
        middle, half = 0.5 * (top + bottom), np.maximum(0.5 * (bottom - top), 0.0)
        blend = layers.blend(2, x, y)
        sheet = layers.single_sheet(x, y) - 0.002
        highest, lowest = (
            (1.0 - blend) * sheet + blend * (middle + side * half) for side in (-1.0, 1.0)
        )
        for off in (0.0, 0.004, -0.004, 0.5, -0.5, 0.012 * np.sin(40.0 * x)):
            depth = bed_fields.intermediate_depth_in_lines(x, y, off)
            by_the_rule = np.minimum(
                np.maximum(layers.bed_depth(2, x, y) + blend * off, highest), lowest
            )
            np.testing.assert_allclose(depth, by_the_rule, rtol=0, atol=1e-12)
            on_the_sheet = blend == 0
            np.testing.assert_allclose(
                depth[on_the_sheet], sheet[on_the_sheet], rtol=0, atol=1e-12
            )
        as_deep_as_it_may = bed_fields.intermediate_depth_in_lines(x, y, 0.5)
        np.testing.assert_allclose(as_deep_as_it_may, lowest, rtol=0, atol=1e-12)
        inside = depth[blend == 1]
        assert (inside >= top[blend == 1] - 1e-12).all()
        assert (inside <= bottom[blend == 1] + 1e-12).all()
    assert (blend == 1).all() and (bottom > top + 0.01).all()
    # a place, a list and a table of places are answered in their shape
    assert bed_fields.intermediate_depth_in_lines(2.5, 0.3, 0.001).shape == ()
    assert bed_fields.intermediate_depth_in_lines(x[:6].reshape(2, 3), 0.3, 0.0).shape == (
        2,
        3,
    )


#######################
# The lines           #
#######################


def test_an_edge_is_a_polygon_that_is_read_as_a_line(
    eye: wiring.EyePlan, fovea: tuple[fields.Drawn, fields.BedFields]
) -> None:
    """The declared outline and the inner edges of the two deeper beds are polygons
    of the layer model. The radius of an edge in the direction of one of its points
    is the radius of that point, and between two neighbouring points it is linear in
    the direction, round the full circle; how far a place lies outside an edge is its
    distance from the fovea less that radius."""
    _, bed_fields = fovea
    layers = eye.layers
    np.testing.assert_array_equal(bed_fields.outline, layers.inner_edge(0.0, 0.032))
    assert not bed_fields.outline.flags.writeable
    x, y = places_in((-1.2, 1.2, -1.2, 1.2), 5000, seed=12)
    for bed in (1, 2, 3):
        polygon = edge_of(layers, bed)
        angle = np.arctan2(polygon[:, 1], polygon[:, 0])
        radius = np.hypot(polygon[:, 0], polygon[:, 1])
        np.testing.assert_allclose(bed_fields.edge_radius(bed, angle), radius, rtol=1e-13)
        order = np.argsort(angle)
        angle, radius = angle[order], radius[order]
        middle = 0.5 * (angle[1:] + angle[:-1])
        np.testing.assert_allclose(
            bed_fields.edge_radius(bed, middle), 0.5 * (radius[1:] + radius[:-1]), rtol=1e-13
        )
        # across the direction of -x the line runs on from the last point to the first
        share = (np.pi - angle[-1]) / (angle[0] + 2.0 * np.pi - angle[-1])
        at_pi = radius[-1] + share * (radius[0] - radius[-1])
        assert bed_fields.edge_radius(bed, np.pi) == pytest.approx(at_pi, rel=1e-13)
        assert bed_fields.edge_radius(bed, -np.pi) == pytest.approx(at_pi, rel=1e-13)
        theta = np.arctan2(y, x)
        np.testing.assert_allclose(
            bed_fields.edge_radius(bed, theta), line_radius(polygon, theta), rtol=1e-12
        )
        np.testing.assert_array_equal(
            bed_fields.outside(bed, x, y), np.hypot(x, y) - bed_fields.edge_radius(bed, theta)
        )
    assert (bed_fields.outside(1, x, y) > bed_fields.outside(3, x, y)).mean() > 0.99
    for refused in (4.0, -3.2, np.nan):
        with pytest.raises(ValueError, match="from -pi to pi"):
            bed_fields.edge_radius(1, np.array([0.0, refused]))


def test_segments_that_are_named_are_taken_wherever_their_ends_lie(
    eye: wiring.EyePlan,
) -> None:
    """Whoever knows that something in a box stands on a segment whose ends lie beyond the
    quarter of a mm names its row, and the segment is taken with the others: the drawn vessels
    are then what they would be if the rule had taken it, the rows first and then the points
    between, in the order of the table. A row that is taken anyway changes nothing. A row that
    is none, and one without a parent, is refused."""
    box: Box = (0.6, 1.0, -0.4, 0.0)
    table = eye.table
    x, y, parent = (table[name].to_numpy() for name in ("x", "y", "parent"))
    usual = fields.drawn(eye, box, {})
    taken = np.unique(usual.segment)
    near = fields.in_box(box, x, y, BEYOND_THE_BOX)
    has_parent = parent >= 0
    due = np.flatnonzero(near & has_parent & near[np.maximum(parent, 0)])
    assert np.array_equal(taken, due) and len(taken) > 50
    others = np.flatnonzero(has_parent & ~near & fields.in_box(box, x, y, 0.6))[:3]
    more = fields.drawn(eye, box, {}, np.r_[others, taken[:5]])
    assert np.array_equal(np.unique(more.segment), np.union1d(taken, others))
    rows = np.unique(np.r_[more.segment, parent[more.segment]])
    assert np.array_equal(more.row[more.row >= 0], rows)
    assert np.array_equal(more.x[: len(rows)], x[rows])
    for named in (None, taken, taken[:0]):
        same = fields.drawn(eye, box, {}, named)
        for name in ("x", "y", "depth", "a", "b", "segment"):
            assert np.array_equal(getattr(same, name), getattr(usual, name)), name
    for wrong in ([-1], [len(x)], np.flatnonzero(parent < 0)[:1]):
        with pytest.raises(ValueError, match="named by rows of the drawn table that have a"):
            fields.drawn(eye, box, {}, np.array(wrong))


def test_a_box_applies_the_rules_of_the_fovea_when_it_comes_near_it_in_both_coordinates(
    eye: wiring.EyePlan,
) -> None:
    """A box applies the rules of the fovea when it comes nearer to the fovea than
    the widest of the three lines and 0.75 mm, in x and in y. The edges are given in
    every box."""
    layers = eye.layers
    reach = max(np.hypot(*edge_of(layers, bed).T).max() for bed in (1, 2, 3)) + NEUTRAL
    assert 1.0 < reach < 1.5
    for box, near in (
        ((reach - 0.01, reach + 0.6, -0.3, 0.3), True),
        ((reach + 0.01, reach + 0.6, -0.3, 0.3), False),
        ((-reach - 0.6, -reach + 0.01, -0.3, 0.3), True),
        ((-reach - 0.6, -reach - 0.01, -0.3, 0.3), False),
        ((-0.3, 0.3, reach - 0.01, reach + 0.6), True),
        ((-0.3, 0.3, reach + 0.01, reach + 0.6), False),
        ((-0.3, 0.3, -reach - 0.6, -reach + 0.01), True),
        ((-0.3, 0.3, -reach - 0.6, -reach - 0.01), False),
        ((reach - 0.01, reach + 0.6, reach + 0.01, reach + 0.6), False),
        ((reach - 0.02, reach + 0.6, reach - 0.01, reach + 0.6), True),
        ((-3.0, 3.0, -4.0, 5.0), True),
    ):
        drawn = fields.drawn(eye, box, {})
        bed_fields = fields.BedFields(eye, drawn, box, {})
        assert bed_fields.near_fovea == near, box
        np.testing.assert_array_equal(bed_fields.outline, layers.inner_edge(0.0, 0.032))
        assert bed_fields.outside(3, np.array([2.0]), np.array([0.0]))[0] > 1.4


def test_a_box_that_does_not_apply_the_rules_of_the_fovea_is_the_same_tissue(
    eye: wiring.EyePlan,
) -> None:
    """The rules of the fovea are neutral farther than 0.75 mm outside the line that
    they read. So a box beyond their reach, which does not apply them, reads at its
    places what a box that applies them reads there, to the last bit, and its drawn
    vessels have the same sleeves."""
    layers = eye.layers
    reach = max(np.hypot(*edge_of(layers, bed).T).max() for bed in (1, 2, 3)) + NEUTRAL
    beyond: Box = (reach + 0.005, reach + 1.4, -0.5, 0.4)
    reaching: Box = (reach - 0.3, reach + 1.4, -0.5, 0.4)
    (far_drawn, far), (near_drawn, near) = of_a_box(eye, beyond), of_a_box(eye, reaching)
    assert near.near_fovea and not far.near_fovea
    for bed_fields in (far, near):
        bed_fields.set_collecting(*NO_VENULES)
    x, y = places_in(beyond, 5000, seed=13)
    for bed in (1, 2, 3):
        np.testing.assert_array_equal(far.length(bed, x, y), near.length(bed, x, y))
    for bed in (2, 3):
        np.testing.assert_array_equal(far.barrier(bed, x, y)[0], near.barrier(bed, x, y)[0])
        np.testing.assert_array_equal(far.exists(bed, x, y), near.exists(bed, x, y))
        # the inner edge lies far behind: where its margin is asked for, it is far away
        assert (near.rim(bed, x, y)[0] < -10).all() and (far.rim(bed, x, y)[0] == 0).all()
    np.testing.assert_array_equal(far.warp_share(x, y), near.warp_share(x, y))
    np.testing.assert_array_equal(far.depth(3, x, y), near.depth(3, x, y))
    # the cells of the lattice that lie in the box: the pull round the fovea is gone
    inside = fields.in_box(beyond, x, y, -0.02)
    for mine, theirs in zip(
        far.axis(3, x[inside], y[inside]), near.axis(3, x[inside], y[inside])
    ):
        np.testing.assert_array_equal(mine, theirs)

    # What reads the drawn vessels: the two boxes share three borders, and beyond what
    # a node reads from the fourth they hold the same vessels.
    reads = reach_of_a_node(eye)
    same = nodes_at_the_places_of(far_drawn, near_drawn)
    settled = far_drawn.x > beyond[0] + reads
    assert settled.sum() > 500 and (same >= 0).all()
    for name in ("depth", "sleeve", "has_sleeve", "on_twig"):
        np.testing.assert_array_equal(
            getattr(far_drawn, name)[settled], getattr(near_drawn, name)[same[settled]], name
        )
    settled = inside & (x > beyond[0] + reads + 0.2)
    assert settled.sum() > 1000
    x, y = x[settled], y[settled]
    for bed in (1, 2):
        for mine, theirs in zip(far.axis(bed, x, y), near.axis(bed, x, y)):
            np.testing.assert_array_equal(mine, theirs)
    np.testing.assert_array_equal(far.in_sleeve(x, y), near.in_sleeve(x, y))
    np.testing.assert_array_equal(far.depth(1, x, y), near.depth(1, x, y))
    for mine, theirs in zip(far.barrier(1, x, y), near.barrier(1, x, y)):
        np.testing.assert_array_equal(mine, theirs)


def test_a_deeper_bed_has_a_place_outside_its_inner_edge_and_off_the_nerve_head(
    eye: wiring.EyePlan,
    fovea: tuple[fields.Drawn, fields.BedFields],
    nerve_head: tuple[fields.Drawn, fields.BedFields],
) -> None:
    """A place of a pathway in a deeper bed lies farther than 1.03 disc radii from the
    centre of the disc and, where the box applies the rules of the fovea, not inside
    the inner edge of the bed moved outward by the margin that is asked. The
    superficial bed has no such rule."""
    _, bed_fields = fovea
    x, y = places_in((-1.0, 1.0, -1.0, 1.0), 20000, seed=14)
    for bed in (2, 3):
        outside = outside_of(edge_of(eye.layers, bed), x, y)
        for extra in (0.0, 0.02, 0.03):
            clear = np.abs(outside - extra) > 1e-9
            there = bed_fields.exists(bed, x, y, extra)
            np.testing.assert_array_equal(there[clear], (outside >= extra)[clear])
            assert 0.1 < there.mean() < 0.95
        np.testing.assert_array_equal(
            bed_fields.exists(bed, x, y), bed_fields.exists(bed, x, y, 0.0)
        )
    assert (bed_fields.exists(2, x, y) & ~bed_fields.exists(3, x, y)).sum() > 500
    _, far = nerve_head
    x, y = places_in(NERVE_HEAD, 20000, seed=15)
    disc, disc_radius = eye.anat["disc"], eye.anat["disc_radius"]
    off_the_head = np.hypot(x - disc[0], y - disc[1]) >= 1.03 * disc_radius
    assert 0.5 < off_the_head.mean() < 0.95
    for bed in (2, 3):
        np.testing.assert_array_equal(far.exists(bed, x, y, 0.02), off_the_head)
    with pytest.raises(ValueError, match="Where a bed can have the place of a pathway"):
        far.exists(1, x, y)


def test_where_a_deeper_bed_has_ended_is_the_same_from_every_box(eye: wiring.EyePlan) -> None:
    """A deeper bed has ended where less than ``least_length`` is asked of it, farther from
    the fovea than the rules of the foveal slope reach, the second number of ``foveal_reach``
    of the layers; nearer it has not, however little is asked at its inner edge. The length is
    that of the bed at the centre of the cell of a place, uneven from place to place, and it is
    that of the eye also for a place that lies far outside the box that is asked. So is whether
    a bed can have a place of a pathway somewhere, whose inner edge a box asks that lies too far
    from the fovea to apply its rules elsewhere."""
    layers = eye.layers
    reach = layers.params["foveal_reach"][1]
    assert reach == 1.5
    beyond: Box = (-8.8, -7.4, 0.2, 1.4)
    of_boxes = [of_a_box(eye, box)[1] for box in (FOVEA, beyond)]
    assert of_boxes[0].near_fovea and not of_boxes[1].near_fovea
    about = places_in((-9.6, 1.6, -1.6, 2.4), 40_000, seed=16)
    beside = places_in(beyond, 10_000, seed=17, pad=1.0)
    for x, y in (about, beside):
        for bed in (2, 3):
            centre = cell_centres(x, y)
            asked = layers.bed_length(bed, *centre) * np.exp(
                P["density_noise"]
                * np.clip(
                    noise_of("patch", P["density_lengths"], bed - 1, *centre), -2.0, 2.0
                )
            )
            sure = np.abs(asked - 3.0) > 1e-9
            due = (asked < 3.0) & (np.hypot(x, y) > reach)
            for bed_fields in of_boxes:
                found = bed_fields.ended(bed, x, y)
                assert found.dtype == bool
                np.testing.assert_array_equal(found[sure], due[sure])
            if bed == 2 and x is about[0]:
                assert 0.02 < due.mean() < 0.9
            np.testing.assert_array_equal(
                of_boxes[0].exists(bed, x, y, 0.02), of_boxes[1].exists(bed, x, y, 0.02)
            )
    one_place = of_boxes[1].ended(2, -9.0, 0.5)
    assert np.shape(one_place) == () and bool(one_place) == bool(
        of_boxes[0].ended(2, -9.0, 0.5)
    )
    # with a least length that no place is asked the bed ends where the rules of the slope do
    x, y = about
    none = {"least_length": 1e3}
    ends = fields.BedFields(eye, fields.drawn(eye, FOVEA, none), FOVEA, none)
    for bed in (2, 3):
        assert np.array_equal(ends.ended(bed, x, y), np.hypot(x, y) > reach)
    # and with none it does not end
    drawn = fields.drawn(eye, beyond, {"least_length": 0.0})
    never = fields.BedFields(eye, drawn, beyond, {"least_length": 0.0})
    assert not never.ended(2, *beside).any()
    with pytest.raises(ValueError, match="Where a bed has ended"):
        of_boxes[0].ended(1, *beside)


def test_the_ring_takes_little_of_the_waviness_of_the_tissue(
    eye: wiring.EyePlan,
    fovea: tuple[fields.Drawn, fields.BedFields],
    nerve_head: tuple[fields.Drawn, fields.BedFields],
) -> None:
    """A node of the superficial bed takes 0.15 of the waviness up to 4 um outside
    the declared outline and all of it from 34 um, so that the waviness carries
    nothing into the zone; in a box far from the fovea every node takes all of it."""
    _, bed_fields = fovea
    turn, r = places_in((-np.pi, np.pi, 0.1, 0.5), 5000, seed=16)
    x, y = r * np.cos(turn), r * np.sin(turn)
    outside = outside_of(edge_of(eye.layers, 1), x, y)
    share = bed_fields.warp_share(x, y)
    by_the_rule = 0.15 + 0.85 * smoothstep((outside - 0.004) / 0.030)
    np.testing.assert_allclose(share, by_the_rule, rtol=0, atol=1e-9)
    assert (share[outside <= 0.004] == 0.15).all() and (share[outside >= 0.034] == 1).all()
    assert ((share > 0.15) & (share < 1)).sum() > 100
    _, far = nerve_head
    x, y = places_in(NERVE_HEAD, 200)
    share = far.warp_share(x.reshape(20, 10), y.reshape(20, 10))
    assert share.shape == (20, 10) and (share == 1).all()


#######################
# The outline to which vessels arrive  #
#######################


def a_rim_of(plan: wiring.EyePlan) -> np.ndarray:
    """A closed line about the fovea of the kind that arriving vessels make: that of the
    declared outline drawn in by a twentieth to a quarter of its radius, in 150 points."""
    theta = np.linspace(-np.pi, np.pi, 150, endpoint=False)
    inward = 0.85 + 0.1 * np.cos(3.0 * theta + 0.4)
    radius = inward * line_radius(edge_of(plan.layers, 1), theta)
    return np.column_stack([radius * np.cos(theta), radius * np.sin(theta)])


def declared_as(plan: wiring.EyePlan, outline: np.ndarray) -> wiring.EyePlan:
    """The plan of the eye with a layer model whose declared outline of the avascular zone
    is a line that is given; the inner edges of the two deeper beds stay."""
    of_eye = plan.layers

    class Declared(type(of_eye)):  # type: ignore[misc]
        """The layer model of the eye with another outline."""

        def inner_edge(self, extra_um: float = 0.0, spacing: float = 0.032) -> np.ndarray:
            if extra_um == 0.0:
                return np.array(outline)
            return of_eye.inner_edge(extra_um, spacing)

    layers = copy.copy(of_eye)
    layers.__class__ = Declared
    changed = copy.copy(plan)
    changed.layers = layers
    return changed


def test_a_rim_that_is_given_stands_in_the_place_of_the_declared_outline(
    eye: wiring.EyePlan, fovea: tuple[fields.Drawn, fields.BedFields]
) -> None:
    """Told the line that the arriving vessels make about the fovea (``set_rim``), the fields
    of a box answer everywhere as those of an eye would whose declared outline of the
    avascular zone is that line, to the last bit, also where the length and the axis of the
    superficial bed had been read before: its inner edge, how far places lie outside it, what
    it may not enter, its axis along the zone, its length with the dip round the zone, the
    share of the waviness, and the distance that the two deeper beds keep from the zone.

    Nothing else is another: the inner edges of the two deeper beds, their rims, their
    lengths, axes and depths, where they can have places, the sleeves and the superficial
    sheet are those that they were. The line is held as a copy that is closed to writing."""
    drawn, plain = fovea
    rim = a_rim_of(eye)
    given = rim.copy()
    told = fields.BedFields(eye, drawn, FOVEA, {})
    of_that_outline = fields.BedFields(declared_as(eye, rim), drawn, FOVEA, {})
    turn, r = places_in((-np.pi, np.pi, 0.0, 1.0), 8000, seed=31)
    x, y = r * np.cos(turn), r * np.sin(turn)
    for bed_fields in (told, of_that_outline, plain):
        bed_fields.set_collecting(*NO_VENULES)
    before = everything(told, x, y)
    assert not moved(before, everything(plain, x, y))

    told.set_rim(given)
    after = everything(told, x, y)
    assert not moved(after, everything(of_that_outline, x, y))
    assert moved(before, after) == {
        "warp_share",
        "length 1",
        "outside 1",
        *(f"barrier 1.{number}" for number in range(3)),
        *(f"axis 1.{number}" for number in range(3)),
        "barrier 2.0",
        "barrier 3.0",
    }
    np.testing.assert_allclose(after["outside 1"], outside_of(rim, x, y), atol=1e-12)
    inside = after["outside 1"] <= 0.0
    let_in = inside < (before["outside 1"] <= 0.0)
    assert inside.sum() > 500 and let_in.sum() > 200
    assert (after["barrier 1.0"][inside] >= 1.0).all()
    kept_deep = after["outside 1"] <= 0.015
    assert (after["barrier 2.0"][kept_deep] >= 1.0).all()
    np.testing.assert_allclose(told.edge_radius(1, turn), line_radius(rim, turn), rtol=1e-12)
    for bed in (2, 3):
        np.testing.assert_array_equal(
            told.edge_radius(bed, turn), plain.edge_radius(bed, turn)
        )

    # the line is the one that was given, and stays what it was
    np.testing.assert_array_equal(told.outline, rim)
    assert not told.outline.flags.writeable and given.flags.writeable
    given *= 2.0
    np.testing.assert_array_equal(told.outline, rim)
    # under side trees the length has no dip, whatever line the bed has: what is asked of a
    # bed without one, less the pieces of the trees
    told.set_side_trees(*(np.zeros(0) for _ in range(4)), 0)
    np.testing.assert_array_equal(
        told.length(1, x, y), without_a_dip(eye, FOVEA).length(1, x, y)
    )


def test_a_rim_is_the_same_line_in_every_box_and_can_bring_a_box_near_the_fovea(
    eye: wiring.EyePlan,
) -> None:
    """Two boxes that are told the same line give the same numbers at the places that both
    hold. A box applies the rules of the fovea when it comes nearer to it, in both
    coordinates, than the widest of the lines and 0.75 mm: a line that is wider than the three
    of the eye brings a box near that was not, and a narrower one leaves a box as near as the
    edges of the two deeper beds have it."""
    rim = a_rim_of(eye)
    boxes = [of_a_box(eye, box)[1] for box in (SKEW, WIDE)]
    x, y = places_in(SKEW, 6000, seed=5)
    said = []
    for bed_fields in boxes:
        bed_fields.set_rim(rim)
        told = [bed_fields.length(1, x, y), bed_fields.outside(1, x, y)]
        told += [bed_fields.warp_share(x, y), bed_fields.barrier(2, x, y)[0]]
        said.append(told)
    for one, other in zip(*said):
        np.testing.assert_array_equal(one, other)

    layers = eye.layers
    reach = max(np.hypot(*edge_of(layers, bed).T).max() for bed in (1, 2, 3)) + NEUTRAL
    wide_line = rim * (reach - NEUTRAL + 0.3) / np.hypot(*rim.T).max()
    for away, line, before, after in (
        (reach + 0.01, rim, False, False),
        (reach + 0.29, wide_line, False, True),
        (reach + 0.31, wide_line, False, False),
        (reach - 0.01, 0.1 * rim, True, True),
    ):
        box: Box = (away, away + 0.6, -0.3, 0.3)
        bed_fields = of_a_box(eye, box)[1]
        assert bed_fields.near_fovea == before, away
        bed_fields.set_rim(line)
        assert bed_fields.near_fovea == after, away


@pytest.mark.parametrize(
    "line",
    [
        np.zeros((2, 2)),
        np.ones((12, 3)),
        np.ones(24),
        np.r_[np.ones((11, 2)), [[0.3, np.nan]]],
        np.r_[np.ones((11, 2)), [[0.3, np.inf]]],
    ],
    ids=["two points", "three numbers a point", "one axis", "no number", "no finite one"],
)
def test_a_rim_that_is_no_polygon_is_refused(line: np.ndarray, eye: wiring.EyePlan) -> None:
    """A rim is a closed polygon of three points or more, each with a finite x and y. What is
    none is refused in words, with the shape that was given, and the fields are left with the
    line that they had."""
    bed_fields = of_a_box(eye, SKEW)[1]
    before = bed_fields.outline
    with pytest.raises(ValueError, match="The rim of the avascular zone is a closed polygon"):
        bed_fields.set_rim(line)
    assert bed_fields.outline is before
    np.testing.assert_array_equal(before, edge_of(eye.layers, 1))


#######################
# Functions of place  #
#######################


def everything(bed_fields: fields.BedFields, x: Any, y: Any) -> dict[str, np.ndarray]:
    """What the fields of a box say of places, by a name for each answer."""
    said: dict[str, np.ndarray] = {
        "in_sleeve": bed_fields.in_sleeve(x, y),
        "warp_share": bed_fields.warp_share(x, y),
        "depth 1": bed_fields.depth(1, x, y),
        "depth 3": bed_fields.depth(3, x, y),
    }
    for bed in (1, 2, 3):
        said[f"length {bed}"] = bed_fields.length(bed, x, y)
        said[f"outside {bed}"] = bed_fields.outside(bed, x, y)
        for number, part in enumerate(bed_fields.barrier(bed, x, y)):
            said[f"barrier {bed}.{number}"] = part
        for number, part in enumerate(bed_fields.axis(bed, x, y)):
            said[f"axis {bed}.{number}"] = part
    for bed in (2, 3):
        said[f"exists {bed}"] = bed_fields.exists(bed, x, y, 0.02)
        for number, part in enumerate(bed_fields.rim(bed, x, y)):
            said[f"rim {bed}.{number}"] = part
    return said


def test_a_place_gets_the_same_numbers_wherever_it_stands_in_an_array(
    fovea: tuple[fields.Drawn, fields.BedFields],
) -> None:
    """Every field is a function of the place: in another order, as a table of
    another shape or one place at a time, the places get the same numbers to the last
    bit, in the shape in which they were asked."""
    _, bed_fields = fovea
    bed_fields.set_collecting(
        np.array([[0.9, 0.2], [0.95, 0.2]]), np.array([[0.95, 0.2]] * 2), np.array([0.2, 0.2])
    )
    x, y = places_in(FOVEA, 600, seed=17, pad=0.2)
    usual = everything(bed_fields, x, y)
    order = np.random.default_rng(18).permutation(len(x))
    shuffled = everything(bed_fields, x[order], y[order])
    as_a_table = everything(bed_fields, x.reshape(20, 30), y.reshape(20, 30))
    assert len(usual) == 36
    for name, values in usual.items():
        assert values.shape == (600,), name
        np.testing.assert_array_equal(shuffled[name], values[order], name)
        assert as_a_table[name].shape == (20, 30), name
        np.testing.assert_array_equal(as_a_table[name].ravel(), values, name)
    for k in (0, 17, 333):
        alone = everything(bed_fields, float(x[k]), float(y[k]))
        for name, values in usual.items():
            assert np.shape(alone[name]) == (), name
            assert alone[name] == values[k] or (np.isnan(alone[name]) and np.isnan(values[k]))
    bed_fields.set_collecting(*NO_VENULES)
    # x along a row and y along a column make a table
    grid = bed_fields.length(1, x[:5][None, :], y[:7][:, None])
    assert grid.shape == (7, 5)
    np.testing.assert_array_equal(grid[3], bed_fields.length(1, x[:5], np.full(5, y[3])))


def test_the_fields_are_the_same_where_numpy_raises(
    eye: wiring.EyePlan, skew: tuple[fields.Drawn, fields.BedFields]
) -> None:
    """A simulation has numpy raise for every floating-point event; the drawn vessels
    and the fields are computed there as anywhere, and what is refused is refused in
    words."""
    usual_drawn, usual = skew
    usual.set_collecting(np.array([[0.1, 0.9]]), np.array([[0.2, 0.9]]), np.array([0.3]))
    x, y = places_in(SKEW, 500, seed=19, pad=0.3)
    x, y = np.r_[x, 0.0, 0.1, usual_drawn.x[:50]], np.r_[y, 0.0, 0.9, usual_drawn.y[:50]]
    graph = a_strand_between_two_junctions((-0.5, 0.8))
    names = tissue.hash_u64(KEY, tissue.STREAMS["lumen"], np.arange(5))
    with np.errstate(all="raise"):
        drawn = fields.drawn(eye, SKEW, {})
        bed_fields = fields.BedFields(eye, drawn, SKEW, {})
        bed_fields.set_collecting(
            np.array([[0.1, 0.9]]), np.array([[0.2, 0.9]]), np.array([0.3])
        )
        said = everything(bed_fields, x, y)
        depth = bed_fields.intermediate_depth(
            *(graph[name] for name in ("x", "y", "a", "b", "strand")),
            names,
            *(graph[name] for name in ("end_a", "end_b", "held")),
        )
        with pytest.raises(ValueError, match="finite numbers of mm"):
            bed_fields.length(1, np.array([0.0, np.inf]), np.array([0.0, 0.0]))
        with pytest.raises(ValueError, match="A box is x0, x1, y0, y1"):
            fields.drawn(eye, (0.0, np.nan, 0.0, 1.0), {})
    for name in fields._NODE_ARRAYS | fields._PIECE_ARRAYS:
        np.testing.assert_array_equal(getattr(drawn, name), getattr(usual_drawn, name), name)
    pd.testing.assert_frame_equal(drawn.crossings, usual_drawn.crossings, check_exact=True)
    for name, values in everything(usual, x, y).items():
        np.testing.assert_array_equal(said[name], values, name)
    np.testing.assert_array_equal(
        depth,
        usual.intermediate_depth(
            *(graph[name] for name in ("x", "y", "a", "b", "strand")),
            names,
            *(graph[name] for name in ("end_a", "end_b", "held")),
        ),
    )
    usual.set_collecting(*NO_VENULES)


def test_the_fields_change_nothing_of_the_eye(eye: wiring.EyePlan) -> None:
    """The plan and its layer model are read and not changed, the arrays of the drawn
    vessels cannot be written, and no generator of random numbers is advanced."""
    table, pathways = eye.table.copy(deep=True), eye.pathways.copy(deep=True)
    traits, params = dict(eye.layers.traits), copy.deepcopy(eye.layers.params)
    numpy_before, python_before = np.random.get_state(), random.getstate()
    given = {"sleeve_scale": 1.2}
    drawn = fields.drawn(eye, SKEW, given)
    bed_fields = fields.BedFields(eye, drawn, SKEW, given)
    bed_fields.set_collecting(np.array([[0.1, 0.9]]), np.array([[0.2, 0.9]]), np.array([0.3]))
    everything(bed_fields, *places_in(SKEW, 300, seed=20))
    numpy_after = np.random.get_state()
    assert numpy_after[0] == numpy_before[0] and numpy_after[2:] == numpy_before[2:]
    np.testing.assert_array_equal(numpy_after[1], numpy_before[1])
    assert random.getstate() == python_before
    pd.testing.assert_frame_equal(eye.table, table, check_exact=True)
    pd.testing.assert_frame_equal(eye.pathways, pathways, check_exact=True)
    assert eye.layers.traits == traits and eye.layers.params == params
    assert given == {"sleeve_scale": 1.2}
    for name in fields._NODE_ARRAYS | fields._PIECE_ARRAYS:
        with pytest.raises(ValueError, match="read-only"):
            getattr(drawn, name)[:1] = 0
    with pytest.raises(AttributeError):
        drawn.depth = drawn.depth + 1.0  # type: ignore[misc]


#######################
# Parameters          #
#######################


def another(value: Any) -> Any:
    """Another value that a parameter of the beds can take: a count more by one, a
    switch thrown, a number larger by a quarter, a list entry by entry."""
    if isinstance(value, tuple):
        return tuple(another(entry) for entry in value)
    if isinstance(value, int):
        return 1 - value if value in (0, 1) else value + 1
    return 1.25 * value if value else 0.1


def given_for(
    plan: wiring.EyePlan, box: Box, params: dict[str, Any]
) -> dict[str, np.ndarray]:
    """All that the module gives for a box under parameters: the drawn vessels, and
    what the fields say of places all over the box, of two collecting venules and of
    a strand of the intermediate bed that is drawn by hand."""
    drawn = fields.drawn(plan, box, params)
    bed_fields = fields.BedFields(plan, drawn, box, params)
    x0, x1, y0, y1 = box
    middle = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    points = np.array([[middle[0], middle[1]], [middle[0] + 0.1, middle[1] - 0.2]])
    bed_fields.set_collecting(points, points + [0.12, 0.05], np.array([0.4, -0.3]))
    given = everything(bed_fields, *places_in(box, 3000, seed=23, pad=PAD))
    for name in fields._NODE_ARRAYS | fields._PIECE_ARRAYS:
        given[f"drawn {name}"] = getattr(drawn, name)
    given["outline"] = bed_fields.outline
    strands = []
    for number in range(6):
        graph = a_strand_between_two_junctions((x0 + 0.1 * number, middle[1] + 0.03 * number))
        names = tissue.hash_u64(KEY, tissue.STREAMS["lumen"], np.arange(5) + 10 * number)
        strands.append(
            bed_fields.intermediate_depth(
                *(graph[name] for name in ("x", "y", "a", "b", "strand")),
                names,
                *(graph[name] for name in ("end_a", "end_b", "held")),
            )
        )
    given["depth 2"] = np.concatenate(strands)
    return given


def moved(one: dict[str, np.ndarray], other: dict[str, np.ndarray]) -> set[str]:
    """The names of what two answers of the module do not share to the last bit."""
    assert list(one) == list(other)
    return {name for name in one if not np.array_equal(one[name], other[name])}


def test_every_parameter_that_the_fields_read_moves_what_they_give_and_no_other_does(
    eye: wiring.EyePlan,
) -> None:
    """The module reads 43 of the parameters of the beds. With another value for one
    of them something that it gives is another, and with other values for all the
    rest at once nothing is."""
    usual = given_for(eye, PART, {})
    assert not moved(given_for(eye, PART, bed_params.parameters()), usual)
    assert len(READ) == 43 and set(READ) <= set(P)
    moves = {
        name: moved(given_for(eye, PART, {name: value}), usual)
        for name, value in READ.items()
    }
    assert not [name for name, what in moves.items() if not what]
    # one parameter moves what its rule gives and not the rest
    assert moves["tree_piece"] >= {"drawn x", "drawn a", "drawn depth"}
    assert moves["ring_spacing"] >= {"outline", "outside 1", "barrier 1.0", "warp_share"}
    assert moves["ring_spacing"].isdisjoint({"outside 2", "outside 3", "drawn x", "depth 3"})
    on_the_lattice = {f"length {bed}" for bed in (1, 2, 3)}
    on_the_lattice |= {f"axis {bed}.{part}" for bed in (1, 2, 3) for part in (0, 1, 2)}
    assert moves["axis_pitch"] == on_the_lattice
    assert "drawn depth" in moves["crossing_gap_um"]
    assert "drawn x" not in moves["crossing_gap_um"]
    assert moves["sleeve_band"] == {"barrier 1.0", "barrier 1.1", "barrier 1.2"}
    for name in ("icp_level_run", "icp_keep_um", "icp_levels"):
        assert moves[name] == {"depth 2"}, name
    for name in ("axis_vortex", "axis_foot_lean"):
        assert moves[name] == {"axis 3.0", "axis 3.1", "axis 3.2"}, name
    for name in ("under_gap_um", "under_reach_um"):
        assert moves[name] == {"depth 1"}, name
    assert moves["density_noise"] == {"length 1", "length 2", "length 3"}
    assert moves["foveal_dip"] == {"length 1"}
    assert moves["edge_band"] >= {"barrier 2.0", "barrier 3.0", "rim 2.0", "rim 3.0"}
    assert moves["zone_keep_deep"] == {"barrier 2.0", "barrier 3.0"}
    others = {name: another(value) for name, value in P.items() if name not in READ}
    assert len(others) == len(P) - 43 and all(others[name] != P[name] for name in others)
    assert not moved(given_for(eye, PART, others), usual)


def test_the_parameters_are_those_of_the_beds_and_are_read(
    crossing: tuple[wiring.EyePlan, dict[str, int]],
) -> None:
    """The module gives the dictionary of the parameters of the beds again, the same
    object, and its fields follow the parameters that they are given: the length of a
    piece, the gap at a crossing, the clearance and the lumens of a sleeve, the pitch
    of the lattice, the margins."""
    assert fields.PARAMS is bed_params.PARAMS and fields.parameters is bed_params.parameters
    plan, _ = crossing
    usual = fields.drawn(plan, CROSSING_BOX, {})
    whole = fields.drawn(plan, CROSSING_BOX, bed_params.parameters())
    for name in fields._NODE_ARRAYS | fields._PIECE_ARRAYS:
        np.testing.assert_array_equal(getattr(whole, name), getattr(usual, name), name)
    shorter = fields.drawn(plan, CROSSING_BOX, {"tree_piece": 0.006})
    assert len(shorter.a) > 1.9 * len(usual.a)
    veins = usual.vtype == VEIN
    wider = fields.drawn(plan, CROSSING_BOX, {"crossing_gap_um": 7.0})
    assert (wider.depth[veins] - usual.depth[veins]).max() == pytest.approx(0.005, abs=1e-12)
    scaled = fields.drawn(
        plan, CROSSING_BOX, {"sleeve_scale": 2.0, "sleeve_ragged": (0.0, 0.1, 0.3)}
    )
    arteries = usual.vtype == ARTERY
    free_zone = UM * plan.layers.traits["free_zone"]
    np.testing.assert_allclose(scaled.sleeve[arteries], 0.012 + 2.0 * free_zone, rtol=1e-12)
    assert usual.has_sleeve[arteries].all()
    on_twig = usual.on_twig & arteries
    assert 30 < on_twig.sum() < arteries.sum() - 5
    thin_twigs = fields.drawn(plan, CROSSING_BOX, {"sleeve_twig_um": (25.0, 30.0)})
    np.testing.assert_array_equal(thin_twigs.has_sleeve, arteries & ~on_twig)
    thin_trunks = fields.drawn(plan, CROSSING_BOX, {"sleeve_kept_um": (25.0, 30.0)})
    np.testing.assert_array_equal(thin_trunks.has_sleeve, on_twig)
    assert not fields.drawn(plan, CROSSING_BOX, {"sleeve_least_um": 60.0}).has_sleeve.any()

    bed_fields = fields.BedFields(plan, usual, CROSSING_BOX, {})
    coarse = fields.BedFields(plan, usual, CROSSING_BOX, {"axis_pitch": 0.1})
    x, y = places_in((-6.3, -6.2, 3.1, 3.2), 200, seed=21)
    in_one_cell, in_many = coarse.length(1, x, y), bed_fields.length(1, x, y)
    assert len(np.unique(in_one_cell)) == 1 and len(np.unique(in_many)) > 10
    even = fields.BedFields(plan, usual, CROSSING_BOX, {"density_noise": 0.0})
    centre = cell_centres(x, y)
    np.testing.assert_allclose(
        even.length(2, x, y), plan.layers.bed_length(2, *centre), rtol=1e-13
    )
    banded = fields.BedFields(plan, usual, CROSSING_BOX, {"sleeve_band": 0.02})
    x, y = np.full(50, -5.75), np.linspace(3.02, 3.06, 50)
    narrow, broad = bed_fields.barrier(1, x, y)[0], banded.barrier(1, x, y)[0]
    # the sleeve bars the same places, and its margin is ten times as wide
    np.testing.assert_array_equal(broad >= 1, narrow >= 1)
    assert (narrow >= 1).sum() > 5 and ((narrow == 0) & (broad > 0)).sum() > 10
    lower = fields.BedFields(plan, usual, CROSSING_BOX, {"under_gap_um": 12.0})
    at = np.array([-6.0]), np.array([3.2])
    assert lower.depth(1, *at)[0] - bed_fields.depth(1, *at)[0] == pytest.approx(
        0.010, abs=1e-12
    )


@pytest.mark.parametrize(
    "given, said",
    [
        ({"sleeve_width": 1.0}, "Unknown parameters of the capillary beds"),
        ({"tree_piece": 0.0}, "'tree_piece' of the capillary beds is a length above 0 mm"),
        ({"axis_pitch": -0.02}, "'axis_pitch' of the capillary beds is a length above 0 mm"),
        ({"sleeve_band": 0.0}, "'sleeve_band' of the capillary beds is a length above 0 mm"),
        (
            {"edge_band": (0.02, 0.0)},
            "'edge_band' of the capillary beds is a length above 0 mm",
        ),
        ({"vessel_band": 0.0}, "'vessel_band' of the capillary beds is a length above 0 mm"),
        ({"icp_level_run": 0.0}, "'icp_level_run' of the capillary beds is a length above 0"),
        (
            {"sleeve_kept_um": (20.0, 20.0)},
            "'sleeve_kept_um' of the capillary beds takes two",
        ),
        (
            {"sleeve_from_ring": (0.2, 0.1)},
            "'sleeve_from_ring' of the capillary beds takes two",
        ),
        ({"under_reach_um": (20.0, 4.0)}, "'under_reach_um' of the capillary beds takes two"),
        ({"axis_rim": (0.2, 0.2)}, "'axis_rim' of the capillary beds takes two"),
        (
            {"foveal_dip": (0.17, 0.3, 0.27, 0.75)},
            "'foveal_dip' of the capillary beds takes a",
        ),
        (
            {"ring_warp_reach": (0.004,)},
            "'ring_warp_reach' of the capillary beds takes 2 values",
        ),
        (
            {"density_noise": "much"},
            "'density_noise' of the capillary beds takes finite numbers",
        ),
    ],
)
def test_parameters_that_the_fields_cannot_read_are_refused(
    given: dict[str, Any], said: str, crossing: tuple[wiring.EyePlan, dict[str, int]]
) -> None:
    """A name that the beds do not have, a value of another kind, a margin or a pitch
    that is not above 0 and a pair that does not rise are refused in words, by the
    drawn vessels and by the fields alike."""
    plan, _ = crossing
    with pytest.raises(ValueError, match=said):
        fields.drawn(plan, CROSSING_BOX, given)
    usual = fields.drawn(plan, CROSSING_BOX, {})
    with pytest.raises(ValueError, match=said):
        fields.BedFields(plan, usual, CROSSING_BOX, given)


#######################
# What is refused     #
#######################


def test_what_is_no_plan_no_box_and_no_drawn_vessels_is_refused(
    crossing: tuple[wiring.EyePlan, dict[str, int]],
) -> None:
    """The drawn vessels are made of a plan and a box, the fields of a plan, of the
    drawn vessels of the same box and of that box."""
    plan, _ = crossing
    drawn = fields.drawn(plan, CROSSING_BOX, {})
    with pytest.raises(ValueError, match="made of the plan of an eye"):
        fields.drawn(plan.table, CROSSING_BOX, {})  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="made of the plan of an eye"):
        fields.BedFields(None, drawn, CROSSING_BOX, {})  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="made of its drawn vessels"):
        fields.BedFields(plan, plan.table, CROSSING_BOX, {})  # type: ignore[arg-type]
    for box in (
        (-5.4, -6.6, 2.5, 3.5),
        (-6.6, -5.4, 3.5, 2.5),
        (-6.6, -5.4, 2.5),
        (-6.6, -5.4, 2.5, math.inf),
        (-6.6, "-5.4", 2.5, 3.5),
        None,
    ):
        with pytest.raises(ValueError, match="A box is x0, x1, y0, y1 in mm"):
            fields.drawn(plan, box, {})  # type: ignore[arg-type]
        with pytest.raises(ValueError, match="A box is x0, x1, y0, y1 in mm"):
            fields.BedFields(plan, drawn, box, {})  # type: ignore[arg-type]
        with pytest.raises(ValueError, match="A box is x0, x1, y0, y1 in mm"):
            fields.in_box(box, 0.0, 0.0)  # type: ignore[arg-type]
    # the fields are made for the box of their drawn vessels; the same four numbers in
    # the order x0, y0, x1, y1 are another box
    for other in ((-6.6, -5.4, 2.5, 3.6), (-6.6, 2.5, -5.4, 3.5)):
        with pytest.raises(ValueError, match="were made for the box"):
            fields.BedFields(plan, drawn, other, {})
    as_a_list: Any = list(CROSSING_BOX)
    assert fields.BedFields(plan, drawn, as_a_list, {}).box == CROSSING_BOX


def test_a_bed_that_a_field_does_not_speak_of_is_refused(
    crossing: tuple[wiring.EyePlan, dict[str, int]],
) -> None:
    """The beds are 1, 2 and 3; the bed of the nerve fibre layer reads none of these
    fields, a rim and a place of a pathway are said of the two deeper beds, and a
    depth by the place alone of the superficial and of the deep bed."""
    plan, _ = crossing
    drawn = fields.drawn(plan, CROSSING_BOX, {})
    bed_fields = fields.BedFields(plan, drawn, CROSSING_BOX, {})
    x, y = np.array([-6.0]), np.array([3.0])
    for bed in (0, 4, -1, True, 1.0, "1", None):
        for method in ("length", "barrier", "axis", "outside", "rim", "exists", "depth"):
            with pytest.raises(ValueError, match="is said of the beds"):
                getattr(bed_fields, method)(bed, x, y)
        with pytest.raises(ValueError, match="An inner edge is said of the beds 1"):
            bed_fields.edge_radius(bed, 0.0)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match=r"A ragged inner edge is said of the beds 2 .*, 3 "):
        bed_fields.rim(1, x, y)
    assert bed_fields.length(np.int64(2), x, y).shape == (1,)


def test_a_place_without_two_finite_coordinates_is_refused(
    crossing: tuple[wiring.EyePlan, dict[str, int]],
) -> None:
    """Every field refuses a place that is not finite, and places that cannot be
    broadcast together."""
    plan, _ = crossing
    drawn = fields.drawn(plan, CROSSING_BOX, {})
    bed_fields = fields.BedFields(plan, drawn, CROSSING_BOX, {})
    bed_fields.set_collecting(*NO_VENULES)
    for x, y in (
        (np.array([0.0, np.nan]), np.zeros(2)),
        (np.zeros(2), np.array([np.inf, 0.0])),
    ):
        with pytest.raises(ValueError, match="finite numbers of mm"):
            everything(bed_fields, x, y)
        for bed in (1, 2, 3):
            with pytest.raises(ValueError, match="finite numbers of mm"):
                bed_fields.axis(bed, x, y)
    with pytest.raises(ValueError, match="broadcast"):
        bed_fields.length(1, np.zeros(3), np.zeros(4))
    with pytest.raises(ValueError):
        bed_fields.length(1, np.array(["a"]), np.zeros(1))


def test_collecting_venules_are_given_as_places_feet_and_swirls(
    crossing: tuple[wiring.EyePlan, dict[str, int]],
) -> None:
    """The collecting venules of a box are k draining places, k feet and k swirls,
    all finite; anything else is refused and leaves what was given before."""
    plan, _ = crossing
    drawn = fields.drawn(plan, CROSSING_BOX, {})
    bed_fields = fields.BedFields(plan, drawn, CROSSING_BOX, {})
    points, feet = np.array([[-6.0, 3.1], [-6.0, 3.2]]), np.array([[-6.0, 3.2]] * 2)
    bed_fields.set_collecting(points, feet, np.zeros(2))
    x, y = cell_centres(*places_in(CROSSING_BOX, 200, seed=22))
    before = bed_fields.axis(3, x, y)
    for refused in (
        (points, feet, np.zeros(3)),
        (points, feet[:1], np.zeros(2)),
        (points.ravel(), feet.ravel(), np.zeros(2)),
        (points, feet, np.array([0.0, np.nan])),
        (points * np.inf, feet, np.zeros(2)),
        (np.zeros((2, 3)), np.zeros((2, 3)), np.zeros(2)),
        (np.zeros((0, 2)), np.zeros((0, 2)), np.zeros(1)),
    ):
        with pytest.raises(ValueError, match="The collecting venules of a box are given"):
            bed_fields.set_collecting(*refused)
    for mine, theirs in zip(bed_fields.axis(3, x, y), before):
        np.testing.assert_array_equal(mine, theirs)
    bed_fields.set_collecting([], [], [])
    assert (bed_fields.axis(3, x, y)[2] <= 0.10 + 1e-12).all()
    assert (before[2] > 0.9).any()


def test_a_graph_that_is_none_has_no_depth(
    crossing: tuple[wiring.EyePlan, dict[str, int]],
) -> None:
    """The depth of the intermediate bed is asked for a graph: pieces between its
    nodes, a strand for every piece, a name and two ends for every strand. What is
    not that is refused, a name of another type than uint64 too."""
    plan, _ = crossing
    drawn = fields.drawn(plan, CROSSING_BOX, {})
    bed_fields = fields.BedFields(plan, drawn, CROSSING_BOX, {})
    graph = a_strand_between_two_junctions((-6.3, 3.2))
    names = tissue.hash_u64(KEY, tissue.STREAMS["lumen"], np.arange(5))
    order = ("x", "y", "a", "b", "strand", "strand_name", "end_a", "end_b", "held")
    whole = dict(graph, strand_name=names)
    assert bed_fields.intermediate_depth(*(whole[name] for name in order)).shape == (35,)
    faults = {
        "a piece to a node that is not there": dict(
            b=np.where(graph["b"] == 5, 99, graph["b"])
        ),
        "a piece from a node before the first": dict(
            a=np.where(graph["a"] == 5, -1, graph["a"])
        ),
        "a piece of a strand that is not there": dict(strand=graph["strand"] + 1),
        "a strand without a name": dict(strand_name=names[:4]),
        "names that are no names": dict(strand_name=names.astype(np.int64)),
        "an end that is no node": dict(end_b=np.array([30, 31, 32, 33, 77])),
        "an end below -1": dict(end_a=np.array([0, 0, 0, 30, -2])),
        "a node without a mark": dict(held=np.zeros(34, bool)),
        "more x than y": dict(x=np.r_[graph["x"], 0.0]),
        "a piece without a strand": dict(strand=graph["strand"][:-1]),
        "places in a table": dict(x=graph["x"].reshape(5, 7), y=graph["y"].reshape(5, 7)),
    }
    for fault, changed in faults.items():
        broken = dict(whole, **changed)
        with pytest.raises(ValueError, match="is asked for a graph"):
            bed_fields.intermediate_depth(*(broken[name] for name in order))
    with pytest.raises(ValueError, match="finite numbers of mm"):
        broken = dict(whole, x=np.where(np.arange(35) == 3, np.nan, graph["x"]))
        bed_fields.intermediate_depth(*(broken[name] for name in order))


def test_drawn_vessels_put_together_by_hand_are_held_to_what_they_are(
    crossing: tuple[wiring.EyePlan, dict[str, int]],
) -> None:
    """The drawn vessels of a box have one entry per node in nine arrays and one per
    piece in three, pieces between their nodes, vessels that are arteries or veins,
    a table of crossings and a box. They keep copies of what they are given."""
    plan, _ = crossing
    drawn = fields.drawn(plan, CROSSING_BOX, {})
    given = {
        name: getattr(drawn, name).copy()
        for name in fields._NODE_ARRAYS | fields._PIECE_ARRAYS
    }
    given.update(crossings=drawn.crossings, box=drawn.box)
    again = fields.Drawn(**given)
    given["depth"][:] = 0.0
    np.testing.assert_array_equal(again.depth, drawn.depth)
    assert drawn == drawn and again != drawn and len({drawn, again}) == 2
    assert again.box == CROSSING_BOX and again.row.dtype == np.int64
    assert again.has_sleeve.dtype == bool and again.x.dtype == float
    given["depth"] = drawn.depth
    faults = {
        "one entry per node": dict(depth=drawn.depth[:-1]),
        "one entry per piece": dict(segment=drawn.segment[:-1]),
        "flat arrays of one length": dict(x=drawn.x.reshape(1, -1)),
        "runs between two of the nodes": dict(
            a=np.where(drawn.a == 0, len(drawn.x), drawn.a)
        ),
        "is an artery .* or a vein": dict(vtype=np.where(drawn.vtype == 1, 3, drawn.vtype)),
        "a table with the columns": dict(crossings=drawn.crossings[["x", "y"]]),
        "A box is x0, x1, y0, y1": dict(box=(1.0, 0.0, 0.0, 1.0)),
    }
    for said, changed in faults.items():
        with pytest.raises(ValueError, match=said):
            fields.Drawn(**dict(given, **changed))
    assert list(drawn.crossings.columns) == ["x", "y", "artery_on_top", "artery", "vein"]


def test_a_place_is_in_a_box_with_its_border() -> None:
    """A place is in a box when its x lies from x0 to x1 and its y from y0 to y1,
    the border included, and in the box widened by a pad likewise."""
    box = (-1.0, 0.6, 0.2, 1.4)
    x = np.array([-1.0, 0.6, -1.0000001, 0.3, 0.3, 0.3, 0.3, 0.7])
    y = np.array([0.2, 1.4, 0.5, 0.2, 1.4, 0.19, 1.41, 1.0])
    expected = [True, True, False, True, True, False, False, False]
    np.testing.assert_array_equal(fields.in_box(box, x, y), expected)
    np.testing.assert_array_equal(fields.in_box(box, x, y, 0.1), [True] * 7 + [True])
    np.testing.assert_array_equal(fields.in_box(box, x, y, -0.05), [False] * 8)
    assert fields.in_box(box, 0.0, 1.0).shape == () and fields.in_box(box, 0.0, 1.0)
    assert not fields.in_box(box, 1.0, 0.0), "the box read as x0, y0, x1, y1 would hold it"
    assert fields.in_box(box, x.reshape(2, 4), y.reshape(2, 4)).shape == (2, 4)


#######################
# The module          #
#######################


def test_the_module_reads_the_plan_the_layers_and_the_tissue_and_makes_no_generator() -> None:
    """Of the modules of the capillary beds the fields import the randomness of the
    tissue, the layer model, the parameters and the plan. They import neither the
    growth of a bed nor what is built on the fields: the bed of the nerve fibre layer,
    the places, the field as a whole. They make no random generator, and the streams
    that they read are uses of the tissue."""
    tree = ast.parse(Path(fields.__file__).read_text(encoding="utf-8"))
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, "a relative import is an import of the package"
            assert node.module is not None
            imported.update(f"{node.module}.{alias.name}" for alias in node.names)
    of_package = {name for name in imported if name.startswith("vivarium")}
    retina = "vivarium_eye_vessels.retina"
    assert of_package == {
        f"{retina}.ARTERY",
        f"{retina}.VEIN",
        f"{retina}.bed_params",
        f"{retina}.tissue",
        f"{retina}.whatever_numpy_reports",
        f"{retina}.bed_params.PARAMS",
        f"{retina}.bed_params.parameters",
        f"{retina}.layers.Layers",
        f"{retina}.tissue.Box",
        f"{retina}.wiring.EyePlan",
    }
    for module in imported:
        assert "random" not in module and "networkx" not in module, module
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    attributes = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    assert len(names) > 150, "the module was not read"
    assert not (names | attributes) & {"default_rng", "RandomState", "Generator", "random"}
    public = {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and not node.name.startswith("_")
    }
    assert public == {"Drawn", "drawn", "BedFields", "in_box", "padded"}
    methods = {
        node.name
        for holder in tree.body
        if isinstance(holder, ast.ClassDef) and holder.name == "BedFields"
        for node in holder.body
        if isinstance(node, ast.FunctionDef) and not node.name.startswith("_")
    }
    assert methods == {
        "edge_radius",
        "outside",
        "exists",
        "ended",
        "length",
        "depth",
        "intermediate_depth",
        "intermediate_depth_in_lines",
        "barrier",
        "rim",
        "in_sleeve",
        "free_beside_an_artery",
        "axis",
        "set_collecting",
        "set_rim",
        "set_side_trees",
        "warp_share",
    }
    # the streams of the tissue that are read: by their names where a stream is looked
    # up, and where the noises of the fields are made
    looked_up = {
        node.slice.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Subscript)
        and isinstance(node.value, ast.Attribute)
        and node.value.attr == "STREAMS"
        and isinstance(node.slice, ast.Constant)
    }
    made = {
        node.args[0].value
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "noise"
        and isinstance(node.args[0], ast.Constant)
    }
    assert looked_up == {"sleeve", "levels"} and made == {"axis", "patch", "rim", "edge"}
    assert looked_up | made <= set(tissue.STREAMS)
