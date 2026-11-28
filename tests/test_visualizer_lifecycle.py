"""The interactive visualizer must neither stop a run nor outlive it.

Three situations used to: a cylinder exclusion configured without a ``height``,
a window closed before the last step, and the end of a run on a machine that
has no display.
"""

from typing import Any, Dict, Iterator, List, Optional, Tuple

import numpy as np
import pytest
from vivarium import Component, InteractiveContext

from vivarium_eye_vessels.components.boundaries import (
    CylinderExclusion,
    EllipsoidContainment,
)
from vivarium_eye_vessels.components.particles import Particle3D

pygame = pytest.importorskip("pygame", reason="the visualizer extra is not installed")

from vivarium_eye_vessels.components.visualizer import (
    HEADLESS_VIDEO_DRIVERS,
    ParticleVisualizer3D,
)

CONFIGURATION: Dict[str, Any] = {
    "randomness": {"random_seed": 12345},
    "time": {
        "start": {"year": 2025, "month": 1, "day": 1},
        "end": {"year": 2025, "month": 1, "day": 2},
        "step_size": 0.05,
    },
    "population": {"population_size": 20},
    "ellipsoid_containment": {"a": 2.0, "b": 2.0, "c": 0.5},
    "visualization": {"screen_width": 320, "screen_height": 240},
}

CYLINDER: Dict[str, Any] = {
    "radius": 0.3,
    "center": [0.2, 0.0, 0.05],
    "direction": [0.0, 0.0, 1.0],
}


@pytest.fixture(autouse=True)
def memory_display(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Render to memory, and leave pygame shut down whatever the test did."""
    pygame.quit()
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    yield
    pygame.quit()


def make_simulation(
    cylinder: Optional[Dict[str, Any]] = None, with_ellipsoid: bool = True
) -> Tuple[InteractiveContext, ParticleVisualizer3D]:
    visualizer = ParticleVisualizer3D()
    components: List[Component] = [Particle3D()]
    configuration = dict(CONFIGURATION)
    if with_ellipsoid:
        components.append(EllipsoidContainment())
    if cylinder is not None:
        components.append(CylinderExclusion())
        configuration["cylinder_exclusion"] = cylinder
    components.append(visualizer)
    simulation = InteractiveContext(
        components=components, configuration=configuration, logging_verbosity=0
    )
    return simulation, visualizer


def fail_instead_of_waiting(milliseconds: int) -> None:
    raise AssertionError("the visualizer waits for a window that nobody can close")


@pytest.mark.parametrize(
    "cylinder, with_ellipsoid, expected_range",
    [
        # No height: the wireframe spans the ellipsoid (c = 0.5 about the origin),
        # seen from a cylinder center that sits 0.05 above the origin.
        (CYLINDER, True, (-0.55, 0.45)),
        # No height and no ellipsoid: one radius to either side of the center.
        (CYLINDER, False, (-0.3, 0.3)),
        # A height given by an older specification is drawn as it always was.
        ({**CYLINDER, "height": 0.4}, True, (0.0, 0.4)),
    ],
    ids=["spans-ellipsoid", "no-ellipsoid", "explicit-height"],
)
def test_cylinder_is_drawn_with_or_without_a_height(
    cylinder: Dict[str, Any], with_ellipsoid: bool, expected_range: Tuple[float, float]
) -> None:
    simulation, visualizer = make_simulation(cylinder, with_ellipsoid)

    assert visualizer.has_cylinder
    assert visualizer.cylinder_params["axial_range"] == pytest.approx(expected_range)

    low, high = expected_range
    middle = (low + high) / 2
    on_axis = np.array(CYLINDER["center"])
    points = np.array(
        [
            on_axis + [0.0, 0.0, middle],
            on_axis + [0.0, 0.0, high + 0.01],
            on_axis + [0.0, 0.0, low - 0.01],
            on_axis + [0.31, 0.0, middle],
        ]
    )
    assert visualizer._points_in_cylinder(points).tolist() == [True, False, False, False]

    # Drawing the wireframe and colouring the particles inside it must not raise.
    simulation.take_steps(2)
    simulation.finalize()


def test_closing_the_window_does_not_stop_the_run() -> None:
    simulation, visualizer = make_simulation(CYLINDER)
    simulation.step()
    assert not visualizer.window_closed

    pygame.event.post(pygame.event.Event(pygame.QUIT))
    simulation.take_steps(3)

    assert visualizer.window_closed
    simulation.finalize()


@pytest.mark.parametrize("driver", HEADLESS_VIDEO_DRIVERS)
def test_run_ends_by_itself_without_a_display(
    driver: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    simulation, visualizer = make_simulation()
    simulation.take_steps(2)

    # Without a display and without SDL_VIDEODRIVER, SDL falls back to its offscreen
    # driver: the variable alone does not tell whether a window exists.
    monkeypatch.delenv("SDL_VIDEODRIVER")
    monkeypatch.setattr(pygame.display, "get_driver", lambda: driver)
    monkeypatch.setattr(pygame.time, "wait", fail_instead_of_waiting)
    simulation.finalize()

    assert visualizer.window_closed


def test_final_frame_stays_until_the_user_closes_a_real_window(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    simulation, visualizer = make_simulation()
    simulation.take_steps(2)
    waits: List[int] = []

    def user_closes_the_window(milliseconds: int) -> None:
        waits.append(milliseconds)
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))

    monkeypatch.setattr(pygame.display, "get_driver", lambda: "x11")
    monkeypatch.setattr(pygame.time, "wait", user_closes_the_window)
    simulation.finalize()

    assert len(waits) == 1
    assert visualizer.window_closed
