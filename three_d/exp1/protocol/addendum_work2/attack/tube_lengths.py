"""How long the tubes of tube field 7001 (generator [7001, 0]) are, from its network files in
``harness/cache_few/tubes``: a tube is a chain of pieces that share nodes. Counted: tubes of
exactly three pieces of 10 um (30 um, the lower end to which a drawn length is set) among
the capillary tubes, and what the two readings of 'cut to 30 to 600 um' give by arithmetic.

    tube_lengths.py OUT_JSON
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

EXP = Path(__file__).resolve().parents[3]


def main(out: str) -> None:
    prefix = EXP / "harness" / "cache_few" / "tubes" / "field7001"
    segments = pd.read_parquet(str(prefix) + "_segments.parquet")
    nodes = pd.read_parquet(str(prefix) + "_nodes.parquet")
    found: dict = {
        "columns_of_segments": list(segments.columns),
        "pieces": int(len(segments)),
    }
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    xyz = nodes[[c for c in ("x", "y", "depth") if c in nodes.columns]].to_numpy()
    if xyz.shape[1] == 3:
        length_um = np.linalg.norm(xyz[a] - xyz[b], axis=1) * 1000.0
        # a tube: pieces in the order made; a new tube begins where a piece does not start
        # at the end of the piece before it
        starts = np.ones(len(a), dtype=bool)
        starts[1:] = a[1:] != b[:-1]
        tube = np.cumsum(starts) - 1
        per_tube = np.bincount(tube, weights=length_um)
        pieces = np.bincount(tube)
        found.update(
            tubes=int(per_tube.size),
            mean_tube_length_um=round(float(per_tube.mean()), 1),
            share_of_tubes_of_three_pieces=round(float((pieces == 3).mean()), 4),
            share_of_tubes_of_29_to_31_um=round(
                float(((per_tube > 29.0) & (per_tube < 31.0)).mean()), 4
            ),
            share_of_tubes_of_599_um_or_more=round(float((per_tube >= 599.0).mean()), 4),
            share_of_tubes_under_29_um=round(float((per_tube <= 29.0).mean()), 4),
            median_piece_um=round(float(np.median(length_um)), 3),
        )
    mean = 150.0
    p_low, p_high = 1.0 - math.exp(-30.0 / mean), math.exp(-600.0 / mean)
    clip_mean = (
        30.0 * p_low
        + (mean + 30.0) * math.exp(-0.2)
        - (mean + 600.0) * p_high
        + 600.0 * p_high
    )
    span = 570.0 / mean
    redraw_mean = 30.0 + mean - 570.0 * math.exp(-span) / (1.0 - math.exp(-span))
    found["arithmetic"] = {
        "share_of_drawn_lengths_set_to_30_um_by_the_clip": round(p_low, 4),
        "share_set_to_600_um_by_the_clip": round(p_high, 4),
        "mean_length_um_clip": round(clip_mean, 1),
        "mean_length_um_drawn_again_until_inside": round(redraw_mean, 1),
    }
    Path(out).write_text(json.dumps(found, indent=1) + "\n")
    print(json.dumps(found, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
