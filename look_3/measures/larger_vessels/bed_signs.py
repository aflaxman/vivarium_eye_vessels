"""Many small counts of the fine bed, to find which of them parts prints from ours: python bed_signs.py KIND=PIC ...  -> a table sorted by the distance in spreads"""
import sys, warnings, json
warnings.filterwarnings("ignore")
sys.path[:0] = ["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import skeletonize
from combed5 import ground, G, Z, UM


def signs(raw):
    p, ok = ground(raw); q = nd.zoom(p, Z, order=3); o = nd.zoom(ok.astype(float), Z, order=0) > 0.5; w = o.astype(float); s = nd.gaussian_filter(q, 1.8); gy, gx = np.gradient(s); out = {}
    ang = {}
    for um in (12, 20, 40, 80):
        f = lambda a: nd.gaussian_filter(a * w, um / UM); a, b, c = f(gx * gx), f(gy * gy), f(gx * gy); coh = np.sqrt((a - b) ** 2 + 4 * c * c) / (a + b + 1e-9); k = o & (f(np.ones_like(q)) > 0.6); ang[um] = 0.5 * np.arctan2(2 * c, a - b) + np.pi / 2
        for t in (10, 50, 90): out[f"coherence {um} p{t}"] = float(np.percentile(coh[k], t))
    k = o & (nd.gaussian_filter(w, 40 / UM) > 0.8); ys, xs = np.nonzero(k); rng = np.random.default_rng(5); pick = rng.permutation(len(ys))[:8000]; ys, xs = ys[pick], xs[pick]
    for um, d in ((20, 60), (40, 60), (40, 100), (40, 160)):
        v = []
        for f in np.linspace(0, 2 * np.pi, 9)[:-1]:
            y2, x2 = np.rint(ys + d / UM * np.sin(f)).astype(int), np.rint(xs + d / UM * np.cos(f)).astype(int); g = (y2 >= 0) & (x2 >= 0) & (y2 < q.shape[0]) & (x2 < q.shape[1]); g[g] &= o[y2[g], x2[g]]; v.append(np.degrees(np.arccos(np.clip(np.abs(np.cos(ang[um][y2[g], x2[g]] - ang[um][ys[g], xs[g]])), 0, 1))))
        v = np.concatenate(v); out[f"turn {um} over {d} mean"] = float(v.mean()); out[f"turn {um} over {d} above 60"] = float((v > 60).mean()); out[f"turn {um} over {d} below 15"] = float((v < 15).mean())
    t = ang[12][ys, xs]; z = (s - s[o].mean()) / s[o].std(); at = z[ys, xs]; ridge = at > 0.8
    for name, turn in (("across", np.pi / 2), ("along", 0.0)):
        prof = []
        for d in np.arange(0, 121, 5):
            y2, x2 = ys + d / UM * np.sin(t + turn), xs + d / UM * np.cos(t + turn); g = (y2 >= 0) & (x2 >= 0) & (y2 < q.shape[0] - 1) & (x2 < q.shape[1] - 1); g[g] &= o[np.rint(y2[g]).astype(int), np.rint(x2[g]).astype(int)]; m = g & ridge; prof.append(float(nd.map_coordinates(z, [y2[m], x2[m]], order=1).mean()))
        prof = np.array(prof) / prof[0]
        for d in (10, 15, 20, 30, 35, 40, 50, 60, 70, 80, 100): out[f"{name} at {d}"] = float(prof[d // 5])
    # spacing of neighbouring ridges across the direction, and the heights on both sides
    peaks = []
    for y, x, a in zip(ys[:5000], xs[:5000], t[:5000]):
        d = np.arange(-90, 91, 1.0) / UM; yy, xx = y + d * np.sin(a + np.pi / 2), x + d * np.cos(a + np.pi / 2)
        if yy.min() < 1 or xx.min() < 1 or yy.max() > q.shape[0] - 2 or xx.max() > q.shape[1] - 2: continue
        if not o[np.rint(yy).astype(int), np.rint(xx).astype(int)].all(): continue
        v = nd.map_coordinates(s, [yy, xx], order=1); i = np.flatnonzero((v[1:-1] > v[:-2]) & (v[1:-1] >= v[2:]) & (v[1:-1] > 60)) + 1
        if len(i) > 1: peaks.append((np.diff(i), v[i]))
    gaps = np.concatenate([a for a, _ in peaks]); h = np.concatenate([b for _, b in peaks]); near = np.concatenate([np.abs(np.diff(b)) for _, b in peaks]); out["gap mean"] = float(gaps.mean()); out["gap cv"] = float(gaps.std() / gaps.mean())
    for t0 in (10, 50, 90): out[f"gap p{t0}"] = float(np.percentile(gaps, t0))
    out["peak height mean"] = float(h.mean()); out["peak height cv"] = float(h.std() / h.mean()); out["height step to the neighbour"] = float(near.mean() / h.mean())
    # local density of ridges, bright share
    sk = skeletonize((s > 85) & o)
    for um in (40, 80, 160):
        f = lambda a: nd.gaussian_filter(a.astype(float), um / UM); dens = f(sk) / np.maximum(f(w), 1e-6); k = o & (f(w) > 0.6); out[f"density cv {um}"] = float(dens[k].std() / dens[k].mean()); b = f(q * w) / np.maximum(f(w), 1e-6); out[f"brightness cv {um}"] = float(b[k].std() / b[k].mean()); e = np.sqrt(np.maximum(f(q * q * w) / np.maximum(f(w), 1e-6) - b * b, 0)); out[f"contrast cv {um}"] = float(e[k].std() / e[k].mean())
    # following a line: step by step along the direction to the best of three places, until the height falls below 60 or it turns by more than 50 degrees in a step
    a12 = ang[12]; run = []
    for y, x in zip(ys[ridge][:1500], xs[ridge][:1500]):
        total = 0.0
        for sign in (1, -1):
            yy, xx, a = float(y), float(x), a12[y, x] + (0 if sign > 0 else np.pi); 
            for _ in range(200):
                c = [(yy + 10 / UM * np.sin(a + e), xx + 10 / UM * np.cos(a + e), e) for e in np.radians((-35, -18, 0, 18, 35))]; c = [(u, v, e) for u, v, e in c if 1 < u < q.shape[0] - 2 and 1 < v < q.shape[1] - 2 and o[int(round(u)), int(round(v))]]
                if not c: break
                u, v, e = max(c, key=lambda r: s[int(round(r[0])), int(round(r[1]))])
                if s[int(round(u)), int(round(v))] < 65: break
                a += e; yy, xx = u, v; total += 10
        run.append(total)
    run = np.array(run); out["follow mean"] = float(run.mean()); out["follow p50"] = float(np.median(run)); out["follow p90"] = float(np.percentile(run, 90)); out["dark share"] = float((q[o] < 25).mean()); out["grey 25-70"] = float(((q[o] >= 25) & (q[o] < 70)).mean()); out["bright share"] = float((q[o] > 170).mean())
    return out


if __name__ == "__main__":
    kinds = {}
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); kinds.setdefault(n.split("_")[0], []).append(signs(G(path)))
    a, b = kinds["print"], [v for k, v in kinds.items() if k != "print"][0]; rows = []
    for n in a[0]:
        x, y = np.array([v[n] for v in a]), np.array([v[n] for v in b]); pooled = np.sqrt((x.var(ddof=1) + y.var(ddof=1)) / 2) + 1e-9; rows.append((abs(x.mean() - y.mean()) / pooled, n, x.mean(), x.std(ddof=1), y.mean(), y.std(ddof=1), max(x.min() - y.max(), y.min() - x.max())))
    for r in sorted(rows, reverse=True)[:40]: print(f"{r[0]:6.2f}  {r[1]:32s} prints {r[2]:8.3f} ({r[3]:.3f})   ours {r[4]:8.3f} ({r[5]:.3f})  {'apart' if r[6] > 0 else ''}")
