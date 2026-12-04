"""Classical baselines: an adaptive threshold and a multi-scale vesselness filter.

Every parameter is chosen by a grid search on TRAINING images of the data set (at most 30, taken
evenly from the sorted list; at most 10 where the label is centre lines), by the same primary score
as for the networks (Dice for mask labels, centre-line F1 for centre-line labels). The test images
are then segmented once.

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


def _search(samples: list[Sample], info: Info, grid: dict, cuts, make_map) -> dict:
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


def run(method: str, info: Info, train: list[Sample], test: list[Sample], max_train: int | None = None) -> dict:
    """Choose the parameters of `method` on training images and score the test images."""
    grid, cuts, make_map = METHODS[method]
    if max_train is None:  # the centre-line score needs a skeleton per candidate: fewer search images
        max_train = 10 if info.label_kind == "centreline" else 30
    if len(train) > max_train:
        idx = np.linspace(0, len(train) - 1, max_train).round().astype(int)
        train = [train[i] for i in idx]
    t0 = time.perf_counter()
    best = _search(train, info, grid, cuts, make_map)
    search_time = time.perf_counter() - t0
    t0 = time.perf_counter()
    rows = []
    for s in test:
        pred = remove_small(make_map(_prep(s), **best["params"]) > best["cut"], best["min_size"])
        rows.append({"sid": s.sid, **metrics.score(pred, s.target, s.centre, s.valid, partial_label=(info.name == "rose1_dvc"))})
    return {
        "method": method,
        "params": {k: (list(v) if isinstance(v, tuple) else v) for k, v in best["params"].items()},
        "cut": best["cut"],
        "min_size": best["min_size"],
        "train_score": best["score"],
        "n_search_images": len(train),
        "search_time_s": search_time,
        "eval_time_s": time.perf_counter() - t0,
        "per_image": rows,
    }
