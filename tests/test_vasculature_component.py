"""The retinal vasculature model as a Vivarium simulation.

``RetinalVasculature`` and ``VesselNetworkObserver`` are run in process, with a coarse
plexus that takes a few seconds to grow, and through ``simulate run``. The shipped
specification is built through the V&V helpers.

The observer also writes the vessels of the square fields that it is asked for in depth,
with their capillary beds. One coarse eye is grown with two small fields, and what is
written of each is held to the network that the package builds of that field by itself;
a second, of the longest seed whose field files can be named, is grown with one field.
The shipped specification asks for no field: its run writes the files that it wrote
before the package had capillary beds, and no other. Where one is listed there, its
network has side trees, which that specification asks for.
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import pytest
import yaml
from loguru import logger
from vivarium import InteractiveContext

from vivarium_eye_vessels.components.vasculature import (
    ELEMENT_COLUMNS,
    ELEMENT_DTYPES,
    EXACT_FLOAT_LIMIT,
    LONGEST_FILE_NAME,
    NETWORK_FILE_ENDINGS,
    RetinalVasculature,
    VesselNetworkObserver,
    configuration_defaults_of,
    engine_parameters,
)
from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    VESSEL_TYPES,
    bed_params,
    capillaries,
    dataset,
    geometry,
    interchange,
    layers,
    network,
    plexus,
    side_trees,
    wiring,
)
from vivarium_eye_vessels.vnv import simulation

# mm between tissue sites: about a quarter of the sites of the default plexus
COARSE_PLEXUS = {"h": 0.4, "h_macula": 0.3, "h_coarse": 1.0}
assert set(COARSE_PLEXUS) <= set(plexus.PARAMS), "the engine no longer has these parameters"
SEED = 11
# an eye of the coarse plexus in which, when development closes, a venous vessel lies in
# the plexus edge of an arterial vessel and cannot leave it
SHARED_EDGE_SEED = 204
# days per step, the step of the default model: the plexus front advances by half the
# coarse spacing of the sites
STEP_DAYS = 1
GEOMETRY_INTERVAL = RetinalVasculature.CONFIGURATION_DEFAULTS["retinal_vasculature"][
    "geometry_interval"
]
# a step at which the default model computes the vessel geometry, while the plexus spreads
MIDWAY_STEP = 2 * GEOMETRY_INTERVAL
SNAPSHOT_INTERVAL = MIDWAY_STEP
EVERY_STEP = {"geometry_interval": 1}
VOLUME_SHAPE = [60, 50, 6]
VOLUME_EXTENT = [[-9.0, 9.0], [-7.5, 7.5], [-0.9, 0.9]]
# Two fields as a model specification lists them, x and y of the centre and the side of
# each in mm: one that holds the fovea and the terminal ring about it, and one nasal of
# it, at a centre on no lattice.
FIELDS = [0.0, 0.0, 0.5, 2.03, 0.47, 0.2]
# Overrides of the layer model and of the capillary beds that leave their mark on a
# network: less is asked of the deep bed (mm per mm^2), and less is saved about a field
# (mm).
LAYER_OVERRIDES = {"length_dcp": 15.0}
BED_OVERRIDES = {"margin": 0.2}
assert LAYER_OVERRIDES["length_dcp"] < layers.LAYER_PARAMS["length_dcp"], "no override"
assert BED_OVERRIDES["margin"] < bed_params.PARAMS["margin"], "no override"
# The halo that is built about a field by default, mm, as a message quotes it. It
# follows the reach of the rules of the beds as that is measured, so no test here holds
# its value.
HALO = repr(bed_params.PARAMS["halo"])
# What the description of a node table holds: nothing of the layers or of the beds.
DESCRIPTION_OF_AN_EYE = [
    "table",
    "seed",
    "step",
    "developmental_time_days",
    "development_complete",
    "plexus_parameters",
    "geometry_parameters",
    "package_version",
    "units",
    "anatomy",
    "geometry_stats",
    "summary",
]


def configuration(
    seed: int = SEED,
    step_size: float = STEP_DAYS,
    plexus_parameters: Optional[Dict[str, Any]] = None,
    **sections: Any,
) -> Dict[str, Any]:
    return {
        "randomness": {"random_seed": seed},
        "population": {"population_size": 0},
        "time": {
            "start": {"year": 2025, "month": 1, "day": 1},
            "end": {"year": 2026, "month": 2, "day": 5},
            "step_size": step_size,
        },
        "retinal_vasculature": {
            "plexus": COARSE_PLEXUS if plexus_parameters is None else plexus_parameters,
            **sections.pop("retinal_vasculature", {}),
        },
        **sections,
    }


def build(
    observer: Optional[Dict[str, Any]] = None, **settings: Any
) -> Tuple[InteractiveContext, RetinalVasculature]:
    vasculature = RetinalVasculature()
    components = [vasculature]
    if observer is not None:
        components.append(VesselNetworkObserver())
        settings["vessel_network_observer"] = observer
    sim = InteractiveContext(
        components=components, configuration=configuration(**settings), logging_verbosity=0
    )
    return sim, vasculature


def field_files(seed: int, number: int) -> List[str]:
    """The names of the four files of the network of a field, as the observer writes
    them: the fields of a specification are numbered from 0."""
    return sorted(
        f"capillaries_seed{seed}_field{number}{ending}" for ending in NETWORK_FILE_ENDINGS
    )


def eye_files(seed: int) -> List[str]:
    """The names of the two files of the vessel network of an eye."""
    return [f"vessel_network_seed{seed}.json", f"vessel_network_seed{seed}.parquet"]


def expected_elements(vasculature: RetinalVasculature) -> pd.DataFrame:
    """The element table derived from the engine state, independently of the component."""
    state, n_sites = vasculature.state, len(vasculature.state["pts"])
    trees = [state["trees"][vessel_type] for vessel_type in VESSEL_TYPES]
    nodes = geometry.vessel_nodes(state, vasculature.geometry_params)
    # the vessels that are drawn: both ends of every segment
    segments = network.segments(nodes)
    drawn = nodes.loc[np.union1d(segments["node"], segments["parent"])]
    radius = np.full(2 * n_sites, np.nan)
    for block, vessel_type in enumerate(VESSEL_TYPES):
        at_site = drawn[(drawn["vtype"] == vessel_type) & (drawn["site"] >= 0)]
        radius[block * n_sites + at_site["site"].to_numpy()] = at_site["radius"].to_numpy()
    return pd.DataFrame(
        {
            "x": np.concatenate([state["pts"][:, 0]] * 2),
            "y": np.concatenate([state["pts"][:, 1]] * 2),
            "z": 0.0,
            "vessel_type": np.repeat(VESSEL_TYPES, n_sites),
            "parent_id": np.concatenate(
                [
                    np.where(tree.par >= 0, tree.par + block * n_sites, -1)
                    for block, tree in enumerate(trees)
                ]
            ),
            "perfused": np.concatenate([tree.attached for tree in trees]),
            "flow": np.concatenate([tree.flow for tree in trees]),
            "radius": radius,
        }
    )


@pytest.fixture(scope="module")
def grown(tmp_path_factory: pytest.TempPathFactory) -> SimpleNamespace:
    """One coarse eye grown in process, looked at midway, at completion and afterwards."""
    output_directory = tmp_path_factory.mktemp("network_files")
    sim, vasculature = build(
        observer={
            "output_directory": str(output_directory),
            "snapshot_interval": SNAPSHOT_INTERVAL,
            "write_volume": True,
            "volume_shape": VOLUME_SHAPE,
            "volume_extent": VOLUME_EXTENT,
        }
    )
    messages: List[str] = []
    sink = logger.add(lambda message: messages.append(str(message)), level="INFO")
    record = SimpleNamespace(
        sim=sim,
        vasculature=vasculature,
        output_directory=output_directory,
        before_first_step=sim.get_population(ELEMENT_COLUMNS),
        elements_before_first_step=vasculature.elements(),
    )
    sim.take_steps(MIDWAY_STEP)
    record.midway = sim.get_population(ELEMENT_COLUMNS)
    record.midway_expected = expected_elements(vasculature)
    record.midway_nodes = vasculature.vessel_nodes()
    record.midway_clock = sim.current_time

    record.steps = MIDWAY_STEP + simulation.run_development(sim)
    record.final = sim.get_population(ELEMENT_COLUMNS)
    record.final_expected = expected_elements(vasculature)
    record.final_nodes = vasculature.vessel_nodes()
    record.final_clock = sim.current_time

    sim.take_steps(3)
    record.later = sim.get_population(ELEMENT_COLUMNS)
    record.later_nodes = vasculature.vessel_nodes()
    record.later_step = vasculature.state["step"]
    sim.finalize()
    logger.remove(sink)
    record.messages = messages
    record.observer = next(
        component
        for component in sim.list_components().values()
        if isinstance(component, VesselNetworkObserver)
    )
    return record


#####################
# The element table #
#####################


def test_elements_are_created_on_the_first_step(grown: SimpleNamespace) -> None:
    vasculature = grown.vasculature
    assert len(grown.before_first_step) == 0
    assert list(grown.before_first_step.columns) == ELEMENT_COLUMNS

    # the engine's table is there from the start: each system has its vessels on the
    # nerve head, which carry what the nerve head asks for, and the retina has none
    initial = grown.elements_before_first_step
    assert len(initial) == vasculature.n_elements == 2 * vasculature.n_sites
    perfused = initial[initial["perfused"]]
    assert len(perfused) > 10 * len(VESSEL_TYPES)
    anatomy = vasculature.state["anat"]
    from_disc = np.hypot(
        perfused["x"] - anatomy["disc"][0], perfused["y"] - anatomy["disc"][1]
    )
    assert (from_disc <= anatomy["disc_radius"]).all()
    assert (perfused["arrival_day"] == 0).all()
    assert (perfused["flow"] > 0).all() and (perfused["pressure"] >= 0).all()
    roots = perfused[perfused["parent_id"] == -1]
    assert sorted(roots["vessel_type"]) == list(VESSEL_TYPES)
    assert (roots["flow"] < 0.02 * grown.final["flow"].max()).all()
    # the geometry has drawn them: the two roots and what hangs on them
    vessels = initial[initial["radius"].notna()]
    assert set(roots.index) < set(vessels.index) <= set(perfused.index)
    assert vessels["radius"].max() == roots["radius"].max()
    unreached = initial[~initial["perfused"]]
    assert (unreached["parent_id"] == -1).all() and (unreached["flow"] == 0).all()
    assert unreached["arrival_day"].isna().all() and unreached["pressure"].isna().all()
    assert unreached["radius"].isna().all()


def test_columns_and_dtypes(grown: SimpleNamespace) -> None:
    for table in (grown.midway, grown.final):
        assert list(table.columns) == ELEMENT_COLUMNS
        assert {name: table[name].dtype for name in table} == {
            name: np.dtype(dtype) for name, dtype in ELEMENT_DTYPES.items()
        }
        assert table.index.equals(pd.RangeIndex(grown.vasculature.n_elements))


def test_two_elements_per_site_arteries_first(grown: SimpleNamespace) -> None:
    vasculature, table = grown.vasculature, grown.final
    n_sites = vasculature.n_sites
    assert (table["vessel_type"].iloc[:n_sites] == ARTERY).all()
    assert (table["vessel_type"].iloc[n_sites:] == VEIN).all()
    sites = vasculature.state["pts"]
    for block in range(2):
        of_block = table.iloc[block * n_sites : (block + 1) * n_sites]
        np.testing.assert_array_equal(of_block[["x", "y"]].to_numpy(), sites)
    assert (table["z"] == 0).all()
    assert vasculature.element_label(5, ARTERY) == 5
    assert vasculature.element_label(5, VEIN) == n_sites + 5
    labels = vasculature.element_label(np.array([0, 1]), VEIN)
    assert labels.tolist() == [n_sites, n_sites + 1]


def test_parent_is_a_perfused_element_of_the_same_type(grown: SimpleNamespace) -> None:
    for table in (grown.midway, grown.final):
        with_parent = table[table["parent_id"] >= 0]
        parents = table.loc[with_parent["parent_id"]]
        assert len(with_parent) > 0
        assert (
            parents["vessel_type"].to_numpy() == with_parent["vessel_type"].to_numpy()
        ).all()
        assert with_parent["perfused"].all() and parents["perfused"].all()
        # one root per system; everything else without a parent is not perfused yet
        without_parent = table[table["parent_id"] == -1]
        roots = without_parent[without_parent["perfused"]]
        assert sorted(roots["vessel_type"]) == list(VESSEL_TYPES)
        assert (roots["pressure"] == 0).all()
        # flow never grows away from the root
        assert (with_parent["flow"].to_numpy() <= parents["flow"].to_numpy() + 1e-9).all()


def test_published_columns_equal_the_engine_state(grown: SimpleNamespace) -> None:
    for table, expected in (
        (grown.midway, grown.midway_expected),
        (grown.final, grown.final_expected),
    ):
        pd.testing.assert_frame_equal(table[list(expected.columns)], expected)
        assert table["radius"].notna().any() and table["radius"].isna().any()
        # a vessel is a perfused element that carries flow, the two roots among them
        vessels = table[table["radius"].notna()]
        assert vessels["perfused"].all() and (vessels["flow"] > 0).all()
        roots = vessels[vessels["parent_id"] == -1]
        assert roots["vessel_type"].tolist() == list(VESSEL_TYPES)
        # pressure is known exactly where a system has arrived
        assert (table["pressure"].notna() == table["perfused"]).all()
        assert (table["pressure"].dropna() >= 0).all()
    assert grown.midway["perfused"].sum() < grown.final["perfused"].sum()


def test_a_root_that_no_vessel_leaves_is_not_a_vessel() -> None:
    """A tree whose channels are all below vessel level is its root alone, which the
    vessel table holds as a node. In this eye no channel ever reaches vessel level."""
    out_of_reach = 1e9  # mm^2 of tissue
    sim, vasculature = build(
        retinal_vasculature={"geometry": {"q_min": out_of_reach}, **EVERY_STEP}
    )
    sim.take_steps(6)

    nodes = vasculature.vessel_nodes()
    assert sorted(nodes["vtype"]) == list(VESSEL_TYPES) and (nodes["parent"] == -1).all()
    table = sim.get_population(ELEMENT_COLUMNS)
    assert table["perfused"].sum() > len(VESSEL_TYPES) and table["flow"].max() > 0
    assert table["radius"].isna().all()


def test_arrival_day_is_the_day_of_first_perfusion(grown: SimpleNamespace) -> None:
    midway, final = grown.midway, grown.final
    for table, day in ((midway, MIDWAY_STEP * STEP_DAYS), (final, grown.steps * STEP_DAYS)):
        assert (table["arrival_day"].notna() == table["perfused"]).all()
        arrived = table["arrival_day"].dropna()
        assert arrived.between(0, day).all()
        assert (arrived % STEP_DAYS == 0).all()
    assert midway["arrival_day"].max() == MIDWAY_STEP * STEP_DAYS
    # what was perfused midway keeps its day
    early = midway["perfused"]
    pd.testing.assert_series_equal(
        midway.loc[early, "arrival_day"], final.loc[early, "arrival_day"]
    )
    assert (
        final.loc[~early & final["perfused"], "arrival_day"] > MIDWAY_STEP * STEP_DAYS
    ).all()


############################
# Development and the clock #
############################


def test_the_clock_counts_days_of_development(grown: SimpleNamespace) -> None:
    vasculature = grown.vasculature
    start = pd.Timestamp(2025, 1, 1)
    assert grown.midway_clock == start + pd.Timedelta(days=MIDWAY_STEP * STEP_DAYS)
    assert grown.final_clock == start + pd.Timedelta(days=grown.steps * STEP_DAYS)
    assert vasculature.developmental_day == grown.steps * STEP_DAYS
    assert vasculature.state["time_days"] == pytest.approx(vasculature.developmental_day)
    assert vasculature.step_days == STEP_DAYS
    params = vasculature.state["params"]
    assert params["dt"] == pytest.approx(params["front_speed_mm_per_day"] * STEP_DAYS)
    assert params["dt"] < params["h"], "the front would skip tissue sites"


def test_development_completes_and_the_network_stays(grown: SimpleNamespace) -> None:
    assert grown.vasculature.development_complete
    assert grown.steps > MIDWAY_STEP
    assert grown.later_step == grown.steps
    pd.testing.assert_frame_equal(grown.later, grown.final)
    pd.testing.assert_frame_equal(grown.later_nodes, grown.final_nodes)
    pd.testing.assert_frame_equal(grown.vasculature.elements(), grown.final)
    assert set(grown.final_nodes["vtype"]) == set(VESSEL_TYPES)
    assert len(grown.final_nodes) > len(grown.midway_nodes) > 0

    completion = [message for message in grown.messages if "Development complete" in message]
    assert len(completion) == 1
    assert f"day {grown.steps * STEP_DAYS} " in completion[0]


def test_the_step_size_sets_the_resolution_of_development_not_its_pace(
    grown: SimpleNamespace,
) -> None:
    """Half the step is half the front advance per step: after the same number of days
    the plexus has spread about as far. Not exactly, for a finer step is another eye."""
    days = MIDWAY_STEP * STEP_DAYS
    halved = STEP_DAYS / 2
    sim, vasculature = build(step_size=halved)
    sim.take_steps(2 * MIDWAY_STEP)
    assert vasculature.developmental_day == days
    assert vasculature.state["time_days"] == pytest.approx(days)
    assert vasculature.state["params"]["dt"] == pytest.approx(
        grown.vasculature.state["params"]["dt"] / 2
    )
    perfused = sim.get_population(ELEMENT_COLUMNS)["perfused"].mean()
    assert perfused == pytest.approx(grown.midway["perfused"].mean(), rel=0.25)
    assert 0.1 < perfused < 0.6, "the comparison is made while the plexus spreads"


def test_a_step_beyond_the_spacing_of_the_tissue_sites_is_warned_about() -> None:
    """The front enters one site per step at most: asked for more, it falls behind."""

    def warnings_of(step_size: float) -> List[str]:
        said: List[str] = []
        sink = logger.add(
            lambda message: said.append(message.record["message"]), level="WARNING"
        )
        try:
            _, vasculature = build(step_size=step_size)
        finally:
            logger.remove(sink)
        params = vasculature.state["params"]
        assert (params["dt"] > params["h"]) is bool(said)
        return said

    assert warnings_of(STEP_DAYS) == []
    assert warnings_of(2 * STEP_DAYS) == []  # as far as from one site to the next
    (warning,) = warnings_of(3 * STEP_DAYS)
    assert "time.step_size" in warning and "fall behind" in warning


def test_development_that_the_step_limit_ends_is_reported() -> None:
    limit = 5
    sim, vasculature = build(plexus_parameters={**COARSE_PLEXUS, "max_steps": limit})
    said: List[str] = []
    sink = logger.add(lambda message: said.append(message.record["message"]), level="WARNING")
    try:
        assert simulation.run_development(sim) == limit
    finally:
        logger.remove(sink)
    assert vasculature.development_complete
    assert sim.get_population(ELEMENT_COLUMNS)["perfused"].mean() < 0.5
    assert len(said) == 1 and "max_steps" in said[0]


def test_a_vessel_left_in_the_edge_of_the_other_system_is_reported() -> None:
    """The vein that cannot leave the plexus edge of an artery when development closes
    stays and goes on draining: the component says so, no perfused element is without
    flow, and the pressures are those of development, not of the closing step."""
    sim, vasculature = build(seed=SHARED_EDGE_SEED)
    said: List[str] = []
    sink = logger.add(lambda message: said.append(message.record["message"]), level="WARNING")
    try:
        simulation.run_development(sim)
    finally:
        logger.remove(sink)
    left = vasculature.state["shared_edges_left"]
    assert left >= 1, "choose an eye in which a vessel cannot leave"
    assert len(said) == 1 and "shared_edges_left" in said[0]
    assert said[0].startswith(f"{left} plexus edge(s) still hold an artery and a vein")
    assert vasculature.vessel_nodes().attrs["stats"]["shared_edges_left"] == left

    perfused = sim.get_population(ELEMENT_COLUMNS).query("perfused")
    assert (perfused["flow"] > 0).all()
    largest = perfused.groupby("vessel_type")["pressure"].max()
    assert largest[VEIN] < 3 * largest[ARTERY]


def test_a_step_of_another_size_is_refused() -> None:
    sim, _ = build()
    sim.step()
    with pytest.raises(ValueError, match="days per step"):
        sim.step(pd.Timedelta(days=2 * STEP_DAYS))


def test_a_step_that_the_geometry_cannot_draw_is_a_step_without_vessels(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sim, vasculature = build(retinal_vasculature=EVERY_STEP)
    said: List[Tuple[str, str]] = []

    def keep(message: Any) -> None:
        record = message.record
        if record["extra"].get("component") == vasculature.name:
            said.append((record["level"].name, record["message"]))

    def nothing_to_draw(state: dict, params: Optional[dict] = None) -> pd.DataFrame:
        raise IndexError("no vessel to draw")

    sink = logger.add(keep, level="WARNING")
    try:
        sim.take_steps(3)
        drawn = vasculature.vessel_nodes()
        assert len(drawn) > 0 and said == []

        # a step that the geometry cannot draw has no vessels, with a warning ...
        monkeypatch.setattr(geometry, "vessel_nodes", nothing_to_draw)
        sim.step()
        undrawn = vasculature.vessel_nodes()
        assert len(undrawn) == 0 and undrawn.attrs["metadata"]["step"] == 4
        assert set(network.NODE_DTYPES) <= set(undrawn.columns)
        assert undrawn.attrs["anat"] == drawn.attrs["anat"]
        assert sim.get_population(ELEMENT_COLUMNS)["radius"].isna().all()
        assert len(said) == 1
        assert said[0][0] == "WARNING" and "No vessel table at step 4" in said[0][1]

        # ... the vessels are back at the next step that it can draw ...
        monkeypatch.undo()
        sim.step()
        pd.testing.assert_frame_equal(
            vasculature.vessel_nodes(),
            geometry.vessel_nodes(vasculature.state, vasculature.geometry_params),
        )
        assert sim.get_population(ELEMENT_COLUMNS)["radius"].notna().any()
        assert len(said) == 1

        # ... but the finished network has to be drawn
        monkeypatch.setattr(geometry, "vessel_nodes", nothing_to_draw)
        with pytest.raises(IndexError, match="no vessel to draw"):
            simulation.run_development(sim)
        assert vasculature.development_complete
    finally:
        logger.remove(sink)


#########
# Seeds #
#########


def test_the_simulation_grows_the_eye_of_its_seed(grown: SimpleNamespace) -> None:
    vasculature = grown.vasculature
    standalone = network.generate(
        SEED, vasculature.plexus_params, vasculature.geometry_params
    )
    pd.testing.assert_frame_equal(grown.final_nodes, standalone)
    metadata = grown.final_nodes.attrs["metadata"]
    assert metadata["seed"] == SEED and metadata["development_complete"]
    assert metadata["developmental_time_days"] == pytest.approx(grown.steps * STEP_DAYS)

    _, other = build(seed=SEED + 1)
    assert other.seed == SEED + 1
    assert other.n_sites != vasculature.n_sites or not np.allclose(
        other.state["pts"], vasculature.state["pts"]
    )


@pytest.mark.parametrize("seed", [2**53 + 1, 10**30, "10000000000000000000000000000001"])
def test_a_seed_too_large_for_a_floating_point_number_is_that_seed(seed: Any) -> None:
    """Any whole number from 0 up is a seed, and the simulation grows the eye of the
    one it was given: not of the nearest number that a double holds, which is another
    eye."""
    _, vasculature = build(seed=seed)
    asked = int(seed)
    assert int(float(asked)) != asked
    assert vasculature.seed == asked and type(vasculature.seed) is int
    engine = plexus.init_state(asked, vasculature.plexus_params)
    np.testing.assert_array_equal(vasculature.state["pts"], engine["pts"])
    pd.testing.assert_frame_equal(vasculature.vessel_nodes(), geometry.vessel_nodes(engine))
    assert vasculature.vessel_nodes().attrs["metadata"]["seed"] == asked
    rounded = plexus.init_state(int(float(asked)), vasculature.plexus_params)
    assert rounded["pts"].shape != engine["pts"].shape or not np.array_equal(
        rounded["pts"], engine["pts"]
    )


def test_a_seed_that_a_floating_point_number_holds_may_come_as_one() -> None:
    """A whole number below 2^53 is the same number with a point or an exponent, as a
    number or as text; from 2^53 on only digits say which seed is meant
    (``test_configuration_mistakes_are_named`` has the refusals)."""
    assert EXACT_FLOAT_LIMIT == 2**53
    for written, seed in (
        (7.0, 7),
        ("5e2", 500),
        (float(2**53 - 1), 2**53 - 1),
        (str(2**53), 2**53),
    ):
        _, vasculature = build(seed=written)
        assert vasculature.seed == seed and type(vasculature.seed) is int


def test_a_seed_is_as_long_as_the_names_of_its_files_may_be(tmp_path: Path) -> None:
    """The result files are named by the seed. The longest seed whose files a file
    system can hold is set up, without the growing network, with it and with the
    networks of fields, and a longer one where nothing is written
    (``test_configuration_mistakes_are_named`` has the refusals)."""
    directory = tmp_path / "results"
    _, vasculature = build(seed=10**227, observer={"output_directory": str(directory)})
    assert len(f"vessel_network_seed{vasculature.seed}.parquet") == LONGEST_FILE_NAME == 255
    _, vasculature = build(
        seed=10**218,
        observer={"output_directory": str(directory), "snapshot_interval": SNAPSHOT_INTERVAL},
    )
    last_step = vasculature.plexus_params["max_steps"]
    longest = f"vessel_network_seed{vasculature.seed}_step{last_step:04d}.parquet"
    assert len(longest) == LONGEST_FILE_NAME
    # the longest name of a field is that of its segments; ten fields are numbered with
    # one digit, and the eleventh takes one from the seed
    for fields, digits in ((10, 215), (11, 214)):
        _, vasculature = build(
            seed=10 ** (digits - 1),
            observer={
                "output_directory": str(directory),
                "snapshot_interval": SNAPSHOT_INTERVAL,
                "capillary_fields": fields * [0.0, 0.0, 1.0],
            },
        )
        assert max(map(len, field_files(vasculature.seed, fields - 1))) == LONGEST_FILE_NAME
    for observer in (None, {}, {"capillary_fields": [0.0, 0.0, 1.0]}):
        _, vasculature = build(seed=10**400, observer=observer)
        assert vasculature.seed == 10**400
    assert not directory.exists()


#################
# Configuration #
#################


def same_form(value: Any, default: Any) -> bool:
    """Whether a parameter has the types of its default, at every level of nesting."""
    if isinstance(default, tuple):
        return isinstance(value, tuple) and all(map(same_form, value, default))
    if isinstance(default, dict):
        return isinstance(value, dict) and all(
            same_form(value[key], item) for key, item in default.items()
        )
    return type(value) is type(default)


def test_defaults_are_the_parameters_of_the_engine() -> None:
    sim, vasculature = build(plexus_parameters={})
    step = plexus.PARAMS["front_speed_mm_per_day"] * STEP_DAYS
    assert vasculature.plexus_params == {**plexus.PARAMS, "dt": step}
    assert vasculature.geometry_params == geometry.GEOMETRY_PARAMS

    for name, default in {**plexus.PARAMS, **geometry.GEOMETRY_PARAMS}.items():
        value = {**vasculature.plexus_params, **vasculature.geometry_params}[name]
        assert same_form(value, default), name
    # the configuration tree itself holds plain lists, as a YAML file would
    tree = sim.configuration.retinal_vasculature.to_dict()
    assert "dt" not in tree["plexus"]
    for name, default in geometry.GEOMETRY_PARAMS.items():
        if isinstance(default, tuple):
            assert isinstance(tree["geometry"][name], list)


def test_every_parameter_of_the_engine_can_be_written_in_a_model_specification() -> None:
    """A specification that spells out every default grows the eye of the defaults, and
    one that spells out those of the layers and of the capillary beds has the defaults
    of both in force."""
    defaults = RetinalVasculature.CONFIGURATION_DEFAULTS["retinal_vasculature"]
    written = yaml.safe_load(yaml.safe_dump(defaults))
    assert written == defaults, "a default has a form that YAML does not keep"
    _, vasculature = build(
        plexus_parameters={**written["plexus"], **COARSE_PLEXUS},
        retinal_vasculature={
            name: written[name] for name in ("geometry", "layers", "capillaries")
        },
    )
    step = plexus.PARAMS["front_speed_mm_per_day"] * STEP_DAYS
    in_force = vasculature.plexus_params
    assert in_force == {**plexus.PARAMS, **COARSE_PLEXUS, "dt": step}
    assert vasculature.geometry_params == geometry.GEOMETRY_PARAMS
    assert vasculature.layer_params == layers.LAYER_PARAMS
    assert vasculature.capillary_params == bed_params.PARAMS
    for name, default in plexus.PARAMS.items():
        assert same_form(in_force[name], default), name
    for name, default in geometry.GEOMETRY_PARAMS.items():
        assert same_form(vasculature.geometry_params[name], default), name
    for name, default in layers.LAYER_PARAMS.items():
        assert same_form(vasculature.layer_params[name], default), name
    for name, default in bed_params.PARAMS.items():
        assert same_form(vasculature.capillary_params[name], default), name


def test_the_layers_and_the_capillary_beds_have_their_parameters_as_defaults() -> None:
    """The defaults of the sections ``layers`` and ``capillaries`` are made of the
    dictionary of the layer model and of that of the capillary beds, name for name and
    in their order, so a parameter that either gains can be configured without a line
    here. Without a word in a specification, the two dictionaries are in force."""
    defaults = RetinalVasculature.CONFIGURATION_DEFAULTS["retinal_vasculature"]
    for section, parameters in (
        ("layers", layers.LAYER_PARAMS),
        ("capillaries", bed_params.PARAMS),
    ):
        assert list(defaults[section]) == list(parameters), section
        assert defaults[section] == configuration_defaults_of(parameters), section
        for name, default in parameters.items():
            listed = isinstance(default, tuple)
            assert defaults[section][name] == (list(default) if listed else default)
    assert len(defaults["layers"]) == 79 and len(defaults["capillaries"]) == 440
    # the four dictionaries are apart: a name that two of them have is two parameters
    assert not set(layers.LAYER_PARAMS) & set(bed_params.PARAMS)
    assert set(plexus.PARAMS) & set(bed_params.PARAMS) == {"halo"}
    assert set(plexus.PARAMS) & set(layers.LAYER_PARAMS) == {"foveal_reach"}

    sim, vasculature = build()
    assert vasculature.layer_params == layers.LAYER_PARAMS == layers.parameters()
    assert vasculature.capillary_params == bed_params.PARAMS == capillaries.parameters()
    assert vasculature.layer_params is not layers.LAYER_PARAMS
    assert vasculature.capillary_params is not bed_params.PARAMS
    tree = sim.configuration.retinal_vasculature.to_dict()
    for section, parameters in (
        ("layers", layers.LAYER_PARAMS),
        ("capillaries", bed_params.PARAMS),
    ):
        for name, default in parameters.items():
            assert isinstance(tree[section][name], list) is isinstance(default, tuple)


def test_fields_with_side_trees_have_the_layers_that_belong_to_them() -> None:
    """The numbers of the side trees belong to layers of their own, eight parameters of the
    layer model that are others than its defaults (``layers.SIDE_TREE_LAYERS``). A
    simulation whose section of the capillary beds asks for side trees has them in force
    without a word in its section of the layers. That section always holds every name, so an
    entry that stands at its default counts as not given, whether a specification writes it
    or not: one of the eight that is written at its default is that of the side trees. What
    the section holds that is no default stands over them, name by name. Without side trees
    the section is in force as it is written."""
    of_side_trees = layers.SIDE_TREE_LAYERS
    assert len(of_side_trees) == 8
    assert not any(of_side_trees[name] == layers.LAYER_PARAMS[name] for name in of_side_trees)
    every_default = configuration_defaults_of(layers.LAYER_PARAMS)
    another = {"sheet_level": 0.4, "rise_dcp": [0, 80, 40]}
    as_tuples = {"sheet_level": 0.4, "rise_dcp": (0.0, 80.0, 40.0)}
    for asked, written, expected in (
        (1, {}, of_side_trees),
        (1, every_default, of_side_trees),
        (1, {"sheet_level": 0.0, "cover": 7}, {**of_side_trees, "cover": 7.0}),
        (1, another, {**of_side_trees, **as_tuples}),
        (0, every_default, {}),
        (0, another, as_tuples),
    ):
        _, vasculature = build(
            retinal_vasculature={"layers": written, "capillaries": {"side_trees": asked}}
        )
        in_force = vasculature.layer_params
        assert in_force == {**layers.LAYER_PARAMS, **expected}, (asked, written)
        assert list(in_force) == list(layers.LAYER_PARAMS)
        for name, default in layers.LAYER_PARAMS.items():
            assert same_form(in_force[name], default), name


def test_the_log_says_which_layers_the_side_trees_put_in_force() -> None:
    """The section of the layers keeps its defaults where side trees put eight other numbers in
    force, and so does the specification that Vivarium writes beside a run, which is made of
    the configuration. So the component writes into the log, when it is set up, the names and
    the values of those that are in force beside what the section says: one line, and none
    where the section says what is in force. A number that the section gives itself is not
    among them."""

    def said_at_setup(**sections: Any) -> Tuple[List[str], Any, RetinalVasculature]:
        said: List[str] = []
        sink = logger.add(
            lambda message: said.append(message.record["message"]), level="INFO"
        )
        try:
            sim, vasculature = build(retinal_vasculature=sections)
        finally:
            logger.remove(sink)
        written = sim.configuration.retinal_vasculature.layers.to_dict()
        return [line for line in said if "side trees" in line], written, vasculature

    defaults = configuration_defaults_of(layers.LAYER_PARAMS)
    (line,), written, vasculature = said_at_setup(capillaries={"side_trees": 1})
    assert written == defaults
    for name, value in layers.SIDE_TREE_LAYERS.items():
        assert vasculature.layer_params[name] == value != layers.LAYER_PARAMS[name]
        assert f"{name} {value}" in line
    assert "retinal_vasculature.layers of the configuration" in line
    assert "written beside the run, has the defaults" in line

    own = {"sheet_level": 0.4, "cover": 7.0}
    (line,), written, vasculature = said_at_setup(layers=own, capillaries={"side_trees": 1})
    assert written == {**defaults, **own} and vasculature.layer_params["sheet_level"] == 0.4
    assert not any(name in line for name in own)
    assert all(f"{name} " in line for name in layers.SIDE_TREE_LAYERS if name not in own)

    assert said_at_setup(layers=own)[0] == said_at_setup()[0] == []


def test_overrides_of_the_layers_and_of_the_beds_are_held_in_their_own_form() -> None:
    """What a file states of the layers and of the capillary beds comes back as the
    dictionaries have it: lists as tuples, whole numbers where something is counted and
    fractions elsewhere, also where the file has a whole number for a fraction, a
    fraction without a remainder for a count, or a number as text. Everything that it
    does not state is the default, and the engine is given none of it: the eye is the
    eye of the seed."""
    as_yaml = yaml.safe_dump(
        {
            "layers": {"length_svp": 25, "rise_svp": [0.3, 55, 0], "zone_cap": "0.9"},
            "capillaries": {
                "halo": "1.2",
                "rounds": 20.0,
                "drive": [1, 0.5, 0.4],
                "arms_icp_feed": [2.0, 0.09],
                "life": [10, 26],
                "stems": 0,
            },
        }
    )
    _, vasculature = build(retinal_vasculature=yaml.safe_load(as_yaml))
    of_layers, of_beds = vasculature.layer_params, vasculature.capillary_params
    expected_layers = {"length_svp": 25.0, "rise_svp": (0.3, 55.0, 0.0), "zone_cap": 0.9}
    expected_beds = {
        "halo": 1.2,
        "rounds": 20,
        "drive": (1.0, 0.5, 0.4),
        "arms_icp_feed": (2, 0.09),
        "life": (10, 26),
        "stems": 0,
    }
    assert of_layers == {**layers.LAYER_PARAMS, **expected_layers}
    assert of_beds == {**bed_params.PARAMS, **expected_beds}
    for name, default in layers.LAYER_PARAMS.items():
        assert same_form(of_layers[name], default), name
    for name, default in bed_params.PARAMS.items():
        assert same_form(of_beds[name], default), name
    assert [type(value) for value in of_beds["arms_icp_feed"]] == [int, float]

    _, by_default = build()
    assert vasculature.plexus_params == by_default.plexus_params
    np.testing.assert_array_equal(vasculature.state["pts"], by_default.state["pts"])
    pd.testing.assert_frame_equal(vasculature.vessel_nodes(), by_default.vessel_nodes())


def test_parameters_of_any_shape_keep_their_form_through_a_configuration() -> None:
    """Whatever shape a parameter of the engine takes, a YAML file can state it and the
    engine gets it back as it was: tuples within tuples, tables, whole numbers."""
    defaults = {
        "anchor": (0.485, 23.5),
        "levels": ((0.0, 1), (1.39, 3), (17.3, 6)),
        "table": {"reach": (3.5, 7.0), "rounds": 4, "label": "flow"},
        "weights": np.array([0.25, 0.75]),
        "count": 12,
        "share": 0.5,
        "switch": True,
        "unset": None,
    }
    configured = configuration_defaults_of(defaults)
    assert configured["levels"] == [[0.0, 1], [1.39, 3], [17.3, 6]]
    assert configured["table"]["reach"] == [3.5, 7.0] and configured["weights"] == [
        0.25,
        0.75,
    ]
    restored = engine_parameters(
        yaml.safe_load(yaml.safe_dump(configured)), defaults, "plexus"
    )
    weights = restored.pop("weights")
    np.testing.assert_array_equal(weights, defaults["weights"])
    assert weights.dtype == defaults["weights"].dtype
    expected = {name: value for name, value in defaults.items() if name != "weights"}
    assert restored == expected
    assert all(same_form(restored[name], default) for name, default in expected.items())

    # a file may state whole numbers where the engine has fractions, more or fewer
    # levels, and part of a table
    overrides = {
        "anchor": [1, 20],
        "levels": [[2, 5.0]],
        "table": {"rounds": 6.0},
        "count": 3.0,
    }
    restored = engine_parameters(overrides, defaults, "plexus")
    assert restored == {
        "anchor": (1.0, 20.0),
        "levels": ((2.0, 5),),
        "table": {"rounds": 6},
        "count": 3,
    }
    assert all(same_form(restored[name], expected[name]) for name in ("anchor", "count"))
    assert [type(item) for item in restored["levels"][0]] == [float, int]
    assert type(restored["table"]["rounds"]) is int


def test_overrides_reach_the_engine_in_its_own_form() -> None:
    disc = plexus.PARAMS["disc"]
    moved = [disc[0] - 0.2, disc[1] - 0.1]
    wide_zone = 2 * plexus.PARAMS["faz_radius"]
    as_yaml = yaml.safe_dump(
        {
            "plexus": {
                **COARSE_PLEXUS,
                "disc": moved,
                "faz_radius": wide_zone,
                "relax_iters": 6.0,
                "carry_levels": [1, 4],
                "fine_twigs": [2.0, 3.0],
                "nasal_fall": [2, 5, 0.25],
            },
            "geometry": {"twig": [0.485, 30], "vein_slack": "0.9"},
        }
    )
    overrides = yaml.safe_load(as_yaml)
    sim, vasculature = build(
        plexus_parameters=overrides["plexus"],
        retinal_vasculature={"geometry": overrides["geometry"], **EVERY_STEP},
    )
    in_force = vasculature.state["params"]
    assert in_force["disc"] == tuple(moved) and isinstance(in_force["disc"], tuple)
    assert in_force["relax_iters"] == 6 and isinstance(in_force["relax_iters"], int)
    assert in_force["h"] == COARSE_PLEXUS["h"]
    # lists come back as the tuples the engine has, with numbers of its types
    assert in_force["carry_levels"] == (1.0, 4.0)
    assert [type(level) for level in in_force["carry_levels"]] == [float, float]
    assert in_force["fine_twigs"] == (2, 3)
    assert [type(count) for count in in_force["fine_twigs"]] == [int, int]
    assert in_force["nasal_fall"] == (2.0, 5.0, 0.25)
    assert [type(value) for value in in_force["nasal_fall"]] == [float, float, float]
    assert vasculature.geometry_params["twig"] == (0.485, 30.0)
    assert [type(v) for v in vasculature.geometry_params["twig"]] == [float, float]
    assert vasculature.geometry_params["vein_slack"] == 0.9

    # the eye is the one the overrides describe: its disc where they put it, give or
    # take its variation, and no tissue site in an avascular zone twice as wide as
    # that of the same seed without the overrides
    spread = 2 * np.array(in_force["disc_sd"])
    anatomy = vasculature.state["anat"]
    assert (np.abs(anatomy["disc"] - np.array(moved)) <= spread + 1e-12).all()
    _, by_default = build()
    zone = anatomy["eye"]["faz_radius"]
    assert zone == pytest.approx(2 * by_default.state["anat"]["eye"]["faz_radius"])
    from_fovea = np.hypot(*vasculature.state["pts"].T)
    assert 0.7 * zone < from_fovea.min() < 1.5 * zone
    assert from_fovea.min() > 1.5 * np.hypot(*by_default.state["pts"].T).min()

    # the geometry in force draws the vessels and fills the state table
    sim.take_steps(15)
    nodes = vasculature.vessel_nodes()
    configured = geometry.vessel_nodes(vasculature.state, vasculature.geometry_params)
    pd.testing.assert_frame_equal(nodes, configured)
    by_default = geometry.vessel_nodes(vasculature.state)
    assert nodes["radius"].median() > by_default["radius"].median()
    assert nodes.attrs["metadata"]["geometry_parameters"]["vein_slack"] == 0.9
    pd.testing.assert_series_equal(
        sim.get_population(ELEMENT_COLUMNS)["radius"],
        expected_elements(vasculature)["radius"],
    )


@pytest.mark.parametrize(
    "settings, message",
    [
        (
            {"plexus_parameters": {"hh": 0.3}},
            r"Unknown parameters in retinal_vasculature.plexus: \['hh'\]. "
            r"The engine has: \['",
        ),
        (
            {"retinal_vasculature": {"geometry": {"q_minimum": 1.0}}},
            r"Unknown parameters in retinal_vasculature.geometry: \['q_minimum'\]. "
            r"The engine has: \['",
        ),
        ({"plexus_parameters": {"dt": 0.1}}, "time.step_size"),
        ({"plexus_parameters": {"disc": 4.7}}, "must be a list"),
        (
            {"plexus_parameters": {"disc": [4.7]}},
            "'disc' of the growth engine takes 2 values",
        ),
        (
            {"retinal_vasculature": {"geometry": {"twig": [0.485]}}},
            "'twig' of the vessel geometry takes 2 values",
        ),
        (
            {"retinal_vasculature": {"geometry": {"fork_from": [0.45]}}},
            "'fork_from' of the vessel geometry takes 2 values",
        ),
        (
            {"retinal_vasculature": {"geometry": {"couple_waves": []}}},
            "'couple_waves' of the vessel geometry takes one value or more",
        ),
        (
            {"plexus_parameters": {"h": True}},
            "retinal_vasculature.plexus.h must be a number like 0.2, got True",
        ),
        (
            {"plexus_parameters": {"h": "fine"}},
            "retinal_vasculature.plexus.h must be a number like 0.2, got 'fine'",
        ),
        (
            {"plexus_parameters": {"h": None}},
            "retinal_vasculature.plexus.h must be a number like 0.2, got None",
        ),
        (
            {"plexus_parameters": {"sweeps_per_step": 2.5}},
            "retinal_vasculature.plexus.sweeps_per_step must be a whole number like 3, "
            "got 2.5",
        ),
        (
            {"plexus_parameters": {"side_branches": [0.5, 1]}},
            "retinal_vasculature.plexus.side_branches must be a whole number like 0, "
            "got 0.5",
        ),
        (
            {"retinal_vasculature": {"geometry": {"max_pieces": 2.5}}},
            "retinal_vasculature.geometry.max_pieces must be a whole number like 6, "
            "got 2.5",
        ),
        (
            {"retinal_vasculature": {"geometry": {"q_min": False}}},
            "retinal_vasculature.geometry.q_min must be a number like 0.07, got False",
        ),
        ({"population": {"population_size": 100}}, "population_size to 0"),
        ({"seed": -7}, "randomness.random_seed.*from 0 up, got -7"),
        ({"seed": 3.7}, "randomness.random_seed.*from 0 up, got 3.7"),
        ({"seed": True}, "randomness.random_seed.*from 0 up, got True"),
        ({"seed": 1e30}, r"randomness.random_seed.*from 0 up, got 1e\+30\. .*in digits"),
        ({"seed": "1e30"}, "randomness.random_seed.*from 0 up, got '1e30'.*in digits"),
        (
            {"seed": "1.0e+30"},
            r"randomness.random_seed.*from 0 up, got '1.0e\+30'.*in digits",
        ),
        (
            {"seed": str(10**30) + ".0"},
            "randomness.random_seed.*from 0 up, got '1000000000000000000000000000000.0'"
            ".*in digits",
        ),
        (
            {"seed": float(2**53)},
            "randomness.random_seed.*from 0 up, got 9007199254740992.0.*in digits",
        ),
        (
            {"seed": 10**228, "observer": {"output_directory": "results"}},
            "randomness.random_seed has 229 digits.*would have 256 characters.*a seed "
            "has 228 digits at most",
        ),
        (
            {
                "seed": 10**219,
                "observer": {"output_directory": "results", "snapshot_interval": 30},
            },
            "randomness.random_seed has 220 digits.*would have 256 characters.*a seed "
            "has 219 digits at most",
        ),
        (
            {"plexus_parameters": {**COARSE_PLEXUS, "max_steps": 1e30}},
            "retinal_vasculature.plexus.max_steps must be a whole number like 420, "
            r"got 1e\+30\. .*in digits",
        ),
        (
            {"retinal_vasculature": {"geometry_interval": -3}},
            "retinal_vasculature.geometry_interval must be a whole number at least 0",
        ),
        (
            {"retinal_vasculature": {"geometry_interval": 2.7}},
            "retinal_vasculature.geometry_interval must be a whole number",
        ),
        (
            {"retinal_vasculature": {"geometry_interval": True}},
            "retinal_vasculature.geometry_interval must be a whole number",
        ),
        (
            {"retinal_vasculature": {"geometry_intervall": 10}},
            r"retinal_vasculature takes values for .*got \['geometry_intervall'\]",
        ),
        (
            {"observer": {"snapshot_interval": 2.5}},
            "vessel_network_observer.snapshot_interval must be a whole number at least 0",
        ),
        (
            {"observer": {"snapshot_intervall": 3}},
            r"vessel_network_observer takes values for .*got \['snapshot_intervall'\]",
        ),
        (
            {"observer": {"write_volume": "false"}},
            "vessel_network_observer.write_volume must be true or false, got 'false'",
        ),
        (
            {"observer": {"volume_shape": [20, 0, 4]}},
            "vessel_network_observer.volume_shape.*three positive voxel counts",
        ),
        (
            {"observer": {"volume_extent": [[-9.0, 9.0], [-9.0, 9.0]]}},
            "vessel_network_observer.volume_extent.*three .min, max. pairs",
        ),
        # the layers of the retina and the capillary beds: a name that neither has, a
        # name that only the other has, and values that they cannot use
        (
            {"retinal_vasculature": {"layers": {"t_critical": 50.0}}},
            r"Unknown parameters in retinal_vasculature.layers: \['t_critical'\]. "
            r"The layer model has: \['blood_flow', ",
        ),
        (
            {"retinal_vasculature": {"capillaries": {"hallo": 1.0}}},
            r"Unknown parameters in retinal_vasculature.capillaries: \['hallo'\]. "
            r"The capillary beds have: \['a1', ",
        ),
        (
            {"retinal_vasculature": {"layers": {"halo": 1.0}}},
            r"Unknown parameters in retinal_vasculature.layers: \['halo'\]",
        ),
        (
            {"retinal_vasculature": {"capillaries": {"length_svp": 26.9}}},
            r"Unknown parameters in retinal_vasculature.capillaries: \['length_svp'\]",
        ),
        (
            {"retinal_vasculature": {"capillaries": {"h": 0.2}}},
            r"Unknown parameters in retinal_vasculature.capillaries: \['h'\]",
        ),
        (
            {"retinal_vasculature": {"layerz": {"zone_cap": 0.9}}},
            r"retinal_vasculature takes values for .*got \['layerz'\]",
        ),
        (
            {"retinal_vasculature": {"layers": {"length_svp": True}}},
            "retinal_vasculature.layers.length_svp must be a number like 26.9, got True",
        ),
        (
            {"retinal_vasculature": {"layers": {"length_svp": float("inf")}}},
            "'length_svp' of the layer model takes finite numbers, like 26.9; got inf",
        ),
        (
            {"retinal_vasculature": {"layers": {"rise_power": 0.5}}},
            r"retinal_vasculature.layers.rise_power must be a list like "
            r"\[0.75, 0.5, 0.5\], got 0.5",
        ),
        (
            {"retinal_vasculature": {"layers": {"rise_power": [0.75, 0.5]}}},
            "'rise_power' of the layer model takes 3 values",
        ),
        (
            {"retinal_vasculature": {"layers": {"zone_cap": 0}}},
            "'zone_cap' of the layer model takes a share above 0",
        ),
        (
            {"retinal_vasculature": {"capillaries": {"halo": "wide"}}},
            f"retinal_vasculature.capillaries.halo must be a number like {HALO}, got 'wide'",
        ),
        (
            {"retinal_vasculature": {"capillaries": {"halo": [1.0]}}},
            rf"retinal_vasculature.capillaries.halo must be a number like {HALO}, got \[1.0\]",
        ),
        (
            {"retinal_vasculature": {"capillaries": {"rounds": 2.5}}},
            "retinal_vasculature.capillaries.rounds must be a whole number like 24, "
            "got 2.5",
        ),
        (
            {"retinal_vasculature": {"capillaries": {"drive": [1.3, 0.53]}}},
            "'drive' of the capillary beds takes 3 values",
        ),
        (
            {"retinal_vasculature": {"capillaries": {"arms_icp_feed": [3.5, 0.085]}}},
            "retinal_vasculature.capillaries.arms_icp_feed must be a whole number like 3, "
            "got 3.5",
        ),
        (
            {"retinal_vasculature": {"capillaries": {"arms_icp_feed": [3, 0.085, 1.5]}}},
            "'arms_icp_feed' of the capillary beds takes 2 values",
        ),
        (
            {"retinal_vasculature": {"capillaries": {"stems": 2}}},
            "'stems' of the capillary beds is a switch and takes 0 or 1",
        ),
        (
            {"retinal_vasculature": {"capillaries": {"side_trees": 2}}},
            "'side_trees' of the capillary beds is a switch and takes 0 or 1",
        ),
        (
            {"retinal_vasculature": {"capillaries": {"side_tree_generations": 6.5}}},
            "retinal_vasculature.capillaries.side_tree_generations must be a whole number "
            f"like {bed_params.PARAMS['side_tree_generations']}, got 6.5",
        ),
        (
            {"retinal_vasculature": {"capillaries": {"side_tree_taper_um": [22.0]}}},
            "'side_tree_taper_um' of the capillary beds takes 2 values",
        ),
        # the fields of the capillary beds
        (
            {"observer": {"capillary_fields": 3.0}},
            "vessel_network_observer.capillary_fields takes the fields .* as one flat "
            "list of numbers in threes.*got 3.0",
        ),
        (
            {"observer": {"capillary_fields": None}},
            "vessel_network_observer.capillary_fields takes the fields .*got None",
        ),
        (
            {"observer": {"capillary_fields": [0.0, 0.0]}},
            r"vessel_network_observer.capillary_fields takes the fields .*in threes"
            r".*got \[0.0, 0.0\]",
        ),
        (
            {"observer": {"capillary_fields": [[0.0, 0.0, 3.0]]}},
            r"vessel_network_observer.capillary_fields takes the fields .*one flat list"
            r".*got \[\[0.0, 0.0, 3.0\]\]",
        ),
        (
            {"observer": {"capillary_fields": [0.0, 0.0, "wide"]}},
            "vessel_network_observer.capillary_fields takes the fields .*got .*'wide'",
        ),
        (
            {"observer": {"capillary_fields": [0.0, float("nan"), 3.0]}},
            "vessel_network_observer.capillary_fields takes the fields .*got .*nan",
        ),
        (
            {"observer": {"capillary_fields": [0.0, 0.0, True]}},
            "vessel_network_observer.capillary_fields takes the fields .*got .*True",
        ),
        (
            {"observer": {"capillary_fields": [0.0, 0.0, 0]}},
            "vessel_network_observer.capillary_fields: the side of a field is a length "
            "above 0 mm, and that of field 0 is 0.0",
        ),
        (
            {"observer": {"capillary_fields": [0.0, 0.0, 1.0, 2.0, 0.5, -2.0]}},
            "vessel_network_observer.capillary_fields: the side of a field is a length "
            "above 0 mm, and that of field 1 is -2.0",
        ),
        (
            {"observer": {"capillary_fields": [13.0, 3.0, 1.0]}},
            r"vessel_network_observer.capillary_fields, field 0: A field of 1.0 mm at "
            r"\(13.0, 3.0\) .* does not lie on the finely meshed part of the retina",
        ),
        (
            {"observer": {"capillary_fields": [0.0, 0.0, 1.0, 3.0, 0.0, 12.0]}},
            "vessel_network_observer.capillary_fields, field 1: A field of 12.0 mm at "
            ".* does not lie on the finely meshed part of the retina",
        ),
        (
            {
                "retinal_vasculature": {"capillaries": {"halo": -0.5}},
                "observer": {"capillary_fields": [0.0, 0.0, 1.0]},
            },
            "vessel_network_observer.capillary_fields, field 0: Parameter 'halo' of the "
            f"capillary beds is a distance from 0 mm up, like {HALO}; got -0.5",
        ),
        # a field with side trees: with stems only, on short drawn pieces, with a halo
        # that holds a whole tree and with numbers by which its trees and lines are laid
        (
            {
                "retinal_vasculature": {"capillaries": {"side_trees": 1, "stems": 0}},
                "observer": {"capillary_fields": [0.0, 0.0, 1.0]},
            },
            "vessel_network_observer.capillary_fields, field 0: Parameter 'side_trees' "
            "of the capillary beds is 1 and parameter 'stems' is 0: side trees are built "
            "with stems only",
        ),
        (
            {
                "retinal_vasculature": {"capillaries": {"side_trees": 1, "tree_piece": 0.02}},
                "observer": {"capillary_fields": [0.0, 0.0, 1.0]},
            },
            "vessel_network_observer.capillary_fields, field 0: Parameter 'tree_piece' "
            "of the capillary beds is at most 0.017 mm where a field is built with side "
            "trees",
        ),
        (
            {
                "retinal_vasculature": {"capillaries": {"side_trees": 1, "halo": 0.5}},
                "observer": {"capillary_fields": [0.0, 0.0, 1.0]},
            },
            "vessel_network_observer.capillary_fields, field 0: Parameter 'halo' of the "
            "capillary beds is 0.5 mm, and a side tree reaches up to "
            f"{bed_params.PARAMS['side_tree_farthest']} mm from its port",
        ),
        (
            {
                "retinal_vasculature": {"capillaries": {"side_trees": 1, "line_cell": 0.0}},
                "observer": {"capillary_fields": [0.0, 0.0, 1.0]},
            },
            "vessel_network_observer.capillary_fields, field 0: Parameter 'line_cell' of "
            "the rule of a bed in lines is above 0; got 0.0",
        ),
        (
            {
                "seed": 10**215,
                "observer": {
                    "output_directory": "results",
                    "capillary_fields": [0.0, 0.0, 1.0],
                },
            },
            "randomness.random_seed has 216 digits.*capillaries_seed1.*segments.parquet "
            "would have 256 characters.*a seed has 215 digits at most",
        ),
        (
            {
                "seed": 10**214,
                "observer": {
                    "output_directory": "results",
                    "capillary_fields": 11 * [0.0, 0.0, 1.0],
                },
            },
            "randomness.random_seed has 215 digits.*would have 256 characters.*a seed "
            "has 214 digits at most",
        ),
    ],
)
def test_configuration_mistakes_are_named(settings: Dict[str, Any], message: str) -> None:
    """Every one of them when the model is set up, before a step is taken."""
    with pytest.raises(ValueError, match=message):
        build(**settings)


def test_a_geometry_that_fails_before_the_first_step_ends_the_setup(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The vessels of the nerve head are there to be drawn before the first step: a
    geometry that cannot draw them is not a step without vessels."""

    def nothing_to_draw(state: dict, params: Optional[dict] = None) -> pd.DataFrame:
        raise IndexError("no vessel to draw")

    monkeypatch.setattr(geometry, "vessel_nodes", nothing_to_draw)
    with pytest.raises(IndexError, match="no vessel to draw"):
        build()


def test_the_geometry_is_computed_at_its_interval_and_when_it_is_asked_for(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    interval = 10
    sim, vasculature = build(retinal_vasculature={"geometry_interval": interval})
    computed: List[int] = []
    compute = geometry.vessel_nodes

    def counted(state: dict, params: Optional[dict] = None) -> pd.DataFrame:
        computed.append(state["step"])
        return compute(state, params)

    monkeypatch.setattr(geometry, "vessel_nodes", counted)
    sim.take_steps(2 * interval - 1)
    assert computed == [interval]
    lagging = sim.get_population(ELEMENT_COLUMNS)

    # the table that was computed last costs nothing, that of the present step is
    # computed once
    latest = vasculature.vessel_nodes(latest=True)
    assert latest.attrs["metadata"]["step"] == interval and computed == [interval]
    present = vasculature.vessel_nodes()
    assert present.attrs["metadata"]["step"] == 2 * interval - 1
    assert len(network.segments(present)) > len(network.segments(latest))
    pd.testing.assert_frame_equal(vasculature.vessel_nodes(), present)
    pd.testing.assert_frame_equal(vasculature.vessel_nodes(latest=True), present)
    assert computed == [interval, 2 * interval - 1]
    monkeypatch.undo()

    # the radius of the state table is that of the last scheduled computation, while
    # the network itself is up to date
    current = expected_elements(vasculature)
    pd.testing.assert_series_equal(lagging["flow"], current["flow"])
    assert lagging["radius"].notna().sum() < current["radius"].notna().sum()
    pd.testing.assert_frame_equal(sim.get_population(ELEMENT_COLUMNS), lagging)
    sim.step()
    pd.testing.assert_series_equal(
        sim.get_population(ELEMENT_COLUMNS)["radius"],
        expected_elements(vasculature)["radius"],
    )


def test_without_an_interval_the_geometry_is_computed_at_the_start_and_at_the_end(
    monkeypatch: pytest.MonkeyPatch, grown: SimpleNamespace
) -> None:
    computed: List[int] = []
    compute = geometry.vessel_nodes

    def counted(state: dict, params: Optional[dict] = None) -> pd.DataFrame:
        computed.append(state["step"])
        return compute(state, params)

    monkeypatch.setattr(geometry, "vessel_nodes", counted)
    sim, vasculature = build(retinal_vasculature={"geometry_interval": 0})
    steps = simulation.run_development(sim)
    assert computed == [0, steps]
    monkeypatch.undo()
    # the eye is the same, and so is what the state table says of it
    pd.testing.assert_frame_equal(vasculature.vessel_nodes(), grown.final_nodes)
    pd.testing.assert_frame_equal(sim.get_population(ELEMENT_COLUMNS), grown.final)


############
# Observer #
############


def test_observer_writes_the_final_network(grown: SimpleNamespace) -> None:
    path = grown.output_directory / f"vessel_network_seed{SEED}.parquet"
    assert path.exists() and path.with_suffix(".json").exists()
    loaded = network.load_network(path)
    pd.testing.assert_frame_equal(loaded, grown.final_nodes)
    metadata = loaded.attrs["metadata"]
    assert metadata["seed"] == SEED and metadata["development_complete"] is True
    assert metadata["developmental_time_days"] == pytest.approx(grown.steps * STEP_DAYS)
    assert metadata["plexus_parameters"]["h"] == COARSE_PLEXUS["h"]
    assert metadata["package_version"] == network.package_version()
    assert metadata["units"] == network.UNITS
    assert metadata["summary"]["nodes"] == len(grown.final_nodes)


def test_observer_writes_the_growth_series(grown: SimpleNamespace) -> None:
    snapshots = sorted(grown.output_directory.glob("*_step*.parquet"))
    steps = list(range(SNAPSHOT_INTERVAL, grown.steps + 1, SNAPSHOT_INTERVAL))
    assert [path.name for path in snapshots] == [
        f"vessel_network_seed{SEED}_step{step:04d}.parquet" for step in steps
    ]
    sizes = []
    for path, step in zip(snapshots, steps):
        nodes = network.load_network(path)
        assert nodes.attrs["metadata"]["step"] == step
        days = nodes.attrs["metadata"]["developmental_time_days"]
        assert days == pytest.approx(step * STEP_DAYS)
        assert nodes.attrs["metadata"]["development_complete"] is (step == grown.steps)
        sizes.append(len(nodes))
    assert sizes == sorted(sizes) and sizes[0] < len(grown.final_nodes)
    pd.testing.assert_frame_equal(network.load_network(snapshots[0]), grown.midway_nodes)


def test_observer_writes_the_volume(grown: SimpleNamespace) -> None:
    path = grown.output_directory / f"vessel_volume_seed{SEED}.npz"
    volume, details = network.load_volume(path)
    assert volume.shape == (2, *VOLUME_SHAPE)
    assert volume[0].any() and volume[1].any()
    np.testing.assert_array_equal(details["extent"], np.array(VOLUME_EXTENT))
    assert details["metadata"]["seed"] == SEED
    np.testing.assert_array_equal(
        volume, network.to_volume(grown.final_nodes, VOLUME_SHAPE, VOLUME_EXTENT)
    )
    assert sorted(grown.observer.written) == sorted(
        path for path in grown.output_directory.iterdir()
    )


def test_observer_writes_nothing_without_a_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    sim, _ = build(observer={"snapshot_interval": 2, "write_volume": True})
    sim.take_steps(6)
    sim.finalize()
    assert list(tmp_path.iterdir()) == []


def test_observer_uses_the_results_directory(tmp_path: Path) -> None:
    sim, vasculature = build(
        observer={}, output_data={"results_directory": str(tmp_path / "results")}
    )
    sim.take_steps(6)
    sim.finalize()
    written = sorted(path.name for path in (tmp_path / "results").iterdir())
    assert written == [
        f"vessel_network_seed{SEED}.json",
        f"vessel_network_seed{SEED}.parquet",
    ]
    unfinished = network.load_network(tmp_path / "results" / written[1])
    assert unfinished.attrs["metadata"]["development_complete"] is False
    pd.testing.assert_frame_equal(unfinished, vasculature.vessel_nodes())


def test_observer_needs_a_vasculature() -> None:
    with pytest.raises(ValueError, match="RetinalVasculature"):
        InteractiveContext(
            components=[VesselNetworkObserver()],
            configuration={"population": {"population_size": 0}},
            logging_verbosity=0,
        )


###################
# Fields in depth #
###################


@pytest.fixture(scope="module")
def with_fields(tmp_path_factory: pytest.TempPathFactory) -> SimpleNamespace:
    """One coarse eye grown in process to its end, with two fields listed for the
    observer and with overrides of the layers of the retina and of the capillary beds.
    ``made`` counts what the end of the simulation makes of the eye: its layers, its
    plan and the networks of its fields."""
    output_directory = tmp_path_factory.mktemp("field_files")
    sim, vasculature = build(
        observer={"output_directory": str(output_directory), "capillary_fields": FIELDS},
        retinal_vasculature={"layers": LAYER_OVERRIDES, "capillaries": BED_OVERRIDES},
    )
    messages: List[str] = []
    sink = logger.add(
        lambda message: messages.append(message.record["message"]), level="INFO"
    )
    made: Dict[str, int] = {}

    def counted(function: Callable[..., Any]) -> Callable[..., Any]:
        def call(*args: Any, **kwargs: Any) -> Any:
            made[function.__name__] = made.get(function.__name__, 0) + 1
            return function(*args, **kwargs)

        return call

    try:
        simulation.run_development(sim)
        with pytest.MonkeyPatch.context() as patched:
            for module, name in (
                (capillaries, "eye_layers"),
                (wiring, "eye_plan"),
                (capillaries, "network"),
            ):
                patched.setattr(module, name, counted(getattr(module, name)))
            sim.finalize()
    finally:
        logger.remove(sink)
    observer = next(
        component
        for component in sim.list_components().values()
        if isinstance(component, VesselNetworkObserver)
    )
    return SimpleNamespace(
        sim=sim,
        vasculature=vasculature,
        observer=observer,
        output_directory=output_directory,
        messages=messages,
        made=made,
    )


def test_observer_writes_the_networks_of_the_listed_fields(
    with_fields: SimpleNamespace,
) -> None:
    """Four files per field beside the two of the eye, named by the seed and by the
    number of the field in the list, from 0. Each is a network of the exchange format,
    of its field of this eye: drawn vessels in depth and, between them, the capillaries
    of the superficial, the intermediate and the deep bed. No flow is solved for it."""
    directory, observer = with_fields.output_directory, with_fields.observer
    assert observer.capillary_fields == [(0.0, 0.0, 0.5), (2.03, 0.47, 0.2)]
    written = sorted(path.name for path in directory.iterdir())
    assert written == sorted(eye_files(SEED) + field_files(SEED, 0) + field_files(SEED, 1))
    assert sorted(observer.written) == sorted(directory.iterdir())
    assert len(set(observer.written)) == len(observer.written)

    told = [message for message in with_fields.messages if "its capillary beds" in message]
    assert len(told) == len(observer.capillary_fields)
    for number, (x, y, side) in enumerate(observer.capillary_fields):
        prefix = directory / f"capillaries_seed{SEED}_field{number}"
        nodes, segments, meta, layer_grid = interchange.load(prefix)
        interchange.validate(nodes, segments, meta, layer_grid)
        assert meta["seed"] == SEED
        assert meta["field"]["centre"] == [x, y] and meta["field"]["side"] == side
        assert told[number].startswith(f"Wrote the network of field {number}, {side:g} mm")
        assert f"{len(segments)} pieces of vessel between {len(nodes)} nodes" in told[number]
        assert f"{prefix.name}{NETWORK_FILE_ENDINGS[0]}" in told[number]

        # drawn vessels and, by far most of the pieces, capillaries
        roles = segments["role"].to_numpy()
        drawn = np.isin(roles, interchange.TREE_ROLES)
        capillary = segments["kind"].to_numpy() == interchange.CAPILLARY
        assert drawn.sum() > 50 and capillary.sum() > 2000 and capillary.mean() > 0.8
        assert set(segments["bed"]) >= set(interchange.BEDS) - {interchange.NFL_BED}
        assert (nodes["depth"] > 0.0).mean() > 0.99
        # of the finished eye, and no flow is solved for it
        assert meta["provenance"]["development_complete"] is True
        assert meta["provenance"]["step"] == with_fields.vasculature.state["step"]
        assert meta["flow"]["solved"] is False
        assert segments[["flow", "speed"]].isna().all().all()
        assert nodes["pressure"].isna().all()
    # the first field holds the terminal ring about the fovea, the second none of it
    ring = [
        interchange.load(directory / f"capillaries_seed{SEED}_field{number}")[2][
            "avascular_zone"
        ]["outline_mm"]
        for number in (0, 1)
    ]
    assert ring[0] is not None and len(ring[0]) > 20 and ring[1] is None


def test_the_layers_and_the_plan_of_an_eye_serve_all_of_its_fields(
    with_fields: SimpleNamespace,
) -> None:
    """The layer model of an eye and its plan are made once when a simulation ends,
    however many fields are listed, and one network is built for each field."""
    fields = len(with_fields.observer.capillary_fields)
    assert fields > 1
    assert with_fields.made == {"eye_layers": 1, "eye_plan": 1, "network": fields}


def test_the_network_of_a_field_is_the_one_that_the_package_builds_of_the_eye(
    with_fields: SimpleNamespace, grown: SimpleNamespace
) -> None:
    """What the observer writes of a field is, to the last bit and to the last entry of
    its description, the network that ``capillaries.network`` builds of that field by
    itself, of the eye that another simulation grew of the seed, with the layers and the
    capillary beds of the two sections. So a field does not depend on the fields that
    are listed with it, and a simulation adds nothing of its own to a network. The two
    sections are given as they were configured for the first field and, for the second,
    as the two dictionaries that the component holds for whoever builds a field."""
    state, table = grown.vasculature.state, grown.final_nodes
    vasculature = with_fields.vasculature
    assert state is not vasculature.state
    sections = (
        (BED_OVERRIDES, LAYER_OVERRIDES),
        (vasculature.capillary_params, vasculature.layer_params),
    )
    assert len(sections) == len(with_fields.observer.capillary_fields)
    for number, (x, y, side) in enumerate(with_fields.observer.capillary_fields):
        beds, of_layers = sections[number]
        expected = capillaries.network(
            state, table, (x, y), side, beds, capillaries.eye_layers(state, of_layers)
        )
        written = interchange.load(
            with_fields.output_directory / f"capillaries_seed{SEED}_field{number}"
        )
        for table_written, table_expected in zip(written[:2], expected[:2]):
            pd.testing.assert_frame_equal(table_written, table_expected, check_exact=True)
        assert written[2] == expected[2]
        assert list(written[3]) == list(expected[3])
        for name, surface in expected[3].items():
            assert written[3][name].dtype == surface.dtype, name
            np.testing.assert_array_equal(written[3][name], surface)


def test_the_two_sections_say_how_a_field_is_built(with_fields: SimpleNamespace) -> None:
    """The layers of the retina and the capillary beds of a written network are those of
    ``retinal_vasculature.layers`` and ``retinal_vasculature.capillaries``: the
    description names every parameter in force, less is saved about the field than by
    default, and less is asked of the deep bed."""
    vasculature = with_fields.vasculature
    assert vasculature.layer_params == {**layers.LAYER_PARAMS, **LAYER_OVERRIDES}
    assert vasculature.capillary_params == {**bed_params.PARAMS, **BED_OVERRIDES}
    margin = BED_OVERRIDES["margin"]
    for number, (x, y, side) in enumerate(with_fields.observer.capillary_fields):
        nodes, segments, meta, layer_grid = interchange.load(
            with_fields.output_directory / f"capillaries_seed{SEED}_field{number}"
        )
        in_force = meta["parameters"]
        assert in_force["fields"] == json.loads(json.dumps(vasculature.capillary_params))
        of_layers = in_force["layers"]["parameters"]
        assert of_layers == json.loads(json.dumps(vasculature.layer_params))
        assert of_layers["length_dcp"] == LAYER_OVERRIDES["length_dcp"]
        assert meta["field"]["margin"] == margin

        # what is saved is the field and its margin, to the nanometre to which the
        # middle of a piece is rounded; with the default margin it would reach farther
        reach, step = side / 2 + margin, interchange.GRID_STEP
        places = nodes[["x", "y"]].to_numpy()
        middle = (places[segments["a"]] + places[segments["b"]]) / 2
        from_centre = np.abs(middle - [x, y]).max(axis=0)
        assert (from_centre <= reach + 1e-6).all() and (from_centre > reach - 0.01).all()
        for axis, centre in zip("xy", (x, y)):
            low, high = layer_grid[axis].min(), layer_grid[axis].max()
            assert centre - reach - step < low <= centre - reach + 1e-9
            assert centre + reach - 1e-9 <= high < centre + reach + step


def test_the_side_trees_of_an_eye_serve_all_of_its_fields(tmp_path: Path) -> None:
    """A simulation writes its fields with side trees where the section of the capillary beds
    asks for them, on the layers that belong to side trees with what the section of the
    layers says over them. The side trees of the eye are grown once, for the first field, and
    serve the others.

    Each field is, to the last bit and to the last entry of its description, the network that
    ``capillaries.network`` builds of that field with the same parameters and layers, of the
    growth state and the node table of the eye and with a forest that is grown anew. The eye
    has a fine mesh with half axes of 1.8 and 1.6 mm about its fovea, so that its side trees
    are few, and its fields a halo of 0.6 mm, just as wide as a side tree reaches, with crowns
    so small, corners so narrow, lines of the deep bed that begin where so little has come
    together, lumens shared over so little and nothing wider for what drains through it that
    it holds what they read.
    """
    fields_listed = [0.1, 0.0, 0.4, 0.9, 0.5, 0.3]
    of_beds = {"side_trees": 1, "margin": 0.1, "halo": 0.6, "side_tree_farthest": 0.6}
    of_beds.update(crown_longest=0.18, side_tree_pull_mm=0.1, line_lumen_along=0.1)
    of_beds.update(deep_line_lumen_along=0.1, deep_drain_power=0.0, downhill_from_mm2=0.0007)
    sim, vasculature = build(
        plexus_parameters={**COARSE_PLEXUS, "fine_axes": [1.8, 1.6]},
        observer={"output_directory": str(tmp_path), "capillary_fields": fields_listed},
        retinal_vasculature={"layers": LAYER_OVERRIDES, "capillaries": of_beds},
    )
    assert vasculature.capillary_params == {**bed_params.PARAMS, **of_beds}
    simulation.run_development(sim)
    grown_trees = []
    with pytest.MonkeyPatch.context() as patched:
        grow = side_trees.grow

        def counted(*args: Any, **kwargs: Any) -> Any:
            grown_trees.append(grow(*args, **kwargs))
            return grown_trees[-1]

        patched.setattr(side_trees, "grow", counted)
        sim.finalize()
    (forest,) = grown_trees
    assert sorted(path.name for path in tmp_path.iterdir()) == sorted(
        eye_files(SEED) + field_files(SEED, 0) + field_files(SEED, 1)
    )

    state, table = vasculature.state, vasculature.vessel_nodes()
    of_layers = capillaries.eye_layers(state, LAYER_OVERRIDES, of_beds)
    plan = wiring.eye_plan(state, table, of_beds, of_layers)
    for number in range(2):
        x, y, side = fields_listed[3 * number : 3 * number + 3]
        written = interchange.load(tmp_path / f"capillaries_seed{SEED}_field{number}")
        interchange.validate(*written)
        expected = capillaries.network(state, table, (x, y), side, plan=plan)
        for table_written, table_expected in zip(written[:2], expected[:2]):
            pd.testing.assert_frame_equal(table_written, table_expected, check_exact=True)
        assert written[2] == expected[2]
        for name, surface in expected[3].items():
            np.testing.assert_array_equal(written[3][name], surface)
        said = written[2]["side_trees"]
        assert said["forest"]["tree_nodes"] == len(forest.x) > 2_000
        assert said["field"]["pieces_saved"] > 40
        in_force = written[2]["parameters"]["layers"]["parameters"]
        assert (in_force["sheet_level"], in_force["length_dcp"]) == (1.0, 15.0)
        assert written[2]["flow"]["solved"] is False


def test_asking_for_fields_changes_nothing_else_that_is_written(
    with_fields: SimpleNamespace, grown: SimpleNamespace
) -> None:
    """The two files of the eye are, byte for byte, those of a simulation of the same
    seed that asks for no field and has the layers and the beds of the defaults; and
    the eye in the simulation is the same after its fields were built: its vessels and
    its state table."""
    for name in eye_files(SEED):
        with_them = (with_fields.output_directory / name).read_bytes()
        assert with_them == (grown.output_directory / name).read_bytes(), name
    description = json.loads((with_fields.output_directory / eye_files(SEED)[0]).read_text())
    assert list(description) == DESCRIPTION_OF_AN_EYE
    pd.testing.assert_frame_equal(
        with_fields.vasculature.vessel_nodes(), grown.final_nodes, check_exact=True
    )
    pd.testing.assert_frame_equal(
        with_fields.sim.get_population(ELEMENT_COLUMNS), grown.final, check_exact=True
    )
    pd.testing.assert_frame_equal(with_fields.vasculature.elements(), grown.final)


@pytest.mark.parametrize(
    "plexus_parameters, steps, reason",
    [
        (COARSE_PLEXUS, 6, "its development is not complete at step 6"),
        (
            {**COARSE_PLEXUS, "max_steps": 5},
            None,
            r"its development was ended by the step limit of the growth engine "
            r"\(max_steps = 5\)",
        ),
    ],
    ids=["ends early", "step limit"],
)
def test_fields_are_written_of_a_finished_eye_only(
    plexus_parameters: Dict[str, Any], steps: Optional[int], reason: str, tmp_path: Path
) -> None:
    """The capillary beds are those of a finished eye. Where the simulation ends before
    development is complete, and where the step limit of the engine ended development,
    the network of the eye is written as before and no field, and a warning says why."""
    sim, vasculature = build(
        plexus_parameters=plexus_parameters,
        observer={"output_directory": str(tmp_path / "results"), "capillary_fields": FIELDS},
    )
    said: List[str] = []
    sink = logger.add(lambda message: said.append(message.record["message"]), level="WARNING")
    try:
        if steps is None:
            simulation.run_development(sim)
        else:
            sim.take_steps(steps)
        sim.finalize()
    finally:
        logger.remove(sink)
    assert dataset.unfinished(vasculature.state)
    assert sorted(path.name for path in (tmp_path / "results").iterdir()) == eye_files(SEED)
    about_fields = [message for message in said if "capillary_fields" in message]
    assert len(about_fields) == 1
    assert about_fields[0].startswith(
        "No network of the 2 field(s) of vessel_network_observer.capillary_fields is "
        "written: the capillary beds are those of a finished eye"
    )
    assert re.search(reason, about_fields[0]), about_fields[0]


def test_nothing_of_the_beds_is_built_where_nothing_is_asked_for_or_written(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Without a field in the list, the end of a simulation makes no plan, no layers and
    no network, whatever the eye; and with fields but nowhere to write, as in a
    simulation that configures no directory, none is built either. With both, the end
    of the simulation builds the fields."""

    def not_to_be_built(*args: Any, **kwargs: Any) -> None:
        pytest.fail("the capillary beds of a field are built")

    def finalized(directory: Optional[Path], fields: List[float]) -> None:
        observer: Dict[str, Any] = {"capillary_fields": fields}
        if directory is not None:
            observer["output_directory"] = str(directory)
        sim, _ = build(observer=observer)
        sim.take_steps(3)
        with monkeypatch.context() as patched:
            # the eye passes for a finished one, so that nothing but the list and the
            # directory decides
            patched.setattr(dataset, "unfinished", lambda state: "")
            for module, name in (
                (capillaries, "network"),
                (capillaries, "eye_layers"),
                (wiring, "eye_plan"),
            ):
                patched.setattr(module, name, not_to_be_built)
            sim.finalize()

    monkeypatch.chdir(tmp_path)
    finalized(tmp_path / "no_field", [])
    assert sorted(path.name for path in (tmp_path / "no_field").iterdir()) == eye_files(SEED)
    finalized(None, FIELDS)
    assert [path.name for path in tmp_path.iterdir()] == ["no_field"]
    with pytest.raises(
        pytest.fail.Exception, match="the capillary beds of a field are built"
    ):
        finalized(tmp_path / "with_fields", FIELDS)


def test_what_is_found_only_where_a_field_is_built_is_refused_there(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Whether the halo is wide enough for a field beside the fovea is found where the
    field is built, against the lines at which the beds of this eye end about the
    fovea, and whether the shares of the pathways add up, or whether vessels of this eye
    could come to cross where they wind under side trees, is for the plan of the eye to
    say: none is looked at when the model is set up. All are refused where the
    fields are built, with the name of the entry that asks for them, the first also with
    the number of the field, and by then the network of the eye is written."""
    # the eye passes for a finished one after its first steps, with the observer and
    # with the module that builds a field
    monkeypatch.setattr(dataset, "unfinished", lambda state: "")
    monkeypatch.setattr(capillaries, "unfinished", lambda state: "")
    refused = (
        (
            {"halo": 0.1},
            r"vessel_network_observer.capillary_fields, field 0: A field of 0.3 mm at "
            r"\(0.8, 0.0\) .*the halo of 0.1 mm is too small for this field",
        ),
        (
            {"venous_kinds": [0.5, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1]},
            "^vessel_network_observer.capillary_fields: Parameter 'venous_kinds' of the "
            "capillary beds takes the shares",
        ),
        (
            {"side_trees": 1, "side_tree_meander_um": 24.0},
            "^vessel_network_observer.capillary_fields: Parameter 'side_tree_meander_um' of "
            "the capillary beds is 24.0, and with it the drawn vessels of this eye could come "
            "to cross",
        ),
    )
    for case, (beds, message) in enumerate(refused):
        directory = tmp_path / f"results_{case}"
        sim, _ = build(
            observer={
                "output_directory": str(directory),
                "capillary_fields": [0.8, 0.0, 0.3],
            },
            retinal_vasculature={"capillaries": beds},
        )
        sim.take_steps(10)
        with pytest.raises(ValueError, match=message):
            sim.finalize()
        assert sorted(path.name for path in directory.iterdir()) == eye_files(SEED)


def test_the_fields_are_held_to_the_eye_wherever_the_observer_stands() -> None:
    """The observer checks its fields against the eye when every component is set up,
    so it may be listed before the component that grows the eye."""

    def observer_first(fields: List[Any]) -> VesselNetworkObserver:
        observer = VesselNetworkObserver()
        InteractiveContext(
            components=[observer, RetinalVasculature()],
            configuration=configuration(vessel_network_observer={"capillary_fields": fields}),
            logging_verbosity=0,
        )
        return observer

    listed = observer_first([0.0, 0.0, "1.5", 2, 0.5, 3])
    assert listed.capillary_fields == [(0.0, 0.0, 1.5), (2.0, 0.5, 3.0)]
    assert all(type(number) is float for field in listed.capillary_fields for number in field)
    with pytest.raises(ValueError, match="capillary_fields, field 0: A field of 1.0 mm"):
        observer_first([13.0, 3.0, 1.0])


def test_a_field_is_written_of_the_eye_of_the_longest_seed(tmp_path: Path) -> None:
    """What builds a field takes a seed as the growth engine does: a whole number of
    any length, far beyond 64 bits. The eye of a seed of 215 digits, the longest whose
    field files can be named, is grown to its end and its field is written. One of the
    files has a name of the 255 characters that a file system holds, the four read
    back as a network, and the seed stands in the description digit for digit: that of
    the network, that of its layers and that of the eye of which it is a field."""
    seed = 10**214 + 3
    assert len(str(seed)) == 215 and seed >= 2**64 and int(float(seed)) != seed
    try:
        held = os.pathconf(tmp_path, "PC_NAME_MAX")
    except (AttributeError, OSError, ValueError):
        held = LONGEST_FILE_NAME
    if held < LONGEST_FILE_NAME:
        pytest.skip(f"the file system of {tmp_path} holds names of {held} characters")

    directory = tmp_path / "results"
    sim, vasculature = build(
        seed=seed,
        observer={"output_directory": str(directory), "capillary_fields": [0.0, 0.0, 0.2]},
    )
    simulation.run_development(sim)
    sim.finalize()
    assert vasculature.seed == seed and not dataset.unfinished(vasculature.state)
    written = sorted(path.name for path in directory.iterdir())
    assert written == sorted(eye_files(seed) + field_files(seed, 0))
    assert max(map(len, written)) == LONGEST_FILE_NAME

    nodes, segments, meta, layer_grid = interchange.load(
        directory / f"capillaries_seed{seed}_field0"
    )
    interchange.validate(nodes, segments, meta, layer_grid)
    assert (segments["kind"] == interchange.CAPILLARY).sum() > 2000
    of_the_layers = meta["parameters"]["layers"]["seed"]
    for said in (meta["seed"], meta["provenance"]["seed"], of_the_layers):
        assert said == seed and type(said) is int
    eye = network.load_network(directory / f"vessel_network_seed{seed}.parquet")
    assert eye.attrs["metadata"]["seed"] == seed
    pd.testing.assert_frame_equal(eye, vasculature.vessel_nodes())


##########################
# Shipped specifications #
##########################


@pytest.fixture(scope="module")
def shipped() -> SimpleNamespace:
    """The default specification run in process from its start to its end."""
    with open(simulation.DEFAULT_SPEC) as f:
        spec = yaml.safe_load(f)
    alarms: List[str] = []
    sink = logger.add(
        lambda message: alarms.append(message.record["message"]), level="WARNING"
    )
    try:
        sim = simulation.build_vasculature_simulation()
        vasculature = simulation.get_vasculature(sim)
        steps = simulation.run_development(sim)
        sim.run()
    finally:
        logger.remove(sink)
    return SimpleNamespace(
        sim=sim,
        spec=spec,
        vasculature=vasculature,
        steps=steps,
        nodes=vasculature.vessel_nodes(),
        alarms=alarms,
    )


def test_default_specification_completes_with_a_margin(shipped: SimpleNamespace) -> None:
    time = shipped.spec["configuration"]["time"]
    start, end = pd.Timestamp(**time["start"]), pd.Timestamp(**time["end"])
    vasculature = shipped.vasculature
    assert vasculature.seed == shipped.spec["configuration"]["randomness"]["random_seed"]
    assert vasculature.development_complete
    assert vasculature.developmental_day == pytest.approx(shipped.steps * time["step_size"])
    assert vasculature.state["time_days"] == pytest.approx(vasculature.developmental_day)
    assert vasculature.developmental_day <= 0.85 * (end - start) / pd.Timedelta(days=1)
    assert shipped.sim.current_time >= end
    assert shipped.alarms == []

    elements = shipped.sim.get_population(ELEMENT_COLUMNS)
    assert len(elements) == vasculature.n_elements
    assert elements["perfused"].mean() > 0.9
    for vessel_type in VESSEL_TYPES:
        assert elements.loc[elements["vessel_type"] == vessel_type, "radius"].notna().any()
    pd.testing.assert_frame_equal(shipped.nodes, simulation.get_vessel_nodes(shipped.sim))


def test_helpers_step_the_default_specification() -> None:
    sim = simulation.build_vasculature_simulation()
    vasculature = simulation.get_vasculature(sim)
    assert simulation.run_development(sim, max_steps=12) == 12
    assert not vasculature.development_complete
    nodes = simulation.get_vessel_nodes(sim)
    assert len(nodes) > 0 and set(network.NODE_DTYPES) <= set(nodes.columns)
    assert len(sim.get_population(ELEMENT_COLUMNS)) == vasculature.n_elements


def test_default_specification_states_the_defaults_of_the_engine() -> None:
    """The spec repeats a few engine parameters for its readers; they must not drift. One
    value of it is no default: a field that is listed there is built with side trees, which
    the parameters of the capillary beds leave out."""
    with open(simulation.DEFAULT_SPEC) as f:
        section = yaml.safe_load(f)["configuration"]["retinal_vasculature"]
    assert section["plexus"], "the spec shows the parameters a user is likely to change"
    defaults = RetinalVasculature.CONFIGURATION_DEFAULTS["retinal_vasculature"]
    assert set(section) <= set(defaults)
    assert section.pop("capillaries") == {"side_trees": 1}
    assert defaults["capillaries"]["side_trees"] == bed_params.PARAMS["side_trees"] == 0
    for name, value in section.items():
        stated = value if isinstance(value, dict) else {name: value}
        engine = defaults[name] if isinstance(value, dict) else defaults
        for parameter, written in stated.items():
            assert written == engine[parameter], parameter


def test_default_specification_grows_the_eyes_of_the_engine_as_it_is(
    shipped: SimpleNamespace,
) -> None:
    """Its step size is the one at which the front advances by the engine's own step:
    a seed is the same eye in the default model and in ``network.generate``."""
    vasculature = shipped.vasculature
    assert vasculature.plexus_params == plexus.PARAMS
    assert vasculature.geometry_params == geometry.GEOMETRY_PARAMS
    metadata = shipped.nodes.attrs["metadata"]
    assert metadata["plexus_parameters"] == plexus.PARAMS
    assert metadata["geometry_parameters"] == geometry.GEOMETRY_PARAMS


def test_seed_and_overrides_of_the_helper() -> None:
    sim = simulation.build_vasculature_simulation(
        seed=SEED, overrides={"retinal_vasculature": {"plexus": COARSE_PLEXUS}}
    )
    vasculature = simulation.get_vasculature(sim)
    assert vasculature.seed == SEED
    assert vasculature.state["params"]["h"] == COARSE_PLEXUS["h"]
    # what the override does not name keeps the value of the spec
    assert vasculature.state["params"]["disc"] == plexus.PARAMS["disc"]
    with pytest.raises(ValueError, match="RetinalVasculature"):
        simulation.get_vasculature(InteractiveContext(logging_verbosity=0))


def test_a_batch_grows_an_eye_without_the_vessels_of_the_way(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, grown: SimpleNamespace
) -> None:
    """What evaluates finished eyes does not pay for calibers and courses on the way:
    the same eye, with the geometry computed before the first step and at the end,
    whatever interval the specification asks for."""
    with open(simulation.DEFAULT_SPEC) as f:
        spec = yaml.safe_load(f)
    spec["configuration"]["retinal_vasculature"]["plexus"].update(COARSE_PLEXUS)
    spec["configuration"]["retinal_vasculature"]["geometry_interval"] = 7
    path = tmp_path / "coarse.yaml"
    path.write_text(yaml.safe_dump(spec))
    computed: List[int] = []
    compute = geometry.vessel_nodes

    def counted(state: dict, params: Optional[dict] = None) -> pd.DataFrame:
        computed.append(state["step"])
        return compute(state, params)

    monkeypatch.setattr(geometry, "vessel_nodes", counted)
    nodes = simulation.grow_eye(path, seed=SEED)
    assert computed == [0, grown.steps]
    pd.testing.assert_frame_equal(nodes, grown.final_nodes)
    assert nodes.attrs["metadata"]["seed"] == SEED
    assert nodes.attrs["metadata"]["development_complete"]


def test_seeds_are_read_from_a_list_as_a_command_is_given_it() -> None:
    assert simulation.seed_list("101,102") == [101, 102]
    assert simulation.seed_list(" 7, 8 ,,9,") == [7, 8, 9]
    assert simulation.seed_list("") == []
    for wrong in ("1,two", "3.5", "-4", "1;2"):
        with pytest.raises(ValueError, match="whole number from 0 up"):
            simulation.seed_list(wrong)


def test_the_helper_seeds_a_specification_that_names_no_seed(tmp_path: Path) -> None:
    with open(simulation.DEFAULT_SPEC) as f:
        spec = yaml.safe_load(f)
    del spec["configuration"]["randomness"]  # Vivarium then takes its default seed
    path = tmp_path / "no_seed.yaml"
    path.write_text(yaml.safe_dump(spec))
    sim = simulation.build_vasculature_simulation(
        path, seed=SEED, overrides={"retinal_vasculature": {"plexus": COARSE_PLEXUS}}
    )
    assert simulation.get_vasculature(sim).seed == SEED

    seeded = simulation.with_seed(spec, SEED)
    assert seeded["configuration"]["randomness"] == {"random_seed": SEED}
    assert "randomness" not in spec["configuration"], "the specification given is changed"
    # a seed that is named is replaced, and the rest of its section is kept
    seeded["configuration"]["randomness"]["key_columns"] = ["entrance_time"]
    assert simulation.with_seed(seeded, SEED + 1)["configuration"]["randomness"] == {
        "random_seed": SEED + 1,
        "key_columns": ["entrance_time"],
    }
    assert seeded["configuration"]["randomness"]["random_seed"] == SEED


FIRST_STEPS = 12


@pytest.mark.parametrize(
    "seed, plexus_parameters",
    [(seed, COARSE_PLEXUS) for seed in range(1, 41)] + [(15, {}), (40, {})],
    ids=[f"coarse-{seed}" for seed in range(1, 41)] + ["default-15", "default-40"],
)
def test_the_default_model_takes_its_first_steps_whatever_the_seed(
    seed: int, plexus_parameters: Dict[str, float]
) -> None:
    """The first steps are where an eye has least to draw: the vessels of its nerve
    head and the first that leave the disc. The vessels are drawn at every one of these
    steps, for every seed, without an error or a warning. Development then goes on, past
    the step from which the engine no longer waits for the plexus to close round the
    macula, to the first vessel table that the model computes on its own schedule."""
    sim = simulation.build_vasculature_simulation(
        seed=seed, overrides={"retinal_vasculature": {"plexus": plexus_parameters}}
    )
    vasculature = simulation.get_vasculature(sim)
    assert vasculature.geometry_interval == GEOMETRY_INTERVAL > FIRST_STEPS
    alarms: List[str] = []
    segments: List[int] = []

    def keep(message: Any) -> None:
        if message.record["extra"].get("component") == vasculature.name:
            alarms.append(message.record["message"])

    def drawn(step: int) -> pd.DataFrame:
        """The vessel table of the present step, which has to be a pair of trees."""
        nodes = vasculature.vessel_nodes()
        assert nodes.attrs["metadata"]["step"] == vasculature.state["step"] == step
        assert sorted(nodes.loc[nodes["parent"] < 0, "vtype"]) == list(VESSEL_TYPES)
        assert np.isfinite(nodes[["x", "y", "radius", "flow"]].to_numpy()).all()
        assert (nodes["radius"] > 0).all()
        assert nodes.attrs["anat"]["cup_radius"] > 0
        return nodes

    sink = logger.add(keep, level="WARNING")
    try:
        for step in range(FIRST_STEPS + 1):
            if step:
                sim.step()
            segments.append(network.summary(drawn(step))["segments"])
        sim.take_steps(GEOMETRY_INTERVAL - FIRST_STEPS)
        scheduled = vasculature.vessel_nodes(latest=True)
        pd.testing.assert_frame_equal(scheduled, drawn(GEOMETRY_INTERVAL))
        segments.append(network.summary(scheduled)["segments"])
    finally:
        logger.remove(sink)
    assert alarms == [], "the vessel table was lost at a step"
    assert 0 < segments[0] < segments[FIRST_STEPS] < segments[-1]
    vessels = sim.get_population(ELEMENT_COLUMNS)["radius"].notna()
    assert vessels.sum() == (scheduled["site"] >= 0).sum() > len(VESSEL_TYPES)


#######################
# Command line runner #
#######################


def simulate_run(specification: Path, directory: Path) -> Path:
    """Run a model specification with ``simulate run`` in a process of its own, from an
    empty working directory, and give the results directory of the run. The run has to
    end by itself, complete the development of its eye and leave its working directory
    empty."""
    working_directory = directory / "working_directory"
    working_directory.mkdir()
    run = subprocess.run(
        [
            sys.executable,
            "-c",
            "from vivarium.interface.cli import simulate; simulate()",
            "run",
            str(specification),
            "-o",
            str(directory / "output"),
        ],
        cwd=working_directory,
        # the viewer of the specification would keep a window open after the last step
        env={**os.environ, "SDL_VIDEODRIVER": "dummy"},
        capture_output=True,
        text=True,
        timeout=600,
    )
    assert run.returncode == 0, run.stdout[-2000:] + run.stderr[-2000:]
    assert "Development complete" in run.stdout + run.stderr
    assert list(working_directory.iterdir()) == []
    (results,) = (directory / "output" / specification.stem).glob("*/results")
    return results


def test_simulate_run_writes_the_network_of_the_default_specification(
    shipped: SimpleNamespace, tmp_path: Path
) -> None:
    """The shipped specification asks for no field of the capillary beds. Its run writes
    the two files of the eye that it wrote before the package had capillary beds, and
    no other; the eye is the one of the engine, and its description holds nothing of
    the layers or of the beds.

    What has grown with the beds is the complete specification that the command writes
    beside a run: its sections of the layers and of the beds hold the names of the two
    dictionaries, every one and no other, each with its default but for the side trees that
    the shipped specification asks for, and its list of fields is empty."""
    observer = shipped.spec["configuration"]["vessel_network_observer"]
    assert observer["capillary_fields"] == []
    results = simulate_run(simulation.DEFAULT_SPEC, tmp_path)

    complete = yaml.safe_load((tmp_path / "output" / "model_specification.yaml").read_text())
    configured = complete["configuration"]
    component = configured["retinal_vasculature"]
    assert sorted(component) == ["capillaries", "geometry", "geometry_interval"] + [
        "layers",
        "plexus",
    ]
    for section, defaults in (
        ("layers", layers.LAYER_PARAMS),
        ("capillaries", {**bed_params.PARAMS, "side_trees": 1}),
    ):
        assert sorted(component[section]) == sorted(defaults), section
        assert component[section] == json.loads(json.dumps(defaults)), section
    assert configured["vessel_network_observer"]["capillary_fields"] == []

    seed = shipped.vasculature.seed
    assert sorted(path.name for path in results.iterdir()) == eye_files(seed)
    # the command line runner and the interactive context grow the same eye
    from_cli = network.load_network(results / f"vessel_network_seed{seed}.parquet")
    pd.testing.assert_frame_equal(from_cli, shipped.nodes)
    metadata = from_cli.attrs["metadata"]
    assert metadata["development_complete"] is True
    assert metadata["developmental_time_days"] == pytest.approx(
        shipped.vasculature.developmental_day
    )
    assert list(metadata) == DESCRIPTION_OF_AN_EYE


def test_the_side_trees_of_the_shipped_specification_change_no_file_of_its_run(
    tmp_path: Path,
) -> None:
    """The shipped specification asks for side trees and lists no field that would have
    them. Its run writes, byte for byte, the files of the same specification without that
    section, on a coarse plexus here, so that both take seconds."""
    with open(simulation.DEFAULT_SPEC) as f:
        spec = yaml.safe_load(f)
    settings = spec["configuration"]
    settings["retinal_vasculature"]["plexus"].update(COARSE_PLEXUS)
    written = {}
    for name in ("as_shipped", "without_the_section"):
        directory = tmp_path / name
        directory.mkdir()
        path = directory / "model.yaml"
        path.write_text(yaml.safe_dump(spec))
        written[name] = {
            file.name: file.read_bytes() for file in simulate_run(path, directory).iterdir()
        }
        settings["retinal_vasculature"].pop("capillaries", None)
    assert sorted(written["as_shipped"]) == eye_files(settings["randomness"]["random_seed"])
    assert written["as_shipped"] == written["without_the_section"]


def test_simulate_run_writes_the_network_of_a_field_that_a_specification_asks_for(
    tmp_path: Path,
) -> None:
    """The shipped specification with one field listed: the run writes the two files of the
    eye and the four of the field. They are a network of the exchange format, which reads
    back and passes its rules, and it is the network with side trees that the package builds
    of that field of the eye of the seed in this process. The eye has a coarse plexus and a
    small fine mesh, so that its side trees are few."""
    with open(simulation.DEFAULT_SPEC) as f:
        spec = yaml.safe_load(f)
    settings = spec["configuration"]
    of_the_plexus = {**COARSE_PLEXUS, "fine_axes": [1.8, 1.6]}
    settings["retinal_vasculature"]["plexus"].update(of_the_plexus)
    centre, side = (0.0, 0.0), 0.5
    settings["vessel_network_observer"]["capillary_fields"] = [*centre, side]
    path = tmp_path / "with_a_field.yaml"
    path.write_text(yaml.safe_dump(spec))
    results = simulate_run(path, tmp_path)

    seed = settings["randomness"]["random_seed"]
    assert sorted(path.name for path in results.iterdir()) == sorted(
        eye_files(seed) + field_files(seed, 0)
    )
    nodes, segments, meta, layer_grid = interchange.load(
        results / f"capillaries_seed{seed}_field0"
    )
    interchange.validate(nodes, segments, meta, layer_grid)
    assert meta["seed"] == seed and meta["format_version"] == interchange.FORMAT_VERSION
    assert meta["field"]["centre"] == list(centre) and meta["field"]["side"] == side
    assert (segments["kind"] == interchange.CAPILLARY).sum() > 2000
    assert meta["side_trees"]["field"]["pieces_saved"] > 500

    state = plexus.run(seed, of_the_plexus)
    table = network.vessel_network(state, seed)
    pd.testing.assert_frame_equal(
        network.load_network(results / f"vessel_network_seed{seed}.parquet"), table
    )
    expected = capillaries.network(state, table, centre, side, {"side_trees": 1})
    pd.testing.assert_frame_equal(nodes, expected[0], check_exact=True)
    pd.testing.assert_frame_equal(segments, expected[1], check_exact=True)
    assert meta == expected[2]
    for name, surface in expected[3].items():
        np.testing.assert_array_equal(layer_grid[name], surface)
