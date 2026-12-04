"""My own scoring and my own choice of the threshold, written from the protocol's sections 3 and 4 (no code of the
harness or of the colleagues is used here; skeletons come from scikit-image, as the protocol names it).

  Dice           2 |P and L| / (|P| + |L|) on the valid pixels; 1 when both are empty
  cl-F1 within 3 the skeleton of the prediction against the hand-drawn centre line: precision = share of skeleton pixels
                 within 3 px of a centre-line pixel, recall = share of centre-line pixels within 3 px of a skeleton
                 pixel, F1 their harmonic mean; nearest pixels by a k-d tree, the distance compared as an integer square
  threshold      of a grid, the one with the best mean score on the given images; of those within 0.002 of the best the
                 one nearest 0.5, the higher on a draw
"""
from __future__ import annotations

import numpy as np
from scipy.spatial import cKDTree
from skimage.morphology import skeletonize

GRID = [round(0.05 * i, 2) for i in range(1, 20)]
EXTRA = [0.002, 0.005, 0.01, 0.02, 0.03, 0.04, 0.96, 0.97, 0.98, 0.99, 0.995, 0.998]
WIDE = sorted(set(GRID) | set(EXTRA))
TIE = 0.002


def dice(pred: np.ndarray, target: np.ndarray, valid: np.ndarray | None) -> float:
    p = pred.astype(bool)
    t = target.astype(bool)
    if valid is not None:
        p, t = p & valid, t & valid
    den = int(p.sum()) + int(t.sum())
    return 1.0 if den == 0 else 2.0 * int((p & t).sum()) / den


def _within(a: np.ndarray, b: np.ndarray, tol2: int) -> float:
    """Share of the pixels of mask a that have a pixel of mask b within sqrt(tol2)."""
    pa, pb = np.argwhere(a), np.argwhere(b)
    _, idx = cKDTree(pb).query(pa, k=1)
    d2 = ((pa - pb[idx]) ** 2).sum(axis=1)
    return float((d2 <= tol2).mean())


def cl_f1(pred: np.ndarray, centre: np.ndarray, valid: np.ndarray | None, tol: int = 3) -> float:
    p = pred.astype(bool)
    line = centre.astype(bool)
    if valid is not None:
        p, line = p & valid, line & valid
    skel = skeletonize(p) if p.any() else np.zeros(p.shape, bool)
    n_p, n_l = int(skel.sum()), int(line.sum())
    if n_p == 0 or n_l == 0:
        return 1.0 if n_p == n_l else 0.0
    precision = _within(skel, line, tol * tol)
    recall = _within(line, skel, tol * tol)
    return 0.0 if precision + recall == 0 else 2.0 * precision * recall / (precision + recall)


def primary(test: str, prob: np.ndarray, thr: float, sample) -> float:  # noqa: ANN001
    pred = prob >= thr
    if test == "rose1_dvc":
        return cl_f1(pred, sample.centre, sample.valid)
    return dice(pred, sample.target, sample.valid)


def choose(test: str, probs: list, samples: list, grid: list[float]) -> tuple[float, float, dict[float, float]]:
    scores = {t: float(np.mean([primary(test, p, t, s) for p, s in zip(probs, samples)])) for t in grid}
    top = max(scores.values())
    near = [t for t in grid if scores[t] >= top - TIE]
    thr = min(near, key=lambda t: (abs(t - 0.5), -t))
    return thr, scores[thr], scores
