"""variants.py TREE OUT EYES VARIANTS.json : whole networks of the field of 3 mm at the fovea (as fields.py builds them) for every variant {name: {parameter: value}}: OUT/name/pk_EYE.pkl. JOBS processes."""
import json, os, pickle, sys, time, warnings
TREE, OUT, EYES, V = sys.argv[1], sys.argv[2], [int(e) for e in sys.argv[3].split(",")], json.load(open(sys.argv[4])); sys.path.insert(0, TREE + "/src"); warnings.filterwarnings("ignore")
import numpy as np
from multiprocessing import Pool
from vivarium_eye_vessels.retina import capillaries, crowns, downhill, lines, network, plexus
assert capillaries.__file__.startswith(TREE), capillaries.__file__
STATES = "/dev/shm/d/states"


def one(job):
    e, name = job; t = time.time(); f = f"{OUT}/{name}/pk_{e}.pkl"
    if os.path.exists(f): return
    p = f"{STATES}/eye_{e}.pkl"
    if not os.path.exists(p): state = plexus.run(e); pickle.dump(state, open(p + f".{os.getpid()}", "wb")); os.replace(p + f".{os.getpid()}", p)
    state = pickle.load(open(p, "rb")); nodes = network.vessel_network(state, e); fx, fy = np.clip(0.12 * np.random.default_rng([13, e]).normal(size=2), -0.3, 0.3)
    numbers = {k: v for k, v in V[name].items() if "." not in k}
    for k, v in V[name].items():
        if "." in k: m = {"downhill": downhill, "lines": lines, "crowns": crowns}[k.split(".")[0]]; assert hasattr(m, k.split(".")[1]), k; setattr(m, k.split(".")[1], v)  # a number that stands in a rule itself
    try: net = capillaries.network(state, nodes, (float(fx), float(fy)), 3.0, {"side_trees": 1, **numbers})
    except Exception as x: return print(name, e, "FAILED", repr(x)[:300], flush=True)
    pickle.dump(net, open(f + ".tmp", "wb")); os.replace(f + ".tmp", f); print(name, e, len(net[1]), "pieces", round(time.time() - t), "s", flush=True)


if __name__ == "__main__":
    for n in V: os.makedirs(f"{OUT}/{n}", exist_ok=True)
    with Pool(int(os.environ.get("JOBS", 3)), maxtasksperchild=1, initializer=os.setsid) as pool: pool.map(one, [(e, n) for n in V for e in EYES], chunksize=1)
