"""The cost of the design `design.md`, from the readers' numbers.

Reads `../dynamics.json` (key `4_the_cost`: seconds of the jobs of 3D-1's queue, which are
those of `exp1/harness/runs/queue.log`) and `moves.json` of this folder. Arithmetic only.
Writes `cost.json`.
"""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
COST = json.loads((HERE.parent / "dynamics.json").read_text(encoding="utf-8"))["4_the_cost"]
SEEDS = 5
ARMS_3D = ("R", "H")
TEST_EYES, SCANS = 8, 6
TEST_VOLUMES = TEST_EYES * SCANS
VOLUMES_OF_3D_1_TEST_JOB = 12  # the twelve main scans; a job of 3D-1 read four own-family scans more


def seconds(network: str, steps: int) -> dict[str, float]:
    by = COST["seconds_a_step"][network]["by_length"][str(steps)]
    return {
        "lowest": by["seconds_of_the_job_lowest"],
        "median": by["seconds_of_the_job_median"],
        "highest": by["seconds_of_the_job_highest"],
    }


def hours_worked_out(network: str, steps: int) -> dict[str, float]:
    by = COST["hours_of_one_training"][network][str(steps)]
    return {
        "lowest": by["fastest_run"] * 3600,
        "median": by["median_run"] * 3600,
        "highest": by["slowest_run"] * 3600,
    }


def job(name: str) -> tuple[float, float]:
    one = COST["jobs_that_are_no_training"][name]
    return one["seconds_lowest"], one["seconds_highest"]


def total(parts: list[tuple[str, int, tuple[float, float]]]) -> tuple[float, float]:
    return (sum(n * r[0] for _, n, r in parts), sum(n * r[1] for _, n, r in parts))


def main() -> None:
    out: dict[str, object] = {}
    runs = len(ARMS_3D) * SEEDS
    t4, t8 = seconds("3D", 4000), seconds("3D", 8000)
    t16 = hours_worked_out("3D", 16000)
    out["trainings_3d"] = {
        "runs_at_4000": runs,
        "runs_at_8000": runs,
        "seconds_one_run_4000": t4,
        "seconds_one_run_8000": t8,
        "hours": {k: runs * (t4[k] + t8[k]) / 3600 for k in t4},
    }
    d4, d8 = seconds("2D", 4000), seconds("2D", 8000)
    out["added_arm_2d_v"] = {
        "runs_at_4000": SEEDS,
        "runs_at_8000": SEEDS,
        "seconds_one_run_4000": d4,
        "seconds_one_run_8000": d8,
        "hours": {k: SEEDS * (d4[k] + d8[k]) / 3600 for k in d4},
    }
    out["one_3d_arm_more_hours"] = {k: SEEDS * (t4[k] + t8[k]) / 3600 for k in t4}
    out["variant_8000_and_16000_hours_3d"] = {k: runs * (t8[k] + t16[k]) / 3600 for k in t8}
    factor = TEST_VOLUMES / VOLUMES_OF_3D_1_TEST_JOB
    threshold = job("thresholds: 3D, not N")
    test = job("test eyes: 3D, not N")
    rules = job("rules: the test eyes")
    second = job("the second scorer")
    second_threshold = job("the second scorer on the threshold fields")
    parts = [
        ("thresholds on eye 6006, every run", 2 * runs, threshold),
        ("development eyes 6007 and 6008, every run (twelve volumes)", 2 * runs, test),
        ("second scorer on threshold and development volumes", 2, second_threshold),
        ("rules on the 48 test volumes", 1, (rules[0] * factor, rules[1] * factor)),
        ("test eyes, the runs of 8,000 steps (48 volumes)", runs, (test[0] * factor, test[1] * factor)),
        ("second scorer on the test volumes", 1, (second[0], 2 * second[1])),
        ("the freeze", 1, job("the freeze")),
    ]
    low, high = total(parts)
    out["jobs_that_are_no_training"] = {
        "parts": [{"job": n, "jobs": k, "seconds_each": list(r)} for n, k, r in parts],
        "seconds": [low, high],
        "hours": [low / 3600, high / 3600],
    }
    making = {
        "networks_seconds_each": [25, 30],
        "truth_seconds_a_field": [17.9, 23.9],
        "first_scan_median_seconds": 3.9,
        "further_scan_median_seconds": 1.8,
    }
    per_eye = (17.9 + 3.9 + 5 * 1.8, 23.9 + 3.9 + 5 * 1.8)
    making["volumes_and_truth_seconds_an_eye"] = list(per_eye)
    making["seconds_in_all"] = [TEST_EYES * (25 + per_eye[0]) + 30, TEST_EYES * (30 + per_eye[1]) + 30]
    out["making_the_test_eyes"] = making
    h = out["trainings_3d"]["hours"]
    out["sum_hours"] = {
        "lowest": h["lowest"] + low / 3600 + making["seconds_in_all"][0] / 3600,
        "median": h["median"] + (low + high) / 7200 + sum(making["seconds_in_all"]) / 7200,
        "highest": h["highest"] + high / 3600 + making["seconds_in_all"][1] / 3600,
    }
    out["disk_megabytes"] = {
        "networks_8": [8 * 9.0, 8 * 9.5],
        "volumes_48": [48 * 1.1, 48 * 1.4],
        "truth_8": [8 * 1.3, 8 * 1.5],
        "runs_20_weights_threshold_and_development_answers": [20 * 4.0, 20 * 6.0],
        "test_answers_10_runs_48_volumes": [10 * 48 * 0.25, 10 * 48 * 0.4],
    }
    d = out["disk_megabytes"]
    out["disk_megabytes"]["sum"] = [sum(v[0] for v in d.values()), sum(v[1] for v in d.values())]
    moves = json.loads((HERE / "moves.json").read_text(encoding="utf-8"))
    kept = {
        "S1": ["R-rule.L.all", "R-rule.L.capillary", "R-rule.U.all", "R-rule.U.capillary", "H-rule.L.all", "H-rule.U.all"],
        "S2": ["H-R.L.all", "H-R.U.all"],
        "S5": ["R-2D-V.P.lumen", "R-2D-V.P.large", "R-2D-V.P.capillary"],
    }
    shifts = {}
    for row, names in kept.items():
        for name in names:
            v = moves[row][name]
            shifts[name] = {
                "size_of_the_move_2000_to_4000": round(v["size_of_the_mean_move"], 4),
                "sd_of_the_three_paired_moves": round(v["sd_of_the_moves"], 4),
                "se_with_five_seeds_same_sd": round(v["se_5_seeds"], 4),
                "largest_shift_against_a_word_five_seeds": round(v["size_of_the_mean_move"] + 2 * v["se_5_seeds"], 4),
                "margin": v["margin"],
                "size_of_the_difference_at_4000_steps": round(v["size_of_the_mean_d_at_4000"], 3),
            }
    out["the_guard_by_the_pilots_moves"] = shifts
    (HERE / "cost.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
