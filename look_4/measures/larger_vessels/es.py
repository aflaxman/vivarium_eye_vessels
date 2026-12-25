"""Search over the last steps of the camera on kept arrays: python es.py KEPT EYE,EYE START.json OUT.json GENERATIONS [free=NAME,NAME] [w:GROUP=W]"""
import sys; sys.path[:0] = ["/dev/shm/look2"]
import json, os, warnings; warnings.filterwarnings("ignore")
import numpy as np
from pathlib import Path
from multiprocessing import Pool
from scipy import ndimage as nd
import fast
from fast import deep_picture, camera_of, BASE, places
from haze_get import get, C
from deep_more import PAIRS, under, by_r
from veil_score import veil, dark
from in_bands import row as bands
yy, xx = np.mgrid[:300, :300]; OK = (np.hypot(yy - 150, xx - 150) > 75) & ~((yy < 45) & (xx < 45))


def scales(d):
    w = d[OK].mean(); s = [nd.gaussian_filter(d, q) for q in (.7, 1.4, 2.8, 5.6, 11.2, 22.4)]; return [(a - b)[OK].std() / w for a, b in zip(s[:-1], s[1:])] + [np.percentile(d[OK], q) / w for q in (20, 40, 60, 80, 90, 97, 99.5)] + [(d[OK] <= 1).mean()]


def groups(u, d): return {"bands": bands(u, d)[1:], "veil": veil(u, d), "under": under(u, d), "by r": by_r(d), "dark": dark(d), "scales": scales(d), "greys": [d[OK].mean(), *[np.percentile(d[OK], q) for q in (60, 80, 90, 97, 99.5)]]}


FLOOR = {"bands": [.02, .04, .05, .06, .08, .15, .05, .05, .05, .01, .02], "scales": [.05, .06, .05, .03, .02, .02, .04, .05, .06, .08, .15, .3, .02], "veil": None, "under": .10, "by r": .03, "dark": None, "greys": [3, 3, 5, 7, 9, 9]}


def targets():
    from veil_score import FLOOR as F2
    R = {n: groups(get(C + u), get(C + d)) for n, (u, d) in PAIRS.items()}; T = {}
    for g in FLOOR:
        a = np.array([R[n][g] for n in (("sacconi", "singer", "terheyden") if g in ("bands", "under", "greys") else R)], float); f = {"veil": F2["veil"], "dark": F2["middle"]}.get(g, FLOOR[g]); T[g] = (np.nanmean(a, 0), np.maximum(np.nanstd(a, 0, ddof=1), f))
    return T


rms = lambda z: float(np.sqrt(np.nanmean(np.clip(z, -8, 8) ** 2)))
SPACE = {"gain": ("log", .06, .6, 1.4), "n1_off": ("lin", .006, -.05, .03), "n1_30": ("log", .10, .012, .06), "n1_g": ("log", .25, .005, .3), "loss": ("lin", .08, .1, .95), "loss_pow": ("log", .20, .6, 3.), "veil": ("log", .20, .02, .6), "veil_px": ("log", .25, .5, 7.), "veil_c": ("lin", .07, 0., .7), "grain": ("lin", .03, 0., .5), "veil_pow": ("log", .25, .3, 12.), "blur": ("lin", .12, 0., 1.5), "blur_px": ("log", .25, .5, 8.), "blur_pow": ("log", .3, .3, 12.), "veil_cv": ("lin", .1, 0., 1.5)}


def load(folder, eyes):
    K = {}
    for e in eyes: z = np.load(Path(folder) / f"{e}.npz"); K[e] = {k: (z[k].astype(float) if z[k].ndim else float(z[k])) for k in z.files}; r = np.random.default_rng([77, int(e)]).normal(size=(300, 300)); f = nd.gaussian_filter(r, .7, mode="wrap"); K[e]["z2"] = f / f.std()
    return K


def score(x, detail=False):
    if detail: return _score(x, True)
    try: return _score(x)
    except Exception: return 9.0


def _score(x, detail=False):
    G = {}
    for e, k in KEPT.items():
        g = groups(k["up"], deep_picture(k, x, CAM, k["unit"], k["pitch"]).astype(float))
        for n, v in g.items(): G.setdefault(n, []).append(v)
    z = {n: rms((np.nanmean(np.array(v, float), 0) - TARGET[n][0]) / TARGET[n][1]) for n, v in G.items()}; each = {n: float(np.mean([rms((np.array(q, float) - TARGET[n][0]) / TARGET[n][1]) for q in v])) for n, v in G.items()}
    c = sum(WEIGHT.get(n, 1.0) * (z[n] + .5 * each[n]) for n in z) / sum(WEIGHT.get(n, 1.0) for n in z); return (c, z, each) if detail else c


def begin(folder, eyes, cam, w):
    global KEPT, CAM, TARGET, WEIGHT
    os.environ["OMP_NUM_THREADS"] = "1"; KEPT = load(folder, eyes); CAM = camera_of({**BASE, **places(cam)}); TARGET = targets(); WEIGHT = w


if __name__ == "__main__":
    folder, eyes, start, out, gens = sys.argv[1], sys.argv[2].split(","), json.loads(Path(sys.argv[3]).read_text()), Path(sys.argv[4]), int(sys.argv[5]); o = sys.argv[6:]; free = next((q[5:].split(",") for q in o if q.startswith("free=")), list(SPACE)); w = {q[2:].split("=")[0]: float(q.split("=")[1]) for q in o if q.startswith("w:")}; free = [n for n in free if n in SPACE]
    for n, v in (("loss_pow", 1.0), ("grain", 0.0), ("veil_cv", 0.0), ("veil_pow", 1.0), ("blur", 0.0), ("blur_px", 2.5), ("blur_pow", 1.5)): start.setdefault(n, v)
    to = lambda n, v: (np.log(max(v, 1e-6)) if SPACE[n][0] == "log" else v) / SPACE[n][1]; back = lambda n, c: float(np.clip(np.exp(c * SPACE[n][1]) if SPACE[n][0] == "log" else c * SPACE[n][1], *SPACE[n][2:]))
    rng = np.random.default_rng(int(next((q[5:] for q in o if q.startswith("seed=")), 5))); m = np.array([to(n, start[n]) for n in free]); C_ = np.eye(len(free)); step = .7; last = 9.0; lam, mu = 18, 6; wts = np.log(mu + .5) - np.log(np.arange(1, mu + 1)); wts /= wts.sum()
    with Pool(int(next((q[6:] for q in o if q.startswith("procs=")), 3)), begin, (folder, eyes, start, w)) as pool:
        full = lambda c: {**start, **{n: back(n, v) for n, v in zip(free, c)}}; best = (pool.apply(score, (start,)), start); print("start", round(best[0], 4), flush=True)
        for g in range(gens):
            L_ = np.linalg.cholesky(C_ + 1e-6 * np.eye(len(free))); P = [m + step * L_ @ rng.normal(size=len(free)) for _ in range(lam)]; f = pool.map(score, [full(p) for p in P], chunksize=1); i = np.argsort(f)
            if f[i[0]] < best[0]: best = (f[i[0]], full(P[i[0]])); out.write_text(json.dumps(best[1], indent=1))
            Y = np.array([P[j] for j in i[:mu]]) - m; new = wts @ Y; C_ = .8 * C_ + .2 * sum(a * np.outer(y, y) for a, y in zip(wts, Y / max(step, 1e-9))); C_ /= np.exp(np.linalg.slogdet(C_)[1] / len(free)); m = m + new; mean_now = float(np.mean([f[q] for q in i[:mu]])); step *= 1.05 if mean_now < last else .85; last = min(last, mean_now) if g else mean_now; step = float(np.clip(step, .10, .9))
            if g % 8 == 7: m = .5 * m + .5 * np.array([to(n, best[1][n]) for n in free])
            if g % 5 == 4: print(g + 1, "best", round(best[0], 4), "now", round(f[i[0]], 4), "step", round(step, 2), {n: round(best[1][n], 4) for n in free}, flush=True)
        for x, name in ((start, "start"), (best[1], "best")): c, z, each = pool.apply(score, (x, True)); print(name, round(c, 3), " ".join(f"{n} {z[n]:.2f}/{each[n]:.2f}" for n in z), flush=True)
