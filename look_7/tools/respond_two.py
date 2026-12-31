"""respond_two.py CAMERA.json STEPS.json SPREAD.json FACTORS.json OUT RUNS SEED : the second design of two levels for the READERS (design_kit.py, design_marks.py), bolder than respond_look.py: finished networks of the eyes 507-518, the camera and the finished pictures.
96 runs (Hadamard 48 and its mirror), each one eye with its network factors at one of two levels, seen by two scans; the factors "cam ..." of the second scan are the mirror of the first; every scan has camera numbers of its own besides (drawn_spread.py, key cov).
Network factors: layout (0 the package's, 1 varied.py's), mosaic (1: the deep bed put together in regions of about 700 um from four layouts of the eye), open (share of links under 120 um taken away), curl (um rms, waves of .15 mm), spread (sd of the logarithm of the area from vessel to vessel),
middle (factor on the area of the intermediate bed), rim (share of the area at the rim, all .25 mm outside), stars (share of the feet whose crown keeps .15 of its area and whose surroundings are disordered). Camera: field (0, 1: one Weibull field in the plane), scale, smooth, patch, grey, grain, halo, soft, softsigma. env JOBS."""
import json, os, pickle, sys, time, warnings
S = "SCRATCH"; TREE = os.environ.setdefault("TREE", S + "/trial2"); sys.path[:0] = [TREE + "/src", S + "/tools", S + "/next/diag", S + "/tools_real"]; warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from multiprocessing import Pool
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from respond_look import field_of, links, rim_of, levels
from net_smooth import divided
from net_vessels import vessels
L = "/dev/shm/d/lay/"; PLACES = ["/dev/shm/d/lines1/net/n_{}.pkl", L + "v1/pk_{}.pkl", L + "p3g_t/pk_{}.pkl", L + "td_t/pk_{}.pkl"]; EYES = list(range(507, 519))
load = lambda k, e: pickle.load(open(PLACES[k].format(e), "rb"))


def put_together(nets, rng, um=700.0):
    """The first network whose deep bed (bed 3) comes, region by region, from the four of ``nets``"""
    nd, sg, meta, grid = nets[0]; seeds = rng.integers(1 << 31, size=len(nets)); parts, nodes, first = [], [], 0
    for k, (n, s, _, _) in enumerate(nets):
        x, y = n["x"].to_numpy(float), n["y"].to_numpy(float); a, b = s["a"].to_numpy(), s["b"].to_numpy(); mx, my = (x[a] + x[b]) / 2, (y[a] + y[b]) / 2; g = np.array([field_of(np.random.default_rng([int(q), 5]), um / 1000 * 1.6, mx, my) for q in seeds]); mine = g.argmax(0) == k
        deep = s["bed"].to_numpy() == 3; keep = (deep & mine) | (~deep if k == 0 else False); t = s[keep].copy(); t["a"] = t["a"] + first; t["b"] = t["b"] + first; parts.append(t); nodes.append(n); first += len(n)
    return pd.concat(nodes, ignore_index=True), pd.concat(parts, ignore_index=True), meta, grid


def changed_net(e, f, seed):
    rng = np.random.default_rng([seed, 8102]); order = [int(f["layout"]), 1 - int(f["layout"]), 2, 3]
    nd, sg, meta, grid = put_together([load(k, e) for k in order], rng) if f["mosaic"] else load(order[0], e); nd, sg = nd.copy(), sg.copy()
    if f["open"] > 0:
        i = np.flatnonzero((sg["bed"].to_numpy() == 3) & (sg["a"].to_numpy() != sg["b"].to_numpy())); a, b = sg["a"].to_numpy()[i], sg["b"].to_numpy()[i]; of, long, both = links(a, b, nd["x"].to_numpy(float), nd["y"].to_numpy(float), len(nd)); role = sg["role"].to_numpy()[i]; crown = np.bincount(of, weights=role != 7, minlength=len(long)) > 0
        gone = both & (long < 0.12) & ~crown & (rng.random(len(long)) < f["open"]); sg = sg[~np.isin(np.arange(len(sg)), i[gone[of]])].reset_index(drop=True)
    deep = (sg["bed"].to_numpy() == 3) & (sg["a"].to_numpy() != sg["b"].to_numpy())
    if f["curl"] > 0 or f["stars"] > 0: nd, sg = divided(nd, sg, deep)
    x, y = nd["x"].to_numpy(float), nd["y"].to_numpy(float); a, b, bed, role = (sg[c].to_numpy() for c in ("a", "b", "bed", "role")); r = sg["radius"].to_numpy(float).copy()
    if f["stars"] > 0:
        feet = np.intersect1d(np.r_[a[np.isin(role, (5, 6))], b[np.isin(role, (5, 6))]], np.r_[a[bed == 3], b[bed == 3]]); out = feet[rng.random(len(feet)) < f["stars"]]; near = cKDTree(np.c_[x[out], y[out]]).query(np.c_[x, y])[0] if len(out) else np.full(len(x), 9.0); mid = (near[a] + near[b]) / 2
        i = (bed == 3) & (role == 3) & (mid < 0.35); r[i] *= np.sqrt(0.15); u = np.clip(1.5 - near / 0.2, 0, 1); nx, ny = x + 0.015 * u * field_of(rng, 0.13, x, y), y + 0.015 * u * field_of(rng, 0.13, x, y); move = np.zeros(len(x), bool); move[a[bed == 3]] = move[b[bed == 3]] = True; held = np.zeros(len(x), bool); held[a[bed != 3]] = held[b[bed != 3]] = True; move &= ~held; x, y = np.where(move, nx, x), np.where(move, ny, y)
    if f["curl"] > 0:
        u, v = field_of(rng, 0.15, x, y), field_of(rng, 0.15, x, y); x, y = x + f["curl"] / 1000 * u, y + f["curl"] / 1000 * v
    nd["x"], nd["y"] = x.astype(nd["x"].dtype), y.astype(nd["y"].dtype); mx, my = (x[a] + x[b]) / 2, (y[a] + y[b]) / 2
    if f["spread"] > 0:
        i = np.flatnonzero((bed == 3) & (role == 7) & (a != b)); of, long, _ = vessels(x, y, a[i], b[i]); s = f["spread"]; r[i] *= np.exp(0.5 * (s * rng.standard_normal(len(long)) - s * s / 2))[of]
    i = (bed == 2) & (role == 7); r[i] *= np.sqrt(f["middle"])
    if f["rim"] < 1: i = np.flatnonzero((bed == 3) & np.isin(role, (3, 7))); u = np.clip(rim_of(mx[i], my[i]) / 0.25, 0, 1); r[i] *= np.sqrt(f["rim"] + (1 - f["rim"]) * u * u * (3 - 2 * u))
    sg["radius"] = r.astype(sg["radius"].dtype); return nd, sg, meta, grid


def finished(a, f, seed):
    from scipy.special import ndtr
    a = a.astype(float); u = 3000.0 / a.shape[0]; rng = np.random.default_rng([seed, 77]); n = ndi.gaussian_filter(rng.standard_normal(a.shape), 600 / 2.355 / u, mode="wrap"); w = f["soft"] * ndtr(n / n.std()) ** 2; a = (1 - w) * a + w * ndi.gaussian_filter(a, f["softsigma"] / u, mode="reflect")
    return np.clip(np.rint(a), 0, 255).astype(np.uint8)


FIELD = [0.36, 0.80, 0.56]; FIELD_GAIN = float(os.environ.get("FIELD_GAIN", 0.65))


def camera_of(base, f):
    b = json.loads(json.dumps(base)); b["noise.1.scale"] *= f["scale"]; b["smooth_px"] = f["smooth"]; b["uneven"]["patches"][0] = f["patch"]; b["removal_grey"] = f["grey"]; b["noise.1.corr_fast_px"] += f["grain"]; b["noise.1.corr_slow_px"] += f["grain"]; b["removal_background"][1] = f["halo"]
    b["acquire._FIELD_BELOW"] = FIELD if f["field"] else None; b["acquire._SMOOTH_BELOW"] = [0.56, 0.56] if f["field"] else None
    if f["field"]: b["slabs.deep.gain"] *= FIELD_GAIN
    return b


def shot(net, base, steps, spread, f, seed, out):
    from PIL import Image
    import pack_render as P
    from drawn_spread import numbers_of
    from vivarium_eye_vessels.octa import randomise
    assert P.presets.__file__.startswith(TREE), P.presets.__file__
    numbers, _ = numbers_of(camera_of(base, f), steps, spread, "cov", 1.0, seed); nd, sg, meta, grid = net; p = P.changed(P.presets.PRESETS["plex_3mm_export"], numbers)
    s = P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"])); im = P.acquire.acquire(s, seed, randomise.draw(p, seed, only=("motion",)), slabs=("superficial", "deep")).images
    Image.fromarray(im["superficial"]).save(out + ".png"); Image.fromarray(finished(im["deep"], f, seed)).save(out + "_deep.png")


def one(job):
    r, d, factors, base, steps, spread, out, seed = job; t = time.time(); e = d["eye"][r]; signs = d["signs"][r]
    if os.path.exists(f"{out}/r_{r}_1_deep.png"): return
    try:
        with np.errstate(all="ignore"):
            net = changed_net(e, levels(d["names"], signs, factors, 0), seed + r)
            for q in (0, 1): shot(net, base, steps, spread, levels(d["names"], signs, factors, q), seed + 100000 * q + r, f"{out}/r_{r}_{q}")
        print("run", r, "eye", e, len(net[1]), "pieces", round(time.time() - t), "s", flush=True)
    except Exception as x: print("run", r, "eye", e, "FAILED", repr(x)[:400], flush=True)


if __name__ == "__main__":
    from respond_layout import plan
    camera, steps, spread, factors, out, share, seed = sys.argv[1:8]; os.makedirs(out, exist_ok=True); base, steps, spread, factors = (json.load(open(f)) for f in (camera, steps, spread, factors)); f = out + "/design.json"; seed = int(seed)
    if not os.path.exists(f): d = plan({k: 0 for k in factors}, {}, EYES, seed); keep = [i for i, n in enumerate(d["names"]) if n != "cam blur"]; json.dump({"names": [d["names"][i] for i in keep], "signs": [[s[i] for i in keep] for s in d["signs"]], "eye": d["eye"], "factors": factors, "seed": seed}, open(f, "w"))
    d = json.load(open(f)); lo, hi = map(int, share.split("-"))
    with Pool(int(os.environ.get("JOBS", 3)), maxtasksperchild=8, initializer=os.setsid) as pool: pool.map(one, [(r, d, factors, base, steps, spread, out, seed) for r in range(lo, min(hi, len(d["signs"])))], chunksize=1)
