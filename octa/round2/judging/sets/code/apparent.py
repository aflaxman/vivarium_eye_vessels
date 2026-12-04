"""How wide a vessel looks in a picture, one estimator for real and rendered pictures, and the centre
lines that a picture offers (thin ridges and the skeletons of wide vessels), all built on the measuring
judge's measures.py.

    pieces_of(paths)                       pieces of about 8 pixels of ordered pixel paths
    apparent(img, piece)                   width at half height (um), grey on the ridge, contrast of one piece
    candidates(img)                        the centre lines a picture shows: ridges and wide-vessel skeletons

The width of a piece: grey profiles across the path (direction from the path itself, so the same code
serves a label's skeleton, a detected ridge and a true centre line), each centred on the middle of its
part above half its own height (a hand-drawn skeleton lies a pixel or two beside the vessel), averaged
over the piece; then the judge's line_profile_measures: width at half height between the ridge and the
lowest point beside it within 60 um, each side its own.
"""

from __future__ import annotations

import sys

import numpy as np
from scipy import ndimage as ndi

import common as c

sys.path.insert(0, str(c.MEASURE_CODE))
import measures as ms  # noqa: E402  (the measuring judge's)

UM = 3000.0 / 304.0
PIECE_PX = 8  # pixels of a path that share one cross-section (about 80 um)
OFFSETS = np.arange(-9.0, 9.0 + 1e-6, 0.25)  # px across the path
SEARCH_PX = 2.5  # the ridge is looked for this far to either side of the path


def pieces_of(paths: list[np.ndarray], piece: int = PIECE_PX, least: int = 6) -> list[np.ndarray]:
    out = []
    for path in paths:
        n = len(path)
        if n < least:
            continue
        count = max(1, int(round(n / piece)))
        edges = np.linspace(0, n, count + 1).astype(int)
        out += [path[edges[i] : edges[i + 1]] for i in range(count) if edges[i + 1] - edges[i] >= least - 2]
    return out


def normals_of(path: np.ndarray, whole: np.ndarray | None = None, start: int = 0, k: int = 3) -> tuple[np.ndarray, np.ndarray]:
    """Unit vectors across an ordered pixel path (row and column components), from the path itself."""
    p = (path if whole is None else whole).astype(float)
    index = np.arange(start, start + len(path)) if whole is not None else np.arange(len(path))
    ahead, behind = p[np.minimum(index + k, len(p) - 1)], p[np.maximum(index - k, 0)]
    t = ahead - behind
    norm = np.maximum(np.hypot(t[:, 0], t[:, 1]), 1e-9)
    return t[:, 1] / norm, -t[:, 0] / norm


def apparent(img: np.ndarray, path: np.ndarray, um: float = UM) -> dict | None:
    """Width at half height (um), grey on the ridge and contrast with the gap beside it, of one piece of a
    path (ordered pixels, (row, column)). None where no ridge is found within SEARCH_PX of the path."""
    rows, cols = path[:, 0].astype(float), path[:, 1].astype(float)
    nr, nc = normals_of(path)
    flip = np.sign(nr * nr[0] + nc * nc[0])
    flip[flip == 0] = 1.0
    profiles = ms.sample_profiles(img, rows, cols, nr * flip, nc * flip, OFFSETS)
    mid = len(OFFSETS) // 2
    near = np.abs(OFFSETS) <= SEARCH_PX
    aligned, shifts = [], []
    for p in profiles:
        top = int(np.nonzero(near)[0][np.argmax(p[near])])
        level = 0.5 * (p[top] + np.percentile(p, 10))
        left, right = ms.crossing(p, OFFSETS, top, -1, level), ms.crossing(p, OFFSETS, top, 1, level)
        if not (np.isfinite(left) and np.isfinite(right)):
            continue
        shift = 0.5 * (left + right)
        aligned.append(np.interp(OFFSETS + shift, OFFSETS, p))
        shifts.append(shift)
    if len(aligned) < max(3, len(path) // 2):
        return None
    m = ms.line_profile_measures(np.mean(aligned, axis=0), OFFSETS, um)
    if not m or not np.isfinite(m["fwhm_um"]):
        return None
    return dict(width_um=float(m["fwhm_um"]), grey=float(m["peak"]), gap=float(m["gap"]), contrast=float(m["contrast"]), offset_px=float(np.median(shifts)),
                row=float(rows[len(rows) // 2]), col=float(cols[len(cols) // 2]), pixels=int(len(path)))


def candidates(img: np.ndarray, um: float = UM, valid: np.ndarray | None = None) -> tuple[list[np.ndarray], dict]:
    """The centre lines that a picture shows, as pieces: thin ridges (measures.ridge_map, away from the
    wide vessels) and the skeletons of the wide vessels (measures.wide_vessels). Also V and the masks."""
    img = np.asarray(img, dtype=float)
    valid = np.ones(img.shape, bool) if valid is None else valid
    wide = ms.wide_vessels(img, um, valid)
    v = wide["V"] if wide is not None else float(np.percentile(ndi.gaussian_filter(img, 0.7)[valid], 99.5))
    exclude = np.zeros(img.shape, dtype=bool)
    border = 4
    exclude[:border] = exclude[-border:] = True
    exclude[:, :border] = exclude[:, -border:] = True
    if wide is not None:
        exclude |= ndi.distance_transform_edt(~wide["mask"]) * um < 15.0
    ridge, _ = ms.ridge_map(img, valid, v, exclude)
    paths = ms.trace_paths(ridge, least=5)
    kinds = ["ridge"] * len(paths)
    if wide is not None:
        wide_paths = ms.trace_paths(wide["skeleton"], least=5)
        paths += wide_paths
        kinds += ["wide"] * len(wide_paths)
    pieces, piece_kind = [], []
    for path, kind in zip(paths, kinds):
        for piece in pieces_of([path]):
            pieces.append(piece)
            piece_kind.append(kind)
    return pieces, dict(V=v, kinds=piece_kind, wide_mask=None if wide is None else wide["mask"])


def stroke_width_px(label: np.ndarray, path: np.ndarray) -> float:
    """Width of a label's stroke across a piece of its skeleton: length of the run of labelled samples that
    holds the path, along the normal, median over the piece (px)."""
    rows, cols = path[:, 0].astype(float), path[:, 1].astype(float)
    nr, nc = normals_of(path)
    offsets = np.arange(-8.0, 8.0 + 1e-6, 0.125)
    inside = ms.sample_profiles(label.astype(float), rows, cols, nr, nc, offsets) >= 0.5
    mid = len(offsets) // 2
    widths = []
    for run in inside:
        if not run[mid]:
            continue
        left = mid
        while left > 0 and run[left - 1]:
            left -= 1
        right = mid
        while right < len(run) - 1 and run[right + 1]:
            right += 1
        widths.append((right - left + 1) * 0.125)
    return float(np.median(widths)) if widths else float("nan")
