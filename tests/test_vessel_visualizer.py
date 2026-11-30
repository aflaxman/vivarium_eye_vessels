"""The view of the developing retina: what it paints, and that it never holds up a run.

A coarse eye, which grows in a few seconds, is watched by a ``VesselVisualizer`` that
draws to memory (SDL's dummy video driver). Its pictures are compared pixel by pixel
with the vessels, the tissue sites and the landmarks of the growth state. The controls
are worked with posted events, and the situations in which a window could stop a run or
outlive it are played through: a view closed mid-run, no display, no pygame, a display
that fails, a pause, and the end of a run with and without somebody at the window.
"""

import functools
import os
import signal
import subprocess
import sys
import threading
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Callable, Dict, Iterator, List, Optional, Set, Tuple

import numpy as np
import pandas as pd
import pygame
import pytest
import yaml
from loguru import logger
from vivarium import InteractiveContext

from vivarium_eye_vessels.components import vessel_visualizer
from vivarium_eye_vessels.components.vasculature import RetinalVasculature
from vivarium_eye_vessels.components.vessel_visualizer import VesselVisualizer
from vivarium_eye_vessels.retina import ARTERY, VEIN, VESSEL_TYPES, network, plexus
from vivarium_eye_vessels.vnv import simulation

# mm between tissue sites: about a quarter of the sites of the default plexus
COARSE_PLEXUS = {"h": 0.4, "h_macula": 0.3, "h_coarse": 1.0}
assert set(COARSE_PLEXUS) <= set(plexus.PARAMS), "the engine no longer has these parameters"
SEED = 11
STEP_DAYS = 1
WINDOW = (320, 240)
EARLY_STEP = 12
MIDWAY_STEP = 40

COLORS = {name: tuple(color) for name, color in vessel_visualizer.DEFAULT_COLORS.items()}
LAYERS = set(vessel_visualizer.SHOWN_BY_DEFAULT)
COMPONENTS = [
    "vasculature.RetinalVasculature()",
    "vasculature.VesselNetworkObserver()",
    "vessel_visualizer.VesselVisualizer()",
]


@pytest.fixture(scope="module", autouse=True)
def terminal_log_of_the_framework() -> None:
    """Let Vivarium claim its place among the log sinks before a test adds its own."""
    InteractiveContext(logging_verbosity=0)


@pytest.fixture(autouse=True)
def memory_display(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Draw to memory, never wait unless a test plays somebody at the window, and
    leave pygame shut down whatever the test did."""
    pygame.quit()
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setattr(pygame.time, "wait", fail_instead_of_waiting)
    yield
    pygame.quit()


@pytest.fixture
def said() -> Iterator[List[Tuple[str, str]]]:
    """Level and text of what the viewer logs during a test."""
    lines: List[Tuple[str, str]] = []

    def keep(message: Any) -> None:
        record = message.record
        if record["extra"].get("component") == "vessel_visualizer":
            lines.append((record["level"].name, record["message"]))

    sink = logger.add(keep, level="DEBUG")
    yield lines
    logger.remove(sink)


def configuration(
    steps: int = 200, step_days: int = STEP_DAYS, geometry_interval: int = 1, **viewer: Any
) -> Dict[str, Any]:
    """Settings of a coarse eye and its viewer. The vessel geometry is computed at
    every step unless ``geometry_interval`` says otherwise, so that the window, which
    shows the vessels as they were computed last, shows them as they are."""
    end = pd.Timestamp(2025, 1, 1) + pd.Timedelta(days=step_days * steps)
    return {
        "randomness": {"random_seed": SEED},
        "population": {"population_size": 0},
        "time": {
            "start": {"year": 2025, "month": 1, "day": 1},
            "end": {"year": end.year, "month": end.month, "day": end.day},
            "step_size": step_days,
        },
        "retinal_vasculature": {
            "plexus": COARSE_PLEXUS,
            "geometry_interval": geometry_interval,
        },
        "vessel_visualizer": {"window_size": list(WINDOW), **viewer},
    }


def build(
    steps: int = 200,
    step_days: int = STEP_DAYS,
    viewer_first: bool = False,
    geometry_interval: int = 1,
    **viewer: Any,
) -> Tuple[InteractiveContext, RetinalVasculature, VesselVisualizer]:
    """A coarse eye and its viewer in a simulation that is configured to last ``steps``."""
    vasculature, visualizer = RetinalVasculature(), VesselVisualizer()
    sim = InteractiveContext(
        components=[visualizer, vasculature] if viewer_first else [vasculature, visualizer],
        configuration=configuration(steps, step_days, geometry_interval, **viewer),
        logging_verbosity=0,
    )
    return sim, vasculature, visualizer


@functools.lru_cache(maxsize=None)
def unwatched_nodes(steps: int) -> pd.DataFrame:
    """The vessels of the same eye after as many steps without a viewer."""
    settings = configuration()
    del settings["vessel_visualizer"]
    vasculature = RetinalVasculature()
    sim = InteractiveContext(
        components=[vasculature], configuration=settings, logging_verbosity=0
    )
    sim.take_steps(steps)
    return vasculature.vessel_nodes()


def press(*keys: int) -> None:
    for key in keys:
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))
        pygame.event.post(pygame.event.Event(pygame.KEYUP, key=key))


def click_close_button() -> None:
    pygame.event.post(pygame.event.Event(pygame.QUIT))


def fail_instead_of_waiting(milliseconds: int) -> None:
    # pytest's failure is not an Exception: the viewer cannot take it for its own
    pytest.fail("the viewer waits although nobody can end the wait")


def somebody_is_at_the_window(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make the window count as one on a display, where it can be seen and closed."""
    monkeypatch.setattr(pygame.display, "get_driver", lambda: "x11")


def spend_a_pause(
    monkeypatch: pytest.MonkeyPatch,
    sim: InteractiveContext,
    actions: List[Callable[[], None]],
) -> None:
    """Pause the simulation, do one thing after another at the window, and resume.

    The viewer looks at its events between two waits, so every action finds the
    effect of the one before it.
    """
    somebody_is_at_the_window(monkeypatch)
    still_to_do = list(actions)

    def next_action(milliseconds: int) -> None:
        if still_to_do:
            still_to_do.pop(0)()
        else:
            press(pygame.K_SPACE)

    monkeypatch.setattr(pygame.time, "wait", next_action)
    press(pygame.K_SPACE)
    sim.step()
    monkeypatch.setattr(pygame.time, "wait", fail_instead_of_waiting)
    assert not still_to_do


def picture(
    viewer: VesselVisualizer,
    layers: Optional[Set[str]] = None,
    supersampling: int = 1,
    **frame: Any,
) -> np.ndarray:
    """A picture without text, not smoothed unless asked for, of the named layers only
    or else of the layers that the viewer shows. The viewer is left as it was."""
    shown, smoothing = dict(viewer.show), viewer.supersampling
    if layers is not None:
        viewer.show.update({layer: layer in layers for layer in LAYERS})
    viewer.supersampling = supersampling
    try:
        return viewer.render_frame(heads_up=False, **frame)
    finally:
        viewer.show.update(shown)
        viewer.supersampling = smoothing


def has_color(image: np.ndarray, name: str) -> np.ndarray:
    return (image == np.array(COLORS[name], dtype=image.dtype)).all(axis=-1)


def like_an_artery(image: np.ndarray) -> np.ndarray:
    red, green, blue = (image[..., channel].astype(int) for channel in range(3))
    return (red > 150) & (green < 120) & (blue < 120)


def like_a_vein(image: np.ndarray) -> np.ndarray:
    red, blue = image[..., 0].astype(int), image[..., 2].astype(int)
    return (blue > 150) & (red < 100)


def to_pixels(
    x: np.ndarray,
    y: np.ndarray,
    size: Tuple[int, int],
    center: Tuple[float, float],
    width_mm: float,
) -> Tuple[np.ndarray, np.ndarray]:
    """Column and row at which a picture of this frame shows points of the retina (mm)."""
    scale = size[0] / width_mm
    return size[0] / 2 + scale * (x - center[0]), size[1] / 2 - scale * (y - center[1])


def within_a_pixel(mask: np.ndarray, column: np.ndarray, row: np.ndarray) -> np.ndarray:
    """Whether the mask holds at each position or at a pixel next to it."""
    height, width = mask.shape
    column, row = np.rint(column).astype(int), np.rint(row).astype(int)
    found = np.zeros(len(column), dtype=bool)
    for right in (-1, 0, 1):
        for down in (-1, 0, 1):
            found |= mask[
                np.clip(row + down, 0, height - 1), np.clip(column + right, 0, width - 1)
            ]
    return found


def longest_run(mask: np.ndarray) -> int:
    """Length of the longest unbroken horizontal run in a mask."""
    edges = np.diff(np.pad(mask, ((0, 0), (1, 1))).astype(np.int8), axis=1)
    return int((np.nonzero(edges == -1)[1] - np.nonzero(edges == 1)[1]).max())


def same_picture(one: np.ndarray, other: np.ndarray) -> bool:
    """Equal but for the odd pixel on which rounding fell the other way."""
    return one.shape == other.shape and bool((one == other).all(axis=-1).mean() > 0.999)


def perfused_channels(
    state: Dict[str, Any], nodes: pd.DataFrame
) -> Tuple[np.ndarray, np.ndarray]:
    """Both ends (x, y, x, y in mm) of the channels through which sites are perfused:
    first those at capillary level, then those that the vessel table draws."""
    sites = state["pts"]
    capillaries, vessels = [], []
    for vessel_type in VESSEL_TYPES:
        tree = state["trees"][vessel_type]
        of_type = nodes[(nodes["vtype"] == vessel_type) & (nodes["site"] >= 0)]
        is_vessel = np.zeros(len(sites), dtype=bool)
        is_vessel[of_type["site"].to_numpy()] = True
        perfused = tree.attached & (tree.par >= 0)
        for kind, chosen in (
            (capillaries, perfused & ~is_vessel),
            (vessels, perfused & is_vessel),
        ):
            site = np.flatnonzero(chosen)
            kind.append(np.column_stack([sites[site], sites[tree.par[site]]]))
    return np.vstack(capillaries), np.vstack(vessels)


def lumen_masks(
    nodes: pd.DataFrame,
    vessel_type: int,
    size: Tuple[int, int],
    center: Tuple[float, float],
    width_mm: float,
) -> Tuple[np.ndarray, np.ndarray]:
    """Pixels that lie in the lumen of the vessels of one type, and pixels near it.

    The first mask holds the pixels at least one pixel inside the lumen of a segment,
    which a faithful picture must paint. The second holds every pixel within a pixel
    and a half of a lumen, taken at the caliber of the vessel upstream: a faithful
    picture paints nothing outside it.
    """
    scale = size[0] / width_mm
    segments = network.segments(nodes)
    segments = segments[segments["vtype"] == vessel_type]
    upstream = nodes.loc[segments["parent"]]
    upstream_radius = np.where(
        upstream["parent"].to_numpy() >= 0,
        upstream["radius"].to_numpy(),
        segments["radius"].to_numpy(),
    )
    x0, y0 = to_pixels(
        segments["x0"].to_numpy(), segments["y0"].to_numpy(), size, center, width_mm
    )
    x1, y1 = to_pixels(
        segments["x1"].to_numpy(), segments["y1"].to_numpy(), size, center, width_mm
    )
    radius = scale * segments["radius"].to_numpy()
    reach = scale * upstream_radius + 1.5
    columns, rows = np.meshgrid(
        np.arange(size[0], dtype=float), np.arange(size[1], dtype=float)
    )
    inside = np.zeros(columns.shape, dtype=bool)
    near = np.zeros(columns.shape, dtype=bool)
    in_view = (
        (np.maximum(x0, x1) > -reach)
        & (np.minimum(x0, x1) < size[0] + reach)
        & (np.maximum(y0, y1) > -reach)
        & (np.minimum(y0, y1) < size[1] + reach)
    )
    for i in np.flatnonzero(in_view):
        run_x, run_y = x1[i] - x0[i], y1[i] - y0[i]
        length = float(np.hypot(run_x, run_y))
        if length < 1e-6:
            continue
        along = ((columns - x0[i]) * run_x + (rows - y0[i]) * run_y) / length**2
        across = np.abs((columns - x0[i]) * run_y - (rows - y0[i]) * run_x) / length
        inside |= (along >= 0) & (along <= 1) & (across <= radius[i] - 1.0)
        nearest = np.clip(along, 0, 1)
        distance = np.hypot(
            columns - (x0[i] + nearest * run_x), rows - (y0[i] + nearest * run_y)
        )
        near |= distance <= reach[i]
    return inside, near


@pytest.fixture(scope="module")
def eye() -> SimpleNamespace:
    """A coarse eye partway through its development, with a viewer that has no window."""
    sim, vasculature, viewer = build(open_window=False)
    sites = vasculature.state["pts"]
    low, high = sites.min(axis=0), sites.max(axis=0)
    whole = {
        "size": (480, 480),
        "center": (float(low[0] + high[0]) / 2, float(low[1] + high[1]) / 2),
        "width_mm": float(1.05 * (high - low).max()),
    }
    record = SimpleNamespace(sim=sim, vasculature=vasculature, viewer=viewer, whole=whole)
    record.at_the_start = viewer.render_frame()
    sim.take_steps(EARLY_STEP)
    record.early = {
        layer: picture(viewer, {layer}, **whole) for layer in ("tissue", "plexus")
    }
    sim.take_steps(MIDWAY_STEP - EARLY_STEP)
    record.nodes = vasculature.vessel_nodes()
    record.segments = network.segments(record.nodes)
    return record


############
# Pictures #
############


def test_picture_has_the_size_asked_for(eye: SimpleNamespace) -> None:
    default = eye.viewer.render_frame()
    assert default.shape == (WINDOW[1], WINDOW[0], 3) and default.dtype == np.uint8
    assert eye.viewer.render_frame((200, 100)).shape == (100, 200, 3)
    assert default.flags.writeable and default.flags.c_contiguous
    with pytest.raises(ValueError, match="size"):
        eye.viewer.render_frame((0, 100))
    with pytest.raises(ValueError, match="width_mm"):
        eye.viewer.render_frame(width_mm=0.0)


def test_picture_shows_the_vessels_that_there_are(eye: SimpleNamespace) -> None:
    """Before the first step these are the vessels of the nerve head, on the optic disc
    and nowhere else; then the two trees grow into the retina."""
    anatomy = eye.vasculature.state["anat"]
    center_x, center_y, width_mm = eye.viewer.field_of_view
    frame = {"size": WINDOW, "center": (center_x, center_y), "width_mm": width_mm}
    disc_column, disc_row = to_pixels(anatomy["disc"][0], anatomy["disc"][1], **frame)
    disc_radius = WINDOW[0] / width_mm * anatomy["disc_radius"]
    at_the_start = {}
    for vessel, like in (("artery", like_an_artery), ("vein", like_a_vein)):
        rows, columns = np.nonzero(like(eye.at_the_start))
        assert len(rows) > 0
        assert (np.hypot(columns - disc_column, rows - disc_row) <= disc_radius + 2).all()
        at_the_start[vessel] = len(rows)
    assert len(eye.nodes) > 500
    now = eye.viewer.render_frame()
    assert like_an_artery(now).sum() > 100 + at_the_start["artery"]
    assert like_a_vein(now).sum() > 100 + at_the_start["vein"]


@pytest.mark.parametrize(
    "vessel_type, layer, color, other",
    [(ARTERY, "arteries", "artery", "vein"), (VEIN, "veins", "vein", "artery")],
    ids=["arteries", "veins"],
)
def test_every_vessel_is_painted_in_the_color_of_its_type(
    eye: SimpleNamespace, vessel_type: int, layer: str, color: str, other: str
) -> None:
    """In the view of the whole retina most vessels are narrower than a pixel: all of
    them are painted nevertheless."""
    image = picture(eye.viewer, {layer}, **eye.whole)
    mine = eye.segments[eye.segments["vtype"] == vessel_type]
    pixels_wide = 2 * mine["radius"] * eye.whole["size"][0] / eye.whole["width_mm"]
    assert len(mine) > 200 and (pixels_wide < 1).mean() > 0.5
    column, row = to_pixels(
        (mine["x0"] + mine["x1"]).to_numpy() / 2,
        (mine["y0"] + mine["y1"]).to_numpy() / 2,
        **eye.whole,
    )
    assert within_a_pixel(has_color(image, color), column, row).all()
    assert not has_color(image, other).any()
    used = {tuple(pixel) for pixel in image.reshape(-1, 3)}
    assert used == {COLORS["background"], COLORS[color], COLORS["landmark"]}


def test_vessels_are_as_wide_as_their_lumen(eye: SimpleNamespace) -> None:
    arteries = eye.segments[eye.segments["vtype"] == ARTERY]
    widest = arteries.loc[arteries["radius"].idxmax()]
    close_up = {
        "size": (300, 300),
        "center": (float(widest["x1"]), float(widest["y1"])),
        "width_mm": 1.5,
    }
    inside, near = lumen_masks(eye.nodes, ARTERY, **close_up)
    assert inside.sum() > 1500, "the close-up shows wide vessels"

    plain = has_color(picture(eye.viewer, {"arteries"}, **close_up), "artery")
    assert plain[inside].mean() > 0.98
    assert (plain & ~near).sum() < 0.02 * plain.sum()

    # smoothing blends the edge of a vessel with what lies under it, and no more
    smooth = picture(eye.viewer, {"arteries"}, supersampling=2, **close_up)
    without = picture(eye.viewer, set(), supersampling=2, **close_up)
    assert has_color(smooth, "artery")[inside].mean() > 0.98
    changed = (smooth != without).any(axis=-1)
    edge = changed & ~has_color(smooth, "artery")
    assert edge.sum() > 200, "the edges of the vessels are blended"
    assert (changed & ~near).sum() < 0.02 * changed.sum()


def test_arteries_are_painted_over_veins(eye: SimpleNamespace) -> None:
    both = picture(eye.viewer, {"arteries", "veins"}, **eye.whole)
    arteries = has_color(picture(eye.viewer, {"arteries"}, **eye.whole), "artery")
    veins = has_color(picture(eye.viewer, {"veins"}, **eye.whole), "vein")
    assert (arteries & veins).any(), "the two trees cross somewhere"
    assert (has_color(both, "artery") == arteries).all()
    assert (has_color(both, "vein") == (veins & ~arteries)).all()


def test_disc_and_fovea_are_marked_as_a_photograph_shows_a_right_eye(
    eye: SimpleNamespace,
) -> None:
    anatomy = eye.vasculature.state["anat"]
    frame = {"size": (400, 300), "center": (2.0, 0.0), "width_mm": 10.0}
    scale = frame["size"][0] / frame["width_mm"]
    rows, columns = np.nonzero(has_color(picture(eye.viewer, set(), **frame), "landmark"))
    disc_column, disc_row = to_pixels(anatomy["disc"][0], anatomy["disc"][1], **frame)
    fovea_column, fovea_row = to_pixels(anatomy["fovea"][0], anatomy["fovea"][1], **frame)

    from_disc = np.hypot(columns - disc_column, rows - disc_row)
    on_ring = np.abs(from_disc - scale * anatomy["disc_radius"]) <= 2.0
    arm = vessel_visualizer.FOVEA_MARK + 1
    right, down = np.abs(columns - fovea_column), np.abs(rows - fovea_row)
    on_cross = ((right <= arm) & (down <= 1)) | ((down <= arm) & (right <= 1))
    assert (on_ring | on_cross).all()
    assert on_ring.sum() > 2 * np.pi * scale * anatomy["disc_radius"] * 0.8
    assert on_cross.sum() >= 4 * vessel_visualizer.FOVEA_MARK
    # the disc of a right eye lies to the right of the fovea, and superior is up
    assert columns[on_ring].mean() > columns[on_cross].mean() + 3 * scale
    assert anatomy["disc"][1] > 0 and rows[on_ring].mean() < rows[on_cross].mean()


def test_tissue_ahead_of_the_front_is_dotted_and_the_plexus_behind_it_meshed(
    eye: SimpleNamespace,
) -> None:
    state, whole = eye.vasculature.state, eye.whole
    reached = state["trees"][ARTERY].attached | state["trees"][VEIN].attached
    assert 0.2 < reached.mean() < 0.8, "the front is somewhere in the middle of the retina"

    # a dot on every site that the front has yet to reach, and nowhere else
    tissue = picture(eye.viewer, {"tissue"}, **whole)
    column, row = to_pixels(state["pts"][~reached, 0], state["pts"][~reached, 1], **whole)
    ahead = (np.rint(row).astype(int), np.rint(column).astype(int))
    expected = np.zeros(tissue.shape[:2], dtype=bool)
    expected[ahead] = True
    assert ((has_color(tissue, "tissue") == expected) | has_color(tissue, "landmark")).all()

    # a line along every perfused channel at capillary level, but for the short ones
    # of the nerve head that the ring of the disc is painted over: none where a vessel
    # runs, and hardly one that touches a site ahead of the front
    behind = picture(eye.viewer, {"plexus"}, **whole)
    mesh = has_color(behind, "plexus")
    mesh_or_mark = mesh | has_color(behind, "landmark")
    capillaries, vessels = perfused_channels(state, eye.nodes)
    assert len(capillaries) > 200 and len(vessels) > 200
    for end in (
        capillaries[:, :2],
        capillaries[:, 2:],
        capillaries.reshape(-1, 2, 2).mean(axis=1),
    ):
        at = to_pixels(end[:, 0], end[:, 1], **whole)
        assert within_a_pixel(mesh_or_mark, *at).all()
        assert within_a_pixel(mesh, *at).mean() > 0.98
    column, row = to_pixels(*vessels.reshape(-1, 2, 2).mean(axis=1).T, **whole)
    assert mesh[np.rint(row).astype(int), np.rint(column).astype(int)].mean() < 0.15
    assert mesh[ahead].mean() < 0.02

    # the front has advanced since the early picture
    assert has_color(tissue, "tissue").sum() < has_color(eye.early["tissue"], "tissue").sum()
    assert mesh.sum() > has_color(eye.early["plexus"], "plexus").sum()


@pytest.mark.parametrize("layer, color", [("tissue", "tissue"), ("plexus", "plexus")])
def test_a_layer_alone_paints_its_own_color_only(
    eye: SimpleNamespace, layer: str, color: str
) -> None:
    used = {
        tuple(pixel) for pixel in picture(eye.viewer, {layer}, **eye.whole).reshape(-1, 3)
    }
    assert used == {COLORS["background"], COLORS[color], COLORS["landmark"]}
    nothing = picture(eye.viewer, set(), **eye.whole)
    assert {tuple(pixel) for pixel in nothing.reshape(-1, 3)} == {
        COLORS["background"],
        COLORS["landmark"],
    }


def test_heads_up_line_tells_day_step_and_size_of_the_network(eye: SimpleNamespace) -> None:
    viewer = eye.viewer
    size = network.summary(eye.nodes)
    assert viewer._status_line(viewer._current_scene()) == (
        f"day {MIDWAY_STEP * STEP_DAYS}   step {MIDWAY_STEP}   "
        f"{size['segments']:,} vessel segments   {size['length_mm']:,.0f} mm of vessels"
    )
    plain = picture(viewer, **eye.whole)
    viewer.supersampling, smoothing = 1, viewer.supersampling
    try:
        with_text = viewer.render_frame(**eye.whole)
    finally:
        viewer.supersampling = smoothing
    changed = (plain != with_text).any(axis=-1)
    rows, columns = np.nonzero(changed)
    assert has_color(with_text, "text")[changed].any()
    assert changed.sum() > 300 and rows.max() < 4 * vessel_visualizer.FONT_SIZE
    # the status on the left, the scale bar on the right
    assert columns.min() < 20 and columns.max() > eye.whole["size"][0] - 20


def test_without_a_font_the_picture_carries_no_text(
    monkeypatch: pytest.MonkeyPatch, said: List[Tuple[str, str]]
) -> None:
    def no_font(*args: Any, **kwargs: Any) -> None:
        raise pygame.error("font module not available")

    sim, vasculature, viewer = build(open_window=False)
    monkeypatch.setattr(pygame.font, "Font", no_font)
    assert (viewer.render_frame() == viewer.render_frame(heads_up=False)).all()
    viewer.render_frame()
    assert [level for level, _ in said] == ["WARNING"], "said once"


def test_scale_bar_is_as_long_as_it_says(eye: SimpleNamespace) -> None:
    close_up = {"size": (300, 300), "center": (0.0, 0.0), "width_mm": 1.5}
    for frame, millimetres in ((eye.whole, 10.0), (close_up, 0.5)):
        scale = frame["size"][0] / frame["width_mm"]
        lengths = np.array(vessel_visualizer.SCALE_BAR_LENGTHS)
        fitting = lengths[lengths * scale <= vessel_visualizer.SCALE_BAR_PIXELS]
        assert fitting.max() == millimetres, "the longest round length that fits"
        # no letter of the status line has a stroke as long as the bar
        marked = has_color(eye.viewer.render_frame(**frame), "text")[:80]
        assert longest_run(marked) == round(millimetres * scale) + 1


def test_viewer_leaves_the_eye_as_it_grows_unwatched(eye: SimpleNamespace) -> None:
    pd.testing.assert_frame_equal(eye.nodes, unwatched_nodes(MIDWAY_STEP))


#########
# Paths #
#########


def segments_of_the_paths(paths: Any) -> Tuple[np.ndarray, np.ndarray]:
    """Rows of the upstream and the downstream node of every segment that is painted."""
    upstream, downstream = paths.pieces[:, :-1].ravel(), paths.pieces[:, 1:].ravel()
    real = upstream != downstream  # the rest of a short piece repeats its last point
    return upstream[real], downstream[real]


def test_paths_follow_the_wider_branch_and_cover_every_segment_once() -> None:
    #   root 0 - 1 - ... - 30 - 34       a trunk of 31 segments, which goes on into the
    #                 |       \          wider of its two branches at node 30
    #                31 - 32   33
    #   root 35 - 36                     and a second tree, of the other type
    parent = np.r_[-1, np.arange(30), 10, 31, 30, 30, -1, 35]
    radius = np.r_[9.0, np.full(30, 3.0), 1.0, 1.0, 2.0, 2.5, 9.0, 4.0]
    rng = np.random.default_rng(3)
    nodes = pd.DataFrame(
        {
            "x": rng.uniform(0, 10, len(parent)),
            "y": rng.uniform(0, 10, len(parent)),
            "parent": np.where(parent >= 0, parent + 100, -1),
            "radius": radius,
            "vtype": np.r_[np.full(35, ARTERY), VEIN, VEIN],
        },
        index=np.arange(len(parent)) + 100,
    )
    paths = vessel_visualizer._vessel_paths(nodes)

    starts = np.flatnonzero(paths.before == np.arange(len(paths.node)))
    ends = np.r_[starts[1:], len(paths.node)]
    by_start = {
        tuple(paths.node[first:last]): paths.radius[first:last]
        for first, last in zip(starts, ends)
    }
    trunk = tuple(range(31)) + (34,)
    assert set(by_start) == {trunk, (10, 31, 32), (30, 33), (35, 36)}
    # a path has the caliber of its own first segment where it leaves its branch point
    assert by_start[trunk].tolist() == [3.0] * 31 + [2.5]
    assert by_start[(10, 31, 32)].tolist() == [1.0, 1.0, 1.0]
    assert by_start[(30, 33)].tolist() == [2.0, 2.0]
    assert by_start[(35, 36)].tolist() == [4.0, 4.0]

    limit = vessel_visualizer.PIECE_SEGMENTS
    assert paths.pieces.shape == (3 + 1 + 1 + 1, limit + 1)
    assert sorted(paths.piece_type.tolist()) == [ARTERY] * 5 + [VEIN]
    upstream, downstream = segments_of_the_paths(paths)
    assert sorted(paths.node[downstream].tolist()) == sorted(np.flatnonzero(parent >= 0))
    assert (parent[paths.node[downstream]] == paths.node[upstream]).all()
    assert (paths.points == nodes[["x", "y"]].to_numpy()[paths.node]).all()


def test_paths_of_an_eye_cover_every_vessel_segment_once(eye: SimpleNamespace) -> None:
    nodes = eye.nodes
    paths = vessel_visualizer._vessel_paths(nodes)
    upstream, downstream = segments_of_the_paths(paths)
    parent = nodes["parent"].to_numpy()
    ids = nodes.index.to_numpy()
    assert sorted(ids[paths.node[downstream]]) == sorted(ids[parent >= 0])
    assert (parent[paths.node[downstream]] == ids[paths.node[upstream]]).all()
    piece_of_segment = np.repeat(
        np.arange(len(paths.pieces)), vessel_visualizer.PIECE_SEGMENTS
    )[paths.pieces[:, :-1].ravel() != paths.pieces[:, 1:].ravel()]
    assert (
        paths.piece_type[piece_of_segment]
        == nodes["vtype"].to_numpy()[paths.node[downstream]]
    ).all()
    # a vessel is never painted wider than the vessel it comes from
    assert (paths.radius[downstream] <= paths.radius[upstream] + 1e-12).all()

    empty = vessel_visualizer._vessel_paths(network.empty_network())
    assert len(empty.points) == 0 and empty.pieces.shape[0] == 0


#############
# Lifecycle #
#############


@pytest.mark.parametrize("viewer_first", [False, True], ids=["listed-last", "listed-first"])
def test_viewer_sets_up_next_to_the_vasculature_and_draws_the_due_steps(
    viewer_first: bool, said: List[Tuple[str, str]]
) -> None:
    sim, vasculature, viewer = build(viewer_first=viewer_first, draw_interval=3)
    assert viewer.view_open and not viewer.paused
    assert viewer.frames_drawn == 1, "the retina before its first step"
    sim.take_steps(7)
    assert viewer.view_open
    assert viewer.frames_drawn == 1 + 2, "steps 3 and 6"
    assert viewer.seconds_drawing > 0
    assert vasculature.state["step"] == 7
    assert [level for level, _ in said] == ["INFO"] and "draws to memory" in said[0][1]
    sim.finalize()
    assert not any(level in ("WARNING", "ERROR") for level, _ in said)


def test_run_ends_by_itself_when_nobody_can_see_the_window(
    said: List[Tuple[str, str]],
) -> None:
    sim, vasculature, viewer = build(steps=10, hold_at_end=True)
    sim.run()
    assert viewer.view_open and vasculature.state["step"] == 10
    sim.finalize()
    assert not viewer.view_open and not pygame.display.get_init()
    assert viewer.frames_drawn == 1 + 5
    assert "drew 6 pictures" in said[-1][1]


@pytest.mark.parametrize(
    "close",
    [lambda: press(pygame.K_ESCAPE), lambda: press(pygame.K_q), click_close_button],
    ids=["escape", "q", "close-button"],
)
def test_closing_the_view_lets_the_simulation_carry_on(
    close: Callable[[], None], said: List[Tuple[str, str]]
) -> None:
    sim, vasculature, viewer = build(steps=12, draw_interval=1)
    sim.take_steps(4)
    frames = viewer.frames_drawn
    assert frames == 1 + 4

    close()
    sim.take_steps(4)
    assert not viewer.view_open and not pygame.display.get_init()
    assert viewer.frames_drawn == frames
    assert said[-1] == (
        "INFO",
        "The vessel view is closed; the simulation carries on without it.",
    )

    sim.run()
    sim.finalize()
    assert vasculature.state["step"] == 12
    pd.testing.assert_frame_equal(vasculature.vessel_nodes(), unwatched_nodes(12))
    assert viewer.render_frame().shape == (WINDOW[1], WINDOW[0], 3)


def test_no_picture_is_drawn_while_nothing_changes() -> None:
    sim, vasculature, viewer = build(step_days=8, draw_interval=1000, geometry_interval=1000)
    steps = simulation.run_development(sim)
    assert vasculature.development_complete
    assert viewer.frames_drawn == 1 + 1, "the start and the finished network"
    sim.take_steps(5)
    assert vasculature.state["step"] == steps and viewer.frames_drawn == 2

    press(pygame.K_PLUS)
    sim.take_steps(3)
    assert viewer.frames_drawn == 3, "a changed view is drawn once"


#############################
# No display, no pygame ... #
#############################


def test_without_a_display_the_viewer_switches_itself_off(
    monkeypatch: pytest.MonkeyPatch, said: List[Tuple[str, str]]
) -> None:
    def no_window(*args: Any, **kwargs: Any) -> None:
        pytest.fail("the viewer opens a window that nobody can see")

    # Without a display and without SDL_VIDEODRIVER, SDL falls back to its offscreen
    # driver: the variable alone does not tell whether a window can be seen. SDL itself
    # is not asked here: on a machine with a display it would connect to it.
    monkeypatch.delenv("SDL_VIDEODRIVER")
    monkeypatch.setattr(pygame.display, "init", lambda: None)
    monkeypatch.setattr(pygame.display, "get_driver", lambda: "offscreen")
    monkeypatch.setattr(pygame.display, "set_mode", no_window)

    sim, vasculature, viewer = build(steps=6)
    assert not viewer.view_open
    sim.run()
    sim.finalize()
    assert vasculature.state["step"] == 6 and viewer.frames_drawn == 0
    assert said == [("INFO", "No display: the simulation runs without the vessel view.")]
    # pictures can still be made
    assert like_an_artery(viewer.render_frame()).any()


def test_a_display_that_cannot_be_used_switches_the_viewer_off(
    monkeypatch: pytest.MonkeyPatch, said: List[Tuple[str, str]]
) -> None:
    def no_window(*args: Any, **kwargs: Any) -> None:
        raise pygame.error("No available video device")

    monkeypatch.setattr(pygame.display, "set_mode", no_window)
    sim, vasculature, viewer = build(steps=6)
    assert not viewer.view_open
    sim.run()
    sim.finalize()
    assert vasculature.state["step"] == 6
    assert len(said) == 1 and "No available video device" in said[0][1]


def test_without_pygame_the_simulation_runs_unseen(
    monkeypatch: pytest.MonkeyPatch, said: List[Tuple[str, str]]
) -> None:
    monkeypatch.setattr(vessel_visualizer, "pygame", None)
    sim, vasculature, viewer = build(steps=6)
    assert not viewer.view_open
    sim.run()
    sim.finalize()
    assert vasculature.state["step"] == 6
    assert [level for level, _ in said] == ["WARNING"]
    assert "pygame is not installed" in said[0][1]
    with pytest.raises(ModuleNotFoundError, match="pygame"):
        viewer.render_frame()


def test_no_window_is_opened_when_the_configuration_says_so(
    monkeypatch: pytest.MonkeyPatch, said: List[Tuple[str, str]]
) -> None:
    def no_display(*args: Any, **kwargs: Any) -> None:
        pytest.fail("the viewer touches the display")

    monkeypatch.setattr(pygame.display, "init", no_display)
    sim, vasculature, viewer = build(steps=6, open_window=False)
    sim.run()
    sim.finalize()
    assert not viewer.view_open and viewer.frames_drawn == 0 and said == []
    assert like_an_artery(viewer.render_frame()).any()


def test_a_view_that_fails_is_closed_and_the_simulation_carries_on(
    monkeypatch: pytest.MonkeyPatch, said: List[Tuple[str, str]]
) -> None:
    def broken(*args: Any, **kwargs: Any) -> None:
        raise RuntimeError("the display is gone")

    sim, vasculature, viewer = build(steps=8, draw_interval=1)
    sim.take_steps(2)
    monkeypatch.setattr(pygame.display, "flip", broken)
    sim.take_steps(2)
    assert not viewer.view_open
    assert [level for level, _ in said].count("ERROR") == 1
    sim.run()
    sim.finalize()
    assert vasculature.state["step"] == 8
    assert [level for level, _ in said].count("ERROR") == 1


#########################
# The end of a run      #
#########################


def test_final_picture_stays_until_somebody_closes_the_window(
    monkeypatch: pytest.MonkeyPatch, said: List[Tuple[str, str]]
) -> None:
    sim, vasculature, viewer = build(steps=6, draw_interval=4)
    sim.run()
    frames_at = [viewer.frames_drawn]

    def somebody_looks_and_leaves(milliseconds: int) -> None:
        frames_at.append(viewer.frames_drawn)
        if len(frames_at) == 3:
            press(pygame.K_v)
        if len(frames_at) == 5:
            press(pygame.K_ESCAPE)

    somebody_is_at_the_window(monkeypatch)
    monkeypatch.setattr(pygame.time, "wait", somebody_looks_and_leaves)
    sim.finalize()

    # the last state is drawn once, although step 6 was not due, and again when the
    # veins are hidden
    first = frames_at[0]
    assert frames_at == [first, first + 1, first + 1, first + 2, first + 2]
    assert not viewer.view_open and not viewer.show["veins"]
    assert any("stays open until it is closed" in text for _, text in said)
    assert "simulation ended" in viewer._status_line(viewer._current_scene())


def test_window_closes_with_the_run_when_it_is_not_to_be_held(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sim, vasculature, viewer = build(steps=4, hold_at_end=False)
    sim.run()
    somebody_is_at_the_window(monkeypatch)
    sim.finalize()
    assert not viewer.view_open


def test_an_interrupt_ends_the_wait_for_the_window(
    monkeypatch: pytest.MonkeyPatch, said: List[Tuple[str, str]]
) -> None:
    def control_c(milliseconds: int) -> None:
        raise KeyboardInterrupt

    sim, vasculature, viewer = build(steps=4)
    sim.run()
    somebody_is_at_the_window(monkeypatch)
    monkeypatch.setattr(pygame.time, "wait", control_c)
    sim.finalize()
    assert not viewer.view_open
    assert said[-2] == ("INFO", "Interrupted: the vessel view is closed.")


############
# Controls #
############


def test_space_holds_the_simulation_until_it_is_pressed_again(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sim, vasculature, viewer = build(draw_interval=1000)
    sim.take_steps(3)
    frames = viewer.frames_drawn
    seen: List[Tuple[bool, str]] = []

    def look() -> None:
        seen.append((viewer.paused, viewer._status_line(viewer._current_scene())))

    spend_a_pause(monkeypatch, sim, [look] * 3)
    assert [paused for paused, _ in seen] == [True, True, True] and not viewer.paused
    assert all(status.endswith("PAUSED") for _, status in seen)
    assert vasculature.state["step"] == 4
    assert "PAUSED" not in viewer._status_line(viewer._current_scene())
    # a paused view shows the step it is held at, and the resumed one loses the notice
    assert viewer.frames_drawn == frames + 2

    sim.take_steps(3)
    assert vasculature.state["step"] == 7


def test_n_advances_a_paused_simulation_by_one_step(monkeypatch: pytest.MonkeyPatch) -> None:
    sim, vasculature, viewer = build(draw_interval=1000)
    somebody_is_at_the_window(monkeypatch)
    steps_seen: List[int] = []

    def one_step_at_a_time(milliseconds: int) -> None:
        steps_seen.append(vasculature.state["step"])
        press(pygame.K_SPACE if len(steps_seen) == 4 else pygame.K_n)

    monkeypatch.setattr(pygame.time, "wait", one_step_at_a_time)
    press(pygame.K_SPACE)
    for _ in range(4):
        sim.step()
    assert steps_seen == [1, 2, 3, 4] and not viewer.paused
    assert viewer.frames_drawn == 1 + 4 + 1, "every step that was held, and the resumed view"


def test_a_window_that_nobody_sees_cannot_be_paused() -> None:
    sim, vasculature, viewer = build()
    press(pygame.K_SPACE)
    sim.take_steps(2)
    assert not viewer.paused and vasculature.state["step"] == 2


def test_zoom_and_pan_move_the_view_and_r_restores_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sim, vasculature, viewer = build(supersampling=1)
    sim.take_steps(EARLY_STEP)
    zoom_step, pan_step = vessel_visualizer.ZOOM_STEP, vessel_visualizer.PAN_STEP
    views: List[Tuple[float, float, float]] = []
    pictures: List[np.ndarray] = []

    def look() -> None:
        views.append(viewer.field_of_view)
        pictures.append(viewer.render_frame(heads_up=False))

    def drag() -> None:
        motion = {"pos": (100, 100), "rel": (30, -20), "buttons": (1, 0, 0)}
        pygame.event.post(pygame.event.Event(pygame.MOUSEMOTION, **motion))

    def move_without_a_button() -> None:
        motion = {"pos": (100, 100), "rel": (30, -20), "buttons": (0, 0, 0)}
        pygame.event.post(pygame.event.Event(pygame.MOUSEMOTION, **motion))

    def wheel() -> None:
        pygame.event.post(pygame.event.Event(pygame.MOUSEWHEEL, x=0, y=2))

    spend_a_pause(
        monkeypatch,
        sim,
        [
            look,  # 0: the whole retina
            lambda: press(pygame.K_PLUS),
            look,  # 1
            lambda: press(pygame.K_MINUS),
            look,  # 2: the whole retina again
            lambda: press(pygame.K_RIGHT, pygame.K_UP),
            look,  # 3
            lambda: press(pygame.K_LEFT, pygame.K_DOWN),
            look,  # 4: back
            drag,
            look,  # 5
            move_without_a_button,
            look,  # 6: as 5
            lambda: press(pygame.K_r),
            look,  # 7: the whole retina
            wheel,
            look,  # 8
            lambda: press(pygame.K_r),
        ],
    )
    home_x, home_y, home_width = views[0]
    scale = WINDOW[0] / home_width
    sites = vasculature.state["pts"]
    # the whole retina, with a little room around it
    assert home_x == pytest.approx((sites[:, 0].min() + sites[:, 0].max()) / 2)
    assert home_y == pytest.approx((sites[:, 1].min() + sites[:, 1].max()) / 2)
    assert (
        np.ptp(sites[:, 1]) < home_width * WINDOW[1] / WINDOW[0] < 1.1 * np.ptp(sites[:, 1])
    )
    assert same_picture(
        pictures[0],
        viewer.render_frame(center=(home_x, home_y), width_mm=home_width, heads_up=False),
    )

    assert views[1] == pytest.approx((home_x, home_y, home_width / zoom_step))
    assert not same_picture(pictures[1], pictures[0])
    assert views[2] == pytest.approx(views[0]) and same_picture(pictures[2], pictures[0])

    step = pan_step * min(WINDOW) / scale
    assert views[3] == pytest.approx((home_x + step, home_y + step, home_width))
    assert views[4] == pytest.approx(views[0]) and same_picture(pictures[4], pictures[0])

    # a drag takes the retina along with the pointer
    assert views[5] == pytest.approx((home_x - 30 / scale, home_y - 20 / scale, home_width))
    assert same_picture(pictures[5][:-20, 30:], pictures[0][20:, :-30])
    assert views[6] == views[5]
    assert views[7] == pytest.approx(views[0]) and same_picture(pictures[7], pictures[0])

    # the wheel magnifies about the pointer, which the memory driver has at the corner
    x, y, width = views[8]
    assert width == pytest.approx(home_width / zoom_step**2)
    height_ratio = WINDOW[1] / WINDOW[0]
    assert x - width / 2 == pytest.approx(home_x - home_width / 2)
    assert y + width * height_ratio / 2 == pytest.approx(
        home_y + home_width * height_ratio / 2
    )
    assert viewer.field_of_view == pytest.approx(views[0])
    assert viewer.view_open


def test_zoom_and_pan_have_limits(monkeypatch: pytest.MonkeyPatch) -> None:
    sim, vasculature, viewer = build()
    low, high = vessel_visualizer.ZOOM_LIMITS
    home = viewer.field_of_view
    sites = vasculature.state["pts"]
    views: List[Tuple[float, float, float]] = []
    spend_a_pause(
        monkeypatch,
        sim,
        [
            lambda: press(*[pygame.K_KP_PLUS] * 30),
            lambda: views.append(viewer.field_of_view),
            lambda: press(*[pygame.K_MINUS] * 60),
            lambda: views.append(viewer.field_of_view),
            lambda: press(*[pygame.K_LEFT] * 200),
            lambda: views.append(viewer.field_of_view),
        ],
    )
    assert views[0][2] == pytest.approx(home[2] / high)
    assert views[1][2] == pytest.approx(home[2] / low)
    assert views[2][0] == pytest.approx(sites[:, 0].min()), "the retina stays in sight"
    assert viewer.view_open


def test_layer_keys_show_and_hide_what_they_name(monkeypatch: pytest.MonkeyPatch) -> None:
    sim, vasculature, viewer = build(supersampling=1)
    sim.take_steps(EARLY_STEP)
    keys = {
        pygame.K_a: ("arteries", "artery"),
        pygame.K_v: ("veins", "vein"),
        pygame.K_t: ("tissue", "tissue"),
        pygame.K_p: ("plexus", "plexus"),
    }
    seen: Dict[str, List[bool]] = {layer: [] for layer, _ in keys.values()}

    def look_for(layer: str, color: str) -> Callable[[], None]:
        def look() -> None:
            shown = has_color(viewer.render_frame(heads_up=False), color).any()
            seen[layer].append(bool(shown) and viewer.show[layer])

        return look

    actions: List[Callable[[], None]] = []
    for key, (layer, color) in keys.items():
        look = look_for(layer, color)
        actions += [look, lambda key=key: press(key), look, lambda key=key: press(key), look]
    spend_a_pause(monkeypatch, sim, actions)
    assert seen == {layer: [True, False, True] for layer in seen}
    assert viewer.show == vessel_visualizer.SHOWN_BY_DEFAULT


def test_a_held_key_toggles_once_but_keeps_moving(monkeypatch: pytest.MonkeyPatch) -> None:
    sim, vasculature, viewer = build()
    home = viewer.field_of_view

    def hold(key: int) -> Callable[[], None]:
        def repeat() -> None:
            for _ in range(4):  # the key repeats while it is down
                pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))

        return repeat

    spend_a_pause(monkeypatch, sim, [hold(pygame.K_a), hold(pygame.K_EQUALS)])
    assert not viewer.show["arteries"]
    assert viewer.field_of_view[2] == pytest.approx(home[2] / vessel_visualizer.ZOOM_STEP**4)


def window_content() -> np.ndarray:
    """What the window shows: the memory driver keeps its pixels like any other."""
    return pygame.surfarray.array3d(pygame.display.get_surface()).transpose(1, 0, 2)


def test_window_shows_the_picture_with_key_hints_until_h_is_pressed() -> None:
    sim, vasculature, viewer = build(draw_interval=1)
    sim.take_steps(EARLY_STEP)
    shown = window_content()
    assert like_an_artery(shown).any()
    hints = (shown != viewer.render_frame()).any(axis=-1)
    rows = np.nonzero(hints)[0]
    line = vessel_visualizer.FONT_SIZE
    assert has_color(shown, "text")[hints].sum() > 300
    # at the bottom, and on several lines in so narrow a window
    assert rows.min() > WINDOW[1] - 8 * line and rows.max() > WINDOW[1] - line
    assert rows.max() - rows.min() > 2 * line

    press(pygame.K_h)
    sim.step()
    assert (window_content() == viewer.render_frame()).all()
    press(pygame.K_h)
    sim.step()
    assert (window_content() != viewer.render_frame()).any()


def test_window_shows_the_vessels_as_they_were_computed_last() -> None:
    """The geometry of the vessels is costly, so the vasculature computes it at
    intervals. Between two computations the window shows the vessels of the last one,
    and says of which step they are; a picture that is asked for shows them as they are."""
    interval = 6
    sim, vasculature, viewer = build(
        draw_interval=1, supersampling=1, geometry_interval=interval
    )
    press(pygame.K_h)  # without the key hints, the window is the picture
    sim.take_steps(interval)
    computed = window_content()
    assert has_color(computed, "artery").any() and has_color(computed, "vein").any()
    assert (computed == viewer.render_frame()).all()

    sim.take_steps(interval - 1)
    behind = window_content()
    status = viewer._status_line(viewer._current_scene(latest=True))
    assert status.endswith(f"mm of vessels at step {interval}")
    for vessel in ("artery", "vein"):
        assert (has_color(behind, vessel) == has_color(computed, vessel)).all()
    # tissue and plexus are those of the present step all the same
    assert has_color(behind, "tissue").sum() < has_color(computed, "tissue").sum()

    present = viewer.render_frame()
    assert has_color(present, "artery").sum() > has_color(behind, "artery").sum()
    assert "at step" not in viewer._status_line(viewer._current_scene())

    sim.step()
    assert vasculature.state["step"] == 2 * interval
    assert (window_content() == viewer.render_frame()).all()


def test_hints_are_wrapped_to_the_width_they_have() -> None:
    class TenPixelsALetter:
        def size(self, text: str) -> Tuple[int, int]:
            return 10 * len(text), 20

    phrases = ("ab cd", "ef", "ghijklmnop", "q")
    wrapped = functools.partial(vessel_visualizer._lines_of, phrases, TenPixelsALetter())
    assert wrapped(1000) == ["ab cd   ef   ghijklmnop   q"]
    assert wrapped(100) == ["ab cd   ef", "ghijklmnop", "q"]
    assert wrapped(30) == list(phrases)


def test_s_saves_the_picture_that_the_window_shows(tmp_path: Path) -> None:
    directory = tmp_path / "pictures"
    sim, vasculature, viewer = build(screenshot_directory=str(directory))
    sim.take_steps(EARLY_STEP)
    assert not directory.exists(), "nothing is written unless it is asked for"

    press(pygame.K_s, pygame.K_s)
    sim.step()
    step = EARLY_STEP + 1
    assert [path.name for path in viewer.screenshots] == [
        f"retina_seed{SEED}_step{step:04d}.png",
        f"retina_seed{SEED}_step{step:04d}_2.png",
    ]
    assert sorted(directory.iterdir()) == sorted(viewer.screenshots)
    for path in viewer.screenshots:
        saved = pygame.surfarray.array3d(pygame.image.load(str(path))).transpose(1, 0, 2)
        assert (saved == viewer.render_frame()).all()
    assert viewer.view_open


def test_pictures_go_to_the_results_directory_by_default(tmp_path: Path) -> None:
    vasculature, viewer = RetinalVasculature(), VesselVisualizer()
    settings = configuration()
    settings["output_data"] = {"results_directory": str(tmp_path)}
    sim = InteractiveContext(
        components=[vasculature, viewer], configuration=settings, logging_verbosity=0
    )
    assert viewer.screenshot_directory == tmp_path
    press(pygame.K_s)
    sim.step()
    assert [path.parent for path in viewer.screenshots] == [tmp_path]

    sim, vasculature, viewer = build()
    assert viewer.screenshot_directory == Path.cwd()


def test_window_can_be_resized() -> None:
    sim, vasculature, viewer = build(draw_interval=1000)
    sim.take_steps(EARLY_STEP)
    frames = viewer.frames_drawn
    pygame.display.set_mode((400, 200), pygame.RESIZABLE)
    pygame.event.post(pygame.event.Event(pygame.VIDEORESIZE, size=(400, 200), w=400, h=200))
    sim.step()
    assert viewer.view_open and viewer.frames_drawn == frames + 1
    assert viewer.render_frame().shape == (200, 400, 3)
    assert like_an_artery(viewer.render_frame()).any()


#################
# Configuration #
#################


def test_configuration_reaches_the_viewer() -> None:
    sim, vasculature, viewer = build(
        draw_interval=5,
        supersampling=3,
        hold_at_end=False,
        show={"tissue": False},
        colors={"artery": [250, 10, 20]},
    )
    assert viewer.window_size == WINDOW
    assert (viewer.draw_interval, viewer.supersampling, viewer.hold_at_end) == (5, 3, False)
    assert viewer.show == {**vessel_visualizer.SHOWN_BY_DEFAULT, "tissue": False}
    assert viewer.colors == {**COLORS, "artery": (250, 10, 20)}
    sim.take_steps(EARLY_STEP)
    image = picture(viewer)
    assert not has_color(image, "tissue").any() and has_color(image, "plexus").any()
    assert (image == np.array([250, 10, 20], dtype=np.uint8)).all(axis=-1).any()
    assert not has_color(image, "artery").any()

    defaults = VesselVisualizer.CONFIGURATION_DEFAULTS["vessel_visualizer"]
    assert defaults["hold_at_end"] is True and defaults["open_window"] is True
    assert defaults["show"] == {layer: True for layer in LAYERS}


@pytest.mark.parametrize(
    "mistake, message",
    [
        ({"window_size": [0, 100]}, "window_size"),
        ({"window_size": 800}, "window_size"),
        ({"window_size": [100, 100, 3]}, "window_size"),
        ({"draw_interval": 0}, "draw_interval"),
        ({"draw_interval": 1.5}, "draw_interval"),
        ({"supersampling": 5}, "supersampling"),
        ({"hold_at_end": "yes"}, "hold_at_end"),
        ({"open_window": 1}, "open_window"),
        ({"show": {"capillaries": True}}, "capillaries"),
        ({"show": {"veins": "no"}}, "show.veins"),
        ({"colors": {"artery": [300, 0, 0]}}, "colors.artery"),
        ({"colors": {"vein": "blue"}}, "colors.vein"),
        ({"colors": {"lumen": [1, 2, 3]}}, "lumen"),
        ({"draw_intervall": 3}, "draw_intervall"),
    ],
    ids=lambda value: next(iter(value)) if isinstance(value, dict) else None,
)
def test_a_configuration_mistake_is_named(mistake: Dict[str, Any], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        build(**mistake)
    assert not pygame.display.get_init(), "no window is left behind"


def test_viewer_needs_the_vasculature_it_shows() -> None:
    with pytest.raises(ValueError, match="exactly one RetinalVasculature"):
        InteractiveContext(
            components=[VesselVisualizer()],
            configuration={"population": {"population_size": 0}},
            logging_verbosity=0,
        )


##################
# Specifications #
##################


COARSE = {"retinal_vasculature": {"plexus": COARSE_PLEXUS}}


def test_default_specification_shows_the_retina() -> None:
    with open(simulation.DEFAULT_SPEC) as f:
        spec = yaml.safe_load(f)
    assert COMPONENTS[-1] in spec["components"]["vivarium_eye_vessels.components"]
    defaults = VesselVisualizer.CONFIGURATION_DEFAULTS["vessel_visualizer"]
    for name, value in spec["configuration"]["vessel_visualizer"].items():
        assert value == defaults[name], f"the specification states the default of {name}"

    sim = InteractiveContext(
        str(simulation.DEFAULT_SPEC), configuration=COARSE, logging_verbosity=0
    )
    viewer = sim.list_components()["vessel_visualizer"]
    sim.take_steps(4)
    assert viewer.view_open and viewer.frames_drawn == 1 + 4 // viewer.draw_interval
    sim.finalize()
    assert not viewer.view_open


def test_headless_helpers_leave_the_viewer_and_its_settings_out() -> None:
    logger.disable("vivarium")
    try:
        sim = simulation.build_vasculature_simulation(overrides=COARSE)
        sim.take_steps(2)
        sim.finalize()
    finally:
        logger.enable("vivarium")
    components = sim.list_components().values()
    assert not any(isinstance(component, VesselVisualizer) for component in components)
    assert "vessel_visualizer" not in sim.configuration
    assert not pygame.display.get_init()


def simulate_run(directory: Path, steps: int) -> List[str]:
    """The command that runs a watched coarse eye for so many steps."""
    path = directory / "watched_eye.yaml"
    spec = {
        "components": {"vivarium_eye_vessels.components": COMPONENTS},
        "configuration": configuration(steps),
    }
    path.write_text(yaml.safe_dump(spec))
    command = "from vivarium.interface.cli import simulate; simulate()"
    return [sys.executable, "-c", command, "run", str(path), "-o", str(directory / "output")]


def environment(**display: str) -> Dict[str, str]:
    """The environment of this process with nothing in it that says where to draw,
    except what is given."""
    # XDG_RUNTIME_DIR says it too: without WAYLAND_DISPLAY a Wayland client looks there
    # for the socket wayland-0, which is where a desktop session has its compositor.
    where_to_draw = (
        "SDL_VIDEODRIVER",
        "DISPLAY",
        "WAYLAND_DISPLAY",
        "WAYLAND_SOCKET",
        "XDG_RUNTIME_DIR",
    )
    kept = {name: value for name, value in os.environ.items() if name not in where_to_draw}
    return {**kept, "PYTHONUNBUFFERED": "1", **display}


@pytest.mark.parametrize(
    "display, expected",
    [
        ({"SDL_VIDEODRIVER": "dummy"}, "The vessel view drew 6 pictures"),
        pytest.param(
            {},
            "No display: the simulation runs without the vessel view.",
            marks=pytest.mark.skipif(
                sys.platform != "linux", reason="every session has a display here"
            ),
        ),
    ],
    ids=["memory-driver", "no-display"],
)
def test_simulate_run_ends_by_itself(
    display: Dict[str, str], expected: str, tmp_path: Path
) -> None:
    run = subprocess.run(
        simulate_run(tmp_path, steps=10),
        cwd=tmp_path,
        env=environment(**display),
        capture_output=True,
        text=True,
        timeout=300,
    )
    output = run.stdout + run.stderr
    assert run.returncode == 0, output[-3000:]
    assert expected in output
    assert "Simulation finished" in output
    (results,) = (tmp_path / "output" / "watched_eye").glob("*/results")
    assert sorted(path.name for path in results.iterdir()) == [
        f"vessel_network_seed{SEED}.json",
        f"vessel_network_seed{SEED}.parquet",
    ]
    watched = network.load_network(results / f"vessel_network_seed{SEED}.parquet")
    pd.testing.assert_frame_equal(watched, unwatched_nodes(10))


@pytest.mark.skipif(sys.platform == "win32", reason="no termination signal to send")
def test_a_termination_signal_ends_a_watched_run(tmp_path: Path) -> None:
    """SDL would take the signal for a request to close the window, and the run
    would carry on to its end without the view."""
    run = subprocess.Popen(
        simulate_run(tmp_path, steps=400),
        cwd=tmp_path,
        env=environment(SDL_VIDEODRIVER="dummy"),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    lost_patience = threading.Timer(300, run.kill)
    lost_patience.start()
    try:
        seen = []
        for line in run.stdout:
            seen.append(line)
            if "2025-01-05 00:00:00" in line:  # the third step is under way
                break
        else:
            pytest.fail(
                "the run ended before it could be terminated:\n" + "".join(seen[-20:])
            )
        run.send_signal(signal.SIGTERM)
        rest = run.stdout.read()
        assert run.wait() == -signal.SIGTERM, rest[-3000:]
        assert "Simulation finished" not in rest
    finally:
        lost_patience.cancel()
        run.kill()
        run.stdout.close()
