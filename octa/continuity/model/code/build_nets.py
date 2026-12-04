"""Networks with solved flow: lobules and sprouts of round 2 built again with `flow=True` by their own
prototype code (nothing of it is changed), into work/nets/<design>_<seed>_3.

    python build_nets.py lobules|sprouts SEED [SEED ...]

The geometry must be the stored one: the script compares a, b, radius, bed and role with the tables in
round2/<design>/networks and says so in work/nets/<name>.build.json.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parents[1]
design = sys.argv[1]
sys.path.insert(0, str(OCTA / "round2" / design / "proto"))
import grow  # noqa: E402

grow.CACHE = HERE / "work" / "eyes"  # the prototypes cache grown eyes beside their own code: kept inside this part instead
import assemble  # noqa: E402

STORED = {"lobules": "{seed}_fovea3mm", "sprouts": "eye{seed}_3mm_fovea"}[design]
out_dir = HERE / "work" / "nets"
out_dir.mkdir(parents=True, exist_ok=True)
for seed in map(int, sys.argv[2:]):
    name = f"{design}_{seed}_3"
    if (out_dir / f"{name}.build.json").exists():
        continue
    start = time.time()
    made = assemble.make(seed, (0.0, 0.0), 3.0, prefix=out_dir / name, flow=True)
    nodes, segments = made["nodes"], made["segments"]
    old = pd.read_parquet(OCTA / "round2" / design / "networks" / f"{STORED.format(seed=seed)}_segments.parquet")
    old_nodes = pd.read_parquet(OCTA / "round2" / design / "networks" / f"{STORED.format(seed=seed)}_nodes.parquet")
    same = len(old) == len(segments) and all(np.array_equal(old[c].to_numpy(), segments[c].to_numpy()) for c in ("a", "b", "bed", "role", "kind")) and np.allclose(old["radius"], segments["radius"], rtol=0, atol=1e-12) and np.allclose(old_nodes[["x", "y", "depth"]].to_numpy(), nodes[["x", "y", "depth"]].to_numpy(), rtol=0, atol=1e-12)
    flow = segments["flow"].to_numpy()
    info = {"name": name, "seconds": round(time.time() - start, 1), "segments": int(len(segments)), "same_geometry_as_stored": bool(same), "segments_with_flow": int(np.isfinite(flow).sum()), "unsolved_units": made["meta"].get("unsolved_units")}
    (out_dir / f"{name}.build.json").write_text(json.dumps(info, indent=1) + "\n")
    print(info, flush=True)
