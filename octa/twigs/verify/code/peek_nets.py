"""Look at the networks of the three designs of round 2 (eye 6001, 3 mm): columns, roles, meta keys."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
O = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
for name, prefix in (("lobules", O / "round2/lobules/networks/6001_fovea3mm"), ("fitted", O / "round2/fitted/networks/6001_fovea3mm"), ("sprouts", O / "round2/sprouts/networks/eye6001_3mm_fovea")):
    nodes = pd.read_parquet(str(prefix) + "_nodes.parquet"); seg = pd.read_parquet(str(prefix) + "_segments.parquet")
    meta = json.loads(Path(str(prefix) + ".json").read_text())
    print("=====", name, len(nodes), "nodes", len(seg), "segments")
    print(" node cols", list(nodes.columns), nodes.dtypes.astype(str).to_dict())
    print(" seg cols", {c: str(t) for c, t in seg.dtypes.items()})
    print(" meta keys", list(meta.keys()))
    for k in ("format_version", "version", "seed", "roles", "field", "traits", "beds", "kinds", "twig_rule"):
        if k in meta: print("  ", k, ":", json.dumps(meta[k])[:400])
    if "units" in meta: print("   units:", len(meta["units"]), json.dumps(meta["units"][0])[:300])
    if "role" in seg:
        print(" role x kind x bed counts:"); print(seg.groupby(["role", "kind", "bed"]).size().to_string())
    d = 2000 * seg["radius"]
    print(" lumen um by kind: ", seg.assign(d=d).groupby("kind")["d"].describe()[["count", "min", "50%", "max"]].round(2).to_dict("index"))
    with np.load(str(prefix) + "_layers.npz") as z: print(" layers", {k: z[k].shape for k in z.files})
