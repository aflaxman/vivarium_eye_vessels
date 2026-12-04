"""Reads verify/work/zero_probe.json: the eight saved networks with no label at every threshold. No PyTorch."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

VERIFY = Path(__file__).resolve().parent.parent


def main() -> int:
    z = json.loads((VERIFY / "work" / "zero_probe.json").read_text())
    thr = z["thresholds"]
    names = list(z["starts"])
    curve = {n: np.array([r["dice"] for r in z["starts"][n]["per_image"]]) for n in names}  # images x thresholds
    mean_curve = {n: curve[n].mean(0) for n in names}
    U, N, E = [n for n in names if n.startswith("U_")], [n for n in names if n.startswith("null_")], [n for n in names if n.startswith("earlier_")]
    out: dict = {}
    print("network      r1 thr  r1 Dice | r2 thr  r2 Dice (addendum) | best thr on val  best Dice | Dice at 0.3   0.4    0.5  | AP      soft Dice  BCE    | mean output")
    for n in names:
        s = z["starts"][n]
        i = int(np.argmax(mean_curve[n]))
        kb = s["reading_2"]["addendum_known_before"]
        ap = float(np.mean([r["average_precision"] for r in s["per_image"]]))
        soft = float(np.mean([r["soft_dice"] for r in s["per_image"]]))
        bce = float(np.mean([r["bce"] for r in s["per_image"]]))
        mo = float(np.mean([r["mean_output"] for r in s["per_image"]]))
        out[n] = {"reading_1": [s["reading_1"]["threshold"], s["reading_1"]["dice_mean"]], "reading_2": [s["reading_2"]["threshold"], s["reading_2"]["dice_mean"]],
                  "reading_2_is_the_addendums": s["reading_2"]["threshold"] == kb["reading_2_threshold"] and abs(s["reading_2"]["dice_mean"] - kb["reading_2_dice"]) < 1e-12,
                  "best_on_validation": [thr[i], float(mean_curve[n][i])], "average_precision": ap, "soft_dice": soft, "bce": bce,
                  "largest_difference_to_its_record": s["reading_1"]["largest_difference_to_its_record"], "sha_ok": s["sha256_is_the_addendums"]}
        print(f"{n:11s}  {s['reading_1']['threshold']:<5}  {s['reading_1']['dice_mean']:.4f}  | {s['reading_2']['threshold']:<5}  {s['reading_2']['dice_mean']:.4f} ({kb['reading_2_threshold']}, {kb['reading_2_dice']:.4f}) | "
              f"{thr[i]:<5}            {mean_curve[n][i]:.4f}    | {mean_curve[n][thr.index(0.3)]:.4f} {mean_curve[n][thr.index(0.4)]:.4f} {mean_curve[n][thr.index(0.5)]:.4f} | {ap:.4f}  {soft:.4f}     {bce:.4f} | {mo:.4f}")
    m = lambda group, f: float(np.mean([f(n) for n in group]))  # noqa: E731
    d = {}
    d["reading_1"] = m(N, lambda n: out[n]["reading_1"][1]) - m(U, lambda n: out[n]["reading_1"][1])
    d["reading_2"] = m(N, lambda n: out[n]["reading_2"][1]) - m(U, lambda n: out[n]["reading_2"][1])
    d["each_at_its_best_threshold_on_validation"] = m(N, lambda n: out[n]["best_on_validation"][1]) - m(U, lambda n: out[n]["best_on_validation"][1])
    d["average_precision"] = m(N, lambda n: out[n]["average_precision"]) - m(U, lambda n: out[n]["average_precision"])
    d["soft_dice"] = m(N, lambda n: out[n]["soft_dice"]) - m(U, lambda n: out[n]["soft_dice"])
    fixed = {t: float(np.mean([mean_curve[n][thr.index(t)] for n in N]) - np.mean([mean_curve[n][thr.index(t)] for n in U])) for t in (0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6)}
    d["at_one_threshold_for_all"] = fixed
    d["earlier_minus_U"] = {"reading_1": m(E, lambda n: out[n]["reading_1"][1]) - m(U, lambda n: out[n]["reading_1"][1]), "reading_2": m(E, lambda n: out[n]["reading_2"][1]) - m(U, lambda n: out[n]["reading_2"][1]),
                            "best": m(E, lambda n: out[n]["best_on_validation"][1]) - m(U, lambda n: out[n]["best_on_validation"][1])}
    d["earlier_minus_null"] = {"reading_1": m(E, lambda n: out[n]["reading_1"][1]) - m(N, lambda n: out[n]["reading_1"][1]), "reading_2": m(E, lambda n: out[n]["reading_2"][1]) - m(N, lambda n: out[n]["reading_2"][1]),
                               "best": m(E, lambda n: out[n]["best_on_validation"][1]) - m(N, lambda n: out[n]["best_on_validation"][1])}
    w = {}
    for key, f in (("reading_1", lambda n: out[n]["reading_1"][1]), ("reading_2", lambda n: out[n]["reading_2"][1]), ("best", lambda n: out[n]["best_on_validation"][1])):
        w[key] = max(abs(f(a) - f(b)) for g in (U, N) for a in g for b in g)
    d["W_0_by_reading"] = w
    print("\nNULL MINUS U with no label:")
    print(f"  reading 1 (threshold of its nine simulated pictures): {d['reading_1']:+.4f}   W_0 {w['reading_1']:.4f}")
    print(f"  reading 2 (threshold from the 140 real training images): {d['reading_2']:+.4f}   W_0 {w['reading_2']:.4f}")
    print(f"  each network at its best threshold on the validation images (a description): {d['each_at_its_best_threshold_on_validation']:+.4f}   W_0 {w['best']:.4f}")
    print("  one threshold for all six: " + ", ".join(f"{t}: {v:+.4f}" for t, v in fixed.items()))
    print(f"  average precision {d['average_precision']:+.4f}; soft Dice {d['soft_dice']:+.4f}")
    print(f"  earlier minus U: {d['earlier_minus_U']}; earlier minus null: {d['earlier_minus_null']}")
    # how far two networks lie apart with no label
    print("\nHOW FAR THE OUTPUTS OF TWO NETWORKS LIE APART (validation images, no label): Dice between the two masks at each network's reading-2 threshold; mean |difference| of outputs")
    groups = {"same draw, other seed (U)": [("U_s0", "U_s1"), ("U_s0", "U_s2"), ("U_s1", "U_s2")], "same draw, other seed (null)": [("null_s0", "null_s1"), ("null_s0", "null_s2"), ("null_s1", "null_s2")],
              "other draw, same seed": [("U_s0", "null_s0"), ("U_s1", "null_s1"), ("U_s2", "null_s2")],
              "other draw, other seed": [(a, b) for a in U for b in N if a[-1] != b[-1]], "earlier, its two seeds": [("earlier_s0", "earlier_s1")],
              "earlier against U or null": [(a, b) for a in U + N for b in E]}
    pd = {}
    for g, pairs in groups.items():
        vals = [z["pairs"].get(f"{a}|{b}") or z["pairs"][f"{b}|{a}"] for a, b in pairs]
        pd[g] = {"dice_between_masks": float(np.mean([v["dice_between_masks_at_reading_2_thresholds"] for v in vals])), "dice_between_masks_at_0.5": float(np.mean([v["dice_between_masks_at_0.5"] for v in vals])),
                 "mean_abs_difference_of_outputs": float(np.mean([v["mean_abs_difference_of_outputs"] for v in vals])), "n": len(vals)}
        print(f"  {g:30s} n {len(vals)}: Dice between masks {pd[g]['dice_between_masks']:.4f} (at 0.5: {pd[g]['dice_between_masks_at_0.5']:.4f}); mean |difference| of outputs {pd[g]['mean_abs_difference_of_outputs']:.4f}")
    (VERIFY / "work" / "v_zero_read.json").write_text(json.dumps({"networks": out, "null_minus_U": d, "pairs": pd}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
