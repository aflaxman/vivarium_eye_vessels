"""Share of the larger vessels (0.4 to 1.5 mm from the fovea) that run within 30 degrees of the way to the fovea; by chance a third."""
import sys, glob
sys.path[:0] = ["/dev/shm/look2"]
import numpy as np
from larger import *
from larger import larger as trace
from counting import ways_of
from larger_of_runs import PR
C = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port/"


def share(raw):
    p, big, r, way, s = trace(raw); m, _, _ = middle_of(at_the_tissue(raw, REF).astype(float)); m = nd.zoom(m.astype(float), s.shape[0] / m.shape[0], order=1) > 0.5; cy, cx = nd.center_of_mass(m); ys, xs = np.nonzero(s); t = ways_of(s)[ys, xs]; out = np.hypot(ys - cy, xs - cx) * UM; at = np.arctan2(ys - cy, xs - cx); k = (out > 400) & (out < 1500); return float((np.abs(np.cos(t[k] - at[k])) > np.cos(np.radians(30))).mean())


if __name__ == "__main__":
    sets = {"prints": list(PR.values()), "before": sorted(glob.glob(C + "before/*_superficial.png")), "pushed": sorted(glob.glob(C + "f1/as_pushed_*.png")), "c30": sorted(glob.glob(C + "c30/c30_*.png")), "c33": sorted(glob.glob("/dev/shm/look2/c33/c33_*.png"))}
    for n, f in sets.items():
        v = np.array([share(G(x)) for x in f]); print(f"{n:8s} {len(v)} pictures: mean {v.mean():.2f}, each " + " ".join(f"{a:.2f}" for a in v), flush=True)
