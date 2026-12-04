"""Is the step budget of the few-label runs enough for training from scratch? (records pilot__few__*)"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datasets  # noqa: E402
import experiments as ex  # noqa: E402
import train  # noqa: E402

test = sys.argv[1]
info = datasets.INFO[test]
pool = list(ex.real(test, "train"))
for k in (1, 5):
    chosen = datasets.subset(pool, datasets.few_label_draw(test, k, 0))
    for mult in (1, 2, 4):
        steps = (100 + 40 * k) * mult
        name = f"pilot__few__{test}__unet__k{k}__steps{steps}"
        if train.have(name):
            rec = train.load_record(name)
        else:
            rec = train.run_and_score(name, info, "unet", chosen, chosen, list(ex.real(test, "test")), steps, ex.LR_SCRATCH, 100,
                                      {"stage": "pilot"})
        s = rec["summary"]
        print(f"{test} k={k} steps={steps}: dice {s['dice']['mean']:.4f} cldice {s['cldice']['mean']:.4f} clF1 {s['cl_f1']['mean']:.4f} "
              f"pred/label {s['pred_fraction']['mean']:.3f}/{s['label_fraction']['mean']:.3f} thr {rec['threshold']} "
              f"train {rec['train_time_s']:.0f} s eval {rec['eval_time_s']:.1f} s", flush=True)
