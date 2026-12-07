"""Scratch of the second pass of the harness: one training job twice, 30 steps, with the
loss written at every step: the same curve, the same loss on the fixed windows and the
same digest of the weights?

    python twice.py ARM OUT_JSON      # eye 6001, scans 0 and 1, seed 0, two threads
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[3] / "harness"
sys.path.insert(0, str(HARNESS))
import places  # noqa: E402
import train  # noqa: E402

STEPS = 30


def main(arm: str, out: str) -> int:
    places.guard("train")
    train.LOG_EVERY = 1
    scratch = Path(tempfile.mkdtemp(dir=Path(out).parent, prefix="twice_"))
    try:
        fields = (7001,) if arm == "N" else (6001,)
        scans = (0,) if arm == "N" else (0, 1)
        runs = [
            train.train(arm, 0, steps=STEPS, out=scratch / name, fields=fields, scans=scans)
            for name in ("first", "second")
        ]
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    curves = [[row["total"] for row in run["curve"]] for run in runs]
    found = {
        "script": "followup/work/harness_pass/twice.py",
        "arm": arm,
        "seed": 0,
        "generator_seed": runs[0]["generator_seed"],
        "steps": STEPS,
        "files": [entry["file"] for entry in runs[0]["files"]],
        "losses_written": len(curves[0]),
        "same_loss_curve": curves[0] == curves[1],
        "same_loss_on_the_fixed_windows": runs[0]["fixed_windows_lumen_loss"]
        == runs[1]["fixed_windows_lumen_loss"],
        "weights_sha256": [run["weights_sha256"] for run in runs],
        "same_weights": runs[0]["weights_sha256"] == runs[1]["weights_sha256"],
        "seconds_a_step_median": [run["seconds_a_step_median"] for run in runs],
        "started": [run["started"] for run in runs],
        "load_average": [run["load_average"] for run in runs],
    }
    Path(out).write_text(json.dumps(found, indent=1))
    print(
        f"{arm}: {STEPS} steps twice; same curve {found['same_loss_curve']}, same weights "
        f"{found['same_weights']} ({found['weights_sha256'][0][:16]}...), "
        f"{found['seconds_a_step_median']} s a step"
    )
    return 0 if found["same_loss_curve"] and found["same_weights"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
