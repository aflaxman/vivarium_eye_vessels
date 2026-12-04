"""Audit: two things the tables do not show for the rows "simulated set only".

    python -I sim_seed_and_steps.py seed  TEST SEED     the stored run again with another seed (2,000 steps)
    python -I sim_seed_and_steps.py steps TEST STEPS    the stored run with more steps (seed 0)

Uses the colleague's train.run_and_score and simset.load unchanged; records go to
check/out/extra_runs/, no weights are saved. The test images are scored once per run, as in the
tables; nothing is selected by these scores.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "code"))
import paths  # noqa: E402

REAL_RUNS = paths.RUNS
SIMSET = paths.SIMSETS / "kreitner2024"
paths.RUNS = HERE / "out" / "extra_runs"
import datasets  # noqa: E402
import experiments as ex  # noqa: E402
import simset  # noqa: E402
import train  # noqa: E402

kind, test, value = sys.argv[1], sys.argv[2], int(sys.argv[3])
seed, steps = (value, ex.STEPS_SIM) if kind == "seed" else (0, value)
name = f"audit__sim__kreitner__{test}__unet__s{seed}__steps{steps}"
info = datasets.INFO[test]
if train.have(name):
    rec = train.load_record(name)
else:
    train_s, _ = simset.load(SIMSET, info, "train")
    val_s, _ = simset.load(SIMSET, info, "val")
    rec = train.run_and_score(name, info, "unet", train_s, val_s, datasets.load(test, "test"), steps, ex.LR_SCRATCH, seed,
                              {"stage": "audit", "train_source": "simulated set kreitner, no real label"})
old = json.loads((REAL_RUNS / f"sim__kreitner__{test}__unet__s0.json").read_text())
p = rec["primary"]
print(f"AUDIT {name}: {p} {rec['summary'][p]['mean']:.4f} (stored row, seed 0, 2,000 steps: {old['summary'][p]['mean']:.4f}); "
      f"Dice {rec['summary']['dice']['mean']:.4f} ({old['summary']['dice']['mean']:.4f}); clDice {rec['summary']['cldice']['mean']:.4f} "
      f"({old['summary']['cldice']['mean']:.4f}); predicted fraction {rec['summary']['pred_fraction']['mean']:.4f} ({old['summary']['pred_fraction']['mean']:.4f}); "
      f"threshold {rec['threshold']} ({old['threshold']}); loss at the end {rec['loss_last']:.4f} ({old['loss_last']:.4f}); train {rec['train_time_s']:.0f} s", flush=True)
