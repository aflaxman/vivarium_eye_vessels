"""The arithmetic behind design.md: ranges that the rule would have, hours, megabytes.

Reads the readers' files and computes. Trains nothing, scores nothing, opens no file of a
test eye. Every number of 3D-1's test eyes that it uses is a spread or a size without sign:
pilot information from an experiment that decided nothing.

    nice -n 15 /opt/vev/bin/python -B figures.py     # writes figures.json beside itself
"""

from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OPTIONS = HERE.parent

# One-sided 95 % points of Student's t (a two-sided range of 90 %), from tables.
T95 = {3: 2.353, 4: 2.132, 7: 1.895, 23: 1.714}

SEEDS = 8  # trainings of an arm that the test reads
TWINS = 5  # of them with a twin of twice the steps
STEPS = 8000
TEST_EYES, TEST_SCANS = 24, 3
DEV_EYES, DEV_SCANS = 4, 4
TRAIN_EYES, THRESHOLD_EYES, SCANS = 8, 2, 6
MARGIN = 0.05


def half_width(sd: float, n: int) -> float:
    return T95[n - 1] * sd / math.sqrt(n)


def ranges() -> dict:
    spread = json.loads((OPTIONS / "pilot" / "spread.json").read_text())
    eyes = spread["2_test_eyes_by_comparison"]
    moves = spread["2_the_deciding_differences"]
    out = {}
    for name, row in (
        ("R-rule.U.all", "S1"),
        ("R-rule.L.all", "S1"),
        ("R-rule.L.capillary", "S1"),
        ("H-R.U.all", "S2"),
        ("H-R.L.all", "S2"),
        ("H-rule.U.all", "S1"),
    ):
        entry = {}
        for steps in ("at_4000", "at_2000"):
            part = eyes[name][steps]
            sd_one_eye = math.hypot(
                part["sd_eye_main"], part["sd_scan_within_eye"] / math.sqrt(TEST_SCANS)
            )
            by_seeds = half_width(part["sd_between_seeds"], SEEDS)
            by_eyes = half_width(sd_one_eye, TEST_EYES)
            entry[steps] = {
                "sd_between_seeds": part["sd_between_seeds"],
                "sd_eye_main": part["sd_eye_main"],
                "sd_scan_within_eye": part["sd_scan_within_eye"],
                "half_width_by_8_seeds": round(by_seeds, 4),
                "half_width_by_24_eyes_of_3_scans": round(by_eyes, 4),
                "half_width_both_added_in_squares": round(math.hypot(by_seeds, by_eyes), 4),
            }
        comparison = moves[row]["comparisons"][name]
        move = comparison["from_2000_to_4000"]
        entry["from_2000_to_4000"] = {
            "size_of_the_mean_move": round(abs(move["mean_move"]), 4),
            "sd_of_the_move_of_one_seed": round(move["sd_of_the_move"], 4),
            "half_width_of_a_move_by_5_seeds_at_that_sd": round(
                half_width(move["sd_of_the_move"], TWINS), 4
            ),
            "half_width_of_a_move_by_5_seeds_if_both_lengths_spread_as_4000_did": round(
                half_width(math.sqrt(2.0) * comparison["at_4000"]["sd"], TWINS), 4
            ),
        }
        entry["size_in_the_pilot_at_4000_without_sign"] = round(
            abs(comparison["at_4000"]["mean"]), 3
        )
        out[name] = entry
    return out


def hours() -> dict:
    cost = json.loads((OPTIONS / "dynamics.json").read_text())["4_the_cost"]
    one = cost["hours_of_one_training"]["3D"]
    pace = ("fastest_run", "median_run", "slowest_run")
    runs_8000, runs_16000 = 2 * SEEDS, 2 * TWINS
    trainings = {
        p: round(runs_8000 * one["8000"][p] + runs_16000 * one["16000"][p], 2) for p in pace
    }
    cheaper = {
        p: round(runs_8000 * one["4000"][p] + runs_16000 * one["8000"][p], 2) for p in pace
    }
    runs = runs_8000 + runs_16000
    # Seconds of the jobs of 3D-1 that are no training (dynamics/how_they_trained.md, 7).
    threshold_6_scans = (25, 30)
    test_12_volumes = (30, 47)
    a_volume = tuple(s / 12 for s in test_12_volumes)
    thresholds = tuple(
        runs * s * THRESHOLD_EYES * SCANS / 6 / 3600 for s in threshold_6_scans
    )
    dev_volumes = DEV_EYES * DEV_SCANS
    test_volumes = TEST_EYES * TEST_SCANS
    development = tuple(2 * runs_16000 * dev_volumes * s / 3600 for s in a_volume)
    test = tuple(runs_8000 * test_volumes * s / 3600 for s in a_volume)
    rules = (
        53 * THRESHOLD_EYES + 142 * THRESHOLD_EYES + 264 * (test_volumes + dev_volumes) / 12
    ) / 3600
    second = (
        102 * (runs_8000 * test_volumes + 2 * runs_16000 * dev_volumes) / (42 * 12)
        + 43 * (runs * THRESHOLD_EYES * SCANS) / (42 * 6)
    ) / 3600
    # A field of a package eye: growth, truth, scans (package/what_it_can_supply.md, 1.2, 3.3).
    fields_before = TRAIN_EYES + THRESHOLD_EYES + DEV_EYES
    fields = fields_before + TEST_EYES
    units = (
        (2 * TRAIN_EYES, SCANS),
        (2 * THRESHOLD_EYES, SCANS),
        (DEV_EYES, DEV_SCANS),
        (TEST_EYES, TEST_SCANS),
    )
    volumes = sum(n * q for n, q in units)
    low = fields * (18 + 14.7) + sum(n * (3.9 + (q - 1) * 1.8) for n, q in units)
    high = fields * (30 + 23.3) + sum(n * (11.25 + (q - 1) * 3.06) for n, q in units)
    other = (
        thresholds[0] + development[0] + test[0] + rules + second,
        thresholds[1] + development[1] + test[1] + rules + second,
    )
    megabytes = {
        "volumes": [round(volumes * 1.1), round(volumes * 1.4)],
        "truth": [round(fields * 1.3), round(fields * 1.5)],
        "answers_threshold": [
            round(runs * THRESHOLD_EYES * SCANS * 0.205),
            round(runs * THRESHOLD_EYES * SCANS * 0.449),
        ],
        "answers_test": [
            round(runs_8000 * test_volumes * 0.205),
            round(runs_8000 * test_volumes * 0.449),
        ],
        "answers_development_not_kept": [
            round(2 * runs_16000 * dev_volumes * 0.205),
            round(2 * runs_16000 * dev_volumes * 0.449),
        ],
    }
    kept = [
        sum(megabytes[k][i] for k in megabytes if k != "answers_development_not_kept")
        for i in (0, 1)
    ]
    return {
        "trainings": {
            "of_8000_steps": runs_8000,
            "of_16000_steps": runs_16000,
            "steps_in_all": runs_8000 * STEPS + runs_16000 * 2 * STEPS,
            "hours_of_8000": {p: round(runs_8000 * one["8000"][p], 2) for p in pace},
            "hours_of_16000": {p: round(runs_16000 * one["16000"][p], 2) for p in pace},
            "hours": trainings,
            "hours_of_the_cheaper_variant_4000_and_8000": cheaper,
        },
        "fields": {"before_the_length_stage": fields_before, "test": TEST_EYES, "all": fields},
        "volumes": {
            "all": volumes,
            "test": test_volumes,
            "hours": [round(low / 3600, 2), round(high / 3600, 2)],
        },
        "hours_thresholds": [round(x, 2) for x in thresholds],
        "hours_development_eyes": [round(x, 2) for x in development],
        "hours_test_eyes": [round(x, 2) for x in test],
        "hours_rules": round(rules, 2),
        "hours_second_scorer": round(second, 2),
        "hours_all_but_trainings_and_volumes": [round(x, 2) for x in other],
        "hours_in_all": [
            round(trainings["fastest_run"] + other[0] + low / 3600, 1),
            round(trainings["median_run"] + sum(other) / 2 + (low + high) / 7200, 1),
            round(trainings["slowest_run"] + other[1] + high / 3600, 1),
        ],
        "hours_in_all_of_the_cheaper_variant": [
            round(cheaper["fastest_run"] + other[0] + low / 3600, 1),
            round(cheaper["slowest_run"] + other[1] + high / 3600, 1),
        ],
        "megabytes": megabytes,
        "megabytes_kept": kept,
        "megabytes_at_the_peak": [
            kept[i] + megabytes["answers_development_not_kept"][i] for i in (0, 1)
        ],
        "steps_of_3D_1": {
            "all_3D": 140000,
            "R_and_H": 2 * (3 * 2000 + 3 * 4000 + 8000),
            "share_of_the_other_arms": round(1 - 52000 / 140000, 2),
        },
    }


def beside() -> dict:
    """Three more numbers that the text uses."""
    spread = json.loads((OPTIONS / "pilot" / "spread.json").read_text())
    part = spread["2_test_eyes_by_comparison"]["H-R.U.all"]["at_4000"]
    one_eye = math.hypot(
        2.0 * part["sd_eye_main"], part["sd_scan_within_eye"] / math.sqrt(TEST_SCANS)
    )
    by_eyes = half_width(one_eye, TEST_EYES)
    cost = json.loads((OPTIONS / "dynamics.json").read_text())["4_the_cost"]
    one = cost["hours_of_one_training"]["3D"]["8000"]
    # 5 % and 95 % points of chi-square with 3 degrees of freedom, from tables.
    low, high = 0.352, 7.815
    return {
        "range_of_Q2_if_the_eyes_differ_twice_as_much": [
            round(math.hypot(by_eyes, half_width(0.008009, SEEDS)), 4),
            round(math.hypot(by_eyes, half_width(0.022234, SEEDS)), 4),
        ],
        "a_spread_from_4_eyes_is_known_within_a_factor_of": [
            round(math.sqrt(3 / high), 2),
            round(math.sqrt(3 / low), 2),
        ],
        "hours_of_fresh_seeds_in_the_place_of_seeds_10_to_14": {
            p: round(2 * TWINS * one[p], 2)
            for p in ("fastest_run", "median_run", "slowest_run")
        },
    }


def main() -> None:
    result = {
        "what": "arithmetic of design.md; planning numbers, no findings",
        "t_one_sided_95": T95,
        "ranges_by_the_parts_of_the_pilot": ranges(),
        "cost": hours(),
        "beside": beside(),
    }
    (HERE / "figures.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
