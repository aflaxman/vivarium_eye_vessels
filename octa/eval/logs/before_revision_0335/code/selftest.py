"""Checks of the scores, the loaders and the layout reader on cases with known answers.

    python -I selftest.py

No training. Exits with status 1 and a message if a check fails.
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datasets  # noqa: E402
import filters  # noqa: E402
import metrics  # noqa: E402
import simset  # noqa: E402

FAILED = []


def check(name: str, ok: bool, detail: str = "") -> None:
    print(("ok   " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""))
    if not ok:
        FAILED.append(name)


def close(a: float, b: float, tol: float = 1e-9) -> bool:
    return abs(a - b) <= tol


def lines(shape=(64, 64), rows=(10, 30, 50), width=3) -> np.ndarray:
    m = np.zeros(shape, bool)
    for r in rows:
        m[r - width // 2 : r + width // 2 + 1, 4:-4] = True
    return m


def main() -> int:
    a = lines()
    s = metrics.score(a, a)
    check("identical masks score 1 everywhere", all(close(s[k], 1.0) for k in ("dice", "cldice", "cl_f1", "cl_precision", "cl_recall")))
    check("fractions of identical masks agree", close(s["pred_fraction"], s["label_fraction"]) and close(s["label_fraction"], a.mean()))

    e = np.zeros_like(a)
    s = metrics.score(e, a)
    check("empty prediction scores 0", all(close(s[k], 0.0) for k in ("dice", "cldice", "cl_f1")))
    s = metrics.score(e, e)
    check("empty against empty scores 1", all(close(s[k], 1.0) for k in ("dice", "cldice", "cl_f1")))

    # two disjoint halves: Dice by hand
    p = np.zeros((10, 10), bool)
    q = np.zeros((10, 10), bool)
    p[:, :6] = True
    q[:, 4:] = True
    check("dice of two overlapping blocks", close(metrics.dice(p, q), 2 * 20 / (60 + 60)))

    # a line shifted by 2 px: within the tolerance of 3, outside a tolerance of 1
    b = lines(rows=(12, 32, 52), width=1)
    c = lines(rows=(10, 30, 50), width=1)
    s3 = metrics.centreline_detection(b, c, tolerance=3.0)
    s1 = metrics.centreline_detection(b, c, tolerance=1.0)
    check("shift of 2 px is a hit at tolerance 3", close(s3["cl_f1"], 1.0))
    check("shift of 2 px is a miss at tolerance 1", close(s1["cl_f1"], 0.0))
    check("pixel Dice of shifted 1 px lines is 0", close(metrics.dice(b, c), 0.0))

    # tolerance works in both directions: one extra far line lowers precision only, one missing lowers recall only
    extra = lines(rows=(10, 30, 50, 20), width=1)
    s = metrics.centreline_detection(extra, c, tolerance=3.0)
    check("extra far line: recall 1, precision 3/4", close(s["cl_recall"], 1.0) and close(s["cl_precision"], 0.75))
    s = metrics.centreline_detection(c, extra, tolerance=3.0)
    check("missing line: precision 1, recall 3/4", close(s["cl_precision"], 1.0) and close(s["cl_recall"], 0.75))

    # width does not enter the centre-line scores but does enter Dice
    thick = lines(width=5)
    thin = lines(width=1)
    s = metrics.score(thick, thin)
    check("thicker prediction: centre-line F1 stays 1", close(s["cl_f1"], 1.0), f"cl_f1 {s['cl_f1']:.3f}")
    check("thicker prediction: Dice falls to 2*1/(5+1)", close(s["dice"], 2 * 1 / 6, 1e-6), f"dice {s['dice']:.4f}")
    # the skeleton of a thick bar forks towards its corners, so a few of its pixels leave the thin label
    check("thicker prediction: clDice stays near 1", s["cldice"] > 0.95, f"cldice {s['cldice']:.3f}")

    # clDice: prediction that misses one of three vessels: T_prec 1, T_sens 2/3
    two = lines(rows=(10, 30))
    s = metrics.score(two, a)
    check("clDice with one of three vessels missed", close(s["cl_tprec"], 1.0) and close(s["cl_tsens"], 2 / 3, 1e-6),
          f"tprec {s['cl_tprec']:.3f} tsens {s['cl_tsens']:.3f}")

    # hand-drawn centre lines are used as the label skeleton when given
    s = metrics.score(thick, ndi.binary_dilation(thin, structure=np.ones((3, 3), bool)), centre=thin)
    check("given centre lines are used", close(s["cl_recall"], 1.0) and "dice_rose_tol" in s)
    # ROSE-code Dice: a prediction exactly on the 3 x 3-cross dilation of the centre line scores 1
    dil = ndi.binary_dilation(thin, structure=metrics.CROSS)
    check("ROSE-code Dice of the dilated label is 1", close(metrics.dice_rose_tolerance(dil, thin), 1.0))
    check("ROSE-code Dice counts far pixels as false", metrics.dice_rose_tolerance(thick, thin) < 1.0)

    # valid mask removes pixels from both sides
    valid = np.ones_like(a)
    valid[:20] = False
    s = metrics.score(a, lines(rows=(30, 50)), valid=valid)
    check("valid mask: disagreement outside it does not count", close(s["dice"], 1.0))

    # labelled zone: far predictions outside the zone do not lower the zone precision
    ring = np.zeros((80, 80), bool)
    ring[30, 30:50] = ring[50, 30:50] = ring[30:51, 30] = ring[30:51, 49] = True
    pred = ring.copy()
    pred[5, 5:75] = True
    s = metrics.score(ndi.binary_dilation(pred), ndi.binary_dilation(ring), centre=ring, partial_label=True)
    check("zone precision ignores predictions far from the labelled zone", s["zone_cl_precision"] > 0.99 and s["cl_precision"] < 0.9,
          f"zone {s['zone_cl_precision']:.3f} whole {s['cl_precision']:.3f}")

    # filters find a bright line
    img = np.random.default_rng(0).normal(0.2, 0.03, (64, 64)).astype(np.float32)
    img[lines(width=3)] += 0.5
    v = filters.vesselness_map(img, (1.0, 2.0), 0.5, 0.5)
    check("vesselness is high on bright lines and low off them", v[lines(width=1)].mean() > 10 * v[~lines(width=7)].mean())
    d = filters.adaptive_map(img, 0.5, 8.0)
    check("adaptive map is positive on bright lines", d[lines(width=1)].mean() > 1.0 and d[~lines(width=7)].mean() < 0.0)
    check("remove_small drops a 2 px speck", not filters.remove_small(np.pad(np.ones((1, 2), bool), 5), 3).any())

    # loaders: splits are disjoint, groups do not straddle parts, few-label draws are stable
    for name, split in datasets.SPLITS.items():
        if name.startswith("rose1"):
            continue  # train and test folders number their own subjects
        parts = [set(split[p]) for p in ("train", "val", "test")]
        check(f"{name}: parts are disjoint", not (parts[0] & parts[1] or parts[0] & parts[2] or parts[1] & parts[2]))
    scan_of = {i: n for n, g in enumerate(datasets.GIARRATANO_SCANS) for i in g}
    check("giarratano: all 55 regions are in exactly one scan", sorted(scan_of) == list(range(1, 56)))
    sides = {p: {scan_of[int(i)] for i in datasets.SPLITS["giarratano"][p]} for p in ("train", "val", "test")}
    check("giarratano: no scan is in two parts", not (sides["train"] & sides["val"] or sides["train"] & sides["test"] or sides["val"] & sides["test"]))
    check("few-label draws are reproducible", datasets.few_label_draw("octa500_3m", 5, 1) == datasets.few_label_draw("octa500_3m", 5, 1))
    check("few-label draws differ between draws", datasets.few_label_draw("octa500_3m", 5, 1) != datasets.few_label_draw("octa500_3m", 5, 2))
    g = datasets.load("giarratano", "test")
    check("giarratano test: 25 regions of 91 x 91", len(g) == 25 and g[0].image.shape == (91, 91) and g[0].target.dtype == bool)

    # layout reader: a set at twice the pixel size is resampled; a faulty set is refused with a reason
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "set"
        for sub in ("images", "labels/all", "labels/thin"):
            (root / sub).mkdir(parents=True)
        rng = np.random.default_rng(1)
        for i in range(10):
            m = lines((96, 96), rows=(20, 48, 76), width=5)
            im = (rng.normal(60, 10, m.shape) + 120 * m).clip(0, 255).astype(np.uint8)
            Image.fromarray(im).save(root / "images" / f"s{i:02d}.png")
            Image.fromarray(m.astype(np.uint8) * 255).save(root / "labels/all" / f"s{i:02d}.png")
            Image.fromarray(lines((96, 96), rows=(20, 48, 76), width=1).astype(np.uint8) * 255).save(root / "labels/thin" / f"s{i:02d}.png")
        meta = {"layout": simset.LAYOUT, "name": "toy", "pixel_size_um": datasets.PIXEL_3MM_304 / 2, "device": "generic", "slab": "svc",
                "labels": {"all": "toy", "thin": "toy"}}
        (root / "meta.json").write_text(json.dumps(meta))
        got = simset.check(root)
        check("layout: policies found", got["policies"] == ["all", "thin"], str(got["policies"]))
        ss, warn = simset.load(root, datasets.INFO["giarratano"], "train")
        check("layout: nine training samples, resampled to half size", len(ss) == 9 and ss[0].image.shape == (48, 48), str(ss[0].image.shape))
        check("layout: warnings name pixel size and device", any("pixel size" in w for w in warn) and any("device" in w for w in warn))
        check("layout: resampled mask keeps its fraction", abs(ss[0].target.mean() - lines((96, 96), rows=(20, 48, 76), width=5).mean()) < 0.03)
        tt, _ = simset.load(root, datasets.INFO["rose1_dvc"], "val")
        check("layout: centre lines survive resampling as thin lines", tt[0].centre.sum() > 0 and tt[0].centre.sum() <= 3 * 48)
        try:
            simset.load(root, datasets.INFO["octa500_3m"], "train")
            check("layout: missing label policy is refused", False)
        except simset.LayoutError as exc:
            check("layout: missing label policy is refused", "large" in str(exc))
        (root / "labels/all/s03.png").unlink()
        try:
            simset.check(root)
            check("layout: missing label file is refused", False)
        except simset.LayoutError as exc:
            check("layout: missing label file is refused", "s03" in str(exc))
        meta.pop("pixel_size_um")
        (root / "meta.json").write_text(json.dumps(meta))
        try:
            simset.check(root)
            check("layout: missing pixel size is refused", False)
        except simset.LayoutError as exc:
            check("layout: missing pixel size is refused", "pixel_size_um" in str(exc))

    print(f"{len(FAILED)} failed" if FAILED else "all checks passed")
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
