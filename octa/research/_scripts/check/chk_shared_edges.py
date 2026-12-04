"""How often does an eye keep a plexus edge that an arterial and a venous vessel share?
Growth only. python chk_shared_edges.py FIRST LAST -> out/shared_edges_FIRST_LAST.json"""
import json, sys, time
from vivarium_eye_vessels.retina import plexus
first, last = int(sys.argv[1]), int(sys.argv[2])
out = {}
for seed in range(first, last + 1):
    t0 = time.perf_counter()
    state = plexus.run(seed)
    out[seed] = {"shared_edges_left": int(state["shared_edges_left"]), "steps": int(state["step"]), "sites": int(len(state["pts"])), "seconds": time.perf_counter() - t0}
    json.dump(out, open(f"out/shared_edges_{first}_{last}.json", "w"))
