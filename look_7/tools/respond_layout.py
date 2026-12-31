"""respond_layout.py CAMERA.json STEPS.json FACTORS.json OUT EYES RUNS : how pictures of the deep layer answer to numbers of its LAYOUT and of the camera at once. A design of two levels, folded over (48 runs and their mirror):
every run is a deep bed with all factors of FACTORS.json ({name: {number: [low, high]}}) at one of their two values, built for one eye, and seen by two scans whose camera numbers (STEPS.json, respond.py) stand one step up or down, the
second scan the mirror of the first. The last column "blur" is for patch_sharp.py afterwards. OUT/design.json, OUT/r_RUN_SCAN.png (superficial) and _deep.png. JOBS processes; what is there is not made again."""
import copy, json, os, pickle, sys, time, warnings
S = "SCRATCH"; TREE = os.environ.setdefault("TREE", S + "/trial"); sys.path[:0] = [TREE + "/src", S + "/tools", S + "/next/diag", S + "/tools_real"]; warnings.filterwarnings("ignore")
import numpy as np
from multiprocessing import Pool


def hadamard(n):
    if n == 12:
        q = {(i * i) % 11 for i in range(1, 11)}; H = np.ones((12, 12), int); Q = np.array([[0 if i == j else (1 if (i - j) % 11 in q else -1) for j in range(11)] for i in range(11)]); H[1:, 1:] = Q - np.eye(11, dtype=int); H[1:, 0] = 1; assert (H @ H.T == 12 * np.eye(12)).all(), H @ H.T
        return H
    h = hadamard(n // 2); return np.block([[h, h], [h, -h]])


def plan(factors, steps, eyes, seed=7):
    rng = np.random.default_rng(seed); H = hadamard(48); H = H * H[:, :1]; names = list(factors) + ["cam " + s for s in steps] + ["cam blur"]; cols = rng.permutation(np.arange(1, 48))[:len(names)]; D = np.vstack([H[:, cols], -H[:, cols]]); order = rng.permutation(len(D)); D = D[order]
    return {"names": names, "signs": D.tolist(), "eye": [eyes[i % len(eyes)] for i in range(len(D))]}


def build(job):
    e, runs, plan_, factors, steps, base, out = job
    import dataclasses
    from PIL import Image
    import pack_render as P
    from respond import moved
    from vivarium_eye_vessels.octa import randomise
    from vivarium_eye_vessels.retina import bed_params, capillaries as C, crowns, downhill, drains, lines, network, plexus
    assert C.__file__.startswith(TREE) and P.presets.__file__.startswith(TREE), (C.__file__, P.presets.__file__)
    MODULES = {"downhill": downhill, "lines": lines, "crowns": crowns, "drains": drains, "capillaries": C}; DEEP = C._STEPS.index(C._deep_bed); names = plan_["names"]; runs = [r for r in runs if not os.path.exists(f"{out}/r_{r}_1_deep.png")]
    if not runs: return
    p_ = f"/dev/shm/d/states/eye_{e}.pkl"
    if not os.path.exists(p_): state = plexus.run(e); pickle.dump(state, open(p_ + f".{os.getpid()}", "wb")); os.replace(p_ + f".{os.getpid()}", p_)
    state = pickle.load(open(p_, "rb")); nodes = network.vessel_network(state, e); fx, fy = np.clip(0.12 * np.random.default_rng([13, e]).normal(size=2), -0.3, 0.3); t = time.time()
    with np.errstate(all="ignore"):
        b = C._begin(state, nodes, (float(fx), float(fy)), 3.0, {"side_trees": 1}, None, None, False, None)
        for step in C._STEPS[:DEEP]: b = step(b)
        for r in runs:
            sign = dict(zip(names, plan_["signs"][r])); numbers, own = {"side_trees": 1, "downhill._ACROSS": 0.02}, {}
            for n, of in factors.items(): numbers.update({k: v[(sign[n] + 1) // 2] for k, v in of.items()})
            for k in [k for k in numbers if "." in k]: m, a = k.split("."); own[k] = getattr(MODULES[m], a); setattr(MODULES[m], a, numbers.pop(k))
            try:
                c = copy.deepcopy(b, {id(x): x for x in (b.state, b.table, b.layers, b.plan, b.given_plan, b.fields, b.drawn) if x is not None}); made = bed_params.parameters(numbers); c.params = {**b.params, **{k: made[k] for k in numbers}}
                for step in C._STEPS[DEEP:]: c = step(c)
                nd, sg, meta, grid = tuple(getattr(c.result, f) for f in c.result.__dataclass_fields__) if hasattr(c.result, "__dataclass_fields__") else tuple(c.result)
            except Exception as x: print("run", r, "eye", e, "FAILED", repr(x)[:300], flush=True); continue
            finally:
                for k, v in own.items(): setattr(MODULES[k.split(".")[0]], k.split(".")[1], v)
            for q in (0, 1):
                cam = json.loads(json.dumps(base))
                for n, (by, factor, *places) in steps.items(): cam = moved(cam, places, by * sign["cam " + n] * (1 - 2 * q), factor)
                pre = P.changed(P.presets.PRESETS["plex_3mm_export"], cam); s = P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), pre, tuple(float(v) for v in meta["field"]["centre"])); shot = P.acquire.acquire(s, e + 100000 * q, randomise.draw(pre, e + 100000 * q, only=("motion",)), slabs=("superficial", "deep"))
                for slab, tail in (("superficial", ""), ("deep", "_deep")): Image.fromarray(shot.images[slab]).save(f"{out}/r_{r}_{q}{tail}.png")
            print("run", r, "eye", e, len(sg), "pieces", round(time.time() - t), "s", flush=True); t = time.time()


if __name__ == "__main__":
    camera, steps, factors, out, eyes, share = sys.argv[1:7]; os.makedirs(out, exist_ok=True); base, steps, factors = (json.load(open(f)) for f in (camera, steps, factors)); eyes = [int(e) for e in eyes.split(",")]; f = out + "/design.json"
    if not os.path.exists(f): json.dump(plan(factors, steps, eyes), open(f, "w"))
    d = json.load(open(f)); lo, hi = map(int, share.split("-")); jobs = []
    for e in eyes:
        mine = [r for r in range(lo, hi) if d["eye"][r] == e]; jobs += [(e, part, d, factors, steps, base, out) for part in (mine[::2], mine[1::2]) if part]
    with Pool(int(os.environ.get("JOBS", 3)), maxtasksperchild=1, initializer=os.setsid) as pool: pool.map(build, jobs, chunksize=1)
