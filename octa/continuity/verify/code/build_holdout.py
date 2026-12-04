"""The network of an eye the model part never used (lobules, eye 6006), built again with solved flow by the
design's own prototype code, into work/nets of this part (the trains of the model part need the vessels of a
solved system). The grown eye is read from a copy of round2/sprouts/cache/eye6006.pkl in work/eyes of this part,
so nothing is written beside the prototype. The geometry is compared with the stored tables.
    python build_holdout.py
"""
import json, sys, time
from pathlib import Path
import numpy as np
import pandas as pd
HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parents[1]
design, seed = "lobules", 6006
sys.path.insert(0, str(OCTA / "round2" / design / "proto"))
import grow
grow.CACHE = HERE / "work" / "eyes"
import assemble
out_dir = HERE / "work" / "nets"
name = f"{design}_{seed}_3"
start = time.time()
made = assemble.make(seed, (0.0, 0.0), 3.0, prefix=out_dir / name, flow=True)
nodes, segments = made["nodes"], made["segments"]
old = pd.read_parquet(OCTA / "round2" / design / "networks" / f"{seed}_fovea3mm_segments.parquet")
old_nodes = pd.read_parquet(OCTA / "round2" / design / "networks" / f"{seed}_fovea3mm_nodes.parquet")
same = len(old) == len(segments) and all(np.array_equal(old[c].to_numpy(), segments[c].to_numpy()) for c in ("a", "b", "bed", "role", "kind")) and np.allclose(old["radius"], segments["radius"], rtol=0, atol=1e-12) and np.allclose(old_nodes[["x", "y", "depth"]].to_numpy(), nodes[["x", "y", "depth"]].to_numpy(), rtol=0, atol=1e-12)
info = {"name": name, "seconds": round(time.time() - start, 1), "segments": int(len(segments)), "same_geometry_as_stored": bool(same), "segments_with_flow": int(np.isfinite(segments["flow"].to_numpy()).sum())}
(out_dir / f"{name}.build.json").write_text(json.dumps(info, indent=1) + "\n")
print(info)
