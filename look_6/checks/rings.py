"""rings.py EYE : in the deep bed of an eye, how many cells of the lattice lie on a ring of ways, and what the exact count of what drains through a cell says of the lines."""
import json, pickle, sys, warnings
S = "/tmp/claude-0/s/362327521977/scratchpad"; sys.path[:0] = [S + "/wt/src"]
warnings.filterwarnings("ignore")
import numpy as np
from vivarium_eye_vessels.retina import capillaries as c, downhill, network
e = int(sys.argv[1]); got = {}
state = pickle.load(open(f"/dev/shm/d/states/eye_{e}.pkl", "rb")); nodes = network.vessel_network(state, e)
state = {**state, "params": {**state["params"], "fine_axes": (3.6, 3.6)}}
was = downhill._gathered
def kept(onto, allowed, enough):
    r = was(onto, allowed, enough); got["onto"], got["allowed"], got["enough"], got["count"] = onto.copy(), allowed.copy(), enough, r.copy(); return r
downhill._gathered = kept
fx, fy = np.clip(0.12 * np.random.default_rng([13, e]).normal(size=2), -0.3, 0.3)
c.network(state, nodes, (float(fx), float(fy)), 3.0, {"side_trees": 1, **json.load(open("/dev/shm/d/jobs/P_W2.json"))}) if hasattr(c, "network") else None
onto, allowed, enough, count = got["onto"].ravel(), got["allowed"], got["enough"], got["count"]
n = len(onto); print("cells", n, "allowed", int(allowed.sum()), "lead on", int((onto >= 0).sum()))
# exact: peel the cells that nothing leads to; what is left are rings (with nothing taken off)
deg = np.bincount(onto[onto >= 0], minlength=n); full = allowed.ravel().astype(float)
front = np.flatnonzero(deg == 0); done = np.zeros(n, bool)
while len(front):
    done[front] = True; to = onto[front]; k = to >= 0
    np.add.at(full, to[k], full[front][k]); np.subtract.at(deg, to[k], 1)
    cand = np.unique(to[k]); front = cand[(deg[cand] == 0) & ~done[cand]]
ring = ~done; print("cells on a ring", int(ring.sum()))
line, exact = (count.ravel() >= enough) & allowed.ravel(), (full >= enough) & allowed.ravel()
print("cells of lines", int(line.sum()), "exact", int(exact.sum()), "lines only by a ring", int((line & ~exact).sum()), "of them on rings", int((line & ~exact & ring).sum()), "missed", int((exact & ~line).sum()))
less = ~ring & (full < enough); print("where fewer than enough: the count is the exact one in", int((count.ravel()[less] == full[less]).sum()), "of", int(less.sum()))
