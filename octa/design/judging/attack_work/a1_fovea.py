"""A1: units' fill-in of the beds (2.2) fed into growth's generator (3.1, 3.2 steps 1 to 5).

What does the first 200 um outside the terminal ring hold, and are B1, B2, B3 reachable?
Usage: a1_fovea.py SEED [reading]   reading: text | growth | growthfill
"""
import json, sys, time
import numpy as np
import speclib as sl
from speclib import P

seed = int(sys.argv[1]); reading = sys.argv[2] if len(sys.argv) > 2 else "text"
if reading == "growthfill":   # control: growth's own fill-in (0.5 / 0.4 / 0.5 over 40 um), to see that the rig behaves as growth does
    P["rise"] = ((0.50, 40.0, 0.0), (0.40, 40.0, 20.0), (0.50, 40.0, 32.0))
if reading == "cells":       # units' own meaning of the fill-in: a share of the points (cells) of a bed
    P["fill_in_on_cells"] = True
probe_all = reading in ("growth", "growthfill")
t0 = time.time()
eye = sl.Eye(seed)
box = (-1.5, 1.5, -1.5, 1.5)
ring = sl.ring_centres(eye)
out = dict(seed=seed, reading=reading, t_crit=eye.t["t_crit"], density=eye.t["density"], ring_count=ring["count"], ring_perimeter=ring["perimeter"])

def prune(mesh):
    """3.2, step 8, first sentence: vessels that end at a junction with one vessel are removed until none is left."""
    e = mesh["edges"]; alive = np.ones(len(e), bool); nv = len(mesh["vertex"]); removed = 0
    while True:
        deg = np.bincount(e[alive].ravel(), minlength=nv)
        bad = alive & ((deg[e[:, 0]] == 1) | (deg[e[:, 1]] == 1))
        if not bad.any(): break
        alive &= ~bad; removed += int(bad.sum())
    return alive, removed

meshes = {}
for bed in (1, 2, 3):
    n_fn, axis, stretch, kind, edge_distance = sl.bed_fields(eye, bed, None, probe_all_near=probe_all)
    mesh = sl.plexus_mesh(seed, sl.S_CELL + 10 * bed, box, n_fn, axis, stretch, kind, ring if bed == 1 else None)
    length = sl.edge_lengths(mesh)
    alive, removed = prune(mesh)
    mesh["alive"] = alive
    meshes[bed] = (mesh, edge_distance)
    out[f"bed{bed}"] = dict(centres=int(len(mesh["centres"])), empty=int(mesh["empty"].sum()), edges=int(len(length)),
                            blind_removed=int(removed), blind_removed_mm=float(length[~alive].sum()))

# distance outside the outline of the zone (bed 1's edge, the ring) for every bed
ring_distance = meshes[1][1]
def band_area(lo, hi, measure, n=1500):
    g = np.linspace(-1.3, 1.3, n); xx, yy = np.meshgrid(g, g); q = np.column_stack([xx.ravel(), yy.ravel()])
    m = measure(q)
    return float(((m >= lo) & (m < hi)).sum()) * (g[1] - g[0]) ** 2
def density(bed, lo, hi, measure):
    mesh, _ = meshes[bed]
    return sl.length_in_band(mesh, measure, lo, hi, select=mesh["alive"]) / band_area(lo, hi, measure)
centre_distance = lambda q: np.hypot(q[:, 0], q[:, 1])
rows = {}
for name, lo, hi, measure in (("band 0 to 45 um outside the outline", -0.012, 0.045, ring_distance), ("first 200 um outside", -0.012, 0.2, ring_distance),
                              ("0 to 50", -0.012, 0.05, ring_distance), ("50 to 100", 0.05, 0.1, ring_distance), ("100 to 150", 0.1, 0.15, ring_distance),
                              ("150 to 200", 0.15, 0.2, ring_distance), ("200 to 300", 0.2, 0.3, ring_distance), ("300 to 400", 0.3, 0.4, ring_distance),
                              ("plateau 400 to 1000 um outside", 0.4, 1.0, ring_distance),
                              ("ring 300 to 400 um from the centre", 0.3, 0.4, centre_distance), ("ring 400 to 800 um from the centre", 0.4, 0.8, centre_distance)):
    rows[name] = [density(b, lo, hi, measure) for b in (1, 2, 3)]
out["length_per_area_bed123"] = rows
# what the specification's target field asks for in the same bands (the generator's input, with its excess taken off)
g = np.linspace(-1.3, 1.3, 900); xx, yy = np.meshgrid(g, g); q = np.column_stack([xx.ravel(), yy.ravel()]); rd = ring_distance(q)
tgt = {}
for name, lo, hi in (("first 200 um outside", 0.0, 0.2), ("0 to 50", 0.0, 0.05), ("50 to 100", 0.05, 0.1), ("100 to 150", 0.1, 0.15), ("150 to 200", 0.15, 0.2), ("plateau 400 to 1000 um outside", 0.4, 1.0)):
    m = (rd >= lo) & (rd < hi)
    tgt[name] = [float(eye.bed_length(b, q[m, 0], q[m, 1]).mean()) for b in (1, 2, 3)]
out["target_field_bed123"] = tgt
f200, plat = rows["first 200 um outside"], rows["plateau 400 to 1000 um outside"]
out["B1_bed1_band45"] = rows["band 0 to 45 um outside the outline"][0]
out["B2_beds12_first200_over_plateau"] = (f200[0] + f200[1]) / (plat[0] + plat[1])
out["B2_as_the_target_field_asks"] = (tgt["first 200 um outside"][0] + tgt["first 200 um outside"][1]) / (tgt["plateau 400 to 1000 um outside"][0] + tgt["plateau 400 to 1000 um outside"][1])
out["B3_beds12"] = [rows["ring 300 to 400 um from the centre"][0] + rows["ring 300 to 400 um from the centre"][1],
                    rows["ring 400 to 800 um from the centre"][0] + rows["ring 400 to 800 um from the centre"][1]]
# the cells of bed 1 just outside the ring
mesh1 = meshes[1][0]
cd = ring_distance(mesh1["centres"]); bedcell = ~mesh1["empty"] & ~mesh1["always"]
out["bed1_cells_per_mm2_by_distance"] = {f"{int(1e3*lo)} to {int(1e3*hi)} um": float((bedcell & (cd >= lo) & (cd < hi)).sum() / band_area(lo, hi, ring_distance))
                                         for lo, hi in ((0.045, 0.1), (0.1, 0.15), (0.15, 0.2), (0.2, 0.3), (0.4, 1.0))}
# ring: is it one closed chain?
e = mesh1["edges"][mesh1["ring"]]
deg = np.bincount(e.ravel(), minlength=len(mesh1["vertex"]))
out["ring"] = dict(edges=int(len(e)), nodes=int((deg > 0).sum()), nodes_not_degree_2=int(((deg > 0) & (deg != 2)).sum()),
                   length_mm=float(sl.edge_lengths(dict(vertex=mesh1["vertex"], edges=e)).sum()))
out["seconds"] = round(time.time() - t0, 1)
json.dump(out, open(f"a1_{seed}_{reading}.json", "w"), indent=1)
print(json.dumps(out, indent=1))
import pickle
pickle.dump({b: dict(vertex=m["vertex"], edges=m["edges"][m["alive"]], ring=m["ring"][m["alive"]], border=m["border"][m["alive"]], centres=m["centres"], empty=m["empty"]) for b, (m, _) in meshes.items()}, open(f"a1_{seed}_{reading}.pkl", "wb"))
