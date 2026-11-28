"""Every model specification that ships with the package must run.

Each one is built exactly as written, with its own component list, stepped a few
times and taken through the end-of-simulation and reporting phases, which is
where observers write and where an interactive component could block.
"""

from pathlib import Path
from typing import Any, Iterator, List

import pytest
import yaml
from vivarium import InteractiveContext

import vivarium_eye_vessels

SPECIFICATION_DIRECTORY = Path(vivarium_eye_vessels.__file__).parent / "model_specifications"
SPECIFICATIONS: List[Path] = sorted(SPECIFICATION_DIRECTORY.glob("*.yaml"))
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


def uses_visualizer(specification: Path) -> bool:
    components = yaml.safe_load(specification.read_text())["components"]
    return any(entry.startswith("visualizer.") for entry in component_entries(components))


def test_default_specification_ships() -> None:
    assert DEFAULT_SPECIFICATION in SPECIFICATIONS


@pytest.mark.parametrize("specification", SPECIFICATIONS, ids=lambda path: path.stem)
def test_specification_runs_from_setup_to_report(
    specification: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    if uses_visualizer(specification):
        pygame = pytest.importorskip("pygame", reason="the visualizer extra is not installed")
        pygame.quit()
        monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")

    # `simulate run` hands every run a results directory; some observers write into
    # the working directory instead.
    results_directory = tmp_path / "results"
    results_directory.mkdir()
    monkeypatch.chdir(tmp_path)

    simulation = InteractiveContext(
        str(specification),
        configuration={"output_data": {"results_directory": str(results_directory)}},
        logging_verbosity=0,
    )
    simulation.take_steps(3)
    simulation.finalize()
    simulation.report()
