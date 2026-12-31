"""varied.py FACTORS.json OUT EYES SEED [FIXED.json] : a deep bed for every eye with layout numbers of its OWN: each factor of FACTORS.json ({name: {number: [low, high]}}, as respond_layout.py takes them) stands at one of its two values, in half of the eyes at the one and in half at the other (a draw of SEED);
FIXED.json {name: -1, 0 or 1 ...} holds some of them for all (0: in the middle). With SPAN=uniform in the environment every eye has a number of its own between -1.6 and 1.6 (the places on the line through both values). Rules as in the design: downhill._ACROSS .02. -> OUT/pk_EYE.pkl, OUT/levels.json. env TREE (S/trial2), JOBS."""
import copy, json, os, pickle, sys, time, warnings
S = "SCRATCH"; TREE = os.environ.setdefault("TREE", S + "/trial2"); sys.path[:0] = [TREE + "/src"]; warnings.filterwarnings("ignore")
import numpy as np
from multiprocessing import Pool


def between(lo, hi, u):
    if isinstance(lo, list): return [between(a, b, u) for a, b in zip(lo, hi)]
    v = (lo + hi) / 2 + u * (hi - lo) / 2; v = float(np.clip(v, min(lo, hi) - .3 * abs(hi - lo), max(lo, hi) + .3 * abs(hi - lo))); return int(round(v)) if isinstance(lo, int) and isinstance(hi, int) else v


def one(job):
    e, own, factors, out = job; f_ = f"{out}/pk_{e}.pkl"
    if os.path.exists(f_): return
    from vivarium_eye_vessels.retina import bed_params, capillaries as C, crowns, downhill, drains, lines, network, plexus
    assert C.__file__.startswith(TREE), C.__file__
    M = {"downhill": downhill, "lines": lines, "crowns": crowns, "drains": drains, "capillaries": C}; DEEP = C._STEPS.index(C._deep_bed); p = f"/dev/shm/d/states/eye_{e}.pkl"; t = time.time()
    if not os.path.exists(p): state = plexus.run(e); pickle.dump(state, open(p + f".{os.getpid()}", "wb")); os.replace(p + f".{os.getpid()}", p)
    state = pickle.load(open(p, "rb")); nodes = network.vessel_network(state, e); fx, fy = np.clip(0.12 * np.random.default_rng([13, e]).normal(size=2), -0.3, 0.3); numbers = {"side_trees": 1, "downhill._ACROSS": 0.02}
    for n, of in factors.items(): numbers.update({k: between(*v, own[n]) for k, v in of.items()})
    for k in [k for k in numbers if "." in k]: m, a = k.split("."); setattr(M[m], a, numbers.pop(k))
    try:
        with np.errstate(all="ignore"):
            made = bed_params.parameters(numbers); b = C._begin(state, nodes, (float(fx), float(fy)), 3.0, {"side_trees": 1}, None, None, False, None)
            for step in C._STEPS[:DEEP]: b = step(b)
            b.params = {**b.params, **{k: made[k] for k in numbers}}
            for step in C._STEPS[DEEP:]: b = step(b)
        net = tuple(getattr(b.result, f) for f in b.result.__dataclass_fields__) if hasattr(b.result, "__dataclass_fields__") else tuple(b.result); pickle.dump(net, open(f_ + ".tmp", "wb")); os.replace(f_ + ".tmp", f_); print(e, len(net[1]), "pieces", round(time.time() - t), "s", flush=True)
    except Exception as x: print(e, "FAILED", repr(x)[:400], flush=True)


if __name__ == "__main__":
    factors, out, eyes, seed = json.load(open(sys.argv[1])), sys.argv[2], [int(e) for e in sys.argv[3].split(",")], int(sys.argv[4]); fixed = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else {}; os.makedirs(out, exist_ok=True); rng = np.random.default_rng([seed, 55]); own = {e: {} for e in eyes}
    for n in factors:
        u = rng.permutation(np.linspace(-1.6, 1.6, len(eyes))) if os.environ.get("SPAN") == "uniform" else rng.permutation([-1 if i % 2 else 1 for i in range(len(eyes))])
        for e, v in zip(eyes, u): own[e][n] = float(fixed.get(n, v))
    json.dump(own, open(out + "/levels.json", "w"), indent=0)
    with Pool(int(os.environ.get("JOBS", 3)), maxtasksperchild=1, initializer=os.setsid) as pool: pool.map(one, [(e, own[e], factors, out) for e in eyes], chunksize=1)
