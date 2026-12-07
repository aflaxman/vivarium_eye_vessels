"""The same reach with ten seeds, for the comparisons of P1 and P2. Reads; trains nothing."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy import stats

import plan
import plan_widened

HERE = Path(__file__).resolve().parent


def main() -> None:
    plan.SEEDS = 10
    plan.T95 = float(stats.t.ppf(0.95, plan.SEEDS - 1))
    plan_widened.SETS = 6000
    spread = json.loads(plan.SPREAD.read_text())
    rng = np.random.default_rng([20261206, 4])
    out: dict = {"seeds": plan.SEEDS, "t": round(plan.T95, 3), "comparisons": {}}
    for name, (row, key, margin, bound) in plan.KEPT.items():
        entry = spread["2_the_deciding_differences"][row]["comparisons"][key]
        sd_move = float(entry["from_2000_to_4000"]["sd_of_the_move"])
        res: dict = {}
        for steps in ("at_4000", "at_2000"):
            parts = {k: float(v) for k, v in entry[steps]["components"].items() if k.startswith("sd_")}
            res[steps] = {
                "above_0": plan_widened.least_above(0.0, parts, sd_move, rng),
                "above_the_margin": plan_widened.least_above(margin, parts, sd_move, rng),
                "below_the_bound": plan_widened.greatest_below(bound, parts, sd_move, rng),
            }
        out["comparisons"][name] = res
        print(name, json.dumps(res))
    (HERE / "plan_ten_seeds.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
