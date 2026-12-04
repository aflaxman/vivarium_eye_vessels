"""Step 4, the deep row: is the 23 points between the two instruments on ROSE-1 deep a matter of the threshold?

    python -I v6b_deep.py

The record of units_export_dvc has its threshold at the top of the harness's grid (0.95). Here the two networks
(and, for the scale, the bar's two) are scored on the 30 development images of ROSE-1 deep at the thresholds of the
grid AND beyond it (0.96 to 0.9999), and at the thresholds at which each marks what the other marks and what the
graders' grown lines mark. Own scores (vlib). No training, no test part; ROSE images are read, numbers are written.
Output: out/v6b_deep.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vlib  # noqa: E402

BEYOND = [0.96, 0.97, 0.98, 0.99, 0.995, 0.998, 0.999, 0.9995, 0.9999]
NETS = ["pilot_units_export_dvc", "pilot_units_physics_dvc", "kreitner", "nullcurves"]
KEYS = ["cl_f1", "cl_precision", "cl_recall", "cl_recall_t1", "zone_cl_f1", "pred_fraction", "zone_pred_fraction", "dice_rose_tol"]


def at(probs: list[np.ndarray], dev: list[vlib.S], thr: float) -> dict:
    rows = [vlib.scores(p >= thr, s, deep=True) for p, s in zip(probs, dev)]
    out = {k: float(np.mean([r[k] for r in rows])) for k in KEYS}
    out["cl_f1_validation_part"] = float(np.mean([r["cl_f1"] for r, s in zip(rows, dev) if s.part == "val"]))
    out["cl_f1_min"], out["cl_f1_max"] = float(min(r["cl_f1"] for r in rows)), float(max(r["cl_f1"] for r in rows))
    out["threshold"] = thr
    out["per_image_cl_f1"] = [r["cl_f1"] for r in rows]
    return out


def fraction(probs: list[np.ndarray], dev: list[vlib.S], thr: float) -> float:
    return float(np.mean([np.count_nonzero((p >= thr) & s.valid) / np.count_nonzero(s.valid) for p, s in zip(probs, dev)]))


def threshold_for(probs: list[np.ndarray], dev: list[vlib.S], target: float) -> float:
    """The threshold at which the mean marked fraction is `target` (bisection in logits)."""
    lo, hi = -25.0, 25.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if fraction(probs, dev, float(1.0 / (1.0 + np.exp(-mid)))) > target:
            lo = mid
        else:
            hi = mid
    return float(1.0 / (1.0 + np.exp(-0.5 * (lo + hi))))


def main() -> int:
    dev = vlib.real_dev("rose1_dvc")
    label_fraction = float(np.mean([np.count_nonzero(s.target & s.valid) / np.count_nonzero(s.valid) for s in dev]))
    doc: dict = {"label_fraction_grown": label_fraction, "nets": {}}
    probs = {}
    for tag in NETS:
        rec = json.loads((vlib.RUNS_DEV / f"dev__sim__{tag}__rose1_dvc__unet__s0.json").read_text())
        model = vlib.net(vlib.WEIGHTS / f"{tag}__rose1_dvc__unet__s0.pt")
        probs[tag] = [vlib.probability(model, s) for s in dev]
        sweep = [at(probs[tag], dev, t) for t in vlib.GRID + BEYOND]
        best = max(sweep, key=lambda r: r["cl_f1"])
        own = at(probs[tag], dev, rec["threshold"])
        doc["nets"][tag] = {"threshold_of_the_record": rec["threshold"], "select_score_on_its_own_validation_pictures": rec["select_score"], "loss_last": rec["loss_last"],
                            "at_its_threshold": own, "sweep": [{k: v for k, v in r.items() if k != "per_image_cl_f1"} for r in sweep],
                            "best_of_all_thresholds_tried": {k: v for k, v in best.items() if k != "per_image_cl_f1"},
                            "best_of_the_grid": {k: v for k, v in max(sweep[:len(vlib.GRID)], key=lambda r: r["cl_f1"]).items() if k != "per_image_cl_f1"}}
        print(f"{tag}: at its threshold {rec['threshold']}: cl-F1@3 {own['cl_f1']:.3f} (images {own['cl_f1_min']:.2f} to {own['cl_f1_max']:.2f}), marks {own['pred_fraction']:.3f}, "
              f"in zone {own['zone_pred_fraction']:.3f}; best of the grid {doc['nets'][tag]['best_of_the_grid']['cl_f1']:.3f} at {doc['nets'][tag]['best_of_the_grid']['threshold']}; "
              f"best of all tried {best['cl_f1']:.3f} at {best['threshold']} (marks {best['pred_fraction']:.3f})", flush=True)
        for r in sweep:
            if r["threshold"] >= 0.9 or tag.startswith("pilot_units_physics") and r["threshold"] >= 0.5:
                print(f"      {r['threshold']:<7} cl-F1@3 {r['cl_f1']:.3f}  prec {r['cl_precision']:.3f}  rec {r['cl_recall']:.3f}  rec@1 {r['cl_recall_t1']:.3f}  marks {r['pred_fraction']:.3f}  in zone {r['zone_pred_fraction']:.3f}")
    a, b = "pilot_units_export_dvc", "pilot_units_physics_dvc"
    fa, fb = doc["nets"][a]["at_its_threshold"]["pred_fraction"], doc["nets"][b]["at_its_threshold"]["pred_fraction"]
    matched = {}
    for what, ta, tb in (("row (each at its own threshold)", doc["nets"][a]["threshold_of_the_record"], doc["nets"][b]["threshold_of_the_record"]),
                         ("thin volume moved to the picture plane's marked fraction", doc["nets"][a]["threshold_of_the_record"], threshold_for(probs[b], dev, fa)),
                         ("picture plane moved to the thin volume's marked fraction", threshold_for(probs[a], dev, fb), doc["nets"][b]["threshold_of_the_record"]),
                         ("both at the fraction of the graders' grown lines", threshold_for(probs[a], dev, label_fraction), threshold_for(probs[b], dev, label_fraction))):
        ra, rb = at(probs[a], dev, ta), at(probs[b], dev, tb)
        d = np.array(ra["per_image_cl_f1"]) - np.array(rb["per_image_cl_f1"])
        matched[what] = {"threshold_a": ta, "threshold_b": tb, "a": ra["cl_f1"], "b": rb["cl_f1"], "difference": float(d.mean()), "sd": float(d.std(ddof=1)), "a_better_on": int((d > 0).sum()),
                         "fraction_a": ra["pred_fraction"], "fraction_b": rb["pred_fraction"], "recall_1px": [ra["cl_recall_t1"], rb["cl_recall_t1"]], "in_zone": [ra["zone_pred_fraction"], rb["zone_pred_fraction"]]}
        print(f"{what}: picture plane {ra['cl_f1']:.3f} at {ta:.4f} (marks {ra['pred_fraction']:.3f}) minus thin volume {rb['cl_f1']:.3f} at {tb:.4f} (marks {rb['pred_fraction']:.3f}) = "
              f"{d.mean():+.3f} +- {d.std(ddof=1):.3f} (better on {int((d > 0).sum())} of {len(d)})")
    best_a, best_b = doc["nets"][a]["best_of_all_thresholds_tried"], doc["nets"][b]["best_of_all_thresholds_tried"]
    print(f"each at the best threshold tried: picture plane {best_a['cl_f1']:.3f} at {best_a['threshold']}, thin volume {best_b['cl_f1']:.3f} at {best_b['threshold']}: {best_a['cl_f1'] - best_b['cl_f1']:+.3f}")
    doc["pair"] = matched
    (vlib.OUT / "v6b_deep.json").write_text(json.dumps(doc, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
