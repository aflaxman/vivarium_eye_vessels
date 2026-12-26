"""The shape of a DEEP picture at thresholds of its own ranks (Minkowski functionals): components, holes, Euler number (a mm2) and length of the outline (mm a mm2) of what is brighter than the p-th percentile of a zone, so that no monotone display changes them: python mink.py NAME=FOLDER ...
Zones: the dark middle from 40 um inside its rim on, the rim zone 0-150 um outside, the field from 150 um on."""
import sys, glob, warnings; warnings.filterwarnings("ignore"); A = sys.argv[1:]; sys.argv = ["x"]; sys.path[:0] = ["/dev/shm/look2", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from skimage.measure import euler_number, perimeter, regionprops, label
from lab4 import PAIRS, get
from lean import middle, CORNER, E
UM = 10.; PC = (50, 60, 70, 80, 90, 95)
ZONES = ("middle", "rim", "field")
def of_zone(q, w):
    a = w.sum() * 1e-4; o = []
    for p in PC:
        t = np.percentile(q[w], p); b = (q > t) & w; n8, _ = 0, 0; lab, n = nd.label(b, np.ones((3, 3))); e = euler_number(b, connectivity=2); per = perimeter(b, neighborhood=8) * UM / 1000 / a
        size = np.bincount(lab.ravel())[1:] if n else np.array([0.]); big = (size[size >= 12].sum() / max(size.sum(), 1))
        r = [(x.major_axis_length / max(x.minor_axis_length, .5), abs(np.cos(x.orientation - np.pi / 2)), x.area) for x in regionprops(lab) if x.area >= 4]
        r = np.array(r) if r else np.zeros((1, 3)); o += [n / a, (n - e) / a, per, big, np.average(r[:, 0], weights=r[:, 2] + 1e-9), np.average(r[:, 1], weights=r[:, 2] + 1e-9)]
    return o
NAMES = ("pieces a mm2", "holes a mm2", "outline mm/mm2", "share in pieces of 12 px and more", "length over width", "along the rows")
def row(p):
    p = np.asarray(p, float); p = p + np.random.default_rng(1).uniform(-.02, .02, p.shape); m, um = middle(p / 255.); out = nd.distance_transform_edt(~m) * UM; inn = nd.distance_transform_edt(m) * UM; ok = ~CORNER & (E >= 5)
    return np.array(of_zone(p, m & (inn > 40)) + of_zone(p, ok & ~m & (out <= 150)) + of_zone(p, ok & ~m & (out > 150)))
H = [f"{z} p{p} {n}" for z in ZONES for p in PC for n in NAMES]
if __name__ == "__main__":
    P = np.array([row(get(b)) for a, b in PAIRS.values()]); V = {}
    for a in A: n, d = a.split("=", 1); V[n] = np.array([row(get(f)) for f in sorted(glob.glob(d + "/pk_*_deep.png")) if "export" not in f])
    print("".ljust(48), "published", " ".join(k[:7].rjust(8) for k in PAIRS), "|", " ".join(n[:9].rjust(9) for n in V))
    for i, h in enumerate(H): print(h.ljust(48), f"{P[:, i].mean():9.2f}", " ".join(f"{v:8.2f}" for v in P[:, i]), "|", " ".join(f"{v[:, i].mean():9.2f}" for v in V.values()), "  z", *(f"{(v[:, i].mean() - P[:, i].mean()) / max(P[:, i].std(ddof=1), .04 * abs(P[:, i].mean())):5.1f}" for v in V.values()))
