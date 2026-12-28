"""One field of an eye as a network: the drawn vessels in depth and the four capillary
beds between them, as ``capillaries.network`` builds them.

The first tests hold the pattern of the package against the networks that its prototype
saved: for three eyes the field of 3 mm at the fovea is built by the package, with the
numbers of the prototype where the two draw their numbers otherwise, and has to be the
saved network, at every stage of its build and in every piece of what is saved. They
need the reference files, which are not distributed, and are skipped without them.

The other tests hold a field to what a network has to be, on eyes that the package
grows itself with its own numbers: four fields of one eye that the whole session
shares (``conftest.py``), and fields that a test builds for itself. Some of them hold
a module below the field on a fixture, where the tests of that module have tissue
that is made up: the grower on a uniform square, the places and the sleeves of the
fovea fixture, the removal of dead branches against a graph library. Tests of the
three requirements of a field (the same tissue in every field, the reach of its rules,
the same bytes) stand in ``test_retina_capillaries_rules.py``.

What a network draws of the node table has two rules: every row as it is, or kept
segments and stems. The four fields of the session are built under the rule that is in
force; what is asked of every field is asked of the small field under the other rule
as well, and what is asked at the fovea of the field of 3 mm under the other rule, so
that both are held whichever is the default. The rule itself has its tests in
``test_retina_drawn_table.py``.

A bed is the same on one machine and one numerical library, in every field and every
process; between machines it can differ in a few nodes of ten thousand, because growth
turns the last digit of an exponential into another course of a capillary. No test
here fails for that: what is pinned is counted with a tolerance, or asked only where
numpy computes as it did when the number was taken, and what is held to the last bit
besides is held within one process or against a process on the same machine.
"""

import ast
import copy
import dataclasses
import hashlib
import json
import math
import random
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from conftest import (
    CAPILLARY_EYE_SEED,
    EVERY_ROW,
    SMALL_FIELD,
    FieldsOfAnEye,
    field_in_a_process,
)
from reference import compare, convert, record_stages, sources
from reference.other_environment import matched, numpy_features_beyond_avx2
from scipy import sparse
from scipy.sparse import csgraph
from scipy.spatial import cKDTree

from vivarium_eye_vessels import retina
from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    bed_params,
    beds,
    capillaries,
    dataset,
    interchange,
    nerve_fibre,
    network,
    places,
    plexus,
    tissue,
    wiring,
)
from vivarium_eye_vessels.retina.layers import Layers
from vivarium_eye_vessels.vnv import capillary_anatomy

Eye = tuple[dict[str, Any], pd.DataFrame]
Tables = tuple[pd.DataFrame, pd.DataFrame]

UM = 1e-3
FIXTURES = ("fovea_field", "small_field", "disc_edge_field", "temporal_field")
# The four fixtures are built under the rule for what a network draws of the node table
# that is in force. With them stands the small field under the other rule, so that what
# is asked of every field is asked under both: every row drawn, and kept segments with
# stems.
UNDER_BOTH_RULES = (*FIXTURES, "small_field_under_the_other_rule")
FOVEA_UNDER_BOTH_RULES = ("fovea_field", "fovea_field_under_the_other_rule")
# The roles of the pieces of a network by their numbers in its files.
KEPT, STEM, ARTERIOLE, VENULE, ARTERIOLE_BETWEEN, VENULE_BETWEEN = 0, 1, 2, 3, 4, 5
COLLECTING, CAPILLARY_OF_A_BED, RING, INNERMOST, RADIAL, BETWEEN = 6, 7, 8, 9, 10, 11
NERVE_FIBRE, SUPERFICIAL, INTERMEDIATE, DEEP, BETWEEN_BEDS = 0, 1, 2, 3, 4
PASSING, DRAINING, FEEDING = 0, 1, 2


def columns(table: pd.DataFrame, *names: str) -> tuple[np.ndarray, ...]:
    """Columns of a table as arrays."""
    return tuple(table[name].to_numpy() for name in names)


def field_of(fixture: str) -> str:
    """The field that a fixture builds, by the name of the fixture."""
    return fixture.split("_field")[0]


def with_stems(build: Any) -> bool:
    """Whether a field was built with kept segments and stems, and not with every row
    of the node table."""
    return bool(build.params["stems"] == 1)


def in_square(x: np.ndarray, y: np.ndarray, square: tissue.Box, inset: float = 0.0) -> Any:
    """Which places lie in a square (x0, x1, y0, y1), ``inset`` mm inside its border."""
    x0, x1, y0, y1 = square
    return (x >= x0 + inset) & (x <= x1 - inset) & (y >= y0 + inset) & (y <= y1 - inset)


def ends_of(count: int, a: np.ndarray, b: np.ndarray, pieces: np.ndarray) -> np.ndarray:
    """Which of ``count`` nodes are an end of one of the chosen pieces (a mask)."""
    at = np.zeros(count, dtype=bool)
    at[a[pieces]] = True
    at[b[pieces]] = True
    return at


def labels_agree(ours: Tables, theirs: Tables, pairs: dict[str, Any]) -> bool:
    """Whether the matched pieces of two networks are the same vessels: kind, bed and
    role equal, and the same groups by pathway, whatever the pathways are called."""
    mine, other = ours[1].iloc[pairs["ours"]], theirs[1].iloc[pairs["theirs"]]
    same = all(
        np.array_equal(mine[name].to_numpy(), other[name].to_numpy())
        for name in ("kind", "bed", "role")
    )
    together = set(zip(mine["pathway"].tolist(), other["pathway"].tolist()))
    one_to_one = (
        len(together) == len({a for a, _ in together}) == len({b for _, b in together})
    )
    return same and one_to_one


#########################################################
# The reference: a field of the package against the     #
# network that the prototype saved for the same eye     #
#########################################################

# What two builds of one eye may differ in where numpy computes otherwise than where
# the reference networks were made, as shares of the nodes and of the pieces of the
# eye: three times what the prototype itself differs in from its saved networks with
# numpy's AVX-512 code switched off (4 nodes more or fewer, 85 nodes without a partner
# within 1e-9 mm, the farthest 0.029 mm away, 107 pieces alone and 17 matched pieces
# with another lumen, in eyes of 132,000 to 148,000 nodes and 138,000 to 155,000
# pieces). The package differs from the saved networks by as much there: 2 to 4 nodes
# more or fewer, 22 to 85 nodes without a partner, the farthest 0.032 mm away, 33 to
# 110 pieces alone and 6 to 17 matched pieces with another lumen. The prototype's
# numbers are measured by ``python -m reference.other_environment``, run from
# ``tests`` with numpy's AVX-512 code switched off; whoever changes a tolerance
# measures again.
ELSEWHERE = {
    "nodes_more_or_fewer": 3 * 4 / 132_000,
    "nodes_alone": 3 * 0.62e-3,
    "farthest_mm": 3 * 0.029,
    "pieces_alone": 3 * 107 / 138_000,
    "other_lumen": 3 * 17 / 138_000,
}


def the_reference(*names: str) -> None:
    """Skip a test where a file of the reference that it needs is not in the data
    directory. A file that is there with other bytes is found where it is read."""
    absent = sources.missing(names)
    if absent:
        more = f" and {len(absent) - 1} more" if len(absent) > 1 else ""
        pytest.skip(f"not in the data directory: {sources.directory() / absent[0]}{more}")


def vessels_as_recorded(
    build: Any, vessels: pd.DataFrame, pathway: bool = False, bed: bool = False
) -> dict[str, np.ndarray]:
    """Vessels of the graph of a build as the rows of a stage record: the two ends in
    depth, radius, kind and role, the bed where the record has it, and the pathway as
    the record names it, by the place of its terminal."""
    graph = build.graph
    a, b = columns(vessels, "a", "b")
    rows = {
        "xa": graph.x[a],
        "ya": graph.y[a],
        "da": graph.depth[a],
        "xb": graph.x[b],
        "yb": graph.y[b],
        "db": graph.depth[b],
        "radius": vessels["radius"].to_numpy(),
        "kind": vessels["kind"].to_numpy(),
        "role": vessels["role"].to_numpy(),
    }
    if bed:
        rows["bed"] = vessels["bed"].to_numpy()
    if pathway:
        of_plan = build.plan.pathways
        where = dict(zip(of_plan["name"].tolist(), of_plan[["x", "y"]].to_numpy().tolist()))
        nowhere = [np.nan, np.nan]
        at = np.array([where.get(name, nowhere) for name in vessels["pathway"].tolist()])
        rows["pathway_x"], rows["pathway_y"] = at.reshape(-1, 2).T
    return rows


def stages_of(build: Any, step: str) -> dict[str, dict[str, np.ndarray]]:
    """What a step of a build made, as the tables of the stages of a record that it
    is held against, by their names."""
    graph = build.graph
    made: dict[str, dict[str, np.ndarray]] = {}
    if step == "_drawn_vessels":
        drawn = build.drawn
        made["drawn.nodes"] = {
            name: getattr(drawn, name)
            for name in ("x", "y", "depth", "radius", "vtype", "row")
        }
    for label, of_bed in (
        (1, "_superficial_bed"),
        (2, "_intermediate_bed"),
        (3, "_deep_bed"),
    ):
        if step == of_bed:
            grown = build.beds[label]
            standing, bed = grown.places, grown.bed
            made[f"bed{label}.places"] = {
                "x": standing.xy[:, 0],
                "y": standing.xy[:, 1],
                "what": np.asarray(standing.what),
                "port": np.asarray(standing.port),
                "drawn": np.asarray(standing.node) >= 0,
            }
            made[f"bed{label}.nodes"] = {
                name: getattr(bed, name)
                for name in (
                    "x",
                    "y",
                    "of_place",
                    "depth",
                    "warp",
                    "on_edge",
                    "lean",
                    "way_out",
                )
            }
            made[f"bed{label}.dives"] = {
                name: bed.dives[name].to_numpy() for name in ("x", "y", "hx", "hy")
            }
            made[f"bed{label}.rises"] = {
                name: bed.rises[name].to_numpy() for name in ("x", "y")
            }
    if step == "_between_the_beds":
        made["between"] = vessels_as_recorded(build, build.between, pathway=True)
    if step == "_nerve_fibre_bed":
        laid = build.nerve_fibre
        made["nerve_fibre.nodes"] = {
            "x": graph.x[laid.node],
            "y": graph.y[laid.node],
            "depth": graph.depth[laid.node],
        }
        own = laid.vessels[laid.vessels["bed"].to_numpy() == NERVE_FIBRE]
        made["nerve_fibre.pieces"] = vessels_as_recorded(build, own, pathway=True)
    if step == "_first_of_two":
        made["doubles"] = vessels_as_recorded(build, build.doubles, bed=True)
    if step == "_removal":
        made["removed"] = vessels_as_recorded(build, build.removed.vessels, bed=True)
    if step == "_ties_of_bare_terminals":
        made["ties"] = vessels_as_recorded(build, build.ties.vessels, bed=True)
    if step == "_courses":
        course = build.courses
        ends = np.unique(np.concatenate([course.a, course.b]))
        made["courses.nodes"] = {
            "x": course.x[ends],
            "y": course.y[ends],
            "depth": course.depth[ends],
        }
    return made


def run_steps(build: Any, first: str, last: str, record: Path | None = None) -> Any:
    """Run the steps of a build from the step ``first`` to the step ``last``. With a
    record, what every step made is held against its stages: the first stage that
    differs fails, with the first row of it that has no partner."""
    names = [step.__name__ for step in capillaries._STEPS]
    with np.errstate(all="ignore"):
        for step in capillaries._STEPS[names.index(first) : names.index(last) + 1]:
            build = step(build)
            if record is not None:
                for stage, table in stages_of(build, step.__name__).items():
                    found = compare.stage_difference(record, stage, **table)
                    assert found is None, found
    return build


@pytest.mark.parametrize("seed", sources.REFERENCE_EYES)
def test_a_field_of_the_package_is_the_field_that_the_prototype_saved(seed: int) -> None:
    """The field of 3 mm at the fovea of an eye of the reference, built by the package
    on the cached eye, is the network that the prototype saved for it.

    The package is given the numbers that the prototype draws otherwise through the
    three things that a build is given anyway: the layer model, the plan of the eye
    and the generator of the bed of the nerve fibre layer, with the pinned parameters.
    Where numpy computes as it did when the reference was made, what every step of
    the build makes is what the prototype made at that stage; the same nodes, pieces,
    lumens and labels are saved, the same surfaces, the same declared outline and the
    same crossings; and node for node and piece for piece, in the order of the format,
    the tables are the saved ones bit for bit in every column that both have.

    The bed of the nerve fibre layer is built twice on the same beds: by the
    prototype's own rule and by the rule of the package with the prototype's draws.
    The two are the same bed at its stage and the same network, but for the names
    of the strands that hold a piece of that bed, which each generator gives.

    Elsewhere growth turns a last digit into another course of a few capillaries: the
    stages are not held there, and the network to what the prototype itself differs in
    from its saved network on another processor, three times over.

    That the package grows the cached eye is held with the files of the reference
    (``test_reference_prototype.py``).
    """
    record_name = record_stages.record_name(seed)
    the_reference(
        *sources.MODULE_FILES.values(),
        f"cache/eye{seed}.pkl",
        record_name,
        *sources.network_files(seed),
    )
    state, table = sources.cached_eye(seed)
    prefix = sources.network_prefix(seed)
    at_home = sources.in_reference_environment()
    record = sources.verified(record_name) if at_home else None
    build = capillaries._begin(
        state,
        table,
        sources.CENTRE,
        sources.SIDE,
        sources.pinned_parameters(),
        sources.reference_layers(seed, state),
        sources.ReferencePlan.of_eye(state, table),
        False,
        sources.reference_nerve_fibre_bed,
    )
    assert build.params["halo"] == 1.0 and build.params["margin"] == sources.MARGIN
    build = run_steps(build, "_plan_of_the_eye", "_between_the_beds", record)
    by_the_rule = dataclasses.replace(
        build,
        graph=copy.deepcopy(build.graph),
        generator=sources.reference_radial_capillaries,
    )
    build = run_steps(build, "_nerve_fibre_bed", "_network", record)
    nodes, segments, meta, layer_grid = build.result
    interchange.validate(nodes, segments, meta, layer_grid)

    # the same bed of the nerve fibre layer by the rule of the package
    by_the_rule = run_steps(by_the_rule, "_nerve_fibre_bed", "_network", record)
    pd.testing.assert_frame_equal(by_the_rule.result[0], nodes, check_exact=True)
    pd.testing.assert_frame_equal(
        by_the_rule.result[1].drop(columns="strand"),
        segments.drop(columns="strand"),
        check_exact=True,
    )
    assert (segments["bed"] == NERVE_FIBRE).sum() > 3000

    # Q2 to Q6
    report = compare.compare(nodes, segments, meta, layer_grid, prefix, build.fields.outline)
    assert report.holds("Q6"), str(report)
    theirs = convert.as_format(prefix, state, table)
    if at_home:
        assert report.equal, str(report)
        for ours, saved, names in (
            (nodes, theirs[0], ("x", "y", "depth", "tree_node")),
            (
                segments,
                theirs[1],
                ("a", "b", "radius", "kind", "bed", "role", "tree_segment"),
            ),
        ):
            for name in names:
                assert (
                    ours[name].to_numpy().tobytes() == saved[name].to_numpy().tobytes()
                ), name
    pairs = matched((nodes, segments), theirs[:2])
    count, pieces = len(theirs[0]), len(theirs[1])
    assert abs(len(nodes) - count) <= ELSEWHERE["nodes_more_or_fewer"] * count
    assert max(pairs["nodes_alone"]) <= ELSEWHERE["nodes_alone"] * count
    assert pairs["farthest"] <= ELSEWHERE["farthest_mm"]
    assert max(pairs["pieces_alone"]) <= ELSEWHERE["pieces_alone"] * pieces
    lumen = np.abs(
        segments["radius"].to_numpy()[pairs["ours"]]
        - theirs[1]["radius"].to_numpy()[pairs["theirs"]]
    )
    assert (lumen > compare.RADIUS_TOLERANCE).sum() <= ELSEWHERE["other_lumen"] * pieces
    assert labels_agree((nodes, segments), theirs[:2], pairs)
    if at_home:
        assert pairs["nodes_alone"] == pairs["pieces_alone"] == (0, 0)
        assert lumen.max() == 0 and len(pairs["ours"]) == len(segments) == pieces

    # what the description says of the build is what the prototype recorded of its own
    saved = theirs[2]
    assert meta["field"] == saved["field"] and meta["anat"] == saved["anat"]
    assert meta["avascular_zone"]["moved_by_vessels"] is None
    ours = sorted(
        (unit["x"], unit["y"], unit["vessel"], unit["kind"]) for unit in meta["pathways"]
    )
    units = sorted(
        (unit["x"], unit["y"], unit["vessel"], unit["kind"]) for unit in saved["pathways"]
    )
    assert ours == units and len(units) > 150
    flows = {(unit["x"], unit["y"]): unit["flow_mm3_s"] for unit in saved["pathways"]}
    for unit in meta["pathways"]:
        assert unit["flow_mm3_s"] == pytest.approx(flows[unit["x"], unit["y"]], rel=1e-12)
    if at_home:
        removed, recorded = meta["removed"], saved["removed"]
        for name in set(recorded) - {"left_saved", "bare_terminals"}:
            assert removed[name] == recorded[name], name
        for name in ("pieces", "length_mm"):
            assert removed["left_saved"][name] == recorded["left_saved"][name], name
        assert removed["left_saved"]["by_bed_mm"] == pytest.approx(
            recorded["left_saved"]["by_bed_mm"], abs=1e-4
        )
        bare, recorded_bare = removed["bare_terminals"], recorded["bare_terminals"]
        assert (bare["terminals"], bare["tied"]) == (
            recorded_bare["terminals"],
            recorded_bare["tied"],
        )
        assert len(bare["left"]) == bare["terminals"] - bare["tied"]


#########################################################
# The four fields of one eye: what a network has to be  #
#########################################################

CAPILLARY = 3
# The roles of the format with the kinds and the beds that a piece of each can have (1
# artery, 2 vein, 3 capillary; the bed 4 is between beds), stated here a second time.
ROLES_OF_THE_FORMAT = {
    KEPT: ((ARTERY, VEIN), (SUPERFICIAL,)),
    STEM: ((ARTERY, VEIN), (SUPERFICIAL,)),
    ARTERIOLE: ((ARTERY,), (NERVE_FIBRE, SUPERFICIAL, INTERMEDIATE, DEEP)),
    VENULE: ((VEIN,), (NERVE_FIBRE, SUPERFICIAL, INTERMEDIATE, DEEP)),
    ARTERIOLE_BETWEEN: ((ARTERY,), (BETWEEN_BEDS,)),
    VENULE_BETWEEN: ((VEIN,), (BETWEEN_BEDS,)),
    COLLECTING: ((VEIN,), (DEEP,)),
    CAPILLARY_OF_A_BED: ((CAPILLARY,), (SUPERFICIAL, INTERMEDIATE, DEEP)),
    RING: ((CAPILLARY,), (SUPERFICIAL,)),
    INNERMOST: ((CAPILLARY,), (INTERMEDIATE, DEEP)),
    RADIAL: ((CAPILLARY,), (NERVE_FIBRE,)),
    BETWEEN: ((CAPILLARY,), (BETWEEN_BEDS,)),
}
# The roles that a field has no piece of, whatever is drawn of the node table: the
# ring and the innermost capillaries of the deeper beds lie at the fovea, and the nerve
# fibre layer of the temporal field is too thin for a bed. With every row of the node
# table drawn no field has a stem besides.
ROLES_WITHOUT_A_PIECE: dict[str, set[int]] = {
    "fovea": set(),
    "small": set(),
    "disc_edge": {RING, INNERMOST},
    "temporal": {RING, INNERMOST, RADIAL},
}


def network_of(build: Any) -> capillary_anatomy.Network:
    """The network of a build as the measuring functions read it."""
    return capillary_anatomy.network(*build.result)


@pytest.mark.parametrize("fixture", UNDER_BOTH_RULES)
def test_a_field_is_a_valid_network_with_the_roles_of_the_format(
    fixture: str, request: pytest.FixtureRequest, tmp_path: Path
) -> None:
    """Every fixture passes ``validate``, has the kinds and the beds that its roles
    have in the format, names no pathway that its description does not list, solves no
    flow, and comes back from its four files as it is. It has a piece of every role
    that its place in the eye lets it have, and a piece of a stem exactly where stems
    are drawn."""
    build = request.getfixturevalue(fixture)
    nodes, segments, meta, layer_grid = build.result
    interchange.validate(nodes, segments, meta, layer_grid)
    role, kind, bed, pathway = columns(segments, "role", "kind", "bed", "pathway")
    assert tuple(sorted(ROLES_OF_THE_FORMAT)) == tuple(range(len(interchange.ROLES)))
    assert meta["roles"] == list(interchange.ROLES)
    without = ROLES_WITHOUT_A_PIECE[field_of(fixture)] | (
        set() if with_stems(build) else {STEM}
    )
    assert set(range(len(interchange.ROLES))) - set(np.unique(role).tolist()) == without
    for of, (kinds, labels) in ROLES_OF_THE_FORMAT.items():
        assert np.isin(kind[role == of], kinds).all(), of
        assert np.isin(bed[role == of], labels).all(), of
    assert set(kind[role == KEPT].tolist()) == {ARTERY, VEIN}
    assert {SUPERFICIAL, INTERMEDIATE, DEEP, BETWEEN_BEDS} <= set(np.unique(bed).tolist())

    # a piece that was made for a pathway names one of the description, of its type
    vessel_of = {unit["key"]: unit["vessel"] for unit in meta["pathways"]}
    named = pathway >= 0
    assert len(np.unique(pathway[named])) > 20 and set(pathway[named].tolist()) <= set(
        vessel_of
    )
    assert kind[named].tolist() == [vessel_of[name] for name in pathway[named].tolist()]
    assert (
        pathway[np.isin(role, (KEPT, *range(CAPILLARY_OF_A_BED, BETWEEN + 1)))] == -1
    ).all()

    # two nodes are joined by one piece at most, and no piece joins a node to itself
    a, b = columns(segments, "a", "b")
    low, high = np.minimum(a, b), np.maximum(a, b)
    assert (low < high).all()
    assert len(np.unique(low * len(nodes) + high)) == len(segments)

    assert meta["flow"]["solved"] is False
    assert nodes["pressure"].isna().all()
    assert segments["flow"].isna().all() and segments["speed"].isna().all()

    interchange.save(tmp_path / "field", nodes, segments, meta, layer_grid)
    back = interchange.load(tmp_path / "field")
    pd.testing.assert_frame_equal(back[0], nodes, check_exact=True)
    pd.testing.assert_frame_equal(back[1], segments, check_exact=True)
    assert back[2] == meta and list(back[3]) == list(layer_grid)
    for name, surface in layer_grid.items():
        assert back[3][name].dtype == surface.dtype
        assert np.array_equal(back[3][name], surface), name


def assert_drawn_as_the_node_table(
    network: Any, table: pd.DataFrame, saved: tissue.Box, longest: float, drawn: pd.DataFrame
) -> None:
    """Hold the drawn pieces of a network to the node table of its eye and to the drawn
    table that a rule made of it (``drawn``, with the columns that a rule returns).

    A piece of a kept segment lies on a row of the node table that the drawn table
    keeps and has the lumen of that row to the last bit; a piece of a stem lies on a
    row that is not kept and has the lumen of a row of the stem on that segment. Every
    drawn piece lies on the segment of its row (1e-9 mm), from the side of the parent,
    is at most ``longest`` long and has the type of its row. A node that is a row of
    the node table stands at its place. And what the drawn table has of a segment that
    lies in what is saved, the square ``saved``, is there in all of its length: all of
    a kept segment, and of a segment with a stem as far as the stem runs on it.
    """
    nodes, segments = network[0], network[1]
    x, y, parent, radius, vtype = columns(table, "x", "y", "parent", "radius", "vtype")
    a, b, role, on = columns(segments, "a", "b", "role", "tree_segment")
    at_x, at_y, row_of = columns(nodes, "x", "y", "tree_node")
    of_stem = drawn["role"].to_numpy() == STEM
    kept = np.zeros(len(table), dtype=bool)
    kept[drawn["node"].to_numpy()[~of_stem]] = True
    stem_x, stem_y, stem_on, stem_lumen = (
        drawn[name].to_numpy()[of_stem] for name in ("x", "y", "segment", "radius")
    )
    with_a_stem = np.zeros(len(table), dtype=bool)
    with_a_stem[stem_on] = True
    assert not (kept & with_a_stem).any()

    pieces = np.isin(role, (KEPT, STEM))
    assert pieces.sum() > 300 and (on[pieces] >= 0).all() and (on[~pieces] == -1).all()
    row = on[pieces]
    above = parent[row]
    assert (above >= 0).all()
    of_kept = role[pieces] == KEPT
    assert np.array_equal(of_kept, kept[row]) and np.array_equal(~of_kept, with_a_stem[row])

    # both ends on the segment from the parent to the row, the first nearer the parent
    along_x, along_y = x[row] - x[above], y[row] - y[above]
    length = np.hypot(along_x, along_y)
    way = {}
    for end, node in (("a", a[pieces]), ("b", b[pieces])):
        from_x, from_y = at_x[node] - x[above], at_y[node] - y[above]
        way[end] = (from_x * along_x + from_y * along_y) / length
        beside = (from_x * along_y - from_y * along_x) / length
        assert np.abs(beside).max() <= 1e-9
        assert way[end].min() >= -1e-9 and (way[end] - length).max() <= 1e-9
    assert (way["a"] < way["b"]).all()

    lumen = segments["radius"].to_numpy()[pieces]
    assert np.array_equal(lumen[of_kept], radius[row[of_kept]])
    lumens_of_stems = set(zip(stem_on.tolist(), stem_lumen.tolist()))
    assert set(zip(row[~of_kept].tolist(), lumen[~of_kept].tolist())) <= lumens_of_stems
    assert np.array_equal(segments["kind"].to_numpy()[pieces], vtype[row])
    assert (segments["bed"].to_numpy()[pieces] == SUPERFICIAL).all()

    # a node of the network that is a row of the node table stands at its place: a kept
    # row to the last bit, the row with which a stem reaches a node to the last digits
    # of the arithmetic that lays it there. No row is two nodes, and off the border of
    # what is saved a drawn piece ends at it
    is_row = np.flatnonzero(row_of >= 0)
    assert len(is_row) > 100 and len(np.unique(row_of[is_row])) == len(is_row)
    as_it_is = kept[row_of[is_row]]
    assert (as_it_is | with_a_stem[row_of[is_row]]).all()
    assert np.array_equal(at_x[is_row][as_it_is], x[row_of[is_row]][as_it_is])
    assert np.array_equal(at_y[is_row][as_it_is], y[row_of[is_row]][as_it_is])
    away = np.hypot(at_x[is_row] - x[row_of[is_row]], at_y[is_row] - y[row_of[is_row]])
    assert away.max() <= 1e-12
    off_the_border = in_square(at_x[is_row], at_y[is_row], saved, inset=0.02)
    assert ends_of(len(nodes), a, b, pieces)[is_row[off_the_border]].all()

    # all of the length that the drawn table has of every segment in what is saved: a
    # stem runs on a segment as far as its farthest row there
    upper = np.maximum(parent, 0)
    asked = np.hypot(x - x[upper], y - y[upper])
    farthest = np.zeros(len(table))
    np.maximum.at(
        farthest, stem_on, np.hypot(stem_x - x[parent[stem_on]], stem_y - y[parent[stem_on]])
    )
    asked = np.where(with_a_stem, farthest, asked)
    inside = in_square(x, y, saved, inset=1e-6)
    whole = np.flatnonzero((parent >= 0) & (kept | with_a_stem) & inside & inside[upper])
    piece = np.hypot(at_x[a] - at_x[b], at_y[a] - at_y[b])[pieces]
    covered = np.bincount(row, weights=piece, minlength=len(table))[whole]
    assert len(whole) > 100 and np.abs(covered - asked[whole]).max() <= 1e-9
    assert piece.max() <= longest + 1e-12


@pytest.mark.parametrize("fixture", UNDER_BOTH_RULES)
def test_the_drawn_vessels_of_a_field_are_those_of_the_drawn_table(
    fixture: str, request: pytest.FixtureRequest, capillary_eye: Eye
) -> None:
    """The pieces of the kept segments and of the stems lie on the segments of the node
    table with the lumens of the drawn table and the types of its rows, carry the rows
    that they are and lie on, and cover all that the drawn table has of every segment
    in what is saved. A piece is one of a stem exactly on the rows of stems: with
    every row of the node table drawn, none is."""
    build = request.getfixturevalue(fixture)
    segments, meta = build.result[1], build.result[2]
    table, record = capillary_eye[1], meta["drawn"]
    assert record["rule"] == ("stems" if with_stems(build) else "every row")
    assert record["rows_of_the_node_table"] == len(table)
    assert (record["rows_kept"] == len(table)) == (not with_stems(build))
    assert (record["rows_of_stems"] > 0) == with_stems(build)
    assert bool((segments["role"] == STEM).any()) == with_stems(build)
    assert (segments["role"] == KEPT).sum() > (300 if with_stems(build) else 2000)
    assert_drawn_as_the_node_table(
        build.result, table, build.saved, build.params["tree_piece"], build.plan.table
    )


def whole_parts(net: capillary_anatomy.Network) -> dict[str, int]:
    """The connected parts of the vessels that are not drawn which a network holds
    whole and which reach its field: those with a node in the field proper and none
    within 25 um of the border of what is held, where a part may go on outside.
    Given: their number (``parts``) and the number of them that stand on a drawn
    artery and on a drawn vein (``on_both_sides``)."""
    count, made = net.node_count, net.made
    joined = sparse.coo_matrix(
        (np.ones(int(made.sum()), np.int8), (net.a[made], net.b[made])), shape=(count, count)
    )
    part = csgraph.connected_components(joined, directed=False)[1]
    of_made = net.touched(made)
    (cx, cy), half = net.centre, net.side / 2 + net.margin
    to_the_border = np.minimum(half - np.abs(net.x - cx), half - np.abs(net.y - cy))

    def holding(nodes: np.ndarray) -> np.ndarray:
        holds = np.zeros(count, dtype=bool)
        holds[part[of_made & nodes]] = True
        return holds

    whole = holding(net.in_field(net.x, net.y)) & ~holding(to_the_border <= 0.025)
    on_artery = holding(net.touched(net.drawn & (net.kind == ARTERY)))
    on_vein = holding(net.touched(net.drawn & (net.kind == VEIN)))
    return {
        "parts": int(whole.sum()),
        "on_both_sides": int((whole & on_artery & on_vein).sum()),
    }


@pytest.mark.parametrize(
    "fixture", ("fovea_field", "small_field", "small_field_under_the_other_rule")
)
def test_every_vessel_of_a_field_lies_on_a_way_from_an_artery_to_a_vein(
    fixture: str, request: pytest.FixtureRequest
) -> None:
    """In the field proper no vessel that is not drawn ends blind and none lies on no
    way from a drawn artery to a drawn vein, by the measuring function that reads a
    network for it; and every part of these vessels that the network holds whole
    stands on a drawn artery and on a drawn vein.

    The margin that is saved about the field is where the border cuts vessels: a part
    that goes on outside what is saved is judged by its vessels in the field, not as a
    part. With every row of the node table drawn its thin vessels cut the beds into
    parts, some of which a field holds whole; with stems the beds of a field hang
    together and go on beyond its border."""
    build = request.getfixturevalue(fixture)
    net = network_of(build)
    found = capillary_anatomy.without_a_way(net)
    assert found["vessels"] > 1500
    assert found["blind_ends"] == 0
    assert found["on_no_way"] == 0 and found["on_no_way_mm"] == 0
    parts = whole_parts(net)
    assert parts["on_both_sides"] == parts["parts"]
    assert parts["parts"] >= (0 if with_stems(build) else 1)


@pytest.mark.parametrize("fixture", UNDER_BOTH_RULES)
def test_a_terminal_is_bare_exactly_where_the_description_lists_it(
    fixture: str, request: pytest.FixtureRequest
) -> None:
    """The terminals of the field at which no vessel stands that is not drawn are those
    that the description lists as left bare, by place and type; off the border of what
    is saved a node with one piece is a terminal or a root of the drawn table; and a
    terminal that was bare after the removal and is not listed was tied: by one vessel
    to a node of a bed in reach, from the terminal of an artery and to that of a vein,
    an arteriole or a venule of the superficial bed or one between beds."""
    build = request.getfixturevalue(fixture)
    nodes, segments, meta, _ = build.result
    net = network_of(build)
    drawn = net.drawn
    arriving = np.bincount(net.b[drawn], minlength=net.node_count)
    tip = (net.degree(drawn) == 1) & (arriving == 1) & net.in_field(net.x, net.y)
    bare = tip & ~net.touched(net.made)
    counted = capillary_anatomy.bare_tips(net)
    assert counted["tips"] == tip.sum() > 10 and counted["bare"] == bare.sum()

    of_vessel = np.zeros(net.node_count, dtype=np.int64)
    of_vessel[net.b[drawn]] = net.kind[drawn]
    listed = meta["removed"]["bare_terminals"]
    left = [(float(x), float(y), int(vessel)) for x, y, vessel in listed["left"]]
    assert listed["terminals"] - listed["tied"] == len(left)
    in_field = [
        place for place in left if net.in_field(*np.array(place[:2]).reshape(2, 1))[0]
    ]
    found = zip(net.x[bare].tolist(), net.y[bare].tolist(), of_vessel[bare].tolist())
    assert sorted(found) == sorted(in_field)
    if fixture == "disc_edge_field":
        # on the nerve head a twig finds no bed in reach
        assert len(in_field) > 5

    # the terminals and the roots of the drawn table, by their places: with every row
    # drawn they are rows of the node table, and the network says which
    of_plan = build.plan.table
    ends_or_roots = ((of_plan["children"] == 0) | (of_plan["parent"] < 0)).to_numpy()
    there = cKDTree(of_plan[["x", "y"]].to_numpy()[ends_or_roots])
    single = (net.degree() == 1) & in_square(net.x, net.y, build.saved, inset=0.02)
    if single.any():
        assert there.query(np.column_stack([net.x[single], net.y[single]]))[0].max() <= 1e-12
    if not with_stems(build):
        row = nodes["tree_node"].to_numpy()[single]
        assert (row >= 0).all() and ends_or_roots[row].all()

    graph, ties, of_trees = build.graph, build.ties.vessels, len(build.drawn.x)
    role = ties["role"].to_numpy()
    assert len(ties) == listed["tied"] > 20
    assert set(role.tolist()) <= {ARTERIOLE, VENULE, ARTERIOLE_BETWEEN, VENULE_BETWEEN}
    arterial = np.isin(role, (ARTERIOLE, ARTERIOLE_BETWEEN))
    terminal = np.where(arterial, ties["a"], ties["b"])
    of_a_bed = np.where(arterial, ties["b"], ties["a"])
    assert (terminal < of_trees).all() and (of_a_bed >= of_trees).all()
    assert len(np.unique(terminal)) == len(terminal)
    assert np.array_equal(build.drawn.vtype[terminal], np.where(arterial, ARTERY, VEIN))
    in_a_bed = np.isin(role, (ARTERIOLE, VENULE))
    assert np.array_equal(ties["bed"], np.where(in_a_bed, SUPERFICIAL, BETWEEN_BEDS))
    away = np.hypot(
        graph.x[terminal] - graph.x[of_a_bed], graph.y[terminal] - graph.y[of_a_bed]
    )
    assert away.max() <= build.params["tip_tie_reach"]
    if field_of(fixture) in ("fovea", "small"):
        assert listed["tied"] >= 0.9 * listed["terminals"] and not bare.any()


def test_the_strand_of_a_piece_is_the_least_name_of_its_vessel_between_junctions(
    small_field: Any,
) -> None:
    """A drawn piece has no strand. Every other piece has the number of its vessel
    between two junctions of the network, a junction being a node of a drawn vessel or
    a node at which other than two pieces that are not drawn meet: the least of the
    names in the tissue of the pieces of that vessel, shifted right by one bit. Held
    on the vessels of the small fixture that lie off the border of what it saves,
    where a vessel can go on outside."""
    build = small_field
    nodes, segments = build.result[0], build.result[1]
    graph, course = build.graph, build.courses
    a, b, strand, role = columns(segments, "a", "b", "strand", "role")
    made = ~np.isin(role, (KEPT, STEM))
    assert (strand[~made] == -1).all() and (strand[made] >= 0).all()

    # the name of a saved piece is that of the vessel of the build whose course it is
    place = nodes[["x", "y", "depth"]].to_numpy()
    points = np.column_stack([course.x, course.y, course.depth])
    far, point = cKDTree(points).query(place)
    assert (far == 0).all()
    low, high = np.minimum(course.a, course.b), np.maximum(course.a, course.b)
    of_course = low * len(points) + high
    in_order = np.argsort(of_course, kind="stable")
    one, other = point[a], point[b]
    of_piece = np.minimum(one, other) * len(points) + np.maximum(one, other)
    at = in_order[np.searchsorted(of_course[in_order], of_piece)]
    assert np.array_equal(of_course[at], of_piece)
    name = graph.name[course.vessel[at]]

    # the vessels between junctions: two pieces that are not drawn belong to one
    # where they meet alone and at no node of a drawn vessel
    pieces = np.flatnonzero(made)
    ends, at_end = np.r_[a[pieces], b[pieces]], np.r_[pieces, pieces]
    passed = (np.bincount(ends, minlength=len(nodes)) == 2) & ~ends_of(
        len(nodes), a, b, ~made
    )
    met = np.flatnonzero(passed[ends])
    pair = at_end[met[np.argsort(ends[met], kind="stable")]].reshape(-1, 2)
    joined = sparse.coo_matrix(
        (np.ones(len(pair), np.int8), (pair[:, 0], pair[:, 1])), shape=(len(a), len(a))
    )
    vessel = csgraph.connected_components(joined, directed=False)[1][pieces]
    least = np.full(vessel.max() + 1, np.iinfo(np.uint64).max, dtype=np.uint64)
    np.minimum.at(least, vessel, name[pieces])
    number = (least[vessel] >> np.uint64(1)).astype(np.int64)

    inside = in_square(place[:, 0], place[:, 1], build.saved, inset=0.02)
    cut = np.unique(vessel[~(inside[a[pieces]] & inside[b[pieces]])])
    whole = ~np.isin(vessel, cut)
    assert len(np.unique(vessel[whole])) > 3000
    assert np.array_equal(strand[pieces][whole], number[whole])


#############
# The ring  #
#############


@pytest.fixture(scope="module")
def second_eye_field(grown_default_eye: Eye) -> Any:
    """The field of 1.5 mm at the fovea of the eye of the default model, whose terminal
    ring has fewer nodes than that of the eye of the fixtures, as its build."""
    return capillaries._built(*grown_default_eye, (0.0, 0.0), 1.5)


def ring_of(build: Any) -> dict[str, Any]:
    """The terminal ring of a build, taken apart.

    The chain of the ring is laid before growth as places with a capillary from each
    to the next. Given: the rows of these places (``places``) and the nodes of the
    graph that they are (``nodes``); the vessels of the graph with the role of the
    ring that lie on a capillary of the chain as it was laid, both ends within 1e-9 mm
    of it (``chain``), and those that do not (``beside``); and the pieces of the chain
    along their courses, as rows of the pieces of the build (``pieces``).
    """
    graph, course = build.graph, build.courses
    grown = build.beds[SUPERFICIAL]
    links = grown.places.links
    links = links[links["role"].to_numpy() == RING]
    first, second = (grown.places.xy[links[end].to_numpy()] for end in ("a", "b"))
    along = second - first
    of_ring = np.flatnonzero(graph.role == RING)

    def on_a_link(node: np.ndarray) -> np.ndarray:
        """Whether each node lies on each capillary of the chain as laid."""
        from_x = graph.x[node][:, None] - first[:, 0]
        from_y = graph.y[node][:, None] - first[:, 1]
        share = (from_x * along[:, 0] + from_y * along[:, 1]) / (along**2).sum(axis=1)
        share = np.clip(share, 0.0, 1.0)
        return np.hypot(from_x - share * along[:, 0], from_y - share * along[:, 1]) <= 1e-9

    on_chain = (on_a_link(graph.a[of_ring]) & on_a_link(graph.b[of_ring])).any(axis=1)
    rows = np.unique(np.r_[links["a"].to_numpy(), links["b"].to_numpy()])
    return {
        "links": links,
        "places": rows,
        "nodes": grown.place_node[rows],
        "chain": of_ring[on_chain],
        "beside": of_ring[~on_chain],
        "pieces": np.flatnonzero(np.isin(course.vessel, of_ring[on_chain])),
    }


@pytest.mark.parametrize("fixture", (*FOVEA_UNDER_BOTH_RULES, "second_eye_field"))
def test_the_terminal_ring_is_one_closed_chain_on_the_declared_outline(
    fixture: str, request: pytest.FixtureRequest
) -> None:
    """The capillaries that are laid as the chain of the ring are, with the parts into
    which crossings and courses cut them, one closed chain in the network; its nodes
    lie on the declared outline of the avascular zone, and are the polygon that the
    description gives; every other capillary with the role of the ring is an innermost
    vessel of the superficial bed; and no vessel that is not drawn enters the zone.

    The chain of the fixture has more than 180 nodes and carries the role alone.
    That of the second eye has fewer, so that the rule of the innermost vessels, which
    looks in 720 directions at four parts of a capillary, finds directions in which
    another capillary of the bed is the innermost."""
    build = request.getfixturevalue(fixture)
    nodes, segments, meta, _ = build.result
    graph, course, of_box, p = build.graph, build.courses, build.fields, build.params
    ring = ring_of(build)
    links, count = ring["links"], len(ring["places"])
    of_the_fixtures = field_of(fixture) == "fovea"
    assert (count > 180) == of_the_fixtures and count >= 24

    # as laid: one capillary from every place of the chain to the next, a little
    # outside the declared outline
    assert len(links) == count
    assert (np.bincount(np.r_[links["a"], links["b"]])[ring["places"]] == 2).all()
    laid = build.beds[SUPERFICIAL].places.xy[ring["places"]]
    assert of_box.outside(SUPERFICIAL, laid[:, 0], laid[:, 1]) == pytest.approx(
        p["ring_offset"], abs=1e-12
    )
    assert (ring["nodes"] >= 0).all()

    # in the network: one closed chain
    a, b = course.a[ring["pieces"]], course.b[ring["pieces"]]
    points, times = np.unique(np.r_[a, b], return_counts=True)
    assert len(points) == len(a) >= count and (times == 2).all()
    joined = sparse.coo_matrix((np.ones(len(a)), (a, b)), shape=(len(course.x),) * 2)
    part = csgraph.connected_components(joined, directed=False)[1]
    assert len(np.unique(part[points])) == 1
    assert np.isin(ring["nodes"], points).all()
    outside = of_box.outside(SUPERFICIAL, course.x[points], course.y[points])
    assert np.abs(outside).max() <= 6 * UM

    # the polygon of the description is the chain, node for node
    polygon = np.array(meta["avascular_zone"]["outline_mm"])
    assert polygon.shape == (count, 2)
    where = np.column_stack([course.x[ring["nodes"]], course.y[ring["nodes"]]])
    far, nearest = cKDTree(where).query(polygon)
    assert far.max() <= 1e-12 and len(np.unique(nearest)) == count

    # what the measuring function finds of it in the saved network
    net = network_of(build)
    found = capillary_anatomy.terminal_ring(net)
    assert found["chain_closed"]
    assert found["pieces"] - found["off_chain"] == len(ring["pieces"])
    assert found["pieces"] == int((segments["role"] == RING).sum())
    assert found["closed"] == of_the_fixtures

    # every other capillary of the role comes within ring_depth of the outline, as
    # the rule of the innermost vessels reads it: at its ends, quarters and middle
    beside = ring["beside"]
    assert (len(beside) == 0) == of_the_fixtures
    assert (graph.bed[beside] == SUPERFICIAL).all()
    share = np.linspace(0.0, 1.0, 5)
    along_x = (
        graph.x[graph.a[beside]][:, None] * (1 - share)
        + graph.x[graph.b[beside]][:, None] * share
    )
    along_y = (
        graph.y[graph.a[beside]][:, None] * (1 - share)
        + graph.y[graph.b[beside]][:, None] * share
    )
    assert (of_box.outside(SUPERFICIAL, along_x, along_y).min(axis=1) < p["ring_depth"]).all()

    # no node of a vessel that is not drawn lies more than 3 um inside the outline
    of_made = net.touched(net.made)
    assert of_box.outside(SUPERFICIAL, net.x[of_made], net.y[of_made]).min() >= -3 * UM


@pytest.mark.parametrize("fixture", FOVEA_UNDER_BOTH_RULES)
def test_the_sleeve_of_an_artery_holds_and_a_vein_has_none(
    fixture: str, request: pytest.FixtureRequest
) -> None:
    """Beside the drawn arteries of 20 um and more the superficial bed has less than a
    fifth of its plateau within 20 um of the wall (a tenth is what the pattern is to
    have; this is here to catch a sleeve that leaks), and beside the drawn veins it
    reaches half of its plateau within 10 um of the wall."""
    zone = capillary_anatomy.free_zone(network_of(request.getfixturevalue(fixture)))
    arteries, veins = (
        zone.loc["kept arteries of 20 to 70 um"],
        zone.loc["kept veins under 45 um"],
    )
    assert arteries["vessel_mm"] > 5.0 and veins["vessel_mm"] > 5.0
    assert arteries["plateau"] > 5.0 and veins["plateau"] > 5.0
    assert arteries["within_20um"] < 0.2
    assert veins["half_plateau_um"] <= 10.0


@pytest.mark.parametrize("fixture", UNDER_BOTH_RULES)
def test_every_vessel_of_a_field_lies_at_a_depth_of_its_own(
    fixture: str, request: pytest.FixtureRequest
) -> None:
    """Every node of the intermediate bed lies inside the thickness that the layer
    model gives that bed, wherever the bed has left the single sheet of the foveal
    slope; along its course a vessel between beds lies between the depths of its two
    ends; no lumen rises above the inner surface of the retina; and that surface is
    the level from which depths are counted."""
    build = request.getfixturevalue(fixture)
    nodes, segments, _, layer_grid = build.result
    graph, course, layers = build.graph, build.courses, build.layers

    bed = build.beds[INTERMEDIATE].bed
    own = np.isfinite(bed.depth) & (layers.blend(INTERMEDIATE, bed.x, bed.y) == 1)
    assert own.sum() > 3000
    surface = layers.boundaries(bed.x[own], bed.y[own])
    thick = layers.thickness(bed.x[own], bed.y[own])
    of_ipl, of_inl = layers.params["icp_limits"]
    assert (bed.depth[own] >= surface["z_gcl_ipl"] + of_ipl * thick["ipl"]).all()
    assert (bed.depth[own] <= surface["z_ipl_inl"] + of_inl * thick["inl"]).all()

    between = np.flatnonzero(graph.bed[course.vessel] == BETWEEN_BEDS)
    vessel = course.vessel[between]
    ends = np.sort(
        np.column_stack([graph.depth[graph.a[vessel]], graph.depth[graph.b[vessel]]])
    )
    assert len(between) > 1000
    for point in (course.a[between], course.b[between]):
        assert (course.depth[point] >= ends[:, 0] - 1e-12).all()
        assert (course.depth[point] <= ends[:, 1] + 1e-12).all()

    depth = nodes["depth"].to_numpy()
    a, b, radius = columns(segments, "a", "b", "radius")
    assert (np.minimum(depth[a], depth[b]) - radius).min() >= 0.0
    assert layer_grid["z_ilm"].shape == (len(layer_grid["y"]), len(layer_grid["x"]))
    assert (layer_grid["z_ilm"] == 0).all()


#########################################
# The description and the layer grid    #
#########################################

REMOVED = {
    "reach_mm": None,
    "strands": None,
    "widest_branch_mm": None,
    "length_mm": None,
    "length_by_bed_mm": None,
    "ring_pieces": None,
    "left_built": ("strands", "length_mm"),
    "saved_length_mm": None,
    "saved_share": None,
    "left_saved": ("pieces", "length_mm", "by_bed_mm", "places"),
    "smaller_box": ("shrink_mm", "pieces", "length_mm"),
    "bare_terminals": ("terminals", "tied", "left"),
}
PROVENANCE = {
    "seed",
    "step",
    "developmental_time_days",
    "development_complete",
    "plexus_parameters",
    "geometry_parameters",
    "package_version",
}


def from_a_file(value: Any) -> Any:
    """A value as a JSON file gives it back."""
    return json.loads(json.dumps(value))


@pytest.mark.parametrize("fixture", FIXTURES)
def test_the_layer_grid_of_a_field_holds_the_surfaces_of_its_eye(
    fixture: str, request: pytest.FixtureRequest
) -> None:
    """The layer grid holds the eleven surfaces of the format in their order from the
    inner surface down, at whole multiples of 0.02 mm that cover field and margin, and
    they are the boundaries of the layer model of the eye."""
    build = request.getfixturevalue(fixture)
    layer_grid = build.result[3]
    assert list(layer_grid) == ["x", "y", *interchange.SURFACES]
    assert len(interchange.SURFACES) == 11
    step = 0.02
    x, y = layer_grid["x"], layer_grid["y"]
    x0, x1, y0, y1 = build.saved
    for points, low, high in ((x, x0, x1), (y, y0, y1)):
        whole = np.rint(points / step)
        assert np.array_equal(points, step * whole)
        assert np.array_equal(np.diff(whole), np.ones(len(points) - 1))
        assert -1e-9 <= low - points[0] < step + 1e-9
        assert -1e-9 <= points[-1] - high < step + 1e-9
    surfaces = np.stack([layer_grid[name] for name in interchange.SURFACES])
    assert surfaces.shape == (11, len(y), len(x)) and surfaces.dtype == np.float32
    assert (np.diff(surfaces, axis=0) >= 0).all() and surfaces[-1].min() > 0.1
    grid_x, grid_y = np.meshgrid(x, y)
    boundaries = build.layers.boundaries(grid_x, grid_y)
    for name in interchange.SURFACES[1:]:
        assert np.array_equal(layer_grid[name], boundaries[name].astype(np.float32)), name


@pytest.mark.parametrize("fixture", UNDER_BOTH_RULES)
def test_the_description_of_a_field_says_what_it_was_built_of(
    fixture: str, request: pytest.FixtureRequest, capillary_eye: Eye
) -> None:
    """The description has the fourteen keys of the format and ``drawn``, comes back
    from a JSON file as it is, and says of the field, the eye, the zone, the pathways,
    the removal, the parameters and the node table what the build had."""
    build = request.getfixturevalue(fixture)
    nodes, segments, meta, _ = build.result
    state, table = capillary_eye
    layers, of_box = build.layers, build.fields
    assert set(meta) == set(interchange.DESCRIPTION_KEYS) | {"drawn"}
    assert len(interchange.DESCRIPTION_KEYS) == 14
    assert from_a_file(meta) == meta

    assert meta["format_version"] == interchange.FORMAT_VERSION == 1
    assert meta["seed"] == state["seed"] == CAPILLARY_EYE_SEED
    room = capillaries.check_field(state, build.centre, build.side, build.params)
    assert meta["field"] == {
        "centre": list(build.centre),
        "side": build.side,
        "margin": 0.4,
        "built_beyond": 1.5,
        "to_fine_edge": room,
    }
    assert room > 0

    # the whole anatomy of the node table, the traits of the eye among them
    anatomy = meta["anat"]
    assert anatomy == from_a_file(build.plan.anat)
    assert {"disc", "disc_radius", "fovea", "cup_radius", "eye"} <= set(anatomy)
    assert anatomy["disc"] == [float(value) for value in state["anat"]["disc"]]
    assert anatomy["eye"]["caliber"] > 0 and anatomy["eye"]["vein_to_artery"] > 0
    assert anatomy["eye"] == from_a_file(table.attrs["anat"]["eye"])
    # a network says whose eye it is: the format asks for the caliber traits, and what
    # reads a lumen as whoever labels the vessels of an image does, reads them there
    assert set(interchange.CALIBER_TRAITS) <= set(anatomy["eye"])
    of_nobody = dict(meta, anat={name: anatomy[name] for name in anatomy if name != "eye"})
    with pytest.raises(ValueError, match=r"'anat' of the description lacks \['eye'\]"):
        interchange.validate(nodes, segments, of_nobody)
    assert capillary_anatomy.labelled(network_of(build)).sum() > 500
    assert meta["traits"] == {name: float(value) for name, value in layers.traits.items()}

    # the avascular zone: the declared outline and the smooth one every two degrees,
    # and the polygon of the chain exactly where a piece of the ring is saved
    zone = meta["avascular_zone"]
    assert set(zone) == set(interchange.DESCRIPTION_KEYS["avascular_zone"])
    assert zone["moved_by_vessels"] is None
    degrees = list(range(0, 360, 2))
    theta = np.deg2rad(degrees)
    declared = of_box.edge_radius(
        SUPERFICIAL, np.where(theta > np.pi, theta - 2 * np.pi, theta)
    )
    assert zone["ring_outline_deg_mm"] == [[d, float(r)] for d, r in zip(degrees, declared)]
    assert [d for d, _ in zone["smooth_outline_deg_mm"]] == degrees
    smooth = np.array([r for _, r in zone["smooth_outline_deg_mm"]])
    assert np.array_equal(smooth, np.nan_to_num(layers.zone_radius(theta, 0.0), nan=0.0))
    assert 0.1 < declared.min() and declared.max() < 0.7
    saves_the_ring = bool((segments["role"] == RING).any())
    assert (zone["outline_mm"] is not None) == saves_the_ring
    assert saves_the_ring == (RING not in ROLES_WITHOUT_A_PIECE[field_of(fixture)])

    # the pathways of the built box, their collecting venules, the crossings
    units = meta["pathways"]
    assert len(units) > 100 and len({unit["key"] for unit in units}) == len(units)
    of_plan = build.plan.pathways.set_index("name")
    box = of_box.box
    for unit in units:
        assert set(unit) == set(interchange.DESCRIPTION_KEYS["pathways"])
        assert unit["vessel"] in (ARTERY, VEIN) and set(unit["kind"]) <= set("SID")
        planned = of_plan.loc[unit["key"]]
        assert (unit["x"], unit["y"]) == (planned["x"], planned["y"])
        assert unit["vessel"] == planned["vessel"] and unit["widened"] == planned["widened"]
        assert unit["flow_mm3_s"] == planned["flow"] >= 0
        assert in_square(np.array(unit["x"]), np.array(unit["y"]), box)
    kind_of = {unit["key"]: (unit["vessel"], unit["kind"]) for unit in units}
    venules = meta["collecting_venules"]
    assert len(venules) > 15
    for venule in venules:
        assert set(venule) == set(interchange.DESCRIPTION_KEYS["collecting_venules"])
        vessel, kind = kind_of[venule["pathway"]]
        assert vessel == VEIN and "D" in kind
    assert len({venule["pathway"] for venule in venules}) == len(venules)
    for crossing in meta["crossings"]:
        assert set(crossing) == set(interchange.DESCRIPTION_KEYS["crossings"])
        assert isinstance(crossing["artery_on_top"], bool)
    # with stems the thin vessels are not drawn, and fewer cross
    assert len(meta["crossings"]) == len(build.drawn.crossings)
    assert len(meta["crossings"]) > (5 if with_stems(build) else 10)

    # the removal and the ties
    removed = meta["removed"]
    assert set(removed) == set(REMOVED)
    for name, inner in REMOVED.items():
        if inner is not None:
            assert set(removed[name]) == set(inner), name
    assert removed["reach_mm"] == build.params["prune_reach"] == 0.5
    assert removed["smaller_box"]["shrink_mm"] == build.params["prune_check_shrink"] == 0.3
    assert len(removed["length_by_bed_mm"]) == len(removed["left_saved"]["by_bed_mm"]) == 5
    assert removed["length_by_bed_mm"][NERVE_FIBRE] == 0
    assert sum(removed["length_by_bed_mm"]) == pytest.approx(removed["length_mm"], rel=1e-9)
    assert 0 < removed["saved_length_mm"] < removed["length_mm"]
    assert 0 < removed["saved_share"] < 0.05
    assert 0 < removed["widest_branch_mm"] <= removed["reach_mm"]
    assert 0 < removed["strands"] <= len(build.removed.vessels)
    net = network_of(build)
    assert capillary_anatomy.removed_share(net) == removed["saved_share"]
    assert capillary_anatomy.left_standing(net) == removed["left_saved"]["pieces"]

    assert set(meta["flow"]) == {"solved", "note"} and isinstance(meta["flow"]["note"], str)
    assert set(meta["parameters"]) == {"layers", "fields"}
    in_force = capillaries.parameters({"stems": build.params["stems"]})
    assert meta["parameters"]["fields"] == from_a_file(in_force)
    assert meta["parameters"]["layers"] == from_a_file(layers.describe())
    assert meta["provenance"] == from_a_file(table.attrs["metadata"])
    assert (
        set(meta["provenance"]) == PROVENANCE and meta["provenance"]["seed"] == state["seed"]
    )
    of_rule = build.plan.table["role"].to_numpy()
    assert meta["drawn"] == build.plan.drawn_record
    assert meta["drawn"] == {
        "rule": "stems" if with_stems(build) else "every row",
        "rows_of_the_node_table": len(table),
        "rows_kept": int((of_rule == KEPT).sum()),
        "stems": meta["drawn"]["stems"],
        "rows_of_stems": int((of_rule == STEM).sum()),
    }
    assert (meta["drawn"]["stems"] > 3000) == with_stems(build)
    assert with_stems(build) or meta["drawn"]["rows_kept"] == len(table)


def assert_the_same_network(made: Any, first: Any) -> None:
    """Two networks are the same: nodes and segments to the last bit, the description,
    and every array of the layer grid."""
    pd.testing.assert_frame_equal(made[0], first[0], check_exact=True)
    pd.testing.assert_frame_equal(made[1], first[1], check_exact=True)
    assert made[2] == first[2]
    assert list(made[3]) == list(first[3])
    for name, surface in first[3].items():
        assert np.array_equal(made[3][name], surface), name


def test_a_field_is_the_same_where_numpy_raises(
    small_field: Any, small_field_again: Any, tmp_path: Path
) -> None:
    """A simulation has numpy raise on every floating-point event, for its whole
    process. The small field that is built while numpy raises is the small field: the
    same tables, and the same bytes in its four files."""
    assert_the_same_network(small_field_again, small_field.result)
    for name, made in (("first", small_field.result), ("again", small_field_again)):
        interchange.save(tmp_path / name, *made)
    for ending in ("_nodes.parquet", "_segments.parquet", "_layers.npz", ".json"):
        first = (tmp_path / f"first{ending}").read_bytes()
        assert len(first) > 1000 and first == (tmp_path / f"again{ending}").read_bytes()


######################################################
# What a field is given: what it refuses and reads   #
######################################################

# A field of 0.5 mm between the fovea and the nerve head, where the nerve fibre layer
# has a bed: the least that a test builds for itself.
LITTLE_FIELD = ((2.0, 0.6), 0.5)
MODULES_OF_THE_BEDS = (
    "tissue",
    "layers",
    "bed_params",
    "beds",
    "side_trees",
    "crowns",
    "drains",
    "downhill",
    "lines",
    "wiring",
    "fields",
    "nerve_fibre",
    "places",
    "capillaries",
)


@pytest.fixture(scope="module")
def little_field(capillary_eye: Eye) -> Any:
    """The little field, built of its eye alone: no plan, no layers and no parameters
    are given. As its build with every stage."""
    centre, side = LITTLE_FIELD
    return capillaries._built(*capillary_eye, centre, side)


@pytest.fixture(scope="module")
def standing_little_field(capillary_eye: Eye, capillary_plan: wiring.EyePlan) -> Any:
    """The little field as its build stands before the bed of the nerve fibre layer is
    laid: the drawn vessels, the three grown beds and the vessels between them. A test
    goes on from here on a copy of its graph (``gone_on``)."""
    centre, side = LITTLE_FIELD
    build = capillaries._begin(
        *capillary_eye, centre, side, None, None, capillary_plan, False, None
    )
    return run_steps(build, "_plan_of_the_eye", "_between_the_beds")


def gone_on(build: Any, generator: Callable[[Any], Any]) -> Any:
    """A build that stands before its bed of the nerve fibre layer, finished with a
    generator of that bed on a copy of its graph."""
    onward = dataclasses.replace(build, graph=copy.deepcopy(build.graph), generator=generator)
    return run_steps(onward, "_nerve_fibre_bed", "_network")


def test_a_field_refuses_what_it_cannot_be_built_of(
    capillary_eye: Eye, capillary_plan: wiring.EyePlan, grown_default_eye: Eye
) -> None:
    """A parameter that the beds do not have or that makes no field, parameters that
    are no dictionary, a plan or layers of another model or of another eye, a node
    table that is not the plan's, a field that is no square on the retina and a
    generator that is no function are refused with ``ValueError`` before anything is
    built, each by its name. What a field refuses where its flow is asked for stands
    with the tests of the flow (``test_retina_capillaries_flow.py``)."""
    state, table = capillary_eye
    other_state, other_table = grown_default_eye
    centre, side = LITTLE_FIELD
    plan = capillary_plan
    refused: list[tuple[dict[str, Any], str]] = [
        ({"params": {"hallo": 1.0}}, "Unknown parameters"),
        ({"params": "halo"}, "given as a dictionary of overrides .* got str"),
        ({"params": [("halo", 1.2)], "plan": plan}, "given as a dictionary .* got list"),
        ({"params": {"margin": -0.1}}, "'margin'"),
        ({"params": {"halo": -0.5}}, "'halo'"),
        ({"params": {"piece": 0.0}}, "'piece'"),
        ({"params": {"halo": 1.2}, "plan": plan}, r"other parameters .*\['halo'\] differ"),
        ({"plan": "the plan"}, "a wiring.EyePlan"),
        ({"plan": wiring.eye_plan(other_state, other_table)}, "another eye"),
        (
            {"layers": Layers.of_state(state, {"length_dcp": 20.0}), "plan": plan},
            "not the layer model of the plan",
        ),
        ({"layers": "the layers", "plan": plan}, "not the layer model of the plan"),
        ({"layers": Layers.of_state(other_state)}, "another eye"),
        ({"layers": "the layers"}, "a layers.Layers"),
        ({"nerve_fibre_bed": "radial capillaries", "plan": plan}, "made by a function"),
    ]
    for given, words in refused:
        with pytest.raises(ValueError, match=words):
            capillaries.network(state, table, centre, side, **given)
    no_centres: list[Any] = [(1.0,), (float("nan"), 0.0), "ab", None]
    for no_centre in no_centres:
        with pytest.raises(ValueError, match="The centre of a field"):
            capillaries.network(state, table, no_centre, side, plan=plan)
    no_sides: list[Any] = [0.0, -1.0, float("nan"), float("inf"), True, "3"]
    for no_side in no_sides:
        with pytest.raises(ValueError, match="The side of a field"):
            capillaries.network(state, table, centre, no_side, plan=plan)
    no_table: Any = "the nodes"
    with pytest.raises(ValueError, match="node table of its eye"):
        capillaries.network(state, no_table, centre, side)
    with pytest.raises(ValueError, match="not made of this node table"):
        capillaries.network(state, other_table, centre, side, plan=plan)
    with pytest.raises(ValueError, match="not that of the eye of the growth state"):
        capillaries.network(state, other_table, centre, side)
    with pytest.raises(ValueError, match="growth state"):
        capillaries.network({}, table, centre, side)
    with pytest.raises(ValueError, match="without the seed of an eye"):
        capillaries.network({}, table, centre, side, plan=plan)

    with pytest.raises(ValueError, match="'margin'"):
        capillaries.check_field(state, centre, side, {"margin": -0.1})
    with pytest.raises(ValueError, match="Unknown parameters"):
        capillaries.check_field(state, centre, side, {"hallo": 1.0})
    no_dictionary: Any = 0.4
    with pytest.raises(ValueError, match="given as a dictionary of overrides .* got float"):
        capillaries.check_field(state, centre, side, no_dictionary)
    with pytest.raises(ValueError, match="fine_axes"):
        capillaries.check_field({}, centre, side, {})
    with pytest.raises(ValueError, match="The side of a field"):
        capillaries.check_field(state, centre, 0.0, {})


COARSE_PLEXUS = {"h": 0.4, "h_macula": 0.3, "h_coarse": 1.0}


def test_a_field_is_built_on_a_finished_eye_and_on_no_other() -> None:
    """The capillary beds are those of a finished eye. A field of an eye whose
    development is not complete, or was ended by the step limit of the growth engine,
    is refused with ``ValueError`` before anything is built, in the words in which a
    dataset and a simulation say the same of such an eye (``dataset.unfinished``); so
    is a state that does not say whether its eye is finished. The plan of an eye can
    still be made of an unfinished one: it is the field that is refused. Shown on an
    eye of a coarse plexus, which takes a second to grow."""
    seed, centre, side = 7, (0.0, 0.0), 1.0
    growing = plexus.init_state(seed, COARSE_PLEXUS)
    for _ in range(3):
        plexus.step(growing)
    cut_short = plexus.run(seed, {**COARSE_PLEXUS, "max_steps": 5})
    finished = plexus.run(seed, COARSE_PLEXUS)
    assert capillaries.unfinished(finished) == dataset.unfinished(finished) == ""
    for state, words in (
        (growing, "its development is not complete at step 3"),
        (cut_short, "ended by the step limit of the growth engine .max_steps = 5. on day"),
    ):
        reason = dataset.unfinished(state)
        assert reason and capillaries.unfinished(state) == reason
        table = network.vessel_network(state, seed)
        assert len(table) > 100
        with pytest.raises(ValueError, match=words) as refused:
            capillaries.network(state, table, centre, side)
        message = str(refused.value)
        assert message.startswith(
            f"A field is built on a finished eye, and the eye of seed {seed} is none: "
        )
        assert reason in message
        # before anything is built, and with a plan as without one
        plan = wiring.eye_plan(state, table)
        with pytest.raises(ValueError, match="A field is built on a finished eye"):
            capillaries._begin(state, table, centre, side, None, None, plan, False, None)
    for missing in ("done", "step", "time_days"):
        silent = {name: value for name, value in finished.items() if name != missing}
        with pytest.raises(ValueError, match="does not say whether the development"):
            capillaries.unfinished(silent)
        with pytest.raises(ValueError, match="does not say whether the development"):
            capillaries.network(silent, network.vessel_network(finished, seed), centre, side)
    # the field of the finished eye is begun
    table = network.vessel_network(finished, seed)
    assert (
        capillaries._begin(finished, table, centre, side, None, None, None, False, None).side
        == side
    )


def test_the_parameters_and_the_layers_of_a_field_are_those_of_the_beds(
    capillary_eye: Eye, little_field: Any
) -> None:
    """The module gives the parameters of the beds again, ``eye_layers`` is the layer
    model of the growth state, and a field that is given nothing but its eye is built
    with both as they are."""
    state, _ = capillary_eye
    assert capillaries.PARAMS is bed_params.PARAMS
    assert capillaries.parameters is bed_params.parameters
    made = capillaries.eye_layers(state)
    assert type(made) is Layers
    assert made.describe() == Layers.of_state(state).describe()
    thinner = {"length_dcp": 20.0}
    described = capillaries.eye_layers(state, thinner).describe()
    assert described == Layers.of_state(state, thinner).describe() != made.describe()

    assert little_field.given_plan is None and little_field.plan.layers is little_field.layers
    meta = little_field.result[2]
    assert meta["parameters"]["layers"] == from_a_file(made.describe())
    assert meta["parameters"]["fields"] == from_a_file(capillaries.parameters())
    assert little_field.params == capillaries.parameters()


def test_a_field_lies_on_the_fine_mesh_of_its_eye(capillary_eye: Eye) -> None:
    """``check_field`` accepts the fields that the fine mesh of the default engine
    holds, a field of 12 mm at the fovea among them, gives the room that a field has,
    and refuses a field of which a corner lies off the mesh; ``network`` refuses it
    before anything is built."""
    state, table = capillary_eye
    assert tuple(state["params"]["fine_axes"]) == (11.2, 8.8)
    disc = (float(state["anat"]["disc"][0]), float(state["anat"]["disc"][1]))
    params = capillaries.parameters()
    accepted = (
        ((0.0, 0.0), 3.0),
        ((0.0, 0.0), 6.0),
        (disc, 4.5),
        ((-4.24, 4.24), 3.0),
        (disc, 6.0),
        ((0.0, 0.0), 12.0),
    )
    for centre, side in accepted:
        assert capillaries.check_field(state, centre, side, params) > 0
    # the room: the largest of the corners, by the two half axes, short of the ellipse
    corner = 1.5 + params["margin"]
    assert capillaries.check_field(state, (0.0, 0.0), 3.0, params) == pytest.approx(
        (1.0 - math.hypot(corner / 11.2, corner / 8.8)) * 8.8, rel=1e-12
    )
    assert capillaries.check_field(state, (0.0, 0.0), 3.0, {}) == capillaries.check_field(
        state, (0.0, 0.0), 3.0, params
    )
    # a wider margin leaves less room, and a wider inset refuses sooner
    assert capillaries.check_field(state, (0.0, 0.0), 3.0, {"margin": 1.0}) < (
        capillaries.check_field(state, (0.0, 0.0), 3.0, params)
    )
    with pytest.raises(ValueError, match="finely meshed part"):
        capillaries.check_field(state, (0.0, 0.0), 12.0, {"fine_inset": 1.0})
    between = (disc[0] / 2, disc[1] / 2)
    for centre, side in (((13.0, 3.0), 3.0), (between, 12.0)):
        with pytest.raises(ValueError, match="finely meshed part"):
            capillaries.check_field(state, centre, side, params)
        with pytest.raises(ValueError, match="finely meshed part"):
            capillaries.network(state, table, centre, side)


@pytest.mark.parametrize("fixture", ("disc_edge_field", "temporal_field"))
def test_a_field_far_from_the_fovea_is_built(
    fixture: str, request: pytest.FixtureRequest
) -> None:
    """The field on the edge of the nerve head and the temporal field are valid
    networks with the three grown beds; the first has a bed of the nerve fibre layer
    and lists the terminals that stayed bare on the nerve head.

    No bed is grown on the nerve head: the intermediate and the deep bed have no node
    more than 10 um inside 0.98 disc radii. The superficial bed has the first steps of
    the tips that leave its places on the vessels of the nerve head, and nothing
    else."""
    build = request.getfixturevalue(fixture)
    nodes, segments, meta, layer_grid = build.result
    interchange.validate(nodes, segments, meta, layer_grid)
    room = capillaries.check_field(build.state, build.centre, build.side, build.params)
    assert meta["field"]["to_fine_edge"] == room > 0
    labels = segments["bed"].to_numpy()
    for label in (SUPERFICIAL, INTERMEDIATE, DEEP):
        assert (labels == label).sum() > 5000
    on_the_head = fixture == "disc_edge_field"
    assert ((labels == NERVE_FIBRE).sum() > 3000) == on_the_head
    assert (labels == NERVE_FIBRE).any() == on_the_head
    left = meta["removed"]["bare_terminals"]["left"]
    assert (len(left) > 20) == on_the_head

    disc = np.asarray(meta["anat"]["disc"])
    inside = 0.98 * meta["anat"]["disc_radius"] - 10 * UM
    for label in (INTERMEDIATE, DEEP):
        at = build.beds[label].xy
        assert (np.hypot(at[:, 0] - disc[0], at[:, 1] - disc[1]) >= inside).all()
    grown = build.beds[SUPERFICIAL]
    at = grown.xy
    on_head = np.hypot(at[:, 0] - disc[0], at[:, 1] - disc[1]) < inside
    assert on_head.any() == on_the_head
    if on_the_head:
        standing = grown.places
        of_vessels = standing.xy[np.asarray(standing.node) >= 0]
        free_steps = 5 * build.params["step"]
        assert cKDTree(of_vessels).query(at[on_head])[0].max() <= free_steps
        assert on_head.sum() < 0.01 * len(at)


def fingerprint(value: Any) -> str:
    """The SHA-256 of everything that a value holds: the entries of dictionaries, lists
    and tuples in their order, arrays and the columns, the index and the attributes of
    tables by their bytes, a generator by its state, an object by its attributes."""
    digest = hashlib.sha256()

    def take(part: Any) -> None:
        digest.update(type(part).__name__.encode())
        if isinstance(part, dict):
            for key, entry in part.items():
                take(key)
                take(entry)
        elif isinstance(part, (list, tuple)):
            for entry in part:
                take(entry)
        elif isinstance(part, pd.DataFrame):
            take(list(part.columns))
            take(part.index.to_numpy())
            for name in part.columns:
                take(part[name].to_numpy())
            take(dict(part.attrs))
        elif isinstance(part, np.ndarray):
            digest.update(str((part.dtype, part.shape)).encode())
            whole = part.dtype != object
            digest.update(part.tobytes() if whole else repr(part.tolist()).encode())
        elif isinstance(part, np.random.Generator):
            take(part.bit_generator.state)
        elif hasattr(part, "__dict__"):
            take(vars(part))
        else:
            digest.update(repr(part).encode())
        digest.update(b";")

    take(value)
    return digest.hexdigest()


def test_a_field_changes_nothing_that_it_reads_and_draws_from_no_generator(
    capillary_eye: Eye, capillary_plan: wiring.EyePlan, small_field: Any, little_field: Any
) -> None:
    """Two fields are built with the plan of the eye while numpy's generator and
    Python's are set to other numbers. The growth state with the generator of the
    engine, the node table, the table and the pathways of the plan and the two
    generators are afterwards what they were, to the last byte; the fields are the
    fields that were built before, one of them without a plan; and the plan is still
    the plan that is made of the eye now."""
    state, table = capillary_eye
    plan = capillary_plan

    def read() -> list[str]:
        return [fingerprint(part) for part in (state, table, plan.table, plan.pathways)]

    before = read()
    assert len(set(before)) == 4
    numpy_before, python_before = np.random.get_state(), random.getstate()
    try:
        np.random.seed(20261204)
        random.seed(4242)
        seeded = fingerprint(np.random.get_state()), random.getstate()
        small = capillaries.network(state, table, *SMALL_FIELD, plan=plan)
        little = capillaries.network(state, table, *LITTLE_FIELD, plan=plan)
        assert (fingerprint(np.random.get_state()), random.getstate()) == seeded
    finally:
        np.random.set_state(numpy_before)
        random.setstate(python_before)
    assert read() == before
    assert_the_same_network(small, small_field.result)
    assert_the_same_network(little, little_field.result)

    fresh = wiring.eye_plan(state, table)
    assert fingerprint(fresh.table) == before[2] and fingerprint(fresh.pathways) == before[3]
    assert fresh.table["x"].to_numpy().tobytes() == plan.table["x"].to_numpy().tobytes()


def read_of_the_package(module: str) -> tuple[set[str], set[str], set[str]]:
    """What the syntax tree of a module of the package ``retina`` holds: the names
    that it reads, the attributes that it reads of anything, and the modules that it
    imports, a module of this package by its last name."""
    path = Path(retina.__file__).with_name(f"{module}.py")
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    attributes = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    imported: set[str] = set()
    own = retina.__name__
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0 and node.module is not None, module
            if node.module == own:
                found = [f"{own}.{alias.name}" for alias in node.names]
            else:
                found = [node.module]
        else:
            continue
        for name in found:
            inner = name.startswith(f"{own}.")
            imported.add(name.split(".")[own.count(".") + 1] if inner else name)
    return names, attributes, imported


def test_no_module_of_the_beds_makes_a_generator_or_needs_another_library() -> None:
    """The sources of the modules of the beds hold no generator of random numbers and
    no module of them: all that is read of numpy's random numbers is the seed
    sequence, which makes the key of an eye of its seed in ``tissue``. None imports
    the graph library that a test uses to check the removal. And the module of a
    field stands on all the others, those of the side trees, of the crowns and of a bed in
    lines among them, on the law of the blood and, for the demand of the tissue that the
    blood answers, on the growth engine, and on nothing else of the package."""
    for module in MODULES_OF_THE_BEDS:
        names, attributes, imported = read_of_the_package(module)
        assert len(names) > 15, f"the module {module} was not read"
        assert not (names | attributes) & {"default_rng", "RandomState", "Generator"}, module
        assert ("random" in names | attributes) == (module == "tissue"), module
        for name in imported:
            assert "random" not in name and name.split(".")[0] != "networkx", (module, name)
    names, attributes, _ = read_of_the_package("tissue")
    assert "SeedSequence" in attributes and "random" not in names

    assert read_of_the_package("capillaries")[2] & {
        path.stem for path in Path(retina.__file__).parent.glob("*.py")
    } == {
        "bed_params",
        "beds",
        "crowns",
        "downhill",
        "drains",
        "fields",
        "hemo",
        "interchange",
        "layers",
        "lines",
        "nerve_fibre",
        "places",
        "plexus",
        "side_trees",
        "tissue",
        "wiring",
    }


#####################################################
# The bed of the nerve fibre layer, behind its door #
#####################################################


def test_a_bed_of_the_nerve_fibre_layer_of_nothing_gives_a_valid_network(
    capillary_eye: Eye, capillary_plan: wiring.EyePlan, little_field: Any
) -> None:
    """The bed of the nerve fibre layer can be exchanged: with a generator that
    returns a bed of nothing the field is a valid network without a piece of that bed,
    with the same drawn vessels and with its three grown beds. The generator is asked
    once, for what stands in the field."""
    asked: list[Any] = []

    def no_bed(request: nerve_fibre.NerveFibreRequest) -> nerve_fibre.NerveFibreBed:
        asked.append(request)
        return nerve_fibre.NerveFibreBed()

    state, table = capillary_eye
    centre, side = LITTLE_FIELD
    nodes, segments, meta, layer_grid = capillaries.network(
        state, table, centre, side, plan=capillary_plan, nerve_fibre_bed=no_bed
    )
    interchange.validate(nodes, segments, meta, layer_grid)
    assert len(asked) == 1 and isinstance(asked[0], nerve_fibre.NerveFibreRequest)
    assert asked[0].key == tissue.seed_key(state["seed"])
    assert asked[0].plan is capillary_plan and asked[0].layers is capillary_plan.layers

    usual = little_field.result[1]
    assert (usual["bed"] == NERVE_FIBRE).sum() > 1000 and (usual["role"] == RADIAL).any()
    assert (
        not (segments["bed"] == NERVE_FIBRE).any() and not (segments["role"] == RADIAL).any()
    )
    for label in (SUPERFICIAL, INTERMEDIATE, DEEP, BETWEEN_BEDS):
        assert (segments["bed"] == label).sum() > 400
    of_the_tree = ["radius", "kind", "bed", "role", "pathway", "tree_segment"]
    pd.testing.assert_frame_equal(
        segments[segments["role"] == KEPT][of_the_tree].reset_index(drop=True),
        usual[usual["role"] == KEPT][of_the_tree].reset_index(drop=True),
        check_exact=True,
    )
    assert (
        capillary_anatomy.without_a_way(
            capillary_anatomy.network(nodes, segments, meta, layer_grid)
        )["blind_ends"]
        == 0
    )


def test_a_bed_of_the_nerve_fibre_layer_is_laid_as_its_generator_returns_it(
    standing_little_field: Any,
) -> None:
    """A bed that is made up for this test, three straight capillaries of its own with
    four joins, is laid into the field as it is returned: its nodes and pieces, a join
    to a node that stands, and joins to points of a piece of the superficial bed,
    which is cut there into parts that keep its name, its lumen and what it is; two
    joins at one point of a piece meet in one node. What the generator is given is
    what stands in the field. One of the three capillaries has a loose end: the removal
    of dead branches leaves it, as it leaves all of this bed, and the network does not
    hold it, because what still ends blind goes. A bed with a join to what does not
    stand, and what is no bed, are refused."""
    build = standing_little_field
    centre, _ = LITTLE_FIELD
    graph = build.graph
    standing_nodes, standing_vessels = len(graph.x), len(graph.a)
    superficial = build.beds[SUPERFICIAL]
    seen: dict[str, Any] = {}

    def made_up(request: nerve_fibre.NerveFibreRequest) -> nerve_fibre.NerveFibreBed:
        """Two capillaries in a row above the piece of the superficial bed that lies
        nearest the centre of the field, joined to it twice at a quarter of its
        length, once at three quarters, and to a node of that bed 0.1 mm away; and a
        third capillary that leaves them and ends nowhere."""
        seen["request"] = request
        listed = request.nodes.set_index("node")
        pieces = request.pieces
        both = pieces["a"].isin(listed.index) & pieces["b"].isin(listed.index)
        ends_a = listed.loc[pieces["a"][both]]
        ends_b = listed.loc[pieces["b"][both]]
        middle_x = 0.5 * (ends_a["x"].to_numpy() + ends_b["x"].to_numpy())
        middle_y = 0.5 * (ends_a["y"].to_numpy() + ends_b["y"].to_numpy())
        nearest = int(np.argmin(np.hypot(middle_x - centre[0], middle_y - centre[1])))
        piece = int(np.flatnonzero(both.to_numpy())[nearest])
        x, y = middle_x[nearest], middle_y[nearest]
        far = np.hypot(listed["x"] - x, listed["y"] - y).to_numpy()
        node = int(listed.index[int(np.argmin(np.abs(far - 0.1)))])
        seen["piece"], seen["node"] = piece, node
        return nerve_fibre.NerveFibreBed(
            x=np.array([x, x + 0.03, x + 0.06, x + 0.06]),
            y=np.array([y, y, y, y + 0.03]),
            depth=np.full(4, 0.02),
            a=np.array([0, 1, 2]),
            b=np.array([1, 2, 3]),
            radius=np.array([0.003, 0.0035, 0.004]),
            name=np.array([101, 102, 103], dtype=np.uint64),
            before=np.array([-1, -1, -1]),
            after=np.array([-1, -1, -1]),
            joins=pd.DataFrame(
                {
                    "own": [0, 1, 2, 2],
                    "node": [-1, -1, -1, node],
                    "piece": [piece, piece, piece, -1],
                    "share": [0.25, 0.25, 0.75, np.nan],
                    "first": ["node", "own", "own", "own"],
                    "radius": [0.003, 0.003, 0.003, 0.0032],
                    "role": [RADIAL, RADIAL, RADIAL, BETWEEN],
                    "pathway": [-1, -1, -1, -1],
                    "name": np.array([201, 202, 203, 204], dtype=np.uint64),
                }
            ),
            record={"rule": "made up"},
        )

    before = copy.deepcopy(graph)
    onward = dataclasses.replace(build, graph=copy.deepcopy(graph), generator=made_up)
    onward = run_steps(onward, "_nerve_fibre_bed", "_nerve_fibre_bed")
    assert fingerprint(graph) == fingerprint(before), "the standing field was changed"
    laid, graph = onward.nerve_fibre, onward.graph

    # what the generator was given
    request = seen["request"]
    assert request is laid.request and request.box == build.fields.padded_box
    assert request.lumen == build.lumen and request.params == build.params
    assert np.array_equal(request.nodes["node"], superficial.nodes)
    assert (request.nodes["node"] >= len(build.drawn.x)).all()
    assert len(request.pieces) == len(superficial.vessels)
    assert np.array_equal(request.pieces["a"], before.a[superficial.vessels])
    assert np.array_equal(request.pieces["name"], before.name[superficial.vessels])
    for name, vessel in (("feeding", ARTERY), ("draining", VEIN)):
        of_trees = getattr(request, name)["node"].to_numpy()
        assert len(of_trees) > 20 and (build.drawn.vtype[of_trees] == vessel).all()
    arterial = {name for name, pathway in build.pathways.items() if pathway.vessel == ARTERY}
    assert set(request.feeding["pathway"]) <= arterial

    # its nodes and its pieces
    own = laid.node
    assert own.tolist() == [standing_nodes + number for number in range(4)]
    assert graph.depth[own].tolist() == [0.02] * 4 and (graph.warp[own] == 0.35).all()
    pieces = laid.vessels.iloc[:3]
    assert pieces["a"].tolist() == own[:3].tolist()
    assert pieces["b"].tolist() == own[1:].tolist()
    assert pieces["radius"].tolist() == [0.003, 0.0035, 0.004]
    assert pieces["name"].tolist() == [101, 102, 103]
    assert (pieces["kind"] == CAPILLARY).all() and (pieces["bed"] == NERVE_FIBRE).all()
    assert (pieces["role"] == RADIAL).all() and (pieces["pathway"] == -1).all()

    # the piece that was cut: three parts in its direction, with what it was
    cut = superficial.vessels[seen["piece"]]
    first, last = before.a[cut], before.b[cut]
    quarter, three_quarters = standing_nodes + 4, standing_nodes + 5
    assert len(graph.x) == standing_nodes + 6
    for name in ("x", "y", "depth", "warp"):
        was = getattr(before, name)
        now = getattr(graph, name)
        assert now[quarter] == was[first] * 0.75 + was[last] * 0.25, name
        assert now[three_quarters] == was[first] * 0.25 + was[last] * 0.75, name
        assert np.array_equal(now[:standing_nodes], was)
    parts = np.flatnonzero(graph.name == before.name[cut])
    assert parts.tolist() == [cut, standing_vessels + 3, standing_vessels + 4]
    assert list(zip(graph.a[parts].tolist(), graph.b[parts].tolist())) == [
        (first, quarter),
        (quarter, three_quarters),
        (three_quarters, last),
    ]
    for name in ("radius", "kind", "bed", "role", "pathway"):
        assert (getattr(graph, name)[parts] == getattr(before, name)[cut]).all(), name
    untouched = np.delete(np.arange(standing_vessels), cut)
    for name in ("a", "b", "radius", "name"):
        assert np.array_equal(
            getattr(graph, name)[untouched], getattr(before, name)[untouched]
        )

    # the joins, each from the end that its generator named
    ties = laid.vessels.iloc[3:]
    assert list(zip(ties["a"].tolist(), ties["b"].tolist())) == [
        (quarter, own[0]),
        (own[1], quarter),
        (own[2], three_quarters),
        (own[2], seen["node"]),
    ]
    assert ties["radius"].tolist() == [0.003, 0.003, 0.003, 0.0032]
    assert ties["name"].tolist() == [201, 202, 203, 204]
    assert ties["role"].tolist() == [RADIAL, RADIAL, RADIAL, BETWEEN]
    assert ties["bed"].tolist() == [NERVE_FIBRE, NERVE_FIBRE, NERVE_FIBRE, BETWEEN_BEDS]
    assert (ties["kind"] == CAPILLARY).all()

    # and the field is a network that holds the bed, but for the capillary with the
    # loose end: the removal left it standing, and what still ends blind is not saved
    finished = run_steps(onward, "_first_of_two", "_network")
    assert (finished.graph.radius == 0.004).sum() == 1
    nodes, segments, meta, layer_grid = finished.result
    interchange.validate(nodes, segments, meta, layer_grid)
    of_bed = segments[segments["bed"] == NERVE_FIBRE]
    assert len(of_bed) >= 9 and (of_bed["role"] == RADIAL).all()
    at = nodes.iloc[np.unique(np.r_[of_bed["a"], of_bed["b"]])]
    assert np.hypot(at["x"] - centre[0], at["y"] - centre[1]).max() < 0.2
    assert set(of_bed["radius"]) == {0.003, 0.0035}
    net = capillary_anatomy.network(nodes, segments, meta, layer_grid)
    assert capillary_anatomy.without_a_way(net)["blind_ends"] == 0

    # what is no bed of this field: a join to a node or to a piece that does not stand
    bed = made_up(request)
    for column, value, row in (
        ("node", standing_nodes, 3),
        ("piece", len(request.pieces), 0),
    ):
        joins = bed.joins.copy()
        joins.loc[row, column] = value
        beyond = dataclasses.replace(bed, joins=joins)
        with pytest.raises(ValueError, match="does not stand in the field"):
            gone_on(build, lambda _: beyond)
    with pytest.raises(ValueError, match="returns a nerve_fibre.NerveFibreBed"):
        gone_on(build, lambda _: None)


def test_of_two_vessels_between_two_nodes_the_first_stays(
    standing_little_field: Any,
) -> None:
    """Of two vessels between the same two nodes, whichever way each runs, the one
    that was made first stays, and a vessel from a node to itself goes; what goes is
    kept for the record of the build. Held on a graph that is made up, because the
    fields of the fixtures have no such vessels."""
    graph = capillaries._Graph()
    graph.add_nodes(np.arange(4.0), np.zeros(4), 0.05, 1.0)
    graph.add_vessels(
        np.array([0, 1, 1, 2, 2, 0, 3]),
        np.array([1, 0, 2, 2, 1, 1, 0]),
        UM * np.arange(1.0, 8.0),
        CAPILLARY,
        SUPERFICIAL,
        CAPILLARY_OF_A_BED,
        name=np.arange(11, 18),
    )
    build = dataclasses.replace(standing_little_field, graph=graph, doubles=None)
    build = capillaries._first_of_two(build)
    assert list(zip(graph.a.tolist(), graph.b.tolist())) == [(0, 1), (1, 2), (3, 0)]
    assert graph.name.tolist() == [11, 13, 17]
    assert graph.radius.tolist() == [1 * UM, 3 * UM, 7 * UM]
    assert build.doubles["name"].tolist() == [12, 14, 15, 16]
    assert standing_little_field.doubles is None


# A way by hand, for the tests of what a field takes of a bed of the nerve fibre layer
# that lies on no way: a drawn artery from point 0 to point 1, a drawn vein from point 2
# to point 3, and four pieces of the superficial bed from the artery to the vein through
# the points 4, 5 and 6. A piece is its two points and what it is: a drawn artery or
# vein, or a piece that is not drawn with the label of its bed. Point 5 stands on the
# way, and the four pieces of the way are the pieces 2 to 5.
A_WAY: list[tuple[int, int, Any]] = [
    (0, 1, "artery"),
    (2, 3, "vein"),
    (1, 4, SUPERFICIAL),
    (4, 5, SUPERFICIAL),
    (5, 6, SUPERFICIAL),
    (6, 2, SUPERFICIAL),
]
THE_WAY = [2, 3, 4, 5]
# mm: the radius of the vessels of a made-up bed of the nerve fibre layer, by which a
# test finds them again; no vessel of a field has it.
MARKED = 0.004


def left_by_a_field(
    pieces: list[tuple[int, int, Any]], far: tuple[int, ...] = ()
) -> dict[str, Any]:
    """What a field makes of a graph by hand in two of the three steps in which it
    takes vessels out: the removal of dead branches as a field calls it, with the
    pieces of the bed of the nerve fibre layer as the part of the graph that never goes
    there, and then the last step on what the removal left. The step before the two, in
    which the first of two vessels between the same two nodes stays, is not taken: no
    graph of these tests has two such vessels. The points lie 10 um apart in a row, but
    for the points ``far``, which lie 1 mm beside it, so that a branch which holds one
    of them is wider than the reach of the removal.

    Given, by the numbers of the pieces: ``on_no_way``, the pieces that the removal
    finds on no way from the artery to the vein; ``removed``, those that it takes;
    ``listed``, those that it lists as left standing; ``blind``, the pieces that end
    blind when it is done; ``left``, the pieces that are not drawn and are left at the
    end; and ``strands``, the number of their strands."""
    first, second = (np.array([piece[end] for piece in pieces]) for end in (0, 1))
    type_of = {"artery": ARTERY, "vein": VEIN}
    drawn = np.array([piece[2] in type_of for piece in pieces])
    of_nerve_fibre = np.array([piece[2] == NERVE_FIBRE for piece in pieces])
    count = int(max(first.max(), second.max())) + 1
    vtype = np.zeros(count, dtype=np.int64)
    for a, b, what in pieces:
        if what in type_of:
            vtype[[a, b]] = type_of[what]
    x, y = 0.01 * np.arange(count), np.zeros(count)
    y[list(far)] = 1.0
    goes, found = places.dead_branches(
        count,
        first,
        second,
        ~drawn & ~of_nerve_fibre,
        of_nerve_fibre,
        vtype > 0,
        vtype,
        x,
        y,
        bed_params.PARAMS["prune_reach"],
    )
    kept = np.flatnonzero(~goes)
    a, b = first[kept], second[kept]
    alone = (np.bincount(np.r_[a, b], minlength=count) == 1) & (vtype == 0)
    free, _, strands = capillaries._strands_that_stay(
        count, a, b, drawn[kept], of_nerve_fibre[kept]
    )
    return {
        "on_no_way": np.flatnonzero(np.isfinite(found["branch_mm"])).tolist(),
        "removed": np.flatnonzero(goes).tolist(),
        "listed": np.flatnonzero(found["left"]).tolist(),
        "blind": kept[~drawn[kept] & (alone[a] | alone[b])].tolist(),
        "left": kept[free].tolist(),
        "strands": strands,
    }


def test_a_closed_strand_of_the_nerve_fibre_bed_goes_at_the_last_step() -> None:
    """The removal of dead branches takes no piece of the bed of the nerve fibre layer,
    and the last step of a field takes what ends blind. A capillary of that bed that
    closes on one node, or on none, is on no way from a drawn artery to a drawn vein
    and has no blind end. The last step takes it: a strand of pieces of that bed alone
    whose two ends are one junction, or which is a ring without a junction. Held on
    six graphs by hand, on each of which the removal finds the pieces of that bed on
    no way and neither takes nor lists them, none of them ends blind when the removal
    is done, and at the end the way from the artery to the vein is what is left, as
    one strand. On three of them one closed strand goes:

    - a capillary with both its joins on a node that stands on a way;
    - two capillaries between a node on a way and a node of a dead branch of the
      superficial bed: the removal takes the branch, and the two close on the node of
      the way;
    - a capillary with both its joins on a node of such a branch: the removal takes
      the branch, and a ring without a junction is left.

    On the three others, pieces of that bed alone on a node of the way, the step has
    to go on when it has taken a closed strand, until nothing goes; a step that
    stopped earlier would leave a blind end or a closed strand:

    - a loop on a tail, a vessel that leaves the way and ends in the loop: when the
      loop is gone the tail ends blind, so blind ends are looked for again;
    - a loop on a loop: when the one is gone the other is a closed strand, so closed
      strands are looked for again;
    - a loop on a tail on a loop: the far loop goes, then the tail, which ends blind
      without it, and only then is the near loop a closed strand.

    A closed strand that holds a piece of another bed is not taken here: the removal
    decides on a piece that may go."""
    loop = [(5, 7, NERVE_FIBRE), (7, 8, NERVE_FIBRE), (8, 5, NERVE_FIBRE)]
    branch = [(5, 9, SUPERFICIAL), (9, 10, SUPERFICIAL)]
    two = [
        (5, 11, NERVE_FIBRE),
        (11, 10, NERVE_FIBRE),
        (5, 12, NERVE_FIBRE),
        (12, 10, NERVE_FIBRE),
    ]
    ring = [(10, 11, NERVE_FIBRE), (11, 12, NERVE_FIBRE), (12, 10, NERVE_FIBRE)]
    on_a_tail = [
        (5, 7, NERVE_FIBRE),
        (7, 8, NERVE_FIBRE),
        (8, 9, NERVE_FIBRE),
        (9, 7, NERVE_FIBRE),
    ]
    second_loop = [(7, 9, NERVE_FIBRE), (9, 10, NERVE_FIBRE), (10, 7, NERVE_FIBRE)]
    tail_and_loop = [
        (7, 9, NERVE_FIBRE),
        (9, 10, NERVE_FIBRE),
        (10, 11, NERVE_FIBRE),
        (11, 9, NERVE_FIBRE),
    ]
    forms = {
        "a loop on a node of the way": (A_WAY + loop, [6, 7, 8], []),
        "two capillaries to a node of a dead branch": (
            A_WAY + branch + two,
            [6, 7, 8, 9, 10, 11],
            [6, 7],
        ),
        "a ring on a node of a dead branch": (
            A_WAY + branch + ring,
            [6, 7, 8, 9, 10],
            [6, 7],
        ),
        "a loop on a tail": (A_WAY + on_a_tail, [6, 7, 8, 9], []),
        "a loop on a loop": (A_WAY + loop + second_loop, [6, 7, 8, 9, 10, 11], []),
        "a loop on a tail on a loop": (
            A_WAY + loop + tail_and_loop,
            [6, 7, 8, 9, 10, 11, 12],
            [],
        ),
    }
    for form, (pieces, on_no_way, of_the_branch) in forms.items():
        found = left_by_a_field(pieces)
        assert found["on_no_way"] == on_no_way, form
        assert found["removed"] == of_the_branch and found["listed"] == [], form
        assert found["blind"] == [], form
        assert found["left"] == THE_WAY and found["strands"] == 1, form

    # the same loop with one piece of the superficial bed is no strand of the nerve
    # fibre bed alone: the removal takes that piece, and the two others end blind
    mixed = A_WAY + [(5, 7, NERVE_FIBRE), (7, 8, SUPERFICIAL), (8, 5, NERVE_FIBRE)]
    found = left_by_a_field(mixed)
    assert found["removed"] == [7] and found["blind"] == [6, 8]
    assert found["left"] == THE_WAY and found["strands"] == 1
    # with nothing taken before it, the last step leaves such a strand as it stands
    first, second = (np.array([piece[end] for piece in mixed]) for end in (0, 1))
    drawn = np.array([piece[2] in ("artery", "vein") for piece in mixed])
    of_nerve_fibre = np.array([piece[2] == NERVE_FIBRE for piece in mixed])
    free, of_strand, strands = capillaries._strands_that_stay(
        9, first, second, drawn, of_nerve_fibre
    )
    assert free.tolist() == [2, 3, 4, 5, 6, 7, 8] and strands == 3
    assert of_strand[4] == of_strand[5] == of_strand[6] != of_strand[0]


def bed_by_hand(
    own: list[tuple[float, float]],
    pieces: list[tuple[int, int]],
    joins: list[tuple[int, int]],
) -> Callable[[nerve_fibre.NerveFibreRequest], nerve_fibre.NerveFibreBed]:
    """A generator that is made up for a test: a bed with nodes of its own at the
    places ``own``, straight pieces between them and joins, each from a node of its own
    to a node of the graph of the field, all of them radial capillaries with the
    marked lumen."""

    def generator(request: nerve_fibre.NerveFibreRequest) -> nerve_fibre.NerveFibreBed:
        at = np.array(own, dtype=float)
        return nerve_fibre.NerveFibreBed(
            x=at[:, 0],
            y=at[:, 1],
            depth=np.full(len(at), 0.02),
            a=np.array([first for first, _ in pieces]),
            b=np.array([second for _, second in pieces]),
            radius=np.full(len(pieces), MARKED),
            name=np.arange(101, 101 + len(pieces), dtype=np.uint64),
            before=np.full(len(pieces), -1),
            after=np.full(len(pieces), -1),
            joins=pd.DataFrame(
                {
                    "own": [node for node, _ in joins],
                    "node": [node for _, node in joins],
                    "piece": -1,
                    "share": np.nan,
                    "first": "own",
                    "radius": MARKED,
                    "role": RADIAL,
                    "pathway": -1,
                    "name": np.arange(901, 901 + len(joins), dtype=np.uint64),
                }
            ),
            record={"rule": "made up"},
        )

    return generator


def node_on_a_way(build: Any) -> int:
    """A node of the superficial bed of a build that stands before its bed of the nerve
    fibre layer, at which three vessels meet that all lie on a way from a drawn artery
    to a drawn vein, as the removal of dead branches finds it without a bound: of such
    nodes the one nearest the centre of the field."""
    graph, drawn = build.graph, build.drawn
    count = len(graph.x)
    not_drawn = ~np.isin(graph.role, (KEPT, STEM))
    vtype = np.zeros(count, dtype=np.int64)
    vtype[: len(drawn.x)] = drawn.vtype
    _, found = places.dead_branches(
        count,
        graph.a,
        graph.b,
        not_drawn,
        np.zeros(len(graph.a), dtype=bool),
        np.arange(count) < len(drawn.x),
        vtype,
        graph.x,
        graph.y,
        math.inf,
    )
    on_a_way = not_drawn & np.isnan(found["branch_mm"])
    meet = np.bincount(np.r_[graph.a, graph.b], minlength=count)
    live = np.bincount(np.r_[graph.a[on_a_way], graph.b[on_a_way]], minlength=count)
    nodes = build.beds[SUPERFICIAL].nodes
    fit = nodes[(meet[nodes] == 3) & (live[nodes] == 3)]
    assert len(fit) > 100
    (centre_x, centre_y), _ = LITTLE_FIELD
    return int(fit[np.argmin(np.hypot(graph.x[fit] - centre_x, graph.y[fit] - centre_y))])


def test_a_capillary_that_its_generator_closes_on_one_node_is_not_in_the_network(
    standing_little_field: Any,
) -> None:
    """A generator that is made up for this test lays one capillary of two nodes whose
    two joins name one node of the superficial bed, a node at which three vessels meet
    that lie on a way from a drawn artery to a drawn vein. The removal of dead
    branches leaves the capillary standing, as it leaves all of this bed, and it has
    no blind end. The last step takes it: the network holds no piece of it and is, node
    for node and piece for piece, the network that the field has with a bed of nothing,
    and no vessel of the field lies on no way."""
    build = standing_little_field
    graph = build.graph
    assert not (graph.radius == MARKED).any()
    node = node_on_a_way(build)
    x, y = float(graph.x[node]), float(graph.y[node])
    closed = bed_by_hand(
        [(x + 0.03, y - 0.02), (x + 0.03, y + 0.02)], [(0, 1)], [(0, node), (1, node)]
    )
    finished = gone_on(build, closed)
    laid = finished.nerve_fibre.vessels
    assert laid["a"].tolist()[1:] == [len(graph.x), len(graph.x) + 1]
    assert laid["b"].tolist()[1:] == [node, node]
    # the removal left the capillary and its two joins, and lists nothing as left
    assert (finished.graph.radius == MARKED).sum() == 3
    assert not (finished.removed.vessels["radius"] == MARKED).any()
    nodes, segments, meta, layer_grid = finished.result
    assert meta["removed"]["left_saved"]["pieces"] == 0
    interchange.validate(nodes, segments, meta, layer_grid)
    assert not (segments["radius"] == MARKED).any()
    assert not (segments["bed"] == NERVE_FIBRE).any()
    without = gone_on(build, lambda _: nerve_fibre.NerveFibreBed())
    assert_the_same_network(finished.result, without.result)
    found = capillary_anatomy.without_a_way(network_of(finished))
    assert found["vessels"] > 200
    assert found["on_no_way"] == 0 and found["blind_ends"] == 0 and found["islands"] == 0


def test_a_part_of_the_nerve_fibre_bed_that_hangs_on_one_node_is_left_on_no_way(
    standing_little_field: Any,
) -> None:
    """What a field does not take of the bed of the nerve fibre layer, stated as it
    is: this test asks for nothing that a network should have. The last step takes
    blind ends and closed strands of that bed. It is no rule by which every vessel of
    that bed lies on a way from a drawn artery to a drawn vein, and the removal of
    dead branches neither takes nor lists a piece of that bed. So what is left of that
    bed on no way when no blind end and no closed strand remains stays in a network
    and is listed nowhere. Two such forms:

    - a part with a junction of its own that hangs on one node: three ways between
      two of its nodes, one of which is joined to a node of the way. No generator of
      the package lays a junction of its own;
    - a capillary between two nodes of a dead branch that the removal leaves standing
      because it is wider than its reach: the branch is listed, the capillary is not.

    Held on graphs by hand, and the first form behind the interface as well: laid by a
    made-up generator on a node of the little field that stands on a way, the part is
    in the network with every piece, four vessels of the field lie on no way, and the
    description lists nothing as left standing."""
    part = [
        (5, 7, NERVE_FIBRE),
        (7, 9, NERVE_FIBRE),
        (9, 8, NERVE_FIBRE),
        (7, 10, NERVE_FIBRE),
        (10, 8, NERVE_FIBRE),
        (7, 11, NERVE_FIBRE),
        (11, 8, NERVE_FIBRE),
    ]
    found = left_by_a_field(A_WAY + part)
    assert found["on_no_way"] == [6, 7, 8, 9, 10, 11, 12]
    assert found["removed"] == found["listed"] == found["blind"] == []
    assert found["left"] == [*THE_WAY, 6, 7, 8, 9, 10, 11, 12] and found["strands"] == 6

    wide_branch = [
        (5, 9, SUPERFICIAL),
        (9, 10, SUPERFICIAL),
        (10, 11, SUPERFICIAL),
        (11, 9, SUPERFICIAL),
    ]
    capillary = [(10, 12, NERVE_FIBRE), (12, 11, NERVE_FIBRE)]
    found = left_by_a_field(A_WAY + wide_branch + capillary, far=(10,))
    assert found["on_no_way"] == [6, 7, 8, 9, 10, 11]
    assert found["removed"] == found["blind"] == [] and found["listed"] == [6, 7, 8, 9]
    assert found["left"] == [*THE_WAY, 6, 7, 8, 9, 10, 11] and found["strands"] == 7
    # within the reach of the removal the branch goes, and the capillary ends blind
    found = left_by_a_field(A_WAY + wide_branch + capillary)
    assert found["removed"] == [6, 7, 8, 9] and found["left"] == THE_WAY

    # the first form on the little field, behind the interface
    build = standing_little_field
    graph = build.graph
    node = node_on_a_way(build)
    x, y = float(graph.x[node]), float(graph.y[node])
    own = [
        (x + 0.02, y),
        (x + 0.08, y),
        (x + 0.05, y + 0.02),
        (x + 0.05, y),
        (x + 0.05, y - 0.02),
    ]
    between = [(0, 2), (2, 1), (0, 3), (3, 1), (0, 4), (4, 1)]
    finished = gone_on(build, bed_by_hand(own, between, [(0, node)]))
    nodes, segments, meta, layer_grid = finished.result
    interchange.validate(nodes, segments, meta, layer_grid)
    assert (finished.graph.radius == MARKED).sum() == 7
    of_the_part = segments[segments["radius"] == MARKED]
    assert (
        len(of_the_part) >= 7 and len(of_the_part) == (segments["bed"] == NERVE_FIBRE).sum()
    )
    assert (of_the_part["role"] == RADIAL).all() and of_the_part["strand"].nunique() == 4
    net = network_of(finished)
    reads = capillary_anatomy.without_a_way(net)
    assert reads["on_no_way"] == 4 and reads["blind_ends"] == 0 and reads["islands"] == 0
    assert reads["on_no_way_mm"] == pytest.approx(
        net.length_in_space[net.radius == MARKED].sum(), rel=1e-9
    )
    left = meta["removed"]["left_saved"]
    assert left["pieces"] == 0 and left["by_bed_mm"][NERVE_FIBRE] == 0.0


@pytest.mark.parametrize("fixture", ("fovea_field", "small_field"))
def test_the_vessels_between_the_beds_run_from_an_upper_bed_to_a_lower(
    fixture: str, request: pytest.FixtureRequest
) -> None:
    """The vessels that tie the beds of a field to each other and to its trees, as
    they stand before the bed of the nerve fibre layer is laid. An arteriole of a
    pathway runs as its blood does, from the terminal or from a bed to a deeper bed,
    and a venule from a bed to a shallower one or to the terminal; each names its
    pathway, of its own type. A capillary between beds runs from a node of a bed to a
    node of a deeper one, never farther in the plane than the farthest that a rule
    looks for its partner, 0.06 mm; and the end of every tip that left a bed has its
    capillary to the node that its arrival became in the bed below."""
    build = request.getfixturevalue(fixture)
    graph, between = build.graph, build.between
    of_trees = len(build.drawn.x)
    label = np.zeros(len(graph.x), dtype=np.int64)
    for bed in (SUPERFICIAL, INTERMEDIATE, DEEP):
        grown = build.beds[bed]
        own = grown.node[grown.node >= of_trees]
        label[own] = bed
    a, b, role, pathway = columns(between, "a", "b", "role", "pathway")
    assert set(role.tolist()) == {ARTERIOLE_BETWEEN, VENULE_BETWEEN, BETWEEN}
    assert (between["bed"] == BETWEEN_BEDS).all()

    arterial, venous = role == ARTERIOLE_BETWEEN, role == VENULE_BETWEEN
    assert arterial.sum() > 100 and (label[a[arterial]] < label[b[arterial]]).all()
    assert venous.sum() > 100 and (label[a[venous]] > label[b[venous]]).all()
    assert (label[a[arterial]] == 0).any() and (label[b[venous]] == 0).any()
    vessel_of = {name: unit.vessel for name, unit in build.pathways.items()}
    for of_role, vessel in ((arterial, ARTERY), (venous, VEIN)):
        assert {vessel_of[name] for name in pathway[of_role].tolist()} == {vessel}

    capillary = role == BETWEEN
    assert capillary.sum() > 1000 and (pathway[capillary] == -1).all()
    assert (label[a[capillary]] >= SUPERFICIAL).all()
    assert (label[a[capillary]] < label[b[capillary]]).all()
    apart = np.hypot(graph.x[a] - graph.x[b], graph.y[a] - graph.y[b])
    assert apart[capillary].max() <= 0.06 + 1e-12
    joined = set(zip(a[capillary].tolist(), b[capillary].tolist()))
    for lower in (INTERMEDIATE, DEEP):
        grown, upper = build.beds[lower], build.beds[lower - 1]
        left = upper.bed.dives
        arrival = grown.place_node[: len(left)]
        came = arrival >= 0
        ends = upper.node[left["node"].to_numpy()]
        assert came.sum() > 200
        assert set(zip(ends[came].tolist(), arrival[came].tolist())) <= joined


@pytest.mark.parametrize("lower", (INTERMEDIATE, DEEP))
def test_a_tip_at_the_inner_edge_joins_a_vessel_of_a_bed_above_within_50_um(
    lower: int, fovea_field: Any
) -> None:
    """How far a tip that arrives at the inner edge of a deeper bed looks for a vessel
    of a bed above (``rise_reach``), in the numbers of the default. Growth is told
    that such a vessel is near where a node of a bed above lies within 50 um in the
    plane: 49.9 um away it is, 50.1 um away it is not, in every direction. And the end
    of a tip that joined the bed above gets its capillary from the nearest such node
    within that reach and one ten-thousandth more, which is there so that the last
    digit of a distance does not untie what growth saw: with one node above that lies
    49.9 um from the end of one such tip, that end has its capillary, and with the
    node 50.1 um from it, it has none. A field has few such ends and none of them
    near the limit, so no pinned field notices a reach that is a tenth longer or
    shorter: this test is what holds the number."""
    build = fovea_field
    assert build.fields.near_fovea and build.params["rise_reach"] == 0.05
    at = np.array([[0.31, 0.22]])
    near = capillaries._in_reach_of(build, cKDTree(at))
    assert near is not None and capillaries._in_reach_of(build, None) is None
    around = np.linspace(0.0, 2 * np.pi, 13)
    for away, found in ((0.0499, True), (0.0501, False)):
        x, y = at[0, 0] + away * np.cos(around), at[0, 1] + away * np.sin(around)
        assert (near(x, y) == found).all(), away

    grown = build.beds[lower]
    rises = grown.bed.rises
    ends = rises[["x", "y"]].to_numpy()
    of_end = grown.node[rises["node"].to_numpy()]
    assert len(rises) >= 5
    above = np.array([0], dtype=np.int64)
    arrivals = int((grown.place_node[: len(build.beds[lower - 1].bed.dives)] >= 0).sum())
    before = len(build.graph.a)
    for away, tied in ((0.0499, True), (0.0501, False)):
        one = ends[0] + np.array([away, 0.0])
        trial = dataclasses.replace(build, graph=copy.deepcopy(build.graph))
        standing = len(trial.graph.a)
        capillaries._capillaries_of_tips(trial, lower, cKDTree(one[None, :]), above)
        added = slice(standing + arrivals, None)
        assert len(trial.graph.a) >= standing + arrivals
        assert (trial.graph.a[added] == above[0]).all()
        assert (trial.graph.role[added] == BETWEEN).all()
        in_reach = np.hypot(*(ends - one).T) <= 0.05 * 1.0001
        assert set(trial.graph.b[added].tolist()) == set(of_end[in_reach].tolist())
        assert bool(in_reach[0]) == tied == (of_end[0] in trial.graph.b[added])
    # the graph of the fixture is as it was: every trial wrote into a copy
    assert len(build.graph.a) == before


@pytest.mark.parametrize("fixture", ("small_field", "small_field_under_the_other_rule"))
def test_an_inlet_of_the_deep_bed_comes_from_the_node_of_the_largest_lean(
    fixture: str, request: pytest.FixtureRequest
) -> None:
    """An inlet of the deep bed is a capillary from the intermediate bed to a node of
    the deep bed that is far from where that bed is drained. It leaves the node of the
    intermediate bed within 0.06 mm in the plane that has the largest lean, the one
    that lies nearest to where the intermediate bed is fed and farthest from where it
    is drained, and of several such nodes the first made. Held on the capillaries from
    the intermediate to the deep bed that are longer in the plane than 0.05 mm, which
    no other rule lays (a capillary at a hashed node comes from within 0.045 mm, and
    one of a tip that changed beds from within ``rise_reach``): each leaves the node of
    the largest lean in its reach, and in dozens of them the nodes in reach differ in
    their lean, so that the least would be another node."""
    build = request.getfixturevalue(fixture)
    graph, between = build.graph, build.between
    top, low = build.beds[INTERMEDIATE], build.beds[DEEP]
    of_top = np.full(len(graph.x), -1, dtype=np.int64)
    of_top[top.nodes] = np.arange(len(top.nodes))
    of_low = np.full(len(graph.x), -1, dtype=np.int64)
    of_low[low.nodes] = np.arange(len(low.nodes))
    a, b, role = columns(between, "a", "b", "role")
    apart = np.hypot(graph.x[a] - graph.x[b], graph.y[a] - graph.y[b])
    assert build.params["rise_reach"] <= 0.05
    inlets = np.flatnonzero(
        (role == BETWEEN) & (of_top[a] >= 0) & (of_low[b] >= 0) & (apart > 0.05 + 1e-9)
    )
    assert len(inlets) > 100 and apart[inlets].max() <= 0.06 + 1e-12
    lean = top.bed.lean[top.of_bed]
    tree = cKDTree(top.xy)
    told_apart = 0
    for inlet in inlets:
        in_reach = sorted(tree.query_ball_point(low.xy[of_low[b[inlet]]], 0.06))
        leans = lean[in_reach]
        assert in_reach[int(np.argmax(leans))] == of_top[a[inlet]]
        told_apart += in_reach[int(np.argmin(leans))] != of_top[a[inlet]]
    assert told_apart > 50
    # and such a node of the deep bed lies far from where its bed is drained
    far = build.params["deep_inlets"][1]
    assert (low.bed.way_out[low.of_bed][of_low[b[inlets]]] > far).all()


def lumen_of_a_cell(build: Any, x: np.ndarray, y: np.ndarray, draw: int) -> np.ndarray:
    """The radius (mm) of a capillary between beds that is named by the 1 um cell of a
    place and the number of a draw, in the numbers of the defaults: half the capillary
    lumen of the eye times exp(0.10 n), held within 0.62 and 1.45, where n is the
    normal number that the tissue has for the cell and the draw among its lumens."""
    own = tissue.hash_normal(
        build.key, tissue.STREAMS["lumen"], *tissue.cell_names(x, y), draw
    )
    return 0.5 * build.lumen * np.clip(np.exp(0.10 * own), 0.62, 1.45)


def number_of_a_cell(build: Any, xy: np.ndarray, draw: int) -> np.ndarray:
    """The number in [0, 1) that the tissue has for the 1 um cell of a place and a
    draw among the numbers by which capillaries between beds are chosen."""
    cells = tissue.cell_names(xy[:, 0], xy[:, 1])
    return tissue.hash01(build.key, tissue.STREAMS["bridge"], *cells, draw)


@pytest.mark.parametrize("fixture", ("fovea_field", "small_field"))
def test_every_capillary_between_two_beds_is_laid_by_one_of_four_rules(
    fixture: str, request: pytest.FixtureRequest
) -> None:
    """The capillaries between the beds of a field, as they stand before the bed of
    the nerve fibre layer is laid: every one of them is laid by one of four rules, in
    this order, and the rules lay no other. In the numbers of the defaults:

    where a tip left a bed, from its end to the node that its arrival became in the
    bed below, if a piece came to it, with the lumen of the end under the draw 11;
    and to the end of a tip of the intermediate or the deep bed that joined the bed
    above, from the nearest node of the beds above it within 50 um and one
    ten-thousandth more, with the lumen of the end under the draw 12: for the
    intermediate bed first, then for the deep bed;

    at a node of the intermediate bed that the tissue chooses: its number under the
    draw 11 is below the share that a step of a tip, 0.010 mm, has of 9.0 mm of
    vessel per mm^2 in the length that is asked of the bed there, or the node lies on
    the inner edge of its bed and its number under the draw 12 is below 0.085, which
    is 8.5 nodes on a mm of edge. It gets a capillary from the nearest node of the
    superficial bed where that lies within 0.045 mm in the plane, and none where it
    lies farther, with the lumen of the node under the draw 11;

    at a node of the deep bed likewise, with 1.7 per mm^2, the draws 13 and 14, and
    the nearest node of the intermediate bed;

    and at a node of the deep bed whose way to a draining place is longer than 0.09
    mm and whose number under the draw 15 is below the share that a step has of 25
    per mm^2: from the node of the intermediate bed within 0.06 mm that has the
    largest lean, of equal ones the first made, with the lumen of the node under the
    draw 16.

    Each runs from its node of the upper bed to its node of the lower. Either bed of
    a field has a dozen nodes that the edge alone chooses, and the intermediate bed
    dozens of chosen nodes with no node above them in reach."""
    build = request.getfixturevalue(fixture)
    a, b, role, radius = columns(build.between, "a", "b", "role", "radius")
    laid = role == BETWEEN
    expected: list[tuple[np.ndarray, np.ndarray, np.ndarray]] = []

    for lower in (INTERMEDIATE, DEEP):
        grown, upper = build.beds[lower], build.beds[lower - 1]
        left = upper.bed.dives
        arrival = grown.place_node[: len(left)]
        came = arrival >= 0
        ends = left[["x", "y"]].to_numpy()[came]
        expected.append(
            (
                upper.node[left["node"].to_numpy()][came],
                arrival[came],
                lumen_of_a_cell(build, ends[:, 0], ends[:, 1], 11),
            )
        )
        above = [build.beds[bed] for bed in range(lower - 1, 0, -1)]
        tree = cKDTree(np.vstack([bed.xy for bed in above]))
        numbers = np.concatenate([bed.nodes for bed in above])
        rises = grown.bed.rises
        ends = rises[["x", "y"]].to_numpy().reshape(-1, 2)
        apart, nearest = tree.query(ends, distance_upper_bound=0.05 * 1.0001)
        tied = np.isfinite(apart)
        assert tied.sum() >= 5
        expected.append(
            (
                numbers[nearest[tied]],
                grown.node[rises["node"].to_numpy()][tied],
                lumen_of_a_cell(build, ends[tied, 0], ends[tied, 1], 12),
            )
        )

    by_the_edge_alone, out_of_reach = {}, {}
    for lower, per_mm2, draw in ((INTERMEDIATE, 9.0, 11), (DEEP, 1.7, 13)):
        low, top = build.beds[lower], build.beds[lower - 1]
        asked = build.fields.length(lower, low.xy[:, 0], low.xy[:, 1])
        on_edge = low.bed.on_edge[low.of_bed]
        assert on_edge.sum() > 100 and asked[on_edge].min() >= 1.0
        by_area = number_of_a_cell(build, low.xy, draw) < per_mm2 * 0.010 / np.maximum(
            asked, 1.0
        )
        by_edge = on_edge & (number_of_a_cell(build, low.xy, draw + 1) < 0.085)
        chosen = np.flatnonzero(by_area | by_edge)
        apart, nearest = cKDTree(top.xy).query(low.xy[chosen])
        near = apart <= 0.045
        by_the_edge_alone[lower] = int((by_edge & ~by_area)[chosen[near]].sum())
        out_of_reach[lower] = int((~near).sum())
        at = low.xy[chosen[near]]
        expected.append(
            (
                top.nodes[nearest[near]],
                low.nodes[chosen[near]],
                lumen_of_a_cell(build, at[:, 0], at[:, 1], draw),
            )
        )
    assert min(by_the_edge_alone.values()) >= 10 and out_of_reach[INTERMEDIATE] >= 40

    low, top = build.beds[DEEP], build.beds[INTERMEDIATE]
    asked = build.fields.length(DEEP, low.xy[:, 0], low.xy[:, 1])
    far = low.bed.way_out[low.of_bed] > 0.09
    drawn = number_of_a_cell(build, low.xy, 15) < 25.0 * 0.010 / np.maximum(asked, 1.0)
    lean = top.bed.lean[top.of_bed]
    tree = cKDTree(top.xy)
    inlets = []
    for node in np.flatnonzero(far & drawn):
        in_reach = sorted(tree.query_ball_point(low.xy[node], 0.06))
        if in_reach:
            inlets.append((in_reach[int(np.argmax(lean[in_reach]))], node))
    assert len(inlets) > 100
    from_node, to_node = (np.array(column) for column in zip(*inlets))
    at = low.xy[to_node]
    expected.append(
        (
            top.nodes[from_node],
            low.nodes[to_node],
            lumen_of_a_cell(build, at[:, 0], at[:, 1], 16),
        )
    )

    first, second, lumen = (np.concatenate(column) for column in zip(*expected))
    assert laid.sum() == len(first) > 2000
    assert np.array_equal(a[laid], first) and np.array_equal(b[laid], second)
    assert radius[laid] == pytest.approx(lumen, rel=1e-12, abs=0.0)


@pytest.mark.parametrize("fixture", ("fovea_field", "small_field"))
def test_the_points_between_two_nodes_lie_on_the_course_of_their_vessel(
    fixture: str, request: pytest.FixtureRequest
) -> None:
    """The course of a vessel that is not drawn, in the numbers of the defaults. It is
    cut into as many pieces as its length in space between its two nodes as grown
    holds 12.5 um, and into one at least; a drawn piece is one piece. Every node is
    displaced by the waviness of the tissue: 4.5 um times its share of the waviness
    times the two noises of the plan at its place, where a node of a drawn vessel has
    no share and a node of the bed of the nerve fibre layer 0.35.

    Where a vessel names no node before or after it, its points between lie on its
    straight line at the shares t = k / pieces from its first node, are moved to its
    left by bow and swing times its length in the plane, and are then displaced by
    the waviness with a share that lies between those of its two ends as t does;
    their depth lies on the straight line. The swing is 0.05 x (0.5 + h_3) x
    sin(pi t) x sin(2 pi ((0.7 + 0.8 h_2) t + h_4)), times the sum of the shares of
    the waviness of the two ends where that is less than one: a vessel of the
    terminal ring, whose ends take 0.15 each, swings by three tenths of what a vessel
    of the open bed does. The bow, 0.16 x (2 h_1 - 1) x sin(pi t), is that of a
    vessel between beds and of a join of the bed of the nerve fibre layer; it is held
    here where it is whole, farther than 34 um outside the declared outline of the
    avascular zone. h_1 to h_4 are the four numbers that the plan has for the middle
    of the straight line.

    Every such vessel of a field is held, tens of thousands, each point to 1e-12 mm.
    Dozens of them have ends that take less than the whole waviness between them, and
    with the whole swing a point of theirs would lie up to 10 um elsewhere."""
    build = request.getfixturevalue(fixture)
    graph, course, plan = build.graph, build.courses, build.plan
    nodes = len(graph.x)
    a, b, share = graph.a, graph.b, graph.warp
    xa, ya, xb, yb = graph.x[a], graph.y[a], graph.x[b], graph.y[b]
    flat = np.hypot(xb - xa, yb - ya)
    span = np.hypot(flat, graph.depth[b] - graph.depth[a])
    drawn = np.isin(graph.role, (KEPT, STEM))
    pieces = np.bincount(course.vessel, minlength=len(a))
    stated = np.where(drawn, 1, np.maximum(1, np.ceil(span / 0.0125).astype(int)))
    assert np.array_equal(pieces, stated) and (pieces[~drawn] >= 2).sum() > 20_000

    assert (share[: len(build.drawn.x)] == 0.0).all()
    assert (share[build.nerve_fibre.node] == 0.35).all() and len(build.nerve_fibre.node)
    wave_x, wave_y = plan.warp(graph.x, graph.y)
    assert np.abs(course.x[:nodes] - (graph.x + 0.0045 * share * wave_x)).max() <= 1e-12
    assert np.abs(course.y[:nodes] - (graph.y + 0.0045 * share * wave_y)).max() <= 1e-12
    assert np.array_equal(course.depth[:nodes], graph.depth)

    # the pieces of a vessel stand together, from its first node through its points
    # to its second: piece k of a vessel ends at its point k
    first = np.cumsum(pieces) - pieces
    number = np.arange(len(course.vessel)) - first[course.vessel]
    assert np.array_equal(course.vessel, np.repeat(np.arange(len(a)), pieces))
    assert np.array_equal(course.a[first], a)
    assert np.array_equal(course.b[first + pieces - 1], b)
    inner = np.flatnonzero(number < pieces[course.vessel] - 1)
    assert np.array_equal(course.b[inner], course.a[inner + 1])
    assert (course.b[inner] >= nodes).all()

    middle_x, middle_y = 0.5 * (xa + xb), 0.5 * (ya + yb)
    h = plan.course_draws(middle_x, middle_y)
    bows = np.isin(graph.bed, (NERVE_FIBRE, BETWEEN_BEDS))
    outline = build.fields.outline
    whole = (
        np.hypot(middle_x, middle_y) > np.hypot(outline[:, 0], outline[:, 1]).max() + 0.034
    )
    free = (graph.before < 0) & (graph.after < 0)
    held = ~drawn & free & (~bows | whole)
    assert (held & bows & (pieces >= 2)).sum() > 2000

    rows = inner[held[course.vessel[inner]]]
    of, point = course.vessel[rows], course.b[rows]
    t = (number[rows] + 1) / pieces[of]
    both = np.minimum(1.0, share[a[of]] + share[b[of]])
    bow = np.where(bows[of], 0.16 * (2.0 * h[of, 0] - 1.0) * np.sin(np.pi * t), 0.0)
    swing = (
        0.05
        * (0.5 + h[of, 2])
        * np.sin(np.pi * t)
        * np.sin(2.0 * np.pi * ((0.7 + 0.8 * h[of, 1]) * t + h[of, 3]))
    )
    part = share[a[of]] * (1.0 - t) + share[b[of]] * t
    depth = graph.depth[a[of]] * (1.0 - t) + graph.depth[b[of]] * t
    assert np.abs(course.depth[point] - depth).max() <= 1e-12

    def placed(sideways: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """The points at t of their vessels, moved to the left by a share of the
        length in the plane and displaced by the waviness."""
        x = xa[of] + t * (xb[of] - xa[of]) - sideways * (yb[of] - ya[of])
        y = ya[of] + t * (yb[of] - ya[of]) + sideways * (xb[of] - xa[of])
        wave_x, wave_y = plan.warp(x, y)
        return x + 0.0045 * part * wave_x, y + 0.0045 * part * wave_y

    x, y = placed(bow + swing * both)
    assert len(rows) > 20_000
    assert np.hypot(course.x[point] - x, course.y[point] - y).max() <= 1e-12

    less = both < 1.0
    assert len(np.unique(of[less])) >= 60
    x, y = placed(bow + swing)
    elsewhere = np.hypot(course.x[point] - x, course.y[point] - y)
    assert elsewhere[less].max() > 0.008 and elsewhere[~less].max() <= 1e-12


def no_row_under_15_um(
    nodes: pd.DataFrame, layers: Layers, params: dict[str, Any]
) -> pd.DataFrame:
    """A rule of the drawn table that leaves out every row of the node table whose
    lumen is under 15 um, and every row that then hangs on none."""
    parent = nodes["parent"].to_numpy()
    kept = (2000.0 * nodes["radius"].to_numpy() >= 15.0) | (parent < 0)
    while True:
        lost = kept & (parent >= 0) & ~kept[np.maximum(parent, 0)]
        if not lost.any():
            break
        kept &= ~lost
    number = np.cumsum(kept) - 1
    rows = np.flatnonzero(kept)
    drawn = pd.DataFrame(
        {
            "x": nodes["x"].to_numpy()[rows],
            "y": nodes["y"].to_numpy()[rows],
            "parent": np.where(parent[rows] >= 0, number[np.maximum(parent[rows], 0)], -1),
            "radius": nodes["radius"].to_numpy()[rows],
            "vtype": nodes["vtype"].to_numpy()[rows],
            "site": nodes["site"].to_numpy()[rows],
            "node": rows,
            "segment": rows,
            "role": 0,
            "along": 0.0,
            "flow": nodes["flow"].to_numpy()[rows],
        }
    )
    drawn.attrs["drawn"] = {
        "rule": "no row under 15 um",
        "rows_of_the_node_table": len(nodes),
        "rows_kept": len(rows),
        "stems": 0,
        "rows_of_stems": 0,
    }
    return drawn


def test_a_field_is_built_of_the_drawn_table_of_another_rule(
    capillary_eye: Eye, capillary_fields: FieldsOfAnEye
) -> None:
    """A plan whose drawn table leaves out the rows under 15 um of lumen gives a valid
    field: its drawn pieces lie on the kept rows of the node table, which they name by
    the numbers of the node table and not of the drawn table, and are fewer than with
    every row drawn; its beds stand, and its description names the rule."""
    state, table = capillary_eye
    centre, side = LITTLE_FIELD
    plan = wiring.eye_plan(state, table, drawn_rule=no_row_under_15_um)
    kept = np.zeros(len(table), dtype=bool)
    kept[plan.table["node"].to_numpy()] = True
    assert 1000 < kept.sum() < 0.8 * len(table)
    made = capillaries.network(state, table, centre, side, plan=plan)
    nodes, segments, meta, layer_grid = made
    interchange.validate(nodes, segments, meta, layer_grid)
    assert meta["drawn"] == {
        "rule": "no row under 15 um",
        "rows_of_the_node_table": len(table),
        "rows_kept": int(kept.sum()),
        "stems": 0,
        "rows_of_stems": 0,
    }
    x0, x1, y0, y1 = (centre[0] - side / 2 - 0.4, centre[0] + side / 2 + 0.4) + (
        centre[1] - side / 2 - 0.4,
        centre[1] + side / 2 + 0.4,
    )
    assert_drawn_as_the_node_table(made, table, (x0, x1, y0, y1), 0.012, plan.table)
    drawn = segments["role"] == KEPT
    assert 2000.0 * segments["radius"][drawn].min() >= 15.0
    of_every_row = capillary_fields.field(centre, side, EVERY_ROW).result[1]
    assert 300 < drawn.sum() < (of_every_row["role"] == KEPT).sum()
    # a row of the node table has another number in the drawn table
    assert (nodes["tree_node"].max() >= len(plan.table)) and not (
        segments["role"] == STEM
    ).any()
    for label in (SUPERFICIAL, INTERMEDIATE, DEEP, BETWEEN_BEDS):
        assert (segments["bed"] == label).sum() > 400
    assert len(meta["pathways"]) > 20


####################################################
# The modules below a field, held on its fixtures  #
####################################################

# The mm of capillary per mm^2 that growth leaves in the inner part of a uniform square
# with the rules of the superficial, the intermediate and the deep bed, where the
# plateaus of the layer model are asked of them: 26.9, 23.6 and 21.7. Measured once on
# the grower that gives the reference networks. They are no targets: the drives of
# growth were set with places and sleeves present, which a uniform square has none of.
LEFT_ON_A_UNIFORM_SQUARE = {SUPERFICIAL: 32.23, INTERMEDIATE: 24.56, DEEP: 23.03}
ASKED_OF_A_UNIFORM_SQUARE = {SUPERFICIAL: 26.9, INTERMEDIATE: 23.6, DEEP: 21.7}


@pytest.mark.parametrize("label", (SUPERFICIAL, INTERMEDIATE, DEEP))
def test_growth_leaves_the_pinned_length_on_a_uniform_square(label: int) -> None:
    """A bed that is grown on a square of 2.4 mm with one length asked everywhere,
    without places, barriers or an axis, has within 3 % of the pinned length per area
    more than 0.4 mm inside the square: a change of the grower moves it."""
    square: tissue.Box = (0.0, 2.4, 0.0, 2.4)
    inset = 0.4
    asked = ASKED_OF_A_UNIFORM_SQUARE[label]

    def uniform(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.full(np.shape(x), asked)

    def level(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.full(np.shape(x), 0.05)

    def nothing(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        return np.zeros(np.shape(x)), np.zeros(np.shape(x)), np.zeros(np.shape(x))

    def no_axis(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        return np.ones(np.shape(x)), np.zeros(np.shape(x)), np.zeros(np.shape(x))

    with np.errstate(all="ignore"):
        bed = beds.grow_bed(
            tissue.seed_key(11),
            label,
            square,
            uniform,
            level,
            nothing,
            no_axis,
            beds.Places(),
            bed_params.PARAMS,
            0.0065,
            asked,
        )
    middle_x, middle_y = 0.5 * (bed.x[bed.a] + bed.x[bed.b]), 0.5 * (
        bed.y[bed.a] + bed.y[bed.b]
    )
    long = np.hypot(bed.x[bed.a] - bed.x[bed.b], bed.y[bed.a] - bed.y[bed.b])
    inner = in_square(middle_x, middle_y, square, inset)
    left = long[inner].sum() / (2.4 - 2 * inset) ** 2
    assert left == pytest.approx(LEFT_ON_A_UNIFORM_SQUARE[label], rel=0.03)


def test_the_removal_takes_what_the_blocks_of_the_graph_say(fovea_field: Any) -> None:
    """The graph of the fovea fixture as it stood before the removal of dead branches,
    held against a graph library: a vessel lies on a way from a drawn artery to a
    drawn vein exactly when it is in the block that holds the edge between one node
    for all arteries and one for all veins, as ``networkx.biconnected_components``
    finds it; of the others those went whose branch is at most the reach across, and
    those were left whose branch is wider. The vessels stand here in another order
    than when the field was built, and the same ones go."""
    networkx = pytest.importorskip(
        "networkx", reason="the graph library networkx is not installed"
    )
    build = fovea_field
    graph, drawn, removed = build.graph, build.drawn, build.removed.vessels
    reach = build.params["prune_reach"]
    stayed = len(graph.a) - len(build.ties.vessels)
    a = np.r_[graph.a[:stayed], removed["a"].to_numpy()]
    b = np.r_[graph.b[:stayed], removed["b"].to_numpy()]
    role = np.r_[graph.role[:stayed], removed["role"].to_numpy()]
    label = np.r_[graph.bed[:stayed], removed["bed"].to_numpy()]
    count = len(graph.x)
    not_drawn = ~np.isin(role, (KEPT, STEM))
    stays = not_drawn & (label == NERVE_FIBRE)
    may_go = not_drawn & ~stays
    drawn_node = np.arange(count) < len(drawn.x)
    vtype = np.zeros(count, dtype=np.int64)
    vtype[: len(drawn.x)] = drawn.vtype
    goes, found = places.dead_branches(
        count, a, b, may_go, stays, drawn_node, vtype, graph.x, graph.y, reach
    )
    assert len(removed) > 1000 and stays.sum() > 1000
    assert not goes[:stayed].any() and goes[stayed:].all()
    assert found["strands"] == build.removed.record["strands"]

    of_graph = np.flatnonzero(not_drawn)
    touched = ends_of(count, a, b, of_graph)
    source, sink = count, count + 1
    net = networkx.Graph()
    net.add_edges_from(zip(a[of_graph].tolist(), b[of_graph].tolist()))
    for end, vessel in ((source, ARTERY), (sink, VEIN)):
        on_tree = np.flatnonzero(touched & drawn_node & (vtype == vessel))
        net.add_edges_from((end, node) for node in on_tree.tolist())
    net.add_edge(source, sink)
    live = [
        block for block in networkx.biconnected_components(net) if {source, sink} <= block
    ]
    assert len(live) == 1
    in_live = np.zeros(count + 2, dtype=bool)
    in_live[list(live[0])] = True
    # two blocks share one node at most, so a vessel between two nodes of a block is
    # of that block
    on_a_way = not_drawn & in_live[a] & in_live[b]
    across = np.asarray(found["branch_mm"], dtype=float)
    assert np.array_equal(np.isnan(across) & not_drawn, on_a_way)
    assert np.array_equal(goes, may_go & ~on_a_way & (across <= reach))
    assert np.array_equal(np.asarray(found["left"]), may_go & ~on_a_way & (across > reach))
    assert on_a_way.sum() > 0.95 * not_drawn.sum() and (stays & ~on_a_way).any()


@pytest.mark.parametrize("fixture", FOVEA_UNDER_BOTH_RULES)
def test_the_places_of_a_field_keep_the_rules_of_their_pathways(
    fixture: str, request: pytest.FixtureRequest, disc_edge_field: Any
) -> None:
    """The places at which the beds of the fovea fixture meet its trees: none of the
    superficial bed in a sleeve, and all of them ports, none of a deeper bed; a place
    on a twig has 4 free steps, and 5 where the sleeve number of its node passes 8 um;
    a feeding and a draining row of twigs lie at least ``apart`` from each other
    unless one is the only one of its pathway; every landing lies farther than 0.10 mm
    from every draining place of the deep bed; a collecting venule is a chain of
    places a step apart, a little more where it swirls, whose lumen rises to its foot;
    and on the nerve head every pathway has the superficial kind alone."""
    build = request.getfixturevalue(fixture)
    p, plan, drawn, of_box = build.params, build.plan, build.drawn, build.fields
    standing = {
        label: build.beds[label].places for label in (SUPERFICIAL, INTERMEDIATE, DEEP)
    }

    first = standing[SUPERFICIAL]
    assert len(first.xy) > 1500 and np.asarray(first.port).all()
    assert not of_box.in_sleeve(first.xy[:, 0], first.xy[:, 1]).any()
    for label in (INTERMEDIATE, DEEP):
        assert len(standing[label].xy) > 500 and not np.asarray(standing[label].port).any()

    # the free steps of the tips that leave a node of a drawn vessel
    node = np.asarray(first.node)
    tips = first.tips[node[first.tips["place"].to_numpy()] >= 0]
    sleeve = drawn.sleeve[node[tips["place"].to_numpy()]]
    free = tips["free"].to_numpy()
    assert np.array_equal(free, np.where(sleeve > 8 * UM, 5, 4))
    assert np.array_equal(free, np.ceil((sleeve + p["vessel_band"]) / p["step"]) + 2)
    assert (free == 4).sum() > 900 and (free == 5).any()

    # feeding and draining rows of twigs
    x, y = columns(plan.table, "x", "y")
    rows: dict[int, list[tuple[int, bool]]] = {ARTERY: [], VEIN: []}
    for pathway in build.pathways.values():
        only = len(pathway.on_twig) == 1
        rows[pathway.vessel] += [(row, only) for row in pathway.on_twig]
    feeding, draining = (np.array([row for row, _ in rows[of]]) for of in (ARTERY, VEIN))
    assert len(feeding) > 200 and len(draining) > 200
    near = cKDTree(np.column_stack([x[draining], y[draining]])).query_ball_point(
        np.column_stack([x[feeding], y[feeding]]), p["apart"]
    )
    close = [(fed, drained) for fed, found in enumerate(near) for drained in found]
    assert all(rows[ARTERY][fed][1] or rows[VEIN][drained][1] for fed, drained in close)

    # landings, and the collecting venules
    deep = standing[DEEP]
    drains = deep.xy[np.asarray(deep.what) == DRAINING]
    landings = np.array(
        [place for unit in build.pathways.values() for place in unit.landings]
    )
    assert len(landings) > 100 and len(drains) > 100
    assert cKDTree(drains).query(deep.xy[landings])[0].min() > 0.10
    links = deep.links[deep.links["role"].to_numpy() == COLLECTING]
    half_lumen = 0.5 * build.lumen * p["v3"]
    venules = {name: unit for name, unit in build.pathways.items() if unit.begin >= 0}
    assert len(venules) > 50 and all(unit.vessel == VEIN for unit in venules.values())
    longest_step = 0.0
    for name, unit in venules.items():
        chain = np.arange(unit.begin, unit.foot + 1)
        own = links[
            (links["a"].to_numpy() >= unit.begin) & (links["a"].to_numpy() < unit.foot)
        ]
        assert np.array_equal(own["a"], chain[:-1]) and np.array_equal(own["b"], chain[1:])
        assert (own["pathway"] == name).all()
        if len(chain) > 1:
            longest_step = max(
                longest_step, np.hypot(*np.diff(deep.xy[chain], axis=0).T).max()
            )
            rising = np.linspace(p["collecting_begins"] * half_lumen, half_lumen, len(own))
            assert own["radius"].to_numpy() == pytest.approx(rising, rel=1e-12)
    # a step of 10 um along the venule, and what its swirl adds sideways
    assert (
        0.9 * p["step"] < longest_step <= p["step"] * math.hypot(1.0, 0.12 * math.pi) + 1e-9
    )

    # on the nerve head
    build = disc_edge_field
    x, y = columns(build.plan.table, "x", "y")
    disc, radius = build.plan.anat["disc"], build.plan.anat["disc_radius"]
    on_the_head = [
        unit
        for unit in build.pathways.values()
        if math.hypot(x[unit.terminal] - disc[0], y[unit.terminal] - disc[1]) < 1.02 * radius
    ]
    assert len(on_the_head) > 30 and all(unit.kind == "S" for unit in on_the_head)
    assert {unit.kind for unit in build.pathways.values()} > {"S"}


@pytest.mark.parametrize("fixture", FOVEA_UNDER_BOTH_RULES)
def test_the_sleeves_of_the_fovea_fixture_are_those_of_its_arteries(
    fixture: str, request: pytest.FixtureRequest
) -> None:
    """A node of a drawn artery of 20 um and more whose lower wall comes within 30 um
    of the sheet of the superficial bed, more than 150 um outside the declared outline,
    has a sleeve of its radius and 0.4 to 1.6 times the clearance of the eye. There is
    none on an artery of 12 um and less, on a twig of 15 um and less, on a vein and
    within 50 um of the outline. And a sleeve counts exactly where its number exceeds
    the radius by more than 2 um."""
    build = request.getfixturevalue(fixture)
    drawn, layers, of_box = build.drawn, build.layers, build.fields
    artery = drawn.vtype == ARTERY
    lumen = 2000.0 * drawn.radius
    sheet_below = layers.bed_depth(SUPERFICIAL, drawn.x, drawn.y) - (
        drawn.depth + drawn.radius
    )
    outside = of_box.outside(SUPERFICIAL, drawn.x, drawn.y)
    clearance = UM * layers.traits["free_zone"]

    whole = artery & (lumen >= 20.0) & (sheet_below <= 30 * UM) & (outside > 150 * UM)
    assert whole.sum() > 2000
    beyond_the_wall = drawn.sleeve[whole] - drawn.radius[whole]
    assert beyond_the_wall.min() >= 0.4 * clearance - 1e-12
    assert beyond_the_wall.max() <= 1.6 * clearance + 1e-12
    assert drawn.has_sleeve[whole].all()
    assert of_box.in_sleeve(drawn.x[whole], drawn.y[whole]).all()

    none = ~artery | (lumen <= 12.0) | (drawn.on_twig & (lumen <= 15.0)) | (outside < 50 * UM)
    assert (~artery).sum() > 5000 and (artery & none).sum() > 1000
    assert (drawn.sleeve[none] == 0).all() and not drawn.has_sleeve[none].any()
    assert np.array_equal(drawn.has_sleeve, drawn.sleeve > drawn.radius + 2 * UM)
    # a number that is too small to count is a number all the same
    assert (artery & (drawn.sleeve > 0) & ~drawn.has_sleeve).any()


def test_a_layer_model_of_ones_own_thins_the_bed_of_which_it_asks_nothing(
    capillary_eye: Eye, little_field: Any
) -> None:
    """A field is built on a layer model of the caller's own: a subclass that asks
    nothing of the deep bed inside a disc of 0.3 mm. The field is a valid network whose
    description names that model, and within 0.2 mm of the centre of the disc the deep
    bed has less than half of the length that it has there otherwise, while the
    superficial bed is what it was.

    The bed is thinned and not cleared: tips grow in from the rim of the disc, and
    the places of the pathways stand in it as before."""
    state, table = capillary_eye
    hole, side = LITTLE_FIELD

    class WithoutDeepBed(Layers):
        """The layer model of the eye, but for a disc in which it asks for no deep bed."""

        def bed_length(
            self, bed: int, x: np.ndarray | float, y: np.ndarray | float
        ) -> np.ndarray:
            length = super().bed_length(bed, x, y)
            if bed != DEEP:
                return length
            inside = np.hypot(np.asarray(x) - hole[0], np.asarray(y) - hole[1]) < 0.3
            return np.where(inside, 0.0, length)

    made = capillaries.network(
        state, table, hole, side, layers=WithoutDeepBed.of_state(state)
    )
    interchange.validate(*made)
    usual = little_field.result
    model = made[2]["parameters"]["layers"]["model"]
    assert (
        model.endswith("WithoutDeepBed")
        and model != usual[2]["parameters"]["layers"]["model"]
    )

    def length_by_bed(network: Any, within: tuple[float, float]) -> np.ndarray:
        """The mm of every bed whose pieces have their middle so far from the hole."""
        nodes, segments = network[0], network[1]
        x, y = columns(nodes, "x", "y")
        a, b, label = columns(segments, "a", "b", "bed")
        far = np.hypot(0.5 * (x[a] + x[b]) - hole[0], 0.5 * (y[a] + y[b]) - hole[1])
        there = (far >= within[0]) & (far < within[1])
        long = np.hypot(x[a] - x[b], y[a] - y[b])
        return np.bincount(label[there], weights=long[there], minlength=BETWEEN_BEDS + 1)

    inside, before = length_by_bed(made, (0.0, 0.2)), length_by_bed(usual, (0.0, 0.2))
    assert before[DEEP] > 2.0 and inside[DEEP] < 0.5 * before[DEEP]
    assert before[SUPERFICIAL] > 2.0
    assert inside[SUPERFICIAL] == pytest.approx(before[SUPERFICIAL], abs=1e-9)
    around = length_by_bed(made, (0.35, 0.5))[DEEP] / (math.pi * (0.5**2 - 0.35**2))
    assert around > 15.0


###########################################
# One field of the package, held as it is #
###########################################

# What two builds of the small field may differ in where numpy computes otherwise, as
# shares of its nodes and of its pieces: three times what the field with stems, which the
# fixture is by default, differs in on the machine of the reference with numpy's AVX-512
# code switched off (19 nodes of 37,536 and 22 pieces of 39,133 without a partner within
# 1e-9 mm; one of an eye of an earlier version of the growth engine differed in 1 and 3).
# Of the pieces with a partner, those with another lumen: three times
# the 15 of 38,910 that the field with stems had on a machine of the build on GitHub (6
# December 2026; 2 nodes and 8 pieces without a partner there), where the machine of the
# reference had 5 of 38,912; both are of that earlier eye and were not measured again. A strand that gathers other blood changes the lumen of
# every piece of it, so these pieces come by the strand, and the share that whole eyes
# gave (``ELSEWHERE``) is too small a number for a field of this size.
OTHERWISE = {
    "nodes_alone": 3 * 19 / 37_536,
    "pieces_alone": 3 * 22 / 39_133,
    "other_lumen": 3 * 15 / 38_910,
}


def test_a_field_is_the_same_but_for_a_few_capillaries_where_numpy_computes_otherwise(
    capillary_eye_file: Path,
    small_field: Any,
    tmp_path: Path,
) -> None:
    """The small field is built in a process whose numpy is told to leave its AVX-512
    code unused, which gives an exponential or a cosine another last digit. It has
    the same number of nodes and of pieces within one in a thousand; all but a few
    have a partner within 1e-9 mm; and a piece with a partner has its labels, and its
    lumen within 1e-12 mm but for a few whose strand gathers other blood.

    That process is handed the eye of this one: its growth state and its node table,
    as a file. So the test holds what one node table gives in two numerical
    environments, a few nodes of ten thousand. An eye that is grown in the other
    environment as well can have a node table with a node more or fewer (the geometry
    computes some functions with other instructions), and the beds about such a node
    differ in more: a few nodes of a thousand were measured, each within some
    hundredths of a millimetre of a partner (``python -m reference.other_environment``,
    run from ``tests``, measures it for an eye). No test holds that case.

    Skipped where the processor has no such instructions or numpy computes the same
    without them: there the test says nothing."""
    features = numpy_features_beyond_avx2()
    if not features:
        pytest.skip("numpy has no code beyond AVX2 that this processor runs")
    centre, side = SMALL_FIELD
    told = field_in_a_process(
        capillary_eye_file,
        centre,
        side,
        tmp_path / "otherwise",
        NPY_DISABLE_CPU_FEATURES=" ".join(features),
    )
    if told["environment"] == sources.environment():
        pytest.skip(f"numpy computes the same without {', '.join(features)}")
    theirs = interchange.load(tmp_path / "otherwise")
    ours = small_field.result
    count, pieces = len(ours[0]), len(ours[1])
    assert abs(len(theirs[0]) - count) <= 1e-3 * count
    assert abs(len(theirs[1]) - pieces) <= 1e-3 * pieces
    pairs = matched(ours[:2], theirs[:2])
    print(
        f"\nwithout a partner: {pairs['nodes_alone']} of {count} nodes and "
        f"{pairs['pieces_alone']} of {pieces} pieces; the farthest partner "
        f"{pairs['farthest']:.2e} mm away"
    )
    assert max(pairs["nodes_alone"]) <= OTHERWISE["nodes_alone"] * count
    assert max(pairs["pieces_alone"]) <= OTHERWISE["pieces_alone"] * pieces
    mine, other = ours[1].iloc[pairs["ours"]], theirs[1].iloc[pairs["theirs"]]
    for name in ("kind", "bed", "role", "pathway", "tree_segment"):
        assert np.array_equal(mine[name].to_numpy(), other[name].to_numpy()), name
    lumen = np.abs(mine["radius"].to_numpy() - other["radius"].to_numpy())
    print(f"{int((lumen > 1e-12).sum())} pieces with a partner have another lumen")
    assert (lumen > 1e-12).sum() <= OTHERWISE["other_lumen"] * pieces
    for name in ("seed", "field", "anat", "drawn"):
        assert theirs[2][name] == ours[2][name], name
    assert theirs[2]["parameters"]["fields"] == ours[2]["parameters"]["fields"]


def whole_of(network: Any) -> str:
    """The SHA-256 of what is whole in a network: of every piece, in the order of the
    files, the places of its two nodes rounded to 1 nm and its strand, role, bed and
    kind, as whole numbers of 64 bit with the low byte first."""
    nodes, segments = network[0], network[1]
    place = np.rint(interchange.NM_PER_MM * nodes[["x", "y", "depth"]].to_numpy())
    a, b = columns(segments, "a", "b")
    labels = segments[["strand", "role", "bed", "kind"]].to_numpy(dtype=np.int64)
    whole = np.hstack([place[a].astype(np.int64), place[b].astype(np.int64), labels])
    return hashlib.sha256(np.ascontiguousarray(whole, dtype="<i8").tobytes()).hexdigest()


def counted(network: Any) -> dict[str, Any]:
    """What a network holds in round numbers: its nodes, its pieces by role, the
    length of its pieces in space by bed (mm), and the mean radius of the lumen of
    the pieces of every role (um; 0 for a role without a piece)."""
    nodes, segments = network[0], network[1]
    place = nodes[["x", "y", "depth"]].to_numpy()
    a, b, radius, role, label = columns(segments, "a", "b", "radius", "role", "bed")
    long = np.sqrt(((place[a] - place[b]) ** 2).sum(axis=1))
    roles = len(interchange.ROLES)
    by_role = np.bincount(role, minlength=roles)
    lumen = np.bincount(role, weights=radius / UM, minlength=roles) / np.maximum(by_role, 1)
    return {
        "nodes": len(nodes),
        "pieces_by_role": by_role.tolist(),
        "length_by_bed_mm": np.bincount(label, weights=long, minlength=BETWEEN_BEDS + 1),
        "radius_by_role_um": lumen,
    }


def sampled(network: Any) -> np.ndarray:
    """A few pieces of a network, two of every role that it has: those at one third and
    at two thirds of the pieces of the role in the order of the files. One row each:
    x, y and depth of its first and of its second node (mm), the radius of its lumen
    (mm), and its role, bed and kind."""
    nodes, segments = network[0], network[1]
    place = nodes[["x", "y", "depth"]].to_numpy()
    a, b, radius, role, label, kind = columns(
        segments, "a", "b", "radius", "role", "bed", "kind"
    )
    chosen = []
    for of in np.unique(role):
        rows = np.flatnonzero(role == of)
        chosen += [rows[len(rows) // 3], rows[(2 * len(rows)) // 3]]
    at = np.array(chosen)
    return np.column_stack(
        [place[a[at]], place[b[at]], radius[at], role[at], label[at], kind[at]]
    )


# The eye on which the small field was pinned, as the SHA-256 of its node table: the
# columns x, y, z, radius and flow as 64-bit floats and parent, vtype and site as whole
# numbers of 64 bit, each with the low byte first. The geometry of an eye computes with
# the linear algebra of the machine, which the probe of ``sources.environment`` does
# not read: with another kernel of that library the node table has other last digits,
# and the beds on it a few capillaries more or fewer. With five kernels of one library
# the small field with stems had 37,302 to 37,315 nodes on the machine of the
# reference, and 37,313 on a machine of the build on GitHub, where numpy computes its
# exponential, cosine and sine as on the machine of the reference. That was on the eye that
# the seed gave before the template of the growth engine leaned round the fovea; of the eye
# as it is the field has 37,536 nodes, and the kernels were not compared again.
THE_EYE_OF_THE_SMALL_FIELD = (
    "de2ff0daca4c054e62576895ee15d01e12972d10fd59356b5d02bd12c4cfdab2"
)


# How far the length of a bed of the small field may lie from the pinned one whatever
# the size of the bed, in mm: three times the 0.092 mm by which the bed of the nerve
# fibre layer, 13 mm long in this field, moved with another kernel of the linear
# algebra. Half a per cent of so short a bed is less than one capillary.
A_BED_MAY_MOVE_MM = 3 * 0.092


def node_table_of(eye: Eye) -> str:
    """The SHA-256 of the node table of an eye, column by column."""
    nodes = eye[1]
    made = hashlib.sha256()
    for name in ("x", "y", "z", "radius", "flow"):
        made.update(np.ascontiguousarray(nodes[name].to_numpy(dtype="<f8")).tobytes())
    for name in ("parent", "vtype", "site"):
        made.update(np.ascontiguousarray(nodes[name].to_numpy(dtype="<i8")).tobytes())
    return made.hexdigest()


# The parameters of the beds whose defaults the pin of the small field guards and no
# other test where the data directory is empty: no test states what each of them
# does to a field.
THE_PIN_ALONE_GUARDS = (
    "seed_dev_tight",
    "second_dev_deg",
    "room",
    "gather_power",
    "widest_arterial",
    "density_lengths",
    "edge_shift",
    "edge_rough_lengths",
    "axis_av_reach",
    "axis_rim_from",
    "axis_rim_share",
    "axis_rim_lengths",
    "axis_radial_reach",
    "axis_vortex_reach",
)
# The small field of the eye of the fixtures as the package builds it, with every draw
# its own, under each of the two rules for what a network draws of the node table:
# measured where numpy computes as it did when the reference networks were made.
# ``whole`` is ``whole_of`` the field, the rest ``counted`` of it. To be measured again,
# and said to be, when the pattern is meant to change. Both were measured again on 27
# December 2026, when the template of the growth engine began to lean round the fovea and
# the eye of the seed became another.
THE_SMALL_FIELD: dict[str, dict[str, Any]] = {
    "small_field_of_every_row": {
        "whole": "baee0a8031c12f8ed332d85a1bd7076bc369bbc4ddee75a2338dcfa5f8601b11",
        "nodes": 39975,
        "pieces_by_role": [3507, 0, 1880, 1335, 831, 284, 324, 30627, 264, 288, 1155, 1249],
        "length_by_bed_mm": [14.2487396, 158.032392, 125.058533, 111.372047, 27.8241654],
        "radius_by_role_um": [
            9.86643019,
            0.0,
            3.94164699,
            4.57270646,
            5.91774475,
            6.8546902,
            8.41885228,
            3.11125907,
            3.05180795,
            2.98698525,
            3.26705429,
            3.22168684,
        ],
    },
    "small_field_with_stems": {
        "whole": "aee79882b7d0822ee1d85ecded48e60a3c0d219f446c3ec0b6dd632776afb8e5",
        "nodes": 37536,
        "pieces_by_role": [1352, 616, 1655, 937, 735, 242, 233, 30565, 264, 313, 1111, 1110],
        "length_by_bed_mm": [13.3307695, 140.0607, 125.376322, 103.332277, 24.2600111],
        "radius_by_role_um": [
            14.1720742,
            7.1489668,
            3.94812664,
            4.56167489,
            5.87321987,
            6.94268652,
            8.38685106,
            3.10868589,
            3.05180795,
            3.02969242,
            3.2638527,
            3.23032169,
        ],
    },
}
# ``sampled`` of these fields: two pieces of every role, the places of their nodes to a
# tenth of a nanometre and their lumens to a tenth of a femtometre.
PIECES_OF_THE_SMALL_FIELD = {
    "small_field_of_every_row": """
+0.5271660372 -1.0911096179 +0.0165725206 +0.5207955045 -1.0837782960 +0.0164378276 0.0103540054586 0 1 1
+1.1316143908 +0.6582383335 +0.0298194878 +1.1198331594 +0.6584991766 +0.0297173125 0.0190188174455 0 1 2
+0.3933464454 -1.2948184775 +0.1237283637 +0.4057239118 -1.2899685550 +0.1225250806 0.0039324663650 2 2 1
+1.0395185160 -1.1501422510 +0.1151030265 +1.0403977568 -1.1463202414 +0.1197797329 0.0039324663650 2 2 1
+0.1049242852 -1.5062267495 +0.1388587558 +0.1134914693 -1.5110531846 +0.1405964024 0.0045771329823 3 3 2
+0.7209724747 -1.3043455393 +0.0564976445 +0.7321934820 -1.3035609559 +0.0612388544 0.0045771329823 3 1 2
+0.3896599833 -1.3577244576 +0.1386556227 +0.3989405455 -1.3716133098 +0.1411434992 0.0050928662760 4 4 1
+1.0183965897 -0.8546027548 +0.1476867225 +1.0333171742 -0.8535981207 +0.1445302552 0.0050928662760 4 4 1
+0.1111131802 -0.4642594062 +0.0414396453 +0.1158852836 -0.4626666434 +0.0323451005 0.0056408329007 5 4 2
+0.8006047916 -1.1112603662 +0.0656492486 +0.8032010940 -1.1089270049 +0.0537174620 0.0056408329007 5 4 2
+0.1361874071 -0.7034545769 +0.1202387514 +0.1383239476 -0.6951909871 +0.1196355003 0.0085167623097 6 3 2
+0.6415136377 -0.2905266684 +0.1145798456 +0.6499265536 -0.2843927082 +0.1137701022 0.0093476659497 6 3 2
+0.4395666565 -0.1702564461 +0.0272117645 +0.4402068723 -0.1802028129 +0.0275504868 0.0028852540640 7 1 3
+1.1226067457 -1.0704728432 +0.1201418145 +1.1377273154 -1.0766699621 +0.1194579210 0.0035080867697 7 2 3
-0.1804122922 +0.2853151769 +0.0395182395 -0.1752080059 +0.2927387575 +0.0402509663 0.0031563870469 8 1 3
+0.1592477310 -0.2583344059 +0.0382650466 +0.1646450545 -0.2529925413 +0.0380224020 0.0026636164715 8 1 3
-0.0796834448 -0.5123916632 +0.0797793324 -0.0796136810 -0.5024237194 +0.0783928393 0.0030903716713 9 3 3
+0.1963784727 -0.4626348758 +0.0898886422 +0.1992833339 -0.4527229764 +0.0888899899 0.0027885127927 9 3 3
+1.3177036844 -1.2101752364 +0.0196827416 +1.3283771016 -1.2018362189 +0.0197130617 0.0029466056607 10 0 3
+1.5523060663 -0.0694551546 +0.0100000000 +1.5562991003 -0.0712104136 +0.0211888702 0.0035707954725 10 0 3
+0.2762604679 -1.1443710838 +0.1028389911 +0.2812531831 -1.1406071024 +0.0925168064 0.0034855267103 11 4 3
+0.9431732266 +0.2038200522 +0.0654005072 +0.9457886039 +0.1980511986 +0.0541175578 0.0031506274952 11 4 3
""",
    "small_field_with_stems": """
+0.5352721578 +0.6436250218 +0.0233456941 +0.5258809919 +0.6416302343 +0.0231546421 0.0140861631064 0 1 2
+1.1122149860 +0.1580763922 +0.0271188627 +1.1018792359 +0.1546604540 +0.0269595321 0.0158870967647 0 1 2
+0.5896409738 -1.2965484959 +0.0193046671 +0.5817509188 -1.2982497780 +0.0192813446 0.0054507028869 1 1 1
+1.2114345966 +0.3788105762 +0.0312898700 +1.2013977130 +0.3749740155 +0.0316206420 0.0112825441706 1 1 2
+0.2971361734 -0.5914024810 +0.1112227773 +0.2982370158 -0.5812240455 +0.1104867730 0.0039324663650 2 3 1
+0.9944728525 -0.7730709787 +0.1291029187 +1.0050988928 -0.7669046505 +0.1217696434 0.0041087764916 2 2 1
+0.5544547920 -0.5059877059 +0.1315834938 +0.5591747155 -0.5014702646 +0.1330485748 0.0045771329823 3 3 2
+1.2179295352 +0.1882487194 +0.1557853523 +1.2182899913 +0.1979351257 +0.1562616404 0.0045771329823 3 3 2
+0.4396189790 -1.1043924010 +0.1303589567 +0.4486324182 -1.0921012875 +0.1258974080 0.0050928662760 4 4 1
+1.0593025957 -0.7445387975 +0.0553061892 +1.0607316695 -0.7430116072 +0.0430956047 0.0070913327894 4 4 1
+0.4883080090 -0.6914159447 +0.0332589990 +0.4898993215 -0.6918850484 +0.0219496080 0.0056408329007 5 4 2
+1.1599955462 +0.3916574812 +0.0777139814 +1.1610366906 +0.3936260988 +0.0893860953 0.0093476659497 5 4 2
+0.6068948017 -0.4052533363 +0.1248773320 +0.6106022276 -0.3950810090 +0.1253120174 0.0081579630106 6 3 2
+1.1130201459 -0.8896203859 +0.1484981872 +1.1135283065 -0.8998663856 +0.1476193586 0.0087244882197 6 3 2
+0.4451717811 -0.8350019075 +0.1462971094 +0.4460229972 -0.8300388110 +0.1467180957 0.0033953640793 7 3 3
+1.1272963141 -0.6692459316 +0.1088219507 +1.1329271700 -0.6616867427 +0.1068446414 0.0031400898274 7 2 3
-0.1804122922 +0.2853151769 +0.0395182395 -0.1752080059 +0.2927387575 +0.0402509663 0.0031563870469 8 1 3
+0.1592477310 -0.2583344059 +0.0382650466 +0.1646450545 -0.2529925413 +0.0380224020 0.0026636164715 8 1 3
-0.2686862427 -0.3092056723 +0.0445466984 -0.2597242932 -0.3139280289 +0.0438225036 0.0026992171055 9 2 3
+0.1339471561 -0.4716018618 +0.0843371153 +0.1425095478 -0.4667677627 +0.0838462785 0.0024282935203 9 3 3
+1.3093717457 -0.1763990516 +0.0100000000 +1.3210644397 -0.1752949794 +0.0100000000 0.0032669425617 10 0 3
+1.5594977924 -1.4042116364 +0.0200085273 +1.5708789342 -1.3996116944 +0.0200446396 0.0030590497421 10 0 3
+0.1144850358 -0.6542572355 +0.0554724414 +0.1144850358 -0.6542572355 +0.0658922813 0.0034668192794 11 4 3
+0.9242078423 -1.0616852013 +0.0562508805 +0.9242078423 -1.0616852013 +0.0675224433 0.0031827366268 11 4 3
""",
}


@pytest.mark.parametrize("fixture", tuple(THE_SMALL_FIELD))
def test_the_small_field_is_the_field_that_is_pinned(
    fixture: str, request: pytest.FixtureRequest, capillary_fields: FieldsOfAnEye
) -> None:
    """The small field is held as it is under either rule for what a network draws, so
    that a change of the pattern is seen where the reference test cannot see it: in the
    draws that the package makes by itself, the traits of the eye, the kinds of its
    pathways, its crossings, the courses and the waviness, the bed of the nerve fibre
    layer, and its stems. The small fixture, which is built with the defaults, is the
    one of the two that is pinned for the rule in force.

    Everywhere: its nodes, its pieces by role, its length by bed and the mean lumen of
    every role are the pinned ones within what another numerical library moves, and
    of the stored pieces, two of every role, all but one at most are in it, the places
    of their nodes within 1e-9 mm and their lumen within 1e-12 mm, with their labels.
    Where numpy computes as it did when the numbers were taken and the eye that is
    grown here is the eye of that machine in every digit of its node table
    (``THE_EYE_OF_THE_SMALL_FIELD``), every count is the pinned one, lengths and lumens
    are the pinned ones to their last stored digit, and so is the hash of what is whole
    in the field. On another machine the geometry can give the node table other last
    digits though numpy computes the same, and the field is then held as everywhere.

    For the defaults of fourteen parameters of the beds this test is the one guard
    where the data directory is empty: no test states what each of them does to a
    field, and a default of one that is moved shows here and nowhere else. They are
    ``seed_dev_tight``, ``second_dev_deg``, ``room``, ``gather_power``,
    ``widest_arterial``, ``density_lengths``, ``edge_shift``, ``edge_rough_lengths``,
    ``axis_av_reach``, ``axis_rim_from``, ``axis_rim_share``, ``axis_rim_lengths``,
    ``axis_radial_reach`` and ``axis_vortex_reach``. Whoever sets one of them anew
    measures the pin again and says so."""
    for name in THE_PIN_ALONE_GUARDS:
        assert name in bed_params.PARAMS, name
    build = request.getfixturevalue(fixture)
    in_force = capillary_fields.in_force() == build.params["stems"]
    assert (request.getfixturevalue("small_field") is build) == in_force
    made = build.result
    nodes, segments = made[0], made[1]
    pinned, found = THE_SMALL_FIELD[fixture], counted(made)
    by_role = np.array(pinned["pieces_by_role"])
    assert found["nodes"] == pytest.approx(pinned["nodes"], rel=2e-3)
    moved = np.abs(np.array(found["pieces_by_role"]) - by_role)
    assert (moved <= np.maximum(5, 0.01 * by_role)).all()
    assert found["length_by_bed_mm"] == pytest.approx(
        pinned["length_by_bed_mm"], rel=5e-3, abs=A_BED_MAY_MOVE_MM
    )
    assert found["radius_by_role_um"] == pytest.approx(pinned["radius_by_role_um"], rel=2e-3)

    lines = PIECES_OF_THE_SMALL_FIELD[fixture].strip().splitlines()
    stored = np.array([line.split() for line in lines], dtype=float)
    assert len(stored) == 2 * np.count_nonzero(by_role)
    assert np.array_equal(np.unique(stored[:, 7]), np.flatnonzero(by_role))
    tree = cKDTree(nodes[["x", "y", "depth"]].to_numpy())
    (far_a, node_a), (far_b, node_b) = tree.query(stored[:, :3]), tree.query(stored[:, 3:6])
    a, b, radius, role, label, kind = columns(
        segments, "a", "b", "radius", "role", "bed", "kind"
    )
    in_order = a * len(nodes) + b
    assert (np.diff(in_order) > 0).all()
    at = np.minimum(np.searchsorted(in_order, node_a * len(nodes) + node_b), len(a) - 1)
    there = (in_order[at] == node_a * len(nodes) + node_b) & (
        np.maximum(far_a, far_b) <= 1.1e-9
    )
    there &= np.abs(radius[at] - stored[:, 6]) <= 1.1e-12
    for labels, column in ((role, 7), (label, 8), (kind, 9)):
        there &= labels[at] == stored[:, column]
    assert there.sum() >= len(stored) - 1

    eye = node_table_of(capillary_fields.eye)
    print(f"\nnumpy computes as {sources.environment()[:16]}, the node table is {eye[:16]}")
    if sources.in_reference_environment() and eye == THE_EYE_OF_THE_SMALL_FIELD:
        assert there.all() and np.array_equal(sampled(made)[:, 7:], stored[:, 7:])
        assert found["nodes"] == pinned["nodes"] and found["pieces_by_role"] == list(by_role)
        for name in ("length_by_bed_mm", "radius_by_role_um"):
            assert found[name] == pytest.approx(pinned[name], rel=1e-8), name
        assert whole_of(made) == pinned["whole"]
