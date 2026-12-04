import json, sys, numpy as np
import grow
from common import VARIANTS
from vivarium_eye_vessels.retina import plexus
snapshot, _ = grow.developed(6001, False)
params = json.loads((VARIANTS / "Xm2_s20.json").read_text())["plexus"]
orig = plexus._take_back
def watched(tree, mesh, pen, p, stage, before, held, cap, limits):
    try:
        return orig(tree, mesh, pen, p, stage, before, held, cap, limits)
    except RuntimeError:
        par_before, _ = before
        moved = tree.par != par_before
        grown = tree.attached & ~held & (tree.par >= 0) & (tree.flow >= p["refine_below"])
        over = np.flatnonzero(held & (tree.flow > limits["high"]))
        under = np.flatnonzero(held & (tree.flow < limits["low"]))
        print("movers", int(moved.sum()), "grown", int(grown.sum()), "over", over, "under", under)
        for h in list(over) + list(under):
            print(" held", h, "flow", tree.flow[h], "low", limits["low"][h], "high", limits["high"][h], "tin", limits["tin"][h], "tout", limits["tout"][h], "par", tree.par[h], "fixed", tree.fixed[h])
        for g in np.flatnonzero(grown)[:5]:
            print(" grown", g, "flow", tree.flow[g], "par", tree.par[g], "par before", par_before[g], "held", held[g])
        raise
plexus._take_back = watched
grow.closed(snapshot, params)
