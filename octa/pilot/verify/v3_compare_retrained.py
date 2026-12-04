"""Step 3: a training made again from scratch (verify/shadow, tag vfy_<set>) against the colleague's record.

    python -I v3_compare_retrained.py

For every record dev__sim__vfy_* of the shadow root: the colleague's record of the same set, test and seed
(dev__sim__pilot_*), compared field by field and image by image (every score of every image), and the two
weight files tensor by tensor. Output: out/v3_retrained.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
V = OCTA / "pilot" / "verify"
SHADOW = V / "shadow" / "eval"
SAME = ["test_set", "net", "parameters", "n_train", "n_select", "n_test", "steps", "batch", "crop", "lr", "seed", "threshold", "select_score", "primary", "threads",
        "loss_first", "loss_last", "stage", "select_on", "sim_folder", "sim_name", "sim_role", "sim_policy", "sim_fingerprint", "warnings", "scored_on", "dev_parts",
        "sim_label_fraction"]


def main() -> int:
    import torch

    out = []
    for p in sorted((SHADOW / "runs_dev").glob("dev__sim__vfy_*.json")):
        mine = json.loads(p.read_text())
        theirs_path = OCTA / "eval" / "runs_dev" / p.name.replace("dev__sim__vfy_", "dev__sim__pilot_")
        theirs = json.loads(theirs_path.read_text())
        fields = {k: (mine.get(k) == theirs.get(k)) for k in SAME}
        a = {r["sid"]: r for r in mine["per_image"]}
        b = {r["sid"]: r for r in theirs["per_image"]}
        same_ids = list(a) == list(b)
        keys = sorted(set().union(*[set(r) for r in mine["per_image"]]) - {"sid"})
        diffs = {k: float(max(abs(a[i][k] - b[i][k]) for i in a)) for k in keys}
        identical = sum(all(a[i][k] == b[i][k] for k in keys) for i in a)
        w_mine = torch.load(SHADOW / "weights" / f"{mine['sim_tag']}__{mine['test_set']}__unet__s{mine['seed']}.pt", map_location="cpu", weights_only=True)
        w_theirs = torch.load(OCTA / "eval" / "weights" / f"{theirs['sim_tag']}__{theirs['test_set']}__unet__s{theirs['seed']}.pt", map_location="cpu", weights_only=True)
        w_diff = max(float((w_mine[k].double() - w_theirs[k].double()).abs().max()) for k in w_mine)
        doc = {"mine": mine["name"], "theirs": theirs["name"], "written_mine": mine["written"], "written_theirs": theirs["written"],
               "fields_equal": fields, "all_fields_equal": all(fields.values()), "same_images_in_the_same_order": same_ids, "n_images": len(a),
               "images_identical_in_every_score": identical, "largest_difference_per_score": diffs, "largest_difference": max(diffs.values()),
               "primary_mean_mine": mine["summary"][mine["primary"]]["mean"], "primary_mean_theirs": theirs["summary"][theirs["primary"]]["mean"],
               "weights_same_tensors": sorted(w_mine) == sorted(w_theirs), "weights_largest_difference": w_diff,
               "train_time_s": [mine["train_time_s"], theirs["train_time_s"]], "load_average": [mine["load_average"], theirs["load_average"]]}
        out.append(doc)
        print(f"{mine['name']}\n   against {theirs['name']}: fields equal {sum(fields.values())} of {len(fields)}"
              + ("" if all(fields.values()) else f" (differ: {[k for k, v in fields.items() if not v]})")
              + f"; images identical in every score {identical} of {len(a)}; largest difference in any score of any image {max(diffs.values()):.3g}; "
              f"{mine['primary']} {mine['summary'][mine['primary']]['mean']:.6f} against {theirs['summary'][theirs['primary']]['mean']:.6f}; "
              f"threshold {mine['threshold']} / {theirs['threshold']}; weights: largest difference of any value {w_diff:.3g}")
    (V / "out" / "v3_retrained.json").write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
