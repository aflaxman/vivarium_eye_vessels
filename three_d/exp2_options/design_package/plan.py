"""Numbers for the design on the package's own eyes. It reads JSON files of the readers and computes.

It trains nothing, scores nothing and opens no file of a test eye. Every number of experiment
3D-1 that it takes is pilot information from an experiment that decided nothing: a spread, a
move between two numbers of steps, a time. Run: /opt/vev/bin/python -B plan.py
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
OPTIONS = HERE.parent
SPREAD = OPTIONS / "pilot" / "spread.json"

SEEDS, TEST_EYES, TEST_SCANS = 5, 12, 4
DEVELOPMENT_VOLUMES = 12
SETS = 20000
T95 = float(stats.t.ppf(0.95, SEEDS - 1))

# the comparisons that this design keeps, with the margin and the bound of the plan
KEPT = {
    "P1 R less the best rule, L all": ("S1", "R-rule.L.all", 0.05, 0.02),
    "P1 R less the best rule, L capillary": ("S1", "R-rule.L.capillary", 0.05, 0.02),
    "P1 R less the best rule, U all": ("S1", "R-rule.U.all", 0.05, 0.02),
    "P1 R less the best rule, U capillary": ("S1", "R-rule.U.capillary", 0.05, 0.02),
    "P1, P2 H less the best rule, L all": ("S1", "H-rule.L.all", 0.05, 0.02),
    "P1, P2 H less the best rule, U all": ("S1", "H-rule.U.all", 0.05, 0.02),
    "P2 H less R, L all": ("S2", "H-R.L.all", 0.05, 0.05),
    "P2 H less R, U all": ("S2", "H-R.U.all", 0.05, 0.05),
    "P3 R less N, L all": ("S4", "R-N.L.all", 0.02, 0.02),
    "P3 R less N, U all": ("S4", "R-N.U.all", 0.02, 0.02),
}


def words(delta: float, parts: dict[str, float], margin: float, bound: float, rng) -> dict:
    """Shares of sets in which the interval lies above the margin, below the bound, holds delta."""
    shape = (SETS, SEEDS, TEST_EYES, TEST_SCANS)
    seed = rng.normal(0.0, parts["sd_seed_main"], (SETS, SEEDS, 1, 1))
    eye = rng.normal(0.0, parts["sd_eye_main"], (SETS, 1, TEST_EYES, 1))
    scan = rng.normal(0.0, parts["sd_scan_within_eye"], (SETS, 1, TEST_EYES, TEST_SCANS))
    seed_eye = rng.normal(0.0, parts["sd_seed_by_eye"], (SETS, SEEDS, TEST_EYES, 1))
    rest = rng.normal(0.0, parts["sd_seed_by_scan"], shape)
    x = delta + seed + eye + scan + seed_eye + rest
    by_seed = x.mean(axis=(2, 3))
    by_eye = x.mean(axis=(1, 3))
    mean = by_seed.mean(axis=1)
    se = np.sqrt(
        by_seed.var(axis=1, ddof=1) / SEEDS + by_eye.var(axis=1, ddof=1) / TEST_EYES
    )
    half = T95 * se
    return {
        "above_margin": float(np.mean(mean - half > margin)),
        "below_bound": float(np.mean(mean + half < bound)),
        "holds_delta": float(np.mean(np.abs(mean - delta) <= half)),
        "half_width_median": float(np.median(half)),
    }


def reach(parts: dict[str, float], margin: float, bound: float, rng) -> dict:
    """The smallest true difference that earns 'above the margin' nine times in ten, and so on."""
    at_zero = words(0.0, parts, margin, bound, rng)
    least_pass = None
    for delta in np.arange(margin, margin + 0.2001, 0.002):
        if words(float(delta), parts, margin, bound, rng)["above_margin"] >= 0.9:
            least_pass = round(float(delta), 3)
            break
    most_fail = None
    for delta in np.arange(bound, bound - 0.2001, -0.002):
        if words(float(delta), parts, margin, bound, rng)["below_bound"] >= 0.9:
            most_fail = round(float(delta), 3)
            break
    return {
        "half_width_of_the_90_percent_interval": round(at_zero["half_width_median"], 4),
        "share_of_intervals_that_hold_the_true_difference": round(at_zero["holds_delta"], 3),
        "least_true_difference_called_above_the_margin_nine_in_ten": least_pass,
        "greatest_true_difference_called_below_the_bound_nine_in_ten": most_fail,
    }


def doubling(sd_of_the_move: float, tolerance: float, rng) -> dict:
    """The check of the doubling with five paired seeds, by the pilot's spread of a move."""
    half = T95 * sd_of_the_move / np.sqrt(SEEDS)
    out = {"half_width_of_the_change_expected": round(float(half), 4)}
    for name, drift in (("true_change_0", 0.0), ("true_change_half_the_tolerance", tolerance / 2)):
        moves = rng.normal(drift, sd_of_the_move, (SETS * 5, SEEDS))
        mean = moves.mean(axis=1)
        h = T95 * moves.std(axis=1, ddof=1) / np.sqrt(SEEDS)
        out[f"share_shown_inside_the_tolerance.{name}"] = round(
            float(np.mean((mean - h > -tolerance) & (mean + h < tolerance))), 3
        )
    return out


def main() -> None:
    spread = json.loads(SPREAD.read_text())
    rng = np.random.default_rng([20261206, 2])
    result: dict = {
        "what_this_is": "planning numbers; every spread is pilot information from 3D-1, "
        "which decided nothing",
        "design": {
            "seeds": SEEDS,
            "test_eyes": TEST_EYES,
            "scans_of_a_test_eye": TEST_SCANS,
            "t_for_a_one_sided_95_percent_bound_with_4_degrees_of_freedom": round(T95, 3),
            "sets_of_draws": SETS,
        },
        "comparisons": {},
    }
    for name, (row, key, margin, bound) in KEPT.items():
        entry = spread["2_the_deciding_differences"][row]["comparisons"][key]
        out: dict = {"source": f"pilot/spread.json -> 2_the_deciding_differences -> {row} -> "
                     f"comparisons -> {key}", "margin": margin, "bound": bound}
        for steps in ("at_4000", "at_2000"):
            parts = {k: float(v) for k, v in entry[steps]["components"].items()
                     if k.startswith("sd_")}
            out[steps] = {"parts_of_the_pilot": {k: parts[k] for k in (
                "sd_seed_main", "sd_eye_main", "sd_scan_within_eye", "sd_seed_by_eye",
                "sd_seed_by_scan")}}
            out[steps].update(reach(parts, margin, bound, rng))
        move = entry["from_2000_to_4000"]
        out["move_from_2000_to_4000"] = {
            "size_of_the_mean_move": move["size_of_the_mean_move"],
            "sd_of_the_move_by_seed": move["sd_of_the_move"],
            "check_with_tolerance_half_the_margin": doubling(move["sd_of_the_move"], margin / 2, rng),
            "check_with_tolerance_the_margin": doubling(move["sd_of_the_move"], margin, rng),
        }
        result["comparisons"][name] = out

    # the cost, from the readers' numbers (dynamics/how_they_trained.md, section 7; queue.log)
    seconds = {"3d_4000": (1113, 1196, 1369), "3d_8000": (2161, 2353, 2482),
               "3d_16000": (int(1.17 * 3600), int(1.33 * 3600), int(1.53 * 3600))}
    arms = ("R", "H", "N", "R5")
    runs = len(arms) * SEEDS
    trainings = [runs * (seconds["3d_4000"][i] + seconds["3d_8000"][i]) / 3600 for i in range(3)]
    fields_eyes, fields_tubes = 30 + 4 + 12, 30 + 2
    fields = fields_eyes + fields_tubes
    volumes = {
        "random, training eyes (25 x 1 and 5 x 6)": 55,
        "held, training eyes (30 x 1)": 30,
        "random, tube fields that train (30 x 1)": 30,
        "random, two tube fields for thresholds (2 x 3)": 6,
        "development eyes, held and random (4 x 3 each)": 24,
        "test eyes, held (12 x 4)": TEST_EYES * TEST_SCANS,
    }
    n_volumes = sum(volumes.values())
    cache_seconds = (
        fields_eyes * 20 + fields * 15 + fields * 3.9 + (n_volumes - fields) * 1.8,
        fields_eyes * 30 + fields * 23.3 + fields * 11.25 + (n_volumes - fields) * 3.06,
    )
    cache_mb = (n_volumes * 1.1 + fields * 1.3, n_volumes * 1.4 + fields * 1.5)
    # jobs that are no training, scaled by the number of volumes from the jobs of 3D-1
    threshold = (2 * runs * (2 * 25 + 30) / 3600, 2 * runs * (2 * 30 + 47) / 3600)
    test_other = ((len(arms) - 1) * SEEDS * 30 * 4 / 3600, (len(arms) - 1) * SEEDS * 47 * 4 / 3600)
    test_n = (SEEDS * 74 * 4 / 3600, SEEDS * 80 * 4 / 3600)
    rules = ((2 * 53 + 4 * 264 + 142 + 4 * 102 + 2 * 43) / 3600,
             1.3 * (2 * 53 + 4 * 264 + 142 + 4 * 102 + 2 * 43) / 3600)
    low = cache_seconds[0] / 3600 + trainings[0] + threshold[0] + test_other[0] + test_n[0] + rules[0]
    high = cache_seconds[1] / 3600 + trainings[2] + threshold[1] + test_other[1] + test_n[1] + rules[1]
    answers = 2 * runs * 24 + (len(arms) - 1) * SEEDS * 48 + SEEDS * 2 * 48
    result["cost"] = {
        "fields": {"eyes": fields_eyes, "tube_fields": fields_tubes, "all": fields},
        "volumes": volumes,
        "volumes_in_all": n_volumes,
        "cache_hours": [round(c / 3600, 2) for c in cache_seconds],
        "cache_mb": [round(c) for c in cache_mb],
        "trainings": {"runs_at_4000": runs, "runs_at_8000": runs,
                      "hours_fastest_median_slowest": [round(t, 1) for t in trainings],
                      "hours_of_one_arm": [round(t / len(arms), 1) for t in trainings]},
        "threshold_and_development_jobs_hours": [round(t, 2) for t in threshold],
        "test_jobs_hours": [round(test_other[0] + test_n[0], 2), round(test_other[1] + test_n[1], 2)],
        "rules_second_scorer_freeze_hours": [round(r, 2) for r in rules],
        "sum_hours": [round(low, 1), round(high, 1)],
        "stage_0_hours": [round(1.17 + 0.3, 1), round(1.53 + 0.6, 1)],
        "answers_of_volumes_kept": answers,
        "answers_mb_at_0.2_mb_each": round(answers * 0.2),
        "disk_mb_in_all": [round(cache_mb[0] + answers * 0.2), round(cache_mb[1] + answers * 0.2 + 50)],
        "a_restart_loses_at_most_hours": round(seconds["3d_8000"][2] / 3600, 2),
    }
    (HERE / "plan.json").write_text(json.dumps(result, indent=1) + "\n")
    for name, out in result["comparisons"].items():
        print(name)
        for steps in ("at_4000", "at_2000"):
            o = out[steps]
            print("   ", steps, "half", o["half_width_of_the_90_percent_interval"],
                  "holds", o["share_of_intervals_that_hold_the_true_difference"],
                  "pass9", o["least_true_difference_called_above_the_margin_nine_in_ten"],
                  "fail9", o["greatest_true_difference_called_below_the_bound_nine_in_ten"])
        m = out["move_from_2000_to_4000"]
        print("    move", round(m["size_of_the_mean_move"], 4), "sd", round(m["sd_of_the_move_by_seed"], 4),
              "half/2:", m["check_with_tolerance_half_the_margin"],
              "full:", m["check_with_tolerance_the_margin"])
    print(json.dumps(result["cost"], indent=1))


if __name__ == "__main__":
    main()
