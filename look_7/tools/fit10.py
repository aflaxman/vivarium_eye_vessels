"""fit10.py CONFIG.json : fit9.py with the statistics of texture.py of both slabs besides ("texture": weight; without the likeness along and across, which takes long).

fit9.py CONFIG.json : fit8.py with the trial rule of the local background ("from", from_level.py), and with more measures: skewness and longer lags of the grain of the dark middle (mid_fit3.py), how unlike the squares of a picture are (squares.py; "squares": weight) and what the deep picture shows under wide upper vessels (under_wide.py; "under": weight). Every worker has a session of its own, so that it gets its share of the machine.

fit8.py CONFIG.json : as fit_cam.py (camera numbers by damped least squares, so that nominal scans of networks that are there have the measures of the 73 open real scans, deep and superficial at once), with three differences: what a number does not touch is not drawn or measured again (the drawing of quick.py); the grain of the deep dark middle by the way from its rim and by the superficial picture (mid_fit.py) is among the measures ("mid": weight); of our eyes the mean of the middle two thirds is taken.
CONFIG as there; more places: "rn.level", "rn.share" (removal_noise), "un.*" as there, "even.level", "even.least" (speckle_even), "lb.a", "lb.um". "rounds": 0 prints the table alone."""
import dataclasses, json, os, pickle, sys, time, warnings
warnings.filterwarnings("ignore")
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real", os.environ.get("TREE", S + "/mend") + "/src", S + "/tools", S + "/next/diag"]
import numpy as np
from multiprocessing import Pool
from PIL import Image
os.environ["LIGHT"] = "1"
import from_level, middle_grain, shape, squares, texture, under_wide, wide_grain, mid_fit3 as mid_fit
import pack_render as P
PAIRS = {"rn": ("removal_noise", ("level", "share")), "even": ("speckle_even", ("level", "least")), "lb": ("display.local_background", ("a", "um")), "bw": ("display.background_wide", ("a", "um"))}
OF_THE_PROJECTION = {"speckle_corr", "speckle_even", "look_law", "speckle_pairs", "speckle_rule", "gaps.looks", "gaps.power", "gaps.left", "gaps.soft", "gaps.width_px", "looks_max", "speckle_depth_um"}
DEEP_ONLY = ("noise.1.", "rn.", "un.", "slabs.deep.gain", "speckle_below", "removal_loss", "removal_grey"); UP_ONLY = ("noise.0.",)
OWN = {n: getattr(P.acquire, n) for n in ("cells_at_a_scans", "with_gaps", "project", "_lumen_outside")}


def places(numbers):
    """The numbers as pack_render.changed takes them."""
    numbers = dict(numbers); un = {k[3:]: numbers.pop(k) for k in list(numbers) if k.startswith("un.")}
    if un: numbers["uneven"] = {"capillaries": [un.get("cap_s", 1.0), un.get("cap_p", 1.5)], "venules": [un.get("ven_s", un.get("cap_s", 1.0)), un.get("ven_p", un.get("cap_p", 1.5))], "along_um": un.get("along", 130.0), "patches": [un.get("patch_q", 1.0), un.get("patch_um", 300.0)]}
    for short, (place, parts) in PAIRS.items():
        if f"{short}.{parts[0]}" in numbers: numbers[place] = tuple(numbers.pop(f"{short}.{p}") for p in parts)
    return numbers


def is_of_the_scene(place): return place in ("beam_fwhm_um", "overlap_b", "uneven") or (place.startswith(("slabs.", "noise.")) and place.endswith((".top", ".bottom")))


class Eye:
    def __init__(self, pattern, eye, preset):
        self.net = pickle.load(open(pattern.replace("*", str(eye)), "rb")); self.eye, self.preset = eye, P.presets.PRESETS[preset]; self.scenes = {}

    def draw(self, numbers, scan=0, keep=False):
        numbers = places(numbers); from_level.on(numbers.pop("from", 0.0)); of_scene = json.dumps({k: v for k, v in sorted(numbers.items()) if is_of_the_scene(k)}); p = P.changed(self.preset, numbers); nd, sg, meta, grid = self.net
        if of_scene in self.scenes: scene, kept = self.scenes[of_scene]
        else:
            scene, kept = P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"])), {}
            if keep: self.scenes[of_scene] = (scene, kept)
        scene = dataclasses.replace(scene, preset=p); proj = json.dumps({k: v for k, v in sorted(numbers.items()) if k in OF_THE_PROJECTION})
        def memo(name, key):
            def f(*a, **k):
                q = (name,) + key(a, k)
                if q in kept: return kept[q]
                r = OWN[name](*a, **k)
                if keep or name == "cells_at_a_scans" or (name == "project" and of_scene in self.scenes): kept[q] = r
                return r
            return f
        P.acquire.cells_at_a_scans = memo("cells_at_a_scans", lambda a, k: (a[2],)); P.acquire.with_gaps = memo("with_gaps", lambda a, k: (a[3], str(a[1]))); P.acquire._lumen_outside = memo("_lumen_outside", lambda a, k: tuple(a[2]))
        P.acquire.project = memo("project", lambda a, k: (a[3], str(a[4]), tuple(a[5]), k.get("stream"), k.get("above"), proj))
        try: return P.acquire.acquire(scene, 7000 + self.eye + 100000 * scan, P.Acquisition(), slabs=("superficial", "deep")).images
        finally:
            for name, own in OWN.items(): setattr(P.acquire, name, own)


def measured(im, tag, which, base=None):
    """The measures of one scan: {"deep": {...}, "superficial": {...}, "mid": {...}} of the slabs in `which`; `base` = (d, line, line_b, grey_line of both) of the first scan of the eye."""
    o, f = {}, {s: f"/dev/shm/d/fit/{tag}_{s}.png" for s in ("deep", "superficial")}
    for slab in which:
        Image.fromarray(im[slab]).save(f[slab])
        try: o[slab] = {**shape.measure(f[slab]), **middle_grain.one(f[slab]), **({"wide " + k: float(v) for k, v in wide_grain.of(f[slab]).items()} if slab == "superficial" else {})}
        except Exception as e: print("failed", tag, slab, repr(e), flush=True); o[slab] = {}
    if base is None: _, _, d, line, line_b = mid_fit.places(f["deep"], f["superficial"]); base = (d, line, line_b, o["deep"]["grey_line"], o["superficial"]["grey_line"])
    if "deep" in which:
        d, line, line_b, g, g_b = base; o["mid"] = mid_fit.measures(im["deep"].astype(float), im["superficial"].astype(float), d, line * o["deep"].get("grey_line", g) / g, line_b * (o["superficial"]["grey_line"] / g_b if "superficial" in o else 1.0))
        u = under_wide.of_pair(im["superficial"].astype(float), im["deep"].astype(float)); o["under"] = {k: float(u[under_wide.NAMES.index(k)]) for k in UNDER}
    for slab in which: o["squares " + slab] = squares.one(f[slab]); o["texture " + slab] = texture.one(f[slab])[1]
    for slab in which: os.remove(f[slab])
    return o, base


def one(job):
    pattern, eye, preset, sets, tag = job; E = Eye(pattern, eye, preset); out = []; base = None
    for i, (numbers, which) in enumerate(sets):
        o, base = measured(E.draw(numbers, keep=i == 0), f"{tag}_{eye}_{i}", which, base); out.append(o)
    return out


UNDER = {"grey on / elsewhere": 1.0, "black on": 1.0, "95th on / elsewhere": 0.7, "median on / elsewhere": 0.5}
SQUARES = {"300 mean: spread": 0.7, "300 95th: spread": 1.0, "300 black: spread": 0.7, "300 fine with mean": 0.5, "fine over mean": 0.5, "net over mean": 0.7, "600 mean: spread": 0.7, "600 95th: spread": 1.0, "600 black: spread": 0.5}


TEXTURE = {"amp_": 1.0, "cv_": 0.8, "p99_": 0.6, "p10_": 0.8, "cvall_": 0.4, "line_": 0.8, "strong_": 0.6, "aniso_": 0.6, "scale_": 0.4, "cohere_": 0.8, "grey_": 1.0, "soft_": 0.6, "softamp_": 0.6}


def of_real(f): u = under_wide.one(f.replace("_deep", "_superficial"), f); return {"under": {k: float(u[under_wide.NAMES.index(k)]) for k in UNDER}, "squares deep": squares.one(f), "squares superficial": squares.one(f.replace("_deep", "_superficial"))}


def middle_of_eyes(v):
    v = np.sort(v[np.isfinite(v)]); k = len(v) // 6
    return v[k : len(v) - k].mean() if len(v) else np.nan


def wanted(c):
    real, want = {}, []; number = lambda k: "".join(ch for ch in k.split("/")[-1].split("_")[0] if ch.isdigit())
    for slab, short in (("deep", "deep"), ("superficial", "up")):
        A, B = ({number(k): v for k, v in json.load(open(f"/dev/shm/d/real/{w}_{short}.json"))["real"].items()} for w in ("real", "ground")); assert len(A) == 73 and set(A) == set(B); real[slab] = [{**A[k], **B[k]} for k in A]
        if slab == "superficial": C = {number(k): v for k, v in json.load(open("/dev/shm/d/real/wide_up.json"))["real"].items()}; real[slab] = [{**A[k], **B[k], **C[k]} for k in A]
    kept = "/dev/shm/d/fit/real_more.json"
    if not os.path.exists(kept):
        import glob
        with Pool(3) as p: json.dump(p.map(of_real, sorted(glob.glob(S + "/real/aroma_open/good*_deep.png"))), open(kept, "w"))
    more = json.load(open(kept)); real["mid"] = json.load(open("/dev/shm/d/mid/real_mid3.json")); weights = {"deep": c["deep"], "superficial": c["up"], "mid": {}}
    for k in real["mid"][0]: weights["mid"][k] = c.get("mid", 0.5) * (0.35 if k.startswith("p99") else 1.0 if k.split()[0] in ("black", "spread") else 0.6 if k.startswith("mean") else 0.7)
    for s, t, w in (("under", UNDER, c.get("under", 0.7)), ("squares deep", SQUARES, c.get("squares", 0.7)), ("squares superficial", SQUARES, 0.4 * c.get("squares", 0.7))): real[s] = [m[s] for m in more]; weights[s] = {k: w * v for k, v in t.items()}
    for slab, short in (("deep", "deep"), ("superficial", "up")):
        T = json.load(open(f"/dev/shm/d/critic/tex_{short}.json"))["real"]; real["texture " + slab] = list(T.values()); weights["texture " + slab] = {k: c.get("texture", 0.5) * W for k in next(iter(T.values())) for p, W in TEXTURE.items() if k.startswith(p)}
    for s in weights:
        for n, w in weights[s].items(): v = np.array([q.get(n, np.nan) for q in real[s]], float); v = v[np.isfinite(v)]; want.append((s, n, np.median(v), max((np.percentile(v, 75) - np.percentile(v, 25)) / 1.349, 1e-9), w))
    return want


if __name__ == "__main__":
    c = json.load(open(sys.argv[1])); os.makedirs("/dev/shm/d/fit", exist_ok=True); want = wanted(c); names = list(c["start"]); x, step, lo, hi = (np.array([c["start"][n][i] for n in names], float) for i in range(4)); tag = os.path.basename(sys.argv[1]).split(".")[0]
    both = ("deep", "superficial"); part = lambda n: ("deep",) if n.startswith(DEEP_ONLY) else ("superficial",) if n.startswith(UP_ONLY) else both
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid, maxtasksperchild=1) as pool:
        def ask(X, which):
            """Weighted residuals of every set; NaN where a slab was not measured."""
            sets = [({**c["fixed"], **dict(zip(names, map(float, v)))}, w) for v, w in zip(X, which)]; got = pool.map(one, [(c["in"], e, c["preset"], sets, tag) for e in c["eyes"]], chunksize=1); out = []
            for i in range(len(X)): out.append([w * (middle_of_eyes(np.array([g[i].get(s, {}).get(n, np.nan) for g in got], float)) - med) / sd for s, n, med, sd, w in want])
            return np.array(out)
        soft = lambda r: float(np.sum(np.log1p((r / 2) ** 2) * 4)); tell = lambda x, r, what: print(f"{time.strftime('%H:%M:%S', time.gmtime())} {what} loss {soft(r):.1f}  " + " ".join(f"{n}={v:.4g}" for n, v in zip(names, x)), flush=True)
        save = lambda x: json.dump({**c["fixed"], **dict(zip(names, map(float, x)))}, open(c["out"], "w")); first = None; damp = c.get("damp", 1.0)
        for k in range(c["rounds"]):
            up = np.where(x + step <= hi, step, -step); X = [x] + [x + up * (np.arange(len(x)) == i) for i in range(len(x))]; R = ask(X, [both] + [part(n) for n in names]); r = np.nan_to_num(R[0], nan=5.0)
            if first is None: first = r; tell(x, r, "start")
            J = (np.nan_to_num(R[1:] - r, nan=0.0) / np.sign(up)[:, None]).T; w = 1 / (1 + (r / 2) ** 2); A = J.T @ (w[:, None] * J); b = J.T @ (w * r); tries = [damp * f for f in (0.3, 1.0, 4.0, 16.0)]; X = [np.clip(x - np.linalg.solve(A + d * np.eye(len(x)), b) * step, lo, hi) for d in tries]; Q = np.nan_to_num(ask(X, [both] * 4), nan=5.0); q = [soft(v) for v in Q]; i = int(np.argmin(q))
            if q[i] < soft(r) - 0.2: x, r, damp = X[i], Q[i], tries[i]; tell(x, r, f"round {k + 1}"); save(x)
            else: print("no better", min(q), flush=True); step = step / 2; damp *= 4
        if not c["rounds"]: r = first = np.nan_to_num(ask([x], [both])[0], nan=5.0); tell(x, r, "as given")
    for (s, n, med, sd, w), v, v0 in zip(want, r, first): print(f"  {s:20s}{n:26s} real {med:8.3f}  drawn {med + v / w * sd:8.3f}  {v0 / w:+5.1f} {v / w:+5.1f}")
    save(x)
