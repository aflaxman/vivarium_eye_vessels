"""Audit, task 2: the scores of eval/code/metrics.py on hand-made cases with known answers, and
against an independent implementation.

    python -I check_metrics.py            hand-made cases and the independent implementation
    python -I check_metrics.py --real     also: filter predictions on the real test images, scored by
                                          the harness and by the implementation below, and compared
                                          with the stored per-image values of the filter records

The independent implementation (functions my_*) shares no code with metrics.py: its own Dice, its
own thinning (Zhang and Suen 1984, written out below), nearest-neighbour search in a k-d tree
instead of distance transforms, its own convex hull test (half planes of scipy's ConvexHull) and
its own count for the ROSE-code score. Where the harness and this file use different thinning the
values differ a little; the same check is therefore made a second time with the harness's skeleton
handed to the independent functions, which must then agree to 1e-12.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull, cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "code"))
import metrics  # noqa: E402  (the code under test)

FAILED: list[str] = []
LINES: list[str] = []


def say(text: str) -> None:
    print(text, flush=True)
    LINES.append(text)


def check(name: str, got: float, want: float, tol: float = 1e-9) -> None:
    ok = abs(got - want) <= tol
    say(f"{'ok  ' if ok else 'FAIL'} {name}: got {got:.6f}, known answer {want:.6f}")
    if not ok:
        FAILED.append(name)


# ---------------------------------------------------------------- independent implementation


def my_dice(p: np.ndarray, l: np.ndarray) -> float:
    a, b = int(p.sum()), int(l.sum())
    if a + b == 0:
        return 1.0
    return 2.0 * int((p & l).sum()) / (a + b)


def my_thin(mask: np.ndarray) -> np.ndarray:
    """Zhang-Suen thinning, vectorised; an own implementation (not skimage's skeletonize)."""
    m = np.pad(mask.astype(bool), 1)
    changed = True
    while changed:
        changed = False
        for phase in (0, 1):
            p2, p3, p4 = m[:-2, 1:-1], m[:-2, 2:], m[1:-1, 2:]
            p5, p6, p7 = m[2:, 2:], m[2:, 1:-1], m[2:, :-2]
            p8, p9 = m[1:-1, :-2], m[:-2, :-2]
            ring = [p2, p3, p4, p5, p6, p7, p8, p9]
            b = sum(x.astype(np.int8) for x in ring)
            a = sum(((~ring[i]) & ring[(i + 1) % 8]).astype(np.int8) for i in range(8))
            if phase == 0:
                cond = ~(p2 & p4 & p6) & ~(p4 & p6 & p8)
            else:
                cond = ~(p2 & p4 & p8) & ~(p2 & p6 & p8)
            kill = m[1:-1, 1:-1] & (b >= 2) & (b <= 6) & (a == 1) & cond
            if kill.any():
                m[1:-1, 1:-1] &= ~kill
                changed = True
    return m[1:-1, 1:-1]


def _coords(mask: np.ndarray) -> np.ndarray:
    return np.argwhere(mask).astype(float)


def my_cl_detection(sp: np.ndarray, sl: np.ndarray, tol: float) -> tuple[float, float, float]:
    """(precision, recall, F1) of centre-line pixels matched within tol pixels (Euclidean)."""
    a, b = _coords(sp), _coords(sl)
    if len(a) == 0 or len(b) == 0:
        v = 1.0 if len(a) == len(b) else 0.0
        return v, v, v
    da, _ = cKDTree(b).query(a)
    db, _ = cKDTree(a).query(b)
    prec, rec = float((da <= tol).mean()), float((db <= tol).mean())
    return prec, rec, (2 * prec * rec / (prec + rec) if prec + rec > 0 else 0.0)


def my_cldice(p: np.ndarray, l: np.ndarray, sp: np.ndarray, sl: np.ndarray) -> tuple[float, float, float]:
    if sp.sum() == 0 and sl.sum() == 0:
        return 1.0, 1.0, 1.0
    tprec = float((sp & l).sum() / sp.sum()) if sp.sum() else 0.0
    tsens = float((sl & p).sum() / sl.sum()) if sl.sum() else 0.0
    return (2 * tprec * tsens / (tprec + tsens) if tprec + tsens > 0 else 0.0), tprec, tsens


def my_rose_dice(p: np.ndarray, c: np.ndarray) -> float:
    """Label dilated by the 4-neighbourhood; TP inside it, FP outside it, FN = label pixels missed."""
    d = c.copy()
    d[1:] |= c[:-1]
    d[:-1] |= c[1:]
    d[:, 1:] |= c[:, :-1]
    d[:, :-1] |= c[:, 1:]
    tp, fp, fn = int((p & d).sum()), int((p & ~d).sum()), int((~p & c).sum())
    return 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 1.0


def my_zone(sl: np.ndarray, tol: float) -> np.ndarray:
    """Pixels within tol of the convex hull of the labelled centre-line pixels (pixel centres)."""
    pts = _coords(sl)
    hull = ConvexHull(pts)
    yy, xx = np.mgrid[: sl.shape[0], : sl.shape[1]]
    q = np.stack([yy.ravel(), xx.ravel()], 1).astype(float)
    inside = np.all(q @ hull.equations[:, :2].T + hull.equations[:, 2] <= 1e-9, axis=1)
    inside_px = inside.reshape(sl.shape)
    d, _ = cKDTree(q[inside]).query(q)
    return (d <= tol).reshape(sl.shape) | inside_px


def my_score(p: np.ndarray, target: np.ndarray, centre: np.ndarray | None, valid: np.ndarray | None,
             skel=my_thin, partial: bool = False) -> dict[str, float]:
    p, target = p.astype(bool), target.astype(bool)
    if valid is not None:
        p, target = p & valid, target & valid
        centre = None if centre is None else centre & valid
    n = float(valid.sum()) if valid is not None else float(p.size)
    sp = skel(p) if p.any() else np.zeros(p.shape, bool)
    sl = centre.astype(bool) if centre is not None else (skel(target) if target.any() else np.zeros(p.shape, bool))
    out = {"dice": my_dice(p, target), "pred_fraction": p.sum() / n, "label_fraction": target.sum() / n}
    out["cldice"], out["cl_tprec"], out["cl_tsens"] = my_cldice(p, target, sp, sl)
    out["cl_precision"], out["cl_recall"], out["cl_f1"] = my_cl_detection(sp, sl, 3.0)
    out["cl_precision_t1"], out["cl_recall_t1"], out["cl_f1_t1"] = my_cl_detection(sp, sl, 1.0)
    if centre is not None:
        out["dice_rose_tol"] = my_rose_dice(p, centre.astype(bool))
    if partial and sl.any() and sp.any():
        zone = my_zone(sl, 3.0)
        a, b = _coords(sp & zone), _coords(sl)
        zp = float((cKDTree(b).query(a)[0] <= 3.0).mean()) if len(a) else 0.0
        rec = out["cl_recall"]
        out["zone_cl_precision"] = zp
        out["zone_cl_f1"] = 2 * zp * rec / (zp + rec) if zp + rec > 0 else 0.0
        out["zone_fraction"] = float(zone.mean())
        out["zone_pred_fraction"] = float((p & zone).sum() / max(zone.sum(), 1))
    return {k: float(v) for k, v in out.items()}


# ---------------------------------------------------------------- hand-made cases


def hline(shape: tuple[int, int], row: int, c0: int, c1: int, half: int = 0) -> np.ndarray:
    m = np.zeros(shape, bool)
    m[row - half : row + half + 1, c0:c1] = True
    return m


def cases() -> None:
    shape = (64, 96)
    say("\n== 1. Lines shifted across their direction (label: three lines, one pixel wide, 80 px long)")
    rows = (12, 32, 52)
    label = np.zeros(shape, bool)
    for r in rows:
        label |= hline(shape, r, 8, 88)
    for shift in range(0, 6):
        pred = np.zeros(shape, bool)
        for r in rows:
            pred |= hline(shape, r + shift, 8, 88)
        s = metrics.score(pred, label)
        check(f"shift {shift}: Dice", s["dice"], 1.0 if shift == 0 else 0.0)
        check(f"shift {shift}: clDice", s["cldice"], 1.0 if shift == 0 else 0.0)
        check(f"shift {shift}: cl-F1@3", s["cl_f1"], 1.0 if shift <= 3 else 0.0)
        check(f"shift {shift}: cl-F1@1", s["cl_f1_t1"], 1.0 if shift <= 1 else 0.0)
        check(f"shift {shift}: ROSE-code Dice with the line as centre", metrics.dice_rose_tolerance(pred, label),
              1.0 if shift == 0 else (2 / 3 if shift == 1 else 0.0))

    say("\n== 2. Strokes three pixels wide, shifted (pixel label; the skeleton is the middle row)")
    label3 = np.zeros(shape, bool)
    for r in rows:
        label3 |= hline(shape, r, 8, 88, half=1)
    for shift, dice_known, cld_known in ((1, 2 * 2 / 6, 1.0), (2, 2 * 1 / 6, 0.0), (3, 0.0, 0.0)):
        pred = np.zeros(shape, bool)
        for r in rows:
            pred |= hline(shape, r + shift, 8, 88, half=1)
        s = metrics.score(pred, label3)
        check(f"3 px strokes, shift {shift}: Dice", s["dice"], dice_known)
        # scikit-image's skeleton of a 3 x 80 bar is 78 pixels of the middle row plus ONE end pixel off
        # it (first run of this script: 237 pixels for three bars, 234 on the middle rows), so with a
        # shift of one pixel 1 skeleton pixel in 79 leaves the label: tolerance 0.01 on the ideal value
        check(f"3 px strokes, shift {shift}: clDice (ideal value; one end pixel of 79 may leave)", s["cldice"], cld_known, 0.01)
        check(f"3 px strokes, shift {shift}: cl-F1@3", s["cl_f1"], 1.0)
    sk = metrics.skeleton(label3)
    check("skeleton of three 3 x 80 bars lies on the middle rows but for one end pixel each", float(sk[list(rows)].sum()), float(sk.sum()) - 3.0)

    say("\n== 3. A missing branch (trunk 60 px at row 30, branch 20 px downwards from column 40)")
    shp = (64, 80)
    trunk = hline(shp, 30, 10, 70)
    branch = np.zeros(shp, bool)
    branch[31:51, 40] = True
    centre = trunk | branch
    target = centre.copy()  # label and its centre line are the same one-pixel tree
    s = metrics.score(trunk, target, centre=centre)
    check("missing branch: cl-prec@3", s["cl_precision"], 1.0)
    check("missing branch: cl-rec@3 = (60 + 3) / 80", s["cl_recall"], 63 / 80)
    check("missing branch: cl-rec@1 = (60 + 1) / 80", s["cl_recall_t1"], 61 / 80)
    check("missing branch: cl-F1@3", s["cl_f1"], 2 * (63 / 80) / (1 + 63 / 80))
    check("missing branch: clDice T_prec", s["cl_tprec"], 1.0)
    check("missing branch: clDice T_sens = 60 / 80", s["cl_tsens"], 60 / 80)
    check("missing branch: clDice", s["cldice"], 2 * 0.75 / 1.75)
    check("missing branch: Dice = 2 * 60 / (60 + 80)", s["dice"], 120 / 140)
    check("missing branch: ROSE-code Dice = 2*60 / (2*60 + 0 + 20)", s["dice_rose_tol"], 120 / 140)
    s = metrics.score(target, trunk, centre=trunk)  # the other way round: an extra branch
    check("extra branch: cl-rec@3", s["cl_recall"], 1.0)
    check("extra branch: cl-prec@3 = 63 / 80", s["cl_precision"], 63 / 80)
    check("extra branch: clDice T_prec = 60 / 80", s["cl_tprec"], 60 / 80)
    check("extra branch: clDice T_sens", s["cl_tsens"], 1.0)
    # ROSE code: the label (trunk) dilated by the cross takes in the first branch pixel (row 31)
    check("extra branch: ROSE-code Dice = 2*61 / (2*61 + 19 + 0)", s["dice_rose_tol"], 122 / 141)

    say("\n== 4. A thickened vessel (label: line of 80 px with a 3 px stroke as mask; prediction 7 px wide)")
    centre = hline(shape, 32, 8, 88)
    target = hline(shape, 32, 8, 88, half=1)
    pred = hline(shape, 32, 8, 88, half=3)
    s = metrics.score(pred, target, centre=centre)
    check("thickened: Dice = 2 * 3 / (7 + 3)", s["dice"], 0.6)
    check("thickened: cl-rec@3", s["cl_recall"], 1.0)
    check("thickened: cl-prec@3", s["cl_precision"], 1.0)
    check("thickened: clDice T_sens", s["cl_tsens"], 1.0)
    check("thickened: predicted fraction", s["pred_fraction"], 7 * 80 / (64 * 96))
    check("thickened: labelled fraction", s["label_fraction"], 3 * 80 / (64 * 96))
    check("thickened: ROSE-code Dice = 2*240 / (2*240 + 320 + 0)", s["dice_rose_tol"], 480 / 800)
    sk = metrics.skeleton(pred)
    say(f"     skeleton of the 7 x 80 bar: {int(sk.sum())} pixels, {int(sk[32].sum())} of them on the middle row "
        f"(clDice T_prec {s['cl_tprec']:.4f}: the skeleton's end pixels leave the 3 px label where it forks, if it does)")
    check("thickened: clDice T_prec (all skeleton pixels on the middle row)", s["cl_tprec"], float(sk[31:34].sum() / sk.sum()))

    say("\n== 5. Empty prediction, empty label")
    e = np.zeros(shape, bool)
    s = metrics.score(e, label)
    for k in ("dice", "cldice", "cl_f1", "cl_precision", "cl_recall", "cl_f1_t1"):
        check(f"empty prediction, label not empty: {k}", s[k], 0.0)
    check("empty prediction: predicted fraction", s["pred_fraction"], 0.0)
    s = metrics.score(label, e)
    for k in ("dice", "cldice", "cl_f1", "cl_precision", "cl_recall"):
        check(f"prediction not empty, empty label: {k}", s[k], 0.0)
    s = metrics.score(e, e)
    for k in ("dice", "cldice", "cl_f1"):
        check(f"both empty: {k}", s[k], 1.0)
    check("empty prediction: ROSE-code Dice", metrics.dice_rose_tolerance(e, label), 0.0)
    s = metrics.score(e, target, centre=centre, partial_label=True)
    check("empty prediction with a partial label: zone cl-F1", s["zone_cl_f1"], 0.0)

    say("\n== 6. Pixels that do not count (valid mask)")
    valid = np.ones(shape, bool)
    valid[:20] = False
    pred = label.copy()
    pred[12] = False  # misses the line at row 12, which is outside valid
    pred[5, 10:50] = True  # and marks something else there
    s = metrics.score(pred, label, valid=valid)
    check("valid: Dice ignores rows 0-19", s["dice"], 1.0)
    check("valid: cl-F1@3 ignores rows 0-19", s["cl_f1"], 1.0)
    check("valid: fractions are over valid pixels", s["label_fraction"], 160 / (44 * 96))

    say("\n== 7. A label that covers a zone only (square ring of centre lines, 21 x 21 px)")
    shp = (80, 80)
    ring = np.zeros(shp, bool)
    ring[30, 30:51] = ring[50, 30:51] = True
    ring[30:51, 30] = ring[30:51, 50] = True  # 80 pixels
    # the prediction: the four sides without their corner pixels (4 x 19 straight pixels, which thinning
    # leaves as they are; with the corners in, thinning removes the four corner pixels), a line of 9 px in
    # the middle of the zone, 6 px or more from every side, and a line of 70 px far outside the zone
    pred = np.zeros(shp, bool)
    pred[30, 31:50] = pred[50, 31:50] = True
    pred[31:50, 30] = pred[31:50, 50] = True
    pred[40, 36:45] = True  # 9 px inside the zone: false in the zone
    pred[5, 5:75] = True  # 70 px far outside the zone: false over the whole image, ignored in the zone
    s = metrics.score(pred, ring, centre=ring, partial_label=True)
    check("zone: skeleton of the prediction is the prediction (155 px)", float(metrics.skeleton(pred).sum()), 155.0)
    check("zone: cl-rec@3", s["cl_recall"], 1.0)
    check("zone: cl-prec@3 over the image = 76 / 155", s["cl_precision"], 76 / 155)
    check("zone: cl-prec@3 in the zone = 76 / 85", s["zone_cl_precision"], 76 / 85)
    check("zone: cl-F1@3 in the zone", s["zone_cl_f1"], 2 * (76 / 85) / (1 + 76 / 85))
    # zone = hull (21 x 21 square) grown by 3 px in the Euclidean sense
    grown = sum(1 for y in range(80) for x in range(80)
                if max(30 - y, 0, y - 50) ** 2 + max(30 - x, 0, x - 50) ** 2 <= 9)
    check("zone: share of the image", s["zone_fraction"], grown / 6400)
    check("zone: predicted fraction in the zone", s["zone_pred_fraction"], 85 / grown)

    say("\n== 8. Precision and recall are not interchanged; scores are per image, not pooled")
    a = hline(shape, 20, 8, 88)
    b = a | hline(shape, 40, 8, 48)  # one more line of 40 px
    s = metrics.score(b, a)
    check("extra line: precision 80 / 120", s["cl_precision"], 80 / 120)
    check("extra line: recall 1", s["cl_recall"], 1.0)
    rows_ = [metrics.score(a, a), metrics.score(np.zeros(shape, bool), a)]
    check("summarise: mean over images of Dice 1 and 0", metrics.summarise(rows_)["dice"]["mean"], 0.5)
    check("summarise: standard deviation with n - 1", metrics.summarise(rows_)["dice"]["sd"], float(np.std([1.0, 0.0], ddof=1)))


# ---------------------------------------------------------------- against the independent implementation


def random_trees(rng: np.random.Generator, shape: tuple[int, int], n: int, width: int) -> tuple[np.ndarray, np.ndarray]:
    """Random polylines as a centre line (one pixel) and a stroke of the given width."""
    from scipy import ndimage as ndi

    centre = np.zeros(shape, bool)
    for _ in range(n):
        y, x = rng.uniform(5, shape[0] - 5), rng.uniform(5, shape[1] - 5)
        ang = rng.uniform(0, 2 * np.pi)
        for _ in range(int(rng.integers(20, 120))):
            ang += rng.normal(0, 0.25)
            y, x = y + np.sin(ang), x + np.cos(ang)
            if not (1 <= y < shape[0] - 1 and 1 <= x < shape[1] - 1):
                break
            centre[int(round(y)), int(round(x))] = True
    mask = centre if width <= 1 else ndi.binary_dilation(centre, iterations=width // 2)
    return centre, mask


def against_own() -> None:
    say("\n== 9. Random vessel drawings: the harness against the independent implementation")
    rng = np.random.default_rng(7)
    keys = ("dice", "cldice", "cl_tprec", "cl_tsens", "cl_precision", "cl_recall", "cl_f1", "cl_precision_t1", "cl_recall_t1", "cl_f1_t1",
            "pred_fraction", "label_fraction", "dice_rose_tol", "zone_cl_precision", "zone_cl_f1", "zone_fraction", "zone_pred_fraction")
    worst_same = {k: 0.0 for k in keys}
    worst_own = {k: 0.0 for k in keys}
    n_cases = 0
    for trial in range(60):
        shape = (int(rng.integers(60, 140)), int(rng.integers(60, 140)))
        c_l, m_l = random_trees(rng, shape, int(rng.integers(2, 14)), int(rng.choice([1, 3, 5])))
        # the prediction: the label's lines moved, some dropped, some added, another width
        shift = (int(rng.integers(-3, 4)), int(rng.integers(-3, 4)))
        c_p = np.roll(c_l, shift, (0, 1))
        c_p &= rng.random(shape) > 0.1
        extra, _ = random_trees(rng, shape, int(rng.integers(0, 5)), 1)
        from scipy import ndimage as ndi

        m_p = ndi.binary_dilation(c_p | extra, iterations=int(rng.integers(0, 3))) if rng.random() < 0.8 else (c_p | extra)
        valid = None
        if rng.random() < 0.3:
            valid = np.ones(shape, bool)
            valid[-20:, :15] = False
        use_centre = rng.random() < 0.5
        partial = use_centre and rng.random() < 0.5
        centre = c_l if use_centre else None
        theirs = metrics.score(m_p, m_l, centre, valid, partial_label=partial)
        same = my_score(m_p, m_l, centre, valid, skel=metrics.skeleton, partial=partial)
        own = my_score(m_p, m_l, centre, valid, skel=my_thin, partial=partial)
        n_cases += 1
        for k in keys:
            if k in theirs and k in same:
                worst_same[k] = max(worst_same[k], abs(theirs[k] - same[k]))
                worst_own[k] = max(worst_own[k], abs(theirs[k] - own[k]))
    say(f"     {n_cases} random cases; largest absolute difference per score")
    say("     score                 same skeleton   own thinning")
    for k in keys:
        say(f"     {k:20s}  {worst_same[k]:.2e}        {worst_own[k]:.4f}")
        if k not in ("zone_fraction", "zone_pred_fraction", "zone_cl_precision", "zone_cl_f1"):
            if worst_same[k] > 1e-12:
                FAILED.append(f"independent implementation, same skeleton: {k} differs by {worst_same[k]:.3g}")
    say("     (zone_*: the harness takes the hull of the pixel squares, the independent code the hull of the pixel centres; "
        "differences there are of that origin and are listed, not failed)")


# ---------------------------------------------------------------- real predictions


def real() -> None:
    import datasets
    import filters

    say("\n== 10. Filter predictions on the real test images: stored record, harness again, independent implementation")
    runs = HERE.parent / "runs"
    table = []
    for test in ("giarratano", "octa500_3m", "rose1_svc", "rose1_dvc"):
        info = datasets.INFO[test]
        samples = datasets.load(test, "test")
        for method in ("adaptive_threshold", "vesselness"):
            rec = json.loads((runs / f"filter__{test}__{method}.json").read_text())
            _, _, make_map = filters.METHODS[method]
            params = {k: (tuple(v) if isinstance(v, list) else v) for k, v in rec["params"].items()}
            stored = {r["sid"]: r for r in rec["per_image"]}
            d_stored: dict[str, float] = {}
            d_own: dict[str, float] = {}
            means_h: dict[str, list] = {}
            means_o: dict[str, list] = {}
            for s in samples:
                pred = filters.remove_small(make_map(filters._prep(s), **params) > rec["cut"], rec["min_size"])
                theirs = metrics.score(pred, s.target, s.centre, s.valid, partial_label=(test == "rose1_dvc"))
                own = my_score(pred, s.target, s.centre, s.valid, skel=my_thin, partial=(test == "rose1_dvc"))
                for k, v in theirs.items():
                    if k in stored[s.sid]:
                        d_stored[k] = max(d_stored.get(k, 0.0), abs(v - stored[s.sid][k]))
                    if k in own:
                        d_own[k] = max(d_own.get(k, 0.0), abs(v - own[k]))
                        means_h.setdefault(k, []).append(v)
                        means_o.setdefault(k, []).append(own[k])
            worst_stored = max(d_stored.values())
            say(f"     {test:11s} {method:18s} n={len(samples):2d}  stored record against the harness run again: largest difference {worst_stored:.2e}")
            if worst_stored > 1e-9:
                FAILED.append(f"filter row {test}/{method} is not reproduced from its stored parameters ({worst_stored:.3g})")
            for k in ("dice", "cldice", "cl_f1", "cl_f1_t1", "cl_recall", "cl_precision", "dice_rose_tol", "zone_cl_f1", "pred_fraction"):
                if k in means_h:
                    table.append((test, method, k, float(np.mean(means_h[k])), float(np.mean(means_o[k])), d_own[k]))
    say("     mean over the test images: harness / independent implementation with its own thinning (largest per-image difference)")
    for test, method, k, h, o, d in table:
        say(f"     {test:11s} {method:18s} {k:14s} {h:.4f} / {o:.4f}  ({d:.4f})")
    (HERE / "out" / "metrics_real.json").write_text(json.dumps([dict(zip(("test", "method", "score", "harness", "own", "max_abs_per_image"), t)) for t in table], indent=1))


if __name__ == "__main__":
    cases()
    against_own()
    if "--real" in sys.argv:
        real()
    say("")
    say(f"{len(FAILED)} FAILED: " + "; ".join(FAILED) if FAILED else "no check failed")
    (HERE / "out" / ("check_metrics_real.log" if "--real" in sys.argv else "check_metrics.log")).write_text("\n".join(LINES) + "\n")
    sys.exit(1 if FAILED else 0)
