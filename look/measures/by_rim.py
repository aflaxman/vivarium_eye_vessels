"""What lies about the dark centre, by the distance from its edge: mean grey, share of dark (< 40) and of white
(> 200) and the share of the threads that run along the edge. python by_rim.py NAME=PIC ..."""
import sys, warnings
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage as nd
from uneven import at_the_tissue, grey, reference
warnings.filterwarnings("ignore")
EDGES = np.array([0, 3, 6, 10, 15, 21, 28, 36, 45, 60, 80])


def centre(p):
    s = nd.gaussian_filter(p, 2.0)
    dark = s < 0.42 * np.median(s)
    lab, n = nd.label(dark)
    h, w = p.shape
    yy, xx = np.mgrid[0:h, 0:w]
    best, size = 0, 0
    for k in range(1, n + 1):
        m = lab == k
        if m.sum() > size and np.hypot(yy[m].mean() - h / 2, xx[m].mean() - w / 2) < 0.2 * w:
            best, size = k, m.sum()
    return nd.binary_opening(nd.binary_fill_holes(lab == best), iterations=2)


def rim(path):
    p = at_the_tissue(grey(path), reference).astype(float)
    m = centre(p)
    d = nd.distance_transform_edt(~m)
    gy, gx = np.gradient(nd.gaussian_filter(d, 3))
    sm = nd.gaussian_filter(p, 0.8); ax, ay = np.gradient(sm, axis=1), np.gradient(sm, axis=0)
    jxx, jyy, jxy = (nd.gaussian_filter(v, 2.0) for v in (ax * ax, ay * ay, ax * ay))
    turn = 0.5 * np.arctan2(2 * jxy, jxx - jyy)  # across the threads
    along = np.cos(2 * (turn - np.arctan2(gy, gx)))  # 1: threads run along the edge
    out = []
    for a, b in zip(EDGES[:-1], EDGES[1:]):
        r = (d > a) & (d <= b)
        out.append((p[r].mean(), 100 * (p[r] < 40).mean(), 100 * (p[r] > 200).mean(), along[r].mean()))
    return 2 * np.sqrt(m.sum() / np.pi) * 10, np.array(out).T


if __name__ == "__main__":
    print("um from edge  " + " ".join(f"{10 * a:3d}-{10 * b:3d}" for a, b in zip(EDGES[:-1], EDGES[1:])))
    for g in sys.argv[1:]:
        n, path = g.split("=", 1)
        size, t = rim(path)
        print(f"{n}: across {size:.0f} um")
        for name, row in zip(("grey", "dark %", "white %", "along"), t):
            print(f"   {name:8s}  " + " ".join(f"{v:7.2f}" if name == "along" else f"{v:7.0f}" for v in row))
