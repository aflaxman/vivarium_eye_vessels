"""mid_fit.py OUT.json ROUNDS NAMES : the numbers of the static noise of the deep slab and of what the removal takes from it, set so that the grain of the deep dark middle has what the 73 open scans have, by the distance from its rim and by the superficial picture above it. NAMES: which numbers are free (comma list of the keys of START)."""
import glob, json, os, sys, time, warnings; warnings.filterwarnings("ignore")
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np
from scipy import ndimage as nd
from PIL import Image
from multiprocessing import Pool
START = {"noise.1.scale": (0.0175, 0.0015, 0.004, 0.05), "noise.1.offset": (0.0691, 0.006, 0.0, 0.3), "noise.1.corr_fast_px": (0.78, 0.08, 0, 1.6), "noise.1.corr_slow_px": (0.619, 0.08, 0, 1.6), "noise.1.thin_power": (0.333, 0.15, 0, 3), "noise.1.skew": (0.0, 0.2, 0, 1.5), "level": (0.03, 0.01, 0, 0.3), "share": (0.0, 0.3, 0, 6), "wide": (0.03, 0.015, 0, 0.6), "um": (60.0, 15.0, 12, 250), "k": (0.0, 0.2, 0, 3), "from": (0.14, 0.03, 0.0, 0.4), "smooth_px": (0.587, 0.05, 0.3, 0.8), "display.black": (0.0187, 0.01, -0.05, 0.1),
         "noise.0.scale": (0.0145, 0.0015, 0.004, 0.05), "noise.0.offset": (0.0944, 0.006, 0.0, 0.3), "noise.0.thin_power": (0.121, 0.1, 0, 3), "display.background_most": (0.863, 0.1, 0.0, 1.5), "slabs.deep.gain": (0.933, 0.03, 0.5, 1.6)}
EDGES = [0, 40, 80, 120, 160, 200, 250, 300, 400, 600]; EYES = [int(e) for e in os.environ.get("EYES", "459,460,461,463,464,465,467,469").split(",")]; NETS = os.environ.get("NETS", "/dev/shm/d/unseen/NEW/pk_*.pkl"); HAVE = {}; VESSELS = json.loads(os.environ.get("VESSELS", "{}"))


def places(deep, up):
    from middle_profile import middle; from shape import UP, UM
    a, dark, line = middle(deep); b, dark_b, line_b = middle(up); n = a.shape[0]; pick = (np.arange(n) * UP + UP // 2).astype(int); d = (nd.distance_transform_edt(dark) * UM)[np.ix_(pick, pick)]; return a, b, d, line, line_b


def lags(a, m):
    o = []
    for dy, dx in ((0, 1), (1, 0), (0, 2), (2, 0), (0, 3), (3, 0)):
        p, q = a[: a.shape[0] - dy, : a.shape[1] - dx], a[dy:, dx:]; w = m[: a.shape[0] - dy, : a.shape[1] - dx] & m[dy:, dx:]; o.append(np.corrcoef(p[w], q[w])[0, 1] if w.sum() > 200 else np.nan)
    return o


def measures(a, b, d, line, line_b):
    o = {}
    for lo, hi in zip(EDGES, EDGES[1:]):
        m = (d > lo) & (d <= hi); k = f"{lo}-{hi}"
        if m.sum() < 60: o.update({f"{w} {k}": np.nan for w in ("black", "mean", "spread", "p90", "p99")}); continue
        v = a[m] / line; o[f"black {k}"] = (a[m] < 0.5).mean(); o[f"mean {k}"] = v.mean(); o[f"spread {k}"] = v.std(); o[f"p90 {k}"] = np.percentile(v, 90); o[f"p99 {k}"] = np.percentile(v, 99)
    u = np.minimum(b / line_b, 1.5); m = d > 30; k = (a < 0.5).astype(float); s = m.astype(float); w = np.maximum(nd.gaussian_filter(s, 6), 1e-9); ks = nd.gaussian_filter(k * s, 6) / w; slope = lambda x, y: float(((x[m] - x[m].mean()) * (y[m] - y[m].mean())).sum() / ((x[m] - x[m].mean()) ** 2).sum())
    if m.sum() > 200: o["black by upper px"] = slope(u, k); o["black by upper 30"] = slope(nd.gaussian_filter(u, 3), ks); o["black by upper 100"] = slope(nd.gaussian_filter(u, 10), ks); o["black by rim"] = slope(np.minimum(d, 350) / 1000, ks); o["grey by upper px"] = slope(u, a / line)
    for name, z in (("centre", d > 200), ("ring", (d > 40) & (d <= 160))):
        o.update({f"lag {l} {name}": v for l, v in zip(("x1", "y1", "x2", "y2", "x3", "y3"), lags(a, z))}); v = a[z]; o[f"skewness {name}"] = ((v - v.mean()) ** 3).mean() / v.std() ** 3 if z.sum() > 200 else np.nan
    return o


def real(f): return measures(*places(f, f.replace("_deep", "_superficial")))


def split(numbers):
    import from_level; numbers = dict(numbers); level = numbers.pop("from", 0.0); from_level.on(level); a = numbers.get("display.local_background", (0.568, 22.0))[0]
    for n, v in (("display.black", 0.0187), ("display.white", 0.72)): numbers[n] = numbers.get(n, v) + a * level
    return split_(numbers)


def split_(numbers): numbers = dict(numbers); t = [numbers.pop(k, 0.0) for k in ("level", "share", "wide")] + [numbers.pop("um", 60.0), numbers.pop("k", 0.0)]; return {**numbers, "taken": t}


def one(job):
    eye, sets = job
    if eye not in HAVE:
        from quick import Quick
        q = Quick(NETS.replace("*", str(eye)), "plex_3mm_export", eye, VESSELS); im = q.draw({}); f = f"/dev/shm/d/mid/tmp_{os.getpid()}"; Image.fromarray(im["deep"]).save(f + "_deep.png"); Image.fromarray(im["superficial"]).save(f + ".png"); _, _, d, line, line_b = places(f + "_deep.png", f + ".png"); HAVE[eye] = (q, d, line, line_b)
    q, d, line, line_b = HAVE[eye]; out = []
    for numbers in sets: im = q.draw(split(numbers)); out.append(measures(im["deep"].astype(float), im["superficial"].astype(float), d, line, line_b))
    return out


def workers(eyes, inbox, outbox):
    while True:
        sets = inbox.get()
        if sets is None: return
        outbox.put([(e, KEEP_ONE(e, sets)) for e in eyes])


KEPT = {}
def KEEP_ONE(e, sets):
    global HAVE
    HAVE = KEPT.setdefault(e, {}); return one((e, sets))


if __name__ == "__main__":
    import multiprocessing as mp
    out, rounds, names = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(","); more = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}; cache = "/dev/shm/d/mid/real_mid3.json"
    if not os.path.exists(cache):
        with Pool(3) as p: json.dump(p.map(real, sorted(glob.glob(S + "/real/aroma_open/good*_deep.png"))), open(cache, "w"))
    R = json.load(open(cache)); keys = list(R[0]); T = np.array([[r.get(k, np.nan) for k in keys] for r in R], float); med = np.nanmedian(T, 0); sd = (np.nanpercentile(T, 75, 0) - np.nanpercentile(T, 25, 0)) / 1.349
    weight = np.array([0.35 if k.startswith("p99") else 1.0 if k.split()[0] in ("black", "spread", "mean") else 0.7 for k in keys]); weight[[i for i, k in enumerate(keys) if k.startswith("mean")]] = 0.6
    jobs = int(os.environ.get("JOBS", 2)); box = [(mp.Queue(), mp.Queue()) for _ in range(jobs)]; crew = [mp.Process(target=workers, args=(EYES[i::jobs], *box[i]), daemon=True) for i in range(jobs)]; [c.start() for c in crew]
    x = np.array([more.get(n, START[n][0]) for n in names], float); step = np.array([START[n][1] for n in names]); lo, hi = (np.array([START[n][i] for n in names], float) for i in (2, 3)); fixed = {k: v for k, v in more.items() if k not in names}
    def ask(X):
        sets = [{**fixed, **dict(zip(names, map(float, v)))} for v in X]; [b[0].put(sets) for b in box]; got = [g for b in box for g in b[1].get()]; M = np.array([[[m.get(k, np.nan) for k in keys] for m in g[1]] for g in got], float); return np.nanmedian(M, 0)
    dev = lambda M: np.nan_to_num((M - med) / sd * weight, nan=0.0); soft = lambda r: float(np.sum(np.log1p((r / 1.5) ** 2) * 2.25))
    m = ask([x])[0]; m0 = m; r = dev(m); print("start", round(soft(r), 2), flush=True); damp = 0.3
    for k in range(rounds):
        up = np.where(x + step <= hi, step, -step); J = ((dev(ask([x + up * (np.arange(len(x)) == i) for i in range(len(x))])) - r) / np.sign(up)[:, None]).T; w = 1 / (1 + (r / 1.5) ** 2); A = J.T @ (w[:, None] * J); b = J.T @ (w * r); f = [damp * z for z in (0.1, 0.3, 1.0, 4.0, 16.0)]; X = [np.clip(x - np.linalg.solve(A + z * np.diag(np.diag(A) + 1e-3), b) * step, lo, hi) for z in f]; M = ask(X); q = [soft(dev(v)) for v in M]; i = int(np.argmin(q))
        if q[i] < soft(r) - 0.02: x, m, r, damp = X[i], M[i], dev(M[i]), max(f[i], 1e-3)
        else: damp *= 8; step = step * 0.6
        print(time.strftime("%H:%M:%S", time.gmtime()), f"round {k + 1} loss {soft(r):.2f} ", " ".join(f"{n}={v:.4g}" for n, v in zip(names, x)), flush=True)
        if damp > 1e4: break
    [b[0].put(None) for b in box]; json.dump({**fixed, **dict(zip(names, map(float, x)))}, open(out, "w"))
    print(f"{'':22s}{'real':>9s}{'before':>9s}{'now':>9s}{'  (robust SDs off, before and now)'}"); [print(f"{k:22s}{a:9.3f}{b0:9.3f}{b1:9.3f}   {(b0 - a) / s:+5.1f} {(b1 - a) / s:+5.1f}") for k, a, b0, b1, s in zip(keys, med, m0, m, sd)]
