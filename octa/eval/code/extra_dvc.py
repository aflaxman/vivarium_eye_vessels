"""Is the all-label reference of ROSE-1 deep under-trained? Two extra runs (records extra__*).

    python -I extra_dvc.py

1. extra__sup__rose1_dvc__unet__steps3000: as the reference row, with twice the steps.
2. extra__sup_pretrained__rose1_dvc__unet: all 25 training labels, starting from the weights trained
   on the earlier simulator's set (learning rate 3e-4, 1,500 steps, threshold from the validation part).
Neither is a row of the tables; protocol.md quotes them.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datasets  # noqa: E402
import experiments as ex  # noqa: E402
import train  # noqa: E402

test = "rose1_dvc"
info = datasets.INFO[test]
a = ex.supervised(test, "unet", steps=3000, name="extra__sup__rose1_dvc__unet__steps3000")
name = "extra__sup_pretrained__rose1_dvc__unet"
if train.have(name):
    b = train.load_record(name)
else:
    b = train.run_and_score(name, info, "unet", list(ex.real(test, "train")), list(ex.real(test, "val")), list(ex.real(test, "test")),
                            ex.STEPS_FULL[test], ex.LR_FINETUNE, ex.SEED,
                            {"stage": "extra", "train_source": "all real labels after pre-training on kreitner"},
                            init_weights=ex.weights_path("kreitner", test, "unet"))
for r in (a, b):
    s = r["summary"]
    print(r["name"], {k: round(s[k]["mean"], 3) for k in ("cl_f1", "cl_recall", "cl_precision", "zone_cl_f1", "dice_rose_tol", "pred_fraction")},
          "thr", r["threshold"], "train %.0f s" % r["train_time_s"])
