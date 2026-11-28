"""The observation model: from a node table to the mask an expert would have drawn.

The networks here are built by hand (straight vessels of chosen caliber), so the tests
say what the labeller does with a vessel and do not depend on the growth engine. Nothing
is downloaded: what needs the HRF data is skipped when the data is not cached.
"""

import io
import urllib.error
import zipfile
from pathlib import Path
from typing import Callable, List, Sequence, Tuple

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
NO_NOISE = {"d50_px": 0.0, "edge_jitter_px": 0.0}  # every vessel drawn, with even edges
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

    with pytest.raises(ValueError, match="Unknown observation parameter"):
        obs.resolve_params({"d50": 4.0})


def stroke_width(
    make: Callable[[float], pd.DataFrame], x_mm: Tuple[float, float], copies: int = 16
) -> float:
    """Mean width (native px) of the stroke of a horizontal vessel between two places.

    ``make(y_mm)`` builds the vessel at one height. A stroke covers a whole number of
    pixel rows, one more or one fewer with the place of its centre between two rows, so
    the vessel is drawn ``copies`` times, each a further part of a pixel down.
    """
    apart_px = 96 + 1 / copies
    heights = [2.0 - k * apart_px * obs.MM_PER_NATIVE_PX for k in range(copies)]
    drawing = label(network(*(make(y) for y in heights)), **NO_NOISE)
    cols, _ = obs.to_native(np.array(x_mm), 0.0, RIGHT_EYE_FRAME)
    first, last = int(np.ceil(cols[0])), int(np.floor(cols[1]))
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


# ----------------------------------------------------------------------------
# determinism, laterality, layers
# ----------------------------------------------------------------------------
def test_same_seed_and_frame_give_the_same_picture_and_another_seed_a_different_one() -> None:
    nodes = comb(1.1 * obs.PARAMS["d50_px"])
    first = obs.render(nodes, RAGGED_FRAME, seed=5, field="analytic")
    again = obs.render(nodes, RAGGED_FRAME, seed=5, field="analytic")
    other_seed = obs.render(nodes, RAGGED_FRAME, seed=6, field="analytic")
    other_frame = obs.render(nodes, RIGHT_EYE_FRAME, seed=5, field="analytic")

    assert set(first) == {"all", "artery", "vein", "fov"}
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
    assert np.array_equal(both["all"], alone["all"])
    assert not both["vein"].any()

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
