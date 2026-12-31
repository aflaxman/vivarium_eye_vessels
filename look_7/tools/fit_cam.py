"""fit_cam.py CONFIG.json : camera numbers (and, for trials, how the lumens spread) set by damped least squares so that nominal scans of networks that are there have the measures of the 73 open real scans, deep and superficial at once.
CONFIG: {"in": PATTERN, "eyes": [...], "preset": NAME, "fixed": {place: value}, "start": {place: [value, step, least, most]}, "deep": {measure: weight}, "up": {measure: weight}, "rounds": n, "out": FILE}.
Places as in draw.py (pack_render.changed), and "sx", "sy" (final smoothing along and across the scan line, pixels), "lum.g" (lumens of the lines of the deep bed: r -> m (r / m)^g), "lum.h" (the same of its small venules, about the same m)."""
import json, os, pickle, sys, time
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real", os.environ.get("TREE", S + "/mend") + "/src", S + "/tools", S + "/next/diag"]
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
import even_speckle, middle_grain, shape, two_rules, wide_grain
assert shape.__file__.startswith(S + '/tools_real')
import pack_render as P
KEEP = {}


def smoothing(sx, sy):
    def merged(volumes, smooth_px): return nd.gaussian_filter(np.mean(volumes, 0), (sy, sx), mode="nearest")
    return merged


def lumens(nodes, sg, g, h):
    if g == 1 and h == 1: return sg
    sg = sg.copy(); role, bed, r = sg["role"].to_numpy(), sg["bed"].to_numpy(), sg["radius"].to_numpy(float).copy(); line = (bed == 3) & np.isin(role, (7, 8, 9, 10)); twig = np.isin(role, (3, 5, 6)) & (bed == 3); m = np.median(r[line]); r[line] = m * (r[line] / m) ** g; r[twig] = m * (r[twig] / m) ** h; sg["radius"] = r.astype(sg["radius"].dtype); return sg


def pictures(pattern, eye, preset, numbers, scan=0):
    if (pattern, eye) not in KEEP: KEEP.clear(); KEEP[pattern, eye] = pickle.load(open(pattern.replace("*", str(eye)), "rb"))
    nodes, sg, meta, grid = KEEP[pattern, eye]; numbers = dict(numbers); p0 = P.presets.PRESETS[preset]; sx, sy = numbers.pop("sx", numbers.get("smooth_px", p0.smooth_px)), numbers.pop("sy", numbers.get("smooth_px", p0.smooth_px)); sg = lumens(nodes, sg, numbers.pop("lum.g", 1), numbers.pop("lum.h", 1))
    un = {k[3:]: numbers.pop(k) for k in list(numbers) if k.startswith("un.")}
    if un: numbers["uneven"] = {"capillaries": [un.get("cap_s", 1.0), un.get("cap_p", 1.5)], "venules": [un.get("ven_s", un.get("cap_s", 1.0)), un.get("ven_p", un.get("cap_p", 1.5))], "along_um": un.get("along", 130.0), "patches": [un.get("patch_q", 1.0), un.get("patch_um", 300.0)]}
    if "bw.a" in numbers: numbers["display.background_wide"] = (numbers.pop("bw.a"), numbers.pop("bw.um"))
    if "lb.a" in numbers: numbers["display.local_background"] = (numbers.pop("lb.a"), numbers.pop("lb.um"))
    if "near.a" in numbers: numbers["noise_beside_flow"] = (numbers.pop("near.a"), numbers.pop("near.um"))
    P.acquire.merged = smoothing(sx, sy); even_speckle.on(P.acquire, numbers.pop("even.c0", 0.0), 1.5, numbers.pop("even.least", 0.0)); two_rules.on(P.acquire, numbers.pop("row.along", 0.0))
    p = P.changed(p0, numbers); s = P.scene.build_scene(nodes, sg, meta, P.surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"])); return P.acquire.acquire(s, 7000 + eye + 100000 * scan, P.Acquisition(), slabs=("superficial", "deep")).images


def one(job):
    pattern, eye, preset, numbers, tag = job; im = pictures(pattern, eye, preset, numbers); o = {}
    for slab in ("deep", "superficial"):
        f = f"/dev/shm/d/fit/{tag}_{eye}_{slab}.png"; Image.fromarray(im[slab]).save(f)
        try: o[slab] = {**shape.measure(f), **middle_grain.one(f), **({"wide " + k: float(v) for k, v in wide_grain.of(f).items()} if slab == "superficial" else {})}
        except Exception as e: print("failed", eye, slab, repr(e), flush=True); o[slab] = {}
        os.remove(f)
    return o


if __name__ == "__main__":
    c = json.load(open(sys.argv[1])); os.makedirs("/dev/shm/d/fit", exist_ok=True); real = {}; want = []
    for slab, short in (("deep", "deep"), ("superficial", "up")):  # shape.py names a scan by its path or its number, middle_grain.py by its file: matched by the number
        number = lambda k: "".join(ch for ch in k.split("/")[-1].split("_")[0] if ch.isdigit()); A = {number(k): v for k, v in json.load(open(f"/dev/shm/d/real/real_{short}.json"))["real"].items()}; B = {number(k): v for k, v in json.load(open(f"/dev/shm/d/real/ground_{short}.json"))["real"].items()}
        assert len(A) == 73 and set(A) == set(B), (len(A), len(B), sorted(A)[:3], sorted(B)[:3]); real[slab] = {k: {**A[k], **B[k]} for k in A}
        if slab == "superficial":
            C = {number(k): v for k, v in json.load(open("/dev/shm/d/real/wide_up.json"))["real"].items()}; assert set(C) == set(A); real[slab] = {k: {**v, **C[k]} for k, v in real[slab].items()}
    for slab, short in (("deep", "deep"), ("superficial", "up")):
        for n, w in c[short].items(): v = np.array([q[n] for q in real[slab].values()], float); v = v[np.isfinite(v)]; want.append((slab, n, np.median(v), (np.percentile(v, 75) - np.percentile(v, 25)) / 1.349, w))
    names = list(c["start"]); x = np.array([c["start"][n][0] for n in names], float); step = np.array([c["start"][n][1] for n in names], float); lo = np.array([c["start"][n][2] for n in names], float); hi = np.array([c["start"][n][3] for n in names], float); tag = os.path.basename(sys.argv[1]).split(".")[0]
    with Pool(int(os.environ.get("JOBS", 4))) as pool:
        def ask(X):
            jobs = [(c["in"], e, c["preset"], {**c["fixed"], **dict(zip(names, map(float, v)))}, f"{tag}_{i}") for e in c["eyes"] for i, v in enumerate(X)]; got = pool.map(one, jobs, chunksize=1); k = len(X); out = []
            for i in range(k): mine = got[i::k]; out.append([w * (np.nanmean([m[s].get(n, np.nan) for m in mine]) - med) / sd for s, n, med, sd, w in want])
            return np.nan_to_num(np.array(out), nan=5.0)
        soft = lambda r: np.sum(np.log1p((r / 2) ** 2) * 4)
        def tell(x, r, what): print(f"{time.strftime('%H:%M:%S', time.gmtime())} {what} loss {soft(r):.1f}  " + " ".join(f"{n}={v:.4g}" for n, v in zip(names, x)), flush=True)
        r = ask([x])[0]; tell(x, r, "start"); damp = 1.0
        for k in range(c["rounds"]):
            up = np.where(x + step <= hi, step, -step); J = ((ask([x + up * (np.arange(len(x)) == i) for i in range(len(x))]) - r) / np.sign(up)[:, None]).T; w = 1 / (1 + (r / 2) ** 2); A = J.T @ (w[:, None] * J); b = J.T @ (w * r); tries = [damp * f for f in (0.3, 1.0, 4.0, 16.0)]; X = [np.clip(x - np.linalg.solve(A + d * np.eye(len(x)), b) * step, lo, hi) for d in tries]; R = ask(X); q = [soft(v) for v in R]; i = int(np.argmin(q))
            if q[i] < soft(r) - 0.2: x, r, damp = X[i], R[i], tries[i]; tell(x, r, f"round {k + 1}")
            else: print("no better", min(q)); step = step / 2; damp *= 4
        for (s, n, med, sd, w), v in zip(want, r): print(f"  {s:12s}{n:26s} real {med:8.3f}  drawn {med + v / w * sd:8.3f}  {v / w:+.1f}")
        json.dump({**c["fixed"], **dict(zip(names, map(float, x)))}, open(c["out"], "w"))
