import numpy as np
import spokes, synth, overlay
from scipy import ndimage as ndi
UM = 9.375
six = [(15, 30, 1.0), (75, 45, 1.0), (135, 26, 0.95), (195, 60, 1.0), (255, 35, 1.0), (315, 28, 0.95)]
medium = [(45, 20, 0.8), (165, 16, 0.75), (285, 12, 0.65), (105, 12, 0.75), (225, 22, 0.85), (345, 14, 0.7)]
seed = 5
centre = (1500.0 + 60.0 * np.cos(seed), 1500.0 + 60.0 * np.sin(seed))
cv = synth.Canvas(320, UM)
cv.bed(seed=100 + seed, spacing_um=70.0, spread=0.25, hole=(centre[0], centre[1], 270.0))
cv.tube(np.array([[40.0, 45.0], [2960.0, 45.0]]), 50.0, 1.0)
vessels = [(a + 7 * seed, l, r) for a, l, r in six + medium]
for ang, lumen, reads in vessels:
    cv.tube(synth.radial_line(centre, ang, 300.0, 1420.0), lumen, reads)
img = cv.picture(seed=seed)
res = spokes.measure(img, UM)
p = res["picture"]
print("centre found", p["centre_row"], p["centre_col"], "true", centre[1] / UM - 0.5, centre[0] / UM - 0.5)
print({r: c["unmeasured"] for r, c in res["circles"].items()})
ang = 15 + 7 * seed
for c in res["crossings"]:
    if abs(c["radius_mm"] - 1.2) < 1e-6 and abs((c["theta_deg"] - ang + 180) % 360 - 180) < 8:
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in c.items() if not k.startswith("_")})
# the ring profile about the vessel
v = p["V"]
smooth1 = ndi.gaussian_filter(img, 1.0)
ring = spokes.ring_crossings(smooth1, np.ones(img.shape, bool), v, (p["centre_row"], p["centre_col"]), 1200.0 / UM, spokes.EDGE_UM / UM)
th = np.degrees(ring["theta"])
print("peaks near:", [(round(t, 1), round(pk / v, 2)) for t, pk in zip(th, ring["peak"]) if abs((t - ang + 180) % 360 - 180) < 8])
overlay.overlay(img, res).save("work/look/try8.png")
