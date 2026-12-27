"""Anatomy scorecard: what a retina is, measured on the vessel network itself.

Image statistics (:mod:`~vivarium_eye_vessels.vnv.structure`) compare drawings. This
module reads the network: how many trunks leave the optic disc and how wide they are,
where the arcades run, how close vessels come to the fovea, what crosses the raphe, how
trunks branch. Every quantity has a target, a tolerance and a source::

    from vivarium_eye_vessels.vnv import anatomy

    card = anatomy.anatomy_card(nodes)        # quantity -> value, for one eye
    table = anatomy.scorecard(card)           # value, target, tolerance, deviation, source
    print(anatomy.format_scorecard(table))

**Where targets come from.** Two kinds of source (``targets()`` lists them all):

- A paper, with its DOI, for what the literature fixes: the disc-fovea distance and
  angle, the size of the disc, the junction exponents.
- The 15 healthy eyes of the HRF dataset, measured for this package on the expert
  vessel masks and artery/vein labels at the resolution of the photographs
  (:func:`label_card`; per-eye values in ``data/hrf_anatomy_reference.json``, written by
  :func:`write_hrf_reference`). The target is the mean over the eyes and the tolerance
  their standard deviation (ddof = 1), so n and spread are those of the stored values.

**The same definition on both sides.** A target measured on an expert label is a
statement about what experts draw. The network is therefore read as a label would show
it, through the observation model's own functions:

- Only vessels that would be labelled are counted. An expert follows a vessel from the
  disc outwards and stops where its caliber falls below
  ``observation.physical_params()["d50_um"]`` (about 23 um: the labeller pooled over
  the masks, where a drawing has the threshold of the labeller of its frame); what lies
  downstream of that point is not counted either.
- Vessels are sorted into caliber classes by their *label* width,
  ``observation.drawn_width_um(true caliber)``: experts draw vessels below about 32 um
  narrower than they are. Class limits are those of the label measurements, in pixels
  of the photographs (6, 10 and 15 px), converted through the one image scale.
- Vessels of one type whose strokes would overlap where they cross a circle are one
  crossing, as they are one blob in a label.
- The width of a vessel in a label is the area of its stroke over its length along a
  stretch of its centreline (:func:`stroke_width`). Twice the distance transform at
  the place reads a stroke on a lattice of values and the blob of a junction as a wide
  vessel; a brush of exactly 6 or 10 px, on the limit of a class, was then never above
  it. Where a curve lies on several vessels at once (a vessel and a branch that leaves
  it along the curve, a junction) the crossing is as wide as the widest of them, as
  it is for a network, and where a pixel or two of background split its run on one
  vessel, that is one crossing (:func:`curve_crossings`).
- A network has arteries and veins; an artery/vein label has a third colour for what
  its experts left unassigned, which is in the image of either tree. Where a vessel
  that is counted lies on it, it is a vessel of the tree whose colour it joins, and
  half a vessel of either kind where the label does not say (:func:`tree_crossings`):
  an artery and a vein that cross in a patch are a vessel each, a twig that is
  unassigned over its length is half an artery and half a vein, and it is neither the
  widest vessel nor part of an equivalent or of the alternation. Unassigned
  centreline is no artery where the length and the spacing of the arteries are read.
- Each measurement exists twice, once for a label image and once for a node table, and
  both feed the same summary. Junctions and unbranched runs go further: label skeleton
  and node table are both reduced to the same graph of runs and junctions
  (:func:`reduce_graph`), which one function measures. The tests draw synthetic trees
  as labels and require both sides to agree.

**Units.** Lengths that anatomy fixes are in units of the disc-fovea distance of the
eye itself (DFD), which a photograph gives without knowing its scale. Calibers are in
um at ``observation.UM_PER_NATIVE_PX`` and carry that scale's 5 % uncertainty; their
tolerances include it.

**Choices made where sources disagreed.** Each is recorded in the ``choice`` of its
target; the ones that changed a number:

- *Nearest vessel wider than 40 um to the fovea.* 1.36 mm in one analysis of the HRF
  labels, 0.89 mm in another. The first is the radius of the largest disc free of such
  vessels whose centre may lie anywhere within 0.15 DFD of the fovea, with "wide" read
  as an inscribed disc of 9 px. The second is the distance from the fovea itself to the
  nearest spot where a disc of 7.7 px fits, which is also where two thinner vessels
  meet. The fovea is a landmark in both sources and a floating centre measures the void,
  not the macula, so the distance is taken from the fovea; and a vessel is wide where
  the disc fits over a stretch of three widths. That gives 0.23 DFD (1.09 mm).
- *Vessels crossing the raphe.* A target of no vessel crossing the horizontal meridian
  temporal to the fovea is wrong as defined: real masks average 4.6 crossings of the
  image horizontal between 0.3 and 1.0 DFD from the fovea, and 0.4 by vessels wider
  than 40 um. The raphe is not the image horizontal (it makes 170 +/- 4 degrees with
  the line to the disc; Huang et al. 2014), and what real eyes lack is larger vessels
  crossing it. The quantity is the number of crossings of the least-crossed ray from
  the fovea among raphe-fovea-disc angles of 160-180 degrees, which is measured the
  same way on labels and on networks; no vessel wider than 40 um crosses it in any of
  the 15 eyes.
- *Calibers of the trunks.* The cohort means of the central retinal equivalents (MESA:
  144 and 214 um) are 11 % below the HRF labels read with the same formula (162 and
  241 um). MESA is an older population (45-84 years, with hypertension and diabetes)
  in nominal micrometres; the HRF values are used because they are measured exactly
  as the network is. The ratio of the two equivalents is the same in both (0.67).
- *Junction exponent of veins.* A target of 2.2-2.8 mixed the exponent of flow against
  diameter across trunks (2.84; a different quantity) with a mask reading dominated by
  noise. The one measurement at junctions gives 1.95-2.1 for parents of 50-100 um (Luo
  et al. 2017); 2.0 is used, and the area ratio, which noise biases less, is the
  target to trust.
- *Angles at junctions.* Earlier readings of the HRF labels (87-90 degrees between the
  daughters) took the direction of a branch from the centre of the skeleton's junction,
  which makes a drawn junction about 5 degrees wider than its centrelines. Directions
  are read along each branch, clear of the junction; label and network then agree
  within a degree, and the real eyes (81 degrees) agree with the literature (78-84).
- *Asymmetry of junctions.* Targets for parents narrower than 52 um were dropped: the
  daughters there are drawn with the labeller's two thinnest brushes, so the ratio of
  their label widths says which brush was used, not how the vessel divides. For wider
  parents the ratios are a little higher than earlier ones (0.43 and 0.55 against 0.38
  and 0.45), which came from widths read half a pixel narrow; the width of a run is its
  area over its length here.
- *Lengths.* Earlier values came from chain-code lengths, which are 5.5 % long, at an
  image scale of 5.3 um; here lengths come from smoothed chains and are in DFD.

**What the scorecard is.** A list of anatomical facts a network does or does not
reproduce, each to be read on its own. It is not a score: nothing here is summed, and a
network inside every tolerance has passed checks, not been shown to look like a retina.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import ARTERY, VEIN
from vivarium_eye_vessels.vnv import observation, reference_data, structure

REFERENCE_PATH = observation.DATA_DIRECTORY / "hrf_anatomy_reference.json"

UM_PER_PX = observation.UM_PER_NATIVE_PX
MM_PER_PX = observation.MM_PER_NATIVE_PX

# Parameters of the label measurements, in pixels of the photographs. Physical values
# follow through the image scale.
WIDTH_CLASSES_PX = (6.0, 10.0, 15.0)  # label widths: 31, 52 and 78 um
TRUNK_CLASS_PX = 10.0  # alternation, junction geometry and tortuosity classes: 52 um
WIDE_TRUNK_CLASS_PX = 15.0
SIDE_BRANCH_PARENT_PX = 6.0
MIN_BRANCH_PX = 25.0  # all three branches of a measured junction are at least this long
SPUR_PX = 12.0  # a shorter twig at a junction is a spur of thinning, not a branch
# The direction of a branch at a junction is that of its chord between two points: one
# width of the widest branch (at least JUNCTION_CLEAR_PX) from the junction, where the
# skeleton of a label has left the blob of the junction, and two widths (at least
# JUNCTION_CHORD_PX) further on.
JUNCTION_CLEAR_PX = 8.0
JUNCTION_CHORD_PX = 20.0
TORTUOSITY_SMOOTHING_PX = 15
TORTUOSITY_STEP_PX = 8
MIN_TORTUOSITY_PATH_PX = 100.0
MIN_TORTUOSITY_CHORD_PX = 80.0
MIN_LOOP_PX = 370  # 0.01 mm^2
CROSSING_MERGE_PX = 40.0  # crossings closer than this are one, as one blob of a label
MASK_SPECK_PX = 60
# The width of a stroke at a place is its area over its length along a stretch of its
# centreline: this many widths each way, and no less than this many pixels. On straight
# strokes of 6 to 28 px the reading is then within 0.1 px of the width in the mean, with
# a standard deviation of 0.05 to 0.13 px; a stretch of 1.5 widths each way gave 0.07 to
# 0.18 px.
STROKE_STRETCH_WIDTHS = 2.5
STROKE_STRETCH_PX = 8.0
# Runs of a curve that reach the same chain of a centreline and are no further apart on
# the curve than this are one crossing: a curve that meets a thin stroke at a shallow
# angle leaves the label for a pixel at its edge and has still crossed one vessel. The
# chain between the two runs may be longer than straight by as much and no more: beyond
# that the vessel has turned and crosses the curve a second time.
SPLIT_RUN_PX = 2.0
# A crossing is unassigned when more than this share of its run on the curve is in the
# third colour of the artery/vein label (green). The green piece is then looked at
# within so many widths of the crossing, and no less than so many pixels: the tree whose
# own colour touches the piece there (with at least UNASSIGNED_TOUCH_PX pixels) has the
# vessel, and the width of the vessel is read up to UNASSIGNED_STUB_PX away from the
# piece.
UNASSIGNED_RUN_SHARE = 0.25
UNASSIGNED_REACH_WIDTHS = 4.0
UNASSIGNED_REACH_PX = 40.0
UNASSIGNED_TOUCH_PX = 4
UNASSIGNED_STUB_PX = 24

FOVEA_CLEARANCE_UM = (40.0, 60.0)
RAPHE_WIDE_UM = 40.0
LUO_PARENT_UM = (50.0, 100.0)  # parent lumen of the junctions Luo et al. measured

# Units of the disc-fovea distance.
DISC_CIRCLE_DFD = 0.4  # about half a disc diameter outside the disc margin
DISC_ZONE_DFD = 0.25  # the disc and its rim, where trunks overlap
STATION_OFFSETS_DFD = (0.25, 0.5, 1.0)
STATION_CALIBERS_DFD = (0.25, 0.5, 1.0, 1.5)
STATION_REACH_DFD = 1.6
RAPHE_ANGLES_DEG = np.arange(160.0, 180.5, 1.0)
RAPHE_SPAN_DFD = (0.3, 1.0)
AREA_GRID_DFD = 0.01

PARENT_MIN_COSINE = 0.3  # the parent of a junction points to the disc at least this well
PARENT_MIN_WIDTH_RATIO = 0.8  # and is nearly the widest of the three
SIDE_BRANCH_ASYMMETRY = 0.5
MIN_JUNCTIONS = 5  # fewer junctions in a class give no median

KNUDTSON_FACTOR = {ARTERY: 0.88, VEIN: 0.95}
TREE_NAMES = {ARTERY: "arteries", VEIN: "veins"}


def class_name(width_px: float) -> str:
    """Name of a class of label widths, such as "gt52um" for more than 10 px."""
    return f"gt{int(round(width_px * UM_PER_PX))}um"


# ----------------------------------------------------------------------------
# what an expert labels
# ----------------------------------------------------------------------------
def visibility_threshold_um() -> float:
    """True caliber below which an expert stops following a vessel: that of the labeller
    pooled over the masks drawn in smooth strokes."""
    return float(observation.physical_params()["d50_um"])


def label_width_um(diameter_um: np.ndarray | float) -> np.ndarray:
    """Width an expert draws for a vessel of true lumen diameter ``diameter_um``."""
    return observation.drawn_width_um(np.asarray(diameter_um, dtype=float))


@dataclass(frozen=True)
class Field:
    """A camera's field of view in the frame of the eye, in disc-fovea distances: a
    circle cut by the frame above and below (fovea at the origin, x towards the disc,
    y superior)."""

    centre: tuple[float, float]
    radius: float
    bottom: float  # the frame ends this far below the fovea
    top: float  # and this far above it

    def contains(self, xy_dfd: np.ndarray) -> np.ndarray:
        xy_dfd = np.atleast_2d(xy_dfd)
        inside = np.hypot(xy_dfd[:, 0] - self.centre[0], xy_dfd[:, 1] - self.centre[1])
        return (
            (inside <= self.radius)
            & (xy_dfd[:, 1] >= -self.bottom)
            & (xy_dfd[:, 1] <= self.top)
        )


def frame_field(frame: str) -> Field:
    """The field of view of one HRF photograph in the frame of its eye."""
    info = observation.frame_info(frame)
    side = 1.0 if info["disc_on_right"] else -1.0
    dfd = float(
        np.hypot(info["disc_cx"] - info["fovea_x"], info["disc_cy"] - info["fovea_y"])
    )
    return Field(
        centre=(
            side * (info["fov_cx"] - info["fovea_x"]) / dfd,
            (info["fovea_y"] - info["fov_cy"]) / dfd,
        ),
        radius=info["fov_diameter"] / 2.0 / dfd,
        bottom=(observation.NATIVE_SHAPE[0] - info["fovea_y"]) / dfd,
        top=info["fovea_y"] / dfd,
    )


@lru_cache(maxsize=1)
def standard_field() -> Field:
    """The mean field of view of the 15 HRF photographs, in which a network is read.

    The mean is taken in the disc-fovea distance of each photograph, and the field of
    a network is that many of its own disc-fovea distances: it grows with the eye,
    where a camera's field is 17.0 mm across in every eye. The real eyes were read in
    fields of 1.62 to 1.99 of their own disc-fovea distance in radius and a network
    is read in 1.79, which for the eight eyes of the report is 8.0 to 9.5 mm against
    the camera's 8.5 mm. Counts and lengths of an eye with a long disc-fovea distance
    are therefore those of a larger piece of retina than any photograph shows (seed
    108, 5.29 mm, as it was before the template round the fovea leaned: 49 crossings of
    arteries and veins against 43 in the mean field in mm); quantities per area or per length move less. A field in mm would tie every
    quantity to the image scale, which is uncertain by 5 %.
    """
    fields = [frame_field(frame) for frame in observation.frames()]
    return Field(
        centre=(
            float(np.mean([f.centre[0] for f in fields])),
            float(np.mean([f.centre[1] for f in fields])),
        ),
        radius=float(np.mean([f.radius for f in fields])),
        bottom=float(np.mean([f.bottom for f in fields])),
        top=float(np.mean([f.top for f in fields])),
    )


# ----------------------------------------------------------------------------
# the network as a label would show it
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class Network:
    """The superficial vessels of a node table in the frame of the eye.

    Positions are in mm with the fovea at the origin, x towards the optic disc and y
    superior. Every array has one entry per node; an entry describes the segment from
    the node's parent to the node, and is zero or False for a root.
    """

    xy: np.ndarray  # (n, 2)
    parent: np.ndarray  # row of the upstream node, -1 for a root
    diameter_um: np.ndarray  # true lumen diameter
    label_um: np.ndarray  # width an expert draws
    labelled: np.ndarray  # whether an expert draws the segment at all
    vtype: np.ndarray
    link: np.ndarray  # row of the node on the other tree that the node is joined to, or -1
    disc: np.ndarray  # (2,) centre of the optic disc
    disc_diameter: float  # mm; NaN when the table does not say
    field: Field

    @property
    def dfd(self) -> float:
        return float(np.hypot(*self.disc))

    @property
    def in_field(self) -> np.ndarray:
        """Per node: whether the camera images it."""
        return self.field.contains(self.xy / self.dfd)

    def segments(self, usable: np.ndarray | None = None) -> tuple[np.ndarray, ...]:
        """Start points, end points and node rows of the labelled segments (of those
        flagged in ``usable``, when given)."""
        rows = np.flatnonzero(self.labelled if usable is None else usable)
        return self.xy[self.parent[rows]], self.xy[rows], rows


def read_network(nodes: pd.DataFrame, field: Field | None = None) -> Network:
    """A node table (mm) as the scorecard reads it.

    Only the superficial layer is read. The fovea and the disc come from
    ``nodes.attrs["anat"]``; without it the fovea is the origin and the disc the mean
    position of the roots. A table with the disc at negative x is mirrored. ``field``
    is the camera's field of view (default: :func:`standard_field`).
    """
    table = nodes[nodes["layer"].to_numpy() == 0] if "layer" in nodes.columns else nodes
    parent_id = table["parent"].to_numpy()
    parent = np.where(parent_id >= 0, table.index.get_indexer(parent_id), -1).astype(np.int64)
    xy = table[["x", "y"]].to_numpy(dtype=float)
    anatomy = nodes.attrs.get("anat") or {}
    fovea = np.asarray(anatomy.get("fovea", (0.0, 0.0)), dtype=float)[:2]
    if anatomy.get("disc") is not None:
        disc = np.asarray(anatomy["disc"], dtype=float)[:2]
    elif (parent < 0).any():
        disc = xy[parent < 0].mean(axis=0)
    else:
        raise ValueError("The node table has neither landmarks nor roots.")
    xy, disc = xy - fovea, disc - fovea
    if disc[0] < 0:
        xy, disc = xy * (-1.0, 1.0), disc * (-1.0, 1.0)
    disc_radius = anatomy.get("disc_radius")

    diameter = np.where(parent >= 0, 2000.0 * table["radius"].to_numpy(dtype=float), 0.0)
    seen = (parent >= 0) & (diameter >= visibility_threshold_um())
    # an expert follows a vessel from its root: nothing downstream of a lost stretch counts
    children: list[list[int]] = [[] for _ in range(len(table))]
    for row in np.flatnonzero(parent >= 0).tolist():
        children[parent[row]].append(row)
    labelled = np.zeros(len(table), dtype=bool)
    stack = np.flatnonzero(parent < 0).tolist()
    while stack:
        row = stack.pop()
        for child in children[row]:
            if seen[child]:
                labelled[child] = True
                stack.append(child)

    link = np.full(len(table), -1, dtype=np.int64)
    if "link" in table.columns:
        link_id = table["link"].to_numpy()
        link = np.where(link_id >= 0, table.index.get_indexer(link_id), -1).astype(np.int64)
    return Network(
        xy=xy,
        parent=parent,
        diameter_um=diameter,
        label_um=np.where(labelled, label_width_um(diameter), 0.0),
        labelled=labelled,
        vtype=table["vtype"].to_numpy(dtype=int),
        link=link,
        disc=disc,
        disc_diameter=float("nan") if disc_radius is None else 2.0 * float(disc_radius),
        field=standard_field() if field is None else field,
    )


# ----------------------------------------------------------------------------
# geometry
# ----------------------------------------------------------------------------
def _unit(vector: np.ndarray) -> np.ndarray:
    norm = float(np.hypot(*vector))
    return vector / norm if norm > 0 else np.zeros(2)


def _rotated(vector: np.ndarray, degrees: float) -> np.ndarray:
    angle = np.radians(degrees)
    cos, sin = np.cos(angle), np.sin(angle)
    return np.array([cos * vector[0] - sin * vector[1], sin * vector[0] + cos * vector[1]])


def _angle_deg(first: np.ndarray, second: np.ndarray) -> float:
    return float(np.degrees(np.arccos(np.clip(float(first @ second), -1.0, 1.0))))


def path_length(points: np.ndarray) -> float:
    """Length of a polyline (n, 2)."""
    return float(np.hypot(*np.diff(points, axis=0).T).sum()) if len(points) > 1 else 0.0


def point_along(points: np.ndarray, distance: float) -> np.ndarray:
    """The point of a polyline at an arc distance from its first point (its last point
    when the polyline is shorter)."""
    steps = np.hypot(*np.diff(points, axis=0).T)
    arc = np.r_[0.0, np.cumsum(steps)]
    distance = min(max(distance, 0.0), float(arc[-1]))
    return np.array([np.interp(distance, arc, points[:, axis]) for axis in range(2)])


def resampled(points: np.ndarray, step: float) -> np.ndarray:
    """A polyline as points ``step`` apart along its length, from its first point."""
    arc = np.r_[0.0, np.cumsum(np.hypot(*np.diff(points, axis=0).T))]
    along = np.arange(0.0, arc[-1] + 1e-12, step)
    return np.column_stack([np.interp(along, arc, points[:, axis]) for axis in range(2)])


def smoothed_arc_over_chord(points: np.ndarray, pixel: float = MM_PER_PX) -> float:
    """Arc over chord of a centreline as the label measurements read it.

    The polyline is sampled every ``pixel``, averaged over ``TORTUOSITY_SMOOTHING_PX``
    samples (80 um, which removes the staircase of a pixel chain) and read every
    ``TORTUOSITY_STEP_PX`` samples. NaN for a path shorter than
    ``MIN_TORTUOSITY_PATH_PX`` or with a chord below ``MIN_TORTUOSITY_CHORD_PX``.
    """
    if path_length(points) < MIN_TORTUOSITY_PATH_PX * pixel:
        return float("nan")
    samples = resampled(points, pixel)
    kernel = np.ones(TORTUOSITY_SMOOTHING_PX) / TORTUOSITY_SMOOTHING_PX
    smooth = np.column_stack(
        [np.convolve(samples[:, axis], kernel, mode="valid") for axis in range(2)]
    )[::TORTUOSITY_STEP_PX]
    if len(smooth) < 6:
        return float("nan")
    chord = float(np.hypot(*(smooth[-1] - smooth[0])))
    if chord < MIN_TORTUOSITY_CHORD_PX * pixel:
        return float("nan")
    return path_length(smooth) / chord


def distance_to_segments(point: np.ndarray, start: np.ndarray, end: np.ndarray) -> np.ndarray:
    """Distance from one point to each of the segments ``start`` to ``end``."""
    axis = end - start
    norm2 = (axis**2).sum(axis=1)
    along = ((point - start) * axis).sum(axis=1) / np.where(norm2 > 0, norm2, 1.0)
    nearest = start + np.clip(along, 0.0, 1.0)[:, None] * axis
    return np.hypot(*(nearest - point).T)


def crossing_points(
    a0: np.ndarray, a1: np.ndarray, b0: np.ndarray, b1: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Crossings between the segments a0-a1 and the segments b0-b1.

    Returns the row of the first set, the row of the second set and the point of every
    crossing. Two segments cross when each has its ends on different sides of the
    other; a point exactly on a segment counts as on its left, so that a vessel passing
    through a node of another crosses it once, not twice or never.
    """
    empty = (np.zeros(0, dtype=int), np.zeros(0, dtype=int), np.zeros((0, 2)))
    if len(a0) == 0 or len(b0) == 0:
        return empty
    reach_a = np.hypot(*(a1 - a0).T) / 2.0
    reach_b = np.hypot(*(b1 - b0).T) / 2.0
    near = cKDTree((b0 + b1) / 2.0).query_ball_point(
        (a0 + a1) / 2.0, reach_a + float(reach_b.max()) + 1e-12
    )
    first = np.repeat(np.arange(len(a0)), [len(found) for found in near])
    if len(first) == 0:
        return empty
    second = np.concatenate([np.asarray(found, dtype=int) for found in near])
    along_a, along_b = a1[first] - a0[first], b1[second] - b0[second]

    def left_of(origin: np.ndarray, along: np.ndarray, point: np.ndarray) -> np.ndarray:
        offset = point - origin
        return along[:, 0] * offset[:, 1] - along[:, 1] * offset[:, 0] >= 0

    hit = (
        left_of(a0[first], along_a, b0[second]) != left_of(a0[first], along_a, b1[second])
    ) & (left_of(b0[second], along_b, a0[first]) != left_of(b0[second], along_b, a1[first]))
    first, second, along_a, along_b = first[hit], second[hit], along_a[hit], along_b[hit]
    offset = b0[second] - a0[first]
    denominator = along_a[:, 0] * along_b[:, 1] - along_a[:, 1] * along_b[:, 0]
    crossing = np.abs(denominator) > 1e-15
    first, second = first[crossing], second[crossing]
    t = (offset[:, 0] * along_b[:, 1] - offset[:, 1] * along_b[:, 0])[crossing] / denominator[
        crossing
    ]
    return first, second, a0[first] + t[:, None] * along_a[crossing]


def merged_count(points: np.ndarray, distance: float) -> int:
    """Number of groups among points, two points closer than ``distance`` being one."""
    if len(points) < 2:
        return len(points)
    pairs = cKDTree(points).query_pairs(distance, output_type="ndarray")
    if len(pairs) == 0:
        return len(points)
    joined = coo_matrix(
        (np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(len(points), len(points))
    )
    return int(connected_components(joined, directed=False)[0])


def overlapping_as_one(
    along: np.ndarray, widths: np.ndarray, period: float | None = None
) -> tuple[np.ndarray, np.ndarray]:
    """Crossings of a curve as a label shows them: strokes that overlap are one.

    ``along`` is the position of every crossing along the curve and ``widths`` the
    width of its stroke, in the same unit. Two neighbours closer than half the sum of
    their widths are one crossing, as wide as the wider of them; on a closed curve of
    length ``period`` the last and the first are neighbours too. Returns positions and
    widths of what remains, in order along the curve.
    """
    along, widths = np.asarray(along, dtype=float), np.asarray(widths, dtype=float)
    if len(along) < 2:
        return along, widths
    order = np.argsort(along)
    along, widths = along[order], widths[order]
    apart = np.diff(along) >= 0.5 * (widths[:-1] + widths[1:])
    group = np.r_[0, np.cumsum(apart)]
    if period is not None and group[-1] > 0:
        if along[0] + period - along[-1] < 0.5 * (widths[0] + widths[-1]):
            group[group == group[-1]] = 0
    groups = np.unique(group)
    position = np.array([along[group == g][np.argmax(widths[group == g])] for g in groups])
    width = np.array([widths[group == g].max() for g in groups])
    return position, width


def knudtson_equivalent(widths: Sequence[float], vessel_type: int) -> float:
    """Central retinal equivalent of the six widest vessels of one type (Knudtson et
    al. 2003, doi:10.1076/ceyr.27.3.143.16049): the widest is paired with the narrowest
    and the pair replaced by 0.88 (arterioles) or 0.95 (venules) times the root of the
    sum of their squares, until one number remains."""
    factor = KNUDTSON_FACTOR[vessel_type]
    remaining = sorted((float(width) for width in widths), reverse=True)[:6]
    if not remaining:
        return float("nan")
    while len(remaining) > 1:
        remaining.sort()
        paired = [
            factor * float(np.hypot(remaining[k], remaining[-1 - k]))
            for k in range(len(remaining) // 2)
        ]
        if len(remaining) % 2:
            paired.append(remaining[len(remaining) // 2])
        remaining = paired
    return remaining[0]


def junction_exponent(parent: float, larger: float, smaller: float) -> float:
    """The exponent x of parent^x = larger^x + smaller^x.

    Infinite when a daughter is as wide as the parent (no exponent balances the
    junction); NaN for diameters that are not positive.
    """
    if not (parent > 0 and larger > 0 and smaller > 0):
        return float("nan")
    if max(larger, smaller) >= parent:
        return float("inf")
    low, high = 0.0, 64.0
    for _ in range(60):
        middle = 0.5 * (low + high)
        if (larger / parent) ** middle + (smaller / parent) ** middle > 1.0:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)


# ----------------------------------------------------------------------------
# runs and junctions: one graph for label skeletons and node tables
# ----------------------------------------------------------------------------
@dataclass
class Run:
    """An unbranched stretch of vessel: a polyline (mm, frame of the eye) from the
    junction ``start`` to the junction ``end`` (-1 for a free end).

    ``width_um`` is its label width and ``diameter_um`` its true caliber where that is
    known. ``downstream`` says that the polyline runs with the blood stream of an artery
    (away from the disc along the tree), which only a node table knows.
    """

    points: np.ndarray
    width_um: float
    start: int
    end: int
    vtype: int
    diameter_um: float = float("nan")
    downstream: bool = False

    @property
    def length(self) -> float:
        return path_length(self.points)


@dataclass
class Junction:
    """A branch point: its position (mm) and the runs that meet there, each with the
    end (0 for its first point, 1 for its last) at which it does."""

    position: np.ndarray
    runs: list[tuple[int, int]]


def reduce_graph(
    runs: list[Run], positions: Mapping[int, np.ndarray], pixel: float = MM_PER_PX
) -> tuple[list[Run], list[Junction]]:
    """Runs and junctions as the label measurements define them.

    ``runs`` are raw stretches between vertices and ``positions`` holds every vertex.
    Twigs that end free and are shorter than ``SPUR_PX`` or 1.5 widths of the widest
    vessel at their junction are spurs and are dropped; a vertex left with two runs is
    not a junction, and its runs become one. What remains is returned: the runs, whose
    ``start`` and ``end`` now index the returned junctions (vertices where three or more
    runs meet).
    """
    attached: dict[int, list[int]] = {}
    for index, run in enumerate(runs):
        for vertex in (run.start, run.end):
            if vertex >= 0:
                attached.setdefault(vertex, []).append(index)
    kept = [True] * len(runs)
    for index, run in enumerate(runs):
        if (run.start < 0) == (run.end < 0):
            continue
        vertex = run.start if run.start >= 0 else run.end
        widest = max(runs[other].width_um for other in attached[vertex])
        if run.length < max(SPUR_PX * pixel, 1.5 * widest / 1000.0):
            kept[index] = False

    # the kept runs at every vertex, each with the end at which it is attached
    at_vertex: dict[int, list[tuple[int, int]]] = {}
    for index, run in enumerate(runs):
        if kept[index]:
            for end, vertex in enumerate((run.start, run.end)):
                if vertex >= 0:
                    at_vertex.setdefault(vertex, []).append((index, end))
    junction_of = {
        vertex: number
        for number, vertex in enumerate(
            sorted(vertex for vertex, ends in at_vertex.items() if len(ends) >= 3)
        )
    }

    def beyond(index: int, end: int) -> tuple[int, int] | None:
        """The run that continues run ``index`` through the vertex at its ``end``."""
        vertex = runs[index].end if end else runs[index].start
        ends = at_vertex.get(vertex, [])
        if vertex < 0 or len(ends) != 2:
            return None
        other = ends[1] if ends[0] == (index, end) else ends[0]
        return None if other[0] == index else other

    merged: list[Run] = []
    used = [False] * len(runs)
    for index in range(len(runs)):
        if not kept[index] or used[index]:
            continue
        # walk back to the first run of the chain, then forward through all of it
        first, entered, seen = index, 0, {index}
        while (step := beyond(first, entered)) is not None and step[0] not in seen:
            first, entered = step[0], 1 - step[1]
            seen.add(first)
        chain, current, leaving = [], first, 1 - entered
        while True:
            used[current] = True
            chain.append((current, leaving == 1))
            step = beyond(current, leaving)
            if step is None or used[step[0]]:
                break
            current, leaving = step[0], 1 - step[1]
        pieces = [runs[k].points if forward else runs[k].points[::-1] for k, forward in chain]
        points = np.vstack([pieces[0]] + [piece[1:] for piece in pieces[1:]])
        lengths = np.array([runs[k].length for k, _ in chain])
        weights = lengths / lengths.sum() if lengths.sum() > 0 else np.full(len(chain), 1.0)
        head, head_forward = chain[0]
        tail, tail_forward = chain[-1]
        start = runs[head].start if head_forward else runs[head].end
        end = runs[tail].end if tail_forward else runs[tail].start
        merged.append(
            Run(
                points=points,
                width_um=float(weights @ [runs[k].width_um for k, _ in chain]),
                start=junction_of.get(start, -1),
                end=junction_of.get(end, -1),
                vtype=runs[head].vtype,
                diameter_um=float(weights @ [runs[k].diameter_um for k, _ in chain]),
                downstream=all(runs[k].downstream and forward for k, forward in chain),
            )
        )
    junctions = [
        Junction(np.asarray(positions[vertex], dtype=float), []) for vertex in junction_of
    ]
    for index, run in enumerate(merged):
        for end, junction in enumerate((run.start, run.end)):
            if junction >= 0:
                junctions[junction].runs.append((index, end))
    return merged, junctions


def junction_table(
    runs: list[Run],
    junctions: list[Junction],
    disc: np.ndarray,
    pixel: float = MM_PER_PX,
) -> pd.DataFrame:
    """Geometry of the junctions where exactly three runs meet.

    One row per junction whose three runs are all at least ``MIN_BRANCH_PX`` long and
    whose parent can be told. The parent is the run that points to the disc best; the
    junction is skipped when it points there poorly (cosine below
    ``PARENT_MIN_COSINE``) or is clearly narrower than a daughter. The direction of a
    run is that of its chord from one width of the widest run to three widths from the
    junction (see ``JUNCTION_CLEAR_PX``), shortened for a run that is not that long.

    Columns: ``x``, ``y`` (mm), ``vtype``, ``parent_um``, ``larger_um``, ``smaller_um``
    (label widths), ``asymmetry`` (smaller over larger daughter), ``area_ratio`` (sum of
    the squared daughters over the squared parent), ``angle_deg`` (between the
    daughters), ``larger_deviation_deg`` and ``smaller_deviation_deg`` (of each daughter
    from the course of the parent), ``exponent`` (of the true calibers, where the runs
    carry them and the parent found is the upstream run; NaN otherwise).
    """
    rows = []
    for junction in junctions:
        if len(junction.runs) != 3:
            continue
        members = [runs[index] for index, _ in junction.runs]
        lengths = [run.length for run in members]
        if min(lengths) < MIN_BRANCH_PX * pixel:
            continue
        widths = np.array([run.width_um for run in members])
        widest = widths.max() / 1000.0
        directions = []
        for (index, end), run, length in zip(junction.runs, members, lengths):
            outward = run.points if end == 0 else run.points[::-1]
            far = min(
                max(JUNCTION_CLEAR_PX * pixel, widest)
                + max(JUNCTION_CHORD_PX * pixel, 2.0 * widest),
                0.9 * length,
            )
            near = min(max(JUNCTION_CLEAR_PX * pixel, widest), 0.5 * far)
            directions.append(_unit(point_along(outward, far) - point_along(outward, near)))
        to_disc = _unit(np.asarray(disc, dtype=float) - junction.position)
        cosines = [float(direction @ to_disc) for direction in directions]
        parent = int(np.argmax(cosines))
        if (
            cosines[parent] < PARENT_MIN_COSINE
            or widths[parent] < PARENT_MIN_WIDTH_RATIO * widths.max()
        ):
            continue
        larger, smaller = sorted(
            (k for k in range(3) if k != parent), key=lambda k: -widths[k]
        )
        onward = -directions[parent]
        # the upstream run of a node table arrives at the junction with its last point
        upstream = members[parent].downstream and junction.runs[parent][1] == 1
        exponent = float("nan")
        if upstream and all(np.isfinite(run.diameter_um) for run in members):
            exponent = junction_exponent(
                members[parent].diameter_um,
                max(members[larger].diameter_um, members[smaller].diameter_um),
                min(members[larger].diameter_um, members[smaller].diameter_um),
            )
        rows.append(
            {
                "x": float(junction.position[0]),
                "y": float(junction.position[1]),
                "vtype": members[parent].vtype,
                "parent_um": float(widths[parent]),
                "larger_um": float(widths[larger]),
                "smaller_um": float(widths[smaller]),
                "asymmetry": float(widths[smaller] / widths[larger]),
                "area_ratio": float(
                    (widths[larger] ** 2 + widths[smaller] ** 2) / widths[parent] ** 2
                ),
                "angle_deg": _angle_deg(directions[larger], directions[smaller]),
                "larger_deviation_deg": _angle_deg(directions[larger], onward),
                "smaller_deviation_deg": _angle_deg(directions[smaller], onward),
                "parent_true_um": float(members[parent].diameter_um),
                "exponent": exponent,
            }
        )
    columns = [
        "x",
        "y",
        "vtype",
        "parent_um",
        "larger_um",
        "smaller_um",
        "asymmetry",
        "area_ratio",
        "angle_deg",
        "larger_deviation_deg",
        "smaller_deviation_deg",
        "parent_true_um",
        "exponent",
    ]
    return pd.DataFrame(rows, columns=columns)


def run_table(runs: list[Run], junctions: list[Junction]) -> pd.DataFrame:
    """One row per run: ``length_mm``, ``width_um``, ``vtype``, ``between_junctions``
    (a junction at both ends), the positions of its ends and ``arc_over_chord``
    (:func:`smoothed_arc_over_chord`; NaN for a run too short to tell)."""
    rows = [
        {
            "length_mm": run.length,
            "width_um": run.width_um,
            "vtype": run.vtype,
            "between_junctions": run.start >= 0 and run.end >= 0,
            "x0": float(run.points[0, 0]),
            "y0": float(run.points[0, 1]),
            "x1": float(run.points[-1, 0]),
            "y1": float(run.points[-1, 1]),
            "arc_over_chord": smoothed_arc_over_chord(run.points),
        }
        for run in runs
    ]
    columns = [
        "length_mm",
        "width_um",
        "vtype",
        "between_junctions",
        "x0",
        "y0",
        "x1",
        "y1",
        "arc_over_chord",
    ]
    return pd.DataFrame(rows, columns=columns)


def _median(values: pd.Series | np.ndarray, minimum: int = MIN_JUNCTIONS) -> float:
    values = np.asarray(values, dtype=float)
    values = values[~np.isnan(values)]
    return float(np.median(values)) if len(values) >= minimum else float("nan")


def branching_summary(
    junction_rows: pd.DataFrame, run_rows: pd.DataFrame, disc: np.ndarray, dfd: float
) -> dict[str, float]:
    """The junction and run quantities of the scorecard, from the two tables.

    Junctions and run ends inside ``DISC_ZONE_DFD`` of the disc centre are left out:
    trunks overlap there and a label does not show how they divide.
    """
    disc = np.asarray(disc, dtype=float)
    trunk, wide = TRUNK_CLASS_PX * UM_PER_PX, WIDE_TRUNK_CLASS_PX * UM_PER_PX
    away = np.hypot(junction_rows["x"] - disc[0], junction_rows["y"] - disc[1]) > (
        DISC_ZONE_DFD * dfd
    )
    measured = junction_rows[away.to_numpy()] if len(junction_rows) else junction_rows
    parent = measured["parent_um"]
    trunks = measured[parent > trunk]
    side = measured[
        (parent > SIDE_BRANCH_PARENT_PX * UM_PER_PX)
        & (measured["asymmetry"] < SIDE_BRANCH_ASYMMETRY)
    ]
    summary = {
        "junctions_measured": float(len(measured)),
        f"asymmetry_parent_{class_name(WIDE_TRUNK_CLASS_PX)}": _median(
            measured.loc[parent > wide, "asymmetry"]
        ),
        f"asymmetry_parent_{int(round(trunk))}_{int(round(wide))}um": _median(
            measured.loc[(parent > trunk) & (parent <= wide), "asymmetry"]
        ),
        "junction_area_ratio": _median(trunks["area_ratio"]),
        "bifurcation_angle_deg": _median(trunks["angle_deg"]),
        "side_branch_main_deviation_deg": _median(side["larger_deviation_deg"]),
        "side_branch_deviation_deg": _median(side["smaller_deviation_deg"]),
    }
    if len(run_rows):
        start_away = np.hypot(run_rows["x0"] - disc[0], run_rows["y0"] - disc[1]) > (
            DISC_ZONE_DFD * dfd
        )
        end_away = np.hypot(run_rows["x1"] - disc[0], run_rows["y1"] - disc[1]) > (
            DISC_ZONE_DFD * dfd
        )
        between = run_rows[(run_rows["between_junctions"] & start_away & end_away).to_numpy()]
        summary["run_between_junctions_dfd"] = _median(between["length_mm"]) / dfd
        ratio = run_rows["arc_over_chord"]
        summary["arc_over_chord_wide"] = _median(ratio[run_rows["width_um"] > trunk])
        summary["arc_over_chord_thin"] = _median(ratio[run_rows["width_um"] <= trunk])
    else:
        summary.update(
            run_between_junctions_dfd=float("nan"),
            arc_over_chord_wide=float("nan"),
            arc_over_chord_thin=float("nan"),
        )
    return summary


def network_runs(network: Network) -> tuple[list[Run], list[Junction]]:
    """The labelled vessels inside the field of a node table as runs and junctions."""
    usable = network.labelled & network.in_field
    usable[usable] &= network.in_field[network.parent[usable]]
    children: list[list[int]] = [[] for _ in range(len(network.xy))]
    for row in np.flatnonzero(usable).tolist():
        children[network.parent[row]].append(row)
    degree = np.array([len(kids) for kids in children]) + usable
    # a vertex is where a run begins or ends: every node that is not passed through
    passed = usable & (degree == 2)
    lengths = np.hypot(*(network.xy - network.xy[np.maximum(network.parent, 0)]).T)
    runs: list[Run] = []
    positions: dict[int, np.ndarray] = {}
    for vertex in np.flatnonzero((degree > 0) & ~passed).tolist():
        for child in children[vertex]:
            rows = [child]
            while passed[rows[-1]]:
                rows.append(children[rows[-1]][0])
            last = rows[-1]
            weights = lengths[rows] / max(float(lengths[rows].sum()), 1e-12)
            positions[vertex] = network.xy[vertex]
            positions[last] = network.xy[last]
            runs.append(
                Run(
                    points=network.xy[[vertex] + rows],
                    width_um=float(weights @ network.label_um[rows]),
                    start=vertex if degree[vertex] >= 2 else -1,
                    end=last if degree[last] >= 2 else -1,
                    vtype=int(network.vtype[child]),
                    diameter_um=float(weights @ network.diameter_um[rows]),
                    downstream=True,
                )
            )
    return reduce_graph(runs, positions)


# ----------------------------------------------------------------------------
# summaries shared by labels and networks
# ----------------------------------------------------------------------------
def disc_circle_summary(
    widths_um: Mapping[int, np.ndarray],
    angles: Mapping[int, np.ndarray],
    shares: Mapping[int, np.ndarray] | None = None,
) -> dict[str, float]:
    """What crosses the circle around the disc: ``widths_um`` and ``angles`` hold, per
    vessel type, the label width of every crossing and its angle around the disc.

    ``shares`` says how much of a vessel each crossing is (default: one). A vessel
    that an artery/vein label leaves unassigned is half an artery and half a vein: it
    counts a half in each tree, and it is neither the widest vessel of a tree nor part
    of its central equivalent or of the alternation of its trunks.
    """
    summary: dict[str, float] = {}
    equivalent = {}
    whole = {}
    for vessel_type, name in TREE_NAMES.items():
        widths = np.asarray(widths_um[vessel_type], dtype=float)
        share = (
            np.ones(len(widths))
            if shares is None
            else np.asarray(shares[vessel_type], dtype=float)
        )
        whole[vessel_type] = share >= 1.0
        summary[f"disc_circle_{name}_all"] = float(share.sum())
        for limit in WIDTH_CLASSES_PX:
            summary[f"disc_circle_{name}_{class_name(limit)}"] = float(
                share[widths > limit * UM_PER_PX].sum()
            )
        widths = widths[whole[vessel_type]]
        widest = "artery" if vessel_type == ARTERY else "vein"
        summary[f"widest_{widest}_um"] = float(widths.max()) if len(widths) else float("nan")
        equivalent[vessel_type] = knudtson_equivalent(widths, vessel_type)
    summary["crae_um"], summary["crve_um"] = equivalent[ARTERY], equivalent[VEIN]
    summary["avr"] = (
        equivalent[ARTERY] / equivalent[VEIN] if equivalent[VEIN] > 0 else float("nan")
    )
    trunk = TRUNK_CLASS_PX * UM_PER_PX
    around = sorted(
        (float(angle), vessel_type)
        for vessel_type in TREE_NAMES
        for width, angle, counted in zip(
            widths_um[vessel_type], angles[vessel_type], whole[vessel_type]
        )
        if counted and width > trunk
    )
    types = [vessel_type for _, vessel_type in around]
    summary["disc_circle_alternation"] = (
        float(np.mean([types[k] != types[k - 1] for k in range(len(types))]))
        if len(types) >= 4
        else float("nan")
    )
    return summary


def station_summary(
    offsets_dfd: Mapping[float, np.ndarray], widths_um: Mapping[float, np.ndarray]
) -> dict[str, float]:
    """The venous arcades at stations along the disc-fovea axis.

    Per station (its distance from the disc in DFD), ``offsets_dfd`` holds the signed
    distance from the axis (positive superior) of every vein that crosses the line
    perpendicular to the axis there, and ``widths_um`` its label width. The arcade on
    each side is the widest of them.
    """
    summary: dict[str, float] = {}
    for station in STATION_CALIBERS_DFD:
        offsets = np.asarray(offsets_dfd[station], dtype=float)
        widths = np.asarray(widths_um[station], dtype=float)
        calibers = []
        for name, side in (("superior", offsets > 0), ("inferior", offsets < 0)):
            offset = float("nan")
            if side.any():
                widest = int(np.argmax(np.where(side, widths, -1.0)))
                offset = float(abs(offsets[widest]))
                calibers.append(float(widths[widest]))
            if station in STATION_OFFSETS_DFD:
                summary[f"{name}_vein_offset_dfd_at_{station}"] = offset
        summary[f"arcade_vein_caliber_um_at_{station}"] = (
            float(np.mean(calibers)) if len(calibers) == 2 else float("nan")
        )
    return summary


def raphe_summary(
    crossings_um: Sequence[np.ndarray], horizontal_um: np.ndarray
) -> dict[str, float]:
    """Crossings of the raphe: ``crossings_um`` holds, for every ray of
    ``RAPHE_ANGLES_DEG``, the label widths of the vessels that cross it within
    ``RAPHE_SPAN_DFD`` of the fovea. The raphe is the ray that the fewest cross.

    ``horizontal_um`` holds the same for the horizontal of the image temporal to the
    fovea, which is reported beside it: real eyes do have vessels crossing that line.
    """
    wide = [int((np.asarray(widths) > RAPHE_WIDE_UM).sum()) for widths in crossings_um]
    every = [len(widths) for widths in crossings_um]
    return {
        f"raphe_crossings_gt{int(RAPHE_WIDE_UM)}um": float(min(wide)),
        "raphe_crossings_all": float(min(every)),
        f"horizontal_meridian_crossings_gt{int(RAPHE_WIDE_UM)}um": float(
            (np.asarray(horizontal_um) > RAPHE_WIDE_UM).sum()
        ),
        "horizontal_meridian_crossings_all": float(len(horizontal_um)),
    }


# ----------------------------------------------------------------------------
# the network side
# ----------------------------------------------------------------------------
def circle_crossings(
    network: Network, centre: np.ndarray, radius: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Labelled segments that cross a circle, inside the field: node rows, crossing
    points and their angles around the centre (degrees from the +x axis)."""
    start, end, rows = network.segments()
    from_start = np.hypot(*(start - centre).T)
    from_end = np.hypot(*(end - centre).T)
    crossing = (from_start < radius) != (from_end < radius)
    span = np.where(crossing, from_end - from_start, 1.0)
    points = start + ((radius - from_start) / span)[:, None] * (end - start)
    crossing &= network.field.contains(points / network.dfd)
    points = points[crossing]
    angles = np.degrees(np.arctan2(points[:, 1] - centre[1], points[:, 0] - centre[0]))
    return rows[crossing], points, angles


def line_crossings(
    network: Network, origin: np.ndarray, direction: np.ndarray, low: float, high: float
) -> tuple[np.ndarray, np.ndarray]:
    """Labelled segments that cross the line through ``origin`` along the unit vector
    ``direction`` at a position between ``low`` and ``high`` (mm from the origin),
    inside the field: node rows and positions along the line."""
    start, end, rows = network.segments()
    normal = np.array([-direction[1], direction[0]])
    side_start = (start - origin) @ normal
    side_end = (end - origin) @ normal
    crossing = (side_start < 0) != (side_end < 0)
    span = np.where(crossing, side_start - side_end, 1.0)
    points = start + (side_start / span)[:, None] * (end - start)
    along = (points - origin) @ direction
    crossing &= (
        (along >= low) & (along <= high) & network.field.contains(points / network.dfd)
    )
    return rows[crossing], along[crossing]


def fovea_clearance(network: Network, wider_than_um: float = 0.0) -> float:
    """Distance (mm) from the fovea to the edge of the nearest labelled vessel whose
    label is wider than ``wider_than_um``; NaN when there is none."""
    start, end, rows = network.segments(network.labelled & (network.label_um > wider_than_um))
    if len(rows) == 0:
        return float("nan")
    to_axis = distance_to_segments(np.zeros(2), start, end)
    return float(np.maximum(to_axis - network.label_um[rows] / 2000.0, 0.0).min())


def _in_region(network: Network, points: np.ndarray) -> np.ndarray:
    """Whether points (mm) lie inside the field and outside the disc zone."""
    scaled = points / network.dfd
    apart = np.hypot(*(scaled - network.disc / network.dfd).T) > DISC_ZONE_DFD
    return network.field.contains(scaled) & apart


def _region_area(network: Network) -> float:
    """Area of the field outside the disc zone, in DFD^2."""
    disc = network.disc / network.dfd
    field = network.field
    grid_x = np.arange(
        field.centre[0] - field.radius, field.centre[0] + field.radius, AREA_GRID_DFD
    )
    grid_y = np.arange(-field.bottom, field.top, AREA_GRID_DFD)
    cells = (
        np.stack(np.meshgrid(grid_x, grid_y), axis=-1).reshape(-1, 2) + AREA_GRID_DFD / 2.0
    )
    counted = field.contains(cells) & (np.hypot(*(cells - disc).T) > DISC_ZONE_DFD)
    return float(counted.sum()) * AREA_GRID_DFD**2


def _spacing(network: Network) -> float:
    """Length-weighted median distance (mm) from artery centrelines to the edge of the
    nearest vein, over labelled vessels inside the field and outside the disc zone."""
    start, end, rows = network.segments()
    middle_in = _in_region(network, (start + end) / 2.0)
    pixel = MM_PER_PX
    samples: dict[int, tuple[np.ndarray, np.ndarray]] = {}
    for vessel_type in (ARTERY, VEIN):
        chosen = middle_in & (network.vtype[rows] == vessel_type)
        if not chosen.any():
            return float("nan")
        length = np.hypot(*(end[chosen] - start[chosen]).T)
        pieces = np.maximum(np.ceil(length / (2.0 * pixel)).astype(int), 1)
        segment = np.repeat(np.arange(int(chosen.sum())), pieces)
        first = np.cumsum(pieces) - pieces
        along = (np.arange(len(segment)) - first[segment] + 0.5) / pieces[segment]
        points = (
            start[chosen][segment] + along[:, None] * (end[chosen] - start[chosen])[segment]
        )
        extra = (
            network.label_um[rows[chosen]][segment] / 2000.0
            if vessel_type == VEIN
            else (length / pieces)[segment]
        )
        samples[vessel_type] = (points, extra)
    artery_points, weights = samples[ARTERY]
    vein_points, half_width = samples[VEIN]
    distance, nearest = cKDTree(vein_points).query(artery_points)
    to_edge = np.maximum(distance - half_width[nearest], 0.0)
    order = np.argsort(to_edge)
    cumulative = np.cumsum(weights[order])
    return float(to_edge[order][np.searchsorted(cumulative, 0.5 * cumulative[-1])])


def _exponents(junction_rows: pd.DataFrame) -> dict[str, float]:
    in_class = (junction_rows["parent_true_um"] >= LUO_PARENT_UM[0]) & (
        junction_rows["parent_true_um"] <= LUO_PARENT_UM[1]
    )
    return {
        f"junction_exponent_{name}": _median(
            junction_rows.loc[in_class & (junction_rows["vtype"] == vessel_type), "exponent"]
        )
        for vessel_type, name in ((ARTERY, "artery"), (VEIN, "vein"))
    }


def anatomy_card(nodes: pd.DataFrame, field: Field | None = None) -> dict[str, float]:
    """Every quantity of the scorecard for one node table.

    ``field`` is the camera's field of view in the frame of the eye (default: the mean
    field of the HRF photographs in disc-fovea distances, :func:`standard_field`,
    which scales with the eye). A quantity that the network does not allow to be
    measured (no vein at a station, too few junctions in a class) is NaN.
    """
    network = read_network(nodes, field)
    dfd = network.dfd
    disc = network.disc
    axis = _unit(-disc)  # from the disc to the fovea
    superior = np.array([-axis[1], axis[0]])
    if superior[1] < 0:
        superior = -superior
    card: dict[str, float] = {
        "disc_fovea_distance_mm": dfd,
        "fovea_below_disc_deg": float(np.degrees(np.arctan2(disc[1], disc[0]))),
        "disc_fovea_over_disc_diameter": dfd / network.disc_diameter,
    }

    # trunks at the disc
    radius = DISC_CIRCLE_DFD * dfd
    rows, _, angles = circle_crossings(network, disc, radius)
    widths, around = {}, {}
    for vessel_type in TREE_NAMES:
        chosen = network.vtype[rows] == vessel_type
        arc, widths[vessel_type] = overlapping_as_one(
            np.radians(angles[chosen]) * radius * 1000.0,
            network.label_um[rows[chosen]],
            period=2.0 * np.pi * radius * 1000.0,
        )
        around[vessel_type] = np.degrees(arc / (radius * 1000.0))
    card.update(disc_circle_summary(widths, around))

    # arcades
    offsets, widths = {}, {}
    for station in STATION_CALIBERS_DFD:
        rows, along = line_crossings(
            network,
            disc + station * dfd * axis,
            superior,
            -STATION_REACH_DFD * dfd,
            STATION_REACH_DFD * dfd,
        )
        veins = network.vtype[rows] == VEIN
        offsets[station], widths[station] = along[veins] / dfd, network.label_um[rows[veins]]
    card.update(station_summary(offsets, widths))

    # macula and raphe
    card["fovea_to_vessel_dfd"] = fovea_clearance(network) / dfd
    for limit in FOVEA_CLEARANCE_UM:
        card[f"fovea_to_vessel_gt{int(limit)}um_dfd"] = fovea_clearance(network, limit) / dfd
    to_disc = _unit(disc)
    rays = []
    for angle in RAPHE_ANGLES_DEG:
        rows, _ = line_crossings(
            network,
            np.zeros(2),
            _rotated(to_disc, float(angle)),
            RAPHE_SPAN_DFD[0] * dfd,
            RAPHE_SPAN_DFD[1] * dfd,
        )
        rays.append(network.label_um[rows])
    rows, _ = line_crossings(
        network,
        np.zeros(2),
        np.array([-1.0, 0.0]),
        RAPHE_SPAN_DFD[0] * dfd,
        RAPHE_SPAN_DFD[1] * dfd,
    )
    card.update(raphe_summary(rays, network.label_um[rows]))

    # the two trees
    start, end, rows = network.segments()
    length = np.hypot(*(end - start).T)
    # a segment is in the region when its middle is: unbiased where vessels leave it
    counted = _in_region(network, (start + end) / 2.0)
    arteries = network.vtype[rows] == ARTERY
    total = float(length[counted].sum())
    card["centreline_density_per_dfd"] = total / (_region_area(network) * dfd)
    card["artery_share_of_length"] = (
        float(length[counted & arteries].sum()) / total if total > 0 else float("nan")
    )
    card["artery_to_vein_spacing_dfd"] = _spacing(network) / dfd
    _, _, points = crossing_points(
        start[arteries], end[arteries], start[~arteries], end[~arteries]
    )
    points = points[_in_region(network, points)]
    card["artery_vein_crossings"] = float(merged_count(points, CROSSING_MERGE_PX * MM_PER_PX))
    same = 0
    for chosen in (arteries, ~arteries):
        first, second, _ = crossing_points(
            start[chosen], end[chosen], start[chosen], end[chosen]
        )
        ids = rows[chosen]
        adjacent = (
            (network.parent[ids[first]] == ids[second])
            | (network.parent[ids[second]] == ids[first])
            | (network.parent[ids[first]] == network.parent[ids[second]])
        )
        same += int((~adjacent & (first < second)).sum())
    card["same_type_crossings"] = float(same)
    joined = np.flatnonzero((network.link >= 0) & network.labelled)
    card["visible_anastomoses"] = float(len(joined))

    # junctions and runs
    runs, junctions = network_runs(network)
    junction_rows = junction_table(runs, junctions, disc)
    card.update(branching_summary(junction_rows, run_table(runs, junctions), disc, dfd))
    card.update(_exponents(junction_rows))
    card["labelled_length_mm"] = float(
        length[network.field.contains((start + end) / 2.0 / dfd)].sum()
    )
    return card


# ----------------------------------------------------------------------------
# the label side
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class Labels:
    """Expert labels of one photograph at its own resolution.

    ``vessel``, ``artery`` and ``vein`` are boolean images and ``fov`` the field of
    view. ``fovea`` and ``disc`` are (column, row) in pixels, ``disc_diameter`` is in
    pixels and ``mm_per_px`` the image scale.
    """

    vessel: np.ndarray
    artery: np.ndarray
    vein: np.ndarray
    fov: np.ndarray
    fovea: tuple[float, float]
    disc: tuple[float, float]
    disc_diameter: float
    disc_on_right: bool
    mm_per_px: float = MM_PER_PX

    @property
    def side(self) -> float:
        return 1.0 if self.disc_on_right else -1.0

    @property
    def dfd_px(self) -> float:
        return float(np.hypot(self.disc[0] - self.fovea[0], self.disc[1] - self.fovea[1]))

    def to_eye(self, col: np.ndarray | float, row: np.ndarray | float) -> np.ndarray:
        """Pixels to the frame of the eye (mm; fovea at the origin, x towards the disc,
        y superior)."""
        return np.stack(
            [
                self.side * (np.asarray(col, dtype=float) - self.fovea[0]) * self.mm_per_px,
                (self.fovea[1] - np.asarray(row, dtype=float)) * self.mm_per_px,
            ],
            axis=-1,
        )


def hrf_labels(
    frame: str, download: bool = True, field: str = observation.DEFAULT_FIELD
) -> Labels:
    """The expert labels of one HRF photograph with its packaged landmarks.

    What the artery/vein label leaves unassigned (its third colour: the trunks on the
    disc, patches where an artery and a vein cross, whole twigs) is in both trees;
    :func:`label_card` says how such a vessel is counted. ``field`` is the field of
    view (:func:`observation.native_fov`). Raises
    ``reference_data.ReferenceDataUnavailable`` when the masks or labels are neither
    cached nor, with ``download``, obtainable.
    """
    info = observation.frame_info(frame)
    masks = {path.stem: path for path in reference_data.fetch_hrf_masks(download=download)}
    labels = {
        path.name[: len(frame)]: path
        for path in reference_data.fetch_hrf_av_labels(download=download)
    }
    fov = observation.native_fov(frame, field)
    artery, vein = reference_data.load_av_label(labels[frame])
    return Labels(
        vessel=(reference_data.load_mask(masks[frame]) > 127) & fov,
        artery=artery & fov,
        vein=vein & fov,
        fov=fov,
        fovea=(info["fovea_x"], info["fovea_y"]),
        disc=(info["disc_cx"], info["disc_cy"]),
        disc_diameter=0.5 * (info["disc_dh"] + info["disc_dv"]),
        disc_on_right=bool(info["disc_on_right"]),
    )


def _sample(image: np.ndarray, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    rows = np.clip(np.rint(y).astype(int), 0, image.shape[0] - 1)
    cols = np.clip(np.rint(x).astype(int), 0, image.shape[1] - 1)
    return image[rows, cols]


@dataclass(frozen=True)
class TreeLabel:
    """A label image ready to be measured.

    ``mask`` is the image, ``distance`` its distance transform and ``skeleton`` its
    centreline inside the field of view, which ``graph`` holds as junctions and ordered
    chains. ``area`` gives, for every centreline pixel, the number of label pixels that
    are nearer to it than to any other, and ``chain`` and ``place`` say on which chain
    of the graph a centreline pixel lies (-1 for the pixels of a junction) and where
    along it.
    """

    mask: np.ndarray
    distance: np.ndarray
    skeleton: np.ndarray
    graph: structure.SkeletonGraph
    area: np.ndarray
    chain: np.ndarray
    place: np.ndarray


def measurable(mask: np.ndarray, fov: np.ndarray) -> TreeLabel:
    """A label image with its centreline and what it takes to read stroke widths."""
    distance = ndimage.distance_transform_edt(mask)
    skeleton = structure.thin(mask) & fov
    graph = structure.skeleton_graph(mask, skeleton, 2.0 * distance)
    nearest_row, nearest_col = ndimage.distance_transform_edt(
        ~skeleton, return_distances=False, return_indices=True
    )
    owner = (nearest_row * mask.shape[1] + nearest_col)[mask]
    chain = np.full(mask.shape, -1, dtype=np.int32)
    place = np.zeros(mask.shape, dtype=np.int32)
    for number, branch in enumerate(graph.branches):
        chain[branch.coords[:, 0], branch.coords[:, 1]] = number
        place[branch.coords[:, 0], branch.coords[:, 1]] = np.arange(len(branch.coords))
    return TreeLabel(
        mask=mask,
        distance=distance,
        skeleton=skeleton,
        graph=graph,
        area=np.bincount(owner, minlength=mask.size).reshape(mask.shape),
        chain=chain,
        place=place,
    )


def stroke_width(tree: TreeLabel, row: int, col: int, estimate: float) -> float:
    """Width in pixels of the stroke at a centreline pixel: its area over its length.

    Every label pixel belongs to the centreline pixel nearest to it. The pixels of a
    stretch of the chain about the given one are summed and divided by the length of
    the stretch: ``STROKE_STRETCH_WIDTHS`` widths each way, without the stretch of one
    width at each end of the chain, where the blob of a junction or the cap of the
    stroke is. ``estimate`` is the width that says how far that is, twice the distance
    transform at the place. It is also the answer where the chain has no such stretch
    of three pixels or more: twice the distance transform reads a stroke on a lattice
    (5.66, 6, 6.32 px ...), which puts a brush of exactly 6 or 10 px on the limit of a
    class and never above it.
    """
    width = _stretch_width(tree, row, col, estimate)
    return estimate if width is None else width


def _stretch_width(tree: TreeLabel, row: int, col: int, estimate: float) -> float | None:
    """The area of a stroke over its length about a centreline pixel
    (:func:`stroke_width`), or None where the chain has no stretch to read: at the
    pixel of a junction, and on a chain that is not longer than the blobs or caps at
    its two ends."""
    number = int(tree.chain[row, col])
    if number < 0:
        return None
    coords = tree.graph.branches[number].coords
    smooth = structure.smooth_chain(coords)
    arc = np.r_[0.0, np.cumsum(np.hypot(*np.diff(smooth, axis=0).T))]
    here = arc[int(tree.place[row, col])]
    reach = max(STROKE_STRETCH_WIDTHS * estimate, STROKE_STRETCH_PX)
    stretch = np.flatnonzero(
        (np.abs(arc - here) <= reach) & (arc > estimate) & (arc < arc[-1] - estimate)
    )
    if len(stretch) < 3:
        return None
    # every pixel of the chain stands for one step along it
    length = (arc[stretch[-1]] - arc[stretch[0]]) * len(stretch) / (len(stretch) - 1)
    return float(tree.area[coords[stretch, 0], coords[stretch, 1]].sum() / length)


def _widest_vessel(
    tree: TreeLabel, reached: Sequence[tuple[int, int]], estimate: float
) -> float:
    """Width in pixels of the widest vessel among those whose centreline a run of a
    curve reaches: ``reached`` holds the centreline pixels, the one nearest the middle
    of the run first.

    A run on one chain is read at that pixel (:func:`stroke_width`), also where the
    chain is too short to read a stroke on: the answer is then twice the distance
    transform, as it was. A run that reaches several chains, or a junction, lies on
    several vessels: a vessel and a branch that leaves it along the curve, or the
    vessels that meet at the junction. Each is read where the run reaches it, a
    vessel at a reached junction at its end there, and the run is as wide as the
    widest of them, as vessels of a network whose strokes overlap on the curve are
    one crossing as wide as the wider. Among them a chain without a stretch to read
    (a short piece of a vessel between two junctions, a spur in the blob of one) is
    as wide as twice the distance transform at the place says, and no wider than the
    widest vessel that it joins (:func:`_joined_widths`).
    """
    graph = tree.graph
    places: dict[int, tuple[int, int]] = {}
    junctions: set[int] = set()
    for row, col in reached:
        number = int(tree.chain[row, col])
        if number >= 0:
            places.setdefault(number, (row, col))
        elif graph.node_labels[row, col] > 0:
            junctions.add(int(graph.node_labels[row, col]) - 1)
    if len(places) == 1 and not junctions:
        return stroke_width(tree, *reached[0], estimate)
    for node in sorted(junctions):
        for number, place, _ in _meeting_at(tree, node, estimate):
            places.setdefault(number, place)
    widths = []
    for number, (row, col) in places.items():
        width = _stretch_width(tree, row, col, estimate)
        if width is None:
            joined = _joined_widths(tree, number, estimate)
            width = min(2.0 * float(tree.distance[row, col]), max(joined, default=np.inf))
        widths.append(width)
    return max(widths, default=estimate)


def _joined_widths(tree: TreeLabel, number: int, estimate: float) -> list[float]:
    """Widths in pixels of the vessels that a chain without a stretch to read joins.

    They are the chains that meet it at its two ends and can be read. Where it meets
    one, the chains beyond those that cannot be read either count too, on to the
    first that can: a trunk from which twigs leave close together is read beyond its
    short pieces so, and not held to the twigs. Looking further only adds to what a
    chain joins. One that meets nothing readable at its own ends joins nothing: what
    can be read further off may be its own vessel grown thinner.
    """
    widths: list[float] = []
    seen, ahead = {number}, [number]
    while ahead:
        piece = ahead.pop()
        for node in tree.graph.branches[piece].ends:
            if node < 0:
                continue
            for other, _, width in _meeting_at(tree, node, estimate):
                if other in seen:
                    continue
                seen.add(other)
                if width is None:
                    ahead.append(other)
                else:
                    widths.append(width)
        if piece == number and not widths:
            break
    return widths


def _meeting_at(
    tree: TreeLabel, junction: int, estimate: float
) -> list[tuple[int, tuple[int, int], float | None]]:
    """The chains that meet at a junction of a label's centreline: the number of each,
    its pixel next to the junction and the width of its stroke read from there (None
    where it has no stretch to read)."""
    meeting = []
    for number, end in tree.graph.incident[junction]:
        row, col = tree.graph.branches[number].coords[-1 if end else 0]
        place = (int(row), int(col))
        meeting.append((number, place, _stretch_width(tree, *place, estimate)))
    return meeting


@dataclass(frozen=True)
class Crossing:
    """A vessel of a label image where a sampled curve crosses it: the index of the
    middle point of the crossing on the curve, the width of the stroke in pixels, the
    pixels of the curve that lie on the stroke (rows, columns) and the centreline pixel
    that the curve reaches nearest to the middle of the crossing."""

    middle: int
    width: float
    rows: np.ndarray
    cols: np.ndarray
    axis: tuple[int, int]


def curve_crossings(
    tree: TreeLabel,
    fov: np.ndarray,
    x: np.ndarray,
    y: np.ndarray,
    closed: bool = False,
) -> list[Crossing]:
    """Vessels of a label image that a sampled curve crosses.

    ``x`` and ``y`` are the pixel coordinates of points along the curve, half a pixel
    apart. A crossing is a run of points on the label, inside the field of view, that
    reaches the centreline of the vessel: a curve that only grazes the edge of a
    stroke does not cross the vessel. Its width is that of the stroke where the curve
    reaches the centreline (:func:`stroke_width`), whatever the angle at which it is
    crossed. A run is one crossing also where it lies on several vessels, as one blob
    of a label is: a vessel with a branch that leaves it along the curve, or a
    junction. It is then as wide as the widest of them (:func:`_widest_vessel`), not
    as wide as the one that happens to lie under its middle. Runs that follow each
    other on the curve within ``SPLIT_RUN_PX`` and reach the same chain of the
    centreline on one pass of the vessel (:func:`_on_one_pass`) are one crossing too,
    as wide as the widest of them and at the place of the longest: a vessel is not
    counted once more for every pixel of background that splits the run on it. Two
    passes are two crossings however close, as they are on a network: a vessel that
    turns back and crosses the curve again beside itself. Runs further apart are
    crossings of their own, also on one chain: a vessel that comes back across the
    curve, and one that lies along it with the curve on the edge of its stroke. A
    ``closed`` curve is read as a ring, so that no crossing is split at its seam.

    A turn is known by the way round it. A vessel that turns within a few pixels of
    the curve, or bends by a right angle or less where the curve cuts the inside of
    the bend, has hardly more chain between its two runs than these are apart, and
    is still one crossing where a network has two.
    """
    mask, centreline = tree.mask, tree.skeleton
    inside = (x >= 0) & (x < mask.shape[1]) & (y >= 0) & (y < mask.shape[0])
    inside &= _sample(fov, x, y)
    on_label = _sample(mask, x, y) & inside
    shift = int(np.argmin(on_label)) if closed else 0
    order = (np.arange(len(x)) + shift) % len(x)
    on_label = on_label[order]
    edges = np.diff(np.r_[False, on_label, False].astype(np.int8))
    begins, ends = np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)
    rows = np.clip(np.rint(y[order]).astype(int), 0, mask.shape[0] - 1)
    cols = np.clip(np.rint(x[order]).astype(int), 0, mask.shape[1] - 1)
    depth = tree.distance[rows, cols]
    runs: list[Crossing] = []
    spans: list[tuple[int, int]] = []
    chains: list[dict[int, list[tuple[int, int]]]] = []
    for begin, end in zip(begins, ends):
        # a sampled curve can slip between two diagonal pixels of a centreline, so a
        # point is on the centreline when one of the nine pixels around it is
        middle = (begin + end) // 2
        nearest = sorted(range(begin, end), key=lambda point: abs(point - middle))
        on_axis = (
            next(
                (
                    (row, col)
                    for row, col in _around(rows[point], cols[point], mask.shape)
                    if centreline[row, col]
                ),
                None,
            )
            for point in nearest
        )
        reached = [pixel for pixel in on_axis if pixel is not None]
        if not reached:
            continue
        estimate = 2.0 * float(depth[begin:end].max())
        runs.append(
            Crossing(
                middle=int(order[middle]),
                width=_widest_vessel(tree, reached, estimate),
                rows=rows[begin:end],
                cols=cols[begin:end],
                axis=reached[0],
            )
        )
        spans.append((int(begin), int(end)))
        on_chain: dict[int, list[tuple[int, int]]] = {}
        for pixel in reached:
            on_chain.setdefault(int(tree.chain[pixel]), []).append(pixel)
        on_chain.pop(-1, None)
        chains.append(on_chain)

    step = float(np.hypot(x[1] - x[0], y[1] - y[0])) if len(x) > 1 else 0.0
    apart = round(SPLIT_RUN_PX / step) if step > 0 else 0

    def on_one_vessel(first: int, second: int) -> bool:
        """Whether two runs that follow each other on the curve are one crossing."""
        gap = (spans[second][0] - spans[first][1]) % len(x)
        return gap <= apart and any(
            _on_one_pass(tree, chains[first][chain], chains[second][chain])
            for chain in chains[first].keys() & chains[second].keys()
        )

    crossings: list[list[int]] = []
    for number in range(len(runs)):
        if crossings and on_one_vessel(number - 1, number):
            crossings[-1].append(number)
        else:
            crossings.append([number])
    if closed and len(crossings) > 1 and on_one_vessel(len(runs) - 1, 0):
        crossings[0] = crossings.pop() + crossings[0]
    return [_as_one([runs[number] for number in crossing]) for crossing in crossings]


def _on_one_pass(
    tree: TreeLabel, first: Sequence[tuple[int, int]], second: Sequence[tuple[int, int]]
) -> bool:
    """Whether two runs of a curve reach a chain of a centreline on one pass of its
    vessel: ``first`` and ``second`` hold the pixels of the chain that each reaches.

    On one pass the chain goes straight from the one run to the other: of the pixels
    that the two reach, the two nearest each other along the chain have no more of it
    between them than they are apart in the image, to ``SPLIT_RUN_PX``. Where a vessel
    turns back and crosses the curve again beside itself, the chain between the two
    runs goes round the turn. The chain is measured in its pixels, which the skeleton
    of a hand-drawn stroke makes up to a pixel more than straight on one pass.
    """
    here, there = np.array(first), np.array(second)
    between = np.abs(
        tree.place[here[:, 0], here[:, 1]][:, None] - tree.place[there[:, 0], there[:, 1]]
    )
    one, other = np.unravel_index(np.argmin(between), between.shape)
    apart = float(np.hypot(*(here[one] - there[other])))
    return bool(between[one, other] <= apart + SPLIT_RUN_PX)


def _as_one(runs: Sequence[Crossing]) -> Crossing:
    """Runs of a curve on one vessel as the one crossing that they are: as wide as the
    widest of them, at the place of the longest."""
    longest = max(runs, key=lambda run: len(run.rows))
    return Crossing(
        middle=longest.middle,
        width=max(run.width for run in runs),
        rows=np.concatenate([run.rows for run in runs]),
        cols=np.concatenate([run.cols for run in runs]),
        axis=longest.axis,
    )


def _around(row: int, col: int, shape: tuple[int, int]) -> list[tuple[int, int]]:
    """A pixel and its eight neighbours inside an image, the pixel itself first and
    the neighbours across an edge before those across a corner."""
    offsets = sorted(
        ((d_row, d_col) for d_row in (-1, 0, 1) for d_col in (-1, 0, 1)),
        key=lambda offset: abs(offset[0]) + abs(offset[1]),
    )
    return [
        (int(row + d_row), int(col + d_col))
        for d_row, d_col in offsets
        if 0 <= row + d_row < shape[0] and 0 <= col + d_col < shape[1]
    ]


def tree_crossings(
    labels: Labels,
    trees: Mapping[int, TreeLabel],
    vessel_type: int,
    x: np.ndarray,
    y: np.ndarray,
    closed: bool = False,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Vessels of one tree that a sampled curve crosses in an artery/vein label: the
    indices of their middle points on the curve, their widths in pixels and how much
    of a vessel of this tree each of them is.

    What the label leaves unassigned is in the image of either tree, so both see a
    crossing on it. Where more than ``UNASSIGNED_RUN_SHARE`` of the run of a crossing
    on the curve is unassigned, the green piece it lies on is followed for
    ``UNASSIGNED_REACH_WIDTHS`` widths:

    - Where strokes of the tree's own colour touch the piece, the vessel is one of the
      tree: an artery and a vein that cross in a patch are a vessel each. Where the
      other colour touches the piece too, the piece is shared, and its width is that
      of the widest stroke of the tree's own colour, read beside the piece, if the
      piece itself is wider: a patch is as wide as the two vessels that cross in it,
      and a stretch on which an artery lies on a vein as wide as the wider. A piece
      that the tree's own colour alone touches is the vessel itself, which is handed
      over to its colour further on or has branches of that colour, on whichever
      sides of the curve, and keeps its own width.
    - Where only the other colour touches it, the vessel is not one of this tree and
      is left out.
    - Where neither does, as on a twig that is unassigned over its length, the kind of
      the vessel is not known: it is half a vessel of either tree.

    The label cannot say more than that. A vessel of the tree's colour that ends on a
    piece is taken to go on under it, as a vein does that lies on an artery for a
    stretch; one that only touches a piece of the other tree there is counted with it.
    And a vessel of the tree's colour that passes through an unassigned vessel which
    nothing of the other colour touches is not told from two branches of that vessel:
    the crossing is as wide as the piece.
    """
    tree = trees[vessel_type]
    unassigned = labels.artery & labels.vein
    own = (labels.artery if vessel_type == ARTERY else labels.vein) & ~unassigned
    other = (labels.vein if vessel_type == ARTERY else labels.artery) & ~unassigned
    middles, widths, shares = [], [], []
    for crossing in curve_crossings(tree, labels.fov, x, y, closed):
        width, share = crossing.width, 1.0
        if unassigned[crossing.rows, crossing.cols].mean() > UNASSIGNED_RUN_SHARE:
            estimate = 2.0 * float(tree.distance[crossing.rows, crossing.cols].max())
            reach = int(np.ceil(max(UNASSIGNED_REACH_WIDTHS * estimate, UNASSIGNED_REACH_PX)))
            margin = reach + UNASSIGNED_STUB_PX
            row, col = crossing.axis
            top, left = max(row - margin, 0), max(col - margin, 0)
            window = (slice(top, row + margin + 1), slice(left, col + margin + 1))
            near = (
                np.hypot(
                    *np.indices(unassigned[window].shape)
                    - np.array([row - top, col - left])[:, None, None]
                )
                <= reach
            )
            pieces, _ = ndimage.label(
                unassigned[window] & near, structure=structure.EIGHT_CONNECTED
            )
            # a run that lies along a vessel can be longer than the window
            run_rows, run_cols = crossing.rows - top, crossing.cols - left
            in_window = (
                (run_rows >= 0)
                & (run_rows < pieces.shape[0])
                & (run_cols >= 0)
                & (run_cols < pieces.shape[1])
            )
            on_curve = pieces[run_rows[in_window], run_cols[in_window]]
            piece = np.isin(pieces, np.unique(on_curve[on_curve > 0]))
            beside = ndimage.binary_dilation(
                piece, structure=structure.EIGHT_CONNECTED, iterations=2
            )
            joined = int((beside & own[window]).sum()) >= UNASSIGNED_TOUCH_PX
            shared = int((beside & other[window]).sum()) >= UNASSIGNED_TOUCH_PX
            if joined and shared:
                stubs = _stub_widths(tree, piece, own[window], (top, left))
                width = min(width, max(stubs)) if stubs else width
            elif shared:
                continue
            elif not joined:
                share = 0.5
        middles.append(crossing.middle)
        widths.append(width)
        shares.append(share)
    return (
        np.array(middles, dtype=int),
        np.array(widths, dtype=float),
        np.array(shares, dtype=float),
    )


def _stub_widths(
    tree: TreeLabel, piece: np.ndarray, own: np.ndarray, corner: tuple[int, int]
) -> list[float]:
    """Widths in pixels of the strokes of a tree's own colour that touch an unassigned
    piece, each read where its centreline is furthest from the piece within
    ``UNASSIGNED_STUB_PX``. ``piece`` and ``own`` are windows of the label whose first
    pixel is ``corner`` in the image."""
    away = ndimage.distance_transform_edt(~piece)
    stubs, n_stubs = ndimage.label(
        own & (away <= UNASSIGNED_STUB_PX), structure=structure.EIGHT_CONNECTED
    )
    rows, cols = np.nonzero(stubs)
    in_image = (rows + corner[0], cols + corner[1])
    on_chain = tree.skeleton[in_image] & (tree.chain[in_image] >= 0)
    rows, cols = rows[on_chain], cols[on_chain]
    widths = []
    for stub in np.unique(stubs[(away <= 2.5) & (stubs > 0)]):
        of_stub = np.flatnonzero(stubs[rows, cols] == stub)
        if len(of_stub) == 0:
            continue
        furthest = of_stub[np.argmax(away[rows[of_stub], cols[of_stub]])]
        row, col = int(rows[furthest] + corner[0]), int(cols[furthest] + corner[1])
        widths.append(stroke_width(tree, row, col, 2.0 * float(tree.distance[row, col])))
    return widths


def _wider_than(mask: np.ndarray, distance: np.ndarray, width_px: float) -> np.ndarray:
    """The part of a label that belongs to strokes at least ``width_px`` wide.

    An inscribed disc of that diameter fits there, over a stretch at least three widths
    long: where two thinner strokes meet such a disc fits too, but only on the spot.
    The disc is that of the distance transform, so a stroke within about half a pixel
    of ``width_px`` falls on either side: the limits in use (7.7 and 11.5 px) are not
    brush sizes, and the reading of a stroke is not moved to one side of them.
    """
    core = distance >= width_px / 2.0
    pieces, n_pieces = ndimage.label(core, structure=np.ones((3, 3), dtype=bool))
    sizes = np.bincount(pieces.ravel(), minlength=n_pieces + 1)
    sizes[0] = 0
    core = (sizes >= 3.0 * width_px)[pieces]
    if not core.any():
        return core
    return mask & (ndimage.distance_transform_edt(~core) < width_px / 2.0)


def _fovea_clearances(labels: Labels, distance: np.ndarray) -> dict[str, float]:
    """Distance from the fovea to the nearest label pixel, and to the nearest pixel of
    a wide stroke for every width of ``FOVEA_CLEARANCE_UM``, in DFD. Read in a window
    of one DFD around the fovea; NaN for a class that is not found there."""
    dfd, um = labels.dfd_px, labels.mm_per_px * 1000.0
    row, col = int(round(labels.fovea[1])), int(round(labels.fovea[0]))
    reach = int(np.ceil(dfd))
    top, left = max(row - reach, 0), max(col - reach, 0)
    window = (slice(top, row + reach + 1), slice(left, col + reach + 1))
    vessel, depth = labels.vessel[window], distance[window]
    at_fovea = (row - top, col - left)

    def clearance(mask: np.ndarray) -> float:
        rows, cols = np.nonzero(mask)
        if not len(rows):
            return float("nan")
        squared = (rows - at_fovea[0]) ** 2 + (cols - at_fovea[1]) ** 2
        return float(np.sqrt(squared.min())) / dfd

    clearances = {"fovea_to_vessel_dfd": clearance(vessel)}
    for limit in FOVEA_CLEARANCE_UM:
        wide = _wider_than(vessel, depth, limit / um)
        clearances[f"fovea_to_vessel_gt{int(limit)}um_dfd"] = clearance(wide)
    return clearances


def _chain_length_px(skeleton: np.ndarray) -> float:
    """Length of a thinned centreline in pixels: orthogonal links 1, diagonal links
    sqrt(2), over 1.055, the mean excess of that chain code on straight lines."""
    orthogonal = (skeleton[:, 1:] & skeleton[:, :-1]).sum() + (
        skeleton[1:, :] & skeleton[:-1, :]
    ).sum()
    diagonal = (skeleton[1:, 1:] & skeleton[:-1, :-1]).sum() + (
        skeleton[1:, :-1] & skeleton[:-1, 1:]
    ).sum()
    return float(orthogonal + np.sqrt(2.0) * diagonal) / 1.055


def _without_specks(mask: np.ndarray) -> np.ndarray:
    """A label image without its 4-connected pieces smaller than ``MASK_SPECK_PX``."""
    pieces, n_pieces = ndimage.label(mask)
    sizes = np.bincount(pieces.ravel(), minlength=n_pieces + 1)
    sizes[0] = 0
    return (sizes >= MASK_SPECK_PX)[pieces]


def tree_labels(labels: Labels) -> dict[int, TreeLabel]:
    """The artery label and the vein label of a photograph, cleaned and thinned: each
    without the specks and pinholes of a hand-drawn label, which would add a piece or
    a loop each."""
    return {
        vessel_type: measurable(_without_specks(~_without_specks(~mask)), labels.fov)
        for vessel_type, mask in ((ARTERY, labels.artery), (VEIN, labels.vein))
    }


def label_runs(
    labels: Labels, trees: Mapping[int, TreeLabel] | None = None
) -> tuple[list[Run], list[Junction]]:
    """The artery label and the vein label of a photograph as runs and junctions, by
    way of the skeleton of each (``trees``; default :func:`tree_labels`).

    The width of a run is the area of its stroke over its length: every label pixel
    belongs to the centreline pixel nearest to it, and the pixels of a branch, without
    the stretch of one width at each end where the blob of a junction is, are summed.
    Twice the distance transform would read a narrow stroke up to half a pixel wide,
    depending on how many pixels happen to span it.
    """
    trees = tree_labels(labels) if trees is None else trees
    runs: list[Run] = []
    positions: dict[int, np.ndarray] = {}
    offset = 0
    for vessel_type in (ARTERY, VEIN):
        tree = trees[vessel_type]
        graph, owned = tree.graph, tree.area
        for node, centre in enumerate(graph.node_centres):
            positions[offset + node] = labels.to_eye(centre[1], centre[0])
        for branch in graph.branches:
            chain = structure.smooth_chain(branch.coords)
            arc = np.r_[0.0, np.cumsum(np.hypot(*np.diff(chain, axis=0).T))]
            width = float(np.median(graph.diameter[branch.coords[:, 0], branch.coords[:, 1]]))
            inner = np.flatnonzero((arc > width) & (arc < arc[-1] - width))
            if len(inner) >= 3:
                # every pixel of the chain stands for one step along it
                length = (arc[inner[-1]] - arc[inner[0]]) * len(inner) / (len(inner) - 1)
                area = owned[branch.coords[inner, 0], branch.coords[inner, 1]].sum()
                width = float(area / length)
            points = labels.to_eye(chain[:, 1], chain[:, 0])
            start, end = branch.ends
            if start >= 0:
                points = np.vstack([positions[offset + start], points])
            if end >= 0:
                points = np.vstack([points, positions[offset + end]])
            runs.append(
                Run(
                    points=points,
                    width_um=width * labels.mm_per_px * 1000.0,
                    start=offset + start if start >= 0 else -1,
                    end=offset + end if end >= 0 else -1,
                    vtype=vessel_type,
                )
            )
        offset += graph.n_nodes
    return reduce_graph(runs, positions, labels.mm_per_px)


def label_card(labels: Labels) -> dict[str, float]:
    """The quantities of the scorecard that an expert label shows, measured on one.

    The definitions are those of :func:`anatomy_card`, with the label in the place of
    the network: widths are label widths by construction, and what is counted is what
    was drawn. A vessel of a network is an artery or a vein; one that the label leaves
    unassigned is counted as :func:`tree_crossings` says, and is no artery where the
    length and the spacing of the arteries are read.
    """
    um = labels.mm_per_px * 1000.0
    dfd = labels.dfd_px
    fovea = np.array(labels.fovea, dtype=float)
    disc = np.array(labels.disc, dtype=float)
    side = labels.side
    trees = tree_labels(labels)
    everything = measurable(labels.vessel, np.ones_like(labels.fov))
    vessel_distance, vessel_skeleton = everything.distance, everything.skeleton
    card: dict[str, float] = {
        "disc_fovea_distance_mm": dfd * labels.mm_per_px,
        "fovea_below_disc_deg": float(
            np.degrees(np.arctan2(fovea[1] - disc[1], abs(disc[0] - fovea[0])))
        ),
        "disc_fovea_over_disc_diameter": dfd / labels.disc_diameter,
    }

    # trunks at the disc
    radius = DISC_CIRCLE_DFD * dfd
    around = np.linspace(0.0, 2.0 * np.pi, int(4.0 * np.pi * radius), endpoint=False)
    circle_x, circle_y = disc[0] + radius * np.cos(around), disc[1] + radius * np.sin(around)
    widths, angles, shares = {}, {}, {}
    for vessel_type in trees:
        middles, crossed, shares[vessel_type] = tree_crossings(
            labels, trees, vessel_type, circle_x, circle_y, closed=True
        )
        widths[vessel_type] = crossed * um
        angles[vessel_type] = np.degrees(around[middles])
    card.update(disc_circle_summary(widths, angles, shares))

    # arcades: lines across the disc-fovea axis
    axis = (fovea - disc) / dfd
    superior = np.array([axis[1], -axis[0]])
    if superior[1] > 0:  # rows grow downwards
        superior = -superior
    along = np.arange(-STATION_REACH_DFD * dfd, STATION_REACH_DFD * dfd, 0.5)
    offsets, calibers = {}, {}
    for station in STATION_CALIBERS_DFD:
        origin = disc + station * dfd * axis
        middles, crossed, share = tree_crossings(
            labels,
            trees,
            VEIN,
            origin[0] + along * superior[0],
            origin[1] + along * superior[1],
        )
        veins = share >= 1.0  # an arcade is a vein, not a vessel of unknown kind
        offsets[station] = along[middles[veins]] / dfd
        calibers[station] = crossed[veins] * um
    card.update(station_summary(offsets, calibers))

    # macula and raphe
    card.update(_fovea_clearances(labels, vessel_distance))
    # the direction of the disc seen from the fovea, in the frame of the eye
    to_disc = np.arctan2(fovea[1] - disc[1], side * (disc[0] - fovea[0]))
    span = np.arange(RAPHE_SPAN_DFD[0] * dfd, RAPHE_SPAN_DFD[1] * dfd, 0.5)
    rays = []
    for angle in RAPHE_ANGLES_DEG:
        heading = to_disc + np.radians(angle)
        crossed = curve_crossings(
            everything,
            labels.fov,
            fovea[0] + span * side * np.cos(heading),
            fovea[1] - span * np.sin(heading),
        )
        rays.append(np.array([crossing.width for crossing in crossed]) * um)
    crossed = curve_crossings(
        everything, labels.fov, fovea[0] - side * span, np.full(len(span), fovea[1])
    )
    card.update(raphe_summary(rays, np.array([crossing.width for crossing in crossed]) * um))

    # the two trees
    rows, cols = np.indices(labels.vessel.shape)
    region = labels.fov & (np.hypot(cols - disc[0], rows - disc[1]) > DISC_ZONE_DFD * dfd)
    centreline = vessel_skeleton & region
    card["centreline_density_per_dfd"] = (
        _chain_length_px(centreline) / float(region.sum()) * dfd
    )
    on_artery = int((centreline & labels.artery & ~labels.vein).sum())
    on_vein = int((centreline & labels.vein & ~labels.artery).sum())
    card["artery_share_of_length"] = (
        on_artery / (on_artery + on_vein) if on_artery + on_vein else float("nan")
    )
    # the centreline that the label gives to an artery: an unassigned stretch is in the
    # vein label too and would lie at no distance from it
    artery_skeleton = trees[ARTERY].skeleton & region & ~labels.vein
    to_vein = ndimage.distance_transform_edt(~trees[VEIN].mask)
    card["artery_to_vein_spacing_dfd"] = (
        float(np.median(to_vein[artery_skeleton])) / dfd
        if artery_skeleton.any()
        else float("nan")
    )
    card["artery_vein_crossings"] = float(_enclosed_loops(labels, region))

    # junctions and runs
    runs, junctions = label_runs(labels, trees)
    disc_mm = labels.to_eye(disc[0], disc[1])
    card.update(
        branching_summary(
            junction_table(runs, junctions, disc_mm, labels.mm_per_px),
            run_table(runs, junctions),
            disc_mm,
            dfd * labels.mm_per_px,
        )
    )
    return card


def _enclosed_loops(labels: Labels, region: np.ndarray) -> int:
    """Background regions of at least ``MIN_LOOP_PX`` that the label encloses and that
    reach into ``region`` (out of the disc zone).

    Neither tree closes loops of its own, so every loop of a label is closed by a
    crossing of an artery and a vein. The two trees touch on the disc; a loop that
    reaches out of the disc zone is therefore closed by a crossing outside it, and there
    are as many such loops as such crossings.
    """
    background = ~labels.vessel & labels.fov
    regions, n_regions = ndimage.label(background)
    if n_regions == 0:
        return 0
    rim = (
        ndimage.binary_dilation(~labels.fov, structure=np.ones((3, 3), dtype=bool))
        & labels.fov
    )
    rim[0, :] = rim[-1, :] = rim[:, 0] = rim[:, -1] = True
    open_regions = np.unique(regions[rim & background])
    index = np.arange(1, n_regions + 1)
    areas = np.bincount(regions.ravel(), minlength=n_regions + 1)[1:]
    reaches_out = np.bincount(regions[region], minlength=n_regions + 1)[1:] > 0
    return int(((areas >= MIN_LOOP_PX) & ~np.isin(index, open_regions) & reaches_out).sum())


def measure_hrf_labels(
    frames: Sequence[str] | None = None,
    download: bool = True,
    field: str = observation.DEFAULT_FIELD,
) -> pd.DataFrame:
    """:func:`label_card` of the HRF photographs: one row per eye, one column per
    quantity, with the field of view under which they were read in
    ``attrs["field_of_view"]``. The packaged measurements were made under the analytic
    field, the default, which is the same on every machine. Raises
    ``reference_data.ReferenceDataUnavailable`` without the data."""
    frames = list(observation.frames() if frames is None else frames)
    cards = {frame: label_card(hrf_labels(frame, download, field)) for frame in frames}
    measured = pd.DataFrame.from_dict(cards, orient="index")
    measured.attrs["field_of_view"] = field
    return measured


def write_hrf_reference(measured: pd.DataFrame, path: str | Path = REFERENCE_PATH) -> None:
    """Store the label measurements of the real eyes in the format of the packaged ones."""
    stored = {
        "about": (
            "Anatomical quantities of the 15 photographs of healthy eyes in the HRF "
            "database (Budai et al. 2013), measured on their expert vessel masks and "
            "artery/vein labels (Hemelings et al. 2019) at the resolution of the "
            "photographs by vivarium_eye_vessels.vnv.anatomy.measure_hrf_labels, with "
            "the landmarks of hrf_frames.json. The dataset itself is not redistributed "
            "here."
        ),
        "units": "as in vivarium_eye_vessels.vnv.anatomy.targets(): dfd is the disc-fovea "
        f"distance of the eye itself; um at {UM_PER_PX} um per pixel",
        "field_of_view": measured.attrs.get("field_of_view", observation.DEFAULT_FIELD),
        "frames": list(measured.index),
        "values": {
            name: [None if np.isnan(value) else float(value) for value in column]
            for name, column in measured.items()
        },
    }
    with open(path, "w") as f:
        json.dump(stored, f, indent=1)
        f.write("\n")


@lru_cache(maxsize=1)
def hrf_reference() -> pd.DataFrame:
    """The packaged label measurements of the 15 real eyes (rows) by quantity, with
    the field of view under which they were made in ``attrs["field_of_view"]``."""
    with open(REFERENCE_PATH) as f:
        stored = json.load(f)
    measured = pd.DataFrame(stored["values"], index=stored["frames"], dtype=float)
    measured.attrs["field_of_view"] = stored["field_of_view"]
    return measured


# ----------------------------------------------------------------------------
# targets and the scorecard
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class Target:
    """What a quantity of the scorecard should be.

    ``kind`` is "measured" (on the labels of the HRF eyes: ``value`` is their mean and
    ``tolerance`` their standard deviation, with the uncertainty of the image scale
    added for calibers), "literature" (a published value and spread) or "invariant" (a
    count that anatomy puts at zero; ``tolerance`` is the largest count to accept).
    ``choice`` records what was decided where sources disagreed.
    """

    value: float
    tolerance: float
    unit: str
    kind: str
    source: str
    definition: str
    choice: str = ""


JONAS_DISTANCE = (
    "Jonas RA et al. 2015, PLoS One 10(9):e0138701, doi:10.1371/journal.pone.0138701 "
    "(2836 adults, magnification corrected)"
)
JONAS_ANGLE = (
    "Jonas RA et al. 2015, PLoS One 10(11):e0141771, doi:10.1371/journal.pone.0141771 "
    "(6043 eyes)"
)
LUO_JUNCTIONS = (
    "Luo T et al. 2017, Invest Ophthalmol Vis Sci 58:2685, doi:10.1167/iovs.17-21653 "
    "(lumen diameters by adaptive optics, 26 healthy subjects)"
)
STANTON_JUNCTIONS = (
    "Stanton AV et al. 1995, J Hypertens 13:1724 (arterial junctions on fluorescein "
    "angiograms, 13 normotensive subjects)"
)
RIVA_FLOW = "Riva CE et al. 1985, Invest Ophthalmol Vis Sci 26:1124"
MESA_CALIBERS = (
    "Wong TY et al. 2006, Invest Ophthalmol Vis Sci 47:2341, doi:10.1167/iovs.05-1539 "
    "(5979 adults aged 45-84)"
)
HUANG_RAPHE = (
    "Huang G, Gast TJ, Burns SA 2014, Invest Ophthalmol Vis Sci 55:5952, "
    "doi:10.1167/iovs.14-14893"
)


def _measured(
    quantity: str,
    unit: str,
    definition: str,
    choice: str = "",
    caliber: bool = False,
    at_most: bool = False,
) -> Target:
    """A target from the packaged label measurements of the real eyes."""
    values = hrf_reference()[quantity].dropna()
    mean, sd = float(values.mean()), float(values.std(ddof=1))
    source = (
        f"measured on the {len(values)} healthy eyes of the HRF dataset: mean {mean:.4g}, "
        f"sd {sd:.3g}, range {values.min():.4g} to {values.max():.4g}"
    )
    if at_most:
        zero = int((values == 0).sum())
        return Target(
            0.0,
            max(float(values.max()), 1.0),
            unit,
            "measured",
            f"{source}; zero in {zero} of them",
            definition,
            choice,
        )
    tolerance = sd
    if caliber:
        tolerance = float(np.hypot(sd, observation.SCALE_RELATIVE_UNCERTAINTY * mean))
    return Target(mean, tolerance, unit, "measured", source, definition, choice)


@lru_cache(maxsize=1)
def targets() -> dict[str, Target]:
    """The target of every quantity of the scorecard, by name."""
    real = hrf_reference()
    circle = (
        f"crossing a circle of {DISC_CIRCLE_DFD} DFD around the disc centre (about half a "
        "disc diameter outside its margin)"
    )
    circle_choice = (
        "Earlier counts used circles of fixed pixel radius or of one disc diameter, and "
        "widths read one pixel narrower; a radius in DFD needs no scale and no disc "
        "outline. The width of a crossing is that of its stroke, the area of the stroke "
        "over its length along a stretch of its centreline, whatever the angle at which "
        "it is crossed; where the circle lies on several vessels at once it is that of "
        "the widest. Twice the largest distance transform along the crossing, which was "
        "read first, never put a brush of exactly 6 or 10 px above the limit of its "
        "class and took the blob of a junction for one wide vessel. A vessel that the "
        "artery/vein label leaves unassigned is a vessel of the tree whose colour joins "
        "it, and half an artery and half a vein where the label does not say; it was "
        "first counted as both. Runs of the circle on one vessel that are no more than "
        f"{SPLIT_RUN_PX:g} px apart are one crossing; a thin vessel that the circle "
        "meets at a shallow angle was first counted once for each."
    )
    table: dict[str, Target] = {
        "disc_fovea_distance_mm": Target(
            4.76,
            0.34,
            "mm",
            "literature",
            JONAS_DISTANCE,
            "distance from the centre of the optic disc to the fovea",
            "The literature, not the photographs: their distance in mm "
            f"({real['disc_fovea_distance_mm'].mean():.2f}) follows from the image scale, "
            "which this number helped to set.",
        ),
        "fovea_below_disc_deg": Target(
            7.76,
            3.63,
            "degrees",
            "literature",
            JONAS_ANGLE,
            "angle of the line from the fovea to the disc centre above the horizontal",
            f"The HRF photographs give {real['fovea_below_disc_deg'].mean():.1f} +/- "
            f"{real['fovea_below_disc_deg'].std(ddof=1):.1f}.",
        ),
        "disc_fovea_over_disc_diameter": Target(
            2.65,
            0.30,
            "ratio",
            "literature",
            JONAS_DISTANCE,
            "disc-fovea distance over the diameter of the optic disc",
            "The HRF photographs give "
            f"{real['disc_fovea_over_disc_diameter'].mean():.2f} +/- "
            f"{real['disc_fovea_over_disc_diameter'].std(ddof=1):.2f} with the mean of the "
            "horizontal and vertical disc diameters.",
        ),
    }
    for vessel_type, name in TREE_NAMES.items():
        table[f"disc_circle_{name}_all"] = _measured(
            f"disc_circle_{name}_all",
            "count",
            f"labelled {name} {circle}",
            circle_choice,
        )
        for limit in WIDTH_CLASSES_PX:
            key = f"disc_circle_{name}_{class_name(limit)}"
            table[key] = _measured(
                key,
                "count",
                f"{name} with a label wider than {limit:g} px "
                f"({limit * UM_PER_PX:.0f} um) {circle}",
            )
    table["widest_artery_um"] = _measured(
        "widest_artery_um", "um", f"label width of the widest artery {circle}", caliber=True
    )
    table["widest_vein_um"] = _measured(
        "widest_vein_um", "um", f"label width of the widest vein {circle}", caliber=True
    )
    equivalent_choice = (
        f"The cohort means of MESA ({MESA_CALIBERS}) are 144.1 +/- 14.4 and 214.0 +/- "
        "22.2 um: an older population in nominal micrometres. The HRF labels are read "
        "with the same formula and on the same circle as the network, so they are the "
        "target; the ratio agrees between the two (0.67)."
    )
    table["crae_um"] = _measured(
        "crae_um",
        "um",
        "central retinal arteriolar equivalent (Knudtson) of the six widest arteries "
        f"{circle}",
        equivalent_choice,
        caliber=True,
    )
    table["crve_um"] = _measured(
        "crve_um",
        "um",
        f"central retinal venular equivalent (Knudtson) of the six widest veins {circle}",
        equivalent_choice,
        caliber=True,
    )
    table["avr"] = _measured(
        "avr", "ratio", "arteriolar over venular equivalent", equivalent_choice
    )
    table["disc_circle_alternation"] = _measured(
        "disc_circle_alternation",
        "share",
        f"vessels wider than {TRUNK_CLASS_PX * UM_PER_PX:.0f} um {circle}, in order around "
        "it: share of neighbours that are of the other type (0.5 at random)",
    )
    arcade_choice = (
        "Read where a line across the disc-fovea axis meets the widest vein on each side, "
        "with the packaged landmarks. Earlier readings at the meridian of the fovea were "
        "1.01 and 0.82 DFD (the same construction with other landmarks) and 0.95 and 0.86 "
        "(a trace of the dominant vessel in the frame of the image): they differ by the "
        "tilt of the axis (8.5 degrees) and by which vessel is taken for the arcade."
    )
    for station in STATION_OFFSETS_DFD:
        for side in ("superior", "inferior"):
            key = f"{side}_vein_offset_dfd_at_{station}"
            table[key] = _measured(
                key,
                "DFD",
                f"distance from the disc-fovea axis of the widest vein on the {side} side, "
                f"on the line across the axis {station} DFD from the disc",
                arcade_choice,
            )
    for station in STATION_CALIBERS_DFD:
        key = f"arcade_vein_caliber_um_at_{station}"
        table[key] = _measured(
            key,
            "um",
            f"label width of those two veins, averaged, {station} DFD from the disc",
            caliber=True,
        )
    fovea_choice = (
        "From the fovea itself, which is a landmark in both sources. The radius of the "
        "largest vessel-free disc centred anywhere within 0.15 DFD (0.128 DFD; 1.36 mm "
        "for vessels wider than 9 px) is an extreme of the void sizes and is larger. A "
        "reading of 0.89 mm for vessels wider than 40 um counted every spot where a disc "
        "of that diameter fits, which two thinner vessels make where they meet."
    )
    table["fovea_to_vessel_dfd"] = _measured(
        "fovea_to_vessel_dfd",
        "DFD",
        "distance from the fovea to the edge of the nearest labelled vessel",
        fovea_choice,
    )
    for limit in FOVEA_CLEARANCE_UM:
        key = f"fovea_to_vessel_gt{int(limit)}um_dfd"
        table[key] = _measured(
            key,
            "DFD",
            f"distance from the fovea to the edge of the nearest vessel whose label is "
            f"wider than {limit:.0f} um over a stretch of three widths",
            fovea_choice,
        )
    raphe = (
        f"crossing the least-crossed ray from the fovea between {RAPHE_SPAN_DFD[0]} and "
        f"{RAPHE_SPAN_DFD[1]} DFD, among rays that make {RAPHE_ANGLES_DEG[0]:.0f}-"
        f"{RAPHE_ANGLES_DEG[-1]:.0f} degrees with the line to the disc on the superior side"
    )
    raphe_choice = (
        "Not crossings of the horizontal meridian of the image, which real masks have "
        f"({real['horizontal_meridian_crossings_all'].mean():.1f} per eye, "
        f"{real['horizontal_meridian_crossings_gt40um'].mean():.1f} by vessels wider than "
        f"40 um): the raphe makes 170.3 +/- 3.6 degrees with the line to the disc "
        f"({HUANG_RAPHE}) and its direction differs between eyes, so it is found as the "
        "ray the fewest vessels cross."
    )
    table[f"raphe_crossings_gt{int(RAPHE_WIDE_UM)}um"] = _measured(
        f"raphe_crossings_gt{int(RAPHE_WIDE_UM)}um",
        "count",
        f"vessels with a label wider than {RAPHE_WIDE_UM:.0f} um {raphe}",
        raphe_choice,
        at_most=True,
    )
    table["raphe_crossings_all"] = _measured(
        "raphe_crossings_all", "count", f"labelled vessels {raphe}", raphe_choice
    )
    table["centreline_density_per_dfd"] = _measured(
        "centreline_density_per_dfd",
        "DFD per DFD^2",
        "length of labelled centreline per area of the field outside the disc zone, times "
        "the disc-fovea distance (about 2.0 mm per mm^2)",
        "Earlier values (2.14 and 2.04 mm per mm^2) used a chain-code length that is "
        "5.5 % long, or its corrected form, over the whole field at two image scales.",
    )
    table["artery_share_of_length"] = _measured(
        "artery_share_of_length",
        "share",
        "arteries as a share of the labelled centreline length, outside the disc zone",
    )
    table["artery_to_vein_spacing_dfd"] = _measured(
        "artery_to_vein_spacing_dfd",
        "DFD",
        "median distance from the centreline of labelled arteries to the edge of the "
        "nearest labelled vein, outside the disc zone",
        "Centreline that the labels leave unassigned (marked as artery and as vein) is "
        "no artery here: it is in the vein label too and would lie at no distance from "
        "the nearest vein, itself, which is how it was first read. Unassigned label is "
        "still a vein that an artery can be near, as the vein of a crossing patch is. "
        "The disc, where most unassigned pixels lie, is left out.",
    )
    table["artery_vein_crossings"] = _measured(
        "artery_vein_crossings",
        "count",
        "crossings of a labelled artery and a labelled vein in the field, outside the "
        "disc zone (in a label: regions of at least 0.01 mm^2 that vessels enclose, each "
        "of which such a crossing closes)",
        "The labels mark crossings in 11 of the 15 eyes only (48 +/- 11 per field), and "
        "mark the disc and undetermined vessels the same way. Enclosed regions can be "
        "counted in all 15: the whole masks enclose 49 +/- 11, of which the regions of at "
        "least 0.01 mm^2 that reach out of the disc zone are counted here.",
    )
    table["same_type_crossings"] = Target(
        0.0,
        1.0,
        "count",
        "invariant",
        "anatomy: arteries do not cross arteries, nor veins veins. In the HRF labels each "
        "tree alone closes 0.7-1.0 loops per eye outside the disc, which labelling slips "
        "explain",
        "crossings between two labelled vessels of the same type that are not neighbours "
        "along the tree, anywhere in the superficial network",
    )
    table["visible_anastomoses"] = Target(
        0.0,
        0.5,
        "count",
        "invariant",
        "anatomy: arteries and veins meet through capillaries only, which no fundus label "
        "shows",
        "links between the two trees that leave a labelled vessel",
    )
    junction = (
        "at junctions of three labelled branches of at least "
        f"{MIN_BRANCH_PX * MM_PER_PX:.2f} mm outside the disc zone"
    )
    asymmetry_choice = (
        "Classes of thinner parents were dropped: their daughters are drawn with the two "
        "thinnest brushes of the labeller, so the ratio of label widths there says which "
        "brush was used. Earlier values for these two classes (0.38 and 0.45) came from "
        "widths read half a pixel narrow, which lowers the ratio; the width of a run is "
        "its area over its length here, which is unbiased at every width."
    )
    wide_um, trunk_um = WIDE_TRUNK_CLASS_PX * UM_PER_PX, TRUNK_CLASS_PX * UM_PER_PX
    key = f"asymmetry_parent_{class_name(WIDE_TRUNK_CLASS_PX)}"
    table[key] = _measured(
        key,
        "ratio",
        f"median label width of the smaller over the larger daughter {junction}, parents "
        f"wider than {wide_um:.0f} um",
        asymmetry_choice,
    )
    key = f"asymmetry_parent_{int(round(trunk_um))}_{int(round(wide_um))}um"
    table[key] = _measured(
        key,
        "ratio",
        f"the same for parents of {trunk_um:.0f}-{wide_um:.0f} um",
        asymmetry_choice,
    )
    table["junction_area_ratio"] = _measured(
        "junction_area_ratio",
        "ratio",
        "median of the squared label widths of the daughters, summed, over that of the "
        f"parent {junction}, parents wider than {trunk_um:.0f} um",
    )
    angle_choice = (
        "The direction of a branch is read along the branch from one to three widths "
        "away from the junction. Read from the centre of the skeleton's junction, as "
        "earlier values were (87-90 degrees), a drawn junction comes out about 5 degrees "
        "wider than its centrelines; read this way label and network agree within a "
        "degree, and the real eyes agree with the literature (78 degrees, SD 18, "
        f"{LUO_JUNCTIONS}; 84 +/- 3 SEM, {STANTON_JUNCTIONS})."
    )
    table["bifurcation_angle_deg"] = _measured(
        "bifurcation_angle_deg",
        "degrees",
        f"median angle between the two daughters {junction}, parents wider than "
        f"{trunk_um:.0f} um",
        angle_choice,
    )
    side_um = SIDE_BRANCH_PARENT_PX * UM_PER_PX
    table["side_branch_main_deviation_deg"] = _measured(
        "side_branch_main_deviation_deg",
        "degrees",
        "median deviation of the larger daughter from the course of the parent where the "
        f"smaller daughter is less than half as wide, parents wider than {side_um:.0f} um",
        angle_choice,
    )
    table["side_branch_deviation_deg"] = _measured(
        "side_branch_deviation_deg",
        "degrees",
        "median deviation of the smaller daughter at the same junctions",
        angle_choice,
    )
    exponent_choice = (
        "From the lumen diameters at junctions with a parent of 50-100 um, as Luo et al. "
        "measured them; they fitted one exponent to all junctions of a class, the median "
        "over junctions is taken here. The tolerance spans the published values. An "
        "earlier target of 2.2-2.8 for veins took the exponent of flow against diameter "
        f"across trunks (2.84 +/- 0.12; {RIVA_FLOW}) for a junction exponent. Noise biases "
        "any such exponent, so the area ratio is the firmer target."
    )
    table["junction_exponent_artery"] = Target(
        2.65,
        0.30,
        "exponent",
        "literature",
        f"{LUO_JUNCTIONS}: 2.59 in its abstract, 2.74 in its text; {STANTON_JUNCTIONS}: 2.65 "
        "+/- 0.18 (SEM)",
        "median exponent x of parent^x = daughter^x + daughter^x over the true calibers "
        "at arterial junctions with a parent lumen of 50-100 um",
        exponent_choice,
    )
    table["junction_exponent_vein"] = Target(
        2.0,
        0.30,
        "exponent",
        "literature",
        f"{LUO_JUNCTIONS}: 1.95 in its abstract, 2.1 in its text",
        "the same at venous junctions",
        exponent_choice,
    )
    table["run_between_junctions_dfd"] = _measured(
        "run_between_junctions_dfd",
        "DFD",
        "median length of the unbranched runs between two junctions, outside the disc "
        "zone (about 0.6 mm at every caliber)",
        "An earlier value of 0.6 mm came from chain-code lengths, which are 5.5 % long, "
        "at an image scale of 5.3 um.",
    )
    tortuosity = (
        "median arc over chord of unbranched runs at least "
        f"{MIN_TORTUOSITY_PATH_PX * MM_PER_PX:.2f} mm long, centreline smoothed over 80 um"
    )
    table["arc_over_chord_wide"] = _measured(
        "arc_over_chord_wide", "ratio", f"{tortuosity}, label wider than {trunk_um:.0f} um"
    )
    table["arc_over_chord_thin"] = _measured(
        "arc_over_chord_thin", "ratio", f"{tortuosity}, label up to {trunk_um:.0f} um wide"
    )
    return table


def scorecard(card: Mapping[str, float]) -> pd.DataFrame:
    """The quantities of a card against their targets.

    One row per quantity that has a target: ``value``, ``target``, ``tolerance``,
    ``deviation`` (value minus target, in tolerances), ``unit``, ``kind``, ``source``,
    ``definition`` and ``choice``. For one eye a deviation beyond two tolerances is
    unusual for a real eye; for the mean of several eyes one tolerance already is.
    """
    rows = []
    for name, target in targets().items():
        value = float(card.get(name, np.nan))
        rows.append(
            {
                "quantity": name,
                "value": value,
                "target": target.value,
                "tolerance": target.tolerance,
                "deviation": (value - target.value) / target.tolerance,
                "unit": target.unit,
                "kind": target.kind,
                "source": target.source,
                "definition": target.definition,
                "choice": target.choice,
            }
        )
    return pd.DataFrame(rows).set_index("quantity")


def format_scorecard(table: pd.DataFrame) -> str:
    """A scorecard as text: value, target, tolerance and deviation of every quantity,
    marked ``<`` beyond one tolerance and ``<<`` beyond two."""
    lines = [f"{'quantity':38s} {'value':>9s} {'target':>9s} {'tolerance':>9s} {'dev':>6s}"]
    for name, row in table.iterrows():
        deviation = row["deviation"]
        mark = ""
        if np.isfinite(deviation) and abs(deviation) > 1.0:
            mark = "  <<" if abs(deviation) > 2.0 else "  <"
        lines.append(
            f"{name:38s} {row['value']:9.3f} {row['target']:9.3f} {row['tolerance']:9.3f} "
            f"{deviation:6.1f}{mark}"
        )
    return "\n".join(lines)
