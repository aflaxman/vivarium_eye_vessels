"""Landmarks and traits of the eyes used (the grown eye and the prototype's layer model): disc centre and radius, the
avascular zone, the traits that set the amount of the bed. python jm_eyes.py OUT.json SEED..."""
import json, sys
import numpy as np
import grow, layers as L
from plan import eye_plan
out = {}
for s in sys.argv[2:]:
    s = int(s); state, nodes = grow.grown(s); a = state["anat"]
    tr = eye_plan(s)["traits"]
    row = dict(disc=[float(a["disc"][0]), float(a["disc"][1])], disc_radius=float(a["disc_radius"]), cup_radius=float(a["cup_radius"]),
               faz_radius=float(a["eye"]["faz_radius"]) if "eye" in a else None, traits={k: (float(v) if np.isscalar(v) else [float(x) for x in np.ravel(v)][:4]) for k, v in tr.items() if k in ("disc", "density", "density_bed_0", "nfl_scale", "faz_radius", "faz_area", "lumen", "capillary_lumen")},
               trait_names=sorted(tr.keys()), drawn_nodes=int(len(nodes)))
    out[s] = row
    print(s, "disc", [round(v, 4) for v in row["disc"]], "r", round(row["disc_radius"], 3), "faz r", row["faz_radius"], {k: (round(v, 3) if isinstance(v, float) else v) for k, v in row["traits"].items() if k != "disc"}, "plan disc", [repr(float(x)) for x in np.ravel(tr["disc"])][:2])
json.dump(out, open(sys.argv[1], "w"), indent=1)
