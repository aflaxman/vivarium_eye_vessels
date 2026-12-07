"""Check C3, and C1 and C2 beside it, on the family as built in scan 0 of every simulated
prototype eye: does the stack as the chain computes it hold a sample without noise on the
grid of the experiment? No truth is needed for these three checks.

Usage: as_built_c3.py OUT_JSON EYE[,EYE...] [FAMILY]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import checks  # noqa: E402
import volumes  # noqa: E402

NETWORKS = HERE.parents[2] / "octa" / "round3" / "combined" / "networks"


def main(out: str, eyes: list[int], family: str) -> None:
    rows = []
    for number in eyes:
        eye = volumes.open_eye(NETWORKS / f"eye{number}_3mm_fovea")
        made = volumes.scan(eye, family, 0)
        c3 = checks.c3(made.noise, made.zone, made.signal)
        c1 = checks.c1(made.tail, made.tail_free, made.flow)
        c2 = checks.c2(made.noise, made.zone, made.chain["zone_noise"])
        share = c3["share_of_voxels_with_noise"]
        outer_end = np.maximum(eye.scene.zones[1].bottom_um, 0.0)
        row = {
            "script": "volumes/as_built_c3.py",
            "eye": number,
            "q": 0,
            "family": family,
            "instrument_seed": made.physics["instrument_seed"],
            "C3_passes": c3["passes"],
            "C3_least_share_found": c3["least_share_found"],
            "C3_least_share_asked": c3["least_share_asked"],
            "C3_a_quarter_of_the_fullest_sample_of_all": 0.25 * max(share),
            "C3_share_of_voxels_with_noise": share,
            "C3_share_of_the_last_sample_below_the_zones": c3[
                "share_of_the_last_sample_below_the_zones"
            ],
            "C3_below_the_zones_share_with_noise_exactly_0": c3.get(
                "below_the_zones_share_with_noise_exactly_0"
            ),
            "C3_below_the_zones_share_with_signal_exactly_0": c3.get(
                "below_the_zones_share_with_signal_exactly_0"
            ),
            "end_of_the_outer_zone_um_least_median_greatest": [
                round(float(v), 1)
                for v in (outer_end.min(), np.median(outer_end), outer_end.max())
            ],
            "C1_passes": c1["passes"],
            "C1_largest_correlation_of_grain": c1["largest_correlation_of_grain"],
            "C1_largest_correlation_of_grain_where_tail_is_above_flow": c1[
                "largest_correlation_of_grain_where_tail_is_above_flow"
            ],
            "C2_passes": c2["passes"],
            "C2_largest_rank_correlation_of_neighbours": c2[
                "largest_rank_correlation_of_neighbours"
            ],
        }
        rows.append(row)
        print(
            json.dumps({k: v for k, v in row.items() if k != "C3_share_of_voxels_with_noise"})
        )
        sys.stdout.flush()
        with open(out, "w") as handle:
            json.dump(rows, handle, indent=1)


if __name__ == "__main__":
    main(
        sys.argv[1],
        [int(v) for v in sys.argv[2].split(",")],
        sys.argv[3] if len(sys.argv) > 3 else "as_built",
    )
