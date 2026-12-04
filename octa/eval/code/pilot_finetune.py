"""Which learning rate for training further from pre-trained weights? Decided on VALIDATION parts.

    python -I pilot_finetune.py

For Giarratano and OCTA-500, k = 1 and 5 (draw 0): the U-Net pre-trained on the earlier simulator's
set is trained further on the k images with each learning rate, its threshold is taken from the k
images, and it is scored on the validation part of the set (training-side data; no test image is
read). The untouched pre-trained network is scored on the same validation images for reference.
Records: runs/pilot__ft__*.json; the table is written to eval/pilot_finetune.json.
"""
from __future__ import annotations

import json
import sys
from dataclasses import replace
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datasets  # noqa: E402
import experiments as ex  # noqa: E402
import models  # noqa: E402
import paths  # noqa: E402
import train  # noqa: E402

RATES = (1e-3, 3e-4, 1e-4)
out = {}
for test in ("giarratano", "octa500_3m"):
    info = replace(datasets.INFO[test], crop=ex.FEW_CROP)
    pool = list(ex.real(test, "train"))
    val = list(ex.real(test, "val"))
    weights = ex.weights_path("kreitner", test, "unet")
    sim = train.load_record(f"sim__kreitner__{test}__unet__s0")
    model = models.build("unet")
    model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
    rows = train.evaluate(train.predict(model, val), val, sim["threshold"], info)
    zero = train.summary(rows)[train.primary_key(info)]["mean"]
    out[test] = {"pre-trained, not trained further": zero}
    print(f"{test}: pre-trained network on the validation part: {zero:.4f}", flush=True)
    for k in (1, 5):
        chosen = datasets.subset(pool, datasets.few_label_draw(test, k, 0))
        for lr in RATES:
            name = f"pilot__ft__{test}__k{k}__lr{lr:g}"
            if train.have(name):
                rec = train.load_record(name)
            else:
                rec = train.run_and_score(name, info, "unet", chosen, chosen, val, ex.steps_few(k), lr, 100,
                                          {"stage": "pilot", "scored_on": "validation part"}, init_weights=weights)
            score = rec["summary"][rec["primary"]]["mean"]
            out[test][f"k={k}, lr={lr:g}"] = score
            print(f"{test} k={k} lr={lr:g}: validation {rec['primary']} {score:.4f} thr {rec['threshold']} ({rec['train_time_s']:.0f} s)", flush=True)
(paths.EVAL / "pilot_finetune.json").write_text(json.dumps(out, indent=1))
