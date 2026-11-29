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
    # experts under-draw thin vessels: a vessel at the visibility threshold gets the finest brush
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
    # what is left to the frame stays undecided until a frame is drawn
    left_to_the_frame = ("edge_jitter_px", "edge_slow_px", "handover", "crossings_green")
    assert all(physical[name] is None for name in left_to_the_frame)

    with pytest.raises(ValueError, match="Unknown observation parameter"):
        obs.resolve_params({"d50": 4.0})


def stroke_width(
    make: Callable[[float], pd.DataFrame],
    x_mm: Tuple[float, float],
    copies: int = 16,
    frame: str = RIGHT_EYE_FRAME,
    **params: float,
) -> float:
    """Mean width (native px) of the stroke of a horizontal vessel between two places.

    ``make(y_mm)`` builds the vessel at one height. A stroke covers a whole number of
    pixel rows, one more or one fewer with the place of its centre between two rows, so
    the vessel is drawn ``copies`` times, each a further part of a pixel down.
    """
    apart_px = 96 + 1 / copies
    heights = [2.0 - k * apart_px * obs.MM_PER_NATIVE_PX for k in range(copies)]
    drawing = label(network(*(make(y) for y in heights)), frame, **{**NO_NOISE, **params})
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
    threshold = obs.PARAMS["d50_px"]
    assert not label(comb(0.7 * threshold)).any()

    clearly_visible = comb(1.5 * threshold)
    drawn = label(clearly_visible)
    assert np.array_equal(drawn, label(clearly_visible, d50_px=0.0))
    _, pieces = ndimage.label(drawn, structure=EIGHT_CONNECTED)
    assert pieces == 12  # every vessel in one piece


def test_a_long_vessel_near_the_threshold_is_drawn_in_runs_not_dots() -> None:
    near_threshold = comb(1.1 * obs.PARAMS["d50_px"])
    drawn = label(near_threshold, seed=0)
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
    faint, clear = 0.7 * obs.PARAMS["d50_px"], 2.0 * obs.PARAMS["d50_px"]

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
        return ndimage.label(label(with_gap(gap_mm)), structure=EIGHT_CONNECTED)[1]

    short_gap = 0.5 * obs.PARAMS["gap_max_px"] * obs.MM_PER_NATIVE_PX
    long_gap = 2.0 * obs.PARAMS["gap_max_px"] * obs.MM_PER_NATIVE_PX
    assert pieces(short_gap) == 2  # picked up again after the gap
    assert pieces(long_gap) == 1  # lost for good: nothing downstream is drawn


def test_a_side_twig_is_a_piece_from_the_edge_of_its_parent_onwards() -> None:
    faint, clear = 0.7 * obs.PARAMS["d50_px"], 2.0 * obs.PARAMS["d50_px"]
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
        drawing = label(tree(trunk, (len(trunk) // 2, twig)), **params)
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
    # a twig that is thin throughout gets the finest brush from every hand
    thin = stroke_width(straight(3.5), middle, frame=RAGGED_FRAME)
    assert thin == pytest.approx(finest, abs=0.15)


def test_hand_painted_labels_stop_following_a_twig_at_a_larger_caliber() -> None:
    threshold = obs.PARAMS["d50_px"]
    assert 1.0 < 1.05 < obs.HAND_PAINTED_D50_GAIN
    between = comb(1.05 * threshold, n=3)
    steady = {"vis_sigma": 0.0, "edge_jitter_px": 0.0}  # a threshold that does not drift
    assert label(between, RIGHT_EYE_FRAME, **steady).any()
    assert not label(between, RAGGED_FRAME, **steady).any()
    # a threshold that is given is the threshold in every frame
    given = label(between, RAGGED_FRAME, d50_px=threshold, **steady)
    in_um = label(between, RAGGED_FRAME, d50_um=threshold * obs.UM_PER_NATIVE_PX, **steady)
    assert given.any() and np.array_equal(given, in_um)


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


# ----------------------------------------------------------------------------
# determinism, laterality, layers
# ----------------------------------------------------------------------------
def test_same_seed_and_frame_give_the_same_picture_and_another_seed_a_different_one() -> None:
    nodes = comb(1.1 * obs.PARAMS["d50_px"])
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
    armless = around_the_crossing(
        painted(crossing_eye(), frame, cross_arm=0.0, **NO_NOISE), frame
    )
    assert armless["label_unassigned"].sum() < 0.7 * drawn["label_unassigned"].sum()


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
    headings = np.arange(24) * 15.0 + 7.0
    trunks = (vessel(DISC_MM, polar(DISC_MM, heading, 2.5), 10.0) for heading in headings)
    star = eye(network(*trunks))
    sampled_px = np.arange(20.0, 460.0, 2.0)

    def handovers(frame: str, seed: int = 0, **params: float) -> np.ndarray:
        """Distance (px) from the disc centre at which every trunk of the star turns
        from unassigned to artery."""
        native = painted(star, frame, seed, **{**NO_NOISE, **params})
        distances = []
        for heading in headings:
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
    assert obs.PARAMS["d50_px"] < thin_px < obs.PARAMS["d_typed_px"] < wide_px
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
    faint, clear = 0.7 * obs.PARAMS["d50_px"], 2.0 * obs.PARAMS["d50_px"]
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
    always = painted(lost_and_found, frame, detached_unassigned=1.0)
    never = painted(lost_and_found, frame, detached_unassigned=0.0)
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
    nodes = eye(comb(1.1 * obs.PARAMS["d50_px"]))  # near the threshold: all noise matters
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
    # the four labels without green crossings, and every third of the eleven with them
    for frame in ("01_h", "02_h", "03_h", "04_h", "05_h", "08_h", "11_h", "14_h"):
        images = obs.render(typical_eye, frame, field="analytic")
        share = obs.unassigned_share(images["label_artery"], images["label_vein"])
        shares[obs.frame_info(frame)["crossings_green"]].append(share)
        overlap_shares.append(obs.unassigned_share(images["artery"], images["vein"]))
    for green_crossings, (low, high) in REAL_UNASSIGNED_SHARE.items():
        assert low < np.mean(shares[green_crossings]) < high, shares[green_crossings]
    assert min(shares[True]) > np.mean(shares[False])
    # the overlaps of the two trees alone are a fraction of the green of a real label
    assert max(overlap_shares) < 0.5 * REAL_UNASSIGNED_SHARE[True][0]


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
    assert obs.field_source() == "real"
    assert np.array_equal(obs.working_fov(frame), real_working)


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
    # the field of view is the analytic one unless the masks of all frames are there
    assert obs.field_source() == "analytic"
    assert obs.render(comb(8.0, n=1), "02_h")["fov"].shape == obs.WORKING_SHAPE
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
