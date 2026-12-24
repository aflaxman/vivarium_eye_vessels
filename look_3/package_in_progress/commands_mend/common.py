"""What the scripts of this folder share: the eyes that may be grown, their plans with side trees and the forest that is kept with each, and fields on them.

Kept in /dev/shm/mend_i/keep. A plan is kept under the numbers that it and its forest read and under PLAN_TAG, which says of which code it is (a change of a
door alone makes no other plan; whoever changes a rule of the drawn vessels or of the trees sets MEND_PLAN to another word)."""

import hashlib
import os
import pickle
import time
from pathlib import Path

KEEP = Path("/dev/shm/mend_i/keep")
EYES = (6001, 11, 12, *range(2001, 2009))
# what a plan and its forest do not read: they are kept under the numbers of all others
NOT_OF_THE_PLAN = ("side_tree_pull", "line_", "middle_", "deep_", "crown_", "margin", "halo", "side_tree_ring")
PLAN_TAG = os.environ.get("MEND_PLAN", "as_found")


def kept(name, make):
    """What is kept under a name, made if it is not there."""
    path = KEEP / f"{name}.pkl"
    if not path.exists():
        KEEP.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(f".part{os.getpid()}")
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


def plan_of(seed, params=None):
    """The plan of an eye with side trees and the forest that is kept with it, for the numbers of a field."""
    from vivarium_eye_vessels.retina import bed_params, capillaries, wiring

    whole = bed_params.parameters({"side_trees": 1, **(params or {})})
    of_plan = {k: v for k, v in whole.items() if not k.startswith(NOT_OF_THE_PLAN)}
    name = hashlib.sha256((PLAN_TAG + repr(sorted(of_plan.items()))).encode()).hexdigest()[:12]

    def make():
        state, table = eye(seed)
        plan = wiring.eye_plan(state, table, whole, capillaries.eye_layers(state, capillaries.SIDE_TREE_LAYERS))
        begun = capillaries._begin(state, table, (0.0, 0.0), 0.5, None, None, plan, False, None)
        capillaries._side_trees_of_the_eye(capillaries._plan_of_the_eye(begun))
        return plan, dict(plan._kept)

    plan, forest = kept(f"plan_{seed}_{name}", make)
    plan._kept = forest
    plan.params = whole
    return plan


def built(seed, centre, side, params=None, plan=None, until=None):
    """A field with side trees as its build has it, all steps run, or up to the step of the name ``until``."""
    from vivarium_eye_vessels.retina import capillaries

    state, table = eye(seed)
    plan = plan_of(seed, params) if plan is None else plan
    build = capillaries._begin(state, table, centre, side, None, None, plan, False, None)
    for step in capillaries._STEPS:
        build = step(build)
        if step.__name__ == until:
            break
    return build


def network_of(seed, centre, side, params=None, plan=None):
    """The network of a field with side trees."""
    from vivarium_eye_vessels.retina import capillaries

    state, table = eye(seed)
    plan = plan_of(seed, params) if plan is None else plan
    return capillaries.network(state, table, centre, side, plan=plan)


def clock():
    return time.strftime("%H:%M:%S", time.gmtime())
