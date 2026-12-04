"""Item 1: the eight filter rows with code of my own.

    python -I own_filter_search.py [giarratano rose1_svc octa500_3m rose1_dvc]

Nothing of eval/code is imported. Own reading of the files, the split typed from section 2 of the
protocol, own filter maps written from the description in section 4 of the protocol and the top of
code/filters.py, own Dice, own centre-line score (dilation with a disc of radius 3 instead of distance
transforms), own search. Libraries: numpy, scipy.ndimage (Gaussian filters, labelling), Pillow and
scikit-image's skeletonize (the routine that section 3 of the protocol names).

The search is JOINT and PLAIN: every combination of the filter's parameters, the cut and the smallest
component is scored on the training images; for centre-line labels (ROSE-1 deep) every candidate mask
gets its own skeleton (no skeleton is shared between component sizes; a mask that the removal leaves
unchanged is not thinned twice). The grid is the harness's (typed below from code/filters.py), plus two
larger component sizes (80, 160 px) that are kept apart: `winner` is the best on the harness's grid,
`winner_wide` the best when 80 and 160 px may be chosen too.

Resumable: one entry per test set and method in verify/out/own_filter_search.json; an entry that exists
is not made again. Only numbers are written (nothing of ROSE but scores).
"""
from __future__ import annotations

import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

OCTA = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "out" / "own_filter_search.json"

# ---- data: paths and splits typed from the protocol, section 2 -----------------------------------------
GIARRATANO = OCTA / "data" / "giarratano_edinburgh" / "unpacked"
ROSE1 = OCTA / "restricted" / "rose" / "unpacked" / "ROSE" / "ROSE-1"
OCTA500 = OCTA / "research" / "repos" / "octa-frnet" / "dataset" / "OCTA500_3M"
SPLIT = {
    "giarratano": {"train": [str(i) for i in range(1, 22)], "val": [str(i) for i in range(22, 31)], "test": [str(i) for i in range(31, 56)]},
    "rose1": {"train": [f"{i:02d}" for i in range(1, 26)], "val": [f"{i:02d}" for i in range(26, 31)], "test": [f"{i:02d}" for i in range(1, 10)]},
    "octa500_3m": {"train": [str(i) for i in range(10301, 10441)], "val": [str(i) for i in range(10441, 10451)],
                   "test": [str(i) for i in range(10451, 10501)]},
}
KIND = {"giarratano": "mask", "rose1_svc": "mask", "octa500_3m": "mask", "rose1_dvc": "centreline"}
ICON_ROWS, ICON_COLS = slice(272, 298), slice(6, 23)  # the slab icon of ROSE-1 with a margin of one pixel


def grey(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("L"), dtype=np.float32) / 255.0


def mask(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("L")) > 127


def load(test: str, part: str) -> list[dict]:
    """Samples as dicts: sid, image, target (mask the Dice is taken against), centre (lines) and valid, where the set has them."""
    out = []
    if test == "giarratano":
        for i in SPLIT["giarratano"][part]:
            out.append({"sid": i, "image": grey(GIARRATANO / "original_images" / f"{i}.tif"), "target": mask(GIARRATANO / "segmented_images" / f"{i}.png"),
                        "centre": None, "valid": None})
    elif test in ("rose1_svc", "rose1_dvc"):
        slab = "SVC" if test == "rose1_svc" else "DVC"
        folder = ROSE1 / slab / ("test" if part == "test" else "train")
        for i in SPLIT["rose1"][part]:
            image = grey(folder / "img" / f"{i}.tif")
            valid = np.ones(image.shape, bool)
            valid[ICON_ROWS, ICON_COLS] = False
            gt = mask(folder / "gt" / f"{i}.tif")
            if slab == "SVC":
                target, centre = gt, mask(folder / "thin_gt" / f"{i}.tif")
            else:  # centre lines; the mask is the lines grown by one pixel (3 x 3)
                target, centre = ndi.binary_dilation(gt, structure=np.ones((3, 3), bool)), gt
            out.append({"sid": ("test_" if part == "test" else "train_") + i, "image": image, "target": target, "centre": centre, "valid": valid})
    elif test == "octa500_3m":
        for i in SPLIT["octa500_3m"][part]:
            found = [p for p in (OCTA500 / s / "image" / f"{i}.bmp" for s in ("train", "val", "test")) if p.exists()]
            assert len(found) == 1, (i, found)
            out.append({"sid": i, "image": grey(found[0]), "target": mask(found[0].parent.parent / "label" / f"{i}.bmp"), "centre": None, "valid": None})
    else:
        raise ValueError(test)
    return out


def search_subset(samples: list[dict], kind: str) -> list[dict]:
    """At most 30 training images, taken evenly from the sorted list; 10 for centre-line labels (protocol, section 4)."""
    most = 10 if kind == "centreline" else 30
    if len(samples) <= most:
        return samples
    idx = np.round(np.linspace(0, len(samples) - 1, most)).astype(int)
    return [samples[i] for i in idx]


# ---- the grid of the harness (code/filters.py), typed here ----------------------------------------------
MIN_SIZES_HARNESS = (0, 3, 6, 10, 20, 40)
MIN_SIZES = MIN_SIZES_HARNESS + (80, 160)
ADAPTIVE = {"sigma_pre": (0.0, 0.5, 1.0, 1.5, 2.0), "sigma_win": (2.0, 4.0, 8.0, 16.0, 32.0, 64.0)}
ADAPTIVE_CUTS = [round(-0.5 + 0.1 * i, 2) for i in range(21)]  # -0.5 ... 1.5
VESSELNESS = {
    "sigmas": ((0.5,), (0.5, 1.0), (1.0,), (0.75, 1.25), (1.0, 1.5, 2.0), (1.0, 2.0, 3.0), (1.5, 2.5, 3.5), (2.0, 3.0, 4.0), (2.5, 3.5, 4.5), (3.0, 4.0, 5.0)),
    "beta": (0.5, 1.0, 2.0),
    "c_rel": (0.125, 0.25, 0.5),
}
VESSELNESS_CUTS = (0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6)


# ---- the two filters, written from their description -----------------------------------------------------
def prepared(sample: dict) -> np.ndarray:
    """The grey values; pixels of the icon get the median of the others."""
    x = sample["image"].astype(np.float32)
    if sample["valid"] is not None:
        x = x.copy()
        x[~sample["valid"]] = np.median(x[sample["valid"]])
    return x


def adaptive(image: np.ndarray, sigma_pre: float, sigma_win: float) -> np.ndarray:
    """Smoothed image minus its local mean, in units of the image's standard deviation."""
    smooth = ndi.gaussian_filter(image, sigma_pre) if sigma_pre > 0 else image
    return (smooth - ndi.gaussian_filter(smooth, sigma_win)) / float(image.std())


_EIG: dict[tuple[int, float], tuple[np.ndarray, np.ndarray, float]] = {}


def hessian_eigen(key: int, image: np.ndarray, s: float) -> tuple[np.ndarray, np.ndarray, float]:
    """Eigenvalues of the scale-normalised Hessian at scale s: (smaller magnitude, larger magnitude, largest norm). Cached per image and scale."""
    if (key, s) not in _EIG:
        h = np.empty(image.shape + (2, 2), np.float64)
        h[..., 0, 0] = ndi.gaussian_filter(image, s, order=(2, 0)) * s * s
        h[..., 1, 1] = ndi.gaussian_filter(image, s, order=(0, 2)) * s * s
        h[..., 0, 1] = h[..., 1, 0] = ndi.gaussian_filter(image, s, order=(1, 1)) * s * s
        ev = np.linalg.eigvalsh(h)  # ascending
        a, b = ev[..., 0], ev[..., 1]
        first = np.abs(a) < np.abs(b)  # of two eigenvalues of equal magnitude the negative one counts as the larger
        small = np.where(first, a, b)
        large = np.where(first, b, a)
        _EIG[(key, s)] = (small.astype(np.float32), large.astype(np.float32), float(np.sqrt((small**2 + large**2).max())))
    return _EIG[(key, s)]


def vesselness(key: int, image: np.ndarray, sigmas: tuple[float, ...], beta: float, c_rel: float) -> np.ndarray:
    """Frangi's 2D vesselness for bright ridges, maximum over the scales."""
    out = np.zeros(image.shape, np.float32)
    for s in sigmas:
        l1, l2, top = hessian_eigen(key, image, s)
        c = c_rel * top
        with np.errstate(divide="ignore", invalid="ignore"):
            ratio2 = np.where(l2 != 0, (l1 / l2) ** 2, 0.0)
        v = np.exp(-ratio2 / (2 * beta**2)) * (1.0 - np.exp(-(l1**2 + l2**2) / (2 * c**2 + 1e-30)))
        v[l2 >= 0] = 0.0
        np.maximum(out, v.astype(np.float32), out=out)
    return out


# ---- scores ------------------------------------------------------------------------------------------------
EIGHT = np.ones((3, 3), bool)
yy, xx = np.mgrid[-3:4, -3:4]
DISC3 = (yy**2 + xx**2) <= 9
DISC1 = (yy**2 + xx**2) <= 1


def own_dice(pred: np.ndarray, target: np.ndarray) -> float:
    den = int(pred.sum()) + int(target.sum())
    return 2.0 * int((pred & target).sum()) / den if den else 1.0


def own_cl(skel_pred: np.ndarray, centre: np.ndarray, disc: np.ndarray = DISC3) -> tuple[float, float, float]:
    """(F1, precision, recall) of centre-line pixels matched within the radius of `disc`, both directions."""
    n_p, n_c = int(skel_pred.sum()), int(centre.sum())
    if n_p == 0 or n_c == 0:
        e = 1.0 if n_p == n_c else 0.0
        return e, e, e
    precision = float(ndi.binary_dilation(centre, structure=disc)[skel_pred].mean())
    recall = float(ndi.binary_dilation(skel_pred, structure=disc)[centre].mean())
    return (2 * precision * recall / (precision + recall) if precision + recall > 0 else 0.0), precision, recall


def without_small(m: np.ndarray, min_size: int) -> np.ndarray:
    """m without its 8-connected components of fewer than min_size pixels."""
    if min_size <= 0:
        return m
    lab, n = ndi.label(m, structure=EIGHT)
    if n == 0:
        return m
    size = np.bincount(lab.ravel())
    keep = size >= min_size
    keep[0] = False
    return keep[lab]


def primary_plain(m: np.ndarray, sample: dict, kind: str, min_size: int) -> float:
    pred = without_small(m, min_size)
    valid = sample["valid"]
    if valid is not None:
        pred = pred & valid
    if kind == "mask":
        return own_dice(pred, sample["target"] if valid is None else sample["target"] & valid)
    centre = sample["centre"] if valid is None else sample["centre"] & valid
    return own_cl(skeletonize(pred) if pred.any() else pred, centre)[0]


def primary_all_sizes(m: np.ndarray, sample: dict, kind: str) -> list[float]:
    """The primary score of the mask for every smallest component of MIN_SIZES."""
    lab, n = ndi.label(m, structure=EIGHT)
    size = np.bincount(lab.ravel(), minlength=n + 1)
    valid = sample["valid"]
    out = []
    if kind == "mask":  # Dice from sums over the components that stay
        target = sample["target"] if valid is None else sample["target"] & valid
        n_target = int(target.sum())
        in_valid = size if valid is None else np.bincount(lab[valid], minlength=n + 1)
        both = np.bincount(lab[target], minlength=n + 1)
        for ms in MIN_SIZES:
            keep = size >= ms
            keep[0] = False
            den = int(in_valid[keep].sum()) + n_target
            out.append(2.0 * int(both[keep].sum()) / den if den else 1.0)
        return out
    centre = sample["centre"] if valid is None else sample["centre"] & valid
    last_keep, last = None, None
    for ms in MIN_SIZES:  # plain: the mask of every size is thinned on its own (unless the removal changed nothing)
        keep = size >= ms
        keep[0] = False
        if last_keep is not None and np.array_equal(keep, last_keep):
            out.append(last)
            continue
        pred = keep[lab]
        if valid is not None:
            pred = pred & valid
        last = own_cl(skeletonize(pred) if pred.any() else pred, centre)[0]
        last_keep = keep
        out.append(last)
    return out


def test_scores(m: np.ndarray, sample: dict, min_size: int) -> dict:
    """Own Dice, clDice, cl-F1@3, cl-F1@1 and predicted fraction of one image."""
    pred = without_small(m, min_size)
    valid = sample["valid"]
    target, centre = sample["target"], sample["centre"]
    if valid is not None:
        pred, target = pred & valid, target & valid
        centre = None if centre is None else centre & valid
    skel = skeletonize(pred) if pred.any() else pred
    line = centre if centre is not None else (skeletonize(target) if target.any() else target)
    f1, prec, rec = own_cl(skel, line)
    tprec = float((skel & target).sum() / skel.sum()) if skel.any() else 0.0
    tsens = float((line & pred).sum() / line.sum()) if line.any() else 0.0
    n = float(valid.sum()) if valid is not None else float(pred.size)
    return {"dice": own_dice(pred, target), "cl_f1": f1, "cl_precision": prec, "cl_recall": rec, "cl_f1_t1": own_cl(skel, line, DISC1)[0],
            "cldice": (2 * tprec * tsens / (tprec + tsens) if tprec + tsens > 0 else 0.0), "pred_fraction": float(pred.sum() / n),
            "label_fraction": float(target.sum() / n)}


# ---- the search ----------------------------------------------------------------------------------------------
def search(samples: list[dict], kind: str, method: str) -> dict:
    grid, cuts = (ADAPTIVE, ADAPTIVE_CUTS) if method == "adaptive_threshold" else (VESSELNESS, VESSELNESS_CUTS)
    images = [prepared(s) for s in samples]
    keys = list(grid)
    table = []  # (score per size ..., params, cut) for every candidate
    best = {"score": -1.0}
    best_wide = {"score": -1.0}
    n_h = len(MIN_SIZES_HARNESS)
    for combo in itertools.product(*(grid[k] for k in keys)):
        params = dict(zip(keys, combo))
        if method == "adaptive_threshold":
            maps = [adaptive(im, **params) for im in images]
        else:
            maps = [vesselness(i, im, **params) for i, im in enumerate(images)]
        for cut in cuts:
            per_image = np.array([primary_all_sizes(mp > cut, s, kind) for mp, s in zip(maps, samples)])  # images x sizes
            means = per_image.mean(axis=0)
            for j, ms in enumerate(MIN_SIZES):
                score = float(means[j])
                cand = {"score": score, "params": params, "cut": cut, "min_size": ms}
                if j < n_h and score > best["score"]:
                    best = cand
                if score > best_wide["score"]:
                    best_wide = cand
            table.append((float(means[:n_h].max()), int(MIN_SIZES[int(means[:n_h].argmax())]), params, cut, [float(v) for v in means]))
    table.sort(key=lambda t: -t[0])
    return {"winner": best, "winner_wide": best_wide, "n_candidates": len(table) * n_h,
            "runners_up": [{"score": t[0], "min_size": t[1], "params": t[2], "cut": t[3], "score_by_min_size": dict(zip(map(str, MIN_SIZES), t[4]))} for t in table[:5]]}


def apply(samples: list[dict], method: str, w: dict) -> list[dict]:
    rows = []
    _EIG.clear()
    for i, s in enumerate(samples):
        im = prepared(s)
        mp = adaptive(im, **w["params"]) if method == "adaptive_threshold" else vesselness(i, im, **w["params"])
        rows.append({"sid": s["sid"], **test_scores(mp > w["cut"], s, w["min_size"])})
    return rows


def mean_of(rows: list[dict]) -> dict:
    return {k: float(np.mean([r[k] for r in rows])) for k in rows[0] if k != "sid"}


def main() -> int:
    out = json.loads(OUT.read_text()) if OUT.exists() else {}
    for test in sys.argv[1:] or ["giarratano", "rose1_svc", "octa500_3m", "rose1_dvc"]:
        kind = KIND[test]
        train_all = load(test, "train")
        train = search_subset(train_all, kind)
        test_samples = load(test, "test")
        for method in ("adaptive_threshold", "vesselness"):
            key = f"{test}/{method}"
            if key in out:
                print(key, "exists", flush=True)
                continue
            _EIG.clear()
            t0 = time.perf_counter()
            got = search(train, kind, method)
            took = time.perf_counter() - t0
            w = got["winner"]
            # the winner once more by the plain computation, image by image (for mask labels the search used sums over components)
            images = [prepared(s) for s in train]
            _EIG.clear()
            maps = [adaptive(im, **w["params"]) if method == "adaptive_threshold" else vesselness(i, im, **w["params"]) for i, im in enumerate(images)]
            plain = float(np.mean([primary_plain(mp > w["cut"], s, kind, w["min_size"]) for mp, s in zip(maps, train)]))
            rows = apply(test_samples, method, w)
            entry = {"kind": kind, "n_train": len(train_all), "search_ids": [s["sid"] for s in train], "search_time_s": took, **got,
                     "winner_score_by_plain_computation": plain, "test_per_image": rows, "test_mean": mean_of(rows)}
            ww = got["winner_wide"]
            if (ww["params"], ww["cut"], ww["min_size"]) != (w["params"], w["cut"], w["min_size"]):
                rows_w = apply(test_samples, method, ww)
                entry["test_per_image_wide"] = rows_w
                entry["test_mean_wide"] = mean_of(rows_w)
            out[key] = entry
            OUT.write_text(json.dumps(out, indent=1))
            p = "dice" if kind == "mask" else "cl_f1"
            print(f"{key}: winner {w['params']} cut {w['cut']} min {w['min_size']} training {w['score']:.6f} (plain {plain:.6f}); test {p} {entry['test_mean'][p]:.6f}; "
                  f"wide: min {ww['min_size']} cut {ww['cut']} {ww['params']} training {ww['score']:.6f}"
                  + (f" test {entry['test_mean_wide'][p]:.6f}" if "test_mean_wide" in entry else " (same)") + f"  [{took:.0f} s]", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
