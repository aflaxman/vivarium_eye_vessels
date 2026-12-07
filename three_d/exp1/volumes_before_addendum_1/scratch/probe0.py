import dataclasses, json, sys, time
import numpy as np, pandas as pd
from vivarium_eye_vessels.octa import acquire, compose, presets, randomise, raster, scene
t0 = time.time()
prefix = sys.argv[1]
nodes = pd.read_parquet(prefix + "_nodes.parquet"); segments = pd.read_parquet(prefix + "_segments.parquet")
meta = json.load(open(prefix + ".json")); layer_grid = dict(np.load(prefix + "_layers.npz"))
nodes, segments, meta, surf = scene.legacy_network(nodes, segments, meta, layer_grid=layer_grid)
made = scene.build_scene(nodes, segments, meta, surf, presets.PRESETS["angiovue_3mm"])
print("scene s", round(time.time() - t0, 2), made, np.geterr())
acq = randomise.Acquisition(motion=0.0)
print(acq)
g = made.grid
print("k_top", g.k_top, "cells", g.cells, "occupied", int(made.occupied.sum()), "fine", g.fine_um, g.shape)
for i, z in enumerate(made.zones):
    print("zone", i, "top", float(z.top_um.min()), float(np.median(z.top_um)), float(z.top_um.max()), "bottom", float(z.bottom_um.min()), float(np.median(z.bottom_um)), float(z.bottom_um.max()))
x, y = np.meshgrid(g.x_mm(), g.y_mm())
for name in ("ILM", "NFL_GCL", "GCL_IPL", "IPL_INL", "INL_OPL", "OPL_ONL", "RPE", "BM"):
    try:
        b = made.surfaces.boundary(name, x, y); print(name, round(float(b.min()), 2), round(float(np.median(b)), 2), round(float(b.max()), 2))
    except Exception as e:
        print(name, "no:", e)
t0 = time.time()
for v in (0, 1):
    s = acquire.cells_at_a_scans(made, acquire.beam_um(made.preset, acq), v)
    print("volume", v, "cells", s.cells[0], s.cells[-1], len(s.cells), s.signal.shape, s.signal.dtype, round(time.time() - t0, 2))
log_r, parts = compose.reflectance((304, 304), acq, 600100)
print("reflectance", float(np.abs(log_r).max()), {k: float(np.abs(v).max()) for k, v in parts.items()})
p = made.pieces
t0 = time.time()
d = 2.0 * p.drawn_um
lo, hi = p.depth_um.min(axis=1) - p.drawn_um, p.depth_um.max(axis=1) + p.drawn_um
tot = 0
for smp in range(16):
    sel = (p.drawn_um > raster.THINNEST_UM) & (lo < 12.5 * (smp + 1)) & (hi > 12.5 * smp)
    holder = raster.strokes(p.start[sel], p.end[sel], d[sel] / g.fine_um, g.shape, rank=d[sel])
    fine = raster.values_of(holder, d[sel].astype(np.float32))
    tot += int(sel.sum())
    if smp in (0, 5, 12): print("sample", smp, "pieces", int(sel.sum()), "fine px with a piece", int((fine > 0).sum()), round(time.time() - t0, 2))
print("strokes 16 samples s", round(time.time() - t0, 2), "pieces", len(p), tot)
t0 = time.time()
shot = acquire.acquire(made, 600100, acq)
print("shot s", round(time.time() - t0, 2), list(shot.linear), shot.record["plateau_gain"], shot.record["white"], shot.record["acquisition"])
import resource
print("peak MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)
