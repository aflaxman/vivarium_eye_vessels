"""Every model specification that ships with the package must run.

Each one is built exactly as written, with its own component list and the viewer left
in, stepped a few times and taken through the end-of-simulation and reporting phases,
which is where observers write and where the viewer could keep a window open.
"""

import os
import runpy
from pathlib import Path
from typing import Any, Iterator, List

import pygame
import pytest
import yaml
from vivarium import InteractiveContext

import vivarium_eye_vessels
from vivarium_eye_vessels.components.vessel_visualizer import MEMORY_VIDEO_DRIVERS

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
    built = {type(component).__name__ for component in simulation.list_components().values()}
    assert set(listed_components(specification)) <= built

    simulation.take_steps(3)
    simulation.finalize()
    simulation.report()

    assert not pygame.display.get_init(), "a window outlives the run"
    assert list(results_directory.iterdir()), "the run wrote no results"
    assert list(working_directory.iterdir()) == []
