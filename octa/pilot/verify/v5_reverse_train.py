"""Step 5, first half: are the two networks of the reverse test what a training on the open labels alone gives?

    OCTA_EVAL_ROOT=<verify/shadow> python -I v5_reverse_train.py giarratano|octa500_3m

Own driver. It trains the harness's U-Net with the harness's training function on the real TRAINING part of one
open set (Giarratano or OCTA-500 3 mm), seed 0, the harness's number of steps and learning rate for a training on
all labels, one thread, and chooses the threshold on the real VALIDATION part. Every call of the harness's loader is
recorded, and the script stops if a test part or a ROSE set is asked for. Then, tensor by tensor, the trained
weights are held against the colleague's file pilot/runs_work/reverse/weights/real_<set>__unet__s0.pt, and
threshold, validation score and losses against the colleague's record. If the weights are the same numbers, the
colleague's network is a function of these open training images and labels and of nothing else.

The trained weights are NOT kept (they would only repeat the colleague's file). Output: out/v5_train__<set>.json.
A run that has its output is not repeated.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
V = OCTA / "pilot" / "verify"
REVERSE = OCTA / "pilot" / "runs_work" / "reverse"
OPEN = ("giarratano", "octa500_3m")


def main() -> int:
    real = sys.argv[1]
    if real not in OPEN:
        print("only the open sets:", OPEN)
        return 2
    out = V / "out" / f"v5_train__{real}.json"
    if out.exists():
        print(f"{out.name}: exists; not trained again")
        return 0
    if "pilot/verify/shadow" not in os.environ.get("OCTA_EVAL_ROOT", ""):
        print("set OCTA_EVAL_ROOT to pilot/verify/shadow: the harness's modules make their folders where it points")
        return 2
    os.environ.setdefault("OCTA_EVAL_THREADS", "1")
    sys.path.insert(0, str(OCTA / "eval" / "code"))
    import numpy as np
    import torch

    import datasets
    import experiments as ex
    import models
    import train

    asked: list[tuple[str, str]] = []
    plain_load = datasets.load

    def load(name: str, part: str):
        asked.append((name, part))
        if part == "test" or name not in OPEN:
            raise RuntimeError(f"the verification of the reverse test asked for {name} {part}")
        return plain_load(name, part)

    datasets.load = load
    info = datasets.INFO[real]
    train_s, val_s = datasets.load(real, "train"), datasets.load(real, "val")
    steps = ex.STEPS_FULL[real]
    t0 = time.time()
    train.set_seed(ex.SEED)
    model = models.build("unet")
    fitted = train.fit(model, train.make_items(train_s), steps, info.crop, info.norm_scope, ex.LR_SCRATCH, ex.SEED)
    thr, score = train.choose_threshold(train.predict(model, val_s), val_s, info)
    mine = {k: v.detach().clone() for k, v in model.state_dict().items()}
    theirs = torch.load(REVERSE / "weights" / f"real_{real}__unet__s0.pt", map_location="cpu", weights_only=True)
    rec = json.loads((REVERSE / f"train__{real}__unet__s0.json").read_text())
    diffs = {k: float((mine[k].double() - theirs[k].double()).abs().max()) for k in mine}
    doc = {
        "real_set": real, "asked_of_the_loader": asked, "n_train": len(train_s), "n_val": len(val_s), "train_ids": [s.sid for s in train_s][:3] + ["..."] + [s.sid for s in train_s][-1:],
        "val_ids": [s.sid for s in val_s], "steps": steps, "lr": ex.LR_SCRATCH, "seed": ex.SEED, "threads": torch.get_num_threads(),
        "threshold": [thr, rec["threshold"]], "validation_score": [score, rec["select_score"]], "loss_first": [fitted["loss_first"], rec["loss_first"]],
        "loss_last": [fitted["loss_last"], rec["loss_last"]], "same_tensor_names": sorted(mine) == sorted(theirs), "tensors": len(mine),
        "values": int(sum(v.numel() for v in mine.values())), "largest_difference_of_a_weight": max(diffs.values()),
        "tensors_identical": int(sum(d == 0.0 for d in diffs.values())),
        "colleague_record": {k: rec.get(k) for k in ("n_train", "n_select", "steps", "seed", "threads", "train_source", "select_on", "test_part", "written")},
        "wall_s": time.time() - t0, "train_time_s": fitted["train_time_s"], "load_average": os.getloadavg()[0], "written": time.strftime("%Y-%m-%d %H:%M:%S"),
        "largest_difference_of_a_validation_score_per_image": None,
    }
    rows = train.evaluate(train.predict(model, val_s), val_s, thr, info)
    theirs_rows = {r["sid"]: r for r in rec["validation_part"]["per_image"]}
    doc["largest_difference_of_a_validation_score_per_image"] = float(max(abs(r[k] - theirs_rows[r["sid"]][k]) for r in rows for k in ("dice", "pred_fraction", "label_fraction", "cl_f1")))
    out.write_text(json.dumps(doc, indent=1))
    print(f"{real}: {steps} steps on {len(train_s)} training images in {fitted['train_time_s']:.0f} s; loader asked for {asked}; threshold {thr} (colleague {rec['threshold']}), "
          f"validation score {score:.10f} (colleague {rec['select_score']:.10f}); weights: {doc['tensors_identical']} of {doc['tensors']} tensors identical, "
          f"largest difference of a weight {doc['largest_difference_of_a_weight']:.3g}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
