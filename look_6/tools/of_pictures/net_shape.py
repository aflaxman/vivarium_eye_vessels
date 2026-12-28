"""net_shape.py FOLDER... EYES : the course of the lines of the deep bed in the network itself: median turn over 40 and 80 um, whether a turn goes on (1) or back (-1), length of a strand, by walking on through junctions as straight as can be."""
import pickle, sys
from collections import defaultdict
import numpy as np
from scipy import ndimage as nd
eyes = sys.argv[-1].split(",")


def walks(x, y, a, b):
    """long ways through the net: at a junction on to the piece that is straightest ahead, every piece used once"""
    near = defaultdict(list)
    for k, (i, j) in enumerate(zip(a.tolist(), b.tolist())): near[i].append((j, k)); near[j].append((i, k))
    used = np.zeros(len(a), bool); out = []
    order = np.argsort([len(near[i]) == 1 or len(near[j]) == 1 for i, j in zip(a.tolist(), b.tolist())])[::-1]
    for k in order.tolist():
        if used[k]: continue
        used[k] = True; way = [int(a[k]), int(b[k])]
        for _ in range(2):
            while True:
                p, q = way[-2], way[-1]; v = np.array([x[q] - x[p], y[q] - y[p]]); best = None
                for r, m in near[q]:
                    if used[m]: continue
                    u = np.array([x[r] - x[q], y[r] - y[q]]); c = float(u @ v / max(np.hypot(*u) * np.hypot(*v), 1e-12))
                    if c > 0.3 and (best is None or c > best[0]): best = (c, r, m)
                if best is None: break
                used[best[2]] = True; way.append(best[1])
            way.reverse()
        out.append(way)
    return out


for f in sys.argv[1:-1]:
    got = []
    for e in eyes:
        try: nds, sg, meta, grid = pickle.load(open(f"{f}/pk_{e}.pkl", "rb"))
        except FileNotFoundError: continue
        cx, cy = meta["field"]["centre"]; x, y = nds.x.to_numpy() - cx, nds.y.to_numpy() - cy; q = (sg.bed == 3).to_numpy(); a, b = sg.a.to_numpy()[q], sg.b.to_numpy()[q]
        t40, t80, on, sq, long = [], [], [], [], []
        for w in walks(x, y, a, b):
            p = np.column_stack([x[w], y[w]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
            if s[-1] < 0.1 or np.abs(p).max() > 1.5: long.append(s[-1]); continue
            long.append(s[-1]); n = int(s[-1] / 0.0033); at = np.linspace(0, s[-1], n); c = np.column_stack([np.interp(at, s, p[:, 0]), np.interp(at, s, p[:, 1])]); c = nd.gaussian_filter1d(c, 2.5, axis=0, mode="nearest")
            for lag, to in ((12, t40), (24, t80)):
                if n <= 2 * lag: continue
                v = c[lag:] - c[:-lag]; g = np.arctan2(v[:, 1], v[:, 0]); d = np.angle(np.exp(1j * (g[lag:] - g[:-lag]))); to.extend(np.degrees(np.abs(d)).tolist())
                if lag == 12 and len(d) > lag: on.extend((d[lag:] * d[:-lag]).tolist()); sq.extend((d ** 2).tolist())
        got.append((np.median(t40), np.percentile(t40, 90), np.median(t80), np.mean(on) / np.mean(sq), np.average(long, weights=long)))
    if got: print(f"{'/'.join(f.split('/')[-2:]):16s} eyes {len(got)}  turn40 {np.mean([g[0] for g in got]):5.1f}  p90 {np.mean([g[1] for g in got]):5.1f}  turn80 {np.mean([g[2] for g in got]):5.1f}  curl {np.mean([g[3] for g in got]):6.3f}  walk mm {np.mean([g[4] for g in got]):.3f}")
