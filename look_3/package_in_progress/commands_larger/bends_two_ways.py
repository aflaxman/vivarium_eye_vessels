"""bends_two_ways.py SEED: how many branches of the filling that leave another of the filling take another step when the turn of
the host is read between the two straight ways (as it is now) and between the headings 8 steps before and behind (as it was)."""
import sys
from types import SimpleNamespace

import numpy as np
from common import eye

from vivarium_eye_vessels.retina import capillaries, side_trees, tissue, wiring

seed = int(sys.argv[1])
state, nodes = eye(seed)
plan = wiring.eye_plan(state, nodes, {"side_trees": 1})
now = side_trees._Growth._at_a_bend
counts = np.zeros(3, dtype=int)


def as_it_was(self, nodes, begin, steps, step, side):
    r = self.rule
    most_off = int(round(r.bend_within / r.step))
    over = max(1, int(round(0.06 / r.step)))
    heading = self.nodes["heading"]
    best, most = step, np.full(len(step), -np.inf)
    for off in np.unique(np.round(np.linspace(-most_off, most_off, 9))):
        to = np.clip(step + int(off), 4, steps - 1)
        after = heading[nodes[begin + np.minimum(to + over, steps - 1)]]
        turn = side_trees._wrapped(after - heading[nodes[begin + np.maximum(to - over, 0)]])
        merit = -side * turn - 0.03 * abs(off) / most_off
        best, most = np.where(merit > most, to, best), np.maximum(merit, most)
    return best


def both(self, *given):
    new, old = now(self, *given), as_it_was(self, *given)
    counts[:] += (len(new), (new != given[3]).sum(), (new != old).sum())
    return new


side_trees._Growth._at_a_bend = both
build = SimpleNamespace(plan=plan, params=plan.params, state=state, key=tissue.seed_key(seed), lumen=1e-3 * plan.layers.traits["lumen"])
forest = capillaries._grown_side_trees(build).forest
print(f"eye {seed}: of {counts[0]} such branches {counts[1]} leave beside their place, and {counts[2]} elsewhere than by the headings; {forest.record}")
