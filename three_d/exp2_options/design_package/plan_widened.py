"""The reach of the rule of this design when the word must also outlast one more doubling.

Reads the pilot's spreads (pilot/spread.json) and plan.py beside it; trains and scores nothing.
Every spread is pilot information from 3D-1, which decided nothing.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

import plan

HERE = Path(__file__).resolve().parent
SETS = 20000


def intervals(delta: float, parts: dict[str, float], sd_move: float, rng) -> tuple:
    s, e, q = plan.SEEDS, plan.TEST_EYES, plan.TEST_SCANS
    x = (
        delta
        + rng.normal(0.0, parts["sd_seed_main"], (SETS, s, 1, 1))
        + rng.normal(0.0, parts["sd_eye_main"], (SETS, 1, e, 1))
        + rng.normal(0.0, parts["sd_scan_within_eye"], (SETS, 1, e, q))
        + rng.normal(0.0, parts["sd_seed_by_eye"], (SETS, s, e, 1))
        + rng.normal(0.0, parts["sd_seed_by_scan"], (SETS, s, e, q))
    )
    by_seed, by_eye = x.mean(axis=(2, 3)), x.mean(axis=(1, 3))
    mean = by_seed.mean(axis=1)
    half = plan.T95 * np.sqrt(by_seed.var(axis=1, ddof=1) / s + by_eye.var(axis=1, ddof=1) / e)
    moves = rng.normal(0.0, sd_move, (SETS, s))
    c, ch = moves.mean(axis=1), plan.T95 * moves.std(axis=1, ddof=1) / np.sqrt(s)
    low = mean - half + np.minimum(0.0, c - ch)
    high = mean + half + np.maximum(0.0, c + ch)
    return low, high


def least_above(mark: float, parts: dict[str, float], sd_move: float, rng) -> float | None:
    for delta in np.arange(mark, mark + 0.3001, 0.002):
        low, _ = intervals(float(delta), parts, sd_move, rng)
        if np.mean(low > mark) >= 0.9:
            return round(float(delta), 3)
    return None


def greatest_below(mark: float, parts: dict[str, float], sd_move: float, rng) -> float | None:
    for delta in np.arange(mark, mark - 0.3001, -0.002):
        _, high = intervals(float(delta), parts, sd_move, rng)
        if np.mean(high < mark) >= 0.9:
            return round(float(delta), 3)
    return None


def inside(mark: float, parts: dict[str, float], sd_move: float, rng) -> float:
    low, high = intervals(0.0, parts, sd_move, rng)
    return round(float(np.mean((low > -mark) & (high < mark))), 3)


def main() -> None:
    spread = json.loads(plan.SPREAD.read_text())
    rng = np.random.default_rng([20261206, 3])
    out: dict = {"what_this_is": "the smallest true difference that the widened interval puts "
                 "above a mark nine times in ten, with a true change of 0 over the doubling; "
                 "pilot spreads of 3D-1, which decided nothing", "comparisons": {}}
    for name, (row, key, margin, bound) in plan.KEPT.items():
        entry = spread["2_the_deciding_differences"][row]["comparisons"][key]
        sd_move = float(entry["from_2000_to_4000"]["sd_of_the_move"])
        res: dict = {"margin": margin, "bound": bound, "sd_of_the_move_by_seed": sd_move}
        for steps in ("at_4000", "at_2000"):
            parts = {k: float(v) for k, v in entry[steps]["components"].items() if k.startswith("sd_")}
            res[steps] = {
                "least_true_difference_above_0_nine_in_ten": least_above(0.0, parts, sd_move, rng),
                "least_true_difference_above_the_margin_nine_in_ten": least_above(margin, parts, sd_move, rng),
                "greatest_true_difference_below_the_bound_nine_in_ten": greatest_below(bound, parts, sd_move, rng),
                "share_of_a_true_0_shown_inside_plus_minus_the_bound": inside(bound, parts, sd_move, rng),
            }
        out["comparisons"][name] = res
        print(name, json.dumps({k: res[k] for k in ("at_4000", "at_2000")}))
    (HERE / "plan_widened.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
