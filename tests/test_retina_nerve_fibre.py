"""The bed of the nerve fibre layer: the interface behind which it is made, and the rule
of radial capillaries.

The retina is that of a real seed, whose layer model needs no grown eye. What stands in
it is made up for the tests: a superficial bed as nodes on a jittered lattice at
absolute coordinates, which ends at the nerve head and has a gap; two wide drawn
vessels that cross the fibres; and thin twigs on the nerve head and in the gap, whose
nodes may feed and drain the bed where no superficial bed is. Two boxes are used: one
beside the disc, where the layer is thick and the bed full, and one at the fovea, where
the layer thins out and capillaries end.

The rule is held three ways. It is stated here a second time, one capillary at a time
and in the words of its seven items, and a bed has to be that statement. Its parts are
held to scenes drawn by hand whose answer is known. And one bed is held as it is.

The boxes are not square about the origin, so that a box read as x0, y0, x1, y1 where it
is x0, x1, y0, y1 is another piece of tissue and fails.
"""

import ast
import copy
import json
import math
import random
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pandas as pd
import pytest
from scipy.special import ndtri
from scipy.stats import poisson

from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    bed_params,
    geometry,
    interchange,
    nerve_fibre,
    plexus,
    tissue,
    wiring,
)
from vivarium_eye_vessels.retina.layers import Layers
from vivarium_eye_vessels.retina.nerve_fibre import (
    NerveFibreBed,
    NerveFibreRequest,
    radial_capillaries,
)

SEED = 11
EYE = tissue.seed_key(SEED)
LAYERS = Layers.of_seed(SEED)
DISC = np.array(LAYERS.anat["disc"], dtype=float)
DISC_RADIUS = float(LAYERS.anat["disc_radius"])
# mm: the lumen of a capillary of the eye
LUMEN = 1e-3 * LAYERS.traits["lumen"]
POINTS = tissue.STREAMS["nfl_points"]
CAPILLARY = tissue.STREAMS["nfl_capillary"]
WAVE = tissue.STREAMS["nfl_wave"]
# A stream of the tests' own, for the made-up bed below.
MADE_UP = 900001

# The two boxes, x0, x1, y0, y1 in mm. The first holds a part of the nerve head.
BESIDE_THE_DISC = (2.5, 4.5, -0.3, 1.9)
AT_THE_FOVEA = (-0.2, 1.6, -0.9, 0.7)
# A box that holds the first with room to spare on every side, and is not about it.
WIDER = (2.1, 5.0, -0.8, 2.3)
# The made-up superficial bed: the pitch of its lattice (mm), and a disc without it.
PITCH = 0.02
GAP = ((3.2, 0.9), 0.2)

# The numbers of the rule, stated a second time.
PER_MM2, TILE = 520.0, 0.25
SPACING_UM = (46.0, 0.065, 30.0)
FROM_UM, FULL_UM = 17.9, 38.0
MORE = 0.75
FEWEST_PER_MM = 1.5
CUP, DISC_END = 0.55, 0.5
# the ellipse of a candidate: 0.2475 mm along the fibres, 0.55 of 0.45 mm
ALONG, ACROSS = 0.55 * 0.45, 0.567
LENGTHS, LEVELS = (0.25, 0.70), (0.25, 0.90)
LUMEN_SD, LUMEN_HELD = 0.10, (0.62, 1.45)
STEP, SWING, SWING_LENGTHS = 0.012, 0.0016, (0.12, 0.5)
WIDE_UM, BEFORE_A_WALL, WIDE_WITHIN = 30.0, 0.004, 0.12
FEWEST_POINTS = 8
JOIN, REACH_OF_A_TIE = 0.09, 0.30
A1, V1 = 1.22, 1.42
SHALLOWEST = 0.010
RING_MM, BEND_DEG_PER_MM, BEND_FLOOR_DEG = 1.7, 15.0, 43.8
ARTERIOLE, VENULE, RADIAL_CAPILLARY, BETWEEN_BEDS = 2, 3, 10, 11
LOOSE, JOINED, FED, DRAINED = 0, 1, 2, 3
REACH = 0.6875

# The candidates of one tile of the eye, (i, j) = (12, 3): how many it has, and the
# place and the mark of its first three, exactly as the hashes give them.
THE_TILE = (12, 3)
THE_CANDIDATES_OF_THE_TILE: dict[str, Any] = dict(
    count=34,
    first=(
        (3.016193840225453, 0.8313285389982219, 0.9410339854227475),
        (3.0607846405414736, 0.8760360893355865, 0.3113773639029339),
        (3.227511248642029, 0.7935392773565879, 0.6761124872988538),
    ),
)

# The bed beside the disc of SEED as this version lays it on the made-up tissue: what
# its record counts, the names of its pieces folded into one number, and sums over its
# nodes and pieces in mm. A change that is not meant to alter the bed leaves it; one
# that is meant to measures it again.
THE_BED_OF_THE_SEED: dict[str, Any] = dict(
    record=dict(
        rule="radial capillaries",
        candidates=2289,
        asked_for=2158,
        standing=171,
        too_short=12,
        without_an_end=56,
        capillaries=103,
        nodes=3191,
        pieces=3088,
        joined_ends=165,
        fed_ends=9,
        drained_ends=32,
    ),
    names=11598487596910589944,
    join_names=17166367650036310565,
    x=11086.799144985918,
    y=2351.6499083017306,
    depth=211.6977346388476,
    radius=9.42416084479887,
    join_radius=0.6747647233293063,
)


#############################
# Tissue made for the tests #
#############################


def plan_of(seed: int = SEED) -> wiring.EyePlan:
    """The plan of an eye whose node table is two short vessels drawn by hand, far from
    everything, each row of it drawn as it is, whatever the default of ``stems`` is: a
    request holds a plan, and the rule that is tested reads none."""
    state = {"seed": seed, "anat": plexus.eye_anatomy(seed), "params": plexus.parameters()}
    nodes = pd.DataFrame(
        {
            "x": np.array([-9.0, -8.0, -9.0, -8.0]),
            "y": np.array([4.0, 4.0, 3.0, 3.0]),
            "z": 0.0,
            "parent": [-1, 0, -1, 2],
            "radius": 0.01,
            "vtype": [ARTERY, ARTERY, VEIN, VEIN],
            "layer": 0,
            "link": -1,
            "flow": 1.0,
            "site": [1, 2, 3, 4],
        }
    )
    nodes.attrs["anat"] = geometry.landmarks(state["anat"])
    nodes.attrs["stats"] = {}
    return wiring.eye_plan(state, nodes, {"stems": 0})


PLAN = plan_of()


def larger(box: tissue.Box, by: float) -> tissue.Box:
    """The box that reaches ``by`` mm farther on every side."""
    return (box[0] - by, box[1] + by, box[2] - by, box[3] + by)


def depth_inside(box: tissue.Box, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """How far inside the box each place lies: below 0 outside."""
    return np.minimum(np.minimum(x - box[0], box[1] - x), np.minimum(y - box[2], box[3] - y))


def from_disc(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """The distance of places from the centre of the disc, in disc radii."""
    return np.hypot(x - DISC[0], y - DISC[1]) / DISC_RADIUS


def layer_um(layers: Layers, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """The thickness of the nerve fibre layer at places, um."""
    return 1e3 * layers.thickness(x, y)["nfl"]


def bed_below(
    box: tissue.Box, gaps: tuple[tuple[tuple[float, float], float], ...] = (GAP,)
) -> pd.DataFrame:
    """The nodes of a made-up superficial bed in a box: one to a cell of a lattice at
    absolute coordinates, none on the nerve head and none in the ``gaps`` (centre and
    radius of a disc each). A node is numbered by its cell, so that it has the same
    number in every box, and its lean is a smooth function of its place with a little
    of a hash."""
    x0, x1, y0, y1 = box
    i, j = np.meshgrid(
        np.arange(math.floor(x0 / PITCH), math.floor(x1 / PITCH) + 1, dtype=np.int64),
        np.arange(math.floor(y0 / PITCH), math.floor(y1 / PITCH) + 1, dtype=np.int64),
        indexing="ij",
    )
    i, j = i.ravel(), j.ravel()
    first, second, third = (
        tissue.hash01(EYE, MADE_UP, i, j, np.int64(draw), any_stream=True)
        for draw in (1, 2, 3)
    )
    x, y = PITCH * (i + first), PITCH * (j + second)
    stands = (x >= x0) & (x < x1) & (y >= y0) & (y < y1) & (from_disc(x, y) > 1.0)
    for (centre_x, centre_y), radius in gaps:
        stands &= np.hypot(x - centre_x, y - centre_y) > radius
    lean = 0.1 * np.sin(9.0 * x) * np.cos(7.0 * y) + 0.05 * (third - 0.5)
    return pd.DataFrame(
        {
            "node": ((i + 2**20) * 2**21 + (j + 2**20))[stands],
            "x": x[stands],
            "y": y[stands],
            "depth": 0.05,
            "lean": lean[stands],
        }
    )


def line(
    begin: tuple[float, float], end: tuple[float, float], step: float = 0.012
) -> np.ndarray:
    """Points (n, 2) from one place to another, at most ``step`` mm apart."""
    first, last = np.array(begin), np.array(end)
    pieces = math.ceil(math.hypot(*(last - first)) / step)
    return first + (np.arange(pieces + 1) / pieces)[:, None] * (last - first)


def arc(disc_radii: float, begin_deg: float, end_deg: float, count: int) -> np.ndarray:
    """Points (count, 2) on a circle about the centre of the disc."""
    angle = np.deg2rad(np.linspace(begin_deg, end_deg, count))
    return DISC + disc_radii * DISC_RADIUS * np.column_stack([np.cos(angle), np.sin(angle)])


def vessels(
    wide: bool = True, thin: bool = True
) -> tuple[SimpleNamespace, pd.DataFrame, pd.DataFrame]:
    """Made-up drawn vessels, as a field has them in pieces, with the nodes that may
    feed the bed and those that may drain it: an artery of 60 um and a vein of 80 um
    that cross the fibres, two arterial and one venous twig on the nerve head, and an
    arterial and a venous twig in the gap of the bed below. A node is numbered by its
    place among the drawn nodes."""
    parts = []
    if wide:
        parts += [
            (line((2.9, 1.7), (3.9, -0.1)), 0.030, ARTERY, 0),
            (line((3.0, -0.1), (4.1, 1.75)), 0.040, VEIN, 0),
        ]
    if thin:
        parts += [
            (arc(0.80, 150.0, 172.0, 6), 0.005, ARTERY, 7001),
            (arc(0.85, 185.0, 207.0, 6), 0.005, ARTERY, 7002),
            (arc(0.70, 165.0, 215.0, 9), 0.006, VEIN, -1),
            (line((3.12, 0.98), (3.27, 0.98), 0.03), 0.005, ARTERY, 7003),
            (line((3.12, 0.82), (3.27, 0.82), 0.03), 0.006, VEIN, -1),
        ]
    places = np.concatenate([part[0] for part in parts]) if parts else np.zeros((0, 2))
    radius, vtype, pathway = (
        (
            np.concatenate([np.full(len(part[0]), part[column]) for part in parts])
            if parts
            else np.zeros(0)
        )
        for column in (1, 2, 3)
    )
    node = np.arange(len(places))
    drawn = SimpleNamespace(
        x=places[:, 0].copy(),
        y=places[:, 1].copy(),
        depth=np.full(len(places), 0.03),
        radius=radius.astype(float),
        vtype=vtype.astype(np.int64),
        row=node.copy(),
    )
    feeds = (vtype == ARTERY) & (pathway > 0)
    drains = (vtype == VEIN) & (pathway < 0)
    feeding = pd.DataFrame(
        {
            "node": node[feeds],
            "x": places[feeds, 0],
            "y": places[feeds, 1],
            "pathway": pathway[feeds].astype(np.int64),
        }
    )
    draining = pd.DataFrame(
        {"node": node[drains], "x": places[drains, 0], "y": places[drains, 1]}
    )
    return drawn, feeding, draining


def no_pieces() -> pd.DataFrame:
    """The pieces of a superficial bed of which none is given."""
    return pd.DataFrame(
        {
            "a": np.zeros(0, np.int64),
            "b": np.zeros(0, np.int64),
            "name": np.zeros(0, np.uint64),
        }
    )


def request_for(of_box: tissue.Box, **changed: Any) -> NerveFibreRequest:
    """What stands in the made-up tissue of a box, with the entries of ``changed`` in
    their place."""
    drawn, feeding, draining = vessels()
    given = dict(
        key=EYE,
        layers=LAYERS,
        plan=PLAN,
        box=of_box,
        drawn=drawn,
        nodes=bed_below(of_box),
        pieces=no_pieces(),
        feeding=feeding,
        draining=draining,
        lumen=LUMEN,
        params={},
    )
    return NerveFibreRequest(**(given | changed))


@pytest.fixture(scope="module")
def beside_the_disc() -> tuple[NerveFibreRequest, NerveFibreBed]:
    """The made-up tissue beside the disc, and its bed."""
    request = request_for(BESIDE_THE_DISC)
    return request, radial_capillaries(request)


@pytest.fixture(scope="module")
def at_the_fovea() -> tuple[NerveFibreRequest, NerveFibreBed]:
    """The made-up tissue at the fovea, and its bed."""
    request = request_for(AT_THE_FOVEA)
    return request, radial_capillaries(request)


def capillaries_of(bed: NerveFibreBed) -> list[dict[str, Any]]:
    """The capillaries of a bed one by one: the nodes of each from its end 0 to its
    end 1, its pieces and the two rows of its joins."""
    firsts = np.flatnonzero(bed.before < 0)
    lasts = np.flatnonzero(bed.after < 0)
    assert len(firsts) == len(lasts) and len(bed.joins) == 2 * len(firsts)
    found = []
    for number, (first, last) in enumerate(zip(firsts, lasts)):
        nodes = np.arange(bed.a[first], bed.b[last] + 1)
        pieces = np.arange(first, last + 1)
        assert np.array_equal(bed.a[pieces], nodes[:-1])
        assert np.array_equal(bed.b[pieces], nodes[1:])
        found.append(
            dict(
                nodes=nodes,
                pieces=pieces,
                x=bed.x[nodes],
                y=bed.y[nodes],
                depth=bed.depth[nodes],
                radius=bed.radius[pieces],
                names=bed.name[pieces],
                joins=bed.joins.iloc[2 * number : 2 * number + 2],
            )
        )
    return found


def as_bytes(bed: NerveFibreBed) -> bytes:
    """Everything that a bed holds, as bytes."""
    arrays = [getattr(bed, name) for name in "x y depth a b radius name before after".split()]
    arrays += [bed.joins[name].to_numpy() for name in bed.joins.columns if name != "first"]
    parts = [np.ascontiguousarray(array).tobytes() for array in arrays]
    parts += ["".join(bed.joins["first"]).encode(), json.dumps(bed.record).encode()]
    return b"|".join(parts) + repr(bed.reach).encode()


####################################
# The rule, stated a second time   #
####################################


def smoothstep(t: float) -> float:
    """0 up to t = 0, 1 from t = 1, and 3 t^2 - 2 t^3 between."""
    t = min(max(t, 0.0), 1.0)
    return t * t * (3.0 - 2.0 * t)


def towards_the_disc(layers: Layers, x: float, y: float) -> np.ndarray:
    """The direction of the fibres at a place, a unit vector that points towards the
    disc, in the words of the rule: with v the vector from the centre of the disc to
    the place, d its length, e = v / d, phi the angle of v from the direction of the
    fovea and t the unit vector across e on the side of the direction of the fovea, g
    = e + (d x 15 degrees per mm, in radians) x sin^2(phi) x t where d > 1.7 mm and
    abs(phi) > 43.8 degrees, and g = e elsewhere; the direction is -g / abs(g)."""
    disc = np.array(layers.anat["disc"], dtype=float)
    fovea = -disc / math.hypot(*disc)
    v = np.array([x, y]) - disc
    d = math.hypot(*v)
    e = v / d
    phi = math.atan2(fovea[0] * e[1] - fovea[1] * e[0], fovea[0] * e[0] + fovea[1] * e[1])
    t = np.array([-e[1], e[0]])
    if t @ fovea < 0:
        t = -t
    g = e
    if d > RING_MM and abs(math.degrees(phi)) > BEND_FLOOR_DEG:
        g = e + d * math.radians(BEND_DEG_PER_MM) * math.sin(phi) ** 2 * t
    return -g / math.hypot(*g)


def candidates_stated_again(key: np.uint64, box: tissue.Box) -> list[tuple[Any, ...]]:
    """Item 1: (i, j, k, x, y, mark) of every candidate of a box, tile after tile."""
    x0, x1, y0, y1 = box
    found = []
    for i in range(math.floor(x0 / TILE), math.floor(x1 / TILE) + 1):
        for j in range(math.floor(y0 / TILE), math.floor(y1 / TILE) + 1):
            share = float(tissue.hash01(key, POINTS, i, j, 0))
            for k in range(int(poisson.ppf(share, PER_MM2 * TILE * TILE))):
                x = TILE * (i + float(tissue.hash01(key, POINTS, i, j, k + 1, 1)))
                y = TILE * (j + float(tissue.hash01(key, POINTS, i, j, k + 1, 2)))
                if x0 <= x < x1 and y0 <= y < y1:
                    mark = float(tissue.hash01(key, POINTS, i, j, k + 1, 3))
                    found.append((i, j, k, x, y, mark))
    return found


def one_side(
    request: NerveFibreRequest, way: float, start: np.ndarray, length: float
) -> list[np.ndarray]:
    """Item 5: the places of one side of a capillary, step after step from its
    candidate."""
    layers = request.layers
    disc = np.array(layers.anat["disc"], dtype=float)
    disc_radius = float(layers.anat["disc_radius"])
    swing = tissue.waves(request.key, WAVE, SWING_LENGTHS, component=0)
    drawn = request.drawn
    wide = np.flatnonzero(2e3 * np.asarray(drawn.radius) >= WIDE_UM)
    places: list[np.ndarray] = []
    place = np.array(start, dtype=float)
    step = 0
    while True:
        step += 1
        if step * STEP > 0.5 * length:
            break
        towards = towards_the_disc(layers, place[0], place[1])
        left = np.array([-towards[1], towards[0]])
        sideways = SWING * float(tissue.noise(place[None, :], swing)[0])
        place = place + way * STEP * towards + sideways * left
        if float(layer_um(layers, place[0], place[1])) <= FROM_UM:
            break
        if math.hypot(*(place - disc)) <= DISC_END * disc_radius:
            break
        if len(wide):
            distance = np.hypot(drawn.x[wide] - place[0], drawn.y[wide] - place[1])
            nearest = int(np.argmin(distance))
            near_enough = distance[nearest] < WIDE_WITHIN
            if (
                near_enough
                and distance[nearest] < drawn.radius[wide[nearest]] + BEFORE_A_WALL
            ):
                break
        places.append(place)
    return places


def near_an_end(nodes: pd.DataFrame, end: np.ndarray) -> np.ndarray:
    """Item 6: the rows of the nodes of the bed below that lie within reach of a join
    of an end, in the order of their distance, then of x, then of y."""
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    distance = np.hypot(x - end[0], y - end[1])
    rows = np.flatnonzero(distance <= JOIN)
    return np.array(sorted(rows, key=lambda row: (distance[row], x[row], y[row])), dtype=int)


def two_ends(
    request: NerveFibreRequest, ends: tuple[np.ndarray, np.ndarray]
) -> list[tuple[int, int]]:
    """Item 6: what becomes of the two ends of a capillary, and the row of the node
    that each is joined or tied to."""
    nodes, feeding, draining = request.nodes, request.feeding, request.draining
    lean = nodes["lean"].to_numpy()
    near = [near_an_end(nodes, end) for end in ends]
    became = [(LOOSE, -1), (LOOSE, -1)]
    if len(near[0]) and len(near[1]):
        leans = [lean[rows] for rows in near]
        if leans[0].max() - leans[1].min() >= leans[1].max() - leans[0].min():
            picked = near[0][np.argmax(leans[0])], near[1][np.argmin(leans[1])]
        else:
            picked = near[0][np.argmin(leans[0])], near[1][np.argmax(leans[1])]
        became = [(JOINED, int(picked[0])), (JOINED, int(picked[1]))]
    else:
        for end in (0, 1):
            if len(near[end]):
                became[end] = (JOINED, int(near[end][0]))
    if len(feeding) and len(draining):
        to_feed = [
            np.hypot(feeding["x"] - end[0], feeding["y"] - end[1]).to_numpy() for end in ends
        ]
        to_drain = [
            np.hypot(draining["x"] - end[0], draining["y"] - end[1]).to_numpy()
            for end in ends
        ]
        feeds = (
            0
            if to_feed[0].min() + to_drain[1].min() <= to_feed[1].min() + to_drain[0].min()
            else 1
        )
        drains = 1 - feeds
        if became[feeds][0] == LOOSE and to_feed[feeds].min() <= REACH_OF_A_TIE:
            became[feeds] = (FED, int(np.argmin(to_feed[feeds])))
        if became[drains][0] == LOOSE and to_drain[drains].min() <= REACH_OF_A_TIE:
            became[drains] = (DRAINED, int(np.argmin(to_drain[drains])))
    return became


def stated_again(request: NerveFibreRequest) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """The rule of radial capillaries in the words of its seven items, one capillary
    at a time: the capillaries that stand, in the order of the names of their
    candidates, and what the rule counts on the way."""
    layers, key = request.layers, request.key
    disc = np.array(layers.anat["disc"], dtype=float)
    disc_radius = float(layers.anat["disc_radius"])
    found = candidates_stated_again(key, request.box)
    counted = dict(candidates=len(found), too_short=0, without_an_end=0)
    # item 2: how many per mm across the fibres
    asked = []
    for i, j, k, x, y, mark in found:
        layer = float(layer_um(layers, x, y))
        per_mm = (
            1000.0
            / max(SPACING_UM[2], SPACING_UM[0] - SPACING_UM[1] * layer)
            * smoothstep((layer - FROM_UM) / (FULL_UM - FROM_UM))
            * layers.traits["density"]
            * layers.traits["density_bed_0"]
            * MORE
        )
        outside_the_cup = math.hypot(x - disc[0], y - disc[1]) > CUP * disc_radius
        if per_mm > FEWEST_PER_MM and outside_the_cup:
            asked.append((i, j, k, x, y, mark, per_mm))
    counted["asked_for"] = len(asked)
    # item 3: no two side by side; the others are looked for as far as the ellipse
    # reaches along the fibres
    places = np.array([(x, y) for _, _, _, x, y, _, _ in asked]).reshape(-1, 2)
    marks = np.array([mark for *_, mark, _ in asked])
    standing = []
    for number, (i, j, k, x, y, mark, per_mm) in enumerate(asked):
        towards = towards_the_disc(layers, x, y)
        delta = places - places[number]
        along = delta @ towards
        across = delta @ np.array([-towards[1], towards[0]])
        inside = (along / ALONG) ** 2 + (across / (ACROSS / per_mm)) ** 2 < 1.0
        looked_for = np.hypot(delta[:, 0], delta[:, 1]) <= ALONG
        if not (inside & looked_for & (marks < mark)).any():
            standing.append((i, j, k, x, y))
    counted["standing"] = len(standing)
    capillaries = []
    for i, j, k, x, y in standing:
        # item 4: its length, its level and its lumen
        h_1, h_2, h_3 = (
            float(tissue.hash01(key, CAPILLARY, i, j, k, draw)) for draw in (1, 2, 3)
        )
        length = LENGTHS[0] + (LENGTHS[1] - LENGTHS[0]) * h_1
        level = LEVELS[0] + (LEVELS[1] - LEVELS[0]) * h_2
        z = float(ndtri(min(max(h_3, 1e-4), 1.0 - 1e-4)))
        radius = (
            0.5
            * request.lumen
            * min(max(math.exp(LUMEN_SD * z), LUMEN_HELD[0]), LUMEN_HELD[1])
        )
        # item 5: both ways from the candidate; from end 0, away from the disc, to end 1
        start = np.array([x, y])
        away = one_side(request, -1.0, start, length)
        towards = one_side(request, +1.0, start, length)
        points = np.array(away[::-1] + [start] + towards)
        if len(points) < FEWEST_POINTS:
            counted["too_short"] += 1
            continue
        # item 6: its two ends; one that lacks an end is none, and so is one whose two
        # ends are joined to one node
        became = two_ends(request, (points[0], points[-1]))
        lacks_an_end = LOOSE in (became[0][0], became[1][0])
        on_one_node = became[0][0] == became[1][0] == JOINED and became[0][1] == became[1][1]
        if lacks_an_end or on_one_node:
            counted["without_an_end"] += 1
            continue
        # item 7: depth
        layer = 1e-3 * layer_um(layers, points[:, 0], points[:, 1])
        capillaries.append(
            dict(
                name=(i, j, k),
                points=points,
                depth=np.maximum(SHALLOWEST, level * layer),
                radius=radius,
                ends=became,
            )
        )
    counted["capillaries"] = len(capillaries)
    return capillaries, counted


def tie_stated_again(
    request: NerveFibreRequest, capillary: dict[str, Any], end: int
) -> dict[str, Any]:
    """What the join at an end of a capillary of the statement is, as a row of the
    joins of a bed."""
    what, row = capillary["ends"][end]
    i, j, k = capillary["name"]
    name = tissue.hash_u64(request.key, CAPILLARY, i, j, k, 4 + end)
    if what == JOINED:
        node, first, role = int(request.nodes["node"].iloc[row]), "own", RADIAL_CAPILLARY
        radius, pathway = capillary["radius"], -1
    elif what == FED:
        node, first, role = int(request.feeding["node"].iloc[row]), "node", ARTERIOLE
        radius, pathway = 0.5 * request.lumen * A1, int(request.feeding["pathway"].iloc[row])
    else:
        node, first, role = int(request.draining["node"].iloc[row]), "own", VENULE
        radius, pathway = 0.5 * request.lumen * V1, -1
    return dict(
        node=node, piece=-1, first=first, role=role, radius=radius, pathway=pathway, name=name
    )


def held_to_the_statement(request: NerveFibreRequest, bed: NerveFibreBed) -> dict[str, int]:
    """Hold a bed to the rule stated a second time: the same capillaries in the same
    order, their nodes at the same places, the same lumens, names and joins. Returns
    what the statement counted."""
    stated, counted = stated_again(request)
    found = capillaries_of(bed)
    assert len(found) == len(stated)
    for capillary, again in zip(found, stated):
        i, j, k = again["name"]
        pieces = len(again["points"]) - 1
        assert len(capillary["nodes"]) == pieces + 1
        np.testing.assert_allclose(capillary["x"], again["points"][:, 0], rtol=0, atol=1e-12)
        np.testing.assert_allclose(capillary["y"], again["points"][:, 1], rtol=0, atol=1e-12)
        np.testing.assert_allclose(capillary["depth"], again["depth"], rtol=0, atol=1e-13)
        np.testing.assert_allclose(capillary["radius"], again["radius"], rtol=1e-14, atol=0)
        names = tissue.hash_u64(request.key, CAPILLARY, i, j, k, 10 + np.arange(pieces))
        assert np.array_equal(capillary["names"], names)
        for end in (0, 1):
            join = capillary["joins"].iloc[end]
            tie = tie_stated_again(request, again, end)
            assert join["own"] == capillary["nodes"][-end]
            assert math.isnan(join["share"])
            assert math.isclose(join["radius"], tie.pop("radius"), rel_tol=1e-14)
            assert {name: join[name] for name in tie} == tie
    for name, count in counted.items():
        assert bed.record[name] == count, name
    return counted


####################################
# The interface: the request       #
####################################


def test_a_request_holds_what_stands_in_a_field() -> None:
    """A request keeps what it is given, by the names of the interface, with the box
    as four numbers and every parameter of the beds in force."""
    drawn, feeding, draining = vessels()
    nodes = bed_below(BESIDE_THE_DISC)
    # in the order of the interface
    stands = (EYE, LAYERS, PLAN, [2.5, 4.5, -0.3, 1.9], drawn, nodes, no_pieces())
    request = NerveFibreRequest(
        *stands, feeding, draining, np.float64(LUMEN), {"rpc_join": 0.05}
    )
    assert request.key == EYE and request.layers is LAYERS and request.plan is PLAN
    assert request.box == BESIDE_THE_DISC and isinstance(request.box, tuple)
    assert request.drawn is drawn and request.nodes is nodes
    assert request.feeding is feeding and request.draining is draining
    assert request.lumen == LUMEN and type(request.lumen) is float
    assert request.params == bed_params.parameters({"rpc_join": 0.05})
    assert list(request.params) == list(bed_params.PARAMS)
    with pytest.raises(AttributeError):
        request.lumen = 0.007  # type: ignore[misc]
    # two requests are equal when they are the same object
    assert request != request_for(BESIDE_THE_DISC, params={"rpc_join": 0.05})
    assert request == request and len({request, request}) == 1


def without(table: pd.DataFrame, column: str) -> pd.DataFrame:
    """A table without one of its columns."""
    return table.drop(columns=column)


def instead(table: pd.DataFrame, column: str, values: Any) -> pd.DataFrame:
    """A table with other values in one of its columns."""
    changed = table.copy()
    changed[column] = values
    return changed


REFUSED_REQUESTS: dict[str, tuple[dict[str, Any], type, str]] = {
    "a seed for the key": (dict(key=SEED), TypeError, "key of the eye"),
    "a key that is no unsigned number": (dict(key=np.int64(5)), TypeError, "key of the eye"),
    "the key of another eye": (
        dict(key=tissue.seed_key(SEED + 1)),
        ValueError,
        "of its layers, of seed 11",
    ),
    "an anatomy for the layers": (dict(layers=LAYERS.anat), ValueError, "a Layers"),
    "a node table for the plan": (dict(plan=PLAN.table), ValueError, "an EyePlan"),
    "the plan of another eye": (dict(plan=plan_of(SEED + 1)), ValueError, "of seed 12"),
    "a box inside out": (dict(box=(4.5, 2.5, -0.3, 1.9)), ValueError, "x0 <= x1"),
    "a box of three numbers": (dict(box=(2.5, 4.5, -0.3)), ValueError, "x0, x1, y0, y1"),
    "a box without an end": (dict(box=(2.5, math.inf, -0.3, 1.9)), ValueError, "finite"),
    "drawn vessels without their radius": (
        dict(drawn=SimpleNamespace(x=np.zeros(2), y=np.zeros(2), depth=np.zeros(2))),
        ValueError,
        "without ['radius', 'vtype', 'row']",
    ),
    "drawn vessels of two lengths": (
        dict(
            drawn=SimpleNamespace(
                x=np.zeros(2),
                y=np.zeros(2),
                depth=np.zeros(2),
                radius=np.ones(3),
                vtype=np.ones(2, int),
                row=np.zeros(2, int),
            )
        ),
        ValueError,
        "one entry each",
    ),
    "a drawn vessel without a place": (
        dict(
            drawn=SimpleNamespace(
                x=np.array([np.nan, 0.0]),
                y=np.zeros(2),
                depth=np.zeros(2),
                radius=np.ones(2),
                vtype=np.ones(2, int),
                row=np.zeros(2, int),
            )
        ),
        ValueError,
        "'x' of the drawn vessels holds numbers",
    ),
    "nodes that are no table": (dict(nodes=np.zeros((3, 5))), ValueError, "is a table"),
    "nodes without their lean": (
        dict(nodes=without(bed_below(AT_THE_FOVEA), "lean")),
        ValueError,
        "lacks ['lean']",
    ),
    "nodes with words for a place": (
        dict(nodes=instead(bed_below(AT_THE_FOVEA), "x", "here")),
        ValueError,
        "'x' of the nodes of the superficial bed holds numbers",
    ),
    "nodes with fractions for their numbers": (
        dict(nodes=instead(bed_below(AT_THE_FOVEA), "node", 0.5)),
        ValueError,
        "'node' of the nodes of the superficial bed holds whole numbers",
    ),
    "pieces without a name": (
        dict(pieces=pd.DataFrame({"a": [1], "b": [2]})),
        ValueError,
        "lacks ['name']",
    ),
    "pieces with names of another type": (
        dict(pieces=pd.DataFrame({"a": [1], "b": [2], "name": [3]})),
        TypeError,
        "unsigned 64-bit numbers",
    ),
    "feeding nodes without a pathway": (
        dict(feeding=without(vessels()[1], "pathway")),
        ValueError,
        "The feeding nodes of a request",
    ),
    "draining nodes without a place": (
        dict(draining=without(vessels()[2], "y")),
        ValueError,
        "The draining nodes of a request",
    ),
    "a lumen in um": (dict(lumen=6.5), ValueError, "in mm"),
    "a lumen of nothing": (dict(lumen=0.0), ValueError, "above 0"),
    "true for a lumen": (dict(lumen=True), ValueError, "in mm"),
    "a word for a lumen": (dict(lumen="thin"), ValueError, "in mm"),
    "no parameters": (dict(params=None), ValueError, "a dictionary"),
    "a parameter that the beds do not have": (
        dict(params={"rpc_joins": 0.1}),
        ValueError,
        "Unknown parameters",
    ),
    "a pair given as one number": (
        dict(params={"rpc_depth": 0.5}),
        ValueError,
        "takes 2 values",
    ),
}


@pytest.mark.parametrize("case", sorted(REFUSED_REQUESTS))
def test_a_request_refuses_what_is_no_such_thing(case: str) -> None:
    """What cannot stand in a field is refused when the request is made, in a sentence
    that names it."""
    changed, error, said = REFUSED_REQUESTS[case]
    with pytest.raises(error) as refusal:
        request_for(AT_THE_FOVEA, **changed)
    assert said in str(refusal.value), str(refusal.value)


def test_a_request_takes_tables_without_rows() -> None:
    """Tissue in which nothing stands is a request like any other: tables without
    rows, whatever type their empty columns have, and no drawn vessel."""
    nothing = dict(
        drawn=vessels(wide=False, thin=False)[0],
        nodes=pd.DataFrame({name: [] for name in ("node", "x", "y", "depth", "lean")}),
        pieces=pd.DataFrame({name: [] for name in ("a", "b", "name")}),
        feeding=pd.DataFrame({name: [] for name in ("node", "x", "y", "pathway")}),
        draining=pd.DataFrame({name: [] for name in ("node", "x", "y")}),
    )
    bed = radial_capillaries(request_for(BESIDE_THE_DISC, **nothing))
    assert len(bed.x) == len(bed.a) == len(bed.joins) == 0
    # every capillary has been traced and none has an end
    assert bed.record["standing"] == bed.record["too_short"] + bed.record["without_an_end"]
    assert bed.record["without_an_end"] > 100 and bed.record["capillaries"] == 0


def test_radial_capillaries_takes_a_request_and_nothing_else() -> None:
    """What stands in a field is handed over as a request, not as its parts."""
    with pytest.raises(TypeError, match="NerveFibreRequest"):
        radial_capillaries({"key": EYE})  # type: ignore[arg-type]


####################################
# The interface: the bed           #
####################################


def hand_made_bed(**changed: Any) -> NerveFibreBed:
    """A bed of four nodes in a row, three pieces and three joins, with the entries of
    ``changed`` in their place."""
    joins = pd.DataFrame(
        {
            "own": [0, 3, 3],
            "node": [70, -1, 12],
            "piece": [-1, 5, -1],
            "share": [np.nan, 0.25, np.nan],
            "first": ["own", "own", "node"],
            "radius": [0.003, 0.003, 0.004],
            "role": [RADIAL_CAPILLARY, BETWEEN_BEDS, ARTERIOLE],
            "pathway": [-1, -1, 7001],
            "name": np.array([11, 12, 13], dtype=np.uint64),
        }
    )
    given = dict(
        x=[0.0, 0.01, 0.02, 0.03],
        y=[1.0, 1.0, 1.0, 1.0],
        depth=np.full(4, 0.02, dtype=np.float32),
        a=[0, 1, 2],
        b=np.array([1, 2, 3], dtype=np.int32),
        radius=[0.003, 0.003, 0.003],
        name=np.array([1, 2, 3], dtype=np.uint64),
        before=[-1, 0, 1],
        after=[2, 3, -1],
        joins=joins,
        reach=0.5,
        record={"rule": "by hand", "capillaries": 1},
    )
    return NerveFibreBed(**(given | changed))


def test_a_bed_without_an_argument_is_a_bed_of_nothing() -> None:
    """A generator that lays nothing returns ``NerveFibreBed()``: no node, no piece,
    no join, a reach of 0 and an empty record."""
    bed = NerveFibreBed()
    for name in "x y depth a b radius name before after".split():
        assert len(getattr(bed, name)) == 0, name
    assert (
        list(bed.joins.columns)
        == "own node piece share first radius role pathway name".split()
    )
    assert len(bed.joins) == 0 and bed.reach == 0.0 and bed.record == {}
    assert NerveFibreBed().joins is not bed.joins and NerveFibreBed().record is not bed.record


def test_a_bed_keeps_what_it_is_given_in_the_types_of_the_interface() -> None:
    """Whatever lists and kinds of numbers a generator hands over, a bed holds 64-bit
    floating-point places and lumens, 64-bit whole numbers and unsigned 64-bit names,
    and the share of a join that cuts no piece is none."""
    bed = hand_made_bed()
    for name in ("x", "y", "depth", "radius"):
        assert getattr(bed, name).dtype == np.float64, name
    for name in ("a", "b", "before", "after"):
        assert getattr(bed, name).dtype == np.int64, name
    assert bed.name.dtype == np.uint64 and bed.joins["name"].dtype == np.uint64
    assert np.array_equal(bed.b, [1, 2, 3]) and np.array_equal(bed.after, [2, 3, -1])
    whole = ["own", "node", "piece", "role", "pathway"]
    assert all(bed.joins[name].dtype == np.int64 for name in whole)
    assert bed.joins["first"].tolist() == ["own", "own", "node"]
    assert bed.joins["share"].isna().tolist() == [True, False, True]
    assert bed.reach == 0.5 and type(bed.reach) is float
    assert bed.record == {"rule": "by hand", "capillaries": 1}
    with pytest.raises(AttributeError):
        bed.reach = 1.0  # type: ignore[misc]
    # a share that is given beside a node means nothing and is not kept
    joins = hand_made_bed().joins
    joins.loc[0, "share"] = 0.9
    assert hand_made_bed(joins=joins).joins["share"].isna().tolist() == [True, False, True]


def test_a_bed_of_straight_pieces_names_no_node_before_or_after_a_piece() -> None:
    """A generator whose pieces take no smooth course says so with -1 everywhere."""
    bed = hand_made_bed(before=np.full(3, -1), after=np.full(3, -1))
    assert np.array_equal(bed.before, [-1, -1, -1]) and np.array_equal(bed.after, bed.before)


def joins_with(column: str, values: Any) -> pd.DataFrame:
    """The joins of the bed by hand with other values in one column."""
    return instead(hand_made_bed().joins, column, values)


REFUSED_BEDS: dict[str, tuple[dict[str, Any], type, str]] = {
    "a node without a depth": (dict(depth=[0.02, np.nan, 0.02, 0.02]), ValueError, "'depth'"),
    "places in a table": (dict(x=np.zeros((4, 1))), ValueError, "one entry after the other"),
    "fewer depths than places": (dict(depth=[0.02, 0.02]), ValueError, "one entry each"),
    "a piece to a node that the bed lacks": (dict(b=[1, 2, 4]), ValueError, "two different"),
    "a piece from a node to itself": (dict(a=[0, 2, 2], b=[1, 2, 3]), ValueError, "entry 1"),
    "a piece from a node below 0": (dict(a=[-1, 1, 2]), ValueError, "two different"),
    "a piece without a lumen": (dict(radius=[0.003, 0.0, 0.003]), ValueError, "a lumen"),
    "fewer lumens than pieces": (dict(radius=[0.003, 0.003]), ValueError, "one entry each"),
    "names of another type": (dict(name=np.array([1, 2, 3])), TypeError, "unsigned 64-bit"),
    "a node before a piece that the bed lacks": (
        dict(before=[-1, 0, 9]),
        ValueError,
        "before a piece",
    ),
    "a node after a piece below -1": (dict(after=[2, 3, -2]), ValueError, "after a piece"),
    "joins that are no table": (dict(joins=[1, 2, 3]), ValueError, "The joins of a bed"),
    "joins without their role": (
        dict(joins=without(hand_made_bed().joins, "role")),
        ValueError,
        "lacks ['role']",
    ),
    "a join of a node that the bed lacks": (
        dict(joins=joins_with("own", [0, 3, 4])),
        ValueError,
        "A join ties a node of the bed",
    ),
    "a join to a node and to a piece": (
        dict(joins=joins_with("piece", [3, 5, -1])),
        ValueError,
        "ties to one thing",
    ),
    "a join to nothing": (
        dict(joins=joins_with("node", [70, -1, -1])),
        ValueError,
        "ties to one thing",
    ),
    "a join to a node below -1": (
        dict(joins=joins_with("node", [70, -1, -5])),
        ValueError,
        "ties to one thing",
    ),
    "a join to a piece and to a node below -1": (
        dict(joins=joins_with("node", [70, -5, 12])),
        ValueError,
        "the other is -1",
    ),
    "a join to a node and to a piece below -1": (
        dict(joins=joins_with("piece", [-1, 5, -3])),
        ValueError,
        "the other is -1",
    ),
    "a cut at the end of a piece": (
        dict(joins=joins_with("share", [np.nan, 1.0, np.nan])),
        ValueError,
        "between 0 and 1",
    ),
    "a cut without a share": (
        dict(joins=joins_with("share", [np.nan, np.nan, np.nan])),
        ValueError,
        "between 0 and 1",
    ),
    "a join that runs from neither end": (
        dict(joins=joins_with("first", ["own", "piece", "node"])),
        ValueError,
        "runs from its end",
    ),
    "a join without a lumen": (
        dict(joins=joins_with("radius", [0.003, -0.003, 0.004])),
        ValueError,
        "A join has a lumen",
    ),
    "a join with the role of a grown capillary": (
        dict(joins=joins_with("role", [7, BETWEEN_BEDS, ARTERIOLE])),
        ValueError,
        "one of the roles (10, 11, 2, 3)",
    ),
    "a capillary with a pathway": (
        dict(joins=joins_with("pathway", [7001, -1, 7001])),
        ValueError,
        "The pathway of a join",
    ),
    "a pathway below -1": (
        dict(joins=joins_with("pathway", [-1, -1, -2])),
        ValueError,
        "The pathway of a join",
    ),
    "join names of another type": (
        dict(joins=joins_with("name", [11, 12, 13])),
        TypeError,
        "unsigned 64-bit",
    ),
    "a reach below 0": (dict(reach=-0.1), ValueError, "The reach of a bed"),
    "a reach without an end": (dict(reach=math.inf), ValueError, "The reach of a bed"),
    "a word for the reach": (dict(reach="far"), ValueError, "The reach of a bed"),
    "true for the reach": (dict(reach=True), ValueError, "The reach of a bed"),
    "a record that is no dictionary": (
        dict(record=[1, 2]),
        ValueError,
        "The record of a bed",
    ),
    "a record with a number of numpy": (
        dict(record={"capillaries": np.int64(1)}),
        ValueError,
        "The record of a bed",
    ),
    "a record with a tuple": (
        dict(record={"box": (1, 2)}),
        ValueError,
        "The record of a bed",
    ),
}


@pytest.mark.parametrize("case", sorted(REFUSED_BEDS))
def test_a_bed_that_is_none_is_refused(case: str) -> None:
    """A generator cannot hand over what is no bed: it is refused when it is made, by
    what it breaks."""
    changed, error, said = REFUSED_BEDS[case]
    with pytest.raises(error) as refusal:
        hand_made_bed(**changed)
    assert said in str(refusal.value), str(refusal.value)


def test_the_roles_of_a_bed_are_roles_of_the_files_of_a_network() -> None:
    """The four roles that a join can have are those of the format by number and by
    name; a radial capillary is of the bed of the nerve fibre layer, a capillary
    between beds of none, an arteriole and a venule may be of that bed, and only
    those two may belong to a pathway."""
    assert nerve_fibre._ROLES_OF_A_JOIN == (RADIAL_CAPILLARY, BETWEEN_BEDS, ARTERIOLE, VENULE)
    assert interchange.ROLES[RADIAL_CAPILLARY] == "radial capillary of the nerve fibre layer"
    assert interchange.ROLES[BETWEEN_BEDS] == "capillary between beds"
    assert interchange.ROLES[ARTERIOLE] == "arteriole of a bed"
    assert interchange.ROLES[VENULE] == "venule of a bed"
    assert interchange.ROLE_BEDS[RADIAL_CAPILLARY] == (0,)
    assert interchange.ROLE_BEDS[BETWEEN_BEDS] == (4,)
    assert 0 in interchange.ROLE_BEDS[ARTERIOLE] and 0 in interchange.ROLE_BEDS[VENULE]
    assert interchange.ROLE_KINDS[ARTERIOLE] == (ARTERY,)
    assert interchange.ROLE_KINDS[VENULE] == (VEIN,)
    with_pathway = set(nerve_fibre._ROLES_WITH_A_PATHWAY)
    assert with_pathway == {ARTERIOLE, VENULE} <= set(interchange.PATHWAY_ROLES)
    assert not {RADIAL_CAPILLARY, BETWEEN_BEDS} & set(interchange.PATHWAY_ROLES)


def test_the_module_reads_what_stands_above_it_and_makes_no_generator() -> None:
    """Of the package the module imports the randomness of the tissue, the layer
    model, the parameters, the plan and the drawn vessels of a field, the last for the
    type of its request alone; it makes no random generator and leans on no library
    that the package does not require. Its public names are the request, the bed and
    the rule."""
    tree = ast.parse(Path(nerve_fibre.__file__).read_text(encoding="utf-8"))
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, "a relative import is an import of the package"
            assert node.module is not None
            imported.update(f"{node.module}.{alias.name}" for alias in node.names)
    retina = "vivarium_eye_vessels.retina"
    assert {name for name in imported if name.startswith("vivarium")} == {
        f"{retina}.bed_params",
        f"{retina}.tissue",
        f"{retina}.fields.Drawn",
        f"{retina}.layers.Layers",
        f"{retina}.tissue.Box",
        f"{retina}.wiring.EyePlan",
    }
    # the drawn vessels are named where the request is typed and nowhere else: the rule
    # reads them by the names of their entries
    named = [node for node in ast.walk(tree) if isinstance(node, ast.Name)]
    assert sum(node.id == "Drawn" for node in named) == 1
    for module in imported:
        assert "random" not in module and "networkx" not in module, module
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    attributes = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    assert len(names) > 100, "the module was not read"
    assert not (names | attributes) & {"default_rng", "RandomState", "Generator", "random"}
    public = {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and not node.name.startswith("_")
    }
    assert public == {"NerveFibreRequest", "NerveFibreBed", "radial_capillaries"}
    for stream in ("nfl_points", "nfl_capillary", "nfl_wave"):
        assert stream in tissue.STREAMS


####################################
# The candidates                   #
####################################


def test_the_candidates_of_a_tile_are_the_same_in_every_box() -> None:
    """A candidate belongs to its tile: how many a tile has, where they lie and their
    marks are hashes of the eye and of the tile. So a box holds the candidates of
    every larger box that fall into it, in the same order, and one tile is held as it
    is."""
    i, j = THE_TILE
    tile = (TILE * i, TILE * (i + 1), TILE * j, TILE * (j + 1))
    names, places, marks = nerve_fibre._candidates(EYE, tile)
    assert len(marks) == THE_CANDIDATES_OF_THE_TILE["count"]
    assert np.array_equal(names[:, 0], np.full(len(marks), i))
    assert np.array_equal(names[:, 1], np.full(len(marks), j))
    assert np.array_equal(names[:, 2], np.arange(len(marks)))
    first = [(*place, mark) for place, mark in zip(places[:3].tolist(), marks[:3].tolist())]
    assert first == [tuple(point) for point in THE_CANDIDATES_OF_THE_TILE["first"]]
    assert depth_inside(tile, places[:, 0], places[:, 1]).min() >= 0.0
    assert marks.min() >= 0.0 and marks.max() < 1.0
    # in a box that cuts the tile, about it and beside it
    for box in ((3.05, 3.2, 0.8, 0.95), larger(tile, 0.6), (2.37, 3.11, 0.41, 0.83), WIDER):
        of_box, where, with_marks = nerve_fibre._candidates(EYE, box)
        of_tile = (of_box[:, 0] == i) & (of_box[:, 1] == j)
        inside = depth_inside(box, places[:, 0], places[:, 1]) >= 0.0
        inside &= (places[:, 0] < box[1]) & (places[:, 1] < box[3])
        assert np.array_equal(of_box[of_tile], names[inside])
        assert where[of_tile].tobytes() == places[inside].tobytes()
        assert with_marks[of_tile].tobytes() == marks[inside].tobytes()
        # in the order of the names
        order = np.lexsort((of_box[:, 2], of_box[:, 1], of_box[:, 0]))
        assert np.array_equal(order, np.arange(len(of_box)))
        assert depth_inside(box, where[:, 0], where[:, 1]).min() >= 0.0
        assert where[:, 0].max() < box[1] and where[:, 1].max() < box[3]


def test_the_candidates_are_a_hash_of_the_eye_and_of_their_names() -> None:
    """The candidates of a box, hash for hash: the number of points of the tile (i, j)
    is the Poisson quantile of the hash of (i, j, 0), and its point k lies at a
    quarter of a millimetre times (i + the hash of (i, j, k + 1, 1), j + the hash of
    (..., 2)) and has the mark of (..., 3)."""
    for box in (BESIDE_THE_DISC, (-0.31, 0.12, 0.07, 0.6)):
        names, places, marks = nerve_fibre._candidates(EYE, box)
        again = candidates_stated_again(EYE, box)
        assert len(again) == len(marks) > 100
        assert [tuple(name) for name in names.tolist()] == [point[:3] for point in again]
        assert places.tolist() == [list(point[3:5]) for point in again]
        assert marks.tolist() == [point[5] for point in again]
    # another eye has other candidates
    other = nerve_fibre._candidates(tissue.seed_key(SEED + 1), BESIDE_THE_DISC)
    assert len(other[2]) != len(marks) or not np.array_equal(other[1], places)


def test_a_tile_holds_a_poisson_number_of_candidates() -> None:
    """The number of candidates of a tile is the least count that a Poisson
    distribution of 32.5, the mean of a tile at 520 per mm^2, reaches at the share
    that the tile draws. Over many tiles there are 520 to the mm^2, spread as such a
    number is, and their marks are even."""
    share = np.r_[np.linspace(1e-12, 1.0 - 1e-12, 20001), 0.5]
    share = np.r_[share, np.random.default_rng(2).random(100000)]
    counts = nerve_fibre._points_of_a_tile(share)
    assert np.array_equal(counts, poisson.ppf(share, PER_MM2 * TILE * TILE).astype(int))
    assert counts.min() < 5 and counts.max() > 75
    # the least and the greatest share that a hash gives have a count too
    assert nerve_fibre._points_of_a_tile(np.array([0.0, 1.0 - 2.0**-53])).tolist() == [0, 88]
    names, places, marks = nerve_fibre._candidates(EYE, (-6.0, 6.0, -5.0, 5.0))
    tiles, per_tile = np.unique(names[:, :2], axis=0, return_counts=True)
    assert len(tiles) == 48 * 40
    assert abs(per_tile.mean() - 32.5) < 4 * math.sqrt(32.5 / len(tiles))
    assert 0.9 * 32.5 < per_tile.var() < 1.1 * 32.5
    assert abs(marks.mean() - 0.5) < 4 * math.sqrt(1 / 12 / len(marks))
    cells = np.histogram2d(places[:, 0] % TILE, places[:, 1] % TILE, bins=5)[0]
    assert cells.min() > 0.9 * len(marks) / 25
    assert cells.max() < 1.1 * len(marks) / 25


####################################
# The fibres                       #
####################################


def test_the_fibres_point_to_the_disc_and_lean_to_the_fovea() -> None:
    """The direction of the fibres of this rule is a unit vector that points towards
    the disc: straight at it within 1.7 mm of its centre and within 43.8 degrees of
    the direction of the fovea, and elsewhere leaning to the side of the fovea, the
    more the farther from the disc. It is the direction of the statement."""
    places = np.random.default_rng(3).uniform((-3.0, -4.0), (9.0, 5.0), (4000, 2))
    places = np.concatenate([places, DISC + 0.01 * (places[:400] - DISC)])
    direction = nerve_fibre._fibre_direction(LAYERS, places[:, 0], places[:, 1])
    assert direction.shape == (len(places), 2)
    np.testing.assert_allclose(np.hypot(direction[:, 0], direction[:, 1]), 1.0, rtol=1e-15)
    again = np.array([towards_the_disc(LAYERS, x, y) for x, y in places])
    np.testing.assert_allclose(direction, again, rtol=0, atol=1e-14)
    to_disc = DISC - places
    distance = np.hypot(to_disc[:, 0], to_disc[:, 1])
    to_disc = to_disc / distance[:, None]
    fovea = -DISC / math.hypot(*DISC)
    angle = np.degrees(np.arccos(np.clip(-to_disc @ fovea, -1.0, 1.0)))
    straight = (distance <= RING_MM) | (angle <= BEND_FLOOR_DEG)
    assert 500 < straight.sum() < len(places) - 500
    np.testing.assert_allclose(direction[straight], to_disc[straight], rtol=0, atol=1e-14)
    # elsewhere the fibre comes from the side of the fovea: seen against its
    # direction, away from the disc, it turns towards the fovea by an angle whose
    # tangent is the distance times 15 degrees per mm times sin^2
    leaning = ~straight
    cosine = np.einsum("ij,ij->i", direction[leaning], to_disc[leaning])
    sine = np.abs(
        direction[leaning, 0] * to_disc[leaning, 1]
        - direction[leaning, 1] * to_disc[leaning, 0]
    )
    tangent = sine / cosine
    asked = (
        distance[leaning]
        * math.radians(BEND_DEG_PER_MM)
        * np.sin(np.radians(angle[leaning])) ** 2
    )
    np.testing.assert_allclose(tangent, asked, rtol=1e-9, atol=1e-15)
    away = -direction[leaning]
    radial = -to_disc[leaning]
    across = away - np.einsum("ij,ij->i", away, radial)[:, None] * radial
    assert (across @ fovea > 0).all()
    # it is a rule of its own, not the axis of the fibres of the layer model
    axis = LAYERS.fibre_axis(places[:, 0], places[:, 1])
    along_axis = np.abs(direction[:, 0] * np.cos(axis) + direction[:, 1] * np.sin(axis))
    assert (along_axis < 0.9).sum() > 500


def test_the_fibres_are_read_from_the_layer_model() -> None:
    """Where the fibres begin to lean, by how much and off which directions are
    numbers of the layer model: with another circle round the disc the fibres lean
    elsewhere."""
    near = Layers.of_seed(SEED, params={"nfl_ring": 0.6})
    x, y = np.array([DISC[0] - 0.5, DISC[0] - 0.5]), np.array([DISC[1] + 1.0, DISC[1] - 1.0])
    usual = nerve_fibre._fibre_direction(LAYERS, x, y)
    other = nerve_fibre._fibre_direction(near, x, y)
    to_disc = (DISC - np.column_stack([x, y])) / np.hypot(x - DISC[0], y - DISC[1])[:, None]
    np.testing.assert_allclose(usual, to_disc, rtol=0, atol=1e-14)
    assert np.abs(other - to_disc).max() > 0.05


####################################
# No two side by side              #
####################################


def who_stays(
    places: list[tuple[float, float]],
    marks: list[float],
    across: float | list[float],
    direction: tuple[float, float] = (1.0, 0.0),
    along: float = ALONG,
) -> list[int]:
    """The numbers of the candidates that stay, of candidates by hand whose ellipses
    all lie in one direction."""
    count = len(marks)
    stays = nerve_fibre._thin(
        np.array(places, dtype=float).reshape(count, 2),
        np.array(marks, dtype=float),
        np.full(count, along),
        np.broadcast_to(np.asarray(across, dtype=float), (count,)).copy(),
        np.tile(np.array(direction, dtype=float), (count, 1)),
    )
    return np.flatnonzero(stays).tolist()


def test_a_candidate_goes_when_one_of_a_lower_mark_lies_inside_its_ellipse() -> None:
    """Four candidates on a line along the fibres and two beside it, by hand. A
    candidate goes when another with a lower mark lies inside its ellipse, in one
    pass; and it is its own ellipse that counts: of two candidates that keep
    different room across the fibres one can see the other and not be seen."""
    places = [(0.0, 0.0), (0.1, 0.0), (0.3, 0.0), (0.56, 0.0), (0.0, 0.03), (0.1, -0.03)]
    marks = [0.5, 0.2, 0.6, 0.9, 0.7, 0.1]
    # 20 um of room across: 0 and 2 go by 1; nobody lies within 0.2475 mm of 3; 4 and
    # 5 lie beside every ellipse
    assert who_stays(places, marks, 0.02) == [1, 3, 4, 5]
    # 50 um: 4 lies in the ellipse of 0 and goes by it, 1 goes by 5; 0 still goes by
    # 1, which went itself: one pass
    assert who_stays(places, marks, 0.05) == [3, 5]
    # the ellipse turns with the fibres: along y, 4 goes by 0 and 1 by 5
    assert who_stays(places, marks, 0.02, direction=(0.0, 1.0)) == [0, 2, 3, 5]
    # room of its own: 1 keeps 50 um and goes by 5, which keeps 20 um and stays
    # whatever the mark of 1
    own = [0.02, 0.05, 0.02, 0.02, 0.02, 0.02]
    assert who_stays(places, marks, own) == [3, 4, 5]
    assert who_stays(places, [0.5, 0.05, 0.6, 0.9, 0.7, 0.1], own) == [1, 3, 4, 5]
    # the lower mark stays: with the marks the other way round, the other one
    assert who_stays(places[:2], [0.5, 0.2], 0.02) == [1]
    assert who_stays(places[:2], [0.2, 0.5], 0.02) == [0]
    # equal marks take nobody out; one candidate stays; no candidate is none
    assert who_stays(places[:2], [0.4, 0.4], 0.05) == [0, 1]
    assert who_stays(places[:1], [0.4], 0.05) == [0]
    assert who_stays([], [], 0.05) == []


def test_the_others_are_looked_for_as_far_as_the_ellipse_reaches_along_the_fibres() -> None:
    """Where few capillaries are asked for, the ellipse of a candidate is wider across
    the fibres than it is long. The others are looked for within its length along the
    fibres all the same: a candidate of a lower mark that lies inside the ellipse and
    farther away than that takes nobody out."""
    across = 0.37
    assert across > ALONG
    # 0.26 mm across the fibres: inside the ellipse of the other, and not looked for
    assert who_stays([(0.0, 0.0), (0.0, -0.26)], [0.5, 0.1], across) == [0, 1]
    # 0.24 mm: looked for and found
    assert who_stays([(0.0, 0.0), (0.0, -0.24)], [0.5, 0.1], across) == [1]
    # along the fibres the ellipse ends where the search does
    assert who_stays([(0.0, 0.0), (0.2476, 0.0)], [0.5, 0.1], across) == [0, 1]
    assert who_stays([(0.0, 0.0), (0.2474, 0.0)], [0.5, 0.1], across) == [1]


def test_pairs_are_held_against_their_ellipses_a_few_at_a_time(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Many candidates are thinned in parts, to the same result as all at once."""
    rng = np.random.default_rng(5)
    places = rng.uniform(0.0, 1.5, (3000, 2))
    marks, across = rng.random(3000), rng.uniform(0.02, 0.3, 3000)
    angle = rng.uniform(0.0, 2 * np.pi, 3000)
    direction = np.column_stack([np.cos(angle), np.sin(angle)])
    long = np.full(3000, 0.2475)
    at_once = nerve_fibre._thin(places, marks, long, across, direction)
    assert 10 < at_once.sum() < 1000
    monkeypatch.setattr(nerve_fibre, "_PAIRS_AT_A_TIME", 1000)
    assert np.array_equal(nerve_fibre._thin(places, marks, long, across, direction), at_once)


####################################
# The two ends                     #
####################################

# Two ends half a millimetre apart, and tables to put about them.
ENDS = np.array([[[0.0, 0.0], [0.5, 0.0]]])
RULES = bed_params.parameters()


def table_of(*rows: tuple[float, ...], lean: bool = False) -> dict[str, np.ndarray]:
    """Nodes at the places of ``rows`` (x, y and, for nodes of a bed, their lean),
    numbered from 0 in the order given."""
    values = np.array(rows, dtype=float).reshape(len(rows), 3 if lean else 2)
    table = {"node": np.arange(len(rows)), "x": values[:, 0], "y": values[:, 1]}
    if lean:
        table["lean"] = values[:, 2]
    else:
        table["pathway"] = 100 + np.arange(len(rows))
    return table


NOBODY = table_of()
NO_BED = table_of(lean=True)


def ends_of(
    nodes: dict[str, np.ndarray],
    feeding: dict[str, np.ndarray] = NOBODY,
    draining: dict[str, np.ndarray] = NOBODY,
) -> list[tuple[int, int]]:
    """What becomes of the two ends ``ENDS``, and the row that each has."""
    became, row = nerve_fibre._ends(RULES, nodes, feeding, draining, ENDS)
    return list(zip(became[0].tolist(), row[0].tolist()))


def test_two_ends_over_the_bed_take_the_nodes_whose_leans_lie_farthest_apart() -> None:
    """Both ends have nodes of the bed below in reach. One end takes its node of the
    largest lean and the other its node of the least: end 0 the largest when that
    leaves the two leans at least as far apart as the other way round."""
    nodes = table_of(
        (0.01, 0.0, 0.20), (0.02, 0.0, -0.10), (0.51, 0.0, 0.05), (0.52, 0.0, 0.30), lean=True
    )
    # 0.20 - 0.05 against 0.30 - (-0.10): end 1 takes the largest
    assert ends_of(nodes) == [(JOINED, 1), (JOINED, 3)]
    nodes["lean"] = np.array([0.20, -0.10, -0.25, 0.30])
    # 0.20 - (-0.25) against 0.30 - (-0.10): end 0 takes the largest
    assert ends_of(nodes) == [(JOINED, 0), (JOINED, 2)]
    nodes["lean"] = np.array([0.20, -0.10, -0.20, 0.30])
    # 0.40 against 0.40: end 0 takes the largest
    assert ends_of(nodes) == [(JOINED, 0), (JOINED, 2)]
    # of two nodes of one lean the nearer; the nearest is not asked for otherwise
    nodes["lean"] = np.array([0.20, 0.20, -0.20, -0.20])
    assert ends_of(nodes) == [(JOINED, 0), (JOINED, 2)]
    nodes["x"] = np.array([0.02, 0.01, 0.52, 0.51])
    assert ends_of(nodes) == [(JOINED, 1), (JOINED, 3)]
    # a node that is too far has no say
    far = table_of((0.01, 0.0, 0.0), (0.0, 0.0901, 9.0), (0.51, 0.0, 0.1), lean=True)
    assert ends_of(far) == [(JOINED, 0), (JOINED, 2)]
    near = table_of((0.01, 0.0, 0.0), (0.0, 0.0899, 9.0), (0.51, 0.0, 0.1), lean=True)
    assert ends_of(near) == [(JOINED, 1), (JOINED, 2)]


def test_an_end_alone_over_the_bed_takes_its_nearest_node() -> None:
    """Only one end has nodes of the bed below in reach: it takes the nearest, of two
    at one distance the one of the smaller x, then of the smaller y, whatever their
    leans; the other end stays loose."""
    nodes = table_of(
        (0.03, 0.0, 0.9), (0.0, 0.03, 0.1), (0.0, -0.03, 0.5), (0.02, 0.02, 0.0), lean=True
    )
    assert ends_of(nodes) == [(JOINED, 3), (LOOSE, -1)]
    nodes = table_of((0.03, 0.0, 0.9), (0.0, 0.03, 0.1), (0.0, -0.03, 0.5), lean=True)
    assert ends_of(nodes) == [(JOINED, 2), (LOOSE, -1)]
    assert ends_of(table_of((0.03, 0.0, 0.9), (0.0, 0.03, 0.1), lean=True))[0] == (JOINED, 1)
    assert ends_of(table_of((0.0, 0.03, 0.9), (0.0, -0.03, 0.1), lean=True))[0] == (JOINED, 1)
    nodes = table_of((0.53, 0.0, 0.9), (0.47, 0.0, 0.1), lean=True)
    assert ends_of(nodes) == [(LOOSE, -1), (JOINED, 1)]
    assert ends_of(NO_BED) == [(LOOSE, -1), (LOOSE, -1)]


def test_an_end_without_the_bed_is_tied_to_a_drawn_vessel() -> None:
    """Of the two ends the feeding one is that for which its way to the nearest
    feeding node and the way of the other to the nearest draining node are shorter
    together. An end that is not joined is tied as what that makes it, if its node
    lies within 0.30 mm."""
    over_end_1 = table_of((0.5, 0.01, 0.0), lean=True)
    feeding = table_of((0.9, 0.9), (0.0, 0.1))
    draining = table_of((0.5, 0.2), (2.0, 2.0))
    # 0.1 + 0.2 against the long ways: end 0 is the feeding end and is tied
    assert ends_of(over_end_1, feeding, draining) == [(FED, 1), (JOINED, 0)]
    # no bed at all: end 0 is fed and end 1 drained
    assert ends_of(NO_BED, feeding, draining) == [(FED, 1), (DRAINED, 0)]
    # the other way round: the feeding node at end 1, the draining one at end 0
    assert ends_of(NO_BED, table_of((0.5, 0.1)), table_of((0.0, 0.2))) == [
        (DRAINED, 0),
        (FED, 0),
    ]
    # at equal sums end 0 feeds
    assert ends_of(NO_BED, table_of((0.25, 0.1)), table_of((0.25, -0.1))) == [
        (FED, 0),
        (DRAINED, 0),
    ]
    # an end is tied as what the rule makes it and as nothing else: end 0 is the
    # draining end here, and the feeding node beside it does not count
    feeding = table_of((0.5, 0.1), (0.0, 0.29))
    assert ends_of(over_end_1, feeding, table_of((0.0, 0.35))) == [(LOOSE, -1), (JOINED, 0)]
    # within 0.30 mm, and not beyond
    assert ends_of(NO_BED, table_of((0.0, 0.3)), table_of((0.5, 0.3))) == [
        (FED, 0),
        (DRAINED, 0),
    ]
    assert ends_of(NO_BED, table_of((0.0, 0.301)), table_of((0.5, 0.3))) == [
        (LOOSE, -1),
        (DRAINED, 0),
    ]
    assert ends_of(NO_BED, table_of((0.0, 0.3)), table_of((0.5, 0.301))) == [
        (FED, 0),
        (LOOSE, -1),
    ]
    # an end over the bed is joined to it whatever stands beside it
    both = table_of((0.0, 0.01, 0.0), (0.5, 0.01, 0.0), lean=True)
    assert ends_of(both, table_of((0.0, 0.001)), table_of((0.5, 0.001))) == [
        (JOINED, 0),
        (JOINED, 1),
    ]


def test_without_feeding_or_without_draining_nodes_no_end_is_tied() -> None:
    """A request that lists no node that may feed the bed, or none that may drain it,
    ties no end, also not to the nodes that it does list."""
    feeding, draining = table_of((0.0, 0.1)), table_of((0.5, 0.1))
    assert ends_of(NO_BED, feeding, draining) == [(FED, 0), (DRAINED, 0)]
    assert ends_of(NO_BED, feeding, NOBODY) == [(LOOSE, -1), (LOOSE, -1)]
    assert ends_of(NO_BED, NOBODY, draining) == [(LOOSE, -1), (LOOSE, -1)]


def test_the_ends_of_many_capillaries_are_those_of_each() -> None:
    """What becomes of an end does not depend on the other capillaries that are asked
    with it."""
    rng = np.random.default_rng(8)
    ends = rng.uniform(0.0, 1.0, (60, 2, 2))
    nodes = table_of(
        *[(x, y, lean) for x, y, lean in rng.uniform(0.0, 1.0, (25, 3))], lean=True
    )
    feeding = table_of(*rng.uniform(0.0, 1.0, (4, 2)).tolist())
    draining = table_of(*rng.uniform(0.0, 1.0, (4, 2)).tolist())
    became, row = nerve_fibre._ends(RULES, nodes, feeding, draining, ends)
    assert {LOOSE, JOINED, FED, DRAINED} == set(became.ravel().tolist())
    for capillary in range(len(ends)):
        alone = nerve_fibre._ends(
            RULES, nodes, feeding, draining, ends[capillary : capillary + 1]
        )
        assert np.array_equal(alone[0][0], became[capillary])
        assert np.array_equal(alone[1][0], row[capillary])
    nobody = nerve_fibre._ends(RULES, nodes, feeding, draining, ends[:0])
    assert nobody[0].shape == nobody[1].shape == (0, 2)


####################################
# The bed                          #
####################################


def test_radial_capillaries_returns_a_bed_that_is_tied_to_what_the_request_lists(
    beside_the_disc: tuple[NerveFibreRequest, NerveFibreBed],
) -> None:
    """The pieces of the bed join its own nodes only. Every join ties one of its
    nodes to a node that the request lists, runs from one of its two ends and has a
    name; it cuts no piece. A join to the bed below is a radial capillary that runs
    from the end, a tie to a feeding node an arteriole of the pathway of that node
    that runs from the drawn node, a tie to a draining node a venule of no pathway
    that runs from the end. The reach is at most the halo less 0.15 mm."""
    request, bed = beside_the_disc
    nodes = len(bed.x)
    assert nodes == len(bed.y) == len(bed.depth) > 1000
    assert len(bed.a) == len(bed.b) == len(bed.radius) == len(bed.name) > 1000
    assert bed.a.min() >= 0 and bed.b.max() == nodes - 1 and (bed.a != bed.b).all()
    assert np.isfinite(np.r_[bed.x, bed.y, bed.depth, bed.radius]).all()
    joins = bed.joins
    assert ((joins["own"] >= 0) & (joins["own"] < nodes)).all()
    assert (joins["piece"] == -1).all() and joins["share"].isna().all()
    role = joins["role"].to_numpy()
    assert set(role.tolist()) == {RADIAL_CAPILLARY, ARTERIOLE, VENULE}
    of_bed = set(request.nodes["node"].tolist())
    pathway_of = dict(
        zip(request.feeding["node"].tolist(), request.feeding["pathway"].tolist())
    )
    of_drains = set(request.draining["node"].tolist())
    assert not of_bed & (set(pathway_of) | of_drains)
    for _, join in joins.iterrows():
        if join["role"] == RADIAL_CAPILLARY:
            assert join["node"] in of_bed and join["first"] == "own" and join["pathway"] == -1
        elif join["role"] == ARTERIOLE:
            assert join["first"] == "node" and join["pathway"] == pathway_of[join["node"]] > 0
            assert math.isclose(join["radius"], 0.5 * LUMEN * A1, rel_tol=1e-15)
        else:
            assert join["node"] in of_drains and join["first"] == "own"
            assert join["pathway"] == -1
            assert math.isclose(join["radius"], 0.5 * LUMEN * V1, rel_tol=1e-15)
    assert (role == ARTERIOLE).sum() >= 5 and (role == VENULE).sum() >= 5
    # the join of an end to the bed below has the lumen of its capillary
    for capillary in capillaries_of(bed):
        for _, join in capillary["joins"].iterrows():
            if join["role"] == RADIAL_CAPILLARY:
                assert join["radius"] == capillary["radius"][0]
    assert bed.reach == REACH <= request.params["halo"] - 0.15
    assert json.loads(json.dumps(bed.record)) == bed.record


def test_the_bed_beside_the_disc_is_the_rule_stated_a_second_time(
    beside_the_disc: tuple[NerveFibreRequest, NerveFibreBed],
) -> None:
    """Where the layer is thick: the bed is what the seven items of the rule give,
    one capillary at a time: the same capillaries in the order of their names, the
    same places to a billionth of a micrometre, the same lumens, names and joins, and
    the same counts on the way."""
    request, bed = beside_the_disc
    counted = held_to_the_statement(request, bed)
    # the scene has every way in which a capillary ends or is none
    assert counted["too_short"] >= 5 and counted["without_an_end"] >= 5
    assert counted["capillaries"] >= 80


def test_the_bed_at_the_fovea_is_the_rule_stated_a_second_time(
    at_the_fovea: tuple[NerveFibreRequest, NerveFibreBed],
) -> None:
    """Where the layer thins out: most candidates are asked for too few capillaries,
    and the bed is still the statement."""
    request, bed = at_the_fovea
    counted = held_to_the_statement(request, bed)
    assert counted["asked_for"] < 0.6 * counted["candidates"]
    assert counted["capillaries"] >= 5


def test_a_capillary_whose_two_ends_are_joined_to_one_node_is_none(
    beside_the_disc: tuple[NerveFibreRequest, NerveFibreBed],
) -> None:
    """Where every node of the bed below in reach of the two ends has one lean, each
    end takes its nearest node, and a short capillary can have one node nearest to
    both its ends. Joined to that node twice it would begin and end there, and no
    blood runs through such a vessel: it is none, and the record counts it with the
    capillaries that lack an end.

    Held on the shortest capillary of the made-up tissue beside the disc. Over a bed
    below of one node half way between its two ends, the rule of the two ends gives
    both ends that node, the capillary is none, no capillary of the bed has its two
    joins on one node, and the bed is the rule stated a second time. Over two nodes
    of the same lean, each in reach of one end alone, the same capillary stands. In
    the bed below of the other tests the lean varies from node to node, and none of
    their capillaries shows the case."""
    request, bed = beside_the_disc
    found = capillaries_of(bed)
    apart = [
        math.hypot(
            capillary["x"][0] - capillary["x"][-1], capillary["y"][0] - capillary["y"][-1]
        )
        for capillary in found
    ]
    shortest = found[int(np.argmin(apart))]
    name = int(shortest["names"][0])
    assert JOIN < min(apart) < 2 * JOIN and len(shortest["nodes"]) >= FEWEST_POINTS
    ends = np.array(
        [[shortest["x"][0], shortest["y"][0]], [shortest["x"][-1], shortest["y"][-1]]]
    )
    numbers = [10**6, 10**6 + 1]
    assert not set(numbers) & (set(request.feeding["node"]) | set(request.draining["node"]))

    def bed_of_one_lean(shares: list[float]) -> pd.DataFrame:
        """Nodes of the lean 0 at shares of the way from end 0 to end 1."""
        places = np.array([ends[0] + share * (ends[1] - ends[0]) for share in shares])
        return pd.DataFrame(
            {
                "node": numbers[: len(shares)],
                "x": places[:, 0],
                "y": places[:, 1],
                "depth": 0.08,
                "lean": 0.0,
            }
        )

    # one node half way: the rule of the two ends gives it to both ends
    one_node = bed_of_one_lean([0.5])
    below = {column: one_node[column].to_numpy() for column in ("node", "x", "y", "lean")}
    became, row = nerve_fibre._ends(RULES, below, NOBODY, NOBODY, ends[None])
    assert became.tolist() == [[JOINED, JOINED]] and row.tolist() == [[0, 0]]

    over_one_node = request_for(BESIDE_THE_DISC, nodes=one_node)
    lone = radial_capillaries(over_one_node)
    made = capillaries_of(lone)
    assert len(made) >= 10 and name not in {int(capillary["names"][0]) for capillary in made}
    for capillary in made:
        first, second = capillary["joins"]["node"].tolist()
        assert first != second
    counted = held_to_the_statement(over_one_node, lone)
    record = lone.record
    assert record["without_an_end"] == counted["without_an_end"] > 100
    assert (
        record["standing"]
        == record["too_short"] + record["without_an_end"] + record["capillaries"]
    )

    # two nodes of that lean, each in reach of one end alone: the capillary stands
    two_nodes = bed_of_one_lean([0.25, 0.75])
    assert 0.25 * min(apart) < JOIN < 0.75 * min(apart)
    over_two_nodes = request_for(BESIDE_THE_DISC, nodes=two_nodes)
    stands = [
        capillary
        for capillary in capillaries_of(radial_capillaries(over_two_nodes))
        if int(capillary["names"][0]) == name
    ]
    assert len(stands) == 1 and stands[0]["joins"]["node"].tolist() == numbers
    assert stands[0]["x"].tobytes() == shortest["x"].tobytes()


def test_a_capillary_has_eight_points_two_ends_and_one_lumen(
    beside_the_disc: tuple[NerveFibreRequest, NerveFibreBed],
) -> None:
    """Every capillary has at least 8 nodes, steps of 12 um with a swing of at most a
    few um to the side, one lumen within the limits of its spread, a length within
    that of the rule, and both its ends joined or tied. A piece names the node before
    and the node after it on its capillary."""
    request, bed = beside_the_disc
    found = capillaries_of(bed)
    assert len(found) == bed.record["capillaries"]
    assert sum(len(capillary["nodes"]) for capillary in found) == len(bed.x)
    for capillary in found:
        nodes, pieces = capillary["nodes"], capillary["pieces"]
        assert FEWEST_POINTS <= len(nodes) <= 1 + 2 * int(0.5 * LENGTHS[1] / STEP)
        steps = np.hypot(np.diff(capillary["x"]), np.diff(capillary["y"]))
        assert steps.min() > STEP - 1e-12 and steps.max() < math.hypot(STEP, 4 * SWING)
        assert len(set(capillary["radius"].tolist())) == 1
        factor = capillary["radius"][0] / (0.5 * LUMEN)
        assert LUMEN_HELD[0] <= factor <= LUMEN_HELD[1]
        assert np.array_equal(bed.before[pieces], np.r_[-1, nodes[:-2]])
        assert np.array_equal(bed.after[pieces], np.r_[nodes[2:], -1])
        assert capillary["joins"]["own"].tolist() == [nodes[0], nodes[-1]]
        # end 0 lies away from the disc
        assert from_disc(capillary["x"][0], capillary["y"][0]) > from_disc(
            capillary["x"][-1], capillary["y"][-1]
        )
    factors = np.array([capillary["radius"][0] for capillary in found]) / (0.5 * LUMEN)
    assert 0.07 < np.log(factors).std() < 0.13 and abs(np.log(factors).mean()) < 0.04
    lengths = np.array([STEP * (len(capillary["nodes"]) - 1) for capillary in found])
    assert lengths.max() > 0.6 and np.median(lengths) > 0.3


def test_a_capillary_of_fewer_than_eight_points_is_none() -> None:
    """A capillary whose two sides have three steps each has seven points with its
    candidate, and is none. With four steps a side it has nine, and eight where a side
    lost its last step: both stand."""
    seven = request_for(BESIDE_THE_DISC, params={"rpc_length_range": (0.085, 0.095)})
    short = radial_capillaries(seven)
    assert short.record["capillaries"] == 0 and len(short.x) == 0
    assert short.record["too_short"] == short.record["standing"] > 100
    nine = request_for(BESIDE_THE_DISC, params={"rpc_length_range": (0.097, 0.107)})
    longer = radial_capillaries(nine)
    points = [len(capillary["nodes"]) for capillary in capillaries_of(longer)]
    assert set(points) == {8, 9} and points.count(8) >= 3 and points.count(9) > 100
    assert longer.record["standing"] == short.record["standing"]


def test_a_node_lies_on_its_level_of_the_layer_and_not_too_shallow(
    beside_the_disc: tuple[NerveFibreRequest, NerveFibreBed],
    at_the_fovea: tuple[NerveFibreRequest, NerveFibreBed],
) -> None:
    """A capillary keeps one level of the layer, between a quarter and nine tenths of
    its thickness, and no node lies nearer than 10 um to the inner limiting
    membrane."""
    levels = []
    for request, bed in (beside_the_disc, at_the_fovea):
        layer = 1e-3 * layer_um(request.layers, bed.x, bed.y)
        assert bed.depth.min() >= SHALLOWEST
        for capillary in capillaries_of(bed):
            share = capillary["depth"] / layer[capillary["nodes"]]
            deep_enough = capillary["depth"] > SHALLOWEST
            if deep_enough.any():
                assert np.ptp(share[deep_enough]) < 1e-12
                assert LEVELS[0] <= share[deep_enough][0] <= LEVELS[1]
                levels.append(share[deep_enough][0])
            assert (share[~deep_enough] >= LEVELS[0]).all()
    assert min(levels) < 0.35 and max(levels) > 0.8
    # where the layer is thin the least depth acts
    assert (at_the_fovea[1].depth == SHALLOWEST).any()
    assert (beside_the_disc[1].depth > SHALLOWEST).all()


def test_no_capillary_where_the_layer_is_thin_or_on_the_inner_nerve_head(
    beside_the_disc: tuple[NerveFibreRequest, NerveFibreBed],
    at_the_fovea: tuple[NerveFibreRequest, NerveFibreBed],
) -> None:
    """No node of a capillary lies where the layer has 17.9 um or less, and none
    within 0.5 disc radii of the centre of the disc; no capillary starts within 0.55.
    Both rules end capillaries in these boxes."""
    for request, bed in (beside_the_disc, at_the_fovea):
        assert layer_um(request.layers, bed.x, bed.y).min() > FROM_UM
        assert from_disc(bed.x, bed.y).min() > DISC_END
    request, bed = beside_the_disc
    names, places, _ = nerve_fibre._candidates(EYE, request.box)
    in_the_cup = from_disc(places[:, 0], places[:, 1]) <= CUP
    assert in_the_cup.sum() > 50
    started = {tuple(name) for name in names[~in_the_cup].tolist()}
    first_pieces = bed.name[np.flatnonzero(bed.before < 0)]
    by_first_piece = {
        int(tissue.hash_u64(EYE, CAPILLARY, i, j, k, 10)): (i, j, k) for i, j, k in started
    }
    assert all(int(name) in by_first_piece for name in first_pieces)
    # capillaries come to an end at the inner nerve head and where the layer thins
    ends_at_the_head = [
        capillary
        for capillary in capillaries_of(bed)
        if from_disc(capillary["x"][-1], capillary["y"][-1])
        < DISC_END + 1.5 * STEP / DISC_RADIUS
    ]
    assert len(ends_at_the_head) >= 3
    request, bed = at_the_fovea
    thin_ends = [
        capillary
        for capillary in capillaries_of(bed)
        if layer_um(request.layers, capillary["x"][0], capillary["y"][0]) < FROM_UM + 0.5
    ]
    assert len(thin_ends) >= 2


def test_a_capillary_ends_before_the_wall_of_a_wide_drawn_vessel(
    beside_the_disc: tuple[NerveFibreRequest, NerveFibreBed],
) -> None:
    """No step of a capillary ends within the radius and 4 um of the nearest node of a
    drawn vessel of 30 um or more; only the candidate from which a capillary is
    traced is where it is. Without the two wide vessels capillaries run on where they
    stood. A vessel of less than 30 um ends none: the bed is the same with the wide
    vessels narrowed to 29 um as without them."""
    request, bed = beside_the_disc
    drawn = request.drawn
    wide = 2e3 * drawn.radius >= WIDE_UM
    assert wide.sum() > 300 and (~wide).sum() > 20
    distance = np.hypot(bed.x[:, None] - drawn.x[wide], bed.y[:, None] - drawn.y[wide])
    nearest = np.argmin(distance, axis=1)
    clear = distance[np.arange(len(bed.x)), nearest] - drawn.radius[wide][nearest]
    _, candidates, _ = nerve_fibre._candidates(EYE, request.box)
    traced_from = np.isin(bed.x, candidates[:, 0]) & np.isin(bed.y, candidates[:, 1])
    assert traced_from.sum() == bed.record["capillaries"]
    assert BEFORE_A_WALL <= clear[~traced_from].min() < BEFORE_A_WALL + STEP
    # a candidate can lie in a lumen, and its capillary then begins there
    assert clear[traced_from].min() < 0.0
    # the thin twigs are passed: a node lies nearer to one than a wide vessel lets it
    to_a_twig = np.hypot(bed.x[:, None] - drawn.x[~wide], bed.y[:, None] - drawn.y[~wide])
    assert (to_a_twig - drawn.radius[~wide]).min() < BEFORE_A_WALL

    free = radial_capillaries(request_for(BESIDE_THE_DISC, drawn=vessels(wide=False)[0]))
    assert len(free.x) > len(bed.x) + 100
    narrowed = copy.deepcopy(drawn)
    narrowed.radius = np.where(wide, 0.0145, drawn.radius)
    as_free = radial_capillaries(request_for(BESIDE_THE_DISC, drawn=narrowed))
    assert as_bytes(as_free) == as_bytes(free)
    at_the_limit = copy.deepcopy(drawn)
    at_the_limit.radius = np.where(wide, 0.015, drawn.radius)
    limited = radial_capillaries(request_for(BESIDE_THE_DISC, drawn=at_the_limit))
    assert len(bed.x) < len(limited.x) < len(free.x)


def test_the_names_are_those_of_the_candidates_and_no_two_are_equal(
    beside_the_disc: tuple[NerveFibreRequest, NerveFibreBed],
    at_the_fovea: tuple[NerveFibreRequest, NerveFibreBed],
) -> None:
    """The piece m of the capillary of the candidate (i, j, k), counted from its end
    away from the disc, has the name hash(E, nfl_capillary, i, j, k, 10 + m), and the
    join at its end e the name hash(..., 4 + e). No two names of a bed are equal."""
    for request, bed in (beside_the_disc, at_the_fovea):
        names, _, _ = nerve_fibre._candidates(EYE, request.box)
        first = tissue.hash_u64(EYE, CAPILLARY, names[:, 0], names[:, 1], names[:, 2], 10)
        of_first = {int(name): row for row, name in enumerate(first)}
        for capillary in capillaries_of(bed):
            i, j, k = names[of_first[int(capillary["names"][0])]]
            pieces = np.arange(len(capillary["pieces"]))
            assert np.array_equal(
                capillary["names"], tissue.hash_u64(EYE, CAPILLARY, i, j, k, 10 + pieces)
            )
            assert capillary["joins"]["name"].tolist() == [
                int(tissue.hash_u64(EYE, CAPILLARY, i, j, k, 4 + end)) for end in (0, 1)
            ]
        every = np.r_[bed.name, bed.joins["name"].to_numpy()]
        assert every.dtype == np.uint64 and len(np.unique(every)) == len(every)


def test_the_lumen_of_a_capillary_is_a_normal_number_held_within_limits() -> None:
    """The factor on the lumen of a capillary is the exponential of a tenth of a
    normal number: the normal quantile of its draw, the draw held a ten-thousandth
    away from 0 and from 1, so that the factor lies between 0.69 and 1.45."""
    share = np.array([0.0, 1e-5, 1e-4, 0.3, 0.5, 1.0 - 1e-4, 1.0 - 1e-5, 1.0 - 2.0**-53])
    held = np.array([1e-4, 1e-4, 1e-4, 0.3, 0.5, 1.0 - 1e-4, 1.0 - 1e-4, 1.0 - 1e-4])
    normal = nerve_fibre._normal(share)
    assert np.array_equal(normal, ndtri(held))
    assert normal[4] == 0.0 and math.isclose(normal[0], -3.719016485455709, rel_tol=1e-12)
    factor = np.clip(np.exp(LUMEN_SD * normal), *LUMEN_HELD)
    assert math.isclose(factor[0], 0.6894, abs_tol=1e-4) and factor[-1] == LUMEN_HELD[1]


def test_what_the_bed_counts_adds_up(
    beside_the_disc: tuple[NerveFibreRequest, NerveFibreBed],
) -> None:
    """The record of the rule: of the candidates of the box some are asked for, of
    those some stay, and every one that stays is a capillary, too short or none for its
    ends, which is one that lacks an end or one whose two ends are joined to one node
    (``without_an_end`` counts both); a capillary has a node more than pieces and two
    ends."""
    record = beside_the_disc[1].record
    assert list(record) == [
        "rule",
        "candidates",
        "asked_for",
        "standing",
        "too_short",
        "without_an_end",
        "capillaries",
        "nodes",
        "pieces",
        "joined_ends",
        "fed_ends",
        "drained_ends",
    ]
    assert record["rule"] == "radial capillaries"
    assert all(type(count) is int for name, count in record.items() if name != "rule")
    assert record["candidates"] > record["asked_for"] > record["standing"]
    made = record["capillaries"]
    assert record["standing"] == record["too_short"] + record["without_an_end"] + made
    assert record["nodes"] == record["pieces"] + made
    assert record["joined_ends"] + record["fed_ends"] + record["drained_ends"] == 2 * made


def test_the_bed_of_the_seed(
    beside_the_disc: tuple[NerveFibreRequest, NerveFibreBed],
) -> None:
    """One bed is held as it is: what it counts and its names exactly, its places and
    lumens in sum."""
    _, bed = beside_the_disc
    pinned = THE_BED_OF_THE_SEED
    assert bed.record == pinned["record"]
    assert int(np.bitwise_xor.reduce(bed.name)) == pinned["names"]
    assert int(np.bitwise_xor.reduce(bed.joins["name"].to_numpy())) == pinned["join_names"]
    for name in ("x", "y", "depth", "radius"):
        assert math.isclose(
            getattr(bed, name).sum(), pinned[name], rel_tol=0, abs_tol=1e-9
        ), name
    assert math.isclose(bed.joins["radius"].sum(), pinned["join_radius"], abs_tol=1e-12)


def test_a_bed_is_the_same_in_every_box_that_holds_it() -> None:
    """A capillary that lies well inside a box is the capillary that a larger box has
    there, to the last bit: its nodes, its lumen, its names and its joins, and the
    capillaries stand in the same order. What stands near the border of a box need
    not be: there a neighbour or an end may lie beyond the box."""
    inside = 0.25
    assert inside > ALONG and inside > JOIN
    held = {}
    for box in (BESIDE_THE_DISC, WIDER):
        bed = radial_capillaries(request_for(box))
        well_inside = [
            capillary
            for capillary in capillaries_of(bed)
            if depth_inside(BESIDE_THE_DISC, capillary["x"], capillary["y"]).min() > inside
        ]
        held[box] = (bed, well_inside)
    small, wide = held[BESIDE_THE_DISC][1], held[WIDER][1]
    assert len(small) == len(wide) >= 20
    for here, there in zip(small, wide):
        for name in ("x", "y", "depth", "radius", "names"):
            assert here[name].tobytes() == there[name].tobytes(), name
        mine, theirs = here["joins"], there["joins"]
        for name in ("node", "piece", "first", "role", "pathway", "name"):
            assert mine[name].tolist() == theirs[name].tolist(), name
        assert mine["radius"].to_numpy().tobytes() == theirs["radius"].to_numpy().tobytes()
        assert (mine["own"] - here["nodes"][0]).tolist() == (
            theirs["own"] - there["nodes"][0]
        ).tolist()
    # the larger box has more, and the boxes differ at the border
    assert len(held[WIDER][0].x) > len(held[BESIDE_THE_DISC][0].x)
    names_small = set(held[BESIDE_THE_DISC][0].name.tolist())
    names_wide = set(held[WIDER][0].name.tolist())
    assert names_small - names_wide and names_wide - names_small


def test_the_order_in_which_a_request_lists_what_stands_does_not_matter(
    beside_the_disc: tuple[NerveFibreRequest, NerveFibreBed],
) -> None:
    """Two fields list the nodes of the bed below, the drawn nodes and the nodes that
    feed and drain in other orders. The bed is the same bytes whatever the order of
    the rows of a request."""
    request, bed = beside_the_disc
    shuffle = np.random.default_rng(4)

    def in_another_order(table: pd.DataFrame) -> pd.DataFrame:
        return table.iloc[shuffle.permutation(len(table))].reset_index(drop=True)

    order = shuffle.permutation(len(request.drawn.x))
    drawn = SimpleNamespace(
        **{name: getattr(request.drawn, name)[order] for name in vars(request.drawn)}
    )
    other = request_for(
        BESIDE_THE_DISC,
        drawn=drawn,
        nodes=in_another_order(request.nodes),
        feeding=in_another_order(request.feeding),
        draining=in_another_order(request.draining),
    )
    assert not other.nodes["node"].equals(request.nodes["node"])
    assert as_bytes(radial_capillaries(other)) == as_bytes(bed)


def test_the_same_bed_however_numpy_reports_and_from_call_to_call(
    beside_the_disc: tuple[NerveFibreRequest, NerveFibreBed],
    at_the_fovea: tuple[NerveFibreRequest, NerveFibreBed],
) -> None:
    """A simulation has numpy raise where a computation would otherwise go on. The
    bed is the same bytes under a numpy that raises and under one that reports
    nothing, and from a second call."""
    for request, bed in (beside_the_disc, at_the_fovea):
        with np.errstate(all="raise"):
            loud = radial_capillaries(request)
        with np.errstate(all="ignore"):
            quiet = radial_capillaries(request)
        assert as_bytes(loud) == as_bytes(quiet) == as_bytes(bed)


def test_the_rule_changes_nothing_that_it_is_given_and_draws_from_no_generator() -> None:
    """A generator reads its request and changes none of it; the state of numpy's
    generator and of Python's is the same before and after."""
    request = request_for(BESIDE_THE_DISC)
    drawn = copy.deepcopy(request.drawn)
    tables = {
        name: getattr(request, name).copy(deep=True)
        for name in ("nodes", "pieces", "feeding", "draining")
    }
    params, traits = copy.deepcopy(request.params), dict(request.layers.traits)
    np.random.seed(77)
    random.seed(77)
    of_numpy, of_python = np.random.get_state(), random.getstate()
    radial_capillaries(request)
    assert np.array_equal(np.random.get_state()[1], of_numpy[1])
    assert np.random.get_state()[2] == of_numpy[2] and random.getstate() == of_python
    for name, table in tables.items():
        pd.testing.assert_frame_equal(getattr(request, name), table)
    for name in ("x", "y", "depth", "radius", "vtype", "row"):
        assert np.array_equal(getattr(request.drawn, name), getattr(drawn, name))
    assert request.params == params and request.layers.traits == traits


def test_where_no_capillary_is_asked_for_the_bed_is_a_bed_of_nothing() -> None:
    """A box without tissue, tissue whose layer is too thin, and a rule that asks for
    no share of the capillaries give a bed without a node, with the reach of the rule
    and a record of what was found."""
    for box in ((1.0, 1.0, 0.2, 0.2), (3.0, 3.0, 0.0, 1.0)):
        bed = radial_capillaries(request_for(box))
        assert len(bed.x) == len(bed.a) == len(bed.joins) == 0
        assert bed.record["candidates"] == 0 and bed.reach == REACH
    centre = radial_capillaries(request_for((-0.25, 0.2, -0.2, 0.25)))
    assert len(centre.x) == 0 and centre.record["candidates"] > 50
    assert centre.record["asked_for"] == centre.record["standing"] == 0
    off = radial_capillaries(request_for(BESIDE_THE_DISC, params={"rpc_more": 0.0}))
    assert (
        len(off.x) == 0 and off.record["candidates"] > 2000 and off.record["asked_for"] == 0
    )
    # capillaries that find no end: tissue without the bed below and without twigs
    alone = request_for(
        BESIDE_THE_DISC,
        nodes=bed_below(BESIDE_THE_DISC).iloc[:0],
        feeding=vessels()[1].iloc[:0],
    )
    bed = radial_capillaries(alone)
    assert len(bed.x) == 0 and bed.record["without_an_end"] > 100


def test_the_parameters_of_the_rule_act(
    beside_the_disc: tuple[NerveFibreRequest, NerveFibreBed],
) -> None:
    """Each parameter of the rule moves what it stands for: the share asked for and
    the gap across the fibres the number of capillaries, the range of lengths their
    length, the levels their depth, the lumens of the ties and the spread of a lumen
    their radii, the two reaches what an end finds."""
    _, usual = beside_the_disc

    def bed_with(**params: Any) -> NerveFibreBed:
        return radial_capillaries(request_for(BESIDE_THE_DISC, params=params))

    assert bed_with(rpc_more=0.4).record["standing"] < 0.75 * usual.record["standing"]
    assert (
        bed_with(rpc_spacing_um=(46.0, 0.065, 45.0)).record["standing"]
        < usual.record["standing"]
    )
    assert bed_with(rpc_full_um=300.0).record["asked_for"] < usual.record["asked_for"]
    assert bed_with(rpc_length=0.2).record["standing"] > 1.5 * usual.record["standing"]
    short = bed_with(rpc_length_range=(0.25, 0.30))
    longest = max(len(capillary["nodes"]) for capillary in capillaries_of(short))
    assert longest == 1 + 2 * int(0.15 / STEP) and short.reach == 0.15 + JOIN + ALONG
    shallow = bed_with(rpc_depth=(0.25, 0.30))
    assert shallow.depth.max() < 0.31 * 0.4 and shallow.depth.sum() < 0.5 * usual.depth.sum()
    even = bed_with(vessel_lumen_sd=0.0)
    assert np.allclose(even.radius, 0.5 * LUMEN, rtol=1e-15)
    held = bed_with(lumen_clip=(0.99, 1.01))
    assert held.radius.min() >= 0.5 * LUMEN * 0.99 and held.radius.max() <= 0.5 * LUMEN * 1.01
    wide = bed_with(a1=2.0, v1=3.0).joins
    assert set(wide.loc[wide["role"] == ARTERIOLE, "radius"]) == {0.5 * LUMEN * 2.0}
    assert set(wide.loc[wide["role"] == VENULE, "radius"]) == {0.5 * LUMEN * 3.0}
    near = bed_with(rpc_join=0.005)
    assert near.record["joined_ends"] < 0.5 * usual.record["joined_ends"]
    assert near.reach == 0.35 + 0.005 + ALONG
    untied = bed_with(rpc_reach=0.0)
    assert untied.record["fed_ends"] == untied.record["drained_ends"] == 0
    assert untied.record["joined_ends"] == 2 * untied.record["capillaries"] > 0


MEANINGLESS: dict[str, tuple[Any, str]] = {
    "rpc_spacing_um": ((46.0, 0.065, 0.0), "least gap"),
    "rpc_full_um": (17.9, "above rpc_from of the layer model"),
    "rpc_more": (-0.1, "no share below 0"),
    "rpc_length": (0.0, "a length above 0"),
    "rpc_length_range": ((0.7, 0.25), "the shorter first"),
    "rpc_depth": ((0.25, 1.2), "from 0 to 1"),
    "rpc_join": (-0.01, "no distance below 0"),
    "rpc_reach": (-0.3, "no distance below 0"),
    "a1": (0.0, "a lumen above 0"),
    "v1": (-1.0, "a lumen above 0"),
    "vessel_lumen_sd": (-0.1, "no spread below 0"),
    "lumen_clip": ((1.45, 0.62), "the lesser first"),
}


@pytest.mark.parametrize("name", sorted(MEANINGLESS))
def test_a_parameter_with_which_the_rule_says_nothing_is_refused(name: str) -> None:
    """A number that the dictionary of the beds takes and with which this rule has no
    meaning is refused by the rule, by the name of the parameter."""
    value, said = MEANINGLESS[name]
    request = request_for(AT_THE_FOVEA, params={name: value})
    with pytest.raises(ValueError) as refusal:
        radial_capillaries(request)
    assert f"Parameter {name!r}" in str(refusal.value) and said in str(refusal.value)


def test_a_layer_model_of_another_retina_has_another_bed() -> None:
    """The rule reads the layer through the public methods of the model: where a
    subclass has no nerve fibre layer, the bed has no capillary. In a thinner layer
    the capillaries lie nearer to the surface, and an eye with a denser bed has more
    of them."""
    centre, radius = (3.4, 0.2), 0.35

    class WithoutALayerSomewhere(Layers):
        def thickness(self, x: Any, y: Any) -> dict[str, np.ndarray]:
            layers = super().thickness(x, y)
            gone = np.hypot(np.asarray(x) - centre[0], np.asarray(y) - centre[1]) < radius
            return layers | {"nfl": np.where(gone, 0.0, layers["nfl"])}

    usual = radial_capillaries(request_for(BESIDE_THE_DISC))
    in_the_hole = np.hypot(usual.x - centre[0], usual.y - centre[1]) < radius
    assert in_the_hole.sum() > 100
    bare = radial_capillaries(
        request_for(BESIDE_THE_DISC, layers=WithoutALayerSomewhere.of_seed(SEED))
    )
    assert len(bare.x) > 500
    assert (np.hypot(bare.x - centre[0], bare.y - centre[1]) >= radius).all()
    # a thinner layer of fibres, as a parameter of the model says it
    thin = Layers.of_seed(SEED, params={"nfl_base": 10.0, "nfl_hump": (20.0, 20.0)})
    sparse = radial_capillaries(request_for(BESIDE_THE_DISC, layers=thin))
    assert sparse.depth.mean() < 0.6 * usual.depth.mean()
    # and the density traits of the eye
    dense = Layers.of_seed(SEED)
    dense.traits = dict(dense.traits, density_bed_0=1.3)
    more = radial_capillaries(request_for(BESIDE_THE_DISC, layers=dense))
    assert more.record["standing"] > 1.15 * usual.record["standing"]


def test_the_lumen_of_the_request_is_the_lumen_of_the_bed(
    beside_the_disc: tuple[NerveFibreRequest, NerveFibreBed],
) -> None:
    """Twice the lumen is twice every radius, and nothing else moves."""
    _, bed = beside_the_disc
    doubled = radial_capillaries(request_for(BESIDE_THE_DISC, lumen=2.0 * LUMEN))
    assert np.array_equal(doubled.radius, 2.0 * bed.radius)
    assert np.array_equal(doubled.joins["radius"], 2.0 * bed.joins["radius"])
    assert (
        doubled.x.tobytes() == bed.x.tobytes()
        and doubled.depth.tobytes() == bed.depth.tobytes()
    )
    assert doubled.joins["node"].tolist() == bed.joins["node"].tolist()


def test_another_eye_has_another_bed() -> None:
    """The bed is that of the eye of the key: the next seed has other candidates,
    other layers and another bed on the same made-up tissue."""
    other = Layers.of_seed(SEED + 1)
    bed = radial_capillaries(
        request_for(
            (2.2, 3.4, -0.3, 0.9),
            key=tissue.seed_key(SEED + 1),
            layers=other,
            plan=plan_of(SEED + 1),
            lumen=1e-3 * other.traits["lumen"],
        )
    )
    same_place = radial_capillaries(request_for((2.2, 3.4, -0.3, 0.9)))
    assert len(bed.x) > 300 and len(same_place.x) > 300
    assert not set(bed.name.tolist()) & set(same_place.name.tolist())
