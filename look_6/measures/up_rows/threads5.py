"""How long fine threads run on, and how they begin at larger vessels: python threads5.py FOLDER WORKER WORKERS  -> FOLDER/NAME.threads.json; or  python threads5.py show KIND=PIC ..."""
import sys, warnings, json
warnings.filterwarnings("ignore")
sys.path[:0] = ["SCRATCH/agents/up_rows/scripts"]
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from combed5 import ground, G, Z, UM
from larger import at_the_tissue, REF, middle_of


def threads(raw):
    """along: how bright it is so far on along a thread, over the thread itself, at 20, 30, 40, 50, 60, 80, 100 um; across the same at 15 and 30; the length for which a thread can be followed (median, 80 %);
    from the walls of the larger vessels: of all places on a wall, the share from which a thread can be followed outward for 60, 100 and 150 um, and the mean height along it over that of the net."""
    p, ok = ground(raw); q = nd.zoom(p, Z, order=3); o = nd.zoom(ok.astype(float), Z, order=0) > 0.5; w = o.astype(float); s = nd.gaussian_filter(q, 1.8); gy, gx = np.gradient(s); f = lambda a, um: nd.gaussian_filter(a * w, um / UM); a, b, c = f(gx * gx, 12), f(gy * gy, 12), f(gx * gy, 12); way = 0.5 * np.arctan2(2 * c, a - b) + np.pi / 2
    k = o & (nd.gaussian_filter(w, 40 / UM) > 0.8); ys, xs = np.nonzero(k); rng = np.random.default_rng(5); pick = rng.permutation(len(ys))[:12000]; ys, xs = ys[pick], xs[pick]; t = way[ys, xs]; z = (s - s[o].mean()) / s[o].std(); at = z[ys, xs]; ridge = at > 0.8; out = []

    def prof(turn, dist):
        v = []
        for d in dist:
            y2, x2 = ys + d / UM * np.sin(t + turn), xs + d / UM * np.cos(t + turn); g = (y2 >= 0) & (x2 >= 0) & (y2 < q.shape[0] - 1) & (x2 < q.shape[1] - 1); g[g] &= o[np.rint(y2[g]).astype(int), np.rint(x2[g]).astype(int)]; m = g & ridge; v.append(float(nd.map_coordinates(z, [y2[m], x2[m]], order=1).mean() / z[ys[m], xs[m]].mean()))
        return v
    out += prof(0.0, (20, 30, 40, 50, 60, 80, 100)) + prof(np.pi / 2, (15, 30))

    def follow(y, x, a, most, free):
        total, heights = 0.0, []
        while total < most:
            c = [(y + 8 / UM * np.sin(a + e), x + 8 / UM * np.cos(a + e), e) for e in np.radians((-30, -15, 0, 15, 30))]; c = [(u, v, e) for u, v, e in c if 1 < u < q.shape[0] - 2 and 1 < v < q.shape[1] - 2 and (free or o[int(round(u)), int(round(v))])]
            if not c: break
            u, v, e = max(c, key=lambda r: s[int(round(r[0])), int(round(r[1]))]); h = s[int(round(u)), int(round(v))]
            if h < 65: break
            a += e; y, x = u, v; total += 8; heights.append(h)
        return total, heights
    run = np.array([sum(follow(float(y), float(x), way[y, x] + side, 600, False)[0] for side in (0, np.pi)) for y, x in zip(ys[ridge][:1200], xs[ridge][:1200])]); out += [float(np.median(run)) / 100, float(np.percentile(run, 80)) / 100]
    soft = nd.gaussian_filter(q, 1.0 * Z); wide = nd.binary_opening(soft > 150, structure=np.ones((3, 3)), iterations=int(0.9 * Z)); lab, n = nd.label(wide); size = np.bincount(lab.ravel()) * UM**2; wide &= size[lab] > 6000; dist = nd.distance_transform_edt(~wide); ring = (dist > 0) & (dist <= 1.5); m, _, _ = middle_of(at_the_tissue(raw, REF).astype(float)); m = nd.zoom(m.astype(float), q.shape[0] / m.shape[0], order=1) > 0.5; away = nd.distance_transform_edt(~m) * UM; ring &= away > 80; ring[:30] = ring[-30:] = ring[:, :30] = ring[:, -30:] = False; wy, wx = np.nonzero(ring); dy, dx = np.gradient(nd.gaussian_filter(dist, 2)); reach, high = [], []
    for y, x in list(zip(wy, wx))[:: max(1, len(wy) // 2500)]:
        n = np.arctan2(dy[y, x], dx[y, x]); best = max((follow(y + 9 / UM * np.sin(n), x + 9 / UM * np.cos(n), n + e, 160, True) for e in np.radians((-40, 0, 40))), key=lambda r: r[0]); reach.append(best[0]); high.append(np.mean(best[1]) if best[0] >= 100 else np.nan)
    reach = np.array(reach); out += [float((reach >= 60).mean()), float((reach >= 100).mean()), float((reach >= 150).mean()), float(np.nanmean(high) / s[o].mean())]
    return out


NAMES = ["al 20", "30", "40", "50", "60", "80", "100", "ac 15", "30", "run 50", "80", "from 60", "100", "150", "high"]
if __name__ == "__main__":
    if sys.argv[1] == "show":
        kinds = {}; print(" " * 14 + "".join(f"{n:>8s}" for n in NAMES))
        for g in sys.argv[2:]:
            n, path = g.split("=", 1); v = threads(G(path)); kinds.setdefault(n.split("_")[0], []).append(v); print(f"{n:14s}" + "".join(f"{x:8.3f}" for x in v), flush=True)
        for k, v in kinds.items(): print(f"MEAN {k:9s}" + "".join(f"{x:8.3f}" for x in np.mean(v, 0))); print(f"  sd {k:9s}" + "".join(f"{x:8.3f}" for x in np.std(v, 0, ddof=1)))
    else:
        folder, worker, workers = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
        for i, p in enumerate(sorted(folder.glob("*.png"))):
            r = p.with_suffix(".threads.json")
            if i % workers == worker and not r.exists() and p.with_suffix(".json").exists() and not p.name.endswith(".export.png"): r.write_text(json.dumps(threads(G(p))))
