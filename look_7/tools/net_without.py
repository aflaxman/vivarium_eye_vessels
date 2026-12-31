"""net_without.py IN_PATTERN OUT EYES RULE : networks with some vessels gone (a trial on finished pickles). RULE: "bed2" the capillaries of the intermediate bed, "bed2+between" these and the capillaries between beds, "between", "bed2:F" the intermediate bed with the share F of its area."""
import os, pickle, sys
import numpy as np
pattern, out, eyes, rule = sys.argv[1:5]; os.makedirs(out, exist_ok=True)
for e in eyes.split(","):
    nd, sg, meta, grid = pickle.load(open(pattern.replace("*", e), "rb")); bed, role = sg["bed"].to_numpy(), sg["role"].to_numpy(); share = 0.0; what = rule
    if ":" in rule: what, f = rule.split(":"); share = float(f)
    m = np.zeros(len(sg), bool)
    if "bed2" in what: m |= (bed == 2) & np.isin(role, (7, 9))
    if "between" in what: m |= role == 11
    sg = sg.copy()
    if share > 0: r = sg["radius"].to_numpy(float).copy(); r[m] *= np.sqrt(share); sg["radius"] = r.astype(sg["radius"].dtype)
    else: sg = sg[~m].reset_index(drop=True)
    pickle.dump((nd, sg, meta, grid), open(f"{out}/pk_{e}.pkl", "wb")); print(e, int(m.sum()), "of", len(m))
