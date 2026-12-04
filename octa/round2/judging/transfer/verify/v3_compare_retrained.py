"""Task 3: a run trained again from scratch in the shadow root against the colleague's record and weights.

    eval/venv/bin/python -I v3_compare_retrained.py        -> out/v3_retrained.json

For every record dev__sim__vfy_<set>__<test>__unet__s<seed> of the shadow: the colleague's record of <set>, image by
image and score by score; the threshold, the score on the simulated validation pictures, the losses, the fingerprint;
and the two weights files, tensor by tensor.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mylib as L  # noqa: E402

SHADOW = L.V / "shadow" / "eval"


def main() -> int:
    import torch

    out = []
    jobs = {}
    jl = L.V / "logs" / "retrain_jobs.jsonl"
    if jl.exists():
        for line in jl.read_text().splitlines():
            if line.strip():
                j = json.loads(line)
                jobs[j["tag"] + "|" + j["id"].split("__")[-2] + "|" + j["id"].split("__s")[-1]] = j
    for p in sorted((SHADOW / "runs_dev").glob("dev__sim__vfy_*.json")):
        mine = json.loads(p.read_text())
        tag = mine["sim_tag"][len("vfy_"):]
        test, seed = mine["test_set"], mine["seed"]
        theirs = json.loads((L.RUNS_DEV / f"dev__sim__{tag}__{test}__unet__s{seed}.json").read_text())
        a = {r["sid"]: r for r in mine["per_image"]}
        b = {r["sid"]: r for r in theirs["per_image"]}
        keys = [k for k in theirs["per_image"][0] if k != "sid"]
        row: dict = {"set": tag, "test": test, "seed": seed, "record_mine": mine["name"], "record_theirs": theirs["name"],
                     "same_images_in_the_same_order": [r["sid"] for r in mine["per_image"]] == [r["sid"] for r in theirs["per_image"]], "images": len(b)}
        row["images_identical_in_every_score"] = sum(1 for s in b if all(a[s][k] == b[s][k] for k in keys))
        row["largest_difference_of_a_score"] = max(abs(a[s][k] - b[s][k]) for s in b for k in keys)
        row["largest_difference_per_score"] = {k: max(abs(a[s][k] - b[s][k]) for s in b) for k in keys}
        d = np.array([a[s]["dice"] - b[s]["dice"] for s in b])
        row["dice_mine_minus_theirs"] = {"mean": float(d.mean()), "largest": float(np.abs(d).max()), "mine_higher_on": int((d > 0).sum()), "theirs_higher_on": int((d < 0).sum())}
        for k in ("threshold", "select_score", "loss_first", "loss_last", "sim_fingerprint", "sim_label_fraction", "n_train", "n_select", "steps", "seed", "threads", "lr", "batch", "crop"):
            row[k] = {"mine": mine[k], "theirs": theirs[k], "same": mine[k] == theirs[k]}
        row["mean_dice"] = {"mine": mine["summary"]["dice"]["mean"], "theirs": theirs["summary"]["dice"]["mean"]}
        row["mean_pred_fraction"] = {"mine": mine["summary"]["pred_fraction"]["mean"], "theirs": theirs["summary"]["pred_fraction"]["mean"]}
        row["train_time_s"] = {"mine": mine["train_time_s"], "theirs": theirs["train_time_s"]}
        row["load_average"] = {"mine": mine["load_average"], "theirs": theirs["load_average"]}
        wa = torch.load(SHADOW / "weights" / f"vfy_{tag}__{test}__unet__s{seed}.pt", map_location="cpu", weights_only=True)
        wb = torch.load(L.WEIGHTS / f"{tag}__{test}__unet__s{seed}.pt", map_location="cpu", weights_only=True)
        row["weights"] = {"tensors": len(wb), "same_names": list(wa) == list(wb), "tensors_identical": sum(1 for k in wb if torch.equal(wa[k], wb[k])),
                          "values": int(sum(v.numel() for v in wb.values())), "largest_difference": float(max((wa[k] - wb[k]).abs().max() for k in wb))}
        j = jobs.get(f"vfy_{tag}|{test}|{seed}")
        if j:
            row["job"] = {k: j[k] for k in ("started_utc", "ended_utc", "wall_s", "cpu_user_s", "cpu_sys_s", "peak_rss_mb", "load_at_start", "peak_load_seen", "exit", "other_torch_processes_seen_beside")}
        out.append(row)
        print(f"{tag} {test} s{seed}: {row['images_identical_in_every_score']} of {row['images']} images identical in every score; largest difference {row['largest_difference_of_a_score']:.3g}; "
              f"threshold {mine['threshold']} / {theirs['threshold']}; select score {mine['select_score']:.10f} / {theirs['select_score']:.10f}; losses "
              f"{mine['loss_first']:.6f}, {mine['loss_last']:.6f} / {theirs['loss_first']:.6f}, {theirs['loss_last']:.6f}; weights: {row['weights']['tensors_identical']} of {row['weights']['tensors']} "
              f"tensors identical, largest difference {row['weights']['largest_difference']:.3g}; mean Dice {row['mean_dice']['mine']:.6f} / {row['mean_dice']['theirs']:.6f}")
    (L.OUT / "v3_retrained.json").write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
