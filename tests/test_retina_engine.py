"""Invariants of the growth engine, checked at several stages of development.

The engine (``vivarium_eye_vessels.retina.plexus`` and ``.geometry``) is used through
its interface only: ``init_state``, ``step``, the state entries that the package
docstring lists, and ``vessel_nodes``. What is asserted here has to hold for any
version of the engine, so no number below is a property of one. A coarse plexus keeps
the runs short.
"""

import subprocess
import sys
from dataclasses import dataclass
from typing import Dict, List

import numpy as np
import pandas as pd
import pytest
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    VESSEL_TYPES,
    geometry,
    network,
    plexus,
)

# mm between tissue sites: about a quarter of the sites of the default plexus
COARSE_PLEXUS = {"h": 0.4, "h_macula": 0.3, "h_coarse": 1.0}
assert set(COARSE_PLEXUS) <= set(plexus.PARAMS), "the engine no longer has these parameters"
SEED = 11
STEPS_BETWEEN_STAGES = 8


@dataclass
class Stage:
    """The interface entries of a growth state, copied at one moment of development."""

    step: int
    time_days: float
    done: bool
    root: Dict[int, int]
    par: Dict[int, np.ndarray]
    flow: Dict[int, np.ndarray]
    attached: Dict[int, np.ndarray]
    nodes: pd.DataFrame


def record(state: dict) -> Stage:
    trees = state["trees"]
    return Stage(
        step=state["step"],
        time_days=state["time_days"],
        done=state["done"],
        root={vessel_type: trees[vessel_type].root for vessel_type in VESSEL_TYPES},
        par={vessel_type: trees[vessel_type].par.copy() for vessel_type in VESSEL_TYPES},
        flow={vessel_type: trees[vessel_type].flow.copy() for vessel_type in VESSEL_TYPES},
        attached={
            vessel_type: trees[vessel_type].attached.copy() for vessel_type in VESSEL_TYPES
        },
        nodes=geometry.vessel_nodes(state),
    )


@pytest.fixture(scope="module")
def stages() -> List[Stage]:
    """One eye recorded every few steps from the first vessels to the finished network."""
    state = plexus.init_state(SEED, COARSE_PLEXUS)
    recorded = []
    while plexus.step(state):
        if state["step"] % STEPS_BETWEEN_STAGES == 0:
            recorded.append(record(state))
    recorded.append(record(state))
    assert len(recorded) >= 4
    return recorded


def own_demand(par: np.ndarray, flow: np.ndarray) -> np.ndarray:
    """What every site asks for itself: its flow less what it passes on to its children."""
    has_parent = par >= 0
    passed_on = np.bincount(par[has_parent], weights=flow[has_parent], minlength=len(par))
    return flow - passed_on


def reaches(parent: np.ndarray) -> np.ndarray:
    """Where each entry ends up by following ``parent`` (entries below 0 stay put)."""
    ancestor = np.where(parent >= 0, parent, np.arange(len(parent)))
    for _ in range(int(np.ceil(np.log2(max(len(parent), 2)))) + 1):
        ancestor = ancestor[ancestor]
    return ancestor


def same_type_crossings(nodes: pd.DataFrame) -> int:
    """Pairs of segments of one vessel type that properly cross without sharing a node."""
    table = network.segments(nodes)
    crossings = 0
    for vessel_type in VESSEL_TYPES:
        of_type = table[table["vtype"] == vessel_type]
        if len(of_type) < 2:
            continue
        start = of_type[["x0", "y0"]].to_numpy()
        along = of_type[["x1", "y1"]].to_numpy() - start
        reach = float(of_type["length"].max()) + 1e-9
        pairs = cKDTree(start + along / 2).query_pairs(reach, output_type="ndarray")
        i, j = pairs[:, 0], pairs[:, 1]
        node, parent = of_type["node"].to_numpy(), of_type["parent"].to_numpy()
        apart = (node[i] != parent[j]) & (node[j] != parent[i]) & (parent[i] != parent[j])
        i, j = i[apart], j[apart]

        def cross(u: np.ndarray, v: np.ndarray) -> np.ndarray:
            return u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]

        denominator = cross(along[i], along[j])
        skew = np.abs(denominator) > 1e-15
        safe = np.where(skew, denominator, 1.0)
        offset = start[j] - start[i]
        t = cross(offset, along[j]) / safe
        u = cross(offset, along[i]) / safe
        inside = (t > 1e-9) & (t < 1 - 1e-9) & (u > 1e-9) & (u < 1 - 1e-9)
        crossings += int((skew & inside).sum())
    return crossings


def test_the_checks_notice_what_they_look_for() -> None:
    crossed = pd.DataFrame(
        {
            "x": [0.0, 1.0, 0.0, 1.0],
            "y": [0.0, 1.0, 1.0, 0.0],
            "z": 0.0,
            "parent": [-1, 0, -1, 2],
            "radius": 0.02,
            "vtype": ARTERY,
        }
    )
    assert same_type_crossings(crossed) == 1
    # an artery may cross a vein
    assert same_type_crossings(crossed.assign(vtype=[ARTERY, ARTERY, VEIN, VEIN])) == 0

    perfusing_each_other = np.array([-1, 0, 3, 2])
    assert (reaches(perfusing_each_other)[[2, 3]] != 0).all()
    assert (reaches(np.array([-1, 0, 1, 2])) == 0).all()

    # a site that carries less than its children pass to it
    assert own_demand(np.array([-1, 0, 0]), np.array([1.0, 2.0, 3.0]))[0] < 0


def test_each_tree_is_a_forest_without_cycles(stages: List[Stage]) -> None:
    for stage in stages:
        for vessel_type in VESSEL_TYPES:
            par, attached = stage.par[vessel_type], stage.attached[vessel_type]
            root = stage.root[vessel_type]
            assert attached[root] and par[root] == -1
            assert (par[~attached] == -1).all()
            others = attached.copy()
            others[root] = False
            assert (par[others] >= 0).all()
            assert attached[par[others]].all()
            # a cycle would keep its sites from ever reaching the root
            assert (reaches(par)[attached] == root).all()


def test_flow_is_the_demand_of_the_perfused_sites(stages: List[Stage]) -> None:
    for stage in stages:
        demand = {}
        for vessel_type in VESSEL_TYPES:
            flow, attached = stage.flow[vessel_type], stage.attached[vessel_type]
            demand[vessel_type] = own_demand(stage.par[vessel_type], flow)
            assert (flow[~attached] == 0).all()
            assert (demand[vessel_type][attached] > -1e-9).all()
            assert flow[stage.root[vessel_type]] == pytest.approx(
                demand[vessel_type][attached].sum()
            )
        if stage.done:
            # closing development, the engine may take venous channels that run along
            # an arteriole out of the venous tree: their flow no longer counts
            continue
        both = stage.attached[ARTERY] & stage.attached[VEIN]
        assert both.any()
        np.testing.assert_allclose(demand[ARTERY][both], demand[VEIN][both], atol=1e-9)


def test_perfused_sites_stay_perfused(stages: List[Stage]) -> None:
    for vessel_type in VESSEL_TYPES:
        for earlier, later in zip(stages, stages[1:]):
            assert later.attached[vessel_type][earlier.attached[vessel_type]].all()
        first, last = stages[0].attached[vessel_type], stages[-1].attached[vessel_type]
        assert last.sum() > first.sum()
        assert last.mean() > 0.9  # the whole retina is vascularized in the end


def test_development_ends_once_and_time_follows_the_steps(stages: List[Stage]) -> None:
    assert [stage.done for stage in stages] == [False] * (len(stages) - 1) + [True]
    params = {**plexus.PARAMS, **COARSE_PLEXUS}
    days_per_step = params["dt"] / params["front_speed_mm_per_day"]
    for stage in stages:
        assert stage.time_days == pytest.approx(stage.step * days_per_step)

    state = plexus.init_state(SEED, COARSE_PLEXUS)
    assert state["step"] == 0 and state["time_days"] == 0 and not state["done"]
    steps = 0
    while plexus.step(state):
        steps += 1
    assert state["done"] and state["step"] == steps + 1 == stages[-1].step
    assert plexus.step(state) is False  # a finished eye stays as it is
    assert state["step"] == stages[-1].step
    pd.testing.assert_frame_equal(geometry.vessel_nodes(state), stages[-1].nodes)


def test_vessel_tables_are_valid_at_every_stage(stages: List[Stage]) -> None:
    for stage in stages:
        nodes = stage.nodes
        assert set(network.NODE_DTYPES) <= set(nodes.columns)
        assert nodes.index.is_unique and len(nodes) > 0
        assert set(nodes["vtype"]) <= set(VESSEL_TYPES)
        assert (nodes["radius"] > 0).all()

        # every node but the roots has a parent, in its own tree, that leads to a root
        parent = nodes["parent"].to_numpy()
        has_parent = parent >= 0
        row_of_parent = nodes.index.get_indexer(parent[has_parent])
        assert (row_of_parent >= 0).all()
        vessel_type = nodes["vtype"].to_numpy()
        assert (vessel_type[row_of_parent] == vessel_type[has_parent]).all()
        parent_row = np.full(len(nodes), -1)
        parent_row[has_parent] = row_of_parent
        assert (parent[reaches(parent_row)] == -1).all()
        for kind in set(vessel_type):
            assert ((vessel_type == kind) & ~has_parent).any()

        radius = nodes["radius"].to_numpy()
        assert (radius[has_parent] <= radius[row_of_parent] * (1 + 1e-9)).all()
        assert same_type_crossings(nodes) == 0

        # nodes at tissue sites carry the flow of their tree there
        for kind in VESSEL_TYPES:
            at_site = nodes[(nodes["vtype"] == kind) & (nodes["site"] >= 0)]
            assert at_site["site"].is_unique
            np.testing.assert_allclose(
                at_site["flow"].to_numpy(), stage.flow[kind][at_site["site"].to_numpy()]
            )


@pytest.mark.parametrize("seed", [SEED, 5])
def test_a_vessel_table_can_be_had_at_any_step_from_the_start(seed: int) -> None:
    """Also while a tree is its root alone: before anything has grown and, for seed 5
    with this plexus, again at step 2, after vessels had been drawn."""
    state = plexus.init_state(seed, COARSE_PLEXUS)
    segments = []
    for step in range(13):
        if step:
            plexus.step(state)
        nodes = geometry.vessel_nodes(state)
        assert set(network.NODE_DTYPES) <= set(nodes.columns)
        assert set(nodes["vtype"]) <= set(VESSEL_TYPES)
        # the root of each system is a row of the table, whether or not a vessel leaves it
        without_parent = nodes[nodes["parent"] < 0]
        assert sorted(zip(without_parent["vtype"], without_parent["site"])) == [
            (vessel_type, state["trees"][vessel_type].root) for vessel_type in VESSEL_TYPES
        ]
        segments.append(len(network.segments(nodes)))
    assert segments[0] == 0 < segments[-1]


def test_vessels_grow_into_two_trees(stages: List[Stage]) -> None:
    final = stages[-1].nodes
    assert set(final["vtype"]) == set(VESSEL_TYPES)
    assert len(final) > len(stages[0].nodes)
    assert network.summary(final)["branch_points"] > 0


def test_a_seed_is_an_eye(stages: List[Stage]) -> None:
    again = network.generate(SEED, COARSE_PLEXUS)
    pd.testing.assert_frame_equal(again, stages[-1].nodes)
    assert again.attrs["anat"] == stages[-1].nodes.attrs["anat"]

    other = network.generate(SEED + 1, COARSE_PLEXUS)
    assert other.attrs["anat"]["disc"] != again.attrs["anat"]["disc"]
    assert len(other) != len(again) or not np.allclose(other["x"], again["x"])


def test_the_engine_needs_no_simulation_framework() -> None:
    """Eyes can be generated without Vivarium, which also changes numpy's error handling."""
    script = (
        "import sys, numpy;"
        "from vivarium_eye_vessels.retina import geometry, network, plexus;"
        "assert 'vivarium' not in sys.modules, 'the engine imported vivarium';"
        "assert numpy.geterr()['under'] == 'ignore'"
    )
    subprocess.run([sys.executable, "-c", script], check=True)
