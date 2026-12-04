"""X9 (fault 11): B1, B2, B3 with the fill-in on cells, and start values for rise_svp and rise_icp.

Beds 1 and 2 of the remedied rig (no sleeves, as the attacker's A1), 3 x 3 mm at the fovea,
eight eyes. B1: bed 1 in the 45 um band outside the outline; B2: beds 1 and 2, first 200 um
outside the outline over the plateau at 400 to 1000 um; B3: beds 1 and 2 in the rings 300 to
400 and 400 to 800 um from the centre. Usage: x9_fovea.py NAME least1 span1 least2 span2
"""
import json, sys
import numpy as np
import rig2
from rig2 import sl, P

name = sys.argv[1]
l1, s1, l2, s2 = (float(v) for v in sys.argv[2:6])
P["rise"] = ((l1, s1, 0.0), (l2, s2, 20.0), P["rise"][2])
rows = []
for seed in (3001, 3002, 3003, 3004, 3005, 3006, 3011, 4242):
    eye = sl.Eye(seed)
    rig2.install_ring(eye, None)
    box = (-1.5, 1.5, -1.5, 1.5)
    meshes = {}
    for bed in (1, 2):
        n_fn, axis, stretch, kind, edge_distance, target = rig2.bed_fields(eye, bed, None)
        mesh = sl.plexus_mesh(seed, sl.S_CELL + 10 * bed, box, n_fn, axis, stretch, kind, rig2.ring_centres_arc(eye) if bed == 1 else None)
        mesh["alive"] = rig2.prune(mesh["vertex"], mesh["edges"])
        meshes[bed] = mesh
        if bed == 1:
            ring_distance = edge_distance
    def band_area(lo, hi, measure, n=1200):
        g = np.linspace(-1.3, 1.3, n); xx, yy = np.meshgrid(g, g); q = np.column_stack([xx.ravel(), yy.ravel()])
        m = measure(q)
        return float(((m >= lo) & (m < hi)).sum()) * (g[1] - g[0]) ** 2
    centre_distance = lambda q: np.hypot(q[:, 0], q[:, 1])
    dens = lambda bed, lo, hi, measure: sl.length_in_band(meshes[bed], measure, lo, hi, select=meshes[bed]["alive"]) / band_area(lo, hi, measure)
    f200 = [dens(b, -0.012, 0.2, ring_distance) for b in (1, 2)]; plat = [dens(b, 0.4, 1.0, ring_distance) for b in (1, 2)]
    e = meshes[1]["edges"][rig2.zone_ring(eye, meshes[1])]
    deg = np.bincount(e.ravel(), minlength=len(meshes[1]["vertex"]))
    rows.append(dict(seed=seed, B1=dens(1, -0.012, 0.045, ring_distance), B2=(f200[0] + f200[1]) / (plat[0] + plat[1]),
                     B3a=dens(1, 0.3, 0.4, centre_distance) + dens(2, 0.3, 0.4, centre_distance), B3b=dens(1, 0.4, 0.8, centre_distance) + dens(2, 0.4, 0.8, centre_distance),
                     plateau12=plat[0] + plat[1], first100_bed1=dens(1, 0.045, 0.1, ring_distance), ring_closed=bool(((deg > 0) & (deg != 2)).sum() == 0)))
out = {k: [float(np.mean([r[k] for r in rows])), float(np.std([r[k] for r in rows]))] for k in ("B1", "B2", "B3a", "B3b", "plateau12", "first100_bed1")}
out["ring_closed_in"] = int(sum(r["ring_closed"] for r in rows))
json.dump(dict(rise=P["rise"][:2], rows=rows, summary=out), open(f"x9_fovea_{name}.json", "w"), indent=1)
print(f"{name:18s} rise bed 1 ({l1}, {s1}) bed 2 ({l2}, {s2}): B1 {out['B1'][0]:.1f} +- {out['B1'][1]:.1f} | B2 {out['B2'][0]:.2f} +- {out['B2'][1]:.2f} | B3 {out['B3a'][0]:.1f} +- {out['B3a'][1]:.1f} / {out['B3b'][0]:.1f} +- {out['B3b'][1]:.1f} | plateau of beds 1+2 {out['plateau12'][0]:.1f} | bed 1 at 45 to 100 um {out['first100_bed1'][0]:.1f} | ring closed in {out['ring_closed_in']} of 8")
