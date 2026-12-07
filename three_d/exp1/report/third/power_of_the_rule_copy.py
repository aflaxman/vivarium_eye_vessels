"""What the rule of reading of experiment 3D-1 would have caught nine times in ten.

The rule (protocol, section 5): a difference counts at the margin m when the n differences
d_i agree in sign, their mean passes m and their mean passes twice their standard deviation
(n - 1). For a spread that was measured, ``caught_nine_in_ten`` gives the smallest true
difference at which the rule says "counts" in at least nine of ten sets of n draws, the
draws taken as normal about the true difference with the spread measured (assumed form).

Usage: power_of_the_rule.py [OUT_JSON]   writes the table of the protocol.
"""

from __future__ import annotations

import json
import sys

import numpy as np

DRAWS = 200_000
STEP = 0.001
SEED = 20261205


def share_that_counts(true: float, spread: float, margin: float, normals: np.ndarray) -> float:
    d = true + spread * normals
    mean, sd = d.mean(axis=1), d.std(axis=1, ddof=1)
    return float(((d > 0).all(axis=1) & (mean > margin) & (mean > 2.0 * sd)).mean())


def caught_nine_in_ten(spread: float, margin: float, n: int) -> float:
    """The smallest true difference, in steps of 0.001, that counts at ``margin`` in at
    least 90 % of sets of ``n`` draws of standard deviation ``spread``."""
    normals = np.random.default_rng([SEED, n]).standard_normal((DRAWS, n))
    true = margin
    while share_that_counts(true, spread, margin, normals) < 0.9:
        true += STEP
        if true > 5.0:
            return float("inf")
    return round(true, 3)


if __name__ == "__main__":
    table = {
        f"n={n}, margin={margin}": {
            f"spread {spread}": caught_nine_in_ten(spread, margin, n)
            for spread in (0.002, 0.005, 0.01, 0.02, 0.03, 0.05)
        }
        for n in (3, 5)
        for margin in (0.02, 0.05)
    }
    normals = np.random.default_rng([SEED, 3]).standard_normal((DRAWS, 3))
    table["n=3: share of sets that count at 0.05 when the true difference is 0.05 + spread"] = {
        f"spread {spread}": round(share_that_counts(0.05 + spread, spread, 0.05, normals), 3)
        for spread in (0.005, 0.01, 0.02, 0.03)
    }
    text = json.dumps({"script": "protocol/power_of_the_rule.py", "seed": [SEED, "n"], **table}, indent=1)
    if len(sys.argv) > 1:
        open(sys.argv[1], "w").write(text)
    print(text)
