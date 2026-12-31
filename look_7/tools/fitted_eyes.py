"""fitted_eyes.py ANSWER.json FACTORS.json EYES OUT [SHARE] : eyes whose deep bed has layout numbers of its own: middle + d x half-range of every number of FACTORS.json, d = offset + SHARE x a draw from the covariance "cov" of ANSWER.json (layout_answer2.py), cut at 2.2 spreads and at 1.6 half-ranges.
-> OUT/pk_EYE.pkl (nodes, segments, meta, grid) and OUT/draw_EYE.json (d of every layout factor, the numbers). downhill._ACROSS .02 as in the design. env TREE, JOBS."""
import copy, json, os, pickle, sys, time, warnings
S = "SCRATCH"; TREE = os.environ.setdefault("TREE", S + "/trial"); sys.path[:0] = [TREE + "/src", S + "/tools", S + "/next/diag", S + "/tools_real"]; warnings.filterwarnings("ignore")
import numpy as np
from multiprocessing import Pool
LEAST = {"downhill_weak": 0.0, "deep_line_uneven": 0.0, "deep_line_gap": 0.41, "downhill._SHORTEST": 0.005, "line_shortest": 0.012, "deep_line_rung_mm": 0.03, "deep_line_lumen_sd": 0.02, "deep_drain_power": 0.0, "downhill_hold_over_mm": 0.02, "line_ease_rounds": 6}


def draw(answer, seed, share, pick, given=None):
    """d of the factors that ``pick`` marks: offset + share x draw; with ``given`` (d of the others) from the covariance that is left when those are known."""
    names, off, C = answer["names"], np.array(answer["offset"]), np.array(answer["cov"]); p = np.array([pick(n) for n in names]); rng = np.random.default_rng(seed); mean, K = np.zeros(p.sum()), C[np.ix_(p, p)]
    if given is not None:
        o = np.array([n in given for n in names]); z = np.array([given[n] for n in names if n in given]) - off[o]; W = np.linalg.solve(C[np.ix_(o, o)] + 1e-6 * np.eye(o.sum()), C[np.ix_(o, p)]).T; mean = W @ z; K = K - W @ C[np.ix_(o, p)]
    ev, V = np.linalg.eigh((K + K.T) / 2); z = mean + (V * np.sqrt(np.maximum(ev, 0))) @ np.clip(rng.standard_normal(p.sum()), -2.2, 2.2) * share; return dict(zip([n for n in names if pick(n)], map(float, off[p] + z)))


def numbers_of(factors, d):
    out = {}
    for n, of in factors.items():
        v = float(np.clip(d[n], -1.6, 1.6))
        for k, (lo, hi) in of.items():
            f = lambda a, b: (a + b) / 2 + v * (b - a) / 2
            x = [f(a, b) for a, b in zip(lo, hi)] if isinstance(lo, list) else f(lo, hi); x = max(x, LEAST[k]) if k in LEAST else x; out[k] = int(round(x)) if k == "line_ease_rounds" else x
    return out


def build(job):
    e, answer, factors, out, share = job; f = f"{out}/pk_{e}.pkl"
    if os.path.exists(f): return
    from vivarium_eye_vessels.retina import bed_params, capillaries as C, crowns, downhill, drains, lines, network, plexus
    assert C.__file__.startswith(TREE); MODULES = {"downhill": downhill, "lines": lines, "crowns": crowns, "drains": drains, "capillaries": C}; DEEP = C._STEPS.index(C._deep_bed); p_ = f"/dev/shm/d/states/eye_{e}.pkl"; t = time.time()
    if not os.path.exists(p_): state = plexus.run(e); pickle.dump(state, open(p_ + f".{os.getpid()}", "wb")); os.replace(p_ + f".{os.getpid()}", p_)
    state = pickle.load(open(p_, "rb")); nodes = network.vessel_network(state, e); fx, fy = np.clip(0.12 * np.random.default_rng([13, e]).normal(size=2), -0.3, 0.3); d = draw(answer, [e, 91], share, lambda n: not n.startswith("cam ")); numbers = {"side_trees": 1, "downhill._ACROSS": 0.02, **numbers_of(factors, d)}; json.dump({"d": d, "numbers": numbers}, open(f"{out}/draw_{e}.json", "w"), indent=1)
    with np.errstate(all="ignore"):
        b = C._begin(state, nodes, (float(fx), float(fy)), 3.0, {"side_trees": 1}, None, None, False, None)
        for step in C._STEPS[:DEEP]: b = step(b)
        own = {k: numbers.pop(k) for k in [k for k in numbers if "." in k]}
        for k, v in own.items(): m, a = k.split("."); getattr(MODULES[m], a); setattr(MODULES[m], a, v)
        made = bed_params.parameters(numbers); b.params = {**b.params, **{k: made[k] for k in numbers}}
        for step in C._STEPS[DEEP:]: b = step(b)
        net = tuple(getattr(b.result, f_) for f_ in b.result.__dataclass_fields__) if hasattr(b.result, "__dataclass_fields__") else tuple(b.result)
    pickle.dump(net, open(f, "wb")); print(e, len(net[1]), "pieces", round(time.time() - t), "s", flush=True)


if __name__ == "__main__":
    answer, factors, eyes, out = sys.argv[1:5]; share = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0; os.makedirs(out, exist_ok=True); answer, factors = json.load(open(answer)), json.load(open(factors))
    with Pool(int(os.environ.get("JOBS", 3)), maxtasksperchild=1, initializer=os.setsid) as pool: pool.map(build, [(int(e), answer, factors, out, share) for e in eyes.split(",")], chunksize=1)
