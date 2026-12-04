"""Image statistics of a vessel mask: one code path for expert masks and rendered eyes.

A simulated network is first drawn the way a camera and an expert labeller produce a mask
(:mod:`~vivarium_eye_vessels.vnv.observation`); from then on it is an image like any
other, and every number here is computed by the same function on a real HRF mask and on
that drawing::

    from vivarium_eye_vessels.vnv import structure

    image = structure.rendered_image(nodes, frame="07_h", seed=0)   # or real_image("07_h")
    values = structure.image_statistics(image)
    table = structure.z_table(values)          # against the 15 real eyes
    int((~table["in_real_range"]).sum())       # statistics outside the range of real eyes

**What is measured.** ``STATISTICS`` lists every statistic with the group it belongs to
and what it responds to. The groups: *density* (how much vessel), *caliber* (how wide),
*drawing* (how the mask breaks up, which is mostly the labeller and the reduction),
*topology* (trees or mesh), *layout* (where the wide vessels run relative to the disc and
the fovea), *voids* (how evenly tissue is covered) and *course* (how vessels bend).
Lengths that anatomy fixes are in units of the disc-fovea distance of the eye itself
(DFD), which does not carry the 5 % uncertainty of the image scale; calibers are read in
working pixels and quoted in um through ``observation.UM_PER_WORKING_PX``. The landmarks
come from :func:`observation.frame_landmarks` for a photograph and from
:func:`observation.network_landmarks` for a simulated eye.

**What these numbers are.** Diagnostics. A statistic outside the range of the 15 real
eyes names something to look at; a table without such statistics does not show that an
image looks like a retina. An earlier objective built from 33 image statistics placed a
model inside the distribution of real eyes that a blind panel rated 1.8 out of 10
against 9.3-9.5 for real masks. No composite score is defined here, and none should be
optimised: the arbiter of realism is the blind panel.

**The reference.** ``reference()`` holds the statistics of the 15 healthy HRF eyes (per
eye; mean, standard deviation with ddof = 1, and range follow from them) and their
wide-vessel layout maps. It is packaged (``data/hrf_structure_reference.json``), so that
simulations are compared without downloading anything; :func:`derive_reference` computes
it again from the masks, which are fetched and cached by
:mod:`~vivarium_eye_vessels.vnv.reference_data`, and ``write_reference`` stores it. The
layout correlation of a real eye is taken against the mean map of the other 14.

**Negative controls.** Images that are not retinas must be rejected, or the statistics
see nothing that matters. ``CONTROLS`` names five controls and, for each, the statistics
that must put it clearly outside the range of real eyes: random straight chords and a
lattice at the centreline density of a real eye, random sticks with the caliber mix of a
real eye, an otherwise realistic image with a trunk drawn through the fovea, and a
network whose vessels are dashed. The tests hold the statistics to that, and hold a real
eye left out of the reference to falling inside.

**What was left out, and why.**

- A box-counting dimension: across real eyes it is the centreline density restated
  (r = 0.99), it reads random sticks on target, and it moves by up to two between-eye
  standard deviations with the position of the image on the box grid.
- Fragments counted after bridging one-pixel gaps: that number followed the rule by
  which sub-pixel vessels were drawn, not the network. Fragmentation is reported in the
  *drawing* group and is to be read as a property of the drawing.
- The take-off angle of side branches at skeleton junctions: the difference between
  real and simulated eyes vanished when all three branches had to be 15 px long.
- The radial alignment of wide vessels about a disc estimated from the image, and the
  largest vessel-free disc near the frame centre: the first cannot tell an arcade from a
  hairpin, the second is a generic void. Layout is read from the true landmarks instead.
- Arc over chord from the 1 / sqrt(2) chain code: a straight vessel at 22.5 degrees to
  the pixel grid read 1.08. Lengths here come from a smoothed chain
  (:func:`chain_length`), which reads a straight line as 1.00 at every angle.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import ndimage
from skimage.morphology import skeletonize

from vivarium_eye_vessels.vnv import observation

REFERENCE_PATH = observation.DATA_DIRECTORY / "hrf_structure_reference.json"

EIGHT_CONNECTED = np.ones((3, 3), dtype=bool)
NEIGHBOUR_OFFSETS = ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1))

# Working pixels. A branch shorter than MIN_BRANCH_PX that ends free is a spur of the
# thinning, not a vessel.
MIN_BRANCH_PX = 5
SMOOTHING_WINDOW_PX = 5  # moving average that removes the staircase of a pixel chain
WIDE_PX = 4.0  # 2 x distance transform above which a centreline pixel is a wide vessel
ONE_PIXEL = 2.0  # 2 x distance transform of a vessel one pixel wide
SMALL_COMPONENT_PX = 40
MIN_LOOP_PX = 30
FIELD_EDGE_PX = 6  # a free end this close to the edge of the field is the field's doing
MIN_TORTUOSITY_CHORD_PX = 15.0
HAIRPIN_ARC_OVER_CHORD = 1.5

# Units of the disc-fovea distance.
DISC_ZONE_DFD = 0.25  # the optic disc and its rim, left out where trunks crowd
MACULA_ZONE_DFD = 0.30  # the vessel-free macula, left out of the void statistics
TREE_DISC_ZONE_DFD = 0.30  # each tree alone is read outside this distance from the disc
WEDGE_DFD = (0.25, 0.90)  # papillomacular wedge: distances from the disc centre
WEDGE_HALF_ANGLE_DEG = 25.0
DISC_ANNULUS_DFD = (0.25, 0.75)  # where the direction in which trunks leave the disc is read
TRUNK_ANNULI_DFD = ((0.2, 0.5), (0.5, 1.0), (1.0, 1.5), (1.5, 2.1))
TRUNK_TOP_SHARE = 0.05  # the widest 5 % of the centreline of an annulus are its trunks
MIN_ANNULUS_PX = 30
TURNING_BASELINE_DFD = 0.13  # 30 working px in the mean real eye
MIN_TRACKED_PATH_DFD = 0.53
MAX_CONTINUATION_TURN_DEG = 40.0
MAX_CONTINUATION_CALIBER_RATIO = 2.2

# The layout map: wide-vessel density in the frame of the eye (fovea at the origin, x
# towards the optic disc, y superior, lengths in DFD), on the part of that frame which
# every one of the 15 photographs images.
LAYOUT_X_DFD = np.round(np.arange(-1.6, 1.5001, 0.1), 3)
LAYOUT_Y_DFD = np.round(np.arange(-1.1, 1.2001, 0.1), 3)
LAYOUT_SMOOTHING_DFD = 0.09
LAYOUT_OPENING_PX = 4  # vessels at least this wide in both directions make the map
MIN_LAYOUT_CELLS = 50
LAYOUT_DECIMALS = 4  # the maps of the reference are kept, and stored, to this precision

# Relative: a value that equals the smallest or largest real value up to floating-point
# rounding is inside the range (quantised statistics sit exactly on such values).
RANGE_ROUNDING = 1e-9


@dataclass(frozen=True)
class Statistic:
    """What one image statistic is: its group, its unit and what it responds to."""

    group: str
    unit: str
    description: str


STATISTICS: dict[str, Statistic] = {
    "vessel_area_share": Statistic(
        "density", "share of field", "vessel pixels over pixels of the field of view"
    ),
    "centreline_density_per_dfd": Statistic(
        "density",
        "DFD per DFD^2",
        "centreline length over field area, times the disc-fovea distance",
    ),
    "mean_caliber_um": Statistic(
        "caliber", "um", "vessel area over centreline length: free of pixel quantisation"
    ),
    "caliber_p50_um": Statistic(
        "caliber", "um", "median over the centreline of 2 x distance transform"
    ),
    "caliber_p90_um": Statistic("caliber", "um", "90th percentile of the same"),
    "caliber_p99_um": Statistic("caliber", "um", "99th percentile: the trunks"),
    "one_pixel_share": Statistic(
        "caliber", "share of centreline", "centreline in vessels one working pixel wide"
    ),
    "wide_share": Statistic(
        "caliber", "share of centreline", "centreline in vessels wider than 4 working pixels"
    ),
    "components_per_dfd2": Statistic(
        "drawing", "per DFD^2", "connected pieces of the mask per area of field"
    ),
    "small_component_share": Statistic(
        "drawing", "share of vessel pixels", "vessel pixels in pieces smaller than 40 px"
    ),
    "free_ends_per_dfd": Statistic(
        "topology", "per DFD", "free ends inside the field per centreline length"
    ),
    "junctions_per_dfd": Statistic(
        "topology", "per DFD", "branch points and crossings per centreline length"
    ),
    "terminal_branch_share": Statistic(
        "topology",
        "share of branches",
        "branches with one free end among branches with at least one junction: about "
        "0.45 in a tree, near zero in a mesh",
    ),
    "loops_per_dfd2": Statistic(
        "topology",
        "per DFD^2",
        "background regions enclosed by vessels per area of field: in a real mask these "
        "are the artery-vein crossings",
    ),
    "single_tree_cycles_per_junction": Statistic(
        "topology",
        "per junction",
        "cycles of the artery skeleton alone and of the vein skeleton alone, per junction, "
        "outside the disc: a tree has none",
    ),
    "fovea_to_vessel_dfd": Statistic(
        "layout", "DFD", "distance from the fovea to the nearest vessel pixel"
    ),
    "fovea_to_wide_vessel_dfd": Statistic(
        "layout", "DFD", "distance from the fovea to the nearest wide centreline"
    ),
    "papillomacular_wide_per_dfd": Statistic(
        "layout",
        "DFD per DFD^2",
        "wide centreline in the wedge between disc and fovea, per area of the wedge",
    ),
    "wide_vertical_share_at_disc": Statistic(
        "layout",
        "share",
        "wide centreline 0.25-0.75 DFD from the disc that lies within 45 degrees of the "
        "perpendicular to the disc-fovea axis: trunks leave the disc up and down",
    ),
    "layout_correlation": Statistic(
        "layout",
        "correlation",
        "wide-vessel density map in the frame of the eye against the mean map of real "
        "eyes (of the other 14 for a real eye)",
    ),
    **{
        f"trunk_caliber_um_{low}_{high}dfd": Statistic(
            "layout",
            "um",
            f"mean caliber of the widest 5 % of the centreline {low}-{high} DFD from the "
            "disc: the taper of the trunks",
        )
        for low, high in TRUNK_ANNULI_DFD
    },
    "void_median_dfd": Statistic(
        "voids", "DFD", "median distance from tissue to the nearest centreline"
    ),
    "void_p95_dfd": Statistic("voids", "DFD", "95th percentile of that distance"),
    "void_max_dfd": Statistic(
        "voids", "DFD", "largest such distance: the radius of the largest bare patch"
    ),
    "void_heterogeneity": Statistic(
        "voids",
        "ratio",
        "95th percentile over median of that distance: clutter beside bare patches",
    ),
    "wide_turning_deg": Statistic(
        "course",
        "degrees",
        "mean change of heading of wide vessels, followed through junctions, between "
        "successive chords of 0.13 DFD",
    ),
    "branch_tortuosity_median": Statistic(
        "course", "ratio", "median arc over chord of the branches of the centreline"
    ),
    "hairpin_share": Statistic(
        "course", "share of branches", "branches whose arc is more than 1.5 chords"
    ),
}

GROUPS: tuple[str, ...] = (
    "density",
    "caliber",
    "drawing",
    "topology",
    "layout",
    "voids",
    "course",
)


# ----------------------------------------------------------------------------
# images
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class VesselImage:
    """A vessel mask at working resolution with what is needed to measure it.

    ``binary`` is the vessel image and ``fov`` the field of view of the camera.
    ``landmarks`` holds the fovea and the optic disc in working pixels (``fovea_col``,
    ``fovea_row``, ``disc_col``, ``disc_row``, ``dfd``, ``disc_on_right``), as
    :func:`observation.frame_landmarks` and :func:`observation.network_landmarks` return
    them. ``artery`` and ``vein`` are the images of each tree where they are known.
    """

    binary: np.ndarray
    fov: np.ndarray
    landmarks: Mapping[str, float | bool]
    artery: np.ndarray | None = None
    vein: np.ndarray | None = None
    name: str = ""


def real_image(
    frame: str, download: bool = True, field: str = observation.DEFAULT_FIELD
) -> VesselImage:
    """The expert mask of one HRF photograph, with its artery and vein labels, under
    the field of view ``field`` (:func:`observation.native_fov`).

    Raises ``reference_data.ReferenceDataUnavailable`` when the masks or the labels are
    neither cached nor, with ``download``, obtainable.
    """
    fov = observation.working_fov(frame, field)
    artery, vein = observation.real_artery_vein(frame, download=download)
    return VesselImage(
        binary=observation.real_mask(frame, download=download) & fov,
        fov=fov,
        landmarks=observation.frame_landmarks(frame),
        artery=artery & fov,
        vein=vein & fov,
        name=frame,
    )


def rendered_image(
    nodes: pd.DataFrame,
    frame: str = "01_h",
    seed: int = 0,
    params: dict | None = None,
    field: str = observation.DEFAULT_FIELD,
) -> VesselImage:
    """A node table drawn as an expert mask of the photograph ``frame`` would show it.

    ``artery`` and ``vein`` hold every vessel that is drawn by its true kind, not as an
    artery/vein labeller would have coloured it: unlike the labels of a real image, they
    hold nothing unassigned. The arguments are those of :func:`observation.render`.
    """
    images = observation.render(nodes, frame, seed, params, field=field, labels=False)
    return VesselImage(
        binary=images["all"],
        fov=images["fov"],
        landmarks=observation.network_landmarks(nodes, frame),
        artery=images["artery"],
        vein=images["vein"],
        name=f"rendered in {frame}",
    )


def eye_frame(
    shape: tuple[int, int], landmarks: Mapping[str, float | bool]
) -> tuple[np.ndarray, np.ndarray]:
    """Coordinates of every pixel in the frame of the eye, in disc-fovea distances.

    The fovea is the origin, x points to the side of the optic disc (so a left eye is
    mirrored) and y is superior. The image is not rotated.
    """
    rows, cols = np.indices(shape, dtype=float)
    side = 1.0 if landmarks["disc_on_right"] else -1.0
    dfd = float(landmarks["dfd"])
    x = side * (cols - float(landmarks["fovea_col"])) / dfd
    y = (float(landmarks["fovea_row"]) - rows) / dfd
    return x, y


def _disc_in_eye_frame(landmarks: Mapping[str, float | bool]) -> tuple[float, float]:
    side = 1.0 if landmarks["disc_on_right"] else -1.0
    dfd = float(landmarks["dfd"])
    return (
        side * (float(landmarks["disc_col"]) - float(landmarks["fovea_col"])) / dfd,
        (float(landmarks["fovea_row"]) - float(landmarks["disc_row"])) / dfd,
    )


# ----------------------------------------------------------------------------
# centreline and its graph
# ----------------------------------------------------------------------------
def neighbour_counts(skeleton: np.ndarray) -> np.ndarray:
    """Number of 8-connected centreline neighbours of every pixel."""
    counts = ndimage.convolve(
        skeleton.astype(np.int16), np.ones((3, 3), dtype=np.int16), mode="constant", cval=0
    )
    return counts - skeleton


def thin(binary: np.ndarray) -> np.ndarray:
    """A vessel image thinned to lines one pixel wide (Lee et al.), as booleans."""
    return skeletonize(np.asarray(binary, dtype=bool), method="lee").astype(bool)


def centreline(binary: np.ndarray) -> np.ndarray:
    """The centreline of a vessel image: thinned, then pruned of the spurs of thinning.

    Thinning is by the method of Lee et al.; the default method of scikit-image erases
    bands that run exactly diagonally. A spur is a branch shorter than ``MIN_BRANCH_PX``
    that ends free and touches a junction. Removing spurs can expose new ones, so the
    pass repeats a few times.
    """
    skeleton = thin(binary)
    for _ in range(3):
        counts = neighbour_counts(skeleton)
        junctions = skeleton & (counts >= 3)
        labels, n_labels = ndimage.label(skeleton & ~junctions, structure=EIGHT_CONNECTED)
        if n_labels == 0:
            break
        index = np.arange(1, n_labels + 1)
        sizes = np.bincount(labels.ravel(), minlength=n_labels + 1)[1:]
        has_end = ndimage.maximum(skeleton & (counts == 1), labels, index=index) > 0
        beside_junction = ndimage.binary_dilation(junctions, structure=EIGHT_CONNECTED)
        touches = ndimage.maximum(beside_junction, labels, index=index) > 0
        spur = (sizes < MIN_BRANCH_PX) & has_end & touches
        if not spur.any():
            break
        skeleton = thin(skeleton & ~np.isin(labels, index[spur]))
    return skeleton


def smooth_chain(coords: np.ndarray, window: int = SMOOTHING_WINDOW_PX) -> np.ndarray:
    """An ordered pixel chain with its staircase averaged out; the end points stay."""
    coords = np.asarray(coords, dtype=float)
    if len(coords) < 3:
        return coords
    window = min(window, len(coords) if len(coords) % 2 else len(coords) - 1)
    if window < 3:
        return coords
    pad = window // 2
    padded = np.vstack(
        [np.repeat(coords[:1], pad, axis=0), coords, np.repeat(coords[-1:], pad, axis=0)]
    )
    kernel = np.ones(window) / window
    smooth = np.column_stack(
        [np.convolve(padded[:, axis], kernel, mode="valid") for axis in range(2)]
    )
    smooth[0], smooth[-1] = coords[0], coords[-1]
    return smooth


def chain_length(coords: np.ndarray) -> float:
    """Length of an ordered pixel chain, without the bias of a chain code.

    Summing steps of 1 and sqrt(2) over-measures a straight line by up to 8 %,
    depending on its angle to the pixel grid. The length of the smoothed chain reads a
    straight line within 0.5 % at every angle.
    """
    smooth = smooth_chain(coords)
    if len(smooth) < 2:
        return 0.0
    return float(np.hypot(*np.diff(smooth, axis=0).T).sum())


def arc_over_chord(coords: np.ndarray) -> float:
    """Arc length over chord of an ordered pixel chain (NaN for a chain without chord)."""
    coords = np.asarray(coords, dtype=float)
    chord = float(np.hypot(*(coords[-1] - coords[0]))) if len(coords) > 1 else 0.0
    return chain_length(coords) / chord if chord > 0 else float("nan")


@dataclass
class Branch:
    """A stretch of centreline between two junctions, or between a junction and an end."""

    coords: np.ndarray  # (n, 2) ordered (row, column) pixels
    ends: tuple[int, int]  # junction at each end; -1 for a free end
    diameter: float  # median of 2 x distance transform along the chain, px
    length: float  # px, from the smoothed chain

    @property
    def n_free_ends(self) -> int:
        return int(self.ends[0] < 0) + int(self.ends[1] < 0)


@dataclass
class SkeletonGraph:
    """The centreline of a vessel image as a graph of junctions and branches."""

    branches: list[Branch]
    n_nodes: int
    node_centres: np.ndarray  # (n_nodes, 2) centre of every junction (row, column)
    node_labels: np.ndarray  # image: 1 + junction index at junction pixels, else 0
    skeleton: np.ndarray
    diameter: np.ndarray  # image: 2 x distance transform of the vessel image
    incident: list[list[tuple[int, int]]] = field(default_factory=list)

    @property
    def length(self) -> float:
        """Total centreline length in pixels."""
        return float(sum(branch.length for branch in self.branches))

    @property
    def n_cycles(self) -> int:
        """Independent cycles: edges - nodes + connected pieces that hold a junction."""
        if self.n_nodes == 0:
            return 0
        labels, _ = ndimage.label(self.skeleton, structure=EIGHT_CONNECTED)
        pieces = len(np.unique(labels[self.node_labels > 0]))
        edges = sum(1 for branch in self.branches if branch.n_free_ends == 0)
        return edges - self.n_nodes + pieces


def _ordered_chain(pixels: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """The pixels of one 8-connected chain in order, from one end to the other.

    A diagonal link between two pixels that share an orthogonal neighbour is not walked,
    so a staircase is followed step by step.
    """
    members = set(pixels)
    links: dict[tuple[int, int], list[tuple[int, int]]] = {}
    for row, col in pixels:
        linked = []
        for d_row, d_col in NEIGHBOUR_OFFSETS:
            other = (row + d_row, col + d_col)
            if other not in members:
                continue
            if (
                d_row
                and d_col
                and ((row + d_row, col) in members or (row, col + d_col) in members)
            ):
                continue
            linked.append(other)
        links[(row, col)] = linked
    start = min(pixels, key=lambda pixel: (len(links[pixel]), pixel))
    chain, seen = [start], {start}
    while True:
        following = [pixel for pixel in links[chain[-1]] if pixel not in seen]
        if not following:
            return chain
        chain.append(following[0])
        seen.add(following[0])


def skeleton_graph(
    binary: np.ndarray, skeleton: np.ndarray | None = None, diameter: np.ndarray | None = None
) -> SkeletonGraph:
    """Junctions (clusters of centreline pixels with three or more neighbours) and the
    ordered pixel chains between them.

    ``skeleton`` defaults to :func:`centreline` of ``binary`` and ``diameter``, from
    which calibers are read, to twice the distance transform of ``binary``.
    """
    binary = np.asarray(binary, dtype=bool)
    if skeleton is None:
        skeleton = centreline(binary)
    if diameter is None:
        diameter = 2.0 * ndimage.distance_transform_edt(binary)
    junction = skeleton & (neighbour_counts(skeleton) >= 3)
    node_labels, n_nodes = ndimage.label(junction, structure=EIGHT_CONNECTED)
    branch_labels, n_branches = ndimage.label(skeleton & ~junction, structure=EIGHT_CONNECTED)

    rows, cols = np.nonzero(branch_labels)
    labels = branch_labels[rows, cols]
    order = np.argsort(labels, kind="stable")
    rows, cols, labels = rows[order], cols[order], labels[order]
    bounds = np.searchsorted(labels, np.arange(1, n_branches + 2))
    padded = np.pad(node_labels, 1)

    def nodes_beside(pixel: tuple[int, int]) -> list[int]:
        window = padded[pixel[0] : pixel[0] + 3, pixel[1] : pixel[1] + 3]
        return [int(label) - 1 for label in np.unique(window[window > 0])]

    branches: list[Branch] = []
    incident: list[list[tuple[int, int]]] = [[] for _ in range(n_nodes)]
    for first, last in zip(bounds[:-1].tolist(), bounds[1:].tolist()):
        chain = _ordered_chain(
            list(zip(rows[first:last].tolist(), cols[first:last].tolist()))
        )
        beside_first, beside_last = nodes_beside(chain[0]), nodes_beside(chain[-1])
        if len(chain) == 1:
            ends = (
                beside_first[0] if beside_first else -1,
                beside_first[1] if len(beside_first) > 1 else -1,
            )
        else:
            start = beside_first[0] if beside_first else -1
            others = [node for node in beside_last if node != start] or beside_last
            ends = (start, others[0] if others else -1)
        coords = np.asarray(chain, dtype=np.int64)
        branch = Branch(
            coords=coords,
            ends=ends,
            diameter=float(np.median(diameter[coords[:, 0], coords[:, 1]])),
            length=chain_length(coords) + sum(1.0 for node in ends if node >= 0),
        )
        for end, node in enumerate(ends):
            if node >= 0:
                incident[node].append((len(branches), end))
        branches.append(branch)

    node_rows, node_cols = np.nonzero(node_labels)
    node = node_labels[node_rows, node_cols] - 1
    sizes = np.maximum(np.bincount(node, minlength=n_nodes), 1)
    centres = np.column_stack(
        [
            np.bincount(node, weights=node_rows, minlength=n_nodes) / sizes,
            np.bincount(node, weights=node_cols, minlength=n_nodes) / sizes,
        ]
    )
    return SkeletonGraph(
        branches=branches,
        n_nodes=n_nodes,
        node_centres=centres,
        node_labels=node_labels,
        skeleton=skeleton,
        diameter=diameter,
        incident=incident,
    )


def end_direction(
    coords: np.ndarray, at_start: bool, skip: int = 2, span: int = 10
) -> np.ndarray:
    """Unit vector (row, column) pointing away from one end of a chain, read over the
    pixels ``skip`` to ``skip + span`` from that end. Zero for a chain too short to tell."""
    chain = coords if at_start else coords[::-1]
    if len(chain) < 4:
        return np.zeros(2)
    stretch = chain if len(chain) < skip + 4 else chain[skip : skip + span]
    direction = stretch[-1].astype(float) - stretch[0].astype(float)
    norm = float(np.hypot(*direction))
    return direction / norm if norm > 0 else np.zeros(2)


def tracked_paths(graph: SkeletonGraph, min_branch_px: int = 6) -> list[np.ndarray]:
    """Vessels followed through junctions: ordered pixel chains (n, 2).

    At a junction two branches are one vessel when one continues the other: the pair
    that turns least is joined first, and only pairs that turn less than
    ``MAX_CONTINUATION_TURN_DEG`` with calibers within a factor of
    ``MAX_CONTINUATION_CALIBER_RATIO`` are joined at all.
    """
    branches = graph.branches
    link: dict[tuple[int, int], tuple[int, int]] = {}
    for attached in graph.incident:
        usable = [
            (index, end)
            for index, end in attached
            if len(branches[index].coords) >= min_branch_px
        ]
        candidates = []
        for a, (index_a, end_a) in enumerate(usable):
            for index_b, end_b in usable[a + 1 :]:
                if index_a == index_b:
                    continue
                out_a = end_direction(branches[index_a].coords, end_a == 0)
                out_b = end_direction(branches[index_b].coords, end_b == 0)
                if not out_a.any() or not out_b.any():
                    continue
                turn = np.degrees(np.arccos(np.clip(-float(out_a @ out_b), -1.0, 1.0)))
                calibers = sorted((branches[index_a].diameter, branches[index_b].diameter))
                if turn <= MAX_CONTINUATION_TURN_DEG and calibers[
                    1
                ] <= MAX_CONTINUATION_CALIBER_RATIO * max(calibers[0], 1e-6):
                    candidates.append((turn, (index_a, end_a), (index_b, end_b)))
        joined: set[tuple[int, int]] = set()
        for _, first, second in sorted(candidates, key=lambda candidate: candidate[0]):
            if first in joined or second in joined:
                continue
            joined.update((first, second))
            link[first], link[second] = second, first

    paths, visited = [], set()
    for index, branch in enumerate(branches):
        if index in visited or len(branch.coords) < min_branch_px:
            continue
        # walk back to one extremity of the vessel, then forward along all of it
        current, end, seen = index, 0, {index}
        while (current, end) in link and link[(current, end)][0] not in seen:
            current, entered = link[(current, end)]
            end = 1 - entered
            seen.add(current)
        leaving, pieces, walked = 1 - end, [], set()
        while True:
            walked.add(current)
            coords = branches[current].coords
            pieces.append(coords if leaving == 1 else coords[::-1])
            if (current, leaving) not in link or link[(current, leaving)][0] in walked:
                break
            current, entered = link[(current, leaving)]
            leaving = 1 - entered
        visited.update(walked)
        paths.append(np.vstack(pieces))
    return paths


def resample_chain(coords: np.ndarray, step: float = 1.0, window: int = 9) -> np.ndarray:
    """A smoothed pixel chain as points ``step`` pixels apart along its length."""
    smooth = smooth_chain(coords, window)
    if len(smooth) < 2:
        return smooth
    arc = np.r_[0.0, np.cumsum(np.hypot(*np.diff(smooth, axis=0).T))]
    if arc[-1] < step:
        return smooth
    along = np.arange(0.0, arc[-1], step)
    return np.column_stack([np.interp(along, arc, smooth[:, axis]) for axis in range(2)])


def path_turning_deg(points: np.ndarray, baseline: float) -> tuple[float, int]:
    """Sum of the absolute changes of heading (degrees) between successive chords of
    ``baseline`` points along a path sampled at unit spacing, and the number of changes."""
    step = max(int(round(baseline)), 1)
    chords = np.diff(points[::step], axis=0)
    if len(chords) < 2:
        return 0.0, 0
    heading = np.arctan2(chords[:, 0], chords[:, 1])
    turns = np.angle(np.exp(1j * np.diff(heading)))
    return float(np.degrees(np.abs(turns).sum())), len(turns)


# ----------------------------------------------------------------------------
# statistics
# ----------------------------------------------------------------------------
def enclosed_regions(binary: np.ndarray, fov: np.ndarray) -> np.ndarray:
    """Areas (px) of the background regions that vessels enclose completely.

    Background is 4-connected against 8-connected vessels; a region that reaches the
    edge of the field of view or of the image is open.
    """
    background = ~binary & fov
    labels, n_regions = ndimage.label(background)
    if n_regions == 0:
        return np.zeros(0)
    rim = ndimage.binary_dilation(~fov, structure=EIGHT_CONNECTED) & fov
    rim[0, :] = rim[-1, :] = rim[:, 0] = rim[:, -1] = True
    open_regions = np.unique(labels[rim & background])
    areas = np.bincount(labels.ravel(), minlength=n_regions + 1)[1:].astype(float)
    enclosed = np.ones(n_regions, dtype=bool)
    enclosed[open_regions[open_regions > 0] - 1] = False
    return areas[enclosed]


def layout_map(image: VesselImage) -> np.ndarray:
    """Smoothed density of wide vessels on the common grid of the eye frame.

    Rows follow ``LAYOUT_Y_DFD`` and columns ``LAYOUT_X_DFD``; NaN where the camera did
    not image. Wide means at least ``LAYOUT_OPENING_PX`` across in both directions.
    """
    binary = image.binary & image.fov
    opening = np.ones((LAYOUT_OPENING_PX, LAYOUT_OPENING_PX), dtype=bool)
    wide = ndimage.binary_opening(binary, structure=opening)
    dfd = float(image.landmarks["dfd"])
    sigma = LAYOUT_SMOOTHING_DFD * dfd
    vessel = ndimage.gaussian_filter(wide.astype(float), sigma, mode="constant")
    imaged = ndimage.gaussian_filter(image.fov.astype(float), sigma, mode="constant")
    density = np.where(imaged > 0.5, vessel / np.maximum(imaged, 1e-9), np.nan)
    side = 1.0 if image.landmarks["disc_on_right"] else -1.0
    grid_x, grid_y = np.meshgrid(LAYOUT_X_DFD, LAYOUT_Y_DFD)
    cols = float(image.landmarks["fovea_col"]) + side * grid_x * dfd
    rows = float(image.landmarks["fovea_row"]) - grid_y * dfd
    inside = (
        (rows >= 0)
        & (rows <= binary.shape[0] - 1)
        & (cols >= 0)
        & (cols <= binary.shape[1] - 1)
    )
    nearest_row = np.clip(np.rint(rows), 0, binary.shape[0] - 1).astype(int)
    nearest_col = np.clip(np.rint(cols), 0, binary.shape[1] - 1).astype(int)
    return np.where(inside, density[nearest_row, nearest_col], np.nan)


def map_correlation(first: np.ndarray, second: np.ndarray) -> float:
    """Correlation of two layout maps over the cells both have.

    NaN when they share too few cells; zero when one of them is flat there (an image
    without wide vessels has no layout to agree with).
    """
    both = np.isfinite(first) & np.isfinite(second)
    if both.sum() < MIN_LAYOUT_CELLS:
        return float("nan")
    a, b = first[both], second[both]
    if a.std() == 0 or b.std() == 0:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


def single_tree_cycles(image: VesselImage) -> tuple[int, int]:
    """Cycles and junctions of the artery skeleton alone plus the vein skeleton alone,
    outside ``TREE_DISC_ZONE_DFD`` of the disc centre (where trunks overlap)."""
    if image.artery is None or image.vein is None:
        raise ValueError("The image has no artery and vein images.")
    x, y = eye_frame(image.binary.shape, image.landmarks)
    disc_x, disc_y = _disc_in_eye_frame(image.landmarks)
    region = image.fov & (np.hypot(x - disc_x, y - disc_y) > TREE_DISC_ZONE_DFD)
    cycles = junctions = 0
    for tree in (image.artery, image.vein):
        graph = skeleton_graph(tree & region)
        cycles += graph.n_cycles
        junctions += graph.n_nodes
    return cycles, junctions


def image_statistics(
    image: VesselImage, layout_reference: np.ndarray | None = None
) -> dict[str, float]:
    """Every statistic of ``STATISTICS`` for one vessel image.

    ``layout_reference`` is the map that ``layout_correlation`` is taken against; it
    defaults to the mean map of the 15 real eyes of the packaged reference. A statistic
    that cannot be measured on the image (no wide vessel, no artery and vein images) is
    NaN.
    """
    fov = np.asarray(image.fov, dtype=bool)
    binary = np.asarray(image.binary, dtype=bool) & fov
    dfd = float(image.landmarks["dfd"])
    um = observation.UM_PER_WORKING_PX
    field_px = float(fov.sum())
    field_dfd2 = field_px / dfd**2
    values = {name: float("nan") for name in STATISTICS}

    graph = skeleton_graph(binary)
    skeleton, diameter = graph.skeleton, graph.diameter
    length = graph.length
    values["vessel_area_share"] = float(binary.sum() / field_px)
    values["centreline_density_per_dfd"] = length / field_px * dfd
    if length <= 0:
        return values
    calibers = diameter[skeleton]
    values["mean_caliber_um"] = float(binary.sum() / length * um)
    for percentile in (50, 90, 99):
        values[f"caliber_p{percentile}_um"] = float(np.percentile(calibers, percentile) * um)
    values["one_pixel_share"] = float((calibers <= ONE_PIXEL).mean())
    values["wide_share"] = float((calibers > WIDE_PX).mean())

    # drawing: how the mask breaks up
    labels, n_components = ndimage.label(binary, structure=EIGHT_CONNECTED)
    sizes = np.bincount(labels.ravel(), minlength=n_components + 1)[1:]
    values["components_per_dfd2"] = n_components / field_dfd2
    values["small_component_share"] = float(
        sizes[sizes < SMALL_COMPONENT_PX].sum() / binary.sum()
    )

    # topology
    inner = ndimage.binary_erosion(fov, iterations=FIELD_EDGE_PX)
    free_ends = 0
    for branch in graph.branches:
        for end, node in enumerate(branch.ends):
            row, col = branch.coords[0] if end == 0 else branch.coords[-1]
            if node < 0 and inner[row, col]:
                free_ends += 1
    length_dfd = length / dfd
    values["free_ends_per_dfd"] = free_ends / length_dfd
    values["junctions_per_dfd"] = graph.n_nodes / length_dfd
    countable = [branch for branch in graph.branches if len(branch.coords) >= MIN_BRANCH_PX]
    terminal = sum(1 for branch in countable if branch.n_free_ends == 1)
    internal = sum(1 for branch in countable if branch.n_free_ends == 0)
    if terminal + internal:
        values["terminal_branch_share"] = terminal / (terminal + internal)
    loops = enclosed_regions(binary, fov)
    values["loops_per_dfd2"] = float((loops >= MIN_LOOP_PX).sum()) / field_dfd2
    if image.artery is not None and image.vein is not None:
        cycles, junctions = single_tree_cycles(image)
        if junctions:
            values["single_tree_cycles_per_junction"] = cycles / junctions

    # layout, from the landmarks
    x, y = eye_frame(binary.shape, image.landmarks)
    disc_x, disc_y = _disc_in_eye_frame(image.landmarks)
    from_fovea = np.hypot(x, y)
    from_disc = np.hypot(x - disc_x, y - disc_y)
    wide = skeleton & (diameter > WIDE_PX)
    values["fovea_to_vessel_dfd"] = (
        float(from_fovea[binary].min()) if binary.any() else np.nan
    )
    if wide.any():
        values["fovea_to_wide_vessel_dfd"] = float(from_fovea[wide].min())
    # angle about the disc, measured from the direction of the fovea
    to_fovea = np.arctan2(-disc_y, -disc_x)
    about_disc = np.angle(np.exp(1j * (np.arctan2(y - disc_y, x - disc_x) - to_fovea)))
    wedge = (
        fov
        & (from_disc > WEDGE_DFD[0])
        & (from_disc < WEDGE_DFD[1])
        & (np.abs(about_disc) < np.radians(WEDGE_HALF_ANGLE_DEG))
    )
    if wedge.any():
        values["papillomacular_wide_per_dfd"] = float(
            (wide & wedge).sum() / wedge.sum() * dfd
        )
    annulus = wide & (from_disc > DISC_ANNULUS_DFD[0]) & (from_disc < DISC_ANNULUS_DFD[1])
    if annulus.any():
        values["wide_vertical_share_at_disc"] = float(
            (np.abs(np.sin(about_disc[annulus])) > np.abs(np.cos(about_disc[annulus]))).mean()
        )
    if layout_reference is None:
        layout_reference = reference().mean_layout_map()
    values["layout_correlation"] = map_correlation(layout_map(image), layout_reference)
    for low, high in TRUNK_ANNULI_DFD:
        widths = np.sort(diameter[skeleton & (from_disc >= low) & (from_disc < high)])
        if len(widths) >= MIN_ANNULUS_PX:
            top = max(int(len(widths) * TRUNK_TOP_SHARE), 1)
            values[f"trunk_caliber_um_{low}_{high}dfd"] = float(widths[-top:].mean() * um)

    # voids: tissue outside the macula and the disc that no field edge is nearer to.
    # The frame cuts the field straight at its first and its last row: those cuts are
    # edges too, which a distance transform sees only in an image with a border.
    clearance = ndimage.distance_transform_edt(~skeleton)
    to_edge = ndimage.distance_transform_edt(np.pad(fov, 1))[1:-1, 1:-1]
    tissue = (
        fov
        & (to_edge > clearance)
        & (from_fovea > MACULA_ZONE_DFD)
        & (from_disc > DISC_ZONE_DFD)
    )
    if tissue.any():
        distances = clearance[tissue] / dfd
        median, p95 = np.percentile(distances, [50, 95])
        values["void_median_dfd"] = float(median)
        values["void_p95_dfd"] = float(p95)
        values["void_max_dfd"] = float(distances.max())
        values["void_heterogeneity"] = float(p95 / median) if median > 0 else np.nan

    # course
    baseline = TURNING_BASELINE_DFD * dfd
    turned, changes = 0.0, 0
    for path in tracked_paths(graph):
        if np.median(diameter[path[:, 0], path[:, 1]]) <= WIDE_PX:
            continue
        points = resample_chain(path)
        if len(points) < MIN_TRACKED_PATH_DFD * dfd:
            continue
        path_turned, path_changes = path_turning_deg(points, baseline)
        turned += path_turned
        changes += path_changes
    if changes:
        values["wide_turning_deg"] = turned / changes
    ratios = np.array(
        [
            arc_over_chord(branch.coords)
            for branch in countable
            if np.hypot(*(branch.coords[-1] - branch.coords[0])) >= MIN_TORTUOSITY_CHORD_PX
        ]
    )
    if len(ratios):
        values["branch_tortuosity_median"] = float(np.median(ratios))
        values["hairpin_share"] = float((ratios > HAIRPIN_ARC_OVER_CHORD).mean())
    return values


# ----------------------------------------------------------------------------
# reference of real eyes
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class Reference:
    """Statistics of real eyes: ``values`` has one row per eye and one column per
    statistic; ``layout_maps`` holds the layout map of every eye, and ``field`` names
    the field of view under which the eyes were measured."""

    values: pd.DataFrame
    layout_maps: dict[str, np.ndarray]
    field: str = observation.DEFAULT_FIELD

    @property
    def frames(self) -> list[str]:
        return list(self.values.index)

    def summary(self) -> pd.DataFrame:
        """Per statistic: mean, standard deviation (ddof = 1), smallest and largest
        value and the number of eyes it was measured in."""
        return pd.DataFrame(
            {
                "mean": self.values.mean(),
                "sd": self.values.std(ddof=1),
                "min": self.values.min(),
                "max": self.values.max(),
                "n": self.values.count(),
            }
        )

    def mean_layout_map(self, without: str | None = None) -> np.ndarray:
        """Mean layout map over the eyes, optionally leaving one out."""
        maps = [layout for frame, layout in self.layout_maps.items() if frame != without]
        stack = np.array(maps, dtype=float)
        counts = np.isfinite(stack).sum(axis=0)
        total = np.nansum(stack, axis=0)
        return np.where(counts > 0, total / np.maximum(counts, 1), np.nan)

    def without(self, frame: str) -> "Reference":
        """The reference of the other eyes: what an eye held out is compared with."""
        if frame not in self.values.index:
            raise ValueError(f"{frame!r} is not in the reference: {self.frames}.")
        return Reference(
            values=self.values.drop(index=frame),
            layout_maps={name: m for name, m in self.layout_maps.items() if name != frame},
            field=self.field,
        )


@lru_cache(maxsize=1)
def _packaged_reference() -> Reference:
    with open(REFERENCE_PATH) as f:
        stored = json.load(f)
    values = pd.DataFrame(stored["values"], index=stored["frames"], dtype=float)
    maps = {
        frame: np.array(
            [[np.nan if cell is None else cell for cell in row] for row in rows], dtype=float
        )
        for frame, rows in stored["layout_maps"].items()
    }
    return Reference(
        values=values[list(STATISTICS)], layout_maps=maps, field=stored["field_of_view"]
    )


def reference() -> Reference:
    """The packaged statistics of the 15 healthy HRF eyes."""
    return _packaged_reference()


def derive_reference(
    frames: Sequence[str] | None = None,
    download: bool = True,
    field: str = observation.DEFAULT_FIELD,
) -> Reference:
    """Measure the real eyes again from the HRF masks and artery/vein labels.

    The layout correlation of every eye is taken against the mean map of the others,
    with the maps at the precision at which they are stored, so that the packaged
    reference gives the same numbers again: it was derived under the analytic field of
    view, the default of ``field``, which is the same on every machine. Raises
    ``reference_data.ReferenceDataUnavailable`` when the data is neither cached nor, with
    ``download``, obtainable.
    """
    frames = list(observation.frames() if frames is None else frames)
    images = {frame: real_image(frame, download=download, field=field) for frame in frames}
    maps = {
        frame: np.round(layout_map(image), LAYOUT_DECIMALS) for frame, image in images.items()
    }
    pooled = Reference(values=pd.DataFrame(index=frames), layout_maps=maps, field=field)
    rows = {
        frame: image_statistics(image, layout_reference=pooled.mean_layout_map(without=frame))
        for frame, image in images.items()
    }
    values = pd.DataFrame.from_dict(rows, orient="index")[list(STATISTICS)]
    return Reference(values=values, layout_maps=maps, field=field)


def write_reference(derived: Reference, path: str | Path = REFERENCE_PATH) -> None:
    """Store a reference in the format of the packaged one."""
    stored = {
        "about": (
            "Image statistics of the expert vessel masks of the 15 photographs of healthy "
            "eyes in the HRF database (Budai et al. 2013) and of their artery/vein labels "
            "(Hemelings et al. 2019), at the 876 x 584 working resolution, and their "
            "wide-vessel layout maps. Derived by vivarium_eye_vessels.vnv.structure."
            "derive_reference; the dataset itself is not redistributed here."
        ),
        "field_of_view": derived.field,
        "layout_grid": {
            "x_dfd": LAYOUT_X_DFD.tolist(),
            "y_dfd": LAYOUT_Y_DFD.tolist(),
            "frame": "fovea at the origin, x towards the optic disc, y superior, lengths "
            "in disc-fovea distances; rows of a map follow y_dfd, columns x_dfd",
        },
        "frames": derived.frames,
        "values": {
            name: [None if np.isnan(value) else float(value) for value in column]
            for name, column in derived.values.items()
        },
        "layout_maps": {
            frame: [
                [
                    None if np.isnan(cell) else round(float(cell), LAYOUT_DECIMALS)
                    for cell in row
                ]
                for row in layout
            ]
            for frame, layout in derived.layout_maps.items()
        },
    }
    with open(path, "w") as f:
        json.dump(stored, f, indent=1)
        f.write("\n")


def beyond_range(value: float, low: float, high: float) -> float:
    """How far a value lies beyond a range: negative below it, positive above it, zero
    inside. A value that equals an end of the range up to floating-point rounding is
    inside, and so is one that was not measured (NaN)."""
    slack = RANGE_ROUNDING * max(abs(low), abs(high))
    if value < low - slack:
        return float(value - low)
    if value > high + slack:
        return float(value - high)
    return 0.0


def z_table(values: Mapping[str, float], against: Reference | None = None) -> pd.DataFrame:
    """Each statistic of an image against the real eyes.

    One row per statistic: ``group``, ``value``, ``real_mean``, ``real_sd`` (ddof = 1),
    ``real_min``, ``real_max``, ``z`` (deviation from the real mean in real standard
    deviations), ``in_real_range`` (within the smallest and largest value of the real
    eyes) and ``outside_by_sd`` (how far beyond that range, in real standard
    deviations: negative below it, positive above it, zero inside). A statistic that was
    not measured has a NaN ``value`` and counts as inside.
    """
    summary = (reference() if against is None else against).summary()
    rows = []
    for name, statistic in STATISTICS.items():
        value = float(values.get(name, np.nan))
        real = summary.loc[name]
        mean, sd = float(real["mean"]), float(real["sd"])
        low, high = float(real["min"]), float(real["max"])
        measured = bool(np.isfinite(value))
        beyond = beyond_range(value, low, high) if measured else 0.0
        rows.append(
            {
                "statistic": name,
                "group": statistic.group,
                "value": value,
                "real_mean": mean,
                "real_sd": sd,
                "real_min": low,
                "real_max": high,
                "z": (value - mean) / sd if measured and sd > 0 else np.nan,
                "in_real_range": beyond == 0.0,
                "outside_by_sd": beyond / sd if sd > 0 else np.sign(beyond) * np.inf,
            }
        )
    return pd.DataFrame(rows).set_index("statistic")


# ----------------------------------------------------------------------------
# negative controls
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class Control:
    """An image that is not a retina, and the statistics that must say so:
    ``rejected_by`` maps each of them to the side of the real range, "low" or "high",
    on which the control must fall."""

    description: str
    rejected_by: dict[str, str]


CONTROLS: dict[str, Control] = {
    "chords": Control(
        "random straight chords across the field at the centreline density of a real eye",
        {
            "terminal_branch_share": "low",
            "loops_per_dfd2": "high",
            "void_heterogeneity": "high",
            "layout_correlation": "low",
        },
    ),
    "lattice": Control(
        "a square lattice at the centreline density of a real eye",
        {
            "terminal_branch_share": "low",
            "loops_per_dfd2": "high",
            "caliber_p99_um": "low",
            "layout_correlation": "low",
        },
    ),
    "sticks": Control(
        "random sticks with the centreline density and the caliber mix of a real eye",
        {"terminal_branch_share": "high", "layout_correlation": "low"},
    ),
    "foveal_trunk": Control(
        "an image with a trunk drawn from the disc through the fovea",
        {"fovea_to_vessel_dfd": "low", "fovea_to_wide_vessel_dfd": "low"},
    ),
    "dashed": Control(
        "a network whose vessels are broken into dashes",
        {
            "free_ends_per_dfd": "high",
            "terminal_branch_share": "high",
            "small_component_share": "high",
        },
    ),
}


def draw_strokes(
    shape: tuple[int, int],
    starts: np.ndarray,
    ends: np.ndarray,
    widths: np.ndarray | float,
    supersampling: int = 4,
) -> np.ndarray:
    """Straight strokes (start and end as (row, column), width in pixels) drawn by brute
    force: a pixel is vessel when more than half of its ``supersampling`` squared
    sub-pixels lie within half a width of a stroke's axis."""
    starts = np.atleast_2d(np.asarray(starts, dtype=float))
    ends = np.atleast_2d(np.asarray(ends, dtype=float))
    widths = np.broadcast_to(np.asarray(widths, dtype=float), (len(starts),))
    fine_shape = np.array([shape[0] * supersampling, shape[1] * supersampling])
    fine = np.zeros(tuple(fine_shape), dtype=bool)
    piece = 48.0  # a long stroke is tested piece by piece, each in its own small box
    for start, end, width in zip(starts, ends, widths):
        # the centre of sub-pixel k is at (k + 0.5) / supersampling - 0.5 pixels
        a = (start + 0.5) * supersampling - 0.5
        b = (end + 0.5) * supersampling - 0.5
        half = 0.5 * width * supersampling
        axis = b - a
        length = float(np.hypot(*axis))
        cuts = np.linspace(0.0, 1.0, max(int(np.ceil(length / piece)), 1) + 1)
        for first, last in zip(cuts[:-1], cuts[1:]):
            head, tail = a + first * axis, a + last * axis
            low = np.clip(
                np.floor(np.minimum(head, tail) - half - 1).astype(int), 0, fine_shape
            )
            high = np.clip(
                np.ceil(np.maximum(head, tail) + half + 1).astype(int) + 1, 0, fine_shape
            )
            if (high <= low).any():
                continue
            rows, cols = np.mgrid[low[0] : high[0], low[1] : high[1]]
            along = 0.0
            if length > 0:
                along = ((rows - a[0]) * axis[0] + (cols - a[1]) * axis[1]) / length**2
                along = np.clip(along, first, last)
            distance = np.hypot(rows - a[0] - along * axis[0], cols - a[1] - along * axis[1])
            fine[low[0] : high[0], low[1] : high[1]] |= distance <= half
    counts = fine.reshape(shape[0], supersampling, shape[1], supersampling).sum(axis=(1, 3))
    return 2 * counts > supersampling**2


def _target_length_px(image: VesselImage, centreline_density_per_dfd: float | None) -> float:
    if centreline_density_per_dfd is None:
        centreline_density_per_dfd = float(
            reference().summary().loc["centreline_density_per_dfd", "mean"]
        )
    return centreline_density_per_dfd * float(image.fov.sum()) / float(image.landmarks["dfd"])


def chords_control(
    like: VesselImage,
    rng: np.random.Generator,
    centreline_density_per_dfd: float | None = None,
    width_px: float = 2.0,
) -> VesselImage:
    """Random straight chords across the field of ``like``, as many as it takes to reach
    a centreline density (default: the mean of the real eyes)."""
    rows, cols = np.nonzero(like.fov)
    reach = float(np.hypot(*like.fov.shape))
    target = _target_length_px(like, centreline_density_per_dfd)
    starts, ends, length = [], [], 0.0
    while length < target:
        pick = rng.integers(len(rows))
        centre = np.array([rows[pick], cols[pick]], dtype=float)
        angle = rng.uniform(0.0, np.pi)
        direction = np.array([np.sin(angle), np.cos(angle)])
        along = np.arange(-reach, reach)
        line = np.rint(centre + along[:, None] * direction).astype(int)
        inside = (
            (line[:, 0] >= 0)
            & (line[:, 0] < like.fov.shape[0])
            & (line[:, 1] >= 0)
            & (line[:, 1] < like.fov.shape[1])
        )
        inside[inside] = like.fov[line[inside, 0], line[inside, 1]]
        length += float(inside.sum())
        starts.append(centre - reach * direction)
        ends.append(centre + reach * direction)
    binary = draw_strokes(like.fov.shape, np.array(starts), np.array(ends), width_px, 2)
    return replace(like, binary=binary & like.fov, artery=None, vein=None, name="chords")


def lattice_control(
    like: VesselImage,
    centreline_density_per_dfd: float | None = None,
    width_px: float = 2.0,
    angle_deg: float = 17.0,
) -> VesselImage:
    """A square lattice over the field of ``like`` with the pitch that gives a
    centreline density (default: the mean of the real eyes), at an angle to the grid."""
    target = _target_length_px(like, centreline_density_per_dfd)
    pitch = 2.0 * float(like.fov.sum()) / target
    reach = float(np.hypot(*like.fov.shape))
    centre = np.array(like.fov.shape, dtype=float) / 2.0
    angle = np.radians(angle_deg)
    starts, ends = [], []
    for turn in (0.0, np.pi / 2):
        direction = np.array([np.sin(angle + turn), np.cos(angle + turn)])
        normal = np.array([direction[1], -direction[0]])
        for offset in np.arange(-reach, reach, pitch) + 0.37 * pitch:
            starts.append(centre + offset * normal - reach * direction)
            ends.append(centre + offset * normal + reach * direction)
    binary = draw_strokes(like.fov.shape, np.array(starts), np.array(ends), width_px, 2)
    return replace(like, binary=binary & like.fov, artery=None, vein=None, name="lattice")


def sticks_control(
    like: VesselImage,
    rng: np.random.Generator,
    centreline_density_per_dfd: float | None = None,
    length_px: float = 60.0,
    widths_px: Sequence[float] = (1.5, 1.5, 1.5, 2.5, 2.5, 4.0, 5.5, 7.0),
) -> VesselImage:
    """Random sticks in the field of ``like``: straight pieces of ``length_px`` at
    random places and angles, with widths drawn from ``widths_px`` (a caliber mix like
    that of a real mask), as many as it takes to reach a centreline density."""
    rows, cols = np.nonzero(like.fov)
    target = _target_length_px(like, centreline_density_per_dfd)
    count = max(int(round(target / length_px)), 1)
    pick = rng.integers(len(rows), size=count)
    centres = np.column_stack([rows[pick], cols[pick]]).astype(float)
    angles = rng.uniform(0.0, np.pi, size=count)
    half = 0.5 * length_px * np.column_stack([np.sin(angles), np.cos(angles)])
    widths = rng.choice(np.asarray(widths_px, dtype=float), size=count)
    binary = draw_strokes(like.fov.shape, centres - half, centres + half, widths, 2)
    return replace(like, binary=binary & like.fov, artery=None, vein=None, name="sticks")


def foveal_trunk_control(image: VesselImage, width_px: float = 6.0) -> VesselImage:
    """``image`` with a trunk drawn from the disc centre through the fovea and on, as
    far again, towards the temporal side. The trunk is added to the artery image."""
    fovea = np.array(
        [image.landmarks["fovea_row"], image.landmarks["fovea_col"]], dtype=float
    )
    disc = np.array([image.landmarks["disc_row"], image.landmarks["disc_col"]], dtype=float)
    trunk = draw_strokes(image.binary.shape, disc, 2.0 * fovea - disc, width_px) & image.fov
    return replace(
        image,
        binary=image.binary | trunk,
        artery=None if image.artery is None else image.artery | trunk,
        name="foveal_trunk",
    )


def dashed_network(
    nodes: pd.DataFrame, dash_mm: float = 0.5, gap_mm: float = 0.4
) -> pd.DataFrame:
    """A node table whose vessels are broken into dashes ``dash_mm`` long with gaps of
    ``gap_mm``, by distance from the root along the vessel. A node at which a gap ends
    becomes the root of the dash that follows."""
    parent_id = nodes["parent"].to_numpy()
    parent = np.where(parent_id >= 0, nodes.index.get_indexer(parent_id), -1)
    xy = nodes[["x", "y"]].to_numpy(dtype=float)
    step = np.where(parent >= 0, np.hypot(*(xy - xy[np.maximum(parent, 0)]).T), 0.0)
    children: list[list[int]] = [[] for _ in range(len(nodes))]
    for row in np.flatnonzero(parent >= 0).tolist():
        children[parent[row]].append(row)
    distance = np.zeros(len(nodes))
    stack = np.flatnonzero(parent < 0).tolist()
    while stack:
        row = stack.pop()
        for child in children[row]:
            distance[child] = distance[row] + step[child]
            stack.append(child)
    in_gap = (parent >= 0) & (np.mod(distance, dash_mm + gap_mm) >= dash_mm)
    dashed = nodes.copy()
    dashed["parent"] = np.where(in_gap, -1, parent_id)
    dashed.attrs = dict(nodes.attrs)
    return dashed


def control_images(
    like: VesselImage, rng: np.random.Generator, nodes: pd.DataFrame | None = None
) -> dict[str, VesselImage]:
    """The negative controls built on one image: chords, lattice and sticks in its field
    at the centreline density of the real eyes, and the image itself with a trunk
    through its fovea. With the node table that ``like`` was rendered from (in the frame
    it names), also that network with its vessels dashed."""
    controls = {
        "chords": chords_control(like, rng),
        "lattice": lattice_control(like),
        "sticks": sticks_control(like, rng),
        "foveal_trunk": foveal_trunk_control(like),
    }
    if nodes is not None:
        frame = like.name.removeprefix("rendered in ")
        controls["dashed"] = replace(
            rendered_image(dashed_network(nodes), frame=frame), name="dashed"
        )
    return controls
