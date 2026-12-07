"""'Twice the same' for the second gate: one training of 30 steps of an arm of the queue,
with the loss written at every step, on eye 6001 (scans 0 and 1 of the cache of a few
volumes; simulated prototype eye, instrument seeds 600100 and 600101).

    twice.py ARM OUT_DIRECTORY [STEPS]

Seed 0; the generator of windows is numpy.random.default_rng([arm number, 0, steps]) as
the harness has it for a run that is not 2,000 steps long. Prints losses of the training
side only.
"""

from __future__ import annotations

import sys
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[2] / "harness"
sys.path.insert(0, str(HARNESS))
import places  # noqa: E402

places.guard("train")
import train  # noqa: E402

train.LOG_EVERY = 1
arm, out = sys.argv[1], Path(sys.argv[2])
steps = int(sys.argv[3]) if len(sys.argv) > 3 else 30
record = train.train(arm, 0, steps, out, fields=(6001,), scans=(0, 1))
print(
    arm,
    "steps",
    record["steps"],
    "generator",
    record["generator_seed"],
    "weights",
    record["weights_sha256"],
    "fixed windows lumen loss",
    record["fixed_windows_lumen_loss"],
    "median s a step",
    record["seconds_a_step_median"],
    "threads",
    record["threads"],
    "load",
    record["load_average"],
    "parameters",
    record["parameters"],
)
