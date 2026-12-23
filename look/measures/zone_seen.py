import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage
from uneven import at_the_tissue, belt, grey, reference, PICTURES
print(f"{'':14s} raw: mean  sd  q50  q90 | as seen: mean   sd   q50   q90 | tissue raw q10 q20 q30 q40 q50 -> seen")
def show(n, raw):
    p = at_the_tissue(raw, reference).astype(float)
    zone = belt.zone_of(raw)
    inner = ndimage.binary_erosion(zone, iterations=4)
    z, s = raw[inner].astype(float), p[inner]
    d = ndimage.distance_transform_edt(~zone)
    t, u = raw[d > 25].astype(float), p[d > 25]
    q = (0.1, 0.2, 0.3, 0.4, 0.5)
    print(f"{n:14s} {z.mean():9.1f} {z.std():4.1f} {np.median(z):4.0f} {np.quantile(z, .9):4.0f} | {s.mean():9.1f} {s.std():5.1f} {np.median(s):5.0f} {np.quantile(s, .9):5.0f} | "
          + " ".join(f"{v:.0f}" for v in np.quantile(t, q)) + "  ->  " + " ".join(f"{v:.0f}" for v in np.quantile(u, q)))
for n, (path, _) in PICTURES.items(): show(n, grey(str(path)))
for g in sys.argv[1:]:
    n, path = g.split("=", 1); show(n, grey(path))
