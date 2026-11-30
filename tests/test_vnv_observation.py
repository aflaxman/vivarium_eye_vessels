"""The observation model: from a node table to the mask an expert would have drawn, and
to the artery/vein label that goes with it.

The networks here are built by hand (straight vessels of chosen caliber), so the tests
say what the labeller does with a vessel and do not depend on the growth engine. Nothing
is downloaded: what needs the HRF data is skipped when the data is not cached.
"""

import io
import urllib.error
import zipfile
from pathlib import Path
from typing import Any, Callable, Dict, List, Sequence, Tuple

import numpy as np
import pandas as pd
import pytest
from PIL import Image
from scipy import ndimage

from vivarium_eye_vessels.retina import ARTERY, VEIN
from vivarium_eye_vessels.vnv import observation as obs
from vivarium_eye_vessels.vnv import reference_data

RIGHT_EYE_FRAME = "07_h"  # smooth strokes: the model draws this frame without edge jitter
LEFT_EYE_FRAME = "02_h"
RAGGED_FRAME = "14_h"  # hand-painted label
GREEN_CROSSINGS_FRAME = RIGHT_EYE_FRAME  # its artery/vein label leaves crossings unassigned
PAINTED_OVER_FRAME = LEFT_EYE_FRAME  # its label paints one vessel over the other
NO_NOISE = {"d50_px": 0.0, "edge_jitter_px": 0.0}  # every vessel drawn, with even edges
# ... and every trunk handed over at the same distance, no twig left undetermined by chance
ONE_HANDOVER = {**NO_NOISE, "handover_sigma": 0.0, "undetermined_twig": 0.0}
# What the labeller knows of two places, switched off: no vessel is lost in the cup of
# the nerve head (the vessels built here start anywhere) or let go before the rim
NO_PLACES = {"cup_depth": 0.0, "rim_stop_thin": 0.0, "rim_stop_wide": 0.0}
# A labeller who sees what is above the threshold and nothing below it, everywhere, and
# draws it with even edges where it lies
STEADY = {"vis_sigma": 0.0, "edge_jitter_px": 0.0, **NO_PLACES}
KEEN_FRAME, STRICT_FRAME = "01_h", "03_h"  # twigs followed furthest, and least far
ONE_FINE_BRUSH_FRAME = "05_h"  # its labeller had no brush under 4 px
DISC_MM = (4.7, 0.5)  # optic disc of the eyes built here
DISC_RADIUS_MM = 0.9
# Share of the vessel pixels that are green in the real artery/vein labels at working
# resolution: the four that paint one vessel over the other at a crossing (01-04) and
# the eleven that leave crossings unassigned (05-15)
REAL_UNASSIGNED_SHARE = {False: (0.011, 0.057), True: (0.052, 0.110)}
REAL_CROSSINGS = (30, 65)  # places where artery and vein overlap in a label of 05-15
EIGHT_CONNECTED = np.ones((3, 3), dtype=int)
HALF_A_BLOCK = 255 * obs.REDUCTION**2 // 2  # of what a fully labelled block sums to


def vessel(
    start: Tuple[float, float],
    end: Tuple[float, float],
    diameter_px: float | Sequence[float],
    vtype: int = ARTERY,
    spacing_mm: float = 0.1,
) -> pd.DataFrame:
    """A straight vessel (mm) as a node table; ``diameter_px`` is its caliber in native
    pixels, constant or running linearly from the first value to the second."""
    length = float(np.hypot(end[0] - start[0], end[1] - start[1]))
    n = max(int(round(length / spacing_mm)), 1) + 1
    along = np.linspace(0.0, 1.0, n)
    first, last = np.broadcast_to(np.asarray(diameter_px, dtype=float), (2,))
    return pd.DataFrame(
        {
            "x": start[0] + along * (end[0] - start[0]),
            "y": start[1] + along * (end[1] - start[1]),
            "z": 0.0,
            "parent": np.arange(n) - 1,
            "radius": 0.5 * (first + along * (last - first)) * obs.MM_PER_NATIVE_PX,
            "vtype": vtype,
            "layer": 0,
            "link": -1,
        }
    )


def network(*vessels: pd.DataFrame) -> pd.DataFrame:
    """Node tables joined into one, each keeping its own root."""
    tables, offset = [], 0
    for table in vessels:
        table = table.copy()
        table["parent"] = np.where(table["parent"] >= 0, table["parent"] + offset, -1)
        table.index = np.arange(offset, offset + len(table))
        tables.append(table)
        offset += len(table)
    return pd.concat(tables)


def course(*stretches: pd.DataFrame) -> pd.DataFrame:
    """Vessels laid end to end as one vessel: each starts where the one before it ends."""
    table = network(*stretches)
    first = np.cumsum([len(stretch) for stretch in stretches])[:-1]
    table.loc[first, "parent"] = first - 1
    return table


def tree(stem: pd.DataFrame, *branches: Tuple[int, pd.DataFrame]) -> pd.DataFrame:
    """A vessel with side branches: each branch, a vessel or a tree of its own, leaves
    the stem at the node given with it, on which its first node lies."""
    table = network(stem, *(branch for _, branch in branches))
    first = len(stem)
    for node, branch in branches:
        table.loc[first, "parent"] = node
        first += len(branch)
    return table


def eye(nodes: pd.DataFrame) -> pd.DataFrame:
    """A network as an eye that says where its optic disc is: at ``DISC_MM``."""
    nodes.attrs["anat"] = {
        "disc": list(DISC_MM),
        "disc_radius": DISC_RADIUS_MM,
        "fovea": [0.0, 0.0],
    }
    return nodes


def polar(origin: Sequence[float], heading_deg: float, length: float) -> Tuple[float, float]:
    """The point ``length`` mm from ``origin`` in the direction ``heading_deg``."""
    angle = np.radians(heading_deg)
    return (origin[0] + length * np.cos(angle), origin[1] + length * np.sin(angle))


def comb(diameter_px: float, n: int = 12, length_mm: float = 14.0) -> pd.DataFrame:
    """Parallel vessels of one caliber across the middle of the field, 0.6 mm apart."""
    heights = (np.arange(n) - (n - 1) / 2) * 0.6
    return network(
        *(
            vessel((-length_mm / 2, y), (length_mm / 2, y), diameter_px, ARTERY + k % 2)
            for k, y in enumerate(heights)
        )
    )


def label(
    nodes: pd.DataFrame, frame: str = RIGHT_EYE_FRAME, seed: int = 0, **params: float
) -> np.ndarray:
    """The native drawing of a network, both vessel types together."""
    native = obs.draw_native(nodes, frame, seed, params, field="analytic")
    return native["artery"] | native["vein"]


def painted(
    nodes: pd.DataFrame, frame: str, seed: int = 0, **params: Any
) -> Dict[str, np.ndarray]:
    """The native drawing of a network with its artery/vein label."""
    return obs.draw_native(nodes, frame, seed, params, field="analytic")


def colours(
    native: Dict[str, np.ndarray], points_mm: Sequence[Sequence[float]], frame: str
) -> str:
    """The colour of a native artery/vein label at points of the eye, a letter each: r
    (artery), b (vein), g (unassigned) or - (nothing drawn)."""
    points = np.asarray(points_mm, dtype=float).reshape(-1, 2)
    cols, rows = obs.to_native(points[:, 0], points[:, 1], frame)
    rows, cols = np.rint(rows).astype(int), np.rint(cols).astype(int)
    letters = np.full(len(points), "-")
    for letter, key in (
        ("r", "label_artery"),
        ("b", "label_vein"),
        ("g", "label_unassigned"),
    ):
        letters[native[key][rows, cols]] = letter
    return "".join(letters)


def handover_mm(frame: str) -> float:
    """Distance from the disc centre at which the model hands a trunk of the eyes built
    here over to its colour in a frame, when all trunks are handed over alike."""
    return obs.HANDOVER_GAIN * obs.frame_info(frame)["handover"] * DISC_RADIUS_MM


def block_sums(label: np.ndarray) -> np.ndarray:
    """A label, boolean or with grey levels up to 255, summed in whole numbers over
    every whole block of native pixels that makes a working pixel (255 where labelled)."""
    label = np.asarray(label)
    levels = label.astype(np.int64) * (255 if label.dtype == bool else 1)
    rows, columns = (side // obs.REDUCTION for side in levels.shape)
    blocks = levels[: rows * obs.REDUCTION, : columns * obs.REDUCTION]
    return blocks.reshape(rows, obs.REDUCTION, columns, obs.REDUCTION).sum(axis=(1, 3))


def cached(fetch: Callable[..., List[Path]]) -> List[Path]:
    try:
        return fetch(download=False)
    except reference_data.ReferenceDataUnavailable as error:
        pytest.skip(f"not cached: {error}")


# ----------------------------------------------------------------------------
# scale and frames
# ----------------------------------------------------------------------------
def test_one_scale_serves_native_and_working_images() -> None:
    assert obs.UM_PER_NATIVE_PX == 5.2
    assert obs.UM_PER_WORKING_PX == pytest.approx(20.8)
    assert obs.MM_PER_WORKING_PX == pytest.approx(obs.REDUCTION * obs.MM_PER_NATIVE_PX)
    assert obs.NATIVE_SHAPE == (2336, 3504)
    assert obs.WORKING_SHAPE == (584, 876)


def test_frames_are_the_fifteen_photographs_with_their_landmarks() -> None:
    names = obs.frames()
    assert names == [f"{number:02d}_h" for number in range(1, 16)]
    infos = [obs.frame_info(name) for name in names]
    assert sum(info["disc_on_right"] for info in infos) == 8

    distances = []
    for info in infos:
        for x, y in ((info["fovea_x"], info["fovea_y"]), (info["disc_cx"], info["disc_cy"])):
            assert 0 < x < obs.NATIVE_SHAPE[1] and 0 < y < obs.NATIVE_SHAPE[0]
            assert np.hypot(x - info["fov_cx"], y - info["fov_cy"]) < info["fov_diameter"] / 2
        assert (info["disc_cx"] > info["fovea_x"]) == info["disc_on_right"]
        distances.append(
            np.hypot(info["disc_cx"] - info["fovea_x"], info["disc_cy"] - info["fovea_y"])
        )
    # the scale puts the disc-fovea distance of these eyes where anatomy has it (4.76 mm)
    assert np.mean(distances) * obs.MM_PER_NATIVE_PX == pytest.approx(4.76, rel=0.05)
    # and the camera's 60 degree field at 0.288 mm per degree, 17.3 mm, within its uncertainty
    field_mm = np.mean([info["fov_diameter"] for info in infos]) * obs.MM_PER_NATIVE_PX
    assert field_mm == pytest.approx(60 * 0.288, rel=obs.SCALE_RELATIVE_UNCERTAINTY)


def test_frames_carry_the_hand_of_their_labellers() -> None:
    infos = {name: obs.frame_info(name) for name in obs.frames()}
    numbers = {name: int(name[:2]) for name in infos}
    # the vessel masks: five are painted by hand, and six hands used a wider thin brush
    assert [name for name, info in infos.items() if info["hand_painted"]] == [
        f"{number}_h" for number in range(11, 16)
    ]
    own_brush = {
        name: info["usual_px"]
        for name, info in infos.items()
        if info["usual_px"] != obs.PARAMS["w_usual_px"]
    }
    assert sorted(own_brush) == ["03_h", "11_h", "12_h", "13_h", "14_h", "15_h"]
    assert all(4.5 < brush < 5.8 for brush in own_brush.values())
    # one hand had no fine brush
    own_finest = {
        name: info["finest_px"]
        for name, info in infos.items()
        if info["finest_px"] != obs.PARAMS["w_min_px"]
    }
    assert own_finest == {ONE_FINE_BRUSH_FRAME: 4.0}
    # every labeller stopped following a twig at a caliber of their own; pooled over the
    # masks of a kind, it is the threshold of the parameters
    thresholds = np.array([info["d50_px"] for info in infos.values()])
    assert thresholds.min() == infos[KEEN_FRAME]["d50_px"] == 3.74
    assert thresholds.max() == infos[STRICT_FRAME]["d50_px"] == 5.15
    assert np.median(thresholds) == 4.60
    pooled = obs.PARAMS["d50_px"]
    assert thresholds[:10].mean() == pytest.approx(pooled, abs=0.01)
    assert thresholds[10:].mean() == pytest.approx(
        obs.HAND_PAINTED_D50_GAIN * pooled, abs=0.02
    )
    assert thresholds[:10].std(ddof=1) > 3 * thresholds[10:].std(ddof=1)
    # the artery/vein labels: where a trunk gets its colour, and what a crossing looks like
    handovers = np.array([info["handover"] for info in infos.values()])
    assert handovers.min() == 0.46 and handovers.max() == 1.14
    assert handovers.mean() == pytest.approx(0.87, abs=0.005)
    assert handovers.std(ddof=1) == pytest.approx(0.18, abs=0.005)
    for name, info in infos.items():
        assert info["crossings_green"] == (numbers[name] >= 5), name
    # the mean radius of the discs, for a network that does not say how large its disc is
    radii = [(info["disc_dh"] + info["disc_dv"]) / 4 for info in infos.values()]
    assert np.mean(radii) == pytest.approx(obs.DISC_RADIUS_PX, abs=0.1)


def test_frame_info_is_a_copy_and_unknown_frames_are_refused() -> None:
    info = obs.frame_info(RIGHT_EYE_FRAME)
    info["fovea_x"] = -1.0
    assert obs.frame_info(RIGHT_EYE_FRAME)["fovea_x"] > 0
    with pytest.raises(ValueError, match="Unknown frame"):
        obs.frame_info("16_h")
    with pytest.raises(ValueError, match="Unknown frame"):
        obs.render(comb(8.0, n=1), frame="16_h")


def test_seeds_take_the_frames_in_turn() -> None:
    names = obs.frames()
    assert [obs.frame_for_seed(seed) for seed in range(len(names))] == names
    assert obs.frame_for_seed(len(names) + 3) == names[3]


@pytest.mark.parametrize("frame", [RIGHT_EYE_FRAME, LEFT_EYE_FRAME])
def test_the_fovea_of_the_eye_lands_on_the_fovea_of_the_photograph(frame: str) -> None:
    info = obs.frame_info(frame)
    col, row = obs.to_native(0.0, 0.0, frame)
    assert (float(col), float(row)) == (info["fovea_x"], info["fovea_y"])

    x = np.array([-3.0, 0.4, 4.7])
    y = np.array([1.5, -2.0, 0.5])
    col, row = obs.to_native(x, y, frame)
    side = 1.0 if info["disc_on_right"] else -1.0
    np.testing.assert_allclose(col - info["fovea_x"], side * x / obs.MM_PER_NATIVE_PX)
    np.testing.assert_allclose(info["fovea_y"] - row, y / obs.MM_PER_NATIVE_PX)
    back_x, back_y = obs.from_native(col, row, frame)
    np.testing.assert_allclose(back_x, x, atol=1e-12)
    np.testing.assert_allclose(back_y, y, atol=1e-12)

    working_col, working_row = obs.to_working(x, y, frame)
    np.testing.assert_allclose(working_col, (col - 1.5) / 4)
    back_x, back_y = obs.from_working(working_col, working_row, frame)
    np.testing.assert_allclose(back_x, x, atol=1e-12)
    np.testing.assert_allclose(back_y, y, atol=1e-12)


def test_landmarks_of_a_frame_and_of_a_network_in_it() -> None:
    real = obs.frame_landmarks(LEFT_EYE_FRAME)
    info = obs.frame_info(LEFT_EYE_FRAME)
    assert real["fovea_col"] == pytest.approx((info["fovea_x"] - 1.5) / 4)
    assert real["dfd"] * obs.REDUCTION == pytest.approx(
        np.hypot(info["disc_cx"] - info["fovea_x"], info["disc_cy"] - info["fovea_y"])
    )
    assert not real["disc_on_right"]

    nodes = comb(8.0, n=1)
    nodes.attrs["anat"] = {"disc": [4.7, 0.5], "disc_radius": 0.9, "fovea": [0.0, 0.0]}
    simulated = obs.network_landmarks(nodes, LEFT_EYE_FRAME)
    assert simulated["fovea_col"] == pytest.approx(real["fovea_col"])
    assert simulated["fovea_row"] == pytest.approx(real["fovea_row"])
    assert simulated["dfd"] * obs.MM_PER_WORKING_PX == pytest.approx(np.hypot(4.7, 0.5))
    assert simulated["disc_dh"] * obs.MM_PER_WORKING_PX == pytest.approx(1.8)
    assert not simulated["disc_on_right"]
    assert simulated["disc_row"] < simulated["fovea_row"]  # +y is superior: up in the image


# ----------------------------------------------------------------------------
# the width law
# ----------------------------------------------------------------------------
def test_width_law_is_monotone_and_continuous_at_its_knee() -> None:
    knee = obs.PARAMS["d_true_px"]
    calibers = np.linspace(0.5, 3 * knee, 2000)
    widths = obs.drawn_width_px(calibers)
    assert np.all(np.diff(widths) >= 0)
    assert np.all(np.diff(widths[calibers > 4.5]) > 0)
    # no jump anywhere, the knee included: the slope stays below 2 px of stroke per px of caliber
    assert np.all(np.diff(widths) <= 2.0 * np.diff(calibers) + 1e-12)
    assert obs.drawn_width_px(knee) == pytest.approx(knee)
    assert obs.drawn_width_px(knee - 1e-6) == pytest.approx(knee, abs=1e-5)
    assert obs.drawn_width_px(knee + 1e-6) == pytest.approx(knee, abs=1e-5)

    np.testing.assert_allclose(
        obs.drawn_width_px(calibers[calibers >= knee]), calibers[calibers >= knee]
    )
    assert obs.drawn_width_px(5.0) == pytest.approx(
        5.0**2 / knee
    )  # under-drawn below the knee
    assert (
        obs.drawn_width_px(1.0) == obs.PARAMS["w_min_px"]
    )  # never finer than the finest brush


def test_width_law_follows_the_photographic_calibration() -> None:
    knee = obs.PARAMS["d_true_px"]
    for stroke_px, caliber_px in obs.WIDTH_EVIDENCE_PX:
        # the caliber that the law draws with this stroke
        modelled = np.sqrt(stroke_px * knee) if stroke_px < knee else stroke_px
        assert modelled == pytest.approx(caliber_px, abs=0.2), (stroke_px, caliber_px)
        assert obs.drawn_width_px(caliber_px) == pytest.approx(stroke_px, abs=0.3)
    # experts under-draw thin vessels: a vessel at the visibility threshold of the pooled
    # labeller gets the finest brush
    threshold = obs.PARAMS["d50_px"]
    assert obs.drawn_width_px(threshold) == pytest.approx(obs.PARAMS["w_min_px"], abs=0.05)


def test_width_law_in_um_goes_through_the_image_scale() -> None:
    calibers_um = np.array([10.0, 22.6, 30.0, 60.0, 120.0])
    np.testing.assert_allclose(
        obs.drawn_width_um(calibers_um),
        obs.drawn_width_px(calibers_um / obs.UM_PER_NATIVE_PX) * obs.UM_PER_NATIVE_PX,
    )
    assert obs.drawn_width_um(120.0) == pytest.approx(120.0)
    assert obs.drawn_width_um(5.0) == pytest.approx(3.0 * 5.2)
    # an override in um is the same override in pixels
    assert obs.drawn_width_um(41.6, {"d_true_um": 52.0}) == pytest.approx(41.6**2 / 52.0)
    assert obs.drawn_width_um(41.6, {"d_true_px": 10.0}) == pytest.approx(41.6**2 / 52.0)


def test_parameters_resolve_to_pixels_and_unknown_names_are_refused() -> None:
    assert obs.resolve_params() == obs.PARAMS
    resolved = obs.resolve_params({"d50_um": 26.0, "gap_max_mm": 0.52, "vis_sigma": 0.1})
    assert resolved["d50_px"] == pytest.approx(5.0)
    assert resolved["gap_max_px"] == pytest.approx(100.0)
    assert resolved["vis_sigma"] == 0.1
    assert obs.PARAMS["d50_px"] == 4.34  # the defaults are not touched

    physical = obs.physical_params()
    assert physical["d50_um"] == pytest.approx(obs.PARAMS["d50_px"] * 5.2)
    assert physical["vis_corr_mm"] == pytest.approx(obs.PARAMS["vis_corr_px"] * 0.0052)
    assert "d50_px" not in physical and physical["pickup_ratio"] == obs.PARAMS["pickup_ratio"]
    # the shortest piece that is drawn, and the caliber from which a vessel is typed
    assert physical["min_dash_mm"] == pytest.approx(0.15, abs=0.005)
    assert physical["d_typed_um"] == pytest.approx(29.4, abs=0.05)
    assert obs.resolve_params({"d_typed_um": 26.0})["d_typed_px"] == pytest.approx(5.0)
    # the rim of the field: how far before it a vessel is let go, and which vessels are wide
    assert physical["rim_margin_thin_mm"] == pytest.approx(0.29, abs=0.005)
    assert physical["rim_margin_wide_mm"] == pytest.approx(0.09, abs=0.005)
    assert physical["rim_wide_um"] == pytest.approx(31.4, abs=0.05)
    resolved = obs.resolve_params({"rim_margin_thin_mm": 0.52, "rim_wide_um": 26.0})
    assert resolved["rim_margin_thin_px"] == pytest.approx(100.0)
    assert resolved["rim_wide_px"] == pytest.approx(5.0)
    # what is left to the frame, or to the eye, stays undecided until a frame is drawn
    left_to_the_frame = (
        "edge_jitter_px",
        "edge_slow_px",
        "wander_px",
        "handover",
        "crossings_green",
    )
    left_to_the_eye = ("disc_mm", "disc_radius_mm", "cup_radius_mm", "cup_lost")
    assert all(physical[name] is None for name in left_to_the_frame + left_to_the_eye)

    with pytest.raises(ValueError, match="Unknown observation parameter"):
        obs.resolve_params({"d50": 4.0})


def stroke_width(
    make: Callable[[float], pd.DataFrame],
    x_mm: Tuple[float, float],
    copies: int = 16,
    frame: str = RIGHT_EYE_FRAME,
    seen: Dict[str, float] = NO_NOISE,
    **params: float,
) -> float:
    """Mean width (native px) of the stroke of a horizontal vessel between two places.

    ``make(y_mm)`` builds the vessel at one height. A stroke covers a whole number of
    pixel rows, one more or one fewer with the place of its centre between two rows, so
    the vessel is drawn ``copies`` times, each a further part of a pixel down. ``seen``
    says how the labeller sees the vessels: all of them, unless told otherwise.
    """
    apart_px = 96 + 1 / copies
    heights = [2.0 - k * apart_px * obs.MM_PER_NATIVE_PX for k in range(copies)]
    drawing = label(network(*(make(y) for y in heights)), frame, **{**seen, **params})
    cols, _ = obs.to_native(np.array(x_mm), 0.0, frame)
    first, last = int(np.ceil(cols.min())), int(np.floor(cols.max()))
    return float(drawing[:, first:last].sum() / ((last - first) * copies))


def test_strokes_have_the_width_of_the_law_and_twigs_keep_their_brush() -> None:
    knee, usual, finest = (obs.PARAMS[key] for key in ("d_true_px", "w_usual_px", "w_min_px"))
    middle = (-3.0, 3.0)

    def straight(caliber_px: float) -> Callable[[float], pd.DataFrame]:
        def at_height(y: float) -> pd.DataFrame:
            return vessel((-5.0, y), (4.9, y), caliber_px)

        return at_height

    assert stroke_width(straight(12.0), middle) == pytest.approx(12.0, abs=0.15)
    # the law draws a vessel of 5 px only 4.0 px wide: such a twig gets the usual thin brush
    assert 5.0**2 / knee < usual
    assert stroke_width(straight(5.0), middle) == pytest.approx(usual, abs=0.15)
    # thin throughout: the finest brush, or the law where that is wider
    assert finest < 4.5**2 / knee < usual
    assert stroke_width(straight(4.5), middle) == pytest.approx(4.5**2 / knee, abs=0.15)
    assert stroke_width(straight(3.5), middle) == pytest.approx(finest, abs=0.15)

    def fading(y: float) -> pd.DataFrame:
        """A vessel of 6.5 px that fades to 4.5 px over its last 0.3 mm."""
        return course(
            vessel((-5.0, y), (4.6, y), 6.5),
            vessel((4.6, y), (4.9, y), (6.5, 4.5), spacing_mm=0.02),
        )

    # the last 15 px before the tip: a twig keeps its brush to the end, although it is no
    # wider there than the vessel that is thin throughout
    tip = (4.9 - 15 * obs.MM_PER_NATIVE_PX, 4.9)
    assert stroke_width(fading, tip) == pytest.approx(usual, abs=0.15)
    assert stroke_width(straight(4.5), tip) == pytest.approx(4.5**2 / knee, abs=0.15)


# ----------------------------------------------------------------------------
# visibility
# ----------------------------------------------------------------------------
def test_nothing_is_drawn_far_below_the_threshold_and_everything_far_above() -> None:
    threshold = obs.frame_info(RIGHT_EYE_FRAME)["d50_px"]
    assert not label(comb(0.7 * threshold)).any()

    # strokes under WANDER_FROM_PX wide: they lie on their vessels
    clearly_visible = comb(1.3 * threshold)
    assert obs.drawn_width_px(1.3 * threshold) < obs.WANDER_FROM_PX
    drawn = label(clearly_visible, **NO_PLACES)
    assert np.array_equal(drawn, label(clearly_visible, d50_px=0.0))
    _, pieces = ndimage.label(drawn, structure=EIGHT_CONNECTED)
    assert pieces == 12  # every vessel in one piece
    # in the cup and before the rim a vessel that could be seen is not drawn
    as_the_frame_shows_it = label(clearly_visible)
    assert as_the_frame_shows_it.any() and not (as_the_frame_shows_it & ~drawn).any()
    assert 0.9 * drawn.sum() < as_the_frame_shows_it.sum() < drawn.sum()


def test_a_long_vessel_near_the_threshold_is_drawn_in_runs_not_dots() -> None:
    near_threshold = comb(1.1 * obs.frame_info(RIGHT_EYE_FRAME)["d50_px"])
    drawn = label(near_threshold, seed=0, **NO_PLACES)
    everything = label(near_threshold, seed=0, d50_px=0.0)
    share = drawn.sum() / everything.sum()
    assert 0.15 < share < 0.85

    pieces, n_pieces = ndimage.label(drawn, structure=EIGHT_CONNECTED)
    lengths = np.array(
        [piece[1].stop - piece[1].start for piece in ndimage.find_objects(pieces)]
    )
    assert n_pieces <= 3 * 12
    assert lengths.min() >= obs.PARAMS["min_dash_px"]
    assert np.median(lengths) > 2 * obs.PARAMS["vis_corr_px"]
    # the pieces lie on the vessels: nothing is drawn where there is no vessel
    assert not (drawn & ~everything).any()


def test_a_lost_vessel_is_picked_up_only_close_to_where_it_was_lost() -> None:
    threshold = obs.frame_info(RIGHT_EYE_FRAME)["d50_px"]
    faint, clear = 0.7 * threshold, 2.0 * threshold

    def with_gap(gap_mm: float) -> pd.DataFrame:
        """A clear vessel that turns faint for a stretch and is clear again after it."""
        before = vessel((-4.0, 0.0), (0.0, 0.0), clear)
        hidden = vessel((0.0, 0.0), (gap_mm, 0.0), faint)
        after = vessel((gap_mm, 0.0), (gap_mm + 2.0, 0.0), clear)
        table = network(before, hidden, after)
        table.loc[len(before), "parent"] = len(before) - 1
        table.loc[len(before) + len(hidden), "parent"] = len(before) + len(hidden) - 1
        return table

    def pieces(gap_mm: float) -> int:
        drawing = label(with_gap(gap_mm), **NO_PLACES)
        return ndimage.label(drawing, structure=EIGHT_CONNECTED)[1]

    short_gap = 0.5 * obs.PARAMS["gap_max_px"] * obs.MM_PER_NATIVE_PX
    long_gap = 2.0 * obs.PARAMS["gap_max_px"] * obs.MM_PER_NATIVE_PX
    assert pieces(short_gap) == 2  # picked up again after the gap
    assert pieces(long_gap) == 1  # lost for good: nothing downstream is drawn


def test_a_side_twig_is_a_piece_from_the_edge_of_its_parent_onwards() -> None:
    threshold = obs.frame_info(RIGHT_EYE_FRAME)["d50_px"]
    faint, clear = 0.7 * threshold, 2.0 * threshold
    shortest = obs.PARAMS["min_dash_px"]
    trunk_px = 16.0
    in_the_trunk = trunk_px / 2  # of the twig's length lies in the stroke of the trunk

    def beyond_the_trunk(clear_px: float, **params: float) -> int:
        """Pixels drawn above a wide trunk whose side twig is clear over its first
        ``clear_px``, counted from the centreline of the trunk, and faint from there on."""
        trunk = vessel((-2.0, 0.0), (2.0, 0.0), trunk_px)
        top = clear_px * obs.MM_PER_NATIVE_PX
        twig = course(
            vessel((0.0, 0.0), (0.0, top), clear, spacing_mm=0.02),
            vessel((0.0, top), (0.0, top + 1.0), faint),
        )
        drawing = label(tree(trunk, (len(trunk) // 2, twig)), **NO_PLACES, **params)
        _, row = obs.to_native(0.0, 0.0, RIGHT_EYE_FRAME)
        return int(drawing[: int(row - trunk_px)].sum())

    assert beyond_the_trunk(shortest + in_the_trunk + 6) > 0
    # shorter than the shortest piece once the part in the trunk is taken off: left away
    assert beyond_the_trunk(shortest + in_the_trunk - 4) == 0
    assert beyond_the_trunk(shortest + in_the_trunk - 4, dash_from_edge=False) > 0
    assert beyond_the_trunk(shortest - 4, dash_from_edge=False) == 0


# ----------------------------------------------------------------------------
# the hands of the labellers
# ----------------------------------------------------------------------------
def test_twigs_are_drawn_with_the_usual_brush_of_the_labeller_of_the_frame() -> None:
    usual, finest = obs.PARAMS["w_usual_px"], obs.PARAMS["w_min_px"]
    middle = (-3.0, 3.0)

    def straight(caliber_px: float) -> Callable[[float], pd.DataFrame]:
        def at_height(y: float) -> pd.DataFrame:
            return vessel((-5.0, y), (4.9, y), caliber_px)

        return at_height

    assert obs.frame_info(RIGHT_EYE_FRAME)["usual_px"] == usual
    assert obs.frame_info(RAGGED_FRAME)["usual_px"] > usual + 1.0
    # the law draws a vessel of 5 px 4.0 px wide: it gets the usual thin brush of the hand
    for frame in (RIGHT_EYE_FRAME, RAGGED_FRAME, "03_h"):
        drawn = stroke_width(straight(5.0), middle, frame=frame)
        assert drawn == pytest.approx(obs.frame_info(frame)["usual_px"], abs=0.15)
    # a brush that is given is the brush in every frame
    given = stroke_width(straight(5.0), middle, frame=RAGGED_FRAME, w_usual_px=4.6)
    assert given == pytest.approx(4.6, abs=0.15)
    in_um = stroke_width(straight(5.0), middle, frame=RAGGED_FRAME, w_usual_um=4.6 * 5.2)
    assert in_um == pytest.approx(given, abs=1e-9)
    # a twig that is thin throughout gets the finest brush of the hand
    thin = stroke_width(straight(3.5), middle, frame=RAGGED_FRAME)
    assert thin == pytest.approx(finest, abs=0.15)
    # which one labeller did not have: the finest strokes of that mask are 4 px wide
    only_brush = obs.frame_info(ONE_FINE_BRUSH_FRAME)["finest_px"]
    assert finest + 0.5 < only_brush < usual
    drawn = stroke_width(straight(3.5), middle, frame=ONE_FINE_BRUSH_FRAME)
    assert drawn == pytest.approx(only_brush, abs=0.15)
    given = stroke_width(straight(3.5), middle, frame=ONE_FINE_BRUSH_FRAME, w_min_px=finest)
    assert given == pytest.approx(finest, abs=0.15)


def test_every_frame_is_drawn_with_the_threshold_of_its_own_labeller() -> None:
    frames = (KEEN_FRAME, RIGHT_EYE_FRAME, RAGGED_FRAME, STRICT_FRAME)
    thresholds = [obs.frame_info(frame)["d50_px"] for frame in frames]
    assert thresholds == sorted(thresholds) and thresholds[0] + 1.0 < thresholds[-1]
    # vessels between the thresholds of two labellers are drawn by the one and not by
    # the other
    calibers = np.r_[thresholds[0] - 0.2, np.add(thresholds[:-1], thresholds[1:]) / 2, 5.5]
    for seen_by, caliber in enumerate(calibers):
        vessels = comb(caliber, n=3)
        for k, frame in enumerate(frames):
            assert label(vessels, frame, **STEADY).any() == (k < seen_by), (caliber, frame)
    # a threshold that is given is the threshold in every frame
    between = comb(calibers[1], n=3)
    assert label(between, STRICT_FRAME, d50_px=thresholds[0], **STEADY).any()
    assert not label(between, KEEN_FRAME, d50_px=thresholds[-1], **STEADY).any()
    in_px = label(between, STRICT_FRAME, d50_px=4.0, **STEADY)
    in_um = label(between, STRICT_FRAME, d50_um=4.0 * obs.UM_PER_NATIVE_PX, **STEADY)
    assert np.array_equal(in_px, in_um)
    # no threshold: every vessel is drawn, by every labeller
    assert label(comb(1.0, n=3), STRICT_FRAME, d50_px=0.0).any()


def test_the_caliber_that_gets_the_finest_brush_moves_with_the_threshold_of_the_labeller() -> (
    None
):
    knee, usual, finest = (obs.PARAMS[key] for key in ("d_true_px", "w_usual_px", "w_min_px"))
    middle = (-3.0, 3.0)
    # for the pooled labeller a twig is thin throughout under 4.7 px
    thin_below = float(np.sqrt(0.5 * (finest + usual) * knee))
    assert thin_below == pytest.approx(4.74, abs=0.01)

    def straight(caliber_px: float) -> Callable[[float], pd.DataFrame]:
        def at_height(y: float) -> pd.DataFrame:
            return vessel((-5.0, y), (4.9, y), caliber_px)

        return at_height

    def width(caliber_px: float, frame: str, **params: float) -> float:
        return stroke_width(straight(caliber_px), middle, frame=frame, seen=STEADY, **params)

    # the keenest labeller follows twigs to 3.74 px: a twig of 4.4 px is not a thin one
    # for that hand, and gets the usual brush
    keen = obs.frame_info(KEEN_FRAME)["d50_px"]
    assert keen < keen / obs.PARAMS["d50_px"] * thin_below < 4.4 < thin_below
    assert width(4.4, KEEN_FRAME) == pytest.approx(usual, abs=0.15)
    assert width(3.9, KEEN_FRAME) == pytest.approx(finest, abs=0.15)
    # with the same threshold given as a number, the hand is the pooled one
    pooled_hand = width(4.4, KEEN_FRAME, d50_px=keen)
    assert pooled_hand == pytest.approx(max(4.4**2 / knee, finest), abs=0.15)
    # the labeller who follows twigs least far draws a vessel of 5.4 px as a thin one
    strict = obs.frame_info(STRICT_FRAME)["d50_px"]
    brush = obs.frame_info(STRICT_FRAME)["usual_px"]
    assert strict < 5.4 < strict / obs.PARAMS["d50_px"] * thin_below
    assert width(5.4, STRICT_FRAME) == pytest.approx(5.4**2 / knee, abs=0.15)
    assert width(5.4, STRICT_FRAME, d50_px=strict) == pytest.approx(brush, abs=0.15)


def test_the_pooled_labeller_draws_the_frames_of_one_kind_of_mask_alike() -> None:
    switched_off = {
        "cup_depth": 0.0,
        "rim_stop_thin": 0.0,
        "rim_stop_wide": 0.0,
        "wander_px": 0.0,
        "cross_arm_thin": 0.0,
    }
    for frame in obs.frames():
        hand_painted = obs.frame_info(frame)["hand_painted"]
        pooled = obs.pooled_labeller_params(frame)
        gain = obs.HAND_PAINTED_D50_GAIN if hand_painted else 1.0
        assert pooled == {
            "d50_px": obs.PARAMS["d50_px"] * gain,
            "w_min_px": obs.PARAMS["w_min_px"],
            **switched_off,
        }
        assert obs.resolve_params(pooled)["d50_px"] == pooled["d50_px"]
    with pytest.raises(ValueError, match="Unknown frame"):
        obs.pooled_labeller_params("16_h")

    quiet = {"vis_sigma": 0.0, "edge_jitter_px": 0.0}
    # the threshold: what the keenest labeller draws and the pooled one does not
    keen, pooled_threshold = obs.frame_info(KEEN_FRAME)["d50_px"], obs.PARAMS["d50_px"]
    between = comb(0.5 * (keen + pooled_threshold), n=3)
    pooled = obs.pooled_labeller_params(KEEN_FRAME)
    assert label(between, KEEN_FRAME, **quiet).any()
    assert not label(between, KEEN_FRAME, **quiet, **pooled).any()
    # and the other way round where the labeller followed twigs less far
    strict = obs.frame_info(STRICT_FRAME)["d50_px"]
    between = comb(0.5 * (strict + pooled_threshold), n=3)
    pooled = obs.pooled_labeller_params(STRICT_FRAME)
    assert not label(between, STRICT_FRAME, **quiet).any()
    assert label(between, STRICT_FRAME, **quiet, **pooled).any()
    # blind to the nerve head and the rim, with every stroke on its vessel: what is
    # above the threshold is drawn where it lies, as with no threshold at all
    wide = eye(comb(10.0))
    for frame in (RIGHT_EYE_FRAME, ONE_FINE_BRUSH_FRAME, RAGGED_FRAME):
        drawn = label(wide, frame, **quiet, **obs.pooled_labeller_params(frame))
        assert np.array_equal(drawn, label(wide, frame, **NO_NOISE))
        in_the_cup = label(wide, frame, cup_lost=1.0, **quiet)
        assert (drawn & ~in_the_cup).any() and not (in_the_cup & ~drawn).any()
    # the finest brush is the one of the parameters in every frame
    frame, middle = ONE_FINE_BRUSH_FRAME, (-3.0, 3.0)

    def thin_twig(y: float) -> pd.DataFrame:
        return vessel((-5.0, y), (4.9, y), 4.5)

    seen = {**quiet, **obs.pooled_labeller_params(frame)}
    width = stroke_width(thin_twig, middle, frame=frame, seen=seen)
    assert width == pytest.approx(4.5**2 / obs.PARAMS["d_true_px"], abs=0.15)
    own_width = stroke_width(thin_twig, middle, frame=frame, seen=STEADY)
    assert own_width == pytest.approx(obs.frame_info(frame)["finest_px"], abs=0.15)


def test_hand_painted_edges_also_wobble_slowly() -> None:
    nodes = vessel((-4.0, 0.0), (4.0, 0.3), 10.0)
    columns = slice(1400, 2200)
    both = label(nodes, RAGGED_FRAME, d50_px=0.0)
    fast_only = label(nodes, RAGGED_FRAME, d50_px=0.0, edge_slow_px=0.0)
    widths, fast_widths = both[:, columns].sum(axis=0), fast_only[:, columns].sum(axis=0)
    assert np.std(widths) > 1.25 * np.std(fast_widths)
    # a jitter that is given comes without the slow wobble of the frame
    jitter = obs.edge_jitter_px(RAGGED_FRAME)
    given = label(nodes, RAGGED_FRAME, d50_px=0.0, edge_jitter_px=jitter)
    assert np.array_equal(given, fast_only)
    # smooth strokes have no slow wobble, however much their edges jitter
    smooth = "01_h"
    assert obs.edge_jitter_px(smooth) > 0.1 and not obs.frame_info(smooth)["hand_painted"]
    assert np.array_equal(
        label(nodes, smooth, d50_px=0.0), label(nodes, smooth, d50_px=0.0, edge_slow_px=0.0)
    )


def test_the_stroke_of_a_wide_vessel_wanders_about_the_vessel_in_smooth_frames() -> None:
    frame = RIGHT_EYE_FRAME
    seen = {"vis_sigma": 0.0, **NO_PLACES}  # the edges are left to the hand of the frame
    columns = slice(1150, 2500)
    rows = np.arange(obs.NATIVE_SHAPE[0])[:, None]

    def centre(drawing: np.ndarray) -> np.ndarray:
        """Row of the middle of a stroke that runs along the rows, column by column."""
        stroke = drawing[:, columns]
        return (stroke * rows).sum(axis=0) / stroke.sum(axis=0)

    def across(caliber_px: float) -> pd.DataFrame:
        """A vessel across the field, a little off the rows of the pixel grid."""
        return vessel((-4.0, 0.0), (4.0, 0.3), caliber_px)

    def wander(caliber_px: float, in_frame: str = frame, **params: float) -> np.ndarray:
        """Offset of the stroke of a vessel from where it lies unmoved."""
        moved = label(across(caliber_px), in_frame, **seen, **params)
        unmoved = label(across(caliber_px), in_frame, **{**seen, **params, "wander_px": 0.0})
        return centre(moved) - centre(unmoved)

    def correlation(offset: np.ndarray, lag: int) -> float:
        return float(np.corrcoef(offset[:-lag], offset[lag:])[0, 1])

    # a stroke of 14 px wanders by WANDER_PX, and slowly: over wander_corr_px
    offset = wander(14.0)
    assert obs.WANDER_PX == 0.8 and obs.PARAMS["wander_corr_px"] == 18.0
    assert 0.55 < offset.std() < 1.05
    assert np.abs(offset).max() < 4 * obs.WANDER_PX
    near, within_reach, far = (correlation(offset, lag) for lag in (2, 9, 90))
    assert near > 0.8 and 0.3 < within_reach < 0.75 and abs(far) < 0.25
    # the stroke moves as a whole and keeps its width
    moved = label(across(14.0), frame, **seen)
    unmoved = label(across(14.0), frame, wander_px=0.0, **seen)
    assert unmoved[:, columns].sum() == pytest.approx(14.0 * 1350, rel=0.01)
    assert moved[:, columns].sum() == pytest.approx(unmoved[:, columns].sum(), rel=0.015)
    # narrower strokes wander less, and none under WANDER_FROM_PX
    half_way = 0.5 * (obs.WANDER_FROM_PX + obs.WANDER_FULL_PX)
    assert 0.35 * offset.std() < wander(half_way).std() < 0.8 * offset.std()
    assert obs.drawn_width_px(5.5) < obs.WANDER_FROM_PX
    assert not wander(5.5).any()
    # a wander that is given is the wander
    assert 1.6 * offset.std() < wander(14.0, wander_px=1.6).std() < 2.1 * offset.std()
    # hand-painted strokes get none of their own, and take one that is given
    assert not obs.frame_info(frame)["hand_painted"]
    assert not wander(14.0, RAGGED_FRAME).any()
    assert wander(14.0, RAGGED_FRAME, wander_px=0.8).std() > 0.5
    # nor does a drawing whose edges are given, or one in which every vessel is drawn:
    # the tracing of a real label carries the wander of its own strokes
    assert not wander(14.0, edge_jitter_px=0.0).any()
    assert not wander(14.0, d50_px=0.0).any()


# ----------------------------------------------------------------------------
# the nerve head and the rim of the field
# ----------------------------------------------------------------------------
STAR_HEADINGS = np.arange(24) * 15.0 + 7.0
STAR_CALIBER_PX = 10.0
# From this distance (px) on the stroke of a trunk of the star is clear of its neighbours'
STAR_APART_PX = 26.0
ROUND_END_PX = STAR_CALIBER_PX / 2  # what a stroke paints before its first stamp


def star(length_mm: float = 2.5) -> pd.DataFrame:
    """An eye of 24 trunks that leave the centre of the optic disc, each by itself."""
    trunks = (
        vessel(DISC_MM, polar(DISC_MM, heading, length_mm), STAR_CALIBER_PX)
        for heading in STAR_HEADINGS
    )
    return eye(network(*trunks))


def drawn_at(
    drawing: np.ndarray, points_mm: Sequence[Sequence[float]], frame: str
) -> np.ndarray:
    """Whether a native drawing is label at points of the eye."""
    points = np.asarray(points_mm, dtype=float).reshape(-1, 2)
    cols, rows = obs.to_native(points[:, 0], points[:, 1], frame)
    return drawing[np.rint(rows).astype(int), np.rint(cols).astype(int)]


def drawn_from_px(drawing: np.ndarray, frame: str, length_mm: float) -> np.ndarray:
    """Distance (px) from the disc centre at which every trunk of the star begins to be
    drawn: ``STAR_APART_PX`` for a trunk that is drawn from its root on."""
    sampled_px = np.arange(STAR_APART_PX, length_mm / obs.MM_PER_NATIVE_PX - 5.0)
    starts = []
    for heading in STAR_HEADINGS:
        points = [polar(DISC_MM, heading, d * obs.MM_PER_NATIVE_PX) for d in sampled_px]
        on = drawn_at(drawing, points, frame)
        assert on.any(), "a trunk of the star is not drawn at all"
        starts.append(sampled_px[np.argmax(on)])
    return np.array(starts)


def test_a_vessel_that_is_lost_in_the_cup_is_not_drawn_near_the_root_of_its_tree() -> None:
    frame = RIGHT_EYE_FRAME
    length_mm = 3.5
    nodes = star(length_mm)
    cup_mm, depth = 1.0, obs.PARAMS["cup_depth"]
    one_cup = {**STEADY, "cup_depth": depth, "cup_radius_mm": cup_mm}

    def drawn_from(seed: int = 0, **params: float | None) -> np.ndarray:
        drawing = label(nodes, frame, seed, **{**one_cup, **params})
        return drawn_from_px(drawing, frame, length_mm)

    # no vessel is lost: every trunk is drawn from the root on
    assert np.all(drawn_from(cup_lost=0.0) == STAR_APART_PX)
    assert np.all(drawn_from(cup_lost=1.0, cup_depth=0.0) == STAR_APART_PX)
    # every vessel is lost, at one depth: nothing is drawn within cup_depth cup radii
    reach_px = depth * cup_mm / obs.MM_PER_NATIVE_PX
    assert reach_px > 3 * STAR_APART_PX
    alike = drawn_from(cup_lost=1.0, cup_sigma=0.0)
    assert np.ptp(alike) <= 3.0
    assert np.median(alike) == pytest.approx(reach_px - ROUND_END_PX, abs=3.0)
    # every vessel at a depth of its own: the logarithms of 24 draws have a standard
    # deviation of cup_sigma, 0.55
    own = drawn_from(cup_lost=1.0) + ROUND_END_PX
    assert 0.6 * reach_px < np.median(own) < 1.6 * reach_px
    assert 0.3 < np.std(np.log(own)) < 0.8
    assert not np.array_equal(own, drawn_from(seed=1, cup_lost=1.0) + ROUND_END_PX)
    # a share of the vessels is lost, the others are drawn from the root on
    half = drawn_from(cup_lost=0.5) > STAR_APART_PX
    assert 6 <= half.sum() <= 18
    # the share is the eye's: real eyes differ in it, from none to most of the trunks
    shares = np.array([(drawn_from(seed) > STAR_APART_PX).mean() for seed in range(12)])
    assert shares.min() < 0.2 and shares.max() > 0.6
    assert 0.2 < shares.mean() < 0.6  # 0.40 in the mean of many eyes
    # the label follows the drawing: what is not drawn has no colour, and beyond it the
    # trunk is unassigned as far as it is on the disc
    assert handover_mm(frame) > 1.2 * reach_px * obs.MM_PER_NATIVE_PX
    native = painted(nodes, frame, cup_lost=1.0, cup_sigma=0.0, handover_sigma=0.0, **one_cup)
    on_a_trunk = [
        polar(DISC_MM, STAR_HEADINGS[0], share * reach_px * obs.MM_PER_NATIVE_PX)
        for share in (0.5, 1.15, 2.0)
    ]
    assert colours(native, on_a_trunk, frame) == "-gr"


def test_the_cup_is_as_large_as_the_network_or_the_caller_says() -> None:
    frame = RIGHT_EYE_FRAME
    all_lost = {**STEADY, "cup_depth": 0.5, "cup_lost": 1.0, "cup_sigma": 0.0}

    def cup_radius_mm(nodes: pd.DataFrame, seed: int = 0, **params: float) -> float:
        """The radius of the cup, read off where the trunks of a star begin."""
        drawing = label(nodes, frame, seed, **all_lost, **params)
        reach_px = np.median(drawn_from_px(drawing, frame, 2.5)) + ROUND_END_PX
        return float(reach_px * obs.MM_PER_NATIVE_PX / all_lost["cup_depth"])

    tolerance = 3.0 * obs.MM_PER_NATIVE_PX / all_lost["cup_depth"]
    # a network that does not say how large its cup is has one of 0.55 disc radii, give
    # or take 0.055 from eye to eye
    silent = star()
    assert "cup_radius" not in silent.attrs["anat"]
    radii = np.array([cup_radius_mm(silent, seed) for seed in range(8)])
    shares = radii / DISC_RADIUS_MM
    mean, deviation = obs.CUP_RADIUS_DISC_RADII
    assert (mean, deviation) == (0.55, 0.055)
    assert np.all(np.abs(shares - mean) < 2.5 * deviation + tolerance / DISC_RADIUS_MM)
    assert shares.mean() == pytest.approx(mean, abs=deviation)
    assert 0.3 * deviation < shares.std(ddof=1) < 2.0 * deviation
    # of the disc that the caller gives, when the caller gives one
    larger = np.array([cup_radius_mm(silent, seed, disc_radius_mm=1.8) for seed in range(8)])
    np.testing.assert_allclose(larger, 2 * radii, atol=3 * tolerance)
    # what the network says counts for more, and what the caller says for more than both
    told = star()
    told.attrs["anat"]["cup_radius"] = 0.7
    assert cup_radius_mm(told) == pytest.approx(0.7, abs=tolerance)
    assert cup_radius_mm(told, seed=3) == pytest.approx(0.7, abs=tolerance)
    assert cup_radius_mm(told, cup_radius_mm=0.4) == pytest.approx(0.4, abs=tolerance)
    # a network without a disc of its own gets the cup of the mean real disc
    bare = star()
    bare.attrs = {}
    mean_disc_mm = obs.DISC_RADIUS_PX * obs.MM_PER_NATIVE_PX
    expected = radii * mean_disc_mm / DISC_RADIUS_MM
    measured = [cup_radius_mm(bare, seed) for seed in range(8)]
    np.testing.assert_allclose(measured, expected, atol=2 * tolerance)


def test_the_cup_is_at_the_roots_of_the_trees_wherever_a_vessel_comes_from() -> None:
    frame = RIGHT_EYE_FRAME
    x, y = DISC_MM
    # a vein that leaves the disc centre upwards, and an artery whose root lies 1 mm
    # nasal of it and which runs across the root of the vein towards the fovea
    vein = vessel(DISC_MM, (x, y + 2.0), 12.0, VEIN)
    artery = vessel((x + 1.0, y), (x - 2.0, y), 12.0, ARTERY, spacing_mm=0.05)
    nodes = eye(network(vein, artery))
    reach_mm = 0.3
    all_lost = {**STEADY, "cup_radius_mm": 1.0, "cup_depth": reach_mm, "cup_sigma": 0.0}
    drawing = label(nodes, frame, cup_lost=1.0, **all_lost)
    # the points looked at are clear of the round ends of the strokes, 6 px long
    round_end_mm = 6.0 * obs.MM_PER_NATIVE_PX
    assert 0.15 + round_end_mm < reach_mm < 0.5 - round_end_mm
    # the artery: lost at its own root, drawn between the roots, lost at the root of the
    # vein and drawn beyond it
    along_the_artery = [(x + dx, y) for dx in (0.9, 0.5, 0.15, -0.15, -0.5)]
    seen = drawn_at(drawing, along_the_artery, frame)
    assert seen.tolist() == [False, True, False, False, True]
    along_the_vein = [(x, y + 0.15), (x, y + 0.5)]
    assert drawn_at(drawing, along_the_vein, frame).tolist() == [False, True]
    kept = label(nodes, frame, cup_lost=0.0, **all_lost)
    assert drawn_at(kept, along_the_artery + along_the_vein, frame).all()


def test_a_table_of_many_detached_vessels_has_a_cup_at_every_root(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    frame = RIGHT_EYE_FRAME
    rng = np.random.default_rng(0)
    starts = rng.uniform(-5.0, 5.0, size=(60, 2))
    headings = rng.uniform(0.0, 360.0, size=len(starts))
    pieces = network(
        *(
            vessel(start, polar(start, heading, 1.0), 8.0, ARTERY + k % 2)
            for k, (start, heading) in enumerate(zip(starts, headings))
        )
    )
    all_lost = {**STEADY, "cup_radius_mm": 0.4, "cup_depth": 0.5, "cup_lost": 1.0}
    drawn = label(pieces, frame, **all_lost)
    everything = label(pieces, frame, **STEADY)
    # every piece has lost its first stretch (0.2 mm of its 1 mm, give or take), and
    # nothing but that
    assert drawn_at(everything, starts, frame).all()
    assert not drawn_at(drawn, starts, frame).any()
    assert not (drawn & ~everything).any()
    lost = (everything & ~drawn).sum() / everything.sum()
    assert 0.15 < lost < 0.5
    # so many roots are looked up in a tree: the drawing is the one that going through
    # them one by one gives
    assert len(starts) > obs._MANY_PLACES
    monkeypatch.setattr(obs, "_MANY_PLACES", len(starts))
    assert np.array_equal(label(pieces, frame, **all_lost), drawn)


def spokes(
    frame: str, headings_deg: Sequence[float], caliber_px: float, beyond_px: float = 60.0
) -> pd.DataFrame:
    """Vessels from the centre of the field of a frame outwards to beyond its rim."""
    col, row, radius = obs.field_circle(frame, "analytic")
    x, y = obs.from_native(col, row, frame)
    centre = (float(x), float(y))
    length = (radius + beyond_px) * obs.MM_PER_NATIVE_PX
    return network(
        *(
            vessel(centre, polar(centre, heading, length), caliber_px, spacing_mm=0.5)
            for heading in headings_deg
        )
    )


def test_vessels_are_let_go_before_the_round_rim_of_the_field() -> None:
    frame = RIGHT_EYE_FRAME
    assert obs.frame_info(frame)["disc_on_right"]  # the eye's x runs along the columns
    col, row, radius = obs.field_circle(frame, "analytic")
    # towards the round rim on both sides, clear of the cuts and of the orientation tab
    headings = np.r_[np.arange(-34.0, 20.0), np.arange(146.0, 215.0)]
    sampled_px = np.arange(radius - 600.0, radius + 4.0)
    seen = {"vis_sigma": 0.0, "edge_jitter_px": 0.0, "cup_depth": 0.0}
    thin_px, wide_px = 5.0, 10.0
    assert obs.frame_info(frame)["d50_px"] < thin_px < obs.PARAMS["rim_wide_px"] < wide_px

    def margins(caliber_px: float, **params: float) -> np.ndarray:
        """Distance (px) before the rim at which every spoke stops being drawn."""
        drawing = label(spokes(frame, headings, caliber_px), frame, **seen, **params)
        angles = np.radians(headings)[:, None]
        cols = np.rint(col + sampled_px * np.cos(angles)).astype(int)
        rows = np.rint(row - sampled_px * np.sin(angles)).astype(int)
        on = drawing[rows, cols]
        assert on[:, 0].all()
        last = on.shape[1] - 1 - np.argmax(on[:, ::-1], axis=1)
        return radius - sampled_px[last]

    # without the rule a vessel is drawn up to the rim, where the field of view cuts it
    for caliber_px in (thin_px, wide_px):
        to_the_rim = margins(caliber_px, rim_stop_thin=0.0, rim_stop_wide=0.0)
        assert np.abs(to_the_rim).max() <= 3.0
    # thin vessels: three in four are let go, 55 px before the rim in the mean
    stop, mean_px = obs.PARAMS["rim_stop_thin"], obs.PARAMS["rim_margin_thin_px"]
    assert (stop, mean_px) == (0.75, 55.0)
    thin = margins(thin_px)
    let_go = thin > 3.0
    assert let_go.mean() == pytest.approx(stop, abs=0.12)
    assert thin[let_go].mean() == pytest.approx(mean_px, rel=0.3)
    assert np.median(thin[let_go]) == pytest.approx(mean_px * np.log(2.0), rel=0.4)
    assert thin[let_go].max() > 2.5 * mean_px
    # wide vessels are followed closer to the rim
    stop, mean_px = obs.PARAMS["rim_stop_wide"], obs.PARAMS["rim_margin_wide_px"]
    assert (stop, mean_px) == (0.70, 18.0)
    wide = margins(wide_px)
    assert (wide > 3.0).mean() == pytest.approx(stop * np.exp(-8.0 / mean_px), abs=0.15)
    assert wide.mean() < 0.4 * thin.mean()
    # the rule can be given: every vessel is let go, 100 px before the rim in the mean,
    # 0.52 mm; a vessel is wide from the caliber that is given
    given = margins(thin_px, rim_stop_thin=1.0, rim_margin_thin_px=100.0)
    assert (given > 3.0).mean() > 0.85 and given.mean() == pytest.approx(100.0, rel=0.25)
    in_mm = {"rim_stop_thin": 1.0, "rim_margin_thin_mm": 100.0 * obs.MM_PER_NATIVE_PX}
    np.testing.assert_array_equal(margins(thin_px, **in_mm), given)
    as_wide = margins(thin_px, rim_wide_px=thin_px - 0.5)
    assert as_wide.mean() < 0.4 * thin.mean()
    # another seed lets other vessels go
    assert not np.array_equal(margins(thin_px, seed=1) > 3.0, let_go)


def test_a_vessel_that_is_not_let_go_is_drawn_into_the_orientation_tab() -> None:
    """At its upper right the field of view reaches beyond the round stop: the camera
    has an orientation tab there, and 7 of the 15 expert masks hold vessels in it. A
    vessel that is let go ends before the stop; the others are drawn as far as the
    field reaches."""
    frame = RIGHT_EYE_FRAME
    col, row, radius = obs.field_circle(frame, "analytic")
    rows, cols = np.indices(obs.NATIVE_SHAPE)
    from_the_stop = np.hypot(cols - col, rows - row) - radius
    beyond_the_stop = from_the_stop > 2.0
    tab = obs.native_fov(frame, "analytic") & beyond_the_stop
    assert tab.sum() > 5000 and rows[tab].max() < row and cols[tab].min() > col
    headings = obs.FIELD_TAB_ANGLE_DEG + np.linspace(-2.0, 2.0, 41)
    seen = {"vis_sigma": 0.0, "edge_jitter_px": 0.0, "cup_depth": 0.0}
    for caliber_px in (5.0, 10.0):
        nodes = spokes(frame, headings, caliber_px, beyond_px=140.0)
        # a quarter of the thin and three in ten of the wide vessels are not let go
        usual = label(nodes, frame, **seen)
        assert (usual & tab).sum() > 200, caliber_px
        # and nothing is drawn outside the field of view
        assert not (usual & beyond_the_stop & ~tab).any()
        # a vessel that is let go ends before the stop, but for half the width of its stroke
        every_vessel_let_go = label(
            nodes, frame, **seen, rim_stop_thin=1.0, rim_stop_wide=1.0
        )
        assert not (every_vessel_let_go & (from_the_stop > caliber_px / 2.0 + 1.0)).any()
        none_let_go = label(nodes, frame, **seen, rim_stop_thin=0.0, rim_stop_wide=0.0)
        assert (none_let_go & tab).sum() > (usual & tab).sum()


def test_vessels_are_drawn_up_to_the_straight_cuts_of_the_field() -> None:
    frame = RIGHT_EYE_FRAME
    col, row, radius = obs.field_circle(frame, "analytic")
    # towards the top and the bottom of the frame, which cut the field well inside its rim
    headings = np.r_[np.arange(75.0, 106.0, 3.0), np.arange(255.0, 286.0, 3.0)]
    assert obs.NATIVE_SHAPE[0] - row < 0.75 * radius and row < 0.75 * radius
    seen = {"vis_sigma": 0.0, "edge_jitter_px": 0.0, "cup_depth": 0.0}
    every_vessel_let_go = {"rim_stop_thin": 1.0, "rim_stop_wide": 1.0}
    for caliber_px in (5.0, 10.0):
        nodes = spokes(frame, headings, caliber_px)
        drawing = label(nodes, frame, **seen, **every_vessel_let_go)
        for edge_row in (0, obs.NATIVE_SHAPE[0] - 1):
            _, reached = ndimage.label(drawing[edge_row])
            assert reached == len(headings) // 2, (caliber_px, edge_row)


# ----------------------------------------------------------------------------
# determinism, laterality, layers
# ----------------------------------------------------------------------------
def test_same_seed_and_frame_give_the_same_picture_and_another_seed_a_different_one() -> None:
    # near the threshold of both labellers: all noise matters
    nodes = comb(1.1 * obs.frame_info(RAGGED_FRAME)["d50_px"])
    first = obs.render(nodes, RAGGED_FRAME, seed=5, field="analytic")
    again = obs.render(nodes, RAGGED_FRAME, seed=5, field="analytic")
    other_seed = obs.render(nodes, RAGGED_FRAME, seed=6, field="analytic")
    other_frame = obs.render(nodes, RIGHT_EYE_FRAME, seed=5, field="analytic")

    assert set(first) == {"all", "artery", "vein", "fov"} | {
        "label_artery",
        "label_vein",
        "unassigned",
    }
    for key in first:
        assert first[key].shape == obs.WORKING_SHAPE and first[key].dtype == bool
        assert np.array_equal(first[key], again[key])
    assert first["all"].any()
    assert not np.array_equal(first["all"], other_seed["all"])
    assert not np.array_equal(first["all"], other_frame["all"])
    # each tree is inside the picture of both, and all of it inside the field of view
    assert not (first["artery"] & ~first["all"]).any()
    assert not (first["vein"] & ~first["all"]).any()
    assert not (first["all"] & ~first["fov"]).any()
    assert first["artery"].any() and first["vein"].any()


def test_edges_are_ragged_in_the_frames_of_hand_painted_labels_only() -> None:
    assert obs.edge_jitter_px(RIGHT_EYE_FRAME) == 0.0
    assert 0.5 < obs.edge_jitter_px(RAGGED_FRAME) < 0.8
    assert all(obs.edge_jitter_px(f"{number:02d}_h") < 0.2 for number in range(1, 11))
    assert all(obs.edge_jitter_px(f"{number:02d}_h") >= 0.5 for number in range(11, 16))

    nodes = vessel((-4.0, 0.0), (4.0, 0.3), 10.0)
    even = label(nodes, RAGGED_FRAME, d50_px=0.0, edge_jitter_px=0.0)
    ragged = label(nodes, RAGGED_FRAME, d50_px=0.0)
    columns = slice(1400, 2200)
    assert np.ptp(even[:, columns].sum(axis=0)) <= 1  # the pixel grid alone
    assert np.std(ragged[:, columns].sum(axis=0)) > 2 * np.std(even[:, columns].sum(axis=0))
    assert np.std(ragged[:, columns].sum(axis=0)) > 0.5
    # the wobble moves the edges in and out: the stroke keeps its width
    assert ragged[:, columns].sum() == pytest.approx(even[:, columns].sum(), rel=0.03)


def test_left_eye_frames_mirror_the_network(monkeypatch: pytest.MonkeyPatch) -> None:
    # nasal of the fovea (towards the disc), running up and away from it
    nasal = vessel((1.0, 0.0), (4.5, 1.5), 10.0)
    for frame, disc_on_right in ((RIGHT_EYE_FRAME, True), (LEFT_EYE_FRAME, False)):
        info = obs.frame_info(frame)
        assert info["disc_on_right"] == disc_on_right
        rows, cols = np.nonzero(label(nasal, frame, **NO_NOISE))
        assert np.all((cols > info["fovea_x"]) == disc_on_right)
        assert np.all(rows < info["fovea_y"] + 6)  # superior stays up on both sides

    # the same frame taken as an eye of the other side: the mirror image about its fovea
    as_left = label(nasal, LEFT_EYE_FRAME, **NO_NOISE)
    monkeypatch.setitem(obs._frame_table()[LEFT_EYE_FRAME], "disc_on_right", True)
    as_right = label(nasal, LEFT_EYE_FRAME, **NO_NOISE)
    fovea_col = int(obs.frame_info(LEFT_EYE_FRAME)["fovea_x"])
    reach = min(fovea_col, obs.NATIVE_SHAPE[1] - 1 - fovea_col)
    left_half = as_left[:, fovea_col - reach : fovea_col + 1]
    right_half = as_right[:, fovea_col : fovea_col + reach + 1]
    assert left_half.any()
    assert np.array_equal(left_half[:, ::-1], right_half)


def test_only_the_superficial_layer_is_drawn_and_an_empty_network_gives_an_empty_picture() -> (
    None
):
    superficial = vessel((-4.0, 1.0), (4.0, 1.0), 10.0)
    deep = vessel((-4.0, -1.0), (4.0, -1.0), 10.0, VEIN)
    deep["layer"] = 1
    both = obs.render(
        network(superficial, deep), RIGHT_EYE_FRAME, params=NO_NOISE, field="analytic"
    )
    alone = obs.render(superficial, RIGHT_EYE_FRAME, params=NO_NOISE, field="analytic")
    assert not both["vein"].any()
    for key in alone:  # the label included: the deep layer is not there for the labeller
        assert np.array_equal(both[key], alone[key]), key

    # a table without the optional columns is all superficial
    plain = superficial.drop(columns=["layer", "link", "z"])
    assert np.array_equal(
        obs.render(plain, RIGHT_EYE_FRAME, params=NO_NOISE, field="analytic")["all"],
        alone["all"],
    )

    empty = obs.render(
        superficial.iloc[:0], RIGHT_EYE_FRAME, field="analytic", return_native=True
    )
    assert not empty["all"].any() and empty["fov"].any()
    assert empty["native_artery"].shape == obs.NATIVE_SHAPE
    assert not empty["unassigned"].any()
    assert all(not empty[f"native_{key}"].any() for key in obs.LABEL_KEYS)


def test_an_anastomosis_is_drawn_as_a_vessel_between_the_two_trees() -> None:
    artery = vessel((-3.0, 1.0), (3.0, 1.0), 10.0, ARTERY)
    vein = vessel((-3.0, -1.0), (3.0, -1.0), 10.0, VEIN)
    apart = network(artery, vein)
    joined = apart.copy()
    joined.loc[len(artery) // 2, "link"] = len(artery) + len(vein) // 2
    drawn_apart = label(apart, **NO_NOISE)
    drawn_joined = label(joined, **NO_NOISE)
    assert ndimage.label(drawn_apart, structure=EIGHT_CONNECTED)[1] == 2
    assert ndimage.label(drawn_joined, structure=EIGHT_CONNECTED)[1] == 1


# ----------------------------------------------------------------------------
# the artery/vein labeller
# ----------------------------------------------------------------------------
CROSSING_MM = (1.0, DISC_MM[1])  # where the artery of the crossing eye crosses a vein
CROSSING_WIDTHS_PX = (16.0, 12.0)  # of the artery and of the vein there


def crossing_eye() -> pd.DataFrame:
    """An artery and a vein that leave the optic disc as trunks, the artery towards the
    fovea and the vein upwards, and a second vein that crosses the artery at a right
    angle, four disc radii from the disc."""
    artery_px, vein_px = CROSSING_WIDTHS_PX
    artery = vessel(DISC_MM, (-2.0, DISC_MM[1]), artery_px, ARTERY)
    vein = vessel(DISC_MM, (DISC_MM[0], 4.0), 16.0, VEIN)
    crossing_vein = vessel((CROSSING_MM[0], -1.5), (CROSSING_MM[0], 2.5), vein_px, VEIN)
    return eye(network(artery, vein, crossing_vein))


def around_the_crossing(native: Dict[str, np.ndarray], frame: str) -> Dict[str, np.ndarray]:
    """A native drawing of the crossing eye within 60 px of its crossing."""
    col, row = obs.to_native(*CROSSING_MM, frame)
    rows = slice(int(row) - 60, int(row) + 60)
    cols = slice(int(col) - 60, int(col) + 60)
    return {key: image[rows, cols] for key, image in native.items()}


def test_a_trunk_is_unassigned_on_the_disc_and_a_crossing_where_the_label_uses_green() -> (
    None
):
    frame = GREEN_CROSSINGS_FRAME
    assert obs.frame_info(frame)["crossings_green"]
    native = painted(crossing_eye(), frame, **ONE_HANDOVER)
    reach = handover_mm(frame)
    assert 0.5 * DISC_RADIUS_MM < reach < DISC_RADIUS_MM
    along = np.array([0.3, 0.9, 1.3, 2.0]) * reach
    assert colours(native, [(DISC_MM[0] - d, DISC_MM[1]) for d in along], frame) == "ggrr"
    assert colours(native, [(DISC_MM[0], DISC_MM[1] + d) for d in along], frame) == "ggbb"

    # the crossing: unassigned on both vessels, their own colours on either side of it
    x, y = CROSSING_MM
    assert colours(native, [(x + 0.3, y), (x, y), (x - 0.3, y)], frame) == "rgr"
    assert colours(native, [(x, y + 0.3), (x, y), (x, y - 0.3)], frame) == "bgb"
    # the patch is painted generously: it holds the overlap and reaches beyond it. The
    # patches of real labels are 2.8 times the product of the two widths (quartiles 2.3, 3.5)
    drawn = around_the_crossing(native, frame)
    widths = CROSSING_WIDTHS_PX[0] * CROSSING_WIDTHS_PX[1]
    overlap = drawn["artery"] & drawn["vein"]
    assert overlap.sum() == pytest.approx(widths, rel=0.1)
    assert not (overlap & ~drawn["label_unassigned"]).any()
    assert 2.3 < drawn["label_unassigned"].sum() / widths < 3.5


def test_a_crossing_patch_has_the_shape_of_the_overlap_and_is_longer_along_the_thinner_vessel() -> (
    None
):
    frame = GREEN_CROSSINGS_FRAME
    artery_px, vein_px = CROSSING_WIDTHS_PX  # the artery runs along the rows, the vein across
    assert vein_px < artery_px
    long_arm, short_arm = obs.PARAMS["cross_arm_thin"], obs.PARAMS["cross_arm_wide"]
    assert (long_arm, short_arm) == (0.56, 0.26)

    def patch(**params: float) -> Tuple[np.ndarray, np.ndarray, int]:
        """The patch at the crossing: how long it is in every column of the vein and in
        every row of the artery, and how many pixels it holds."""
        native = painted(crossing_eye(), frame, **ONE_HANDOVER, **params)
        drawn = around_the_crossing(native, frame)
        vein_columns = np.flatnonzero(drawn["vein"][0])
        artery_rows = np.flatnonzero(drawn["artery"][:, 0])
        assert (len(vein_columns), len(artery_rows)) == (vein_px, artery_px)
        green = drawn["label_unassigned"]
        along_vein = green[:, vein_columns].sum(axis=0)
        return along_vein, green[artery_rows].sum(axis=1), int(green.sum())

    # the overlap and an arm beyond it on both sides: 0.56 of its own width along the
    # thinner vessel, 0.26 of its own width along the wider one
    along_vein, along_artery, area = patch()
    assert along_vein.max() == pytest.approx(artery_px + 2 * long_arm * vein_px, abs=2.0)
    assert along_artery.max() == pytest.approx(vein_px + 2 * short_arm * artery_px, abs=2.0)
    assert along_vein.max() > along_artery.max() + 6
    # cut straight across each vessel: as long at its edges as on its axis
    assert np.ptp(along_vein) <= 1 and np.ptp(along_artery) <= 1
    # in a share of the patches it is the wider vessel that carries the long arm
    assert obs.PARAMS["cross_swap"] == 0.08
    along_vein, along_artery, _ = patch(cross_swap=1.0)
    assert along_vein.max() == pytest.approx(artery_px + 2 * short_arm * vein_px, abs=2.0)
    assert along_artery.max() == pytest.approx(vein_px + 2 * long_arm * artery_px, abs=2.0)
    assert patch(cross_swap=0.0)[2] == area
    # arms that are given
    along_vein, along_artery, _ = patch(cross_arm_thin=1.0, cross_arm_wide=0.5)
    assert along_vein.max() == pytest.approx(artery_px + 2 * vein_px, abs=2.0)
    assert along_artery.max() == pytest.approx(vein_px + artery_px, abs=2.0)
    # without an arm the patch is painted with the brush: round, shorter at the edges of
    # a vessel than on its axis, and as generous as cross_arm makes it
    along_vein, _, with_the_brush = patch(cross_arm_thin=0.0)
    assert np.ptp(along_vein) >= 4
    assert 2.3 < with_the_brush / (artery_px * vein_px) < 3.5
    assert patch(cross_arm_thin=0.0, cross_arm=0.0)[2] < 0.7 * with_the_brush


def test_a_crossing_is_painted_in_one_colour_where_the_label_uses_no_green() -> None:
    frame = PAINTED_OVER_FRAME
    assert not obs.frame_info(frame)["crossings_green"]
    nodes = crossing_eye()
    native = painted(nodes, frame, **ONE_HANDOVER)
    # the trunks on the disc are unassigned here too, out to the distance of this label
    reach = handover_mm(frame)
    assert reach < handover_mm(GREEN_CROSSINGS_FRAME)
    along = np.array([0.3, 0.9, 1.3, 2.0]) * reach
    assert colours(native, [(DISC_MM[0] - d, DISC_MM[1]) for d in along], frame) == "ggrr"
    assert colours(native, [(DISC_MM[0], DISC_MM[1] + d) for d in along], frame) == "ggbb"

    drawn = around_the_crossing(native, frame)
    overlap = drawn["artery"] & drawn["vein"]
    assert overlap.sum() == pytest.approx(np.prod(CROSSING_WIDTHS_PX), rel=0.1)
    assert not drawn["label_unassigned"].any()
    # one vessel is painted over the other: the overlap is all red or all blue
    red, blue = drawn["label_artery"][overlap], drawn["label_vein"][overlap]
    assert red.all() != blue.all() and not (red & blue).any()
    for share, on_top in ((1.0, "label_artery"), (0.0, "label_vein")):
        chosen = painted(nodes, frame, artery_on_top=share, **ONE_HANDOVER)
        assert around_the_crossing(chosen, frame)[on_top][overlap].all()
    # the label of the frame decides, unless the caller does
    asked = painted(nodes, frame, crossings_green=True, **ONE_HANDOVER)
    assert around_the_crossing(asked, frame)["label_unassigned"][overlap].all()
    refused = painted(nodes, GREEN_CROSSINGS_FRAME, crossings_green=False, **ONE_HANDOVER)
    assert not around_the_crossing(refused, GREEN_CROSSINGS_FRAME)["label_unassigned"].any()


def test_trunks_get_their_colour_at_distances_that_differ_between_vessels_and_labellers() -> (
    None
):
    nodes = star()
    sampled_px = np.arange(20.0, 460.0, 2.0)

    def handovers(frame: str, seed: int = 0, **params: float) -> np.ndarray:
        """Distance (px) from the disc centre at which every trunk of the star turns
        from unassigned to artery."""
        native = painted(nodes, frame, seed, **{**NO_NOISE, **params})
        distances = []
        for heading in STAR_HEADINGS:
            points = [polar(DISC_MM, heading, d * obs.MM_PER_NATIVE_PX) for d in sampled_px]
            letters = colours(native, points, frame)
            green = letters.count("g")
            assert letters == "g" * green + "r" * (len(letters) - green) and 0 < green
            distances.append(sampled_px[green])
        return np.array(distances)

    frame = GREEN_CROSSINGS_FRAME
    expected = handover_mm(frame) / obs.MM_PER_NATIVE_PX
    alike = handovers(frame, handover_sigma=0.0)
    assert np.ptp(alike) <= 4.0
    # the round end of an unassigned stroke reaches half its width beyond its last stamp
    assert np.median(alike) == pytest.approx(expected + 5.0, abs=4.0)

    drawn = handovers(frame)
    assert np.median(drawn) == pytest.approx(expected, rel=0.25)
    # 24 draws whose logarithm has a standard deviation of 0.30
    assert 0.15 < np.std(np.log(drawn)) < 0.45
    assert not np.array_equal(drawn, handovers(frame, seed=1))
    # of the 15 labels, that of 10_h hands over furthest from the disc centre and 04_h nearest
    furthest = np.median(handovers("10_h", handover_sigma=0.0))
    nearest = np.median(handovers("04_h", handover_sigma=0.0))
    assert furthest / nearest == pytest.approx(1.14 / 0.46, rel=0.15)
    asked = handovers("04_h", handover_sigma=0.0, handover=1.14)
    assert np.median(asked) == pytest.approx(furthest, abs=4.0)


def test_a_thin_twig_takes_the_label_of_the_place_where_it_leaves_its_parent() -> None:
    frame = GREEN_CROSSINGS_FRAME
    thin_px, wide_px = 5.0, 8.0
    assert obs.frame_info(frame)["d50_px"] < thin_px < obs.PARAMS["d_typed_px"] < wide_px
    x, y = DISC_MM
    trunk = vessel(DISC_MM, (-2.0, y), 16.0)  # a node every 0.1 mm, towards the fovea
    on_the_disc, beyond_it = 3, 20
    assert 0.1 * on_the_disc < handover_mm(frame) < 0.1 * beyond_it
    twig_of_the_twig = vessel((x - 0.3, y + 2.0), (x - 1.3, y + 2.0), thin_px)
    twig = tree(vessel((x - 0.3, y), (x - 0.3, y + 3.0), thin_px), (20, twig_of_the_twig))
    wide_branch = vessel((x - 0.3, y), (x - 0.3, y - 3.0), wide_px)
    far_twig = vessel((x - 2.0, y), (x - 2.0, y + 2.0), thin_px)
    nodes = eye(
        tree(trunk, (on_the_disc, twig), (on_the_disc, wide_branch), (beyond_it, far_twig))
    )
    native = painted(nodes, frame, **ONE_HANDOVER)

    # the thin twig that leaves the unassigned trunk stays unassigned to its end, more
    # than three disc radii out, and its own twig with it
    assert colours(native, [(x - 0.3, y + d) for d in (0.5, 1.5, 2.9)], frame) == "ggg"
    assert colours(native, [(x - 1.2, y + 2.0)], frame) == "g"
    # a branch wide enough to be typed gets its colour at its own hand-over distance
    assert colours(native, [(x - 0.3, y - d) for d in (0.3, 1.5, 2.9)], frame) == "grr"
    # and a thin twig that leaves the trunk where it is assigned has the trunk's colour
    assert colours(native, [(x - 2.0, y + d) for d in (0.5, 1.9)], frame) == "rr"

    # the same goes for the twig of a crossing patch
    patch_twig = vessel(CROSSING_MM, (CROSSING_MM[0] - 1.0, CROSSING_MM[1] + 1.0), thin_px)
    crossed = crossing_eye()
    at_the_crossing = int(round((DISC_MM[0] - CROSSING_MM[0]) / 0.1))
    crossed = eye(tree(crossed, (at_the_crossing, patch_twig)))
    tip = (CROSSING_MM[0] - 0.9, CROSSING_MM[1] + 0.9)
    assert colours(painted(crossed, frame, **ONE_HANDOVER), [tip], frame) == "g"
    painted_over = painted(crossed, PAINTED_OVER_FRAME, **ONE_HANDOVER)
    assert colours(painted_over, [tip], PAINTED_OVER_FRAME) == "r"

    # the rule can be applied to a share of the twigs: to none of them
    typed = painted(nodes, frame, stay_unassigned=0.0, **ONE_HANDOVER)
    assert colours(typed, [(x - 0.3, y + 1.5), (x - 1.2, y + 2.0)], frame) == "rr"
    # and a caliber that is given decides which vessels are typed by their own look
    all_typed = painted(nodes, frame, d_typed_px=thin_px - 0.5, **ONE_HANDOVER)
    assert colours(all_typed, [(x - 0.3, y + 1.5), (x - 1.2, y + 2.0)], frame) == "rr"


def test_detached_pieces_and_side_twigs_can_be_left_unassigned() -> None:
    frame = GREEN_CROSSINGS_FRAME
    threshold = obs.frame_info(frame)["d50_px"]
    faint, clear = 0.7 * threshold, 2.0 * threshold
    gap = 0.5 * obs.PARAMS["gap_max_px"] * obs.MM_PER_NATIVE_PX
    # an artery far from the disc that is lost for a stretch and picked up again
    lost_and_found = eye(
        course(
            vessel((-4.0, 0.0), (-1.0, 0.0), clear),
            vessel((-1.0, 0.0), (gap - 1.0, 0.0), faint),
            vessel((gap - 1.0, 0.0), (gap + 1.0, 0.0), clear),
        )
    )
    attached, in_the_gap, detached = (-2.0, 0.0), (gap / 2 - 1.0, 0.0), (gap, 0.0)
    always = painted(lost_and_found, frame, detached_unassigned=1.0, **NO_PLACES)
    never = painted(lost_and_found, frame, detached_unassigned=0.0, **NO_PLACES)
    assert colours(always, [attached, in_the_gap, detached], frame) == "r-g"
    assert colours(never, [attached, in_the_gap, detached], frame) == "r-r"

    # a thin side twig of an assigned artery, far from the disc
    trunk = vessel((-3.0, -1.0), (1.0, -1.0), 16.0)
    with_twig = eye(tree(trunk, (20, vessel((-1.0, -1.0), (-1.0, 0.5), 5.0))))
    on_the_trunk, origin, tip = (-2.0, -1.0), (-1.0, -1.0), (-1.0, 0.4)
    undetermined = painted(with_twig, frame, undetermined_twig=1.0, **NO_NOISE)
    typed = painted(with_twig, frame, undetermined_twig=0.0, **NO_NOISE)
    # unassigned from the edge of the trunk onwards: the trunk keeps its colour
    assert colours(undetermined, [on_the_trunk, origin, tip], frame) == "rrg"
    assert colours(typed, [on_the_trunk, origin, tip], frame) == "rrr"
    assert np.array_equal(undetermined["artery"], typed["artery"])


def test_the_labeller_finds_the_disc_where_the_network_or_the_caller_says() -> None:
    frame = GREEN_CROSSINGS_FRAME
    plain = vessel((-3.0, -1.0), (1.0, -1.0), 16.0)
    near, further, far = (-2.8, -1.0), (-2.4, -1.0), (0.0, -1.0)  # 0.2, 0.6, 3 mm on
    # a network that does not say where its disc is has it where its trees start, as
    # large as the real discs are in the mean
    unknown = painted(plain, frame, **ONE_HANDOVER)
    assert colours(unknown, [near, further, far], frame) == "ggr"
    # what the network says counts for more than where its trees start
    told = eye(plain.copy())
    assert "anat" not in plain.attrs
    assert colours(painted(told, frame, **ONE_HANDOVER), [near, further, far], frame) == "rrr"
    # and what the caller says for more than both
    moved = painted(told, frame, disc_mm=(-3.0, -1.0), disc_radius_mm=0.5, **ONE_HANDOVER)
    assert colours(moved, [near, further, far], frame) == "grr"


def test_the_drawing_does_not_depend_on_whether_its_label_is_drawn() -> None:
    # near the threshold of both labellers: all noise matters
    nodes = eye(comb(1.1 * obs.frame_info(PAINTED_OVER_FRAME)["d50_px"]))
    plain_keys = {"all", "artery", "vein", "fov"}
    plain_keys |= {"native_artery", "native_vein", "native_fov"}
    label_keys = {"label_artery", "label_vein", "unassigned"}
    label_keys |= {f"native_{key}" for key in obs.LABEL_KEYS}
    for frame in (RAGGED_FRAME, PAINTED_OVER_FRAME):
        labelled = obs.render(nodes, frame, seed=5, return_native=True, field="analytic")
        plain = obs.render(
            nodes, frame, seed=5, return_native=True, field="analytic", labels=False
        )
        assert set(plain) == plain_keys and set(labelled) == plain_keys | label_keys
        assert plain["all"].any()
        for key in plain_keys:
            assert np.array_equal(labelled[key], plain[key]), (frame, key)


def test_the_label_is_the_same_for_the_same_seed_and_another_for_another() -> None:
    nodes = crossing_eye()
    first = painted(nodes, GREEN_CROSSINGS_FRAME, seed=5, **NO_NOISE)
    again = painted(nodes, GREEN_CROSSINGS_FRAME, seed=5, **NO_NOISE)
    other = painted(nodes, GREEN_CROSSINGS_FRAME, seed=6, **NO_NOISE)
    assert set(first) == {"artery", "vein", "fov", *obs.LABEL_KEYS}
    for key in first:
        assert np.array_equal(first[key], again[key]), key
    # without noise in the mask every seed draws the same vessels, and hands them over
    # at other distances
    assert np.array_equal(first["artery"], other["artery"])
    assert np.array_equal(first["vein"], other["vein"])
    assert not np.array_equal(first["label_unassigned"], other["label_unassigned"])


@pytest.fixture(scope="module")
def typical_eye() -> pd.DataFrame:
    """An eye with the vessel content of a real one, laid out by rule.

    Four arteries and four veins leave the centre of the optic disc in turn, 45 degrees
    apart, as trunks that taper from 30 to 13 px. Every 0.5 mm a branch leaves a trunk,
    to one side and then to the other, 0.65 of the trunk wide and fading until it is no
    longer seen; it ends short of the border of its trunk's own sector, so that the
    trees keep apart, but every sixth branch runs on into the next sector and crosses
    vessels of the other kind. Every branch carries twigs.
    """
    sector, branch_angle, twig_angle = 45.0, 65.0, 60.0
    trunk_mm, trunk_px = 9.5, (30.0, 13.0)
    trunks = []
    for k in range(8):
        heading = sector / 2 + k * sector
        vtype = ARTERY if k % 2 == 0 else VEIN
        trunk = vessel(DISC_MM, polar(DISC_MM, heading, trunk_mm), trunk_px, vtype)
        caliber_px = 2.0 * trunk["radius"].to_numpy() / obs.MM_PER_NATIVE_PX
        branches = []
        for j, along in enumerate(np.arange(0.9, trunk_mm - 0.2, 0.5)):
            node = int(round(along / 0.1))
            origin = (trunk["x"].iloc[node], trunk["y"].iloc[node])
            direction = heading + (branch_angle if (j + k) % 2 == 0 else -branch_angle)
            to_border = (
                along
                * np.sin(np.radians(sector / 2))
                / np.sin(np.radians(branch_angle - sector / 2))
            )
            length = to_border * (2.4 if j % 6 == 5 else 0.95)
            start_px = max(0.65 * caliber_px[node], 8.0)
            branch = vessel(origin, polar(origin, direction, length), (start_px, 4.0), vtype)
            twigs = []
            for i, far in enumerate(np.arange(0.4, length - 0.15, 0.4)):
                at = int(round(far / 0.1))
                start = (branch["x"].iloc[at], branch["y"].iloc[at])
                turn = twig_angle if i % 2 == 0 else -twig_angle
                thin_px = 0.85 * 2.0 * branch["radius"].iloc[at] / obs.MM_PER_NATIVE_PX
                tip = polar(start, direction + turn, 0.8)
                twigs.append((at, vessel(start, tip, (thin_px, 3.0), vtype)))
            branches.append((node, tree(branch, *twigs)))
        trunks.append(tree(trunk, *branches))
    return eye(network(*trunks))


def test_the_typical_eye_has_the_vessels_and_the_crossings_of_a_real_one(
    typical_eye: pd.DataFrame,
) -> None:
    frame = GREEN_CROSSINGS_FRAME
    images = obs.render(typical_eye, frame, return_native=True, field="analytic")
    # vessels cover 8.9 to 12.2 % of the field in the 15 expert masks
    assert 0.089 < images["all"].sum() / images["fov"].sum() < 0.122
    col, row = obs.to_native(*DISC_MM, frame)
    rows, cols = np.indices(obs.NATIVE_SHAPE, sparse=True)
    off_the_disc = (
        np.hypot(cols - col, rows - row) > 1.3 * DISC_RADIUS_MM / obs.MM_PER_NATIVE_PX
    )
    overlaps = images["native_artery"] & images["native_vein"] & off_the_disc
    crossings = ndimage.label(overlaps, structure=EIGHT_CONNECTED)[1]
    assert REAL_CROSSINGS[0] <= crossings <= REAL_CROSSINGS[1]

    # the label shares out the drawing: every drawn pixel has one of the three colours
    red, blue, green = (images[f"native_{key}"] for key in obs.LABEL_KEYS)
    assert red.any() and blue.any() and green.any()
    assert not (red & blue).any() and not (red & green).any() and not (blue & green).any()
    assert np.array_equal(red | blue | green, images["native_artery"] | images["native_vein"])
    assert not (red & ~images["native_artery"]).any()
    assert not (blue & ~images["native_vein"]).any()
    # at working resolution it follows the convention of the real labels: unassigned in both
    fov = images["fov"]
    assert np.array_equal(images["label_artery"], obs.reduce(red | green) & fov)
    assert np.array_equal(images["label_vein"], obs.reduce(blue | green) & fov)
    assert np.array_equal(images["unassigned"], images["label_artery"] & images["label_vein"])
    assert not ((images["label_artery"] | images["label_vein"]) & ~images["all"]).any()
    artery, vein = obs.rendered_artery_vein(typical_eye, frame, field="analytic")
    assert np.array_equal(artery, images["label_artery"])
    assert np.array_equal(vein, images["label_vein"])
    assert obs.unassigned_share(artery, vein) == pytest.approx(
        images["unassigned"].sum() / (artery | vein).sum()
    )
    nothing = np.zeros((2, 2), dtype=bool)
    assert np.isnan(obs.unassigned_share(nothing, nothing))


def test_a_typical_eye_gets_as_much_green_as_the_real_labels_have(
    typical_eye: pd.DataFrame,
) -> None:
    shares: Dict[bool, List[float]] = {False: [], True: []}
    overlap_shares = []
    # every frame: the labellers differ, and so does the green of one eye between them
    for frame in obs.frames():
        images = obs.render(typical_eye, frame, field="analytic")
        share = obs.unassigned_share(images["label_artery"], images["label_vein"])
        shares[obs.frame_info(frame)["crossings_green"]].append(share)
        overlap_shares.append(obs.unassigned_share(images["artery"], images["vein"]))
    assert (len(shares[False]), len(shares[True])) == (4, 11)
    for green_crossings, (low, high) in REAL_UNASSIGNED_SHARE.items():
        drawn = shares[green_crossings]
        assert low < np.mean(drawn) < high, drawn
        assert max(drawn) < high, drawn
    assert min(shares[True]) > np.mean(shares[False])
    assert np.ptp(shares[True]) > 0.02
    # the overlaps of the two trees alone are a fraction of the green of a real label
    assert max(overlap_shares) < 0.5 * REAL_UNASSIGNED_SHARE[True][0]


def test_every_rule_has_noise_of_its_own_and_the_same_seed_gives_the_same_drawing(
    typical_eye: pd.DataFrame,
) -> None:
    frame, seed = GREEN_CROSSINGS_FRAME, 3
    first = painted(typical_eye, frame, seed)
    again = painted(typical_eye, frame, seed)
    for key in first:
        assert np.array_equal(first[key], again[key]), key
    drawn = first["artery"] | first["vein"]
    other = painted(typical_eye, frame, seed + 1)
    assert not np.array_equal(drawn, other["artery"] | other["vein"])
    assert not np.array_equal(first["label_unassigned"], other["label_unassigned"])

    # a rule that is switched off leaves the others as they were: without the cup, or
    # without the rim, the drawing is the same but for what that rule took away
    col, row = obs.to_native(*DISC_MM, frame)
    rows, cols = np.indices(obs.NATIVE_SHAPE, sparse=True)
    from_disc = np.hypot(cols - col, rows - row) * obs.MM_PER_NATIVE_PX / DISC_RADIUS_MM
    centre_col, centre_row, radius = obs.field_circle(frame, "analytic")
    to_rim = radius - np.hypot(cols - centre_col, rows - centre_row)
    without_cup = label(typical_eye, frame, seed, cup_depth=0.0)
    without_rim = label(typical_eye, frame, seed, rim_stop_thin=0.0, rim_stop_wide=0.0)
    in_the_cup, at_the_rim = without_cup & ~drawn, without_rim & ~drawn
    assert not (drawn & ~without_cup).any() and not (drawn & ~without_rim).any()
    assert in_the_cup.any() and from_disc[in_the_cup].max() < 2.0
    longest_margin_px = 10 * obs.PARAMS["rim_margin_thin_px"]
    assert at_the_rim.any() and to_rim[at_the_rim].max() < longest_margin_px
    assert not (in_the_cup & at_the_rim).any()


def test_real_labels_hold_the_green_that_the_model_is_held_to() -> None:
    cached(reference_data.fetch_hrf_av_labels)
    shares: Dict[bool, List[float]] = {False: [], True: []}
    for frame in obs.frames():
        fov = obs.working_fov(frame)
        artery, vein = (kind & fov for kind in obs.real_artery_vein(frame, download=False))
        shares[obs.frame_info(frame)["crossings_green"]].append(
            obs.unassigned_share(artery, vein)
        )
    assert (len(shares[False]), len(shares[True])) == (4, 11)
    for green_crossings, (low, high) in REAL_UNASSIGNED_SHARE.items():
        assert min(shares[green_crossings]) == pytest.approx(low, abs=0.001)
        assert max(shares[green_crossings]) == pytest.approx(high, abs=0.001)


# ----------------------------------------------------------------------------
# reduction
# ----------------------------------------------------------------------------
def test_reduce_is_a_majority_vote_over_blocks_of_four() -> None:
    native = np.zeros((8, 12), dtype=bool)
    native[0:4, 0:4] = True  # a full block
    native[0:2, 4:8] = True  # exactly half a block: a tie is not a majority
    native[4:7, 0:3] = True  # 9 of 16
    native[4:6, 4:7] = True  # 6 of 16
    expected = np.array([[True, False, False], [True, False, False]])
    assert np.array_equal(obs.reduce(native), expected)
    # rows and columns beyond a whole block are dropped
    assert obs.reduce(np.ones((9, 14), dtype=bool)).shape == (2, 3)


def test_reduce_reads_a_label_alike_however_it_is_stored() -> None:
    rng = np.random.default_rng(3)
    shape = (64, obs.NATIVE_SHAPE[1])  # as wide as a photograph
    binary = ndimage.gaussian_filter(rng.standard_normal(shape), 2.0) > 0.0
    grey = np.clip(
        ndimage.gaussian_filter(rng.standard_normal(shape), 1.5) * 600 + 128, 0, 255
    )
    grey = grey.astype(np.uint8)
    for native in (binary, binary.astype(np.uint8) * 255):
        sums = block_sums(native)
        assert (sums == HALF_A_BLOCK).any()  # exactly half of a block is no majority
        reduced = obs.reduce(native)
        assert reduced.shape == (16, obs.WORKING_SHAPE[1])
        assert np.array_equal(reduced, sums > HALF_A_BLOCK)
    # a block whose grey levels sum to exactly half of 255 each is left to rounding
    sums = block_sums(grey)
    decided = sums != HALF_A_BLOCK
    assert decided.mean() > 0.99
    assert np.array_equal(obs.reduce(grey)[decided], sums[decided] > HALF_A_BLOCK)


@pytest.mark.parametrize(
    "frame", ["01_h", "12_h"]
)  # stored as a binary and as a grey-level label
def test_real_masks_get_the_same_reduction(frame: str) -> None:
    paths = {path.stem: path for path in cached(reference_data.fetch_hrf_masks)}
    stored = reference_data.load_mask(paths[frame])
    real = obs.real_mask(frame, download=False)
    assert real.shape == obs.WORKING_SHAPE
    assert np.array_equal(real, obs.reduce(stored))
    sums = block_sums(stored)
    decided = sums != HALF_A_BLOCK
    assert np.array_equal(real[decided], sums[decided] > HALF_A_BLOCK)
    assert 0.05 < real[obs.working_fov(frame)].mean() < 0.2


def test_real_artery_and_vein_labels_partition_the_real_mask() -> None:
    cached(reference_data.fetch_hrf_masks)
    cached(reference_data.fetch_hrf_av_labels)
    frame = "07_h"
    artery, vein = obs.real_artery_vein(frame, download=False)
    mask = obs.real_mask(frame, download=False)
    assert artery.shape == vein.shape == obs.WORKING_SHAPE
    # reduced one tree at a time the labels miss pixels that are a majority only together
    covered = (artery | vein)[mask].mean()
    assert covered > 0.95
    assert not ((artery | vein) & ~mask).any()
    assert 0.3 < artery.sum() / (artery.sum() + vein.sum()) < 0.7


# ----------------------------------------------------------------------------
# field of view
# ----------------------------------------------------------------------------
def test_analytic_field_is_the_circle_cut_by_the_frame_with_the_orientation_tab() -> None:
    info = obs.frame_info(RIGHT_EYE_FRAME)
    field = obs.native_fov(RIGHT_EYE_FRAME, "analytic")
    assert field.shape == obs.NATIVE_SHAPE and field.dtype == bool
    assert not field.flags.writeable
    radius = info["fov_diameter"] / 2
    rows, cols = np.indices(obs.NATIVE_SHAPE)
    distance = np.hypot(cols - info["fov_cx"], rows - info["fov_cy"])
    assert field[distance < radius].all()
    outside = field & (distance > radius + 1)
    # the tab: a bump of some 7000 px at the upper right, on the same side in every frame
    assert 6000 < outside.sum() < 8000
    tab_rows, tab_cols = np.nonzero(outside)
    assert tab_cols.min() > info["fov_cx"] and tab_rows.max() < info["fov_cy"]
    assert distance[outside].max() == pytest.approx(radius + 58, abs=2)
    # the frame cuts the circle at the top and at the bottom, not at the sides
    assert field[0].any() and field[-1].any()
    assert not field[:, 0].any() and not field[:, -1].any()

    working = obs.working_fov(RIGHT_EYE_FRAME, "analytic")
    assert working.shape == obs.WORKING_SHAPE
    assert np.array_equal(working, obs.reduce(field))
    assert working.sum() * obs.MM_PER_WORKING_PX**2 == pytest.approx(187, rel=0.01)  # mm^2


@pytest.mark.parametrize("frame", ["01_h", "08_h", "13_h"])
def test_analytic_field_is_the_real_one_but_for_its_rim(frame: str) -> None:
    cached(reference_data.fetch_hrf_fov_masks)
    real = obs.native_fov(frame, "real")
    analytic = obs.native_fov(frame, "analytic")
    assert real.shape == obs.NATIVE_SHAPE
    assert (real ^ analytic).sum() < 0.0006 * real.sum()
    # the difference is a line along the rim, nowhere thicker than three pixels
    assert ndimage.distance_transform_cdt(real ^ analytic, metric="chessboard").max() <= 3

    real_working = obs.working_fov(frame, "real")
    analytic_working = obs.working_fov(frame, "analytic")
    assert (real_working ^ analytic_working).sum() < 0.0006 * real_working.sum()
    # the field of a drawing is the analytic one whatever is in the cache: a picture
    # must not depend on which files a machine happens to hold
    assert obs.field_source() == obs.DEFAULT_FIELD == "analytic"
    assert np.array_equal(obs.working_fov(frame), analytic_working)
    # and the round stop that is read off the two is the same circle within a pixel or so
    real_stop = obs.field_circle(frame, "real")
    analytic_stop = obs.field_circle(frame, "analytic")
    assert np.hypot(real_stop[0] - analytic_stop[0], real_stop[1] - analytic_stop[1]) < 1.2
    assert abs(real_stop[2] - analytic_stop[2]) <= 0.5
    assert obs.field_circle(frame) == analytic_stop
    nodes = comb(8.0, n=3)
    assert np.array_equal(obs.render(nodes, frame)["fov"], analytic_working)
    assert np.array_equal(obs.render(nodes, frame, field="real")["fov"], real_working)


def test_the_round_stop_of_the_field_is_read_off_the_field_of_view() -> None:
    for frame in obs.frames():
        info = obs.frame_info(frame)
        field = obs.native_fov(frame, "analytic")
        col, row, radius = obs.field_circle(frame, "analytic")
        # the widest chord of the field is its diameter
        columns = np.flatnonzero(field.any(axis=0))
        assert 2 * radius == columns[-1] - columns[0] + 1
        assert field.sum(axis=1).max() == 2 * radius
        # it is the circle packaged with the frame, a fit to the boundary of the field,
        # within half a pixel, and reaches a pixel or so further out
        assert np.hypot(col - info["fov_cx"], row - info["fov_cy"]) < 0.5
        assert 0.3 < radius - info["fov_diameter"] / 2 < 1.3
    # the frame cuts it at the top and at the bottom: its centre is not that of the frame
    assert obs.NATIVE_SHAPE[0] < 2 * radius < obs.NATIVE_SHAPE[1]
    with pytest.raises(ValueError, match="Unknown frame"):
        obs.field_circle("16_h")
    with pytest.raises(ValueError, match="field of view"):
        obs.field_circle(RIGHT_EYE_FRAME, "camera")


def test_rendering_needs_no_reference_data(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("VEV_DATA_DIR", str(tmp_path))

    def no_network(*args: object, **kwargs: object) -> None:
        raise AssertionError("rendering must not download anything")

    monkeypatch.setattr(reference_data.urllib.request, "urlopen", no_network)
    assert obs.field_source() == "analytic"
    images = obs.render(comb(8.0, n=3), RIGHT_EYE_FRAME)
    assert images["all"].any()
    assert np.array_equal(images["fov"], obs.working_fov(RIGHT_EYE_FRAME, "analytic"))
    assert obs.common_fov().sum() == pytest.approx(430700, rel=0.002)
    assert list(tmp_path.iterdir()) == []

    with pytest.raises(reference_data.ReferenceDataUnavailable):
        obs.native_fov(RIGHT_EYE_FRAME, "real")
    with pytest.raises(reference_data.ReferenceDataUnavailable):
        obs.real_mask(RIGHT_EYE_FRAME, download=False)
    with pytest.raises(ValueError, match="field of view"):
        obs.native_fov(RIGHT_EYE_FRAME, "camera")


def test_common_field_is_inside_every_frame() -> None:
    common = obs.common_fov("analytic")
    for frame in obs.frames():
        assert not (common & ~obs.working_fov(frame, "analytic")).any()
    assert 0.99 < common.sum() / obs.working_fov("01_h", "analytic").sum() < 1.0


# ----------------------------------------------------------------------------
# pictures
# ----------------------------------------------------------------------------
def test_pictures_of_a_rendering(tmp_path: Path) -> None:
    images = obs.render(comb(10.0, n=4), RIGHT_EYE_FRAME, params=NO_NOISE, field="analytic")
    picture = obs.to_display(images["all"], images["fov"])
    assert picture.dtype == np.uint8 and picture.shape == obs.WORKING_SHAPE
    assert set(np.unique(picture)) == {0, obs.OUTSIDE_FIELD_GREY, 255}
    assert np.array_equal(picture == 0, images["all"])
    assert np.array_equal(picture == obs.OUTSIDE_FIELD_GREY, ~images["fov"])

    colours = obs.av_display(images["artery"], images["vein"], images["fov"])
    assert colours.shape == obs.WORKING_SHAPE + (3,)
    only_artery = images["artery"] & ~images["vein"]
    assert (colours[only_artery] == obs.ARTERY_RGB).all()
    assert (colours[images["vein"] & ~images["artery"]] == obs.VEIN_RGB).all()
    assert (colours[~images["fov"]] == obs.OUTSIDE_FIELD_GREY).all()
    crossing = np.zeros(obs.WORKING_SHAPE, dtype=bool)
    crossing[300, 400] = True
    assert tuple(obs.av_display(crossing, crossing, images["fov"])[300, 400]) == obs.BOTH_RGB

    # the label of the rendering is drawn as the label of a real eye is
    labelled = obs.label_display(images)
    as_a_real_one = obs.av_display(
        images["label_artery"], images["label_vein"], images["fov"]
    )
    assert np.array_equal(labelled, as_a_real_one)
    assert (labelled[images["unassigned"]] == obs.BOTH_RGB).all()
    assert (labelled[images["label_artery"] & ~images["unassigned"]] == obs.ARTERY_RGB).all()
    # under another field of view: one that several pictures share
    shared = images["fov"] & (np.indices(obs.WORKING_SHAPE)[1] < 500)
    cut = obs.label_display(images, shared)
    assert (cut[~shared] == obs.OUTSIDE_FIELD_GREY).all()
    assert np.array_equal(cut[shared], labelled[shared])

    obs.save_image(picture, tmp_path / "fundus.png", scale=2)
    with Image.open(tmp_path / "fundus.png") as saved:
        assert saved.size == (2 * obs.WORKING_SHAPE[1], 2 * obs.WORKING_SHAPE[0])


# ----------------------------------------------------------------------------
# reference data without a network
# ----------------------------------------------------------------------------
def archive_of_masks(names: Sequence[str]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name in names:
            image = io.BytesIO()
            Image.fromarray(np.full((8, 12), 255, dtype=np.uint8)).save(image, format="TIFF")
            archive.writestr(name, image.getvalue())
    return buffer.getvalue()


def test_reference_data_that_is_not_cached_is_unavailable_without_download(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("VEV_DATA_DIR", str(tmp_path))
    calls = []

    def record(*args: object, **kwargs: object) -> None:
        calls.append(args)

    monkeypatch.setattr(reference_data.urllib.request, "urlopen", record)
    for fetch in (
        reference_data.fetch_hrf_masks,
        reference_data.fetch_hrf_fov_masks,
        reference_data.fetch_hrf_av_labels,
    ):
        with pytest.raises(reference_data.ReferenceDataUnavailable, match="not cached"):
            fetch(download=False)
    assert calls == []
    assert issubclass(reference_data.ReferenceDataUnavailable, FileNotFoundError)


def test_a_failed_download_is_reported_and_leaves_nothing_behind(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("VEV_DATA_DIR", str(tmp_path))

    def unreachable(*args: object, **kwargs: object) -> None:
        raise urllib.error.URLError("no route to host")

    monkeypatch.setattr(reference_data.urllib.request, "urlopen", unreachable)
    for fetch in (
        reference_data.fetch_hrf_masks,
        reference_data.fetch_hrf_fov_masks,
        reference_data.fetch_hrf_av_labels,
    ):
        with pytest.raises(
            reference_data.ReferenceDataUnavailable, match="could not be downloaded"
        ):
            fetch()
    assert [path for path in tmp_path.rglob("*") if path.is_file()] == []


def test_a_download_is_cached_and_not_repeated(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("VEV_DATA_DIR", str(tmp_path))
    requested = []

    def served(url: str, timeout: float) -> io.BytesIO:
        requested.append(url)
        return io.BytesIO(archive_of_masks(["01_h_mask.tif", "02_h_mask.tif"]))

    monkeypatch.setattr(reference_data.urllib.request, "urlopen", served)
    paths = reference_data.fetch_hrf_fov_masks()
    assert [path.name for path in paths] == ["01_h_mask.tif", "02_h_mask.tif"]
    assert requested == [reference_data.HRF_FOV_URL]
    assert sorted(path.name for path in paths[0].parent.iterdir()) == [
        "01_h_mask.tif",
        "02_h_mask.tif",
    ]
    assert reference_data.load_fov_mask(paths[0]).all()

    assert reference_data.fetch_hrf_fov_masks() == paths
    assert reference_data.fetch_hrf_fov_masks(download=False) == paths
    assert len(requested) == 1


def test_a_cache_that_lacks_files_is_not_taken_for_the_data(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("VEV_DATA_DIR", str(tmp_path))
    directory = tmp_path / "hrf_healthy_fovmask"
    directory.mkdir()
    for name in ("01_h", "02_h"):
        small = Image.fromarray(np.full((8, 12), 255, dtype=np.uint8))
        small.save(directory / f"{name}_mask.tif")

    found = reference_data.hrf_fov_mask_path("02_h", download=False)
    assert found == directory / "02_h_mask.tif"
    with pytest.raises(reference_data.ReferenceDataUnavailable, match="07_h_mask.tif is not"):
        reference_data.hrf_fov_mask_path("07_h", download=False)
    # the field of view is the analytic one unless the dataset's own is asked for
    assert obs.field_source() == "analytic"
    assert obs.render(comb(8.0, n=1), "02_h")["fov"].shape == obs.WORKING_SHAPE
    with pytest.raises(ValueError, match="field of view is one of"):
        obs.field_source("auto")
    with pytest.raises(reference_data.ReferenceDataUnavailable):
        obs.native_fov("07_h", "real")
    with pytest.raises(ValueError, match="field-of-view mask of 01_h"):
        obs.native_fov("01_h", "real")


def test_a_download_that_is_not_an_archive_is_unavailable(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("VEV_DATA_DIR", str(tmp_path))

    def moved(url: str, timeout: float) -> io.BytesIO:
        return io.BytesIO(b"<html>moved</html>")

    monkeypatch.setattr(reference_data.urllib.request, "urlopen", moved)
    with pytest.raises(reference_data.ReferenceDataUnavailable, match="not a zip file"):
        reference_data.fetch_hrf_masks()
    assert [path for path in tmp_path.rglob("*") if path.is_file()] == []
