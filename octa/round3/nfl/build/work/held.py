"""held.py SEED: which pieces of the other beds differ between the new network and the delivered one (roles; mm)."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "judge" / "code"))
import same_tissue as ST
S = Path(__file__).resolve().parents[5]
seed = sys.argv[1]
a, ma = ST.pieces(str(Path(__file__).resolve().parent.parent / "networks" / f"eye{seed}_3mm_fovea"))
b, mb = ST.pieces(str(S / "octa" / "round3" / "combined" / "networks" / f"eye{seed}_3mm_fovea"))
keys = ["x0", "y0", "z0", "x1", "y1", "z1"]
names_a, names_b = ma["roles"], mb["roles"]
out = {}
for label, s, t, names in (("in the new network and not in the delivered", a, b, names_a), ("in the delivered network and not in the new", b, a, names_b)):
    s = s[(s["bed"] != 0) | (s["role"] == 0)]
    s = s[~s["role"].isin([i for i, n in enumerate(names) if "nerve fibre bed and the superficial" in n])].reset_index(drop=True)
    d, _ = cKDTree(t[keys].to_numpy()).query(s[keys].to_numpy(), distance_upper_bound=1e-3)
    lost = s[d > ST.TOLERANCE]
    length = np.sqrt((lost["x1"] - lost["x0"]) ** 2 + (lost["y1"] - lost["y0"]) ** 2 + (lost["z1"] - lost["z0"]) ** 2)
    by = {}
    for (bed, role), g in lost.groupby(["bed", "role"]):
        by[f"{ST.BEDS[int(bed)]} / {names[int(role)]}"] = dict(pieces=int(len(g)), mm=round(float(length[g.index].sum()), 3))
    out[label] = dict(pieces=int(len(lost)), mm=round(float(length.sum()), 3), of=int(len(s)), by_bed_and_role=by)
print(seed, json.dumps(out))
(Path(__file__).resolve().parent / "same" / f"held_{seed}.json").write_text(json.dumps(out, indent=1))
