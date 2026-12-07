"""A check by draws of the test that design.md proposes. No training, no score, no file of 3D-1.

The model of one experiment: a difference for seed i, eye j and scan k is
    mu + s_i + e_j + c_jk + r_ijk,
all normal. The parts are planning numbers from the pilot reader's file (pilot/spread.json):
sd_eye_main and sd_scan_within_eye of a comparison, and its spread between seeds with two
eyes and with eyes without end (sd_predicted_with_eyes), from which the part of a seed that
is the same on every volume (s) and the part that is not (r) are taken. Rough: two eyes,
three seeds. The normal form is assumed.

It asks: how often does the range mean +- sqrt(h_s^2 + h_e^2) hold the true difference
(it should, nine times in ten or more), and how wide is it?

    nice -n 15 /opt/vev/bin/python -B check_by_draws.py     # writes check_by_draws.json
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OPTIONS = HERE.parent
SEEDS, EYES, SCANS = 8, 24, 3
T_SEEDS, T_EYES = 1.895, 1.714
SETS = 20000


def parts(name: str, row: str, steps: str) -> dict[str, float]:
    spread = json.loads((OPTIONS / "pilot" / "spread.json").read_text())
    by_eyes = spread["2_test_eyes_by_comparison"][name][steps]
    seen = spread["2_seen_by_comparison"][row][name][steps]["sd_predicted_with_eyes"]
    same = float(seen["without_end"])
    rest = math.sqrt(max(float(seen["2"]) ** 2 - same**2, 0.0) * 12.0)
    return {
        "seed_same_on_every_volume": same,
        "seed_by_volume": rest,
        "eye": float(by_eyes["sd_eye_main"]),
        "scan": float(by_eyes["sd_scan_within_eye"]),
    }


def one(sd: dict[str, float], eye_factor: float, generator: np.random.Generator) -> dict:
    s = generator.normal(0.0, sd["seed_same_on_every_volume"], (SETS, SEEDS, 1, 1))
    e = generator.normal(0.0, sd["eye"] * eye_factor, (SETS, 1, EYES, 1))
    c = generator.normal(0.0, sd["scan"], (SETS, 1, EYES, SCANS))
    r = generator.normal(0.0, sd["seed_by_volume"], (SETS, SEEDS, EYES, SCANS))
    y = s + e + c + r
    by_seed = y.mean(axis=(2, 3))
    by_eye = y.mean(axis=(1, 3))
    mean = y.mean(axis=(1, 2, 3))
    h_s = T_SEEDS * by_seed.std(axis=1, ddof=1) / math.sqrt(SEEDS)
    h_e = T_EYES * by_eye.std(axis=1, ddof=1) / math.sqrt(EYES)
    half = np.hypot(h_s, h_e)
    return {
        "share_of_sets_whose_range_holds_the_truth": round(float((np.abs(mean) <= half).mean()), 3),
        "half_width_median": round(float(np.median(half)), 4),
        "half_width_5_to_95_percent": [
            round(float(np.quantile(half, 0.05)), 4),
            round(float(np.quantile(half, 0.95)), 4),
        ],
        "sd_of_the_mean_over_sets": round(float(mean.std()), 4),
        "a_true_difference_this_far_from_the_margin_gets_a_word_nine_times_in_ten": round(
            float(np.quantile(half + np.abs(mean), 0.9)), 4
        ),
    }


def main() -> None:
    generator = np.random.default_rng([20261206, 2])
    out: dict = {
        "what": "a check by draws of the proposed test; planning numbers, no findings",
        "sets": SETS,
        "seeds_eyes_scans": [SEEDS, EYES, SCANS],
    }
    for name, row in (("R-rule.U.all", "S1"), ("H-R.U.all", "S2"), ("H-rule.U.all", "S1")):
        out[name] = {}
        for steps in ("at_4000", "at_2000"):
            sd = parts(name, row, steps)
            out[name][steps] = {
                "parts": {k: round(v, 4) for k, v in sd.items()},
                "as_the_pilot": one(sd, 1.0, generator),
                "eyes_differ_twice_as_much": one(sd, 2.0, generator),
            }
    (HERE / "check_by_draws.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
