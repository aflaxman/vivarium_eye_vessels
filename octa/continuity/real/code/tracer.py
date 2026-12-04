"""One tracer for real and rendered pictures, and one set of measures for any tracing.

The tracer is the line set of cont_measures.py at one cut: the crest pixels of the picture (centre
lines, ends joined where the picture does not dip, twigs of one or two pixels taken off) whose
brightness is at least TRACER_CUT of the picture's white (its 99th percentile), without pieces
shorter than TRACER_LEAST_UM. Both numbers were chosen once, on the hand tracings of Giarratano's
regions 1 to 21 (the training part of the development part; `run_tracer.py` records the search),
and are then the same for every picture, real or rendered, of every device.

A tracing (a hand tracing, the tracer's output, the mask of the harness's filter) is measured as a
drawing with one pen: its skeleton (twigs taken off) for length, free ends, pieces, links, spurs
and islands; the skeleton drawn again 2 pixels wide for the cells that it closes.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cont_measures as cm

TRACER_CUT = 0.25  # of W; set by run_tracer.py (see out/tracer_search.json)
TRACER_LEAST_UM = 0.0
PEN = np.ones((2, 2), dtype=bool)


def remove_short(skeleton: np.ndarray, um: float, least_um: float) -> np.ndarray:
    """A one-pixel-wide set without its pieces shorter than `least_um` (pixels times pixel size)."""
    if least_um <= 0:
        return skeleton
    labels, count = ndi.label(skeleton, structure=cm.EIGHT)
    if count == 0:
        return skeleton
    size = np.bincount(labels.ravel(), minlength=count + 1)
    keep = size * um >= least_um
    keep[0] = False
    return keep[labels]


def trace(img: np.ndarray, um: float, region: np.ndarray | None = None, w: float | None = None, cut: float = TRACER_CUT, least_um: float = TRACER_LEAST_UM, crest: dict | None = None) -> np.ndarray:
    """The tracer's drawing of a picture: a one-pixel-wide set of centre lines."""
    img = np.asarray(img, dtype=float)
    w = cm.white(img) if w is None else w
    c = cm.crests(img, um, region, w) if crest is None else crest
    lines = c["crest"] & (c["brightness"] >= cut * w)
    if region is not None:
        lines &= region
    return remove_short(cm.prune_twigs(lines), um, least_um)


def hand_skeleton(mask: np.ndarray) -> np.ndarray:
    """Centre lines of a hand tracing (or of any mask): its skeleton without twigs of one or two pixels."""
    return cm.prune_twigs(skeletonize(np.asarray(mask, dtype=bool)))


def redraw(skeleton: np.ndarray) -> np.ndarray:
    """The skeleton drawn with a pen of 2 x 2 pixels (the hand tracings' strokes are 1.7 pixels wide)."""
    return ndi.binary_dilation(skeleton, structure=PEN)


def tracing_measures(skeleton: np.ndarray, um: float, region: np.ndarray | None = None, margin_px: int = 2) -> dict:
    out = {k: v for k, v in cm.set_measures(skeleton, region, um, margin_px).items() if not k.startswith("_")}
    drawn = redraw(skeleton)
    cells = cm.closed_cells(drawn, um, least_um2=0.0, most_um2=1e12, detail=True)
    area_um2 = skeleton.size * um * um
    areas = cells.get("areas_um2", np.zeros(0))
    out["drawn_fraction"] = float(drawn.mean())
    out["cells_per_mm2"] = float(len(areas) / (area_um2 * 1e-6))
    out["share_of_picture_in_cells"] = float(areas.sum() / area_um2)
    out["share_of_ground_in_cells"] = float(cells["share"])
    if len(areas):
        out["cell_area_median_um2"] = float(np.median(areas))
        out["cell_area_mean_um2"] = float(areas.mean())
        out["cell_elongation_median"] = float(cells.get("median_elongation", float("nan")))
    return out


def agreement(a: np.ndarray, b: np.ndarray, tolerance_px: float) -> dict:
    """Of the pixels of line set `a`, the share within the tolerance of `b` (precision if a is the
    tracer and b the hand), the reverse (recall), and their harmonic mean."""
    if not a.any() or not b.any():
        return {"a_in_b": float("nan"), "b_in_a": float("nan"), "f1": float("nan")}
    to_b = ndi.distance_transform_edt(~b)
    to_a = ndi.distance_transform_edt(~a)
    p = float((to_b[a] <= tolerance_px).mean())
    r = float((to_a[b] <= tolerance_px).mean())
    return {"a_in_b": p, "b_in_a": r, "f1": float(2 * p * r / max(p + r, 1e-12))}


# ----------------------------------------------------------------------------- the harness's tuned filter

HARNESS_VESSELNESS = {"sigmas": (0.5, 1.0), "beta": 1.0, "c_rel": 0.25, "cut": 0.15, "min_size": 10}  # eval/runs_dev/dev__filter__giarratano__vesselness.json


def vesselness_map(image: np.ndarray, sigmas: tuple[float, ...], beta: float, c_rel: float) -> np.ndarray:
    """The 2-D filter of Frangi et al. as the harness wrote it (eval/code/filters.py, copied unchanged
    so that nothing of the harness is imported or written)."""
    out = np.zeros(image.shape, np.float32)
    for s in sigmas:
        hrr = ndi.gaussian_filter(image, s, order=(2, 0), mode="reflect") * s * s
        hcc = ndi.gaussian_filter(image, s, order=(0, 2), mode="reflect") * s * s
        hrc = ndi.gaussian_filter(image, s, order=(1, 1), mode="reflect") * s * s
        half_trace = 0.5 * (hrr + hcc)
        root = np.sqrt(0.25 * (hrr - hcc) ** 2 + hrc**2)
        e1, e2 = half_trace + root, half_trace - root
        swap = np.abs(e1) > np.abs(e2)
        l1 = np.where(swap, e2, e1)
        l2 = np.where(swap, e1, e2)
        norm2 = l1**2 + l2**2
        c = c_rel * float(np.sqrt(norm2.max())) + 1e-12
        with np.errstate(divide="ignore", invalid="ignore"):
            blob = np.where(l2 != 0, (l1 / l2) ** 2, 0.0)
        v = np.exp(-blob / (2 * beta * beta)) * (1.0 - np.exp(-norm2 / (2 * c * c)))
        v = np.where(l2 < 0, v, 0.0)
        out = np.maximum(out, v.astype(np.float32))
    return out


def harness_filter(img: np.ndarray) -> np.ndarray:
    """The mask of the harness's best filter for the Giarratano regions (parameters as recorded)."""
    p = HARNESS_VESSELNESS
    mask = vesselness_map(np.asarray(img, dtype=np.float32), p["sigmas"], p["beta"], p["c_rel"]) > p["cut"]
    labels, count = ndi.label(mask, structure=cm.EIGHT)
    if count:
        size = np.bincount(labels.ravel())
        keep = size >= p["min_size"]
        keep[0] = False
        mask = keep[labels]
    return mask
