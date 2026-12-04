"""Measurements on a three-dimensional network, each on a network whose answer is known.

The networks of these tests are drawn by hand: a honeycomb, whose length per area and
whose loops follow from the length of its edges; sheets of it at the depths of the beds;
rings and circles about the fovea; straight vessels with capillaries at known distances;
rungs whose speeds Poiseuille's law gives; and small graphs in which the blood can be
followed with a pencil. ``Sketch`` writes them out by the rules of the exchange format,
and the format accepts them. What a measurement should give is computed here from the
geometry that was drawn, never by the function that is tested. The last test measures
three networks that generators of capillary beds made, where they are cached.

Every test runs with numpy raising where it would otherwise warn, as it does in a
simulation.
"""

import dataclasses
import json
import math
from pathlib import Path
from typing import Any, Iterator, Sequence

import numpy as np
import pandas as pd
import pytest

from vivarium_eye_vessels.retina import ARTERY, VEIN, hemo, interchange, layers, plexus
from vivarium_eye_vessels.retina.interchange import (
    CONNECTING,
    DEEP,
    INTERMEDIATE,
    NFL_BED,
    SUPERFICIAL,
)
from vivarium_eye_vessels.vnv import capillary_anatomy as ca

# The roles of the format: the two of the drawn vessels, the arterioles and venules of a
# bed and between beds with the collecting venule of the deep bed, and the capillaries.
KEPT, STEM, ARTERIOLE, VENULE, ARTERIOLE_BETWEEN, VENULE_BETWEEN, COLLECTING = range(7)
CAPILLARY, RING, INNERMOST, RADIAL, BETWEEN = range(7, 12)

# A retina whose layers are flat: the surfaces of the layer file, mm below the membrane.
FLAT_LAYERS = {
    "z_ilm": 0.0,
    "z_nfl_gcl": 0.030,
    "z_gcl_ipl": 0.075,
    "z_ipl_inl": 0.112,
    "z_inl_opl": 0.150,
    "z_opl_onl": 0.175,
    "z_hfl_onl": 0.200,
    "z_elm": 0.270,
    "z_ez": 0.295,
    "z_rpe": 0.320,
    "z_bm": 0.340,
}
# The depth at which each bed is drawn, mm: the three deeper ones where they were measured.
BED_DEPTH = {NFL_BED: 0.0153, SUPERFICIAL: 0.0673, INTERMEDIATE: 0.1153, DEEP: 0.1573}
EVERY_TARGET = (
    [f"A{k}" for k in range(1, 8)]
    + [f"B{k}" for k in range(1, 4)]
    + [f"C{k}" for k in range(1, 8)]
    + [f"D{k}" for k in range(1, 7)]
    + [f"E{k}" for k in range(1, 7)]
    + [f"F{k}" for k in range(1, 10)]
    + [f"G{k}" for k in range(1, 5)]
    + [f"H{k}" for k in (1, 2, 3, 5)]
    + [f"I{k}" for k in range(1, 5)]
    + ["K1"]
)

# The 51 targets once more: the value, the tolerance for the mean of eight eyes, the
# source that is named, and what the value is. Who changes a target changes it here too.
ROSE_O = "ROSE-O: Ma 2021, Hao 2022, doi:10.5281/zenodo.12775880"
CROSSINGS_MARKED = "17.2 with a standard deviation of 8.4, marked on 39 images"
THE_TARGETS = {
    "A1": (
        "21.0, 26.9, 23.6 and 21.7 mm per mm^2",
        "within 12 % each",
        "Chan 2012",
        "measured",
    ),
    "A2": (
        "21.0, 26.9, 23.6 and 21.7 mm per mm^2",
        "within 12 % each",
        "Chan 2012",
        "measured",
    ),
    "A3": ("4,940, 3,954, 5,424 and 6,867 um^2", "within 25 % each", "Chan 2012", "measured"),
    "A4": ("1", "at least 0.85 for beds 1 to 3 and at least 0.60 for bed 0", "", "required"),
    "A5": ("6.5 and 0.9 um", "within 0.4 and within 0.3 um", "", "unsourced"),
    "A6": (
        "three vessels meet at a junction; between 40 um (every projected loop closed) and 230 um (vessels chosen for tracking)",
        "at most 0.10; the length is reported",
        "",
        "unsourced",
    ),
    "A7": (
        "1.31 with a standard deviation of 0.40, on vessels chosen for tracking",
        "at least 1.10",
        "",
        "unsourced",
    ),
    "B1": ("30.3 to 34.0 mm per mm^2", "28 to 37 mm per mm^2", "Tam 2010", "measured"),
    "B2": ("0.78", "within 0.08", "Rosen 2019", "measured"),
    "B3": (
        "35 and 46 mm per mm^2, in one focal plane",
        "within 20 %",
        "Pinhas 2014",
        "measured",
    ),
    "C1": ("67, 115 and 157 um", "within 12 um", "Lavia 2020", "measured"),
    "C2": ("48 and 42 um", "within 8 um", "", "unsourced"),
    "C3": ("about 6.0 and 8.2 mm", "within 0.8 mm", "", "unsourced"),
    "C4": ("30 to 42 um", "inside that range", "Yu 2015", "measured"),
    "C5": ("0", "at most 1 %", "", "required"),
    "C6": ("present", "more than 5 mm per mm^2", "", "required"),
    "C7": (
        "1; present (the deep bed has 0.83 of its plateau at 8 mm)",
        "at least 0.99; present",
        "Lavia 2020",
        "measured",
    ),
    "D1": (
        "0.278 mm^2 with a standard deviation of 0.101",
        "mean within 0.025 mm^2; standard deviation 0.08 to 0.12",
        "Linderman 2018",
        "measured",
    ),
    "D2": (
        "1.13 to 1.19; 1.19 with a standard deviation of 0.12; 47.6 degrees",
        "1.10 to 1.22; 1.12 to 1.24; 40 to 56 degrees",
        "",
        "unsourced",
    ),
    "D3": ("0", "at most 3 um", "", "required"),
    "D4": (
        "68 and 66 um, with a standard deviation of 9",
        "mean 62 to 72 um",
        "Chui 2014",
        "measured",
    ),
    "D5": (
        "515, 522 and 740 um, in 10 eyes",
        "within 120 um; weighs lightly",
        "Bonnin 2024",
        "measured",
    ),
    "D6": ("yes", "every eye; the pieces off the chain are reported", "", "required"),
    "E1": ("0", "0", "", "required"),
    "E2": ("79 : 21 : 0", "within 7 points", "An 2020", "measured"),
    "E3": (
        "0 where there is an intermediate bed",
        "at most 1 %",
        "An 2020, Cabral 2022, Bonnin 2024",
        "measured",
    ),
    "E4": (
        "3.5 to 4.3 per mm^2; 18.8 um with a standard deviation of 4.0",
        "3 to 5 per mm^2; 15 to 21 um",
        "",
        "unsourced",
    ),
    "E5": ("35 to 39 %", "28 to 46 %", "", "unsourced"),
    "E6": ("9 to 11.6; 10 to 11", "7 to 13", "", "unsourced"),
    "F1": ("0", "0", "", "required"),
    "F2": ("1", "0.9 to 1.1", "", "required"),
    "F3": ("19.9 pL/s; 1.18 to 1.49 mm/s", "within 25 %; 1.0 to 1.6 mm/s", "", "unsourced"),
    "F4": (
        "0.50 with a standard deviation of 0.056",
        "at most 0.90 for beds 1 and 2 and at most 0.95 for bed 3",
        "Bedggood and Metha 2012",
        "measured",
    ),
    "F5": ("about 2 % of capillaries are without red cells", "at most 6 %", "", "unsourced"),
    "F6": ("0.7", "within 0.15", "Hwang 2023", "measured"),
    "F7": (
        "of the order of 5 to 15 mmHg; not measured in man",
        "reported, with the highest pressure of a node",
        "",
        "unsourced",
    ),
    "F8": ("0", "at most 1 %", "", "required"),
    "F9": (
        "about 1; not measured, but the ring is no dimmer than the bed in images",
        "at least 0.6",
        "",
        "unsourced",
    ),
    "G1": (CROSSINGS_MARKED, "10 to 28", ROSE_O, "measured"),
    "G2": (CROSSINGS_MARKED, "10 to 28", ROSE_O, "measured"),
    "G3": (
        "9 pairs; 7 on angiograms; neither is a count on a circle",
        "reported",
        "",
        "unsourced",
    ),
    "G4": ("0", "0", "", "required"),
    "H1": ("0; 0", "0; 0", "", "required"),
    "H2": ("0", "0", "", "required"),
    "H3": ("0; 0", "at most 0.5 %; 0", "", "required"),
    "H5": ("near 1", "at least 0.95", "", "required"),
    "I1": ("near 0", "at most 0.10", "", "required"),
    "I2": ("36 to 39 um a side; none", "25 to 45 um; at most 8 um", "Tang 2021", "measured"),
    "I3": ("0", "at most 5 um", "", "required"),
    "I4": ("0", "at most 5 um", "", "required"),
    "K1": ("1", "at least 0.95 for each rule", "", "required"),
}
# The words of the rows that were set anew for the beds as they are grown: what each
# quantity now says, in a part of its sentence.
THE_NEW_WORDS = {
    "D6": "a closed way of such pieces that winds once about the foveal centre",
    "E1": "a terminal is bare when no piece that is not drawn stands on its node",
    "E3": "inlets of the deep bed that do not come from the intermediate bed",
    "F1": "nodes of the solve, those of the vessels that are not drawn and of the stems",
    "G1": "crossings of an artery and a vein among the labelled vessels",
    "G3": "labelled arterioles and venules across the circle of 1.2 mm",
    "G4": "pairs of a drawn artery and a drawn vein whose lumens overlap",
    "H1": "crossings at one depth per mm^2; length inside such a lumen",
    "H3": "taken out of what is saved by the removal of dead branches",
    "I3": "beside arterial twigs under 15 um",
}

Point = tuple[float, float, float]


@pytest.fixture(autouse=True)
def numpy_raises_as_in_a_simulation() -> Iterator[None]:
    """Vivarium makes numpy raise, for the whole process, where it would otherwise warn
    or carry on. Every test here runs in that state."""
    with np.errstate(all="raise"):
        yield


class Sketch:
    """A network drawn by hand and written out by the rules of the exchange format."""

    def __init__(
        self, centre: tuple[float, float] = (0.0, 0.0), side: float = 1.0, margin: float = 0.1
    ) -> None:
        self.centre, self.side, self.margin = centre, side, margin
        self.places: list[Point] = []
        self.pressures: list[float] = []
        self.rows: list[int] = []
        self.pieces: list[list[Any]] = []
        self.described: dict[str, Any] = {}
        self._at: dict[tuple[int, int, int], int] = {}
        self._strands = 0
        self._rows_of_the_node_table = 0

    def node(self, x: float, y: float, depth: float, pressure: float | None = None) -> int:
        """The node at a place, made if it is not there; places are one to the nm."""
        key = (round(1e6 * x), round(1e6 * y), round(1e6 * depth))
        if key not in self._at:
            self._at[key] = len(self.places)
            self.places.append((float(x), float(y), float(depth)))
            self.pressures.append(math.nan)
            self.rows.append(-1)
        if pressure is not None:
            self.pressures[self._at[key]] = pressure
        return self._at[key]

    def _along(self, points: Sequence[Point], pieces: int) -> list[int]:
        nodes = [self.node(*points[0])]
        for start, end in zip(points[:-1], points[1:]):
            for k in range(1, pieces + 1):
                share = k / pieces
                nodes.append(self.node(*(s + share * (e - s) for s, e in zip(start, end))))
        return nodes

    def vessel(
        self,
        points: Sequence[Point],
        role: int | None = None,
        bed: int | None = None,
        radius: float = 0.0035,
        flow: float = math.nan,
        pathway: int = 0,
        pieces: int = 1,
    ) -> list[int]:
        """A made vessel between two junctions along the points, each stretch cut into
        ``pieces``: one strand. Its flow runs from the first point to the last. A vessel
        that is given no role is a capillary of its bed, a radial one in the bed of the
        nerve fibre layer; one that is given no bed lies in the superficial bed where
        its role has vessels there, and else in the first bed of its role."""
        if role is None:
            role = RADIAL if bed == NFL_BED else CAPILLARY
        kind = interchange.ROLE_KINDS[role][0]
        if bed is None:
            beds = interchange.ROLE_BEDS[role]
            bed = SUPERFICIAL if SUPERFICIAL in beds else beds[0]
        pathway = pathway if role in interchange.PATHWAY_ROLES else -1
        nodes = self._along(points, pieces)
        for a, b in zip(nodes[:-1], nodes[1:]):
            self.pieces.append(
                [a, b, radius, kind, bed, role, flow, self._strands, pathway, -1]
            )
        self._strands += 1
        return nodes

    def drawn(
        self,
        points: Sequence[Point],
        kind: int,
        radius: float,
        role: int = KEPT,
        flow: float | Sequence[float] = math.nan,
        pathway: int = 0,
        pieces: int = 1,
    ) -> list[int]:
        """A vessel of the node table from the side of its parent: every point is a row
        of the node table, the first unless a vessel was drawn through it before, and
        the stretch that ends at a row is the segment of that row, cut into ``pieces``.
        The flow runs from the first point to the last, the same in every stretch or
        one for each."""
        stretches = len(points) - 1
        flows = [flow] * stretches if isinstance(flow, float) else list(flow)
        known = len(self.places)
        first = self.node(*points[0])
        if first == known:
            self.rows[first] = self._new_row()
        nodes = [first]
        for start, end, of_stretch in zip(points[:-1], points[1:], flows):
            stretch = self._along([start, end], pieces)
            row = self._new_row()
            self.rows[stretch[-1]] = row
            for a, b in zip(stretch[:-1], stretch[1:]):
                self.pieces.append(
                    [
                        a,
                        b,
                        radius,
                        kind,
                        SUPERFICIAL,
                        role,
                        of_stretch,
                        -1,
                        pathway if role == STEM else -1,
                        row,
                    ]
                )
            nodes.extend(stretch[1:])
        return nodes

    def _new_row(self) -> int:
        self._rows_of_the_node_table += 1
        return self._rows_of_the_node_table - 1

    def meta(self) -> dict[str, Any]:
        directions = range(0, 360, 2)
        meta: dict[str, Any] = {
            "format_version": 1,
            "seed": 0,
            "field": {
                "centre": [float(self.centre[0]), float(self.centre[1])],
                "side": float(self.side),
                "margin": float(self.margin),
                "built_beyond": 0.0,
                "to_fine_edge": 1.0,
            },
            "anat": {"disc": [4.5, 0.4], "disc_radius": 0.9, "fovea": [0.0, 0.0]},
            "traits": {},
            "roles": list(interchange.ROLES),
            "avascular_zone": {
                "outline_mm": None,
                "ring_outline_deg_mm": [[direction, 0.3] for direction in directions],
                "smooth_outline_deg_mm": [[direction, 0.3] for direction in directions],
                "moved_by_vessels": None,
            },
            "pathways": [],
            "collecting_venules": [],
            "crossings": [],
            "removed": {},
            "flow": {},
            "parameters": {},
            "provenance": {},
        }
        for key, value in self.described.items():
            if isinstance(value, dict):
                meta[key] = {**meta[key], **value}
            else:
                meta[key] = value
        return meta

    def layers(self, surfaces: dict[str, float] | None = None) -> dict[str, np.ndarray]:
        """A layer grid over field and margin whose surfaces are flat."""
        half = self.side / 2 + self.margin
        count = math.ceil(2 * half / interchange.GRID_STEP - 1e-9) + 1
        steps = interchange.GRID_STEP * np.arange(count)
        grid = {"x": self.centre[0] - half + steps, "y": self.centre[1] - half + steps}
        for name, depth in (FLAT_LAYERS if surfaces is None else surfaces).items():
            grid[name] = np.full((count, count), depth, dtype=np.float32)
        return grid

    def tables(self) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Nodes by x, y and depth to the nm; a made piece from its lower node to its
        higher, a piece of the node table as it was drawn; segments by their nodes."""
        place = np.array(self.places)
        to_the_nm = np.round(1e6 * place)
        order = np.lexsort((to_the_nm[:, 2], to_the_nm[:, 1], to_the_nm[:, 0]))
        new = np.empty(len(order), dtype=int)
        new[order] = np.arange(len(order))
        nodes = pd.DataFrame(
            {
                "x": place[order, 0],
                "y": place[order, 1],
                "depth": place[order, 2],
                "pressure": np.array(self.pressures)[order],
                "tree_node": np.array(self.rows, dtype=np.int64)[order],
            }
        )
        nodes.index.name = "node"
        rows = []
        for a, b, radius, kind, bed, role, flow, strand, pathway, row in self.pieces:
            a, b = int(new[a]), int(new[b])
            if role > STEM and a > b:
                a, b, flow = b, a, -flow
            speed = abs(flow) / (math.pi * radius**2)
            rows.append((a, b, radius, kind, bed, role, flow, speed, strand, pathway, row))
        segments = pd.DataFrame(sorted(rows), columns=list(interchange.SEGMENT_COLUMNS))
        return nodes, segments.astype(interchange.SEGMENT_COLUMNS)

    def network(
        self, surfaces: dict[str, float] | None = None, valid: bool = True
    ) -> ca.Network:
        """The network of the sketch; one that is meant to be a network of the format
        is shown to the format first."""
        nodes, segments = self.tables()
        meta, grid = self.meta(), self.layers(surfaces)
        if valid:
            interchange.validate(nodes, segments, meta, grid)
        return ca.network(nodes, segments, meta, grid)

    def cut_out(self, centre: tuple[float, float], side: float, margin: float) -> "Sketch":
        """The part of the sketch whose pieces have their middle in a smaller square
        with its margin: what a smaller field of the same eye holds."""
        part = Sketch(centre, side, margin)
        part.described = dict(self.described)
        half = side / 2 + margin
        for a, b, *rest in self.pieces:
            middle = [(self.places[a][k] + self.places[b][k]) / 2 for k in (0, 1)]
            if abs(middle[0] - centre[0]) <= half and abs(middle[1] - centre[1]) <= half:
                ends = []
                for old in (a, b):
                    node = part.node(*self.places[old])
                    part.pressures[node] = self.pressures[old]
                    part.rows[node] = self.rows[old]
                    ends.append(node)
                part.pieces.append([*ends, *rest])
        return part


def honeycomb(
    sketch: Sketch,
    edge: float,
    reach: float,
    bed: int,
    radius: float = 0.0035,
    sag: float = 0.0,
    keep: Any = None,
    depth: float | None = None,
    about: tuple[float, float] | None = None,
) -> list[tuple[Point, Point]]:
    """Regular hexagons with the given edge about the centre of the sketch, or ``about``
    another place, as far as ``reach`` from it in x and y: every edge is one capillary of
    four pieces at the depth of its bed, or at ``depth``. With ``sag`` every edge runs
    through a point that far beside its middle, as a share of its length. ``keep`` says
    of a middle (x, y) whether its edge is drawn. The edges that were drawn are returned,
    each as its two ends."""
    depth = BED_DEPTH[bed] if depth is None else depth
    middle = sketch.centre if about is None else about
    corners: dict[tuple[int, int], tuple[float, float]] = {}
    edges: set[tuple[tuple[int, int], tuple[int, int]]] = set()
    wide, high = math.sqrt(3) * edge, 1.5 * edge
    rows, columns = int(reach / high) + 3, int(reach / wide) + 3
    for row in range(-rows, rows + 1):
        for column in range(-columns, columns + 1):
            cx, cy = column * wide + (row % 2) * wide / 2, row * high
            around = []
            for k in range(6):
                x = cx + edge * math.sin(k * math.pi / 3)
                y = cy + edge * math.cos(k * math.pi / 3)
                key = (round(1000 * x / edge), round(1000 * y / edge))
                corners.setdefault(key, (middle[0] + x, middle[1] + y))
                around.append(key)
            for k in range(6):
                first, second = sorted((around[k], around[(k + 1) % 6]))
                edges.add((first, second))
    drawn = []
    for first, second in sorted(edges):
        (xa, ya), (xb, yb) = corners[first], corners[second]
        ends = ((xa, middle[0]), (ya, middle[1]), (xb, middle[0]), (yb, middle[1]))
        inside = all(abs(value - centre) <= reach for value, centre in ends)
        if not inside or (keep is not None and not keep((xa + xb) / 2, (ya + yb) / 2)):
            continue
        points: list[Point] = [(xa, ya, depth), (xb, yb, depth)]
        if sag:
            beside = ((xa + xb) / 2 - sag * (yb - ya), (ya + yb) / 2 + sag * (xb - xa), depth)
            points.insert(1, beside)
        sketch.vessel(points, bed=bed, radius=radius, pieces=2 if sag else 4)
        drawn.append(((xa, ya, depth), (xb, yb, depth)))
    return drawn


def circle(
    sketch: Sketch,
    radius: float,
    bed: int = SUPERFICIAL,
    role: int | None = None,
    centre: tuple[float, float] = (0.0, 0.0),
    count: int = 720,
    axes: tuple[float, float] | None = None,
    turned: float = 0.0,
    flow: float = math.nan,
    leave_open: int = 0,
) -> list[tuple[float, float]]:
    """A closed line of ``count`` pieces at the depth of its bed: a circle, or with
    ``axes`` an ellipse of those half axes whose long axis is turned by so many
    degrees. ``leave_open`` leaves that many of its pieces out. The corners that were
    drawn are returned."""
    half_long, half_short = (radius, radius) if axes is None else axes
    cos, sin = math.cos(math.radians(turned)), math.sin(math.radians(turned))
    corners = []
    for k in range(count + 1 - leave_open):
        angle = 2 * math.pi * (k % count) / count
        u, v = half_long * math.cos(angle), half_short * math.sin(angle)
        corners.append((centre[0] + u * cos - v * sin, centre[1] + u * sin + v * cos))
    sketch.vessel([(x, y, BED_DEPTH[bed]) for x, y in corners], role=role, bed=bed, flow=flow)
    return corners[: count if not leave_open else None]


def lines(
    sketch: Sketch,
    spacing: float,
    bed: int,
    box: tuple[float, float, float, float],
    keep: Any = None,
) -> None:
    """Capillaries along x, ``spacing`` apart, over the box x0, y0, x1, y1; with ``keep``
    each runs only between the two x that it gives for its y."""
    x0, y0, x1, y1 = box
    count = int(round((y1 - y0) / spacing))
    for k in range(count):
        y = y0 + (k + 0.5) * spacing
        start, end = (x0, x1) if keep is None else keep(y)
        if end > start:
            sketch.vessel([(start, y, BED_DEPTH[bed]), (end, y, BED_DEPTH[bed])], bed=bed)


def length_in_square(
    edges: Sequence[tuple[Point, Point]], centre: tuple[float, float], side: float
) -> float:
    """The length of straight edges inside a square, each cut where it leaves it."""
    total = 0.0
    low = (centre[0] - side / 2, centre[1] - side / 2)
    high = (centre[0] + side / 2, centre[1] + side / 2)
    for start, end in edges:
        enters, leaves = 0.0, 1.0
        for axis in (0, 1):
            step = end[axis] - start[axis]
            if step == 0:
                if not low[axis] <= start[axis] <= high[axis]:
                    enters, leaves = 1.0, 0.0
                continue
            first = (low[axis] - start[axis]) / step
            second = (high[axis] - start[axis]) / step
            enters, leaves = max(enters, min(first, second)), min(leaves, max(first, second))
        if leaves > enters:
            total += (leaves - enters) * math.hypot(end[0] - start[0], end[1] - start[1])
    return total


def same(first: Any, second: Any) -> bool:
    """Whether two results are the same, a NaN being the same as a NaN."""
    if isinstance(first, dict):
        return first.keys() == second.keys() and all(same(first[k], second[k]) for k in first)
    if isinstance(first, pd.DataFrame):
        return first.equals(second)
    if isinstance(first, (list, tuple)):
        return len(first) == len(second) and all(map(same, first, second))
    if isinstance(first, float) and math.isnan(first):
        return isinstance(second, float) and math.isnan(second)
    return bool(first == second)


EDGE = 0.040
HEXAGON = 1.5 * math.sqrt(3) * EDGE**2


@pytest.fixture(scope="module")
def comb() -> tuple[ca.Network, list[tuple[Point, Point]]]:
    """A honeycomb of capillaries of 7 um in the superficial bed, with its edges."""
    sketch = Sketch(side=0.8, margin=0.1)
    edges = honeycomb(sketch, EDGE, 0.49, SUPERFICIAL)
    return sketch.network(), edges


SHEET_EDGES = {NFL_BED: 0.060, SUPERFICIAL: 0.040, INTERMEDIATE: 0.050, DEEP: 0.045}
SHEET_LUMENS = {NFL_BED: 0.0030, SUPERFICIAL: 0.0030, INTERMEDIATE: 0.0035, DEEP: 0.0040}


@pytest.fixture(scope="module")
def sheets() -> tuple[ca.Network, dict[int, list[tuple[Point, Point]]]]:
    """Four honeycombs, one for each bed at its depth, each with edges and a lumen of
    its own."""
    sketch = Sketch(side=0.8, margin=0.1)
    edges = {
        bed: honeycomb(sketch, edge, 0.49, bed, radius=SHEET_LUMENS[bed])
        for bed, edge in SHEET_EDGES.items()
    }
    return sketch.network(), edges


# ----------------------------------------------------------------------------
# the table of targets, and the network itself
# ----------------------------------------------------------------------------
def test_every_target_is_listed_with_the_functions_that_measure_it() -> None:
    assert list(ca.TARGETS) == EVERY_TARGET
    measuring = set()
    for name, target in ca.TARGETS.items():
        assert target.quantity and target.value and target.tolerance, name
        assert target.measured_by, name
        for function in target.measured_by:
            assert callable(getattr(ca, function)), (name, function)
        measuring.update(target.measured_by)
    # what the module offers beside: the network, the parts of other measurements, and
    # the comparison of two fields of one eye, which is a requirement and no target
    beside = {
        "network",
        "load",
        "loops",
        "depth_layer",
        "vessels_between_junctions",
        "compare_fields",
    }
    public = {
        name
        for name, value in vars(ca).items()
        if callable(value)
        and not name.startswith("_")
        and getattr(value, "__module__", "") == ca.__name__
        and not isinstance(value, type)
    }
    assert public == measuring | beside
    # numbers measured on the ROSE-O images are given with the citation of the dataset
    for name in ("G1", "G2"):
        assert "doi:10.5281/zenodo.12775880" in ca.TARGETS[name].source


def test_every_target_has_the_value_the_tolerance_and_the_source_that_were_set() -> None:
    assert list(ca.TARGETS) == list(THE_TARGETS)
    for name, (value, tolerance, source, kind) in THE_TARGETS.items():
        target = ca.TARGETS[name]
        assert (target.value, target.tolerance) == (value, tolerance), name
        assert (target.source, target.kind) == (source, kind), name
    # what a value is: measured where the target says, of real eyes without a source that
    # is named, or what a network must have, which is no measurement of an eye
    assert ca.TARGET_KINDS == (ca.MEASURED, ca.UNSOURCED, ca.REQUIRED)
    kinds = [target.kind for target in ca.TARGETS.values()]
    assert [kinds.count(kind) for kind in ca.TARGET_KINDS] == [19, 14, 18]
    for name, target in ca.TARGETS.items():
        assert (target.kind == ca.MEASURED) == bool(target.source), name
    # no target is marked as a condition of one design of the beds: a target has its
    # quantity, its value, its tolerance, its source, its functions and its kind
    assert [field.name for field in dataclasses.fields(ca.Target)] == [
        "quantity",
        "value",
        "tolerance",
        "source",
        "measured_by",
        "kind",
    ]
    # the places of a plan and the two fields of one eye are no targets
    assert "H4" not in ca.TARGETS and "J1" not in ca.TARGETS
    assert not hasattr(ca, "places_far")
    # the rows that were set anew say what is measured on the beds as they are grown
    for name, words in THE_NEW_WORDS.items():
        assert words in ca.TARGETS[name].quantity, name
    for name, target in ca.TARGETS.items():
        for gone in ("pathway vessel", "kept vessel", "diving", "node table"):
            assert gone not in target.quantity, (name, gone)
    # a target says what its function measures: F6 the beds above the deep one together,
    # F7 the pressures of the trees
    assert "the labels 0 to 2" in ca.TARGETS["F6"].quantity
    assert "pressure of the drawn trees" in ca.TARGETS["F7"].quantity
    for name, target in ca.TARGETS.items():
        assert '" "' not in target.quantity and "  " not in target.quantity, name


def test_the_roles_are_those_of_the_format() -> None:
    assert len(interchange.ROLES) == 12
    assert (ca.KEPT, ca.STEM) == (KEPT, STEM) == interchange.TREE_ROLES == (0, 1)
    assert (ca.ARTERIOLE, ca.ARTERIOLE_BETWEEN_BEDS) == (ARTERIOLE, ARTERIOLE_BETWEEN)
    assert ca.ARTERIOLES == (ARTERIOLE, ARTERIOLE_BETWEEN) == (2, 4)
    assert ca.VENULE_BETWEEN_BEDS == VENULE_BETWEEN == 5
    assert ca.COLLECTING_VENULE == COLLECTING == 6
    assert ca.FIRST_CAPILLARY_ROLE == CAPILLARY == 7
    assert ca.RING == RING == interchange.RING_ROLE == 8
    # a capillary is a piece of the roles 7 to 11, and of no other
    of_role = [interchange.ROLE_KINDS[role] for role in range(12)]
    assert [kinds == (interchange.CAPILLARY,) for kinds in of_role] == [False] * 7 + [
        True
    ] * 5
    assert list(ca.BED_NAMES) == [NFL_BED, SUPERFICIAL, INTERMEDIATE, DEEP, CONNECTING]
    assert len(ca.DEPTH_LAYERS) == 5 and set(ca.SLAB_RULES) == {"Optovue", "Topcon", "Zeiss"}


def a_small_network() -> Sketch:
    """An artery with a twig, a capillary that climbs through the retina, and a vein."""
    sketch = Sketch(side=0.2, margin=0.05)
    sketch.drawn([(-0.08, 0.0, 0.03), (0.0, 0.0, 0.03), (0.08, 0.0, 0.03)], ARTERY, 0.02)
    sketch.drawn([(0.0, 0.0, 0.03), (0.0, 0.05, 0.03)], ARTERY, 0.006, role=STEM)
    sketch.vessel(
        [(0.0, 0.05, 0.03), (0.03, 0.09, 0.03)], role=ARTERIOLE, radius=0.004, flow=2e-6
    )
    sketch.vessel([(0.03, 0.09, 0.03), (0.03, 0.09, 0.08)], bed=SUPERFICIAL, flow=2e-6)
    sketch.vessel([(0.03, 0.09, 0.08), (-0.05, 0.09, 0.08)], role=VENULE, flow=2e-6)
    sketch.drawn([(-0.05, 0.12, 0.08), (-0.05, 0.09, 0.08), (-0.05, 0.06, 0.08)], VEIN, 0.01)
    return sketch


def test_a_network_is_read_from_its_four_parts_and_from_its_files(tmp_path: Path) -> None:
    sketch = a_small_network()
    nodes, segments = sketch.tables()
    meta, grid = sketch.meta(), sketch.layers()
    net = ca.network(nodes, segments, meta, grid)
    assert (net.node_count, net.piece_count) == (len(nodes), len(segments)) == (9, 8)
    for column in interchange.NODE_COLUMNS:
        assert np.array_equal(getattr(net, column), nodes[column].to_numpy(), equal_nan=True)
    for column in interchange.SEGMENT_COLUMNS:
        assert np.array_equal(
            getattr(net, column), segments[column].to_numpy(), equal_nan=True
        )
    assert net.meta is meta and net.grid is grid
    assert ca.network(nodes, segments, meta).grid is None

    interchange.save(tmp_path / "eye", nodes, segments, meta, grid)
    back = ca.load(tmp_path / "eye")
    for column in (*interchange.NODE_COLUMNS, *interchange.SEGMENT_COLUMNS):
        assert np.array_equal(getattr(back, column), getattr(net, column), equal_nan=True)
    assert back.meta == meta and list(back.grid) == list(interchange.GRID_ARRAYS)

    # the ends of the pieces are found by the ids of the nodes, whatever they are
    renamed = nodes.set_axis(100 + np.arange(len(nodes))[::-1])
    shifted = segments.assign(a=renamed.index[segments["a"]], b=renamed.index[segments["b"]])
    again = ca.network(renamed, shifted, meta)
    assert np.array_equal(again.a, net.a) and np.array_equal(again.b, net.b)
    with pytest.raises(ValueError, match="end at the nodes of the network"):
        ca.network(nodes.iloc[:-1], segments, meta)
    with pytest.raises(ValueError, match="an id of its own"):
        ca.network(nodes.set_axis([0] * len(nodes)), segments, meta)


def test_what_is_no_network_is_refused_in_words() -> None:
    sketch = a_small_network()
    nodes, segments = sketch.tables()
    meta, grid = sketch.meta(), sketch.layers()
    with pytest.raises(
        ValueError,
        match=r"The nodes of a network have the columns .*; these lack "
        r"\['pressure', 'tree_node'\]\. A network is made of its nodes, its segments, its "
        "description and its layer grid, in this order",
    ):
        ca.network(nodes.drop(columns=["pressure", "tree_node"]), segments, meta, grid)
    with pytest.raises(
        ValueError, match=r"The segments of a network have the columns .*lack \['bed'\]"
    ):
        ca.network(nodes, segments.drop(columns="bed"), meta, grid)
    # the parts in another order
    with pytest.raises(ValueError, match="The nodes of a network have the columns"):
        ca.network(segments, nodes, meta, grid)
    with pytest.raises(ValueError, match="The nodes of a network have the columns"):
        ca.network(meta, nodes, segments, grid)  # type: ignore[arg-type]

    # a measurement is taken on a Network, not on one of its tables
    net = ca.network(nodes, segments, meta, grid)
    asked = [
        ca.bed_lengths,
        ca.junctions,
        ca.capillary_shapes,
        ca.terminal_ring,
        ca.flow_balance,
        ca.pressures,
        ca.bare_tips,
        ca.removed_share,
        lambda table: ca.loops(table, np.ones(len(segments), dtype=bool)),
        lambda table: ca.compare_fields(table, net),
        lambda table: ca.compare_fields(net, table),
    ]
    for measure in asked:
        for table in (nodes, segments, meta, None):
            with pytest.raises(
                ValueError, match="A measurement is taken on a Network, as network.*; got"
            ):
                measure(table)
    # a surface that the layer file does not have, and a place that its grid does not hold
    with pytest.raises(
        ValueError, match=r"The layer grid of the network has no surface 'z_nothing'; it has"
    ):
        ca.beyond_the_inner_retina(net, surface="z_nothing")
    with pytest.raises(ValueError, match="has no surface 'x'"):
        ca.beyond_the_inner_retina(net, surface="x")
    at = np.array([0.0, 0.2])
    with pytest.raises(
        ValueError,
        match=r"The surface z_nfl_gcl is asked for at 1 places outside the layer grid of the "
        r"network, which reaches from x = -0.15 to 0.15 and from y = -0.15 to 0.15 mm",
    ):
        ca.depth_layer(net, at, np.zeros(2), np.full(2, 0.05))
    assert ca.depth_layer(net, at - 0.05, np.zeros(2), np.full(2, 0.05)).tolist() == [1, 1]


def test_a_network_knows_its_pieces_and_its_field() -> None:
    net = a_small_network().network()
    climbing = np.flatnonzero((net.role == CAPILLARY))[0]
    feeding = np.flatnonzero(net.role == ARTERIOLE)[0]
    assert net.length[climbing] == 0.0 and net.length_in_space[climbing] == pytest.approx(
        0.05
    )
    assert net.length[feeding] == pytest.approx(0.05) == net.length_in_space[feeding]
    assert net.middle[feeding] == pytest.approx([0.015, 0.07])
    assert net.diameter_um[feeding] == pytest.approx(8.0)
    assert net.drawn.sum() == 5 and net.kept.sum() == 4 and net.made.sum() == 3
    assert net.capillary.sum() == 1
    assert net.centre == (0.0, 0.0) and net.side == 0.2
    # the vein lies in the margin with the piece that ends at y = 0.12
    assert net.in_field(np.array([0.1, 0.1001]), np.array([0.0, 0.0])).tolist() == [
        True,
        False,
    ]
    assert net.in_field(np.array([0.09, 0.091]), np.array([0.0, 0.0]), 0.01).tolist() == [
        True,
        False,
    ]
    assert (~net.pieces_in_field).sum() == 1
    assert sorted(net.degree()) == [1, 1, 1, 1, 2, 2, 2, 3, 3]
    assert net.degree(net.made).sum() == 6 and net.touched(net.made).sum() == 4
    assert net.touched(net.drawn & (net.kind == VEIN)).sum() == 3


def test_the_measurements_change_nothing_and_do_not_mind_how_numpy_reports() -> None:
    sketch = a_small_network()
    nodes, segments = sketch.tables()
    meta, grid = sketch.meta(), sketch.layers()
    kept = (
        nodes.copy(),
        segments.copy(),
        {name: array.copy() for name, array in grid.items()},
    )
    net = ca.network(nodes, segments, meta, grid)
    asked = {
        "bed_lengths": lambda: ca.bed_lengths(net, (0.0, 0.0), 0.2),
        "capillary_lumen": lambda: ca.capillary_lumen(net, (0.0, 0.0), 0.2),
        "bed_depths": lambda: ca.bed_depths(net, (0.0, 0.0), 0.2),
        "junctions": lambda: ca.junctions(net),
        "capillary_shapes": lambda: ca.capillary_shapes(net),
        "capillary_flow": lambda: ca.capillary_flow(net)["near_the_fovea"],
        "flow_balance": lambda: ca.flow_balance(net),
        "pressures": lambda: ca.pressures(net),
        "collecting_venules": lambda: ca.collecting_venules(net),
        "largest_part": lambda: ca.largest_part(net, DEEP),
        "free_zone": lambda: ca.free_zone(net, leave_out=()),
        "slab_shares": lambda: ca.slab_shares(net),
        "avascular_zone": lambda: ca.avascular_zone(net),
    }
    for name, measure in asked.items():
        with np.errstate(all="raise"):
            raising = measure()
        with np.errstate(all="ignore"):
            quiet = measure()
        assert same(raising, quiet), name
    pd.testing.assert_frame_equal(nodes, kept[0])
    pd.testing.assert_frame_equal(segments, kept[1])
    assert all(np.array_equal(grid[name], kept[2][name]) for name in grid)


# ----------------------------------------------------------------------------
# how much of each bed, and how it is meshed
# ----------------------------------------------------------------------------
def test_a_honeycomb_has_the_length_per_area_of_its_edges(
    comb: tuple[ca.Network, list[tuple[Point, Point]]],
) -> None:
    net, edges = comb
    centre, side = (0.0031, 0.0017), 0.6
    table = ca.bed_lengths(net, centre, side)
    assert list(table.index) == [0, 1, 2, 3, 4] and table.index.name == "bed"
    cut_exactly = length_in_square(edges, centre, side) / side**2
    assert table.loc[SUPERFICIAL, "vessels"] == pytest.approx(cut_exactly, rel=2e-3)
    assert table.loc[SUPERFICIAL, "vessels"] == pytest.approx(
        2 / (math.sqrt(3) * EDGE), rel=0.02
    )
    for column in ("capillaries", "in_space"):
        assert table.loc[SUPERFICIAL, column] == pytest.approx(
            table.loc[SUPERFICIAL, "vessels"]
        )
    assert (table.loc[SUPERFICIAL, ["stems", "kept_segments"]] == 0).all()
    assert (table.drop(index=SUPERFICIAL).to_numpy() == 0).all()


def test_a_part_of_a_piece_counts_where_its_middle_lies() -> None:
    sketch = Sketch(side=1.0, margin=0.1)
    # one long capillary that runs into the window and out of it, and one that climbs
    sketch.vessel([(-0.5, 0.0, 0.06), (0.5, 0.3, 0.06)], bed=INTERMEDIATE)
    sketch.vessel([(0.1, -0.1, 0.02), (0.13, -0.06, 0.02), (0.13, -0.06, 0.07)], bed=DEEP)
    sketch.drawn([(-0.2, -0.2, 0.03), (0.2, -0.2, 0.03)], VEIN, 0.01)
    sketch.drawn([(0.2, -0.2, 0.03), (0.2, 0.1, 0.03)], VEIN, 0.004, role=STEM)
    table = ca.bed_lengths(sketch.network(), (0.0, 0.0), 0.6)
    inside = 0.6 * math.hypot(1.0, 0.3)
    assert table.loc[INTERMEDIATE, "vessels"] * 0.36 == pytest.approx(inside, abs=0.002)
    assert table.loc[DEEP, "vessels"] * 0.36 == pytest.approx(0.05)
    assert table.loc[DEEP, "in_space"] * 0.36 == pytest.approx(0.10)
    assert table.loc[SUPERFICIAL, "kept_segments"] * 0.36 == pytest.approx(0.4)
    assert table.loc[SUPERFICIAL, "stems"] * 0.36 == pytest.approx(0.3)
    assert (
        table.loc[SUPERFICIAL, "vessels"] == 0 and table.loc[SUPERFICIAL, "capillaries"] == 0
    )


def test_the_layers_in_depth_hold_the_beds_that_were_drawn_in_them(
    sheets: tuple[ca.Network, dict[int, list[tuple[Point, Point]]]],
) -> None:
    net, edges = sheets
    centre, side = (0.0031, 0.0017), 0.6
    by_label = ca.bed_lengths(net, centre, side)
    by_depth = ca.depth_layer_lengths(net, centre, side)
    assert list(by_depth["layer"]) == list(ca.DEPTH_LAYERS)
    for bed, edge in SHEET_EDGES.items():
        cut_exactly = length_in_square(edges[bed], centre, side) / side**2
        assert by_label.loc[bed, "vessels"] == pytest.approx(cut_exactly, rel=2e-3)
        # the window holds ten to fifteen hexagons across, not a whole number of them
        assert by_label.loc[bed, "vessels"] == pytest.approx(
            2 / (math.sqrt(3) * edge), rel=0.08
        )
        assert by_depth.loc[bed, "vessels"] == by_label.loc[bed, "vessels"]
        assert by_depth.loc[bed, "capillaries"] == by_label.loc[bed, "capillaries"]
    assert by_depth.loc[4, "vessels"] == 0 and (by_depth["drawn_vessels"] == 0).all()

    at = np.zeros(6)
    depths = np.array([0.010, 0.050, 0.100, 0.140, 0.170, 0.200])
    assert ca.depth_layer(net, at, at, depths).tolist() == [0, 1, 2, 3, 3, 4]
    # a layer ends at its border: with the nerve fibre layer at 30 um, half way into the
    # inner plexiform layer at 93.5 um, half way into the inner nuclear layer at 131 um,
    # and with the outer plexiform layer at 175 um
    at = np.zeros(8)
    either_side = np.array([0.0299, 0.0301, 0.0934, 0.0936, 0.1309, 0.1311, 0.1749, 0.1751])
    assert ca.depth_layer(net, at, at, either_side).tolist() == [0, 1, 1, 2, 2, 3, 3, 4]
    with pytest.raises(ValueError, match="z_nfl_gcl of the layer grid"):
        ca.depth_layer_lengths(
            ca.network(*a_small_network().tables(), Sketch().meta()), (0.0, 0.0), 0.2
        )


def whole_hexagons(centre: tuple[float, float], side: float) -> int:
    """The hexagons of the honeycomb that lie wholly inside a square about a centre."""
    wide, high = math.sqrt(3) * EDGE, 1.5 * EDGE
    count = 0
    for row in range(-30, 31):
        for column in range(-30, 31):
            cx, cy = column * wide + (row % 2) * wide / 2, row * high
            if (
                abs(cx - centre[0]) + wide / 2 < side / 2
                and abs(cy - centre[1]) + EDGE < side / 2
            ):
                count += 1
    return count


def test_the_loops_of_a_honeycomb_are_its_hexagons(
    comb: tuple[ca.Network, list[tuple[Point, Point]]],
) -> None:
    net, _ = comb
    centre, side = (0.0, 0.0), 0.64
    every = np.ones(net.piece_count, dtype=bool)
    between = ca.loops(net, every, centre, side)
    count = whole_hexagons(centre, side)
    assert between["loops"] == count > 50
    assert between["mean_um2"] == pytest.approx(1e6 * HEXAGON, rel=0.01)
    assert between["median_um2"] == pytest.approx(1e6 * HEXAGON, rel=0.01)
    assert between["share_enclosed"] == pytest.approx(count * HEXAGON / side**2, rel=0.01)
    # a closed mesh loses about half a loop along every side of the window
    across = 2 * math.sqrt(HEXAGON / math.pi)
    assert between["closedness"] == pytest.approx(
        between["share_enclosed"] / (1 - 2 * across / side), rel=1e-3
    )
    assert 0.85 < between["closedness"] < 1.15

    lumen = 0.007
    inner = EDGE - lumen / math.sqrt(3)
    free = ca.loops(net, every, centre, side, wall_to_wall=True)
    assert free["loops"] == count
    assert free["mean_um2"] == pytest.approx(1e6 * 1.5 * math.sqrt(3) * inner**2, rel=0.01)
    assert free["median_um2"] == pytest.approx(1e6 * 1.5 * math.sqrt(3) * inner**2, rel=0.01)

    of_the_bed = ca.bed_loops(net, SUPERFICIAL, centre, side)
    assert of_the_bed == {"wall_to_wall": free, "between_centrelines": between}
    nothing = ca.bed_loops(net, DEEP, centre, side)["between_centrelines"]
    assert nothing["loops"] == 0 and math.isnan(nothing["mean_um2"])
    assert nothing["share_enclosed"] == 0 and nothing["closedness"] == 0


def test_a_gap_between_two_lines_is_no_loop() -> None:
    # two squares of capillaries: 8.7 um a side, 76 um^2, and 11 um a side, 121 um^2
    sketch = Sketch(side=0.2, margin=0.05)
    depth = BED_DEPTH[SUPERFICIAL]
    for (x, y), side in (((-0.05, 0.0), 0.0087), ((0.03, 0.0), 0.011)):
        corners = [(x, y), (x + side, y), (x + side, y + side), (x, y + side), (x, y)]
        sketch.vessel([(px, py, depth) for px, py in corners])
    net = sketch.network()
    found = ca.loops(net, np.ones(net.piece_count, dtype=bool), (0.0, 0.0), 0.2)
    # a loop is counted from 100 um^2; the smaller square is enclosed and is none
    assert found["loops"] == 1
    assert found["mean_um2"] == found["median_um2"] == pytest.approx(121.0, rel=0.03)
    assert found["share_enclosed"] == pytest.approx((121.0 + 75.69) / 0.04e6, rel=0.03)


def test_a_loop_is_closed_by_the_vessels_of_the_window() -> None:
    d, bed = ON_TOP, BED_DEPTH[SUPERFICIAL]
    # three sides of a square of capillaries hang on a drawn artery, which is the fourth:
    # the drawn vessels close loops of the superficial bed, whose label they carry
    sketch = Sketch(side=0.6, margin=0.1)
    sketch.drawn(
        [(-0.2, 0.05, d), (-0.05, 0.05, d), (0.05, 0.05, d), (0.2, 0.05, d)], ARTERY, 0.010
    )
    sketch.vessel(
        [(-0.05, 0.05, d), (-0.05, -0.05, bed), (0.05, -0.05, bed), (0.05, 0.05, d)]
    )
    net = sketch.network()
    of_the_bed = ca.bed_loops(net, SUPERFICIAL, (0.0, 0.0), 0.5)
    assert of_the_bed["between_centrelines"]["loops"] == 1
    assert of_the_bed["between_centrelines"]["mean_um2"] == pytest.approx(1e4, rel=0.01)
    # from wall to wall the loop is narrower by two capillaries of 7 um, and lower by the
    # radius of the artery and that of a capillary
    assert of_the_bed["wall_to_wall"]["loops"] == 1
    assert of_the_bed["wall_to_wall"]["mean_um2"] == pytest.approx(93.0 * 86.5, rel=0.01)
    assert ca.loops(net, net.made, (0.0, 0.0), 0.5)["loops"] == 0
    assert ca.bed_loops(net, INTERMEDIATE, (0.0, 0.0), 0.5)["wall_to_wall"]["loops"] == 0

    # a wide vein whose axis runs 15 um outside a window reaches into it with its lumen. It
    # is no vessel of the window and closes nothing there
    sketch = Sketch(side=0.8, margin=0.1)
    sketch.vessel(
        [(-0.05, 0.19, bed), (-0.05, 0.1, bed), (0.05, 0.1, bed), (0.05, 0.19, bed)]
    )
    sketch.drawn([(-0.3, 0.215, d), (0.3, 0.215, d)], VEIN, 0.030)
    # and a capillary that passes a corner of the window outside it
    sketch.vessel([(0.19, 0.25, bed), (0.25, 0.19, bed)])
    net = sketch.network()
    every = np.ones(net.piece_count, dtype=bool)
    beside = ca.loops(net, every, (0.0, 0.0), 0.4, wall_to_wall=True)
    assert beside["loops"] == 0 and beside["share_enclosed"] == 0
    # in a window that holds its axis, the vein closes the loop with its wall
    with_the_vein = ca.loops(net, every, (0.0, 0.0), 0.5, wall_to_wall=True)
    assert with_the_vein["loops"] == 1
    assert with_the_vein["mean_um2"] == pytest.approx(93.0 * 81.5, rel=0.01)
    # a piece of which a part lies in the window is one of its vessels, however little
    parts = ca._with_a_part_in(net, every, (0.0, 0.0), 0.4)
    assert parts.sum() == 3 and not parts[net.drawn].any()
    assert ca._with_a_part_in(net, every, (0.0, 0.0), 0.5).all()
    assert not ca._with_a_part_in(net, net.drawn, (0.0, 0.0), 0.5)[net.made].any()


def test_a_capillary_that_climbs_counts_by_its_length_in_space() -> None:
    sketch = Sketch(side=0.4, margin=0.05)
    sketch.vessel([(-0.05, 0.0, 0.06), (0.05, 0.0, 0.06)], radius=0.003)
    # 30 um on the projection and 40 um down: 50 um of capillary
    sketch.vessel([(0.0, 0.05, 0.06), (0.03, 0.05, 0.10)], radius=0.004)
    lumen = ca.capillary_lumen(sketch.network(), (0.0, 0.0), 0.4)
    assert lumen.loc[-1, "mean_um"] == pytest.approx((100 * 6.0 + 50 * 8.0) / 150)
    assert lumen.loc[-1, "sd_um"] == pytest.approx(math.sqrt(8 / 9))
    assert lumen.loc[SUPERFICIAL].tolist() == lumen.loc[-1].tolist()


def test_a_capillary_whose_ends_all_but_meet_has_no_length_over_its_chord() -> None:
    sketch = Sketch(side=0.4, margin=0.05)
    depth = BED_DEPTH[SUPERFICIAL]
    sketch.vessel([(-0.1, 0.0, depth), (0.0, 0.0, depth)])
    # a hairpin of 100 um whose ends lie 3 um apart: over a chord of 5 um or less, the
    # length of a vessel says nothing about how it winds
    sketch.vessel([(0.05, 0.0, depth), (0.1, 0.0015, depth), (0.05, 0.003, depth)])
    shapes = ca.capillary_shapes(sketch.network())
    hairpin = 2000 * math.hypot(0.05, 0.0015)
    assert shapes["vessels"] == 2
    assert shapes["length_um"] == pytest.approx((100.0 + hairpin) / 2)
    assert shapes["length_over_chord"] == pytest.approx(1.0)
    # with a chord of 6 um it counts
    sketch = Sketch(side=0.4, margin=0.05)
    sketch.vessel([(-0.1, 0.0, depth), (0.0, 0.0, depth)])
    sketch.vessel([(0.05, 0.0, depth), (0.1, 0.003, depth), (0.05, 0.006, depth)])
    wider = ca.capillary_shapes(sketch.network())
    assert wider["length_over_chord"] == pytest.approx(
        (1.0 + 2 * math.hypot(0.05, 0.003) / 0.006) / 2
    )


def test_a_mesh_of_blind_ends_encloses_nothing() -> None:
    # the honeycomb without the edges that run along y: lines of zigzag, no loop
    sketch = Sketch(side=0.8, margin=0.1)
    edges = honeycomb(sketch, EDGE, 0.49, SUPERFICIAL)
    upright = Sketch(side=0.8, margin=0.1)
    for start, end in edges:
        if abs(start[0] - end[0]) > 1e-9:
            upright.vessel([start, end], bed=SUPERFICIAL, pieces=4)
    opened = ca.loops(
        upright.network(), np.ones(len(upright.pieces), dtype=bool), (0, 0), 0.64
    )
    assert (
        opened["loops"] == 0 and opened["share_enclosed"] == 0 and opened["closedness"] == 0
    )
    assert math.isnan(opened["mean_um2"]) and math.isnan(opened["median_um2"])


def test_a_line_on_a_picture_is_as_wide_as_asked_and_closes_at_every_angle() -> None:
    from scipy import ndimage

    # one tube of radius 5 um and length 100 um: 100 x 10 and the two half circles
    one = (np.array([0.0]), np.array([0.0]), np.array([0.1]), np.array([0.0]))
    tube = ca._capsules(*one, np.array([0.005]), (-0.05, -0.05, 0.15, 0.05), 0.00025)
    assert tube.shape == (400, 800)
    assert tube.sum() * 0.00025**2 * 1e6 == pytest.approx(100 * 10 + math.pi * 25, rel=0.01)
    for angle in np.linspace(0.05, 3.1, 23):
        c, s = math.cos(angle), math.sin(angle)
        ends = (np.array([-c]), np.array([-s]), np.array([c]), np.array([s]))
        line = ca._capsules(*ends, np.array([0.0075]), (-0.5, -0.5, 0.5, 0.5), 0.01)
        assert ndimage.label(~line)[1] == 2, angle

    # the lumen of a wide vessel reaches into a picture beside which its axis runs
    sketch = Sketch(side=0.4, margin=0.2)
    sketch.vessel([(-0.1, 0.0, 0.06), (0.1, 0.0, 0.06)])
    sketch.drawn([(-0.3, 0.22, 0.03), (0.3, 0.22, 0.03)], VEIN, 0.030)
    net = sketch.network()
    every, box = np.ones(net.piece_count, dtype=bool), (-0.2, -0.2, 0.2, 0.2)
    lumens = ca._picture(net, every, box, 0.001, lumens=True)
    assert lumens.shape == (400, 400)
    assert lumens[-10:].all() and not lumens[-11].any()
    assert lumens[196:204, 100:300].all() and not lumens[190].any()
    centrelines = ca._picture(net, every, box, 0.001)
    assert not centrelines[-10:].any() and centrelines[199:201, 100:300].all()
    assert not centrelines[198].any() and not centrelines[201].any()


def test_three_vessels_meet_at_a_junction_of_a_honeycomb(
    comb: tuple[ca.Network, list[tuple[Point, Point]]],
) -> None:
    net, edges = comb
    corners = {end[:2] for edge in edges for end in edge}
    in_field = [corner for corner in corners if max(map(abs, corner)) <= 0.4]
    found = ca.junctions(net)
    assert found["junctions"] == len(in_field) > 300
    assert found["per_mm2"] == pytest.approx(len(in_field) / 0.64)
    assert found["per_mm2"] == pytest.approx(2 / HEXAGON, rel=0.06)
    assert found["four_or_more"] == 0.0

    # a vessel between beds on every tenth junction of the field, a drawn vessel on two
    sketch = Sketch(side=0.8, margin=0.1)
    honeycomb(sketch, EDGE, 0.49, SUPERFICIAL)
    chosen = sorted(in_field)[::10]
    for x, y in chosen:
        sketch.vessel([(x, y, BED_DEPTH[SUPERFICIAL]), (x, y, 0.10)], role=BETWEEN)
    on_drawn = [corner for corner in sorted(in_field) if corner not in chosen][:2]
    for x, y in on_drawn:
        sketch.drawn([(x, y, BED_DEPTH[SUPERFICIAL]), (x, y + 0.01, 0.03)], ARTERY, 0.01)
    found = ca.junctions(sketch.network())
    assert found["junctions"] == len(in_field) - 2
    assert found["four_or_more"] == pytest.approx(len(chosen) / (len(in_field) - 2))
    assert ca.junctions(a_small_network().network())["junctions"] == 0
    assert math.isnan(ca.junctions(a_small_network().network())["four_or_more"])


def test_a_vessel_between_junctions_is_its_strand(
    comb: tuple[ca.Network, list[tuple[Point, Point]]],
) -> None:
    net, edges = comb
    vessels = ca.vessels_between_junctions(net)
    assert len(vessels) == len(edges) and vessels.index.name == "strand"
    assert np.allclose(vessels["length"], EDGE) and np.allclose(vessels["chord"], EDGE)
    assert (vessels["bed"] == SUPERFICIAL).all() and (vessels["role"] == CAPILLARY).all()
    assert np.allclose(vessels["lumen_um"], 7.0)
    assert vessels["flow"].isna().all() and vessels["speed"].isna().all()
    middles = sorted(
        (round((a[0] + b[0]) / 2, 9), round((a[1] + b[1]) / 2, 9)) for a, b in edges
    )
    assert sorted(zip(vessels["x"].round(9), vessels["y"].round(9))) == middles
    assert set(vessels["in_field"].round(6)) <= {0.0, 0.25, 0.5, 0.75, 1.0}

    # a vessel with a piece in the field is counted, with all of its length
    shapes = ca.capillary_shapes(net)
    assert shapes["vessels"] == (vessels["in_field"] > 0).sum() > 400
    assert (vessels["in_field"] == 0).sum() > 100
    assert shapes["length_um"] == pytest.approx(40.0)
    assert shapes["length_um_median"] == pytest.approx(40.0)
    assert shapes["length_over_chord"] == pytest.approx(1.0)
    assert len(ca.vessels_between_junctions(net, net.bed == DEEP)) == 0


def test_a_capillary_that_winds_is_longer_than_its_chord() -> None:
    sketch = Sketch(side=0.8, margin=0.1)
    sag = 0.5 * math.sqrt(1.31**2 - 1)
    honeycomb(sketch, EDGE, 0.44, SUPERFICIAL, sag=sag)
    shapes = ca.capillary_shapes(sketch.network())
    assert shapes["length_over_chord"] == pytest.approx(1.31)
    assert shapes["length_um"] == pytest.approx(1.31 * 40.0)

    # length and chord are taken in space; a loop and a vessel in two parts have no chord
    sketch = Sketch(side=0.4, margin=0.05)
    sketch.vessel(
        [(0.0, 0.0, 0.03), (0.03, 0.0, 0.07), (0.03, 0.04, 0.07)],
        bed=DEEP,
        radius=0.004,
        flow=3e-6,
    )
    sketch.vessel([(0.1, 0.1, 0.05), (0.13, 0.1, 0.05), (0.1, 0.13, 0.05), (0.1, 0.1, 0.05)])
    apart = sketch.vessel([(-0.1, 0.0, 0.05), (-0.1, 0.02, 0.05)], flow=1e-6)
    sketch.vessel([(-0.1, 0.05, 0.05), (-0.1, 0.09, 0.05)], radius=0.002, flow=-3e-6)
    sketch.pieces[-1][7] = sketch.pieces[apart[0]][7] = 2
    vessels = ca.vessels_between_junctions(sketch.network(valid=False))
    climbing, loop, in_parts = vessels.loc[0], vessels.loc[1], vessels.loc[2]
    assert climbing["length"] == pytest.approx(0.05 + 0.04)
    assert climbing["chord"] == pytest.approx(math.sqrt(0.03**2 + 0.04**2 + 0.04**2))
    assert climbing["flow"] == pytest.approx(3e-6)
    assert climbing["speed"] == pytest.approx(3e-6 / (math.pi * 0.004**2))
    assert (climbing["bed"], climbing["lumen_um"]) == (DEEP, pytest.approx(8.0))
    assert loop["length"] == pytest.approx(0.06 + 0.03 * math.sqrt(2)) and math.isnan(
        loop["chord"]
    )
    assert in_parts["length"] == pytest.approx(0.06) and math.isnan(in_parts["chord"])
    # what a vessel has is the mean over its length: a third at 7 um, two thirds at 4 um
    assert in_parts["lumen_um"] == pytest.approx((0.02 * 7 + 0.04 * 4) / 0.06)
    assert in_parts["flow"] == pytest.approx((0.02 * 1e-6 + 0.04 * 3e-6) / 0.06)
    assert (in_parts["x"], in_parts["y"]) == (
        pytest.approx(-0.1),
        pytest.approx((0.02 * 0.01 + 0.04 * 0.07) / 0.06),
    )
    # its bed and its role are those of its last piece
    assert (in_parts["bed"], in_parts["role"]) == (SUPERFICIAL, CAPILLARY)

    # the shape of a capillary of a bed is taken of the whole vessel: one that has a
    # sixth of its 0.3 mm in the field, one that lies outside it, one between two beds
    sketch = Sketch(side=0.4, margin=0.3)
    sketch.vessel([(0.15, 0.0, 0.06), (0.30, 0.03, 0.06), (0.45, 0.0, 0.06)], pieces=3)
    sketch.vessel([(0.25, 0.1, 0.06), (0.45, 0.1, 0.06)], pieces=4)
    sketch.vessel([(0.0, 0.1, 0.06), (0.0, 0.1, 0.11)], role=BETWEEN)
    shapes = ca.capillary_shapes(sketch.network())
    bent = 2 * math.hypot(0.15, 0.03)
    assert shapes == {
        "vessels": 1.0,
        "length_um": pytest.approx(1000 * bent),
        "length_um_median": pytest.approx(1000 * bent),
        "length_over_chord": pytest.approx(bent / 0.3),
    }
    drawn_only = Sketch()
    drawn_only.drawn([(-0.3, 0.0, 0.03), (0.3, 0.0, 0.03)], ARTERY, 0.02)
    none = ca.capillary_shapes(drawn_only.network())
    assert none["vessels"] == 0 and math.isnan(none["length_um"])
    assert math.isnan(none["length_um_median"]) and math.isnan(none["length_over_chord"])


def test_the_lumen_of_the_capillaries_is_weighed_by_their_length(
    sheets: tuple[ca.Network, dict[int, list[tuple[Point, Point]]]],
) -> None:
    net, edges = sheets
    centre, side = (0.0031, 0.0017), 0.6
    table = ca.capillary_lumen(net, centre, side)
    assert list(table.index) == [-1, 0, 1, 2, 3, 4] and list(table.columns) == [
        "mean_um",
        "sd_um",
    ]
    length = {bed: length_in_square(edges[bed], centre, side) for bed in SHEET_EDGES}
    lumen = {bed: 2000 * SHEET_LUMENS[bed] for bed in SHEET_EDGES}
    for bed in SHEET_EDGES:
        assert table.loc[bed, "mean_um"] == pytest.approx(lumen[bed])
        assert table.loc[bed, "sd_um"] == pytest.approx(0.0, abs=1e-9)
    total = sum(length.values())
    mean = sum(length[bed] * lumen[bed] for bed in length) / total
    spread = math.sqrt(sum(length[bed] * (lumen[bed] - mean) ** 2 for bed in length) / total)
    assert table.loc[-1, "mean_um"] == pytest.approx(mean, rel=1e-3)
    assert table.loc[-1, "sd_um"] == pytest.approx(spread, rel=5e-3)
    assert math.isnan(table.loc[CONNECTING, "mean_um"]) and math.isnan(table.loc[4, "sd_um"])


def test_a_bed_hangs_together_as_far_as_its_capillaries_join() -> None:
    sketch = Sketch(side=0.8, margin=0.1)
    left = honeycomb(sketch, EDGE, 0.49, SUPERFICIAL, keep=lambda x, y: x < -0.1)
    right = honeycomb(sketch, EDGE, 0.49, SUPERFICIAL, keep=lambda x, y: x > 0.05)
    honeycomb(sketch, 0.05, 0.49, INTERMEDIATE)
    # the two halves are joined through the bed below and by a drawn vessel, not in their bed
    sketch.vessel(
        [left[0][0], (left[0][0][0], left[0][0][1], BED_DEPTH[INTERMEDIATE])], role=BETWEEN
    )
    sketch.drawn([left[-1][1], right[0][0]], ARTERY, 0.01)
    net = sketch.network(valid=False)
    in_field = [
        sum(
            math.dist(a, b)
            for a, b in half
            if max(abs((a[0] + b[0]) / 2), abs((a[1] + b[1]) / 2)) <= 0.4
        )
        for half in (left, right)
    ]
    parts = ca.largest_part(net)
    assert parts["parts"] == 2
    assert parts["largest"] == pytest.approx(max(in_field) / sum(in_field), rel=0.01)
    assert ca.largest_part(net, INTERMEDIATE) == {"parts": 1.0, "largest": 1.0}
    nothing = ca.largest_part(net, DEEP)
    assert nothing["parts"] == 0 and math.isnan(nothing["largest"])


def test_a_bed_covers_the_field_as_far_as_it_was_built(
    comb: tuple[ca.Network, list[tuple[Point, Point]]],
) -> None:
    net, _ = comb
    assert ca.bed_cover(net, SUPERFICIAL) == 1.0
    assert ca.bed_cover(net, DEEP) == 0.0
    sketch = Sketch(side=0.8, margin=0.1)
    honeycomb(sketch, EDGE, 0.49, DEEP, keep=lambda x, y: x < 0)
    half = ca.bed_cover(sketch.network(), DEEP)
    # the left half, and the places within 50 um of its ragged edge
    assert half == pytest.approx(0.5 + 0.05 / 0.8, abs=0.03)
    assert ca.bed_cover(sketch.network(), DEEP, within=0.2) == pytest.approx(0.75, abs=0.03)


# ----------------------------------------------------------------------------
# depth
# ----------------------------------------------------------------------------
def test_the_beds_are_found_at_their_depths_with_and_without_their_labels(
    sheets: tuple[ca.Network, dict[int, list[tuple[Point, Point]]]],
) -> None:
    net, _ = sheets
    centre, side = (0.0031, 0.0017), 0.3
    by_label = ca.bed_depths(net, centre, side)
    lengths = ca.bed_lengths(net, centre, side)
    assert list(by_label.index) == [0, 1, 2, 3]
    for bed, depth in BED_DEPTH.items():
        assert by_label.loc[bed, "depth_um"] == pytest.approx(1000 * depth)
        assert by_label.loc[bed, "sd_um"] == pytest.approx(0.0, abs=1e-6)
        assert by_label.loc[bed, "capillaries"] == pytest.approx(
            lengths.loc[bed, "capillaries"]
        )
    separations = np.diff(by_label["depth_um"].to_numpy())
    assert separations[1:] == pytest.approx([48.0, 42.0])

    # the same without the labels: the maxima of the profile of length times lumen
    peaks = ca.depth_profile_peaks(net, centre, side)
    assert [peak["depth_um"] for peak in peaks] == [15.5, 67.5, 115.5, 157.5]
    weight = {
        bed: lengths.loc[bed, "capillaries"] * 2000 * SHEET_LUMENS[bed] for bed in BED_DEPTH
    }
    for peak, bed in zip(peaks, BED_DEPTH):
        assert peak["height"] == pytest.approx(weight[bed] / max(weight.values()), rel=1e-6)
    assert ca.highest_peaks(peaks) == [67.5, 115.5, 157.5]
    assert ca.highest_peaks(peaks, 2) == [67.5, 157.5]
    assert ca.highest_peaks(peaks[1:]) == [67.5, 115.5, 157.5]
    assert ca.highest_peaks(peaks[:2]) is None
    # a patch without a vessel has no maxima
    bare = Sketch(side=0.8, margin=0.1)
    bare.drawn([(-0.3, 0.3, 0.03), (0.3, 0.3, 0.03)], ARTERY, 0.02)
    assert ca.depth_profile_peaks(bare.network(), (0.0, 0.0), side) == []
    # the drawn vessels are not in the profile: a wide artery across the patch is no bed
    crossed = Sketch(side=0.8, margin=0.1)
    honeycomb(crossed, EDGE, 0.49, SUPERFICIAL)
    crossed.drawn([(-0.45, 0.01, 0.030), (0.45, 0.01, 0.030)], ARTERY, 0.020)
    of_the_bed = ca.depth_profile_peaks(crossed.network(), (0.0, 0.0), side)
    assert [peak["depth_um"] for peak in of_the_bed] == [67.5]

    # a bed of which the patch holds next to nothing has no depth
    few = ca.bed_depths(a_small_network().network(), (0.0, 0.0), 0.2)
    assert few["depth_um"].isna().all() and few["sd_um"].isna().all()


def test_of_two_maxima_that_an_instrument_cannot_tell_apart_the_higher_stays() -> None:
    sketch = Sketch(side=0.6, margin=0.1)
    honeycomb(sketch, 0.040, 0.39, SUPERFICIAL, depth=0.0673)
    honeycomb(sketch, 0.050, 0.39, INTERMEDIATE, depth=0.0753)
    honeycomb(sketch, 0.200, 0.39, DEEP, depth=0.1573)
    net = sketch.network()
    apart = ca.depth_profile_peaks(net, (0.0, 0.0), 0.3, apart_um=5.0)
    assert [peak["depth_um"] for peak in apart] == [67.5, 75.5, 157.5]
    assert apart[0]["height"] == 1.0 > apart[1]["height"] > 0.6 > apart[2]["height"] > 0.05
    together = ca.depth_profile_peaks(net, (0.0, 0.0), 0.3)
    assert [peak["depth_um"] for peak in together] == [67.5, 157.5]
    # a maximum below a twentieth of the highest is none: a sheet of a few capillaries
    sketch = Sketch(side=0.6, margin=0.1)
    honeycomb(sketch, 0.040, 0.39, SUPERFICIAL)
    sketch.vessel([(-0.03, 0.0, 0.2003), (0.03, 0.0, 0.2003)], bed=DEEP)
    assert [p["depth_um"] for p in ca.depth_profile_peaks(sketch.network(), (0, 0), 0.3)] == [
        67.5
    ]
    # blurred less, a maximum is as narrow as its sheet
    sharp = ca.depth_profile_peaks(net, (0.0, 0.0), 0.3, blur_um=1.0, apart_um=1.0)
    assert [peak["depth_um"] for peak in sharp] == [67.5, 75.5, 157.5]

    # asked without a blur, the profile is blurred to 6.3 um, full width at half maximum:
    # two sheets 4 um apart are one maximum, 2 exp(-2 / sigma^2) times as high as a sheet
    # of the same length that lies alone
    sketch = Sketch(side=0.6, margin=0.1)
    for depth in (0.0653, 0.0693, 0.1573):
        honeycomb(sketch, 0.040, 0.39, SUPERFICIAL, depth=depth)
    net = sketch.network()

    def alone(blur_um: float) -> float:
        return 1 / (2 * math.exp(-2 / (blur_um / 2.355) ** 2))

    doublet, single = ca.depth_profile_peaks(net, (0.0, 0.0), 0.3)
    assert (doublet["depth_um"], single["depth_um"]) == (67.5, 157.5)
    assert doublet["height"] == 1.0 and single["height"] == pytest.approx(
        alone(6.3), rel=1e-6
    )
    narrower = ca.depth_profile_peaks(net, (0.0, 0.0), 0.3, blur_um=5.0)
    assert narrower[1]["height"] == pytest.approx(alone(5.0), rel=1e-6)
    assert alone(6.3) == pytest.approx(0.661, abs=5e-4) and alone(5.0) > 0.77


def test_a_bed_lies_in_the_slab_that_the_rule_of_a_device_gives_its_depth(
    sheets: tuple[ca.Network, dict[int, list[tuple[Point, Point]]]],
) -> None:
    net, _ = sheets
    # by the flat layers: Optovue cuts at 103 and 184 um, Topcon at 2.6, 127.6 and 182.2
    # um, Zeiss at 0.7 x 210 = 147 and at 210 um
    deep = ca.slab_shares(net, DEEP, ring=(0.0, 3.0))
    assert list(deep.index) == ["Optovue", "Topcon", "Zeiss"]
    assert list(deep.columns) == ["above", "superficial", "deep", "below"]
    assert (deep["deep"] == 1.0).all() and (deep.drop(columns="deep").to_numpy() == 0).all()
    middle = ca.slab_shares(net, INTERMEDIATE, ring=(0.0, 3.0))
    assert middle["deep"].to_dict() == {"Optovue": 1.0, "Topcon": 0.0, "Zeiss": 0.0}
    assert middle["superficial"].to_dict() == {"Optovue": 0.0, "Topcon": 1.0, "Zeiss": 1.0}
    assert (ca.slab_shares(net, SUPERFICIAL, ring=(0.0, 3.0))["superficial"] == 1.0).all()
    # nothing of the field lies 1 to 3 mm from the fovea
    assert ca.slab_shares(net).isna().all().all()

    sketch = Sketch(side=0.6, margin=0.1)
    honeycomb(sketch, 0.05, 0.39, NFL_BED, depth=0.0015)
    honeycomb(sketch, 0.05, 0.39, DEEP, keep=lambda x, y: x < 0, depth=0.190)
    honeycomb(sketch, 0.05, 0.39, DEEP, keep=lambda x, y: x > 0.03, depth=0.215)
    net = sketch.network()
    top = ca.slab_shares(net, NFL_BED, ring=(0.0, 3.0))
    assert top["above"].to_dict() == {"Optovue": 0.0, "Topcon": 1.0, "Zeiss": 0.0}
    assert top["superficial"].to_dict() == {"Optovue": 1.0, "Topcon": 0.0, "Zeiss": 1.0}
    low = ca.slab_shares(net, DEEP, ring=(0.0, 3.0))
    lengths = ca.bed_lengths(net, (-0.2, 0.0), 0.39), ca.bed_lengths(net, (0.2, 0.0), 0.39)
    at_190 = lengths[0].loc[DEEP, "vessels"] / (
        lengths[0].loc[DEEP, "vessels"] + lengths[1].loc[DEEP, "vessels"]
    )
    assert 0.4 < at_190 < 0.6
    # at 190 um a vessel is below the deep slab of two devices and in that of the third;
    # at 215 um it is below all three
    assert low.loc["Zeiss", "deep"] == pytest.approx(at_190, abs=0.02)
    assert low.loc["Zeiss", "below"] == pytest.approx(1 - at_190, abs=0.02)
    assert low.loc[["Optovue", "Topcon"], "below"].tolist() == [1.0, 1.0]
    # the rule of a device is read from the layer file: with every surface 20 um deeper,
    # the vessels at 190 um are in the deep slab of Optovue, which then ends at 204 um
    deeper = {
        name: depth + (0.020 if name != "z_ilm" else 0.0)
        for name, depth in FLAT_LAYERS.items()
    }
    moved = ca.slab_shares(sketch.network(deeper), DEEP, ring=(0.0, 3.0))
    assert moved.loc["Optovue", "deep"] == pytest.approx(at_190, abs=0.02)

    # a bed 65 um below the border of the inner plexiform and the inner nuclear layer lies
    # in the deep slab of all three: that of Topcon ends 70.2 um below that border
    sketch = Sketch(side=0.6, margin=0.1)
    honeycomb(sketch, 0.05, 0.39, DEEP, depth=0.177)
    assert (ca.slab_shares(sketch.network(), DEEP, ring=(0.0, 3.0))["deep"] == 1.0).all()
    # Zeiss cuts at seven tenths of the way down from the inner surface, wherever that
    # lies: 147 um deep here, and 138 um where the surface lies 30 um above depth 0
    sketch = Sketch(side=0.6, margin=0.1)
    honeycomb(sketch, 0.05, 0.39, DEEP, depth=0.142)
    flat = ca.slab_shares(sketch.network(), DEEP, ring=(0.0, 3.0))
    assert flat.loc["Zeiss", "superficial"] == 1.0
    lifted = dict(FLAT_LAYERS, z_ilm=-0.030)
    raised = ca.slab_shares(sketch.network(lifted), DEEP, ring=(0.0, 3.0))
    assert raised.loc["Zeiss", "deep"] == 1.0 and raised.loc["Optovue", "deep"] == 1.0


def test_a_vessel_out_of_the_inner_retina_is_found_by_its_wall() -> None:
    sketch = Sketch(side=1.0, margin=0.1)
    # a wide artery whose lower wall lies 10 um below the border at 150 um, a vein that
    # is well inside, and a vein whose lumen stands 10 um out of the retina
    sketch.drawn([(-0.2, 0.2, 0.12), (0.2, 0.2, 0.12)], ARTERY, 0.04)
    sketch.drawn([(-0.3, 0.0, 0.05), (0.3, 0.0, 0.05)], VEIN, 0.03)
    sketch.drawn([(-0.1, -0.2, 0.02), (0.1, -0.2, 0.02)], VEIN, 0.03, role=STEM)
    sketch.vessel([(-0.3, -0.3, 0.16), (0.3, -0.3, 0.16)], bed=DEEP)
    # in the margin nothing is counted
    sketch.drawn([(0.52, -0.2, 0.14), (0.58, -0.2, 0.14)], ARTERY, 0.04)
    found = ca.beyond_the_inner_retina(sketch.network())
    assert found["wall_below_mm"] == pytest.approx(0.4)
    assert found["share_below"] == pytest.approx(0.4 / 1.2)
    assert found["deepest_um"] == pytest.approx(10.0, abs=1e-3)
    assert found["lumen_above_mm"] == pytest.approx(0.2)
    lower = ca.beyond_the_inner_retina(sketch.network(), surface="z_opl_onl")
    assert (
        lower["wall_below_mm"] == 0 and lower["share_below"] == 0 and lower["deepest_um"] == 0
    )
    # where the inner surface rises over a vessel, the vessel is under it
    lifted = dict(FLAT_LAYERS, z_ilm=-0.015)
    assert ca.beyond_the_inner_retina(sketch.network(lifted))["lumen_above_mm"] == 0
    nodes, segments = sketch.tables()
    with pytest.raises(ValueError, match="z_inl_opl of the layer grid"):
        ca.beyond_the_inner_retina(ca.network(nodes, segments, sketch.meta()))
    only_made = Sketch()
    only_made.vessel([(-0.3, -0.3, 0.16), (0.3, -0.3, 0.16)], bed=DEEP)
    assert math.isnan(ca.beyond_the_inner_retina(only_made.network())["share_below"])


# ----------------------------------------------------------------------------
# the avascular zone and the beds about it
# ----------------------------------------------------------------------------
RING_AXES = (0.29, 0.24)
RING_TURNED = 30.0
# mm: half the width of a centreline on the picture about the fovea
LINE = 0.00075


def about_the_fovea(
    axes: tuple[float, float] | None = RING_AXES,
    turned: float = RING_TURNED,
    radius: float = 0.3,
    leave_open: int = 0,
    flow: float = math.nan,
    side: float = 2.4,
    centre: tuple[float, float] = (0.0, 0.0),
    margin: float = 0.1,
) -> Sketch:
    """A terminal ring about the fovea, an ellipse or a circle, and the outline that
    its network declares: the polygon through its nodes. The field lies at the fovea
    unless it is given another centre."""
    sketch = Sketch(centre=centre, side=side, margin=margin)
    corners = circle(
        sketch, radius, role=RING, axes=axes, turned=turned, leave_open=leave_open, flow=flow
    )
    sketch.described["avascular_zone"] = {"outline_mm": [list(corner) for corner in corners]}
    return sketch


def perimeter_of_an_ellipse(a: float, b: float) -> float:
    """Ramanujan's second formula, right to a part in a million for these ellipses."""
    h = ((a - b) / (a + b)) ** 2
    return math.pi * (a + b) * (1 + 3 * h / (10 + math.sqrt(4 - 3 * h)))


def test_the_zone_is_the_region_that_the_innermost_vessels_enclose() -> None:
    net = about_the_fovea().network()
    zone = ca.avascular_zone(net)
    a, b = RING_AXES[0] - LINE, RING_AXES[1] - LINE
    assert zone["closed"] is True
    assert zone["area_mm2"] == pytest.approx(math.pi * a * b, rel=0.005)
    assert zone["effective_diameter_um"] == pytest.approx(2000 * math.sqrt(a * b), rel=0.003)
    assert zone["axis_ratio"] == pytest.approx(a / b, rel=0.005)
    assert zone["long_axis_deg"] == pytest.approx(RING_TURNED, abs=0.5)
    assert zone["largest_circle_um"] == pytest.approx(2000 * b, abs=3.0)
    assert abs(zone["centroid_x"]) < 1e-3 and abs(zone["centroid_y"]) < 1e-3
    round_as_an_ellipse = perimeter_of_an_ellipse(a, b) / (2 * math.pi * math.sqrt(a * b))
    assert zone["acircularity_10um"] == pytest.approx(round_as_an_ellipse, abs=0.005)
    assert zone["acircularity_2um"] == pytest.approx(round_as_an_ellipse, abs=0.01)

    # an ellipse that is turned the other way and lies off the centre
    sketch = Sketch(side=2.4, margin=0.1)
    corners = circle(
        sketch, 0.0, role=RING, axes=(0.35, 0.2), turned=-70.0, centre=(0.03, -0.02)
    )
    sketch.described["avascular_zone"] = {"outline_mm": [list(corner) for corner in corners]}
    zone = ca.avascular_zone(sketch.network())
    assert zone["long_axis_deg"] == pytest.approx(-70.0, abs=0.5)
    assert zone["axis_ratio"] == pytest.approx((0.35 - LINE) / (0.2 - LINE), rel=0.005)
    assert (zone["centroid_x"], zone["centroid_y"]) == (
        pytest.approx(0.03, abs=1e-3),
        pytest.approx(-0.02, abs=1e-3),
    )
    # a wavy outline is longer than the circle of its area: r = 0.3 (1 + 0.02 cos 40 t),
    # waves of 47 um that swing 6 um to either side
    sketch = Sketch(side=2.4, margin=0.1)
    angles = 2 * np.pi * np.arange(2880) / 2880
    r = 0.3 * (1 + 0.02 * np.cos(40 * angles))
    wavy = [(float(x), float(y)) for x, y in zip(r * np.cos(angles), r * np.sin(angles))]
    sketch.vessel([(x, y, 0.0673) for x, y in wavy + wavy[:1]], role=RING, bed=SUPERFICIAL)
    sketch.described["avascular_zone"] = {"outline_mm": [list(corner) for corner in wavy]}
    zone = ca.avascular_zone(sketch.network())
    polygon = ca.outline_measures(np.array(wavy))
    slope = -0.3 * 0.02 * 40 * np.sin(40 * angles)
    perimeter = 2 * np.pi * np.sqrt(r**2 + slope**2).mean()
    area = math.pi * 0.09 * (1 + 0.02**2 / 2)
    assert polygon["acircularity"] == pytest.approx(
        perimeter / (2 * math.sqrt(math.pi * area)), rel=1e-4
    )
    assert polygon["acircularity"] > 1.13
    assert zone["area_mm2"] == pytest.approx(polygon["area_mm2"], rel=0.01)
    assert zone["acircularity_2um"] == pytest.approx(polygon["acircularity"], rel=0.02)
    # an outline that is followed at 10 um cuts such waves short
    assert 1.01 < zone["acircularity_10um"] < zone["acircularity_2um"] - 0.05


def test_a_ring_with_an_opening_encloses_no_zone_until_the_opening_is_closed() -> None:
    a, b = RING_AXES[0] - LINE, RING_AXES[1] - LINE
    # three pieces of the ring are missing: an opening of 7 um
    net = about_the_fovea(leave_open=3).network()
    assert ca.avascular_zone(net) == {
        "closed": False,
        "why": "the vessels about the fovea leave an opening",
    }
    closed = ca.avascular_zone(net, gap=0.02)
    assert closed["closed"] and closed["area_mm2"] == pytest.approx(math.pi * a * b, rel=0.01)
    assert closed["largest_circle_um"] == pytest.approx(2000 * b, abs=4.0)
    # an opening of 90 um is none that 20 um close
    wide = about_the_fovea(leave_open=40).network()
    assert not ca.avascular_zone(wide, gap=0.02)["closed"]
    with pytest.raises(ValueError, match="no avascular zone to measure from"):
        ca.lengths_about_the_zone(wide)
    with pytest.raises(ValueError, match="no avascular zone to measure from"):
        ca.ring_speed(wide)

    # vessels all over the centre leave no zone to find
    sketch = about_the_fovea()
    lines(sketch, 0.001, SUPERFICIAL, (-0.12, -0.12, 0.12, 0.12))
    covered = ca.avascular_zone(sketch.network())
    assert covered == {
        "closed": False,
        "why": "no place within 0.1 mm of the foveal centre is free of vessels",
    }
    # the zone of chosen vessels only: without those lines it is there again
    net = sketch.network()
    assert ca.avascular_zone(net, net.role == RING)["closed"]


def test_every_bed_has_a_zone_of_its_own() -> None:
    sketch = about_the_fovea()
    circle(sketch, 0.35, bed=INTERMEDIATE)
    # the deep bed with an opening of 16 um, which 20 um close
    circle(sketch, 0.45, bed=DEEP, leave_open=4)
    # the drawn vessels count with the superficial bed: one reaches 40 um into the ring
    sketch.drawn([(0.0, 0.5, 0.03), (0.0, 0.20, 0.03)], ARTERY, 0.01)
    zones = ca.bed_zones(sketch.network())
    assert list(zones.index) == [SUPERFICIAL, INTERMEDIATE, DEEP]
    assert zones["gap_um"].tolist() == [0.0, 0.0, 20.0]
    assert zones.loc[INTERMEDIATE, "largest_circle_um"] == pytest.approx(700 - 1.5, abs=3.0)
    assert zones.loc[DEEP, "largest_circle_um"] == pytest.approx(900 - 1.5, abs=4.0)
    assert zones.loc[INTERMEDIATE, "area_mm2"] == pytest.approx(
        math.pi * 0.34925**2, rel=0.005
    )
    assert zones.loc[INTERMEDIATE, "effective_diameter_um"] == pytest.approx(698.5, rel=0.003)
    # the largest circle beside the tip of the artery is smaller than the short axis
    assert 400 < zones.loc[SUPERFICIAL, "largest_circle_um"] < 2000 * RING_AXES[1] - 20

    alone = ca.bed_zones(about_the_fovea().network())
    assert alone.loc[SUPERFICIAL, "largest_circle_um"] == pytest.approx(
        2000 * (RING_AXES[1] - LINE), abs=3.0
    )
    assert alone.loc[[INTERMEDIATE, DEEP], "largest_circle_um"].isna().all()
    assert alone["gap_um"].tolist() == [0.0, 20.0, 20.0]

    # the bed of the nerve fibre layer counts with the superficial bed: a circle of it
    # inside the ring is the edge of the superficial zone
    sketch = about_the_fovea()
    circle(sketch, 0.2, bed=NFL_BED)
    with_the_bed_above = ca.bed_zones(sketch.network())
    assert with_the_bed_above.loc[SUPERFICIAL, "largest_circle_um"] == pytest.approx(
        400 - 1.5, abs=3.0
    )


def round_ring(ring_flow: float = math.nan, plateau_flow: float = math.nan) -> Sketch:
    """A round terminal ring of 0.3 mm with circles of capillaries about it."""
    sketch = about_the_fovea(axes=None, flow=ring_flow)
    circle(sketch, 0.36, bed=SUPERFICIAL, flow=9e-6)
    circle(sketch, 0.45, bed=INTERMEDIATE, flow=8e-6)
    circle(sketch, 0.75, bed=SUPERFICIAL, flow=plateau_flow)
    circle(sketch, 0.78, bed=INTERMEDIATE, flow=7e-6)
    return sketch


def test_the_beds_about_the_zone_are_counted_in_bands_from_its_outline() -> None:
    net = round_ring().network()
    inner = 0.3 - LINE
    bands = ca.lengths_about_the_zone(net, bands_um=((0, 45), (0, 200), (400, 600)))
    assert list(bands.index) == ["0-45", "0-200", "400-600"] and bands.index.name == "band_um"
    assert list(bands.columns) == [
        "area_mm2",
        "bed_0",
        "bed_1",
        "bed_2",
        "bed_3",
        "drawn_vessels",
    ]
    around = 2 * math.pi

    def band(lo: float, hi: float) -> float:
        return math.pi * ((inner + hi) ** 2 - (inner + lo) ** 2)

    expected = {
        "0-45": (band(0, 0.045), around * 0.3, 0.0),
        "0-200": (band(0, 0.2), around * (0.3 + 0.36), around * 0.45),
        "400-600": (band(0.4, 0.6), around * 0.75, around * 0.78),
    }
    for name, (area, superficial, intermediate) in expected.items():
        assert bands.loc[name, "area_mm2"] == pytest.approx(area, rel=0.01), name
        assert bands.loc[name, "bed_1"] == pytest.approx(superficial / area, rel=0.01), name
        assert bands.loc[name, "bed_2"] == pytest.approx(intermediate / area, rel=0.01), name
        assert bands.loc[name, ["bed_0", "bed_3", "drawn_vessels"]].tolist() == [0, 0, 0]
    assert list(ca.lengths_about_the_zone(net).index) == ["0-45", "0-200", "400-1000"]

    rings = ca.lengths_about_the_fovea(net)
    assert list(rings.index) == ["300-400", "400-800"] and rings.index.name == "ring_um"
    assert rings["area_mm2"].tolist() == pytest.approx([math.pi * 0.07, math.pi * 0.48])
    assert rings.loc["300-400", "bed_1"] == pytest.approx(
        around * 0.36 / (math.pi * 0.07), rel=1e-4
    )
    assert rings.loc["300-400", "bed_2"] == 0
    assert rings.loc["400-800", "bed_1"] == pytest.approx(
        around * 0.75 / (math.pi * 0.48), rel=1e-4
    )
    assert rings.loc["400-800", "bed_2"] == pytest.approx(
        around * 1.23 / (math.pi * 0.48), rel=1e-4
    )
    # the terminal ring is a capillary of the superficial bed
    with_the_ring = ca.lengths_about_the_fovea(net, rings_um=((200, 320),))
    assert with_the_ring.loc["200-320", "bed_1"] == pytest.approx(
        around * 0.3 / (math.pi * (0.32**2 - 0.2**2)), rel=1e-4
    )

    # a drawn vessel across the bands is counted beside the beds
    sketch = round_ring()
    sketch.drawn([(0.31, 0.0, 0.03), (0.62, 0.0, 0.03)], VEIN, 0.01)
    bands = ca.lengths_about_the_zone(sketch.network(), bands_um=((0, 200),))
    assert bands.loc["0-200", "drawn_vessels"] == pytest.approx(
        (inner + 0.2 - 0.31) / band(0, 0.2), rel=0.02
    )


def test_the_blood_of_the_ring_is_as_fast_as_that_of_the_bed_beyond() -> None:
    net = round_ring(ring_flow=3e-6, plateau_flow=5e-6).network()
    lumen = math.pi * 0.0035**2
    speed = ca.ring_speed(net)
    assert speed["ring_mm_s"] == pytest.approx(3e-6 / lumen)
    assert speed["plateau_mm_s"] == pytest.approx(5e-6 / lumen)
    assert speed["ratio"] == pytest.approx(0.6)
    # the circle at 60 um from the outline is the plateau if the plateau is put there
    near = ca.ring_speed(net, plateau_um=(30.0, 100.0))
    assert near["plateau_mm_s"] == pytest.approx(9e-6 / lumen)
    not_solved = ca.ring_speed(round_ring(plateau_flow=5e-6).network())
    assert math.isnan(not_solved["ring_mm_s"]) and math.isnan(not_solved["ratio"])
    still = ca.ring_speed(round_ring(ring_flow=3e-6, plateau_flow=0.0).network())
    assert still["plateau_mm_s"] == 0 and math.isnan(still["ratio"])
    # the plateau reaches 1 mm from the outline, into the corners of the picture about
    # the fovea: a capillary 973 um from the outline counts by its length
    sketch = round_ring(ring_flow=3e-6, plateau_flow=5e-6)
    sketch.vessel([(0.88, 0.9, 0.0673), (0.92, 0.9, 0.0673)], flow=10e-6)
    circle_length = 720 * 2 * 0.75 * math.sin(math.pi / 720)
    with_the_corner = ca.ring_speed(sketch.network())
    assert with_the_corner["plateau_mm_s"] == pytest.approx(
        (circle_length * 5e-6 + 0.04 * 10e-6) / (circle_length + 0.04) / lumen
    )
    assert ca.ring_speed(sketch.network(), plateau_um=(400.0, 900.0))[
        "plateau_mm_s"
    ] == pytest.approx(5e-6 / lumen)


def test_the_terminal_ring_is_one_closed_chain_or_it_is_said_what_it_lacks() -> None:
    net = about_the_fovea(axes=None).network()
    ring = ca.terminal_ring(net)
    assert ring == {
        "pieces": 720,
        "closed": True,
        "parts": 1,
        "open_ends": 0,
        "branches": 0,
        "length_mm": pytest.approx(720 * 2 * 0.3 * math.sin(math.pi / 720)),
        "inner_retina_um": pytest.approx(175.0, abs=1e-3),
    }
    # the inner retina is what lies between the inner surface and the outer plexiform layer
    lifted = dict(FLAT_LAYERS, z_ilm=-0.01)
    assert ca.terminal_ring(about_the_fovea(axes=None).network(lifted))[
        "inner_retina_um"
    ] == pytest.approx(185.0, abs=1e-3)
    nodes, segments = about_the_fovea(axes=None).tables()
    without_layers = ca.network(nodes, segments, about_the_fovea(axes=None).meta())
    assert math.isnan(ca.terminal_ring(without_layers)["inner_retina_um"])

    opened = ca.terminal_ring(about_the_fovea(axes=None, leave_open=1).network())
    assert (opened["closed"], opened["parts"], opened["open_ends"]) == (False, 1, 2)
    assert opened["pieces"] == 719 and opened["branches"] == 0

    sketch = about_the_fovea(axes=None, leave_open=1)
    middle = sketch.pieces.pop(300)
    in_two = ca.terminal_ring(sketch.network())
    assert (in_two["closed"], in_two["parts"], in_two["open_ends"]) == (False, 2, 4)
    assert middle[5] == RING

    sketch = about_the_fovea(axes=None)
    sketch.vessel([(0.3, 0.0, 0.0673), (0.33, 0.0, 0.0673)], role=RING, bed=SUPERFICIAL)
    branched = ca.terminal_ring(sketch.network())
    assert (branched["closed"], branched["parts"]) == (False, 1)
    assert (branched["open_ends"], branched["branches"]) == (1, 1)
    # two closed rings are no ring
    sketch = about_the_fovea(axes=None)
    circle(sketch, 0.2, role=RING)
    two = ca.terminal_ring(sketch.network())
    assert (two["closed"], two["parts"]) == (False, 2)
    assert (two["open_ends"], two["branches"]) == (0, 0)
    # nor is a ring with a bridge of its own role across it, which has no open end
    sketch = about_the_fovea(axes=None)
    sketch.vessel([(0.3, 0.0, 0.0673), (-0.3, 0.0, 0.0673)], role=RING, bed=SUPERFICIAL)
    bridged = ca.terminal_ring(sketch.network())
    assert (bridged["closed"], bridged["parts"]) == (False, 1)
    assert (bridged["open_ends"], bridged["branches"]) == (0, 2)

    assert ca.terminal_ring(a_small_network().network()) == {
        "pieces": 0,
        "closed": False,
        "parts": 0,
        "open_ends": 0,
        "branches": 0,
    }


def test_nothing_reaches_into_the_zone_that_a_network_declares() -> None:
    declared = 0.5 * 720 * 0.3**2 * math.sin(2 * math.pi / 720)
    clean = ca.declared_zone(round_ring().network())
    assert clean["declared"] is True
    assert clean["area_mm2"] == pytest.approx(declared)
    assert clean["measured_over_declared"] == pytest.approx(
        (0.3 - LINE) ** 2 / 0.09, abs=0.004
    )
    assert clean["deepest_inside_um"] < 0.01 and clean["made_inside_um"] < 0.01
    assert clean["drawn_wall_inside_um"] == 0 and clean["made_length_inside_mm"] == 0

    # the wall of a drawn vessel: its axis ends 5 um before the outline, its radius is 10
    sketch = round_ring()
    sketch.drawn([(0.0, 0.5, 0.03), (0.0, 0.305, 0.03)], ARTERY, 0.01)
    by_the_wall = ca.declared_zone(sketch.network())
    assert by_the_wall["drawn_wall_inside_um"] == pytest.approx(4.0, abs=0.1)
    assert by_the_wall["deepest_inside_um"] == by_the_wall["drawn_wall_inside_um"]
    assert by_the_wall["made_inside_um"] < 0.01
    # a capillary that ends 12 um inside it: the middle of its last part lies 11 um inside
    sketch.vessel([(0.36, 0.0, 0.0673), (0.288, 0.0, 0.0673)])
    inside = ca.declared_zone(sketch.network())
    assert inside["made_inside_um"] == pytest.approx(11.0, abs=0.1)
    assert inside["deepest_inside_um"] == inside["made_inside_um"]
    assert inside["made_length_inside_mm"] == pytest.approx(0.008, abs=0.0021)
    assert inside["drawn_wall_inside_um"] == by_the_wall["drawn_wall_inside_um"]

    assert ca.declared_zone(a_small_network().network()) == {"declared": False}
    # a declared outline round a zone that the vessels do not close has no measured area
    sketch = about_the_fovea(axes=None, leave_open=40)
    assert ca.declared_zone(sketch.network())["measured_over_declared"] is None


def test_an_outline_is_measured_as_a_polygon() -> None:
    angles = 2 * np.pi * np.arange(2880) / 2880
    for turned in (40.0, -60.0, 0.0):
        a, b = 0.3, 0.25
        cos, sin = math.cos(math.radians(turned)), math.sin(math.radians(turned))
        u, v = a * np.cos(angles), b * np.sin(angles)
        polygon = np.column_stack([0.1 + u * cos - v * sin, -0.2 + u * sin + v * cos])
        for outline in (polygon, polygon[::-1]):
            found = ca.outline_measures(outline)
            assert found["area_mm2"] == pytest.approx(math.pi * a * b, rel=1e-5)
            assert found["perimeter_mm"] == pytest.approx(
                perimeter_of_an_ellipse(a, b), rel=1e-5
            )
            assert found["acircularity"] == pytest.approx(
                perimeter_of_an_ellipse(a, b) / (2 * math.pi * math.sqrt(a * b)), rel=1e-5
            )
            assert found["axis_ratio"] == pytest.approx(1.2, rel=1e-5)
            assert found["long_axis_deg"] == pytest.approx(turned, abs=1e-3)
            assert found["effective_diameter_um"] == pytest.approx(
                2000 * math.sqrt(a * b), rel=1e-5
            )
    square = ca.outline_measures(np.array([[0.0, 0.0], [0.2, 0.0], [0.2, 0.2], [0.0, 0.2]]))
    assert square["area_mm2"] == pytest.approx(0.04) and square[
        "perimeter_mm"
    ] == pytest.approx(0.8)
    assert square["acircularity"] == pytest.approx(2 / math.sqrt(math.pi))
    assert square["axis_ratio"] == pytest.approx(1.0)

    # the outline that the layer model lays the ring of an eye on, which is not grown
    engine = plexus.parameters()
    model = layers.Layers(7, plexus.eye_anatomy(7), engine)
    outline = model.zone_outline()
    found = ca.outline_measures(outline)
    x, y = outline.T
    assert found["area_mm2"] == pytest.approx(
        0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
    )
    assert 0.05 < found["area_mm2"] < 0.8 and 1.0 < found["acircularity"] < 1.5


# ----------------------------------------------------------------------------
# beds far from the fovea, and the bed of the nerve fibre layer
# ----------------------------------------------------------------------------
def test_a_bed_is_counted_in_rings_of_distance_from_the_fovea() -> None:
    # capillaries of the intermediate bed, 20 um apart, as far as 3.2 mm from the fovea
    sketch = Sketch(centre=(-1.5, 1.5), side=3.4, margin=0.1)

    def as_far_as_the_bed_goes(y: float) -> tuple[float, float]:
        reach = math.sqrt(max(3.2**2 - y**2, 0.0))
        return max(-3.25, -reach), min(0.25, reach)

    lines(sketch, 0.02, INTERMEDIATE, (-3.25, -0.25, 0.25, 3.25), keep=as_far_as_the_bed_goes)
    net = sketch.network()
    edges = [1.0, 1.5, 2.0, 2.5, 3.0, 3.4, 3.8, 4.4, 5.0]
    table = ca.lengths_by_eccentricity(net, edges)
    # the corner of the field beyond 4.4 mm is too small to count a bed in
    assert table["from_mm"].tolist() == edges[:-2] and table["to_mm"].tolist() == edges[1:-1]
    assert list(table.columns) == [
        "from_mm",
        "to_mm",
        "area_mm2",
        "bed_0",
        "bed_1",
        "bed_2",
        "bed_3",
    ]
    fine = 0.002
    x, y = np.meshgrid(
        np.arange(-3.2 + fine / 2, 0.2, fine), np.arange(-0.2 + fine / 2, 3.2, fine)
    )
    from_fovea = np.hypot(x, y)
    for row in table.itertuples():
        in_ring = (from_fovea >= row.from_mm) & (from_fovea < row.to_mm)
        area = in_ring.sum() * fine**2
        with_bed = (in_ring & (from_fovea < 3.2)).sum() * fine**2
        assert row.area_mm2 == pytest.approx(area, rel=5e-3)
        assert row.bed_2 == pytest.approx(50.0 * with_bed / area, rel=0.02, abs=1e-9)
        assert (row.bed_0, row.bed_1, row.bed_3) == (0, 0, 0)
    assert table["bed_2"].iloc[:4].tolist() == pytest.approx([50.0] * 4, rel=0.01)
    assert 20 < table["bed_2"].iloc[4] < 30 and table["bed_2"].iloc[5:].tolist() == [0, 0]

    plateau = ca.plateau_lengths(net)
    assert plateau[INTERMEDIATE] == pytest.approx(50.0, rel=0.01)
    assert (plateau[NFL_BED], plateau[SUPERFICIAL], plateau[DEEP]) == (0, 0, 0)
    assert ca.plateau_lengths(net, ring=(2.0, 3.0))[INTERMEDIATE] == pytest.approx(
        50.0, rel=0.01
    )
    # of the quarter below the fovea the network holds a strip and no more
    with pytest.raises(
        ValueError,
        match=r"quarter of the ring from 1 to 2.5 mm about the fovea towards \(-1, -1\) "
        "does not lie in what the network holds",
    ):
        ca.plateau_lengths(net, quadrant=(-1, -1))

    middles = (table["from_mm"] + table["to_mm"]) / 2
    share = table["bed_2"] / plateau[INTERMEDIATE]
    where = ca.falls_below(middles, share, 0.26)
    assert 3.2 < where < 3.6
    assert where == pytest.approx(np.interp(0.26, [0.0, share.iloc[4]], [3.6, 3.2]))


def test_a_profile_falls_below_a_level_between_two_rings() -> None:
    eccentricity = [5.0, 6.0, 7.0, 8.0]
    assert ca.falls_below(eccentricity, [1.0, 0.8, 0.2, 0.05], 0.26) == pytest.approx(6.9)
    assert ca.falls_below(eccentricity, [1.0, 0.8, 0.2, 0.05], 0.10) == pytest.approx(
        7 + 2 / 3
    )
    assert ca.falls_below(eccentricity, [1.0, 0.8, 0.2, 0.05], 0.01) is None
    assert ca.falls_below(eccentricity, [0.2, 0.8, 0.2, 0.05], 0.26) == 5.0
    # the first time counts, whatever the profile does afterwards
    assert ca.falls_below(eccentricity, [1.0, 0.2, 0.9, 0.05], 0.26) == pytest.approx(5.925)


DISC = (4.5, 0.4)
DISC_RADIUS = 0.9


def about_the_nerve_head() -> Sketch:
    """Radial capillaries of the nerve fibre layer, one for every degree about the disc,
    from 0.5 to 2 mm from its centre; every tenth lies below the layer."""
    sketch = Sketch(centre=DISC, side=4.4, margin=0.1)
    for k in range(360):
        angle = math.radians(k + 0.25)
        depth = 0.040 if k % 10 == 0 else 0.020
        sketch.vessel(
            [
                (DISC[0] + r * math.cos(angle), DISC[1] + r * math.sin(angle), depth)
                for r in (0.5, 0.8, 1.1, 1.4, 1.7, 2.0)
            ],
            role=RADIAL,
            pieces=10,
        )
    return sketch


def test_the_bed_of_the_nerve_fibre_layer_is_measured_about_the_disc() -> None:
    whole = about_the_nerve_head()
    bed = ca.nerve_fibre_bed(whole.network())
    assert list(bed["spacing_um"]) == ["0.25", "0.5", "0.75", "1"]
    for name, beyond in zip(bed["spacing_um"], (0.25, 0.5, 0.75, 1.0)):
        around = 2 * math.pi * (DISC_RADIUS + beyond)
        assert bed["spacing_um"][name] == pytest.approx(1000 * around / 360), name
    assert bed["below_the_layer"] == pytest.approx(0.1)
    assert bed["on_the_head"] == pytest.approx(
        360 * 0.4 / (math.pi * DISC_RADIUS**2), rel=5e-3
    )
    assert bed["length_mm"] == pytest.approx(360 * 1.5)
    # where no capillary crosses a circle, the bed has no spacing there
    assert ca.nerve_fibre_bed(whole.network(), beyond=(1.5, 3.0))["spacing_um"] == {
        "1.5": None,
        "3": None,
    }

    # a field that holds a part of the disc and of the circles finds the same spacing
    part = whole.cut_out((5.7, 0.4), 2.0, 0.1)
    in_part = ca.nerve_fibre_bed(part.network())
    for name, spacing in bed["spacing_um"].items():
        assert in_part["spacing_um"][name] == pytest.approx(spacing, rel=0.1), name
    # of the disc it holds the part beside its middle, where the capillaries stand closer
    fine = 0.002
    x, y = np.meshgrid(
        np.arange(4.7 + fine / 2, 6.7, fine), np.arange(-0.6 + fine / 2, 1.4, fine)
    )
    from_centre = np.hypot(x - DISC[0], y - DISC[1])
    on_disc = from_centre < DISC_RADIUS
    per_area = 360 / (2 * np.pi * from_centre[on_disc & (from_centre >= 0.5)])
    assert in_part["on_the_head"] == pytest.approx(per_area.sum() / on_disc.sum(), rel=0.02)
    assert in_part["length_mm"] < 0.4 * bed["length_mm"]
    nodes, segments = part.tables()
    assert math.isnan(
        ca.nerve_fibre_bed(ca.network(nodes, segments, part.meta()))["below_the_layer"]
    )
    # and one that does not hold the disc has no nerve head to count on
    away = whole.cut_out((6.2, 0.4), 0.8, 0.1)
    assert ca.nerve_fibre_bed(away.network())["on_the_head"] is None


def test_capillaries_of_any_bed_count_on_the_nerve_head() -> None:
    # sixteen capillaries of the superficial bed, each 1 mm long, on the disc
    sketch = Sketch(centre=DISC, side=2.0, margin=0.1)
    lines(sketch, 0.05, SUPERFICIAL, (4.0, 0.0, 5.0, 0.8))
    found = ca.nerve_fibre_bed(sketch.network())
    assert found["on_the_head"] == pytest.approx(16.0 / (math.pi * DISC_RADIUS**2), rel=5e-3)
    assert found["length_mm"] == 0 and math.isnan(found["below_the_layer"])
    assert set(found["spacing_um"].values()) == {None}


# ----------------------------------------------------------------------------
# blood followed through a network
# ----------------------------------------------------------------------------
Q = 1e-6
ON_TOP = 0.030


def node_at(net: ca.Network, x: float, y: float, depth: float | None = None) -> int:
    """The node of a network at a place."""
    there = np.isclose(net.x, x, atol=1e-9) & np.isclose(net.y, y, atol=1e-9)
    if depth is not None:
        there &= np.isclose(net.depth, depth, atol=1e-9)
    (node,) = np.flatnonzero(there)
    return int(node)


def diamond() -> Sketch:
    """An artery; from its end two ways to one node of the deep bed, through the
    intermediate bed with three parts of the blood and through the superficial bed with
    one; a deep capillary; a venule between beds that takes its blood up; a vein."""
    sketch = Sketch(side=1.0, margin=0.1)
    middle, deep = BED_DEPTH[INTERMEDIATE], BED_DEPTH[DEEP]
    sketch.drawn([(0.0, 0.0, ON_TOP), (0.1, 0.0, ON_TOP)], ARTERY, 0.01, flow=4 * Q)
    sketch.vessel(
        [(0.1, 0.0, ON_TOP), (0.15, 0.05, middle)], role=ARTERIOLE_BETWEEN, flow=3 * Q
    )
    sketch.vessel([(0.15, 0.05, middle), (0.2, 0.0, deep)], bed=INTERMEDIATE, flow=3 * Q)
    sketch.vessel([(0.1, 0.0, ON_TOP), (0.15, -0.05, 0.06)], bed=SUPERFICIAL, flow=1 * Q)
    sketch.vessel([(0.15, -0.05, 0.06), (0.2, 0.0, deep)], role=BETWEEN, flow=1 * Q)
    sketch.vessel([(0.2, 0.0, deep), (0.3, 0.0, deep)], bed=DEEP, flow=4 * Q)
    sketch.vessel(
        [(0.3, 0.0, deep), (0.3, 0.02, ON_TOP)],
        role=VENULE_BETWEEN,
        radius=0.009,
        flow=4 * Q,
    )
    sketch.drawn([(0.4, 0.02, ON_TOP), (0.3, 0.02, ON_TOP)], VEIN, 0.012, flow=-4 * Q)
    return sketch


def test_blood_is_followed_along_the_flow_and_mixed_where_it_meets() -> None:
    net = diamond().network()
    d = ca._direct(net)
    assert len(d.in_circuit) == 0 and len(d.piece) == net.piece_count
    assert np.allclose(d.q, np.abs(net.flow[d.piece]))
    # every edge runs from its upstream node to its downstream node
    start, joined, end = (
        node_at(net, 0.0, 0.0),
        node_at(net, 0.2, 0.0),
        node_at(net, 0.4, 0.02),
    )
    assert start in d.tail and start not in d.head and end in d.head and end not in d.tail
    through_the_intermediate_bed = (net.bed == INTERMEDIATE) & net.made
    share = ca._passed(net, d, through_the_intermediate_bed, None, None)
    assert share[joined] == pytest.approx(0.75) and share[end] == pytest.approx(0.75)
    assert share[node_at(net, 0.1, 0.0)] == 0
    # since the deep bed, none of it has
    last = ca._passed(net, d, through_the_intermediate_bed, net.bed == DEEP, None)
    assert last[joined] == pytest.approx(0.75) and last[end] == 0

    # the mean way of the blood through thin vessels to the node where it meets
    thin = net.diameter_um[d.piece] <= 8.5
    way = ca._propagate(
        net, d, np.where(thin, net.length_in_space[d.piece], 0.0), thin.astype(float)
    )
    by_two = math.dist((0.1, 0.0, ON_TOP), (0.15, 0.05, 0.1153)) + math.dist(
        (0.15, 0.05, 0.1153), (0.2, 0.0, 0.1573)
    )
    by_one = math.dist((0.1, 0.0, ON_TOP), (0.15, -0.05, 0.06)) + math.dist(
        (0.15, -0.05, 0.06), (0.2, 0.0, 0.1573)
    )
    assert way[joined] == pytest.approx(0.75 * by_two + 0.25 * by_one)


def test_blood_that_enters_from_outside_is_mixed_in() -> None:
    # two streams join: one part through a marked capillary, three that enter beside it
    sketch = Sketch(side=1.0, margin=0.1)
    depth = BED_DEPTH[SUPERFICIAL]
    sketch.vessel([(0.0, 0.0, depth), (0.1, 0.0, depth)], bed=INTERMEDIATE, flow=1 * Q)
    sketch.vessel([(0.1, 0.1, depth), (0.1, 0.0, depth)], flow=3 * Q)
    sketch.vessel([(0.1, 0.0, depth), (0.2, 0.0, depth)], flow=4 * Q)
    net = sketch.network()
    d = ca._direct(net)
    one, three, end = node_at(net, 0.0, 0.0), node_at(net, 0.1, 0.1), node_at(net, 0.2, 0.0)
    entering = ca._entering(net, d)
    assert entering[one] == pytest.approx(1 * Q) and entering[three] == pytest.approx(3 * Q)
    assert entering[end] == 0 and entering[node_at(net, 0.1, 0.0)] == 0
    marked = net.bed == INTERMEDIATE
    assert ca._passed(net, d, marked, None, entering)[end] == pytest.approx(0.25)
    came_in_at_three = np.zeros(net.node_count)
    came_in_at_three[three] = 1.0
    carried = ca._propagate(net, d, np.zeros(3), np.ones(3), entering, came_in_at_three)
    assert carried[end] == pytest.approx(0.75)
    # only the chosen pieces are followed, and a piece without flow is none
    assert len(ca._direct(net, marked).piece) == 1
    sketch.vessel([(0.2, 0.0, depth), (0.3, 0.0, depth)], flow=0.0)
    sketch.vessel([(0.2, 0.0, depth), (0.2, 0.1, depth)])
    assert len(ca._direct(sketch.network()).piece) == 3

    # blood that enters at a node to which blood also flows is mixed with it: one part
    # through a marked capillary, and three that enter where it ends
    chain = Sketch(side=1.0, margin=0.1)
    chain.vessel([(0.0, 0.0, depth), (0.1, 0.0, depth)], bed=INTERMEDIATE, flow=1 * Q)
    chain.vessel([(0.1, 0.0, depth), (0.2, 0.0, depth)], flow=4 * Q)
    net = chain.network()
    d = ca._direct(net)
    entering = ca._entering(net, d)
    assert entering[node_at(net, 0.1, 0.0)] == pytest.approx(3 * Q)
    share = ca._passed(net, d, net.bed == INTERMEDIATE, None, entering)
    assert share[node_at(net, 0.2, 0.0)] == pytest.approx(0.25)
    # blood that has passed two marked capillaries has passed one: the share is no more
    chain = Sketch(side=1.0, margin=0.1)
    chain.vessel([(0.0, 0.0, depth), (0.1, 0.0, depth)], bed=INTERMEDIATE, flow=1 * Q)
    chain.vessel([(0.1, 0.0, depth), (0.2, 0.0, depth)], bed=INTERMEDIATE, flow=1 * Q)
    chain.vessel([(0.2, 0.0, depth), (0.3, 0.0, depth)], flow=1 * Q)
    net = chain.network()
    share = ca._passed(net, ca._direct(net), net.bed == INTERMEDIATE, None, None)
    assert share[node_at(net, 0.2, 0.0)] == 1.0 and share[node_at(net, 0.3, 0.0)] == 1.0


def test_a_closed_circuit_of_flow_is_found() -> None:
    sketch = Sketch(side=1.0, margin=0.1)
    depth = BED_DEPTH[SUPERFICIAL]
    corners = [(0.0, 0.0, depth), (0.1, 0.0, depth), (0.1, 0.1, depth), (0.0, 0.1, depth)]
    for first, second in zip(corners, corners[1:] + corners[:1]):
        sketch.vessel([first, second], flow=1 * Q)
    sketch.vessel([(0.1, 0.1, depth), (0.2, 0.2, depth)], flow=1 * Q)
    net = sketch.network()
    d = ca._direct(net)
    # the four nodes of the circuit, and the one behind it
    assert len(d.in_circuit) == 5 and d.levels == []
    # what is asked of such a network is answered all the same
    assert ca.deep_bed_inflow(net)["entering"] == 0


# ----------------------------------------------------------------------------
# how the beds hang on the drawn vessels
# ----------------------------------------------------------------------------
def test_a_tip_without_a_root_nearby_is_bare() -> None:
    sketch = Sketch(side=1.0, margin=0.1)
    d, twig = ON_TOP, {"radius": 0.006, "role": STEM}
    sketch.drawn([(-0.3, 0.0, d), (-0.1, 0.0, d), (0.1, 0.0, d), (0.3, 0.0, d)], ARTERY, 0.02)
    # a twig with a root at its tip
    sketch.drawn([(-0.1, 0.0, d), (-0.1, 0.1, d)], ARTERY, **twig)
    sketch.vessel([(-0.1, 0.1, d), (-0.1, 0.13, 0.06)], role=ARTERIOLE)
    # one with a root 20 um before its tip
    sketch.drawn([(0.1, 0.0, d), (0.1, 0.08, d), (0.1, 0.1, d)], ARTERY, **twig)
    sketch.vessel([(0.1, 0.08, d), (0.13, 0.08, 0.06)], role=ARTERIOLE)
    # one whose nearest root lies 50 um before its tip
    sketch.drawn([(0.3, 0.0, d), (0.3, 0.05, d), (0.3, 0.1, d)], ARTERY, **twig)
    sketch.vessel([(0.3, 0.05, d), (0.33, 0.05, 0.06)], role=ARTERIOLE)
    # and one that ends in the margin, where nothing is counted
    sketch.drawn([(0.3, 0.0, d), (0.56, 0.0, d)], ARTERY, **twig)
    # a vein with a twig that a venule drains at its tip, and with a bare end
    sketch.drawn([(-0.3, -0.2, d), (0.0, -0.2, d), (0.2, -0.2, d)], VEIN, 0.02)
    sketch.drawn([(0.0, -0.2, d), (0.0, -0.3, d)], VEIN, **twig)
    sketch.vessel([(0.03, -0.33, 0.06), (0.0, -0.3, d)], role=VENULE)
    # a capillary that passes 14 um from the bare end and does not hang on the vein
    sketch.vessel([(0.21, -0.21, 0.06), (0.25, -0.25, 0.06)])
    net = sketch.network()
    assert ca.bare_tips(net) == {
        "tips": 5.0,
        "bare": 2.0,
        "share_bare": pytest.approx(0.4),
        "arterial_tips": 3.0,
        "arterial_bare": 1.0,
        "arterial_share_bare": pytest.approx(1 / 3),
        "venous_tips": 2.0,
        "venous_bare": 1.0,
        "venous_share_bare": pytest.approx(0.5),
    }
    farther = ca.bare_tips(net, reach=0.06)
    assert (farther["arterial_bare"], farther["venous_bare"]) == (0, 1)
    nearer = ca.bare_tips(net, reach=0.01)
    assert (nearer["arterial_bare"], nearer["venous_bare"]) == (2, 1)

    without_roots = Sketch(side=1.0, margin=0.1)
    without_roots.drawn([(-0.3, 0.0, d), (0.3, 0.0, d)], ARTERY, 0.02)
    without_roots.vessel([(0.0, 0.1, 0.06), (0.1, 0.1, 0.06)])
    alone = ca.bare_tips(without_roots.network())
    assert (alone["tips"], alone["bare"], alone["share_bare"]) == (1, 1, 1)
    assert alone["venous_tips"] == 0 and math.isnan(alone["venous_share_bare"])


def junction_of(sketch: Sketch, x: float, y: float, bed: int) -> Point:
    """A junction of a bed: two of its capillaries leave the place."""
    depth = BED_DEPTH[bed]
    sketch.vessel([(x, y, depth), (x - 0.03, y + 0.03, depth)], bed=bed)
    sketch.vessel([(x, y, depth), (x + 0.03, y + 0.03, depth)], bed=bed)
    return (x, y, depth)


def test_a_pathway_is_named_by_the_first_bed_that_its_blood_meets() -> None:
    sketch = Sketch(side=1.0, margin=0.1)
    d = ON_TOP
    along = [-0.4, -0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3, 0.4, 0.56]
    sketch.drawn([(x, 0.0, d) for x in along], ARTERY, 0.02)
    down = ARTERIOLE_BETWEEN
    # 0: an arteriole of the superficial bed, to a junction of that bed
    sketch.vessel(
        [(-0.3, 0.0, d), junction_of(sketch, -0.3, -0.05, SUPERFICIAL)], role=ARTERIOLE
    )
    # 1: an arteriole between beds to the intermediate bed
    sketch.vessel(
        [(-0.2, 0.0, d), junction_of(sketch, -0.2, -0.05, INTERMEDIATE)],
        role=down,
        pathway=1,
    )
    # 2: an arteriole between beds that goes on in two arterioles of the deep bed, each as
    # far as a junction of that bed: an arteriole of a bed is a way, and no bed that is met
    foot = (-0.1, 0.05, BED_DEPTH[DEEP])
    sketch.vessel([(-0.1, 0.0, d), foot], role=down, pathway=2)
    for x in (-0.13, -0.07):
        sketch.vessel(
            [foot, junction_of(sketch, x, 0.08, DEEP)], role=ARTERIOLE, bed=DEEP, pathway=2
        )
    # 3: one arteriole to the superficial and one to the intermediate bed
    sketch.vessel(
        [(0.0, 0.0, d), junction_of(sketch, 0.0, 0.05, SUPERFICIAL)],
        role=ARTERIOLE,
        pathway=3,
    )
    sketch.vessel(
        [(0.1, 0.0, d), junction_of(sketch, 0.1, 0.05, INTERMEDIATE)], role=down, pathway=3
    )
    # 4: an arteriole that reaches no bed
    sketch.vessel([(0.2, 0.0, d), (0.2, 0.05, 0.06)], role=ARTERIOLE, pathway=4)
    # 5: an arteriole between beds that passes a capillary of the superficial bed on its
    # way down
    passed = (0.3, 0.03, 0.05)
    sketch.vessel([(0.3, 0.0, d), passed], role=down, pathway=5)
    sketch.vessel([passed, (0.33, 0.03, BED_DEPTH[SUPERFICIAL])], bed=SUPERFICIAL)
    sketch.vessel(
        [passed, junction_of(sketch, 0.3, 0.07, INTERMEDIATE)], role=down, pathway=5
    )
    # 6: the same without that capillary, to the other side of the artery
    passed = (0.4, -0.03, 0.05)
    sketch.vessel([(0.4, 0.0, d), passed], role=down, pathway=6)
    sketch.vessel(
        [passed, junction_of(sketch, 0.4, -0.07, INTERMEDIATE)], role=down, pathway=6
    )
    # 7: one that leaves the artery in the margin, which is not counted
    sketch.vessel(
        [(0.56, 0.0, d), junction_of(sketch, 0.56, 0.05, SUPERFICIAL)],
        role=ARTERIOLE,
        pathway=7,
    )
    # 8 to 11: two arterioles of two pathways leave the artery at one place, a short one to
    # the superficial and a long one to the intermediate bed: no way leads through the
    # place where they leave, so each meets its own bed first
    for x, side, numbers in ((-0.4, -1, (8, 9)), (0.2, 1, (10, 11))):
        near = junction_of(sketch, x, side * 0.03, SUPERFICIAL)
        far = junction_of(sketch, x, side * 0.09, INTERMEDIATE)
        sketch.vessel([(x, 0.0, d), near], role=ARTERIOLE, pathway=numbers[0])
        sketch.vessel([(x, 0.0, d), far], role=down, pathway=numbers[1])
    # an arteriole that belongs to no pathway, the tie of a bare end to the bed, is not
    # one of them
    sketch.vessel(
        [(-0.3, 0.0, d), junction_of(sketch, -0.3, 0.05, SUPERFICIAL)],
        role=ARTERIOLE,
        pathway=-1,
    )
    found = ca.first_beds(sketch.network())
    assert found == {
        "pathways": 11,
        "connections": 12,
        "counts": {"superficial": 5, "intermediate": 4, "deep": 1, "nowhere": 1},
        "superficial": pytest.approx(5 / 10),
        "intermediate": pytest.approx(4 / 10),
        "deep": pytest.approx(1 / 10),
    }
    nothing = ca.first_beds(a_small_network().network())
    assert nothing["pathways"] == 1 and nothing["counts"]["superficial"] == 1
    none = ca.first_beds(diamond().cut_out((0.3, 0.0), 0.1, 0.02).network(valid=False))
    assert none["pathways"] == 0 and math.isnan(none["superficial"])


def test_the_first_bed_of_a_pathway_is_the_nearest_by_the_length_of_the_way() -> None:
    sketch = Sketch(side=1.0, margin=0.1)
    d = ON_TOP
    sketch.drawn([(-0.2, 0.0, d), (0.0, 0.0, d), (0.2, 0.0, d)], ARTERY, 0.02)
    fork = (0.0, 0.01, 0.05)
    sketch.vessel([(0.0, 0.0, d), fork], role=ARTERIOLE_BETWEEN)
    # 35 um to the superficial bed in three pieces, 120 um to the intermediate bed in one
    sketch.vessel(
        [fork, junction_of(sketch, 0.03, 0.01, SUPERFICIAL)], role=ARTERIOLE_BETWEEN, pieces=3
    )
    sketch.vessel(
        [fork, junction_of(sketch, 0.0, 0.11, INTERMEDIATE)], role=ARTERIOLE_BETWEEN
    )
    found = ca.first_beds(sketch.network())
    assert found["counts"] == {"superficial": 1, "intermediate": 0, "deep": 0, "nowhere": 0}
    assert (found["pathways"], found["connections"]) == (1, 1)


def deep_bed(of_the_last_capillary: float = 4 * Q) -> Sketch:
    """A deep bed of two capillaries in a row: an arteriole between beds brings three
    parts of blood to the first, a capillary from the intermediate bed one part to the
    second."""
    sketch = Sketch(side=1.0, margin=0.1)
    d, deep = ON_TOP, BED_DEPTH[DEEP]
    first, second, third = (0.0, 0.05, deep), (0.1, 0.05, deep), (0.2, 0.05, deep)
    above = (0.2, 0.02, BED_DEPTH[INTERMEDIATE])
    sketch.drawn(
        [(-0.2, 0.0, d), (0.0, 0.0, d), (0.2, 0.0, d)], ARTERY, 0.02, flow=[4 * Q, Q]
    )
    sketch.vessel([(0.0, 0.0, d), first], role=ARTERIOLE_BETWEEN, flow=3 * Q)
    sketch.vessel([(0.2, 0.0, d), above], role=ARTERIOLE_BETWEEN, flow=1 * Q)
    sketch.vessel([above, second], role=BETWEEN, flow=1 * Q)
    sketch.vessel([first, second], bed=DEEP, flow=3 * Q)
    sketch.vessel([second, third], bed=DEEP, flow=of_the_last_capillary)
    sketch.vessel(
        [third, (0.2, 0.1, d)],
        role=VENULE_BETWEEN,
        radius=0.009,
        flow=of_the_last_capillary,
    )
    sketch.drawn([(0.4, 0.1, d), (0.2, 0.1, d)], VEIN, 0.02, flow=-of_the_last_capillary)
    return sketch


def test_the_deep_bed_is_fed_through_arterioles_between_beds_or_it_shows() -> None:
    fed = ca.deep_bed_inflow(deep_bed().network())
    assert fed == {
        "entering": pytest.approx(4 * Q),
        "appearing": 0.0,
        "through_arterioles_between_beds": pytest.approx(0.75),
        "not_through_arterioles_between_beds": pytest.approx(0.25),
    }
    # with a part of blood that appears at the second junction, where none is brought
    leaking = ca.deep_bed_inflow(deep_bed(5 * Q).network())
    assert leaking["appearing"] == pytest.approx(1 * Q)
    assert leaking["entering"] == pytest.approx(3 * Q + 1 * Q * 5 / 4)
    assert leaking["through_arterioles_between_beds"] == pytest.approx(3 / 4.25)
    assert leaking["not_through_arterioles_between_beds"] == pytest.approx(1 - 3 / 5.25)
    without = ca.deep_bed_inflow(a_small_network().network())
    assert without["entering"] == 0
    assert math.isnan(without["through_arterioles_between_beds"])
    assert math.isnan(without["not_through_arterioles_between_beds"])


def test_collecting_venules_are_counted_where_blood_leaves_the_deep_bed() -> None:
    sketch = Sketch(side=3.0, margin=0.1)
    deep = BED_DEPTH[DEEP]

    def drained(
        x: float,
        y: float,
        lumen_um: float,
        role: int = VENULE_BETWEEN,
        flow: float = Q,
        gathering: int = COLLECTING,
    ) -> None:
        """A vessel of the deep bed that brings its blood to a place, a collecting venule
        of that bed unless it is given another role, and a vein that takes the blood up
        from there, a venule between beds unless it is given another."""
        sketch.vessel(
            [(x - 0.05, y, deep), (x, y, deep)], role=gathering, bed=DEEP, flow=flow
        )
        sketch.vessel(
            [(x, y, deep), (x, y + 0.02, 0.07)], role=role, radius=lumen_um / 2000, flow=flow
        )

    # three in the ring of 0.5 to 1.4 mm about the fovea, and one inside it
    drained(1.0, 0.0, 18.0)
    drained(0.0, 1.0, 18.0)
    drained(-0.9, -0.3, 20.0)
    drained(0.2, 0.2, 16.0)
    # a venule of 8 um is no collecting venule, whatever its role says
    drained(0.0, -1.0, 8.0)
    # nor is one through which blood runs into the deep bed
    drained(-1.0, 0.5, 18.0, flow=-Q)
    # a vein of another role that drains the deep bed is one, outside the ring here
    drained(1.0, 1.0, 12.0, role=VENULE)
    # and so is one to whose foot a capillary of the deep bed brings the blood, where no
    # vessel has the role of a collecting venule
    drained(-1.1, -1.1, 18.0, gathering=CAPILLARY)
    net = sketch.network()
    ring = math.pi * (1.4**2 - 0.5**2)
    found = ca.collecting_venules(net)
    lumens = [18.0, 18.0, 20.0, 16.0, 12.0, 18.0]
    assert found == {
        "feet": 6.0,
        "per_mm2": pytest.approx(3 / ring),
        "lumen_um": pytest.approx(np.mean(lumens)),
        "lumen_sd_um": pytest.approx(np.std(lumens)),
        # where a collecting venule of the deep bed meets a venule between beds
        "labelled": 6.0,
    }
    # a vein of the least lumen is one of them
    assert ca.collecting_venules(net, least_lumen_um=12.0)["feet"] == 6
    assert ca.collecting_venules(net, least_lumen_um=12.5)["feet"] == 5
    thin_ones_too = ca.collecting_venules(net, least_lumen_um=5.0)
    assert thin_ones_too["feet"] == 7 and thin_ones_too["per_mm2"] == pytest.approx(4 / ring)
    inner = ca.collecting_venules(net, ring=(0.0, 0.5))
    assert inner["per_mm2"] == pytest.approx(1 / (math.pi * 0.25))
    none = ca.collecting_venules(a_small_network().network())
    assert none["feet"] == 0 and none["labelled"] == 0 and math.isnan(none["lumen_um"])
    # asked without a least lumen, a vein of 10 um or more is one: 11 um, and not 9
    sketch = Sketch(side=3.0, margin=0.1)
    drained(1.0, 0.0, 11.0)
    drained(0.0, 1.0, 9.0)
    assert ca.collecting_venules(sketch.network())["feet"] == 1
    # a field that does not hold the ring cannot say how many there are per area of it
    sketch = Sketch(centre=(1.0, 0.0), side=0.6, margin=0.1)
    drained(1.0, 0.0, 18.0)
    beside = ca.collecting_venules(sketch.network())
    assert beside["feet"] == 1 and beside["lumen_um"] == pytest.approx(18.0)
    assert math.isnan(beside["per_mm2"]) and math.isnan(none["per_mm2"])


def test_pathways_are_the_thin_parts_that_leave_a_wide_vessel() -> None:
    sketch = Sketch(side=3.0, margin=0.1)
    d = ON_TOP
    thin = {"radius": 0.006, "role": STEM}
    places = [-0.6, -0.4, -0.2, 0.0, 0.2, 0.4, 0.6]
    # an artery of 30 um, 1 mm above the fovea, with four stems and a kept twig
    sketch.drawn([(x, 1.0, d) for x in places], ARTERY, 0.015)
    for number, x in enumerate((-0.4, -0.2, 0.0, 0.2)):
        sketch.drawn([(x, 1.0, d), (x, 1.05, d), (x, 1.1, d)], ARTERY, pathway=number, **thin)
    sketch.drawn([(0.4, 1.0, d), (0.4, 1.1, d)], ARTERY, 0.0075)
    # three of the five have a vessel of the beds on them; a vessel that hangs on the
    # wide artery where a thin part leaves is not on that part
    sketch.vessel([(-0.4, 1.05, d), (-0.43, 1.05, 0.06)], role=ARTERIOLE, pathway=0)
    sketch.vessel([(-0.2, 1.1, d), (-0.2, 1.13, 0.06)], role=ARTERIOLE, pathway=1)
    sketch.vessel([(0.4, 1.1, d), (0.4, 1.13, 0.06)], role=ARTERIOLE, pathway=9)
    sketch.vessel([(0.0, 1.0, d), (0.02, 0.97, 0.06)], role=ARTERIOLE, pathway=8)
    # a thin part that leaves its artery inside the ring of 0.5 mm is not counted
    sketch.drawn([(-0.2, 0.3, d), (0.0, 0.3, d), (0.2, 0.3, d)], ARTERY, 0.015)
    sketch.drawn([(0.0, 0.3, d), (0.0, 0.35, d)], ARTERY, pathway=4, **thin)
    sketch.vessel([(0.0, 0.35, d), (0.0, 0.38, 0.06)], role=ARTERIOLE, pathway=4)

    # a vein of 30 um below the fovea with five thin venules
    sketch.drawn([(x, -1.0, d) for x in places[::-1]], VEIN, 0.015)
    upper, deep = BED_DEPTH[SUPERFICIAL], BED_DEPTH[DEEP]

    def venule(number: int, x: float) -> Point:
        sketch.drawn([(x, -1.0, d), (x, -1.1, d)], VEIN, 0.007, role=STEM, pathway=number)
        return (x, -1.1, d)

    # 10: drained by a venule between beds that takes up the blood of the deep bed
    foot = (-0.4, -1.15, deep)
    sketch.vessel([(-0.45, -1.15, deep), foot], bed=DEEP, flow=Q)
    sketch.vessel(
        [foot, venule(10, -0.4)], role=VENULE_BETWEEN, radius=0.009, flow=Q, pathway=10
    )
    # 11: by a venule of the superficial bed
    foot = (-0.2, -1.15, upper)
    sketch.vessel([(-0.25, -1.15, upper), foot], bed=SUPERFICIAL, flow=Q)
    sketch.vessel([foot, venule(11, -0.2)], role=VENULE, flow=Q, pathway=11)
    # 12 and 13: by a venule that gathers one part of deep blood in ten, and one in fifty
    for number, x, of_upper in ((12, 0.0, 9), (13, 0.2, 49)):
        foot = (x, -1.15, 0.1)
        sketch.vessel([(x - 0.05, -1.15, deep), foot], bed=DEEP, flow=Q)
        sketch.vessel([(x + 0.05, -1.15, upper), foot], bed=SUPERFICIAL, flow=of_upper * Q)
        sketch.vessel(
            [foot, venule(number, x)],
            role=VENULE_BETWEEN,
            radius=0.006,
            flow=(1 + of_upper) * Q,
            pathway=number,
        )
    # 14: a venule on which nothing hangs
    venule(14, 0.4)
    found = ca.pathways(sketch.network())
    ring = math.pi * (1.4**2 - 0.5**2)
    assert found["feeding"] == {
        "pathways": 5.0,
        "per_mm2": pytest.approx(5 / ring),
        "attached": 3.0,
        "attached_per_mm2": pytest.approx(3 / ring),
    }
    assert found["draining"] == {
        "pathways": 5.0,
        "per_mm2": pytest.approx(5 / ring),
        "attached": 4.0,
        "attached_per_mm2": pytest.approx(4 / ring),
        "with_blood_of_the_deep_bed": pytest.approx(0.5),
    }
    # with the threshold at 13 um only the vessels of 12 um are thin, and the venules are not
    narrow = ca.pathways(sketch.network(), threshold_um=13.0)
    assert narrow["feeding"]["pathways"] == 4 and narrow["feeding"]["attached"] == 2
    assert narrow["draining"]["pathways"] == 0
    assert math.isnan(narrow["draining"]["with_blood_of_the_deep_bed"])
    # in a ring about the fovea that holds the lower artery, its thin part counts
    inner = ca.pathways(sketch.network(), ring=(0.2, 0.5))
    assert inner["feeding"]["pathways"] == 1 and inner["feeding"]["attached"] == 1
    # a vessel of exactly the threshold is not thinner than it
    sketch = Sketch(side=3.0, margin=0.1)
    sketch.drawn([(x, 1.0, d) for x in (-0.2, 0.0, 0.2)], ARTERY, 0.015)
    sketch.drawn([(0.0, 1.0, d), (0.0, 1.1, d)], ARTERY, 0.010, role=STEM)
    net = sketch.network()
    assert net.diameter_um.min() == 20.0
    assert ca.pathways(net)["feeding"]["pathways"] == 0
    assert ca.pathways(net, threshold_um=20.5)["feeding"]["pathways"] == 1


# ----------------------------------------------------------------------------
# flow
# ----------------------------------------------------------------------------
def supplied(
    of_the_artery: Sequence[float] = (5.0, 3.0),
    of_the_vein: Sequence[float] = (5.0, 3.0),
    first_capillary: float = 1.5,
    first_tie: float = 2.0,
    last_venule: float = 3.0,
    roots_below: float | None = None,
) -> Sketch:
    """An artery that gives two parts of blood to one bed and three to another, and a
    vein that takes them up; the flows in units of 1e-6 mm^3/s."""
    sketch = Sketch(side=1.0, margin=0.1)
    d, bed = ON_TOP, BED_DEPTH[SUPERFICIAL]
    sketch.drawn(
        [(-0.3, 0.2, d), (-0.1, 0.2, d), (0.1, 0.2, d)],
        ARTERY,
        0.02,
        flow=[Q * flow for flow in of_the_artery],
    )
    sketch.vessel([(-0.1, 0.2, d), (-0.1, 0.1, bed)], role=ARTERIOLE, flow=first_tie * Q)
    sketch.vessel([(0.1, 0.2, d), (0.1, 0.1, bed)], role=ARTERIOLE, flow=3 * Q, pathway=1)
    sketch.vessel(
        [(-0.1, 0.1, bed), (-0.13, 0.05, bed), (-0.1, 0.0, bed)], flow=first_capillary * Q
    )
    sketch.vessel([(-0.1, 0.1, bed), (-0.07, 0.05, bed), (-0.1, 0.0, bed)], flow=0.5 * Q)
    sketch.vessel([(0.1, 0.1, bed), (0.1, 0.0, bed)], flow=3 * Q)
    sketch.vessel([(-0.1, 0.0, bed), (-0.1, -0.1, d)], role=VENULE, flow=2 * Q)
    sketch.vessel(
        [(0.1, 0.0, bed), (0.1, -0.1, d)], role=VENULE, flow=last_venule * Q, pathway=1
    )
    sketch.drawn(
        [(-0.3, -0.1, d), (-0.1, -0.1, d), (0.1, -0.1, d)],
        VEIN,
        0.02,
        flow=[-Q * flow for flow in of_the_vein],
    )
    for place, pressure in (
        ((-0.3, 0.2, d), 60.0),
        ((-0.1, 0.2, d), 40.0),
        ((0.1, 0.2, d), 44.0),
        ((-0.1, -0.1, d), 25.0),
        ((0.1, -0.1, d), 27.0),
        ((-0.1, 0.1, bed), 38.0),
    ):
        sketch.node(*place, pressure=pressure)
    if roots_below is not None:
        sketch.described["flow"] = {"roots_below": roots_below}
    return sketch


def test_blood_is_kept_at_every_node_or_the_node_is_counted() -> None:
    balanced = ca.flow_balance(supplied().network())
    # two nodes of the artery, three junctions, two nodes inside capillaries, one more
    assert balanced["nodes"] == 8 and balanced["out_of_balance"] == 0
    assert balanced["largest"] < 1e-12

    # the artery is labelled with 3.3 parts where it carries 3
    leaking = supplied(of_the_artery=(5.0, 3.3)).network()
    found = ca.flow_balance(leaking)
    assert found["nodes"] == 8 and found["out_of_balance"] == 2
    assert found["largest"] == pytest.approx(0.3 / 3.15)
    assert ca.flow_balance(leaking, tolerance=0.07)["out_of_balance"] == 1
    assert ca.flow_balance(leaking, tolerance=0.1)["out_of_balance"] == 0
    # a vein is labelled with what it should carry: its nodes are not looked at
    assert ca.flow_balance(supplied(of_the_vein=(7.0, 1.0)).network())["out_of_balance"] == 0
    # a node of a piece that is not solved is not looked at
    not_solved = ca.flow_balance(supplied(first_capillary=math.nan).network())
    assert not_solved["nodes"] == 5 and not_solved["out_of_balance"] == 0
    # a made vessel that loses blood is found as well
    lost = ca.flow_balance(supplied(first_capillary=1.2).network())
    assert lost["out_of_balance"] == 2
    assert lost["largest"] == pytest.approx(0.3 / ((2 + 1.2 + 0.5) / 2))


def test_blood_is_kept_where_a_vessel_ends_and_only_in_the_field() -> None:
    d, bed = ON_TOP, BED_DEPTH[SUPERFICIAL]
    # a capillary that carries blood into a blind end: the blood appears at one of its ends
    # and is lost at the other
    sketch = supplied()
    sketch.vessel([(0.3, 0.0, bed), (0.35, 0.0, bed)], flow=Q)
    blind = ca.flow_balance(sketch.network())
    assert (blind["nodes"], blind["out_of_balance"], blind["largest"]) == (10, 2, 2.0)
    # the tip of an artery that carries blood on which nothing hangs loses it; the node of
    # the node table without a parent, where the blood of the artery enters, is not looked at
    sketch = supplied()
    sketch.drawn([(-0.3, 0.4, d), (0.0, 0.4, d)], ARTERY, 0.01, flow=2 * Q)
    tip = ca.flow_balance(sketch.network())
    assert (tip["nodes"], tip["out_of_balance"], tip["largest"]) == (9, 1, 2.0)
    # a tip without flow and one that is not solved are no loss
    for flow in (0.0, math.nan):
        sketch = supplied()
        sketch.drawn([(-0.3, 0.4, d), (0.0, 0.4, d)], ARTERY, 0.01, flow=flow)
        still = ca.flow_balance(sketch.network())
        assert (still["nodes"], still["out_of_balance"]) == (8, 0)

    # in the margin nothing is looked at: a node there may have lost a piece to the cut
    sketch = supplied()
    sketch.vessel([(0.52, 0.0, bed), (0.55, 0.0, bed)], flow=2 * Q)
    sketch.vessel([(0.55, 0.0, bed), (0.58, 0.0, bed)], flow=Q)
    in_the_margin = ca.flow_balance(sketch.network())
    assert (in_the_margin["nodes"], in_the_margin["out_of_balance"]) == (8, 0)

    # asked without a tolerance, a billionth of the throughput is looked for
    barely = supplied(first_capillary=1.5 * (1 + 2e-7)).network()
    found = ca.flow_balance(barely)
    assert found["out_of_balance"] == 2 and found["largest"] == pytest.approx(
        1.5e-7, rel=1e-3
    )
    assert same(found, ca.flow_balance(barely, tolerance=1e-9))
    assert ca.flow_balance(barely, tolerance=1e-6)["out_of_balance"] == 0


def test_blood_enters_at_the_root_of_a_tree_however_many_vessels_leave_it() -> None:
    d, bed = ON_TOP, BED_DEPTH[SUPERFICIAL]
    x, y = DISC

    def nerve_head(trunk: float | None = None) -> ca.Network:
        """A field at the nerve head: two branches of the central artery, of three parts
        of blood and of two, each with a capillary, and a venule that takes both to a
        vein. With ``trunk`` the artery has a piece before its fork, which carries so
        many parts."""
        sketch = Sketch(centre=DISC, side=1.0, margin=0.1)
        fork, up, down = (x, y, d), (x, y + 0.2, d), (x, y - 0.2, d)
        if trunk is not None:
            sketch.drawn([(x - 0.2, y, d), fork], ARTERY, 0.02, flow=trunk * Q)
        sketch.drawn([fork, up], ARTERY, 0.02, flow=3 * Q)
        sketch.drawn([fork, down], ARTERY, 0.02, flow=2 * Q)
        first, second = (x + 0.1, y + 0.2, bed), (x + 0.1, y - 0.2, bed)
        joined = (x + 0.2, y, bed)
        sketch.vessel([up, first], role=ARTERIOLE, flow=3 * Q)
        sketch.vessel([down, second], role=ARTERIOLE, flow=2 * Q, pathway=1)
        sketch.vessel([first, joined], flow=3 * Q)
        sketch.vessel([second, joined], flow=2 * Q)
        sketch.vessel([joined, (x + 0.3, y, d)], role=VENULE, flow=5 * Q)
        sketch.drawn([(x + 0.45, y, d), (x + 0.3, y, d)], VEIN, 0.02, flow=-5 * Q)
        return sketch.network()

    # the fork is the node of the node table without a parent, and two pieces leave it:
    # the five parts that they carry away enter the network there, and none is lost
    net = nerve_head()
    at_the_fork = node_at(net, x, y)
    assert net.tree_node[at_the_fork] >= 0 and net.degree()[at_the_fork] == 2
    entering = ca.flow_balance(net)
    assert (entering["nodes"], entering["out_of_balance"]) == (5, 0)
    assert entering["largest"] < 1e-12
    # with a piece that arrives at it, the fork is a node as any other, at which the
    # blood is kept or is not; the root is where that piece begins
    kept = ca.flow_balance(nerve_head(trunk=5.0))
    assert (kept["nodes"], kept["out_of_balance"]) == (6, 0) and kept["largest"] < 1e-12
    short = ca.flow_balance(nerve_head(trunk=4.0))
    assert (short["nodes"], short["out_of_balance"]) == (6, 1)
    assert short["largest"] == pytest.approx(1 / 4.5)


def test_the_speeds_of_a_bed_are_held_against_its_own_mean() -> None:
    radius = 0.0035
    lumen = math.pi * radius**2
    sketch = Sketch(side=2.4, margin=0.1)

    def rungs(y: float, speeds: Sequence[float], bed: int) -> None:
        """Capillaries of 50 um side by side at a height, each with its speed in mm/s."""
        for number, speed in enumerate(speeds):
            x = -0.2 + 0.1 * number
            ends = [(x, y, BED_DEPTH[bed]), (x + 0.05, y, BED_DEPTH[bed])]
            sketch.vessel(ends, bed=bed, radius=radius, flow=speed * lumen)

    # a slow bed, 0.5 mm from the fovea: none of its capillaries is slow for it
    rungs(0.5, (0.04, 0.05, 0.06), SUPERFICIAL)
    # a fast bed 1 mm from the fovea, with one capillary under a tenth of its mean speed
    rungs(1.0, (10.0, 10.0, 10.0, 0.5), DEEP)
    # two capillaries of the bed of the nerve fibre layer, with a speed of their own
    rungs(-0.5, (0.2, 0.2), NFL_BED)
    net = sketch.network()
    found = ca.capillary_flow(net)
    beds = found["beds"]
    assert beds["vessels"].tolist() == [2, 3, 0, 4]
    assert beds.loc[SUPERFICIAL, "speed_mm_s"] == pytest.approx(0.05)
    assert beds.loc[SUPERFICIAL, "slow_share"] == 0.0
    assert beds.loc[DEEP, "speed_mm_s"] == pytest.approx(7.625)
    assert beds.loc[DEEP, "slow_share"] == pytest.approx(0.25)
    assert beds.loc[NFL_BED, "slow_share"] == 0.0
    # the deep bed against the beds above it together, vessel for vessel: the labels 0 to 2
    above = np.mean([0.04, 0.05, 0.06, 0.2, 0.2])
    assert found["deep_over_upper"] == pytest.approx(7.625 / above)
    # near the fovea is within 0.75 mm of it, where flow was measured in living eyes
    assert found["near_the_fovea"]["vessels"] == 5
    assert found["near_the_fovea"]["speed_mm_s"] == pytest.approx(above)
    assert same(found["near_the_fovea"], ca.capillary_flow(net, 0.75)["near_the_fovea"])
    assert ca.capillary_flow(net, about_the_fovea=1.5)["near_the_fovea"]["vessels"] == 9


def test_the_veins_are_delivered_the_blood_that_they_are_labelled_with() -> None:
    delivered = ca.delivered_over_nominal(supplied().network())
    assert list(delivered.columns) == ["x", "y", "nominal", "delivered", "ratio"]
    assert delivered.to_dict("records") == [
        {
            "x": 0.0,
            "y": 0.0,
            "nominal": pytest.approx(5 * Q),
            "delivered": pytest.approx(5 * Q),
            "ratio": pytest.approx(1.0),
        }
    ]
    # tile by tile: the vein is labelled with 3 and 2 parts where 2 and 3 arrive
    tiles = ca.delivered_over_nominal(supplied(of_the_vein=(5.0, 2.0)).network(), tile=0.5)
    assert tiles[["x", "y"]].to_numpy().tolist() == [[-0.25, -0.25], [0.25, -0.25]]
    assert tiles["nominal"].tolist() == pytest.approx([3 * Q, 2 * Q])
    assert tiles["delivered"].tolist() == pytest.approx([2 * Q, 3 * Q])
    assert tiles["ratio"].tolist() == pytest.approx([2 / 3, 3 / 2])
    # a venule that brings less than its bed received
    less = ca.delivered_over_nominal(supplied(last_venule=1.5).network(), tile=0.5)
    assert less["ratio"].tolist() == pytest.approx([1.0, 0.5])
    assert (
        len(
            ca.delivered_over_nominal(
                diamond().cut_out((0.1, 0.0), 0.2, 0.02).network(valid=False)
            )
        )
        == 0
    )


def test_the_pressure_that_drives_the_beds_is_read_at_their_roots() -> None:
    found = ca.pressures(supplied(roots_below=0.25).network())
    assert found == {
        "arterial": pytest.approx((40 * 2 + 44 * 3) / 5),
        "venous": pytest.approx((25 * 2 + 27 * 3) / 5),
        "drop": pytest.approx(42.4 - 26.2),
        "highest": 60.0,
        "roots_below": 0.25,
    }
    assert ca.pressures(supplied().network())["roots_below"] is None
    # a root through which blood runs the wrong way drives nothing
    backward = ca.pressures(supplied(first_tie=-2.0).network())
    assert backward["arterial"] == pytest.approx(44.0)
    unsolved = ca.pressures(a_small_network().network())
    assert unsolved == {
        "arterial": None,
        "venous": None,
        "drop": None,
        "highest": None,
        "roots_below": None,
    }


def test_blood_that_runs_out_of_a_vein_or_into_an_artery_is_counted() -> None:
    right = ca.ties_against_the_flow(supplied().network())
    assert right == {
        "on_veins": 2.0,
        "veins_giving": 0.0,
        "veins_giving_share": 0.0,
        "on_arteries": 2.0,
        "arteries_taking": 0.0,
        "arteries_taking_share": 0.0,
    }
    wrong = ca.ties_against_the_flow(supplied(first_tie=-2.0, last_venule=-3.0).network())
    assert (wrong["veins_giving"], wrong["veins_giving_share"]) == (1, 0.5)
    assert (wrong["arteries_taking"], wrong["arteries_taking_share"]) == (1, 0.5)
    not_solved = ca.ties_against_the_flow(supplied(first_tie=math.nan).network())
    assert (not_solved["on_arteries"], not_solved["on_veins"]) == (1, 2)
    only_beds = Sketch()
    only_beds.vessel([(0.0, 0.0, 0.06), (0.1, 0.0, 0.06)], flow=Q)
    assert set(ca.ties_against_the_flow(only_beds.network()).values()) == {0.0}


def test_the_speed_of_a_rung_is_the_one_that_poiseuille_gives_it() -> None:
    radius, drop = 0.0035, 10.0 * hemo.MMHG
    lumen = math.pi * radius**2

    def ladder(
        cell_free_layer_um: float | None = None,
    ) -> tuple[Sketch, dict[int, list[tuple[float, float]]]]:
        """Capillaries between two junctions 0.4 mm apart, each as long as its bend
        makes it, with the flow that 10 mmHg drive through it; one more that stands."""
        sketch = Sketch(side=1.0, margin=0.1)
        rungs: dict[int, list[tuple[float, float]]] = {SUPERFICIAL: [], DEEP: []}
        for bed, bends in (
            (SUPERFICIAL, (0.02, 0.06, 0.1, 0.15, 0.2)),
            (DEEP, (0.03, 0.12, 0.22)),
        ):
            depth = BED_DEPTH[bed]
            for bend in bends:
                length = 2 * math.hypot(0.2, bend)
                flow = float(hemo.conductance(radius, length, 0.45)) * drop
                sketch.vessel(
                    [(-0.2, 0.0, depth), (0.0, bend, depth), (0.2, 0.0, depth)],
                    bed=bed,
                    radius=radius,
                    flow=flow,
                )
                rungs[bed].append((length, flow))
        depth = BED_DEPTH[SUPERFICIAL]
        length = 2 * math.hypot(0.2, 0.1)
        standing = 0.01 * rungs[SUPERFICIAL][-1][1]
        sketch.vessel(
            [(-0.2, 0.0, depth), (0.0, -0.1, depth), (0.2, 0.0, depth)],
            radius=radius,
            flow=standing,
        )
        rungs[SUPERFICIAL].append((length, standing))
        # one that is not solved, and one between the beds: neither is a capillary of a bed
        sketch.vessel(
            [(-0.2, 0.0, depth), (0.0, -0.3, depth), (0.2, 0.0, depth)], radius=radius
        )
        sketch.vessel(
            [(-0.2, 0.0, depth), (-0.2, 0.0, BED_DEPTH[DEEP])], role=BETWEEN, flow=1e-5
        )
        if cell_free_layer_um is not None:
            sketch.described["flow"] = {"cell_free_layer_um": cell_free_layer_um}
        return sketch, rungs

    def expected(group: list[tuple[float, float]], layer: float = 0.0009) -> dict[str, float]:
        lengths, flows = np.array(group).T
        speeds = flows / lumen
        return {
            "vessels": float(len(group)),
            "flow_pl_s": flows.mean() / 1e-6,
            "speed_mm_s": speeds.mean(),
            "red_cell_speed_mm_s": (flows / (math.pi * (radius - layer) ** 2)).mean(),
            "sd_over_mean": speeds.std() / speeds.mean(),
            "slow_share": lengths[speeds < 0.1 * speeds.mean()].sum() / lengths.sum(),
        }

    sketch, rungs = ladder()
    found = ca.capillary_flow(sketch.network())
    beds = found["beds"]
    assert list(beds.index) == [0, 1, 2, 3] and beds.index.name == "bed"
    for bed in (SUPERFICIAL, DEEP):
        assert beds.loc[bed].to_dict() == pytest.approx(expected(rungs[bed])), bed
    assert beds["vessels"].tolist() == [0, 6, 0, 3]
    assert beds.loc[[NFL_BED, INTERMEDIATE]].drop(columns="vessels").isna().all().all()
    # the capillary that stands is a sixth of the bed by number and less by length
    assert (
        0.1 < beds.loc[SUPERFICIAL, "slow_share"] < 1 / 6
        and beds.loc[DEEP, "slow_share"] == 0
    )
    assert 10 < beds.loc[SUPERFICIAL, "flow_pl_s"] < 30
    everything = rungs[SUPERFICIAL] + rungs[DEEP]
    assert found["near_the_fovea"] == pytest.approx(expected(everything))
    upper, deep = expected(rungs[SUPERFICIAL]), expected(rungs[DEEP])
    assert found["deep_over_upper"] == pytest.approx(deep["speed_mm_s"] / upper["speed_mm_s"])

    # nearer to the fovea than 0.105 mm come the pieces of the three rungs that bend least
    near = ca.capillary_flow(sketch.network(), about_the_fovea=0.105)["near_the_fovea"]
    assert near == pytest.approx(
        expected([rungs[SUPERFICIAL][0], rungs[SUPERFICIAL][1], rungs[DEEP][0]])
    )
    assert ca.capillary_flow(sketch.network(), about_the_fovea=0.05)["near_the_fovea"] == {
        "vessels": 0.0
    }

    # the layer without cells is the one that the network says it was solved with
    said, rungs = ladder(cell_free_layer_um=1.5)
    wider = ca.capillary_flow(said.network())["beds"]
    assert wider.loc[DEEP].to_dict() == pytest.approx(expected(rungs[DEEP], layer=0.0015))
    assert wider.loc[DEEP, "red_cell_speed_mm_s"] > beds.loc[DEEP, "red_cell_speed_mm_s"]

    none = ca.capillary_flow(a_small_network().network())
    assert none["beds"]["vessels"].tolist() == [0, 1, 0, 0] and math.isnan(
        none["deep_over_upper"]
    )


# ----------------------------------------------------------------------------
# the trees: where arteries and veins cross
# ----------------------------------------------------------------------------
def crossing_trees() -> Sketch:
    """An artery of 40 um along y = 0.5, 30 um under the surface, and veins across it."""
    sketch = Sketch(side=3.0, margin=0.3)
    sketch.drawn(
        [(x, 0.5, 0.030) for x in (-1.2, -0.4, 0.4, 1.2, 1.7)], ARTERY, 0.020, pieces=7
    )
    # one vein below it, one above it and through it, one that passes 5 um under its wall
    # the first goes down as it runs: where it crosses, it lies 80 um deep
    sketch.drawn([(-0.8, -1.0, 0.020), (-0.8, 1.1, 0.104)], VEIN, 0.015)
    sketch.drawn([(0.0, -1.0, 0.020), (0.0, 1.1, 0.020)], VEIN, 0.025)
    sketch.drawn([(0.8, -1.0, 0.065), (0.8, 1.1, 0.065)], VEIN, 0.010)
    # the stem of a vein that crosses twice within 7 um: one crossing
    sketch.drawn(
        [(0.39, 0.6, 0.1), (0.4, 0.45, 0.1), (0.41, 0.6, 0.1)], VEIN, 0.004, role=STEM
    )
    # a vein that crosses in the margin
    sketch.drawn([(1.6, 0.3, 0.080), (1.6, 0.7, 0.080)], VEIN, 0.015)
    # and a made venule of 16 um
    sketch.vessel([(-0.2, 0.4, 0.070), (-0.2, 0.6, 0.070)], role=VENULE, radius=0.008)
    return sketch


def test_an_artery_and_a_vein_cross_where_their_centrelines_do() -> None:
    net = crossing_trees().network()
    kept = ca.artery_vein_crossings(net)
    assert list(kept.columns) == [
        "x",
        "y",
        "artery_um",
        "vein_um",
        "thinner_um",
        "artery_on_top",
        "gap_um",
        "pairs",
    ]
    assert kept["x"].tolist() == pytest.approx([-0.8, 0.0, 0.8])
    assert kept["y"].tolist() == pytest.approx([0.5, 0.5, 0.5])
    assert kept["artery_um"].tolist() == pytest.approx([40.0, 40.0, 40.0])
    assert kept["vein_um"].tolist() == pytest.approx([30.0, 50.0, 20.0])
    assert kept["thinner_um"].tolist() == pytest.approx([30.0, 40.0, 20.0])
    assert kept["artery_on_top"].tolist() == [True, False, True]
    assert kept["gap_um"].tolist() == pytest.approx([15.0, -35.0, 5.0])
    assert kept["pairs"].tolist() == [1, 1, 1]

    # with the stems: the venule that crosses twice is one crossing more
    drawn = ca.artery_vein_crossings(net, net.drawn)
    assert len(drawn) == 4 and drawn["pairs"].tolist() == [1, 1, 2, 1]
    twice = drawn.iloc[2]
    assert abs(twice["x"] - 0.4) == pytest.approx(0.01 / 3) and twice[
        "thinner_um"
    ] == pytest.approx(8.0)
    assert twice["gap_um"] == pytest.approx(1000 * (0.07 - 0.024))
    assert len(ca.artery_vein_crossings(net, net.drawn, together=0.001)) == 5
    # of all arteries and veins: those that an image shows are the ones of 15 um or more
    labelled = ca.artery_vein_crossings(net, np.isin(net.kind, (ARTERY, VEIN)))
    assert labelled["x"].tolist() == pytest.approx([-0.8, -0.2, 0.0, twice["x"], 0.8])
    assert (labelled["thinner_um"] >= 15).sum() == 4
    assert len(ca.artery_vein_crossings(net, net.kind == ARTERY)) == 0
    assert len(ca.artery_vein_crossings(a_small_network().network())) == 0

    through = ca.overlapping_lumens(net)
    assert through == {"pairs": 5.0, "overlapping": 1.0, "deepest_um": pytest.approx(35.0)}
    none = ca.overlapping_lumens(a_small_network().network())
    assert none == {"pairs": 0.0, "overlapping": 0.0, "deepest_um": 0.0}
    # where lumens cross and stay apart, the deepest overlap is 0 and not -0
    apart = dataclasses.replace(net, depth=np.where(net.depth == 0.020, 0.2, net.depth))
    clear = ca.overlapping_lumens(apart)
    assert (clear["pairs"], clear["overlapping"]) == (5, 0)
    assert str(clear["deepest_um"]) == str(none["deepest_um"]) == "0.0"


def test_a_crossing_is_shown_by_its_widest_pair_and_stands_apart_from_the_next() -> None:
    sketch = Sketch(side=1.0, margin=0.1)
    sketch.drawn([(-0.45, 0.0, 0.030), (0.45, 0.0, 0.030)], ARTERY, 0.020)
    # two veins 8 um apart cross the artery in one crossing, which is that of the wider
    sketch.drawn([(-0.2, -0.3, 0.080), (-0.2, 0.3, 0.080)], VEIN, 0.005)
    sketch.drawn([(-0.192, -0.3, 0.095), (-0.192, 0.3, 0.095)], VEIN, 0.015)
    # two veins 50 um apart cross it in two
    sketch.drawn([(0.2, -0.3, 0.080), (0.2, 0.3, 0.080)], VEIN, 0.010)
    sketch.drawn([(0.25, -0.3, 0.080), (0.25, 0.3, 0.080)], VEIN, 0.010)
    net = sketch.network()
    found = ca.artery_vein_crossings(net)
    assert found["pairs"].tolist() == [2, 1, 1]
    assert found["x"].tolist() == pytest.approx([-0.192, 0.2, 0.25])
    assert found["vein_um"].tolist() == pytest.approx([30.0, 20.0, 20.0])
    assert found["thinner_um"].tolist() == pytest.approx([30.0, 20.0, 20.0])
    assert found["gap_um"].tolist() == pytest.approx([30.0, 20.0, 20.0])
    # intersections are one crossing within 15 um of each other
    assert same(found, ca.artery_vein_crossings(net, together=0.015))
    assert len(ca.artery_vein_crossings(net, together=0.005)) == 4
    assert ca.artery_vein_crossings(net, together=0.06)["pairs"].tolist() == [2, 2]


def test_the_vessels_across_a_circle_about_the_fovea_are_counted_by_kind() -> None:
    sketch = Sketch(side=3.0, margin=0.1)

    def spoke(degrees: float, kind: int, lumen_um: float, role: int = KEPT) -> None:
        c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
        ends = [(0.9 * c, 0.9 * s, ON_TOP), (1.4 * c, 1.4 * s, ON_TOP)]
        sketch.drawn(ends, kind, lumen_um / 2000, role=role)

    for degrees, lumen in zip((10, 50, 90, 130, 170), (30, 30, 22, 18, 12)):
        spoke(degrees, ARTERY, lumen)
    for degrees, lumen in zip((200, 240, 280, 320), (35, 25, 16, 11)):
        spoke(degrees, VEIN, lumen)
    spoke(350, ARTERY, 12, role=STEM)
    # an artery of 24 um that winds across the circle of 1.2 mm three times
    c, s = math.cos(math.radians(30)), math.sin(math.radians(30))
    sketch.drawn([(r * c, r * s, ON_TOP) for r in (1.0, 1.3, 1.1, 1.4)], ARTERY, 0.012)
    net = sketch.network()
    assert ca.circle_crossings(net) == {"arteries": 8.0, "veins": 4.0}
    assert ca.circle_crossings(net, least_lumen_um=20.0) == {"arteries": 6.0, "veins": 2.0}
    assert ca.circle_crossings(net, pieces=net.drawn) == {"arteries": 9.0, "veins": 4.0}
    assert ca.circle_crossings(net, radius=0.6) == {"arteries": 0.0, "veins": 0.0}
    # the winding artery begins on the circle of 1 mm, which it therefore does not cross
    assert ca.circle_crossings(net, radius=1.0) == {"arteries": 5.0, "veins": 4.0}
    assert ca.circle_crossings(net, radius=1.35) == {"arteries": 6.0, "veins": 4.0}
    # a vessel of exactly the least lumen counts: the vein of 16 um
    sixteen = float(net.diameter_um[(net.kind == VEIN) & (net.diameter_um < 17)].max())
    assert sixteen == pytest.approx(16.0)
    assert ca.circle_crossings(net, least_lumen_um=sixteen) == {"arteries": 7.0, "veins": 3.0}
    above = float(np.nextafter(sixteen, 20.0))
    assert ca.circle_crossings(net, least_lumen_um=above) == {"arteries": 7.0, "veins": 2.0}


# ----------------------------------------------------------------------------
# what cannot be
# ----------------------------------------------------------------------------
def test_a_capillary_inside_the_lumen_of_a_drawn_vessel_is_found() -> None:
    sketch = Sketch(side=1.0, margin=0.1)
    axis, radius = 0.050, 0.030
    sketch.drawn([(-0.3, 0.0, axis), (0.3, 0.0, axis)], ARTERY, radius, pieces=60)
    # a capillary across the artery, 10 um below its axis: inside along a chord of the lumen
    sketch.vessel([(0.4, -0.1, 0.060), (0.4, 0.1, 0.060)])
    # one that passes 40 um below the axis, under the wall
    sketch.vessel([(0.2, -0.1, 0.090), (0.2, 0.1, 0.090)], bed=INTERMEDIATE)
    # an arteriole that leaves the artery from its axis: its way out is not counted
    sketch.vessel([(-0.1, 0.0, axis), (-0.1, 0.1, axis)], role=ARTERIOLE, pieces=10)
    # a capillary across the artery in the margin is not counted either
    sketch.drawn([(0.3, 0.0, axis), (0.58, 0.0, axis)], ARTERY, radius, pieces=28)
    sketch.vessel([(0.54, -0.1, 0.060), (0.54, 0.1, 0.060)])
    found = ca.inside_drawn_lumens(sketch.network())
    chord = 2 * math.sqrt(radius**2 - 0.010**2)
    assert found["made_mm"] == pytest.approx(chord, abs=0.004)
    assert found["capillaries_mm"] == found["made_mm"]
    assert found["deepest_um"] == pytest.approx(20.0, abs=0.2)
    assert found["more_than_3um_inside_mm"] == pytest.approx(
        2 * math.sqrt(0.027**2 - 0.010**2), abs=0.004
    )

    # an arteriole that runs 100 um inside the lumen before it leaves: what lies beyond
    # the first 41 um of its way, 1.2 radii and 5 um, is inside like any vessel
    sketch.vessel(
        [(-0.25, 0.0, axis), (-0.15, 0.005, axis), (-0.15, 0.1, axis)],
        role=ARTERIOLE,
        pieces=10,
        pathway=1,
    )
    with_it = ca.inside_drawn_lumens(sketch.network())
    assert with_it["capillaries_mm"] == found["capillaries_mm"]
    assert with_it["made_mm"] - with_it["capillaries_mm"] == pytest.approx(
        0.05 + 0.025, abs=0.004
    )
    # where it is counted it runs 2.5 to 5 um beside the axis
    assert with_it["deepest_um"] == pytest.approx(27.5, abs=0.2)

    clean = ca.inside_drawn_lumens(a_small_network().network())
    assert clean == {
        "made_mm": 0.0,
        "capillaries_mm": 0.0,
        "more_than_3um_inside_mm": 0.0,
        "deepest_um": 0.0,
    }


def test_what_the_removal_of_dead_branches_took_out_is_read_from_the_report_of_the_maker(
    comb: tuple[ca.Network, list[tuple[Point, Point]]],
) -> None:
    net, _ = comb

    def reporting(removed: Any) -> ca.Network:
        return dataclasses.replace(net, meta=dict(net.meta, removed=removed))

    # the description of a sketch says nothing of what was removed
    assert net.meta["removed"] == {} and ca.removed_share(net) is None
    # the record of a maker: the length taken out of what is saved over the length that
    # is not drawn there is its entry saved_share, and no other number of the record
    removed = {
        "reach_mm": 0.3,
        "strands": 7,
        "widest_branch_mm": 0.21,
        "length_mm": 1.9,
        "length_by_bed_mm": [0.0, 0.8, 0.6, 0.5, 0.0],
        "saved_length_mm": 0.61,
        "saved_share": 0.0046,
        "left_saved": {"pieces": 0, "length_mm": 0.0, "by_bed_mm": [0.0] * 5, "places": []},
    }
    found = ca.removed_share(reporting(removed))
    assert found == 0.0046 and isinstance(found, float)
    # nothing taken out is a share of 0, which is a number
    nothing = ca.removed_share(reporting(dict(removed, saved_share=0)))
    assert nothing == 0.0 and isinstance(nothing, float)
    # a record without the entry, an entry that says nothing and a description without a
    # record have no share
    without = {name: value for name, value in removed.items() if name != "saved_share"}
    for record in (without, dict(removed, saved_share=None), {}, None):
        assert ca.removed_share(reporting(record)) is None
    bare = dataclasses.replace(
        net, meta={name: value for name, value in net.meta.items() if name != "removed"}
    )
    assert ca.removed_share(bare) is None


# ----------------------------------------------------------------------------
# the capillary-free zone beside the drawn vessels
# ----------------------------------------------------------------------------
def test_the_bed_beside_a_vessel_begins_where_its_capillaries_begin() -> None:
    sketch = Sketch(centre=(3.0, 3.0), side=1.5, margin=0.1)
    along = (math.cos(math.radians(30)), math.sin(math.radians(30)))
    across = (-along[1], along[0])

    def line_at(offset: float, depth: float) -> list[Point]:
        middle = (3.0 + offset * across[0], 3.0 + offset * across[1])
        return [
            (middle[0] - 1.05 * along[0], middle[1] - 1.05 * along[1], depth),
            (middle[0] + 1.05 * along[0], middle[1] + 1.05 * along[1], depth),
        ]

    def beside(offset: float, kind: int, radius: float, role: int, first_um: float) -> None:
        """A straight vessel across the field with capillaries of the superficial bed
        along it on both sides, every 10 um from ``first_um`` from its wall to 200 um."""
        sketch.drawn(line_at(offset, ON_TOP), kind, radius, role=role)
        for from_wall in np.arange(first_um, 200.0, 10.0):
            for side in (1, -1):
                sketch.vessel(line_at(offset + side * (radius + from_wall / 1000), 0.0673))

    beside(0.0, ARTERY, 0.020, KEPT, 38.0)
    beside(0.5, ARTERY, 0.006, STEM, 2.0)
    beside(-0.5, VEIN, 0.015, KEPT, 2.0)
    # capillaries of the bed below pass under the artery: they are not looked at
    for offset in np.arange(-0.2, 0.2, 0.01):
        sketch.vessel(line_at(offset + 0.001, 0.1153), bed=INTERMEDIATE)
    net = sketch.network()
    zone = ca.free_zone(net)
    assert zone.index.name == "vessels" and list(zone.index) == [
        "kept arteries of 20 to 30 um",
        "kept arteries of 30 to 45 um",
        "kept arteries of 45 to 70 um",
        "kept arteries of 20 to 70 um",
        "stems",
        "kept veins under 45 um",
    ]
    assert list(zone.columns) == [
        "vessel_mm",
        "tissue_mm2",
        "plateau",
        "within_20um",
        "half_plateau_um",
        "missing_um",
    ]
    across_the_field = 1.5 / along[0]
    for name in ("kept arteries of 30 to 45 um", "kept arteries of 20 to 70 um"):
        artery = zone.loc[name]
        assert artery["vessel_mm"] == pytest.approx(across_the_field, abs=0.004)
        assert artery["tissue_mm2"] > 0.5
        # a capillary every 10 um from 38 um on: 100 mm per mm^2
        assert artery["plateau"] == pytest.approx(100.0, rel=0.02)
        assert artery["within_20um"] == 0.0
        assert artery["half_plateau_um"] == 35.0
        # out to 90 um the bed has six capillaries a side where the plateau has nine
        assert artery["missing_um"] == pytest.approx(30.0, abs=1.5)
    for name in ("kept arteries of 20 to 30 um", "kept arteries of 45 to 70 um"):
        assert zone.loc[name, ["vessel_mm", "tissue_mm2"]].tolist() == [0, 0]
        assert (
            zone.loc[name, ["plateau", "within_20um", "half_plateau_um", "missing_um"]]
            .isna()
            .all()
        )
    for name in ("stems", "kept veins under 45 um"):
        up_to_the_wall = zone.loc[name]
        assert up_to_the_wall["plateau"] == pytest.approx(100.0, rel=0.03)
        assert up_to_the_wall["half_plateau_um"] == 0.0
        assert up_to_the_wall["within_20um"] == pytest.approx(1.0, rel=0.05)
        assert up_to_the_wall["missing_um"] == pytest.approx(0.0, abs=2.5)

    # classes of one's own, and a circle that is not looked at
    own = ca.free_zone(
        net, vessels={"arteries": net.drawn & (net.kind == ARTERY)}, leave_out=()
    )
    assert list(own.index) == ["arteries"]
    assert own.loc["arteries", "vessel_mm"] > 1.2 * across_the_field
    without_the_middle = ca.free_zone(net, leave_out=[((3.0, 3.0), 0.3)])
    assert without_the_middle.loc[
        "kept arteries of 30 to 45 um", "vessel_mm"
    ] == pytest.approx(across_the_field - 0.6, abs=0.004)
    assert without_the_middle.loc["kept arteries of 30 to 45 um", "half_plateau_um"] == 35.0
    # a network without drawn vessels has no zone beside them
    nothing = ca.free_zone(
        dataclasses.replace(net, role=np.where(net.drawn, CAPILLARY, net.role))
    )
    assert (nothing["vessel_mm"] == 0).all() and nothing["plateau"].isna().all()

    # the plateau is taken from 90 um: of a bed that begins 97 um from the wall it holds
    # every capillary, and the 90 um before it are missing
    sketch = Sketch(centre=(3.0, 3.0), side=1.5, margin=0.1)
    beside(0.0, ARTERY, 0.020, KEPT, 97.0)
    late = ca.free_zone(sketch.network()).loc["kept arteries of 30 to 45 um"]
    assert late["plateau"] == pytest.approx(100.0, rel=0.02)
    assert late["within_20um"] == 0.0 and late["half_plateau_um"] == 95.0
    assert late["missing_um"] == pytest.approx(90.0, abs=1.5)

    # asked without circles to leave out, 0.7 mm about the fovea are not looked at: of an
    # artery of 2.4 mm through the fovea, 1.0 mm
    through = Sketch(side=2.4, margin=0.1)
    through.drawn([(-1.25, 0.0, ON_TOP), (1.25, 0.0, ON_TOP)], ARTERY, 0.020)
    net = through.network()
    looked_at = ca.free_zone(net).loc["kept arteries of 30 to 45 um", "vessel_mm"]
    assert looked_at == pytest.approx(1.0, abs=0.004)
    everywhere = ca.free_zone(net, leave_out=())
    assert everywhere.loc["kept arteries of 30 to 45 um", "vessel_mm"] == pytest.approx(
        2.4, abs=0.004
    )


# ----------------------------------------------------------------------------
# two fields of one eye
# ----------------------------------------------------------------------------
def test_a_smaller_field_of_an_eye_is_a_part_of_a_larger_one() -> None:
    whole = Sketch(side=1.6, margin=0.1)
    honeycomb(whole, EDGE, 0.85, SUPERFICIAL)
    for piece in whole.pieces:
        strand = piece[7]
        piece[6] = (1 + strand % 7) * Q * (1 if strand % 2 else -1)
    whole.drawn(
        [(-0.84, 0.013, ON_TOP), (0.84, 0.013, ON_TOP)], ARTERY, 0.02, flow=3 * Q, pieces=140
    )

    def larger() -> Sketch:
        return whole.cut_out((0.0, 0.0), 1.0, 0.1)

    small = whole.cut_out((0.1, -0.05), 0.4, 0.05)

    def in_the_small_field(piece: list[Any], sketch: Sketch) -> bool:
        a, b = sketch.places[piece[0]], sketch.places[piece[1]]
        return abs((a[0] + b[0]) / 2 - 0.1) <= 0.2 and abs((a[1] + b[1]) / 2 + 0.05) <= 0.2

    made_in_field = sum(
        p[5] == CAPILLARY and in_the_small_field(p, small) for p in small.pieces
    )
    assert made_in_field > 300
    same = ca.compare_fields(small.network(), larger().network())
    assert same == {
        "pieces": float(len(small.pieces)),
        "without": 0.0,
        "another_lumen": 0.0,
        "another_label": 0.0,
        "flows": float(made_in_field),
        "flow_off": 0.0,
        "flow_off_share": 0.0,
    }

    # the larger network differs: a piece is missing, one has another lumen, one another
    # bed, and five have another flow, two of them by less than is counted
    changed = larger()
    inside = [
        number
        for number, piece in enumerate(changed.pieces)
        if piece[5] == CAPILLARY and in_the_small_field(piece, changed)
    ]
    assert len(inside) == made_in_field
    changed.pieces[inside[10]][2] *= 1 + 1e-6
    changed.pieces[inside[20]][4] = INTERMEDIATE
    changed.pieces[inside[30]][6] *= 1.05
    changed.pieces[inside[40]][6] *= 0.9
    changed.pieces[inside[50]][6] *= -1.0
    changed.pieces[inside[60]][6] *= 1.01
    changed.pieces[inside[70]][6] *= 0.985
    del changed.pieces[inside[0]]
    found = ca.compare_fields(small.network(), changed.network(valid=False))
    assert found == {
        "pieces": float(len(small.pieces)),
        "without": 1.0,
        "another_lumen": 1.0,
        "another_label": 1.0,
        "flows": float(made_in_field - 1),
        "flow_off": 3.0,
        "flow_off_share": pytest.approx(3 / (made_in_field - 1)),
    }
    stricter = ca.compare_fields(
        small.network(), changed.network(valid=False), flow_tolerance=0.005
    )
    assert stricter["flow_off"] == 5

    # a piece whose end lies 10 nm from where the larger network has it is another piece
    moved = larger()
    node = moved.pieces[inside[100]][0]
    place = moved.places[node]
    at_the_node = sum(
        any(small.places[end] == place for end in piece[:2]) for piece in small.pieces
    )
    moved.places[node] = (place[0] + 1e-5, place[1], place[2])
    off = ca.compare_fields(small.network(), moved.network())
    assert off["without"] == at_the_node >= 2
    assert off["another_lumen"] == 0 and off["another_label"] == 0

    # a field that reaches beyond the larger one is compared as far as the larger one holds it
    across = whole.cut_out((0.5, 0.0), 0.4, 0.05)
    held = sum(
        max(abs(across.places[end][0]), abs(across.places[end][1])) <= 0.6
        for piece in across.pieces
        for end in piece[:2]
    )
    both_ends = sum(
        all(
            max(abs(across.places[end][0]), abs(across.places[end][1])) <= 0.6
            for end in piece[:2]
        )
        for piece in across.pieces
    )
    assert 0 < both_ends < len(across.pieces) and held > 2 * both_ends
    partly = ca.compare_fields(across.network(), larger().network())
    assert (
        partly["pieces"] == both_ends and partly["without"] == 0 and partly["flow_off"] == 0
    )
    # and the other way round: of the larger, the pieces that the smaller field holds
    other_way = ca.compare_fields(larger().network(), small.network())
    assert other_way["without"] == 0 and 0 < other_way["pieces"] <= len(small.pieces)
    apart = ca.compare_fields(small.network(), whole.cut_out((-0.6, 0.6), 0.2, 0.0).network())
    assert (
        apart["pieces"] == 0 and apart["without"] == 0 and math.isnan(apart["flow_off_share"])
    )


# ----------------------------------------------------------------------------
# where a measurement looks when it is not told
# ----------------------------------------------------------------------------
def test_asked_without_a_window_a_measurement_looks_where_its_source_measured() -> None:
    """The beds are counted in 1 mm at 2 mm nasal of the fovea, their depths taken in
    0.3 mm at 1 mm temporal of it, and the slabs between 1 and 3 mm from it."""
    sketch = Sketch(centre=(0.5, 0.0), side=4.0, margin=0.1)
    nasal, temporal = (2.0, 0.0), (-1.0, 0.0)
    honeycomb(sketch, 0.040, 0.58, DEEP, about=nasal)
    honeycomb(sketch, 0.050, 0.58, INTERMEDIATE, about=nasal, radius=0.004)
    honeycomb(sketch, 0.040, 0.30, SUPERFICIAL, about=temporal)
    honeycomb(sketch, 0.050, 0.30, DEEP, about=temporal, depth=0.1203)
    net = sketch.network()
    window, patch = (nasal, 1.0), (temporal, 0.3)
    pd.testing.assert_frame_equal(ca.bed_lengths(net), ca.bed_lengths(net, *window))
    assert ca.bed_lengths(net).loc[DEEP, "vessels"] == pytest.approx(
        2 / (math.sqrt(3) * 0.040), rel=0.03
    )
    pd.testing.assert_frame_equal(
        ca.depth_layer_lengths(net), ca.depth_layer_lengths(net, *window)
    )
    pd.testing.assert_frame_equal(ca.capillary_lumen(net), ca.capillary_lumen(net, *window))
    deep = net.bed == DEEP
    assert same(ca.loops(net, deep), ca.loops(net, deep, *window))
    assert ca.loops(net, deep)["loops"] > 150
    assert same(ca.bed_loops(net, INTERMEDIATE), ca.bed_loops(net, INTERMEDIATE, *window))
    peaks = ca.depth_profile_peaks(net)
    assert peaks == ca.depth_profile_peaks(net, *patch)
    assert [peak["depth_um"] for peak in peaks] == [67.5, 120.5]
    pd.testing.assert_frame_equal(ca.bed_depths(net), ca.bed_depths(net, *patch))
    assert ca.bed_depths(net).loc[DEEP, "depth_um"] == pytest.approx(120.3)
    # of the vessels with the deep label, the sheet at 120 um lies in the superficial
    # slab of two devices, as far as it is 1 mm or more from the fovea
    slabs = ca.slab_shares(net)
    pd.testing.assert_frame_equal(slabs, ca.slab_shares(net, DEEP, (1.0, 3.0)))
    assert slabs.loc["Optovue", "deep"] == 1.0
    assert (
        0.03 < slabs.loc["Topcon", "superficial"] == slabs.loc["Zeiss", "superficial"] < 0.2
    )
    assert ca.slab_shares(net, DEEP, (1.3, 3.0)).loc["Topcon", "superficial"] == 0


# ----------------------------------------------------------------------------
# what a network holds
# ----------------------------------------------------------------------------
def test_a_place_that_a_network_does_not_hold_is_refused_by_name(
    comb: tuple[ca.Network, list[tuple[Point, Point]]],
) -> None:
    net, edges = comb
    assert net.margin == 0.1
    assert net.held() == pytest.approx((-0.5, -0.5, 0.5, 0.5))
    assert net.held(with_margin=False) == pytest.approx((-0.4, -0.4, 0.4, 0.4))
    assert net.holds((-0.5, -0.5, 0.5, 0.5)) and not net.holds((-0.5, -0.5, 0.5, 0.501))
    assert net.holds((-0.4, -0.4, 0.4, 0.4), with_margin=False)
    assert not net.holds((-0.41, -0.4, 0.4, 0.4), with_margin=False)

    # the windows of the sources lie 2 mm nasal and 1 mm temporal of the fovea, where
    # this field of 0.8 mm at the fovea has nothing: that is no bed of length 0
    field = (
        r"its field of 0.8 mm at \(0, 0\) with its margin of 0.1 mm, x from -0.5 to 0.5 and "
        r"y from -0.5 to 0.5 mm\. No vessel is measured where a network has none to show\."
    )
    nasal = r"The window of 1 mm at \(2, 0\) does not lie in what the network holds: " + field
    for measure in (
        ca.bed_lengths,
        ca.depth_layer_lengths,
        ca.capillary_lumen,
        lambda network: ca.loops(network, network.made),
        lambda network: ca.bed_loops(network, SUPERFICIAL),
    ):
        with pytest.raises(ValueError, match=nasal):
            measure(net)
    temporal = r"The window of 0.3 mm at \(-1, 0\) does not lie in what the network holds"
    for measure in (ca.depth_profile_peaks, ca.bed_depths):
        with pytest.raises(ValueError, match=temporal):
            measure(net)
    # a window that lies half outside is refused as well, and one that fills field and
    # margin is measured
    with pytest.raises(ValueError, match=r"The window of 0.6 mm at \(0.3, 0\) does not lie"):
        ca.bed_lengths(net, (0.3, 0.0), 0.6)
    whole = ca.bed_lengths(net, (0.0, 0.0), 1.0)
    assert whole.loc[SUPERFICIAL, "vessels"] == pytest.approx(
        length_in_square(edges, (0.0, 0.0), 1.0), rel=2e-3
    )
    # rings and circles about the fovea: lengths as far as field and margin, counts of
    # nodes as far as the field
    with pytest.raises(
        ValueError, match="The ring of up to 800 um about the fovea does not lie in what"
    ):
        ca.lengths_about_the_fovea(net)
    assert len(ca.lengths_about_the_fovea(net, rings_um=((300, 400), (400, 500)))) == 2
    with pytest.raises(
        ValueError,
        match=r"The quarter of the ring from 1 to 2.5 mm about the fovea towards \(-1, \+1\) "
        "does not lie in what the network holds",
    ):
        ca.plateau_lengths(net)
    in_the_field = (
        r"its field of 0.8 mm at \(0, 0\), x from -0.4 to 0.4 and y from -0.4 to 0.4"
    )
    with pytest.raises(
        ValueError,
        match="The ring from 0.5 to 1.4 mm about the fovea does not lie in what the network "
        "holds: " + in_the_field,
    ):
        ca.pathways(net)
    with pytest.raises(
        ValueError,
        match="The circle of 1.2 mm about the fovea does not lie in what the network holds: "
        + in_the_field,
    ):
        ca.circle_crossings(net)
    with pytest.raises(ValueError, match="The circle of 0.41 mm about the fovea"):
        ca.circle_crossings(net, radius=0.41)
    assert ca.circle_crossings(net, radius=0.4) == {"arteries": 0.0, "veins": 0.0}
    assert ca.pathways(net, ring=(0.1, 0.4))["feeding"]["pathways"] == 0
    # of an answer with several entries, the one of a ring that is not held is no number
    assert math.isnan(ca.collecting_venules(net)["per_mm2"])
    assert ca.collecting_venules(net, ring=(0.1, 0.4))["per_mm2"] == 0.0


def test_a_zone_is_looked_for_where_a_network_holds_the_fovea() -> None:
    away = Sketch(centre=(2.0, 0.0), side=1.0, margin=0.1)
    honeycomb(away, EDGE, 0.58, SUPERFICIAL)
    net = away.network()
    assert ca.bed_lengths(net).loc[SUPERFICIAL, "vessels"] > 25
    for measure in (
        ca.avascular_zone,
        ca.bed_zones,
        ca.lengths_about_the_zone,
        ca.ring_speed,
    ):
        with pytest.raises(
            ValueError,
            match=r"The fovea, with 0.1 mm about it, does not lie in what the network holds: "
            r"its field of 1 mm at \(2, 0\), x from 1.5 to 2.5 and y from -0.5 to 0.5 mm",
        ):
            measure(net)
    # the zone that such a network declares has its area, and nothing to hold it against
    diamond_about_the_fovea = [[0.3, 0.0], [0.0, 0.3], [-0.3, 0.0], [0.0, -0.3]]
    declaring = dataclasses.replace(
        net, meta=dict(net.meta, avascular_zone={"outline_mm": diamond_about_the_fovea})
    )
    declared = ca.declared_zone(declaring)
    assert declared["declared"] and declared["area_mm2"] == pytest.approx(0.18)
    assert declared["measured_over_declared"] is None and declared["deepest_inside_um"] == 0

    # a field at the fovea that is smaller than the 2 mm in which a zone is looked for: a
    # ring that is closed has its zone there, and of one that is open it is said how far
    # the network reaches
    zone = ca.avascular_zone(about_the_fovea(axes=None, side=1.0).network())
    assert zone["closed"] and zone["area_mm2"] == pytest.approx(
        math.pi * (0.3 - LINE) ** 2, rel=0.005
    )
    opened = about_the_fovea(axes=None, side=1.0, leave_open=40)
    assert ca.avascular_zone(opened.network()) == {
        "closed": False,
        "why": "the vessels about the fovea leave an opening in what the network holds, x "
        "from -0.6 to 0.6 and y from -0.6 to 0.6 mm, which is less than the 2 mm about the "
        "fovea in which a zone is looked for",
    }


def test_a_zone_needs_a_tenth_of_a_millimetre_about_the_fovea_in_the_field() -> None:
    def in_a_field_from(x0: float) -> ca.Network:
        """A terminal ring of 0.3 mm in a field of 1 mm that begins at ``x0``, whose
        margin of 0.4 mm holds the whole ring."""
        sketch = about_the_fovea(axes=None, side=1.0, centre=(x0 + 0.5, 0.0), margin=0.4)
        return sketch.network()

    # the centre of a zone is looked for within 0.1 mm of the foveal centre: a field that
    # begins 0.1 mm temporal of the fovea holds that, and the zone of the ring is measured
    net = in_a_field_from(-0.1)
    zone = ca.avascular_zone(net)
    assert zone["closed"] and zone["area_mm2"] == pytest.approx(
        math.pi * (0.3 - LINE) ** 2, rel=0.005
    )
    assert ca.declared_zone(net)["measured_over_declared"] == pytest.approx(
        (0.3 - LINE) ** 2 / 0.09, abs=0.004
    )
    # a field that begins 0.05 mm temporal of it holds the foveal centre, and the whole
    # ring with its margin, but not the 0.1 mm about the centre: no zone is looked for
    near = in_a_field_from(-0.05)
    assert near.in_field(np.zeros(1), np.zeros(1)).all() and ca.terminal_ring(near)["closed"]
    refused = (
        r"The fovea, with 0.1 mm about it, does not lie in what the network holds: its "
        r"field of 1 mm at \(0.45, 0\), x from -0.05 to 0.95 and y from -0.5 to 0.5 mm"
    )
    for measure in (
        ca.avascular_zone,
        ca.bed_zones,
        ca.lengths_about_the_zone,
        ca.ring_speed,
    ):
        with pytest.raises(ValueError, match=refused):
            measure(near)
    assert ca.declared_zone(near)["measured_over_declared"] is None
    # so it is on the other three sides: a field that ends 0.05 mm nasal of the fovea, or
    # that begins or ends 0.05 mm above or below it
    for centre in ((-0.45, 0.0), (0.0, 0.45), (0.0, -0.45)):
        beside = about_the_fovea(axes=None, side=1.0, centre=centre, margin=0.4).network()
        with pytest.raises(ValueError, match="The fovea, with 0.1 mm about it, does not lie"):
            ca.avascular_zone(beside)


def test_a_band_about_the_zone_is_measured_where_a_network_holds_all_of_it() -> None:
    # a field of 1 mm at the fovea holds, with its margin of 0.1 mm, x and y from -0.6 to
    # 0.6: a ring of 0.3 mm and circles of capillaries at 0.36 and at 0.55 mm
    sketch = about_the_fovea(axes=None, side=1.0)
    circle(sketch, 0.36, bed=SUPERFICIAL)
    circle(sketch, 0.55, bed=INTERMEDIATE)
    net = sketch.network()
    assert net.held() == pytest.approx((-0.6, -0.6, 0.6, 0.6))
    inner, around = 0.3 - LINE, 2 * math.pi

    def band(lo: float, hi: float) -> float:
        return math.pi * ((inner + hi) ** 2 - (inner + lo) ** 2)

    # bands that end before the margin does are measured, the last of them 11 um before
    bands = ca.lengths_about_the_zone(net, bands_um=((0, 45), (0, 200), (200, 290)))
    expected = {
        "0-45": (band(0, 0.045), around * 0.3, 0.0),
        "0-200": (band(0, 0.2), around * (0.3 + 0.36), 0.0),
        "200-290": (band(0.2, 0.29), 0.0, around * 0.55),
    }
    for name, (area, superficial, intermediate) in expected.items():
        assert bands.loc[name, "area_mm2"] == pytest.approx(area, rel=0.01), name
        assert bands.loc[name, "bed_1"] == pytest.approx(superficial / area, rel=0.01), name
        assert bands.loc[name, "bed_2"] == pytest.approx(intermediate / area, rel=0.01), name
    # the band from 200 to 600 um reaches 0.9 mm from the fovea, and the network holds
    # 0.66 of its 1.76 mm^2. There the circle at 0.55 mm is a bed of 5.3 mm per mm^2;
    # over the area of the whole band it would be one of 2.0
    field = (
        r"its field of 1 mm at \(0, 0\) with its margin of 0.1 mm, x from -0.6 to 0.6 and "
        r"y from -0.6 to 0.6 mm\. No vessel is measured where a network has none to show\."
    )
    with pytest.raises(
        ValueError,
        match="The band from 200 to 600 um outside the outline of the avascular zone does "
        "not lie in what the network holds: " + field,
    ):
        ca.lengths_about_the_zone(net, bands_um=((200, 600),))
    # so is a band that ends 9 um beyond the margin, wherever it stands among the bands
    with pytest.raises(ValueError, match="The band from 200 to 310 um outside the outline"):
        ca.lengths_about_the_zone(net, bands_um=((0, 200), (200, 310)))
    # and one that begins at the outline
    with pytest.raises(ValueError, match="The band from 0 to 310 um outside the outline"):
        ca.lengths_about_the_zone(net, bands_um=((0, 310),))
    # the plateau that the speed in the ring is held against is such a band too
    with pytest.raises(ValueError, match="The band from 400 to 1000 um outside the outline"):
        ca.ring_speed(net)

    # a band reaches as far as the picture of 2 mm about the fovea: a network that holds
    # that picture and no more holds every band, and one that holds less not the plateau
    exactly = about_the_fovea(axes=None, side=1.8)
    less = about_the_fovea(axes=None, side=1.6)
    for sketch in (exactly, less):
        circle(sketch, 0.75, bed=SUPERFICIAL)
    net = exactly.network()
    assert net.held() == pytest.approx((-1.0, -1.0, 1.0, 1.0))
    measured = ca.lengths_about_the_zone(net)
    assert list(measured.index) == ["0-45", "0-200", "400-1000"]
    # the plateau on the picture: the ring between the circles of 0.7 and of 1.3 mm, less
    # the four segments of it that lie beyond the sides of the square of 2 mm
    far = inner + 1.0
    beyond_a_side = far**2 * math.acos(1 / far) - math.sqrt(far**2 - 1)
    plateau = band(0.4, 1.0) - 4 * beyond_a_side
    assert measured.loc["400-1000", "area_mm2"] == pytest.approx(plateau, rel=0.005)
    assert measured.loc["400-1000", "bed_1"] == pytest.approx(
        around * 0.75 / plateau, rel=0.005
    )
    with pytest.raises(
        ValueError,
        match="The band from 400 to 1000 um outside the outline of the avascular zone does "
        r"not lie in what the network holds: its field of 1.6 mm at \(0, 0\) with its margin "
        "of 0.1 mm, x from -0.9 to 0.9 and y from -0.9 to 0.9 mm",
    ):
        ca.lengths_about_the_zone(less.network())

    # a band is held by where it lies, in x and in y. An oval ring that stands upright, in
    # a field that reaches with its margin 0.35 mm temporal of the fovea and 0.7 mm above
    # and below it: a band of 100 um reaches 0.3 mm to either side and 0.5 mm up and down
    oval = about_the_fovea(axes=(0.4, 0.2), turned=90.0, side=1.2, centre=(0.35, 0.0))
    net = oval.network()
    assert net.held() == pytest.approx((-0.35, -0.7, 1.05, 0.7))
    beside = ca.lengths_about_the_zone(net, bands_um=((0, 100),))
    # the area within a distance of a convex outline: its perimeter times the distance,
    # and a circle of that radius
    area = perimeter_of_an_ellipse(0.4 - LINE, 0.2 - LINE) * 0.1 + math.pi * 0.1**2
    assert beside.loc["0-100", "area_mm2"] == pytest.approx(area, rel=0.005)
    assert beside.loc["0-100", "bed_1"] == pytest.approx(
        perimeter_of_an_ellipse(0.4, 0.2) / area, rel=0.005
    )

    # and it is held to the pixel of the picture, on each of the four sides: pixel (row,
    # column) has its centre (column + 0.5, row + 0.5) um from the corner at (-1, -1) mm
    sketch = Sketch(centre=(0.1, -0.2), side=1.0, margin=0.1)
    depth = BED_DEPTH[SUPERFICIAL]
    sketch.vessel([(0.0, 0.0, depth), (0.05, 0.0, depth)])
    net = sketch.network()
    assert net.held() == pytest.approx((-0.5, -0.8, 0.7, 0.4))

    def two_pixels(x: float, y: float) -> np.ndarray:
        """A band of two pixels: the one at the fovea and the one at a place."""
        picture = np.zeros((2000, 2000), dtype=bool)
        picture[1000, 1000] = True
        picture[math.floor(1000 * (y + 1)), math.floor(1000 * (x + 1))] = True
        return picture

    for x, y in ((-0.4995, 0.0), (0.6995, 0.0), (0.0, -0.7995), (0.0, 0.3995)):
        ca._require_band(net, two_pixels(x, y), 0.0, 45.0)
    for x, y in ((-0.5005, 0.0), (0.7005, 0.0), (0.0, -0.8005), (0.0, 0.4005)):
        with pytest.raises(
            ValueError,
            match=r"The band from 0 to 45 um outside the outline of the avascular zone does "
            r"not lie in what the network holds: its field of 1 mm at \(0.1, -0.2\) with its "
            "margin of 0.1 mm, x from -0.5 to 0.7 and y from -0.8 to 0.4 mm",
        ):
            ca._require_band(net, two_pixels(x, y), 0.0, 45.0)
    # a band without a pixel lies nowhere, and is not refused
    ca._require_band(net, np.zeros((2000, 2000), dtype=bool), 0.0, 45.0)


def test_collecting_venules_per_area_are_those_of_a_ring_that_the_field_holds() -> None:
    # two collecting venules of an eye, 0.3 and 0.58 mm from the fovea
    eye = Sketch(side=3.0, margin=0.1)
    deep = BED_DEPTH[DEEP]
    for x in (0.3, -0.58):
        eye.vessel([(x - 0.05, 0.0, deep), (x, 0.0, deep)], bed=DEEP, flow=Q)
        eye.vessel(
            [(x, 0.0, deep), (x, 0.02, 0.07)], role=VENULE_BETWEEN, radius=0.009, flow=Q
        )
    ring = (0.2, 0.6)
    area = math.pi * (0.6**2 - 0.2**2)
    whole = ca.collecting_venules(eye.network(), ring=ring)
    assert whole["feet"] == 2 and whole["per_mm2"] == pytest.approx(2 / area)
    # a field of 1 mm holds that ring with its margin of 0.1 mm, but not the capillary
    # that brings blood of the deep bed to the venule in the margin, whose middle lies 5 um
    # beyond the cut: what such a network shows in the ring is half of what the eye has
    # there, and it gives no number for it
    part = eye.cut_out((0.0, 0.0), 1.0, 0.1).network()
    assert part.piece_count == 3 and part.holds((-0.6, -0.6, 0.6, 0.6))
    found = ca.collecting_venules(part, ring=ring)
    assert found["feet"] == 1 and math.isnan(found["per_mm2"])
    # a ring that ends where the field ends is counted
    within = ca.collecting_venules(part, ring=(0.2, 0.5))
    assert within["per_mm2"] == pytest.approx(1 / (math.pi * (0.5**2 - 0.2**2)))


def test_a_bed_label_and_a_choice_of_pieces_are_those_of_the_network(
    comb: tuple[ca.Network, list[tuple[Point, Point]]],
) -> None:
    net, _ = comb
    labels = (
        "The bed labels of a network are 0 .nerve fibre layer., 1 .superficial., 2 "
        ".intermediate., 3 .deep. and 4 .between beds.; got "
    )
    for bed in (5, -1, 1.0, True, "deep", None):
        for measure in (
            lambda label: ca.bed_loops(net, label, (0.0, 0.0), 0.6),
            lambda label: ca.bed_cover(net, label),
            lambda label: ca.slab_shares(net, label),
            lambda label: ca.largest_part(net, label),
        ):
            with pytest.raises(ValueError, match=labels):
                measure(bed)
    assert ca.bed_cover(net, np.int8(SUPERFICIAL)) == 1.0
    assert ca.largest_part(net, CONNECTING)["parts"] == 0

    every = np.ones(net.piece_count, dtype=bool)
    chosen = (
        f"Pieces are chosen with one truth value for each of the {net.piece_count} pieces "
        "of the network; got an array of the type "
    )
    for pieces in (every[:-1], every.astype(int), np.flatnonzero(every), [True, False], 1):
        for measure in (
            lambda choice: ca.loops(net, choice, (0.0, 0.0), 0.6),
            lambda choice: ca.avascular_zone(net, choice),
            lambda choice: ca.vessels_between_junctions(net, choice),
            lambda choice: ca.artery_vein_crossings(net, choice),
            lambda choice: ca.circle_crossings(net, 0.3, choice),
        ):
            with pytest.raises(ValueError, match=chosen):
                measure(pieces)
    # the truth values may come as a list
    assert same(
        ca.loops(net, every.tolist(), (0.0, 0.0), 0.6), ca.loops(net, every, (0.0, 0.0), 0.6)
    )


def test_a_long_piece_is_measured_wherever_its_parts_lie() -> None:
    # one piece of 1.2 mm whose middle lies 0.85 mm from the window that it ends in
    sketch = Sketch(centre=(0.5, 0.0), side=2.0, margin=0.1)
    sketch.vessel([(0.25, 0.0, BED_DEPTH[DEEP]), (1.45, 0.0, BED_DEPTH[DEEP])], bed=DEEP)
    net = sketch.network()
    assert ca.bed_lengths(net, (0.0, 0.0), 0.6).loc[DEEP, "vessels"] == pytest.approx(
        0.05 / 0.36, rel=1e-6
    )
    assert ca.capillary_lumen(net, (0.0, 0.0), 0.6).loc[DEEP, "mean_um"] == pytest.approx(7.0)
    assert ca.bed_depths(net, (0.0, 0.0), 0.6).loc[DEEP, "capillaries"] == pytest.approx(
        0.05 / 0.36, rel=1e-6
    )
    peaks = ca.depth_profile_peaks(net, (0.0, 0.0), 0.6)
    assert [peak["depth_um"] for peak in peaks] == [157.5]
    assert ca.lengths_about_the_fovea(net, rings_um=((200, 300),)).loc[
        "200-300", "bed_3"
    ] == pytest.approx(0.05 / (math.pi * 0.05), rel=1e-6)


# ----------------------------------------------------------------------------
# one vessel of every role
# ----------------------------------------------------------------------------
CAPILLARY_ROLES = (CAPILLARY, RING, INNERMOST, RADIAL, BETWEEN)
THIN, WIDE = 0.003, 0.006


def one_of_every_role() -> tuple[Sketch, dict[int, float]]:
    """A network with one vessel of every role, and the length of each on the
    projection. A terminal ring of 0.3 mm about the fovea, with four parts of blood.
    Above it a kept artery. From its middle an arteriole of the superficial bed feeds a
    capillary of that bed, which a venule of the bed drains. From its end an arteriole
    between beds goes down to an innermost capillary of the intermediate bed; a
    capillary between beds takes its blood on to a collecting venule of the deep bed,
    and from the foot of that a venule between beds takes it up to the tip of the stem
    of a vein. Beside them lies a radial capillary of the nerve fibre layer.

    The two arterioles, the venule of the bed and the collecting venule have a lumen
    of 6 um and the capillary of the superficial bed one of 12 um: by its lumen each
    would be taken for what it is not."""
    sketch = about_the_fovea(axes=None, flow=4 * Q)
    d, radial = ON_TOP, BED_DEPTH[NFL_BED]
    upper, middle, deep = (BED_DEPTH[bed] for bed in (SUPERFICIAL, INTERMEDIATE, DEEP))
    sketch.drawn(
        [(-0.6, 1.0, d), (0.0, 1.0, d), (0.6, 1.0, d)], ARTERY, 0.020, flow=[3 * Q, 2 * Q]
    )
    sketch.vessel([(0.0, 1.0, d), (0.0, 0.85, upper)], role=ARTERIOLE, radius=THIN, flow=Q)
    sketch.vessel([(0.0, 0.85, upper), (0.2, 0.85, upper)], radius=WIDE, flow=Q)
    sketch.vessel(
        [(0.2, 0.85, upper), (0.2, 0.75, upper)], role=VENULE, radius=THIN, flow=Q, pathway=2
    )
    sketch.vessel(
        [(0.6, 1.0, d), (0.6, 0.95, middle)],
        role=ARTERIOLE_BETWEEN,
        radius=THIN,
        flow=2 * Q,
        pathway=1,
    )
    sketch.vessel([(0.6, 0.95, middle), (0.75, 0.95, middle)], role=INNERMOST, flow=2 * Q)
    sketch.vessel([(0.75, 0.95, middle), (0.75, 0.9, deep)], role=BETWEEN, flow=2 * Q)
    sketch.vessel(
        [(0.75, 0.9, deep), (0.75, 0.7, deep)],
        role=COLLECTING,
        radius=THIN,
        flow=2 * Q,
        pathway=3,
    )
    sketch.vessel(
        [(0.75, 0.7, deep), (0.75, 0.6, d)],
        role=VENULE_BETWEEN,
        radius=0.009,
        flow=2 * Q,
        pathway=3,
    )
    # the stem is drawn from the side of its parent, and its blood runs the other way
    sketch.drawn(
        [(0.75, 0.45, d), (0.75, 0.6, d)], VEIN, 0.006, role=STEM, flow=-2 * Q, pathway=3
    )
    sketch.vessel([(-0.4, 0.85, radial), (-0.1, 0.85, radial)], role=RADIAL, flow=0.5 * Q)
    lengths = {
        KEPT: 1.2,
        STEM: 0.15,
        ARTERIOLE: 0.15,
        VENULE: 0.1,
        ARTERIOLE_BETWEEN: 0.05,
        VENULE_BETWEEN: 0.1,
        COLLECTING: 0.2,
        CAPILLARY: 0.2,
        RING: 720 * 2 * 0.3 * math.sin(math.pi / 720),
        INNERMOST: 0.15,
        RADIAL: 0.3,
        BETWEEN: 0.05,
    }
    return sketch, lengths


def test_a_network_with_one_vessel_of_every_role_is_read_by_the_numbers_of_the_roles() -> (
    None
):
    sketch, length = one_of_every_role()
    net = sketch.network()
    made = ca.vessels_between_junctions(net)
    assert sorted(set(net.role.tolist())) == list(range(len(interchange.ROLES)))
    assert sorted(made["role"]) == list(range(2, 12))
    assert dict(zip(made["role"], made["bed"])) == {
        ARTERIOLE: SUPERFICIAL,
        VENULE: SUPERFICIAL,
        ARTERIOLE_BETWEEN: CONNECTING,
        VENULE_BETWEEN: CONNECTING,
        COLLECTING: DEEP,
        CAPILLARY: SUPERFICIAL,
        RING: SUPERFICIAL,
        INNERMOST: INTERMEDIATE,
        RADIAL: NFL_BED,
        BETWEEN: CONNECTING,
    }

    # the drawn vessels are the roles 0 and 1, and the capillaries the roles 7 to 11
    assert CAPILLARY_ROLES == (7, 8, 9, 10, 11)
    assert np.array_equal(net.drawn, np.isin(net.role, (0, 1)))
    assert np.array_equal(net.kept, net.role == 0) and net.kept.sum() == 2
    assert np.array_equal(net.made, net.role >= 2)
    assert np.array_equal(net.capillary, np.isin(net.role, CAPILLARY_ROLES))
    # whatever their lumen: under 10 um are four vessels that are no capillaries, and
    # one capillary is wider
    thin = net.diameter_um < 10.0
    assert thin[np.isin(net.role, (ARTERIOLE, VENULE, ARTERIOLE_BETWEEN, COLLECTING))].all()
    assert not thin[net.role == CAPILLARY].any()

    def of(*roles: int) -> float:
        return sum(length[role] for role in roles)

    # the lengths of the field by label: of all vessels that are not drawn, of the
    # capillaries among them, and of the drawn vessels by their two roles
    area = 2.4**2
    by_label = ca.bed_lengths(net, (0.0, 0.0), 2.4) * area
    labelled = {
        NFL_BED: (RADIAL,),
        SUPERFICIAL: (ARTERIOLE, VENULE, CAPILLARY, RING),
        INTERMEDIATE: (INNERMOST,),
        DEEP: (COLLECTING,),
        CONNECTING: (ARTERIOLE_BETWEEN, VENULE_BETWEEN, BETWEEN),
    }
    for label, roles in labelled.items():
        assert by_label.loc[label, "vessels"] == pytest.approx(of(*roles)), label
        assert by_label.loc[label, "capillaries"] == pytest.approx(
            of(*(role for role in roles if role in CAPILLARY_ROLES)), abs=1e-12
        ), label
    assert by_label.loc[SUPERFICIAL, "stems"] == pytest.approx(length[STEM])
    assert by_label.loc[SUPERFICIAL, "kept_segments"] == pytest.approx(length[KEPT])
    assert (by_label.drop(index=SUPERFICIAL)[["stems", "kept_segments"]] == 0).all().all()
    by_depth = ca.depth_layer_lengths(net, (0.0, 0.0), 2.4)
    assert by_depth["drawn_vessels"].sum() * area == pytest.approx(of(KEPT, STEM))
    assert by_depth["capillaries"].sum() * area == pytest.approx(of(*CAPILLARY_ROLES))
    assert by_depth["vessels"].sum() * area == pytest.approx(of(*range(2, 12)))

    # the lumen of the capillaries: with the label of the superficial bed the ring of 7 um
    # and the capillary of 12, and not the arteriole and the venule of 6; the deep label
    # has a collecting venule and no capillary
    lumen = ca.capillary_lumen(net, (0.0, 0.0), 2.4)
    assert lumen.loc[SUPERFICIAL, "mean_um"] == pytest.approx(
        (7.0 * length[RING] + 12.0 * length[CAPILLARY]) / of(RING, CAPILLARY)
    )
    assert lumen.loc[
        [NFL_BED, INTERMEDIATE, CONNECTING], "mean_um"
    ].tolist() == pytest.approx([7.0, 7.0, 7.0])
    assert math.isnan(lumen.loc[DEEP, "mean_um"])
    # the capillaries of the beds, each a vessel between two junctions: three with two
    # ends; and with their blood four, the ring among them
    shapes = ca.capillary_shapes(net)
    assert shapes["vessels"] == 3
    assert shapes["length_um"] == pytest.approx(1000 * of(CAPILLARY, INNERMOST, RADIAL) / 3)
    flow = ca.capillary_flow(net)
    assert flow["beds"]["vessels"].tolist() == [1, 2, 1, 0]
    in_the_ring = 4 * Q / (math.pi * 0.0035**2)
    assert flow["near_the_fovea"]["vessels"] == 1
    assert flow["near_the_fovea"]["speed_mm_s"] == pytest.approx(in_the_ring)
    assert ca.nerve_fibre_bed(net)["length_mm"] == pytest.approx(length[RADIAL])

    # the ring is the role 8: its pieces, and its blood against that of the capillary of
    # the superficial bed 0.55 mm outside it. The arteriole and the venule of that bed
    # and the radial capillary lie as far out, and are not what the ring is held against
    ring = ca.terminal_ring(net)
    assert (ring["pieces"], ring["closed"]) == (720, True)
    assert ring["length_mm"] == pytest.approx(length[RING])
    speed = ca.ring_speed(net)
    assert speed["ring_mm_s"] == pytest.approx(in_the_ring)
    assert speed["plateau_mm_s"] == pytest.approx(Q / (math.pi * WIDE**2))
    # between 0.8 and 1 mm from the fovea: the radial capillary, the capillary of the
    # superficial bed without the arteriole and the venule beside it, and the stem
    rings = ca.lengths_about_the_fovea(net, rings_um=((800, 1000),))
    between = math.pi * (1.0**2 - 0.8**2)
    assert rings.loc["800-1000", "bed_0"] * between == pytest.approx(length[RADIAL])
    assert rings.loc["800-1000", "bed_1"] * between == pytest.approx(length[CAPILLARY])
    assert rings.loc["800-1000", "drawn_vessels"] * between == pytest.approx(length[STEM])
    assert rings.loc["800-1000", ["bed_2", "bed_3"]].tolist() == [0, 0]

    # the arterioles are the roles 2 and 4: one pathway meets the superficial bed first
    # and one the intermediate bed. The venule between beds has a pathway and stands on a
    # drawn vessel as they do, and is followed by nobody
    assert ca.first_beds(net) == {
        "pathways": 2,
        "connections": 2,
        "counts": {"superficial": 1, "intermediate": 1, "deep": 0, "nowhere": 0},
        "superficial": pytest.approx(0.5),
        "intermediate": pytest.approx(0.5),
        "deep": 0.0,
    }
    # the blood of the deep bed is brought by a capillary between beds, role 11, and by
    # no arteriole between beds, role 4; were that capillary such an arteriole, all of it
    # would be
    assert ca.deep_bed_inflow(net) == {
        "entering": pytest.approx(2 * Q),
        "appearing": 0.0,
        "through_arterioles_between_beds": 0.0,
        "not_through_arterioles_between_beds": 1.0,
    }
    widened = np.where(net.role == BETWEEN, ARTERIOLE_BETWEEN, net.role)
    by_arterioles = ca.deep_bed_inflow(dataclasses.replace(net, role=widened))
    assert by_arterioles["through_arterioles_between_beds"] == 1.0
    assert by_arterioles["not_through_arterioles_between_beds"] == 0.0
    # the collecting venule of the deep bed, role 6, meets its venule between beds,
    # role 5, at its foot
    assert ca.collecting_venules(net, ring=(0.5, 1.2)) == {
        "feet": 1.0,
        "per_mm2": pytest.approx(1 / (math.pi * (1.2**2 - 0.5**2))),
        "lumen_um": pytest.approx(18.0),
        "lumen_sd_um": 0.0,
        "labelled": 1.0,
    }

    # the kept segments are the role 0 and the stems the role 1: across the circle of
    # 0.95 mm runs the stem alone, across that of 1.1 mm the kept artery, twice
    assert ca.circle_crossings(net, radius=0.95) == {"arteries": 0.0, "veins": 0.0}
    assert ca.circle_crossings(net, radius=0.95, pieces=net.drawn) == {
        "arteries": 0.0,
        "veins": 1.0,
    }
    assert ca.circle_crossings(net, radius=1.1) == {"arteries": 2.0, "veins": 0.0}
    beside = ca.free_zone(net, leave_out=())
    assert beside.loc["stems", "vessel_mm"] == pytest.approx(length[STEM], abs=0.004)
    assert beside.loc["kept arteries of 30 to 45 um", "vessel_mm"] == pytest.approx(
        length[KEPT], abs=0.004
    )
    # the end of the kept artery and the tip of the stem each have a vessel on them, two
    # arterioles take blood from the artery, and one venule brings blood to the stem
    tips = ca.bare_tips(net)
    assert (tips["arterial_tips"], tips["venous_tips"], tips["bare"]) == (1, 1, 0)
    assert ca.ties_against_the_flow(net) == {
        "on_veins": 1.0,
        "veins_giving": 0.0,
        "veins_giving_share": 0.0,
        "on_arteries": 2.0,
        "arteries_taking": 0.0,
        "arteries_taking_share": 0.0,
    }
    assert ca.junctions(net)["junctions"] == 0


# ----------------------------------------------------------------------------
# networks that a model made
# ----------------------------------------------------------------------------
# Three earlier generators of capillary beds, none of them in this package, each made
# the network of the field of 6 mm at the fovea of eye 2001. The numbers below were
# measured on those networks by an earlier implementation of the definitions of this
# module, and are given as it reported them, to four significant digits. The networks are
# no part of the package (63 MB): the test reads them from the cache directory of the
# reference data and is skipped where they are not.
EARLIER_FIELD = "fovea6_2001"
# beds 0 to 3 in the window of 1 mm at 2 mm nasal: capillary length per area, the mean
# lumen of the capillaries, and count, mean area and enclosed share of the loops of the
# vessels of the bed that are not drawn, between centrelines and from wall to wall
EARLIER_BEDS = {
    "mesh": [
        (10.99, 6.959, (22, 9155.0, 0.2015), (22, 7596.0, 0.1671)),
        (22.93, 6.743, (126, 3737.0, 0.471), (119, 3132.0, 0.373)),
        (18.09, 6.755, (55, 13156.7, 0.7236), (55, 11505.2, 0.6328)),
        (19.63, 6.445, (63, 10473.0, 0.6598), (63, 9062.0, 0.5709)),
    ],
    "units": [
        (19.28, 5.842, (18, 3472.0, 0.06265), (16, 4721.0, 0.07566)),
        (21.08, 6.117, (89, 4609.0, 0.4103), (88, 3770.0, 0.3318)),
        (22.19, 6.283, (88, 7713.0, 0.6789), (88, 6590.0, 0.58)),
        (20.8, 6.188, (73, 8522.0, 0.6224), (69, 7796.0, 0.5381)),
    ],
    "growth": [
        (21.22, 6.638, (41, 3791.0, 0.1556), (35, 3469.0, 0.1215)),
        (22.51, 6.747, (85, 6640.0, 0.5646), (83, 5675.0, 0.4711)),
        (20.51, 7.01, (70, 9728.0, 0.681), (70, 8386.0, 0.5871)),
        (18.3, 7.11, (65, 11075.5, 0.72), (61, 10343.1, 0.6311)),
    ],
}
# the same window: the drawn vessels per area, and the loops of all vessels with the label
# of the superficial bed, the drawn ones among them, between centrelines and from wall to
# wall; the avascular zone: its area, its axis ratio, the largest circle in it and its
# acircularity followed at 10 um; junctions per area and the share with four vessels or
# more; ties on veins and those that give blood, ties on arteries and those that take it;
# the pressures of the trees where blood leaves the arteries and enters the veins; pairs of
# a drawn artery and a drawn vein that cross, and those whose lumens run through each other
EARLIER_REST = {
    "mesh": {
        "drawn": 7.479,
        "with_the_drawn": ((180, 3193.0, 0.5752), (151, 2878.0, 0.4352)),
        "zone": (0.2503, 1.36, 489.2, 1.228),
        "junctions": (700.5, 0.08236),
        "ties": (787, 6, 919, 26),
        "pressures": (47.25, 21.42),
        "lumens": (228, 104, 78.57),
    },
    "units": {
        "drawn": 7.481,
        "with_the_drawn": ((142, 4193.0, 0.5958), (125, 3520.0, 0.4401)),
        "zone": (0.2697, 1.159, 472.8, 1.201),
        "junctions": (404.0, 0.5219),
        "ties": (1184, 41, 860, 46),
        "pressures": (20.09, 2.347),
        "lumens": (228, 0, 0.0),
    },
    "growth": {
        "drawn": 7.479,
        "with_the_drawn": ((164, 4440.0, 0.7294), (146, 3671.0, 0.5366)),
        "zone": (0.3099, 1.136, 527.0, 1.153),
        "junctions": (648.2, 0.2373),
        "ties": (826, 8, 664, 0),
        "pressures": (52.03, 22.85),
        "lumens": (228, 33, 26.39),
    },
}


def an_earlier_network(design: str) -> ca.Network:
    """The network of one earlier generator, or a skip where it is not cached. Its files
    are those of a first draft of the format: a piece of the role 0 is a drawn vessel;
    of the others a capillary is one with a lumen under 10 um, whatever its label, and
    a vessel between two junctions has to be found. A wider one is given the role of an
    arteriole or of a venule by its kind, which is all that is asked of it here: that it
    is made, and no capillary."""
    from scipy import sparse
    from scipy.sparse import csgraph

    from vivarium_eye_vessels.vnv import reference_data

    directory = reference_data.get_cache_dir() / "capillary_networks" / design
    paths = [
        directory / f"{EARLIER_FIELD}{ending}"
        for ending in ("_nodes.parquet", "_segments.parquet", ".json")
    ]
    for path in paths:
        if not path.is_file():
            pytest.skip(f"not cached: {path}")
    nodes, segments = pd.read_parquet(paths[0]), pd.read_parquet(paths[1])
    meta = json.loads(paths[2].read_text(encoding="utf-8"))
    ids = pd.Index(nodes.index)
    a, b = ids.get_indexer(segments["a"].to_numpy()), ids.get_indexer(
        segments["b"].to_numpy()
    )
    radius = segments["radius"].to_numpy(float)
    kind = segments["kind"].to_numpy(np.int8)
    drawn = segments["role"].to_numpy() == KEPT
    role = np.full(len(segments), VENULE_BETWEEN, dtype=np.int8)
    role[kind == ARTERY] = ARTERIOLE
    role[kind == VEIN] = VENULE
    role[2000.0 * radius < 10.0] = CAPILLARY
    role[drawn] = KEPT
    # two made pieces are one vessel where they meet alone and off the drawn vessels
    degree = np.bincount(np.concatenate([a, b]), minlength=len(nodes))
    on_drawn = np.bincount(np.concatenate([a[drawn], b[drawn]]), minlength=len(nodes)) > 0
    made = np.flatnonzero(~drawn)
    ends = np.concatenate([a[made], b[made]])
    piece = np.concatenate([np.arange(len(made)), np.arange(len(made))])
    through = (degree[ends] == 2) & ~on_drawn[ends]
    piece = piece[through][np.argsort(ends[through], kind="stable")]
    joined = sparse.coo_matrix(
        (np.ones(len(piece) // 2, np.int8), (piece[0::2], piece[1::2])),
        shape=(len(made), len(made)),
    )
    strand = np.full(len(segments), -1, dtype=np.int64)
    strand[made] = csgraph.connected_components(joined, directed=False)[1]
    if "tree_node" in nodes:
        rows = nodes["tree_node"].to_numpy(np.int64)
    else:
        rows = np.where(on_drawn, np.arange(len(nodes)), -1)
    return ca.Network(
        x=nodes["x"].to_numpy(float),
        y=nodes["y"].to_numpy(float),
        depth=nodes["depth"].to_numpy(float),
        pressure=nodes["pressure"].to_numpy(float),
        tree_node=rows,
        a=a,
        b=b,
        radius=radius,
        kind=kind,
        bed=segments["bed"].to_numpy(np.int8),
        role=role,
        flow=segments["flow"].to_numpy(float),
        speed=segments["speed"].to_numpy(float),
        strand=strand,
        pathway=np.full(len(segments), -1, dtype=np.int64),
        tree_segment=np.where(drawn, 0, -1).astype(np.int64),
        meta=meta,
    )


@pytest.mark.parametrize("design", list(EARLIER_BEDS))
def test_a_network_that_a_model_made_is_measured_as_it_was_before(design: str) -> None:
    net = an_earlier_network(design)

    def as_reported(value: float) -> Any:
        """A number that was reported to four significant digits."""
        return pytest.approx(value, rel=6e-4, abs=1e-12)

    def reported(found: dict[str, float], loops: tuple[int, float, float]) -> None:
        count, mean, share = loops
        assert found["loops"] == count
        assert found["mean_um2"] == as_reported(mean)
        assert found["share_enclosed"] == as_reported(share)

    assert (net.centre, net.side) == ((0.0, 0.0), 6.0)
    lengths, lumens = ca.bed_lengths(net), ca.capillary_lumen(net)
    for bed, (capillaries, lumen, between, wall_to_wall) in enumerate(EARLIER_BEDS[design]):
        assert lengths.loc[bed, "capillaries"] == as_reported(capillaries), bed
        assert lumens.loc[bed, "mean_um"] == as_reported(lumen), bed
        of_the_bed = (net.bed == bed) & net.made
        reported(ca.loops(net, of_the_bed), between)
        # of the lumens only those of the window are drawn: with every lumen that reaches
        # into it, bed 3 of the first network has 64 loops here, not 63
        reported(ca.loops(net, of_the_bed, wall_to_wall=True), wall_to_wall)
    rest = EARLIER_REST[design]
    drawn = lengths.loc[SUPERFICIAL, ["kept_segments", "stems"]].sum()
    assert drawn == as_reported(rest["drawn"])
    with_the_drawn = ca.bed_loops(net, SUPERFICIAL)
    reported(with_the_drawn["between_centrelines"], rest["with_the_drawn"][0])
    reported(with_the_drawn["wall_to_wall"], rest["with_the_drawn"][1])

    zone = ca.avascular_zone(net)
    measures = ("area_mm2", "axis_ratio", "largest_circle_um", "acircularity_10um")
    assert zone["closed"]
    assert [zone[name] for name in measures] == [as_reported(value) for value in rest["zone"]]

    junctions = ca.junctions(net)
    assert (junctions["per_mm2"], junctions["four_or_more"]) == tuple(
        as_reported(value) for value in rest["junctions"]
    )
    ties = ca.ties_against_the_flow(net)
    assert (
        ties["on_veins"],
        ties["veins_giving"],
        ties["on_arteries"],
        ties["arteries_taking"],
    ) == rest["ties"]
    pressures = ca.pressures(net)
    assert (pressures["arterial"], pressures["venous"]) == tuple(
        as_reported(value) for value in rest["pressures"]
    )
    through = ca.overlapping_lumens(net)
    assert (through["pairs"], through["overlapping"]) == rest["lumens"][:2]
    if rest["lumens"][1]:
        assert through["deepest_um"] == as_reported(rest["lumens"][2])
    else:
        assert (
            through["deepest_um"] == 0.0 and math.copysign(1.0, through["deepest_um"]) == 1.0
        )
