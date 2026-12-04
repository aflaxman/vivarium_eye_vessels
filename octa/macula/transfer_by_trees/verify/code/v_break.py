"""Trying to break the reading, from the 43 records alone (numbers only; no PyTorch, no picture).

    /opt/vev/bin/python -I verify/code/v_break.py  ->  verify/work/v_break.json, printed

  1. image by image: the per-seed differences of every validation image; does one image carry a difference?
     (the rule again with each image left out in turn)
  2. the amount of label: marked fraction of the training pictures of each set, what the networks mark on the
     validation part, what the graders marked, the thresholds
  3. the scores of the deep test taken apart (precision, recall, the zone scores, Dice)
  4. the pairing: a t statistic of the three per-seed differences (2 degrees of freedom) and a two-way layout
     (kind of trees x seed) per test: how large is what is left when seed and kind of trees are taken out
  5. U beside the existing set: the difference beside the spread between seeds
  6. the chance of the addendum's rule 8, by simulation of my own, and what it becomes when the trainings of one seed
     are not independent across kinds of trees
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats

STAGE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees")
BUILD, OUT = STAGE / "build", STAGE / "verify" / "work"
TESTS = ["octa500_3m", "giarratano", "rose1_svc", "rose1_dvc"]
SET = {"octa500_3m": "g1lumen_units_inner", "giarratano": "g1_units_svc", "rose1_svc": "g1s_units_svc", "rose1_dvc": "g1_units_dvc"}
PRIMARY = {"octa500_3m": "dice", "giarratano": "dice", "rose1_svc": "dice", "rose1_dvc": "cl_f1"}
FLOOR = {"octa500_3m": 0.010, "giarratano": 0.010, "rose1_svc": 0.010, "rose1_dvc": 0.066}
ROOTS, SEEDS = ["U", "S", "Bs"], [0, 1, 2]


def rec(root: str, test: str, seed: int) -> dict:
    return json.loads((BUILD / "runs" / f"tbt__tbt_{root}_{SET[test]}__{test}__unet__s{seed}.json").read_text())


def rule(d: list[float], floor: float) -> str:
    m, s = float(np.mean(d)), float(np.std(d, ddof=1))
    one = all(x > 0 for x in d) or all(x < 0 for x in d)
    return ("better" if m > 0 else "worse") if (one and abs(m) > s and not abs(m) < floor) else "nothing"


def both(d1: list[float], d2: list[float], floor: float) -> str:
    a, b = rule(d1, floor), rule(d2, floor)
    return a if a == b and a != "nothing" else "nothing"


def chance(n: int = 2_000_000, seed: int = 20261204) -> dict:
    rng = np.random.default_rng(seed)
    u, s, b = rng.normal(size=(n, 3)), rng.normal(size=(n, 3)), rng.normal(size=(n, 3))

    def passes(d: np.ndarray, floor: float = 0.0) -> np.ndarray:
        m, sd = d.mean(1), d.std(1, ddof=1)
        one = (d > 0).all(1) | (d < 0).all(1)
        return one & (np.abs(m) > sd) & (np.abs(m) >= floor)

    ds, db = s - u, b - u
    out = {"one_sign_alone": float(((ds > 0).all(1) | (ds < 0).all(1)).mean()), "a_pair_no_floor": float(passes(ds).mean()), "either_pair_of_a_test_no_floor": float((passes(ds) | passes(db)).mean())}
    either = (passes(ds) | passes(db)).reshape(-1, 4)
    out["at_least_one_of_eight_pairs_no_floor"] = float(either.any(1).mean())
    out["a_pair_with_a_floor_of_k_sd_between_trainings"] = {str(k): float(passes(ds, k).mean()) for k in (0.5, 0.6, 0.8, 1.0, 1.2, 1.5, 2.0, 3.0)}
    out["a_true_difference_of_k_sd_is_read_no_floor"] = {str(k): float(passes(ds + k).mean()) for k in (1.0, 2.0, 3.0, 5.0)}
    # trainings of one seed that share a part: x = a_seed + e; the difference then holds only e, of SD r; the floor in units of r
    out["note"] = "with a shared seed effect the per-seed difference holds only the part of the scatter that is NOT shared (SD r): the chance of a pair is that of a floor of floor / r"
    return out


def main() -> int:
    out: dict = {"tests": {}}
    for t in TESTS:
        key, floor = PRIMARY[t], FLOOR[t]
        R = {(root, s): rec(root, t, s) for root in ROOTS for s in SEEDS}
        ids = R[("U", 0)]["scored_ids"]
        T: dict = {"images": ids}
        # ---- 1. image by image
        for ch in ("S", "Bs"):
            P: dict = {}
            for reading in ("reading_1", "reading_2"):
                rows = lambda root, s: (R[(root, s)]["per_image"] if reading == "reading_1" else R[(root, s)]["reading_2"]["per_image"])  # noqa: E731
                d = np.array([[rows(ch, s)[i][key] - rows("U", s)[i][key] for i in range(len(ids))] for s in SEEDS])  # seeds x images
                P[reading] = {"per_image_mean_over_seeds": d.mean(0).tolist(), "per_seed": d.mean(1).tolist(), "cells_above_zero": int((d > 0).sum()), "cells": int(d.size),
                              "images_above_zero_in_every_seed": int((d > 0).all(0).sum()), "images_below_zero_in_every_seed": int((d < 0).all(0).sum()),
                              "largest_share_of_the_mean_from_one_image": float(np.max(np.abs(d.mean(0))) / max(np.abs(d.mean(0)).sum(), 1e-12)),
                              "matrix_seeds_by_images": d.round(4).tolist()}
            leave = []
            for i in range(len(ids)):
                keep = [j for j in range(len(ids)) if j != i]
                d1 = [float(np.mean([R[(ch, s)]["per_image"][j][key] - R[("U", s)]["per_image"][j][key] for j in keep])) for s in SEEDS]
                d2 = [float(np.mean([R[(ch, s)]["reading_2"]["per_image"][j][key] - R[("U", s)]["reading_2"]["per_image"][j][key] for j in keep])) for s in SEEDS]
                leave.append({"left_out": ids[i], "mean_1": float(np.mean(d1)), "mean_2": float(np.mean(d2)), "reads": both(d1, d2, floor)})
            P["each_image_left_out"] = leave
            P["words_with_one_image_left_out"] = sorted({x["reads"] for x in leave})
            d1 = [float(np.mean([r[key] for r in R[(ch, s)]["per_image"]]) - np.mean([r[key] for r in R[("U", s)]["per_image"]])) for s in SEEDS]
            d2 = [float(np.mean([r[key] for r in R[(ch, s)]["reading_2"]["per_image"]]) - np.mean([r[key] for r in R[("U", s)]["reading_2"]["per_image"]])) for s in SEEDS]
            P["reads"] = both(d1, d2, floor)
            # ---- 4. the pairing
            for name, d in (("reading_1", d1), ("reading_2", d2)):
                m, sd = float(np.mean(d)), float(np.std(d, ddof=1))
                tstat = m / (sd / math.sqrt(3)) if sd > 0 else float("inf")
                P[name].update(mean=m, sd=sd, t_2df=tstat, p_two_sided_paired_t=float(2 * stats.t.sf(abs(tstat), 2)))
            # unpaired
            a = [float(np.mean([r[key] for r in R[(ch, s)]["per_image"]])) for s in SEEDS]
            u = [float(np.mean([r[key] for r in R[("U", s)]["per_image"]])) for s in SEEDS]
            w = stats.ttest_ind(a, u, equal_var=False)
            P["unpaired_welch_reading_1"] = {"t": float(w.statistic), "p_two_sided": float(w.pvalue), "ranges": [[min(u), max(u)], [min(a), max(a)]]}
            T[f"{ch}_minus_U"] = P
        # ---- two-way layout, reading 1 and reading 2
        for reading in ("reading_1", "reading_2"):
            M = np.array([[np.mean([r[key] for r in (R[(root, s)]["per_image"] if reading == "reading_1" else R[(root, s)]["reading_2"]["per_image"])]) for s in SEEDS] for root in ROOTS])
            grand, rows_m, cols_m = M.mean(), M.mean(1, keepdims=True), M.mean(0, keepdims=True)
            resid = M - rows_m - cols_m + grand
            ms_res = float((resid**2).sum() / 4.0)
            ms_root = float(3.0 * ((rows_m - grand) ** 2).sum() / 2.0)
            ms_seed = float(3.0 * ((cols_m - grand) ** 2).sum() / 2.0)
            F = ms_root / ms_res
            T[f"two_way_{reading}"] = {"matrix_roots_by_seeds": M.round(4).tolist(), "sd_left_when_seed_and_trees_are_taken_out": math.sqrt(ms_res), "sd_between_seeds_of_one_set_mean_over_sets": float(np.mean(M.std(1, ddof=1))),
                                       "F_trees_2_4": F, "p_trees": float(stats.f.sf(F, 2, 4)), "F_seed_2_4": ms_seed / ms_res, "floor_in_units_of_the_sd_left": floor / math.sqrt(ms_res)}
        # ---- 2. amount of label and thresholds
        T["amount"] = {root: {"label_fraction_of_training_pictures": R[(root, 0)]["sim_label_fraction"], "thresholds_1": [R[(root, s)]["threshold"] for s in SEEDS],
                              "thresholds_2": [R[(root, s)]["reading_2"]["threshold"] for s in SEEDS],
                              "marked_on_validation_1": [R[(root, s)]["summary"]["pred_fraction"]["mean"] for s in SEEDS],
                              "marked_on_validation_2": [R[(root, s)]["reading_2"]["summary"]["pred_fraction"]["mean"] for s in SEEDS],
                              "graders_marked_on_validation": R[(root, 0)]["summary"]["label_fraction"]["mean"], "select_score": [R[(root, s)]["select_score"] for s in SEEDS],
                              "loss_last": [R[(root, s)]["loss_last"] for s in SEEDS], "highest_output": [R[(root, s)]["output_check"]["highest_output"] for s in SEEDS]} for root in ROOTS}
        # ---- 3. the other scores
        other = ["dice", "cl_precision", "cl_recall", "cl_f1", "cl_f1_t1", "cldice"] + (["zone_cl_f1", "zone_cl_precision", "zone_pred_fraction", "dice_rose_tol"] if t == "rose1_dvc" else [])
        T["other_scores_reading_1"] = {k: {root: [R[(root, s)]["summary"][k]["mean"] for s in SEEDS] for root in ROOTS} for k in other if k in R[("U", 0)]["summary"]}
        T["other_scores_reading_2"] = {k: {root: [R[(root, s)]["reading_2"]["summary"][k]["mean"] for s in SEEDS] for root in ROOTS} for k in other if k in R[("U", 0)]["summary"]}
        # ---- 5. U beside the existing set
        refs = sorted((BUILD / "runs").glob(f"reference__{SET[t]}__{t}__unet__s*.json"))
        ref = [float(np.mean([r[key] for r in json.loads(p.read_text())["per_image"]])) for p in refs]
        u1 = [float(np.mean([r[key] for r in R[("U", s)]["per_image"]])) for s in SEEDS]
        T["U_beside_the_existing_set"] = {"U": u1, "existing": ref, "difference_of_means": float(np.mean(u1) - np.mean(ref)), "sd_between_seeds_of_U": float(np.std(u1, ddof=1)),
                                          "sd_between_trainings_of_the_existing_set": float(np.std(ref, ddof=1)) if len(ref) > 1 else None,
                                          "existing_per_image": [[r[key] for r in json.loads(p.read_text())["per_image"]] for p in refs],
                                          "U_per_image": [[r[key] for r in R[("U", s)]["per_image"]] for s in SEEDS]}
        if len(ref) > 1:
            w = stats.ttest_ind(u1, ref, equal_var=False)
            T["U_beside_the_existing_set"]["welch_p"] = float(w.pvalue)
        out["tests"][t] = T
    out["chance"] = chance()
    (OUT / "v_break.json").write_text(json.dumps(out, indent=1))
    # ---- print
    for t in TESTS:
        T = out["tests"][t]
        print(f"\n=== {t} (floor {FLOOR[t]})")
        for ch in ("S", "Bs"):
            P = T[f"{ch}_minus_U"]
            for rd in ("reading_1", "reading_2"):
                q = P[rd]
                print(f"  {ch}-U {rd}: mean {q['mean']:+.4f} sd {q['sd']:.4f} t(2) {q['t_2df']:.2f} p {q['p_two_sided_paired_t']:.3f}; cells above zero {q['cells_above_zero']}/{q['cells']}; images above zero in every seed {q['images_above_zero_in_every_seed']}, below {q['images_below_zero_in_every_seed']}; "
                      f"per image (mean over seeds) {[round(x, 4) for x in q['per_image_mean_over_seeds']]}; largest share of one image {q['largest_share_of_the_mean_from_one_image']:.2f}")
            print(f"  {ch}-U by the rule: {P['reads']}; with one image left out: {P['words_with_one_image_left_out']}  {[(x['left_out'], round(x['mean_1'], 4), round(x['mean_2'], 4), x['reads']) for x in P['each_image_left_out']]}")
            print(f"  {ch}-U unpaired (Welch, reading 1): {P['unpaired_welch_reading_1']}")
        for rd in ("reading_1", "reading_2"):
            w = T[f"two_way_{rd}"]
            print(f"  two-way {rd}: SD left {w['sd_left_when_seed_and_trees_are_taken_out']:.4f}; SD between seeds of one set {w['sd_between_seeds_of_one_set_mean_over_sets']:.4f}; F(trees) {w['F_trees_2_4']:.1f} p {w['p_trees']:.3f}; floor = {w['floor_in_units_of_the_sd_left']:.1f} of the SD left")
        for root in ROOTS:
            a = T["amount"][root]
            print(f"  {root}: label fraction of training pictures {a['label_fraction_of_training_pictures']:.4f}; thr1 {a['thresholds_1']} thr2 {a['thresholds_2']}; marked on val r1 {[round(x, 4) for x in a['marked_on_validation_1']]} r2 {[round(x, 4) for x in a['marked_on_validation_2']]} "
                  f"(graders {a['graders_marked_on_validation']:.4f}); select {[round(x, 3) for x in a['select_score']]}; loss {[round(x, 3) for x in a['loss_last']]}; top {[round(x, 3) for x in a['highest_output']]}")
        for k, v in T["other_scores_reading_1"].items():
            print(f"  r1 {k}: " + "; ".join(f"{root} {[round(x, 4) for x in v[root]]}" for root in ROOTS))
        ub = T["U_beside_the_existing_set"]
        print(f"  U beside the existing set: U {[round(x, 4) for x in ub['U']]} existing {[round(x, 4) for x in ub['existing']]} difference {ub['difference_of_means']:+.4f}; SD between seeds of U {ub['sd_between_seeds_of_U']:.4f}; existing {ub['sd_between_trainings_of_the_existing_set']}; Welch p {ub.get('welch_p')}")
    print("\nCHANCE:", json.dumps(out["chance"], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
