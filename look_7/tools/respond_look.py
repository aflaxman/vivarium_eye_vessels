"""respond_look.py CAMERA.json STEPS.json SPREAD.json FACTORS.json OUT RUNS SEED : a design of two levels for the READERS (design_kit.py, design_marks.py): what changes the look of FINISHED networks, of the camera and of the finished pictures.
Networks: the package's (eyes 507-518, 459-466). 96 runs (Hadamard 48 and its mirror), each one eye with its network factors at one of two levels, seen by two scans; the camera's and the picture's factors ("cam ...") of the second scan are the
mirror of the first; every scan has camera numbers of its own besides (drawn_spread.py, key cov). FACTORS.json: {name: [low, high]}; names: see changed_net() and shot(). JOBS processes; what is there is not made again."""
import json, os, pickle, sys, time, warnings
S = "SCRATCH"; TREE = os.environ.setdefault("TREE", S + "/trial2"); sys.path[:0] = [TREE + "/src", S + "/tools", S + "/next/diag", S + "/tools_real"]; warnings.filterwarnings("ignore")
import numpy as np
from multiprocessing import Pool
from scipy import ndimage as ndi
from scipy.special import ndtr
from net_smooth import divided, smoothed
from net_vessels import vessels
NETS = {**{e: f"/dev/shm/d/lines1/net/n_{e}.pkl" for e in range(507, 519)}, **{e: f"/dev/shm/d/unseen4/F/pk_{e}.pkl" for e in range(459, 467)}}


def field_of(rng, wave_mm, x, y, step=0.01, half=2.6):
    """A smooth random number (mean 0, spread 1) at places x, y (mm), waves of about wave_mm."""
    n = int(2 * half / step); f = rng.standard_normal((n, n)); s = wave_mm / 4.5 / step; f = ndi.gaussian_filter(f, s, mode="wrap") - ndi.gaussian_filter(f, 2.2 * s, mode="wrap"); f /= f.std()
    return ndi.map_coordinates(f, [np.clip((y + half) / step, 0, n - 1), np.clip((x + half) / step, 0, n - 1)], order=1)


def rim_of(x, y, n=72):
    r, t = np.hypot(x, y), np.arctan2(y, x); near = r < 1.4; k = ((t + np.pi) / (2 * np.pi) * n).astype(int) % n; edge = np.array([np.quantile(r[near & ((k - j) % n <= 1)], .02) if (near & ((k - j) % n <= 1)).sum() > 20 else np.nan for j in range(n)]); edge = np.where(np.isfinite(edge), edge, np.nanmedian(edge))
    for _ in range(3): edge = (np.roll(edge, 1) + 2 * edge + np.roll(edge, -1)) / 4
    return r - np.interp((t + np.pi) / (2 * np.pi) * n, np.arange(-1, n + 1) + 0.5, np.r_[edge[-1], edge, edge[0]])


def links(a, b, x, y, n):
    """The ways between two joints of the graph a, b: for every piece its way, the length of every way (mm), and whether both its ends are joints."""
    deg = np.bincount(np.r_[a, b], minlength=n); at = {}
    for i, (p, q) in enumerate(zip(a.tolist(), b.tolist())): at.setdefault(p, []).append(i); at.setdefault(q, []).append(i)
    of = np.full(len(a), -1); long, both = [], []; L = np.hypot(x[a] - x[b], y[a] - y[b])
    for i in range(len(a)):
        if of[i] >= 0: continue
        k = len(long); of[i] = k; total = L[i]; ends = []
        for start, here in ((i, b[i]), (i, a[i])):
            j = start
            while deg[here] == 2:
                nxt = [m for m in at[here] if m != j]
                if not nxt or of[nxt[0]] == k: break
                j = nxt[0]; of[j] = k; total += L[j]; here = b[j] if a[j] == here else a[j]
            ends.append(here)
        long.append(total); both.append(deg[ends[0]] > 2 and deg[ends[1]] > 2 and ends[0] != ends[1])
    return of, np.array(long), np.array(both)


def changed_net(net, f, seed):
    """The network with its look changed: smooth (um, 0 not), curl (um rms of a shift with waves of .15 mm), rim (share of the area at the rim, all .25 mm outside), open (share of links under 80 um taken away), spread (sd of the logarithm of the area from vessel to vessel),
    hubs (share of the area of the crowns), middle (factor on the area of the intermediate bed), tilt (share by which the area rises and falls across the field)"""
    nd, sg, meta, grid = net; rng = np.random.default_rng([seed, 8101]); nd, sg = nd.copy(), sg.copy(); deep = lambda: (sg["bed"].to_numpy() == 3) & (sg["a"].to_numpy() != sg["b"].to_numpy())
    if f.get("open", 0) > 0:
        i = np.flatnonzero(deep()); a, b = sg["a"].to_numpy()[i], sg["b"].to_numpy()[i]; of, long, both = links(a, b, nd["x"].to_numpy(float), nd["y"].to_numpy(float), len(nd)); role = sg["role"].to_numpy()[i]; crown = np.bincount(of, weights=role != 7, minlength=len(long)) > 0
        gone = both & (long < 0.08) & ~crown & (rng.random(len(long)) < f["open"]); sg = sg[~np.isin(np.arange(len(sg)), i[gone[of]])].reset_index(drop=True)
    if f.get("smooth", 0) > 0: nd, sg, _ = smoothed(nd, sg, f["smooth"] / 1000, 400)
    if f.get("curl", 0) > 0:
        if not f.get("smooth", 0) > 0: nd, sg = divided(nd, sg, deep())
        x, y = nd["x"].to_numpy(float), nd["y"].to_numpy(float); u, v = field_of(rng, 0.15, x, y), field_of(rng, 0.15, x, y); nd["x"], nd["y"] = (x + f["curl"] / 1000 * u).astype(nd["x"].dtype), (y + f["curl"] / 1000 * v).astype(nd["y"].dtype)
    x, y = nd["x"].to_numpy(float), nd["y"].to_numpy(float); a, b, bed, role = (sg[c].to_numpy() for c in ("a", "b", "bed", "role")); r = sg["radius"].to_numpy(float).copy(); mx, my = (x[a] + x[b]) / 2, (y[a] + y[b]) / 2
    if f.get("spread", 0) > 0:
        i = np.flatnonzero((bed == 3) & (role == 7) & (a != b)); of, long, _ = vessels(x, y, a[i], b[i]); s = f["spread"]; r[i] *= np.exp(0.5 * (s * rng.standard_normal(len(long)) - s * s / 2))[of]
    if f.get("hubs", 1) != 1: i = (bed == 3) & (role == 3); r[i] *= np.sqrt(f["hubs"])
    if f.get("middle", 1) != 1: i = (bed == 2) & (role == 7); r[i] *= np.sqrt(f["middle"])
    if f.get("rim", 1) < 1: i = np.flatnonzero((bed == 3) & np.isin(role, (3, 7))); u = np.clip(rim_of(mx[i], my[i]) / 0.25, 0, 1); r[i] *= np.sqrt(f["rim"] + (1 - f["rim"]) * u * u * (3 - 2 * u))
    if f.get("tilt", 0) > 0: t = 2 * np.pi * rng.random(); i = np.isin(bed, (2, 3)); u = np.clip((mx * np.cos(t) + my * np.sin(t)) / 1.5, -1.3, 1.3); r[i] *= np.sqrt(np.maximum(1 + f["tilt"] * u, .1))[i]
    sg["radius"] = r.astype(sg["radius"].dtype); return nd, sg, meta, grid


def finished(a, f, seed):
    """The finished greys: softened in patches (soft: share, softsigma um, softscale um, power 2), blurred all over (whole, um), times a factor (dark)"""
    a = a.astype(float); u = 3000.0 / a.shape[0]
    if f.get("soft", 0) > 0: rng = np.random.default_rng([seed, 77]); n = ndi.gaussian_filter(rng.standard_normal(a.shape), f["softscale"] / 2.355 / u, mode="wrap"); w = f["soft"] * ndtr(n / n.std()) ** 2; a = (1 - w) * a + w * ndi.gaussian_filter(a, f["softsigma"] / u, mode="reflect")
    if f.get("whole", 0) > 0: a = ndi.gaussian_filter(a, f["whole"] / u, mode="reflect")
    return np.clip(np.rint(a * f.get("dark", 1)), 0, 255).astype(np.uint8)


def shot(net, base, steps, spread, f, seed, out):
    """One scan (its two pictures) of a network; loss, grey, grain stand in the camera's numbers before the draw of the scan"""
    from PIL import Image
    import pack_render as P
    from drawn_spread import numbers_of
    from vivarium_eye_vessels.octa import randomise
    assert P.presets.__file__.startswith(TREE), P.presets.__file__
    base = json.loads(json.dumps(base))
    if "loss" in f: base["removal_loss"] = f["loss"]
    if "grey" in f: base["removal_grey"] = f["grey"]
    if "grain" in f: base["noise.1.corr_fast_px"] += f["grain"]; base["noise.1.corr_slow_px"] += 1.2 * f["grain"]
    numbers, _ = numbers_of(base, steps, spread, "cov", 1.0, seed); nd, sg, meta, grid = net; p = P.changed(P.presets.PRESETS["plex_3mm_export"], numbers)
    s = P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"])); im = P.acquire.acquire(s, seed, randomise.draw(p, seed, only=("motion",)), slabs=("superficial", "deep")).images
    Image.fromarray(im["superficial"]).save(out + ".png"); Image.fromarray(finished(im["deep"], f, seed)).save(out + "_deep.png")


def levels(names, signs, factors, q):
    cam = [n.startswith("cam ") for n in names]; return {n.replace("cam ", ""): factors[n][int((s * (1 - 2 * q) if c else s) > 0)] for n, s, c in zip(names, signs, cam)}


def one(job):
    r, d, factors, base, steps, spread, out, seed = job; t = time.time(); e = d["eye"][r]; signs = d["signs"][r]
    if os.path.exists(f"{out}/r_{r}_1_deep.png"): return
    try:
        with np.errstate(all="ignore"):
            net = changed_net(pickle.load(open(NETS[e], "rb")), levels(d["names"], signs, factors, 0), seed + r)
            for q in (0, 1): shot(net, base, steps, spread, levels(d["names"], signs, factors, q), seed + 100000 * q + r, f"{out}/r_{r}_{q}")
        print("run", r, "eye", e, len(net[1]), "pieces", round(time.time() - t), "s", flush=True)
    except Exception as x: print("run", r, "eye", e, "FAILED", repr(x)[:400], flush=True)


if __name__ == "__main__":
    from respond_layout import plan
    camera, steps, spread, factors, out, share, seed = sys.argv[1:8]; os.makedirs(out, exist_ok=True); base, steps, spread, factors = (json.load(open(f)) for f in (camera, steps, spread, factors)); f = out + "/design.json"; seed = int(seed)
    if not os.path.exists(f): d = plan({k: 0 for k in factors}, {}, sorted(NETS), seed); keep = [i for i, n in enumerate(d["names"]) if n != "cam blur"]; json.dump({"names": [d["names"][i] for i in keep], "signs": [[s[i] for i in keep] for s in d["signs"]], "eye": d["eye"], "factors": factors, "seed": seed}, open(f, "w"))
    d = json.load(open(f)); lo, hi = map(int, share.split("-"))
    with Pool(int(os.environ.get("JOBS", 3)), maxtasksperchild=8, initializer=os.setsid) as pool: pool.map(one, [(r, d, factors, base, steps, spread, out, seed) for r in range(lo, min(hi, len(d["signs"])))], chunksize=1)
