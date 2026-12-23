"""The grain inside the dark centre: level, spread, share of blacks, correlation along rows and columns at 1, 2, 3, 5 px."""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage as nd
from by_rim import centre
from uneven import at_the_tissue, grey, reference


def grain(path):
    p = at_the_tissue(grey(path), reference).astype(float); m = nd.binary_erosion(centre(p), iterations=6)
    m = m if m.any() else centre(p)
    m = m if m.any() else np.pad(np.ones((20, 20), bool), 140)
    cy, cx = (int(round(v)) for v in nd.center_of_mass(m)); h = 14
    q = p[cy - h : cy + h, cx - h : cx + h]; z = q - q.mean()
    r = [np.mean(z[:, k:] * z[:, :-k]) / z.var() for k in (1, 2, 3, 5)]; c = [np.mean(z[k:] * z[:-k]) / z.var() for k in (1, 2, 3, 5)]
    return q.mean(), q.std(), (q < 4).mean(), np.percentile(q, 95), np.percentile(q, 99), r, c


if __name__ == "__main__":
    for g in sys.argv[1:]:
        n, path = g.split("=", 1)
        a, b, k, p95, p99, r, c = grain(path)
        print(f"{n:9s} mean {a:5.1f} sd {b:5.1f} blacks (<4) {k:.2f} p95 {p95:4.0f} p99 {p99:4.0f} | rows " + " ".join(f"{v:+.2f}" for v in r) + " | columns " + " ".join(f"{v:+.2f}" for v in c))
