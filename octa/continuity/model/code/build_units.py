"""Networks of the round 1 design 'units' (flow solved by the design itself) for the eyes of round 2, built
by the design's own code (nothing of it is changed), into work/nets/units_<seed>_3.

    python build_units.py SEED [SEED ...]

Seed 2001 is a check: its tables must be the ones stored in design/units/networks.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parents[1]
sys.path.insert(0, str(OCTA / "design" / "units" / "proto"))
import grow  # noqa: E402

grow.CACHE = HERE / "work" / "eyes"
import assemble  # noqa: E402

out_dir = HERE / "work" / "nets"
for seed in map(int, sys.argv[1:]):
    name = f"units_{seed}_3"
    if (out_dir / f"{name}.build.json").exists():
        continue
    start = time.time()
    made = assemble.make(seed, (0.0, 0.0), 3.0, 0.6, prefix=out_dir / name)
    segments, nodes = made["segments"], made["nodes"]
    info = {"name": name, "seconds": round(time.time() - start, 1), "segments": int(len(segments)), "segments_with_flow": int(np.isfinite(segments["flow"]).sum()), "unsolved_units": made["meta"]["unsolved_units"]}
    stored = OCTA / "design" / "units" / "networks" / f"{seed}_fovea3mm_segments.parquet"
    if stored.exists():
        old = pd.read_parquet(stored)
        old_nodes = pd.read_parquet(str(stored).replace("_segments", "_nodes"))
        info["same_as_stored"] = bool(len(old) == len(segments) and all(np.array_equal(old[c].to_numpy(), segments[c].to_numpy()) for c in ("a", "b", "bed", "role", "kind")) and np.allclose(old["radius"], segments["radius"], rtol=0, atol=1e-12) and np.allclose(old["flow"], segments["flow"], rtol=1e-9, atol=0, equal_nan=True) and np.allclose(old_nodes[["x", "y", "depth"]].to_numpy(), nodes[["x", "y", "depth"]].to_numpy(), rtol=0, atol=1e-12))
    (out_dir / f"{name}.build.json").write_text(json.dumps(info, indent=1) + "\n")
    print(info, flush=True)
