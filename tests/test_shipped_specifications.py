"""Every model specification that ships with the package must run.

Each one is built exactly as written, with its own component list and the viewer left
in, stepped until its vessels have been computed and shown, and taken through the
end-of-simulation and reporting phases, which is where observers write and where the
viewer could keep a window open.
"""

import json
import os
import runpy
from pathlib import Path
from typing import Any, Iterator, List

import pygame
import pytest
import yaml
from vivarium import InteractiveContext

import vivarium_eye_vessels
from vivarium_eye_vessels.components.vasculature import (
    RetinalVasculature,
    VesselNetworkObserver,
)
from vivarium_eye_vessels.components.vessel_visualizer import (
    MEMORY_VIDEO_DRIVERS,
    VesselVisualizer,
)
from vivarium_eye_vessels.retina import network

SPECIFICATION_DIRECTORY = Path(vivarium_eye_vessels.__file__).parent / "model_specifications"
SPECIFICATIONS: List[Path] = sorted(SPECIFICATION_DIRECTORY.rglob("*.yaml"))
DEFAULT_SPECIFICATION = SPECIFICATION_DIRECTORY / "model_spec.yaml"


def component_entries(node: Any) -> Iterator[str]:
    """The component strings of a specification's nested ``components`` section."""
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for child in node.values():
            yield from component_entries(child)
    elif isinstance(node, list):
        for child in node:
            yield from component_entries(child)


def listed_components(specification: Path) -> List[str]:
    """The class names of the components that a specification lists."""
    components = yaml.safe_load(specification.read_text())["components"]
    return [entry.split("(")[0].split(".")[-1] for entry in component_entries(components)]


def test_default_specification_ships() -> None:
    assert DEFAULT_SPECIFICATION in SPECIFICATIONS
    assert "VesselVisualizer" in listed_components(DEFAULT_SPECIFICATION)


def test_default_specification_asks_for_no_field_of_the_capillary_beds() -> None:
    """The default model writes the arterioles and venules of its eye. It shows the
    option that adds the vessels of a field in depth, with their capillary beds, and
    lists no field, which is the default of the option: what its run writes is what it
    wrote before the package had capillary beds. Whoever lists a field there gets it with
    side trees, and with a deep bed of its own for every eye."""
    configuration = yaml.safe_load(DEFAULT_SPECIFICATION.read_text())["configuration"]
    assert configuration["vessel_network_observer"]["capillary_fields"] == []
    assert configuration["retinal_vasculature"]["capillaries"] == {
        "side_trees": 1,
        "deep_eyes_differ": 1,
        "halo": 1.85,
    }
    defaults = VesselNetworkObserver.CONFIGURATION_DEFAULTS["vessel_network_observer"]
    assert defaults["capillary_fields"] == []


def test_the_session_draws_to_memory() -> None:
    """Otherwise a specification with its viewer opens a window wherever there is a
    display, and matplotlib may ask for one (tests/conftest.py)."""
    assert os.environ.get("SDL_VIDEODRIVER") in MEMORY_VIDEO_DRIVERS
    assert os.environ.get("MPLBACKEND", "").lower() == "agg"


def test_the_session_draws_to_memory_whatever_the_environment_says(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A desktop session may name its video driver and an interactive backend."""
    monkeypatch.setenv("SDL_VIDEODRIVER", "x11")
    monkeypatch.setenv("MPLBACKEND", "TkAgg")
    runpy.run_path(str(Path(__file__).with_name("conftest.py")))
    assert os.environ["SDL_VIDEODRIVER"] in MEMORY_VIDEO_DRIVERS
    assert os.environ["MPLBACKEND"].lower() == "agg"


@pytest.mark.parametrize("specification", SPECIFICATIONS, ids=lambda path: path.stem)
def test_specification_runs_from_setup_to_report(
    specification: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail_instead_of_waiting(milliseconds: int) -> None:
        pytest.fail("the run waits for somebody to close a window")

    monkeypatch.setattr(pygame.time, "wait", fail_instead_of_waiting)
    # `simulate run` hands every run a results directory; nothing belongs in the
    # working directory.
    results_directory = tmp_path / "results"
    working_directory = tmp_path / "working_directory"
    results_directory.mkdir()
    working_directory.mkdir()
    monkeypatch.chdir(working_directory)

    simulation = InteractiveContext(
        str(specification),
        configuration={"output_data": {"results_directory": str(results_directory)}},
        logging_verbosity=0,
    )
    components = list(simulation.list_components().values())
    built = {type(component).__name__ for component in components}
    assert set(listed_components(specification)) <= built

    # far enough for the vessels to have been computed on schedule and shown twice
    vasculatures = [c for c in components if isinstance(c, RetinalVasculature)]
    viewers = [c for c in components if isinstance(c, VesselVisualizer)]
    intervals = [vasculature.geometry_interval for vasculature in vasculatures]
    intervals += [viewer.draw_interval for viewer in viewers]
    simulation.take_steps(max(intervals, default=1) + 2)
    for vasculature in vasculatures:
        shown = vasculature.vessel_nodes(latest=True)
        assert shown.attrs["metadata"]["step"] > 0
        assert network.summary(shown)["segments"] > 0
    for viewer in viewers:
        # a view that fails is closed and the run carries on: it must not have failed
        assert viewer.view_open and viewer.frames_drawn > 2
    simulation.finalize()
    simulation.report()

    assert not pygame.display.get_init(), "a window outlives the run"
    assert list(results_directory.iterdir()), "the run wrote no results"
    assert list(working_directory.iterdir()) == []
    # the capillary beds of a field are written of a finished eye only, and this run
    # ends while its eye develops
    assert not any(vasculature.development_complete for vasculature in vasculatures)
    assert list(results_directory.glob("capillaries_*")) == []
    # what is written says which eye it is: its landmarks and its traits
    for vasculature in vasculatures:
        description = results_directory / f"vessel_network_seed{vasculature.seed}.json"
        anatomy = json.loads(description.read_text())["anatomy"]
        assert 0 < anatomy["cup_radius"] < anatomy["disc_radius"]
        assert anatomy["eye"] == vasculature.state["anat"]["eye"]
