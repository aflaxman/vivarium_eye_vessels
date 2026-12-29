"""fields.py TREE OUT EYES [PARAMS.json] : whole networks of the field of 3 mm at the fovea (its middle up to 0.3 mm beside it, as tools/final_pair.py has it) of every eye, all beds, built by the package copy TREE with {"side_trees": 1, **PARAMS} ("route" in PARAMS: numbers of a trial tree) -> OUT/pk_EYE.pkl. STATES: folder of grown eyes, used and filled; JOBS processes."""
import json, os, pickle, sys, time, warnings
TREE, OUT, EYES = sys.argv[1], sys.argv[2], [int(e) for e in sys.argv[3].split(",")]; sys.path.insert(0, TREE + "/src"); warnings.filterwarnings("ignore")
import numpy as np
from multiprocessing import Pool
from vivarium_eye_vessels.retina import capillaries, lines, network, plexus
assert capillaries.__file__.startswith(TREE), capillaries.__file__
STATES = os.environ.get("STATES", "/dev/shm/d/states"); MORE = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}
ROUTE = MORE.pop("route", None)


def one(e):
    t = time.time(); f = f"{OUT}/pk_{e}.pkl"
    if os.path.exists(f): return print(e, "is there", flush=True)
    if ROUTE is not None: assert hasattr(lines, "ROUTE"); lines.ROUTE = ROUTE
    p = f"{STATES}/eye_{e}.pkl"
    if not os.path.exists(p): state = plexus.run(e); pickle.dump(state, open(p + ".tmp", "wb")); os.replace(p + ".tmp", p)
    state = pickle.load(open(p, "rb")); nodes = network.vessel_network(state, e); fx, fy = np.clip(0.12 * np.random.default_rng([13, e]).normal(size=2), -0.3, 0.3)
    net = capillaries.network(state, nodes, (float(fx), float(fy)), 3.0, {"side_trees": 1, **MORE}); pickle.dump(net, open(f + ".tmp", "wb")); os.replace(f + ".tmp", f); print(e, len(net[1]), "pieces", round(time.time() - t), "s", flush=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with Pool(int(os.environ.get("JOBS", 2)), maxtasksperchild=1) as pool: pool.map(one, EYES, chunksize=1)
