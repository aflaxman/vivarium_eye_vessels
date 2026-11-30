"""Image statistics: estimators against known answers, and controls that are not retinas.

The estimators are tested on strokes drawn by brute force at generic angles and
sub-pixel offsets, where pixel-chain estimators go wrong. The negative controls are held
to falling clearly outside the range of real eyes on the statistics named for them, and
real eyes left out of the reference to falling inside. Nothing is downloaded: what needs
the HRF masks is skipped when they are not cached.
"""

from pathlib import Path
from typing import Any, Dict, Tuple

import numpy as np
import pandas as pd
import pytest
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import network
from vivarium_eye_vessels.vnv import observation, reference_data, structure

GENERIC_ANGLES = (0.0, 10.0, 22.5, 30.0, 45.0, 61.0, 80.0, 90.0)
CLEARLY_OUTSIDE_SD = 3.0  # a control is this many real standard deviations beyond the range
INSIDE_SD = 1.5  # a real eye left out is within this of the range of the other 14
SHAPE = (240, 320)


def landmarks(
    fovea: Tuple[float, float] = (120.0, 110.0),
    disc: Tuple[float, float] = (110.0, 250.0),
) -> Dict[str, float | bool]:
    """Landmarks (row, column) of a small synthetic eye."""
    return {
        "fovea_row": fovea[0],
        "fovea_col": fovea[1],
        "disc_row": disc[0],
        "disc_col": disc[1],
        "dfd": float(np.hypot(disc[0] - fovea[0], disc[1] - fovea[1])),
        "disc_on_right": disc[1] > fovea[1],
    }


def image(binary: np.ndarray, **kwargs: Any) -> structure.VesselImage:
    return structure.VesselImage(
        binary=binary, fov=np.ones(binary.shape, dtype=bool), landmarks=landmarks(), **kwargs
    )


def stroke(
    angle_deg: float, width: float, rng: np.random.Generator, length: float = 180.0
) -> np.ndarray:
    """One straight stroke through the middle of the canvas, at a sub-pixel offset."""
    centre = np.array(SHAPE) / 2.0 + rng.uniform(-0.5, 0.5, size=2)
    direction = np.array([np.sin(np.radians(angle_deg)), np.cos(np.radians(angle_deg))])
    half = 0.5 * length * direction
    return structure.draw_strokes(SHAPE, centre - half, centre + half, width)


def arc(radius: float, sweep_deg: float, width: float = 4.0) -> Tuple[np.ndarray, np.ndarray]:
    """A circular arc as an image and as the points of its centreline."""
    angles = np.radians(np.linspace(-sweep_deg / 2.0, sweep_deg / 2.0, 200))
    points = np.column_stack(
        [
            SHAPE[0] / 2.0 + radius * (1.0 - np.cos(angles)) - 20.0,
            160.3 + radius * np.sin(angles),
        ]
    )
    return structure.draw_strokes(SHAPE, points[:-1], points[1:], width), points


def longest_branch(binary: np.ndarray) -> structure.Branch:
    graph = structure.skeleton_graph(binary)
    return max(graph.branches, key=lambda branch: len(branch.coords))


def chain_code_length(coords: np.ndarray) -> float:
    """The estimator this module replaces: steps of 1 and sqrt(2) along the chain."""
    return float(np.hypot(*np.diff(coords, axis=0).T).sum())


# ----------------------------------------------------------------------------
# drawing by brute force
# ----------------------------------------------------------------------------
def test_strokes_are_a_majority_vote_over_the_pixel() -> None:
    start, end, width = np.array([20.3, 31.7]), np.array([70.9, 140.2]), 3.4
    drawn = structure.draw_strokes((90, 170), start, end, width, supersampling=4)

    # reference: 8 x 8 sub-pixels per pixel, each tested against the stroke on its own
    fine = 8
    rows, cols = np.indices((90 * fine, 170 * fine))
    points = np.stack([(rows + 0.5) / fine - 0.5, (cols + 0.5) / fine - 0.5], axis=-1)
    axis = end - start
    along = np.clip(((points - start) @ axis) / (axis @ axis), 0.0, 1.0)
    distance = np.linalg.norm(points - start - along[..., None] * axis, axis=-1)
    coverage = (distance <= width / 2.0).reshape(90, fine, 170, fine).mean(axis=(1, 3))

    undecided = np.abs(coverage - 0.5) < 0.1  # where finer sampling may vote otherwise
    assert np.array_equal(drawn[~undecided], (coverage > 0.5)[~undecided])
    assert drawn.sum() == pytest.approx(width * np.hypot(*axis), rel=0.03)


# ----------------------------------------------------------------------------
# length and tortuosity
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("angle", GENERIC_ANGLES)
@pytest.mark.parametrize("width", (2.0, 3.0, 5.5))
def test_a_straight_vessel_is_straight_at_any_angle(angle: float, width: float) -> None:
    rng = np.random.default_rng(int(angle * 10 + width * 100))
    for _ in range(4):
        branch = longest_branch(stroke(angle, width, rng))
        assert branch.length == pytest.approx(180.0, abs=3.0)
        assert structure.arc_over_chord(branch.coords) == pytest.approx(1.0, abs=0.006)


def test_the_chain_code_is_what_made_straight_vessels_look_tortuous() -> None:
    rng = np.random.default_rng(3)
    branch = longest_branch(stroke(22.5, 3.0, rng))
    chord = float(np.hypot(*(branch.coords[-1] - branch.coords[0])))

    assert chain_code_length(branch.coords) / chord > 1.07
    assert structure.arc_over_chord(branch.coords) < 1.006


@pytest.mark.parametrize("radius, sweep", [(100.0, 90.0), (200.0, 60.0), (400.0, 40.0)])
def test_arc_over_chord_and_turning_of_an_arc(radius: float, sweep: float) -> None:
    binary, points = arc(radius, sweep)
    branch = longest_branch(binary)
    swept = np.radians(sweep)
    expected = (swept / 2.0) / np.sin(swept / 2.0)

    assert branch.length == pytest.approx(chain_code_length(points), rel=0.015)
    assert structure.arc_over_chord(branch.coords) == pytest.approx(expected, abs=0.006)

    baseline = 30.0
    turned, changes = structure.path_turning_deg(
        structure.resample_chain(branch.coords), baseline
    )
    assert changes >= 2
    assert turned / changes == pytest.approx(np.degrees(baseline / radius), rel=0.12)


def test_a_straight_vessel_does_not_turn() -> None:
    rng = np.random.default_rng(5)
    branch = longest_branch(stroke(22.5, 5.0, rng))
    turned, changes = structure.path_turning_deg(
        structure.resample_chain(branch.coords), 30.0
    )
    assert changes >= 3
    assert turned / changes < 1.0


# ----------------------------------------------------------------------------
# caliber
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("width", (2.0, 3.0, 4.5, 6.0, 9.0))
def test_mean_caliber_is_the_width_of_the_stroke(width: float) -> None:
    rng = np.random.default_rng(int(width * 10))
    um = observation.UM_PER_WORKING_PX
    for angle in (10.0, 22.5, 61.0):
        binary = stroke(angle, width, rng)
        values = structure.image_statistics(image(binary))
        # the area that was drawn over the length that was drawn: the width, whatever
        # the angle, and not quantised to whole pixels
        assert values["mean_caliber_um"] / um == pytest.approx(binary.sum() / 180.0, rel=0.02)
        assert values["mean_caliber_um"] / um == pytest.approx(width, rel=0.1)
        # twice the distance transform is quantised: right within a pixel
        assert values["caliber_p50_um"] / um == pytest.approx(width, abs=1.05)


def test_caliber_classes_split_a_mixed_image() -> None:
    thin = structure.draw_strokes(SHAPE, [[40.3, 20.2]], [[40.3, 300.2]], 1.0)
    wide = structure.draw_strokes(SHAPE, [[160.4, 20.0]], [[160.4, 300.0]], 7.0)
    values = structure.image_statistics(image(thin | wide))

    assert values["one_pixel_share"] == pytest.approx(0.5, abs=0.03)
    assert values["wide_share"] == pytest.approx(0.5, abs=0.03)
    assert values["caliber_p99_um"] == pytest.approx(
        7.0 * observation.UM_PER_WORKING_PX, rel=0.16
    )


# ----------------------------------------------------------------------------
# topology
# ----------------------------------------------------------------------------
def comb(teeth: int = 6, pitch: float = 40.0, angle_deg: float = 0.0) -> np.ndarray:
    """A spine with side branches on one side, turned about the middle of the canvas."""
    xs = 40.0 + pitch * np.arange(teeth)
    starts = [[150.0, 20.0]] + [[150.0, x] for x in xs]
    ends = [[150.0, 20.0 + pitch * (teeth + 1)]] + [[100.0, x] for x in xs]
    centre = np.array(SHAPE) / 2.0
    turn = np.radians(angle_deg)
    rotation = np.array([[np.cos(turn), -np.sin(turn)], [np.sin(turn), np.cos(turn)]])
    starts = (np.array(starts) - centre) @ rotation.T + centre
    ends = (np.array(ends) - centre) @ rotation.T + centre
    return structure.draw_strokes(SHAPE, starts, ends, 3.0)


@pytest.mark.parametrize("angle", (0.0, 13.0, 33.0))
def test_a_comb_is_a_tree_with_as_many_junctions_as_teeth(angle: float) -> None:
    graph = structure.skeleton_graph(comb(6, angle_deg=angle))
    values = structure.image_statistics(image(comb(6, angle_deg=angle)))
    length_dfd = graph.length / landmarks()["dfd"]

    assert graph.n_nodes == 6
    assert graph.n_cycles == 0
    # six teeth and the two ends of the spine end free; five stretches of spine do not
    assert values["terminal_branch_share"] == pytest.approx(8 / 13)
    assert values["junctions_per_dfd"] == pytest.approx(6 / length_dfd)
    assert values["free_ends_per_dfd"] == pytest.approx(8 / length_dfd)
    assert values["loops_per_dfd2"] == 0.0


def lattice(lines: int = 4, pitch: float = 45.0, angle_deg: float = 17.0) -> np.ndarray:
    """``lines`` by ``lines`` crossing strokes, turned about the middle of the canvas."""
    centre = np.array(SHAPE) / 2.0
    offsets = (np.arange(lines) - (lines - 1) / 2.0) * pitch
    reach = (lines - 1) / 2.0 * pitch + 12.0
    starts, ends = [], []
    for turn in (np.radians(angle_deg), np.radians(angle_deg + 90.0)):
        along = np.array([np.sin(turn), np.cos(turn)])
        across = np.array([along[1], -along[0]])
        for offset in offsets:
            starts.append(centre + offset * across - reach * along)
            ends.append(centre + offset * across + reach * along)
    return structure.draw_strokes(SHAPE, np.array(starts), np.array(ends), 3.0)


def test_a_lattice_is_a_mesh_with_known_cells() -> None:
    binary = lattice(4)
    graph = structure.skeleton_graph(binary)
    values = structure.image_statistics(image(binary))

    assert graph.n_nodes == 16
    assert graph.n_cycles == 9
    assert (structure.enclosed_regions(binary, np.ones(SHAPE, dtype=bool)) > 100).sum() == 9
    # 16 free stubs around 24 stretches between crossings
    assert values["terminal_branch_share"] == pytest.approx(16 / 40)


def test_each_tree_alone_has_no_cycles_where_the_two_together_do() -> None:
    artery = comb(5)
    vein = np.rot90(
        comb(5), 2
    )  # the same comb upside down: its teeth cross the artery's spine
    far_disc = landmarks(fovea=(120.0, -300.0), disc=(120.0, -100.0))  # nothing is left out
    field = np.ones(SHAPE, dtype=bool)
    crossed = structure.VesselImage(artery | vein, field, far_disc, artery=artery, vein=vein)

    assert structure.skeleton_graph(artery | vein).n_cycles > 0
    cycles, junctions = structure.single_tree_cycles(crossed)
    assert cycles == 0
    assert junctions == 10

    # a tree that crosses itself is caught
    looped = structure.VesselImage(
        lattice(3), field, far_disc, artery=lattice(3), vein=np.zeros(SHAPE, dtype=bool)
    )
    cycles, junctions = structure.single_tree_cycles(looped)
    assert cycles == 4
    assert (
        structure.image_statistics(looped)["single_tree_cycles_per_junction"] == 4 / junctions
    )


# ----------------------------------------------------------------------------
# layout and voids
# ----------------------------------------------------------------------------
def test_eye_frame_puts_the_disc_at_positive_x_in_either_eye() -> None:
    right = landmarks()
    left = landmarks(fovea=(120.0, 209.0), disc=(110.0, 69.0))
    for marks in (right, left):
        x, y = structure.eye_frame(SHAPE, marks)
        fovea = (int(marks["fovea_row"]), int(marks["fovea_col"]))
        disc = (int(marks["disc_row"]), int(marks["disc_col"]))
        assert x[fovea] == pytest.approx(0.0) and y[fovea] == pytest.approx(0.0)
        assert x[disc] == pytest.approx(0.9975, abs=1e-3)
        assert y[disc] == pytest.approx(10.0 / marks["dfd"])
        assert y[0, 0] > y[-1, 0]


def test_a_left_eye_reads_like_its_mirror_image() -> None:
    rng = np.random.default_rng(8)
    starts = rng.uniform((20, 20), (220, 300), size=(14, 2))
    ends = starts + rng.uniform(-70, 70, size=(14, 2))
    binary = structure.draw_strokes(SHAPE, starts, ends, rng.choice([2.0, 3.0, 6.0], size=14))
    right = structure.VesselImage(binary, np.ones(SHAPE, dtype=bool), landmarks())
    mirrored = landmarks(
        fovea=(120.0, SHAPE[1] - 1 - 110.0), disc=(110.0, SHAPE[1] - 1 - 250.0)
    )
    left = structure.VesselImage(binary[:, ::-1], np.ones(SHAPE, dtype=bool), mirrored)

    assert not mirrored["disc_on_right"]
    np.testing.assert_allclose(
        structure.layout_map(left), structure.layout_map(right), atol=1e-9, equal_nan=True
    )
    first, second = structure.image_statistics(right), structure.image_statistics(left)
    for name in ("fovea_to_vessel_dfd", "fovea_to_wide_vessel_dfd", "layout_correlation"):
        assert second[name] == pytest.approx(first[name], abs=1e-9)
    assert second["vessel_area_share"] == pytest.approx(first["vessel_area_share"], rel=1e-12)
    # thinning does not treat left and right alike: centrelines differ by a pixel
    for name in ("centreline_density_per_dfd", "void_p95_dfd", "void_max_dfd"):
        assert second[name] == pytest.approx(first[name], rel=0.02)


def test_distances_from_the_fovea_by_caliber() -> None:
    marks = landmarks()
    fovea = np.array([marks["fovea_row"], marks["fovea_col"]])
    thin = structure.draw_strokes(
        SHAPE, fovea + [[-25.3, -60.0]], fovea + [[-25.3, 60.0]], 2.0
    )
    wide = structure.draw_strokes(SHAPE, fovea + [[48.2, -60.0]], fovea + [[48.2, 60.0]], 7.0)
    values = structure.image_statistics(
        structure.VesselImage(thin | wide, np.ones(SHAPE, dtype=bool), marks)
    )

    # to the nearest vessel pixel: by brute force, and where the stroke's edge is
    nearest = np.hypot(*(np.argwhere(thin | wide) - fovea).T).min()
    assert values["fovea_to_vessel_dfd"] * marks["dfd"] == pytest.approx(nearest)
    assert nearest == pytest.approx(25.3 - 1.0, abs=0.75)
    # and to the centreline of the nearest wide vessel
    assert values["fovea_to_wide_vessel_dfd"] * marks["dfd"] == pytest.approx(48.2, abs=0.75)


def test_layout_correlation_of_a_map_with_itself_and_of_no_layout() -> None:
    marks = landmarks()
    wide = structure.draw_strokes(
        SHAPE, [[40.0, 30.0], [200.0, 30.0]], [[40.0, 290.0], [200.0, 290.0]], 6.0
    )
    with_trunks = structure.VesselImage(wide, np.ones(SHAPE, dtype=bool), marks)
    own_map = structure.layout_map(with_trunks)

    assert own_map.shape == (len(structure.LAYOUT_Y_DFD), len(structure.LAYOUT_X_DFD))
    assert np.isnan(own_map).any() and np.isfinite(own_map).sum() > structure.MIN_LAYOUT_CELLS
    assert structure.map_correlation(own_map, own_map) == pytest.approx(1.0)

    thin_only = structure.VesselImage(comb(6), np.ones(SHAPE, dtype=bool), marks)
    assert not np.nansum(structure.layout_map(thin_only))
    assert (
        structure.image_statistics(thin_only, layout_reference=own_map)["layout_correlation"]
        == 0.0
    )
    assert np.isnan(structure.map_correlation(np.full_like(own_map, np.nan), own_map))


def test_wide_vessels_in_the_wedge_between_disc_and_fovea_are_found() -> None:
    marks = landmarks()
    fovea = np.array([marks["fovea_row"], marks["fovea_col"]])
    disc = np.array([marks["disc_row"], marks["disc_col"]])
    across = structure.draw_strokes(SHAPE, disc, fovea, 7.0)
    elsewhere = structure.draw_strokes(SHAPE, disc, disc + [-100.0, 0.0], 7.0)
    field = np.ones(SHAPE, dtype=bool)

    through = structure.image_statistics(structure.VesselImage(across, field, marks))
    upward = structure.image_statistics(structure.VesselImage(elsewhere, field, marks))
    assert through["papillomacular_wide_per_dfd"] > 1.0
    assert upward["papillomacular_wide_per_dfd"] == 0.0
    # a trunk that leaves the disc straight up is vertical; one towards the fovea is not
    assert upward["wide_vertical_share_at_disc"] == 1.0
    assert through["wide_vertical_share_at_disc"] == 0.0


def test_void_statistics_equal_a_brute_force_search() -> None:
    rng = np.random.default_rng(13)
    starts = rng.uniform((10, 10), (230, 310), size=(9, 2))
    ends = starts + rng.uniform(-90, 90, size=(9, 2))
    binary = structure.draw_strokes(SHAPE, starts, ends, 2.0)
    marks = landmarks(fovea=(-500.0, -500.0), disc=(-500.0, -300.0))  # no zone is left out
    field = np.zeros(SHAPE, dtype=bool)
    field[5:-5, 5:-5] = True
    values = structure.image_statistics(structure.VesselImage(binary & field, field, marks))

    skeleton = structure.centreline(binary & field)
    tissue = np.argwhere(field)
    to_vessel, _ = cKDTree(np.argwhere(skeleton)).query(tissue)
    to_edge, _ = cKDTree(np.argwhere(~field)).query(tissue)
    counted = to_vessel[to_edge > to_vessel] / marks["dfd"]
    assert values["void_median_dfd"] == pytest.approx(np.median(counted))
    assert values["void_p95_dfd"] == pytest.approx(np.percentile(counted, 95))
    assert values["void_max_dfd"] == pytest.approx(counted.max())
    assert values["void_heterogeneity"] == pytest.approx(
        np.percentile(counted, 95) / np.median(counted)
    )


def test_the_straight_cuts_of_the_frame_are_edges_of_the_field() -> None:
    """The frame of a photograph cuts its field at the first and at the last row. Tissue
    beside such a cut is no void: it is nearer to the edge of the field than to a
    vessel, as tissue at the round rim is."""
    binary = np.zeros(SHAPE, dtype=bool)
    binary[119:122, :] = True  # one vessel straight across the middle of the frame
    marks = landmarks(fovea=(-500.0, -500.0), disc=(-500.0, -300.0))  # no zone is left out
    field = np.ones(SHAPE, dtype=bool)
    field[:, :5] = field[:, -5:] = False
    values = structure.image_statistics(structure.VesselImage(binary & field, field, marks))

    skeleton = structure.centreline(binary & field)
    tissue = np.argwhere(field)
    to_vessel, _ = cKDTree(np.argwhere(skeleton)).query(tissue)
    outside = np.argwhere(~np.pad(field, 1)) - 1  # the pixels beyond the frame too
    to_edge, _ = cKDTree(outside).query(tissue)
    counted = to_vessel[to_edge > to_vessel] / marks["dfd"]
    assert values["void_max_dfd"] == pytest.approx(counted.max())
    assert values["void_median_dfd"] == pytest.approx(np.median(counted))
    # halfway between the vessel and a cut, not all the way to it
    assert values["void_max_dfd"] * marks["dfd"] == pytest.approx(60.0, abs=1.5)


def test_voids_are_read_outside_the_macula_and_the_disc() -> None:
    """The centre of the macula has no vessel in any eye: it is not a bare patch."""
    marks = landmarks()
    ring = [(60.0, 50.0), (60.0, 170.0), (180.0, 170.0), (180.0, 50.0), (60.0, 50.0)]
    lines = [((row, 0.0), (row, 319.0)) for row in (20.0, 220.0)]
    lines += [((20.0, col), (220.0, col)) for col in (230.0, 290.0)] + list(
        zip(ring, ring[1:])
    )
    starts, ends = np.array([a for a, _ in lines]), np.array([b for _, b in lines])
    binary = structure.draw_strokes(SHAPE, starts, ends, 2.0)
    values = structure.image_statistics(image(binary))

    rows, cols = np.indices(SHAPE)
    from_fovea = np.hypot(rows - marks["fovea_row"], cols - marks["fovea_col"]) / marks["dfd"]
    from_disc = np.hypot(rows - marks["disc_row"], cols - marks["disc_col"]) / marks["dfd"]
    skeleton = structure.centreline(binary)
    to_vessel, _ = cKDTree(np.argwhere(skeleton)).query(np.argwhere(np.ones(SHAPE, bool)))
    to_vessel = to_vessel.reshape(SHAPE)
    to_edge = np.minimum.reduce([rows + 1, SHAPE[0] - rows, cols + 1, SHAPE[1] - cols])
    counted = (
        (to_edge > to_vessel)
        & (from_fovea > structure.MACULA_ZONE_DFD)
        & (from_disc > structure.DISC_ZONE_DFD)
    )
    assert values["void_max_dfd"] == pytest.approx(to_vessel[counted].max() / marks["dfd"])
    # the fovea lies in the middle of the ring, 60 px from its vessels: the largest bare
    # patch of the whole frame, and not one of the voids
    at_fovea = to_vessel[int(marks["fovea_row"]), int(marks["fovea_col"])]
    assert at_fovea == pytest.approx(60.0, abs=1.5)
    assert values["void_max_dfd"] * marks["dfd"] < at_fovea - 5.0


def test_an_end_at_the_edge_of_the_field_is_not_a_free_end() -> None:
    """A vessel that the field of view cuts has no end there, at the round rim and at
    a straight cut of the frame alike."""
    field = np.ones(SHAPE, dtype=bool)
    field[:, 280:] = False
    starts = np.array([(120.0, 60.0), (60.0, 150.0), (200.0, 40.0)])
    ends = np.array([(120.0, 300.0), (-10.0, 150.0), (200.0, 140.0)])
    binary = structure.draw_strokes(SHAPE, starts, ends, 3.0) & field
    values = structure.image_statistics(structure.VesselImage(binary, field, landmarks()))
    length_dfd = structure.skeleton_graph(binary).length / landmarks()["dfd"]
    # one end each for the vessels that leave the field, two for the one inside it
    assert values["free_ends_per_dfd"] * length_dfd == pytest.approx(4.0)


def test_wide_is_wider_than_four_pixels() -> None:
    binary = np.zeros(SHAPE, dtype=bool)
    binary[100:104, 20:300] = True  # a stroke of exactly four pixels
    four = structure.image_statistics(image(binary))
    assert four["wide_share"] == 0.0 and np.isnan(four["fovea_to_wide_vessel_dfd"])
    binary[100:106, 20:300] = True
    six = structure.image_statistics(image(binary))
    assert six["wide_share"] > 0.95 and np.isfinite(six["fovea_to_wide_vessel_dfd"])


def test_a_loop_is_an_enclosed_region_of_thirty_pixels_or_more() -> None:
    binary = np.zeros(SHAPE, dtype=bool)
    for left, inside in ((40, 29), (120, 31)):  # two cells, one pixel high
        binary[99:102, left : left + inside + 2] = True
        binary[100, left + 1 : left + inside + 1] = False
    areas = structure.enclosed_regions(binary, np.ones(SHAPE, dtype=bool))
    assert sorted(areas.tolist()) == [29.0, 31.0]
    values = structure.image_statistics(image(binary))
    field_dfd2 = binary.size / landmarks()["dfd"] ** 2
    assert structure.MIN_LOOP_PX == 30
    assert values["loops_per_dfd2"] * field_dfd2 == pytest.approx(1.0)


def test_the_layout_map_has_superior_up_and_the_disc_at_positive_x() -> None:
    """A wide vessel above the fovea of a left eye, on the side of its disc."""
    marks = landmarks(fovea=(120.0, 200.0), disc=(110.0, 80.0))  # the disc on the left
    assert not marks["disc_on_right"]
    binary = structure.draw_strokes(
        SHAPE, np.array([(60.0, 100.0)]), np.array([(60.0, 180.0)]), 8.0
    )
    layout = structure.layout_map(
        structure.VesselImage(binary, np.ones(SHAPE, dtype=bool), marks)
    )
    x, y = np.meshgrid(structure.LAYOUT_X_DFD, structure.LAYOUT_Y_DFD)
    assert layout.shape == x.shape
    dense = np.nan_to_num(layout) > 0.05
    assert dense.any()
    # 60 px above the fovea and 20 to 100 px towards the disc: superior, at positive x
    assert (y[dense] > 0.2).all() and (x[dense] > 0.0).all()


def test_trunk_calibers_fall_with_distance_from_the_disc_where_the_vessel_tapers() -> None:
    marks = landmarks(fovea=(120.0, 200.0), disc=(120.0, 300.0))
    xs = np.arange(300.0, 60.0, -10.0)
    widths = np.interp(xs[:-1], [60.0, 300.0], [3.0, 9.0])
    starts = np.column_stack([np.full(len(xs) - 1, 120.3), xs[:-1]])
    ends = np.column_stack([np.full(len(xs) - 1, 120.3), xs[1:]])
    binary = structure.draw_strokes(SHAPE, starts, ends, widths)
    values = structure.image_statistics(
        structure.VesselImage(binary, np.ones(SHAPE, dtype=bool), marks)
    )
    profile = [
        values[f"trunk_caliber_um_{low}_{high}dfd"]
        for low, high in structure.TRUNK_ANNULI_DFD
    ]
    assert profile == sorted(profile, reverse=True)
    # the widest of each ring is at its near edge: 8.5 px at 0.2 DFD, 5.25 px at 1.5 DFD
    um = observation.UM_PER_WORKING_PX
    assert profile[0] == pytest.approx(8.5 * um, abs=1.05 * um)
    assert profile[-1] == pytest.approx(5.25 * um, abs=1.05 * um)
    assert profile[0] - profile[-1] > 1.5 * um


# ----------------------------------------------------------------------------
# the reference and the z-table
# ----------------------------------------------------------------------------
def test_the_packaged_reference_holds_every_statistic_of_the_fifteen_eyes() -> None:
    real = structure.reference()
    summary = real.summary()

    assert real.frames == observation.frames()
    assert list(real.values.columns) == list(structure.STATISTICS)
    assert set(real.layout_maps) == set(real.frames)
    assert not real.values.isna().any().any()
    np.testing.assert_allclose(summary["sd"], real.values.to_numpy().std(axis=0, ddof=1))
    np.testing.assert_allclose(summary["mean"], real.values.to_numpy().mean(axis=0))
    assert (summary["n"] == 15).all()
    assert {statistic.group for statistic in structure.STATISTICS.values()} == set(
        structure.GROUPS
    )
    # known facts of the real masks, as a guard against a reference of something else
    assert summary.loc["vessel_area_share", "mean"] == pytest.approx(0.107, abs=0.005)
    assert summary.loc["terminal_branch_share", "mean"] == pytest.approx(0.445, abs=0.01)
    assert summary.loc["fovea_to_vessel_dfd", "min"] > 0.07


def test_z_table_places_an_image_against_the_real_eyes() -> None:
    real = structure.reference()
    summary = real.summary()
    values = summary["mean"].to_dict()
    values["vessel_area_share"] = (
        summary.loc["vessel_area_share", "max"] + 2.0 * summary.loc["vessel_area_share", "sd"]
    )
    values["fovea_to_vessel_dfd"] = 0.0
    values["wide_turning_deg"] = float("nan")
    table = structure.z_table(values)

    assert list(table.index) == list(structure.STATISTICS)
    assert table.loc["caliber_p90_um", "z"] == pytest.approx(0.0)
    assert table.loc["vessel_area_share", "outside_by_sd"] == pytest.approx(2.0)
    assert table.loc["fovea_to_vessel_dfd", "outside_by_sd"] < -3.0
    assert not table.loc["vessel_area_share", "in_real_range"]
    assert table.loc["wide_turning_deg", "in_real_range"]
    assert np.isnan(table.loc["wide_turning_deg", "z"])
    assert int((~table["in_real_range"]).sum()) == 2


def test_a_value_on_the_edge_of_the_real_range_is_inside() -> None:
    assert structure.beyond_range(124.80000000000001, 93.0, 124.8) == 0.0
    assert structure.beyond_range(92.99999999999999, 93.0, 124.8) == 0.0
    assert structure.beyond_range(130.0, 93.0, 124.8) == pytest.approx(5.2)
    assert structure.beyond_range(90.0, 93.0, 124.8) == pytest.approx(-3.0)
    assert structure.beyond_range(float("nan"), 93.0, 124.8) == 0.0

    # an eye is inside the range it helps to span, also when its values are computed
    # again and differ in the last digit; quantised statistics sit exactly on the ends
    real = structure.reference()
    last_digit = 4.0 * np.finfo(float).eps
    for factor in (1.0 - last_digit, 1.0 + last_digit):
        for frame in real.frames:
            table = structure.z_table((real.values.loc[frame] * factor).to_dict())
            assert table["in_real_range"].all(), frame
            assert (table["outside_by_sd"] == 0.0).all(), frame


def test_a_reference_without_one_eye_is_what_that_eye_is_held_against() -> None:
    real = structure.reference()
    others = real.without("07_h")

    assert "07_h" not in others.frames and len(others.frames) == 14
    assert "07_h" not in others.layout_maps
    stack = np.array([real.layout_maps[frame] for frame in others.frames])
    with np.errstate(invalid="ignore"):
        expected = np.nanmean(stack, axis=0)
    np.testing.assert_allclose(real.mean_layout_map(without="07_h"), expected, equal_nan=True)
    with pytest.raises(ValueError, match="not in the reference"):
        real.without("16_h")


def test_a_reference_survives_being_written_and_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    real = structure.reference()
    path = tmp_path / "reference.json"
    structure.write_reference(real, path)
    monkeypatch.setattr(structure, "REFERENCE_PATH", path)
    structure._packaged_reference.cache_clear()
    try:
        again = structure.reference()
        pd.testing.assert_frame_equal(again.values, real.values, check_exact=True)
        for frame in real.frames:
            np.testing.assert_array_equal(again.layout_maps[frame], real.layout_maps[frame])
    finally:
        structure._packaged_reference.cache_clear()


# ----------------------------------------------------------------------------
# negative controls
# ----------------------------------------------------------------------------
def assert_rejected(
    name: str, control: structure.VesselImage, against: structure.Reference
) -> None:
    """The control falls clearly outside the real eyes on every statistic named for it,
    on the side named for it."""
    table = structure.z_table(
        structure.image_statistics(control, against.mean_layout_map()), against
    )
    for statistic, side in structure.CONTROLS[name].rejected_by.items():
        outside = table.loc[statistic, "outside_by_sd"]
        signed = -outside if side == "low" else outside
        assert signed > CLEARLY_OUTSIDE_SD, (
            f"{name} is not rejected by {statistic}: {table.loc[statistic, 'value']:.3g} "
            f"against {table.loc[statistic, 'real_min']:.3g} to "
            f"{table.loc[statistic, 'real_max']:.3g}"
        )


@pytest.fixture(scope="module")
def eye() -> pd.DataFrame:
    return network.generate(11)


@pytest.fixture(scope="module")
def rendered(eye: pd.DataFrame) -> structure.VesselImage:
    return structure.rendered_image(eye, frame="07_h", seed=0, field="analytic")


def test_controls_name_statistics_and_sides() -> None:
    assert set(structure.CONTROLS) == {
        "chords",
        "lattice",
        "sticks",
        "foveal_trunk",
        "dashed",
    }
    for control in structure.CONTROLS.values():
        assert control.rejected_by
        assert set(control.rejected_by) <= set(structure.STATISTICS)
        assert set(control.rejected_by.values()) <= {"low", "high"}


@pytest.mark.parametrize("name", ["chords", "lattice", "sticks", "foveal_trunk", "dashed"])
def test_a_control_on_a_rendered_eye_is_rejected(
    name: str, eye: pd.DataFrame, rendered: structure.VesselImage
) -> None:
    rng = np.random.default_rng(2)
    if name == "dashed":
        control = structure.rendered_image(
            structure.dashed_network(eye), frame="07_h", seed=0, field="analytic"
        )
    else:
        builders = {
            "chords": lambda: structure.chords_control(rendered, rng),
            "lattice": lambda: structure.lattice_control(rendered),
            "sticks": lambda: structure.sticks_control(rendered, rng),
            "foveal_trunk": lambda: structure.foveal_trunk_control(rendered),
        }
        control = builders[name]()
    assert_rejected(name, control, structure.reference())


def test_density_matched_controls_do_match_the_density_of_real_eyes(
    rendered: structure.VesselImage,
) -> None:
    rng = np.random.default_rng(4)
    summary = structure.reference().summary().loc["centreline_density_per_dfd"]
    for control in (
        structure.chords_control(rendered, rng),
        structure.lattice_control(rendered),
        structure.sticks_control(rendered, rng),
    ):
        density = structure.image_statistics(control)["centreline_density_per_dfd"]
        # the controls are not rejected for having too much or too little vessel
        assert summary["min"] - summary["sd"] < density < summary["max"] + summary["sd"]


def test_every_real_eye_left_out_falls_inside_where_the_controls_fall_outside() -> None:
    real = structure.reference()
    named = {
        (statistic, side)
        for control in structure.CONTROLS.values()
        for statistic, side in control.rejected_by.items()
    }
    outside_counts = []
    for frame in real.frames:
        table = structure.z_table(real.values.loc[frame].to_dict(), real.without(frame))
        outside_counts.append(int((~table["in_real_range"]).sum()))
        for statistic, side in named:
            outside = table.loc[statistic, "outside_by_sd"]
            signed = -outside if side == "low" else outside
            assert signed < INSIDE_SD, f"{frame} is outside on {statistic} ({side})"
    # an eye is outside the range of 14 others on a few statistics by chance alone
    # (2 in 15 for each), never on most of them
    assert np.mean(outside_counts) < 0.2 * len(structure.STATISTICS)
    assert max(outside_counts) < 0.4 * len(structure.STATISTICS)


def test_a_dashed_network_is_its_vessels_in_pieces() -> None:
    n = 101
    vessel = pd.DataFrame(
        {
            "x": np.linspace(-5.0, 5.0, n),
            "y": 0.0,
            "z": 0.0,
            "parent": np.arange(n) - 1,
            "radius": 0.03,
            "vtype": 1,
        }
    )
    vessel.attrs["anat"] = {"disc": [4.7, 0.5], "disc_radius": 0.85, "fovea": [0.0, 0.0]}
    dash, gap = 0.5731, 0.4477  # no node falls on the end of a dash
    dashed = structure.dashed_network(vessel, dash_mm=dash, gap_mm=gap)

    assert dashed.attrs == vessel.attrs
    assert list(dashed.columns) == list(vessel.columns)
    cut = dashed["parent"].to_numpy()[1:] < 0
    # a segment is cut when the node it leads to lies in a gap, by distance from the root
    expected = np.array([(0.1 * k) % (dash + gap) >= dash for k in range(1, n)])
    assert np.array_equal(cut, expected)
    assert cut.mean() == pytest.approx(gap / (dash + gap), abs=0.03)
    pieces = int((~cut[1:] & cut[:-1]).sum()) + int(not cut[0])
    assert pieces == 10
    assert vessel["parent"].iloc[7] == 6  # the table handed over is left alone


# ----------------------------------------------------------------------------
# with the HRF masks
# ----------------------------------------------------------------------------
def cached_real_image(frame: str) -> structure.VesselImage:
    """A real mask in the field of view under which the packaged reference was derived."""
    try:
        return structure.real_image(frame, download=False, field=structure.reference().field)
    except reference_data.ReferenceDataUnavailable as error:
        pytest.skip(f"not cached: {error}")


@pytest.mark.parametrize("frame", ["03_h", "12_h"])
def test_the_packaged_reference_is_what_the_masks_give(frame: str) -> None:
    real = structure.reference()
    measured = cached_real_image(frame)
    values = structure.image_statistics(measured, real.mean_layout_map(without=frame))

    for name in structure.STATISTICS:
        assert values[name] == pytest.approx(
            real.values.loc[frame, name], rel=1e-9, abs=1e-12
        ), name
    np.testing.assert_allclose(
        structure.layout_map(measured), real.layout_maps[frame], atol=1e-4, equal_nan=True
    )
    # measured again, the eye is still inside the range of the reference it is part of
    assert structure.z_table(values)["in_real_range"].all()


REAL_FRAME = "07_h"


@pytest.fixture(scope="module")
def real_controls() -> Dict[str, structure.VesselImage]:
    return structure.control_images(cached_real_image(REAL_FRAME), np.random.default_rng(6))


@pytest.mark.parametrize("name", ["chords", "lattice", "sticks", "foveal_trunk"])
def test_a_control_on_a_real_eye_is_rejected(
    name: str, real_controls: Dict[str, structure.VesselImage]
) -> None:
    # against the other 14 eyes: the eye the control is built on is held out
    assert_rejected(name, real_controls[name], structure.reference().without(REAL_FRAME))


def test_a_real_image_carries_its_labels_and_landmarks() -> None:
    real = cached_real_image("02_h")

    assert real.binary.shape == observation.WORKING_SHAPE
    assert not (real.binary & ~real.fov).any()
    assert real.artery is not None and real.vein is not None
    assert not ((real.artery | real.vein) & ~real.binary).any()
    assert not real.landmarks["disc_on_right"]
    cycles, junctions = structure.single_tree_cycles(real)
    assert junctions > 100 and cycles <= 0.05 * junctions
