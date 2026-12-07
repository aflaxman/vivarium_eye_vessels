"""How strong the tail of a formed family is under vessels of each calibre: the grain
T / t of the voxels with a noise-free tail t of 0.05 V or more, by the calibre of the
widest source above in the A-scan. A grain far below the mean of a look says that the tail
took the looks of a source that the A-scan no longer reads.

Usage: tail_under_wide.py OUT_JSON EYE Q FAMILY[,FAMILY...]

Simulated prototype eye only; the seeds are the protocol's.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import volumes  # noqa: E402

NETWORKS = HERE.parents[2] / "octa" / "round3" / "combined" / "networks"
BINS_UM = [(0.2, 10.0), (10.0, 20.0), (20.0, 40.0), (40.0, 1000.0)]
LEAST_TAIL_V = 0.05


def main(out: str, number: int, q: int, families: list[str]) -> None:
    eye = volumes.open_eye(NETWORKS / f"eye{number}_3mm_fovea")
    calibre = volumes.calibre_map(eye)
    above = np.zeros_like(calibre)
    above[1:] = np.maximum.accumulate(calibre, axis=0)[:-1]
    rows = []
    for family in families:
        made = volumes.scan(eye, family, q, with_chain=False)
        strong = made.tail_free >= LEAST_TAIL_V
        for low, high in BINS_UM:
            use = strong & (above >= low) & (above < high)
            if use.sum() < 100:
                continue
            grain = made.tail[use].astype(np.float64) / made.tail_free[use]
            row = {
                "script": "volumes/tail_under_wide.py",
                "eye": number,
                "q": q,
                "family": family,
                "instrument_seed": made.physics["instrument_seed"],
                "generator_seed": made.physics["generator_seed"],
                "tail_looks": made.physics.get("tail_looks"),
                "widest_source_above_um": [low, high],
                "voxels_with_t_of_0.05_v_or_more": int(use.sum()),
                "mean_of_t_v": round(float(made.tail_free[use].mean()), 4),
                "mean_of_T_v": round(float(made.tail[use].mean()), 4),
                "mean_grain": round(float(grain.mean()), 4),
                "median_grain": round(float(np.median(grain)), 4),
                "share_of_grain_below_0.1": round(float((grain < 0.1).mean()), 4),
            }
            rows.append(row)
            print(json.dumps(row), flush=True)
    with open(out, "w") as handle:
        json.dump(rows, handle, indent=1)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4].split(","))
