"""Verification, part 1: the count on the NETWORKS themselves (not the node tables), with my own code: drawn
pieces of the three-dimensional network of a 3 mm field that cross a circle about the fovea, by the lumen of
the piece, in the superficial slab of Triton and AngioVue (bed labels 0 and 1) and in the deep slab (2, 3, 4),
as delivered and under the rule. Eyes 6001 to 6008, three designs.

    run.sh verify/code/network_circles.py  -> printed; verify/work/network_circles.json
"""
import json, pickle, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parent.parent
sys.path.insert(0, str(HERE.parent / "code"))
import twigs as T
PREFIX = {"lobules": str(OCTA / "round2/lobules/networks/{eye}_fovea3mm"), "fitted": str(OCTA / "round2/fitted/networks/{eye}_fovea3mm"), "sprouts": str(OCTA / "round2/sprouts/networks/eye{eye}_3mm_fovea")}
RADII = (0.45, 0.6, 0.8, 1.0, 1.2)

def count(net):
    seg, nodes = net.segments, net.nodes
    drawn = np.isin(seg["role"].to_numpy(), [k for k, n in enumerate(net.meta["roles"]) if n in ("drawn vessel", "pathway vessel")])
    a, b = seg["a"].to_numpy()[drawn], seg["b"].to_numpy()[drawn]
    r = np.hypot(nodes["x"].to_numpy(float), nodes["y"].to_numpy(float))
    lumen = 2000.0 * seg["radius"].to_numpy(float)[drawn]
    bed = seg["bed"].to_numpy()[drawn]
    out = {}
    for radius in RADII:
        cross = (r[a] - radius) * (r[b] - radius) < 0
        sup = cross & np.isin(bed, (0, 1))
        out[f"{radius:.2f}"] = {"all": int(sup.sum()), "ge15": int((sup & (lumen >= 15)).sum()), "ge20": int((sup & (lumen >= 20)).sum()), "ge25": int((sup & (lumen >= 25)).sum()), "lt15": int((sup & (lumen < 15)).sum()), "deep_all": int((cross & ~np.isin(bed, (0, 1))).sum()), "deep_ge15": int((cross & ~np.isin(bed, (0, 1)) & (lumen >= 15)).sum())}
    return out

result = {}
for design in PREFIX:
    per = {}
    for eye_id in range(6001, 6009):
        net = T.load(PREFIX[design].format(eye=eye_id))
        eye = pickle.loads((HERE / "work" / "eyes" / f"eye{eye_id}.pkl").read_bytes())
        for rule in ("T0", "T6@20", "T6+T3@20"):
            per.setdefault(rule, []).append(count(T.apply(net, rule, eye)))
    result[design] = per
    print(f"=== {design}, 8 eyes: drawn pieces of the network across a circle, superficial slab (beds 0 and 1): all / below 15 / 15 um and more / 20 um and more; and in the deeper beds: all / 15 um and more")
    for rule, rows in per.items():
        print(f"  {rule:9s} " + " | ".join(f"{c} mm: {np.mean([x[c]['all'] for x in rows]):.1f} / {np.mean([x[c]['lt15'] for x in rows]):.1f} / {np.mean([x[c]['ge15'] for x in rows]):.1f} / {np.mean([x[c]['ge20'] for x in rows]):.1f}; deep {np.mean([x[c]['deep_all'] for x in rows]):.1f} / {np.mean([x[c]['deep_ge15'] for x in rows]):.1f}" for c in ("0.60", "0.80", "1.00", "1.20")))
(HERE / "work" / "network_circles.json").write_text(json.dumps(result) + "\n")
