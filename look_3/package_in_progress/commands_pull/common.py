"""What the scripts of this folder share: the eyes that may be grown and their plans with side trees, made once and kept in /dev/shm/pull_g/keep."""
import hashlib
import os
import pickle
from pathlib import Path

KEEP = Path("/dev/shm/pull_g/keep")
EYES = (6001, 11, 12, *range(2001, 2009))
# what a plan and its forest do not read: they are kept under the numbers of all others
NOT_OF_THE_PLAN = ("side_tree_pull", "line_", "middle_", "deep_", "crown_", "margin", "halo", "side_tree_ring")


def kept(name, make):
    """What is kept under a name, made if it is not there."""
    path = KEEP / f"{name}.pkl"
    if not path.exists():
        KEEP.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".part")
        with open(part, "wb") as file:
            pickle.dump(make(), file, protocol=5)
        os.replace(part, path)
    with open(path, "rb") as file:
        return pickle.load(file)


def eye(seed):
    """The growth state and the node table of an eye."""
    from vivarium_eye_vessels.retina import network, plexus

    if seed not in EYES:
        raise SystemExit(f"seed {seed} is not to be grown")

    def make():
        state = plexus.run(seed)
        table = network.vessel_network(state, seed)
        return state, table, dict(table.attrs)

    state, table, attrs = kept(f"eye_{seed}", make)
    table.attrs.update(attrs)
    return state, table


def plan_of(seed, params):
    """The plan of an eye with side trees and the forest that is kept with it; that of the numbers that a plan reads, with the others put in."""
    from vivarium_eye_vessels.retina import bed_params, capillaries, layers, wiring

    whole = bed_params.parameters(params)
    of_plan = {k: v for k, v in whole.items() if not k.startswith(NOT_OF_THE_PLAN)}
    code = hashlib.sha256()
    for module in (wiring, layers):
        code.update(Path(module.__file__).read_bytes())
    code.update(Path(layers.__file__).with_name("side_trees.py").read_bytes())
    name = hashlib.sha256((code.hexdigest() + repr(sorted(of_plan.items()))).encode()).hexdigest()[:12]

    def make():
        state, table = eye(seed)
        plan = wiring.eye_plan(state, table, whole, capillaries.eye_layers(state, capillaries.SIDE_TREE_LAYERS))
        forest = capillaries._side_trees_of_the_eye(capillaries._plan_of_the_eye(capillaries._begin(state, table, (0.0, 0.0), 0.5, None, None, plan, False, None)))
        kept_with_it = dict(plan._kept)
        return plan, kept_with_it

    plan, forest = kept(f"plan_{seed}_{name}", make)
    plan._kept = forest
    plan.params = whole
    return plan
