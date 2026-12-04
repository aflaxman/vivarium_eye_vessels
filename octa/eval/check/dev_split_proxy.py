"""Audit: could a simulated set be judged on real images OTHER than the test images while a
simulator is being developed? The label-free networks never saw a real label, so the real
training and validation parts are untouched by them. Here the saved networks of the earlier
simulator are scored on those parts (their threshold as stored, from simulated images) and set
beside their stored test scores. No training.

    python -I dev_split_proxy.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "code"))
import datasets  # noqa: E402
import models  # noqa: E402
import train  # noqa: E402

torch.set_num_threads(1)
lines = []
for tag, test, net in (("kreitner", "giarratano", "unet"), ("kreitner", "giarratano", "frnet"), ("kreitner", "octa500_3m", "unet"),
                       ("kreitner", "octa500_3m", "frnet"), ("kreitnerstroke", "octa500_3m", "unet"), ("kreitner", "rose1_svc", "unet")):
    rec = json.loads((HERE.parent / "runs" / f"sim__{tag}__{test}__{net}__s0.json").read_text())
    info = datasets.INFO[test]
    model = models.build(net)
    model.load_state_dict(torch.load(HERE.parent / "weights" / f"{tag}__{test}__{net}__s0.pt", map_location="cpu", weights_only=True))
    dev = datasets.load(test, "train") + datasets.load(test, "val")
    rows = train.evaluate(train.predict(model, dev), dev, rec["threshold"], info)
    d = np.array([r["dice"] for r in rows])
    c = np.array([r["cldice"] for r in rows])
    t = (f"{tag:14s} {test:11s} {net:5s}: real training and validation part (n = {len(dev)}): Dice {d.mean():.3f} +- {d.std(ddof=1):.3f}, clDice {c.mean():.3f}; "
         f"test part (n = {rec['n_test']}, stored): Dice {rec['summary']['dice']['mean']:.3f} +- {rec['summary']['dice']['sd']:.3f}, clDice {rec['summary']['cldice']['mean']:.3f}")
    print(t, flush=True)
    lines.append(t)
for test in ("giarratano", "rose1_svc", "octa500_3m"):
    for method in ("adaptive_threshold", "vesselness"):
        rec = json.loads((HERE.parent / "runs" / f"filter__{test}__{method}.json").read_text())
        t = f"filter {method:18s} {test:11s}: training images {rec['train_score']:.3f} (parameters chosen on them); test part {rec['summary']['dice']['mean']:.3f}"
        print(t)
        lines.append(t)
(HERE / "out" / "dev_split_proxy.log").write_text("\n".join(lines) + "\n")
