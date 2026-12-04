"""Is the eye of a seed the same with the engine of the base as with the pinned engine that grew the
prototype's eyes? Compares the cached (state, nodes) of the prototype with a growth by the base's engine."""
import pickle, sys, time
import numpy as np
import pandas as pd
from vivarium_eye_vessels.retina import network, plexus
import vivarium_eye_vessels
print("engine from", vivarium_eye_vessels.__file__)
CACHE = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/cache"
for seed in [int(s) for s in sys.argv[1:]]:
    with open(f"{CACHE}/eye{seed}.pkl", "rb") as h:
        state0, nodes0 = pickle.load(h)
    t = time.time()
    state = plexus.run(seed)
    nodes = network.vessel_network(state, seed)
    print(seed, "grown in", round(time.time() - t, 1), "s; rows", len(nodes0), len(nodes))
    print("  pts equal:", np.array_equal(state0["pts"], state["pts"]))
    if len(nodes0) == len(nodes):
        for c in nodes0.columns:
            a, b = nodes0[c].to_numpy(), nodes[c].to_numpy()
            same = np.array_equal(a, b, equal_nan=True) if a.dtype.kind == "f" else np.array_equal(a, b)
            print("  ", c, "identical" if same else f"max abs diff {np.nanmax(np.abs(a.astype(float) - b.astype(float))):.3e}")
    a0, a1 = nodes0.attrs.get("anat"), nodes.attrs.get("anat")
    print("  anat keys", sorted(a0) if a0 else None, "| same:", str(a0) == str(a1))
    print("  state anat keys", sorted(state["anat"]), "| eye", state["anat"]["eye"])
    print("  faz in anat:", "faz" in state["anat"], {k: state["anat"]["faz"][k] for k in ("radius", "oval", "axis")} if "faz" in state["anat"] else None)
    th = np.linspace(0, 2 * np.pi, 13)[:-1]
    faz = state0["anat"]["faz"]
    shape = 1.0 + faz["oval"] * np.cos(2 * (th - faz["axis"]))
    for order, (amp, ph) in zip((3, 4), faz["lobes"]):
        shape = shape + amp * np.cos(order * th + ph)
    proto = faz["radius"] * shape
    pub = plexus.avascular_zone_radius(state["anat"], th)
    print("  planned zone: prototype's copy of the outline against plexus.avascular_zone_radius: max abs diff", float(np.max(np.abs(proto - pub))))
    print("  seed in state:", state.get("seed"), "| site_demand:", hasattr(plexus, "site_demand"))
