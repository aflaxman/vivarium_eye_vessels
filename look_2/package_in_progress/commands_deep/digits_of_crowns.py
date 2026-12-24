"""digits_of_crowns.py TRIALS: the crowns of the tissue of the tests while a fifth of the sines, exponentials and the like has
another last digit, drawn at random: how many nodes come to lie elsewhere, and how the counts move."""
import math
import sys

import numpy as np

np.seterr(all="raise")
import test_retina_crowns as tests
from scipy.spatial import cKDTree
from vivarium_eye_vessels.retina import crowns


class Other:
    def __init__(self, module, names, seed):
        self.module, self.names, self.draw, self.moved = module, names, np.random.default_rng(seed), 0

    def __getattr__(self, name):
        function = getattr(self.module, name)
        if name not in self.names:
            return function

        def other(*given, **more):
            result = function(*given, **more)
            values = np.asarray(result, dtype=float)
            u = self.draw.random(values.shape)
            with np.errstate(all="ignore"):
                values = np.where(u < 0.2, np.nextafter(values, np.where(u < 0.1, -np.inf, np.inf)), values)
            self.moved += int((u < 0.2).sum())
            return float(values) if type(result) is float else values[()]

        return other


names = ("sin", "cos", "arctan2", "atan2", "exp", "hypot")
one = tests.of_the_tissue()
print("as it is", tests.counts(one))
for trial in range(int(sys.argv[1])):
    crowns.np, crowns.math = Other(np, names, 2 * trial), Other(math, names, 2 * trial + 1)
    two = tests.of_the_tissue()
    away, _ = cKDTree(np.column_stack([two.x, two.y])).query(np.column_stack([one.x, one.y]))
    print(trial, crowns.np.moved + crowns.math.moved, tests.counts(two), "nodes elsewhere by more than 1e-6 mm:", int((away > 1e-6).sum()), flush=True)
