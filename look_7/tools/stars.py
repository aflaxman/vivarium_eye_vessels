"""stars.py OUT.json NAME=PATTERN ... : about the eight clearest gathering places of a deep picture (shape.py finds them): the share of twelve sectors that hold a line pointing to the place (within 25 degrees) in rings about it, the pointing itself by rings, how unequal the two halves of the circle are, how even the distances between the places are, and how the courses agree over larger patches."""
import glob, json, os, sys, numpy as np
sys.path.insert(0, "SCRATCH/tools_real")
import shape as Z
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
RINGS = [(60, 120), (120, 180), (180, 250), (250, 330), (330, 420)]


def one(job):
    name, f = job; a = np.asarray(Image.open(f).convert("L"), float); a[:2] = a[2]; a[-2:] = a[-3]; a[:, :2] = a[:, 2:3]; a[:, -2:] = a[:, -3:-2]; b = nd.zoom(a, 2, order=3, mode="nearest"); Z.LENGTH = 15.0
    k, t = Z.ridges(nd.gaussian_filter(b, 0.6)); dark = Z.middle_of(k); away = nd.distance_transform_edt(~dark) * 5.0; inside = nd.distance_transform_edt(dark) * 5.0; edge = np.zeros_like(dark); edge[24:-24, 24:-24] = True; out = ~dark & (away > 450) & edge
    sk, q = Z.lines_of(k, t, out); th = Z.direction(sk); G = Z.gathering(sk, th); G[~edge] = 0; G[dark & (inside > 60)] = 0; top = Z.peaks(G, 200)[:16]; rr, rc = np.nonzero(sk & (~dark | (inside < 60))); ang = th[rr, rc]; o = {}
    for n8, tag in ((3, "3"), (8, "8"), (16, "16")):
        for lo, hi in RINGS:
            cov, pt, side = [], [], []
            for p in top[:n8]:
                dy, dx = rr - p[0], rc - p[1]; d = np.hypot(dy, dx) * 5.0; m = (d >= lo) & (d < hi)
                if m.sum() < 6: continue
                phi = np.arctan2(dy[m], dx[m]); c = np.cos(2 * (ang[m] - phi)); pt.append(c.mean()); s = np.bincount(((phi + np.pi) / (2 * np.pi) * 12).astype(int) % 12, weights=(c > np.cos(np.radians(50))) * 1.0, minlength=12) * 5.6 > 25; cov.append(s.mean()); h = [np.roll(s, -j)[:6].sum() for j in range(12)]; side.append((max(h) - (s.sum() - max(h))) / max(s.sum(), 1))
            o[f"sectors{tag}_{lo}"], o[f"point{tag}_{lo}"], o[f"side{tag}_{lo}"] = (float(np.mean(v)) if v else np.nan for v in (cov, pt, side))
    P = np.array(top[:8], float) * 5.0
    if len(P) > 3: d = cKDTree(P).query(P, k=2)[0][:, 1]; o["next_mean"], o["next_spread"] = float(d.mean()), float(d.std() / d.mean())
    g = np.array([G[p] for p in top]); o["strength_fall"] = float(g[:3].mean() - g[-4:].mean()) if len(g) == 16 else np.nan
    e = np.where(sk, np.exp(2j * th), 0)
    for s in (100, 150, 250, 400): W = nd.gaussian_filter(sk.astype(float), s / 5.0); C = np.hypot(nd.gaussian_filter(e.real, s / 5.0), nd.gaussian_filter(e.imag, s / 5.0)) / np.maximum(W, 1e-9); o[f"agree_{s}"] = float(np.average(C[out], weights=W[out])); o[f"agree90_{s}"] = float(np.percentile(C[out], 90))
    return name, os.path.basename(f), o


if __name__ == "__main__":
    jobs = [(a.split("=", 1)[0], f) for a in sys.argv[2:] for f in sorted(glob.glob(a.split("=", 1)[1]))]
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool: R = pool.map(one, jobs, chunksize=2)
    d = {}
    for n, k, o in R: d.setdefault(n, {})[k] = o
    json.dump(d, open(sys.argv[1], "w")); names = list(d); real = d.get("real"); print(f"{'':16s}" + "".join(f"{n[:9]:>10s}" for n in names) + "   share of pairs in which the drawn one is the higher")
    for m in R[0][2]:
        v = {n: np.array([x[m] for x in d[n].values()], float) for n in names}; u = {n: x[np.isfinite(x)] for n, x in v.items()}; line = f"{m:16s}" + "".join(f"{np.median(u[n]):10.3f}" for n in names)
        if real: line += "   " + " ".join(f"{np.mean([(x > u['real']).mean() + 0.5 * (x == u['real']).mean() for x in u[n]]):5.2f}" for n in names if n != "real")
        print(line)
