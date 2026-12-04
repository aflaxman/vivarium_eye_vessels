"""More looks of the checker's own: the trace of the draw on the TRAINING side after labels (loss and Dice on the k
labelled images), and the change from no label to k labels network by network. No PyTorch. Descriptions only."""
from __future__ import annotations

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


def rec(v, k, d, i):  # noqa: ANN001, ANN201
    return json.loads((RUNS / f"draws__{v}__{TEST}__unet__k{k}__d{d}__{i}.json").read_text())


def main() -> int:
    zero = {i: json.loads((RUNS / f"draws__zero__{TEST}__unet__{i}.json").read_text())["summary"]["dice"]["mean"] for i in U + N}
    out = {}
    for v in ("fast", "slow"):
        for k in (1, 5, 20):
            r = {i: [rec(v, k, d, i) for d in range(3)] for i in U + N}
            c = {}
            for key, f in (("loss_last_50", lambda x: x["loss_last"]), ("loss_first_20", lambda x: x["loss_first"]), ("loss_of_step_1", lambda x: x["losses"][0]),
                           ("dice_on_the_trained_images", lambda x: x["select_score"]), ("validation_dice", lambda x: x["summary"]["dice"]["mean"]),
                           ("validation_cldice", lambda x: x["summary"]["cldice"]["mean"]), ("validation_pred_fraction", lambda x: x["summary"]["pred_fraction"]["mean"])):
                per = {i: float(np.mean([f(x) for x in r[i]])) for i in U + N}
                a, b = [per[i] for i in N], [per[i] for i in U]
                pairs = [f(r[f"null_s{j}"][d]) - f(r[f"U_s{j}"][d]) for j in range(3) for d in range(3)]
                cross = [f(r[n][d]) - f(r[u][d]) for n in N for u in U for d in range(3)]
                t = stats.ttest_ind(a, b, equal_var=True)
                c[key] = {"null_minus_U": float(np.mean(a) - np.mean(b)), "p_pooled_3_against_3": float(t.pvalue), "same_seed_pairs_with_null_above": int(sum(x > 0 for x in pairs)),
                          "all_27_pairs_with_null_above": int(sum(x > 0 for x in cross)), "per_training": per}
            # the change from no label to k labels, network by network
            gain = {i: float(np.mean([x["summary"]["dice"]["mean"] for x in r[i]])) - zero[i] for i in U + N}
            a, b = [gain[i] for i in N], [gain[i] for i in U]
            t = stats.ttest_ind(a, b, equal_var=True)
            c["change_from_no_label"] = {"per_network": gain, "null_minus_U": float(np.mean(a) - np.mean(b)), "p_pooled": float(t.pvalue), "p_welch": float(stats.ttest_ind(a, b, equal_var=False).pvalue)}
            out[f"{v}|{k}"] = c
            print(f"{v}|{k}: " + "; ".join(f"{key} {c[key]['null_minus_U']:+.4f} (p {c[key]['p_pooled_3_against_3']:.2f}; null above in {c[key]['same_seed_pairs_with_null_above']}/9 same-seed pairs, {c[key]['all_27_pairs_with_null_above']}/27)"
                                           for key in ("loss_of_step_1", "loss_first_20", "loss_last_50", "dice_on_the_trained_images", "validation_dice")))
            print(f"      change of the validation Dice from no label to {k} labels, null minus U: {c['change_from_no_label']['null_minus_U']:+.4f} (pooled p {c['change_from_no_label']['p_pooled']:.3f}, Welch p {c['change_from_no_label']['p_welch']:.3f}); "
                  + ", ".join(f"{i} {g:+.4f}" for i, g in gain.items()))
            print("      loss of the last 50 steps per training: " + ", ".join(f"{i} {x:.4f}" for i, x in c["loss_last_50"]["per_training"].items()))
    (VERIFY / "work" / "v_break2.json").write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
