"""grain_fit.py OUT.json N WORKERS SEED ['JSON of fixed values']: the static noise of the deep dark middle by itself: a field of noise alone through the display and the print, held against the four published dark middles (120 um and more inside the rim): greys over the mean of the tissue, shapes at thresholds of the ranks, likeness of neighbours"""
import sys, json, os, warnings, dataclasses; warnings.filterwarnings("ignore")
A = sys.argv[1:]; OUT, N, WORKERS, SEED = A[0], int(A[1]), int(A[2]), int(A[3]); FIX = json.loads(A[4]) if len(A) > 4 else {}
sys.path[:0] = ["/dev/shm/look2"]; sys.argv = ["lab4.py", "show"]
import numpy as np, pickle
from scipy import ndimage as nd
import lab4, mink, strokes
strokes_of = strokes.strokes; NK = len(strokes.NAMES)
from lab4 import PAIRS, get, acquire
from print2 import as_print2
from lean import middle, CORNER, E as EDGE
from multiprocessing import Pool
UX = json.load(open("/dev/shm/look2/u7_f.json"))["x"]; WHITE = .261 * UX["white"]; BLACK = UX["black"] * WHITE; GAMMA = UX["gamma"]; k0 = pickle.load(open("/dev/shm/look2/kK2d/207.pkl", "rb")); DISP = k0["display"]
TISSUE = 39.0
PC = (50, 60, 70, 80, 90, 95)
def stats(p, w, t):
    q = p[w] / t; o = [q.mean(), np.median(q), q.std(), *np.percentile(q, (25, 75, 90, 97)), (p[w] < 1).mean()]
    s = np.array(mink.of_zone(p + np.random.default_rng(1).uniform(-.02, .02, p.shape), w)); s = s[[i for i in range(len(s)) if i % 6 != 1 or i < 12]]
    h = p - nd.gaussian_filter(p, 6); z = np.where(w, h - h[w].mean(), 0.); n = w.astype(float); ac = []
    for d in [(0, 1), (0, 2), (0, 3), (1, 0), (2, 0), (3, 0), (1, 1), (2, 2)]: a = np.roll(z, d, (0, 1)); b = np.roll(n, d, (0, 1)); ww = (n * b) > 0; ac.append((z * a)[ww].mean() / (z[w] ** 2).mean())
    k = strokes_of(p, w); return np.r_[o, s, k, ac]
def published():
    R = []
    for a, b in PAIRS.values():
        p = np.asarray(get(b), float); m, um = middle(p / 255.); w = m & (nd.distance_transform_edt(m) * 10 > 120); t = p[(nd.distance_transform_edt(~m) * 10 > 150) & ~CORNER].mean(); R.append(stats(p, w, t))
    return np.array(R)
SPACE = dict(iso=(0., 1., 0), dog0=(0., 1.2, 0), dog1=(.8, 6., 1), scale=(.004, .08, 1), sd_off=(-1.5, 4., 0), slow=(.0, 1.1, 0), fast=(.2, 1.3, 0), local0=(.3, 1.0, 0), local1=(8., 40., 1), smooth=(0., .8, 0), skew=(-1., 1., 0), cl=(0., .12, 0), cl_um=(20., 90., 1), rows=(0., .15, 0), along=(.4, 4., 1), across=(.0, .8, 0), mix=(0., 1., 0))
WAYS = np.pi * np.arange(12) / 12; FX, FY = np.meshgrid(np.fft.rfftfreq(300), np.fft.fftfreq(300))
def lined(p, along, across, mix):
    """the picture mixed with the largest, over twelve directions, of its means along a short line (Gaussian: sigma along and across, pixels)"""
    if mix <= 0: return p
    F = np.fft.rfft2(p); best = None
    for w in WAYS:
        u, v = FX * np.cos(w) + FY * np.sin(w), -FX * np.sin(w) + FY * np.cos(w); q = np.fft.irfft2(F * np.exp(-2 * np.pi ** 2 * ((along * u) ** 2 + (across * v) ** 2)), s=p.shape); best = q if best is None else np.maximum(best, q)
    return (1 - mix) * p + mix * best
def simulate(v, seed):
    r = np.random.default_rng(seed); n = 300; w_ = r.standard_normal((n, n)); z = nd.gaussian_filter(w_, (v["slow"], v["fast"]), mode="wrap"); z = z - v.get("dog0", 0.) * nd.gaussian_filter(z, v.get("dog1", 2.), mode="wrap") if v.get("dog0", 0.) > 0 else z; z /= z.std(); c = nd.gaussian_filter(r.standard_normal((n, n)), v["cl_um"] / 10., mode="wrap"); c /= c.std()
    z = np.sqrt(max(1 - v["cl"] - v["rows"], 0)) * z + np.sqrt(v["cl"]) * c + np.sqrt(v["rows"]) * r.standard_normal((n, 1))
    s = v["skew"]; z = z if abs(s) < 1e-6 else (np.exp(s * z) - np.exp(s * s / 2)) / np.sqrt(np.exp(2 * s * s) - np.exp(s * s))   # a normal field made skew to the right (above 0) or to the left
    if s < 0: z = -z * -1
    N_ = np.maximum(v["scale"] * (v["sd_off"] + z), 0.); disp = dataclasses.replace(DISP, local_background=(v["local0"], v["local1"]), background_wide=(UX["wide0"], UX["wide1"]), background_most=UX["most"])
    N_ = nd.gaussian_filter(N_, v["along"], mode="wrap") if v.get("iso") else lined(N_, v["along"], v["across"], v["mix"]); q = acquire.processed(N_, disp, 1.0, 10.0, None); return as_print2(acquire.grey_levels(q, BLACK, WHITE, GAMMA, 256), seed).astype(float)
P = published(); M = P.mean(0); SD = np.maximum(P.std(0, ddof=1), np.r_[.012, .012, .02, .008, .02, .04, .06, .03, .05 * np.abs(M[8:-8 - NK]) + 1e-3, .02 * np.abs(M[-8 - NK:-8]) + 1e-3, np.full(8, .025)]); G = [("greys", slice(0, 8)), ("shapes", slice(8, len(M) - 8 - NK)), ("strokes", slice(len(M) - 8 - NK, len(M) - 8)), ("likeness", slice(len(M) - 8, len(M)))]
W = np.zeros((300, 300), bool); W[70:230, 70:230] = True
def value(v, seeds=(1, 2)):
    x = np.mean([stats(simulate(v, s), W, TISSUE) for s in seeds], 0); z = np.clip((x - M) / SD, -5, 5); g = {n: float(np.sqrt(np.mean(z[i] ** 2))) for n, i in G}; return float(np.sqrt(np.mean([q ** 2 for q in g.values()]))), g, x
def draw(rng, c=None, w=1.):
    v = {}
    for n, (a, b, lg) in SPACE.items():
        if n in FIX: v[n] = FIX[n]; continue
        if c is None: v[n] = float(np.exp(rng.uniform(np.log(a), np.log(b))) if lg else rng.uniform(a, b))
        else: v[n] = float(np.clip(np.exp(np.log(c[n]) + w * .2 * np.log(b / a) * rng.standard_normal()) if lg else c[n] + w * .2 * (b - a) * rng.standard_normal(), a, b))
    return v
def job(v):
    try: return value(v)[:2]
    except Exception as e: return 99., {"error": str(e)[:80]}
if __name__ == "__main__":
    rng = np.random.default_rng(SEED); best = []
    with Pool(WORKERS) as pool:
        V = [draw(rng) for _ in range(N)]; R = pool.map(job, V, chunksize=8); best = sorted(zip([r[0] for r in R], range(N), V, R), key=lambda q: q[0])[:12]; print("first", [round(b[0], 2) for b in best[:5]], flush=True)
        for g in range(8):
            V = [draw(rng, best[rng.integers(len(best))][2], .8 * .72 ** g) for _ in range(N // 3)]; R = pool.map(job, V, chunksize=8); best = sorted([*best, *zip([r[0] for r in R], range(N), V, R)], key=lambda q: q[0])[:12]; print(g, round(best[0][0], 3), best[0][3][1], {n: round(q, 4) for n, q in best[0][2].items()}, flush=True)
    json.dump([dict(loss=b[0], v=b[2], groups=b[3][1]) for b in best], open(OUT, "w"))
