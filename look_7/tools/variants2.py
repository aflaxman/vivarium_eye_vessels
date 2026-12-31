"""variants2.py TREE OUT EYES VARIANTS.json : as variants.py, for variants that change numbers of the DEEP bed alone (deep_*, crown_*, downhill_*; a number "module.NAME" is one that stands in a rule itself):
every eye is built once up to its intermediate bed, and every variant goes on from there. OUT/name/pk_EYE.pkl. JOBS processes, one an eye."""
import copy, json, os, pickle, sys, time, warnings
TREE, OUT, EYES, V = sys.argv[1], sys.argv[2], [int(e) for e in sys.argv[3].split(",")], json.load(open(sys.argv[4])); sys.path.insert(0, TREE + "/src"); warnings.filterwarnings("ignore")
import numpy as np
from multiprocessing import Pool
from vivarium_eye_vessels.retina import bed_params, capillaries as C, crowns, downhill, drains, lines, network, plexus
assert C.__file__.startswith(TREE), C.__file__
STATES, MODULES = "/dev/shm/d/states", {"downhill": downhill, "lines": lines, "crowns": crowns, "drains": drains, "capillaries": C}
DEEP = C._STEPS.index(C._deep_bed)


def one(e):
    t = time.time(); todo = [n for n in V if not os.path.exists(f"{OUT}/{n}/pk_{e}.pkl")]
    if not todo: return
    p = f"{STATES}/eye_{e}.pkl"
    if not os.path.exists(p): state = plexus.run(e); pickle.dump(state, open(p + f".{os.getpid()}", "wb")); os.replace(p + f".{os.getpid()}", p)
    state = pickle.load(open(p, "rb")); nodes = network.vessel_network(state, e); fx, fy = np.clip(0.12 * np.random.default_rng([13, e]).normal(size=2), -0.3, 0.3)
    with np.errstate(all="ignore"):
        b = C._begin(state, nodes, (float(fx), float(fy)), 3.0, {"side_trees": 1}, None, None, False, None)
        for step in C._STEPS[:DEEP]: b = step(b)
        print(e, "ready", round(time.time() - t), "s", flush=True)
        for n in todo:
            t = time.time(); numbers = {k: v for k, v in V[n].items() if "." not in k}; assert all(k.startswith(("deep_", "crown", "downhill", "line_")) for k in numbers), numbers
            own = {k: getattr(MODULES[k.split(".")[0]], k.split(".")[1]) for k in V[n] if "." in k}
            for k in own: setattr(MODULES[k.split(".")[0]], k.split(".")[1], V[n][k])
            try:
                c = copy.deepcopy(b, {id(x): x for x in (b.state, b.table, b.layers, b.plan, b.given_plan, b.fields, b.drawn) if x is not None}); c.params = {**b.params, **bed_params_checked(numbers, b)}
                for step in C._STEPS[DEEP:]: c = step(c)
                net = tuple(getattr(c.result, f) for f in c.result.__dataclass_fields__) if hasattr(c.result, "__dataclass_fields__") else tuple(c.result)
                f = f"{OUT}/{n}/pk_{e}.pkl"; pickle.dump(net, open(f + ".tmp", "wb")); os.replace(f + ".tmp", f); print(n, e, len(net[1]), "pieces", round(time.time() - t), "s", flush=True)
            except Exception as x: print(n, e, "FAILED", repr(x)[:300], flush=True)
            for k, v in own.items(): setattr(MODULES[k.split(".")[0]], k.split(".")[1], v)


def bed_params_checked(numbers, b):
    whole = {**b.params, **numbers}
    if hasattr(bed_params, "parameters"): made = bed_params.parameters({"side_trees": 1, **numbers}); return {k: made[k] for k in numbers}
    return numbers


if __name__ == "__main__":
    for n in V: os.makedirs(f"{OUT}/{n}", exist_ok=True)
    with Pool(int(os.environ.get("JOBS", 3)), maxtasksperchild=1, initializer=os.setsid) as pool: pool.map(one, EYES, chunksize=1)
