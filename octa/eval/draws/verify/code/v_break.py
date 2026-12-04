"""Looks of the checker's own at the builder's records, to try the reading: like against like (single trainings between
the draws against single trainings within a draw), what size of difference the experiment could have told from none,
the threshold as a cause, the losses. No PyTorch. Descriptions; no word is formed and nothing is pooled over k.

    python -I -B v_break.py  ->  verify/work/v_break.json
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
RUNS = VERIFY.parent / "build" / "runs"
TEST = "octa500_3m"
U, N = ["U_s0", "U_s1", "U_s2"], ["null_s0", "null_s1", "null_s2"]
RATE = {"fast": 0.002, "slow": 0.0003}


def rec(v: str, k: int, d: int, i: str) -> dict:
    return json.loads((RUNS / f"draws__{v}__{TEST}__unet__k{k}__d{d}__{i}.json").read_text())


def main() -> int:
    out: dict = {}
    for v in RATE:
        for k in (1, 5, 20):
            r = {i: [rec(v, k, d, i) for d in range(3)] for i in U + N + ["scratch", "earlier_s0", "earlier_s1"]}
            s = {i: [x["summary"]["dice"]["mean"] for x in r[i]] for i in r}
            ptm = {i: float(np.mean(s[i])) for i in r}
            c: dict = {}
            # 1. like against like: differences between SINGLE trainings (means over the three draws of the labelled images)
            between = [ptm[a] - ptm[b] for a in N for b in U]
            within = [ptm[a] - ptm[b] for g in (U, N) for a, b in itertools.combinations(g, 2)]
            rms = lambda x: math.sqrt(sum(t * t for t in x) / len(x))  # noqa: E731
            c["single_trainings"] = {"between_draws_largest": max(abs(x) for x in between), "within_a_draw_largest_W": max(abs(x) for x in within),
                                     "between_draws_rms": rms(between), "within_a_draw_rms": rms(within), "between_draws_mean_abs": float(np.mean(np.abs(between))),
                                     "within_a_draw_mean_abs": float(np.mean(np.abs(within)))}
            # variance components: per-training means, one-way layout with two sets of three
            a, b = [ptm[i] for i in N], [ptm[i] for i in U]
            va, vb = st.variance(a), st.variance(b)
            pooled = (va + vb) / 2.0  # variance between trainings of one draw
            dd = float(np.mean(a) - np.mean(b))
            se = math.sqrt(2.0 * pooled / 3.0)
            tcrit = float(stats.t.ppf(0.975, 4))
            power80 = (tcrit + float(stats.t.ppf(0.80, 4))) * se
            c["pooled"] = {"D": dd, "sd_between_trainings": math.sqrt(pooled), "se_of_D": se, "interval_95": [dd - tcrit * se, dd + tcrit * se], "half_width": tcrit * se,
                           "difference_seen_with_80_percent_power": power80, "p": float(stats.ttest_ind(a, b, equal_var=True).pvalue),
                           "draw_variance_estimate": dd * dd / 2.0 - pooled / 3.0}
            # 2. per (seed, draw of the labelled images): null_si minus U_si, with the thresholds each took
            pairs = []
            for j in range(3):
                for d in range(3):
                    pairs.append({"seed": j, "draw": d, "dS": s[f"null_s{j}"][d] - s[f"U_s{j}"][d], "thr_null": r[f"null_s{j}"][d]["threshold"], "thr_U": r[f"U_s{j}"][d]["threshold"],
                                  "d_select": r[f"null_s{j}"][d]["select_score"] - r[f"U_s{j}"][d]["select_score"],
                                  "d_loss_first": r[f"null_s{j}"][d]["loss_first"] - r[f"U_s{j}"][d]["loss_first"], "d_loss_last": r[f"null_s{j}"][d]["loss_last"] - r[f"U_s{j}"][d]["loss_last"],
                                  "d_first_step_loss": r[f"null_s{j}"][d]["losses"][0] - r[f"U_s{j}"][d]["losses"][0],
                                  "d_pred_fraction": r[f"null_s{j}"][d]["summary"]["pred_fraction"]["mean"] - r[f"U_s{j}"][d]["summary"]["pred_fraction"]["mean"]})
            c["same_seed_pairs"] = pairs
            ds, dt = [p["dS"] for p in pairs], [p["thr_null"] - p["thr_U"] for p in pairs]
            c["correlation_of_dS_with_the_difference_of_thresholds"] = float(np.corrcoef(ds, dt)[0, 1]) if np.std(dt) > 0 else None
            c["same_threshold_pairs"] = {"n": sum(1 for p in pairs if p["thr_null"] == p["thr_U"]), "mean_dS": float(np.mean([p["dS"] for p in pairs if p["thr_null"] == p["thr_U"]])) if any(p["thr_null"] == p["thr_U"] for p in pairs) else None}
            c["mean_first_step_loss"] = {"U": float(np.mean([r[i][d]["losses"][0] for i in U for d in range(3)])), "null": float(np.mean([r[i][d]["losses"][0] for i in N for d in range(3)])),
                                         "earlier": float(np.mean([r[i][d]["losses"][0] for i in ("earlier_s0", "earlier_s1") for d in range(3)])), "scratch": float(np.mean([r["scratch"][d]["losses"][0] for d in range(3)]))}
            c["mean_loss_first_20"] = {"U": float(np.mean([r[i][d]["loss_first"] for i in U for d in range(3)])), "null": float(np.mean([r[i][d]["loss_first"] for i in N for d in range(3)]))}
            c["mean_loss_last_50"] = {"U": float(np.mean([r[i][d]["loss_last"] for i in U for d in range(3)])), "null": float(np.mean([r[i][d]["loss_last"] for i in N for d in range(3)]))}
            c["mean_score_on_the_trained_images"] = {"U": float(np.mean([r[i][d]["select_score"] for i in U for d in range(3)])), "null": float(np.mean([r[i][d]["select_score"] for i in N for d in range(3)]))}
            # 3. the scatter of ONE run: the same network on the three draws of the labelled images (how much a draw of the labels moves a score)
            c["sd_over_the_draws_of_the_labelled_images"] = float(np.mean([st.stdev(s[i]) for i in U + N]))
            c["per_training_means"] = {i: ptm[i] for i in U + N}
            out[f"{v}|{k}"] = c
            p = c["pooled"]
            print(f"{v}|{k}: single trainings: between the draws largest {c['single_trainings']['between_draws_largest']:.4f}, rms {c['single_trainings']['between_draws_rms']:.4f}, mean |.| {c['single_trainings']['between_draws_mean_abs']:.4f}; "
                  f"within a draw largest (W) {c['single_trainings']['within_a_draw_largest_W']:.4f}, rms {c['single_trainings']['within_a_draw_rms']:.4f}, mean |.| {c['single_trainings']['within_a_draw_mean_abs']:.4f}")
            print(f"     D {p['D']:+.4f}; SD between trainings of one draw {p['sd_between_trainings']:.4f}; SE of D {p['se_of_D']:.4f}; 95 % interval {p['interval_95'][0]:+.4f} to {p['interval_95'][1]:+.4f} "
                  f"(half width {p['half_width']:.4f}); a difference seen with 80 % power: {p['difference_seen_with_80_percent_power']:.4f}; p {p['p']:.2f}; SD over the draws of the labelled images {c['sd_over_the_draws_of_the_labelled_images']:.4f}")
            print(f"     same-seed pairs (9): dS " + ", ".join(f"{x['dS']:+.4f}" for x in pairs) + f"; correlation with the difference of thresholds {c['correlation_of_dS_with_the_difference_of_thresholds']}; "
                  f"pairs with the same threshold: {c['same_threshold_pairs']}")
            print(f"     first-step loss U {c['mean_first_step_loss']['U']:.4f} null {c['mean_first_step_loss']['null']:.4f} earlier {c['mean_first_step_loss']['earlier']:.4f} scratch {c['mean_first_step_loss']['scratch']:.4f}; "
                  f"first 20: U {c['mean_loss_first_20']['U']:.4f} null {c['mean_loss_first_20']['null']:.4f}; last 50: U {c['mean_loss_last_50']['U']:.4f} null {c['mean_loss_last_50']['null']:.4f}; "
                  f"Dice on the trained images U {c['mean_score_on_the_trained_images']['U']:.4f} null {c['mean_score_on_the_trained_images']['null']:.4f}")
    (VERIFY / "work" / "v_break.json").write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
