"""How often does the rule of one cell pass when there is no difference, and how often does it find one? (No PyTorch;
random numbers only: three per-draw differences drawn from a normal distribution, two million times.)
    python -I -B fd_rule_chance.py OUT.json
The addendum quotes these numbers; they describe the rule, not a result."""
from __future__ import annotations

import json
import sys

import numpy as np

rng = np.random.default_rng(0)
d = rng.normal(0.0, 1.0, (2_000_000, 3))  # in units of the SD of one per-draw difference


def passes(x: np.ndarray, floor: float = 0.0) -> np.ndarray:
    m, s = x.mean(1), x.std(1, ddof=1)
    one_sign = (np.sign(x) == np.sign(m)[:, None]).all(1)
    return one_sign & (np.abs(m) > s) & (np.abs(m) >= floor)


p = float(passes(d).mean())
out = {
    "what": "three per-draw differences, independent and normal; the rule: one sign in all three and |mean| > SD (n - 1)",
    "one_sign_in_all_three_by_chance": float((np.sign(d) == np.sign(d.mean(1))[:, None]).all(1).mean()),
    "mean_above_spread_by_chance": float((np.abs(d.mean(1)) > d.std(1, ddof=1)).mean()),
    "a_cell_passes_by_chance": p,
    "a_cell_passes_by_chance_with_a_floor_of_1_sd": float(passes(d, 1.0).mean()),
    "a_pair_is_carried_by_chance_over_three_k": float(3 * 2 * (p / 2) ** 2 * (1 - p) + 2 * (p / 2) ** 3),
    "a_true_difference_is_read": {f"{delta:g} SD": float(passes(d + delta).mean()) for delta in (0.5, 1.0, 2.0, 3.0, 5.0)},
}
print(json.dumps(out, indent=1))
if len(sys.argv) > 1:
    open(sys.argv[1], "w").write(json.dumps(out, indent=1))
