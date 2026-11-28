"""The retinal vasculature model as a Vivarium simulation.

``RetinalVasculature`` and ``VesselNetworkObserver`` are run in process, with a coarse
plexus that takes a few seconds to grow, and once through ``simulate run``. The shipped
specification is built through the V&V helpers.
"""

import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import pytest
import yaml
from loguru import logger
from vivarium import InteractiveContext

from vivarium_eye_vessels.components.vasculature import (
    ELEMENT_COLUMNS,
    ELEMENT_DTYPES,
    RetinalVasculature,
    VesselNetworkObserver,
)
from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    VESSEL_TYPES,
    geometry,
    network,
    plexus,
)
from vivarium_eye_vessels.vnv import simulation

# mm between tissue sites: about a quarter of the sites of the default plexus
COARSE_PLEXUS = {"h": 0.4, "h_macula": 0.3, "h_coarse": 1.0}
assert set(COARSE_PLEXUS) <= set(plexus.PARAMS), "the engine no longer has these parameters"
SEED = 11
STEP_DAYS = 2
MIDWAY_STEP = 40
SNAPSHOT_INTERVAL = 40
VOLUME_SHAPE = [60, 50, 6]
VOLUME_EXTENT = [[-9.0, 9.0], [-7.5, 7.5], [-0.9, 0.9]]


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

    # the engine's table is there from the start: nothing has grown but the two roots
    initial = grown.elements_before_first_step
    assert len(initial) == vasculature.n_elements == 2 * vasculature.n_sites
    assert initial["perfused"].sum() == len(VESSEL_TYPES)
    assert (initial.loc[initial["perfused"], "arrival_day"] == 0).all()
    assert initial["radius"].isna().all() and (initial["parent_id"] == -1).all()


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
    """A tree is its root alone before its first vessel forms, and may be so again in
    the first steps of an eye. In this one no channel ever reaches vessel level."""
    out_of_reach = 1e9  # mm^2 of tissue
    sim, vasculature = build(retinal_vasculature={"geometry": {"q_min": out_of_reach}})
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


def test_halving_the_step_keeps_the_time_to_completion(grown: SimpleNamespace) -> None:
    doubled = 2 * STEP_DAYS
    sim, vasculature = build(step_size=doubled)
    steps = simulation.run_development(sim)
    assert vasculature.developmental_day == steps * doubled
    assert vasculature.state["params"]["dt"] == pytest.approx(
        2 * grown.vasculature.state["params"]["dt"]
    )
    # the same eye takes the same time, to within the two steps that end a run,
    # in about twice the number of steps
    assert abs(grown.steps * STEP_DAYS - steps * doubled) <= 2 * doubled
    assert grown.steps > 1.8 * steps


def test_a_step_of_another_size_is_refused() -> None:
    sim, _ = build()
    sim.step()
    with pytest.raises(ValueError, match="days per step"):
        sim.step(pd.Timedelta(days=1))


def test_a_step_that_the_geometry_cannot_draw_is_a_step_without_vessels(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sim, vasculature = build()
    said: List[Tuple[str, str]] = []

    def keep(message: Any) -> None:
        record = message.record
        if record["extra"].get("component") == vasculature.name:
            said.append((record["level"].name, record["message"]))

    def nothing_to_draw(state: dict, params: Optional[dict] = None) -> pd.DataFrame:
        raise IndexError("no vessel to draw")

    sink = logger.add(keep, level="DEBUG")
    try:
        # a geometry that cannot draw an eye without vessels: the table is empty until
        # it draws one, and nobody is alarmed ...
        monkeypatch.setattr(geometry, "vessel_nodes", nothing_to_draw)
        nothing_grown = vasculature.vessel_nodes()
        assert len(nothing_grown) == 0
        assert set(network.NODE_DTYPES) <= set(nothing_grown.columns)
        assert nothing_grown.attrs["metadata"]["step"] == 0
        assert nothing_grown.attrs["anat"]["disc"] == list(vasculature.state["anat"]["disc"])
        sim.take_steps(3)
        assert len(vasculature.vessel_nodes()) == 0
        assert sim.get_population(ELEMENT_COLUMNS)["radius"].isna().all()
        assert {level for level, _ in said} == {"DEBUG"}
        monkeypatch.undo()
        sim.take_steps(8)
        assert len(vasculature.vessel_nodes()) > 0
        assert sim.get_population(ELEMENT_COLUMNS)["radius"].notna().any()
        assert {level for level, _ in said} == {"DEBUG"}

        # ... a step that it cannot draw after that has no vessels either, with a
        # warning, and the vessels are back at the next step that it can draw ...
        monkeypatch.setattr(geometry, "vessel_nodes", nothing_to_draw)
        sim.step()
        undrawn = vasculature.vessel_nodes()
        assert len(undrawn) == 0 and undrawn.attrs["metadata"]["step"] == 12
        assert sim.get_population(ELEMENT_COLUMNS)["radius"].isna().all()
        assert said[-1][0] == "WARNING" and "No vessel table at step 12" in said[-1][1]
        monkeypatch.undo()
        sim.step()
        pd.testing.assert_frame_equal(
            vasculature.vessel_nodes(),
            geometry.vessel_nodes(vasculature.state, vasculature.geometry_params),
        )
        assert sim.get_population(ELEMENT_COLUMNS)["radius"].notna().any()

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
    assert metadata["developmental_time_days"] == grown.steps * STEP_DAYS

    _, other = build(seed=SEED + 1)
    assert other.seed == SEED + 1
    assert other.n_sites != vasculature.n_sites or not np.allclose(
        other.state["pts"], vasculature.state["pts"]
    )


#################
# Configuration #
#################


def test_defaults_are_the_parameters_of_the_engine() -> None:
    sim, vasculature = build(plexus_parameters={})
    step = plexus.PARAMS["front_speed_mm_per_day"] * STEP_DAYS
    assert vasculature.plexus_params == {**plexus.PARAMS, "dt": step}
    assert vasculature.geometry_params == geometry.GEOMETRY_PARAMS

    def same_form(value: Any, default: Any) -> bool:
        if isinstance(default, tuple):
            return isinstance(value, tuple) and all(map(same_form, value, default))
        return type(value) is type(default)

    for name, default in {**plexus.PARAMS, **geometry.GEOMETRY_PARAMS}.items():
        value = {**vasculature.plexus_params, **vasculature.geometry_params}[name]
        assert same_form(value, default), name
    # the configuration tree itself holds plain lists, as a YAML file would
    tree = sim.configuration.retinal_vasculature.to_dict()
    assert "dt" not in tree["plexus"]
    for name, default in geometry.GEOMETRY_PARAMS.items():
        if isinstance(default, tuple):
            assert isinstance(tree["geometry"][name], list)


def test_overrides_reach_the_engine_in_its_own_form() -> None:
    disc = plexus.PARAMS["disc"]
    moved = [disc[0] - 0.2, disc[1] - 0.1]
    levels = [[0, 2], [5.5, 4]]
    as_yaml = yaml.safe_dump(
        {
            "plexus": {**COARSE_PLEXUS, "disc": moved, "relax_iters": 6.0},
            "geometry": {"smooth_levels": levels, "vein_ratio": "1.5"},
        }
    )
    overrides = yaml.safe_load(as_yaml)
    sim, vasculature = build(
        plexus_parameters=overrides["plexus"],
        retinal_vasculature={"geometry": overrides["geometry"]},
    )
    in_force = vasculature.state["params"]
    assert in_force["disc"] == tuple(moved) and isinstance(in_force["disc"], tuple)
    assert in_force["relax_iters"] == 6 and isinstance(in_force["relax_iters"], int)
    assert in_force["h"] == COARSE_PLEXUS["h"]
    # nested lists come back as the tuples of (flow, rounds) the geometry is given
    assert vasculature.geometry_params["smooth_levels"] == ((0.0, 2), (5.5, 4))
    assert [type(v) for v in vasculature.geometry_params["smooth_levels"][0]] == [float, int]
    assert vasculature.geometry_params["vein_ratio"] == 1.5

    # the disc of this eye is where the override puts it, give or take its variation
    spread = 2 * np.array(in_force["disc_sd"])
    assert (
        np.abs(vasculature.state["anat"]["disc"] - np.array(moved)) <= spread + 1e-12
    ).all()

    # the geometry in force draws the vessels
    sim.take_steps(15)
    nodes = vasculature.vessel_nodes()
    configured = geometry.vessel_nodes(vasculature.state, vasculature.geometry_params)
    pd.testing.assert_frame_equal(nodes, configured)
    assert not nodes["radius"].equals(geometry.vessel_nodes(vasculature.state)["radius"])
    assert nodes.attrs["metadata"]["geometry_parameters"]["vein_ratio"] == 1.5


@pytest.mark.parametrize(
    "settings, message",
    [
        (
            {"plexus_parameters": {"hh": 0.3}},
            "Unknown parameters in retinal_vasculature.plexus",
        ),
        (
            {"retinal_vasculature": {"geometry": {"q_minimum": 1.0}}},
            "Unknown parameters in retinal_vasculature.geometry",
        ),
        ({"plexus_parameters": {"dt": 0.1}}, "time.step_size"),
        ({"plexus_parameters": {"disc": 4.7}}, "must be a list"),
        ({"population": {"population_size": 100}}, "population_size to 0"),
    ],
)
def test_configuration_mistakes_are_named(settings: Dict[str, Any], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        build(**settings)


def test_geometry_interval_delays_the_radius_but_not_the_network() -> None:
    sim, vasculature = build(retinal_vasculature={"geometry_interval": 10})
    sim.take_steps(19)
    lagging = sim.get_population(ELEMENT_COLUMNS)
    current = expected_elements(vasculature)
    pd.testing.assert_series_equal(lagging["flow"], current["flow"])
    assert lagging["radius"].notna().sum() < current["radius"].notna().sum()
    sim.step()
    pd.testing.assert_series_equal(
        sim.get_population(ELEMENT_COLUMNS)["radius"],
        expected_elements(vasculature)["radius"],
    )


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
    assert metadata["developmental_time_days"] == grown.steps * STEP_DAYS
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
        assert nodes.attrs["metadata"]["developmental_time_days"] == step * STEP_DAYS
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


##########################
# Shipped specifications #
##########################


@pytest.fixture(scope="module")
def shipped() -> SimpleNamespace:
    """The default specification run in process from its start to its end."""
    with open(simulation.DEFAULT_SPEC) as f:
        spec = yaml.safe_load(f)
    sim = simulation.build_vasculature_simulation()
    vasculature = simulation.get_vasculature(sim)
    steps = simulation.run_development(sim)
    sim.run()
    return SimpleNamespace(
        sim=sim,
        spec=spec,
        vasculature=vasculature,
        steps=steps,
        nodes=vasculature.vessel_nodes(),
    )


def test_default_specification_completes_with_a_margin(shipped: SimpleNamespace) -> None:
    time = shipped.spec["configuration"]["time"]
    start, end = pd.Timestamp(**time["start"]), pd.Timestamp(**time["end"])
    vasculature = shipped.vasculature
    assert vasculature.seed == shipped.spec["configuration"]["randomness"]["random_seed"]
    assert vasculature.development_complete
    assert vasculature.developmental_day == shipped.steps * time["step_size"]
    assert vasculature.developmental_day <= 0.85 * (end - start) / pd.Timedelta(days=1)
    assert shipped.sim.current_time >= end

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
    """The spec repeats a few engine parameters for its readers; they must not drift."""
    with open(simulation.DEFAULT_SPEC) as f:
        section = yaml.safe_load(f)["configuration"]["retinal_vasculature"]
    assert section["plexus"], "the spec shows the parameters a user is likely to change"
    for name, value in section["plexus"].items():
        default = plexus.PARAMS[name]
        assert value == (list(default) if isinstance(default, tuple) else default), name
    for name, value in section.get("geometry", {}).items():
        assert value == geometry.GEOMETRY_PARAMS[name], name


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


@pytest.mark.parametrize(
    "seed, plexus_parameters",
    [(seed, COARSE_PLEXUS) for seed in range(1, 21)] + [(15, {})],
    ids=[f"coarse-{seed}" for seed in range(1, 21)] + ["default-15"],
)
def test_the_default_model_takes_its_first_steps_whatever_the_seed(
    seed: int, plexus_parameters: Dict[str, float]
) -> None:
    """A tree is not always more than its root in the first steps: that of seed 15 is
    back to its root alone at step 3, as is that of seed 5 with a coarse plexus at
    step 2, after vessels had been drawn."""
    sim = simulation.build_vasculature_simulation(
        seed=seed, overrides={"retinal_vasculature": {"plexus": plexus_parameters}}
    )
    vasculature = simulation.get_vasculature(sim)
    alarms: List[str] = []

    def keep(message: Any) -> None:
        if message.record["extra"].get("component") == vasculature.name:
            alarms.append(message.record["message"])

    sink = logger.add(keep, level="WARNING")
    try:
        sim.take_steps(12)
    finally:
        logger.remove(sink)
    assert vasculature.state["step"] == 12
    assert alarms == [], "the vessel table was lost at a step"
    assert network.summary(vasculature.vessel_nodes())["segments"] > 0


#######################
# Command line runner #
#######################


def test_simulate_run_writes_the_network_of_the_default_specification(
    shipped: SimpleNamespace, tmp_path: Path
) -> None:
    working_directory = tmp_path / "working_directory"
    working_directory.mkdir()
    run = subprocess.run(
        [
            sys.executable,
            "-c",
            "from vivarium.interface.cli import simulate; simulate()",
            "run",
            str(simulation.DEFAULT_SPEC),
            "-o",
            str(tmp_path / "output"),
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

    seed = shipped.vasculature.seed
    (results,) = (tmp_path / "output" / simulation.DEFAULT_SPEC.stem).glob("*/results")
    assert sorted(path.name for path in results.iterdir()) == [
        f"vessel_network_seed{seed}.json",
        f"vessel_network_seed{seed}.parquet",
    ]
    # the command line runner and the interactive context grow the same eye
    from_cli = network.load_network(results / f"vessel_network_seed{seed}.parquet")
    pd.testing.assert_frame_equal(from_cli, shipped.nodes)
    metadata = from_cli.attrs["metadata"]
    assert metadata["development_complete"] is True
    assert metadata["developmental_time_days"] == shipped.vasculature.developmental_day
