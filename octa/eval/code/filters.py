"""Classical baselines: an adaptive threshold and a multi-scale vesselness filter.

Every parameter is chosen by a grid search on TRAINING images of the data set (at most 30, taken
evenly from the sorted list; at most 10 where the label is centre lines), by the same primary score
as for the networks (Dice for mask labels, centre-line F1 for centre-line labels). The test images
are then segmented once.

The search is JOINT: every combination of the filter's parameters, the cut and the smallest
component is compared, and the best by the mean training score is taken (of equals the first in
the order of the grid). Until 3 December 2026 the search took parameters and cut without removal
of small components and tried the smallest component only afterwards, for that one combination;
a combination that gains more from the removal was never seen, and the rows "best filter" were
too low (the check of the harness, caveat 1). Records of that search: runs_superseded/
filter_search_two_step/. A record made by the joint search carries "search": "joint".

adaptive   the image, smoothed with a Gaussian of sigma_pre, minus its local mean (Gaussian of
           sigma_win), in units of the image's standard deviation; vessel where that exceeds c;
           connected components smaller than min_size pixels are removed.
vesselness the 2D filter of Frangi et al. 1998 for bright ridges, written here with Gaussian
           derivatives: at each scale s the eigenvalues l1, l2 (|l1| <= |l2|) of the Hessian times
           s^2; v = exp(-(l1/l2)^2 / (2 beta^2)) * (1 - exp(-(l1^2 + l2^2) / (2 c^2))) where
           l2 < 0, else 0; c = c_rel times the largest Hessian norm of the image at that scale;
           the maximum over the scales is thresholded at t; small components are removed.
"""
from __future__ import annotations

import itertools
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metrics  # noqa: E402
from datasets import Info, Sample  # noqa: E402

MIN_SIZES = (0, 3, 6, 10, 20, 40)

ADAPTIVE_GRID = {
    "sigma_pre": (0.0, 0.5, 1.0, 1.5, 2.0),
    "sigma_win": (2.0, 4.0, 8.0, 16.0, 32.0, 64.0),
}
ADAPTIVE_C = [round(v, 2) for v in np.arange(-0.5, 1.51, 0.1)]

VESSELNESS_GRID = {
    "sigmas": ((0.5,), (0.5, 1.0), (1.0,), (0.75, 1.25), (1.0, 1.5, 2.0), (1.0, 2.0, 3.0), (1.5, 2.5, 3.5), (2.0, 3.0, 4.0),
               (2.5, 3.5, 4.5), (3.0, 4.0, 5.0)),
    "beta": (0.5, 1.0, 2.0),
    "c_rel": (0.125, 0.25, 0.5),
}
VESSELNESS_T = (0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6)


def _prep(sample: Sample) -> np.ndarray:
    """Grey values with the icon pixels (if any) replaced by the median of the valid ones."""
    x = sample.image.astype(np.float32)
    if sample.valid is not None:
        x = np.where(sample.valid, x, np.median(x[sample.valid]))
    return x


def adaptive_map(image: np.ndarray, sigma_pre: float, sigma_win: float) -> np.ndarray:
    s = ndi.gaussian_filter(image, sigma_pre, mode="reflect") if sigma_pre > 0 else image
    return (s - ndi.gaussian_filter(s, sigma_win, mode="reflect")) / (image.std() + 1e-6)


def vesselness_map(image: np.ndarray, sigmas: tuple[float, ...], beta: float, c_rel: float) -> np.ndarray:
    out = np.zeros(image.shape, np.float32)
    for s in sigmas:
        hrr = ndi.gaussian_filter(image, s, order=(2, 0), mode="reflect") * s * s
        hcc = ndi.gaussian_filter(image, s, order=(0, 2), mode="reflect") * s * s
        hrc = ndi.gaussian_filter(image, s, order=(1, 1), mode="reflect") * s * s
        half_trace = 0.5 * (hrr + hcc)
        root = np.sqrt(0.25 * (hrr - hcc) ** 2 + hrc**2)
        e1, e2 = half_trace + root, half_trace - root
        swap = np.abs(e1) > np.abs(e2)
        l1 = np.where(swap, e2, e1)  # smaller magnitude
        l2 = np.where(swap, e1, e2)  # larger magnitude: across the vessel, negative for a bright ridge
        norm2 = l1**2 + l2**2
        c = c_rel * float(np.sqrt(norm2.max())) + 1e-12
        with np.errstate(divide="ignore", invalid="ignore"):
            blob = np.where(l2 != 0, (l1 / l2) ** 2, 0.0)
        v = np.exp(-blob / (2 * beta * beta)) * (1.0 - np.exp(-norm2 / (2 * c * c)))
        v = np.where(l2 < 0, v, 0.0)
        out = np.maximum(out, v.astype(np.float32))
    return out


def remove_small(mask: np.ndarray, min_size: int) -> np.ndarray:
    if min_size <= 0:
        return mask
    lab, n = ndi.label(mask, structure=np.ones((3, 3), bool))
    if n == 0:
        return mask
    sizes = np.bincount(lab.ravel())
    keep = sizes >= min_size
    keep[0] = False
    return keep[lab]


def _primary(pred: np.ndarray, s: Sample, info: Info) -> float:
    if s.valid is not None:
        pred = pred & s.valid
    if info.label_kind == "mask":
        return metrics.dice(pred, s.target if s.valid is None else s.target & s.valid)
    centre = s.centre if s.valid is None else s.centre & s.valid
    return metrics.centreline_detection(metrics.skeleton(pred), centre)["cl_f1"]


EIGHT = np.ones((3, 3), bool)  # the connectivity of remove_small


def _dice_counts(n_both: int, n_pred: int, n_label: int) -> float:
    """metrics.dice from its three counts (an empty set against an empty set scores 1)."""
    den = n_pred + n_label
    return float(2.0 * n_both / den) if den > 0 else 1.0


def _primary_by_min_size(mask: np.ndarray, s: Sample, info: Info, min_sizes: tuple[int, ...] = MIN_SIZES) -> list[float]:
    """[_primary(remove_small(mask, m), s, info) for m in min_sizes], from one labelling of the components.

    Mask labels: the three counts of Dice are sums over the components that are kept. Centre-line
    labels: thinning looks at the eight neighbours of a pixel only, so the skeleton of a mask
    without some of its components is the skeleton of the mask without those components; one
    skeleton serves every size. selftest.py holds both against the plain computation.
    """
    lab, n = ndi.label(mask, structure=EIGHT)
    size = np.bincount(lab.ravel(), minlength=n + 1)  # counted before the valid mask, as remove_small counts
    keeps = []
    for m in min_sizes:
        keep = size >= m
        keep[0] = False
        keeps.append(keep)
    out: list[float] = []
    if info.label_kind == "mask":
        target = s.target if s.valid is None else s.target & s.valid
        n_label = int(np.count_nonzero(target))
        n_valid = size if s.valid is None else np.bincount(lab[s.valid], minlength=n + 1)
        n_both = np.bincount(lab[target], minlength=n + 1)
        for keep in keeps:
            out.append(_dice_counts(int(n_both[keep].sum()), int(n_valid[keep].sum()), n_label))
        return out
    centre = s.centre if s.valid is None else s.centre & s.valid
    skel = metrics.skeleton(mask if s.valid is None else mask & s.valid)
    for j, keep in enumerate(keeps):
        if j and np.array_equal(keep, keeps[j - 1]):  # no component lies between the two sizes
            out.append(out[-1])
        else:
            out.append(metrics.centreline_detection(skel & keep[lab], centre)["cl_f1"])
    return out


def _search(samples: list[Sample], info: Info, grid: dict, cuts, make_map) -> dict:
    """The best combination of parameters, cut and smallest component by the mean primary score on `samples`."""
    images = [_prep(s) for s in samples]
    best = {"score": -1.0}
    keys = list(grid)
    for combo in itertools.product(*(grid[k] for k in keys)):
        params = dict(zip(keys, combo))
        maps = [make_map(im, **params) for im in images]
        for cut in cuts:
            per_image = [_primary_by_min_size(m > cut, s, info) for m, s in zip(maps, samples)]
            for j, min_size in enumerate(MIN_SIZES):
                score = float(np.mean([row[j] for row in per_image]))
                if score > best["score"]:
                    best = {"score": score, "params": params, "cut": cut, "min_size": min_size}
    return best


def _search_two_step(samples: list[Sample], info: Info, grid: dict, cuts, make_map) -> dict:
    """The search as it was until 3 December 2026 (see the top of the file). Kept for selftest.py, which
    shows on a toy problem that the joint search is never worse on its search images; no row of the
    tables is made with it (its eight rows are records in runs_superseded/filter_search_two_step/)."""
    images = [_prep(s) for s in samples]
    best = {"score": -1.0}
    keys = list(grid)
    for combo in itertools.product(*(grid[k] for k in keys)):
        params = dict(zip(keys, combo))
        maps = [make_map(im, **params) for im in images]
        for cut in cuts:
            score = float(np.mean([_primary(m > cut, s, info) for m, s in zip(maps, samples)]))
            if score > best["score"]:
                best = {"score": score, "params": params, "cut": cut}
    maps = [make_map(im, **best["params"]) for im in images]
    best["min_size"] = 0
    for min_size in MIN_SIZES[1:]:
        score = float(np.mean([_primary(remove_small(m > best["cut"], min_size), s, info) for m, s in zip(maps, samples)]))
        if score > best["score"]:
            best["score"], best["min_size"] = score, min_size
    return best


METHODS = {
    "adaptive_threshold": (ADAPTIVE_GRID, ADAPTIVE_C, adaptive_map),
    "vesselness": (VESSELNESS_GRID, VESSELNESS_T, vesselness_map),
}


def search_images(info: Info, train: list[Sample], max_train: int | None = None) -> list[Sample]:
    """The training images that the search uses: at most 30, taken evenly from the sorted list (10 for centre-line labels)."""
    if max_train is None:  # the centre-line score needs a skeleton per candidate: fewer search images
        max_train = 10 if info.label_kind == "centreline" else 30
    if len(train) > max_train:
        idx = np.linspace(0, len(train) - 1, max_train).round().astype(int)
        train = [train[i] for i in idx]
    return train


def apply(method: str, params: dict, cut: float, min_size: int, samples: list[Sample], info: Info) -> list[dict]:
    """Segment `samples` with fixed parameters and score them, image by image (no search)."""
    make_map = METHODS[method][2]
    params = {k: (tuple(v) if isinstance(v, list) else v) for k, v in params.items()}
    rows = []
    for s in samples:
        pred = remove_small(make_map(_prep(s), **params) > cut, min_size)
        rows.append({"sid": s.sid, **metrics.score(pred, s.target, s.centre, s.valid, partial_label=(info.name == "rose1_dvc"))})
    return rows


def run(method: str, info: Info, train: list[Sample], test: list[Sample], max_train: int | None = None) -> dict:
    """Choose the parameters of `method` on training images and score the test images."""
    grid, cuts, make_map = METHODS[method]
    train = search_images(info, train, max_train)
    t0 = time.perf_counter()
    best = _search(train, info, grid, cuts, make_map)
    search_time = time.perf_counter() - t0
    t0 = time.perf_counter()
    rows = apply(method, best["params"], best["cut"], best["min_size"], test, info)
    return {
        "method": method,
        "search": "joint",
        "params": {k: (list(v) if isinstance(v, tuple) else v) for k, v in best["params"].items()},
        "cut": best["cut"],
        "min_size": best["min_size"],
        "min_sizes_tried": list(MIN_SIZES),
        "train_score": best["score"],
        "n_search_images": len(train),
        "search_ids": [s.sid for s in train],
        "search_time_s": search_time,
        "eval_time_s": time.perf_counter() - t0,
        "per_image": rows,
    }
