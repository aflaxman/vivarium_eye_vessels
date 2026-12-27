"""Invariants of the growth engine, checked at several stages of development.

The engine (``vivarium_eye_vessels.retina.plexus`` and ``.geometry``) is used through
its interface only: ``init_state``, ``step``, ``eye_anatomy``, ``site_demand``, the
state entries that the package docstring lists, and ``vessel_nodes``. What is asserted
here has to hold for any version of the engine, so no number below is a property of
one, but for those of five tests: ``test_the_eye_of_a_seed_is_the_eye_it_was`` holds one
eye of the engine as it is, so that a change which was not meant to alter the eyes is
seen to have altered them, ``test_earlier_numbers_grow_the_earlier_eye`` one of the
engine with earlier numbers, and the three of the template round the fovea state the rule
of this version, for which two of them call ``plexus._direction_field``. A coarse plexus
keeps the runs short.
"""

import copy
import subprocess
import sys
from dataclasses import dataclass
from typing import Any, Dict, List

import numpy as np
import pandas as pd
import pytest
from reference import sources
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
STEPS_BETWEEN_STAGES = 30
# The eye of SEED on the coarse plexus, as this version of the engine grows it: its
# planned avascular zone in four directions (radians; mm), the centres of its disc and
# of its cup (mm), its tissue and its two trees when development has ended (the sum of
# the parent sites of a tree stands for the tree), and its finished network.
ZONE_DIRECTIONS = (0.0, np.pi / 4, np.pi / 2, 2.0)
THE_EYE_OF_THE_SEED = dict(
    zone_radius=(0.302153270622157, 0.356325310165337, 0.312230075177069, 0.335832858874444),
    disc=(4.709573974830891, 0.853534360480590),
    cup_center=(4.421513446201420, 0.821511072192223),
    tissue_sites=3359,
    steps=200,
    sum_of_parents={ARTERY: 5537470, VEIN: 5542577},
    arterial_flow_at_the_root=559.068649514220,
    branch_points=2724,
    terminals=2769,
    nodes=40326,
    vessel_length_mm=2793.13949050,
)
# The same with the numbers that the engine had before its template round the fovea leaned and
# its watersheds moved together (``reference.sources.GROWTH_PARAMETERS``).
THE_EYE_BEFORE = dict(
    steps=201,
    sum_of_parents={ARTERY: 5567835, VEIN: 5513037},
    arterial_flow_at_the_root=559.068649514220,
    branch_points=2750,
    terminals=2780,
    nodes=40173,
    vessel_length_mm=2789.64384057,
)
# The same seed with the defaults of the engine, which is the eye that the session grows
# once (conftest.py): rules that seldom act on a coarse plexus act on this one.
THE_DEFAULT_EYE_OF_THE_SEED = dict(
    steps=217,
    branch_points=3499,
    terminals=3536,
    nodes=60603,
    vessel_length_mm=3394.31386375,
)
# eyes of the coarse plexus in which, when development closes, a venous vessel lies in
# the plexus edge of an arterial vessel and cannot leave it: a prescribed vessel of the
# nerve head in the first, a vessel that was grown in the second
SHARED_EDGE_SEEDS = (204, 68)
# twenty eyes that are grown to the end on the coarse plexus, to see that what the engine
# says of an eye before it has grown holds for the grown eye; the last two seeds do not
# fit a signed number of 64 bits
GROWN_SEEDS = (*range(18), 2**63, 10**30)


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


@dataclass
class Growth:
    """One eye: what it was before its first step, at stages on the way and at the
    end, and the finished growth state itself."""

    start: Stage
    stages: List[Stage]
    state: dict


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
def growth() -> Growth:
    """One eye recorded every few steps from its start to the finished network."""
    state = plexus.init_state(SEED, COARSE_PLEXUS)
    start = record(state)
    recorded = []
    while plexus.step(state):
        if state["step"] % STEPS_BETWEEN_STAGES == 0:
            recorded.append(record(state))
    recorded.append(record(state))
    assert len(recorded) >= 4
    return Growth(start, recorded, state)


@pytest.fixture(scope="module")
def stages(growth: Growth) -> List[Stage]:
    return growth.stages


@dataclass
class GrownEye:
    """One eye: its anatomy as it was drawn alone, before anything else of the eye was
    made, the demand of its tissue before its first step, and its finished state."""

    anatomy: dict
    demand_at_the_start: np.ndarray
    state: dict


@pytest.fixture(scope="module")
def grown_eyes() -> Dict[int, GrownEye]:
    """The eyes of ``GROWN_SEEDS`` by their seeds, each grown to the end."""
    eyes = {}
    for seed in GROWN_SEEDS:
        anatomy = plexus.eye_anatomy(seed, COARSE_PLEXUS)
        state = plexus.init_state(seed, COARSE_PLEXUS)
        demand = plexus.site_demand(state)
        while plexus.step(state):
            pass
        eyes[seed] = GrownEye(anatomy, demand, state)
    return eyes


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


def from_disc(state: dict) -> np.ndarray:
    """Distance of every tissue site from the centre of the optic disc, mm."""
    return np.hypot(*(state["pts"] - state["anat"]["disc"]).T)


def differences(found: Any, expected: Any, where: str = "anatomy") -> List[str]:
    """The places in which ``found`` is not ``expected``, entry for entry: a value of
    another type, a dict with other keys or with its keys in another order, a list of
    another length, an array of another type or shape, another number. Numbers are
    compared to the last bit."""
    if type(found) is not type(expected):
        return [where]
    if isinstance(expected, dict):
        if list(found) != list(expected):
            return [where]
        return [
            place
            for key in expected
            for place in differences(found[key], expected[key], f"{where}[{key!r}]")
        ]
    if isinstance(expected, (list, tuple)):
        if len(found) != len(expected):
            return [where]
        return [
            place
            for number, (one, other) in enumerate(zip(found, expected))
            for place in differences(one, other, f"{where}[{number}]")
        ]
    if isinstance(expected, np.ndarray):
        same = found.dtype == expected.dtype and np.array_equal(found, expected)
        return [] if same else [where]
    return [] if found == expected else [where]


def generator_of_numpy() -> tuple:
    """The state of the random numbers that numpy keeps for the whole process."""
    name, key, *rest = np.random.get_state()
    return (name, key.tobytes(), *rest)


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

    # two anatomies are found to differ where they do and nowhere else: by the last bit
    # of a number, by one value more, by the type of an entry or the order of the entries
    anatomy = {
        "disc": np.array([4.5, 0.5]),
        "eye": {"caliber": 1.1, "faz_radius": 0.42},
        "rays": {ARTERY: [{"angle": 90.0, "start": ("along", 0, 0.5)}], VEIN: []},
    }
    assert differences(copy.deepcopy(anatomy), anatomy) == []
    altered = copy.deepcopy(anatomy)
    altered["disc"][1] = np.nextafter(0.5, 1.0)
    altered["rays"][ARTERY][0]["start"] = ("along", 0, float(np.nextafter(0.5, 1.0)))
    altered["rays"][VEIN].append({})
    assert differences(altered, anatomy) == [
        "anatomy['disc']",
        f"anatomy['rays'][{ARTERY}][0]['start'][2]",
        f"anatomy['rays'][{VEIN}]",
    ]
    as_list = {**anatomy, "disc": [4.5, 0.5]}
    assert differences(as_list, anatomy) == ["anatomy['disc']"]
    single_precision = {**anatomy, "disc": anatomy["disc"].astype(np.float32)}
    assert np.array_equal(single_precision["disc"], anatomy["disc"])
    assert differences(single_precision, anatomy) == ["anatomy['disc']"]
    in_another_order = {name: anatomy[name] for name in reversed(anatomy)}
    assert differences(in_another_order, anatomy) == ["anatomy"]

    # a draw from the random numbers that numpy keeps for the process is seen
    kept = np.random.get_state()
    before = generator_of_numpy()
    np.random.random()
    assert generator_of_numpy() != before
    np.random.set_state(kept)
    assert generator_of_numpy() == before


def test_each_tree_is_a_forest_without_cycles(growth: Growth) -> None:
    for stage in [growth.start, *growth.stages]:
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


def test_an_eye_starts_with_the_vessels_of_its_nerve_head(growth: Growth) -> None:
    """Before the first step each system has its central vessel and branches on the
    optic disc. They carry what the nerve head itself asks for, a hundredth of what
    the grown trees will carry, and the retina has no vessel."""
    state, start, end = growth.state, growth.start, growth.stages[-1]
    distance, disc_radius = from_disc(state), state["anat"]["disc_radius"]
    assert start.step == 0 and start.time_days == 0 and not start.done
    for vessel_type in VESSEL_TYPES:
        attached, root = start.attached[vessel_type], start.root[vessel_type]
        assert attached.sum() > 10
        assert (distance[attached] <= disc_radius).all()
        flow = start.flow[vessel_type]
        assert 0 < flow[root] < 0.02 * end.flow[vessel_type][root]
        assert flow[root] == pytest.approx(
            own_demand(start.par[vessel_type], flow)[attached].sum()
        )
        # the branches reach the rim of the disc on its nasal and on its temporal side
        offset = state["pts"][attached, 0] - state["anat"]["disc"][0]
        assert offset.min() < -0.5 * disc_radius and offset.max() > 0.5 * disc_radius
    assert start.root[ARTERY] != start.root[VEIN]
    drawn = network.segments(start.nodes)
    assert set(drawn["vtype"]) == set(VESSEL_TYPES)
    ends = drawn[["x1", "y1"]].to_numpy() - state["anat"]["disc"]
    assert (np.hypot(*ends.T) <= disc_radius).all()


@pytest.mark.parametrize("seed", [SEED, 5, 12])
def test_the_central_vessels_surface_beside_the_cup_of_the_nerve_head(seed: int) -> None:
    """The cup is the pit of the nerve head, temporal of its centre; the central artery
    and vein come up side by side on its nasal wall."""
    state = plexus.init_state(seed, COARSE_PLEXUS)
    anatomy, sites = state["anat"], state["pts"]
    disc, disc_radius = anatomy["disc"], anatomy["disc_radius"]
    cup_radius = anatomy["cup_radius"]
    assert 0.3 * disc_radius < cup_radius < 0.8 * disc_radius
    roots = np.array(
        [sites[state["trees"][vessel_type].root] for vessel_type in VESSEL_TYPES]
    )
    assert (np.hypot(*(roots - disc).T) < disc_radius).all()
    assert np.hypot(*(roots[0] - roots[1])) < 0.5 * disc_radius
    between = roots.mean(axis=0)
    assert between[0] > disc[0], "the vessels surface nasal of the centre of the disc"
    assert anatomy["eye"]["vessel_origin_nasal_rel"] > 0
    assert anatomy["eye"]["cup_rel"] == pytest.approx(cup_radius / disc_radius)
    # the centre of the cup lies on the disc, temporal of its centre, and the vessels
    # come up nasal of it, not in the middle of the pit
    cup = anatomy["cup_center"]
    assert cup.shape == (2,) and cup[0] < disc[0]
    assert np.hypot(*(cup - disc)) < 0.5 * disc_radius
    assert between[0] > cup[0] and np.hypot(*(between - cup)) > 0.5 * cup_radius


@pytest.mark.parametrize("seed", [SEED, 5, 12])
def test_no_tissue_lies_in_the_planned_avascular_zone(seed: int) -> None:
    """The outline that the engine gives to code outside it is the one it builds the
    eye with: no tissue site lies inside it, the tissue begins at it, and it is the
    zone of the eye's traits, a little elongated and lobed."""
    state = plexus.init_state(seed, COARSE_PLEXUS)
    anatomy, sites = state["anat"], state["pts"]
    from_fovea = np.hypot(sites[:, 0], sites[:, 1])
    outline = plexus.avascular_zone_radius(anatomy, np.arctan2(sites[:, 1], sites[:, 0]))
    assert (from_fovea >= outline).all()
    assert (from_fovea < 1.5 * outline).sum() >= 5

    around = np.deg2rad(np.arange(360.0))
    radius = plexus.avascular_zone_radius(anatomy, around)
    eye = anatomy["eye"]
    assert radius.shape == (360,) and (radius > 0).all()
    assert radius.mean() == pytest.approx(eye["faz_radius"])
    assert radius.max() > radius.min()
    # its second harmonic is the elongation of the eye, whatever its direction
    second = np.hypot(
        (radius * np.cos(2 * around)).mean(), (radius * np.sin(2 * around)).mean()
    )
    assert 2 * second == pytest.approx(eye["faz_oval"] * eye["faz_radius"])
    # one direction is a number, and a full turn on is the same direction
    assert float(plexus.avascular_zone_radius(anatomy, 0.3)) == pytest.approx(
        float(plexus.avascular_zone_radius(anatomy, 0.3 + 2 * np.pi))
    )
    assert plexus.avascular_zone_radius(anatomy, 0.0) == pytest.approx(radius[0])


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
        both = stage.attached[ARTERY] & stage.attached[VEIN]
        assert both.any()
        np.testing.assert_allclose(demand[ARTERY][both], demand[VEIN][both], atol=1e-9)


def pressures_of_development(state: dict) -> np.ndarray:
    """The venous pressures that a step of development gives the trees as they are:
    one more update under the resistances of :func:`plexus.step`, on a copy. This
    reads the engine beyond its interface, as the test of its closing step has to."""
    params, mesh, trees = state["params"], state["mesh"], state["trees"]
    vein = copy.deepcopy(trees[VEIN])
    resistance = plexus._avoidance(
        trees[ARTERY].flow, mesh["nbr"], params, params["beta_share"], state["relief"]
    ) * plexus._couple_lanes(
        trees[ARTERY].flow, vein.flow, mesh["nbr"], params, state["couple"]
    )
    plexus._update(vein, mesh, resistance, params)
    return vein.pressure


@pytest.mark.parametrize("seed", SHARED_EDGE_SEEDS)
def test_a_vessel_that_cannot_leave_a_shared_edge_keeps_what_it_drains(seed: int) -> None:
    """Closing development, a venous vessel in the plexus edge of an arterial vessel
    leaves it if it can. One that cannot stays and is counted: nothing is taken out of
    the venous tree, and its pressures are those of the rules of development."""
    state = plexus.run(seed, COARSE_PLEXUS)
    assert state["shared_edges_left"] >= 1, "choose an eye in which a vessel cannot leave"
    trees = state["trees"]
    left = plexus.shared_sites(trees, state["params"])
    assert len(left) == state["shared_edges_left"]
    assert trees[VEIN].fixed[left].all() == (seed == SHARED_EDGE_SEEDS[0])
    demand = {}
    for vessel_type in VESSEL_TYPES:
        tree = trees[vessel_type]
        demand[vessel_type] = own_demand(tree.par, tree.flow)
        assert (tree.flow[tree.attached] > 0).all()
        assert tree.flow[tree.root] == pytest.approx(demand[vessel_type][tree.attached].sum())
    both = trees[ARTERY].attached & trees[VEIN].attached
    assert both.mean() > 0.9
    np.testing.assert_allclose(demand[ARTERY][both], demand[VEIN][both], atol=1e-9)
    drained, supplied = (trees[kind].flow[trees[kind].root] for kind in (VEIN, ARTERY))
    assert drained == pytest.approx(supplied)

    # the resistance that drove the vessels out of the shared edges is not left in the
    # venous pressures
    vein = trees[VEIN]
    np.testing.assert_allclose(
        vein.pressure[vein.attached], pressures_of_development(state)[vein.attached]
    )

    nodes = geometry.vessel_nodes(state)
    assert nodes.attrs["stats"]["shared_edges_left"] == state["shared_edges_left"]
    size = network.summary(nodes)
    assert size["vein_length_mm"] == pytest.approx(size["artery_length_mm"], rel=0.1)
    assert same_type_crossings(nodes) == 0


def test_every_perfused_site_asks_for_its_share_the_nerve_head_too(growth: Growth) -> None:
    """The nerve head is tissue: its sites ask as much as each other, and more for
    their area than the retina around the disc."""
    state, late = growth.state, growth.stages[-1]
    distance, disc_radius = from_disc(state), state["anat"]["disc_radius"]
    on_disc = distance < disc_radius
    around_disc = (distance > 1.5 * disc_radius) & (distance < 3 * disc_radius)
    for vessel_type in VESSEL_TYPES:
        attached = late.attached[vessel_type]
        demand = own_demand(late.par[vessel_type], late.flow[vessel_type])
        assert (demand[attached] > 0).all()
        assert attached[on_disc].all() and attached[around_disc].all()
        np.testing.assert_allclose(demand[on_disc], demand[on_disc][0])
        per_area = {
            "disc": demand[on_disc].sum() / (np.pi * disc_radius**2),
            "retina": demand[around_disc].sum() / (np.pi * (3**2 - 1.5**2) * disc_radius**2),
        }
        assert 1.5 * per_area["retina"] < per_area["disc"] < 6 * per_area["retina"]


def test_the_trees_carry_what_the_sites_they_have_reached_ask_for(growth: Growth) -> None:
    """``site_demand`` is what every tissue site asks for, and the flows of both trees
    are its sums: at every stage a perfused site keeps for itself what it asks for,
    and a root carries the demand of all the sites that its tree has reached."""
    state = growth.state
    demand = plexus.site_demand(state)
    assert demand.shape == (len(state["pts"]),) and demand.dtype == np.float64
    assert (demand > 0).all()
    for stage in [growth.start, *growth.stages]:
        for vessel_type in VESSEL_TYPES:
            attached, flow = stage.attached[vessel_type], stage.flow[vessel_type]
            kept = own_demand(stage.par[vessel_type], flow)
            np.testing.assert_allclose(kept[attached], demand[attached], rtol=0, atol=1e-9)
            assert flow[stage.root[vessel_type]] == pytest.approx(demand[attached].sum())

    # the higher demand of the nerve head is in it
    distance, disc_radius = from_disc(state), state["anat"]["disc_radius"]
    on_disc = distance < disc_radius
    around_disc = (distance > 1.5 * disc_radius) & (distance < 3 * disc_radius)
    np.testing.assert_allclose(demand[on_disc], demand[on_disc][0])
    on_disc_per_area = demand[on_disc].sum() / disc_radius**2
    around_disc_per_area = demand[around_disc].sum() / ((3**2 - 1.5**2) * disc_radius**2)
    assert 1.5 * around_disc_per_area < on_disc_per_area < 6 * around_disc_per_area

    # the demand is of the tissue: it is there where no vessel has come yet, and what
    # a caller does to the numbers it was given changes nothing about the eye
    not_grown = plexus.init_state(SEED, COARSE_PLEXUS)
    assert not_grown["trees"][ARTERY].attached.mean() < 0.1
    at_the_start = plexus.site_demand(not_grown)
    np.testing.assert_array_equal(at_the_start, demand)
    at_the_start[:] = 0.0
    np.testing.assert_array_equal(plexus.site_demand(not_grown), demand)


def test_the_demand_is_asked_of_a_growth_state_and_of_nothing_else(growth: Growth) -> None:
    """The anatomy of an eye, its node table and its landmarks are not its tissue."""
    state = growth.state
    refusal = "site_demand takes a growth state, as init_state and run give it; got {}"
    for no_state, kind in (
        ({}, "dict"),
        (state["anat"], "dict"),
        (plexus.eye_anatomy(SEED), "dict"),
        (None, "NoneType"),
        (state["pts"], "ndarray"),
        ([state], "list"),
        (SEED, "int"),
    ):
        with pytest.raises(ValueError, match=refusal.format(kind)):
            plexus.site_demand(no_state)
    assert plexus.site_demand(state).shape == (len(state["pts"]),)


def test_what_a_site_asks_for_does_not_depend_on_its_vessels(
    grown_eyes: Dict[int, GrownEye],
) -> None:
    """In twenty eyes the demand of the tissue is the same before the first step and
    when the eye has grown, and both trees of the grown eye carry at their roots what
    the sites that they reached ask for."""
    for seed, eye in grown_eyes.items():
        state, at_the_start = eye.state, eye.demand_at_the_start
        assert state["done"] and len(at_the_start) == len(state["pts"])
        demand = plexus.site_demand(state)
        np.testing.assert_array_equal(demand, at_the_start, err_msg=f"seed {seed}")
        for vessel_type in VESSEL_TYPES:
            tree = state["trees"][vessel_type]
            assert tree.attached.mean() > 0.9
            carried = tree.flow[tree.root]
            assert carried == pytest.approx(demand[tree.attached].sum()), f"seed {seed}"


def test_perfused_sites_stay_perfused(growth: Growth) -> None:
    for vessel_type in VESSEL_TYPES:
        moments = [growth.start, *growth.stages]
        for earlier, later in zip(moments, moments[1:]):
            assert later.attached[vessel_type][earlier.attached[vessel_type]].all()
        first, last = moments[0].attached[vessel_type], moments[-1].attached[vessel_type]
        assert last.sum() > first.sum()
        assert last.mean() > 0.9  # the whole retina is vascularized in the end


def test_the_plexus_spreads_from_the_disc_and_reaches_the_macula_last(
    growth: Growth,
) -> None:
    state = growth.state
    sites, disc = state["pts"], state["anat"]["disc"]
    distance = from_disc(state)
    around_the_fovea = np.hypot(*sites.T) < 1.0
    # tissue as far from the disc as the fovea is, on the other side of it
    nasal = (sites[:, 0] > disc[0]) & (distance > 3.0) & (distance < 5.0)
    assert around_the_fovea.any() and nasal.any()

    reached = [stage.attached[ARTERY] | stage.attached[VEIN] for stage in growth.stages]
    farthest = [float(distance[sites_reached].max()) for sites_reached in reached]
    assert farthest == sorted(farthest) and farthest[-1] > 3 * farthest[0]

    nasal_done = next(
        i for i, sites_reached in enumerate(reached) if sites_reached[nasal].mean() > 0.95
    )
    assert not reached[nasal_done][around_the_fovea].any()
    assert reached[-1][around_the_fovea].all()


def test_development_ends_once_and_time_follows_the_steps(growth: Growth) -> None:
    stages, state = growth.stages, growth.state
    assert [stage.done for stage in stages] == [False] * (len(stages) - 1) + [True]
    params = {**plexus.PARAMS, **COARSE_PLEXUS}
    days_per_step = params["dt"] / params["front_speed_mm_per_day"]
    for stage in stages:
        assert stage.time_days == pytest.approx(stage.step * days_per_step)
    steps = [stage.step for stage in stages]
    assert steps == sorted(set(steps)) and steps[-1] > STEPS_BETWEEN_STAGES

    assert state["done"] and state["step"] == steps[-1]
    assert plexus.step(state) is False  # a finished eye stays as it is
    assert state["step"] == steps[-1]
    pd.testing.assert_frame_equal(geometry.vessel_nodes(state), stages[-1].nodes)
    # the finished eye says in how many plexus edges a vein is left with an artery
    assert state["shared_edges_left"] >= 0
    assert stages[-1].nodes.attrs["stats"]["shared_edges_left"] == state["shared_edges_left"]
    assert growth.start.nodes.attrs["stats"]["shared_edges_left"] == 0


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
            assert ((vessel_type == kind) & ~has_parent).sum() == 1

        assert same_type_crossings(nodes) == 0


def test_calibers_follow_the_flow_and_grow_towards_the_disc(stages: List[Stage]) -> None:
    for stage in stages:
        nodes = stage.nodes
        parent = nodes["parent"].to_numpy()
        has_parent = parent >= 0
        row_of_parent = nodes.index.get_indexer(parent[has_parent])
        radius, flow = nodes["radius"].to_numpy(), nodes["flow"].to_numpy()
        assert (radius[has_parent] <= radius[row_of_parent] * (1 + 1e-9)).all()
        # what flows into a node is at least what leaves it through its children
        passed_on = np.bincount(row_of_parent, weights=flow[has_parent], minlength=len(nodes))
        assert (flow >= passed_on - 1e-9).all()

        for kind in VESSEL_TYPES:
            of_kind = nodes[nodes["vtype"] == kind]
            # one caliber for one flow, and more flow never means a thinner vessel
            by_flow = of_kind.sort_values(["flow", "radius"])
            assert (np.diff(by_flow["radius"]) >= 0).all()
            # a node at a tissue site carries the flow of its tree there, less what
            # leaves through side branches whose feet lie upstream of the site
            at_site = of_kind[of_kind["site"] >= 0]
            assert at_site["site"].is_unique
            of_tree = stage.flow[kind][at_site["site"].to_numpy()]
            carried = at_site["flow"].to_numpy()
            assert (carried <= of_tree + 1e-9).all()
            assert (np.abs(carried - of_tree) < 1e-9).mean() > 0.5
            root = at_site[at_site["parent"] < 0]
            assert root["site"].tolist() == [stage.root[kind]]
            assert root["flow"].iloc[0] == pytest.approx(stage.flow[kind][stage.root[kind]])
            assert root["radius"].iloc[0] == of_kind["radius"].max()


@pytest.mark.parametrize("seed", [SEED, 5])
def test_a_vessel_table_can_be_had_at_any_step_from_the_start(seed: int) -> None:
    """From the eye that has the vessels of its nerve head and nothing else."""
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
        assert same_type_crossings(nodes) == 0
        segments.append(len(network.segments(nodes)))
    assert 0 < segments[0] < segments[-1]


def test_a_tree_that_is_its_root_alone_is_drawn_as_its_root() -> None:
    """With no channel at vessel level there is nothing to draw but the two roots."""
    state = plexus.init_state(SEED, COARSE_PLEXUS)
    out_of_reach = 1e9  # mm^2 of tissue
    for step in range(4):
        if step:
            plexus.step(state)
        nodes = geometry.vessel_nodes(state, {"q_min": out_of_reach})
        assert sorted(nodes["vtype"]) == list(VESSEL_TYPES)
        assert (nodes["parent"] == -1).all() and (nodes["radius"] > 0).all()
        assert sorted(nodes["site"]) == sorted(
            state["trees"][vessel_type].root for vessel_type in VESSEL_TYPES
        )


def test_drawing_the_vessels_leaves_the_growth_state_as_it_is() -> None:
    """An eye that is drawn on the way develops as one that is not."""
    drawn, undrawn = (plexus.init_state(SEED, COARSE_PLEXUS) for _ in range(2))
    for step in range(1, 21):
        plexus.step(drawn)
        plexus.step(undrawn)
        if step == 12:
            before = record(drawn)
            pd.testing.assert_frame_equal(geometry.vessel_nodes(drawn), before.nodes)
            after = record(drawn)
            for vessel_type in VESSEL_TYPES:
                np.testing.assert_array_equal(after.par[vessel_type], before.par[vessel_type])
                np.testing.assert_array_equal(
                    after.flow[vessel_type], before.flow[vessel_type]
                )
    for vessel_type in VESSEL_TYPES:
        np.testing.assert_array_equal(
            drawn["trees"][vessel_type].par, undrawn["trees"][vessel_type].par
        )
        np.testing.assert_array_equal(
            drawn["trees"][vessel_type].flow, undrawn["trees"][vessel_type].flow
        )


def test_asking_for_the_demand_and_the_anatomy_leaves_the_growth_state_as_it_is() -> None:
    """An eye that is asked on the way develops as one that is not: neither question
    takes a number from the random numbers of the eye, nor from those that numpy keeps
    for the process."""
    asked, unasked = (plexus.init_state(SEED, COARSE_PLEXUS) for _ in range(2))
    of_the_process = generator_of_numpy()
    for _ in range(20):
        plexus.site_demand(asked)
        plexus.eye_anatomy(asked["seed"], asked["params"])
        plexus.step(asked)
        plexus.step(unasked)
    assert generator_of_numpy() == of_the_process
    for vessel_type in VESSEL_TYPES:
        np.testing.assert_array_equal(
            asked["trees"][vessel_type].par, unasked["trees"][vessel_type].par
        )
        np.testing.assert_array_equal(
            asked["trees"][vessel_type].flow, unasked["trees"][vessel_type].flow
        )


def test_vessels_grow_into_two_trees(growth: Growth) -> None:
    final = growth.stages[-1].nodes
    assert set(final["vtype"]) == set(VESSEL_TYPES)
    assert len(final) > len(growth.stages[0].nodes) > len(growth.start.nodes)
    size = network.summary(final)
    assert size["roots"] == len(VESSEL_TYPES)
    assert size["branch_points"] > 100 and size["terminals"] > size["branch_points"]
    assert size["artery_length_mm"] > 100 and size["vein_length_mm"] > 100


def test_a_seed_is_an_eye(growth: Growth) -> None:
    final = growth.stages[-1].nodes
    again = network.generate(SEED, COARSE_PLEXUS)
    pd.testing.assert_frame_equal(again, final)
    assert again.attrs["anat"] == final.attrs["anat"]

    other = network.generate(SEED + 1, COARSE_PLEXUS)
    this_eye, other_eye = again.attrs["anat"], other.attrs["anat"]
    assert other_eye["disc"] != this_eye["disc"]
    for landmark in ("disc_radius", "cup_radius"):
        assert other_eye[landmark] != this_eye[landmark]
    assert set(other_eye["eye"]) == set(this_eye["eye"])
    for trait in ("caliber", "vein_to_artery", "faz_radius", "couple_reach"):
        assert other_eye["eye"][trait] != this_eye["eye"][trait], trait
    assert len(other) != len(again) or not np.allclose(other["x"], again["x"])


def test_the_eye_of_a_seed_is_the_eye_it_was(
    growth: Growth, default_eye: pd.DataFrame
) -> None:
    """The eye of a seed, whose numbers are a property of this version of the engine.

    The invariants of the other tests hold for an eye that has changed as well as for
    the eye that it was. A change that is not meant to alter the eyes (another way to
    the same outline, a new entry of the state, a draw from the generator of the eye
    that comes too early) has to leave this one as it is. Where the eyes are meant to
    change, the numbers are measured again, and the documents that say which eyes a
    panel judged are brought up to date.

    What development leaves is compared exactly or to twelve digits: the tissue, the
    trees and their flows were the same to the last bit with every set of instructions
    that the numerical library was made to use (AVX-512, AVX2, SSE4.2). The node table
    is not: its coordinates differ in their last digits from one set to another, and
    a path may then be given a point more or less (one node of 40,630 in seed 4, before
    the template round the fovea leaned). So
    the forks and the ends of the vessels are counted exactly, the nodes to three,
    and the length of the vessels is compared to seven digits, for the eye of the
    coarse plexus and for the one of the defaults.
    """
    state, expected = growth.state, THE_EYE_OF_THE_SEED
    anatomy, trees = state["anat"], state["trees"]
    changed = "the eye of this seed is no longer the eye that the engine grew"
    radius = plexus.avascular_zone_radius(anatomy, np.array(ZONE_DIRECTIONS))
    assert radius.dtype == np.float64
    np.testing.assert_allclose(
        radius, expected["zone_radius"], rtol=0, atol=1e-12, err_msg=changed
    )
    for landmark in ("disc", "cup_center"):
        np.testing.assert_allclose(
            anatomy[landmark], expected[landmark], rtol=0, atol=1e-12, err_msg=changed
        )
    assert len(state["pts"]) == expected["tissue_sites"], changed
    assert (state["step"], state["time_days"]) == (expected["steps"], expected["steps"])
    parents = {kind: int(trees[kind].par.sum()) for kind in VESSEL_TYPES}
    assert parents == expected["sum_of_parents"], changed
    at_the_root = trees[ARTERY].flow[trees[ARTERY].root]
    assert at_the_root == pytest.approx(expected["arterial_flow_at_the_root"], rel=1e-12)

    for nodes, expected in (
        (growth.stages[-1].nodes, THE_EYE_OF_THE_SEED),
        (default_eye, THE_DEFAULT_EYE_OF_THE_SEED),
    ):
        size = network.summary(nodes)
        assert size["branch_points"] == expected["branch_points"], changed
        assert size["terminals"] == expected["terminals"], changed
        assert abs(len(nodes) - expected["nodes"]) <= 3, changed
        assert size["length_mm"] == pytest.approx(
            expected["vessel_length_mm"], rel=1e-7
        ), changed
    grown = default_eye.attrs["metadata"]
    assert (grown["seed"], grown["step"]) == (SEED, THE_DEFAULT_EYE_OF_THE_SEED["steps"])


def test_earlier_numbers_grow_the_earlier_eye() -> None:
    """The lean of the template round the fovea, its two reaches and the distance of the two
    watersheds are numbers. With those that the engine had before it is the engine of
    before: the pinned eye of an earlier version comes back, and it is another eye than the
    one that the seed gives now."""
    state = plexus.run(SEED, {**COARSE_PLEXUS, **sources.GROWTH_PARAMETERS})
    nodes = network.vessel_network(state, SEED)
    expected = THE_EYE_BEFORE
    assert state["step"] == expected["steps"]
    for vessel_type, total in expected["sum_of_parents"].items():
        assert int(state["trees"][vessel_type].par.sum()) == total
    flow = state["trees"][ARTERY].flow[state["trees"][ARTERY].root]
    assert flow == pytest.approx(expected["arterial_flow_at_the_root"], rel=1e-9)
    size = network.summary(nodes)
    assert size["branch_points"] == expected["branch_points"]
    assert size["terminals"] == expected["terminals"]
    assert abs(len(nodes) - expected["nodes"]) <= 3
    assert size["length_mm"] == pytest.approx(expected["vessel_length_mm"], rel=1e-6)
    now = plexus.run(SEED, COARSE_PLEXUS)
    for vessel_type, total in expected["sum_of_parents"].items():
        assert int(now["trees"][vessel_type].par.sum()) != total


def way_of_the_template(x: float, y: float, params: Dict[str, Any]) -> float:
    """The direction of an edge that conducts best at a place, in degrees from the
    horizontal, 0 to 180, for a disc so far away that its own template does not act."""
    turns = np.radians(np.arange(0.0, 180.0, 0.5))
    half = 0.01 * np.column_stack([np.cos(turns), np.sin(turns)])
    middle = np.array([[x, y]])
    length = np.full(len(turns), 0.02)
    anatomy = {"disc": (40.0, 0.0), "disc_radius": 0.9}
    factor = plexus._direction_field(middle - half, middle + half, length, anatomy, params)
    # the best and the worst lie at right angles, and by as much below and above 1
    assert factor.min() * factor.max() == pytest.approx(1.0, abs=1e-3)
    return float(np.degrees(turns[np.argmin(factor)]))


def test_the_template_round_the_fovea_leans_towards_the_disc() -> None:
    """An edge near the fovea conducts best along the way to it, turned towards the side of
    the disc, which lies at positive x: straight above and below it by the two numbers of
    ``foveal_lean`` at 0.5 and at 2.5 mm, by a value between them in between, by less nearer
    to the horizontal on the side of the disc, and on the other side by more, up to
    ``foveal_lean_temporal`` on the horizontal, where the best way stands upright. Above and
    below the fovea are mirror images. With no lean it is the way to the fovea."""
    params = plexus.parameters({"foveal_lean": (20.0, 60.0), "foveal_lean_temporal": 90.0})
    for distance, lean in ((0.5, 20.0), (1.0, 30.0), (1.5, 40.0), (2.4, 58.0)):
        assert way_of_the_template(0.0, distance, params) == pytest.approx(
            90.0 - lean, abs=0.5
        )
        assert way_of_the_template(0.0, -distance, params) == pytest.approx(
            90.0 + lean, abs=0.5
        )
    # at a bearing of 45 degrees half of the lean, at 135 half of what is left of it to 90
    aside = 1.0 / np.sqrt(2.0)
    assert way_of_the_template(aside, aside, params) == pytest.approx(45.0 - 15.0, abs=0.5)
    assert way_of_the_template(-aside, aside, params) == pytest.approx(135.0 - 60.0, abs=0.5)
    # towards the disc along the horizontal, and temporal of the fovea across the raphe
    assert way_of_the_template(1.0, 1e-3, params) in (0.0, 179.5)
    assert way_of_the_template(-1.5, 1e-3, params) == pytest.approx(90.0, abs=0.5)
    assert way_of_the_template(-1.5, -1e-3, params) == pytest.approx(90.0, abs=0.5)
    # without a lean it is the way to the fovea, whatever the bearing
    straight = {**params, "foveal_lean": (0.0, 0.0), "foveal_lean_temporal": 0.0}
    for bearing in (20.0, 90.0, 150.0):
        x, y = np.cos(np.radians(bearing)), np.sin(np.radians(bearing))
        assert way_of_the_template(x, y, straight) == pytest.approx(bearing, abs=0.5)


def test_the_template_round_the_fovea_reaches_farther_on_the_temporal_side() -> None:
    """How far the template acts goes over from ``foveal_reach_nasal`` towards the disc to
    ``foveal_reach`` on the other side; above and below the fovea it is half of each. Within
    the first distance it acts in full, beyond the second not at all."""
    params = plexus.parameters(
        {"foveal_gain": 0.5, "foveal_reach": (2.0, 3.0), "foveal_reach_nasal": (1.0, 1.5)}
    )
    anatomy = {"disc": (40.0, 0.0), "disc_radius": 0.9}

    def strength(x: float, y: float) -> float:
        """The logarithm of the factor on an edge along the best way, below 0."""
        turns = np.radians(np.arange(0.0, 180.0, 0.5))
        half = 0.01 * np.column_stack([np.cos(turns), np.sin(turns)])
        ends = np.array([[x, y]]) - half, np.array([[x, y]]) + half
        length = np.full(len(turns), 0.02)
        return float(np.log(plexus._direction_field(*ends, length, anatomy, params)).min())

    for x, y, share in (
        (0.9, 0.0, 1.0),
        (1.6, 0.0, 0.0),
        (-1.9, 0.0, 1.0),
        (-3.1, 0.0, 0.0),
        (0.0, 0.9, 1.0),
        (0.0, 1.8, 0.5),
        (0.0, -1.8, 0.5),
    ):
        assert strength(x, y) == pytest.approx(-0.5 * share, abs=2e-3), (x, y)


def test_the_vessels_above_and_below_the_fovea_come_from_the_side_of_the_disc(
    grown_eyes: Dict[int, "GrownEye"],
) -> None:
    """What the lean of the template is for: in eyes grown to the end the vessels 0.8 to 2.2
    mm above and below the fovea lean from the upright towards the side of the disc, in the mean
    of every eye by its length of vessel, read on the segments of the node table. (These twenty
    eyes lean by 38 degrees in the median, and none the other way; with the earlier numbers of
    the engine by 4, and seven the other way.)"""
    leans = []
    for seed, eye in grown_eyes.items():
        nodes = network.vessel_network(eye.state, seed)
        parent = nodes["parent"].to_numpy()
        row = np.flatnonzero(parent >= 0)
        x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
        dx, dy = x[row] - x[parent[row]], y[row] - y[parent[row]]
        middle = 0.5 * (x[row] + x[parent[row]]), 0.5 * (y[row] + y[parent[row]])
        distance = np.hypot(*middle)
        near = (distance > 0.8) & (distance < 2.2) & (np.abs(middle[1]) > np.abs(middle[0]))
        # the direction of a segment as an angle that counts for both of its ends, with what
        # lies below the fovea turned over
        turn = 2.0 * np.arctan2(np.sign(middle[1]) * dy, dx)[near]
        length = np.hypot(dx, dy)[near]
        mean = 0.5 * np.arctan2((length * np.sin(turn)).sum(), (length * np.cos(turn)).sum())
        leans.append(90.0 - np.degrees(mean) % 180.0)
    leans = np.array(leans)
    assert np.median(leans) > 15.0
    assert (leans > 0.0).mean() >= 0.85, np.round(leans, 1)


def test_the_landmarks_and_traits_of_the_eye_travel_with_its_vessels(growth: Growth) -> None:
    anatomy = growth.state["anat"]
    for stage in (growth.start, growth.stages[0], growth.stages[-1]):
        carried = stage.nodes.attrs["anat"]
        assert carried["disc"] == list(anatomy["disc"])
        assert carried["fovea"] == list(anatomy["fovea"])
        assert carried["disc_radius"] == anatomy["disc_radius"]
        assert carried["cup_radius"] == anatomy["cup_radius"]
        assert carried["eye"] == anatomy["eye"]
        assert all(type(value) is float for value in carried["eye"].values())
    # traits are factors about 1 and lengths in mm, not freaks
    eye = anatomy["eye"]
    assert 0.8 < eye["caliber"] < 1.25 and 0.85 < eye["vein_to_artery"] < 1.18
    assert 0.2 < eye["faz_radius"] < 0.7


def test_the_anatomy_of_a_seed_is_the_anatomy_of_its_grown_eye(
    grown_eyes: Dict[int, GrownEye], default_eye: pd.DataFrame
) -> None:
    """``eye_anatomy`` gives for a seed alone what ``init_state`` draws first and
    development leaves as it is: entry for entry and to the last bit the anatomy in
    the state of the grown eye, in twenty eyes. A state names its seed and holds the
    parameters that ``parameters`` gives, so the anatomy can be had from the state as
    well."""
    for seed, eye in grown_eyes.items():
        state = eye.state
        assert state["done"] and state["step"] > STEPS_BETWEEN_STAGES
        assert differences(eye.anatomy, state["anat"]) == [], f"seed {seed}"
        assert state["seed"] == seed
        assert state["params"] == plexus.parameters(COARSE_PLEXUS)
        from_the_state = plexus.eye_anatomy(state["seed"], state["params"])
        assert differences(from_the_state, state["anat"]) == [], f"seed {seed}"
    # the twenty are eyes of their own, with nerve heads planned differently
    anatomies = [eye.anatomy for eye in grown_eyes.values()]
    assert len({tuple(anatomy["disc"]) for anatomy in anatomies}) == len(GROWN_SEEDS) == 20
    assert len({anatomy["eye"]["rim_vessels_planned"] for anatomy in anatomies}) > 3

    # with the defaults of the engine: the landmarks and the traits that travel with
    # the vessels of the eye that the session grew
    assert geometry.landmarks(plexus.eye_anatomy(SEED)) == default_eye.attrs["anat"]


def test_the_anatomy_of_a_seed_is_drawn_without_its_tissue(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """No tissue is made for an anatomy, and every call draws it anew, so what a caller
    does to one is not found in the next."""

    def no_tissue(*args: Any, **kwargs: Any) -> None:
        raise AssertionError("tissue was made")

    monkeypatch.setattr(plexus, "build_plexus", no_tissue)
    with pytest.raises(AssertionError, match="tissue was made"):
        plexus.init_state(SEED, COARSE_PLEXUS)
    first = plexus.eye_anatomy(SEED, COARSE_PLEXUS)
    again = plexus.eye_anatomy(SEED, COARSE_PLEXUS)
    assert first["disc"].shape == (2,) and first["eye"]["faz_radius"] > 0
    assert differences(again, first) == []

    first["disc"] += 1.0
    first["cup_center"][:] = 0.0
    first["eye"]["caliber"] = 0.0
    assert len(differences(first, again)) == 3
    assert differences(plexus.eye_anatomy(SEED, COARSE_PLEXUS), again) == []


def test_an_anatomy_does_not_depend_on_how_numpy_reports_errors() -> None:
    """With a spread of the caliber trait so wide that the factor of an eye is beyond
    all numbers, numpy has an error to report, and Vivarium makes it raise. The
    anatomy is the one of the eye all the same, as ``init_state`` makes it."""
    beyond_all_numbers = {**COARSE_PLEXUS, "eye_caliber_sd": 1e4}
    with np.errstate(all="raise"):
        alone = plexus.eye_anatomy(SEED, beyond_all_numbers)
        of_the_eye = plexus.init_state(SEED, beyond_all_numbers)["anat"]
    assert alone["eye"]["caliber"] in (0.0, np.inf)
    assert differences(alone, of_the_eye) == []


def test_the_calibers_of_an_eye_carry_its_traits(growth: Growth) -> None:
    """Every vessel of an eye is wider or narrower by its caliber trait, every vein
    by its vein-to-artery trait besides; the same two factors can be set for all eyes.
    How much the two traits differ between eyes changes nothing else about an eye."""
    state = growth.state
    eye = state["anat"]["eye"]
    average_eye = {**geometry.GEOMETRY_PARAMS, "eye_caliber": 1.0, "eye_vein_to_artery": 1.0}

    def factors(nodes: pd.DataFrame) -> Dict[int, float]:
        """Lumen diameters over those of the average eye at the same flows, per type."""
        found = {}
        for vessel_type in VESSEL_TYPES:
            of_type = nodes[nodes["vtype"] == vessel_type]
            average = geometry.diameter_um(of_type["flow"], vessel_type, average_eye)
            ratio = 2000 * of_type["radius"] / average
            np.testing.assert_allclose(ratio, ratio.iloc[0])
            found[vessel_type] = float(ratio.iloc[0])
        return found

    of_this_eye = factors(growth.stages[-1].nodes)
    assert of_this_eye[ARTERY] == pytest.approx(eye["caliber"])
    assert of_this_eye[VEIN] == pytest.approx(eye["caliber"] * eye["vein_to_artery"])
    assert eye["caliber"] != 1 and eye["vein_to_artery"] != 1

    set_for_all = factors(
        geometry.vessel_nodes(state, {"eye_caliber": 1.1, "eye_vein_to_artery": 0.9})
    )
    assert set_for_all[ARTERY] == pytest.approx(1.1 * of_this_eye[ARTERY])
    assert set_for_all[VEIN] == pytest.approx(1.1 * 0.9 * of_this_eye[VEIN])

    # the same variates are drawn whatever the spread of a trait: half the spread of the
    # caliber trait is the square root of the factor, in the same eye
    other_spreads = {
        **COARSE_PLEXUS,
        "eye_caliber_sd": 0.5 * plexus.PARAMS["eye_caliber_sd"],
        "eye_vein_to_artery_sd": 0.0,
    }
    same_eye = plexus.init_state(SEED, other_spreads)
    traits = dict(same_eye["anat"]["eye"])
    assert traits.pop("caliber") == pytest.approx(eye["caliber"] ** 0.5)
    assert traits.pop("vein_to_artery") == 1.0
    assert traits == {name: eye[name] for name in traits}
    assert np.array_equal(same_eye["pts"], state["pts"])


def test_the_breathing_of_couples_is_fixed_in_the_tissue_of_an_eye() -> None:
    """The gap between an artery and a vein that run side by side opens and closes
    along their way with a noise that belongs to the eye: the same whenever the eye is
    drawn and at every step of its development, another in another eye, and without a
    say in which vessels there are or how wide they are."""
    state = plexus.init_state(SEED, COARSE_PLEXUS)
    key = geometry._eye_key(state)
    for _ in range(40):
        plexus.step(state)
    assert geometry._eye_key(state) == key
    assert geometry._eye_key(plexus.init_state(SEED + 1, COARSE_PLEXUS)) != key

    breathing = geometry.vessel_nodes(state)
    pd.testing.assert_frame_equal(geometry.vessel_nodes(state), breathing)
    still = geometry.vessel_nodes(state, {"couple_breath": 0.0})
    assert breathing.attrs["stats"]["couples_side_by_side"] > 0
    for column in ("parent", "vtype", "site", "radius", "flow"):
        np.testing.assert_array_equal(still[column], breathing[column])
    moved = np.hypot(breathing["x"] - still["x"], breathing["y"] - still["y"])
    assert 0.005 < moved.max() < 0.3 and (moved > 1e-6).mean() < 0.5
    assert same_type_crossings(breathing) == same_type_crossings(still) == 0


def test_parameters_that_the_engine_does_not_have_are_refused() -> None:
    """A misspelt name would otherwise grow and draw the eye of the defaults."""
    with pytest.raises(ValueError, match=r"growth engine.*\['h_macular'\]"):
        plexus.init_state(SEED, {**COARSE_PLEXUS, "h_macular": 0.3})
    with pytest.raises(ValueError, match=r"growth engine.*\['h_macular'\]"):
        plexus.eye_anatomy(SEED, {**COARSE_PLEXUS, "h_macular": 0.3})
    state = plexus.init_state(SEED, COARSE_PLEXUS)
    with pytest.raises(ValueError, match=r"vessel geometry.*\['q_minimum', 'twigs'\]"):
        geometry.vessel_nodes(state, {"twigs": (0.485, 23.5), "q_minimum": 0.1, "q_min": 0.1})
    assert plexus.parameters() == plexus.PARAMS and plexus.parameters() is not plexus.PARAMS
    assert geometry.parameters({"q_min": 0.1}) == {**geometry.GEOMETRY_PARAMS, "q_min": 0.1}


def test_a_list_of_another_length_than_its_default_is_refused() -> None:
    """A pair given as one value would be stretched or misread without a word: the disc
    of ``disc=(4.7,)`` lay four millimetres above the fovea."""
    with pytest.raises(ValueError, match="'disc' of the growth engine takes 2 values"):
        plexus.init_state(SEED, {**COARSE_PLEXUS, "disc": (4.7,)})
    with pytest.raises(ValueError, match="'disc' of the growth engine takes 2 values"):
        plexus.eye_anatomy(SEED, {**COARSE_PLEXUS, "disc": (4.7,)})
    with pytest.raises(ValueError, match="'faz_oval' of the growth engine takes 2 values"):
        plexus.parameters({"faz_oval": [0.1]})
    with pytest.raises(ValueError, match="'nasal_fall' of the growth engine takes 3 values"):
        plexus.parameters({"nasal_fall": 2.2})
    state = plexus.init_state(SEED, COARSE_PLEXUS)
    with pytest.raises(ValueError, match="'twig' of the vessel geometry takes 2 values"):
        geometry.vessel_nodes(state, {"twig": (0.485,)})
    with pytest.raises(ValueError, match="'fork_from' of the vessel geometry takes 2"):
        geometry.parameters({"fork_from": [0.45]})
    assert plexus.parameters({"disc": np.array([4.5, 0.4])})["disc"].tolist() == [4.5, 0.4]

    # the lists whose length is free are lists all the same
    for module, defaults in ((plexus, plexus.PARAMS), (geometry, geometry.GEOMETRY_PARAMS)):
        assert module.ANY_LENGTH
        for name in module.ANY_LENGTH:
            assert isinstance(defaults[name], tuple)
            longer = (*defaults[name], defaults[name][0])
            assert module.parameters({name: longer})[name] == longer
            assert module.parameters({name: defaults[name][:1]})[name] == defaults[name][:1]
            with pytest.raises(ValueError, match=f"{name!r}.*takes a list of values"):
                module.parameters({name: defaults[name][0]})
    # the look-ahead sweeps may have no level; the noise of the couples needs a length
    assert plexus.parameters({"carry_levels": ()})["carry_levels"] == ()
    for nothing in ((), []):
        with pytest.raises(ValueError, match="'couple_waves'.*takes one value or more"):
            geometry.parameters({"couple_waves": nothing})
    with pytest.raises(ValueError, match="'couple_waves'.*takes one value or more"):
        geometry.vessel_nodes(state, {"couple_waves": ()})


def test_lists_given_as_arrays_grow_and_draw_the_same_eye() -> None:
    """A list of the engine may come as an array, the look-ahead levels too, of which
    the engine asks whether there are any."""

    def as_arrays(defaults: dict) -> dict:
        return {
            name: np.array(value)
            for name, value in defaults.items()
            if isinstance(value, tuple)
        }

    from_tuples = plexus.init_state(SEED, COARSE_PLEXUS)
    from_arrays = plexus.init_state(SEED, {**as_arrays(plexus.PARAMS), **COARSE_PLEXUS})
    assert isinstance(from_arrays["params"]["carry_levels"], np.ndarray)
    for _ in range(2 * len(plexus.PARAMS["carry_levels"])):
        assert plexus.step(from_tuples) and plexus.step(from_arrays)
    for vessel_type in VESSEL_TYPES:
        first, second = from_tuples["trees"][vessel_type], from_arrays["trees"][vessel_type]
        np.testing.assert_array_equal(second.par, first.par)
        np.testing.assert_array_equal(second.flow, first.flow)
    pd.testing.assert_frame_equal(
        geometry.vessel_nodes(from_arrays, as_arrays(geometry.GEOMETRY_PARAMS)),
        geometry.vessel_nodes(from_tuples),
    )


def test_a_seed_is_a_whole_number_from_zero_up() -> None:
    with pytest.raises(ValueError, match="seed of an eye.*-3"):
        plexus.init_state(-3, COARSE_PLEXUS)
    with pytest.raises(ValueError, match="seed of an eye.*-3"):
        plexus.eye_anatomy(-3, COARSE_PLEXUS)
    assert len(plexus.init_state(0, COARSE_PLEXUS)["pts"]) > 0


def test_vessels_of_one_system_never_cross_at_the_default_resolution(
    default_eye: pd.DataFrame,
) -> None:
    assert len(default_eye) > 10_000
    assert same_type_crossings(default_eye) == 0
    # the same check finds the crossings that the two systems have with each other
    as_one_system = default_eye.assign(vtype=ARTERY)
    assert same_type_crossings(as_one_system) > 10


def test_the_engine_needs_no_simulation_framework() -> None:
    """Eyes can be generated without Vivarium, which also changes numpy's error handling."""
    script = (
        "import sys, numpy;"
        "from vivarium_eye_vessels.retina import geometry, network, plexus;"
        "assert 'vivarium' not in sys.modules, 'the engine imported vivarium';"
        "assert numpy.geterr()['under'] == 'ignore'"
    )
    subprocess.run([sys.executable, "-c", script], check=True)


def test_an_eye_does_not_depend_on_how_numpy_reports_errors() -> None:
    """Vivarium makes numpy raise where it would otherwise carry on with an infinity
    or a zero. The engine means the latter, and says so wherever it computes."""
    ordinary = plexus.init_state(SEED, COARSE_PLEXUS)
    with np.errstate(all="raise"):
        strict = plexus.init_state(SEED, COARSE_PLEXUS)
    for _ in range(25):
        plexus.step(ordinary)
        with np.errstate(all="raise"):
            plexus.step(strict)
    with np.errstate(all="raise"):
        drawn = geometry.vessel_nodes(strict)
    pd.testing.assert_frame_equal(drawn, geometry.vessel_nodes(ordinary))
