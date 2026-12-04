import json, sys, time, traceback
sys.path.insert(0, sys.argv[1])
import numpy as np
import measure as m
import build, layers as layer_model
from grow import grown
t = time.time()
g = m.Graph.load("2001_fovea3")
print("loaded", round(time.time() - t, 1), g.meta["seconds"], g.meta["peak_memory_mb"])
print(sorted(g.meta.keys()))
print("wiring keys", sorted(g.meta["wiring"].keys()))
print("flow keys", sorted(g.meta["flow"].keys()))
print("ROLE_NAMES" , getattr(build, "ROLE_NAMES", None))
L = layer_model.Layers(2001, grown(2001)[0]["anat"])
for name, fn in (("lumens", lambda: m.lumens(g)), ("pathways", lambda: m.pathways(g, 2001)), ("collecting", lambda: m.collecting_venules(g)),
                 ("depths", lambda: m.bed_depths(g, (-1.0, 0.0))), ("model_depths", lambda: m.model_depths(L)), ("icp_limits", lambda: m.icp_limits(L, build.PARAMS["min_density"])),
                 ("icp_on_graph", lambda: m.icp_on_graph(g, L)), ("rpc", lambda: m.rpc_against_nfl(g, L)), ("free_zone", lambda: m.free_zone(g, L)), ("flows", lambda: m.flows(g)), ("strands", lambda: m.strands(g))):
    t = time.time()
    try:
        out = fn()
        print("==", name, round(time.time() - t, 1), "s")
        print(json.dumps(out, indent=1, default=float)[:3000])
    except Exception:
        print("== FAILED", name)
        traceback.print_exc()
