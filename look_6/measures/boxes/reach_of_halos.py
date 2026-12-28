"""One field with several halos, each held against the widest: how far inside the border of its own
box of the lines the lines, their lumens and the factor for what drains are not yet those of the
widest box.

reach_of_halos.py NAME HALO ... (the last is the widest)"""
import pickle
import sys

import fields_of as f
from compare import compare, pieces, told
from part4 import against

name, halos = sys.argv[1], sys.argv[2:]
done = {h: pickle.load(open(f"{f.OUT}/{name}_h{h}.pkl", "rb")) for h in halos}
wide = done[halos[-1]]
for h in halos[:-1]:
    d = done[h]
    box = d["laid_in"]
    begins = d["saved"][0] - box[0]
    a, b = d["raw"][3], wide["raw"][3]
    lines = against(a, b, box, {"lumen": (a["radius"], b["radius"])})
    a, b = d["drains"], wide["drains"]
    factor = against(a, b, box, {"factor": (a["after"] / a["before"], b["after"] / b["before"])})
    v = factor.get("factor >1e-9", [0, 0, 0, 0, 0])
    print("   deep lumens of lines:", {k: [round(u, 4) for u in w[1:]] for k, w in lines.items() if k.startswith("lumen >")}, "factor:", {k: [round(u, 4) for u in w[1:]] for k, w in factor.items() if k.startswith("factor >")})
    p, q = (pieces(e["net"], d["saved"], edge=-1.0) for e in (d, wide))
    found = compare(p, q)
    print(f"{name}, halo {h} against {halos[-1]}: what is saved begins {begins:.2f} mm inside; deep lines {lines['innermost'][0]:.2f}, their lumens {lines['lumen >1e-9'][1]:.2f}, factor {v[1]:.2f} mm inside, at ({v[2]:.3f}, {v[3]:.3f}); in what is saved {len(found['alone'][0])} and {len(found['alone'][1])} pieces alone, {len(found['differs'])} other lumens")
