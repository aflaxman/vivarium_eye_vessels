"""made.py VERSIONS.json OUT NAMES EYES SCANS : scans of versions that differ in the camera and in what is done to a finished network just before it is drawn (nothing of the networks is written). VERSIONS.json = {name: {"net": PATTERN with * for the eye, "ops": {...}, "camera": {place: value, or "x1.5" for so many times} over CAMERA}}; OUT/NAME/pk_EYE_SCAN_deep.png (and the superficial one with BOTH=1). Every scan has camera numbers of its own (drawn_spread.numbers_of, times SHARE).
ops, in this order, all on the capillaries of the deep bed (bed 3, role 7) as vessels that run through their junctions (net_vessels.vessels):
  wave: W                 smoothed along themselves, waves shorter than about W um go
  cut: [L, share]         a vessel not longer than L um with both ends on others goes away, with the chance share
  loose: [share, D]       an end that stands on another vessel is taken back by D um, with the chance share (the vessel then ends free beside it)
  least: [share, L0, L1]  a vessel no longer than L0 um keeps this share of its area, one of L1 all of it
  rim: [share, D]         beside the dark middle capillaries and crowns keep this share of their area, all of it D um outside
  stars: [share, least]   of the crowns (role 3, by the foot from which they hang) this share keeps only `least` of its area
  apart: sd               the area of every vessel times a factor of its own (log-normal, this sd of the logarithm, mean 1)
env: TREE, JOBS, CAMERA, SHARE, GROUND, BLACK."""
import json, os, sys
S = "SCRATCH"; os.environ.setdefault("TREE", S + "/mend"); sys.path[:0] = [S + "/tools_real"]
import pickle
from multiprocessing import Pool
import numpy as np
from PIL import Image
import drawn_spread as D
from drawn_spread import P, at, randomise
from net_smooth import smoothed
from net_vessels import vessels
from net_vessels2 import rim_of
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components


def worked(nd, sg, ops, e):
    rng = np.random.default_rng([e, 515]); said = {}
    if ops.get("wave"): nd, sg, _ = smoothed(nd, sg, ops["wave"] / 1000, int(ops.get("rounds", 300)))
    sg = sg.reset_index(drop=True).copy(); x, y = nd["x"].to_numpy(float), nd["y"].to_numpy(float); A, B, bed, role = (sg[c].to_numpy() for c in ("a", "b", "bed", "role")); r = sg["radius"].to_numpy(float).copy(); gone = np.zeros(len(sg), bool)
    pick = np.flatnonzero((bed == 3) & (role == 7) & (A != B)); a, b = A[pick], B[pick]; of, L, ends = vessels(x, y, a, b); L = 1000 * L; w = 1000 * np.hypot(x[a] - x[b], y[a] - y[b])
    if ops.get("cut"):
        most, share = ops["cut"]; go = (L <= most) & (ends >= 2) & (rng.random(len(L)) < share); gone[pick[go[of]]] = True; said["cut"] = round(float(w[go[of]].sum() / w.sum()), 3)
    if ops.get("loose"):
        share, back = ops["loose"]; deg = np.bincount(np.r_[A, B], minlength=len(x)); K = {}  # walk back from every side end
        from net_smooth import through
        T, dg, _ = through(x, y, a, b); order = np.argsort(np.r_[a, b], kind="stable"); other = np.r_[b, a][order]; piece = np.r_[np.arange(len(a)), np.arange(len(a))][order]; first = np.r_[0, np.cumsum(np.bincount(np.r_[a, b], minlength=len(x)))]
        side = [(u, v, k) for u, v in ((a, b), (b, a)) for k in np.flatnonzero((dg[u] > 2) & (T[u, 0] != v) & (T[u, 1] != v))]; n = 0
        for u, v, k in side:
            if rng.random() >= share or L[of[k]] < 2.5 * back: continue
            left, here, prev, p = back / 1000, v[k], u[k], k; n += 1
            while left > 0:
                gone[pick[p]] = True; left -= w[p] / 1000
                if dg[here] != 2: break
                q = [j for j in range(first[here], first[here + 1]) if piece[j] != p]
                if not q: break
                p = piece[q[0]]; prev, here = here, other[q[0]]
        said["loose ends"] = n
    if ops.get("least"):
        least, l0, l1 = ops["least"]; t = np.clip((L - l0) / max(l1 - l0, 1e-9), 0, 1); r[pick] *= np.sqrt((least + (1 - least) * t * t * (3 - 2 * t))[of])
    if ops.get("apart"):
        s = float(ops["apart"]); r[pick] *= np.exp(.5 * (s * rng.standard_normal(len(L)) - s * s / 2))[of]
    if ops.get("stars"):
        share, least = ops["stars"]; c = np.flatnonzero((bed == 3) & (role == 3)); n, of_c = connected_components(coo_matrix((np.ones(len(c)), (A[c], B[c])), shape=(len(x), len(x))), directed=False); one = of_c[A[c]]; weak = rng.random(n) < share; r[c] *= np.where(weak[one], np.sqrt(least), 1); said["stars"] = [int(len(np.unique(one))), int(weak[np.unique(one)].sum())]
    if ops.get("rim"):
        least, um = ops["rim"]; deep = np.flatnonzero((bed == 3) & np.isin(role, (3, 7))); far = 1000 * rim_of((x[A[deep]] + x[B[deep]]) / 2, (y[A[deep]] + y[B[deep]]) / 2); u = np.clip(far / um, 0, 1); r[deep] *= np.sqrt(least + (1 - least) * u * u * (3 - 2 * u))
    sg["radius"] = r.astype(sg["radius"].dtype); s = sg["strand"].to_numpy().copy()
    if ops: s[pick] = s.max() + 1 + of; sg["strand"] = s
    return nd, sg[~gone].reset_index(drop=True), said


def one(job):
    name, v, e, out, scans, base, steps, spread, share = job; nd, sg, meta, grid = pickle.load(open(v["net"].replace("*", str(e)), "rb")); nd, sg, said = worked(nd, sg, v.get("ops", {}), e); both = os.environ.get("BOTH") == "1"; done = {}; made = {}
    for q in range(scans):
        seed = e + 100000 * q; start = json.loads(json.dumps(base))
        for place, value in v.get("camera", {}).items():
            h, k = at(start, place); h[k] = h[k] * float(value[1:]) if isinstance(value, str) and value[:1] == "x" else value
        numbers, d = D.numbers_of(start, steps, spread, "cov", share, seed); p = P.changed(P.presets.PRESETS["plex_3mm_export"], numbers)
        s = P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), p, tuple(float(c) for c in meta["field"]["centre"])); shot = P.acquire.acquire(s, seed, randomise.draw(p, seed, only=("motion",)), slabs=("superficial", "deep") if both else ("deep",)); done[f"{e}_{q}"] = numbers
        Image.fromarray(shot.images["deep"]).save(f"{out}/{name}/pk_{e}_{q}_deep.png")
        if both: Image.fromarray(shot.images["superficial"]).save(f"{out}/{name}/pk_{e}_{q}.png")
    return name, e, said, done


if __name__ == "__main__":
    versions, out, names, eyes, scans = sys.argv[1:6]; V = json.load(open(versions)); L = lambda f: json.load(open(f)); base = L(os.environ.get("CAMERA", "/dev/shm/d/cam/p2.json")); steps, spread = L("/dev/shm/d/fit/steps_a.json"), L("/dev/shm/d/fit/spread_c14_0.3.json"); os.environ.setdefault("GROUND", ".16,.05"); os.environ.setdefault("BLACK", ".0676")
    names = list(V) if names == "all" else names.split(","); jobs = [(n, V[n], int(e), out, int(scans), base, steps, spread, float(os.environ.get("SHARE", 1.0))) for n in names for e in eyes.split(",") if not all(os.path.exists(f"{out}/{n}/pk_{e}_{q}_deep.png") for q in range(int(scans)))]
    for n in names: os.makedirs(f"{out}/{n}", exist_ok=True)
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid, maxtasksperchild=6) as pool:
        for n, e, said, done in pool.imap_unordered(one, jobs, chunksize=1): print(n, e, said, flush=True)
