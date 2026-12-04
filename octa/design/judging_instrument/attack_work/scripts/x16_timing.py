"""X16: what the cached networks hold (for T-A18), exact plateau gains for 7 and 9 cells, and the time of one
acquisition without measuring (A3 on a 3 mm network, T6 on a 6 mm network): composition and display of three
slabs, no labels."""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain as ch
import render_lib as rl

nets = ch.DESIGN / "judging_instrument" / "work" / "nets"
seg = pd.read_parquet(nets / "mesh_2001_3_segments.parquet")
nod = pd.read_parquet(nets / "mesh_2001_3_nodes.parquet")
meta = json.loads((nets / "mesh_2001_3.json").read_text())
print("cached network: segment columns", list(seg.columns), "| node columns", list(nod.columns), "| meta keys", list(meta.keys()), "| files", sorted(p.name for p in nets.glob("mesh_2001_3*")))
print("largest of 7, 8, 9 cells at CV 0.45:", [round(ch.plateau_gain(0.45, n), 4) for n in (7, 8, 9)], "-> over 8 cells:", [round(ch.plateau_gain(0.45, n) / ch.plateau_gain(0.45, 8), 4) for n in (7, 9)])
exec(compile(Path(__file__).with_name("x4_presets.py").read_text(), "x4_presets.py", "exec"))
for device, net in (("angiovue_3mm", "mesh_2001_3"), ("triton_6mm", "mesh_2001_6")):
    dev = ch.DEVICES[device]
    PRESET = PRESETS[device]
    G = ch.plateau_gain(dev.speckle_cv)
    P = dev.pixels
    c0 = time.process_time()
    nodes, segments, meta = ch.load_cached(net)
    c1 = time.process_time()
    cover, moving, info = ch.occupancy(nodes, segments, dev, flow=True)
    c2 = time.process_time()
    sig = ch.signals(cover, moving, dev)
    c3 = time.process_time()
    del cover, moving
    cut, bottom = dev.slabs["superficial"][1], dev.slabs["deep"][1]
    times = []
    for seed in (1, 2, 3, 4):
        t = time.process_time()
        F = ch.project(sig, dev, dev.speckle_cv, seed, noise_scale=0.0)
        T = PRESET["tail"] * ch.project(sig, dev, dev.speckle_cv, seed + 1000, noise_scale=0.0, slabs={"above": (-1e9, cut)})["above"]
        F = {k: ch.smooth(v, dev) for k, v in F.items()}
        T = ch.smooth(T, dev)
        rng = np.random.default_rng([seed, 200])
        N = {}
        for name in ("inner", "outer"):
            family, scale, offset, kmin, kper, cfast, cslow = PRESET[name]
            N[name] = G * ch.zone_noise(ch.zone_field((P, P), cslow, cfast, rng), family, scale, offset, np.full((P, P), kmin + kper * 100.0))
        rho = PRESET["rho"]
        L = {"superficial": np.maximum(F["superficial"], N["inner"]), "all": np.maximum(F["all"], np.maximum(N["inner"], N["outer"]))}
        kept = np.where(F["deep"] > rho * T, F["deep"], 0.0)
        L["deep"] = np.maximum(np.maximum(kept, rho * T), N["outer"])
        pics = {k: ch.display_spec(v / G, PRESET["white"], PRESET["black"], PRESET["levels"], PRESET["ceiling"], PRESET["jpeg"]) for k, v in L.items()}
        times.append(time.process_time() - t)
    print(f"{device} on {net}: {len(segments)} segments; CPU s: occupancy {c2 - c1:.1f}, beam and law {c3 - c2:.1f}, one acquisition of three slabs {np.median(times):.2f} (four runs: {[round(x, 2) for x in times]})")
