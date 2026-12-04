"""Reads the probes of the eighteen trainings of one cell (k = 1 at 0.0003; k = 5 at 0.002) (verify/probe/*.json): the difference between the draws
under other choices of the threshold. No PyTorch. A description of the checker's; no word is formed.

    python -I -B v_probe_read.py [VARIANT K]  ->  verify/work/v_probe_read_<VARIANT>_k<K>.json   (default: slow 1)
"""
from __future__ import annotations

import itertools
import json
import math
import statistics as st
import sys
from pathlib import Path

import numpy as np
from scipy import stats

VERIFY = Path(__file__).resolve().parent.parent
PROBE = VERIFY / "probe"
U, N = ["U_s0", "U_s1", "U_s2"], ["null_s0", "null_s1", "null_s2"]
V, K = (sys.argv[1], int(sys.argv[2])) if len(sys.argv) > 2 else ("slow", 1)


def main() -> int:
    p = {}
    for i in U + N:
        for d in range(3):
            f = PROBE / f"draws__{V}__octa500_3m__unet__k{K}__d{d}__{i}.json"
            if f.exists():
                p[(i, d)] = json.loads(f.read_text())
    print(f"{len(p)} of 18 probes")
    if len(p) < 18:
        return 1
    thr = p[("U_s0", 0)]["scored"]["thresholds"]
    curve = {key: np.array([r["dice"] for r in x["scored"]["per_image"]]).mean(0) for key, x in p.items()}  # mean over the ten validation images, per threshold
    sel = {key: np.array([r["dice"] for r in x["select"]["per_image"]]).mean(0) for key, x in p.items()}
    free = {name: {key: float(np.mean([r[name] for r in x["scored"]["per_image"]])) for key, x in p.items()} for name in ("average_precision", "soft_dice", "bce", "mean_output")}

    def policy(score: dict) -> dict:
        d_by_draw = [float(np.mean([score[(i, d)] for i in N]) - np.mean([score[(i, d)] for i in U])) for d in range(3)]
        ptm = {i: float(np.mean([score[(i, d)] for d in range(3)])) for i in U + N}
        within = {f"{a} minus {b}": ptm[a] - ptm[b] for g in (U, N) for a, b in itertools.combinations(g, 2)}
        a, b = [ptm[i] for i in N], [ptm[i] for i in U]
        pooled = (st.variance(a) + st.variance(b)) / 2
        return {"D": float(np.mean(d_by_draw)), "D_by_draw": d_by_draw, "W": max(abs(x) for x in within.values()), "sd_between_trainings": math.sqrt(pooled),
                "p_pooled": float(stats.ttest_ind(a, b, equal_var=True).pvalue), "per_training": ptm, "U_mean": float(np.mean(b)), "null_mean": float(np.mean(a))}

    out: dict = {"policies": {}}
    rec_thr = {key: x["record_threshold"] for key, x in p.items()}
    out["policies"]["as the records: the threshold from the one trained image (harness rule)"] = policy({key: float(curve[key][thr.index(rec_thr[key])]) for key in p})
    for t in (0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6):
        out["policies"][f"one threshold for every run: {t}"] = policy({key: float(curve[key][thr.index(t)]) for key in p})
    out["policies"]["each run at its best threshold on the ten validation images (no rule could use it)"] = policy({key: float(curve[key].max()) for key in p})
    # one threshold per (draw of the labelled images): the best for the mean of the six runs of that draw
    common = {d: thr[int(np.argmax(np.mean([curve[(i, d)] for i in U + N], axis=0)))] for d in range(3)}
    out["policies"]["one threshold per draw of the labelled image, the best for the six runs together"] = policy({key: float(curve[key][thr.index(common[key[1]])]) for key in p})
    out["common_threshold_per_draw"] = common
    # the trained image's own best threshold without the pull to 0.5 (the plain best on the fine grid)
    out["policies"]["the plain best threshold on the trained image, fine grid, no pull to 0.5"] = policy({key: float(curve[key][int(np.argmax(sel[key]))]) for key in p})
    for name in ("average_precision", "soft_dice", "bce"):
        out["policies"][f"no threshold: {name}"] = policy(free[name])
    for name, x in out["policies"].items():
        print(f"{name:88s} U {x['U_mean']:.4f} null {x['null_mean']:.4f}  D {x['D']:+.4f} ({', '.join(f'{v:+.4f}' for v in x['D_by_draw'])})  W {x['W']:.4f}  SD between trainings {x['sd_between_trainings']:.4f}  p {x['p_pooled']:.2f}")
    # what each run loses to its threshold
    rows = []
    for key in sorted(p):
        best_i = int(np.argmax(curve[key]))
        at = float(curve[key][thr.index(rec_thr[key])])
        flat = [t for t, s in zip(thr, sel[key]) if s >= sel[key].max() - 0.002]
        rows.append({"start": key[0], "draw": key[1], "threshold": rec_thr[key], "dice": at, "best_threshold": thr[best_i], "best_dice": float(curve[key][best_i]), "lost_to_the_threshold": float(curve[key][best_i] - at),
                     "thresholds_within_0.002_of_the_best_on_the_trained_image": [min(flat), max(flat)], "plain_best_on_the_trained_image": thr[int(np.argmax(sel[key]))],
                     "dice_at_0.3": float(curve[key][thr.index(0.3)]), "dice_at_0.5": float(curve[key][thr.index(0.5)]),
                     "record_dice_is_the_curves": abs(at - p[key]["record_dice_mean"]) < 1e-12})
    out["runs"] = rows
    print("\nstart     draw  thr   Dice    best thr  best Dice  lost    flat range on the trained image   plain best there")
    for r in rows:
        print(f"{r['start']:9s} {r['draw']}     {r['threshold']:<5} {r['dice']:.4f}  {r['best_threshold']:<5}     {r['best_dice']:.4f}     {r['lost_to_the_threshold']:.4f}  {r['thresholds_within_0.002_of_the_best_on_the_trained_image']}   {r['plain_best_on_the_trained_image']}")
    lost = {g: float(np.mean([r["lost_to_the_threshold"] for r in rows if r["start"].startswith(g)])) for g in ("U", "null")}
    out["mean_lost_to_the_threshold"] = lost
    print("mean lost to the threshold:", lost, "| largest:", max(r["lost_to_the_threshold"] for r in rows), "| all curves hold the record's score:", all(r["record_dice_is_the_curves"] for r in rows))
    # how flat is the validation curve between 0.15 and 0.5 (the range of the thresholds that were taken)?
    span = [float(curve[key][thr.index(0.15):thr.index(0.5) + 1].max() - curve[key][thr.index(0.15):thr.index(0.5) + 1].min()) for key in p]
    out["range_of_validation_dice_between_0.15_and_0.5"] = {"mean": float(np.mean(span)), "max": float(np.max(span))}
    print("range of a run's validation Dice between the thresholds 0.15 and 0.50: mean %.4f, largest %.4f" % (np.mean(span), np.max(span)))
    (VERIFY / "work" / f"v_probe_read_{V}_k{K}.json").write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
