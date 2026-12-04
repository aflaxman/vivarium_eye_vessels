"""The networks of the design: one field after the other, each in a process of its own.

    python make_networks.py OUT_DIR [WORK_DIR]

OUT_DIR gets the 3 mm fields at the fovea of the eyes 6001 to 6008 and the 6 mm field of eye 6001
(SEED_fovea3mm, 6001_fovea6mm: nodes and segments as parquet, the description as json, the layers
as npz) and builds.json with the time and the peak memory of every build. WORK_DIR, if given, gets
the 4 mm fields at (0.5, 0) that hold the window of 1 x 1 mm at 2 mm nasal (SEED_m4), which the
measurements of the anatomy targets need. A field that is already there is not built again.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEEDS = range(6001, 6009)


def build(seed: int, side: float, prefix: Path, centre: tuple[float, float] = (0.0, 0.0)) -> dict | None:
    if prefix.with_suffix(".json").exists() and Path(f"{prefix}_segments.parquet").exists():
        return None
    done = subprocess.run([sys.executable, str(HERE / "make_one.py"), str(seed), str(side), str(prefix), str(centre[0]), str(centre[1])],
                          capture_output=True, text=True, check=True)
    return json.loads(done.stdout.strip().splitlines()[-1])


if __name__ == "__main__":
    out = Path(sys.argv[1])
    work = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    out.mkdir(parents=True, exist_ok=True)
    log_path = out / "builds.json"
    log = json.loads(log_path.read_text()) if log_path.exists() else {}
    jobs = [(seed, 3.0, out / f"{seed}_fovea3mm", (0.0, 0.0)) for seed in SEEDS] + [(6001, 6.0, out / "6001_fovea6mm", (0.0, 0.0))]
    if work is not None:
        work.mkdir(parents=True, exist_ok=True)
        jobs += [(seed, 4.0, work / f"{seed}_m4", (0.5, 0.0)) for seed in SEEDS]
    for seed, side, prefix, centre in jobs:
        row = build(seed, side, prefix, centre)
        if row is not None:
            if prefix.parent == out:
                log[prefix.name] = {k: row[k] for k in ("seed", "side", "centre", "nodes", "segments", "seconds", "peak_mb", "taken_out_mm", "beds")}
                log_path.write_text(json.dumps(log, indent=1) + "\n")
            print(prefix.name, row["seconds"], "s", row["peak_mb"], "MB", flush=True)
