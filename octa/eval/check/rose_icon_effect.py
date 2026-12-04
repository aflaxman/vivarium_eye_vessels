"""Audit, task 5: how much of the distance to published ROSE-1 values can the icon pixels and the
threshold explain? The harness leaves the 442 pixels of the instrument's icon out of every score
and takes its threshold from five validation images; the public ROSE code scores every pixel.

The supervised U-Net of ROSE-1 superficial is trained once more with the colleague's code (seed 0,
1,500 steps; one thread, so not bit for bit the stored run, which used two) and scored four ways.
Nothing is saved but numbers: no weights, no pictures.

    python -I rose_icon_effect.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "code"))
import paths  # noqa: E402

REAL_RUNS = paths.RUNS
paths.RUNS = HERE / "out" / "extra_runs"
import datasets  # noqa: E402
import experiments as ex  # noqa: E402
import metrics  # noqa: E402
import train  # noqa: E402

extra: dict = {}
original = train.evaluate


def evaluate(probs, samples, thr, info):
    rows = original(probs, samples, thr, info)
    with_icon = [metrics.dice(p >= thr, s.target) for p, s in zip(probs, samples)]
    at_half = [metrics.dice((p >= 0.5) & s.valid, s.target & s.valid) for p, s in zip(probs, samples)]
    best = max(train.THRESHOLDS, key=lambda t: np.mean([metrics.dice((p >= t) & s.valid, s.target & s.valid) for p, s in zip(probs, samples)]))
    extra.update(dice_every_pixel=float(np.mean(with_icon)), dice_threshold_half=float(np.mean(at_half)), best_threshold_on_test=best,
                 dice_best_threshold_on_test=float(np.mean([metrics.dice((p >= best) & s.valid, s.target & s.valid) for p, s in zip(probs, samples)])),
                 label_pixels_in_icon_box=float(np.mean([(s.target & ~s.valid).sum() for s in samples])),
                 predicted_pixels_in_icon_box=float(np.mean([((p >= thr) & ~s.valid).sum() for p, s in zip(probs, samples)])))
    return rows


train.evaluate = evaluate
test = "rose1_svc"
name = "audit__sup__rose1_svc__unet__s0__one_thread"
rec = ex.supervised(test, "unet", name=name)
old = json.loads((REAL_RUNS / "sup__rose1_svc__unet__s0.json").read_text())
out = {"dice_as_the_harness_scores": rec["summary"]["dice"]["mean"], "threshold": rec["threshold"], "stored_row": old["summary"]["dice"]["mean"], **extra}
(HERE / "out" / "rose_icon_effect.json").write_text(json.dumps(out, indent=1))
print("AUDIT rose icon:", json.dumps(out), flush=True)
