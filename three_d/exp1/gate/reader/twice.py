"""Run one training of arm R, seed 0, for 30 steps on eye 6001 (random, scans 0 and 1)
with the loss written at every step, and print its curve and the digest of its weights."""

from __future__ import annotations

import json
import sys
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[2] / "harness"
sys.path.insert(0, str(HARNESS))

import places  # noqa: E402

places.guard("train")
import train  # noqa: E402

train.LOG_EVERY = 1
record = train.train(sys.argv[2], 0, 30, Path(sys.argv[1]), (6001,), (0, 1))
print(
    json.dumps(
        {
            "weights_sha256": record["weights_sha256"],
            "fixed_windows_lumen_loss": record["fixed_windows_lumen_loss"],
            "seconds_a_step_median": record["seconds_a_step_median"],
            "seconds": record["seconds"],
            "load_average": record["load_average"],
            "threads": record["threads"],
            "curve_total": [row["total"] for row in record["curve"]],
        }
    )
)
