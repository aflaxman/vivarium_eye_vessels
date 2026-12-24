"""which_crowns.py SEED ...: of the crowns of all feet of an eye with the defaults, those that another now than with the module as it was found, and how many pieces crossed before.
The feet have the names of their pathways, as a field gives them."""

import dataclasses
import sys

import numpy as np
from common import eye, plan_of
from crowns_as_before import before, crossings, feet_of_the_eye

from vivarium_eye_vessels.retina import capillaries, crowns

for seed in [int(word) for word in sys.argv[1:]]:
    names, x, y, may, lumen, rule = feet_of_the_eye(seed)
    old = before.grow(names, x, y, may, lumen, before.Rule(**dataclasses.asdict(rule)))
    new = crowns.grow(names, x, y, may, lumen, rule)
    other = []
    for foot in range(len(x)):
        one, two = ((g.foot == foot) & (g.parent >= 0) for g in (old, new))
        if one.sum() != two.sum() or not all(np.array_equal(getattr(old, c)[one], getattr(new, c)[two]) for c in ("x", "y", "lumen")):
            other.append((foot, int(one.sum()), int(two.sum())))
    print(f"eye {seed}: {len(x)} feet, nodes {len(old.x)} and {len(new.x)}; pairs of pieces that cross {crossings(old)} and {crossings(new)}; other crowns {len(other)}: {other[:12]}", flush=True)
