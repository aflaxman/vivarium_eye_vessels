"""Measurements on a three-dimensional network, each on a network whose answer is known.

The networks of these tests are drawn by hand: a honeycomb, whose length per area and
whose loops follow from the length of its edges; sheets of it at the depths of the beds;
a mesh of squares, a ladder and rows, in which a vessel runs straight on or does not;
rings and circles about the fovea, and spokes and circles about a place; straight
vessels with capillaries at known distances; rungs whose speeds Poiseuille's law gives;
vessels that cross at depths that were chosen; and small graphs in which the blood, or
the way that it cannot take, can be followed with a pencil. ``Sketch`` writes them out by
the rules of the exchange format, and the format accepts them. What a measurement should
give is computed here from the geometry that was drawn, never by the function that is
tested. The last test measures three networks that generators of capillary beds made,
where they are cached.

Every test runs with numpy raising where it would otherwise warn, as it does in a
simulation.
"""

import dataclasses
import inspect
import json
import math
from pathlib import Path
from typing import Any, Iterator, Sequence

import numpy as np
import pandas as pd
import pytest

from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    bed_params,
    fields,
    hemo,
    interchange,
    layers,
    plexus,
    tissue,
)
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
    [f"A{k}" for k in range(1, 11)]
    + [f"B{k}" for k in range(1, 5)]
    + [f"C{k}" for k in range(1, 8)]
    + [f"D{k}" for k in range(1, 8)]
    + [f"E{k}" for k in range(1, 9)]
    + [f"F{k}" for k in range(1, 10)]
    + [f"G{k}" for k in range(1, 9)]
    + [f"H{k}" for k in (1, 2, 3, 5, 6, 7, 8, 9)]
    + [f"I{k}" for k in range(1, 5)]
    + ["K1"]
    + [f"L{k}" for k in range(1, 4)]
    + [f"M{k}" for k in range(1, 4)]
)

# The 72 targets once more: the value, the tolerance for the mean of eight eyes, the
# source that is named, and what the value is. Who changes a target changes it here too.
ROSE_O = "ROSE-O: Ma 2021, Hao 2022, doi:10.5281/zenodo.12775880"
CROSSINGS_MARKED = "17.2 with a standard deviation of 8.4, marked on 39 images"
NO_TOLERANCE = "none is given"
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
    "A8": ("0.10 in living eyes, 16 of them", NO_TOLERANCE, "Pinhas 2014", "measured"),
    "A9": ("0.88, at 2 mm from the fovea", "reported", "Chan 2012", "measured"),
    "A10": ("0", NO_TOLERANCE, "", "required"),
    "B1": ("30.3 to 34.0 mm per mm^2", "28 to 37 mm per mm^2", "Tam 2010", "measured"),
    "B2": ("0.78", "within 0.08", "Rosen 2019", "measured"),
    "B3": (
        "35 and 46 mm per mm^2, in one focal plane",
        "within 20 %",
        "Pinhas 2014",
        "measured",
    ),
    "B4": (
        "below 0.5 (0.30, and 0.39 to 0.46); about 0.4 in the bands (0.40 and 0.41 within 60 um of the border)",
        NO_TOLERANCE,
        "hand tracings of capillaries, regions 1 to 30 of Giarratano 2020, doi:10.1167/tvst.9.13.5: measured twice, each time with another code, and not verified since",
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
    "D7": ("1: the declared outline is the label of the zone", "reported", "", "required"),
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
    "E7": ("1.53; 0.85 to 0.97", NO_TOLERANCE, "An 2020, Cabral 2022", "measured"),
    "E8": (
        "above 0.5: the bed is described as vortices about its venules (Xu 2019), without a number",
        NO_TOLERANCE,
        "",
        "unsourced",
    ),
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
    "G5": ("0; 0", "0; 0", "", "required"),
    "G6": ("0", "0", "", "required"),
    "G7": (
        "4.4 mm per mm^2, for vessels drawn 3 pixels wide or wider",
        "reported",
        ROSE_O,
        "measured",
    ),
    "G8": (
        "13.7 to 15.5 vessels stand out in all on pictures of the superficial slab of two devices, 9.6 of them 26 um wide or wider: a count on pictures, not on a graph",
        "reported",
        "",
        "unsourced",
    ),
    "H1": ("0; 0", "0; 0", "", "required"),
    "H2": ("0", "0", "", "required"),
    "H3": ("0; 0", "at most 0.5 %; 0", "", "required"),
    "H5": ("near 1", "at least 0.95", "", "required"),
    "H6": ("0", "at most 10", "", "required"),
    "H7": ("0", NO_TOLERANCE, "", "required"),
    "H8": ("0", NO_TOLERANCE, "", "required"),
    "H9": ("0 each", NO_TOLERANCE, "", "required"),
    "I1": ("near 0", "at most 0.10", "", "required"),
    "I2": ("36 to 39 um a side; none", "25 to 45 um; at most 8 um", "Tang 2021", "measured"),
    "I3": ("0", "at most 5 um", "", "required"),
    "I4": ("0", "at most 5 um", "", "required"),
    "K1": ("1", "at least 0.95 for each rule", "", "required"),
    "L1": (
        "above 0.5 in the superficial bed: capillaries are described to run from arteriole to venule (Balaratnasingam 2018, An 2020), without a number",
        NO_TOLERANCE,
        "",
        "unsourced",
    ),
    "L2": ("above 0 in the superficial bed; no number", NO_TOLERANCE, "", "unsourced"),
    "L3": ("no number", "reported", "", "unsourced"),
    "M1": ("0; 0", "0; 0", "", "required"),
    "M2": (
        "the intermediate bed is described as the most three-dimensional of the three (Chan 2012, An 2020), without a number",
        NO_TOLERANCE,
        "",
        "unsourced",
    ),
    "M3": (
        "the bed is described to have few closed loops within the plane (Chan 2012, An 2020), without a number",
        "reported",
        "",
        "unsourced",
    ),
}
# The words of the rows that were set anew for the beds as they are grown: what each
# quantity now says, in a part of its sentence.
THE_NEW_WORDS = {
    "A3": "of the whole loops, on a picture that reaches beyond the window",
    "A4": "beside it the share itself, with the loops at the border of the window whole",
    "D6": "a closed way of such pieces that winds once about the foveal centre",
    "E1": "a terminal is bare when no piece that is not drawn stands on its node",
    "E2": "each a terminal of a drawn artery in the field with its twig",
    "E3": "that do not come from the intermediate bed, as a share of its inlets there",
    "E4": "collecting venules of the deep bed, by lumen, per mm^2 of the ring 0.5 to 1.4 mm",
    "F1": "nodes of the solve, those of the vessels that are not drawn and of the stems",
    "F8": "venous roots that give blood to the beds, as a share of the venous roots",
    "G1": "crossings of an artery and a vein among the labelled vessels",
    "G3": "labelled arterioles and venules across the circle of 1.2 mm",
    "G4": "pairs of a drawn artery and a drawn vein whose lumens overlap",
    "H1": "crossings at one depth per mm^2; length inside such a lumen",
    "H3": "taken out of what is saved by the removal of dead branches",
    "I3": "beside arterial twigs under 15 um",
}
# The rows that the measurement of the grown beds added, and the four of the drawn
# vessels: what kind of value each has, and the functions that measure it.
THE_ROWS_ADDED = {
    "A8": ("measured", ("lengths_by_eccentricity",)),
    "A9": ("measured", ("lengths_by_eccentricity",)),
    "A10": ("required", ("bed_whole_loops",)),
    "B4": ("measured", ("direction_to_the_radius",)),
    "D7": ("required", ("declared_zone",)),
    "E7": ("measured", ("draining_places",)),
    "E8": ("unsourced", ("direction_to_the_venules",)),
    "G5": ("required", ("segments_kept",)),
    "G6": ("required", ("crossings_without_a_junction",)),
    "G7": ("measured", ("labelled_length",)),
    "G8": ("unsourced", ("circle_crossings",)),
    "H6": ("required", ("crossings_without_a_junction",)),
    "H7": ("required", ("crossings_without_a_junction",)),
    "H8": ("required", ("crossings_without_a_junction",)),
    "H9": ("required", ("without_a_way",)),
    "L1": ("unsourced", ("direction_to_the_way",)),
    "L2": ("unsourced", ("rows_of_capillaries",)),
    "L3": ("unsourced", ("through_vessels",)),
    "M1": ("required", ("within_its_thickness",)),
    "M2": ("unsourced", ("inclination",)),
    "M3": ("unsourced", ("loops_by_level",)),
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
            "anat": {
                "disc": [4.5, 0.4],
                "disc_radius": 0.9,
                "fovea": [0.0, 0.0],
                "eye": {"caliber": 1.0, "vein_to_artery": 1.0},
            },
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
            "flow": {"solved": False, "note": "the flows of a sketch are written by hand"},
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
    """Capillaries along x, ``spacing`` apart, over the box x0, x1, y0, y1, as every box
    of the package is given; with ``keep`` each runs only between the two x that it
    gives for its y."""
    x0, x1, y0, y1 = box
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


def lattice(
    sketch: Sketch,
    spacing: float,
    bed: int,
    reach: float,
    depth: float | None = None,
    along: str = "xy",
    radius: float = 0.0035,
    about: tuple[float, float] = (0.0, 0.0),
) -> list[float]:
    """Capillaries along x and along y, ``spacing`` apart, as far as ``reach`` from the
    foveal centre, or from the place ``about``: a mesh of squares. The lines lie at the
    odd multiples of half the spacing from that place, which is the middle of a square,
    and every stretch between two of them is one vessel of one piece. With ``along`` "x"
    or "y" only the lines in that direction are drawn, cut at the same places. Returns
    how far from the place the lines lie."""
    depth = BED_DEPTH[bed] if depth is None else depth
    count = int(reach / spacing)
    at = [(k + 0.5) * spacing for k in range(-count, count)]
    cx, cy = about
    for line in at:
        for start, end in zip(at[:-1], at[1:]):
            if "x" in along:
                sketch.vessel(
                    [(cx + start, cy + line, depth), (cx + end, cy + line, depth)],
                    bed=bed,
                    radius=radius,
                )
            if "y" in along:
                sketch.vessel(
                    [(cx + line, cy + start, depth), (cx + line, cy + end, depth)],
                    bed=bed,
                    radius=radius,
                )
    return at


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
        "whole_loops",
        "depth_layer",
        "vessels_between_junctions",
        "labelled",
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
    for name in ("G1", "G2", "G7"):
        assert "doi:10.5281/zenodo.12775880" in ca.TARGETS[name].source
    # and so is the number measured on hand tracings of capillaries: by author and year,
    # with the regions that were measured, which are the part that shapes something
    assert "regions 1 to 30 of Giarratano 2020, doi:10.1167/tvst.9.13.5" in (
        ca.TARGETS["B4"].source
    )
    # a source that is a set of labels is named so that it can be found, never as "X's set"
    for name, target in ca.TARGETS.items():
        assert "'s set" not in target.source and "'s data" not in target.source, name
    # the rows that were added, each with its kind and with the functions that measure it
    assert len(ca.TARGETS) == 72 and set(THE_ROWS_ADDED) <= set(ca.TARGETS)
    for name, (kind, functions) in THE_ROWS_ADDED.items():
        assert (ca.TARGETS[name].kind, ca.TARGETS[name].measured_by) == (kind, functions)
    assert set(ca.TARGETS) - set(THE_ROWS_ADDED) == {
        name for name in THE_TARGETS if name not in THE_ROWS_ADDED
    }
    # the cost of a build is a requirement on the build and no target of a network
    assert "N1" not in ca.TARGETS
    # a row whose function was defined anew, or given another beside it, names it
    assert ca.TARGETS["A3"].measured_by == ("bed_whole_loops", "bed_loops")
    assert ca.TARGETS["A4"].measured_by == ("bed_loops", "bed_whole_loops")
    assert ca.TARGETS["H3"].measured_by == ("removed_share", "left_standing")
    for name, function in (
        ("D6", "terminal_ring"),
        ("E1", "bare_tips"),
        ("E2", "first_beds"),
        ("E3", "deep_bed_inflow"),
        ("E4", "collecting_venules"),
        ("F1", "flow_balance"),
        ("F8", "ties_against_the_flow"),
        ("G1", "artery_vein_crossings"),
        ("G3", "circle_crossings"),
        ("H1", "inside_drawn_lumens"),
        ("I3", "free_zone"),
    ):
        assert ca.TARGETS[name].measured_by == (function,), name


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
    assert [kinds.count(kind) for kind in ca.TARGET_KINDS] == [24, 21, 27]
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
            # one row is about the node table itself: what a network keeps of it
            if (name, gone) != ("G5", "node table"):
                assert gone not in target.quantity, (name, gone)
    # a row that is read by lumen says so, and one without a tolerance says that
    for name in ("B4", "E4", "E7", "E8", "L1", "L2", "M1", "M2"):
        assert "by lumen" in ca.TARGETS[name].quantity, name
    without_a_tolerance = [
        name for name, target in ca.TARGETS.items() if target.tolerance == NO_TOLERANCE
    ]
    assert without_a_tolerance == [
        "A8",
        "A10",
        "B4",
        "E7",
        "E8",
        "H7",
        "H8",
        "H9",
        "L1",
        "L2",
        "M2",
    ]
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
    # so does every function that measures a target, whatever else it is given or not
    of_a_network = {name for target in ca.TARGETS.values() for name in target.measured_by}
    of_a_network -= {"outline_measures", "highest_peaks", "falls_below"}
    of_a_network |= {"whole_loops", "labelled", "vessels_between_junctions", "depth_layer"}
    assert len(of_a_network) > 55
    for name in sorted(of_a_network):
        with pytest.raises(
            ValueError, match="A measurement is taken on a Network, as network.*; got"
        ):
            getattr(ca, name)(segments)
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
        "whole_loops": lambda: ca.whole_loops(net, net.made, (0.0, 0.0), 0.2, beyond=0.05),
        "loops_by_level": lambda: ca.loops_by_level(net, SUPERFICIAL, (0.0, 0.0), 0.2, 0.05)
        | ca.bed_whole_loops(net, SUPERFICIAL, (0.0, 0.0), 0.2, 0.05),
        "through_vessels": lambda: ca.through_vessels(net, ring=(0.0, 0.1)),
        "bare_tips": lambda: ca.bare_tips(net),
        "first_beds": lambda: ca.first_beds(net),
        "deep_bed_inflow": lambda: ca.deep_bed_inflow(net, ring=(0.0, 0.1)),
        "draining_places": lambda: ca.draining_places(net, ring=(0.0, 0.1)),
        "direction_to_the_way": lambda: ca.direction_to_the_way(net),
        "rows_of_capillaries": lambda: ca.rows_of_capillaries(net, beyond=0.0),
        "direction_to_the_venules": lambda: ca.direction_to_the_venules(net, not_within=0.0),
        "inclination": lambda: ca.inclination(net, ring=(0.0, 0.1)),
        "within_its_thickness": lambda: ca.within_its_thickness(net, SUPERFICIAL, 0.0),
        "ties_against_the_flow": lambda: ca.ties_against_the_flow(net),
        "labelled_length": lambda: ca.labelled_length(net),
        "crossings": lambda: ca.crossings_without_a_junction(net, with_margin=True),
        "without_a_way": lambda: ca.without_a_way(net),
        "inside_drawn_lumens": lambda: ca.inside_drawn_lumens(net),
        "terminal_ring": lambda: ca.terminal_ring(net),
        "capillary_flow_by_lumen": lambda: ca.capillary_flow(net)["by_lumen"],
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


def test_the_loops_of_a_window_are_whole_on_a_picture_that_reaches_beyond_it() -> None:
    sketch = Sketch(side=0.8, margin=0.1)
    at = lattice(sketch, 0.05, INTERMEDIATE, 0.5)
    assert at[0] == pytest.approx(-0.475) and at[-1] == pytest.approx(0.475)
    net = sketch.network()
    of_the_bed = net.bed == INTERMEDIATE
    # a window of 0.42 mm about the centre of a mesh of squares of 50 um, whose middles
    # lie at the multiples of 50 um: 9 by 9 squares have their middle in it, each of
    # 2,500 um^2 between the centrelines, and the border of the window runs through
    # the outer ones
    window = ((0.0, 0.0), 0.42)
    whole = ca.whole_loops(net, of_the_bed, *window)
    assert whole == {
        "loops": 81.0,
        "slivers": 0.0,
        "slivers_per_mm2": 0.0,
        "mean_um2": pytest.approx(2500.0),
        "median_um2": pytest.approx(2500.0),
        "share_enclosed": 1.0,
    }
    # the window alone cuts the squares along its border, which are then no loops: 7 by 7
    # are left, and what the window loses is made up for by a rule
    alone = ca.loops(net, of_the_bed, *window)
    assert alone["loops"] == 49
    assert alone["share_enclosed"] == pytest.approx(49 * 2500e-6 / 0.42**2)
    across = 2 * math.sqrt(2500e-6 / math.pi)
    assert alone["closedness"] == pytest.approx(
        alone["share_enclosed"] / (1 - 2 * across / 0.42)
    )
    assert 0.9 < alone["closedness"] < 1.0
    # so does a picture that does not reach beyond the window
    within = ca.whole_loops(net, of_the_bed, *window, beyond=0.0)
    assert within["loops"] == 49
    assert within["share_enclosed"] == pytest.approx(alone["share_enclosed"])
    # from wall to wall a square is narrower by a lumen of 7 um each way, and the lumens
    # are no part of what is enclosed: of 420 um across the window, seven squares leave
    # 43 um free and the two that the border cuts 31.5 um each
    free = ca.whole_loops(net, of_the_bed, *window, wall_to_wall=True)
    assert (free["loops"], free["slivers"]) == (81, 0)
    assert free["mean_um2"] == pytest.approx(43.0**2)
    assert free["share_enclosed"] == pytest.approx((364 / 420) ** 2)
    assert ca.bed_whole_loops(net, INTERMEDIATE, *window) == {
        "wall_to_wall": free,
        "between_centrelines": whole,
    }
    # asked without a window, the one of 1 mm at 2 mm nasal, which this field does not hold
    with pytest.raises(ValueError, match=r"The window of 1 mm at \(2, 0\) with 0.2 mm about"):
        ca.bed_whole_loops(net, INTERMEDIATE)
    # a bed that is not there has no loops
    nothing = ca.bed_whole_loops(net, DEEP, *window)["between_centrelines"]
    assert (nothing["loops"], nothing["slivers"], nothing["share_enclosed"]) == (0, 0, 0)
    assert math.isnan(nothing["mean_um2"]) and math.isnan(nothing["median_um2"])
    # a loop belongs to the window in which its middle lies: a window of 0.38 mm holds 7
    # by 7, one of 0.48 mm the same 81, and one of 0.52 mm a ring of squares more
    assert ca.whole_loops(net, of_the_bed, (0.0, 0.0), 0.38, beyond=0.1)["loops"] == 49
    assert ca.whole_loops(net, of_the_bed, (0.0, 0.0), 0.48, beyond=0.1)["loops"] == 81
    assert ca.whole_loops(net, of_the_bed, (0.0, 0.0), 0.52, beyond=0.1)["loops"] == 121
    assert ca.whole_loops(net, of_the_bed, (0.05, 0.0), 0.42, beyond=0.1)["loops"] == 81

    # two short vessels that close a square of 9 um in the corner of a square of the
    # mesh: 81 um^2 are no loop of a capillary bed, and are counted beside the loops
    depth = BED_DEPTH[INTERMEDIATE]
    sketch.vessel(
        [(0.034, 0.025, depth), (0.034, 0.034, depth), (0.025, 0.034, depth)],
        bed=INTERMEDIATE,
    )
    net = sketch.network()
    with_a_sliver = ca.whole_loops(net, net.bed == INTERMEDIATE, *window)
    assert (with_a_sliver["loops"], with_a_sliver["slivers"]) == (81, 1)
    assert with_a_sliver["slivers_per_mm2"] == pytest.approx(1 / 0.42**2)
    assert with_a_sliver["mean_um2"] == pytest.approx((81 * 2500.0 - 81.0) / 81)
    assert with_a_sliver["median_um2"] == pytest.approx(2500.0)
    assert with_a_sliver["share_enclosed"] == 1.0
    # in a window that does not hold it, it is not counted
    assert ca.whole_loops(net, net.bed == INTERMEDIATE, (-0.1, 0.0), 0.18)["slivers"] == 0


def test_a_drawn_vessel_closes_slivers_with_the_bed_that_passes_under_it() -> None:
    sketch = Sketch(side=0.8, margin=0.1)
    lattice(sketch, 0.05, SUPERFICIAL, 0.5)
    made_only = sketch.network()
    # a vein whose centreline runs 1.5 um beside a line of the mesh, on the projection:
    # between the two lie slits of 50 um by 1.5, one for every square that it passes
    sketch.drawn([(-0.48, 0.0265, ON_TOP), (0.48, 0.0265, ON_TOP)], VEIN, 0.010)
    net = sketch.network()
    window = ((0.0, 0.0), 0.42)
    found = ca.bed_whole_loops(net, SUPERFICIAL, *window)["between_centrelines"]
    assert (found["loops"], found["slivers"]) == (81, 9)
    assert found["slivers_per_mm2"] == pytest.approx(9 / 0.42**2)
    assert found["mean_um2"] == pytest.approx((81 * 2500.0 - 9 * 75.0) / 81)
    assert found["share_enclosed"] == 1.0
    # the vessels of the bed alone have none, and so has the bed without the vein
    assert ca.whole_loops(net, net.made, *window)["slivers"] == 0
    assert ca.bed_whole_loops(made_only, SUPERFICIAL, *window)["between_centrelines"] == {
        "loops": 81.0,
        "slivers": 0.0,
        "slivers_per_mm2": 0.0,
        "mean_um2": pytest.approx(2500.0),
        "median_um2": pytest.approx(2500.0),
        "share_enclosed": 1.0,
    }
    # from wall to wall the lumen of the vein, 20 um, covers the slits, and the squares
    # beside it are smaller
    walls = ca.bed_whole_loops(net, SUPERFICIAL, *window)["wall_to_wall"]
    assert (walls["loops"], walls["slivers"]) == (81, 0)
    # the lumen of the vein reaches 8 um beyond the wall of the capillary under it into
    # the nine squares on one side, and 5 um into the nine on the other: 43 um by 35 and
    # 43 by 38 are left of 43 by 43
    assert walls["mean_um2"] == pytest.approx((63 * 43.0**2 + 9 * 43.0 * (35.0 + 38.0)) / 81)

    # an artery that runs through the middles of a row of squares cuts each in two
    sketch = Sketch(side=0.8, margin=0.1)
    lattice(sketch, 0.05, SUPERFICIAL, 0.5)
    sketch.drawn([(-0.48, 0.0, ON_TOP), (0.48, 0.0, ON_TOP)], ARTERY, 0.010)
    halved = ca.bed_whole_loops(sketch.network(), SUPERFICIAL, *window)["between_centrelines"]
    assert (halved["loops"], halved["slivers"]) == (90, 0)
    assert halved["mean_um2"] == pytest.approx(81 * 2500.0 / 90)
    assert halved["median_um2"] == pytest.approx(2500.0)


def test_a_bed_on_two_levels_is_closed_on_the_projection_and_open_level_by_level() -> None:
    sketch = Sketch(side=0.6, margin=0.1)
    upper, lower = 0.110, 0.122
    # the capillaries of the upper level run along x and those of the lower along y, 12 um
    # deeper: a mesh of squares of 40 um on the projection, and no loop on either level
    lattice(sketch, 0.04, INTERMEDIATE, 0.4, depth=upper, along="x")
    lattice(sketch, 0.04, INTERMEDIATE, 0.4, depth=lower, along="y")
    net = sketch.network()
    window = ((0.0, 0.0), 0.3)
    found = ca.loops_by_level(net, INTERMEDIATE, *window)
    assert found == {"together": 1.0, "upper": 0.0, "lower": 0.0, "near_the_middle": 0.0}
    assert ca.whole_loops(net, net.bed == INTERMEDIATE, *window)["loops"] == 49
    # capillaries that go straight down from one level to the other, at four crossings:
    # they belong to neither level, and lie at the middle of the bed
    for x in (-0.02, 0.02):
        for y in (-0.02, 0.02):
            sketch.vessel([(x, y, upper), (x, y, lower)], bed=INTERMEDIATE)
    joined = ca.loops_by_level(sketch.network(), INTERMEDIATE, *window)
    assert (joined["together"], joined["upper"], joined["lower"]) == (1.0, 0.0, 0.0)
    # of the bed in the window, 7 pieces of 40 um on each of 8 lines either way
    in_the_window = 2 * 8 * 7 * 0.04
    assert joined["near_the_middle"] == pytest.approx(4 * 0.012 / (in_the_window + 4 * 0.012))

    # a bed in one sheet is closed, and all of it lies at its middle: where it is cut in
    # two there, the two parts say nothing
    sheet = Sketch(side=0.6, margin=0.1)
    lattice(sheet, 0.04, DEEP, 0.4)
    flat = ca.loops_by_level(sheet.network(), DEEP, *window)
    assert (flat["together"], flat["near_the_middle"]) == (1.0, 1.0)
    assert 0.0 <= flat["upper"] <= 1.0 and 0.0 <= flat["lower"] <= 1.0
    # asked without a bed, the intermediate one, of which this network has nothing
    none = ca.loops_by_level(sheet.network(), centre=(0.0, 0.0), side=0.3)
    assert (none["together"], none["upper"], none["lower"]) == (0.0, 0.0, 0.0)
    assert math.isnan(none["near_the_middle"])
    # two sheets with the same mesh, one 12 um under the other: each level is closed
    both = Sketch(side=0.6, margin=0.1)
    lattice(both, 0.04, INTERMEDIATE, 0.4, depth=upper)
    lattice(both, 0.04, INTERMEDIATE, 0.4, depth=lower)
    doubled = ca.loops_by_level(both.network(), INTERMEDIATE, *window)
    assert doubled == {"together": 1.0, "upper": 1.0, "lower": 1.0, "near_the_middle": 0.0}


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
    tube = ca._capsules(*one, np.array([0.005]), (-0.05, 0.15, -0.05, 0.05), 0.00025)
    assert tube.shape == (400, 800)
    assert tube.sum() * 0.00025**2 * 1e6 == pytest.approx(100 * 10 + math.pi * 25, rel=0.01)
    for angle in np.linspace(0.05, 3.1, 23):
        c, s = math.cos(angle), math.sin(angle)
        ends = (np.array([-c]), np.array([-s]), np.array([c]), np.array([s]))
        line = ca._capsules(*ends, np.array([0.0075]), (-0.5, 0.5, -0.5, 0.5), 0.01)
        assert ndimage.label(~line)[1] == 2, angle

    # the lumen of a wide vessel reaches into a picture beside which its axis runs
    sketch = Sketch(side=0.4, margin=0.2)
    sketch.vessel([(-0.1, 0.0, 0.06), (0.1, 0.0, 0.06)])
    sketch.drawn([(-0.3, 0.22, 0.03), (0.3, 0.22, 0.03)], VEIN, 0.030)
    net = sketch.network()
    every, box = np.ones(net.piece_count, dtype=bool), (-0.2, 0.2, -0.2, 0.2)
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


def test_a_vessel_between_junctions_is_found_on_the_graph_whatever_its_strand_says() -> None:
    sketch = Sketch(side=1.0, margin=0.1)
    d, upper, deep = ON_TOP, BED_DEPTH[SUPERFICIAL], BED_DEPTH[DEEP]
    sketch.drawn([(-0.3, 0.3, d), (0.0, 0.3, d), (0.3, 0.3, d)], ARTERY, 0.02)
    first, second = (0.0, 0.2, upper), (0.0, 0.0, upper)
    # from the artery to a first junction: 100 um in two pieces of two lumens, which the
    # sketch writes as two strands
    sketch.vessel([(0.0, 0.3, d), (0.0, 0.26, upper)], role=ARTERIOLE, radius=0.005)
    sketch.vessel([(0.0, 0.26, upper), first], radius=0.003)
    # two ways from the first junction to the second, one of them with its longer part in
    # the deep bed
    sketch.vessel([first, (-0.1, 0.1, upper), second])
    sketch.vessel([first, (0.1, 0.1, deep)], bed=DEEP)
    sketch.vessel([(0.1, 0.1, deep), (0.06, 0.06, deep)], bed=DEEP)
    sketch.vessel([(0.06, 0.06, deep), second])
    # from the second junction a vessel that ends blind, and a loop that comes back to it
    sketch.vessel([second, (0.0, -0.1, upper)])
    sketch.vessel([second, (-0.05, -0.05, upper), (-0.1, 0.0, upper), second])
    # a ring that hangs on nothing
    corners = [(0.3, -0.3), (0.35, -0.3), (0.35, -0.25), (0.3, -0.25), (0.3, -0.3)]
    sketch.vessel([(x, y, upper) for x, y in corners])
    net = sketch.network()
    strands = ca._strands(net, net.made)
    assert len(strands.length) == 6 and (strands.of_piece[net.drawn] == -1).all()
    assert (strands.of_piece[net.made] >= 0).all()

    def vessel_through(x: float, y: float) -> int:
        """The vessel of the made piece that ends at a place."""
        at = node_at(net, x, y)
        (piece,) = np.flatnonzero(net.made & ((net.a == at) | (net.b == at)))[:1]
        return int(strands.of_piece[piece])

    on_the_artery, top, bottom = (node_at(net, 0.0, y) for y in (0.3, 0.2, 0.0))
    # the two pieces from the artery are one vessel: it ends on the drawn vessel and at
    # the junction, and has the lumen of its two parts by their lengths in space
    feeding = vessel_through(0.0, 0.26)
    assert {strands.end_a[feeding], strands.end_b[feeding]} == {on_the_artery, top}
    assert strands.whole[feeding] and not strands.loop[feeding]
    down = math.dist((0.0, 0.3, d), (0.0, 0.26, upper))
    assert strands.length[feeding] == pytest.approx(down + 0.06)
    assert strands.lumen_um[feeding] == pytest.approx((10 * down + 6 * 0.06) / (down + 0.06))
    assert strands.bed[feeding] == SUPERFICIAL
    # the three strands of the second way are one vessel, with the label of most of it
    through_the_deep_bed = vessel_through(0.1, 0.1)
    assert through_the_deep_bed == vessel_through(0.06, 0.06)
    assert {strands.end_a[through_the_deep_bed], strands.end_b[through_the_deep_bed]} == {
        top,
        bottom,
    }
    assert strands.bed[through_the_deep_bed] == DEEP and strands.whole[through_the_deep_bed]
    assert len(set(net.strand[strands.of_piece == through_the_deep_bed].tolist())) == 3
    # the blind end is no junction; the loop begins and ends at one; the ring has no end
    blind = vessel_through(0.0, -0.1)
    assert not strands.whole[blind] and strands.length[blind] == pytest.approx(0.1)
    loop = vessel_through(-0.05, -0.05)
    assert strands.loop[loop] and strands.whole[loop]
    assert strands.end_a[loop] == strands.end_b[loop] == bottom
    ring = vessel_through(0.35, -0.3)
    assert (strands.end_a[ring], strands.end_b[ring]) == (-1, -1)
    assert not strands.whole[ring] and not strands.loop[ring]
    assert strands.length[ring] == pytest.approx(0.2)
    assert (strands.x[ring], strands.y[ring]) == pytest.approx((0.325, -0.275))
    # a vessel ends where a piece stands that was not chosen, the three nodes of the
    # artery, at the two junctions, and at the blind end, which is no junction
    assert strands.junction[[on_the_artery, top, bottom]].all()
    assert strands.junction.sum() == 5
    assert strands.stops.sum() == 6 and strands.stops[node_at(net, 0.0, -0.1)]
    # among the pieces of the deep bed alone, the two of them are a vessel of their own
    of_the_deep_bed = ca._strands(net, net.made & (net.bed == DEEP))
    assert len(of_the_deep_bed.length) == 1 and of_the_deep_bed.whole.all()
    assert (of_the_deep_bed.of_piece >= 0).sum() == 2


def ladder_and_mesh() -> Sketch:
    """A field of 0.8 mm with a mesh of squares of 50 um in the deep bed and, in the
    superficial bed, a ladder: two rails 50 um apart with a rung every 50 um. In the
    intermediate bed a junction of three vessels, one of which leaves it with a kink of
    4 um before it runs straight on from the one across."""
    sketch = Sketch(side=0.8, margin=0.1)
    upper, middle = BED_DEPTH[SUPERFICIAL], BED_DEPTH[INTERMEDIATE]
    at = lattice(sketch, 0.05, DEEP, 0.5)
    for start, end in zip(at[:-1], at[1:]):
        for y in (0.10, 0.15):
            sketch.vessel([(start, y, upper), (end, y, upper)])
    for x in at:
        sketch.vessel([(x, 0.10, upper), (x, 0.15, upper)])
    ends = {
        "left": [(0.0, -0.2, middle), (-0.05, -0.2, middle)],
        "right": [(0.0, -0.2, middle), (0.003, -0.197, middle), (0.05, -0.197, middle)],
        "down": [(0.0, -0.2, middle), (0.0, -0.25, middle)],
    }
    for points in ends.values():
        sketch.vessel(points, bed=INTERMEDIATE)
        # its far end is a junction too: two short vessels leave it and end
        x, y, _ = points[-1]
        for side in (-0.01, 0.01):
            sketch.vessel([points[-1], (x + side, y - 0.01, middle)], bed=INTERMEDIATE)
    return sketch


def test_a_vessel_runs_on_through_the_junctions_that_it_passes_straight() -> None:
    net = ladder_and_mesh().network()
    ring = (0.0, 0.4)
    found = ca.through_vessels(net, ring=ring)
    assert found.index.name == "bed" and list(found.index) == [0, 1, 2, 3]
    assert list(found.columns) == ["vessels", "length_um", "length_um_by_length", "parts"]
    # in the mesh every line runs straight on through its crossings, from the first
    # junction of the margin to the last: 17 vessels between junctions, 850 um. The 16
    # lines either way that cross the field are those whose middle lies within 0.4 mm
    assert found.loc[DEEP].to_dict() == {
        "vessels": 32.0,
        "length_um": pytest.approx(850.0),
        "length_um_by_length": pytest.approx(850.0),
        "parts": 17.0,
    }
    # the two rails of the ladder run on like them, and a rung ends at either rail: 16
    # rungs of 50 um. A vessel is short, and a place on a vessel lies on a long one
    lengths = np.array([850.0] * 2 + [50.0] * 16)
    assert found.loc[SUPERFICIAL].to_dict() == {
        "vessels": 18.0,
        "length_um": pytest.approx(lengths.mean()),
        "length_um_by_length": pytest.approx((lengths**2).sum() / lengths.sum()),
        "parts": pytest.approx((2 * 17 + 16) / 18),
    }
    # the direction of a branch is taken 15 um along it: the vessel with the kink runs on
    # from the one across, and the third ends there. The six short ones end blind
    kinked = 50.0 + 1000 * (math.hypot(0.003, 0.003) + 0.047)
    assert found.loc[INTERMEDIATE].to_dict() == {
        "vessels": 2.0,
        "length_um": pytest.approx((kinked + 50.0) / 2),
        "length_um_by_length": pytest.approx((kinked**2 + 50.0**2) / (kinked + 50.0)),
        "parts": 1.5,
    }
    assert found.loc[NFL_BED, "vessels"] == 0 and found.loc[NFL_BED].iloc[1:].isna().all()

    # where nothing counts as straight on, every vessel between junctions is one: the
    # rungs, and of the rails and the lines the pieces between two crossings
    at = [(k + 0.5) * 0.05 for k in range(-10, 10)]
    middles = [(start + end) / 2 for start, end in zip(at[:-1], at[1:])]
    in_the_ring = sum(math.hypot(x, y) < 0.4 for x in middles for y in at)
    apart = ca.through_vessels(net, ring=ring, straight=181.0)
    assert apart.loc[DEEP].to_dict() == {
        "vessels": 2.0 * in_the_ring,
        "length_um": pytest.approx(50.0),
        "length_um_by_length": pytest.approx(50.0),
        "parts": 1.0,
    }
    on_the_rails = sum(math.hypot(x, y) < 0.4 for x in middles for y in (0.10, 0.15))
    assert apart.loc[SUPERFICIAL, "vessels"] == on_the_rails + 16
    assert apart.loc[INTERMEDIATE, "vessels"] == 3
    # with less asked of straight on, 140 degrees, nothing changes: at a crossing of the
    # mesh the line across is the straighter way, and is taken first
    assert ca.through_vessels(net, ring=ring, straight=140.0).equals(found)
    # with 120 degrees the vessels of the intermediate bed run on into the short ones
    # that leave their ends at 135 degrees: they end blind then, and are not counted
    assert (
        ca.through_vessels(net, ring=ring, straight=120.0).loc[INTERMEDIATE, "vessels"] == 0
    )
    # the vessels whose middle lies in the ring: within 90 um of the centre the ladder
    # has none, and the mesh the four lines either way that pass within 75 um of it
    inner = ca.through_vessels(net, ring=(0.0, 0.09))
    assert inner.loc[SUPERFICIAL, "vessels"] == 0
    assert inner.loc[DEEP, "vessels"] == 8
    # a through vessel is a capillary by its lumen: of 12 um it is none
    wide = dataclasses.replace(net, radius=np.where(net.bed == DEEP, 0.006, net.radius))
    assert ca.through_vessels(wide, ring=ring).loc[DEEP, "vessels"] == 0
    # asked without a ring, the parafovea, which this field does not hold
    with pytest.raises(
        ValueError,
        match=r"The ring from 0.5 to 1.4 mm about the fovea does not lie in what the network "
        r"holds: its field of 0.8 mm at \(0, 0\), x from -0.4 to 0.4",
    ):
        ca.through_vessels(net)


def test_a_honeycomb_has_no_vessel_that_runs_straight_on(
    comb: tuple[ca.Network, list[tuple[Point, Point]]],
) -> None:
    net, edges = comb
    # three vessels meet at 120 degrees: none runs on, and a vessel is an edge
    found = ca.through_vessels(net, ring=(0.0, 0.29))
    inside = sum(
        math.hypot((xa + xb) / 2, (ya + yb) / 2) < 0.29 for (xa, ya, _), (xb, yb, _) in edges
    )
    assert found.loc[SUPERFICIAL].to_dict() == {
        "vessels": float(inside),
        "length_um": pytest.approx(1000 * EDGE),
        "length_um_by_length": pytest.approx(1000 * EDGE),
        "parts": 1.0,
    }
    assert inside > 100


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


def test_a_bed_that_joins_in_the_margin_is_two_parts_in_the_field_alone() -> None:
    """Two rows of capillaries cross a field of 0.8 mm, 0.2 mm apart, and join in the
    margin through a capillary on one side and through a venule of the bed on the
    other: one part by its capillaries, two by what the field alone holds. An
    arteriole of the bed joins a third row to the first inside the field, which the
    capillaries alone do not: every vessel of the label counts in the field alone."""
    sketch = Sketch(side=0.8, margin=0.1)
    depth = BED_DEPTH[SUPERFICIAL]
    rows = {y: [(-0.46, y, depth), (0.46, y, depth)] for y in (0.1, -0.1, -0.3)}
    for row in rows.values():
        # four pieces of 0.23 mm, each with its middle in the field
        sketch.vessel(row, pieces=4)
    sketch.vessel([rows[0.1][0], rows[-0.1][0]], pieces=2)
    sketch.vessel([rows[0.1][1], rows[-0.1][1]], role=VENULE, pieces=2)
    sketch.vessel([(0.0, -0.1, depth), (0.0, -0.3, depth)], role=ARTERIOLE, pieces=2)
    net = sketch.network(valid=False)
    by_capillaries = ca.largest_part(net)
    assert by_capillaries == {"parts": 2.0, "largest": pytest.approx(2 / 3)}
    in_the_field = ca.largest_part(net, in_the_field_alone=True)
    assert in_the_field["parts"] == 2
    assert in_the_field["largest"] == pytest.approx((0.92 + 0.2 + 0.92) / (3 * 0.92 + 0.2))
    with pytest.raises(ValueError, match="The bed labels of a network are"):
        ca.largest_part(net, 7, in_the_field_alone=True)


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
    lines(sketch, 0.001, SUPERFICIAL, (-0.12, 0.12, -0.12, 0.12))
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
        "chain_closed": True,
        "off_chain": 0,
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
    assert (opened["chain_closed"], opened["off_chain"]) == (False, 719)

    sketch = about_the_fovea(axes=None, leave_open=1)
    middle = sketch.pieces.pop(300)
    in_two = ca.terminal_ring(sketch.network())
    assert (in_two["closed"], in_two["parts"], in_two["open_ends"]) == (False, 2, 4)
    assert middle[5] == RING and in_two["chain_closed"] is False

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
        "chain_closed": False,
        "off_chain": 0,
    }


def test_the_chain_of_the_ring_is_closed_whatever_else_carries_its_role() -> None:
    depth = BED_DEPTH[SUPERFICIAL]

    def on_the_ring(degrees: float, radius: float = 0.3) -> Point:
        """The corner of the ring in a direction, which is one for every half degree."""
        angle = math.radians(degrees)
        return (radius * math.cos(angle), radius * math.sin(angle), depth)

    # a capillary that was grown onto the ring carries its role: the ring is no longer
    # one closed chain and nothing else, and its chain is closed as it was
    sketch = about_the_fovea(axes=None)
    sketch.vessel([on_the_ring(0.0), (0.33, 0.0, depth)], role=RING, pieces=3)
    hanging = ca.terminal_ring(sketch.network())
    assert (hanging["pieces"], hanging["closed"]) == (723, False)
    assert (hanging["chain_closed"], hanging["off_chain"]) == (True, 3)
    # and so does one that hangs on it on the side of the fovea, and ends there
    sketch.vessel([on_the_ring(180.0), (-0.27, 0.0, depth)], role=RING, pieces=2)
    inward = ca.terminal_ring(sketch.network())
    assert (inward["pieces"], inward["open_ends"], inward["branches"]) == (725, 2, 2)
    assert (inward["chain_closed"], inward["off_chain"]) == (True, 5)
    # so do capillaries of the role that lie beside the ring and do not touch it
    sketch = about_the_fovea(axes=None)
    for degrees in (20.0, 140.0, 260.0):
        sketch.vessel(
            [on_the_ring(degrees, 0.33), on_the_ring(degrees + 4.0, 0.34)],
            role=RING,
            pieces=2,
        )
    beside = ca.terminal_ring(sketch.network())
    assert (beside["closed"], beside["parts"], beside["open_ends"]) == (False, 4, 6)
    assert (beside["chain_closed"], beside["off_chain"]) == (True, 6)
    # two closed ways about the fovea: the chain is the inner one
    sketch = about_the_fovea(axes=None)
    circle(sketch, 0.2, role=RING, count=360)
    two = ca.terminal_ring(sketch.network())
    assert (two["chain_closed"], two["off_chain"]) == (True, 720)
    # a piece of the role across the ring from 60 to 120 degrees, above the fovea: the
    # way that keeps nearest to the fovea runs along it, and the arc above it is off it
    sketch = about_the_fovea(axes=None)
    sketch.vessel([on_the_ring(60.0), on_the_ring(120.0)], role=RING)
    across = ca.terminal_ring(sketch.network())
    assert (across["closed"], across["branches"]) == (False, 2)
    assert (across["chain_closed"], across["off_chain"]) == (True, 120)
    # a closed way of the role that does not wind about the fovea is no chain of the ring,
    # nor is an open one that does
    sketch = Sketch(side=2.4, margin=0.1)
    corners = circle(sketch, 0.1, role=RING, centre=(0.5, 0.0))
    sketch.described["avascular_zone"] = {"outline_mm": [list(corner) for corner in corners]}
    aside = ca.terminal_ring(sketch.network())
    assert (aside["closed"], aside["chain_closed"], aside["off_chain"]) == (True, False, 720)
    wide_open = ca.terminal_ring(about_the_fovea(axes=None, leave_open=40).network())
    assert (wide_open["chain_closed"], wide_open["off_chain"]) == (False, 680)
    # the chain is found wherever it lies about the fovea, whatever its form, and in
    # whichever direction its pieces run
    sketch = Sketch(side=2.4, margin=0.1)
    corners = circle(
        sketch, 0.0, role=RING, axes=(0.35, 0.2), turned=-70.0, centre=(0.03, -0.02)
    )
    sketch.described["avascular_zone"] = {"outline_mm": [list(corner) for corner in corners]}
    sketch.vessel([(0.5, 0.5, depth), (0.55, 0.5, depth)], role=RING)
    oval = ca.terminal_ring(sketch.network())
    assert (oval["chain_closed"], oval["off_chain"]) == (True, 1)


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

    lines(sketch, 0.02, INTERMEDIATE, (-3.25, 0.25, -0.25, 3.25), keep=as_far_as_the_bed_goes)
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
    lines(sketch, 0.05, SUPERFICIAL, (4.0, 5.0, 0.0, 0.8))
    found = ca.nerve_fibre_bed(sketch.network())
    assert found["on_the_head"] == pytest.approx(16.0 / (math.pi * DISC_RADIUS**2), rel=5e-3)
    assert found["length_mm"] == 0 and math.isnan(found["below_the_layer"])
    assert set(found["spacing_um"].values()) == {None}


# ----------------------------------------------------------------------------
# blood followed through a network
# ----------------------------------------------------------------------------
Q = 1e-6
ON_TOP = 0.030


def without(net: ca.Network, gone: np.ndarray) -> ca.Network:
    """A network without some of its pieces; its nodes stay as they are."""
    left = {name: getattr(net, name)[~gone] for name in interchange.SEGMENT_COLUMNS}
    return dataclasses.replace(net, **left)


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
    assert ca.pathways(net, ring=(0.1, 0.4))["draining"]["pathways"] == 0


# ----------------------------------------------------------------------------
# how the beds hang on the drawn vessels
# ----------------------------------------------------------------------------
def test_a_terminal_with_nothing_on_its_node_is_bare() -> None:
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
    # a terminal is bare when no vessel that is not drawn stands on its node: a root
    # before the tip leaves the tip bare, however near it lies
    assert ca.bare_tips(net) == {
        "tips": 5.0,
        "bare": 3.0,
        "share_bare": pytest.approx(0.6),
        "arterial_tips": 3.0,
        "arterial_bare": 2.0,
        "arterial_share_bare": pytest.approx(2 / 3),
        "venous_tips": 2.0,
        "venous_bare": 1.0,
        "venous_share_bare": pytest.approx(0.5),
    }
    assert same(ca.bare_tips(net), ca.bare_tips(net, reach=0.0))
    # with a reach, a root of a drawn vessel within it is enough
    within_30um = ca.bare_tips(net, reach=0.03)
    assert (within_30um["arterial_bare"], within_30um["venous_bare"]) == (1, 1)
    assert (within_30um["tips"], within_30um["bare"]) == (5, 2)
    farther = ca.bare_tips(net, reach=0.06)
    assert (farther["arterial_bare"], farther["venous_bare"]) == (0, 1)
    nearer = ca.bare_tips(net, reach=0.01)
    assert (nearer["arterial_bare"], nearer["venous_bare"]) == (2, 1)

    without_roots = Sketch(side=1.0, margin=0.1)
    without_roots.drawn([(-0.3, 0.0, d), (0.3, 0.0, d)], ARTERY, 0.02)
    without_roots.vessel([(0.0, 0.1, 0.06), (0.1, 0.1, 0.06)])
    for reach in (0.0, 0.03):
        alone = ca.bare_tips(without_roots.network(), reach=reach)
        assert (alone["tips"], alone["bare"], alone["share_bare"]) == (1, 1, 1)
        assert alone["venous_tips"] == 0 and math.isnan(alone["venous_share_bare"])

    # the tip of a stem may lie inside a segment of the node table, where the network
    # has no row of it: it is a terminal all the same
    inside = Sketch(side=1.0, margin=0.1)
    inside.drawn([(-0.3, 0.0, d), (0.0, 0.0, d), (0.3, 0.0, d)], ARTERY, 0.02)
    inside.drawn([(0.0, 0.0, d), (0.0, 0.05, d)], ARTERY, **twig)
    inside.rows[inside.node(0.0, 0.05, d)] = -1
    net = inside.network()
    assert net.tree_node[node_at(net, 0.0, 0.05)] == -1
    cut_short = ca.bare_tips(net)
    assert (cut_short["arterial_tips"], cut_short["arterial_bare"]) == (2, 2)
    # a piece between beds on it is a vessel on it, whatever its role
    inside.vessel([(0.0, 0.05, d), (0.0, 0.07, 0.1)], role=BETWEEN)
    assert ca.bare_tips(inside.network())["arterial_bare"] == 1


def junction_of(sketch: Sketch, x: float, y: float, bed: int) -> Point:
    """A junction of a bed: two of its capillaries leave the place."""
    depth = BED_DEPTH[bed]
    sketch.vessel([(x, y, depth), (x - 0.03, y + 0.03, depth)], bed=bed)
    sketch.vessel([(x, y, depth), (x + 0.03, y + 0.03, depth)], bed=bed)
    return (x, y, depth)


def test_a_pathway_is_named_by_the_first_bed_that_its_blood_meets() -> None:
    sketch = Sketch(side=1.0, margin=0.1)
    d, upper = ON_TOP, BED_DEPTH[SUPERFICIAL]
    along = [-0.4, -0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3, 0.4, 0.56]
    sketch.drawn([(x, 0.0, d) for x in along], ARTERY, 0.02)
    down = ARTERIOLE_BETWEEN

    def stem(x: float, pieces: int = 1) -> Point:
        """A stem of 50 um that leaves the artery at x, and its terminal."""
        tip = (x, 0.05, d)
        sketch.drawn([(x, 0.0, d), tip], ARTERY, 0.006, role=STEM, pieces=pieces)
        return tip

    # an arteriole of the superficial bed on the terminal: superficial
    sketch.vessel(
        [stem(-0.4), junction_of(sketch, -0.4, 0.1, SUPERFICIAL)], role=ARTERIOLE, pathway=0
    )
    # a capillary of the superficial bed on a node of the twig, before the terminal, from
    # which an arteriole between beds goes down to the intermediate bed: superficial
    tip = stem(-0.3, pieces=2)
    sketch.vessel([(-0.3, 0.025, d), (-0.33, 0.025, upper)], bed=SUPERFICIAL)
    sketch.vessel([tip, junction_of(sketch, -0.3, 0.1, INTERMEDIATE)], role=down, pathway=1)
    # an arteriole between beds that ends on a node of the intermediate bed: intermediate
    sketch.vessel(
        [stem(-0.2), junction_of(sketch, -0.2, 0.1, INTERMEDIATE)], role=down, pathway=2
    )
    # one that forks, to the intermediate and to the deep bed: intermediate, which the
    # blood meets first
    fork = (-0.1, 0.07, 0.09)
    sketch.vessel([stem(-0.1), fork], role=down, pathway=3)
    sketch.vessel([fork, junction_of(sketch, -0.13, 0.1, INTERMEDIATE)], role=down, pathway=3)
    sketch.vessel([fork, junction_of(sketch, -0.07, 0.1, DEEP)], role=down, pathway=3)
    # one that ends on a node of the deep bed: deep. The capillary of the superficial bed
    # on the artery, where the stem leaves it, stands on no node of the twig
    sketch.vessel([stem(0.0), junction_of(sketch, 0.0, 0.1, DEEP)], role=down, pathway=4)
    sketch.vessel([(0.0, 0.0, d), (0.0, -0.03, upper)], bed=SUPERFICIAL)
    # one that ends blind, a terminal with nothing on it, and one from which a capillary
    # between beds goes down, which is no arteriole: their blood reaches no bed
    sketch.vessel([stem(0.1), (0.1, 0.08, 0.09)], role=down, pathway=5)
    stem(0.2)
    sketch.vessel([stem(0.3), junction_of(sketch, 0.3, 0.1, INTERMEDIATE)], role=BETWEEN)
    # arterioles between beds one after the other, in five pieces, to the intermediate
    # bed: intermediate
    bend = (0.4, 0.07, 0.09)
    sketch.vessel([stem(0.4), bend], role=down, pathway=8, pieces=2)
    sketch.vessel(
        [bend, junction_of(sketch, 0.43, 0.1, INTERMEDIATE)], role=down, pathway=8, pieces=3
    )
    # a terminal in the margin is not counted, nor is the end of a vein
    sketch.vessel(
        [stem(0.56), junction_of(sketch, 0.56, 0.1, SUPERFICIAL)], role=ARTERIOLE, pathway=9
    )
    sketch.drawn([(-0.3, -0.2, d), (0.0, -0.2, d)], VEIN, 0.02)
    sketch.vessel([junction_of(sketch, 0.0, -0.25, SUPERFICIAL), (0.0, -0.2, d)], role=VENULE)
    net = sketch.network()
    found = ca.first_beds(net)
    assert found == {
        "pathways": 9,
        "counts": {"superficial": 2, "intermediate": 3, "deep": 1, "nowhere": 3},
        "superficial": pytest.approx(2 / 6),
        "intermediate": pytest.approx(3 / 6),
        "deep": pytest.approx(1 / 6),
    }
    # only a vessel that is not drawn makes a pathway superficial: the stems themselves
    # carry the label of the superficial bed, as every drawn vessel does
    assert set(net.bed[net.drawn].tolist()) == {SUPERFICIAL}
    # without the arterioles between beds no blood goes down
    without_them = dataclasses.replace(
        net, role=np.where(net.role == down, BETWEEN, net.role)
    )
    assert ca.first_beds(without_them)["counts"] == {
        "superficial": 2,
        "intermediate": 0,
        "deep": 0,
        "nowhere": 7,
    }

    small = ca.first_beds(a_small_network().network())
    # the stem with its arteriole, and the end of the artery with nothing on it
    assert small["pathways"] == 2
    assert small["counts"] == {"superficial": 1, "intermediate": 0, "deep": 0, "nowhere": 1}
    assert small["superficial"] == 1.0
    none = ca.first_beds(diamond().cut_out((0.3, 0.0), 0.1, 0.02).network(valid=False))
    assert none["pathways"] == 0 and math.isnan(none["superficial"])


def test_the_twig_of_a_pathway_ends_where_its_artery_forks() -> None:
    d, upper = ON_TOP, BED_DEPTH[SUPERFICIAL]

    def artery(with_a_stem: bool) -> ca.Network:
        """An artery of four nodes with a capillary of the superficial bed on its second
        node; with a stem, it forks at its third."""
        sketch = Sketch(side=1.0, margin=0.1)
        sketch.drawn([(x, 0.0, d) for x in (-0.3, -0.1, 0.1, 0.3)], ARTERY, 0.02)
        sketch.vessel([(-0.1, 0.0, d), (-0.1, 0.03, upper)], bed=SUPERFICIAL)
        if with_a_stem:
            sketch.drawn([(0.1, 0.0, d), (0.1, 0.05, d)], ARTERY, 0.006, role=STEM)
        return sketch.network()

    # the twig of the end of the artery runs up to the root of the tree: the capillary
    # stands on it
    whole = artery(with_a_stem=False)
    terminals, twig = ca._twigs(whole, ARTERY)
    end = node_at(whole, 0.3, 0.0)
    assert terminals.tolist() == [end]
    on_the_twig = sorted(np.flatnonzero(twig == end).tolist())
    assert on_the_twig == sorted(node_at(whole, x, 0.0) for x in (-0.1, 0.1, 0.3))
    assert ca.first_beds(whole)["counts"]["superficial"] == 1
    # where the artery forks, the twig of each of its two ends begins: neither holds the
    # node of the capillary
    forked = artery(with_a_stem=True)
    terminals, twig = ca._twigs(forked, ARTERY)
    assert len(terminals) == 2 and (twig >= 0).sum() == 2
    assert ca.first_beds(forked)["counts"] == {
        "superficial": 0,
        "intermediate": 0,
        "deep": 0,
        "nowhere": 2,
    }
    # a vein has twigs of its own, which are no pathways that feed
    assert len(ca._twigs(forked, VEIN)[0]) == 0


def deep_bed(of_the_last_capillary: float = 4 * Q) -> Sketch:
    """A deep bed of two capillaries in a row: an arteriole between beds brings three
    parts of blood to the first from an artery, a capillary between beds one part to the
    second from a junction of the intermediate bed, to which an arteriole between beds
    brings it; a venule between beds of 18 um takes the blood up to a vein."""
    sketch = Sketch(side=1.0, margin=0.1)
    d, deep = ON_TOP, BED_DEPTH[DEEP]
    first, second, third = (0.0, 0.05, deep), (0.1, 0.05, deep), (0.2, 0.05, deep)
    sketch.drawn(
        [(-0.2, 0.0, d), (0.0, 0.0, d), (0.2, 0.0, d)], ARTERY, 0.02, flow=[4 * Q, Q]
    )
    above = junction_of(sketch, 0.2, 0.02, INTERMEDIATE)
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


def test_the_inlets_of_the_deep_bed_are_sorted_by_where_they_come_from() -> None:
    area = math.pi * 0.5**2
    fed = ca.deep_bed_inflow(deep_bed().network(), ring=(0.0, 0.5))
    assert list(fed) == [
        "inlets",
        "per_mm2",
        "not_from_the_intermediate_bed",
        "inflow",
        "through",
    ]
    inlets = fed["inlets"]
    assert inlets.index.name == "from" and list(inlets.columns) == ["inlets", "per_mm2"]
    assert list(inlets.index) == [
        "the deep bed",
        "a drawn artery",
        "a drawn vein",
        "the intermediate bed",
        "the superficial bed",
        "an arteriole between beds",
        "a venule between beds",
        "a capillary between beds",
        "nowhere",
    ]
    # the arteriole from the artery and the capillary from the intermediate bed; the
    # venule of 18 um is a collecting venule and no inlet
    assert inlets["inlets"].to_dict() == {
        **dict.fromkeys(inlets.index, 0.0),
        "a drawn artery": 1.0,
        "the intermediate bed": 1.0,
    }
    assert inlets["per_mm2"].tolist() == pytest.approx((inlets["inlets"] / area).tolist())
    assert fed["per_mm2"] == pytest.approx(2 / area)
    assert fed["not_from_the_intermediate_bed"] == pytest.approx(0.5)
    # the blood: three parts through the arteriole and one through the capillary
    assert fed["inflow"] == pytest.approx(4 * Q)
    assert fed["through"] == {
        "arterioles": pytest.approx(0.75),
        "capillaries": pytest.approx(0.25),
        "venules": 0.0,
    }
    # what the deep bed is given is counted where it enters, whatever leaves the bed
    more = ca.deep_bed_inflow(deep_bed(5 * Q).network(), ring=(0.0, 0.5))
    assert more["inflow"] == pytest.approx(4 * Q) and same(more["through"], fed["through"])

    sketch = Sketch(side=3.0, margin=0.1)
    d, deep = ON_TOP, BED_DEPTH[DEEP]
    sketch.drawn([(-1.2, 0.9, d), (1.2, 0.9, d)], ARTERY, 0.02, pieces=24)
    sketch.drawn([(-1.2, -0.9, d), (1.2, -0.9, d)], VEIN, 0.02, pieces=24)

    def on_the_deep_bed(x: float, y: float) -> Point:
        """A node of the deep bed: the end of one of its capillaries."""
        sketch.vessel([(x - 0.04, y, deep), (x, y, deep)], bed=DEEP)
        return (x, y, deep)

    # from the superficial and from the intermediate bed, each through a capillary
    # between beds, the second in three pieces
    sketch.vessel(
        [junction_of(sketch, -0.6, 0.65, SUPERFICIAL), on_the_deep_bed(-0.6, 0.6)],
        role=BETWEEN,
    )
    sketch.vessel(
        [junction_of(sketch, -0.4, 0.65, INTERMEDIATE), on_the_deep_bed(-0.4, 0.6)],
        role=BETWEEN,
        pieces=3,
    )
    # straight from the artery, through an arteriole between beds
    sketch.vessel([(-0.2, 0.9, d), on_the_deep_bed(-0.2, 0.8)], role=ARTERIOLE_BETWEEN)
    # from a vein, through a venule between beds of 8 um, which is no collecting venule
    sketch.vessel(
        [(0.0, -0.9, d), on_the_deep_bed(0.0, -0.8)], role=VENULE_BETWEEN, radius=0.004
    )
    # a vessel between beds that leaves the deep bed and comes back to it: an inlet at
    # either end, each from the deep bed
    sketch.vessel(
        [on_the_deep_bed(0.6, 0.0), (0.65, 0.03, 0.14), on_the_deep_bed(0.7, 0.0)],
        role=BETWEEN,
    )
    # inlets that begin where vessels between beds fork: by the kind of what goes on
    # there, an arteriole before a venule and a venule before a capillary
    for x, onward in (
        (-0.8, (ARTERIOLE_BETWEEN, VENULE_BETWEEN)),
        (-1.0, (VENULE_BETWEEN, BETWEEN)),
        (-1.2, (BETWEEN, BETWEEN)),
    ):
        fork = (x, 0.03, 0.12)
        sketch.vessel([fork, on_the_deep_bed(x, 0.0)], role=BETWEEN)
        for side, role in zip((-1, 1), onward):
            sketch.vessel([fork, (x + side * 0.02, 0.06, 0.1)], role=role, radius=0.003)
    # one that ends blind
    sketch.vessel([(0.0, 0.63, 0.12), on_the_deep_bed(0.0, 0.6)], role=BETWEEN)
    # a capillary of the deep bed stands on a node of the artery, and a vessel between
    # beds runs from there to the deep bed: both its ends stand on the deep bed, which is
    # asked for first, and it is an inlet from the deep bed at either
    sketch.vessel([(0.4, 0.9, d), (0.44, 0.9, deep)], bed=DEEP)
    sketch.vessel([(0.4, 0.9, d), on_the_deep_bed(0.4, 0.8)], role=BETWEEN)
    # a collecting venule, and an inlet nearer to the fovea than the ring
    sketch.vessel(
        [on_the_deep_bed(0.9, 0.0), (0.9, 0.03, 0.07)], role=VENULE_BETWEEN, radius=0.009
    )
    sketch.vessel(
        [junction_of(sketch, 0.2, 0.25, INTERMEDIATE), on_the_deep_bed(0.2, 0.2)],
        role=BETWEEN,
    )
    net = sketch.network()
    ring = math.pi * (1.4**2 - 0.5**2)
    found = ca.deep_bed_inflow(net)
    assert found["inlets"]["inlets"].to_dict() == {
        "the deep bed": 4.0,
        "a drawn artery": 1.0,
        "a drawn vein": 1.0,
        "the intermediate bed": 1.0,
        "the superficial bed": 1.0,
        "an arteriole between beds": 1.0,
        "a venule between beds": 1.0,
        "a capillary between beds": 1.0,
        "nowhere": 1.0,
    }
    assert found["per_mm2"] == pytest.approx(12 / ring)
    assert found["inlets"].loc["the deep bed", "per_mm2"] == pytest.approx(4 / ring)
    assert found["not_from_the_intermediate_bed"] == pytest.approx(11 / 12)
    # nothing here is solved: no blood is followed
    assert math.isnan(found["inflow"])
    assert all(math.isnan(share) for share in found["through"].values())
    # asked about the fovea, the one inlet there is found, which comes from the
    # intermediate bed
    inner = ca.deep_bed_inflow(net, ring=(0.0, 0.5))
    assert (
        inner["inlets"]["inlets"].sum() == 1 and inner["not_from_the_intermediate_bed"] == 0
    )
    # a deep bed without an inlet has no share of them
    none = ca.deep_bed_inflow(net, ring=(0.0, 0.1))
    assert none["per_mm2"] == 0 and math.isnan(none["not_from_the_intermediate_bed"])
    # a thicker venule from the vein is a collecting venule: an inlet less
    thicker = dataclasses.replace(
        net, radius=np.where((net.kind == VEIN) & net.made, 0.005, net.radius)
    )
    assert ca.deep_bed_inflow(thicker)["inlets"].loc["a drawn vein", "inlets"] == 0
    # the blood is counted in the field by the kind of the vessel that brings it, and a
    # vessel through which it leaves the bed brings none
    flow = np.full(net.piece_count, math.nan)
    between = net.made & (net.bed == CONNECTING)
    on_deep = net.touched(net.made & (net.bed == DEEP))
    into_b = between & on_deep[net.b] & ~on_deep[net.a]
    into_a = between & on_deep[net.a] & ~on_deep[net.b]
    flow[into_b], flow[into_a] = 2 * Q, -2 * Q
    leaving = (net.kind == VEIN) & (net.diameter_um > 10)
    flow[leaving] = -flow[leaving]
    solved = ca.deep_bed_inflow(dataclasses.replace(net, flow=flow))
    # eleven pieces bring two parts each: an arteriole, the thin venule and nine
    # capillaries, two of them the ends of the vessel that leaves the bed and comes back
    assert solved["inflow"] == pytest.approx(22 * Q)
    assert solved["through"] == {
        "arterioles": pytest.approx(1 / 11),
        "capillaries": pytest.approx(9 / 11),
        "venules": pytest.approx(1 / 11),
    }


def test_collecting_venules_are_the_wide_veins_between_beds_that_stand_on_the_deep_bed() -> (
    None
):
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
    # one through which blood runs into the deep bed is one: no flow is read
    drained(-1.0, 0.5, 18.0, flow=-Q)
    # a venule of a bed is none, which carries the label of its bed
    drained(1.0, 1.0, 12.0, role=VENULE)
    # nor is an arteriole between beds of 14 um that stands on the deep bed: it is no vein
    drained(0.5, -0.9, 14.0, role=ARTERIOLE_BETWEEN)
    # and one to whose foot a capillary of the deep bed brings the blood is one, where no
    # vessel has the role of a collecting venule: outside the ring here
    drained(-1.1, -1.1, 18.0, gathering=CAPILLARY)
    net = sketch.network()
    ring = math.pi * (1.4**2 - 0.5**2)
    found = ca.collecting_venules(net)
    lumens = [18.0, 18.0, 20.0, 16.0, 18.0, 18.0]
    assert found == {
        "feet": 6.0,
        "per_mm2": pytest.approx(4 / ring),
        "lumen_um": pytest.approx(np.mean(lumens)),
        "lumen_sd_um": pytest.approx(np.std(lumens)),
        # by role: where a collecting venule of the deep bed meets a venule between beds
        "by_role": 6.0,
    }
    # a vein of the least lumen is one of them
    assert ca.collecting_venules(net, least_lumen_um=16.0)["feet"] == 6
    assert ca.collecting_venules(net, least_lumen_um=16.5)["feet"] == 5
    thin_ones_too = ca.collecting_venules(net, least_lumen_um=5.0)
    assert thin_ones_too["feet"] == 7 and thin_ones_too["per_mm2"] == pytest.approx(5 / ring)
    assert thin_ones_too["by_role"] == 6
    inner = ca.collecting_venules(net, ring=(0.0, 0.5))
    assert inner["per_mm2"] == pytest.approx(1 / (math.pi * 0.25))
    none = ca.collecting_venules(a_small_network().network())
    assert none["feet"] == 0 and none["by_role"] == 0 and math.isnan(none["lumen_um"])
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


def test_the_feet_of_a_collecting_venule_are_one_within_40_um() -> None:
    sketch = Sketch(side=3.0, margin=0.1)
    d, deep = ON_TOP, BED_DEPTH[DEEP]

    def foot(x: float, y: float, lumen_um: float, top: Point) -> None:
        """A capillary of the deep bed that ends at a place, and a venule between beds
        that takes its blood up from there to another."""
        sketch.vessel([(x - 0.04, y, deep), (x, y, deep)], bed=DEEP)
        sketch.vessel([(x, y, deep), top], role=VENULE_BETWEEN, radius=lumen_um / 2000)

    # two veins that stand on the deep bed 30 um apart and meet above it: one venule,
    # at the place between its feet, with the lumen of the wider foot
    top = (1.015, 0.03, 0.09)
    foot(1.0, 0.0, 14.0, top)
    foot(1.03, 0.0, 20.0, top)
    # two that stand 50 um apart: two venules
    foot(0.0, 1.0, 16.0, (0.0, 1.03, 0.09))
    foot(0.05, 1.0, 16.0, (0.05, 1.03, 0.09))
    # three in a row, 30 um from one to the next: one, although its ends lie 60 um apart
    for x in (-1.03, -1.0, -0.97):
        foot(x, 0.0, 12.0, (x, 0.03, 0.09))
    found = ca.collecting_venules(sketch.network())
    lumens = [20.0, 16.0, 16.0, 12.0]
    assert (found["feet"], found["by_role"]) == (4.0, 0.0)
    assert found["per_mm2"] == pytest.approx(4 / (math.pi * (1.4**2 - 0.5**2)))
    assert found["lumen_um"] == pytest.approx(np.mean(lumens))
    assert found["lumen_sd_um"] == pytest.approx(np.std(lumens))
    venules = ca._collecting_venules(sketch.network(), ca._incidence(sketch.network()), 10.0)
    places = sorted(zip(venules.x.round(9).tolist(), venules.y.round(9).tolist()))
    assert places == [(-1.0, 0.0), (0.0, 1.0), (0.05, 1.0), (1.015, 0.0)]
    assert len(venules.feet) == 7 and sorted(np.bincount(venules.of_foot)) == [1, 1, 2, 3]

    # the lumen of a venule is that of the vessel between beds as it leaves its foot:
    # the mean by length over the pieces of its first 30 um
    sketch = Sketch(side=3.0, margin=0.1)
    sketch.vessel([(0.96, 0.0, deep), (1.0, 0.0, deep)], bed=DEEP)
    rising = [(1.0, 0.0, deep), (1.0, 0.02, deep), (1.0, 0.04, deep), (1.0, 0.06, 0.1)]
    for (start, end), lumen_um in zip(zip(rising[:-1], rising[1:]), (12.0, 16.0, 30.0)):
        sketch.vessel([start, end], role=VENULE_BETWEEN, radius=lumen_um / 2000)
    widening = ca.collecting_venules(sketch.network())
    assert widening["feet"] == 1 and widening["lumen_um"] == pytest.approx(14.0)
    # it is followed as far as it does not fork, and through no vessel of a bed
    sketch.vessel([(1.0, 0.02, deep), (1.03, 0.02, 0.12)], role=BETWEEN)
    assert ca.collecting_venules(sketch.network())["lumen_um"] == pytest.approx(12.0)
    # a vein between beds that stands on no node of the deep bed is no collecting venule
    # of it, nor is a drawn vein that does
    sketch = Sketch(side=3.0, margin=0.1)
    sketch.vessel(
        [junction_of(sketch, 1.0, 0.0, INTERMEDIATE), (1.0, 0.03, d)],
        role=VENULE_BETWEEN,
        radius=0.009,
    )
    sketch.vessel([(0.0, 0.96, deep), (0.0, 1.0, deep)], bed=DEEP)
    sketch.drawn([(0.0, 1.2, d), (0.0, 1.0, deep)], VEIN, 0.009)
    assert ca.collecting_venules(sketch.network())["feet"] == 0


def test_the_venules_of_the_deep_bed_drain_the_intermediate_bed_too() -> None:
    sketch = Sketch(side=3.0, margin=0.1)
    d, deep, middle = ON_TOP, BED_DEPTH[DEEP], BED_DEPTH[INTERMEDIATE]

    def collecting(x: float, y: float) -> None:
        """A collecting venule of the deep bed with its foot at a place."""
        sketch.vessel([(x - 0.04, y, deep), (x, y, deep)], bed=DEEP)
        sketch.vessel([(x, y, deep), (x, y - 0.02, 0.07)], role=VENULE_BETWEEN, radius=0.009)

    def draining(x: float, y: float, role: int = VENULE_BETWEEN) -> None:
        """A junction of the intermediate bed from which a thin vessel between beds
        goes up, a venule unless it is given another role."""
        sketch.vessel(
            [junction_of(sketch, x, y, INTERMEDIATE), (x, y - 0.02, 0.07)], role=role
        )

    # three collecting venules in the ring of 0.5 to 1.4 mm about the fovea
    collecting(1.0, 0.0)
    collecting(0.0, 1.0)
    collecting(-0.9, -0.3)
    # a draining place 30 um from the foot of the first
    draining(1.03, 0.0)
    # two nodes 30 um apart that drain the bed are one place, at the place between them,
    # 101 um from the foot of the second
    draining(0.0, 1.1)
    draining(0.03, 1.1)
    # a drawn vein that stands on a node of the bed drains it: 50 um from the third foot
    sketch.drawn(
        [(-0.95, -0.25, d), junction_of(sketch, -0.9, -0.25, INTERMEDIATE)], VEIN, 0.006
    )
    # one far from every collecting venule, and one nearer to the fovea than the ring
    draining(0.6, -0.6)
    draining(0.2, 0.2)
    # an arteriole between beds on a node of the bed brings blood and drains nothing
    draining(0.7, 0.7, role=ARTERIOLE_BETWEEN)
    net = sketch.network()
    ring = math.pi * (1.4**2 - 0.5**2)
    assert ca.draining_places(net) == {
        "places": 4.0,
        "per_mm2": pytest.approx(4 / ring),
        "per_collecting_venule": pytest.approx(4 / 3),
        "venules_with_one": pytest.approx(2 / 3),
    }
    # within 110 um every venule of the ring has one, within 20 um none
    assert ca.draining_places(net, within=0.11)["venules_with_one"] == 1.0
    assert ca.draining_places(net, within=0.02)["venules_with_one"] == 0.0
    # about the fovea: one place and no collecting venule
    inner = ca.draining_places(net, ring=(0.0, 0.5))
    assert inner["places"] == 1 and inner["per_mm2"] == pytest.approx(1 / (math.pi * 0.25))
    assert math.isnan(inner["per_collecting_venule"]) and math.isnan(
        inner["venules_with_one"]
    )
    # a draining place is looked for wherever the network holds one: the third venule,
    # 0.949 mm from the fovea, is the only one of a ring from 0.94 mm on, and its place
    # lies 0.934 mm from the fovea, outside that ring
    narrow = ca.draining_places(net, ring=(0.94, 0.975))
    assert (narrow["places"], narrow["per_collecting_venule"]) == (0.0, 0.0)
    assert narrow["venules_with_one"] == 1.0
    # collecting venules without a draining place anywhere
    sketch = Sketch(side=3.0, margin=0.1)
    collecting(1.0, 0.0)
    assert ca.draining_places(sketch.network()) == {
        "places": 0.0,
        "per_mm2": 0.0,
        "per_collecting_venule": 0.0,
        "venules_with_one": 0.0,
    }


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
# which way the capillaries run
# ----------------------------------------------------------------------------
def spokes(
    sketch: Sketch,
    about: tuple[float, float],
    inner: float,
    outer: float,
    count: int,
    bed: int = SUPERFICIAL,
    role: int | None = None,
    radius: float = 0.0035,
) -> float:
    """Straight vessels from one distance from a place to another, in ``count``
    directions about it, each one piece. Returns their length together."""
    for k in range(count):
        c, s = math.cos(2 * math.pi * (k + 0.5) / count), math.sin(
            2 * math.pi * (k + 0.5) / count
        )
        sketch.vessel(
            [
                (about[0] + inner * c, about[1] + inner * s, BED_DEPTH[bed]),
                (about[0] + outer * c, about[1] + outer * s, BED_DEPTH[bed]),
            ],
            bed=bed,
            role=role,
            radius=radius,
        )
    return count * (outer - inner)


def test_capillaries_run_towards_the_fovea_or_round_it_and_the_bands_say_which() -> None:
    # a round zone of 0.3 mm: its outline is the inner edge of the line of the ring
    sketch = about_the_fovea(axes=None, side=1.0)
    edge = 0.3 - LINE
    around = 720 * 2 * math.sin(math.pi / 720)
    # 45 um outside the outline a circle: capillaries that run round the fovea
    circle(sketch, edge + 0.045)
    # 65 to 95 um outside it spokes: capillaries that run towards it
    radial = spokes(sketch, (0.0, 0.0), edge + 0.065, edge + 0.095, 24)
    # 100 to 150 um outside it both: a circle at 120 um and spokes from 110 to 140 um
    circle(sketch, edge + 0.120)
    mixed = spokes(sketch, (0.0, 0.0), edge + 0.110, edge + 0.140, 36)
    net = sketch.network()
    bands = ((10.0, 30.0), (30.0, 60.0), (60.0, 100.0), (100.0, 150.0))
    found = ca.direction_to_the_radius(net, bands_um=bands)
    assert found.index.name == "band_um"
    assert list(found.index) == ["10-30", "30-60", "60-100", "100-150"]
    assert list(found.columns) == ["length_mm", "cos2"]
    round_it = around * (edge + 0.120)
    assert found["length_mm"].tolist() == pytest.approx(
        [0.0, around * (edge + 0.045), radial, round_it + mixed]
    )
    assert math.isnan(found.loc["10-30", "cos2"])
    assert found.loc["30-60", "cos2"] == pytest.approx(0.0, abs=1e-12)
    assert found.loc["60-100", "cos2"] == pytest.approx(1.0)
    assert found.loc["100-150", "cos2"] == pytest.approx(mixed / (round_it + mixed))
    # asked without bands: from 30 to 300 um outside the outline, all of them together
    all_of_them = around * (2 * edge + 0.165) + radial + mixed
    whole = ca.direction_to_the_radius(net)
    assert list(whole.index) == ["30-300"]
    assert whole.loc["30-300", "length_mm"] == pytest.approx(all_of_them)
    assert whole.loc["30-300", "cos2"] == pytest.approx((radial + mixed) / all_of_them)
    # the ring itself lies on the outline, in no band beyond it; and from the middle of a
    # zone that lies about the fovea the directions are the same
    from_the_zone = ca.direction_to_the_radius(net, bands_um=bands, from_the_zone=True)
    assert from_the_zone["cos2"].tolist()[1:] == pytest.approx(
        found["cos2"].tolist()[1:], abs=1e-4
    )
    # the capillaries are read by lumen: spokes of 12 um are none, whatever their role,
    # and an arteriole of the bed of 6 um is one
    sketch.vessel([(0.0, edge + 0.04, 0.0673), (0.0, edge + 0.05, 0.0673)], radius=0.006)
    sketch.vessel(
        [(0.0, -edge - 0.04, 0.0673), (0.0, -edge - 0.05, 0.0673)],
        role=ARTERIOLE,
        radius=0.003,
    )
    by_lumen = ca.direction_to_the_radius(sketch.network(), bands_um=bands)
    assert by_lumen.loc["30-60", "length_mm"] == pytest.approx(around * (edge + 0.045) + 0.01)
    assert by_lumen.loc["30-60", "cos2"] == pytest.approx(
        0.01 / (around * (edge + 0.045) + 0.01)
    )
    # another bed, of which there is nothing here
    deep = ca.direction_to_the_radius(net, bands_um=bands, bed=DEEP)
    assert deep["length_mm"].tolist() == [0.0] * 4 and deep["cos2"].isna().all()
    # a band that the network does not hold is refused
    with pytest.raises(
        ValueError,
        match=r"The band from 30 to 400 um outside the outline of the avascular zone does "
        r"not lie in what the network holds: its field of 1 mm at \(0, 0\) with its margin",
    ):
        ca.direction_to_the_radius(net, bands_um=((30.0, 400.0),))
    with pytest.raises(ValueError, match="no avascular zone to measure from"):
        ca.direction_to_the_radius(a_small_network().network())


def test_the_radius_is_that_from_the_fovea_or_that_from_the_middle_of_the_zone() -> None:
    # a round zone whose middle lies 40 um beside the foveal centre, with spokes about
    # that middle 60 to 90 um outside its outline
    middle = (0.04, 0.0)
    sketch = Sketch(side=1.0, margin=0.1)
    corners = circle(sketch, 0.25, role=RING, centre=middle)
    sketch.described["avascular_zone"] = {"outline_mm": [list(corner) for corner in corners]}
    edge = 0.25 - LINE
    length = spokes(sketch, middle, edge + 0.060, edge + 0.090, 36)
    net = sketch.network()
    from_the_zone = ca.direction_to_the_radius(net, ((30.0, 150.0),), from_the_zone=True)
    assert from_the_zone.loc["30-150", "length_mm"] == pytest.approx(length)
    # the middle of the zone is the mean place of its picture, to a pixel of 1 um
    assert from_the_zone.loc["30-150", "cos2"] == pytest.approx(1.0, abs=1e-4)
    # seen from the foveal centre they are turned by up to 7 degrees: the mean of
    # sin^2 of that angle is missing
    from_the_fovea = ca.direction_to_the_radius(net, ((30.0, 150.0),))
    turned = []
    for k in range(36):
        angle = 2 * math.pi * (k + 0.5) / 36
        at = (middle[0] + (edge + 0.075) * math.cos(angle), (edge + 0.075) * math.sin(angle))
        turned.append(math.atan2(at[1], at[0]) - angle)
    assert from_the_fovea.loc["30-150", "cos2"] == pytest.approx(
        float(np.mean(np.cos(turned) ** 2))
    )
    assert 0.98 < from_the_fovea.loc["30-150", "cos2"] < 0.999


def between_an_artery_and_a_vein() -> Sketch:
    """An artery along y = 0.1 and a vein along y = -0.1, across the field. Between
    them, 50 um apart: in the superficial bed capillaries that run straight from the
    one to the other, in the intermediate bed capillaries along the two, and in the
    deep bed capillaries at 45 degrees. Beyond the artery, 20 to 120 um from it, lie as
    many again of the superficial bed, which run on away from the vein."""
    sketch = Sketch(side=0.8, margin=0.1)
    d = ON_TOP
    sketch.drawn([(-0.48, 0.1, d), (0.48, 0.1, d)], ARTERY, 0.020, pieces=8)
    sketch.drawn([(0.48, -0.1, d), (-0.48, -0.1, d)], VEIN, 0.010, pieces=8)
    upper, middle, deep = (BED_DEPTH[bed] for bed in (SUPERFICIAL, INTERMEDIATE, DEEP))
    for k in range(-6, 7):
        x = 0.05 * k
        sketch.vessel([(x, 0.05, upper), (x, -0.05, upper)])
        sketch.vessel([(x, 0.12, upper), (x, 0.22, upper)])
        sketch.vessel([(x - 0.02, 0.0, middle), (x + 0.02, 0.0, middle)], bed=INTERMEDIATE)
        sketch.vessel([(x - 0.02, -0.02, deep), (x + 0.02, 0.02, deep)], bed=DEEP)
    return sketch


def test_capillaries_that_run_from_the_artery_to_the_vein_are_told_by_their_direction() -> (
    None
):
    net = between_an_artery_and_a_vein().network()
    found = ca.direction_to_the_way(net)
    assert found.index.name == "bed" and list(found.index) == [1, 2, 3]
    assert list(found.columns) == ["length_mm", "cos2", "share_between"]
    # the nearest point of a vessel is the middle of a part of 4 um: the way may lean by
    # a degree
    assert found.loc[SUPERFICIAL].to_dict() == {
        "length_mm": pytest.approx(13 * 0.1),
        "cos2": pytest.approx(1.0, abs=1e-3),
        "share_between": pytest.approx(0.5),
    }
    assert found.loc[INTERMEDIATE].to_dict() == {
        "length_mm": pytest.approx(13 * 0.04),
        "cos2": pytest.approx(0.0, abs=1e-3),
        "share_between": pytest.approx(1.0),
    }
    assert found.loc[DEEP].to_dict() == {
        "length_mm": pytest.approx(13 * 0.04 * math.sqrt(2)),
        "cos2": pytest.approx(0.5, abs=0.02),
        "share_between": pytest.approx(1.0),
    }
    # a pair is one whose two vessels both lie within reach, as they do for all of these;
    # the capillaries beyond the artery lie between no pair. With a reach under the 0.1 mm
    # from the capillaries to either vessel there is no pair
    near = ca.direction_to_the_way(net, within=0.09)
    assert near["length_mm"].tolist() == [0.0, 0.0, 0.0] and near["cos2"].isna().all()
    assert near["share_between"].tolist() == [0.0, 0.0, 0.0]
    assert ca.direction_to_the_way(net, within=0.11).equals(found)
    # the drawn vessels from a lumen on: the vein has 20 um, and without it there is no way
    assert ca.direction_to_the_way(net, least_lumen_um=20.0).equals(found)
    without_the_vein = ca.direction_to_the_way(net, least_lumen_um=30.0)
    assert without_the_vein["cos2"].isna().all()
    assert without_the_vein["share_between"].tolist() == [0.0, 0.0, 0.0]
    # the capillaries are read by lumen: of 12 um they are none
    wide = dataclasses.replace(net, radius=np.where(net.bed == DEEP, 0.006, net.radius))
    assert ca.direction_to_the_way(wide).loc[DEEP, "length_mm"] == 0
    assert math.isnan(ca.direction_to_the_way(wide).loc[DEEP, "share_between"])
    # a network without a drawn vessel has no way
    alone = ca.direction_to_the_way(without(net, net.drawn))
    assert alone["cos2"].isna().all() and alone["share_between"].tolist() == [0.0] * 3


def side_by_side(net: ca.Network, bed: int, from_both: bool) -> tuple[int, float]:
    """The pairs of capillary pieces of a bed that lie side by side, counted pair by
    pair as the measurement defines them, and the mean of cos 2 (the difference of
    their directions) by the product of their lengths: slowly, and by the strands that
    the sketch wrote."""
    pieces = np.flatnonzero(net.made & (net.bed == bed) & (net.diameter_um < 10))
    count, weighted, weights = 0, 0.0, 0.0
    for number, first in enumerate(pieces):
        for second in pieces[number + 1 :]:
            if net.strand[first] == net.strand[second]:
                continue
            step = net.middle[second] - net.middle[first]
            apart = float(np.hypot(*step))
            if not 0.02 <= apart <= 0.06:
                continue
            angles = []
            for piece in (first, second):
                angles.append(
                    math.atan2(
                        net.y[net.b[piece]] - net.y[net.a[piece]],
                        net.x[net.b[piece]] - net.x[net.a[piece]],
                    )
                )
            for asked in (0, 1) if from_both else (0,):
                normal = (-math.sin(angles[asked]), math.cos(angles[asked]))
                if (
                    abs(normal[0] * step[0] + normal[1] * step[1])
                    >= math.cos(math.pi / 4) * apart
                ):
                    weight = net.length[first] * net.length[second]
                    count += 1
                    weighted += weight * math.cos(2 * (angles[0] - angles[1]))
                    weights += weight
    return count, weighted / weights if weights else math.nan


def test_capillaries_that_lie_side_by_side_run_in_rows_or_do_not() -> None:
    sketch = Sketch(side=0.8, margin=0.1)
    upper, middle, deep = (BED_DEPTH[bed] for bed in (SUPERFICIAL, INTERMEDIATE, DEEP))
    # the superficial bed: six rows 35 um apart, each a vessel of ten pieces of 10 um
    for row in range(6):
        y = -0.3 + 0.035 * row
        sketch.vessel([(-0.05, y, upper), (0.05, y, upper)], pieces=10)
    # the intermediate bed: pairs of short vessels far from one another, one along x
    # and one along y, 40 um above its middle. In the first four the piece along x comes
    # first in the table; in the last four the one along y stands 8 um farther left, and
    # comes first
    for number in range(8):
        x = -0.35 + 0.1 * number
        beside = x if number < 4 else x - 0.008
        sketch.vessel([(x - 0.005, 0.0, middle), (x + 0.005, 0.0, middle)], bed=INTERMEDIATE)
        sketch.vessel([(beside, 0.035, middle), (beside, 0.045, middle)], bed=INTERMEDIATE)
    # the deep bed: pairs far from one another. Four of two parallel pieces of 10 um, 40
    # um apart; two of a piece of 10 um and, 40 um above it, one of 20 um that is turned
    # by 60 degrees
    for number in range(6):
        x = -0.25 + 0.1 * number
        sketch.vessel([(x - 0.005, 0.2, deep), (x + 0.005, 0.2, deep)], bed=DEEP)
        if number < 4:
            sketch.vessel([(x - 0.005, 0.24, deep), (x + 0.005, 0.24, deep)], bed=DEEP)
        else:
            c, s = 0.01 * math.cos(math.pi / 3), 0.01 * math.sin(math.pi / 3)
            sketch.vessel([(x - c, 0.24 - s, deep), (x + c, 0.24 + s, deep)], bed=DEEP)
    # the bed of the nerve fibre layer: one vessel that turns back and runs 35 um beside
    # itself: its pieces are no neighbours of one another
    radial = BED_DEPTH[NFL_BED]
    sketch.vessel(
        [
            (-0.05, 0.3, radial),
            (0.05, 0.3, radial),
            (0.05, 0.335, radial),
            (-0.05, 0.335, radial),
        ],
        bed=NFL_BED,
        pieces=5,
    )
    net = sketch.network()
    found = ca.rows_of_capillaries(net, beyond=0.0)
    assert found.index.name == "bed" and list(found.index) == [0, 1, 2, 3]
    assert list(found.columns) == ["pairs", "side_by_side"]
    assert found.loc[NFL_BED, "pairs"] == 0 and math.isnan(found.loc[NFL_BED, "side_by_side"])
    # rows: every pair is parallel. A piece has the seven of the next row beside it that
    # lie no more than 30 um along the row from it
    pairs, mean = side_by_side(net, SUPERFICIAL, from_both=False)
    assert pairs == 5 * (10 + 2 * (9 + 8 + 7)) and mean == pytest.approx(1.0)
    assert found.loc[SUPERFICIAL].to_dict() == {
        "pairs": pairs,
        "side_by_side": pytest.approx(1.0),
    }
    # across one another: a pair counts when the second piece lies beside the first, the
    # one that comes first in the table. The piece along y lies beside the piece along
    # x, above it; the piece along x lies before the end of the piece along y, not beside
    assert found.loc[INTERMEDIATE].to_dict() == {
        "pairs": 4.0,
        "side_by_side": pytest.approx(-1.0),
    }
    assert side_by_side(net, INTERMEDIATE, from_both=False) == (4, pytest.approx(-1.0))
    # parallel pairs weigh 10 um x 10 um each and the turned ones 10 um x 20 um, with
    # cos 120 degrees
    expected = (4 * 100 * 1.0 + 2 * 200 * -0.5) / (4 * 100 + 2 * 200)
    assert found.loc[DEEP].to_dict() == {
        "pairs": 6.0,
        "side_by_side": pytest.approx(expected),
    }

    # asked from both pieces, a pair counts once for each piece that has the other
    # beside it: twice in rows and once across. In the deep bed the parallel pairs count
    # twice and the turned ones once: seen from the turned piece, the other lies 60
    # degrees from its normal, before its end more than beside it
    both = ca.rows_of_capillaries(net, beyond=0.0, from_both=True)
    assert both.loc[SUPERFICIAL].to_dict() == {
        "pairs": 2.0 * pairs,
        "side_by_side": pytest.approx(1.0),
    }
    assert both.loc[INTERMEDIATE].to_dict() == {
        "pairs": 8.0,
        "side_by_side": pytest.approx(-1.0),
    }
    twice = (8 * 100 * 1.0 + 2 * 200 * -0.5) / (8 * 100 + 2 * 200)
    assert both.loc[DEEP].to_dict() == {"pairs": 10.0, "side_by_side": pytest.approx(twice)}
    for bed in (SUPERFICIAL, INTERMEDIATE, DEEP):
        count, mean = side_by_side(net, bed, from_both=True)
        assert (both.loc[bed, "pairs"], both.loc[bed, "side_by_side"]) == (
            count,
            pytest.approx(mean),
        )
    # the same vessels written in another order of their pieces: asked from the first
    # piece alone, other pairs count; asked from both, the same
    backwards = dataclasses.replace(
        net,
        **{name: getattr(net, name)[::-1].copy() for name in interchange.SEGMENT_COLUMNS},
    )
    turned = ca.rows_of_capillaries(backwards, beyond=0.0)
    assert (
        turned.loc[INTERMEDIATE, "pairs"] == 4 and turned.loc[SUPERFICIAL, "pairs"] == pairs
    )
    pd.testing.assert_frame_equal(
        ca.rows_of_capillaries(backwards, beyond=0.0, from_both=True), both
    )
    # where the piece along x always comes first, all eight pairs count from it
    along_y = np.abs(net.y[net.b] - net.y[net.a]) > np.abs(net.x[net.b] - net.x[net.a])
    x_first = np.argsort(along_y, kind="stable")
    in_that_order = dataclasses.replace(
        net, **{name: getattr(net, name)[x_first] for name in interchange.SEGMENT_COLUMNS}
    )
    assert ca.rows_of_capillaries(in_that_order, beyond=0.0).loc[INTERMEDIATE, "pairs"] == 8

    # asked without a distance, capillaries nearer to the fovea than 0.5 mm are left out:
    # all of these
    assert ca.rows_of_capillaries(net)["pairs"].tolist() == [0.0] * 4
    # and with one, those within it: the rows of the superficial bed lie 0.125 mm and
    # more from the fovea, the pairs of the others nearer
    outer = ca.rows_of_capillaries(net, beyond=0.12)
    assert outer.loc[SUPERFICIAL, "pairs"] == pairs and outer.loc[INTERMEDIATE, "pairs"] < 4
    # capillaries are read by lumen: rows of 12 um are none
    wide = dataclasses.replace(
        net, radius=np.where(net.bed == SUPERFICIAL, 0.006, net.radius)
    )
    assert ca.rows_of_capillaries(wide, beyond=0.0).loc[SUPERFICIAL, "pairs"] == 0


def test_the_capillaries_of_the_deep_bed_run_to_its_collecting_venules_or_do_not() -> None:
    sketch = Sketch(side=3.0, margin=0.1)
    deep = BED_DEPTH[DEEP]
    around = 720 * 2 * math.sin(math.pi / 720)

    def venule(foot: tuple[float, float]) -> dict[str, tuple[float, float]]:
        """A collecting venule with its foot at a place, and the deep bed about it: spokes
        20 to 45 um from the foot, a circle at 75 um, and at 110 to 140 um both. Returns
        for every band the length of the capillaries in it and of those that run to the
        foot."""
        x, y = foot
        sketch.vessel([(x, y, deep), (x + 0.01, y, deep)], bed=DEEP)
        sketch.vessel([(x, y, deep), (x, y, 0.07)], role=VENULE_BETWEEN, radius=0.009)
        near = spokes(sketch, foot, 0.020, 0.045, 8, bed=DEEP)
        circle(sketch, 0.075, bed=DEEP, centre=foot)
        far = spokes(sketch, foot, 0.110, 0.140, 8, bed=DEEP)
        circle(sketch, 0.125, bed=DEEP, centre=foot)
        return {
            "15-50": (near, near),
            "50-100": (around * 0.075, 0.0),
            "100-150": (far + around * 0.125, far),
            "150-250": (0.0, math.nan),
        }

    drawn = venule((1.0, 0.0))
    net = sketch.network()
    found = ca.direction_to_the_venules(net)
    assert found.index.name == "band_um" and list(found.index) == list(drawn)
    assert list(found.columns) == ["length_mm", "cos2"]
    for band, (length, towards) in drawn.items():
        assert found.loc[band, "length_mm"] == pytest.approx(length), band
        if length:
            assert found.loc[band, "cos2"] == pytest.approx(towards / length, abs=1e-12), band
        else:
            assert math.isnan(found.loc[band, "cos2"]), band
    # the first 15 um about the foot are left out: the capillary of 10 um that stands on it
    close = ca.direction_to_the_venules(net, bands_um=((0.0, 15.0),))
    assert close.loc["0-15"].to_dict() == {"length_mm": pytest.approx(0.01), "cos2": 1.0}
    # a second venule, 0.3 mm from the fovea, with the same bed about it: the capillaries
    # within 0.45 mm of the fovea are not looked at, unless that is asked
    venule((0.3, 0.0))
    two = sketch.network()
    assert ca.direction_to_the_venules(two).equals(found)
    with_the_inner = ca.direction_to_the_venules(two, not_within=0.0)
    assert with_the_inner["length_mm"].tolist() == pytest.approx(
        (2 * found["length_mm"]).tolist()
    )
    assert with_the_inner["cos2"].tolist()[:3] == pytest.approx(found["cos2"].tolist()[:3])
    # each capillary is held against the nearest foot: seen from the other venule alone,
    # the spokes about the first run across as often as along
    one = without(two, (np.hypot(two.middle[:, 0] - 1.0, two.middle[:, 1]) < 0.012))
    assert ca.collecting_venules(one)["feet"] == 1
    from_afar = ca.direction_to_the_venules(one, bands_um=((500.0, 900.0),))
    assert from_afar.loc["500-900", "length_mm"] == pytest.approx(
        sum(length for length, _ in drawn.values())
    )
    assert 0.2 < from_afar.loc["500-900", "cos2"] < 0.8
    # the bed that is asked for: the capillaries of the intermediate bed, of which this
    # network has none; and a network without a collecting venule has no direction
    other = ca.direction_to_the_venules(net, bed=INTERMEDIATE)
    assert other["length_mm"].tolist() == [0.0] * 4 and other["cos2"].isna().all()
    none = ca.direction_to_the_venules(without(net, net.kind == VEIN))
    assert none["length_mm"].tolist() == [0.0] * 4 and none["cos2"].isna().all()


def test_the_inclination_of_a_bed_is_that_of_its_capillaries_to_the_plane() -> None:
    sketch = Sketch(side=1.0, margin=0.1)
    upper, middle, deep = (BED_DEPTH[bed] for bed in (SUPERFICIAL, INTERMEDIATE, DEEP))
    # the superficial bed lies flat; the deep bed goes down 5 um in 50
    for y in (-0.2, -0.1, 0.1, 0.2):
        sketch.vessel([(-0.2, y, upper), (0.2, y, upper)], pieces=8)
        sketch.vessel([(-0.2, y + 0.02, deep), (-0.15, y + 0.02, deep + 0.005)], bed=DEEP)
    # the intermediate bed: as much on the projection flat as at 45 degrees, in steps
    steps = [(-0.2, 0.0, middle)]
    for number in range(8):
        x, _, depth = steps[-1]
        steps.append((x + 0.01, 0.0, depth + (0.01 if number % 2 else 0.0)))
    sketch.vessel(steps, bed=INTERMEDIATE)
    net = sketch.network()
    found = ca.inclination(net, ring=(0.0, 0.5))
    assert found.index.name == "bed" and list(found.index) == [0, 1, 2, 3]
    assert list(found.columns) == ["length_mm", "inclination_deg", "steeper_than_20deg"]
    assert found.loc[SUPERFICIAL].to_dict() == {
        "length_mm": pytest.approx(1.6),
        "inclination_deg": 0.0,
        "steeper_than_20deg": 0.0,
    }
    steep = 4 * 0.01 * math.sqrt(2)
    assert found.loc[INTERMEDIATE].to_dict() == {
        "length_mm": pytest.approx(0.04 + steep),
        "inclination_deg": pytest.approx(45.0 * steep / (0.04 + steep)),
        "steeper_than_20deg": pytest.approx(steep / (0.04 + steep)),
    }
    assert found.loc[DEEP].to_dict() == {
        "length_mm": pytest.approx(4 * math.hypot(0.05, 0.005)),
        "inclination_deg": pytest.approx(math.degrees(math.atan(0.1))),
        "steeper_than_20deg": 0.0,
    }
    assert found.loc[NFL_BED, "length_mm"] == 0 and found.loc[NFL_BED].iloc[1:].isna().all()
    # the capillaries whose middle lies in the ring: beyond 0.15 mm from the fovea the
    # two outer lines of the superficial bed, whole, and of the two inner ones the pieces
    # at their ends
    outer = ca.inclination(net, ring=(0.15, 0.5))
    in_the_ring = sum(
        0.05
        for y in (-0.2, -0.1, 0.1, 0.2)
        for k in range(8)
        if math.hypot(-0.175 + 0.05 * k, y) >= 0.15
    )
    assert outer.loc[SUPERFICIAL, "length_mm"] == pytest.approx(in_the_ring)
    assert outer.loc[INTERMEDIATE, "length_mm"] == pytest.approx(
        sum(
            0.01 * (math.sqrt(2) if number % 2 else 1.0)
            for number in range(8)
            if abs(-0.195 + 0.01 * number) >= 0.15
        )
    )
    # a capillary that goes straight down stands at 90 degrees to the plane
    sketch.vessel([(0.3, 0.0, upper), (0.3, 0.0, upper + 0.04)])
    with_a_dive = ca.inclination(sketch.network(), ring=(0.0, 0.5)).loc[SUPERFICIAL]
    assert with_a_dive["inclination_deg"] == pytest.approx(90.0 * 0.04 / 1.64)
    assert with_a_dive["steeper_than_20deg"] == pytest.approx(0.04 / 1.64)
    # capillaries by lumen, and a ring that the network holds with its margin
    wide = dataclasses.replace(net, radius=np.full(net.piece_count, 0.006))
    assert ca.inclination(wide, ring=(0.0, 0.5))["length_mm"].tolist() == [0.0] * 4
    assert ca.inclination(net, ring=(0.0, 0.6)).equals(found)
    with pytest.raises(
        ValueError,
        match=r"The ring from 0.5 to 1.4 mm about the fovea does not lie in what the network "
        r"holds: its field of 1 mm at \(0, 0\) with its margin of 0.1 mm",
    ):
        ca.inclination(net)


def test_a_bed_keeps_to_the_thickness_of_the_retina_in_which_it_belongs() -> None:
    # the layers are flat: the intermediate bed belongs between six tenths of the way
    # down the inner plexiform layer and 45 hundredths of the way down the inner nuclear
    upper = FLAT_LAYERS["z_gcl_ipl"] + 0.6 * (
        FLAT_LAYERS["z_ipl_inl"] - FLAT_LAYERS["z_gcl_ipl"]
    )
    lower = FLAT_LAYERS["z_ipl_inl"] + 0.45 * (
        FLAT_LAYERS["z_inl_opl"] - FLAT_LAYERS["z_ipl_inl"]
    )
    assert (upper, lower) == pytest.approx((0.0972, 0.1291))
    sketch = Sketch(centre=(2.0, 0.0), side=0.6, margin=0.1)
    # three capillaries of 7 um and 0.4 mm: one in the middle of the thickness, one whose
    # lumen reaches 1.7 um above it, and one whose centre lies 5.9 um below it
    for y, depth in ((-0.1, 0.1153), (0.0, 0.0990), (0.1, 0.1350)):
        sketch.vessel([(1.8, y, depth), (2.2, y, depth)], bed=INTERMEDIATE, pieces=4)
    # the capillaries of the beds above and below, each in its own thickness
    sketch.vessel([(1.8, 0.2, 0.05), (2.2, 0.2, 0.05)], bed=SUPERFICIAL)
    sketch.vessel([(1.8, -0.2, 0.16), (2.2, -0.2, 0.16)], bed=DEEP)
    net = sketch.network()
    found = ca.within_its_thickness(net)
    assert found == {
        "length_mm": pytest.approx(1.2),
        "thickness_um": pytest.approx(1000 * (lower - upper), rel=1e-6),
        "centre_outside": pytest.approx(1 / 3),
        "lumen_outside": pytest.approx(2 / 3),
        "farthest_above_um": pytest.approx(1000 * (upper - (0.0990 - 0.0035)), abs=1e-4),
        "farthest_below_um": pytest.approx(1000 * (0.1350 + 0.0035 - lower), abs=1e-4),
    }
    assert same(found, ca.within_its_thickness(net, INTERMEDIATE, 1.5))
    # the superficial bed in the ganglion cell layer, the deep bed from the lower limit
    # of the intermediate one to the outer nuclear layer
    above = ca.within_its_thickness(net, SUPERFICIAL)
    assert above["thickness_um"] == pytest.approx(45.0, rel=1e-6)
    assert (above["length_mm"], above["lumen_outside"]) == (pytest.approx(0.4), 0.0)
    below = ca.within_its_thickness(net, DEEP)
    assert below["thickness_um"] == pytest.approx(1000 * (0.175 - lower), rel=1e-6)
    assert (below["centre_outside"], below["farthest_below_um"]) == (0.0, 0.0)
    # a capillary that leaves its thickness on its way: 30 um of 0.4 mm lie in the
    # ganglion cell layer with their centre, and 41.7 um with their lumen
    leaving = Sketch(centre=(2.0, 0.0), side=0.6, margin=0.1)
    leaving.vessel([(1.8, 0.0, 0.05), (2.2, 0.0, 0.25)], bed=SUPERFICIAL)
    on_its_way = ca.within_its_thickness(leaving.network(), SUPERFICIAL)
    per_mm = math.hypot(0.4, 0.2) / 0.4
    assert on_its_way["length_mm"] == pytest.approx(0.4 * per_mm)
    assert on_its_way["centre_outside"] == pytest.approx(1 - 0.05 / 0.4, abs=0.011)
    assert on_its_way["lumen_outside"] == pytest.approx(1 - 0.043 / 0.4, abs=0.011)
    assert on_its_way["farthest_below_um"] == pytest.approx(175.0 + 3.5, abs=1.0)
    # only from a distance from the fovea on, 1.5 mm unless another is asked: this field
    # reaches from 1.7 mm
    # of each capillary the half that lies 2 mm and more from the fovea, to a part of 4 um
    farther = 0.2 + 2 * (2.2 - math.sqrt(2.0**2 - 0.1**2))
    assert ca.within_its_thickness(net, beyond=2.0)["length_mm"] == pytest.approx(
        farther, abs=0.008
    )
    nothing = ca.within_its_thickness(net, beyond=2.4)
    assert nothing["length_mm"] == 0 and math.isnan(nothing["centre_outside"])
    assert math.isnan(nothing["thickness_um"]) and math.isnan(nothing["farthest_above_um"])
    # by lumen: of 12 um they are no capillaries
    wide = dataclasses.replace(net, radius=np.full(net.piece_count, 0.006))
    assert ca.within_its_thickness(wide)["length_mm"] == 0
    # a thickness is given for the three beds of the inner retina, by the layer file
    for bed in (NFL_BED, CONNECTING):
        with pytest.raises(
            ValueError,
            match=r"A thickness is given for the superficial \(1\), the intermediate \(2\) "
            rf"and the deep bed \(3\); got {bed}",
        ):
            ca.within_its_thickness(net, bed)
    with pytest.raises(ValueError, match="The bed labels of a network are"):
        ca.within_its_thickness(net, 7)
    with pytest.raises(ValueError, match="reads the surface z_gcl_ipl of the layer grid"):
        ca.within_its_thickness(dataclasses.replace(net, grid=None))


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


def test_blood_is_kept_at_every_node_of_the_beds_or_the_node_is_counted() -> None:
    balanced = ca.flow_balance(supplied().network())
    # four junctions of the beds and two nodes inside capillaries
    assert balanced["nodes"] == 6 and balanced["out_of_balance"] == 0
    assert balanced["largest"] < 1e-12

    # a kept segment carries the flow of its tree, which the beds are not solved with:
    # an artery that is labelled with 3.3 parts where its beds take 3 is not looked at,
    # nor is a vein
    for labels in ({"of_the_artery": (5.0, 3.3)}, {"of_the_vein": (7.0, 1.0)}):
        found = ca.flow_balance(supplied(**labels).network())
        assert (found["nodes"], found["out_of_balance"]) == (6, 0)
    # a node of a piece that is not solved is not looked at
    not_solved = ca.flow_balance(supplied(first_capillary=math.nan).network())
    assert not_solved["nodes"] == 3 and not_solved["out_of_balance"] == 0
    # a made vessel that loses blood is found at both its ends: 0.3 parts of the 3.7 that
    # pass each
    leaking = supplied(first_capillary=1.2).network()
    lost = ca.flow_balance(leaking)
    assert (lost["nodes"], lost["out_of_balance"]) == (6, 2)
    assert lost["largest"] == pytest.approx(0.3 / (2 + 1.2 + 0.5))
    assert ca.flow_balance(leaking, tolerance=0.08)["out_of_balance"] == 2
    assert ca.flow_balance(leaking, tolerance=0.09)["out_of_balance"] == 0


def test_blood_is_kept_where_a_vessel_ends_and_only_in_the_field() -> None:
    d, bed = ON_TOP, BED_DEPTH[SUPERFICIAL]
    # a capillary that carries blood into a blind end: the blood appears at one of its ends
    # and is lost at the other, all that passes there
    sketch = supplied()
    sketch.vessel([(0.3, 0.0, bed), (0.35, 0.0, bed)], flow=Q)
    blind = ca.flow_balance(sketch.network())
    assert (blind["nodes"], blind["out_of_balance"], blind["largest"]) == (8, 2, 1.0)
    # the tip of a stem that carries blood on which nothing hangs loses it; the node at
    # which it leaves its kept artery is a root of the beds and is not looked at
    sketch = supplied()
    sketch.drawn([(-0.1, 0.2, d), (-0.1, 0.4, d)], ARTERY, 0.006, role=STEM, flow=2 * Q)
    tip = ca.flow_balance(sketch.network())
    assert (tip["nodes"], tip["out_of_balance"], tip["largest"]) == (7, 1, 1.0)
    # the tip of a kept artery is no node of the beds
    sketch = supplied()
    sketch.drawn([(-0.3, 0.4, d), (0.0, 0.4, d)], ARTERY, 0.01, flow=2 * Q)
    kept = ca.flow_balance(sketch.network())
    assert (kept["nodes"], kept["out_of_balance"]) == (6, 0)
    # a tip without flow and one that is not solved are no loss
    for flow in (0.0, math.nan):
        sketch = supplied()
        sketch.drawn([(-0.1, 0.2, d), (-0.1, 0.4, d)], ARTERY, 0.006, role=STEM, flow=flow)
        still = ca.flow_balance(sketch.network())
        assert (still["nodes"], still["out_of_balance"]) == (6, 0)

    # in the margin nothing is looked at: a node there may have lost a piece to the cut
    sketch = supplied()
    sketch.vessel([(0.52, 0.0, bed), (0.55, 0.0, bed)], flow=2 * Q)
    sketch.vessel([(0.55, 0.0, bed), (0.58, 0.0, bed)], flow=Q)
    in_the_margin = ca.flow_balance(sketch.network())
    assert (in_the_margin["nodes"], in_the_margin["out_of_balance"]) == (6, 0)

    # asked without a tolerance, a billionth of the throughput is looked for
    barely = supplied(first_capillary=1.5 * (1 + 2e-7)).network()
    found = ca.flow_balance(barely)
    assert found["out_of_balance"] == 2 and found["largest"] == pytest.approx(
        0.75e-7, rel=1e-3
    )
    assert same(found, ca.flow_balance(barely, tolerance=1e-9))
    assert ca.flow_balance(barely, tolerance=1e-6)["out_of_balance"] == 0

    # a node through which next to nothing runs is left out: 0.004 pL/s and less, which
    # is the last digit of a solver
    sketch = supplied()
    sketch.vessel([(0.3, 0.0, bed), (0.35, 0.0, bed)], flow=3e-9)
    trickle = sketch.network()
    left_out = ca.flow_balance(trickle)
    assert (left_out["nodes"], left_out["out_of_balance"]) == (6, 0)
    assert left_out["largest"] < 1e-12
    every = ca.flow_balance(trickle, least_throughput=0.0)
    assert (every["nodes"], every["out_of_balance"], every["largest"]) == (8, 2, 1.0)


def stemmed(
    of_the_stem: Sequence[float] = (3.0, 1.0),
    of_the_artery: Sequence[float] = (5.0, 2.0),
    of_the_vein: float = 3.0,
) -> Sketch:
    """A kept artery with a stem that hands its blood to the bed and ends: two parts
    through an arteriole at its middle and one through an arteriole at its tip. Two
    capillaries take them to a venule, and the venule to the tip of the stem of a kept
    vein, which is labelled with ``of_the_vein`` parts. The flows in units of 1e-6
    mm^3/s."""
    sketch = Sketch(side=1.0, margin=0.1)
    d, bed = ON_TOP, BED_DEPTH[SUPERFICIAL]
    thin = {"radius": 0.006, "role": STEM}
    sketch.drawn(
        [(-0.3, 0.2, d), (0.0, 0.2, d), (0.3, 0.2, d)],
        ARTERY,
        0.02,
        flow=[Q * flow for flow in of_the_artery],
    )
    sketch.drawn(
        [(0.0, 0.2, d), (0.0, 0.1, d), (0.0, 0.0, d)],
        ARTERY,
        flow=[Q * flow for flow in of_the_stem],
        **thin,
    )
    sketch.vessel([(0.0, 0.1, d), (0.1, 0.1, bed)], role=ARTERIOLE, flow=2 * Q)
    sketch.vessel([(0.0, 0.0, d), (0.1, 0.0, bed)], role=ARTERIOLE, flow=1 * Q, pathway=1)
    sketch.vessel([(0.1, 0.1, bed), (0.2, 0.05, bed)], flow=2 * Q)
    sketch.vessel([(0.1, 0.0, bed), (0.2, 0.05, bed)], flow=1 * Q)
    sketch.vessel([(0.2, 0.05, bed), (0.3, 0.05, d)], role=VENULE, flow=3 * Q)
    # the veins are drawn from the side of their parents, and their blood runs the other way
    sketch.drawn([(0.4, -0.2, d), (0.3, -0.1, d)], VEIN, 0.02, flow=-of_the_vein * Q)
    sketch.drawn([(0.3, -0.1, d), (0.3, 0.05, d)], VEIN, flow=-3 * Q, pathway=2, **thin)
    return sketch


def test_a_stem_is_solved_with_the_beds_and_a_kept_segment_is_not() -> None:
    # the middle and the tip of the arterial stem, three nodes of the bed, and the tip of
    # the venous stem: at each the blood is kept
    balanced = ca.flow_balance(stemmed().network())
    assert (balanced["nodes"], balanced["out_of_balance"]) == (6, 0)
    assert balanced["largest"] < 1e-12
    # a stem that carries 1.5 parts beyond its middle where it should carry 1: half a
    # part too many leaves the middle, of 6.5 that pass it, and half a part is lost at
    # the tip, of 2.5
    wrong = ca.flow_balance(stemmed(of_the_stem=(3.0, 1.5)).network())
    assert (wrong["nodes"], wrong["out_of_balance"]) == (6, 2)
    assert wrong["largest"] == pytest.approx(0.5 / 2.5)
    # where the stem leaves the artery the beds take their blood from the tree: that
    # node is a root of their solve, and whatever the artery is labelled with there, it
    # is not held against what the stem takes
    for labels in ((5.0, 2.0), (5.0, 2.5), (4.0, 2.0)):
        root = ca.flow_balance(stemmed(of_the_artery=labels).network())
        assert (root["nodes"], root["out_of_balance"]) == (6, 0)
    more = ca.flow_balance(stemmed(of_the_stem=(3.4, 1.0)).network())
    # 0.4 parts too many arrive at the middle of the stem, of 6.4 that pass it
    assert (more["nodes"], more["out_of_balance"]) == (6, 1)
    assert more["largest"] == pytest.approx(0.4 / 6.4)
    # a stem is read as a stem by its role: were its pieces kept segments, their nodes
    # would be roots, and only the three nodes of the bed would be looked at
    net = stemmed(of_the_stem=(3.0, 1.5)).network()
    as_kept = dataclasses.replace(net, role=np.where(net.role == STEM, KEPT, net.role))
    assert ca.flow_balance(as_kept) == {"nodes": 3.0, "out_of_balance": 0.0, "largest": 0.0}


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


def test_a_stem_delivers_the_blood_of_the_beds_to_the_kept_vein_at_its_foot() -> None:
    """With stems, the veins that are labelled with the flow of their tree are the kept
    ones, and a stem is solved with the beds: what the beds deliver arrives at a kept
    vein through the stem that stands on it, and is held against the label of the kept
    vein there. The nodes of the stem itself, at which a solve keeps its blood whatever
    the trees are labelled with, are not counted."""
    delivered = ca.delivered_over_nominal(stemmed().network())
    assert delivered.to_dict("records") == [
        {
            "x": 0.0,
            "y": 0.0,
            "nominal": pytest.approx(3 * Q),
            "delivered": pytest.approx(3 * Q),
            "ratio": pytest.approx(1.0),
        }
    ]
    # a kept vein that is labelled with 4 parts where its stem brings 3
    labelled_with_more = stemmed(of_the_vein=4.0).network()
    more = ca.delivered_over_nominal(labelled_with_more)
    assert more["nominal"].tolist() == pytest.approx([4 * Q])
    assert more["ratio"].tolist() == pytest.approx([0.75])
    # were the stem a kept segment, the blood would count where the venule arrives, at
    # the tip of the stem, against what the stem itself carries: 3 parts for 3
    as_kept = dataclasses.replace(
        labelled_with_more,
        role=np.where(labelled_with_more.role == STEM, KEPT, labelled_with_more.role),
    )
    assert ca.delivered_over_nominal(as_kept)["ratio"].tolist() == pytest.approx([1.0])


def test_the_pressure_at_a_root_is_that_of_the_kept_segment_and_not_of_the_stem() -> None:
    """A stem stands between a kept artery and the bed, and another between the bed
    and a kept vein. The roots of the bed are the feet of the two stems, and the
    pressures of the trees there are those of the kept segments; the nodes of the
    stems carry what a solve of the beds found, which is more on the arterial side
    and counts only for the highest pressure of a node."""
    sketch = stemmed()
    d, bed = ON_TOP, BED_DEPTH[SUPERFICIAL]
    for place, pressure in (
        # the kept artery and the kept vein, as their trees have them
        ((-0.3, 0.2, d), 50.0),
        ((0.0, 0.2, d), 48.0),
        ((0.3, 0.2, d), 46.0),
        ((0.3, -0.1, d), 24.0),
        ((0.4, -0.2, d), 22.0),
        # the two stems and the bed, as a solve has them
        ((0.0, 0.1, d), 66.0),
        ((0.0, 0.0, d), 64.0),
        ((0.1, 0.1, bed), 60.0),
        ((0.1, 0.0, bed), 58.0),
        ((0.2, 0.05, bed), 40.0),
        ((0.3, 0.05, d), 30.0),
    ):
        sketch.node(*place, pressure=pressure)
    net = sketch.network()
    assert ca.pressures(net) == {
        "arterial": 48.0,
        "venous": 24.0,
        "drop": 24.0,
        "highest": 66.0,
        "roots_below": None,
    }
    # were the stems kept segments, the roots would be their nodes on which the
    # arterioles and the venule stand: two parts leave at 66 mmHg and one at 64
    as_kept = dataclasses.replace(net, role=np.where(net.role == STEM, KEPT, net.role))
    assert ca.pressures(as_kept)["arterial"] == pytest.approx((66 * 2 + 64) / 3)
    assert ca.pressures(as_kept)["venous"] == 30.0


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
    d, bed = ON_TOP, BED_DEPTH[SUPERFICIAL]
    right = ca.ties_against_the_flow(supplied().network())
    assert right == {
        "on_veins": 2.0,
        "veins_giving": 0.0,
        "veins_giving_share": 0.0,
        "on_arteries": 2.0,
        "arteries_taking": 0.0,
        "arteries_taking_share": 0.0,
        "vein_roots": 2.0,
        "vein_roots_giving": 0.0,
        "vein_roots_giving_share": 0.0,
        "artery_roots": 2.0,
        "artery_roots_taking": 0.0,
        "artery_roots_taking_share": 0.0,
    }
    wrong = ca.ties_against_the_flow(supplied(first_tie=-2.0, last_venule=-3.0).network())
    assert (wrong["veins_giving"], wrong["veins_giving_share"]) == (1, 0.5)
    assert (wrong["arteries_taking"], wrong["arteries_taking_share"]) == (1, 0.5)
    assert (wrong["vein_roots_giving"], wrong["vein_roots_giving_share"]) == (1, 0.5)
    assert (wrong["artery_roots_taking"], wrong["artery_roots_taking_share"]) == (1, 0.5)
    not_solved = ca.ties_against_the_flow(supplied(first_tie=math.nan).network())
    assert (not_solved["on_arteries"], not_solved["on_veins"]) == (1, 2)
    assert (not_solved["artery_roots"], not_solved["vein_roots"]) == (1, 2)
    only_beds = Sketch()
    only_beds.vessel([(0.0, 0.0, 0.06), (0.1, 0.0, 0.06)], flow=Q)
    assert set(ca.ties_against_the_flow(only_beds.network()).values()) == {0.0}

    def with_a_second_tie(parts: float) -> dict[str, float]:
        """The first root of the vein with a second vessel on it, through which so many
        parts of blood run out of the vein, beside the venule that brings it two."""
        sketch = supplied()
        sketch.vessel([(-0.1, -0.1, d), (-0.15, -0.05, bed)], flow=parts * Q)
        return ca.ties_against_the_flow(sketch.network())

    # a root is a node, and it gives blood when more leaves it than arrives: with one part
    # out and two in, one tie of three runs against the flow and no root gives
    one_out = with_a_second_tie(1.0)
    assert (one_out["on_veins"], one_out["veins_giving"]) == (3, 1)
    assert (one_out["vein_roots"], one_out["vein_roots_giving"]) == (2, 0)
    # with three parts out it does
    three_out = with_a_second_tie(3.0)
    assert (three_out["veins_giving"], three_out["vein_roots_giving"]) == (1, 1)
    assert three_out["vein_roots_giving_share"] == 0.5
    # by more than a billionth of what the root with the most blood takes or gives, here
    # the three parts that the other root takes
    assert with_a_second_tie(2.0 * (1 + 1e-10))["vein_roots_giving"] == 0
    assert with_a_second_tie(2.0 * (1 + 1e-8))["vein_roots_giving"] == 1

    # a stem on a kept vein is solved with the beds: where blood runs out of the vein
    # into it, the root gives, though no tie runs against the flow
    for parts, gives in ((-1.0, 0), (5.0, 1)):
        sketch = supplied()
        sketch.drawn(
            [(-0.1, -0.1, d), (-0.1, -0.3, d)], VEIN, 0.006, role=STEM, flow=parts * Q
        )
        through_a_stem = ca.ties_against_the_flow(sketch.network())
        assert (through_a_stem["on_veins"], through_a_stem["veins_giving"]) == (2, 0)
        assert through_a_stem["vein_roots"] == 2
        assert through_a_stem["vein_roots_giving"] == gives
    # in the field, unless the margin is asked for: a twig of the vein that ends in the
    # margin, with a vessel there through which its blood runs into the bed
    sketch = supplied()
    sketch.drawn([(0.1, -0.1, d), (0.56, -0.1, d)], VEIN, 0.01, flow=-Q)
    sketch.vessel([(0.56, -0.1, d), (0.56, -0.05, bed)], flow=Q)
    net = sketch.network()
    assert same(ca.ties_against_the_flow(net), right)
    everywhere = ca.ties_against_the_flow(net, with_margin=True)
    assert (everywhere["on_veins"], everywhere["veins_giving"]) == (3, 1)
    assert (everywhere["vein_roots"], everywhere["vein_roots_giving"]) == (3, 1)
    assert everywhere["vein_roots_giving_share"] == pytest.approx(1 / 3)
    assert (everywhere["on_arteries"], everywhere["artery_roots"]) == (2, 2)


def test_a_root_at_which_a_kept_artery_and_a_kept_vein_end_is_a_venous_root() -> None:
    """A node of a kept segment on which a vessel of the solve stands is a root of the
    solve: venous where it is a node of a kept vein, arterial where it is a node of a
    kept artery and of no kept vein. So a node at which a kept artery ends and from
    which a kept vein leaves is a venous root and no arterial one, as the solve of the
    package takes it: it holds the pressure of the venous tree, and blood that leaves
    it into the beds is blood given by a vein. By tie such a node counts for neither:
    a tie is counted on an artery or on a vein where its node is a node of one of the
    two alone."""
    d, bed = ON_TOP, BED_DEPTH[SUPERFICIAL]

    def meeting(parts: float) -> dict[str, float]:
        """The sketch of two beds with its artery drawn on to the node (0.3, 0.05), a
        kept vein that begins there, and one capillary on that node through which so
        many parts of blood leave it."""
        sketch = supplied()
        sketch.drawn([(0.1, 0.2, d), (0.3, 0.05, d)], ARTERY, 0.02, flow=Q)
        sketch.drawn([(0.3, 0.05, d), (0.45, 0.05, d)], VEIN, 0.02, flow=-Q)
        sketch.vessel([(0.3, 0.05, d), (0.35, 0.0, bed)], flow=parts * Q)
        return ca.ties_against_the_flow(sketch.network())

    right = ca.ties_against_the_flow(supplied().network())
    assert (right["vein_roots"], right["artery_roots"]) == (2, 2)
    # blood arrives there from the beds: the node is one more venous root and no
    # arterial root, and no root runs the wrong way
    taking = meeting(-1.0)
    assert (taking["vein_roots"], taking["artery_roots"]) == (3, 2)
    assert (taking["vein_roots_giving"], taking["artery_roots_taking"]) == (0, 0)
    # blood leaves it into the beds: a vein gives, and no artery is counted as one
    # that hands blood on
    giving = meeting(1.0)
    assert (giving["vein_roots"], giving["artery_roots"]) == (3, 2)
    assert (giving["vein_roots_giving"], giving["artery_roots_taking"]) == (1, 0)
    assert giving["vein_roots_giving_share"] == pytest.approx(1 / 3)
    # by tie the capillary on that node is counted on neither vessel
    for found in (taking, giving):
        assert (found["on_veins"], found["on_arteries"]) == (2, 2)
        assert (found["veins_giving"], found["arteries_taking"]) == (0, 0)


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


def test_the_capillaries_of_a_flow_are_read_by_role_and_beside_it_by_lumen() -> None:
    sketch = Sketch(side=1.0, margin=0.1)
    d, upper = ON_TOP, BED_DEPTH[SUPERFICIAL]
    layer = 0.0009
    Rung = tuple[float, float, float, tuple[float, float]]

    def rung(
        bend: float,
        parts: float,
        bed: int = SUPERFICIAL,
        role: int | None = None,
        radius: float = 0.0035,
    ) -> Rung:
        """A vessel between the two junctions of its bed, 0.4 mm apart, through a point so
        far beside the line between them, with so many parts of blood: its length, its
        flow, its radius and the middle of its length."""
        depth = BED_DEPTH[bed]
        sketch.vessel(
            [(-0.2, 0.0, depth), (0.0, bend, depth), (0.2, 0.0, depth)],
            bed=bed,
            role=role,
            radius=radius,
            flow=parts * Q,
        )
        return (2 * math.hypot(0.2, bend), parts * Q, radius, (0.0, bend / 2))

    capillaries = [rung(0.02, 4.0), rung(0.06, 2.0), rung(0.10, 1.0)]
    # one that all but stands, and one of 2 um, in which the layer without cells leaves
    # next to nothing
    slow, narrow = rung(-0.10, 0.01), rung(-0.15, 0.02, radius=0.001)
    # a capillary of 12 um, and an arteriole of the bed of 8 um
    wide = rung(0.15, 8.0, radius=0.006)
    arteriole = rung(-0.05, 6.0, role=ARTERIOLE, radius=0.004)
    # the thin end of a stem, 8 um, from a kept artery to the first junction
    sketch.drawn([(-0.4, 0.3, d), (-0.2, 0.3, d)], ARTERY, 0.02)
    sketch.drawn([(-0.2, 0.3, d), (-0.2, 0.0, upper)], ARTERY, 0.004, role=STEM, flow=20 * Q)
    stem = (math.dist((-0.2, 0.3, d), (-0.2, 0.0, upper)), 20 * Q, 0.004, (-0.2, 0.15))
    # a capillary of which one half is solved: two parts through 0.2 mm x sqrt 2
    sketch.vessel([(-0.2, 0.0, upper), (0.0, -0.2, upper)], flow=2 * Q)
    sketch.vessel([(0.0, -0.2, upper), (0.2, 0.0, upper)])
    half = (0.2 * math.sqrt(2), 2 * Q, 0.0035, (-0.1, -0.1))
    deep = [rung(0.03, 3.0, bed=DEEP), rung(0.12, 1.5, bed=DEEP), rung(0.22, 1.0, bed=DEEP)]
    # and a capillary between the beds, which is of neither
    sketch.vessel([(0.2, 0.0, upper), (0.2, 0.0, BED_DEPTH[DEEP])], role=BETWEEN, flow=5 * Q)
    net = sketch.network()

    def by_role(group: Sequence[Rung]) -> dict[str, float]:
        """What the vessels of a group have by the reading of the roles."""
        length, flow, radius = (np.array(column) for column in list(zip(*group))[:3])
        speed = flow / (math.pi * radius**2)
        return {
            "vessels": float(len(group)),
            "flow_pl_s": flow.mean() / 1e-6,
            "speed_mm_s": speed.mean(),
            "red_cell_speed_mm_s": (
                flow / (math.pi * np.maximum(radius - layer, 0.0005) ** 2)
            ).mean(),
            "sd_over_mean": speed.std() / speed.mean(),
            "slow_share": length[speed < 0.1 * speed.mean()].sum() / length.sum(),
        }

    def red_cells(group: Sequence[Rung]) -> tuple[np.ndarray, np.ndarray]:
        length, flow, radius = (np.array(column) for column in list(zip(*group))[:3])
        return length, flow / (math.pi * np.maximum(radius - layer, 0.25 * radius) ** 2)

    def by_lumen(group: Sequence[Rung]) -> dict[str, float]:
        """What they have by the reading of the lumens: the speed of the red cells is
        what is held against its mean, and against its mean by length."""
        length, flow, radius = (np.array(column) for column in list(zip(*group))[:3])
        _, red = red_cells(group)
        return {
            "vessels": float(len(group)),
            "flow_pl_s": flow.mean() / 1e-6,
            "speed_mm_s": (flow / (math.pi * radius**2)).mean(),
            "red_cell_speed_mm_s": red.mean(),
            "sd_over_mean": red.std() / red.mean(),
            "slow_share": length[red < 0.1 * np.average(red, weights=length)].sum()
            / length.sum(),
        }

    found = ca.capillary_flow(net)
    assert list(found) == ["beds", "near_the_fovea", "deep_over_upper", "by_lumen"]
    assert list(found["by_lumen"]) == ["beds", "near_the_fovea", "deep_over_upper"]
    # by role: the capillaries, the wide one among them, and the solved half of the last
    of_role = [*capillaries, slow, narrow, wide, half]
    assert found["beds"]["vessels"].tolist() == [0, 7, 0, 3]
    assert found["beds"].loc[SUPERFICIAL].to_dict() == pytest.approx(by_role(of_role))
    assert found["beds"].loc[DEEP].to_dict() == pytest.approx(by_role(deep))
    assert found["near_the_fovea"] == pytest.approx(by_role([*of_role, *deep]))
    assert found["deep_over_upper"] == pytest.approx(
        by_role(deep)["speed_mm_s"] / by_role(of_role)["speed_mm_s"]
    )
    # by lumen: the vessels under 10 um that are solved from junction to junction, the
    # arteriole and the stem among them, without the wide capillary and the half
    of_lumen = [*capillaries, slow, narrow, arteriole, stem]
    thin = found["by_lumen"]
    assert thin["beds"].index.name == "bed" and list(thin["beds"].columns) == list(
        found["beds"].columns
    )
    assert thin["beds"]["vessels"].tolist() == [0, 7, 0, 3]
    assert thin["beds"].loc[SUPERFICIAL].to_dict() == pytest.approx(by_lumen(of_lumen))
    assert thin["beds"].loc[DEEP].to_dict() == pytest.approx(by_lumen(deep))
    assert thin["near_the_fovea"] == pytest.approx(by_lumen([*of_lumen, *deep]))
    deep_length, deep_red = red_cells(deep)
    upper_length, upper_red = red_cells(of_lumen)
    assert thin["deep_over_upper"] == pytest.approx(
        np.average(deep_red, weights=deep_length)
        / np.average(upper_red, weights=upper_length)
    )
    # the two readings are of other vessels, and of the one of 2 um they take the column
    # of red cells otherwise: half a micrometre across by role, a quarter of its radius by
    # lumen
    assert by_role(of_role)["speed_mm_s"] != pytest.approx(by_lumen(of_lumen)["speed_mm_s"])
    assert thin["beds"].loc[SUPERFICIAL, "sd_over_mean"] != pytest.approx(
        found["beds"].loc[SUPERFICIAL, "sd_over_mean"], rel=0.05
    )
    assert by_lumen([narrow])["red_cell_speed_mm_s"] == pytest.approx(
        4 * by_role([narrow])["red_cell_speed_mm_s"]
    )

    # in a ring about the fovea: the vessels the middle of whose length lies in it
    def in_the_ring(group: Sequence[Rung], ring: tuple[float, float]) -> list[Rung]:
        return [each for each in group if ring[0] <= math.hypot(*each[3]) < ring[1]]

    ring = (0.04, 0.5)
    there = ca.capillary_flow(net, ring=ring)
    assert there["beds"]["vessels"].tolist() == [0, 5, 0, 2]
    assert there["beds"].loc[SUPERFICIAL].to_dict() == pytest.approx(
        by_role(in_the_ring(of_role, ring))
    )
    assert there["by_lumen"]["beds"]["vessels"].tolist() == [0, 4, 0, 2]
    assert there["by_lumen"]["beds"].loc[SUPERFICIAL].to_dict() == pytest.approx(
        by_lumen(in_the_ring(of_lumen, ring))
    )
    assert there["by_lumen"]["beds"].loc[DEEP].to_dict() == pytest.approx(
        by_lumen(in_the_ring(deep, ring))
    )
    assert there["deep_over_upper"] == pytest.approx(
        by_role(in_the_ring(deep, ring))["speed_mm_s"]
        / by_role(in_the_ring(of_role, ring))["speed_mm_s"]
    )
    # what is near the fovea does not hang on the ring
    assert there["near_the_fovea"] == found["near_the_fovea"]
    assert there["by_lumen"]["near_the_fovea"] == thin["near_the_fovea"]
    # near the fovea by lumen: the vessels the middle of whose length lies within the
    # distance, eight within 0.105 mm. By role it takes a piece whose middle lies within
    # it: the pieces of the three vessels that bend least
    near = ca.capillary_flow(net, about_the_fovea=0.105)
    within = [each for each in [*of_lumen, *deep] if math.hypot(*each[3]) < 0.105]
    assert len(within) == 8
    assert near["by_lumen"]["near_the_fovea"] == pytest.approx(by_lumen(within))
    assert near["near_the_fovea"] == pytest.approx(
        by_role([capillaries[0], capillaries[1], deep[0]])
    )
    # a ring that the field does not hold is refused, and a network without a solved
    # vessel has no speed
    with pytest.raises(ValueError, match="The ring from 0.5 to 1.4 mm about the fovea"):
        ca.capillary_flow(net, ring=(0.5, 1.4))
    still = ca.capillary_flow(
        dataclasses.replace(net, flow=np.full(net.piece_count, math.nan))
    )
    assert still["by_lumen"]["beds"]["vessels"].tolist() == [0, 0, 0, 0]
    assert still["by_lumen"]["near_the_fovea"] == {"vessels": 0.0}
    assert math.isnan(still["by_lumen"]["deep_over_upper"])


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


def test_a_drawn_vessel_is_labelled_from_15_um_in_an_eye_of_average_caliber() -> None:
    def spokes_of(lumens: dict[int, Sequence[float]], role: int = KEPT) -> Sketch:
        """Drawn vessels of 0.4 mm from 0.2 to 0.6 mm from the fovea, one for every lumen
        (um) of a kind, each in a direction of its own."""
        sketch = Sketch(side=1.0, margin=0.1)
        number = 0
        for kind, of_kind in lumens.items():
            for lumen_um in of_kind:
                c, s = math.cos(0.5 * number), math.sin(0.5 * number)
                ends = [(0.2 * c, 0.2 * s, ON_TOP), (0.6 * c, 0.6 * s, ON_TOP)]
                sketch.drawn(ends, kind, lumen_um / 2000, role=role)
                number += 1
        return sketch

    lumens = {ARTERY: (14.0, 16.0, 17.0, 19.0), VEIN: (14.0, 16.0, 21.0, 23.0)}
    sketch = spokes_of(lumens)
    sketch.vessel([(0.0, 0.0, 0.06), (0.1, 0.0, 0.06)], role=VENULE, radius=0.02)
    net = sketch.network()
    found = ca.labelled(net)
    assert found.dtype == bool and found.shape == (net.piece_count,)
    # in an eye of average caliber: the vessels of 16 um and more, and nothing that was made
    assert sorted(net.diameter_um[found].round(6).tolist()) == [
        16.0,
        16.0,
        17.0,
        19.0,
        21.0,
        23.0,
    ]
    assert not found[net.made].any()
    # in an eye whose vessels are wider by a tenth, and whose veins by a third more than
    # that: an artery of 17 um would have 15.5 in the average eye, one of 16 um 14.5; a
    # vein of 23 um 15.7, and one of 21 um 14.3
    wider = dict(net.meta["anat"], eye={"caliber": 1.1, "vein_to_artery": 4 / 3})
    in_a_wide_eye = dataclasses.replace(net, meta=dict(net.meta, anat=wider))
    found = ca.labelled(in_a_wide_eye)
    assert sorted(
        zip(net.kind[found].tolist(), net.diameter_um[found].round(6).tolist())
    ) == [
        (ARTERY, 17.0),
        (ARTERY, 19.0),
        (VEIN, 23.0),
    ]
    # the cut can be put elsewhere
    assert ca.labelled(net, label_um=18.0).sum() == 3
    assert ca.labelled(in_a_wide_eye, label_um=14.0).sum() == 5
    # a stem is labelled as a kept segment is
    stems = spokes_of(lumens, role=STEM).network()
    assert np.array_equal(ca.labelled(stems), stems.diameter_um >= 15.0)
    assert ca.labelled(stems).sum() == 6

    # the labelled length per area of the field: six vessels of 0.4 mm in 1 mm^2, of
    # which the field cuts those that run on into its margin
    in_the_field = sum(
        length_in_square(
            [((0.2 * c, 0.2 * s, 0.0), (0.6 * c, 0.6 * s, 0.0))], (0.0, 0.0), 1.0
        )
        for number, lumen_um in enumerate((*lumens[ARTERY], *lumens[VEIN]))
        if lumen_um >= 15.0
        for c, s in [(math.cos(0.5 * number), math.sin(0.5 * number))]
    )
    assert 2.0 < in_the_field < 2.4
    assert ca.labelled_length(net) == pytest.approx(in_the_field, abs=0.012)
    assert ca.labelled_length(net, label_um=30.0) == 0.0
    assert ca.labelled_length(in_a_wide_eye) < 0.6 * ca.labelled_length(net)
    # what the crossings and the circle look at when they are not told
    assert ca.circle_crossings(net, radius=0.4) == {"arteries": 3.0, "veins": 3.0}
    assert ca.circle_crossings(in_a_wide_eye, radius=0.4) == {"arteries": 2.0, "veins": 1.0}

    # a network that does not say how wide the vessels of its eye are cannot say which of
    # them are labelled
    for anat in (
        {name: value for name, value in net.meta["anat"].items() if name != "eye"},
        dict(net.meta["anat"], eye={"caliber": 1.0}),
        dict(net.meta["anat"], eye=None),
    ):
        silent = dataclasses.replace(net, meta=dict(net.meta, anat=anat))
        for measure in (
            ca.labelled,
            ca.labelled_length,
            ca.artery_vein_crossings,
            lambda network: ca.circle_crossings(network, radius=0.4),
        ):
            with pytest.raises(
                ValueError,
                match=r"The lumen of a drawn vessel in an eye of average caliber is its lumen "
                r"over the caliber traits of the eye, and the description of the network, "
                r'meta\["anat"\], does not give them: its landmarks have no '
                r'\["eye"\]\["caliber"\] and \["eye"\]\["vein_to_artery"\]',
            ):
                measure(silent)
        # with the pieces chosen, nothing is asked of the traits
        assert len(ca.artery_vein_crossings(silent, silent.drawn)) == 0


def kept_and_stems() -> tuple[Sketch, pd.DataFrame]:
    """A network that draws an artery and a vein of a node table, and the node table: the
    artery in five segments, the first three of 40 um, then one of 26 um and one of 20
    um, with a twig of 30 um that ends beyond field and margin; the vein in three, of 50,
    28 and 26 um. Every segment is cut into three pieces. The eye has vessels wider by a
    tenth than the average eye, and veins by a tenth more."""
    sketch = Sketch(side=1.0, margin=0.1)
    d = ON_TOP
    sketch.described["anat"] = {"eye": {"caliber": 1.1, "vein_to_artery": 1.1}}
    rows = [
        # x, y, parent, radius, type
        (-0.5, 0.2, -1, 0.020, ARTERY),
        (-0.3, 0.2, 0, 0.020, ARTERY),
        (-0.1, 0.25, 1, 0.020, ARTERY),
        (0.1, 0.2, 2, 0.020, ARTERY),
        (0.3, 0.2, 3, 0.013, ARTERY),
        (0.5, 0.2, 4, 0.010, ARTERY),
        (0.1, 0.66, 3, 0.015, ARTERY),
        (-0.5, -0.2, -1, 0.025, VEIN),
        (-0.2, -0.2, 7, 0.025, VEIN),
        (0.1, -0.2, 8, 0.014, VEIN),
        (0.4, -0.2, 9, 0.013, VEIN),
    ]
    place = [(x, y, d) for x, y, *_ in rows]
    sketch.drawn(place[0:4], ARTERY, 0.020, pieces=3)
    sketch.drawn(place[3:5], ARTERY, 0.013, pieces=3)
    sketch.drawn(place[4:6], ARTERY, 0.010, pieces=3)
    sketch.drawn([place[3], place[6]], ARTERY, 0.015, pieces=3)
    sketch.drawn(place[7:9], VEIN, 0.025, pieces=3)
    sketch.drawn(place[8:10], VEIN, 0.014, pieces=3)
    sketch.drawn(place[9:11], VEIN, 0.013, pieces=3)
    table = pd.DataFrame(rows, columns=["x", "y", "parent", "radius", "vtype"])
    table.attrs["anat"] = {"eye": {"caliber": 1.1, "vein_to_artery": 1.1}}
    return sketch, table


def test_a_network_holds_whole_the_segments_that_it_has_to_keep() -> None:
    sketch, table = kept_and_stems()
    net = sketch.network()
    # the rows of the sketch are those of the table
    for row, (x, y) in enumerate(zip(table["x"], table["y"])):
        assert net.tree_node[node_at(net, x, y)] == row
    # to be kept are the segments of 23.5 um and more in an eye of average caliber, which
    # in this eye are arteries from 25.85 um and veins from 28.4: three of 40 um and one
    # of 26 um; of the veins the one of 50 um, and not those of 28 and of 26 um. The twig
    # of 30 um ends beyond the margin, and is not asked for
    whole = ca.segments_kept(net, table)
    assert whole == {"segments": 5.0, "not_whole": 0.0, "wide_stem_pieces": 0.0}
    # with another cut: 18 um in the average eye are 19.8 um of an artery and 21.8 of a
    # vein, which is every segment that the network holds whole
    assert ca.segments_kept(net, table, keep_um=18.0)["segments"] == 8
    assert ca.segments_kept(net, table, keep_um=40.0)["segments"] == 1
    # in an eye of average caliber the vein of 28 and the one of 26 um are to be kept too
    average = table.copy()
    average.attrs["anat"] = {"eye": {"caliber": 1.0, "vein_to_artery": 1.0}}
    assert ca.segments_kept(net, average)["segments"] == 7

    def changed(**columns: np.ndarray) -> dict[str, float]:
        return ca.segments_kept(dataclasses.replace(net, **columns), table)

    of_row = {row: np.flatnonzero(net.tree_segment == row) for row in range(len(table))}
    assert all(
        len(pieces) == 3 for row, pieces in of_row.items() if table["parent"][row] >= 0
    )
    # a segment of which a piece is missing is not whole
    assert ca.segments_kept(
        without(net, np.isin(np.arange(net.piece_count), of_row[2][1])), table
    ) == {
        "segments": 5.0,
        "not_whole": 1.0,
        "wide_stem_pieces": 0.0,
    }
    # nor is one of which the network has nothing
    gone = np.isin(net.tree_segment, (1, 8))
    assert ca.segments_kept(without(net, gone), table)["not_whole"] == 2
    # nor one whose piece has another lumen than the segment, or another type
    thinner = net.radius.copy()
    thinner[of_row[4][0]] = 0.0129
    assert changed(radius=thinner)["not_whole"] == 1
    other = net.kind.copy()
    other[of_row[8][2]] = ARTERY
    assert changed(kind=other)["not_whole"] == 1
    # nor one of which a piece lies off the segment, by 10 nm here
    aside = net.y.copy()
    aside[net.b[of_row[1][0]]] += 1e-5
    assert changed(y=aside)["not_whole"] == 1
    # a segment that is not asked for may lack what it likes
    assert (
        ca.segments_kept(without(net, np.isin(net.tree_segment, (5, 6, 9, 10))), table)
        == whole
    )

    # a stem is a part of a segment below the cut: its pieces have less than 23.5 um in
    # the average eye. Those of the two thin segments of the vein do, and those of the
    # artery of 26 um, 23.6 um there, do not
    as_stems = dataclasses.replace(
        net, role=np.where(np.isin(net.tree_segment, (4, 9, 10)), STEM, net.role)
    )
    found = ca.segments_kept(as_stems, table)
    assert found == {"segments": 5.0, "not_whole": 0.0, "wide_stem_pieces": 3.0}
    assert ca.segments_kept(as_stems, table, keep_um=24.0)["wide_stem_pieces"] == 0
    assert ca.segments_kept(as_stems, table, keep_um=23.0)["wide_stem_pieces"] == 6

    # the node table is the one of the eye: with its columns, its rows numbered from 0,
    # and the caliber traits of the eye
    for wrong in (
        table.drop(columns="radius"),
        table.set_axis(np.arange(1, len(table) + 1)),
        table.iloc[::-1],
    ):
        with pytest.raises(
            ValueError,
            match=r"The node table of an eye has the columns \['x', 'y', 'parent', 'radius', "
            r"'vtype'\] and its rows numbered from 0; this one lacks",
        ):
            ca.segments_kept(net, wrong)
    without_traits = table.copy()
    without_traits.attrs = {}
    with pytest.raises(
        ValueError, match=r'and the node table, attrs\["anat"\], does not give them'
    ):
        ca.segments_kept(net, without_traits)
    with pytest.raises(ValueError, match="A measurement is taken on a Network"):
        ca.segments_kept(table, table)


def test_an_artery_and_a_vein_cross_where_their_centrelines_do() -> None:
    net = crossing_trees().network()
    # asked without a choice of pieces: among the labelled vessels, which here are the
    # kept ones, the stem of 8 um being too thin
    assert np.array_equal(ca.labelled(net), net.kept)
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
    found = ca.artery_vein_crossings(net, net.drawn)
    assert found["pairs"].tolist() == [2, 1, 1]
    assert found["x"].tolist() == pytest.approx([-0.192, 0.2, 0.25])
    assert found["vein_um"].tolist() == pytest.approx([30.0, 20.0, 20.0])
    assert found["thinner_um"].tolist() == pytest.approx([30.0, 20.0, 20.0])
    assert found["gap_um"].tolist() == pytest.approx([30.0, 20.0, 20.0])
    # intersections are one crossing within 15 um of each other
    assert same(found, ca.artery_vein_crossings(net, net.drawn, together=0.015))
    assert len(ca.artery_vein_crossings(net, net.drawn, together=0.005)) == 4
    assert ca.artery_vein_crossings(net, net.drawn, together=0.06)["pairs"].tolist() == [2, 2]
    # asked without a choice, the labelled vessels are looked at: the vein of 10 um is
    # none of them, and the first crossing is that of one pair
    labelled = ca.artery_vein_crossings(net)
    assert labelled["pairs"].tolist() == [1, 1, 1]
    assert labelled.drop(columns="pairs").equals(found.drop(columns="pairs"))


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
    # asked without a choice of pieces: the labelled vessels, those of 15 um and more
    assert ca.circle_crossings(net) == {"arteries": 7.0, "veins": 3.0}
    assert same(ca.circle_crossings(net), ca.circle_crossings(net, pieces=ca.labelled(net)))
    assert ca.circle_crossings(net, pieces=net.kept) == {"arteries": 8.0, "veins": 4.0}
    assert ca.circle_crossings(net, least_lumen_um=20.0) == {"arteries": 6.0, "veins": 2.0}
    assert ca.circle_crossings(net, pieces=net.drawn) == {"arteries": 9.0, "veins": 4.0}
    assert ca.circle_crossings(net, radius=0.6) == {"arteries": 0.0, "veins": 0.0}
    # the winding artery begins on the circle of 1 mm, which it therefore does not cross
    assert ca.circle_crossings(net, radius=1.0) == {"arteries": 4.0, "veins": 3.0}
    assert ca.circle_crossings(net, radius=1.35) == {"arteries": 5.0, "veins": 3.0}
    # the drawn vessels that stand out on a picture, from 20 um on, and the thinner ones
    wide = ca.circle_crossings(net, pieces=net.drawn, least_lumen_um=20.0)
    thin = ca.circle_crossings(net, pieces=net.drawn, under_lumen_um=20.0)
    assert wide == {"arteries": 6.0, "veins": 2.0}
    assert thin == {"arteries": 3.0, "veins": 2.0}
    between = ca.circle_crossings(
        net, pieces=net.drawn, least_lumen_um=12.0, under_lumen_um=18.0
    )
    # from 12 um to under 18: two arteries of 12 um and the vein of 16
    assert between == {"arteries": 2.0, "veins": 1.0}
    # a vessel of exactly the least lumen counts: the vein of 16 um
    sixteen = float(net.diameter_um[(net.kind == VEIN) & (net.diameter_um < 17)].max())
    assert sixteen == pytest.approx(16.0)
    assert ca.circle_crossings(net, least_lumen_um=sixteen) == {"arteries": 7.0, "veins": 3.0}
    above = float(np.nextafter(sixteen, 20.0))
    assert ca.circle_crossings(net, least_lumen_um=above) == {"arteries": 7.0, "veins": 2.0}


# ----------------------------------------------------------------------------
# what cannot be
# ----------------------------------------------------------------------------
def crossed(
    sketch: Sketch,
    at: tuple[float, float],
    first: tuple[int | None, float, float],
    second: tuple[int | None, float, float],
    pieces: int = 1,
) -> None:
    """Two straight vessels of 40 um that cross at a place, the first along x and the
    second along y. Each is a bed label, or None for a vessel between beds, with a depth
    and a radius."""
    x, y = at
    for (bed, depth, radius), ends in zip(
        (first, second), (((x - 0.02, y), (x + 0.02, y)), ((x, y - 0.02), (x, y + 0.02)))
    ):
        points = [(px, py, depth) for px, py in ends]
        if bed is None:
            sketch.vessel(points, role=BETWEEN, radius=radius, pieces=pieces)
        else:
            sketch.vessel(points, bed=bed, radius=radius, pieces=pieces)


def test_two_vessels_that_cross_without_a_junction_are_counted_by_what_they_are() -> None:
    sketch = Sketch(side=1.0, margin=0.1)
    upper, middle, deep = (BED_DEPTH[bed] for bed in (SUPERFICIAL, INTERMEDIATE, DEEP))
    thin = 0.0035
    # two capillaries of the superficial bed at one depth, and two 20 um apart in depth
    crossed(sketch, (-0.4, 0.3), (SUPERFICIAL, upper, thin), (SUPERFICIAL, upper, thin))
    crossed(
        sketch, (-0.3, 0.3), (SUPERFICIAL, upper, thin), (SUPERFICIAL, upper + 0.02, thin)
    )
    # the superficial and the intermediate bed, 5 um apart in depth where two lumens of
    # 7 um need 7: one lumen runs through the other. And 8 um apart, where they do not
    crossed(sketch, (-0.2, 0.3), (SUPERFICIAL, 0.1, thin), (INTERMEDIATE, 0.105, thin))
    crossed(sketch, (-0.1, 0.3), (SUPERFICIAL, 0.1, thin), (INTERMEDIATE, 0.108, thin))
    # the intermediate and the deep bed, each at its depth
    crossed(sketch, (0.0, 0.3), (INTERMEDIATE, middle, thin), (DEEP, deep, thin))
    # a capillary of the deep bed and a vessel between beds, through each other
    crossed(sketch, (0.1, 0.3), (DEEP, deep, thin), (None, deep + 0.003, thin))
    # two vessels between beds, apart
    crossed(sketch, (0.2, 0.3), (None, 0.08, thin), (None, 0.13, thin))
    # a junction is no crossing: four capillaries that meet at a node
    for end in ((0.28, 0.3), (0.32, 0.3), (0.3, 0.28), (0.3, 0.32)):
        sketch.vessel([(0.3, 0.3, upper), (*end, upper)])
    # a drawn artery and a drawn vein, each crossed by a capillary of the superficial bed:
    # through the lumen of the artery, and 26 um under the vein, whose radius is 10
    sketch.drawn([(-0.45, 0.0, ON_TOP), (0.45, 0.0, ON_TOP)], ARTERY, 0.015, pieces=30)
    sketch.drawn([(-0.45, -0.2, ON_TOP), (0.45, -0.2, ON_TOP)], VEIN, 0.010, pieces=30)
    sketch.vessel([(-0.3, -0.02, 0.04), (-0.3, 0.02, 0.04)])
    sketch.vessel([(-0.3, -0.22, 0.056), (-0.3, -0.18, 0.056)])
    # a stem of the vein crosses the artery, 40 um under it, and a twig of the artery
    # crosses the artery at its depth
    sketch.drawn([(0.21, -0.2, ON_TOP), (0.21, 0.1, 0.09)], VEIN, 0.008, role=STEM)
    sketch.drawn(
        [(0.45, 0.0, ON_TOP), (0.4, 0.1, ON_TOP), (0.3, -0.1, ON_TOP)], ARTERY, 0.006
    )
    # in the margin: two capillaries of the deep bed at one depth
    crossed(sketch, (0.55, 0.3), (DEEP, deep, thin), (DEEP, deep, thin))
    net = sketch.network()
    found = ca.crossings_without_a_junction(net)
    assert found.index.names == ["vessels", "against"]
    assert list(found.columns) == ["crossings", "at_one_depth"]
    classes = ca.CROSSING_CLASSES
    assert classes == (
        "nerve fibre layer",
        "superficial",
        "intermediate",
        "deep",
        "between beds",
        "drawn artery",
        "drawn vein",
    )
    # one row for every pair of classes, the first being the one that stands first
    assert list(found.index) == [
        (first, second) for k, first in enumerate(classes) for second in classes[k:]
    ]
    expected = {
        ("superficial", "superficial"): (2, 1),
        ("superficial", "intermediate"): (2, 1),
        ("intermediate", "deep"): (1, 0),
        ("deep", "between beds"): (1, 1),
        ("between beds", "between beds"): (1, 0),
        ("superficial", "drawn artery"): (1, 1),
        ("superficial", "drawn vein"): (1, 0),
        ("drawn artery", "drawn vein"): (1, 0),
        ("drawn artery", "drawn artery"): (1, 1),
    }
    for pair in found.index:
        assert tuple(found.loc[pair]) == expected.get(pair, (0, 0)), pair
    assert found["crossings"].sum() == 11 and found["at_one_depth"].sum() == 5
    # with the margin, the two capillaries of the deep bed that cross there
    everywhere = ca.crossings_without_a_junction(net, with_margin=True)
    assert tuple(everywhere.loc[("deep", "deep")]) == (1, 1)
    assert everywhere["crossings"].sum() == 12
    # what a network must not have of this: capillaries of one bed through each other,
    # and vessels that are not drawn through drawn ones
    assert ca.inside_drawn_lumens(net)["crossings"] == 1

    # a vessel of several pieces is crossed once where it is crossed at a joint of two
    # of them, as the two are here when they are cut into an even number of pieces, 2 um
    # apart in depth; and a long piece is crossed wherever it is crossed
    for pieces in (1, 2, 3, 4, 8):
        sketch = Sketch(side=1.0, margin=0.1)
        crossed(
            sketch, (0.0, 0.0), (DEEP, deep, thin), (DEEP, deep + 0.002, thin), pieces=pieces
        )
        sketch.vessel([(-0.4, -0.1, deep), (0.4, 0.3, deep)], bed=DEEP)
        sketch.vessel([(0.1, -0.3, deep), (0.1, 0.3, deep)], bed=DEEP)
        net = sketch.network()
        once = ca.crossings_without_a_junction(net)
        assert tuple(once.loc[("deep", "deep")]) == (2, 2), pieces
        assert net.piece_count == 2 * pieces + 2
    # at one depth and cut in two, the two meet at a node: a junction, and no crossing
    sketch = Sketch(side=1.0, margin=0.1)
    crossed(sketch, (0.0, 0.0), (DEEP, deep, thin), (DEEP, deep, thin), pieces=2)
    assert ca.crossings_without_a_junction(sketch.network())["crossings"].sum() == 0
    # two vessels that end at one place and do not go on cross nothing
    sketch = Sketch(side=1.0, margin=0.1)
    sketch.vessel([(-0.1, 0.0, deep), (0.0, 0.0, deep)], bed=DEEP)
    sketch.vessel([(0.0, 0.0, deep + 0.002), (0.0, 0.1, deep + 0.002)], bed=DEEP)
    assert ca.crossings_without_a_junction(sketch.network())["crossings"].sum() == 0
    # a vessel that goes straight down has no line on the projection, and crosses nothing
    sketch.vessel([(-0.05, 0.0, 0.1), (-0.05, 0.0, 0.2)], role=BETWEEN)
    assert ca.crossings_without_a_junction(sketch.network())["crossings"].sum() == 0
    empty = ca.crossings_without_a_junction(a_small_network().network())
    assert len(empty) == 28 and (empty == 0).all().all()


def test_two_lumens_run_through_each_other_when_their_centres_are_nearer_than_their_radii() -> (
    None
):
    def gap_um(apart_um: float, first_um: float, second_um: float) -> float:
        """How far apart the walls of two crossing capillaries are, by the measurement:
        their depths differ by so many um, and they have these lumens."""
        sketch = Sketch(side=0.4, margin=0.1)
        crossed(
            sketch,
            (0.0, 0.0),
            (DEEP, 0.15, first_um / 2000),
            (DEEP, 0.15 + apart_um / 1000, second_um / 2000),
        )
        net = sketch.network()
        found = ca._crossings(net)
        assert len(found.gap) == 1 and (found.x[0], found.y[0]) == pytest.approx((0.0, 0.0))
        counted = ca.crossings_without_a_junction(net).loc[("deep", "deep")]
        assert counted["crossings"] == 1 and counted["at_one_depth"] == (found.gap[0] < 0)
        return 1000 * float(found.gap[0])

    assert gap_um(10.0, 7.0, 7.0) == pytest.approx(3.0)
    assert gap_um(6.0, 7.0, 7.0) == pytest.approx(-1.0)
    assert gap_um(6.0, 5.0, 6.0) == pytest.approx(0.5)
    assert gap_um(0.0, 7.0, 9.0) == pytest.approx(-8.0)
    # a vessel that goes down as it runs is held at the depth that it has at the crossing
    sketch = Sketch(side=0.4, margin=0.1)
    sketch.vessel([(-0.1, 0.0, 0.10), (0.1, 0.0, 0.20)], bed=DEEP)
    sketch.vessel([(0.05, -0.1, 0.17), (0.05, 0.1, 0.17)], bed=DEEP)
    found = ca._crossings(sketch.network())
    assert (found.x[0], found.y[0]) == pytest.approx((0.05, 0.0))
    assert 1000 * found.gap[0] == pytest.approx(abs(175.0 - 170.0) - 7.0)


def test_the_part_of_a_graph_that_hangs_together_in_two_ways_is_found_edge_by_edge() -> None:
    def together(count: int, edges: list[tuple[int, int]], edge: int) -> list[bool]:
        """Which edges lie with one on a closed way that passes no node twice, slowly: two
        edges do unless one node, taken out with its edges, parts them."""
        chosen = set(edges[edge])
        with_it = []
        for other in edges:
            parted = False
            for gone in range(count):
                left = [pair for pair in edges if gone not in pair]
                reach = {node for node in chosen if node != gone}
                if not reach or all(node == gone for node in other):
                    continue
                grown = True
                while grown:
                    grown = False
                    for u, v in left:
                        if (u in reach) != (v in reach):
                            reach |= {u, v}
                            grown = True
                if not any(node in reach for node in other if node != gone):
                    parted = True
                    break
            with_it.append(not parted)
        return with_it

    # two triangles that share a node, and a tail on one of them
    edges = [(0, 1), (1, 2), (2, 0), (2, 3), (3, 4), (4, 2), (4, 5)]
    tails, heads = (np.array(ends) for ends in zip(*edges))
    assert ca._in_one_block(6, tails, heads, 0).tolist() == [True] * 3 + [False] * 4
    assert ca._in_one_block(6, tails, heads, 4).tolist() == [False] * 3 + [True] * 3 + [False]
    # an edge on no closed way is alone
    assert ca._in_one_block(6, tails, heads, 6).tolist() == [False] * 6 + [True]
    # graphs drawn by chance: up to nine nodes, and no edge twice
    drawn = np.random.default_rng(7)
    for _ in range(150):
        count = int(drawn.integers(3, 10))
        pairs = [(u, v) for u in range(count) for v in range(u + 1, count)]
        keep = drawn.random(len(pairs)) < drawn.uniform(0.2, 0.6)
        edges = [pair for pair, kept in zip(pairs, keep) if kept]
        if not edges:
            continue
        # either end of an edge may be written first
        edges = [pair if drawn.random() < 0.5 else pair[::-1] for pair in edges]
        tails, heads = (np.array(ends) for ends in zip(*edges))
        for edge in drawn.choice(len(edges), size=min(3, len(edges)), replace=False):
            found = ca._in_one_block(count, tails, heads, int(edge)).tolist()
            assert found == together(count, edges, int(edge)), (edges, edge)


def without_ways() -> Sketch:
    """An artery and a vein across a field of 2 mm, with a bed between them and what
    blood cannot run through: see the test."""
    sketch = Sketch(side=2.0, margin=0.1)
    d, bed = ON_TOP, BED_DEPTH[SUPERFICIAL]
    sketch.drawn([(x, 0.5, d) for x in (-0.9, -0.6, -0.3, 0.0, 0.3, 0.6, 0.9)], ARTERY, 0.02)
    sketch.drawn([(x, -0.5, d) for x in (-0.9, -0.6, -0.3, 0.0, 0.3, 0.6, 0.9)], VEIN, 0.02)

    def capillary(*points: tuple[float, float]) -> None:
        sketch.vessel([(x, y, bed) for x, y in points])

    # a bed: an arteriole to a junction, two capillaries to a second junction, a venule
    sketch.vessel([(-0.6, 0.5, d), (-0.6, 0.2, bed)], role=ARTERIOLE)
    capillary((-0.6, 0.2), (-0.7, 0.0), (-0.6, -0.2))
    capillary((-0.6, 0.2), (-0.5, 0.0), (-0.6, -0.2))
    sketch.vessel([(-0.6, -0.2, bed), (-0.6, -0.5, d)], role=VENULE)
    # on the first junction a dead branch of 100 um, which ends blind
    capillary((-0.6, 0.2), (-0.5, 0.2))
    # on the second a loop of 120 um that comes back to it
    capillary((-0.6, -0.2), (-0.56, -0.24), (-0.52, -0.2), (-0.6, -0.2))
    # and a stalk of 100 um with a loop at its end: reached and left through one node
    capillary((-0.6, -0.2), (-0.7, -0.2))
    capillary((-0.7, -0.2), (-0.75, -0.15), (-0.8, -0.2), (-0.75, -0.25), (-0.7, -0.2))
    # two junctions with three capillaries between them, on no drawn vessel: an island
    capillary((0.0, 0.05), (0.0, -0.05))
    capillary((0.0, 0.05), (-0.05, 0.0), (0.0, -0.05))
    capillary((0.0, 0.05), (0.05, 0.0), (0.0, -0.05))
    # a part that hangs on the artery at three places and on no vein, and a vessel from
    # the vein to the vein
    for x in (0.0, 0.3, 0.6):
        sketch.vessel([(x, 0.5, d), (0.3, 0.3, bed)], role=ARTERIOLE)
    sketch.vessel([(0.3, -0.5, d), (0.45, -0.4, bed), (0.6, -0.5, d)], role=VENULE)
    # a vessel from the artery that the edge of the network cuts: what lies beyond it may
    # be a vein
    sketch.vessel([(0.9, 0.5, d), (1.09, 0.5, bed)], role=ARTERIOLE)
    # and one to the vein that the edge cuts: what lies beyond it may be an artery
    sketch.vessel([(0.0, -1.09, bed), (0.0, -0.5, d)], role=VENULE)
    # a vessel on the vein that ends blind in the margin, 70 um from the edge
    sketch.vessel([(0.9, -0.5, d), (1.03, -0.5, bed)], role=VENULE)
    return sketch


def test_what_blood_cannot_run_through_is_found_without_a_flow() -> None:
    net = without_ways().network()
    found = ca.without_a_way(net)
    assert list(found) == [
        "blind_ends",
        "islands",
        "vessels",
        "on_no_way",
        "on_no_way_mm",
        "arteries_only",
        "veins_only",
        "neither",
    ]
    d, bed = ON_TOP, BED_DEPTH[SUPERFICIAL]
    slanted = math.dist((0.0, 0.5, d), (0.3, 0.3, bed))
    upright = math.dist((0.3, 0.5, d), (0.3, 0.3, bed))
    # the dead branch, the loop, the stalk and the loop at its end, the three of the
    # island, the three on the artery alone, the one from the vein to the vein, and the
    # one that ends blind in the margin, whose middle lies in the field
    dead = [
        0.1,
        0.08 + 2 * math.hypot(0.04, 0.04),
        0.1,
        4 * math.hypot(0.05, 0.05),
        0.1,
        2 * math.hypot(0.05, 0.05),
        2 * math.hypot(0.05, 0.05),
        slanted,
        upright,
        slanted,
        math.dist((0.3, -0.5, d), (0.45, -0.4, bed))
        + math.dist((0.45, -0.4, bed), (0.6, -0.5, d)),
        math.dist((0.9, -0.5, d), (1.03, -0.5, bed)),
    ]
    assert found == {
        # of the dead branch; the one in the margin is not counted, nor the cut end
        "blind_ends": 1.0,
        "islands": 1.0,
        # four of the bed, the twelve, and the two vessels that the edge cut
        "vessels": 18.0,
        "on_no_way": 12.0,
        "on_no_way_mm": pytest.approx(sum(dead)),
        "arteries_only": 1.0,
        # the vessel from the vein to the vein, and the one that ends in the margin
        "veins_only": 2.0,
        "neither": 1.0,
    }
    # a network in which every vessel lies on a way: an arteriole, two capillaries and a
    # venule, and beside them an arteriole, a capillary and a venule that are one vessel
    # between two junctions, from the artery to the vein
    clean = ca.without_a_way(supplied().network())
    assert clean == {
        "blind_ends": 0.0,
        "islands": 0.0,
        "vessels": 5.0,
        "on_no_way": 0.0,
        "on_no_way_mm": 0.0,
        "arteries_only": 0.0,
        "veins_only": 0.0,
        "neither": 0.0,
    }
    # a vessel that the edge cut may go on to a vein, or come from an artery: the venule
    # of the first bed taken away, its bed hangs on the artery alone, and is dead
    no_venule = without(net, (net.role == VENULE) & np.isclose(net.middle[:, 0], -0.6))
    alone = ca.without_a_way(no_venule)
    # its arteriole and its two capillaries are dead with what was dead before
    assert (alone["arteries_only"], alone["on_no_way"]) == (2.0, 15.0)
    assert alone["vessels"] == 17
    # with a capillary from its second junction to the edge of the network, it may not be
    sketch = without_ways()
    sketch.pieces = [
        piece
        for piece in sketch.pieces
        if not (piece[5] == VENULE and sketch.places[piece[1]][0] == -0.6)
    ]
    sketch.vessel([(-0.6, -0.2, bed), (-1.09, -0.2, bed)])
    cut = ca.without_a_way(sketch.network())
    assert (cut["arteries_only"], cut["veins_only"], cut["on_no_way"]) == (1.0, 2.0, 12.0)
    assert cut["blind_ends"] == 1
    # a ring of capillaries that hangs on nothing is an island; it has no junction, and
    # is no vessel between two
    ring = Sketch(side=1.0, margin=0.1)
    circle(ring, 0.1, count=60)
    lonely = ca.without_a_way(ring.network())
    assert (lonely["islands"], lonely["neither"], lonely["blind_ends"]) == (1, 1, 0)
    assert (lonely["vessels"], lonely["on_no_way"]) == (1, 0)


def test_a_cut_that_falls_on_a_junction_makes_no_dead_vessel_of_what_goes_on() -> None:
    """A network holds the pieces whose middle lies in its field and margin. Where the
    edge cuts at a junction, the junction keeps two of its three vessels and looks like
    any node of a vessel, and what hung on the eye through the third seems to lead
    nowhere. It is not counted so: a node near the edge may have lost a piece, and what
    reaches it may go on. What is dead whatever lies beyond the edge is still found."""
    d, bed = ON_TOP, BED_DEPTH[SUPERFICIAL]
    eye = Sketch(side=2.0, margin=0.1)
    along = (-0.9, -0.6, -0.3, 0.0, 0.3, 0.6, 0.9)
    eye.drawn([(x, 0.5, d) for x in along], ARTERY, 0.02)
    eye.drawn([(x, -0.5, d) for x in along], VEIN, 0.02)
    # a junction between an arteriole and a venule, from which two capillaries run to a
    # second junction; a venule leaves that one for the vein farther out
    eye.vessel([(0.3, 0.5, d), (0.3, 0.0, bed)], role=ARTERIOLE)
    eye.vessel([(0.3, 0.0, bed), (0.3, -0.5, d)], role=VENULE)
    for bow in (0.05, -0.05):
        eye.vessel([(x, y, bed) for x, y in ((0.3, 0.0), (0.45, bow), (0.59, 0.0))])
    eye.vessel([(0.59, 0.0, bed), (0.75, -0.2, bed), (0.9, -0.5, d)], role=VENULE)
    # two venules from the vein that meet at a node on which an arteriole arrives from
    # the artery farther out
    eye.vessel([(-0.3, -0.5, d), (-0.59, -0.3, bed)], role=VENULE)
    eye.vessel([(-0.59, -0.3, bed), (0.0, -0.5, d)], role=VENULE)
    eye.vessel([(-0.9, 0.5, d), (-0.75, 0.2, bed), (-0.59, -0.3, bed)], role=ARTERIOLE)
    # and on the first junction a branch of 141 um that ends blind
    eye.vessel([(0.3, 0.0, bed), (0.2, 0.1, bed)])

    nothing_else = {"islands": 0.0, "arteries_only": 0.0, "veins_only": 0.0, "neither": 0.0}
    the_branch = {
        "blind_ends": 1.0,
        "on_no_way": 1.0,
        "on_no_way_mm": pytest.approx(0.02**0.5),
    }
    assert ca.without_a_way(eye.network()) == {**the_branch, **nothing_else, "vessels": 9.0}

    # a field of 1 mm with its margin of 0.1 mm ends at 0.6 mm: the second junction and
    # the node of the two venules lie 10 um inside that edge, and the vessel that leaves
    # each of them outward has the middle of its first piece beyond it
    for part in (eye.cut_out((0.0, 0.0), 1.0, 0.1), eye.cut_out((0.0, 0.0), 1.2, 0.0)):
        net = part.network()
        for x, y in ((0.59, 0.0), (-0.59, -0.3)):
            (node,) = np.flatnonzero(np.isclose(net.x, x) & np.isclose(net.y, y))
            assert net.degree()[node] == 2
        # the two capillaries are no loop on one node, the two venules no part on veins
        # alone: each of the four ends at a node from which the eye may go on
        assert ca.without_a_way(net) == {**the_branch, **nothing_else, "vessels": 7.0}
    # 30 um inside the edge a node has lost nothing: there the same vessels are dead
    far = eye.cut_out((0.0, 0.0), 1.04, 0.1).network()
    assert ca.without_a_way(far)["on_no_way"] == 3.0
    assert ca.without_a_way(far)["veins_only"] == 1.0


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
    assert list(found) == [
        "crossings",
        "crossings_per_mm2",
        "made_mm",
        "made_mm_per_mm2",
        "capillaries_mm",
        "more_than_3um_inside_mm",
        "deepest_um",
    ]
    # of the two capillaries that cross the artery in the field, one does so at its
    # depth; the field has 1 mm^2
    assert (found["crossings"], found["crossings_per_mm2"]) == (1.0, 1.0)
    assert found["made_mm"] == pytest.approx(chord, abs=0.004)
    assert found["made_mm_per_mm2"] == found["made_mm"]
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
    # it leaves the artery at a node of it and does not cross its axis again
    assert with_it["crossings"] == 1
    assert with_it["capillaries_mm"] == found["capillaries_mm"]
    assert with_it["made_mm"] - with_it["capillaries_mm"] == pytest.approx(
        0.05 + 0.025, abs=0.004
    )
    # where it is counted it runs 2.5 to 5 um beside the axis
    assert with_it["deepest_um"] == pytest.approx(27.5, abs=0.2)

    clean = ca.inside_drawn_lumens(a_small_network().network())
    assert clean == dict.fromkeys(found, 0.0)
    # in a field of another size the numbers per area are those of its area
    small = Sketch(side=0.5, margin=0.1)
    small.drawn([(-0.3, 0.0, axis), (0.3, 0.0, axis)], ARTERY, radius, pieces=60)
    for x in (-0.1, 0.1):
        small.vessel([(x, -0.1, 0.060), (x, 0.1, 0.060)])
    twice = ca.inside_drawn_lumens(small.network())
    assert (twice["crossings"], twice["crossings_per_mm2"]) == (2.0, 8.0)
    assert twice["made_mm_per_mm2"] == pytest.approx(twice["made_mm"] / 0.25)
    assert twice["made_mm"] == pytest.approx(2 * chord, abs=0.008)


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

    # the pieces that the removal left standing on no way, in what the network holds:
    # the entry pieces of left_saved in the same record
    assert ca.left_standing(net) is None and ca.left_standing(bare) is None
    none_left = ca.left_standing(reporting(removed))
    assert none_left == 0 and isinstance(none_left, int)
    one_vessel = {
        "pieces": 21,
        "length_mm": 0.22,
        "by_bed_mm": [0, 0.22, 0, 0, 0],
        "places": [],
    }
    assert ca.left_standing(reporting(dict(removed, left_saved=one_vessel))) == 21
    for record in (
        {},
        None,
        {"saved_share": 0.0046},
        dict(removed, left_saved=None),
        dict(removed, left_saved={}),
        dict(removed, left_saved={"pieces": None}),
    ):
        assert ca.left_standing(reporting(record)) is None
    # what a maker reports is read and not held against the graph, which says of a
    # honeycomb without a drawn vessel, well inside what the network holds, that it is
    # an island, every vessel of it on no way
    alone = Sketch(side=0.8, margin=0.1)
    honeycomb(alone, EDGE, 0.3, SUPERFICIAL)
    reported = dict(alone.meta(), removed=dict(removed, left_saved=one_vessel))
    island = dataclasses.replace(alone.network(), meta=reported)
    on_the_graph = ca.without_a_way(island)
    assert on_the_graph["vessels"] > 100 and ca.left_standing(island) == 21
    assert (on_the_graph["islands"], on_the_graph["on_no_way"]) == (
        1,
        on_the_graph["vessels"],
    )
    # the honeycomb of the fixture reaches the edge of what its network holds, where
    # every vessel may go on to an artery or a vein: nothing of it is on no way for sure
    at_the_edge = ca.without_a_way(reporting(dict(removed, left_saved=one_vessel)))
    assert (at_the_edge["islands"], at_the_edge["on_no_way"]) == (0, 0)
    assert at_the_edge["vessels"] > 100 and at_the_edge["neither"] == 0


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
        "arterial twigs under 15 um",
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
    # the stem of 12 um is an arterial twig under 15 um as well
    assert zone.loc["arterial twigs under 15 um"].equals(zone.loc["stems"])
    for name in ("arterial twigs under 15 um", "stems", "kept veins under 45 um"):
        up_to_the_wall = zone.loc[name]
        assert up_to_the_wall["plateau"] == pytest.approx(100.0, rel=0.03)
        assert up_to_the_wall["half_plateau_um"] == 0.0
        assert up_to_the_wall["within_20um"] == pytest.approx(1.0, rel=0.05)
        assert up_to_the_wall["missing_um"] == pytest.approx(0.0, abs=2.5)

    # an arterial twig is a drawn artery under 15 um, kept or of a stem: not a stem of
    # 16 um, not a vein, and a kept artery of 12 um is one
    classes = ca._free_zone_classes(
        dataclasses.replace(
            net,
            radius=np.where(net.role == STEM, 0.008, np.where(net.kept, 0.006, net.radius)),
        )
    )
    assert list(classes) == list(zone.index)
    twigs = classes["arterial twigs under 15 um"]
    assert np.array_equal(twigs, net.kept & (net.kind == ARTERY))
    assert np.array_equal(classes["stems"], net.role == STEM)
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


def test_asked_without_a_place_the_grown_beds_are_measured_where_they_were_before() -> None:
    """In the window of 1 mm at 2 mm nasal of the fovea, in the parafovea from 0.5 to 1.4
    mm, the intermediate bed from 1.5 mm on, and the bands about the avascular zone and
    about the collecting venules in which the directions were taken."""

    def default(function: Any, name: str) -> Any:
        return inspect.signature(function).parameters[name].default

    for function in (ca.whole_loops, ca.bed_whole_loops, ca.loops_by_level):
        assert (default(function, "centre"), default(function, "side")) == ((2.0, 0.0), 1.0)
    for function in (ca.whole_loops, ca.bed_whole_loops, ca.loops_by_level):
        assert default(function, "beyond") == 0.2
    for function in (
        ca.through_vessels,
        ca.collecting_venules,
        ca.draining_places,
        ca.deep_bed_inflow,
        ca.inclination,
    ):
        assert default(function, "ring") == (0.5, 1.4), function.__name__
    assert default(ca.capillary_flow, "ring") is None
    assert default(ca.capillary_flow, "about_the_fovea") == 0.75
    assert default(ca.through_vessels, "straight") == 150.0
    assert default(ca.collecting_venules, "least_lumen_um") == 10.0
    assert default(ca.draining_places, "within") == 0.06
    assert default(ca.direction_to_the_radius, "bands_um") == ((30.0, 300.0),)
    assert default(ca.direction_to_the_radius, "bed") == SUPERFICIAL
    assert default(ca.direction_to_the_way, "within") == 0.3
    assert default(ca.rows_of_capillaries, "beyond") == 0.5
    assert default(ca.rows_of_capillaries, "from_both") is False
    assert default(ca.direction_to_the_venules, "bands_um") == (
        (15.0, 50.0),
        (50.0, 100.0),
        (100.0, 150.0),
        (150.0, 250.0),
    )
    assert default(ca.direction_to_the_venules, "bed") == DEEP
    assert (default(ca.loops_by_level, "bed"), default(ca.within_its_thickness, "bed")) == (
        INTERMEDIATE,
        INTERMEDIATE,
    )
    assert default(ca.within_its_thickness, "beyond") == 1.5
    assert default(ca.bare_tips, "reach") == 0.0
    # the cuts of the drawn vessels are those of the beds: labelled from 15 um, kept from
    # 23.5 um far from the fovea, both in an eye of average caliber
    assert default(ca.labelled, "label_um") == bed_params.PARAMS["label_um"] == 15.0
    assert default(ca.labelled_length, "label_um") == 15.0
    assert default(ca.segments_kept, "keep_um") == bed_params.PARAMS["keep_um"][1] == 23.5
    assert default(ca.crossings_without_a_junction, "with_margin") is False
    assert default(ca.ties_against_the_flow, "with_margin") is False

    # a field of 4 mm at 0.5 mm nasal with a margin of 0.4 mm holds the window with what
    # is drawn about it: a mesh of squares of 80 um in the intermediate bed, 13 by 13 of
    # which have their middle in the window
    sketch = Sketch(centre=(0.5, 0.0), side=4.0, margin=0.4)
    lattice(sketch, 0.08, INTERMEDIATE, 0.8, about=(2.0, 0.0))
    net = sketch.network()
    whole = ca.whole_loops(net, net.bed == INTERMEDIATE)
    assert (whole["loops"], whole["slivers"], whole["share_enclosed"]) == (169, 0, 1.0)
    assert whole["mean_um2"] == pytest.approx(6400.0)
    levels = ca.loops_by_level(net)
    assert (levels["together"], levels["near_the_middle"]) == (1.0, 1.0)
    # the bed lies in its thickness, as far as the field holds it 1.5 mm and more from
    # the fovea
    kept_to = ca.within_its_thickness(net)
    assert same(kept_to, ca.within_its_thickness(net, INTERMEDIATE, 1.5))
    assert kept_to["length_mm"] > 10 and kept_to["centre_outside"] == 0
    assert kept_to["lumen_outside"] == 0
    for measure in (ca.through_vessels, ca.inclination):
        assert same(measure(net), measure(net, ring=(0.5, 1.4)))
    assert same(ca.draining_places(net), ca.draining_places(net, (0.5, 1.4), 0.06))


# ----------------------------------------------------------------------------
# what a network holds
# ----------------------------------------------------------------------------
def test_a_place_that_a_network_does_not_hold_is_refused_by_name(
    comb: tuple[ca.Network, list[tuple[Point, Point]]],
) -> None:
    net, edges = comb
    assert net.margin == 0.1
    # a box is x0, x1, y0, y1, as everywhere in the package
    assert net.held() == pytest.approx((-0.5, 0.5, -0.5, 0.5))
    assert net.held(with_margin=False) == pytest.approx((-0.4, 0.4, -0.4, 0.4))
    assert net.holds((-0.5, 0.5, -0.5, 0.5)) and not net.holds((-0.5, 0.5, -0.5, 0.501))
    assert net.holds((-0.4, 0.4, -0.4, 0.4), with_margin=False)
    assert not net.holds((-0.41, 0.4, -0.4, 0.4), with_margin=False)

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

    # the parafovea, in which the beds were measured as lumens and labels show them, is
    # no place of this field either: counts as far as the field, lengths as far as field
    # and margin
    parafovea = (
        "The ring from 0.5 to 1.4 mm about the fovea does not lie in what the network "
    )
    for measure in (
        ca.through_vessels,
        ca.draining_places,
        ca.deep_bed_inflow,
        lambda network: ca.capillary_flow(network, ring=(0.5, 1.4)),
    ):
        with pytest.raises(ValueError, match=parafovea + "holds: " + in_the_field):
            measure(net)
    with pytest.raises(ValueError, match=parafovea + "holds: " + field):
        ca.inclination(net)
    for measure in (ca.through_vessels, ca.draining_places, ca.deep_bed_inflow):
        measure(net, ring=(0.1, 0.4))
    with pytest.raises(ValueError, match="The ring from 0.1 to 0.41 mm about the fovea"):
        ca.draining_places(net, ring=(0.1, 0.41))
    assert ca.inclination(net, ring=(0.1, 0.5)).loc[SUPERFICIAL, "length_mm"] > 0
    with pytest.raises(ValueError, match="The ring from 0.1 to 0.51 mm about the fovea"):
        ca.inclination(net, ring=(0.1, 0.51))
    # a window whose loops are to be whole has to lie in what the network holds with
    # what is drawn about it
    about_it = (
        r"The window of 0.7 mm at \(0, 0\) with 0.2 mm about it does not lie in what the "
        "network holds: " + field
    )
    for measure in (
        lambda network: ca.whole_loops(network, network.made, (0.0, 0.0), 0.7),
        lambda network: ca.bed_whole_loops(network, SUPERFICIAL, (0.0, 0.0), 0.7),
        lambda network: ca.loops_by_level(network, SUPERFICIAL, (0.0, 0.0), 0.7),
    ):
        with pytest.raises(ValueError, match=about_it):
            measure(net)
    assert ca.whole_loops(net, net.made, (0.0, 0.0), 0.7, beyond=0.15)["loops"] > 100
    narrower = ca.bed_whole_loops(net, SUPERFICIAL, (0.0, 0.0), 0.7, beyond=0.15)
    assert narrower["between_centrelines"]["loops"] > 100
    assert ca.loops_by_level(net, SUPERFICIAL, (0.0, 0.0), 0.7, beyond=0.15)["together"] == 1
    for measure in (
        lambda network: ca.whole_loops(network, network.made, (0.0, 0.0), 0.7, beyond=0.16),
        lambda network: ca.bed_whole_loops(network, SUPERFICIAL, (0.0, 0.0), 0.7, 0.16),
        lambda network: ca.loops_by_level(network, SUPERFICIAL, (0.0, 0.0), 0.7, 0.16),
    ):
        with pytest.raises(
            ValueError,
            match=r"The window of 0.7 mm at \(0, 0\) with 0.16 mm about it does not",
        ):
            measure(net)
    for measure in (ca.bed_whole_loops, ca.loops_by_level):
        with pytest.raises(
            ValueError, match=r"The window of 1 mm at \(2, 0\) with 0.2 mm about it does not"
        ):
            measure(net, SUPERFICIAL)
    # a band about the avascular zone, here the hexagon about the fovea, as far as field
    # and margin
    with pytest.raises(
        ValueError,
        match="The band from 30 to 600 um outside the outline of the avascular zone does not "
        "lie in what the network holds: " + field,
    ):
        ca.direction_to_the_radius(net, bands_um=((30.0, 600.0),))
    # a honeycomb runs in three directions, and has no order to the radius
    no_order = ca.direction_to_the_radius(net).loc["30-300"]
    assert no_order["cos2"] == pytest.approx(0.5, abs=0.02) and no_order["length_mm"] > 9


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
    assert net.held() == pytest.approx((-0.6, 0.6, -0.6, 0.6))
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
    assert net.held() == pytest.approx((-1.0, 1.0, -1.0, 1.0))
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
    assert net.held() == pytest.approx((-0.35, 1.05, -0.7, 0.7))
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
    assert net.held() == pytest.approx((-0.5, 0.7, -0.8, 0.4))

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
    assert part.piece_count == 3 and part.holds((-0.6, 0.6, -0.6, 0.6))
    found = ca.collecting_venules(part, ring=ring)
    assert found["feet"] == 1 and math.isnan(found["per_mm2"])
    # a ring that ends where the field ends is counted
    within = ca.collecting_venules(part, ring=(0.2, 0.5))
    assert within["per_mm2"] == pytest.approx(1 / (math.pi * (0.5**2 - 0.2**2)))


def test_a_box_is_read_alike_by_the_tissue_the_fields_and_the_measurements() -> None:
    """A box is x0, x1, y0, y1 in every module. Four numbers about the origin are a
    box in either order, and no check can tell which was meant: so one that is not
    square about the origin is given here to the tissue, to the fields and to the
    measurements, which read it alike."""
    # a field of 1 mm at (0.9, -0.7) holds, with its margin of 0.1 mm, x from 0.3 to 1.5
    # and y from -1.3 to -0.1
    sketch = Sketch(centre=(0.9, -0.7), side=1.0, margin=0.1)
    sketch.vessel([(0.4, -0.8, BED_DEPTH[SUPERFICIAL]), (0.5, -0.8, BED_DEPTH[SUPERFICIAL])])
    net = sketch.network()
    held = net.held()
    assert held == pytest.approx((0.3, 1.5, -1.3, -0.1))
    assert net.held(with_margin=False) == pytest.approx((0.4, 1.4, -1.2, -0.2))

    # the tissue lays the points of a lattice into what the network holds, and the
    # fields find every one of them in it
    key, stream = tissue.seed_key(11), tissue.STREAMS["place"]
    points, _, _ = tissue.lattice(key, stream, 0.05, held, 0.3)
    assert len(points) > 500
    assert 0.3 <= points[:, 0].min() and points[:, 0].max() <= 1.5
    assert -1.3 <= points[:, 1].min() and points[:, 1].max() <= -0.1
    assert fields.in_box(held, points[:, 0], points[:, 1]).all()
    # of the points of a wider box, the fields and the network choose the same: those
    # that the tissue laid into what the network holds
    wide, _, _ = tissue.lattice(key, stream, 0.05, (0.0, 2.0, -2.0, 0.0), 0.3)
    inside = fields.in_box(held, wide[:, 0], wide[:, 1])
    assert 500 < inside.sum() < len(wide) / 2
    assert np.array_equal(inside, net.in_field(wide[:, 0], wide[:, 1], inset=-net.margin))
    assert np.array_equal(wide[inside], points)

    # a box in it that is 1.2 mm wide and 0.4 mm high. The same four numbers as x0, y0,
    # x1, y1 are no box, and all three readers say so
    box = (0.3, 1.5, -0.9, -0.5)
    assert net.holds(box) and not net.holds(box, with_margin=False)
    assert net.holds((0.4, 1.4, -0.9, -0.5), with_margin=False)
    assert fields.in_box(box, 1.4, -0.7) and not fields.in_box(box, 0.7, -1.2)
    in_the_other_order = (0.3, -0.9, 1.5, -0.5)
    for reads in (
        lambda: net.holds(in_the_other_order),
        lambda: fields.in_box(in_the_other_order, 1.4, -0.7),
        lambda: tissue.lattice(key, stream, 0.05, in_the_other_order, 0.3),
    ):
        with pytest.raises(ValueError, match="x0, x1, y0, y1"):
            reads()
    for no_box in ((0.3, 1.5, -0.9), (0.3, 1.5, -0.9, math.nan), "a box", None):
        with pytest.raises(ValueError, match="x0, x1, y0, y1"):
            net.holds(no_box)
    # on the picture of the box a row is 1 um of y and a column 1 um of x, and the
    # vessel lies where it was drawn: 100 um above the lower side, from 100 to 200 um
    picture = ca._picture(net, np.ones(net.piece_count, dtype=bool), box, 0.001)
    assert picture.shape == (400, 1200)
    rows, columns = np.nonzero(picture)
    assert (rows.min(), rows.max()) == (99, 100)
    assert (columns.min(), columns.max()) == (99, 200)
    # a place that the network does not hold is named with what it does hold
    with pytest.raises(ValueError, match="x from 0.3 to 1.5 and y from -1.3 to -0.1 mm"):
        ca.bed_lengths(net, centre=(0.9, 0.7), side=0.5)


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
    area = area_of_the_field = 2.4**2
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

    # the artery has one end, and its twig runs up to the node from which the arteriole
    # of the superficial bed leaves: a vessel that is not drawn, the roles from 2 on,
    # with the label of that bed. Without it the pathway is followed through its
    # arteriole between beds, the role 4, to the intermediate bed, and through no other
    one, none = {"superficial": 1, "intermediate": 0, "deep": 0, "nowhere": 0}, 0
    assert ca.first_beds(net) == {
        "pathways": 1,
        "counts": one,
        "superficial": 1.0,
        "intermediate": 0.0,
        "deep": 0.0,
    }
    lower = without(net, net.role == ARTERIOLE)
    assert ca.first_beds(lower)["counts"] == dict(one, superficial=none, intermediate=1)
    as_a_capillary = np.where(lower.role == ARTERIOLE_BETWEEN, BETWEEN, lower.role)
    assert ca.first_beds(dataclasses.replace(lower, role=as_a_capillary))["counts"] == dict(
        one, superficial=none, nowhere=1
    )
    # the deep bed is read by lumens and labels, whatever the roles: its one inlet is
    # the vessel between beds that comes from the intermediate bed, a capillary by its
    # kind, and it brings the two parts of blood
    ring = (0.5, 1.2)
    area = math.pi * (1.2**2 - 0.5**2)
    fed = ca.deep_bed_inflow(net, ring=ring)
    assert fed["inlets"]["inlets"].sum() == 1
    assert fed["inlets"].loc["the intermediate bed", "inlets"] == 1
    assert fed["per_mm2"] == pytest.approx(1 / area)
    assert fed["not_from_the_intermediate_bed"] == 0.0
    assert fed["inflow"] == pytest.approx(2 * Q)
    assert fed["through"] == {"arterioles": 0.0, "capillaries": 1.0, "venules": 0.0}
    # the vein between beds of 18 um that stands on the deep bed is its collecting
    # venule; by role, the node at which the collecting venule of the deep bed, role 6,
    # meets its venule between beds, role 5: here the same place
    assert ca.collecting_venules(net, ring=ring) == {
        "feet": 1.0,
        "per_mm2": pytest.approx(1 / area),
        "lumen_um": pytest.approx(18.0),
        "lumen_sd_um": 0.0,
        "by_role": 1.0,
    }
    for role in (COLLECTING, VENULE_BETWEEN):
        other = dataclasses.replace(net, role=np.where(net.role == role, VENULE, net.role))
        assert ca.collecting_venules(other, ring=ring)["by_role"] == 0
        assert ca.collecting_venules(other, ring=ring)["feet"] == 1
    # the capillaries by lumen are the vessels under 10 um that are not drawn: the four
    # of arteriolar and venular roles with them, and without the capillary of 12 um
    by_lumen = net.capillary_by_lumen
    assert sorted(set(net.role[by_lumen].tolist())) == [2, 3, 4, 6, 8, 9, 10, 11]
    assert not by_lumen[net.drawn].any()

    # the kept segments are the role 0 and the stems the role 1: across the circle of
    # 0.95 mm runs the stem alone, which is too thin to be labelled; across that of 1.1
    # mm the kept artery, twice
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
    # the stem is a vein: no arterial twig
    assert beside.loc["arterial twigs under 15 um", "vessel_mm"] == 0
    # the end of the kept artery and the tip of the stem each have a vessel on them, two
    # arterioles take blood from the artery, and one venule brings blood to the stem.
    # The roots of the beds are the nodes of kept segments on which they stand: two of
    # the artery, and none of a vein, the stem being solved with the beds
    tips = ca.bare_tips(net)
    assert (tips["arterial_tips"], tips["venous_tips"], tips["bare"]) == (1, 1, 0)
    assert ca.ties_against_the_flow(net) == {
        "on_veins": 1.0,
        "veins_giving": 0.0,
        "veins_giving_share": 0.0,
        "on_arteries": 2.0,
        "arteries_taking": 0.0,
        "arteries_taking_share": 0.0,
        "vein_roots": 0.0,
        "vein_roots_giving": 0.0,
        "vein_roots_giving_share": 0.0,
        "artery_roots": 2.0,
        "artery_roots_taking": 0.0,
        "artery_roots_taking_share": 0.0,
    }
    # the nodes at which blood has to be kept are those of the vessels that are no kept
    # segments, off the kept segments: the 720 of the ring, seven of the beds, the two
    # ends of the stem and the two of the radial capillary. Blood is lost where a vessel
    # of this drawing ends: the venule of the bed, the radial capillary at both ends, and
    # the stem, which hangs on no kept vein
    balance = ca.flow_balance(net)
    assert (balance["nodes"], balance["out_of_balance"]) == (731.0, 4.0)
    as_kept = dataclasses.replace(net, role=np.where(net.role == STEM, KEPT, net.role))
    assert ca.flow_balance(as_kept)["nodes"] == 729
    # the labelled vessels are drawn vessels of 15 um and more: the kept artery
    assert np.array_equal(ca.labelled(net), net.kept)
    assert ca.labelled_length(net) == pytest.approx(length[KEPT] / area_of_the_field)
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
