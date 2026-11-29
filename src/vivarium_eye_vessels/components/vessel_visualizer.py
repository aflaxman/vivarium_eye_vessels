"""A view of the retina while its vessels develop.

:class:`VesselVisualizer` shows, in a pygame window, the eye that a
:class:`~vivarium_eye_vessels.components.vasculature.RetinalVasculature` grows: the
arteriole and venule trees, the tissue that the plexus front has yet to reach and the
capillary plexus behind the front. It only looks: closing it, or running where there is
no display, leaves the simulation and its results as they are without it.
"""

from __future__ import annotations

import gc
import os
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from vivarium import Component
from vivarium.framework.engine import Builder
from vivarium.framework.event import Event

from vivarium_eye_vessels.components.vasculature import RetinalVasculature
from vivarium_eye_vessels.retina import ARTERY, VEIN, VESSEL_TYPES

try:
    import pygame
except ModuleNotFoundError:
    # pygame is a requirement of the package; where it is missing all the same,
    # the model runs unseen
    pygame = None

# SDL video drivers that render to memory: nobody sees their window or can close it.
MEMORY_VIDEO_DRIVERS = ("dummy", "offscreen")

# A wide vessel is painted as a chain of polygons of at most this many segments each,
# because filling a polygon costs its number of corners times its height.
PIECE_SEGMENTS = 12

ZOOM_STEP = 1.25
ZOOM_LIMITS = (0.5, 64.0)  # relative to the view of the whole retina
PAN_STEP = 0.1  # of the shorter side of the window, per key press
VIEW_MARGIN = 0.03  # of the retina, left free around it in the view of the whole retina
IDLE_MILLISECONDS = 15  # between two looks at the event queue while paused or held open
MAX_SUPERSAMPLING = 4
FONT_SIZE = 22
FOVEA_MARK = 5  # pixels from the centre of the cross on the fovea to the end of an arm
SCALE_BAR_LENGTHS = (0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0)  # mm
SCALE_BAR_PIXELS = 150  # the scale bar is the longest of these lengths that is not longer

SHOWN_BY_DEFAULT = {"arteries": True, "veins": True, "tissue": True, "plexus": True}
DEFAULT_COLORS = {
    "background": [10, 9, 12],
    "artery": [227, 73, 72],
    "vein": [42, 120, 214],
    "tissue": [84, 80, 92],
    "plexus": [52, 36, 42],
    "landmark": [214, 196, 120],
    "text": [205, 205, 205],
}
LAYER_OF_TYPE = {ARTERY: "arteries", VEIN: "veins"}
COLOR_OF_TYPE = {ARTERY: "artery", VEIN: "vein"}

KEY_HINTS = (
    "Space pause",
    "N one step",
    "wheel + - zoom",
    "drag arrows move",
    "R whole retina",
    "A V T P layers",
    "S save picture",
    "H hints",
    "Esc close",
)


@dataclass(frozen=True)
class _Paths:
    """The vessels as runs of points: one run per path from a branch point to a tip."""

    node: np.ndarray  # (p,) row of each point's node in the vessel table
    points: np.ndarray  # (p, 2) mm
    radius: np.ndarray  # (p,) lumen radius of the vessel at each point, mm
    before: np.ndarray  # (p,) the previous point of the path (the point itself at its start)
    after: np.ndarray  # (p,) the next point of the path (the point itself at its end)
    # (q, PIECE_SEGMENTS + 1) the points of each piece of a path, its last point repeated
    # to fill the row; neighbouring pieces share a point
    pieces: np.ndarray
    piece_type: np.ndarray  # (q,) vessel type


@dataclass(frozen=True)
class _Scene:
    """What there is to paint at one step of development, in mm."""

    step: int
    day: float
    complete: bool
    vessels_step: int  # the step of development at which the vessels were as shown
    unreached: np.ndarray  # (k, 2) tissue sites that neither system perfuses yet
    channels: np.ndarray  # (m, 4) both ends of the capillary-level channels of the plexus
    paths: _Paths
    segments: int
    length_mm: float


@dataclass
class _View:
    """The part of the retina that is shown: its centre in mm and the magnification
    relative to the view that shows the whole retina."""

    center_x: float
    center_y: float
    zoom: float = 1.0


def _vessel_paths(nodes: pd.DataFrame) -> _Paths:
    """Order the nodes of a vessel table along paths that can be painted in one stroke.

    A path starts at a root or a branch point and follows the widest child at every
    branch point down to a tip. Its first point is the node it branches from.
    """
    position = np.column_stack(
        [nodes["x"].to_numpy(dtype=float), nodes["y"].to_numpy(dtype=float)]
    )
    radius = nodes["radius"].to_numpy(dtype=float)
    parent = _parent_rows(nodes)
    downstream = np.flatnonzero(parent >= 0)  # a node with a parent is the end of a segment
    if len(downstream) == 0:
        nothing = np.empty(0, dtype=np.intp)
        no_pieces = np.empty((0, PIECE_SEGMENTS + 1), dtype=np.intp)
        return _Paths(
            nothing, np.empty((0, 2)), np.empty(0), nothing, nothing, no_pieces, nothing
        )

    by_parent = downstream[np.lexsort((radius[downstream], parent[downstream]))]
    widest = np.r_[parent[by_parent][1:] != parent[by_parent][:-1], True]
    continues = np.zeros(len(nodes), dtype=bool)
    continues[by_parent[widest]] = True
    continues &= parent[np.maximum(parent, 0)] >= 0  # every child of a root starts a path

    # the start of every node's path and the node's place on it, by pointer jumping
    head = np.where(continues, parent, np.arange(len(nodes)))
    rank = continues.astype(np.int64)
    while True:
        further = head[head]
        if np.array_equal(further, head):
            break
        rank += rank[head]
        head = further

    ordered = downstream[np.lexsort((rank[downstream], head[downstream]))]
    first = np.flatnonzero(np.r_[True, head[ordered][1:] != head[ordered][:-1]])
    point = np.insert(ordered, first, parent[ordered[first]])
    start = first + np.arange(len(first))
    stop = np.r_[start[1:], len(point)]
    caliber_of = point.copy()
    caliber_of[start] = ordered[first]  # a path leaves its branch point at its own caliber

    path_of_point = np.repeat(np.arange(len(start)), stop - start)
    index = np.arange(len(point))
    pieces = -(-(stop - start - 1) // PIECE_SEGMENTS)  # per path, rounded up
    path_of_piece = np.repeat(np.arange(len(start)), pieces)
    nth_piece = np.arange(len(path_of_piece)) - np.repeat(np.cumsum(pieces) - pieces, pieces)
    piece_start = start[path_of_piece] + nth_piece * PIECE_SEGMENTS
    in_piece = piece_start[:, None] + np.arange(PIECE_SEGMENTS + 1)
    return _Paths(
        node=point,
        points=position[point],
        radius=radius[caliber_of],
        before=np.maximum(index - 1, start[path_of_point]),
        after=np.minimum(index + 1, stop[path_of_point] - 1),
        pieces=np.minimum(in_piece, stop[path_of_piece, None] - 1),
        piece_type=nodes["vtype"].to_numpy()[ordered[first]][path_of_piece],
    )


def _parent_rows(nodes: pd.DataFrame) -> np.ndarray:
    """Row of every node's parent in the table, -1 for a node without one."""
    parent_id = nodes["parent"].to_numpy()
    return np.where(parent_id >= 0, nodes.index.get_indexer(parent_id), -1)


def _segment_count_and_length(nodes: pd.DataFrame) -> tuple[int, float]:
    """Number of vessel segments in a node table and their total length in mm."""
    parent = _parent_rows(nodes)
    downstream = np.flatnonzero(parent >= 0)
    axes = [axis for axis in ("x", "y", "z") if axis in nodes]
    position = np.column_stack([nodes[axis].to_numpy(dtype=float) for axis in axes])
    run = position[downstream] - position[parent[downstream]]
    return len(downstream), float(np.sqrt((run * run).sum(axis=1)).sum())


def _capillary_channels(state: dict[str, Any], nodes: pd.DataFrame) -> np.ndarray:
    """Both ends (x, y, x, y in mm) of the perfused channels that are not vessels.

    Every perfused site is supplied through one channel of the plexus and drained
    through another. The channels that the node table draws as vessels are left out.
    """
    sites = np.asarray(state["pts"], dtype=float)
    vessel_site, vessel_type = nodes["site"].to_numpy(), nodes["vtype"].to_numpy()
    ends = []
    for system in VESSEL_TYPES:
        tree = state["trees"][system]
        is_vessel = np.zeros(len(sites), dtype=bool)
        is_vessel[vessel_site[(vessel_type == system) & (vessel_site >= 0)]] = True
        site = np.flatnonzero(tree.attached & (tree.par >= 0) & ~is_vessel)
        ends.append(np.column_stack([sites[site], sites[tree.par[site]]]))
    return np.vstack(ends)


def _rasterize_segments(
    pixels: np.ndarray,
    x0: np.ndarray,
    y0: np.ndarray,
    x1: np.ndarray,
    y1: np.ndarray,
    color: int,
) -> None:
    """Set the pixels under many straight segments at once: one pixel wide, not smoothed.

    ``pixels`` is indexed [column, row] as pygame's surface arrays are. The ends are in
    pixels and may lie outside the array.
    """
    width, height = pixels.shape
    low_x, high_x = np.minimum(x0, x1), np.maximum(x0, x1)
    low_y, high_y = np.minimum(y0, y1), np.maximum(y0, y1)
    within = (low_x >= 0) & (high_x <= width - 1) & (low_y >= 0) & (high_y <= height - 1)
    partly = (high_x >= 0) & (low_x <= width - 1) & (high_y >= 0) & (low_y <= height - 1)
    partly &= ~within
    column, row = _pixels_along(x0[within], y0[within], x1[within], y1[within])
    pixels[column, row] = color
    # only a segment that crosses the edge has pixels to be left out
    column, row = _pixels_along(x0[partly], y0[partly], x1[partly], y1[partly])
    inside = (column >= 0) & (column < width) & (row >= 0) & (row < height)
    pixels[column[inside], row[inside]] = color


def _pixels_along(
    x0: np.ndarray, y0: np.ndarray, x1: np.ndarray, y1: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Column and row of one pixel per step along the longer side of every segment."""
    run_x, run_y = x1 - x0, y1 - y0
    steps = np.ceil(np.maximum(np.abs(run_x), np.abs(run_y))).astype(np.intp)
    samples = steps + 1
    owner = np.repeat(np.arange(len(samples)), samples)
    nth = np.arange(len(owner)) - np.repeat(np.cumsum(samples) - samples, samples)
    fraction = nth / np.maximum(steps, 1)[owner]
    column = np.rint(x0[owner] + fraction * run_x[owner]).astype(np.intp)
    row = np.rint(y0[owner] + fraction * run_y[owner]).astype(np.intp)
    return column, row


@contextmanager
def _collector_at_rest() -> Iterator[None]:
    """Hold the garbage collector off while a block makes thousands of short-lived lists.

    pygame takes the corners of a shape as one list per corner. So many young lists set
    off collections that find nothing to free, which doubled the cost of painting the
    vessels.
    """
    was_enabled = gc.isenabled()
    gc.disable()
    try:
        yield
    finally:
        if was_enabled:
            gc.enable()


def _lines_of(phrases: tuple[str, ...], font: pygame.font.Font, width: int) -> list[str]:
    """The phrases in their order, three spaces apart, on as many lines as it takes for
    none to be wider than ``width`` pixels (a phrase that is wider has a line to itself)."""
    lines = [phrases[0]]
    for phrase in phrases[1:]:
        longer = f"{lines[-1]}   {phrase}"
        if font.size(longer)[0] <= width:
            lines[-1] = longer
        else:
            lines.append(phrase)
    return lines


def _whole_number(value: Any, name: str, lowest: int, highest: int | None = None) -> int:
    try:
        number = float(value)
    except (TypeError, ValueError):
        number = float("nan")
    in_range = number >= lowest and (highest is None or number <= highest)
    if isinstance(value, bool) or not (number.is_integer() and in_range):
        limits = f"at least {lowest}" if highest is None else f"from {lowest} to {highest}"
        raise ValueError(f"{name} must be a whole number {limits}, got {value!r}.")
    return int(number)


def _switch(value: Any, name: str) -> bool:
    if not isinstance(value, bool):
        raise ValueError(f"{name} must be true or false, got {value!r}.")
    return value


def _pixel_size(value: Any, name: str) -> tuple[int, int]:
    try:
        width, height = value
    except (TypeError, ValueError):
        raise ValueError(
            f"{name} must be [width, height] in pixels, got {value!r}."
        ) from None
    return _whole_number(width, name, 1), _whole_number(height, name, 1)


def _color(value: Any, name: str) -> tuple[int, int, int]:
    try:
        red, green, blue = (_whole_number(channel, name, 0, 255) for channel in value)
    except (TypeError, ValueError):
        raise ValueError(
            f"{name} must be [red, green, blue] with whole numbers from 0 to 255, "
            f"got {value!r}."
        ) from None
    return red, green, blue


def _named_values(value: Any, defaults: dict[str, Any], section: str) -> dict[str, Any]:
    """A configured section as a dict, refusing names that the component does not have."""
    unknown = sorted(set(value) - set(defaults)) if isinstance(value, dict) else None
    if unknown is None or unknown:
        raise ValueError(
            f"{section} takes values for {sorted(defaults)}, got "
            f"{unknown if unknown else value!r}."
        )
    return value


class VesselVisualizer(Component):
    """Shows the retina of a :class:`RetinalVasculature` in a window while it develops.

    The picture is the fundus as a photograph of a right eye shows it: the model's x
    to the right, so the optic disc lies right of the fovea, and y (superior) up.
    Arteries are red and veins blue, as wide as their lumen and never thinner than one
    pixel; arteries are painted over veins. A ring marks the edge of the optic disc and
    a cross the fovea. Two more layers show the plexus front advance: tissue sites that
    it has not reached are faint dots, and behind it the perfused channels at capillary
    level form a faint mesh. The line at the top gives the day and the step of
    development, the number of vessel segments and their total length; a scale bar is
    in the corner beside it.

    **The vessels in the window are those that the vasculature computed last.** Their
    geometry costs much more than a picture, so the vasculature computes it every
    ``retinal_vasculature.geometry_interval`` steps while the eye develops. Between
    two computations the window shows tissue and plexus as they are and the vessels of
    the last one, and the line at the top says of which step they are. The finished
    network is always shown as it is.

    **Controls**

    =========================  =====================================================
    Esc, Q or closing the      close the view; the simulation carries on without it
    window
    Space                      pause and resume the simulation
    N                          while paused: advance one step
    mouse wheel, + and -       zoom in and out (the wheel about the pointer)
    drag, arrow keys           move the view
    R                          back to the whole retina
    A, V, T, P                 show or hide arteries, veins, tissue sites not yet
                               reached, and the capillary plexus
    S                          save the picture as it is shown, as a PNG file
    H                          show or hide the line of key hints
    =========================  =====================================================

    **Without a display** the component switches itself off with one line in the log
    and the simulation runs as it does without it; the same happens when pygame is
    not installed, and with ``open_window`` set to false. With
    ``SDL_VIDEODRIVER=dummy`` it draws to memory instead, which is how tests and
    timings exercise it. A window that nobody can see is never waited for, and it
    cannot be paused. Should the view fail while the simulation runs, it is closed with
    the error in the log and the simulation carries on.

    **At the end of the simulation** the window stays open until it is closed (or the
    run is interrupted with Ctrl-C) if ``hold_at_end`` is set and a display shows it.
    That is the last thing to happen at the end: the other components have written
    their results by then.

    **Pictures without a window.** :meth:`render_frame` paints the retina as it is now
    on a surface of any size and returns it as an array, with the vessels of the
    present step, whose geometry it has computed if need be. It needs pygame but
    neither a display nor an open view: a loop over the steps of a simulation that
    collects its arrays makes a film of the development.

    **Configuration** (section ``vessel_visualizer``)

    ``open_window``
        Whether to open the window at all. Without it nothing is drawn unless
        :meth:`render_frame` is called.
    ``window_size``
        Width and height of the window in pixels.
    ``draw_interval``
        The picture is renewed every this many steps of development, and whenever
        the view changes. Higher values cost less time: at the default sizes of the
        window and the plexus a picture takes somewhat longer than a step of
        development.
    ``supersampling``
        Vessels are painted this many times larger and scaled down, which smooths
        their edges and gives them widths between whole pixels. 1 turns it off.
    ``hold_at_end``
        Whether the window stays open after the last step.
    ``show``
        Which of ``arteries``, ``veins``, ``tissue`` and ``plexus`` are shown at the
        start.
    ``colors``
        ``background``, ``artery``, ``vein``, ``tissue``, ``plexus``, ``landmark``
        and ``text``, each as [red, green, blue] from 0 to 255.
    ``screenshot_directory``
        Where S saves pictures: by default the results directory of ``simulate run``
        and, where there is none, the working directory.
    """

    CONFIGURATION_DEFAULTS = {
        "vessel_visualizer": {
            "open_window": True,
            "window_size": [1000, 800],
            "draw_interval": 2,
            "supersampling": 2,
            "hold_at_end": True,
            "show": SHOWN_BY_DEFAULT,
            "colors": DEFAULT_COLORS,
            "screenshot_directory": None,
        }
    }

    @property
    def collect_metrics_priority(self) -> int:
        return 9

    @property
    def simulation_end_priority(self) -> int:
        return 9

    #################
    # Setup methods #
    #################

    def setup(self, builder: Builder) -> None:
        defaults = self.CONFIGURATION_DEFAULTS[self.name]
        settings = _named_values(self.configuration.to_dict(), defaults, self.name)
        named = f"{self.name}.{{}}".format
        self.open_window = _switch(settings["open_window"], named("open_window"))
        self.window_size = _pixel_size(settings["window_size"], named("window_size"))
        self.draw_interval = _whole_number(
            settings["draw_interval"], named("draw_interval"), 1
        )
        self.supersampling = _whole_number(
            settings["supersampling"], named("supersampling"), 1, MAX_SUPERSAMPLING
        )
        self.hold_at_end = _switch(settings["hold_at_end"], named("hold_at_end"))
        shown = _named_values(settings["show"], SHOWN_BY_DEFAULT, named("show"))
        self.show = {
            layer: _switch(value, named(f"show.{layer}")) for layer, value in shown.items()
        }
        colors = _named_values(settings["colors"], DEFAULT_COLORS, named("colors"))
        self.colors = {
            color: _color(value, named(f"colors.{color}")) for color, value in colors.items()
        }
        directory = settings["screenshot_directory"] or builder.configuration.get(
            "output_data", {}
        ).get("results_directory")
        self.screenshot_directory = Path(directory) if directory else Path.cwd()

        vasculatures = builder.components.get_components_by_type(RetinalVasculature)
        if len(vasculatures) != 1:
            raise ValueError(
                "VesselVisualizer needs exactly one RetinalVasculature component, "
                f"found {len(vasculatures)}."
            )
        self.vasculature = vasculatures[0]

        self.frames_drawn = 0
        self.seconds_drawing = 0.0
        self.screenshots: list[Path] = []
        self._screen: pygame.Surface | None = None
        self._frame: pygame.Surface | None = None
        self._canvas: pygame.Surface | None = None
        self._font: pygame.font.Font | None = None
        self._font_missing = False
        self._extent: tuple[np.ndarray, np.ndarray] | None = None
        self._view: _View | None = None
        self._scene: _Scene | None = None
        self._shown_step = -1
        self._stale = True
        self._paused = False
        self._one_step = False
        self._ended = False
        self._show_hints = True
        self._keys_down: set[int] = set()

    def _open_view(self) -> None:
        if not self.open_window:
            return
        if pygame is None:
            self.logger.warning(
                "pygame is not installed (pip install pygame): the simulation runs "
                "without the vessel view."
            )
            return
        # SDL would otherwise turn a termination signal into a request to close the
        # window, and the run would outlive the signal.
        os.environ.setdefault("SDL_NO_SIGNAL_HANDLERS", "1")
        try:
            pygame.display.init()
            driver = pygame.display.get_driver()
            if driver in MEMORY_VIDEO_DRIVERS and not os.environ.get("SDL_VIDEODRIVER"):
                pygame.display.quit()
                self.logger.info("No display: the simulation runs without the vessel view.")
                return
            self._screen = pygame.display.set_mode(self.window_size, pygame.RESIZABLE)
            pygame.display.set_caption(f"Retinal vasculature, seed {self.vasculature.seed}")
            pygame.key.set_repeat(300, 40)
        except pygame.error as error:
            self._close_view(
                f"The display cannot be used ({error}): the simulation runs without "
                "the vessel view."
            )
            return
        if driver in MEMORY_VIDEO_DRIVERS:
            self.logger.info(
                f"The vessel view draws to memory (video driver '{driver}'): there is "
                "no window to see."
            )

    ##############
    # Public API #
    ##############

    @property
    def view_open(self) -> bool:
        """Whether there is a window (or, with a memory video driver, its stand-in)."""
        return self._screen is not None

    @property
    def paused(self) -> bool:
        """Whether the view is holding the simulation at the present step."""
        return self._paused

    @property
    def field_of_view(self) -> tuple[float, float, float]:
        """The part of the retina that the window shows: x and y of its centre and its
        width, in mm. :meth:`render_frame` frames the same part unless told otherwise."""
        size = self.window_size if self._screen is None else self._screen.get_size()
        view = self._current_view()
        return view.center_x, view.center_y, size[0] / self._pixels_per_mm(size, view)

    def render_frame(
        self,
        size: tuple[int, int] | None = None,
        center: tuple[float, float] | None = None,
        width_mm: float | None = None,
        heads_up: bool = True,
    ) -> np.ndarray:
        """Paint the retina as it is now, off screen, and return the picture.

        Parameters
        ----------
        size
            Width and height of the picture in pixels; by default those of the window.
        center, width_mm
            The point of the retina in the middle of the picture and the width of
            retina that the picture spans, both in mm. By default the picture frames
            what the window shows: the whole retina unless the view has been moved.
        heads_up
            Whether the picture carries the line with the day, the step and the size
            of the network, and the scale bar.

        Returns
        -------
            Red, green and blue from 0 to 255 in an array of shape (height, width, 3),
            the top row first.
        """
        if pygame is None:
            raise ModuleNotFoundError(
                "Pictures of the retina are painted with pygame: pip install pygame",
                name="pygame",
            )
        if size is None:
            size = self.window_size if self._screen is None else self._screen.get_size()
        width, height = _pixel_size(size, "size")
        if width_mm is not None and not width_mm > 0:
            raise ValueError(f"width_mm must be a positive number of mm, got {width_mm!r}.")
        frame = pygame.Surface((width, height), 0, 32)
        view = self._current_view()
        if center is not None:
            view = _View(float(center[0]), float(center[1]), view.zoom)
        if width_mm is not None:
            whole_retina = self._pixels_per_mm((width, height), _View(0.0, 0.0))
            view = _View(view.center_x, view.center_y, width / (width_mm * whole_retina))
        self._paint(frame, self._current_scene(), view, heads_up, hints=False)
        return np.ascontiguousarray(pygame.surfarray.array3d(frame).transpose(1, 0, 2))

    ########################
    # Event-driven methods #
    ########################

    def on_post_setup(self, event: Event) -> None:
        self._open_view()
        self._with_view(self._refresh)

    def on_collect_metrics(self, event: Event) -> None:
        self._with_view(self._after_step)

    def on_simulation_end(self, event: Event) -> None:
        self._ended = True
        self._with_view(self._at_the_end)
        if self.frames_drawn:
            self.logger.info(
                f"The vessel view drew {self.frames_drawn} pictures in "
                f"{self.seconds_drawing:.2f} s "
                f"({1000 * self.seconds_drawing / self.frames_drawn:.1f} ms each)."
            )

    def _with_view(self, action: Callable[[], None]) -> None:
        """Do something with the view, if there is one. A view that fails is closed
        with its error in the log; it does not stop the run."""
        if self._screen is None:
            return
        try:
            action()
        except Exception:
            self.logger.opt(exception=True).error(
                "The vessel view failed and is closed; the simulation carries on without it."
            )
            self._close_view()

    def _after_step(self) -> None:
        self._handle_events()
        step = self.vasculature.state["step"]
        due = step % self.draw_interval == 0 or self.vasculature.development_complete
        if step != self._shown_step and (due or self._paused):
            self._stale = True
        while self._screen is not None:
            if self._stale:
                self._refresh()
            if not self._paused or self._one_step:
                break
            pygame.time.wait(IDLE_MILLISECONDS)
            self._handle_events()
        self._one_step = False

    def _at_the_end(self) -> None:
        self._paused = False
        self._handle_events()
        if self._screen is not None and self.hold_at_end and self._on_a_display():
            self.logger.info(
                "The simulation has ended. The vessel view stays open until it is "
                "closed (Esc)."
            )
            self._stale = True  # show the last state, and that the simulation has ended
            try:
                while self._screen is not None:
                    if self._stale:
                        self._refresh()
                    pygame.time.wait(IDLE_MILLISECONDS)
                    self._handle_events()
            except KeyboardInterrupt:
                # the run is over: an interrupt can only mean to stop waiting
                self.logger.info("Interrupted: the vessel view is closed.")
        self._close_view()

    ##########
    # Window #
    ##########

    def _on_a_display(self) -> bool:
        """Whether the window is on a display, where somebody can see and close it."""
        return pygame.display.get_driver() not in MEMORY_VIDEO_DRIVERS

    def _close_view(self, message: str | None = None) -> None:
        self._screen = None
        self._paused = False
        pygame.display.quit()
        if message:
            self.logger.info(message)

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._close_view(
                    "The vessel view is closed; the simulation carries on without it."
                )
                return
            if event.type == pygame.KEYDOWN:
                if not self._on_key(event.key):
                    return
            elif event.type == pygame.KEYUP:
                self._keys_down.discard(event.key)
            elif event.type == pygame.MOUSEWHEEL:
                self._zoom(ZOOM_STEP**event.y, pygame.mouse.get_pos())
            elif event.type == pygame.MOUSEMOTION:
                if event.buttons[0]:
                    self._pan(-event.rel[0], -event.rel[1])
            elif event.type in (pygame.VIDEORESIZE, pygame.VIDEOEXPOSE):
                self._screen = pygame.display.get_surface()
                self._stale = True

    def _on_key(self, key: int) -> bool:
        """Act on a pressed key. False once the view is closed."""
        step = PAN_STEP * min(self._screen.get_size())
        moves = {
            pygame.K_LEFT: (-step, 0.0),
            pygame.K_RIGHT: (step, 0.0),
            pygame.K_UP: (0.0, -step),
            pygame.K_DOWN: (0.0, step),
        }
        if key in moves:
            self._pan(*moves[key])
        elif key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
            self._zoom(ZOOM_STEP)
        elif key in (pygame.K_MINUS, pygame.K_KP_MINUS):
            self._zoom(1 / ZOOM_STEP)
        elif key not in self._keys_down:
            # a key that is held down repeats; only moving and zooming follow it
            self._keys_down.add(key)
            if key in (pygame.K_ESCAPE, pygame.K_q):
                self._close_view(
                    "The vessel view is closed; the simulation carries on without it."
                )
                return False
            self._on_command(key)
        return True

    def _on_command(self, key: int) -> None:
        layers = {
            pygame.K_a: "arteries",
            pygame.K_v: "veins",
            pygame.K_t: "tissue",
            pygame.K_p: "plexus",
        }
        if key in layers:
            self.show[layers[key]] = not self.show[layers[key]]
        elif key == pygame.K_h:
            self._show_hints = not self._show_hints
        elif key == pygame.K_r:
            self._view = None
        elif key == pygame.K_SPACE and self._can_pause():
            self._paused = not self._paused
        elif key == pygame.K_n and self._paused:
            self._one_step = True
            return
        elif key == pygame.K_s:
            self._save_screenshot()
            return
        else:
            return
        self._stale = True

    def _can_pause(self) -> bool:
        """Only someone at a window can end a pause, and only while steps remain."""
        return not self._ended and self._on_a_display()

    def _zoom(self, factor: float, pointer: tuple[float, float] | None = None) -> None:
        """Magnify the view about a pixel of the window: its middle unless one is given."""
        size = self._screen.get_size()
        view = self._current_view()
        if pointer is None:
            pointer = (size[0] / 2, size[1] / 2)
        zoom = float(np.clip(view.zoom * factor, *ZOOM_LIMITS))
        before = self._pixels_per_mm(size, view)
        after = before * zoom / view.zoom
        # the point of the retina under the pointer stays under it
        right, down = pointer[0] - size[0] / 2, pointer[1] - size[1] / 2
        view.center_x += right / before - right / after
        view.center_y -= down / before - down / after
        view.zoom = zoom
        self._keep_in_sight(view)

    def _pan(self, pixels_right: float, pixels_down: float) -> None:
        view = self._current_view()
        scale = self._pixels_per_mm(self._screen.get_size(), view)
        view.center_x += pixels_right / scale
        view.center_y -= pixels_down / scale
        self._keep_in_sight(view)

    def _keep_in_sight(self, view: _View) -> None:
        low, high = self._retina_extent()
        view.center_x = float(np.clip(view.center_x, low[0], high[0]))
        view.center_y = float(np.clip(view.center_y, low[1], high[1]))
        self._stale = True

    def _save_screenshot(self) -> None:
        step = self.vasculature.state["step"]
        stem = f"retina_seed{self.vasculature.seed}_step{step:04d}"
        path = self.screenshot_directory / f"{stem}.png"
        number = 1
        while path.exists():
            number += 1
            path = self.screenshot_directory / f"{stem}_{number}.png"
        picture = pygame.Surface(self._screen.get_size(), 0, 32)
        scene = self._current_scene(latest=True)
        self._paint(picture, scene, self._current_view(), True, hints=False)
        try:
            self.screenshot_directory.mkdir(parents=True, exist_ok=True)
            pygame.image.save(picture, str(path))
        except (OSError, pygame.error) as error:
            self.logger.warning(f"The picture could not be saved to {path}: {error}")
            return
        self.screenshots.append(path)
        self.logger.info(f"Saved the picture to {path}.")

    ############
    # Painting #
    ############

    def _refresh(self) -> None:
        """Show the present state in the window."""
        size = self._screen.get_size()
        if min(size) < 1:
            return
        started = time.perf_counter()
        if self._frame is None or self._frame.get_size() != size:
            self._frame = pygame.Surface(size, 0, 32)
        scene = self._current_scene(latest=True)
        self._paint(self._frame, scene, self._current_view(), True, self._show_hints)
        self._screen.blit(self._frame, (0, 0))
        pygame.display.flip()
        self._shown_step = scene.step
        self._stale = False
        self.frames_drawn += 1
        self.seconds_drawing += time.perf_counter() - started

    def _current_scene(self, latest: bool = False) -> _Scene:
        """What there is to paint now: tissue and plexus as they are, and the vessels
        as they are or, with ``latest``, as the vasculature computed them last."""
        state = self.vasculature.state
        nodes = self.vasculature.vessel_nodes(latest)
        vessels_step = int(nodes.attrs["metadata"]["step"])
        scene = self._scene
        if scene is None or (scene.step, scene.vessels_step) != (state["step"], vessels_step):
            sites = np.asarray(state["pts"], dtype=float)
            reached = np.logical_or.reduce(
                [state["trees"][system].attached for system in VESSEL_TYPES]
            )
            same_vessels = scene is not None and scene.vessels_step == vessels_step
            segments, length_mm = (
                (scene.segments, scene.length_mm)
                if same_vessels
                else _segment_count_and_length(nodes)
            )
            self._scene = _Scene(
                step=int(state["step"]),
                day=self.vasculature.developmental_day,
                complete=self.vasculature.development_complete,
                vessels_step=vessels_step,
                unreached=sites[~reached],
                channels=_capillary_channels(state, nodes),
                paths=scene.paths if same_vessels else _vessel_paths(nodes),
                segments=segments,
                length_mm=length_mm,
            )
        return self._scene

    def _current_view(self) -> _View:
        if self._view is None:
            low, high = self._retina_extent()
            self._view = _View(float(low[0] + high[0]) / 2, float(low[1] + high[1]) / 2)
        return self._view

    def _retina_extent(self) -> tuple[np.ndarray, np.ndarray]:
        if self._extent is None:
            sites = np.asarray(self.vasculature.state["pts"], dtype=float)
            self._extent = (sites.min(axis=0), sites.max(axis=0))
        return self._extent

    def _pixels_per_mm(self, size: tuple[int, int], view: _View) -> float:
        low, high = self._retina_extent()
        span = np.maximum((high - low) * (1 + 2 * VIEW_MARGIN), 1e-6)
        return max(float(min(size[0] / span[0], size[1] / span[1])) * view.zoom, 1e-6)

    def _status_line(self, scene: _Scene) -> str:
        text = (
            f"day {round(scene.day, 1):g}   step {scene.step}   "
            f"{scene.segments:,} vessel segments   "
            f"{scene.length_mm:,.0f} mm of vessels"
        )
        if scene.vessels_step != scene.step:
            text += f" at step {scene.vessels_step}"
        if scene.complete:
            text += "   development complete"
        if self._ended:
            text += "   simulation ended"
        if self._paused:
            text += "   PAUSED"
        return text

    def _paint(
        self, frame: pygame.Surface, scene: _Scene, view: _View, heads_up: bool, hints: bool
    ) -> None:
        """Paint a scene on a 32-bit surface: tissue and plexus pixel by pixel, over
        them the landmarks and the vessels, smoothed, and the text last."""
        width, height = frame.get_size()
        scale = self._pixels_per_mm((width, height), view)
        left = width / 2 - scale * view.center_x  # pixel column of the fovea
        top = height / 2 + scale * view.center_y  # pixel row of the fovea
        frame.fill(self.colors["background"])
        self._paint_tissue(frame, scene, scale, left, top)
        if self.supersampling == 1:
            self._paint_vessels(frame, scene, scale, left, top, 1)
        else:
            self._paint_smoothed(frame, scene, scale, left, top)
        self._paint_text(frame, scene, scale, heads_up, hints)

    def _paint_tissue(
        self, frame: pygame.Surface, scene: _Scene, scale: float, left: float, top: float
    ) -> None:
        pixels = pygame.surfarray.pixels2d(frame)
        width, height = pixels.shape
        if self.show["tissue"] and len(scene.unreached):
            column = np.rint(left + scale * scene.unreached[:, 0]).astype(np.intp)
            row = np.rint(top - scale * scene.unreached[:, 1]).astype(np.intp)
            inside = (column >= 0) & (column < width) & (row >= 0) & (row < height)
            pixels[column[inside], row[inside]] = frame.map_rgb(self.colors["tissue"])
        if self.show["plexus"] and len(scene.channels):
            ends = scene.channels
            _rasterize_segments(
                pixels,
                left + scale * ends[:, 0],
                top - scale * ends[:, 1],
                left + scale * ends[:, 2],
                top - scale * ends[:, 3],
                frame.map_rgb(self.colors["plexus"]),
            )
        del pixels  # the surface stays locked for as long as the array lives

    def _paint_smoothed(
        self, frame: pygame.Surface, scene: _Scene, scale: float, left: float, top: float
    ) -> None:
        """Paint landmarks and vessels several times larger and scale them back into the
        frame. Only the part of the frame that they can touch takes part."""
        anatomy = self.vasculature.state["anat"]
        disc = np.asarray(anatomy["disc"], dtype=float)
        corners = [disc - anatomy["disc_radius"], disc + anatomy["disc_radius"]]
        corners.append(np.asarray(anatomy["fovea"], dtype=float))
        paths = scene.paths
        if len(paths.points):
            corners += [paths.points.min(axis=0), paths.points.max(axis=0)]
        low, high = np.min(corners, axis=0), np.max(corners, axis=0)
        margin = scale * float(paths.radius.max(initial=0.0)) + FOVEA_MARK + 2
        x0, y0 = int(left + scale * low[0] - margin), int(top - scale * high[1] - margin)
        x1, y1 = int(left + scale * high[0] + margin), int(top - scale * low[1] + margin)
        region = pygame.Rect(x0, y0, x1 - x0, y1 - y0).clip(frame.get_rect())
        if region.width == 0 or region.height == 0:
            return

        enlarged = self.supersampling
        room = (enlarged * frame.get_width(), enlarged * frame.get_height())
        canvas = self._canvas
        if canvas is None or canvas.get_width() < room[0] or canvas.get_height() < room[1]:
            # one canvas with room for every frame painted so far, whatever its shape
            had = canvas.get_size() if canvas is not None else (0, 0)
            canvas = pygame.Surface((max(had[0], room[0]), max(had[1], room[1])), 0, 32)
            self._canvas = canvas
        size = (enlarged * region.width, enlarged * region.height)
        enlargement = canvas.subsurface((0, 0), size)
        pygame.transform.scale(frame.subsurface(region), size, enlargement)
        # pixel centres: on a canvas twice the size, columns 2c and 2c + 1 make up
        # column c of the frame
        shift = (enlarged - 1) / 2
        self._paint_vessels(
            enlargement,
            scene,
            enlarged * scale,
            enlarged * (left - region.x) + shift,
            enlarged * (top - region.y) + shift,
            enlarged,
        )
        pygame.transform.smoothscale(enlargement, region.size, frame.subsurface(region))

    def _paint_vessels(
        self,
        target: pygame.Surface,
        scene: _Scene,
        scale: float,
        left: float,
        top: float,
        enlarged: int,
    ) -> None:
        """Paint the landmarks and, over them, the vessels on a surface ``enlarged``
        times the size of the picture."""
        anatomy = self.vasculature.state["anat"]
        # pygame draws a ring inward from the radius it is given
        disc_radius = round(scale * float(anatomy["disc_radius"]) + enlarged / 2)
        if disc_radius > 2 * enlarged:
            disc_x = round(left + scale * float(anatomy["disc"][0]))
            disc_y = round(top - scale * float(anatomy["disc"][1]))
            pygame.draw.circle(
                target, self.colors["landmark"], (disc_x, disc_y), disc_radius, enlarged
            )
        fovea_x = round(left + scale * float(anatomy["fovea"][0]))
        fovea_y = round(top - scale * float(anatomy["fovea"][1]))
        arm = FOVEA_MARK * enlarged
        for right, down in ((arm, 0), (0, arm)):
            pygame.draw.line(
                target,
                self.colors["landmark"],
                (fovea_x - right, fovea_y - down),
                (fovea_x + right, fovea_y + down),
                enlarged,
            )

        paths = scene.paths
        shown = [system for system in (VEIN, ARTERY) if self.show[LAYER_OF_TYPE[system]]]
        if len(paths.points) == 0 or not shown:
            return
        x = left + scale * paths.points[:, 0]
        y = top - scale * paths.points[:, 1]
        along_x = x[paths.after] - x[paths.before]
        along_y = y[paths.after] - y[paths.before]
        length = np.maximum(np.hypot(along_x, along_y), 1e-9)
        # half the width of the vessel at every point; a stroke is `enlarged` wide
        half = np.maximum(scale * paths.radius, 0.5 * enlarged)
        across_x, across_y = -along_y / length * half, along_x / length * half

        pieces = paths.pieces
        piece_x, piece_y = x[pieces], y[pieces]
        margin = float(half.max()) + 1
        width, height = target.get_size()
        on_target = (
            (piece_x.max(axis=1) >= -margin)
            & (piece_x.min(axis=1) <= width + margin)
            & (piece_y.max(axis=1) >= -margin)
            & (piece_y.min(axis=1) <= height + margin)
        )
        # a piece that is nowhere wider than a stroke needs no polygon
        wider = 0.5 * enlarged + 0.25
        wide = half[pieces].max(axis=1) > wider
        # where a path leaves its branch point its blunt end would show beside a bend
        rounded_start = (paths.before[pieces[:, 0]] == pieces[:, 0]) & (
            half[pieces[:, 0]] > wider
        )
        centre = np.rint(np.column_stack([x, y])).astype(np.int64)
        one_side = np.rint(np.column_stack([x + across_x, y + across_y])).astype(np.int64)
        other_side = np.rint(np.column_stack([x - across_x, y - across_y])).astype(np.int64)
        cap_radius = np.rint(half).astype(np.int64)
        with _collector_at_rest():
            for system in shown:  # veins first: arteries cross over them
                color = self.colors[COLOR_OF_TYPE[system]]
                mine = on_target & (paths.piece_type == system)
                for stroke in centre[pieces[mine]].tolist():
                    pygame.draw.lines(target, color, False, stroke, enlarged)
                there = pieces[mine & wide]
                outlines = np.concatenate(
                    [one_side[there], other_side[there[:, ::-1]]], axis=1
                )
                for outline in outlines.tolist():
                    pygame.draw.polygon(target, color, outline)
                starts = pieces[mine & rounded_start, 0]
                for middle, radius in zip(
                    centre[starts].tolist(), cap_radius[starts].tolist()
                ):
                    pygame.draw.circle(target, color, middle, radius)

    def _paint_text(
        self,
        frame: pygame.Surface,
        scene: _Scene,
        scale: float,
        heads_up: bool,
        hints: bool,
    ) -> None:
        font = self._text_font() if heads_up or hints else None
        if font is None:
            return
        if heads_up:
            status = self._status_line(scene)
            self._paint_scale_bar(frame, font, scale, 10 + font.size(status)[0])
            self._write(frame, font, status, 10, 8)
        if hints:
            lines = _lines_of(KEY_HINTS, font, frame.get_width() - 20)
            top = frame.get_height() - 6 - len(lines) * font.get_linesize()
            for number, line in enumerate(lines):
                self._write(frame, font, line, 10, top + number * font.get_linesize())

    def _paint_scale_bar(
        self, frame: pygame.Surface, font: pygame.font.Font, scale: float, taken: int
    ) -> None:
        """A bar of a round length with its length written above it, top right: beside
        the status line, which takes the first ``taken`` pixels, or else below it."""
        fitting = [
            length for length in SCALE_BAR_LENGTHS if length * scale <= SCALE_BAR_PIXELS
        ]
        length = max(fitting, default=SCALE_BAR_LENGTHS[0])
        right = frame.get_width() - 12
        left = right - max(round(length * scale), 1)
        label = font.render(f"{length:g} mm", True, self.colors["text"])
        beside = min(left, right - label.get_width()) >= taken + 20
        top = 8 if beside else 8 + font.get_linesize() + 4
        frame.blit(label, (right - label.get_width(), top))
        level = top + label.get_height() + 4
        pygame.draw.line(frame, self.colors["text"], (left, level), (right, level))
        for end in (left, right):
            pygame.draw.line(frame, self.colors["text"], (end, level - 3), (end, level + 3))

    def _text_font(self) -> pygame.font.Font | None:
        if not pygame.font.get_init():
            self._font = None  # a font does not outlive the font module it was made in
        if self._font is None and not self._font_missing:
            try:
                pygame.font.init()
                self._font = pygame.font.Font(None, FONT_SIZE)
            except (pygame.error, NotImplementedError, OSError) as error:
                self._font_missing = True
                self.logger.warning(f"The vessel view shows no text: no font ({error}).")
        return self._font

    def _write(
        self, frame: pygame.Surface, font: pygame.font.Font, text: str, left: int, top: int
    ) -> None:
        line = font.render(text, True, self.colors["text"], self.colors["background"])
        frame.blit(line, (left, top))
