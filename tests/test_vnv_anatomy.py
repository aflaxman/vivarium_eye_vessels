"""The anatomy scorecard on trees with known answers, and against the labels it mirrors.

The networks here are built by hand (a fork with chosen angles and calibers, a comb with
chosen spacing, trees that cross a chosen number of times, trunks around a disc), so
every expected number follows from the construction and none depends on the growth
engine. Each tree can also be drawn as an expert label; the label measurements, from
which the targets come, must then read what the network measurements read. Nothing is
downloaded: what needs the HRF labels is skipped when they are not cached.
"""

from pathlib import Path
from typing import List, Sequence, Tuple

import numpy as np
import pandas as pd
import pytest
from scipy import ndimage

from vivarium_eye_vessels.retina import ARTERY, VEIN
from vivarium_eye_vessels.vnv import anatomy, observation, reference_data, structure

DISC = np.array([4.7, 0.5])  # mm, in the frame of the eye
DFD = float(np.hypot(*DISC))
EVERYWHERE = anatomy.Field(
    centre=(0.0, 0.0), radius=3.0, bottom=3.0, top=3.0
)  # 14 mm each way
UM, MM = anatomy.UM_PER_PX, anatomy.MM_PER_PX
THRESHOLD = anatomy.visibility_threshold_um()


def polar(origin: Sequence[float], angle_deg: float, length: float) -> np.ndarray:
    """The point ``length`` mm from ``origin`` in the direction ``angle_deg``."""
    angle = np.radians(angle_deg)
    return np.asarray(origin, dtype=float) + length * np.array([np.cos(angle), np.sin(angle)])


class Tree:
    """A node table built from vessels given as polylines (mm, frame of the eye)."""

    def __init__(self) -> None:
        self.xy: List[np.ndarray] = []
        self.parent: List[int] = []
        self.diameter: List[float] = []
        self.vtype: List[int] = []
        self.link: List[int] = []
        self.strokes: List[Tuple[np.ndarray, float, int]] = []

    def _add(self, point: np.ndarray, parent: int, diameter_um: float, vtype: int) -> int:
        self.xy.append(np.asarray(point, dtype=float))
        self.parent.append(parent)
        self.diameter.append(diameter_um)
        self.vtype.append(vtype)
        self.link.append(-1)
        return len(self.xy) - 1

    def vessel(
        self,
        start: int | Sequence[float],
        path: Sequence[Sequence[float]],
        diameter_um: float,
        vtype: int = ARTERY,
        spacing: float = 0.05,
    ) -> int:
        """A vessel of one caliber from ``start`` (a node, or a point that becomes a
        root) through the points of ``path``; returns its last node."""
        if isinstance(start, (int, np.integer)):
            node = int(start)
        else:
            node = self._add(np.asarray(start, dtype=float), -1, diameter_um, vtype)
        points = np.vstack([self.xy[node], np.asarray(path, dtype=float)])
        for first, second in zip(points[:-1], points[1:]):
            pieces = max(int(np.ceil(np.hypot(*(second - first)) / spacing)), 1)
            for k in range(1, pieces + 1):
                node = self._add(
                    first + (second - first) * k / pieces, node, diameter_um, vtype
                )
        self.strokes.append((points, diameter_um, vtype))
        return node

    def nodes(self, disc: Sequence[float] = DISC) -> pd.DataFrame:
        xy = np.array(self.xy)
        table = pd.DataFrame(
            {
                "x": xy[:, 0],
                "y": xy[:, 1],
                "z": 0.0,
                "parent": self.parent,
                "radius": np.array(self.diameter) / 2000.0,
                "vtype": self.vtype,
                "layer": 0,
                "link": self.link,
            }
        )
        table.attrs["anat"] = {"disc": list(disc), "disc_radius": 0.9, "fovea": [0.0, 0.0]}
        return table

    def drawn(
        self,
        left: float = -1.0,
        right: float = 9.6,
        bottom: float = -4.5,
        top: float = 5.5,
        disc: Sequence[float] = DISC,
        field: anatomy.Field | None = None,
        unassigned: Sequence[int] = (),
        patches: Sequence[Tuple[Sequence[float], float]] = (),
    ) -> anatomy.Labels:
        """The tree as an expert would label it: every vessel above the visibility
        threshold as a stroke of its label width, a pixel being label when its centre
        lies within the stroke. The canvas spans ``left`` to ``right`` and ``bottom``
        to ``top`` (mm); ``field`` is the camera's field of view on it (default: all).

        The vessels numbered in ``unassigned``, in the order in which they were added,
        are left without a kind, as are all strokes within each of ``patches`` (centre
        and radius in mm): they are in the artery label and in the vein label, as the
        third colour of a real label is."""
        shape = (int(round((top - bottom) / MM)), int(round((right - left) / MM)))
        fovea = (-left / MM, top / MM)
        fov = np.ones(shape, dtype=bool)
        if field is not None:
            rows, cols = np.indices(shape)
            eye = np.stack([(cols - fovea[0]) * MM, (fovea[1] - rows) * MM], axis=-1)
            fov = field.contains(eye.reshape(-1, 2) / DFD).reshape(shape)
        images = {}
        for vessel_type in (ARTERY, VEIN):
            starts, ends, widths = [], [], []
            for number, (points, diameter, vtype) in enumerate(self.strokes):
                of_type = vtype == vessel_type or number in unassigned
                if not of_type or diameter < THRESHOLD:
                    continue
                pixels = np.column_stack(
                    [fovea[1] - points[:, 1] / MM, fovea[0] + points[:, 0] / MM]
                )
                starts.extend(pixels[:-1])
                ends.extend(pixels[1:])
                widths.extend(
                    [float(anatomy.label_width_um(diameter)) / UM] * (len(pixels) - 1)
                )
            images[vessel_type] = (
                structure.draw_strokes(
                    shape, np.array(starts), np.array(ends), np.array(widths), 1
                )
                if starts
                else np.zeros(shape, dtype=bool)
            )
        rows, cols = np.indices(shape)
        for centre, radius in patches:
            within = (
                np.hypot(
                    cols - (fovea[0] + centre[0] / MM), rows - (fovea[1] - centre[1] / MM)
                )
                <= radius / MM
            )
            patch = (images[ARTERY] | images[VEIN]) & within
            images[ARTERY], images[VEIN] = images[ARTERY] | patch, images[VEIN] | patch
        return anatomy.Labels(
            vessel=(images[ARTERY] | images[VEIN]) & fov,
            artery=images[ARTERY] & fov,
            vein=images[VEIN] & fov,
            fov=fov,
            fovea=fovea,
            disc=(fovea[0] + disc[0] / MM, fovea[1] - disc[1] / MM),
            disc_diameter=1.8 / MM,
            disc_on_right=True,
        )


def card_of(tree: Tree) -> dict:
    return anatomy.anatomy_card(tree.nodes(), field=EVERYWHERE)


# ----------------------------------------------------------------------------
# what counts as labelled, and how wide
# ----------------------------------------------------------------------------
def test_visibility_and_label_width_are_the_observation_models_own(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calibers = np.array([10.0, 22.0, 25.0, 30.0, 40.0, 120.0])
    np.testing.assert_allclose(
        anatomy.label_width_um(calibers), observation.drawn_width_um(calibers)
    )
    assert anatomy.visibility_threshold_um() == observation.physical_params()["d50_um"]
    assert 20.0 < anatomy.visibility_threshold_um() < 26.0
    # thin vessels are drawn narrower than they are, wide ones as they are
    assert anatomy.label_width_um(28.0) < 28.0
    assert anatomy.label_width_um(90.0) == pytest.approx(90.0)

    # nothing is copied from the model: change it and the scorecard follows
    monkeypatch.setitem(observation.PARAMS, "d50_px", 6.0)
    assert anatomy.visibility_threshold_um() == pytest.approx(6.0 * UM)
    tree = Tree()
    tree.vessel(DISC, [polar(DISC, 100.0, 3.0)], 30.0)
    assert card_of(tree)["disc_circle_arteries_all"] == 0


def test_only_vessels_an_expert_would_follow_are_counted() -> None:
    tree = Tree()
    tree.vessel(DISC, [polar(DISC, 90.0, 3.0)], 100.0)
    tree.vessel(DISC, [polar(DISC, 120.0, 3.0)], THRESHOLD + 1.0)
    tree.vessel(DISC, [polar(DISC, 150.0, 3.0)], THRESHOLD - 1.0)
    # a vessel that is lost before the circle is not picked up again beyond it
    neck = tree.vessel(DISC, [polar(DISC, 240.0, 0.8)], 80.0)
    neck = tree.vessel(neck, [polar(DISC, 240.0, 1.2)], THRESHOLD - 3.0)
    tree.vessel(neck, [polar(DISC, 240.0, 3.0)], 80.0)
    nodes = tree.nodes()
    deeper = nodes.copy()
    deeper["layer"] = np.where(np.arange(len(nodes)) < 61, 1, 0)  # the first vessel dives

    assert anatomy.read_network(nodes).labelled.sum() == 60 + 60 + 16
    assert card_of(tree)["disc_circle_arteries_all"] == 2
    assert anatomy.anatomy_card(deeper, field=EVERYWHERE)["disc_circle_arteries_all"] == 1


def test_caliber_classes_go_by_label_width() -> None:
    edge = anatomy.WIDTH_CLASSES_PX[0] * UM  # 31.2 um
    below, above = 31.6, 32.6  # true calibers on either side of the class by label width
    assert below > edge and anatomy.label_width_um(below) < edge < anatomy.label_width_um(
        above
    )
    tree = Tree()
    tree.vessel(DISC, [polar(DISC, 80.0, 3.0)], below)
    tree.vessel(DISC, [polar(DISC, 100.0, 3.0)], above)
    card = card_of(tree)

    assert card["disc_circle_arteries_all"] == 2
    assert card[f"disc_circle_arteries_{anatomy.class_name(6.0)}"] == 1
    assert anatomy.class_name(6.0) == "gt31um"
    assert card["widest_artery_um"] == pytest.approx(float(anatomy.label_width_um(above)))


def test_a_left_eye_reads_like_the_right_eye_it_mirrors() -> None:
    tree = Tree()
    trunk = tree.vessel(DISC, [polar(DISC, 140.0, 2.5)], 100.0, VEIN)
    tree.vessel(trunk, [polar(tree.xy[trunk], 150.0, 2.0)], 80.0, VEIN)
    tree.vessel(trunk, [polar(tree.xy[trunk], 80.0, 2.0)], 40.0, VEIN)
    right = tree.nodes()
    left = right.copy()
    left["x"] = -left["x"]
    left.attrs["anat"] = {
        "disc": [-DISC[0], DISC[1]],
        "disc_radius": 0.9,
        "fovea": [0.0, 0.0],
    }
    shifted = right.copy()
    shifted["x"], shifted["y"] = shifted["x"] + 1.0, shifted["y"] - 2.0
    shifted.attrs["anat"] = {
        "disc": list(DISC + (1.0, -2.0)),
        "disc_radius": 0.9,
        "fovea": [1.0, -2.0],
    }

    expected = anatomy.anatomy_card(right)
    for table in (left, shifted):
        card = anatomy.anatomy_card(table)
        for name, value in expected.items():
            assert card[name] == pytest.approx(value, nan_ok=True), name


def test_standard_field_is_the_mean_field_of_the_photographs() -> None:
    field = anatomy.standard_field()
    one = anatomy.frame_field("07_h")
    info = observation.frame_info("07_h")
    dfd_px = np.hypot(info["disc_cx"] - info["fovea_x"], info["disc_cy"] - info["fovea_y"])

    assert one.radius == pytest.approx(info["fov_diameter"] / 2 / dfd_px)
    assert one.top + one.bottom == pytest.approx(observation.NATIVE_SHAPE[0] / dfd_px)
    assert field.radius == pytest.approx(1.79, abs=0.02)
    assert (field.top, field.bottom) == pytest.approx((1.36, 1.21), abs=0.02)
    inside = field.contains(np.array([[0.0, 0.0], [0.99, 0.15], [0.0, 1.5], [-1.9, 0.0]]))
    assert inside.tolist() == [True, True, False, False]


# ----------------------------------------------------------------------------
# trunks around the disc
# ----------------------------------------------------------------------------
def trunks(order: Sequence[int], calibers: Sequence[float]) -> Tree:
    """Straight trunks from the disc at equal angles: their types and calibers in order
    around it."""
    tree = Tree()
    for k, (vtype, caliber) in enumerate(zip(order, calibers)):
        tree.vessel(DISC, [polar(DISC, 15.0 + 360.0 * k / len(order), 3.0)], caliber, vtype)
    return tree


def test_vessels_crossing_the_circle_around_the_disc() -> None:
    order = [ARTERY, VEIN, ARTERY, VEIN, ARTERY, VEIN, ARTERY, VEIN]
    calibers = [120.0, 150.0, 90.0, 110.0, 60.0, 70.0, 35.0, 28.0]
    card = card_of(trunks(order, calibers))

    assert card["disc_circle_arteries_all"] == 4
    assert card["disc_circle_arteries_gt31um"] == 4
    assert card["disc_circle_arteries_gt52um"] == 3
    assert card["disc_circle_arteries_gt78um"] == 2
    assert card["disc_circle_veins_all"] == 4
    assert card["disc_circle_veins_gt31um"] == 3  # 28 um is drawn 24 um wide
    assert card["disc_circle_veins_gt52um"] == 3
    assert card["disc_circle_veins_gt78um"] == 2
    assert card["widest_artery_um"] == pytest.approx(120.0)
    assert card["widest_vein_um"] == pytest.approx(150.0)
    assert card["crae_um"] == pytest.approx(
        anatomy.knudtson_equivalent([120, 90, 60, 35], ARTERY)
    )
    assert card["crve_um"] == pytest.approx(
        anatomy.knudtson_equivalent([150, 110, 70, float(anatomy.label_width_um(28.0))], VEIN)
    )
    assert card["avr"] == pytest.approx(card["crae_um"] / card["crve_um"])
    # the six trunks wider than 52 um alternate all the way round
    assert card["disc_circle_alternation"] == 1.0


def test_alternation_of_trunks_that_come_in_groups() -> None:
    grouped = trunks([ARTERY] * 3 + [VEIN] * 3, [100.0] * 6)
    random_like = trunks([ARTERY, ARTERY, VEIN, ARTERY, VEIN, VEIN], [100.0] * 6)

    assert card_of(grouped)["disc_circle_alternation"] == pytest.approx(2 / 6)
    assert card_of(random_like)["disc_circle_alternation"] == pytest.approx(4 / 6)
    assert np.isnan(
        card_of(trunks([ARTERY, VEIN, ARTERY], [100.0] * 3))["disc_circle_alternation"]
    )


def test_vessels_that_overlap_on_the_circle_are_one_as_in_a_label() -> None:
    # two veins of 60 and 90 um leave the disc 2 degrees apart: 66 um on the circle
    tree = trunks([ARTERY, VEIN, ARTERY, VEIN], [100.0, 120.0, 100.0, 120.0])
    tree.vessel(DISC, [polar(DISC, 200.0, 3.0)], 90.0, VEIN)
    tree.vessel(DISC, [polar(DISC, 202.0, 3.0)], 60.0, VEIN)
    card = card_of(tree)
    assert card["disc_circle_veins_all"] == 3
    assert card["disc_circle_veins_gt78um"] == 3

    # five degrees apart they are 165 um apart: two vessels
    apart = trunks([ARTERY, VEIN, ARTERY, VEIN], [100.0, 120.0, 100.0, 120.0])
    apart.vessel(DISC, [polar(DISC, 200.0, 3.0)], 90.0, VEIN)
    apart.vessel(DISC, [polar(DISC, 205.0, 3.0)], 60.0, VEIN)
    assert card_of(apart)["disc_circle_veins_all"] == 4

    position, width = anatomy.overlapping_as_one(
        np.array([10.0, 500.0, 40.0, 990.0]),
        np.array([50.0, 80.0, 30.0, 60.0]),
        period=1000.0,
    )
    # 10 and 40 overlap, and 990 overlaps 10 across the seam of the closed curve
    assert position.tolist() == [990.0, 500.0] and width.tolist() == [60.0, 80.0]


def test_the_central_equivalent_pairs_the_widest_with_the_narrowest() -> None:
    assert anatomy.knudtson_equivalent([100.0, 50.0], ARTERY) == pytest.approx(
        0.88 * np.hypot(100.0, 50.0)
    )
    # six equal vessels: three pairs, then a pair and the one left over, then the last pair
    pair = 0.95 * np.sqrt(2.0)
    assert anatomy.knudtson_equivalent([80.0] * 6, VEIN) == pytest.approx(
        80.0 * 0.95 * np.hypot(pair * pair, pair)
    )
    # only the six widest count
    assert anatomy.knudtson_equivalent([80.0] * 6 + [30.0, 20.0], VEIN) == pytest.approx(
        anatomy.knudtson_equivalent([80.0] * 6, VEIN)
    )
    assert anatomy.knudtson_equivalent([70.0], ARTERY) == 70.0
    assert np.isnan(anatomy.knudtson_equivalent([], ARTERY))


# ----------------------------------------------------------------------------
# junctions and runs
# ----------------------------------------------------------------------------
def fork(
    heading: float = 150.0,
    calibers: Tuple[float, float, float] = (100.0, 80.0, 40.0),
    deviations: Tuple[float, float] = (-10.0, 60.0),
    vtype: int = ARTERY,
    tree: Tree | None = None,
) -> Tree:
    """A trunk from the disc that divides 2.5 mm out: the larger daughter leaves the
    parent's course by ``deviations[0]`` degrees and the smaller by ``deviations[1]``."""
    tree = Tree() if tree is None else tree
    junction = tree.vessel(DISC, [polar(DISC, heading, 2.5)], calibers[0], vtype)
    for caliber, deviation in zip(calibers[1:], deviations):
        tree.vessel(
            junction, [polar(tree.xy[junction], heading + deviation, 2.0)], caliber, vtype
        )
    return tree


def junctions_of(tree: Tree) -> pd.DataFrame:
    network = anatomy.read_network(tree.nodes(), EVERYWHERE)
    runs, junctions = anatomy.network_runs(network)
    return anatomy.junction_table(runs, junctions, network.disc)


def test_a_fork_with_known_angles_and_asymmetry() -> None:
    rows = junctions_of(fork())

    assert len(rows) == 1
    row = rows.iloc[0]
    assert (row["x"], row["y"]) == pytest.approx(tuple(polar(DISC, 150.0, 2.5)))
    assert (row["parent_um"], row["larger_um"], row["smaller_um"]) == pytest.approx(
        (100.0, 80.0, 40.0)
    )
    assert row["asymmetry"] == pytest.approx(0.5)
    assert row["area_ratio"] == pytest.approx((80.0**2 + 40.0**2) / 100.0**2)
    assert row["angle_deg"] == pytest.approx(70.0)
    assert row["larger_deviation_deg"] == pytest.approx(10.0)
    assert row["smaller_deviation_deg"] == pytest.approx(60.0)
    assert row["vtype"] == ARTERY
    assert row["exponent"] == pytest.approx(anatomy.junction_exponent(100.0, 80.0, 40.0))


def test_the_asymmetry_of_a_thin_fork_is_that_of_its_labels() -> None:
    rows = junctions_of(fork(calibers=(60.0, 50.0, 26.0)))

    # 26 um is drawn 21 um wide: the label ratio is not the ratio of the calibers
    assert rows.iloc[0]["smaller_um"] == pytest.approx(float(anatomy.label_width_um(26.0)))
    assert rows.iloc[0]["asymmetry"] == pytest.approx(
        float(anatomy.label_width_um(26.0)) / 50.0
    )
    assert rows.iloc[0]["asymmetry"] < 26.0 / 50.0


def test_a_junction_whose_parent_cannot_be_told_is_left_out() -> None:
    # all three branches too short to read a direction from
    stub = Tree()
    junction = stub.vessel(DISC, [polar(DISC, 150.0, 2.5)], 100.0)
    stub.vessel(junction, [polar(stub.xy[junction], 140.0, 0.1)], 80.0)
    stub.vessel(junction, [polar(stub.xy[junction], 210.0, 2.0)], 40.0)
    assert len(junctions_of(stub)) == 0

    # the branch towards the disc is much the narrowest: which one is the parent?
    odd = fork(calibers=(40.0, 100.0, 90.0))
    assert len(junctions_of(odd)) == 0


def test_junction_exponents() -> None:
    murray = 2.0 ** (-1.0 / 3.0)
    assert anatomy.junction_exponent(1.0, murray, murray) == pytest.approx(3.0)
    assert anatomy.junction_exponent(1.0, np.sqrt(0.5), np.sqrt(0.5)) == pytest.approx(2.0)
    parent = (80.0**2.5 + 40.0**2.5) ** (1 / 2.5)
    assert anatomy.junction_exponent(parent, 80.0, 40.0) == pytest.approx(2.5)
    assert anatomy.junction_exponent(100.0, 100.0, 30.0) == float("inf")
    assert np.isnan(anatomy.junction_exponent(100.0, 0.0, 30.0))


def comb(
    teeth: int = 7, pitch: float = 0.8, tooth_um: float = 40.0, vtype: int = VEIN
) -> Tree:
    """A straight trunk of 100 um from the disc with side branches every ``pitch`` mm,
    leaving at 70 degrees to alternate sides."""
    tree = Tree()
    heading = 160.0
    node = tree.vessel(DISC, [polar(DISC, heading, 1.6)], 100.0, vtype)
    for k in range(teeth):
        side = 70.0 if k % 2 == 0 else -70.0
        tree.vessel(node, [polar(tree.xy[node], heading + side, 1.5)], tooth_um, vtype)
        node = tree.vessel(node, [polar(tree.xy[node], heading, pitch)], 100.0, vtype)
    return tree


def test_a_comb_with_known_spacing() -> None:
    card = card_of(comb(teeth=7, pitch=0.8))

    assert card["junctions_measured"] == 7
    assert card["run_between_junctions_dfd"] * DFD == pytest.approx(0.8)
    assert card["asymmetry_parent_gt78um"] == pytest.approx(0.4)
    assert card["junction_area_ratio"] == pytest.approx(1.0 + 0.4**2)
    assert card["bifurcation_angle_deg"] == pytest.approx(70.0)
    assert card["side_branch_main_deviation_deg"] == pytest.approx(0.0, abs=1e-4)
    assert card["side_branch_deviation_deg"] == pytest.approx(70.0)
    # the junctions of a trunk of constant caliber have no exponent, and veins no artery's
    assert card["junction_exponent_vein"] == float("inf")
    assert np.isnan(card["junction_exponent_artery"])
    assert np.isnan(card["asymmetry_parent_52_78um"])


def test_a_twig_shorter_than_a_spur_does_not_divide_a_run() -> None:
    tree = comb(teeth=7, pitch=0.8)
    spur_mm = 0.8 * anatomy.SPUR_PX * MM
    with_spurs = comb(teeth=7, pitch=0.8)
    network = anatomy.read_network(with_spurs.nodes(), EVERYWHERE)
    midway = [k for k in range(len(network.xy)) if network.diameter_um[k] == 100.0][40::40][
        :5
    ]
    for node in midway:
        with_spurs.vessel(node, [with_spurs.xy[node] + (0.0, spur_mm)], 30.0, VEIN)

    assert len(with_spurs.xy) > len(tree.xy)
    expected, card = card_of(tree), card_of(with_spurs)
    for name in (
        "junctions_measured",
        "run_between_junctions_dfd",
        "asymmetry_parent_gt78um",
    ):
        assert card[name] == pytest.approx(expected[name]), name


def test_too_few_junctions_give_no_median() -> None:
    card = card_of(comb(teeth=anatomy.MIN_JUNCTIONS - 1))

    assert card["junctions_measured"] == anatomy.MIN_JUNCTIONS - 1
    assert np.isnan(card["asymmetry_parent_gt78um"])
    assert np.isnan(card["bifurcation_angle_deg"])


def wavy(
    amplitude: float, caliber: float, origin: Sequence[float], length: float = 3.0
) -> np.ndarray:
    """A sinusoidal path of wavelength 1.5 mm running towards negative x."""
    along = np.linspace(0.0, length, 301)
    return np.column_stack(
        [origin[0] - along, origin[1] + amplitude * np.sin(2.0 * np.pi * along / 1.5)]
    )


def test_arc_over_chord_of_runs_with_known_waviness() -> None:
    tree = Tree()
    for k in range(5):
        wide = wavy(0.10, 100.0, (3.0, 0.4 * k - 3.5))
        thin = wavy(0.18, 40.0, (3.0, 0.4 * k + 2.0))
        tree.vessel(wide[0], wide[1:], 100.0, ARTERY)
        tree.vessel(thin[0], thin[1:], 40.0, VEIN)
    card = card_of(tree)

    def exact(amplitude: float) -> float:
        path = wavy(amplitude, 0.0, (0.0, 0.0))
        return anatomy.path_length(path) / float(np.hypot(*(path[-1] - path[0])))

    assert exact(0.10) == pytest.approx(1.042, abs=0.002)
    # smoothing over 80 um takes a little off a wave of 1.5 mm
    assert card["arc_over_chord_wide"] == pytest.approx(exact(0.10), abs=0.003)
    assert card["arc_over_chord_thin"] == pytest.approx(exact(0.18), abs=0.006)


def test_a_straight_run_is_straight_and_a_short_one_is_not_read() -> None:
    straight = np.column_stack([np.linspace(0.0, 2.0, 41), np.linspace(1.0, 1.7, 41)])
    assert anatomy.smoothed_arc_over_chord(straight) == pytest.approx(1.0, abs=1e-9)
    short = straight[:9]  # 0.42 mm
    assert anatomy.path_length(short) < anatomy.MIN_TORTUOSITY_PATH_PX * MM
    assert np.isnan(anatomy.smoothed_arc_over_chord(short))
    # a hairpin has a long path and a short chord
    hairpin = np.array([[0.0, 0.0], [1.5, 0.0], [1.5, 0.1], [0.9, 0.1]])
    assert anatomy.smoothed_arc_over_chord(hairpin) > 2.0
    # one that comes back to where it began has no chord to speak of: it is not read
    closed = np.array([[0.0, 0.0], [1.5, 0.0], [1.5, 0.1], [0.2, 0.1]])
    assert np.isnan(anatomy.smoothed_arc_over_chord(closed))


# ----------------------------------------------------------------------------
# crossings
# ----------------------------------------------------------------------------
def zigzag(
    origin: Sequence[float], crossings: int, pitch: float = 1.0, swing: float = 0.5
) -> np.ndarray:
    """A path that crosses the horizontal through ``origin`` once every ``pitch`` mm."""
    return np.array(
        [
            [origin[0] - pitch * (k - 0.5), origin[1] + swing * (1 if k % 2 else -1)]
            for k in range(crossings + 1)
        ]
    )


def test_two_trees_that_cross_a_known_number_of_times() -> None:
    tree = Tree()
    tree.vessel((2.5, -2.0), [(-2.5, -2.0)], 80.0, ARTERY)
    path = zigzag((2.0, -2.0), crossings=4)
    tree.vessel(path[0], path[1:], 60.0, VEIN)
    card = card_of(tree)

    assert card["artery_vein_crossings"] == 4
    assert card["same_type_crossings"] == 0


def test_crossings_at_one_place_are_one_and_crossings_on_the_disc_are_none() -> None:
    tree = Tree()
    tree.vessel((2.5, -2.0), [(-2.5, -2.0)], 80.0, ARTERY)
    # a vein that winds across the artery three times within 0.1 mm, then once far away
    close = zigzag((2.0, -2.0), crossings=3, pitch=0.05, swing=0.3)
    far = tree.vessel(close[0], close[1:], 60.0, VEIN)
    tree.vessel(far, [(-1.0, -1.7), (-1.2, -2.3)], 60.0, VEIN)
    # a crossing over the disc is not counted: trunks overlap there in any label
    tree.vessel(DISC + (-0.4, 0.0), [DISC + (0.4, 0.0)], 80.0, ARTERY)
    tree.vessel(DISC + (0.0, -0.4), [DISC + (0.0, 0.4)], 80.0, VEIN)

    assert card_of(tree)["artery_vein_crossings"] == 2


def test_a_tree_that_crosses_itself_is_counted() -> None:
    tree = Tree()
    trunk = tree.vessel((2.5, -2.0), [(0.0, -2.0)], 80.0, ARTERY)
    tree.vessel(trunk, [(-2.5, -2.0)], 80.0, ARTERY)
    # a side branch of the same tree that swings back over its trunk twice
    tree.vessel(trunk, [(0.5, -1.5), (1.0, -2.5), (1.5, -1.5)], 40.0, ARTERY)
    card = card_of(tree)

    assert card["same_type_crossings"] == 2
    assert card["artery_vein_crossings"] == 0


def test_a_link_between_the_trees_is_an_anastomosis_when_it_would_be_seen() -> None:
    tree = Tree()
    artery = tree.vessel((2.0, 2.0), [(0.0, 2.0)], 60.0, ARTERY)
    twig = tree.vessel(artery, [(-0.5, 2.3)], THRESHOLD - 4.0, ARTERY)
    vein = tree.vessel((2.0, 3.0), [(0.0, 3.0)], 60.0, VEIN)
    assert card_of(tree)["visible_anastomoses"] == 0

    tree.link[twig] = vein  # a capillary-sized connection: no label shows it
    assert card_of(tree)["visible_anastomoses"] == 0
    tree.link[artery] = vein
    assert card_of(tree)["visible_anastomoses"] == 1


def test_crossing_points_of_segments() -> None:
    a0, a1 = np.array([[0.0, 0.0], [0.0, 2.0]]), np.array([[2.0, 0.0], [2.0, 2.0]])
    b0, b1 = np.array([[1.0, -1.0], [3.0, 0.0]]), np.array([[1.0, 3.0], [3.0, 3.0]])
    first, second, points = anatomy.crossing_points(a0, a1, b0, b1)

    # the first of b crosses both of a; the second misses both
    assert sorted(zip(first.tolist(), second.tolist())) == [(0, 0), (1, 0)]
    np.testing.assert_allclose(sorted(points.tolist()), [[1.0, 0.0], [1.0, 2.0]])
    assert anatomy.merged_count(np.array([[0.0, 0.0], [0.05, 0.0], [1.0, 0.0]]), 0.1) == 2
    assert anatomy.merged_count(np.zeros((0, 2)), 0.1) == 0


def test_a_vessel_through_a_node_of_another_crosses_it_once() -> None:
    # two stretches of one vessel meet at (1, 0), exactly where the other passes
    a0, a1 = np.array([[0.0, 0.0], [1.0, 0.0]]), np.array([[1.0, 0.0], [2.0, 0.0]])
    for b0, b1 in (
        ([1.0, -1.0], [1.0, 1.0]),
        ([1.0, 1.0], [1.0, -1.0]),
        ([0.5, -1.0], [1.5, 1.0]),
    ):
        first, _, points = anatomy.crossing_points(a0, a1, np.array([b0]), np.array([b1]))
        assert len(first) == 1
        np.testing.assert_allclose(points, [[1.0, 0.0]], atol=1e-12)
    # vessels that run along each other do not cross
    first, _, _ = anatomy.crossing_points(
        a0, a1, np.array([[0.5, 0.0]]), np.array([[1.5, 0.0]])
    )
    assert len(first) == 0


# ----------------------------------------------------------------------------
# arcades, fovea and raphe
# ----------------------------------------------------------------------------
def station_point(station: float, offset: float) -> np.ndarray:
    """The point ``offset`` DFD from the disc-fovea axis (positive superior) on the line
    across the axis ``station`` DFD from the disc."""
    axis = -DISC / DFD
    superior = np.array([-axis[1], axis[0]])
    superior = superior if superior[1] > 0 else -superior
    return DISC + station * DFD * axis + offset * DFD * superior


def test_arcades_are_the_widest_veins_at_stations_along_the_axis() -> None:
    tree = Tree()
    stations = (0.25, 0.5, 1.0, 1.5)
    above = [station_point(s, o) for s, o in zip(stations, (0.55, 0.75, 0.95, 1.0))]
    below = [station_point(s, o) for s, o in zip(stations, (-0.6, -0.7, -0.8, -0.85))]
    tree.vessel(station_point(0.1, 0.3), above + [station_point(1.7, 1.0)], 130.0, VEIN)
    tree.vessel(station_point(0.1, -0.3), below + [station_point(1.7, -0.85)], 110.0, VEIN)
    # a thinner vein nearer the axis and a wide artery are not the arcade
    tree.vessel(station_point(0.1, 0.1), [station_point(1.7, 0.2)], 60.0, VEIN)
    tree.vessel(station_point(0.1, 0.4), [station_point(1.7, 0.45)], 140.0, ARTERY)
    card = card_of(tree)

    for station, up, down in zip(stations[:3], (0.55, 0.75, 0.95), (0.6, 0.7, 0.8)):
        assert card[f"superior_vein_offset_dfd_at_{station}"] == pytest.approx(up, abs=1e-6)
        assert card[f"inferior_vein_offset_dfd_at_{station}"] == pytest.approx(down, abs=1e-6)
    for station in stations:
        assert card[f"arcade_vein_caliber_um_at_{station}"] == pytest.approx(120.0)
    assert "superior_vein_offset_dfd_at_1.5" not in card


def test_distance_from_the_fovea_by_label_width() -> None:
    tree = Tree()
    for distance, caliber in ((0.5, 30.0), (1.0, 50.0), (1.6, 70.0)):
        tree.vessel((-1.5, distance), [(1.5, distance)], caliber, VEIN)
    card = card_of(tree)
    half = {
        caliber: float(anatomy.label_width_um(caliber)) / 2000.0
        for caliber in (30.0, 50.0, 70.0)
    }

    # to the edge of the stroke, not to its centreline
    assert card["fovea_to_vessel_dfd"] * DFD == pytest.approx(0.5 - half[30.0])
    assert card["fovea_to_vessel_gt40um_dfd"] * DFD == pytest.approx(1.0 - half[50.0])
    assert card["fovea_to_vessel_gt60um_dfd"] * DFD == pytest.approx(1.6 - half[70.0])
    assert np.isnan(card_of(trunks([ARTERY], [35.0]))["fovea_to_vessel_gt60um_dfd"])


def test_the_raphe_is_the_ray_that_the_fewest_vessels_cross() -> None:
    x = -0.6 * DFD
    empty = Tree()
    empty.vessel((1.0, 2.0), [(1.0, 3.0)], 60.0)
    across_all = Tree()
    across_all.vessel((x, -2.0), [(x, 2.0)], 60.0)
    across_all.vessel((x - 0.5, -2.0), [(x - 0.5, 2.0)], 30.0)
    # a vessel that crosses the horizontal of the image but stops short of the upper rays
    across_some = Tree()
    across_some.vessel((x, -1.0), [(x, 0.2)], 60.0)

    card = card_of(empty)
    assert (card["raphe_crossings_all"], card["horizontal_meridian_crossings_all"]) == (0, 0)
    card = card_of(across_all)
    assert (card["raphe_crossings_gt40um"], card["raphe_crossings_all"]) == (1, 2)
    assert card["horizontal_meridian_crossings_gt40um"] == 1
    card = card_of(across_some)
    assert (card["raphe_crossings_gt40um"], card["horizontal_meridian_crossings_gt40um"]) == (
        0,
        1,
    )


def test_the_raphe_is_read_between_its_two_distances_from_the_fovea() -> None:
    """A vessel nearer to the fovea than 0.3 DFD and one beyond 1.0 DFD cross every ray
    of the raphe and the horizontal meridian, outside the stretch that is read."""
    assert anatomy.RAPHE_SPAN_DFD == (0.3, 1.0)
    outside = Tree()
    for x in (-0.2 * DFD, -1.2 * DFD):
        outside.vessel((x, -3.0), [(x, 3.0)], 60.0)
    inside = Tree()
    for x in (-0.35 * DFD, -0.9 * DFD):
        inside.vessel((x, -3.0), [(x, 3.0)], 60.0)

    canvas = dict(left=-7.0, right=6.0, bottom=-3.5, top=3.5)
    for tree, crossings in ((outside, 0), (inside, 2)):
        for card in (card_of(tree), anatomy.label_card(tree.drawn(**canvas))):
            assert card["raphe_crossings_all"] == crossings
            assert card["raphe_crossings_gt40um"] == crossings
            assert card["horizontal_meridian_crossings_all"] == crossings


def test_landmark_geometry_of_the_eye() -> None:
    card = card_of(trunks([ARTERY, VEIN], [100.0, 120.0]))

    assert card["disc_fovea_distance_mm"] == pytest.approx(DFD)
    assert card["fovea_below_disc_deg"] == pytest.approx(np.degrees(np.arctan2(0.5, 4.7)))
    assert card["disc_fovea_over_disc_diameter"] == pytest.approx(DFD / 1.8)


# ----------------------------------------------------------------------------
# density and the balance of the trees
# ----------------------------------------------------------------------------
def test_density_share_and_spacing_of_parallel_vessels() -> None:
    tree = Tree()
    spacing = 0.5
    heights = np.arange(-7.0, 7.0, spacing) + 0.11
    for k, height in enumerate(heights):
        tree.vessel(
            (-9.0, height), [(9.5, height)], 60.0, ARTERY if k % 2 == 0 else VEIN, spacing=0.2
        )
    card = anatomy.anatomy_card(tree.nodes())

    # one vessel every 0.5 mm: 2 mm of centreline per mm^2, in units of the DFD
    assert card["centreline_density_per_dfd"] == pytest.approx(DFD / spacing, rel=0.02)
    assert card["artery_share_of_length"] == pytest.approx(0.5, abs=0.02)
    assert card["artery_to_vein_spacing_dfd"] * DFD == pytest.approx(
        spacing - 0.030, abs=0.006
    )
    assert card["artery_vein_crossings"] == 0
    field = anatomy.standard_field()
    area_mm2 = card["labelled_length_mm"] * spacing
    assert area_mm2 == pytest.approx(np.pi * (field.radius * DFD) ** 2, rel=0.2)


# ----------------------------------------------------------------------------
# targets and the scorecard
# ----------------------------------------------------------------------------
def test_every_target_names_its_source_and_definition() -> None:
    targets = anatomy.targets()
    real = anatomy.hrf_reference()

    assert len(targets) >= 45
    for name, target in targets.items():
        assert target.kind in ("measured", "literature", "invariant"), name
        assert target.tolerance > 0, name
        assert len(target.definition) > 20 and target.unit, name
        if target.kind == "literature":
            assert "doi:10." in target.source, name
        if target.kind == "measured":
            assert "15 healthy eyes of the HRF dataset" in target.source, name
            assert name in real.columns, name
    kinds = {target.kind for target in targets.values()}
    assert kinds == {"measured", "literature", "invariant"}


def test_measured_targets_are_the_mean_and_spread_of_the_real_eyes() -> None:
    targets = anatomy.targets()
    real = anatomy.hrf_reference()
    assert list(real.index) == observation.frames()

    plain = targets["disc_circle_veins_gt52um"]
    values = real["disc_circle_veins_gt52um"].to_numpy()
    assert plain.value == pytest.approx(values.mean())
    assert plain.tolerance == pytest.approx(values.std(ddof=1))
    assert "sd" in plain.source and "range" in plain.source

    # calibers carry the uncertainty of the image scale on top of the spread between eyes
    caliber = targets["crve_um"]
    values = real["crve_um"].to_numpy()
    assert caliber.value == pytest.approx(values.mean())
    assert caliber.tolerance == pytest.approx(
        np.hypot(values.std(ddof=1), observation.SCALE_RELATIVE_UNCERTAINTY * values.mean())
    )
    assert caliber.tolerance > values.std(ddof=1)

    # a count that is zero in nearly every real eye is held to its largest value
    raphe = targets["raphe_crossings_gt40um"]
    assert raphe.value == 0.0
    assert raphe.tolerance == max(real["raphe_crossings_gt40um"].max(), 1.0)
    assert "zero in" in raphe.source

    # and every target is read from the column of its own name
    measured = [name for name, target in targets.items() if target.kind == "measured"]
    assert len(measured) >= 40
    for name in measured:
        if name == "raphe_crossings_gt40um":
            continue
        values = real[name].dropna().to_numpy()
        spread = values.std(ddof=1)
        if targets[name].unit == "um":
            scale = observation.SCALE_RELATIVE_UNCERTAINTY * values.mean()
            spread = np.hypot(spread, scale)
        assert targets[name].value == pytest.approx(values.mean(), rel=1e-12), name
        assert targets[name].tolerance == pytest.approx(spread, rel=1e-12), name


def test_targets_carry_the_choices_made_between_sources() -> None:
    targets = anatomy.targets()
    real = anatomy.hrf_reference()

    # no zero-crossing target for the horizontal meridian: real eyes cross it
    assert not any(name.startswith("horizontal_meridian") for name in targets)
    assert real["horizontal_meridian_crossings_all"].mean() > 3.0
    assert (real["raphe_crossings_gt40um"] == 0).sum() >= 13
    assert "170.3" in targets["raphe_crossings_gt40um"].choice
    # the nearest wide vessel is measured from the fovea, in disc-fovea distances
    assert targets["fovea_to_vessel_gt40um_dfd"].unit == "DFD"
    assert 0.15 < targets["fovea_to_vessel_gt40um_dfd"].value < 0.30
    assert "1.36" in targets["fovea_to_vessel_gt40um_dfd"].choice
    # veins by junction geometry, not by the scaling of flow
    assert targets["junction_exponent_vein"].value == 2.0
    assert targets["junction_exponent_artery"].value == 2.65
    # thin parents have no asymmetry target, and no caliber is in a private unit
    assert sorted(name for name in targets if name.startswith("asymmetry")) == [
        "asymmetry_parent_52_78um",
        "asymmetry_parent_gt78um",
    ]
    assert targets["disc_fovea_distance_mm"].value == 4.76
    assert targets["avr"].value == pytest.approx(0.68, abs=0.02)
    for name in ("crae_um", "bifurcation_angle_deg", "centreline_density_per_dfd"):
        assert targets[name].choice, name


def test_scorecard_gives_deviations_in_tolerances() -> None:
    targets = anatomy.targets()
    card = {name: target.value for name, target in targets.items()}
    card["crae_um"] += 2.5 * targets["crae_um"].tolerance
    card["avr"] -= 1.5 * targets["avr"].tolerance
    del card["crve_um"]
    table = anatomy.scorecard(card)

    assert list(table.index) == list(targets)
    assert table.loc["crae_um", "deviation"] == pytest.approx(2.5)
    assert table.loc["avr", "deviation"] == pytest.approx(-1.5)
    assert np.isnan(table.loc["crve_um", "value"]) and np.isnan(
        table.loc["crve_um", "deviation"]
    )
    assert (table.drop(index=["crae_um", "avr", "crve_um"])["deviation"].abs() < 1e-9).all()
    assert {"target", "tolerance", "unit", "kind", "source", "definition", "choice"} <= set(
        table
    )

    lines = anatomy.format_scorecard(table).splitlines()
    marked = {line.split()[0]: line.rstrip().split()[-1] for line in lines[1:]}
    assert marked["crae_um"] == "<<" and marked["avr"] == "<"
    assert marked["widest_vein_um"] not in ("<", "<<")


def test_a_card_has_every_quantity_that_has_a_target() -> None:
    card = card_of(comb())

    assert set(anatomy.targets()) <= set(card)
    assert all(isinstance(value, float) for value in card.values())


def test_label_measurements_survive_being_written_and_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    real = anatomy.hrf_reference()
    path = tmp_path / "labels.json"
    anatomy.write_hrf_reference(real, path)
    monkeypatch.setattr(anatomy, "REFERENCE_PATH", path)
    anatomy.hrf_reference.cache_clear()
    try:
        pd.testing.assert_frame_equal(anatomy.hrf_reference(), real, rtol=1e-5)
    finally:
        anatomy.hrf_reference.cache_clear()


# ----------------------------------------------------------------------------
# the label side reads what the network side reads
# ----------------------------------------------------------------------------
def test_a_drawn_fork_reads_as_the_fork_it_is() -> None:
    tree = Tree()
    for heading in (60.0, 110.0, 160.0, 210.0, 260.0, 310.0):
        fork(heading, calibers=(110.0, 90.0, 45.0), deviations=(-12.0, 62.0), tree=tree)
    labels = tree.drawn(left=0.5, right=9.0, bottom=-4.0, top=5.0)
    runs, junctions = anatomy.label_runs(labels)
    disc_mm = labels.to_eye(*labels.disc)
    rows = anatomy.junction_table(runs, junctions, disc_mm)

    assert disc_mm == pytest.approx(DISC, abs=MM)
    assert len(rows) == 6
    assert rows["parent_um"].to_numpy() == pytest.approx(110.0, abs=1.5)
    assert rows["larger_um"].to_numpy() == pytest.approx(90.0, abs=1.5)
    assert rows["smaller_um"].to_numpy() == pytest.approx(45.0, abs=1.5)
    assert rows["angle_deg"].to_numpy() == pytest.approx(74.0, abs=3.0)
    assert rows["larger_deviation_deg"].to_numpy() == pytest.approx(12.0, abs=3.0)
    assert rows["smaller_deviation_deg"].to_numpy() == pytest.approx(62.0, abs=3.0)
    assert np.isnan(rows["exponent"]).all()  # a label does not know which way blood flows


# Calibers of the synthetic eye. The vessels whose distance from the fovea is read by
# class are sorted by the distance transform, which resolves the width of a stroke to a
# pixel (5.2 um): they stay clear of those limits (40 and 60 um) by more than that. The
# classes of the trunks at the disc have a test of their own beside their limits.
TRUNK_CALIBERS = (96.0, 108.0, 122.0, 136.0, 148.0)
BRANCH_CALIBERS = {46.0: (34.0, 26.0), 68.0: (46.0, 28.0)}  # branch: (onward, twig)
THIN_CALIBERS = (26.0, 46.0, 68.0)


def synthetic_eye(seed: int = 3) -> Tree:
    """Eight trunks around the disc, alternately artery and vein, each with side
    branches that divide once more, and thinner vessels between them: enough of
    everything the scorecard reads."""
    rng = np.random.default_rng(seed)
    tree = Tree()
    headings = (35.0, 80.0, 125.0, 165.0, 205.0, 245.0, 290.0, 330.0)
    for k, heading in enumerate(headings):
        vtype = ARTERY if k % 2 == 0 else VEIN
        caliber = float(rng.choice(TRUNK_CALIBERS))
        # the trunk divides beyond the circle on which trunks are counted
        node = tree.vessel(DISC, [polar(DISC, heading, 2.3)], caliber, vtype)
        for step in range(4):
            side = 1.0 if (step + k) % 2 == 0 else -1.0
            branch_caliber = float(rng.choice(list(BRANCH_CALIBERS)))
            onward, twig = BRANCH_CALIBERS[branch_caliber]
            branch_heading = heading + side * float(rng.uniform(55.0, 80.0))
            middle = tree.vessel(
                node, [polar(tree.xy[node], branch_heading, 0.7)], branch_caliber, vtype
            )
            tree.vessel(
                middle,
                [polar(tree.xy[middle], branch_heading - side * 10.0, 0.8)],
                onward,
                vtype,
            )
            tree.vessel(
                middle,
                [polar(tree.xy[middle], branch_heading + side * 60.0, 0.6)],
                twig,
                vtype,
            )
            heading += float(rng.uniform(-8.0, 8.0))
            node = tree.vessel(node, [polar(tree.xy[node], heading, 0.85)], caliber, vtype)
        # a thinner vessel of the other type leaves the disc beside every trunk
        thin = float(rng.choice(THIN_CALIBERS))
        tree.vessel(DISC, [polar(DISC, headings[k] + 20.0, 2.6)], thin, ARTERY + VEIN - vtype)
    # vessels temporal to the fovea: one crosses every ray that could be the raphe, one
    # crosses the horizontal of the image only
    tree.vessel((-2.0, -1.5), [(-2.0, 1.5)], 30.0, VEIN)
    tree.vessel((-3.0, -1.2), [(-2.6, 0.15)], 70.0, ARTERY)
    return tree


# The camera of the synthetic eye: a circle cut above and below, as a photograph is.
EYE_FIELD = anatomy.Field(centre=(0.6, 0.1), radius=1.42, bottom=0.92, top=1.12)


@pytest.fixture(scope="module")
def eye_cards() -> Tuple[dict, dict]:
    tree = synthetic_eye()
    drawn = tree.drawn(left=-4.0, right=9.7, bottom=-4.5, top=5.5, field=EYE_FIELD)
    return anatomy.anatomy_card(tree.nodes(), field=EYE_FIELD), anatomy.label_card(drawn)


@pytest.mark.parametrize(
    "quantity, tolerance",
    [
        ("disc_fovea_distance_mm", 0.01),
        ("fovea_below_disc_deg", 0.1),
        ("disc_circle_arteries_all", 0),
        ("disc_circle_arteries_gt31um", 0),
        ("disc_circle_arteries_gt52um", 0),
        ("disc_circle_arteries_gt78um", 0),
        ("disc_circle_veins_all", 0),
        ("disc_circle_veins_gt31um", 0),
        ("disc_circle_veins_gt52um", 0),
        ("disc_circle_veins_gt78um", 0),
        ("widest_artery_um", 3.0),
        ("widest_vein_um", 3.0),
        ("crae_um", 5.0),
        ("crve_um", 5.0),
        ("avr", 0.03),
        ("disc_circle_alternation", 0.0),
        ("superior_vein_offset_dfd_at_0.25", 0.01),
        ("inferior_vein_offset_dfd_at_0.25", 0.01),
        ("superior_vein_offset_dfd_at_0.5", 0.01),
        ("inferior_vein_offset_dfd_at_0.5", 0.01),
        ("arcade_vein_caliber_um_at_0.25", 3.0),
        ("arcade_vein_caliber_um_at_0.5", 3.0),
        ("fovea_to_vessel_dfd", 0.003),
        ("fovea_to_vessel_gt40um_dfd", 0.004),
        ("fovea_to_vessel_gt60um_dfd", 0.004),
        ("raphe_crossings_all", 0),
        ("raphe_crossings_gt40um", 0),
        ("horizontal_meridian_crossings_all", 0),
        ("centreline_density_per_dfd", 0.25),
        ("artery_share_of_length", 0.02),
        ("artery_to_vein_spacing_dfd", 0.006),
        ("asymmetry_parent_gt78um", 0.03),
        ("junction_area_ratio", 0.04),
        ("bifurcation_angle_deg", 3.0),
        ("side_branch_main_deviation_deg", 3.0),
        ("side_branch_deviation_deg", 3.0),
        ("run_between_junctions_dfd", 0.01),
        ("arc_over_chord_wide", 0.004),
        ("arc_over_chord_thin", 0.006),
    ],
)
def test_the_label_of_a_tree_reads_what_the_tree_reads(
    eye_cards: Tuple[dict, dict], quantity: str, tolerance: float
) -> None:
    from_network, from_label = eye_cards

    assert np.isfinite(from_network[quantity]), "the synthetic eye does not exercise this"
    assert from_label[quantity] == pytest.approx(from_network[quantity], abs=tolerance + 1e-9)


def circle_points(labels: anatomy.Labels) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The circle around the disc on which trunks are counted, as :func:`label_card`
    samples it: angles, columns and rows."""
    radius = anatomy.DISC_CIRCLE_DFD * labels.dfd_px
    around = np.linspace(0.0, 2.0 * np.pi, int(4.0 * np.pi * radius), endpoint=False)
    return (
        around,
        labels.disc[0] + radius * np.cos(around),
        labels.disc[1] + radius * np.sin(around),
    )


def circle_of(labels: anatomy.Labels) -> dict:
    """What crosses the circle around the disc in a label, as :func:`label_card` reads
    it."""
    trees = anatomy.tree_labels(labels)
    around, x, y = circle_points(labels)
    widths, angles, shares = {}, {}, {}
    for vessel_type in trees:
        middles, crossed, shares[vessel_type] = anatomy.tree_crossings(
            labels, trees, vessel_type, x, y, closed=True
        )
        widths[vessel_type] = crossed * UM
        angles[vessel_type] = np.degrees(around[middles])
    return anatomy.disc_circle_summary(widths, angles, shares)


def true_caliber(label_um: float) -> float:
    """The caliber that an expert draws ``label_um`` wide."""
    for caliber in (label_um, label_um**2 / (observation.PARAMS["d_true_px"] * UM)):
        if float(anatomy.label_width_um(caliber)) == pytest.approx(label_um, abs=1e-6):
            return float(caliber)
    drawn = float(
        anatomy.label_width_um(np.sqrt(label_um * observation.PARAMS["d_true_px"] * UM))
    )
    assert drawn == pytest.approx(label_um, abs=1e-6), "the width law has changed its form"
    return float(np.sqrt(label_um * observation.PARAMS["d_true_px"] * UM))


# How far from a class limit a stroke is certainly on its side of it: the width of a
# stroke is read to a tenth or two of a pixel.
BESIDE_A_LIMIT_PX = 0.3


@pytest.mark.parametrize("limit_px", anatomy.WIDTH_CLASSES_PX)
def test_trunks_beside_a_class_limit_are_sorted_as_the_network_sorts_them(
    limit_px: float,
) -> None:
    """Experts draw with brushes of whole pixels, and 6 and 10 px are class limits.
    Twice the distance transform reads a stroke on a lattice that has those two values
    and put half of the strokes just above a limit below it; the area of a stroke over
    its length does not."""
    headings = np.arange(7.0, 360.0, 18.0) + np.tile([0.0, 3.1, 6.7, 1.3, 9.2], 4)
    name = anatomy.class_name(limit_px)
    for offset in (-BESIDE_A_LIMIT_PX, BESIDE_A_LIMIT_PX):
        tree = Tree()
        caliber = true_caliber((limit_px + offset) * UM)
        for k, heading in enumerate(headings):
            tree.vessel(
                DISC, [polar(DISC, heading, 3.0)], caliber, ARTERY if k % 2 == 0 else VEIN
            )
        from_network = card_of(tree)
        from_label = circle_of(tree.drawn(left=0.5, right=9.0, bottom=-4.0, top=5.0))
        expected = len(headings) / 2 if offset > 0 else 0
        for kind in ("arteries", "veins"):
            assert from_network[f"disc_circle_{kind}_{name}"] == expected
            assert from_label[f"disc_circle_{kind}_{name}"] == expected, (kind, offset)
            assert from_label[f"disc_circle_{kind}_all"] == len(headings) / 2


def test_a_vessel_that_the_label_leaves_unassigned_is_half_of_either_kind() -> None:
    """A twig in the third colour of an artery/vein label is in the artery label and in
    the vein label. It is one vessel: half an artery and half a vein where vessels are
    counted, and neither the widest of a tree nor one of its trunks."""
    order = [ARTERY, VEIN, ARTERY, VEIN, ARTERY, VEIN]
    tree = trunks(order, [110.0, 140.0, 90.0, 120.0, 70.0, 100.0])
    assigned = circle_of(tree.drawn(left=0.5, right=9.0, bottom=-4.0, top=5.0))
    tree.vessel(DISC, [polar(DISC, 47.0, 3.0)], 180.0, ARTERY)
    from_network = card_of(tree)
    labels = tree.drawn(left=0.5, right=9.0, bottom=-4.0, top=5.0, unassigned=[len(order)])
    assert (labels.artery & labels.vein).sum() > 1000
    from_label = circle_of(labels)

    assert from_network["disc_circle_arteries_all"] == 4
    assert from_network["disc_circle_veins_all"] == 3
    assert assigned["disc_circle_arteries_all"] == assigned["disc_circle_veins_all"] == 3
    for kind in ("arteries", "veins"):
        for size in ("all", "gt31um", "gt52um", "gt78um"):
            name = f"disc_circle_{kind}_{size}"
            assert from_label[name] == assigned[name] + 0.5, name
    # without a kind it is not the widest artery, although it is the widest vessel
    for name in ("widest_artery_um", "widest_vein_um", "crae_um", "crve_um"):
        assert from_label[name] == pytest.approx(assigned[name], abs=0.5), name
    assert from_label["widest_artery_um"] == pytest.approx(110.0, abs=3.0)
    assert from_label["disc_circle_alternation"] == assigned["disc_circle_alternation"] == 1.0


def test_an_artery_and_a_vein_that_cross_in_a_patch_are_a_vessel_each() -> None:
    """Where an artery and a vein cross, the label is unassigned in a patch that is as
    wide as the two together. On the circle around the disc it is an artery of the
    width of the artery and a vein of the width of the vein."""
    order = [ARTERY, VEIN, ARTERY, VEIN, ARTERY, VEIN]
    tree = trunks(order, [90.0, 120.0, 80.0, 100.0, 70.0, 95.0])
    radius = anatomy.DISC_CIRCLE_DFD * DFD
    heading = 47.0
    crossing = polar(DISC, heading, radius)
    tree.vessel(DISC, [polar(DISC, heading, 3.0)], 110.0, ARTERY)
    # the vein comes from inside the circle and crosses the artery on the circle
    tree.vessel(
        polar(crossing, heading + 230.0, 0.9),
        [polar(crossing, heading + 50.0, 1.5)],
        150.0,
        VEIN,
    )
    from_network = card_of(tree)
    canvas = dict(left=0.5, right=9.0, bottom=-4.0, top=5.0)
    labels = tree.drawn(**canvas, patches=[(crossing, 0.25)])
    patch = labels.artery & labels.vein
    assert 1500 < patch.sum() < 6000
    from_label = circle_of(labels)

    for name in (
        "disc_circle_arteries_all",
        "disc_circle_veins_all",
        "disc_circle_arteries_gt78um",
        "disc_circle_veins_gt78um",
        "disc_circle_alternation",
    ):
        assert from_label[name] == from_network[name], name
    assert (
        from_network["disc_circle_arteries_all"] == from_network["disc_circle_veins_all"] == 4
    )
    assert from_network["widest_artery_um"] == pytest.approx(110.0)
    assert from_network["widest_vein_um"] == pytest.approx(150.0)
    assert from_label["widest_artery_um"] == pytest.approx(110.0, abs=4.0)
    assert from_label["widest_vein_um"] == pytest.approx(150.0, abs=4.0)
    # the patch itself is wider than either: the same label with its kinds read 2 px in
    lattice = (
        2.0
        * UM
        * max(
            float(tree_label.distance[patch].max())
            for tree_label in anatomy.tree_labels(labels).values()
        )
    )
    assert lattice > 180.0


ALTERNATING = [ARTERY, VEIN, ARTERY, VEIN, ARTERY, VEIN]
CANVAS = dict(left=0.5, right=9.0, bottom=-4.0, top=5.0)
CIRCLE = anatomy.DISC_CIRCLE_DFD * DFD  # mm
TWIG = 27.0  # um: drawn about 4 px wide, as the twigs of a label are
# A stroke beside a junction is read on the stretch that the blob of the junction leaves,
# half as long as elsewhere: to four fifths of a pixel where a free stroke is read to a
# half.
BESIDE_A_JUNCTION_UM = 4.0


def heading_of(number: int, count: int = len(ALTERNATING)) -> float:
    """The direction in which trunk ``number`` of :func:`trunks` leaves the disc."""
    return 15.0 + 360.0 * number / count


def test_a_vessel_with_a_branch_along_the_circle_is_read_at_the_vessel() -> None:
    """A twig that leaves a trunk on the circle and lies along it puts trunk and twig in
    one run of the circle, most of it on the twig. What crosses the circle there is the
    trunk, as wide as the trunk: the twig never leaves the circle."""
    calibers = [110.0, 150.0, 90.0, 120.0, 70.0, 100.0]
    tree = trunks(ALTERNATING, calibers)
    plain = circle_of(tree.drawn(**CANVAS))
    heading = heading_of(1)
    inside = CIRCLE - 1.0 * MM
    tree.vessel(
        polar(DISC, heading, inside),
        [polar(DISC, heading + turn, inside) for turn in np.arange(1.0, 17.0)],
        TWIG,
        VEIN,
    )
    from_network = card_of(tree)
    labels = tree.drawn(**CANVAS)
    from_label = circle_of(labels)

    # one run of the circle holds both, and the twig lies under its middle
    vein = anatomy.tree_labels(labels)[VEIN]
    _, x, y = circle_points(labels)
    crossed = anatomy.curve_crossings(vein, labels.fov, x, y, closed=True)
    longest = max(crossed, key=lambda crossing: len(crossing.rows))
    assert len(crossed) == 3 and len(longest.rows) > 150
    assert 2.0 * vein.distance[longest.axis] * UM < 40.0
    assert longest.width * UM == pytest.approx(150.0, abs=BESIDE_A_JUNCTION_UM)

    assert from_network["disc_circle_veins_all"] == 3
    assert from_network["widest_vein_um"] == pytest.approx(150.0)
    for size in ("all", "gt31um", "gt52um", "gt78um"):
        name = f"disc_circle_veins_{size}"
        assert from_label[name] == from_network[name] == plain[name], name
    for name, tolerance in (
        ("widest_vein_um", BESIDE_A_JUNCTION_UM),
        ("crve_um", 5.0),
        ("avr", 0.03),
    ):
        assert from_label[name] == pytest.approx(from_network[name], abs=tolerance), name
        assert from_label[name] == pytest.approx(plain[name], abs=tolerance), name


def run_lengths(on_label: np.ndarray) -> List[int]:
    """The lengths of the runs of points that lie on a label, in their order."""
    edges = np.diff(np.r_[False, on_label, False].astype(int))
    return (np.flatnonzero(edges == -1) - np.flatnonzero(edges == 1)).tolist()


@pytest.mark.parametrize(
    "heading, slope", [(45.0, 20.0), (105.0, 10.0), (225.0, 10.0), (285.0, 15.0)]
)
def test_a_thin_vessel_crossed_at_a_shallow_angle_is_one_vessel(
    heading: float, slope: float
) -> None:
    """A circle that meets a thin stroke at a shallow angle leaves the label for a
    pixel at its ragged edge and comes back to it. The two runs are one vessel, as the
    twig is one crossing on the network."""
    tree = trunks(ALTERNATING, [110.0, 150.0, 90.0, 120.0, 70.0, 100.0])
    crossing = polar(DISC, heading, CIRCLE)
    course = heading + 90.0 + slope
    tree.vessel(
        polar(crossing, course + 180.0, 0.5), [polar(crossing, course, 0.5)], TWIG, VEIN
    )
    from_network = card_of(tree)
    labels = tree.drawn(**CANVAS)
    from_label = circle_of(labels)

    # the circle is on the vein label in more runs than vessels cross it
    _, x, y = circle_points(labels)
    on_label = labels.vein[np.rint(y).astype(int), np.rint(x).astype(int)]
    assert int((on_label & ~np.roll(on_label, 1)).sum()) > 4
    assert from_network["disc_circle_veins_all"] == 4
    for size in ("all", "gt31um", "gt52um", "gt78um"):
        name = f"disc_circle_veins_{size}"
        assert from_label[name] == from_network[name], name


def test_runs_that_a_pixel_or_two_of_background_split_are_one_crossing() -> None:
    """A curve along the edge of a stroke leaves the label at every notch of the edge.
    Runs on one vessel that are no further apart than ``SPLIT_RUN_PX`` are one
    crossing; runs further apart, and runs on two vessels however close, are not."""
    rows, cols = np.indices((200, 300))
    field = np.ones((200, 300), dtype=bool)
    stroke = np.abs(rows - 100) <= 1
    x = np.arange(50.0, 250.0, 0.5)
    y = np.full_like(x, 101.4)  # the lower edge of the stroke

    def notched(narrow_px: int) -> Tuple[anatomy.TreeLabel, List[int], List[int]]:
        """The stroke with a notch of ``narrow_px`` and one of 20 px in its edge, and
        the runs of the curve on it and off it, in points."""
        notches = (rows == 101) & (
            ((cols >= 100) & (cols < 100 + narrow_px)) | ((cols >= 180) & (cols < 200))
        )
        mask = stroke & ~notches
        label = anatomy.measurable(mask, field)
        assert len(label.graph.branches) == 1  # the notches do not divide the centreline
        on_label = mask[np.rint(y).astype(int), np.rint(x).astype(int)]
        return label, run_lengths(on_label), run_lengths(~on_label)

    points_apart = int(anatomy.SPLIT_RUN_PX / 0.5)
    label, (first, second, third), gaps = notched(2)
    assert gaps == [points_apart, 40]
    crossed = anatomy.curve_crossings(label, field, x, y)
    assert [len(crossing.rows) for crossing in crossed] == [first + second, third]
    # the crossing is where its longer run is
    start = first + gaps[0]
    assert second > first and start <= crossed[0].middle < start + second
    # read as a ring, the last run goes on in the first: one vessel all the way round
    ring = anatomy.curve_crossings(label, field, x, y, closed=True)
    assert [len(crossing.rows) for crossing in ring] == [first + second + third]

    label, (first, second, third), gaps = notched(3)
    assert gaps[0] > points_apart
    crossed = anatomy.curve_crossings(label, field, x, y)
    assert [len(crossing.rows) for crossing in crossed] == [first, second, third]
    ring = anatomy.curve_crossings(label, field, x, y, closed=True)
    assert sorted(len(crossing.rows) for crossing in ring) == sorted([second, third + first])

    # two vessels with two pixels of background between them
    side_by_side = (np.abs(cols - 100) <= 1) | (np.abs(cols - 105) <= 1)
    label = anatomy.measurable(side_by_side, field)
    across = np.arange(80.0, 130.0, 0.5)
    level = np.full_like(across, 50.0)
    on_label = side_by_side[np.rint(level).astype(int), np.rint(across).astype(int)]
    assert run_lengths(~on_label)[1] == points_apart
    assert len(anatomy.curve_crossings(label, field, across, level)) == 2


def test_runs_that_are_one_crossing_are_as_wide_as_the_widest_of_them() -> None:
    """A curve along a twig, split by a notch in its edge, goes on into the trunk that
    the twig joins. The crossing is as wide as the trunk, which the shorter run
    reaches, and lies where the longer run is, on the twig."""
    rows, cols = np.indices((200, 300))
    field = np.ones((200, 300), dtype=bool)
    trunk = np.abs(rows - 100) <= 10
    twig = (np.abs(cols - 150) <= 1) & (rows > 20) & (rows < 100)
    notch = (cols == 151) & (rows >= 70) & (rows < 72)
    mask = (trunk | twig) & ~notch
    label = anatomy.measurable(mask, field)
    y = np.arange(5.0, 195.0, 0.5)
    x = np.full_like(y, 151.4)  # the right edge of the twig
    on_twig, into_trunk = run_lengths(mask[np.rint(y).astype(int), np.rint(x).astype(int)])
    assert on_twig > into_trunk

    crossed = anatomy.curve_crossings(label, field, x, y)
    assert [len(crossing.rows) for crossing in crossed] == [on_twig + into_trunk]
    assert crossed[0].width == pytest.approx(21.0, abs=0.3)
    assert crossed[0].axis[0] < 70 and 2.0 * label.distance[crossed[0].axis] < 5.0


def test_a_vessel_that_turns_back_beside_itself_crosses_the_curve_twice() -> None:
    """A vessel that crosses a curve, turns back and crosses it again beside itself has
    two runs on the curve that reach one chain of its centreline, no further apart than
    the two parts of a split run. They are two crossings, as the two passes are on a
    network: the chain between them goes round the turn."""
    tree = trunks(ALTERNATING, [110.0, 150.0, 90.0, 120.0, 70.0, 100.0])
    heading = 110.0
    crossing = polar(DISC, heading, CIRCLE)
    outwards, sideways = polar([0.0, 0.0], heading, MM), polar([0.0, 0.0], heading + 90.0, MM)
    corners = [
        crossing + 60.0 * along * outwards + 3.2 * across * sideways
        for along, across in ((-1, -1), (1, -1), (1, 1), (-1, 1))
    ]
    tree.vessel(corners[0], corners[1:], TWIG, VEIN)
    from_network = card_of(tree)
    labels = tree.drawn(**CANVAS)
    from_label = circle_of(labels)

    assert from_network["disc_circle_veins_all"] == 5
    assert from_label["disc_circle_veins_all"] == 5
    # the two limbs are a pixel or two apart on the circle and lie on one chain
    vein = anatomy.tree_labels(labels)[VEIN]
    _, x, y = circle_points(labels)
    on_label = vein.mask[np.rint(y).astype(int), np.rint(x).astype(int)]
    assert 0 < min(run_lengths(~on_label)) <= anatomy.SPLIT_RUN_PX / 0.5
    crossed = anatomy.curve_crossings(vein, labels.fov, x, y, closed=True)
    assert len({int(vein.chain[crossing.axis]) for crossing in crossed}) == len(crossed) - 1

    # two limbs of 3 px with 2 px of background between them and the turn 5 px beyond a line
    turn, field = a_turn()
    assert len(turn.graph.branches) == 1
    across = np.arange(80.0, 130.0, 0.5)
    level = np.full_like(across, 50.0)
    on_label = turn.mask[np.rint(level).astype(int), np.rint(across).astype(int)]
    assert run_lengths(~on_label)[1] == anatomy.SPLIT_RUN_PX / 0.5
    assert len(anatomy.curve_crossings(turn, field, across, level)) == 2


def a_turn() -> Tuple[anatomy.TreeLabel, np.ndarray]:
    """A stroke of 3 px that comes up column 100, turns at row 45 and goes back down
    column 105, with the field that it is read in."""
    rows, cols = np.indices((200, 300))
    limbs = ((np.abs(cols - 100) <= 1) | (np.abs(cols - 105) <= 1)) & (rows >= 45)
    turn = (np.abs(rows - 45) <= 1) & (cols >= 99) & (cols <= 106)
    field = np.ones((200, 300), dtype=bool)
    return anatomy.measurable(limbs | turn, field), field


def test_runs_on_one_pass_have_a_chain_between_them_that_is_no_longer_than_straight() -> None:
    """Two runs lie on one pass of a vessel where the chain between the places at which
    they reach it is no longer than these are apart, to ``SPLIT_RUN_PX``. The way round
    a corner is longer than straight by less than that between places 5 px from the
    corner and by more between places 6 px from it."""
    rows, cols = np.indices((200, 300))
    corner = ((np.abs(rows - 100) <= 1) & (cols <= 151)) | (
        (np.abs(cols - 150) <= 1) & (rows >= 99)
    )
    bend = anatomy.measurable(corner, np.ones((200, 300), dtype=bool))
    assert len(bend.graph.branches) == 1
    for from_corner, one_pass in ((5, True), (6, False)):
        first, second = (100, 150 - from_corner), (100 + from_corner, 150)
        round_the_corner = abs(int(bend.place[first]) - int(bend.place[second]))
        longer = round_the_corner - float(np.hypot(from_corner, from_corner))
        assert (longer <= anatomy.SPLIT_RUN_PX) == one_pass
        assert anatomy._on_one_pass(bend, [first], [second]) == one_pass

    # of the places that two runs reach, the two nearest each other along the chain count
    assert anatomy._on_one_pass(bend, [(100, 140), (100, 145)], [(105, 150), (110, 150)])
    assert not anatomy._on_one_pass(bend, [(100, 140)], [(105, 150), (110, 150)])
    # and how far apart these two are: here 10 px down one limb, not 5 px across to the other
    turn, _ = a_turn()
    assert anatomy._on_one_pass(turn, [(100, 100)], [(100, 105), (110, 100)])
    assert not anatomy._on_one_pass(turn, [(100, 100)], [(100, 105)])


def test_a_piece_of_a_trunk_between_two_branches_is_as_wide_as_the_trunk() -> None:
    """Where twigs leave a trunk on either side of the circle, the piece of trunk that
    the circle crosses is shorter than the blobs of its two junctions. It is read by
    the distance transform there and by the trunk on either side."""
    calibers = [110.0, 150.0, 90.0, 120.0, 70.0, 100.0]
    tree = trunks(ALTERNATING, calibers)
    heading = heading_of(1)
    # one twig leaves inside the circle and runs inwards, the other outside and outwards
    for offset, turn in ((-8.0, 110.0), (8.0, -70.0)):
        foot = polar(DISC, heading, CIRCLE + offset * MM)
        tree.vessel(foot, [polar(foot, heading + turn, 1.0)], TWIG, VEIN)
    from_network = card_of(tree)
    from_label = circle_of(tree.drawn(**CANVAS))

    assert from_network["widest_vein_um"] == pytest.approx(150.0)
    for size in ("all", "gt31um", "gt52um", "gt78um"):
        name = f"disc_circle_veins_{size}"
        assert from_label[name] == from_network[name] == 3, name
    assert from_label["widest_vein_um"] == pytest.approx(150.0, abs=BESIDE_A_JUNCTION_UM)


def test_a_short_piece_in_a_blob_is_no_wider_than_the_vessels_that_it_joins() -> None:
    """Where two twigs leave a vessel close together and the label is a blob there, the
    piece of centreline between them is too short to read a stroke on. A curve through
    the junction at either end of it crosses the vessel, which is as wide as it is on
    either side of the blob and not as wide as the blob."""
    rows, cols = np.indices((240, 400))
    vessel = np.abs(rows - 120) <= 5
    blob = np.hypot(rows - 120, cols - 200) <= 11
    twig_up = (np.abs(cols - 190) <= 1) & (rows > 40) & (rows < 120)
    twig_down = (np.abs(cols - 210) <= 1) & (rows > 120) & (rows < 200)
    mask = vessel | blob | twig_up | twig_down
    field = np.ones_like(mask)
    label = anatomy.measurable(mask, field)
    junctions = label.graph.node_labels
    assert junctions.max() == 2
    piece = [branch for branch in label.graph.branches if min(branch.ends) >= 0]
    assert len(piece) == 1 and len(piece[0].coords) < 11

    y = np.arange(60.0, 180.0, 0.5)
    for junction in (1, 2):
        column = float(np.round(np.nonzero(junctions == junction)[1].mean()))
        crossed = anatomy.curve_crossings(label, field, np.full_like(y, column), y)
        assert len(crossed) == 1
        # the blob is wider than the vessel where the curve crosses it
        assert 2.0 * label.distance[crossed[0].rows, crossed[0].cols].max() > 14.0
        assert crossed[0].width == pytest.approx(11.0, abs=0.3)


def test_a_trunk_with_twigs_close_together_is_read_beyond_its_short_pieces() -> None:
    """Twigs that leave a trunk less than two of its widths apart cut its centreline
    into pieces that are all too short to read a stroke on. The piece that the circle
    crosses joins nothing but twigs and other such pieces: it is as wide as the trunk
    is beyond them, and not as wide as a twig."""
    tree = trunks(ALTERNATING, [110.0, 150.0, 90.0, 120.0, 70.0, 100.0])
    heading = heading_of(1)
    # five twigs 45 px apart on alternate sides, the middle one at the circle; those
    # inside the circle run inwards and those outside outwards
    for number in range(-2, 3):
        foot = polar(DISC, heading, CIRCLE + number * 45.0 * MM)
        turn = (70.0 if number >= 0 else 110.0) * (1.0 if number % 2 == 0 else -1.0)
        tree.vessel(foot, [polar(foot, heading + turn, 0.8)], TWIG, VEIN)
    from_network = card_of(tree)
    labels = tree.drawn(**CANVAS)
    from_label = circle_of(labels)

    vein = anatomy.tree_labels(labels)[VEIN]
    between_junctions = sorted(
        len(branch.coords) for branch in vein.graph.branches if min(branch.ends) >= 0
    )
    blobs = 2.0 * 150.0 / UM  # a width of the trunk at each end of a piece
    assert len(between_junctions) == 5
    assert between_junctions[3] < blobs < between_junctions[4]

    assert from_network["widest_vein_um"] == pytest.approx(150.0)
    for size in ("all", "gt31um", "gt52um", "gt78um"):
        name = f"disc_circle_veins_{size}"
        assert from_label[name] == from_network[name] == 3, name
    assert from_label["widest_vein_um"] == pytest.approx(150.0, abs=BESIDE_A_JUNCTION_UM)


@pytest.mark.parametrize("goes_on", ["left", "right"])
def test_a_trunk_is_read_beyond_close_twigs_on_whichever_side_it_goes_on(
    goes_on: str,
) -> None:
    """Five twigs leave a trunk of 21 px 35 px apart, and on one side of them the trunk
    ends at once. A curve along the middle twig crosses the trunk where its pieces
    cannot be read: it is as wide as the trunk is where it goes on, two pieces away."""
    rows, cols = np.indices((240, 400))
    field = np.ones((240, 400), dtype=bool)
    trunk = (np.abs(rows - 120) <= 10) & (
        (cols <= 295) if goes_on == "left" else (cols >= 105)
    )
    twigs = np.zeros_like(trunk)
    for number, column in enumerate((130, 165, 200, 235, 270)):
        beside = (
            (rows > 30) & (rows < 120) if number % 2 == 0 else (rows > 120) & (rows < 210)
        )
        twigs |= (np.abs(cols - column) <= 1) & beside
    label = anatomy.measurable(trunk | twigs, field)
    # along the trunk: a stump, four pieces between twigs and the piece that can be read
    along_the_trunk = sorted(
        len(branch.coords)
        for branch in label.graph.branches
        if np.ptp(branch.coords[:, 1]) > 5
    )
    assert len(along_the_trunk) == 6 and along_the_trunk[4] < 2 * 21 < along_the_trunk[5]

    y = np.arange(5.0, 235.0, 0.5)
    crossed = anatomy.curve_crossings(label, field, np.full_like(y, 200.0), y)
    assert len(crossed) == 1
    assert crossed[0].width == pytest.approx(21.0, abs=0.3)


def test_a_piece_that_meets_nothing_readable_is_not_held_to_what_lies_beyond() -> None:
    """Two stubs leave a trunk of 25 px that is 15 px wide from a little beyond the
    second of them. A curve along the first stub crosses the trunk on pieces that
    cannot be read and that meet nothing there that can. The crossing is as wide as
    the trunk is at the place, and not as wide as the thinner trunk that can be read
    two pieces further on."""
    rows, cols = np.indices((240, 400))
    field = np.ones((240, 400), dtype=bool)
    wide = (np.abs(rows - 120) <= 12) & (cols >= 110) & (cols <= 215)
    thin = (np.abs(rows - 120) <= 7) & (cols > 215)
    beside = (rows >= 86) & (rows < 120)
    stubs = ((np.abs(cols - 150) <= 1) | (np.abs(cols - 200) <= 1)) & beside
    label = anatomy.measurable(wide | thin | stubs, field)
    # two stubs, a stump, the piece between the stubs and the piece that can be read
    lengths = sorted(len(branch.coords) for branch in label.graph.branches)
    assert len(lengths) == 5 and lengths[3] < 2 * 25 < lengths[4]

    y = np.arange(5.0, 235.0, 0.5)
    further_on = anatomy.curve_crossings(label, field, np.full_like(y, 300.0), y)
    assert [crossing.width for crossing in further_on] == [pytest.approx(15.0)]
    crossed = anatomy.curve_crossings(label, field, np.full_like(y, 150.0), y)
    assert len(crossed) == 1
    # twice the distance transform reads a stroke of 25 px as 26
    assert crossed[0].width == pytest.approx(26.0)


def test_a_trunk_that_a_run_reaches_at_a_junction_only_is_read_there() -> None:
    """A curve along a twig that passes through a trunk reaches the centreline of the
    twig and the pixels of the junction, and no pixel of the trunk's own centreline,
    which leaves the junction to either side. The trunk is one of the vessels that
    meet there, and the crossing is as wide as the trunk."""
    rows, cols = np.indices((200, 300))
    field = np.ones((200, 300), dtype=bool)
    trunk = np.abs(rows - 100) <= 10
    twig = (np.abs(cols - 150) <= 1) & (rows > 20) & (rows < 180)
    label = anatomy.measurable(trunk | twig, field)
    assert label.graph.n_nodes == 1 and (label.graph.node_labels > 0).sum() > 1
    y = np.arange(5.0, 195.0, 0.5)
    on_the_curve = label.chain[:, 149:152]
    along_the_trunk = [
        number
        for number, branch in enumerate(label.graph.branches)
        if np.ptp(branch.coords[:, 1]) > 50
    ]
    assert len(along_the_trunk) == 2 and not np.isin(on_the_curve, along_the_trunk).any()

    crossed = anatomy.curve_crossings(label, field, np.full_like(y, 150.0), y)
    assert len(crossed) == 1
    assert crossed[0].width == pytest.approx(21.0, abs=0.3)


@pytest.mark.parametrize(
    "twigs",
    [((40.0, 60.0, 1.2),), ((40.0, 60.0, 1.2), (-45.0, -120.0, 0.5))],
    ids=["one twig", "a twig on either side of the circle"],
)
def test_an_unassigned_trunk_with_a_branch_of_one_colour_keeps_its_width(
    twigs: Sequence[Tuple[float, float, float]],
) -> None:
    """An unassigned trunk from which red twigs leave is an artery, as its twigs say,
    and as wide as the trunk: a twig is no stroke beside a patch, on whichever side of
    the circle it leaves. Each of ``twigs`` leaves so many pixels beyond the circle,
    at such an angle to the trunk, and is so many mm long."""
    calibers = [110.0, 140.0, 90.0, 120.0, 70.0, 100.0]
    tree = trunks(ALTERNATING, calibers)
    heading = 47.0
    tree.vessel(DISC, [polar(DISC, heading, 3.0)], 160.0, ARTERY)
    for beyond, turn, length in twigs:
        foot = polar(DISC, heading, CIRCLE + beyond * MM)
        tree.vessel(foot, [polar(foot, heading + turn, length)], TWIG, ARTERY)
    from_network = card_of(tree)
    labels = tree.drawn(**CANVAS, unassigned=[len(ALTERNATING)])
    assert (labels.artery & labels.vein).sum() > 1000
    from_label = circle_of(labels)

    assert from_network["disc_circle_arteries_all"] == 4
    assert from_network["widest_artery_um"] == pytest.approx(160.0)
    for kind in ("arteries", "veins"):
        for size in ("all", "gt31um", "gt52um", "gt78um"):
            name = f"disc_circle_{kind}_{size}"
            assert from_label[name] == from_network[name], name
    assert from_label["widest_artery_um"] == pytest.approx(160.0, abs=3.0)
    assert from_label["widest_vein_um"] == pytest.approx(140.0, abs=3.0)


def test_a_trunk_that_is_handed_over_beyond_the_circle_is_of_its_colour_only() -> None:
    """A trunk that the label leaves unassigned to a point beyond the circle and paints
    red from there is an artery, and no vein: only the other colour joins the piece in
    the vein label."""
    calibers = [110.0, 140.0, 90.0, 120.0, 70.0, 100.0]
    tree = trunks(ALTERNATING, calibers)
    heading = 47.0
    handed_over = tree.vessel(DISC, [polar(DISC, heading, CIRCLE + 40 * MM)], 130.0, ARTERY)
    tree.vessel(handed_over, [polar(DISC, heading, 3.0)], 130.0, ARTERY)
    from_network = card_of(tree)
    labels = tree.drawn(**CANVAS, unassigned=[len(ALTERNATING)])
    from_label = circle_of(labels)

    assert from_network["disc_circle_arteries_all"] == 4
    assert from_network["disc_circle_veins_all"] == 3
    for kind in ("arteries", "veins"):
        for size in ("all", "gt31um", "gt52um", "gt78um"):
            name = f"disc_circle_{kind}_{size}"
            assert from_label[name] == from_network[name], name
    assert from_label["widest_artery_um"] == pytest.approx(130.0, abs=3.0)
    assert from_label["widest_vein_um"] == pytest.approx(140.0, abs=3.0)


def test_an_unassigned_vessel_between_two_arteries_is_no_trunk_of_the_alternation() -> None:
    """A wide vessel without a kind is left out where trunks are read in order around
    the disc: counted as an artery and as a vein it would stand beside an artery
    whichever of the two came first."""
    order = [ARTERY, ARTERY, VEIN, ARTERY, VEIN, VEIN]
    tree = trunks(order, [110.0, 100.0, 140.0, 90.0, 120.0, 130.0])
    assigned = circle_of(tree.drawn(**CANVAS))
    assert assigned["disc_circle_alternation"] == pytest.approx(4 / 6)
    tree.vessel(DISC, [polar(DISC, 45.0, 3.0)], 150.0, VEIN)
    from_label = circle_of(tree.drawn(**CANVAS, unassigned=[len(order)]))

    assert from_label["disc_circle_arteries_gt52um"] == 3.5
    assert from_label["disc_circle_veins_gt52um"] == 3.5
    assert from_label["disc_circle_alternation"] == pytest.approx(4 / 6)


def test_an_unassigned_twig_along_the_circle_is_read_whatever_its_length() -> None:
    """A twig without a kind that crosses the circle at a shallow angle lies on it for
    longer than the neighbourhood in which the label is looked at for its colour."""
    tree = trunks(ALTERNATING, [110.0, 140.0, 90.0, 120.0, 70.0, 100.0])
    assigned = circle_of(tree.drawn(**CANVAS))
    turns = np.arange(0.0, 31.0)
    path = [
        polar(DISC, 30.0 + turn, CIRCLE + (turn - 15.0) / 15.0 * 1.0 * MM) for turn in turns
    ]
    tree.vessel(path[0], path[1:], TWIG, ARTERY)
    labels = tree.drawn(**CANVAS, unassigned=[len(ALTERNATING)])
    from_label = circle_of(labels)

    assert card_of(tree)["disc_circle_arteries_all"] == 4
    for kind in ("arteries", "veins"):
        assert (
            from_label[f"disc_circle_{kind}_all"] == assigned[f"disc_circle_{kind}_all"] + 0.5
        )
        for size in ("gt31um", "gt52um", "gt78um"):
            name = f"disc_circle_{kind}_{size}"
            assert from_label[name] == assigned[name], name


def test_an_arcade_is_a_vein_and_not_a_vessel_without_a_kind() -> None:
    """At a station the arcade is the widest vessel that the label calls a vein: a wider
    one that it leaves unassigned is not read as the arcade."""
    tree = Tree()
    stations = (0.25, 0.5, 1.0, 1.5)
    above = [station_point(s, o) for s, o in zip(stations, (0.55, 0.75, 0.95, 1.0))]
    below = [station_point(s, o) for s, o in zip(stations, (-0.6, -0.7, -0.8, -0.85))]
    tree.vessel(station_point(0.1, 0.3), above + [station_point(1.7, 1.0)], 130.0, VEIN)
    tree.vessel(station_point(0.1, -0.3), below + [station_point(1.7, -0.85)], 110.0, VEIN)
    tree.vessel(station_point(0.1, 0.15), [station_point(1.7, 0.3)], 150.0, VEIN)
    canvas = dict(left=-4.5, right=6.0, bottom=-5.5, top=5.5)
    from_label = anatomy.label_card(tree.drawn(**canvas, unassigned=[2]))

    for station, up, down in zip(stations[:3], (0.55, 0.75, 0.95), (0.6, 0.7, 0.8)):
        assert from_label[f"superior_vein_offset_dfd_at_{station}"] == pytest.approx(
            up, abs=0.01
        )
        assert from_label[f"inferior_vein_offset_dfd_at_{station}"] == pytest.approx(
            down, abs=0.01
        )
    for station in stations:
        assert from_label[f"arcade_vein_caliber_um_at_{station}"] == pytest.approx(
            120.0, abs=3.0
        )


def test_the_spacing_of_arteries_and_veins_leaves_out_what_has_no_kind() -> None:
    """An unassigned twig is in both labels: read as an artery it would lie at no
    distance from a vein, itself."""
    tree = Tree()
    for k in range(6):
        vtype = ARTERY if k % 2 == 0 else VEIN
        tree.vessel((0.5, 1.5 - 0.5 * k), [(4.0, 1.5 - 0.5 * k)], 60.0, vtype)
    canvas = dict(left=-1.0, right=6.0, bottom=-2.5, top=3.0, disc=(9.0, 0.5))
    plain = anatomy.label_card(tree.drawn(**canvas))
    # three more vessels, of no kind, halfway between an artery and the vein above it
    for k in range(3):
        tree.vessel((0.5, 1.25 - 1.0 * k), [(4.0, 1.25 - 1.0 * k)], 60.0, ARTERY)
    with_twigs = anatomy.label_card(tree.drawn(**canvas, unassigned=[6, 7, 8]))

    stroke = float(anatomy.label_width_um(60.0)) / 1000.0
    dfd = float(np.hypot(9.0, 0.5))
    assert plain["artery_to_vein_spacing_dfd"] == pytest.approx(
        (0.5 - stroke / 2) / dfd, abs=0.002
    )
    # the arteries now have a vessel that is also in the vein label a quarter of a mm away
    assert with_twigs["artery_to_vein_spacing_dfd"] == pytest.approx(
        (0.25 - stroke / 2) / dfd, abs=0.002
    )
    assert with_twigs["artery_share_of_length"] == pytest.approx(0.5, abs=0.02)


def test_two_thin_strokes_that_cross_are_not_a_wide_vessel() -> None:
    """Where two strokes cross, a disc wider than either fits, on the spot only: the
    nearest wide vessel to the fovea is the one that is wide along its course."""
    thin, wide = true_caliber(36.0), true_caliber(52.0)
    tree = Tree()
    tree.vessel((-0.6, 0.2), [(0.6, 1.4)], thin, ARTERY)
    tree.vessel((-0.6, 1.4), [(0.6, 0.2)], thin, VEIN)
    tree.vessel((-2.0, 2.2), [(2.0, 2.2)], wide, VEIN)
    labels = tree.drawn(left=-3.0, right=6.0, bottom=-1.5, top=3.5)
    from_label, from_tree = anatomy.label_card(labels), card_of(tree)

    # a disc of 40 um does fit where the two strokes of 36 um cross
    depth = ndimage.distance_transform_edt(labels.vessel)
    crossing = (int(round(labels.fovea[1] - 0.8 / MM)), int(round(labels.fovea[0])))
    assert 2.0 * depth[crossing] * UM > 44.0
    assert from_tree["fovea_to_vessel_gt40um_dfd"] * DFD == pytest.approx(2.2 - 0.026)
    assert from_label["fovea_to_vessel_gt40um_dfd"] == pytest.approx(
        from_tree["fovea_to_vessel_gt40um_dfd"], abs=1.5 * MM / DFD
    )
    assert from_label["fovea_to_vessel_dfd"] == pytest.approx(
        from_tree["fovea_to_vessel_dfd"], abs=1.5 * MM / DFD
    )
    assert np.isnan(from_label["fovea_to_vessel_gt60um_dfd"])


def test_the_share_of_the_arteries_is_of_the_length_that_has_a_kind() -> None:
    tree = Tree()
    for k, vtype in enumerate((ARTERY, VEIN, ARTERY)):
        tree.vessel((0.5, 1.0 - 0.5 * k), [(4.0, 1.0 - 0.5 * k)], 60.0, vtype)
    canvas = dict(left=-1.0, right=6.0, bottom=-2.5, top=3.0, disc=(9.0, 0.5))
    assert anatomy.label_card(tree.drawn(**canvas))["artery_share_of_length"] == (
        pytest.approx(2.0 / 3.0, abs=0.01)
    )
    # two more vessels of the same length, which the label gives to neither kind
    for k in range(2):
        tree.vessel((0.5, -0.5 - 0.5 * k), [(4.0, -0.5 - 0.5 * k)], 60.0, ARTERY)
    card = anatomy.label_card(tree.drawn(**canvas, unassigned=[3, 4]))
    assert card["artery_share_of_length"] == pytest.approx(2.0 / 3.0, abs=0.01)
    # they are vessels all the same: five now where there were three
    plain = anatomy.label_card(tree.drawn(**canvas))
    assert card["centreline_density_per_dfd"] == pytest.approx(
        plain["centreline_density_per_dfd"], rel=0.01
    )
    assert plain["artery_share_of_length"] == pytest.approx(4.0 / 5.0, abs=0.01)


def test_loops_of_a_label_are_the_crossings_of_its_two_trees() -> None:
    # an artery and a vein leave the disc together; the vein winds across the artery
    tree = Tree()
    tree.vessel(DISC, [(-2.5, DISC[1])], 80.0, ARTERY)
    path = zigzag((3.0, DISC[1]), crossings=5, pitch=1.0, swing=0.6)
    tree.vessel(DISC, path, 60.0, VEIN)
    labels = tree.drawn(left=-3.5, right=5.5, bottom=-1.5, top=2.5)
    rows, cols = np.indices(labels.vessel.shape)
    outside_disc = np.hypot(cols - labels.disc[0], rows - labels.disc[1]) > (
        anatomy.DISC_ZONE_DFD * labels.dfd_px
    )

    assert card_of(tree)["artery_vein_crossings"] == 5
    assert anatomy._enclosed_loops(labels, outside_disc) == 5
    # the loop next to the disc reaches out of the disc zone, where its crossing is;
    # a vein that never crosses the artery again closes no loop
    lone = Tree()
    lone.vessel(DISC, [(-2.5, DISC[1])], 80.0, ARTERY)
    lone.vessel(DISC, [(3.0, 1.5), (-2.5, 1.5)], 60.0, VEIN)
    assert (
        anatomy._enclosed_loops(
            lone.drawn(left=-3.5, right=5.5, bottom=-1.5, top=2.5), outside_disc
        )
        == 0
    )


def test_the_label_card_has_the_quantities_the_targets_are_measured_from(
    eye_cards: Tuple[dict, dict],
) -> None:
    _, from_label = eye_cards
    measured = {
        name for name, target in anatomy.targets().items() if target.kind == "measured"
    }

    assert measured <= set(from_label)


# ----------------------------------------------------------------------------
# with the HRF labels
# ----------------------------------------------------------------------------
def test_the_packaged_label_measurements_are_what_the_labels_give() -> None:
    frame = "07_h"
    reference = anatomy.hrf_reference()
    assert reference.attrs["field_of_view"] == observation.DEFAULT_FIELD
    try:
        labels = anatomy.hrf_labels(
            frame, download=False, field=reference.attrs["field_of_view"]
        )
    except reference_data.ReferenceDataUnavailable as error:
        pytest.skip(f"not cached: {error}")
    packaged = reference.loc[frame]
    card = anatomy.label_card(labels)

    assert labels.vessel.shape == observation.NATIVE_SHAPE
    # the artery/vein label is the vessel mask in colours, but for a few edge pixels
    assert ((labels.artery | labels.vein) ^ labels.vessel).mean() < 1e-4
    assert set(card) == set(packaged.index)
    for name, value in card.items():
        assert value == pytest.approx(packaged[name], rel=1e-9, abs=1e-12, nan_ok=True), name
