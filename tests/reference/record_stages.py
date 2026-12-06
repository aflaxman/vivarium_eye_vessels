"""Make the stage records: what the prototype made at every stage of a build.

The reference test holds the finished network of the package against the prototype's.
When it fails, the first thing that differs has to be found, and a finished network
does not say where it was made. A stage record does: it holds, for one eye and the
reference field, what the prototype had made after each stage of the build, as tables
that do not depend on the order in which a build makes things. ``STAGES`` lists them in
the order of the build, each with what it holds and its columns;
``compare.stage_difference`` holds what a build of the package made at a stage against
its table. A stage of a bed is of bed 1 (superficial), 2 (intermediate) or 3 (deep).

The records are made from a copy of three modules of the prototype (``field``,
``bedgrow`` and ``assemble``) to which calls of ``record(border, locals())`` are added
at the borders of the stages (``RECORDS``) and in which nothing else is changed. The
copy is checked with every run: the network that it builds is the network that the
prototype saved, every column of both tables and every array of the layer file bit for
bit, and the description but for the seconds and the memory that a run took. That
saved network is the record of the last stage, the tables that are saved, and is not
kept a second time: ``compare.compare`` holds a network against it.

A record holds the whole built box: field, margin and the halo beyond them, with what
the border of the box does to the halo. In it a length is in mm, a role is the number
that the exchange format gives it (``convert.ROLE_OF``), a kind is 1 for an artery, 2
for a vein and 3 for a capillary, a bed is its label, and the pathway of a piece is
given as the place of its terminal, since the two generators number pathways otherwise.
Names of tips, pieces and strands are the hashes that the pattern gives them.

Run from the directory ``tests``, where ``networkx`` is installed (the prototype needs
it; the package does not)::

    python -m reference.record_stages

It writes ``stages/eye<seed>_3mm_fovea.npz`` for the three eyes of the reference into
the data directory and their checksums into ``checksums.json``. The same eye gives the
same bytes.
"""

from __future__ import annotations

import argparse
import json
import tempfile
import zipfile
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from reference import compare, convert, sources

BED_NAMES = {1: "superficial", 2: "intermediate", 3: "deep"}
CONNECTING, NERVE_FIBRE = 4, 0

# Where a record is made: the module, whether before or after the line that begins so
# (one line of the module does, and it is a whole statement), and the stage.
RECORDS: tuple[tuple[str, str, str, str], ...] = (
    ("field", "after", "    net.z = [t_depth.copy()]", "drawn"),
    ("field", "after", '    draining = [u for u in units if u["vtype"] == VEIN]', "pathways"),
    ("field", "after", "    in_sleeve = svp_stop(tx, ty)", "sleeves"),
    ("field", "before", "    under_made = 0", "between"),
    ("field", "after", "    rpc_count = _radial_capillaries(", "nerve_fibre"),
    ("field", "after", "    net.finish()", "doubles"),
    ("field", "after", '    wiring["seconds"] = ', "removed"),
    ("field", "after", '    grow_stats["wiring"] = wiring', "ties"),
    ("bedgrow", "after", "    what = np.array(special.what, np.int8)", "bed_places"),
    ("bedgrow", "before", "    g = SP.grow(", "bed_before"),
    ("bedgrow", "after", "    g = SP.grow(", "bed_grown"),
    ("bedgrow", "before", "    held = np.zeros(n, bool)", "bed_joined"),
    (
        "bedgrow",
        "after",
        "    ea, eb, es, earm, is_link, link_of = ea[stay],",
        "bed_regressed",
    ),
    (
        "bedgrow",
        "after",
        "    held = np.r_[held, np.zeros(n - len(held), bool)]",
        "bed_split",
    ),
    ("bedgrow", "before", "    return special_ids", "bed_handed"),
    ("assemble", "after", "    geometry = courses(out)", "courses"),
)

_PLACE = {"x": "f8", "y": "f8"}
_PIECE = {"xa": "f8", "ya": "f8", "xb": "f8", "yb": "f8"}
_PIECE_IN_DEPTH = {"xa": "f8", "ya": "f8", "da": "f8", "xb": "f8", "yb": "f8", "db": "f8"}
_PATHWAY = {"pathway_x": "f8", "pathway_y": "f8"}
_LABELS = {"radius": "f8", "kind": "i8", "bed": "i8", "role": "i8"}
_EXACT = 1e-12


def _stage(
    name: str,
    what: str,
    place: dict[str, str],
    columns: dict[str, str] | None = None,
    undirected: bool = False,
) -> dict[str, Any]:
    """One stage of a record: its name, what it holds, the columns that are the place
    of a row and its other columns, each with its type. Lumens, factors, ranks and
    flows are held to 1e-12, every other number to 1e-9. ``undirected``: the table is
    of pieces whose direction says nothing."""
    types = {**place, **(columns or {})}
    entry: dict[str, Any] = {
        "name": name,
        "what": what,
        "columns": list(types),
        "types": types,
        "place": list(place),
        "tolerance": {
            column: _EXACT
            for column in types
            if column in ("radius", "factor", "rank", "flow")
        },
    }
    if undirected:
        half = len(place) // 2
        entry["ends"] = [list(place)[:half], list(place)[half:]]
    return entry


def _stages_of_a_bed(label: int) -> list[dict[str, Any]]:
    """The stages of the growth of one bed, in their order."""
    bed, of = f"bed{label}", f"of the {BED_NAMES[label]} bed"
    fixed = {"fixed": "?", "arm": "?"}
    return [
        _stage(
            f"{bed}.places",
            f"the places {of} before it is grown: what each is (0 passing, 1 draining, 2 "
            "feeding), whether tips may approach it only as a place, and whether it is a "
            "node of a drawn vessel",
            _PLACE,
            {"what": "i8", "port": "?", "drawn": "?"},
        ),
        _stage(
            f"{bed}.fixed_vessels",
            f"the vessels that are laid between places {of}, each from its first place to "
            "its second",
            _PIECE,
            {"radius": "f8", "kind": "i8", "role": "i8", **_PATHWAY},
        ),
        _stage(
            f"{bed}.seed_candidates",
            f"the candidates for seeds {of} that the clash leaves, with their lattice "
            "cells and ranks",
            _PLACE,
            {"i": "i8", "j": "i8", "rank": "f8"},
        ),
        _stage(
            f"{bed}.seeds",
            f"the seeds {of}, with their lattice cells",
            _PLACE,
            {"i": "i8", "j": "i8"},
        ),
        _stage(
            f"{bed}.tips",
            f"the tips {of} before the first round, of seeds and of places: where each "
            "leaves and its heading, its name, whether it was born across the axis, its "
            "free steps and its steps as an arm",
            {**_PLACE, "hx": "f8", "hy": "f8"},
            {"name": "u8", "across": "?", "free": "i8", "arm": "i8"},
        ),
        _stage(
            f"{bed}.arms",
            f"what the first steps of the arms {of} are: the tips that are arms of a "
            "pathway, by place and heading, with radius, kind, role and pathway",
            {**_PLACE, "hx": "f8", "hy": "f8"},
            {"radius": "f8", "kind": "i8", "role": "i8", **_PATHWAY},
        ),
        _stage(
            f"{bed}.second_wave",
            f"the places of the second wave {of}: how far from every vessel each has to "
            "be, its rank, its name and its heading",
            _PLACE,
            {"far": "f8", "rank": "f8", "name": "u8", "hx": "f8", "hy": "f8"},
        ),
        _stage(
            f"{bed}.far_places",
            f"the places of the second wave {of} that were far and sent out tips",
            _PLACE,
        ),
        _stage(
            f"{bed}.rounds",
            f"the nodes that the tips {of} made: the round, the step of the tip and the "
            "name of the tip",
            _PLACE,
            {"round": "i8", "step": "i8", "name": "u8"},
        ),
        _stage(
            f"{bed}.tips_grown",
            f"every tip {of} after the last round, by the place where it was born: its "
            "name, the name of the tip that it left as a branch, its rank and how it "
            "ended (1 fused, 2 ended, 3 unfused, 4 left the plane, 5 joined the bed above)",
            _PLACE,
            {"name": "u8", "branch": "?", "parent": "u8", "rank": "f8", "end": "i8"},
        ),
        _stage(
            f"{bed}.grown",
            f"the pieces {of} after growth, each as it was made: whether it is a laid "
            "vessel, whether it is a step of an arm, and the name of its tip",
            _PIECE,
            {**fixed, "name": "u8"},
        ),
        _stage(
            f"{bed}.joined",
            f"the pieces {of} after equal nodes are one and crossings have junctions",
            _PIECE,
            fixed,
        ),
        _stage(f"{bed}.regressed", f"the pieces {of} after regression", _PIECE, fixed),
        _stage(
            f"{bed}.split",
            f"the pieces {of} after the junctions of four are junctions of three",
            _PIECE,
            fixed,
        ),
        _stage(
            f"{bed}.pieces",
            f"the pieces {of} as it is handed on, each from its first node to its second: "
            "radius, the factor for what it gathers, kind, role, its name, the name of "
            "its strand and its pathway",
            _PIECE,
            {
                "radius": "f8",
                "factor": "f8",
                "kind": "i8",
                "role": "i8",
                "name": "u8",
                "strand": "u8",
                **_PATHWAY,
            },
        ),
        _stage(
            f"{bed}.nodes",
            f"the nodes {of} on which a piece stands: whether it is a place, its depth and "
            "its share of the waviness (NaN for a node of a drawn vessel, which the bed "
            "did not make), whether it is on the inner edge, its lean and its way to a "
            "draining place (infinite where there is none)",
            _PLACE,
            {
                "of_place": "?",
                "depth": "f8",
                "warp": "f8",
                "on_edge": "?",
                "lean": "f8",
                "way_out": "f8",
            },
        ),
        _stage(
            f"{bed}.dives",
            f"the ends of the tips {of} that left the plane, with their headings",
            _PLACE,
            {"hx": "f8", "hy": "f8"},
        ),
        _stage(
            f"{bed}.rises", f"the ends of the tips {of} that joined the bed above", _PLACE
        ),
        _stage(
            f"{bed}.places_reached",
            f"the places {of}, and whether a piece came to each",
            _PLACE,
            {"reached": "?"},
        ),
    ]


STAGES: tuple[dict[str, Any], ...] = (
    _stage(
        "drawn.nodes",
        "the nodes of the drawn vessels of the box: depth, radius, vessel type and the "
        "row of the node table that the node is (-1 for a point between two rows)",
        _PLACE,
        {"depth": "f8", "radius": "f8", "vtype": "i8", "row": "i8"},
    ),
    _stage(
        "drawn.pieces",
        "the pieces of the drawn vessels: radius, vessel type and the row of the node "
        "table whose segment the piece is a part of",
        _PIECE,
        {"radius": "f8", "vtype": "i8", "segment": "i8"},
        undirected=True,
    ),
    _stage(
        "drawn.crossings",
        "where a drawn artery crosses a drawn vein: which is on top, and the rows of the "
        "two segments",
        _PLACE,
        {"artery_on_top": "?", "artery": "i8", "vein": "i8"},
    ),
    _stage(
        "pathways",
        "the pathways of the box, each at its terminal: its row of the node table, its "
        "vessel type, its kind before a bed changes it, its flow in mm3/s, where its "
        "collecting venule begins, and whether it lies on the nerve head",
        _PLACE,
        {
            "row": "i8",
            "vessel": "i8",
            "kind": "U3",
            "flow": "f8",
            "begin_x": "f8",
            "begin_y": "f8",
            "on_disc": "?",
        },
    ),
    _stage(
        "drawn.sleeves",
        "the sleeve of every node of a drawn vessel: its number in mm (0 on a vein), "
        "whether it counts as a sleeve, whether the node lies inside a sleeve, and "
        "whether it lies on a twig",
        _PLACE,
        {"sleeve": "f8", "has_sleeve": "?", "in_sleeve": "?", "on_twig": "?"},
    ),
    *(stage for label in BED_NAMES for stage in _stages_of_a_bed(label)),
    _stage(
        "between",
        "the vessels between beds, each from its first node to its second: the "
        "capillaries of tips that left their plane, the vessels of the pathways and "
        "the capillaries at hashed nodes",
        _PIECE_IN_DEPTH,
        {"radius": "f8", "kind": "i8", "role": "i8", **_PATHWAY},
    ),
    _stage(
        "nerve_fibre.nodes",
        "the nodes that the bed of the nerve fibre layer made, with their depth",
        _PLACE,
        {"depth": "f8"},
    ),
    _stage(
        "nerve_fibre.pieces",
        "the pieces of the bed of the nerve fibre layer, with its joins and ties, each "
        "from its first node to its second",
        _PIECE_IN_DEPTH,
        {"radius": "f8", "kind": "i8", "role": "i8", **_PATHWAY},
    ),
    _stage(
        "doubles",
        "the vessels that go because another joins the same two nodes or because both "
        "ends are one node",
        _PIECE_IN_DEPTH,
        _LABELS,
    ),
    _stage(
        "removed",
        "the pieces that the removal of dead branches takes out",
        _PIECE_IN_DEPTH,
        _LABELS,
    ),
    _stage(
        "ties",
        "the ties of bare terminals, each from its first node to its second",
        _PIECE_IN_DEPTH,
        _LABELS,
    ),
    _stage(
        "courses.nodes",
        "every point at which a piece ends after courses and waviness, in the whole "
        "built box",
        {"x": "f8", "y": "f8", "depth": "f8"},
    ),
)


class Recorder:
    """Keeps what the prototype has made at every stage of one build. The copy of the
    prototype calls it with the name of a border and the local variables there; it
    takes what the stages of that border hold and puts each into the form of a record
    (``tables``)."""

    def __init__(self) -> None:
        self.tables: dict[str, dict[str, np.ndarray]] = {}
        self._stages = {entry["name"]: entry for entry in STAGES}
        self._plan: dict[str, Any] = {}
        self._graph: dict[str, np.ndarray] = {}
        self._nodes_before_the_nerve_fibre_bed = 0

    def __call__(self, border: str, scope: dict[str, Any]) -> None:
        """Take the stages of a border from the local variables there."""
        getattr(self, f"_{border}")(scope)

    def _keep(self, name: str, /, **columns: Any) -> None:
        """Take the table of a stage: its columns as the stage types them, in the form
        of a record."""
        entry = self._stages[name]
        if name in self.tables or sorted(columns) != sorted(entry["columns"]):
            raise ValueError(f"Stage {name!r} is recorded once, with {entry['columns']}.")
        typed = {
            column: np.asarray(columns[column]).astype(entry["types"][column])
            for column in entry["columns"]
        }
        self.tables[name] = compare.as_recorded(typed, entry)

    def _terminal(self, unit: np.ndarray) -> dict[str, np.ndarray]:
        """The place of the terminal of every pathway that the prototype numbers so: its
        number counts the terminals of the eye. NaN for no pathway."""
        unit = np.asarray(unit, dtype=np.int64)
        row = self._plan["terminals"][np.maximum(unit, 0)]
        return {
            "pathway_x": np.where(unit >= 0, self._plan["x"][row], np.nan),
            "pathway_y": np.where(unit >= 0, self._plan["y"][row], np.nan),
        }

    # ------------------------------------------------------------------ field.build
    def _drawn(self, scope: dict[str, Any]) -> None:
        """The drawn vessels of the box, when their depth is set."""
        self._plan = scope["plan"]
        x, y, originals = scope["tx"], scope["ty"], scope["originals"]
        row = np.full(len(x), -1)
        row[: len(originals)] = originals
        self._keep(
            "drawn.nodes",
            x=x,
            y=y,
            depth=scope["t_depth"],
            radius=scope["t_radius"],
            vtype=scope["t_type"],
            row=row,
        )
        a, b, of_segment = scope["a"], scope["b"], scope["seg"][scope["rep2"]]
        self._keep(
            "drawn.pieces",
            xa=x[a],
            ya=y[a],
            xb=x[b],
            yb=y[b],
            radius=scope["radius"][of_segment],
            vtype=scope["vtype"][of_segment],
            segment=scope["tree_child"],
        )
        crossings = scope["crossings"]
        self._keep("drawn.crossings", **{name: crossings[name] for name in crossings})

    def _pathways(self, scope: dict[str, Any]) -> None:
        """The pathways whose terminal lies in the box."""
        units = scope["units"]
        self._keep(
            "pathways",
            x=[u["x"] for u in units],
            y=[u["y"] for u in units],
            row=[u["tip"] for u in units],
            vessel=[u["vtype"] for u in units],
            kind=[u["pattern"] for u in units],
            flow=[u["flow"] for u in units],
            begin_x=[u["vortex"][0] for u in units],
            begin_y=[u["vortex"][1] for u in units],
            on_disc=[u["on_disc"] for u in units],
        )

    def _sleeves(self, scope: dict[str, Any]) -> None:
        """The sleeves about the drawn arteries."""
        has_sleeve = np.zeros(scope["tree_nodes"], dtype=bool)
        has_sleeve[scope["sleeve"]] = True
        self._keep(
            "drawn.sleeves",
            x=scope["tx"],
            y=scope["ty"],
            sleeve=scope["zone_all"],
            has_sleeve=has_sleeve,
            in_sleeve=scope["in_sleeve"],
            on_twig=scope["twig_node"],
        )

    def _whole_graph(self, net: Any) -> dict[str, np.ndarray]:
        """The nodes and the vessels of the field's graph as they stand, as arrays."""
        graph = {name: _whole(held) for name, held in net.links.items()}
        graph.update(x=_whole(net.x), y=_whole(net.y), depth=_whole(net.z))
        return graph

    def _vessels(self, graph: dict[str, np.ndarray], which: np.ndarray) -> dict[str, Any]:
        """Vessels of the graph as rows of a stage: the two ends in depth, radius, kind,
        bed, role and pathway."""
        a, b = graph["a"][which], graph["b"][which]
        return {
            "xa": graph["x"][a],
            "ya": graph["y"][a],
            "da": graph["depth"][a],
            "xb": graph["x"][b],
            "yb": graph["y"][b],
            "db": graph["depth"][b],
            "radius": graph["radius"][which],
            "kind": graph["kind"][which],
            "bed": graph["bed"][which],
            "role": convert.ROLE_OF[graph["role"][which]],
            **self._terminal(graph["unit"][which]),
        }

    def _between(self, scope: dict[str, Any]) -> None:
        """The vessels between beds, when the last of them is made."""
        graph = self._whole_graph(scope["net"])
        rows = self._vessels(graph, graph["bed"] == CONNECTING)
        del rows["bed"]
        self._keep("between", **rows)
        self._nodes_before_the_nerve_fibre_bed = scope["net"].count

    def _nerve_fibre(self, scope: dict[str, Any]) -> None:
        """The bed of the nerve fibre layer."""
        graph = self._whole_graph(scope["net"])
        made = slice(self._nodes_before_the_nerve_fibre_bed, scope["net"].count)
        self._keep(
            "nerve_fibre.nodes",
            x=graph["x"][made],
            y=graph["y"][made],
            depth=graph["depth"][made],
        )
        rows = self._vessels(graph, graph["bed"] == NERVE_FIBRE)
        del rows["bed"]
        self._keep("nerve_fibre.pieces", **rows)
        self._graph = graph

    def _taken_out(self, scope: dict[str, Any], name: str) -> None:
        """The vessels that the graph has lost since it was last seen whole."""
        graph = self._whole_graph(scope["net"])
        rows = self._vessels(self._graph, _gone(self._graph, graph))
        del rows["pathway_x"], rows["pathway_y"]
        self._keep(name, **rows)
        self._graph = graph

    def _doubles(self, scope: dict[str, Any]) -> None:
        """What goes when no two vessels may join the same two nodes."""
        self._taken_out(scope, "doubles")

    def _removed(self, scope: dict[str, Any]) -> None:
        """What the removal of dead branches takes out."""
        self._taken_out(scope, "removed")

    def _ties(self, scope: dict[str, Any]) -> None:
        """The ties of bare terminals: the vessels that the graph has gained."""
        graph = self._whole_graph(scope["net"])
        before = len(self._graph["a"])
        if _gone(self._graph, graph).any():
            raise ValueError("The ties of bare terminals took a vessel out of the graph.")
        rows = self._vessels(graph, np.arange(before, len(graph["a"])))
        del rows["pathway_x"], rows["pathway_y"]
        self._keep("ties", **rows)

    # ------------------------------------------------------------------ bedgrow.grow_bed
    def _bed_places(self, scope: dict[str, Any]) -> None:
        """What stands before a bed is grown: its places and the vessels laid between
        them."""
        bed, special, places = f"bed{scope['label']}", scope["special"], scope["sxy"]
        self._keep(
            f"{bed}.places",
            x=places[:, 0],
            y=places[:, 1],
            what=scope["what"],
            port=np.array(special.port, dtype=bool),
            drawn=np.array(special.ident, dtype=np.int64) >= 0,
        )
        # a laid vessel: (first place, second place, radius, kind, bed, role, unit, ...)
        laid = special.links
        first = np.array([vessel[0] for vessel in laid], dtype=np.int64)
        second = np.array([vessel[1] for vessel in laid], dtype=np.int64)
        role = np.array([vessel[5] for vessel in laid], dtype=np.int64)
        self._keep(
            f"{bed}.fixed_vessels",
            xa=places[first, 0],
            ya=places[first, 1],
            xb=places[second, 0],
            yb=places[second, 1],
            radius=[vessel[2] for vessel in laid],
            kind=[vessel[3] for vessel in laid],
            role=convert.ROLE_OF[role],
            **self._terminal([vessel[6] for vessel in laid]),
        )

    def _bed_before(self, scope: dict[str, Any]) -> None:
        """What growth is given: seeds, tips and the places of the second wave."""
        bed, candidates = f"bed{scope['label']}", scope["seeds"]
        self._keep(
            f"{bed}.seed_candidates",
            **{name: candidates[name] for name in ("x", "y", "i", "j", "rank")},
        )
        self._keep(f"{bed}.seeds", x=scope["lx"], y=scope["ly"], i=scope["li"], j=scope["lj"])
        fixed, tips = scope["fixed"], scope["sd"]
        x, y = fixed["x"][tips["node"]], fixed["y"][tips["node"]]
        self._keep(
            f"{bed}.tips",
            x=x,
            y=y,
            hx=tips["hx"],
            hy=tips["hy"],
            name=tips["key"],
            across=tips["cross"],
            free=tips["free"],
            arm=tips["arm"],
        )
        # what an arm is: (radius, kind, role, unit), by the number that its tip carries
        number = scope["s_attr"]
        arms = np.flatnonzero(number >= 0)
        what = np.array(scope["special"].arm_attrs, dtype=float).reshape(-1, 4)[number[arms]]
        self._keep(
            f"{bed}.arms",
            x=x[arms],
            y=y[arms],
            hx=tips["hx"][arms],
            hy=tips["hy"][arms],
            radius=what[:, 0],
            kind=what[:, 1],
            role=convert.ROLE_OF[what[:, 2].astype(np.int64)],
            **self._terminal(what[:, 3]),
        )
        second = scope["second"] or {
            name: [] for name in ("x", "y", "far", "rank", "key", "hx", "hy")
        }
        self._keep(
            f"{bed}.second_wave",
            name=second["key"],
            **{name: second[name] for name in ("x", "y", "far", "rank", "hx", "hy")},
        )

    def _bed_grown(self, scope: dict[str, Any]) -> None:
        """What growth returns: nodes with their rounds, tips and pieces."""
        bed, grown = f"bed{scope['label']}", scope["g"]
        x, y, tip_of, names = grown["x"], grown["y"], grown["own"], grown["key"]
        placed = np.arange(len(x)) >= grown["n_fixed"]
        far = np.flatnonzero(placed & (tip_of < 0))
        self._keep(f"{bed}.far_places", x=x[far], y=y[far])
        made = np.flatnonzero(tip_of >= 0)
        self._keep(
            f"{bed}.rounds",
            x=x[made],
            y=y[made],
            round=grown["made"][made],
            step=grown["order"][made],
            name=names[tip_of[made]],
        )
        parent = grown["parent"]
        self._keep(
            f"{bed}.tips_grown",
            x=x[grown["born"]],
            y=y[grown["born"]],
            name=names,
            branch=parent >= 0,
            parent=np.where(parent >= 0, names[np.maximum(parent, 0)], 0),
            rank=grown["rank"],
            end=grown["ended"],
        )
        tip = grown["es"]
        self._keep(
            f"{bed}.grown",
            **_ends(x, y, grown["ea"], grown["eb"]),
            fixed=tip < 0,
            arm=grown["earm"],
            name=np.where(tip >= 0, names[np.maximum(tip, 0)], 0),
        )

    def _pieces_of_a_step(self, scope: dict[str, Any], step: str) -> None:
        """The pieces of a bed as one step of what it loses leaves them."""
        self._keep(
            f"bed{scope['label']}.{step}",
            **_ends(scope["x"], scope["y"], scope["ea"], scope["eb"]),
            fixed=scope["is_link"],
            arm=scope["earm"],
        )

    def _bed_joined(self, scope: dict[str, Any]) -> None:
        """After equal nodes and crossings."""
        self._pieces_of_a_step(scope, "joined")

    def _bed_regressed(self, scope: dict[str, Any]) -> None:
        """After regression."""
        self._pieces_of_a_step(scope, "regressed")

    def _bed_split(self, scope: dict[str, Any]) -> None:
        """After the junctions of four."""
        self._pieces_of_a_step(scope, "split")

    def _bed_handed(self, scope: dict[str, Any]) -> None:
        """What a bed hands on: pieces with lumens and labels, nodes with depth, ends."""
        bed, x, y = f"bed{scope['label']}", scope["x"], scope["y"]
        self._keep(
            f"{bed}.pieces",
            **_ends(x, y, scope["fa"], scope["fb"]),
            radius=scope["radius"],
            factor=np.maximum(scope["wide_v"], scope["wide_a"]),
            kind=scope["kind"],
            role=convert.ROLE_OF[scope["role"]],
            name=scope["piece_hash"],
            strand=scope["chain_hash"][scope["chain"]],
            **self._terminal(scope["unit"]),
        )
        # depth and waviness of the nodes that the bed made are the last that the graph
        # was given
        depth, warp = np.full(len(x), np.nan), np.full(len(x), np.nan)
        depth[scope["new"]], warp[scope["new"]] = scope["net"].z[-1], scope["net"].warp[-1]
        used = np.flatnonzero(scope["used"])
        self._keep(
            f"{bed}.nodes",
            x=x[used],
            y=y[used],
            of_place=used < scope["n_sp"],
            depth=depth[used],
            warp=warp[used],
            on_edge=scope["ring_node"][used],
            lean=scope["lean"][used],
            way_out=scope["cost_v"][used],
        )
        dives, rises = scope["dives"], scope["rn"]
        self._keep(f"{bed}.dives", **{name: dives[name] for name in ("x", "y", "hx", "hy")})
        self._keep(f"{bed}.rises", x=x[rises], y=y[rises])
        places = scope["sxy"]
        self._keep(
            f"{bed}.places_reached",
            x=places[:, 0],
            y=places[:, 1],
            reached=scope["special_ids"] >= 0,
        )

    # ------------------------------------------------------------------ assemble.make
    def _courses(self, scope: dict[str, Any]) -> None:
        """The points at which pieces end, after courses and waviness."""
        course = scope["geometry"]
        ends = np.unique(np.concatenate([course["a"], course["b"]]))
        self._keep(
            "courses.nodes", x=course["x"][ends], y=course["y"][ends], depth=course["z"][ends]
        )


def _whole(held: np.ndarray | list[np.ndarray]) -> np.ndarray:
    """What the graph of a field holds of one kind, as one array: it keeps a list of
    arrays while it is built and one array when it is finished."""
    return held if isinstance(held, np.ndarray) else np.concatenate(held)


def _ends(
    x: np.ndarray, y: np.ndarray, a: np.ndarray, b: np.ndarray
) -> dict[str, np.ndarray]:
    """The two ends of pieces in the plane, as the place columns of a stage."""
    return {"xa": x[a], "ya": y[a], "xb": x[b], "yb": y[b]}


def _gone(before: dict[str, np.ndarray], after: dict[str, np.ndarray]) -> np.ndarray:
    """Which vessels of a graph are no longer in it. What is left stands in its order:
    the vessels of ``after`` are those of ``before`` with some taken out, and others
    may follow them."""
    names = ("a", "b", "radius", "kind", "bed", "role", "unit")
    was = list(zip(*(before[name].tolist() for name in names)))
    now = list(zip(*(after[name].tolist() for name in names)))
    gone = np.zeros(len(was), dtype=bool)
    at = 0
    for number, vessel in enumerate(was):
        if at < len(now) and now[at] == vessel:
            at += 1
        else:
            gone[number] = True
    return gone


# ----------------------------------------------------------------------------
# the copy with records, and its run
# ----------------------------------------------------------------------------
def with_records() -> dict[str, str]:
    """The text of the modules of the prototype in which records are made, each with
    the calls of ``RECORDS`` added and nothing else changed. A line that is to be found
    once and is not raises ``ValueError``."""
    changed: dict[str, str] = {}
    for module in sorted({module for module, _, _, _ in RECORDS}):
        lines = sources.read(sources.MODULE_FILES[module]).decode("utf-8").split("\n")
        for _, where, begins, border in (r for r in RECORDS if r[0] == module):
            found = [number for number, line in enumerate(lines) if line.startswith(begins)]
            if len(found) != 1:
                raise ValueError(
                    f"{len(found)} lines of the prototype's {module} begin with {begins!r}; "
                    "a record is made at a line that is found once."
                )
            indent = begins[: len(begins) - len(begins.lstrip())]
            call = f'{indent}record("{border}", locals())'
            lines.insert(found[0] + (where == "after"), call)
        changed[module] = "\n".join(lines)
    return changed


def recorded(
    seed: int, prefix: Path | None = None
) -> tuple[dict[str, dict[str, np.ndarray]], dict[str, Any]]:
    """Run the copy with records on the reference field of an eye: the tables of every
    stage in the order of ``STAGES``, and what the prototype's ``assemble.make``
    returns. With a ``prefix`` the prototype also writes its four files."""
    recorder = Recorder()
    changed = with_records()
    with sources.prototype(changed) as modules:
        for module in changed:
            modules[module].record = recorder
        made = sources.run(modules, seed, prefix)
    absent = [entry["name"] for entry in STAGES if entry["name"] not in recorder.tables]
    if absent:
        raise ValueError(f"The run made no record of the stages {absent}.")
    return {entry["name"]: recorder.tables[entry["name"]] for entry in STAGES}, made


def not_as_saved(prefix: Path, seed: int) -> list[str]:
    """What keeps the four files that a run wrote under ``prefix`` from being the
    network that the prototype saved for the eye, in words; empty if they are that
    network: every column of both tables and every array of the layer file bit for
    bit, and the description but for seconds and memory."""
    saved = sources.network_prefix(seed)
    differences = []
    for table in ("nodes", "segments"):
        ours = pd.read_parquet(f"{prefix}_{table}.parquet")
        theirs = pd.read_parquet(f"{saved}_{table}.parquet")
        if list(ours.columns) != list(theirs.columns) or len(ours) != len(theirs):
            differences.append(f"the {table} have other columns or another number of rows")
            continue
        differences += [
            f"column {name!r} of the {table}"
            for name in ours.columns
            if ours[name].dtype != theirs[name].dtype
            or ours[name].to_numpy().tobytes() != theirs[name].to_numpy().tobytes()
        ]
    with np.load(f"{prefix}_layers.npz") as ours, np.load(f"{saved}_layers.npz") as theirs:
        if sorted(ours.files) != sorted(theirs.files):
            differences.append("the layer file has other arrays")
        else:
            differences += [
                f"{name!r} of the layer file"
                for name in ours.files
                if ours[name].dtype != theirs[name].dtype
                or ours[name].tobytes() != theirs[name].tobytes()
            ]
    ours_said = json.loads(Path(f"{prefix}.json").read_text(encoding="utf-8"))
    theirs_said = json.loads(Path(f"{saved}.json").read_text(encoding="utf-8"))
    if _without_cost(ours_said) != _without_cost(theirs_said):
        differences.append("the description")
    return differences


def _without_cost(described: Any) -> Any:
    """A description without the seconds and the memory that its run took."""
    if isinstance(described, dict):
        return {
            key: _without_cost(value)
            for key, value in described.items()
            if key not in ("seconds", "peak_memory_mb")
        }
    if isinstance(described, list):
        return [_without_cost(value) for value in described]
    return described


def write(
    path: Path,
    tables: dict[str, dict[str, np.ndarray]],
    stages: Sequence[dict[str, Any]] = STAGES,
) -> None:
    """Write the tables of the stages as a record: an ``.npz`` file with the columns
    under ``STAGE/COLUMN`` and the list of the stages under ``index``. The file holds
    no time of writing, so the same tables give the same bytes."""
    path.parent.mkdir(parents=True, exist_ok=True)
    arrays = {"index": np.array(json.dumps(list(stages)))}
    for entry in stages:
        for column in entry["columns"]:
            arrays[f"{entry['name']}/{column}"] = tables[entry["name"]][column]
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, array in arrays.items():
            member = zipfile.ZipInfo(f"{name}.npy")
            member.compress_type = zipfile.ZIP_DEFLATED
            with archive.open(member, "w", force_zip64=True) as file:
                np.lib.format.write_array(file, array, allow_pickle=False)


def record_name(seed: int) -> str:
    """The name of the stage record of an eye below the directory of the reference."""
    return f"stages/eye{seed}_{sources.FIELD}.npz"


def main(arguments: Sequence[str] | None = None) -> None:
    """Make the stage records of the eyes of the reference."""
    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument(
        "seeds", nargs="*", type=int, default=list(sources.REFERENCE_EYES), help="the eyes"
    )
    for seed in parser.parse_args(arguments).seeds:
        with tempfile.TemporaryDirectory() as scratch:
            tables, _ = recorded(seed, Path(scratch) / "network")
            differences = not_as_saved(Path(scratch) / "network", seed)
        if differences:
            raise SystemExit(
                f"The copy with records does not build the saved network of eye {seed}: "
                f"{differences}. No record is written."
            )
        target = sources.directory() / record_name(seed)
        fresh = target.with_name(f"{target.name}.new")
        write(fresh, tables)
        if target.is_file() and target.read_bytes() != fresh.read_bytes():
            fresh.unlink()
            raise SystemExit(f"{target} is there with other bytes; it is not written over.")
        fresh.replace(target)
        sources.record_checksums([record_name(seed)])
        rows = sum(len(next(iter(table.values()))) for table in tables.values())
        print(
            f"eye {seed}: the copy builds the saved network; {len(tables)} stages, {rows} "
            f"rows, {target.stat().st_size / 1e6:.1f} MB in {target}"
        )


if __name__ == "__main__":
    main()
