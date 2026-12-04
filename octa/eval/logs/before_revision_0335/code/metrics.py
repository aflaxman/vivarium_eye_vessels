"""Scores of a binary prediction against a hand-made label, per image.

dice          2 |P & L| / (|P| + |L|) on pixels.
cldice        centre-line Dice of Shit et al. 2021: harmonic mean of
              T_prec = |S(P) & L| / |S(P)| and T_sens = |S(L) & P| / |S(L)|,
              S() the skeleton. Where the data set has hand-drawn centre lines they are S(L).
cl_precision, cl_recall, cl_f1
              detection of centre lines with a tolerance (default 3 pixels) in both directions:
              the share of S(P) that lies within the tolerance of S(L), the share of S(L) that
              lies within the tolerance of S(P), and their harmonic mean. Widths do not enter.
cl_*_t1       the same with a tolerance of 1 pixel: on dense labels, where every pixel is within
              3 pixels of some centre line, the 3 pixel score is near 1 for any dense prediction.
pred_fraction, label_fraction
              the share of (valid) pixels marked in P and in L; their ratio is the error of a
              vessel-density measurement made with the prediction.
dice_rose_tol the score of the public ROSE code for centre-line labels: the label C is dilated
              with a 3 x 3 cross; TP = |P & dil(C)|, FP = |P & ~dil(C)|, FN = |~P & C|,
              2 TP / (2 TP + FP + FN). The paper calls this a three-pixel tolerance.
zone_*        for labels that cover only part of the image (ROSE-1 deep complex): precision
              counted inside the labelled zone, the convex hull of the labelled centre lines
              grown by the tolerance.

Pixels outside `valid` are removed from P, L and the centre lines before anything is counted.
An empty set scores 1 against an empty set and 0 against a non-empty one.
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import convex_hull_image, skeletonize

CROSS = ndi.generate_binary_structure(2, 1)


def _ratio(num: float, den: float, both_empty: float = 1.0) -> float:
    return float(num / den) if den > 0 else both_empty


def skeleton(mask: np.ndarray) -> np.ndarray:
    return skeletonize(mask.astype(bool)) if mask.any() else np.zeros(mask.shape, bool)


def dice(pred: np.ndarray, label: np.ndarray) -> float:
    return _ratio(2.0 * np.count_nonzero(pred & label), np.count_nonzero(pred) + np.count_nonzero(label))


def _harmonic(a: float, b: float) -> float:
    return 2.0 * a * b / (a + b) if a + b > 0 else 0.0


def cldice(pred: np.ndarray, label: np.ndarray, skel_pred: np.ndarray, skel_label: np.ndarray) -> tuple[float, float, float]:
    """(clDice, T_prec, T_sens)."""
    n_sp, n_sl = np.count_nonzero(skel_pred), np.count_nonzero(skel_label)
    if n_sp == 0 and n_sl == 0:
        return 1.0, 1.0, 1.0
    tprec = _ratio(np.count_nonzero(skel_pred & label), n_sp, 0.0)
    tsens = _ratio(np.count_nonzero(skel_label & pred), n_sl, 0.0)
    return _harmonic(tprec, tsens), tprec, tsens


def centreline_detection(
    skel_pred: np.ndarray, skel_label: np.ndarray, tolerance: float = 3.0, zone: np.ndarray | None = None
) -> dict[str, float]:
    """Precision, recall and F1 of centre-line pixels matched within `tolerance` pixels."""
    n_sp, n_sl = np.count_nonzero(skel_pred), np.count_nonzero(skel_label)
    out: dict[str, float] = {}
    if n_sl == 0 or n_sp == 0:
        empty = 1.0 if n_sl == n_sp else 0.0
        out.update(cl_precision=empty, cl_recall=empty, cl_f1=empty)
        if zone is not None:
            out.update(zone_cl_precision=empty, zone_cl_f1=empty)
        return out
    dist_to_label = ndi.distance_transform_edt(~skel_label)
    dist_to_pred = ndi.distance_transform_edt(~skel_pred)
    hit = dist_to_label[skel_pred] <= tolerance
    precision = float(hit.mean())
    recall = float((dist_to_pred[skel_label] <= tolerance).mean())
    out.update(cl_precision=precision, cl_recall=recall, cl_f1=_harmonic(precision, recall))
    if zone is not None:
        inside = zone[skel_pred]
        zp = float(hit[inside].mean()) if inside.any() else 0.0
        out.update(zone_cl_precision=zp, zone_cl_f1=_harmonic(zp, recall))
    return out


def labelled_zone(skel_label: np.ndarray, tolerance: float = 3.0) -> np.ndarray:
    """Convex hull of the labelled centre lines, grown by the tolerance."""
    if not skel_label.any():
        return np.zeros(skel_label.shape, bool)
    hull = convex_hull_image(skel_label)
    return ndi.distance_transform_edt(~hull) <= tolerance


def dice_rose_tolerance(pred: np.ndarray, centre: np.ndarray) -> float:
    dil = ndi.binary_dilation(centre, structure=CROSS)
    tp = np.count_nonzero(pred & dil)
    fp = np.count_nonzero(pred & ~dil)
    fn = np.count_nonzero(~pred & centre)
    return _ratio(2.0 * tp, 2.0 * tp + fp + fn)


def score(
    pred: np.ndarray,
    target: np.ndarray,
    centre: np.ndarray | None = None,
    valid: np.ndarray | None = None,
    tolerance: float = 3.0,
    partial_label: bool = False,
) -> dict[str, float]:
    """All scores of one image.

    target   the label mask; centre  hand-drawn centre lines of the label, if any;
    partial_label  True where the label covers only a zone of the image (adds the zone_* scores).
    """
    pred = pred.astype(bool)
    target = target.astype(bool)
    if valid is not None:
        pred = pred & valid
        target = target & valid
        if centre is not None:
            centre = centre & valid
    n = float(np.count_nonzero(valid)) if valid is not None else float(pred.size)
    skel_pred = skeleton(pred)
    skel_label = centre.astype(bool) if centre is not None else skeleton(target)
    out = {
        "dice": dice(pred, target),
        "pred_fraction": np.count_nonzero(pred) / n,
        "label_fraction": np.count_nonzero(target) / n,
    }
    out["cldice"], out["cl_tprec"], out["cl_tsens"] = cldice(pred, target, skel_pred, skel_label)
    zone = labelled_zone(skel_label, tolerance) if partial_label else None
    out.update(centreline_detection(skel_pred, skel_label, tolerance, zone))
    tight = centreline_detection(skel_pred, skel_label, 1.0)
    out.update(cl_f1_t1=tight["cl_f1"], cl_precision_t1=tight["cl_precision"], cl_recall_t1=tight["cl_recall"])
    if centre is not None:
        out["dice_rose_tol"] = dice_rose_tolerance(pred, centre.astype(bool))
        out["centre_fraction"] = np.count_nonzero(centre) / n
    if partial_label:
        out["zone_fraction"] = float(zone.mean())
        zone_pred = pred & zone
        out["zone_pred_fraction"] = np.count_nonzero(zone_pred) / max(float(np.count_nonzero(zone)), 1.0)
    return {k: float(v) for k, v in out.items()}


def summarise(rows: list[dict[str, float]]) -> dict[str, dict[str, float]]:
    """Mean, standard deviation (n - 1) and n over images, per score."""
    out: dict[str, dict[str, float]] = {}
    for key in rows[0]:
        v = np.array([r[key] for r in rows if key in r], float)
        out[key] = {"mean": float(v.mean()), "sd": float(v.std(ddof=1)) if len(v) > 1 else 0.0, "n": int(len(v))}
    return out
