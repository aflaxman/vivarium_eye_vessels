"""Audit: are the filter rows the best the filters can do on the TRAINING images?

The harness's search (filters._search) takes the parameters and the cut with the best training
score WITHOUT removal of small components and only then tries the smallest component size.
explain_filters.py showed a combination inside the harness's own grid that scores higher on the
training images once small components are removed. Here the same grid is searched jointly:
every combination of parameters, cut and smallest size, by the mean training Dice; the test
images are then scored once with the winner. Same maps, same training images, same score.

    python -I filters_joint_search.py [giarratano rose1_svc octa500_3m]
"""
from __future__ import annotations

import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "code"))
import datasets  # noqa: E402
import filters  # noqa: E402
import metrics  # noqa: E402

EIGHT = np.ones((3, 3), bool)
# With AUDIT_WIDE_MIN_SIZES=1 the grid of the smallest component is carried on beyond the harness's
# largest value (40 px), because the joint search ended at that edge on OCTA-500 and ROSE-1.
WIDE = __import__("os").environ.get("AUDIT_WIDE_MIN_SIZES") == "1"
if WIDE:
    filters.MIN_SIZES = (0, 3, 6, 10, 20, 40, 80, 160, 320)
out_path = HERE / "out" / ("filters_joint_search_wide.json" if WIDE else "filters_joint_search.json")
out = json.loads(out_path.read_text()) if out_path.exists() else {}


def dice_counts(mask: np.ndarray, target: np.ndarray) -> float:
    return 2.0 * np.count_nonzero(mask & target) / max(np.count_nonzero(mask) + np.count_nonzero(target), 1)


for test in sys.argv[1:] or ["giarratano", "rose1_svc", "octa500_3m"]:
    info = datasets.INFO[test]
    train = datasets.load(test, "train")
    if len(train) > 30:
        train = [train[i] for i in np.linspace(0, len(train) - 1, 30).round().astype(int)]
    tst = datasets.load(test, "test")
    images = [filters._prep(s) for s in train]
    targets = [s.target if s.valid is None else s.target & s.valid for s in train]
    valids = [s.valid for s in train]
    for method in ("adaptive_threshold", "vesselness"):
        key = f"{test}/{method}"
        if key in out:
            continue
        grid, cuts, make_map = filters.METHODS[method]
        t0 = time.perf_counter()
        best = (-1.0, None)
        keys = list(grid)
        for combo in itertools.product(*(grid[k] for k in keys)):
            params = dict(zip(keys, combo))
            maps = [make_map(im, **params) for im in images]
            for cut in cuts:
                scores = np.zeros(len(filters.MIN_SIZES))
                for m, tgt, valid in zip(maps, targets, valids):
                    mask = m > cut
                    if valid is not None:
                        mask = mask & valid
                    lab, n = ndi.label(mask, structure=EIGHT)
                    sizes = np.bincount(lab.ravel()) if n else np.zeros(1, int)
                    for j, ms in enumerate(filters.MIN_SIZES):
                        if ms <= 0 or n == 0:
                            mm = mask
                        else:
                            keep = sizes >= ms
                            keep[0] = False
                            mm = keep[lab]
                        scores[j] += dice_counts(mm, tgt)
                scores /= len(maps)
                j = int(np.argmax(scores))
                if scores[j] > best[0]:
                    best = (float(scores[j]), {"params": params, "cut": cut, "min_size": filters.MIN_SIZES[j]})
        got = best[1]
        rows = [metrics.score(filters.remove_small(make_map(filters._prep(s), **got["params"]) > got["cut"], got["min_size"]), s.target, s.centre, s.valid) for s in tst]
        rec = json.loads((HERE.parent / "runs" / f"filter__{test}__{method}.json").read_text())
        old = {r["sid"]: r["dice"] for r in rec["per_image"]}
        new = [r["dice"] for r in rows]
        d = np.array(new) - np.array([old[s.sid] for s in tst])
        out[key] = {
            "joint": {"params": {k: (list(v) if isinstance(v, tuple) else v) for k, v in got["params"].items()}, "cut": got["cut"], "min_size": got["min_size"],
                      "train_score": best[0], "test_dice": float(np.mean(new)), "test_cldice": float(np.mean([r["cldice"] for r in rows])),
                      "test_pred_fraction": float(np.mean([r["pred_fraction"] for r in rows]))},
            "harness": {"params": rec["params"], "cut": rec["cut"], "min_size": rec["min_size"], "train_score": rec["train_score"],
                        "test_dice": rec["summary"]["dice"]["mean"], "test_cldice": rec["summary"]["cldice"]["mean"]},
            "test_dice_difference": {"mean": float(d.mean()), "sd": float(d.std(ddof=1)), "joint_better_on": int((d > 0).sum()), "n": len(d)},
            "search_time_s": time.perf_counter() - t0,
        }
        out_path.write_text(json.dumps(out, indent=1))
        o = out[key]
        print(f"{key:30s} training Dice {o['harness']['train_score']:.4f} -> {o['joint']['train_score']:.4f}; test Dice {o['harness']['test_dice']:.4f} -> {o['joint']['test_dice']:.4f} "
              f"({o['test_dice_difference']['mean']:+.4f}, better on {o['test_dice_difference']['joint_better_on']} of {len(d)}); clDice {o['harness']['test_cldice']:.3f} -> {o['joint']['test_cldice']:.3f}; "
              f"joint: {o['joint']['params']} cut {o['joint']['cut']} min {o['joint']['min_size']}  [{o['search_time_s']:.0f} s]", flush=True)
