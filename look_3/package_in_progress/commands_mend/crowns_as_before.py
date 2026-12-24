"""crowns_as_before.py SEED ...: the crowns of all feet of an eye with the defaults, by the module as it was found (/dev/shm/mend_i/before) and as it is: whether one differs in a
bit, how long both take, and how many pieces of a crown cross another with these numbers and with a few others."""

import dataclasses
import importlib.util
import sys
import time

import numpy as np
from common import eye, plan_of

from vivarium_eye_vessels.retina import capillaries, crowns, fields, places, tissue

spec = importlib.util.spec_from_file_location("crowns_before", "/dev/shm/mend_i/before/src/vivarium_eye_vessels/retina/crowns.py")
before = importlib.util.module_from_spec(spec)
sys.modules["crowns_before"] = before
spec.loader.exec_module(before)


def crossings(grown):
    """Pairs of pieces of one crown that cross each other in their insides, and how many of them are of one branch."""
    from scipy.spatial import cKDTree

    hangs = np.flatnonzero(grown.parent >= 0)
    a, b = np.column_stack([grown.x, grown.y])[hangs], np.column_stack([grown.x, grown.y])[grown.parent[hangs]]
    pairs = cKDTree(0.5 * (a + b)).query_pairs(crowns.STEP * 1.001, output_type="ndarray")
    i, j = pairs.T

    def side(p, q, r):
        return np.sign((q[:, 0] - p[:, 0]) * (r[:, 1] - p[:, 1]) - (q[:, 1] - p[:, 1]) * (r[:, 0] - p[:, 0]))

    hit = (side(a[i], b[i], a[j]) * side(a[i], b[i], b[j]) < 0) & (side(a[j], b[j], a[i]) * side(a[j], b[j], b[i]) < 0)
    return int(hit.sum())


def feet_of_the_eye(seed):
    """All feet of an eye on its fine mesh as a field about each would have them: names (of their pathways), x, y; where a branch may stand; the capillary lumen; the rule."""
    state, table = eye(seed)
    plan = plan_of(seed)
    # a field about nothing, of which all pathways are others
    begun = capillaries._begin(state, table, (0.0, 0.0), 0.5, None, None, plan, False, None)
    for step in (capillaries._plan_of_the_eye, capillaries._drawn_vessels, capillaries._fields_of_the_box):
        begun = step(begun)
    stand = capillaries._where_lines_of_the_deep_bed_stand(begun)
    feet = places.feet_of_others(plan, begun.drawn, begun.fields, {}, begun.params, stand, 30.0)
    # the pathway of a foot is the one whose terminal lies 14 um beside it at the point of its foot
    of = plan.pathways
    at = np.column_stack(places._beside(begun.key, of["x"].to_numpy(), of["y"].to_numpy(), places._FOOT_POINT))
    from scipy.spatial import cKDTree

    off, which = cKDTree(at).query(feet)
    assert (off == 0).all()
    axis_x, axis_y = state["params"]["fine_axes"]
    fine = (feet[:, 0] / axis_x) ** 2 + (feet[:, 1] / axis_y) ** 2 <= 1
    names = tissue.hash_u64(begun.key, tissue.STREAMS["crown"], of["name"].to_numpy(dtype=np.int64)[which][fine])
    may = capillaries._where_lines_of_the_deep_bed_stand(begun, capillaries._CROWNS_FROM_THE_EDGE)
    return names, feet[fine, 0], feet[fine, 1], may, begun.lumen, capillaries._crown_rule(begun.params)


for seed in [int(word) for word in sys.argv[1:]] if __name__ == "__main__" else ():
    names, x, y, may, lumen, rule = feet_of_the_eye(seed)
    took, grown = {}, {}
    for name, module, of_rule in (("before", before, before.Rule(**dataclasses.asdict(rule))), ("now", crowns, rule), ("before again", before, before.Rule(**dataclasses.asdict(rule)))):
        start = time.process_time()
        grown[name] = module.grow(names, x, y, may, lumen, of_rule)
        took[name] = round(time.process_time() - start, 1)
    same = all(np.array_equal(getattr(grown["before"], c.name), getattr(grown["now"], c.name)) for c in dataclasses.fields(crowns.Crowns))
    print(f"eye {seed}: {len(x)} feet on the fine mesh, {len(grown['now'].x)} nodes; every number of every crown is the same: {same}; seconds {took}; crossings {crossings(grown['now'])}", flush=True)
    for changed in ({"clear": 0.010}, {"clear": 0.012}, {"clear": 0.0135}, {"wander_deg": 16.0}, {"wander_deg": 20.0, "arms": (9, 12)}, {"wander_deg": 30.0}, {"wander_deg": 60.0, "bend_deg": 90.0}):
        other = dataclasses.replace(rule, **changed)
        counts = [crossings(module.grow(names, x, y, may, lumen, of)) for module, of in ((before, before.Rule(**dataclasses.asdict(other))), (crowns, other))]
        print(f"   {changed}: pairs of pieces that cross, before {counts[0]}, now {counts[1]}", flush=True)
