"""What my checks share: the snapshot of the package, eyes, builds that are kept, and calls that are noted."""
import copy, dataclasses, inspect, os, pickle, sys, time, warnings
import dill
HOME = "SCRATCH/ways_final"
TREE = os.environ.get("TREE", HOME + "/snap")
sys.path.insert(0, TREE + "/src")
warnings.filterwarnings("ignore")
import numpy as np
from scipy.spatial import cKDTree
from vivarium_eye_vessels.retina import (bed_params, beds, capillaries as cap, crowns, downhill, drains,
                                         interchange, lines, network, places, plexus, tissue)
assert cap.__file__.startswith(TREE), cap.__file__


def eye(seed):
    path = f"{HOME}/out/eye_{seed}.pkl"
    if not os.path.exists(path):
        state = plexus.run(seed)
        pickle.dump((state, network.vessel_network(state, seed)), open(path, "wb"), protocol=5)
    return pickle.load(open(path, "rb"))


def begun(seed, centre, side, params=None, steps=6, keep=None):
    """A build after its first steps: 6 are all before the deep bed."""
    path = f"{HOME}/out/{keep}.pkl" if keep else None
    if path and os.path.exists(path):
        return pickle.load(open(path, "rb"))
    state, nodes = eye(seed)
    b = cap._begin(state, nodes, centre, side, {"side_trees": 1, **(params or {})}, None, None, False, None)
    for step in cap._STEPS[:steps]:
        t = time.time(); b = step(b); print("  ", step.__name__, round(time.time() - t, 1), "s", flush=True)
    if path:
        dill.dump(b, open(path, "wb"), protocol=5)
    return b


def fresh(b, more=None):
    """A copy of a build on which steps can be run without touching the first, with other parameters."""
    b = copy.copy(b)
    b.graph = copy.deepcopy(b.graph)
    b.beds = dict(b.beds)
    b.pathways = copy.deepcopy(b.pathways)
    b.side_trees = copy.copy(b.side_trees)
    b.side_trees.of_beds = dict(b.side_trees.of_beds)
    b.side_trees.record = dict(b.side_trees.record)
    if more:
        b.params = cap._in_force({**b.params, **more})
    return b


class Noted:
    """A function of a module replaced by one that notes what it is given and returns."""
    def __init__(self, module, name):
        self.module, self.name, self.calls = module, name, []
    def __enter__(self):
        self.true = getattr(self.module, self.name); sig = inspect.signature(self.true)
        def noted(*a, **k):
            held = sig.bind(*a, **k); held.apply_defaults()
            given = dict(held.arguments); out = self.true(*a, **k)
            self.calls.append((given, out)); return out
        setattr(self.module, self.name, noted); return self.calls
    def __exit__(self, *_):
        setattr(self.module, self.name, self.true)


class EndsWithin:
    """Ways that end within so many cells of the cell of a node (0: in that cell alone)."""
    def __init__(self, n): self.n = n
    def __enter__(self):
        self.kept = downhill._ENDS_WITHIN, downhill.ndimage
        downhill._ENDS_WITHIN = max(self.n, 1)
        if self.n == 0:
            class Nd:
                def __getattr__(s, name): return getattr(self.kept[1], name)
                @staticmethod
                def binary_dilation(a, iterations): return a
            downhill.ndimage = Nd()
    def __exit__(self, *_):
        downhill._ENDS_WITHIN, downhill.ndimage = self.kept


def deep(b, more=None, last=7):
    """The deep bed (and what follows, up to step ``last``) of a kept build: the build, and the call of lines.lay."""
    b = fresh(b, more)
    with Noted(lines, "lay") as calls:
        for step in cap._STEPS[6:last]:
            b = step(b)
    return b, calls[0]
