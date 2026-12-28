"""How parallel neighbouring fine threads are: python neighbours.py KIND=PIC ...   crest places by pairs, across the thread and along it: mean of cos 2(difference of direction), and the shares of pairs within 15, 15-30, 30-60, 60-90 degrees"""
import sys
sys.path[:0] = ["SCRATCH/agents/up_rows/scripts"]
from larger import *
from scipy.spatial import cKDTree
RINGS = ((18, 28), (28, 40), (40, 55), (55, 75), (75, 100), (100, 140))


def crests(raw, fine=1.2, steady=5.0):
    p, big, r, way, s = larger(raw); m, _, _ = middle_of(at_the_tissue(raw, REF).astype(float)); m = nd.zoom(m.astype(float), s.shape[0] / m.shape[0], order=1) > 0.5; away = nd.distance_transform_edt(~m) * UM
    soft = nd.gaussian_filter(big, fine); field = (nd.distance_transform_edt(~s) * UM > 45) & (away > 60); field[:10] = field[-10:] = field[:, :10] = field[:, -10:] = False
    gy, gx = np.gradient(soft); f = lambda a: nd.gaussian_filter(a, steady / UM * 1.0); a, b, c = f(gx * gx), f(gy * gy), f(gx * gy); t = 0.5 * np.arctan2(2 * c, a - b) + np.pi / 2; co = np.sqrt((a - b) ** 2 + 4 * c**2) / (a + b + 1e-12)
    H = np.gradient(gy), np.gradient(gx); hyy, hxy, hxx = H[0][0], H[0][1], H[1][1]; n = t + np.pi / 2; yy, xx = np.nonzero(field & (soft > 0.30)); g = lambda k: nd.map_coordinates(soft, [yy + k * np.sin(n[yy, xx]), xx + k * np.cos(n[yy, xx])], order=1); v = soft[yy, xx]; on = (v >= g(1.0)) & (v >= g(-1.0)) & (v > g(3.0) + 0.04) & (v > g(-3.0) + 0.04); yy, xx = yy[on], xx[on]
    return yy, xx, t[yy, xx], co[yy, xx], field, soft


def of_picture(raw):
    yy, xx, t, co, field, soft = crests(raw); P = np.c_[yy, xx] * UM; tree = cKDTree(P); rng = np.random.default_rng(3); pick = rng.permutation(len(P))[:6000]; out = []
    for which in ("across", "along"):
        for lo, hi in RINGS:
            al, sh, w = [], np.zeros(4), 0
            near = tree.query_ball_point(P[pick], hi)
            i = np.repeat(pick, [len(q) for q in near]); j = np.concatenate([np.array(q, int) for q in near]); d = P[j] - P[i]; r = np.hypot(*d.T); ok = r >= lo; i, j, d, r = i[ok], j[ok], d[ok], r[ok]; off = np.abs((np.arctan2(d[:, 0], d[:, 1]) - t[i] + np.pi / 2) % np.pi - np.pi / 2); ok = off > np.radians(60) if which == "across" else off < np.radians(20); i, j = i[ok], j[ok]
            diff = np.degrees(np.abs((t[j] - t[i] + np.pi / 2) % np.pi - np.pi / 2)); out.append(float(np.cos(2 * np.radians(diff)).mean())); out += [float(((diff >= a) & (diff < b)).mean()) for a, b in ((0, 15), (15, 30), (30, 60), (60, 91))]
    return out


if __name__ == "__main__":
    kinds = {}
    for g in sys.argv[1:]:
        n, f = g.split("=", 1); kinds.setdefault(n.split("_")[0], []).append(of_picture(G(f)))
    for w, a in (("across", 0), ("along", 30)):
        print(w, "ring um:", RINGS, " each: cos2 | shares 0-15 15-30 30-60 60-90")
        for k, v in kinds.items():
            v = np.array(v); print(f"  {k:6s}" + "  ".join(f"{v.mean(0)[a + 5 * i]:5.3f}|" + " ".join(f"{q:4.2f}" for q in v.mean(0)[a + 5 * i + 1 : a + 5 * i + 5]) for i in range(6)))
            if k == "pr": print("  sd    " + "  ".join(f"{v.std(0, ddof=1)[a + 5 * i]:5.3f}|" + " ".join(f"{q:4.2f}" for q in v.std(0, ddof=1)[a + 5 * i + 1 : a + 5 * i + 5]) for i in range(6)))
