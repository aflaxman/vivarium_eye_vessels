"""The frozen scores of experiment 3D-1, read as a pilot.

3D-1 decided nothing: every row has the word "not decided: not trained out". This script
reads its frozen records to learn what the rule of a successor must be able to see. It
trains, scores and evaluates nothing, and it opens no file of a test eye and no answers of
a network: it reads JSON records that the queue froze, and computes.

What it reads (all under three_d/exp1/harness/runs):
  scores.json              every score of the first freeze, per run, threshold set, volume
  rules/rules.json         the best rule of each number, the search on eye 6006
  makings/making_1.json    the comparisons of every row as the fixed reading made them
  trained_out.json         the guard "trained out"
  {run}/record.json        the thresholds of a run and its scores on the threshold field
and beside it power_of_the_rule_copy.py, a byte copy of protocol/power_of_the_rule.py.

Usage:
  nice -n 15 /opt/vev/bin/python -B spread.py [OUT_JSON]
Every number that it gives of a test eye is pilot information from an experiment that
decided nothing.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import sys
from typing import Any

import numpy as np

import power_of_the_rule_copy as helper

HERE = os.path.dirname(os.path.abspath(__file__))
EXP1 = os.path.normpath(os.path.join(HERE, "..", "..", "exp1"))
RUNS = os.path.join(EXP1, "harness", "runs")
HELPER_ORIGINAL = os.path.join(EXP1, "protocol", "power_of_the_rule.py")

ARMS_3D = ("R", "H", "N", "Z", "X", "R0")
ARMS_2D = ("2D-V", "2D-P")
ARMS = ARMS_3D + ARMS_2D
SEEDS = (0, 1, 2)
EYES = ("6007", "6008")
SCANS = (0, 1, 2, 3, 4, 5)
ROW_SCORES = (
    "L.all",
    "L.capillary",
    "U.all",
    "U.capillary",
    "K2",
    "K2.without_largest",
    "P.lumen",
    "P.large",
    "P.capillary",
)
BESIDE_SCORES = ("L.wide", "U.wide", "K3", "e.L", "e.U", "area_under_precision_recall.once")
SEEDS_TRIED = (3, 5, 10, 20)


def load(path: str) -> Any:
    with open(path) as handle:
        return json.load(handle)


def is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def run_name(arm: str, seed: int, steps: int) -> str:
    return f"{arm}_s{seed}" if steps == 2000 else f"{arm}_s{seed}_{steps}"


def sd(values: list[float]) -> float | None:
    return float(np.std(values, ddof=1)) if len(values) >= 2 else None


def rms(values: list[float | None]) -> float | None:
    kept = [v for v in values if v is not None]
    return float(np.sqrt(np.mean(np.square(kept)))) if kept else None


def rounded(value: Any, places: int = 5) -> Any:
    if isinstance(value, dict):
        return {k: rounded(v, places) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [rounded(v, places) for v in value]
    if isinstance(value, (float, np.floating)):
        return None if not math.isfinite(value) else round(float(value), places)
    if isinstance(value, np.integer):
        return int(value)
    return value


# ---------------------------------------------------------------------------- the records


class Records:
    def __init__(self) -> None:
        self.scores = load(os.path.join(RUNS, "scores.json"))
        self.rules = load(os.path.join(RUNS, "rules", "rules.json"))
        self.making = load(os.path.join(RUNS, "makings", "making_1.json"))
        self.trained_out = load(os.path.join(RUNS, "trained_out.json"))
        self.runs = self.scores["runs"]

    def has(self, arm: str, steps: int) -> bool:
        return all(run_name(arm, seed, steps) in self.runs for seed in SEEDS)

    def part(self, arm: str, seed: int, steps: int, threshold_set: str = "own") -> dict:
        return self.runs[run_name(arm, seed, steps)][threshold_set]

    def main(self, arm: str, seed: int, steps: int, score: str, threshold_set: str = "own") -> float:
        value = self.part(arm, seed, steps, threshold_set)["main"].get(score)
        return float(value) if is_number(value) else float("nan")

    def volume_table(self, arm: str, steps: int, score: str, threshold_set: str = "own") -> np.ndarray:
        """Scores of the 12 main test volumes as (seed, eye, scan); NaN where no number."""
        table = np.full((len(SEEDS), len(EYES), len(SCANS)), np.nan)
        for i, seed in enumerate(SEEDS):
            per_volume = self.part(arm, seed, steps, threshold_set)["per_volume"]
            prefix = "picture" if arm == "2D-P" else "held"
            for j, eye in enumerate(EYES):
                for q in SCANS:
                    entry = per_volume.get(f"{prefix}_field{eye}_q{q}.npz", {})
                    value = entry.get(score)
                    if is_number(value):
                        table[i, j, q] = value
        return table

    def rule_key(self, number: str) -> str:
        return f"{self.rules['best_rule'][number]}_{number}"

    def rule_main(self, number: str) -> float:
        return float(self.scores["rules"]["main"][self.rule_key(number)][number])

    def rule_volume_table(self, number: str) -> np.ndarray:
        per_volume = self.scores["rules"]["per_volume"][self.rule_key(number)]
        table = np.full((len(EYES), len(SCANS)), np.nan)
        for j, eye in enumerate(EYES):
            for q in SCANS:
                value = per_volume.get(f"held_field{eye}_q{q}", {}).get(number)
                if is_number(value):
                    table[j, q] = value
        return table


# ------------------------------------------------------------------- spread of one table


def components(table: np.ndarray) -> dict | None:
    """Variance components of a (seed, eye, scan) table, scans nested in eyes, by the method
    of moments. Negative estimates are set to 0. None where a volume has no number."""
    if not np.isfinite(table).all():
        return None
    n_seed, n_eye, n_scan = table.shape
    grand = table.mean()
    by_seed = table.mean(axis=(1, 2))
    by_eye = table.mean(axis=(0, 2))
    by_seed_eye = table.mean(axis=2)
    by_eye_scan = table.mean(axis=0)
    ms_seed = n_eye * n_scan * ((by_seed - grand) ** 2).sum() / (n_seed - 1)
    ms_eye = n_seed * n_scan * ((by_eye - grand) ** 2).sum() / (n_eye - 1)
    ms_scan = n_seed * ((by_eye_scan - by_eye[:, None]) ** 2).sum() / (n_eye * (n_scan - 1))
    ms_seed_eye = (
        n_scan
        * ((by_seed_eye - by_seed[:, None] - by_eye[None, :] + grand) ** 2).sum()
        / ((n_seed - 1) * (n_eye - 1))
    )
    rest = table - by_seed_eye[:, :, None] - by_eye_scan[None, :, :] + by_eye[None, :, None]
    ms_rest = (rest**2).sum() / (n_eye * (n_seed - 1) * (n_scan - 1))
    var_rest = ms_rest
    var_seed_eye = max(0.0, (ms_seed_eye - ms_rest) / n_scan)
    var_seed = max(0.0, (ms_seed - ms_seed_eye) / (n_eye * n_scan))
    var_scan = max(0.0, (ms_scan - ms_rest) / n_seed)
    var_eye = max(0.0, (ms_eye - ms_seed_eye - ms_scan + ms_rest) / (n_seed * n_scan))

    def seed_sd_with(eyes: float, scans: int = n_scan) -> float:
        return math.sqrt(var_seed + var_seed_eye / eyes + var_rest / (eyes * scans))

    return {
        "sd_seed_main": math.sqrt(var_seed),
        "sd_eye_main": math.sqrt(var_eye),
        "sd_scan_within_eye": math.sqrt(var_scan),
        "sd_seed_by_eye": math.sqrt(var_seed_eye),
        "sd_seed_by_scan": math.sqrt(var_rest),
        "sd_of_the_run_mean_over_seeds": math.sqrt(ms_seed / (n_eye * n_scan)),
        "sd_of_the_mean_over_draws_of_two_eyes_six_scans": math.sqrt(
            var_eye / n_eye + var_scan / (n_eye * n_scan)
        ),
        "seed_sd_predicted_with_eyes": {
            "2": seed_sd_with(2),
            "4": seed_sd_with(4),
            "8": seed_sd_with(8),
            "16": seed_sd_with(16),
            "without_end": math.sqrt(var_seed),
        },
    }


def raw_spreads(table: np.ndarray) -> dict:
    """Three plain spreads of a (seed, eye, scan) table. Volumes without a number are left out
    of a mean, as the harness leaves them out."""
    with np.errstate(invalid="ignore"):
        run_mean = np.nanmean(table, axis=(1, 2))
        eye_mean = np.nanmean(table, axis=2)
    seeds_sd = sd([v for v in run_mean if math.isfinite(v)])
    eye_sds = []
    for i in range(table.shape[0]):
        pair = eye_mean[i]
        if np.isfinite(pair).all():
            eye_sds.append(abs(float(pair[0] - pair[1])) / math.sqrt(2.0))
    scan_sds = []
    for i in range(table.shape[0]):
        for j in range(table.shape[1]):
            row = table[i, j][np.isfinite(table[i, j])]
            if len(row) >= 2:
                scan_sds.append(float(np.std(row, ddof=1)))
    return {
        "mean": float(np.nanmean(run_mean)) if np.isfinite(run_mean).any() else None,
        "by_seed": [float(v) if math.isfinite(v) else None for v in run_mean],
        "by_eye_mean_over_seeds": [
            float(np.nanmean(eye_mean[:, j])) if np.isfinite(eye_mean[:, j]).any() else None
            for j in range(table.shape[1])
        ],
        "sd_between_seeds_of_the_12_volume_mean": seeds_sd,
        "sd_between_the_two_eyes_of_the_6_scan_mean": rms(eye_sds),
        "sd_between_scans_of_an_eye_single_volumes": rms(scan_sds),
        "volumes_without_a_number": int((~np.isfinite(table)).sum()),
    }


def spread_of_scores(records: Records) -> dict:
    out: dict = {}
    for score in ROW_SCORES + BESIDE_SCORES:
        out[score] = {}
        for arm in ARMS:
            for steps in (2000, 4000):
                if not records.has(arm, steps):
                    continue
                table = records.volume_table(arm, steps, score)
                if not np.isfinite(table).any():
                    continue
                entry = raw_spreads(table)
                mains = [records.main(arm, seed, steps, score) for seed in SEEDS]
                entry["main_by_seed_as_frozen"] = mains
                entry["sd_between_seeds_of_main_as_frozen"] = sd(mains) if np.isfinite(mains).all() else None
                entry["components"] = components(table)
                out[score][f"{arm} at {steps}"] = entry
    return out


def pooled_by_score(per_score: dict) -> dict:
    """For each score the root mean square over the arms of each spread, at each number of
    steps, and which of the three plain spreads is the largest."""
    out: dict = {}
    for score, by_arm in per_score.items():
        out[score] = {}
        for steps in (2000, 4000, "both"):
            names = [k for k in by_arm if steps == "both" or k.endswith(f" at {steps}")]
            if not names:
                continue
            seed = rms([by_arm[k]["sd_between_seeds_of_the_12_volume_mean"] for k in names])
            eye = rms([by_arm[k]["sd_between_the_two_eyes_of_the_6_scan_mean"] for k in names])
            scan = rms([by_arm[k]["sd_between_scans_of_an_eye_single_volumes"] for k in names])
            comps = [by_arm[k]["components"] for k in names if by_arm[k]["components"]]
            entry = {
                "arms": len(names),
                "sd_between_seeds_of_the_12_volume_mean": seed,
                "sd_between_seeds_least_and_most_of_an_arm": [
                    min(by_arm[k]["sd_between_seeds_of_the_12_volume_mean"] for k in names),
                    max(by_arm[k]["sd_between_seeds_of_the_12_volume_mean"] for k in names),
                ],
                "sd_between_the_two_eyes_of_the_6_scan_mean": eye,
                "sd_between_scans_of_an_eye_single_volumes": scan,
            }
            if comps:
                for key in (
                    "sd_seed_main",
                    "sd_eye_main",
                    "sd_scan_within_eye",
                    "sd_seed_by_eye",
                    "sd_seed_by_scan",
                    "sd_of_the_mean_over_draws_of_two_eyes_six_scans",
                ):
                    entry["component_" + key] = rms([c[key] for c in comps])
                parts = {
                    "seed": entry["component_sd_seed_main"],
                    "eye": entry["component_sd_eye_main"],
                    "scan": entry["component_sd_scan_within_eye"],
                }
                entry["largest_source_for_a_single_volume"] = max(parts, key=parts.get)
                mean_parts = {
                    "seed": seed,
                    "eyes_and_scans_drawn": entry["component_sd_of_the_mean_over_draws_of_two_eyes_six_scans"],
                }
                entry["largest_source_for_the_score_of_a_run"] = max(mean_parts, key=mean_parts.get)
            out[score][str(steps)] = entry
    return out


# ------------------------------------------------------------------ the deciding differences


def difference_table(records: Records, name: str, comparison: dict, steps: int) -> np.ndarray | None:
    """d of a comparison in every main test volume, as (seed, eye, scan); None where the
    comparison is not one of main volumes of two runs (own family, four pictures)."""
    first, second, score = comparison["first"], comparison["second"], comparison["score"]
    if first not in ARMS:
        return None
    first_set = "own"
    first_table = records.volume_table(first, steps, score, first_set)
    if second in ARMS:
        second_steps = steps
        if second == "2D-P":
            second_steps = 2000  # 2D-P was trained out at 2,000 steps and has no runs of 4,000
        second_set = "eye6006" if name.endswith(".eye6006") else "own"
        second_table = records.volume_table(second, second_steps, score, second_set)
        return first_table - second_table
    if second.startswith("rule"):
        number = second.split("_", 1)[1]
        return first_table - records.rule_volume_table(number)[None, :, :]
    return None


def rows_of_the_reading(records: Records) -> dict:
    out: dict = {}
    for row, content in records.making.items():
        out[row] = {"word": content["word"], "read_at_steps": content["read_at_steps"], "comparisons": {}}
        at_2000 = content.get("comparisons_at_2000_steps") or {}
        for name, comparison in content["comparisons"].items():
            entry: dict = {
                "first": comparison["first"],
                "second": comparison["second"],
                "score": comparison["score"],
                "margin": comparison["margin"],
                "bound": comparison["bound"],
            }
            for steps, source in ((4000, comparison), (2000, at_2000.get(name))):
                if source is None or source["sd"] is None:
                    continue
                d = [float(v) for v in source["d"]]
                part: dict = {
                    "d_as_the_making_has_them": d,
                    "mean": source["mean"],
                    "size_of_the_mean": abs(source["mean"]),
                    "sd": source["sd"],
                    "sd_over_margin": (source["sd"] / source["margin"]) if source["margin"] else None,
                    "tests_as_the_making_has_them": {
                        k: source[k]
                        for k in (
                            "counts_at_plus_margin",
                            "counts_at_minus_margin",
                            "stays_at_or_below_bound",
                            "within_bound_of_0",
                            "not_decided",
                            "caught_nine_in_ten",
                        )
                    },
                }
                table = difference_table(records, name, comparison, steps)
                if table is not None and np.isfinite(table).any():
                    with np.errstate(invalid="ignore"):
                        again = np.nanmean(table, axis=(1, 2))
                    part["d_made_again_from_the_volumes"] = [float(v) for v in again]
                    part["largest_gap_to_the_making"] = float(np.max(np.abs(again - np.array(d))))
                    part["plain_spreads"] = raw_spreads(table)
                    part["components"] = components(table)
                entry[f"at_{steps}"] = part
            if "at_4000" in entry and "at_2000" in entry:
                d4 = np.array(entry["at_4000"]["d_as_the_making_has_them"])
                d2 = np.array(entry["at_2000"]["d_as_the_making_has_them"])
                move = d4 - d2
                both = math.sqrt((entry["at_4000"]["sd"] ** 2 + entry["at_2000"]["sd"] ** 2) / 2.0)
                entry["from_2000_to_4000"] = {
                    "move_by_seed": [float(v) for v in move],
                    "mean_move": float(move.mean()),
                    "size_of_the_mean_move": abs(float(move.mean())),
                    "sd_of_the_move": float(move.std(ddof=1)),
                    "sd_of_d_pooled_over_both": both,
                    "size_of_the_mean_move_over_pooled_sd": abs(float(move.mean())) / both if both else None,
                    "moved_by_more_than_the_pooled_sd": abs(float(move.mean())) > both,
                    "moved_by_more_than_twice_the_pooled_sd": abs(float(move.mean())) > 2.0 * both,
                    "tests_differ": {
                        k: [entry["at_2000"]["tests_as_the_making_has_them"][k], entry["at_4000"]["tests_as_the_making_has_them"][k]]
                        for k in ("counts_at_plus_margin", "counts_at_minus_margin", "stays_at_or_below_bound", "within_bound_of_0", "not_decided")
                        if entry["at_2000"]["tests_as_the_making_has_them"][k] != entry["at_4000"]["tests_as_the_making_has_them"][k]
                    },
                }
            out[row]["comparisons"][name] = entry
    return out


# ------------------------------------------------------------- what the test can see


class Power:
    """The tests of section 5 on sets of normal draws, with the helper's own draws."""

    def __init__(self) -> None:
        self.normals: dict[int, np.ndarray] = {}

    def draws(self, n: int) -> np.ndarray:
        if n not in self.normals:
            self.normals[n] = np.random.default_rng([helper.SEED, n]).standard_normal((helper.DRAWS, n))
        return self.normals[n]

    def counts(self, true: float, spread: float, margin: float, n: int) -> float:
        return helper.share_that_counts(true, spread, margin, self.draws(n))

    def caught(self, spread: float, margin: float, n: int) -> float:
        """The helper's caught_nine_in_ten, found by halving on the helper's own grid of
        0.001 from the margin (the share rises with the true difference for fixed draws)."""
        if self.counts(margin, spread, margin, n) >= 0.9:
            return round(margin, 3)
        low, high = 0, 1
        while self.counts(margin + high * helper.STEP, spread, margin, n) < 0.9:
            low, high = high, high * 2
            if high > 5000:
                return float("inf")
        while high - low > 1:
            middle = (low + high) // 2
            if self.counts(margin + middle * helper.STEP, spread, margin, n) >= 0.9:
                high = middle
            else:
                low = middle
        return round(margin + high * helper.STEP, 3)

    def stays(self, true: float, spread: float, bound: float, n: int) -> float:
        d = true + spread * self.draws(n)
        mean, deviation = d.mean(axis=1), d.std(axis=1, ddof=1)
        return float(((d <= bound).all(axis=1) & (mean + 2.0 * deviation <= bound)).mean())

    def within(self, true: float, spread: float, bound: float, n: int) -> float:
        d = true + spread * self.draws(n)
        mean, deviation = d.mean(axis=1), d.std(axis=1, ddof=1)
        inside = ((d > -bound) & (d < bound)).all(axis=1)
        return float((inside & (np.abs(mean) + 2.0 * deviation <= bound)).mean())

    def largest_spread(self, share_at, least: float = 0.9, top: float = 1.0) -> float:
        """The largest spread (to 1e-5) at which share_at(spread) is still at least `least`;
        0.0 where no spread reaches it."""
        if share_at(1e-6) < least:
            return 0.0
        low, high = 1e-6, top
        if share_at(high) >= least:
            return high
        for _ in range(40):
            middle = 0.5 * (low + high)
            if share_at(middle) >= least:
                low = middle
            else:
                high = middle
        return low


def what_the_test_can_see(power: Power) -> dict:
    out: dict = {"helper_checked": {}}
    # the fast search against the helper's own function, on the protocol's table
    checks = []
    for n, margin, spread in ((3, 0.02, 0.01), (3, 0.05, 0.02), (5, 0.02, 0.005), (5, 0.05, 0.03), (3, 0.05, 0.0091)):
        checks.append(
            {
                "n": n,
                "margin": margin,
                "spread": spread,
                "helper": helper.caught_nine_in_ten(spread, margin, n),
                "by_halving": power.caught(spread, margin, n),
            }
        )
    out["helper_checked"] = {"cases": checks, "all_the_same": all(c["helper"] == c["by_halving"] for c in checks)}

    # 1. a true difference of exactly the margin
    out["share_that_counts_when_the_true_difference_is_the_margin"] = {
        f"n={n}": {
            f"spread {ratio} of the margin": power.counts(0.05, ratio * 0.05, 0.05, n)
            for ratio in (0.02, 0.1, 0.2, 0.5, 1.0)
        }
        for n in SEEDS_TRIED
    }
    # 2. the smallest true difference that counts nine times in ten, in units of the margin
    out["smallest_true_difference_caught_nine_in_ten_over_margin"] = {
        f"n={n}": {
            f"spread {ratio} of the margin": power.caught(ratio * 0.05, 0.05, n) / 0.05
            for ratio in (0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.75, 1.0, 2.0, 3.0)
        }
        for n in SEEDS_TRIED
    }
    # 3. the largest spread, in units of the margin, at which a true difference of k margins counts
    out["largest_spread_over_margin_at_which_k_margins_count_nine_in_ten"] = {
        f"n={n}": {
            f"true difference {k} margins": power.largest_spread(
                lambda s, k=k, n=n: power.counts(k * 0.05, s, 0.05, n), top=0.5
            )
            / 0.05
            for k in (1.1, 1.25, 1.5, 2.0, 3.0)
        }
        for n in SEEDS_TRIED
    }
    # 4. the words of a "no": a true difference of 0
    out["largest_spread_over_bound_at_which_a_true_0_stays_at_or_below_the_bound_nine_in_ten"] = {
        f"n={n}": power.largest_spread(lambda s, n=n: power.stays(0.0, s, 0.02, n), top=0.2) / 0.02 for n in SEEDS_TRIED
    }
    out["largest_spread_over_bound_at_which_a_true_0_is_within_the_bound_nine_in_ten"] = {
        f"n={n}": power.largest_spread(lambda s, n=n: power.within(0.0, s, 0.02, n), top=0.2) / 0.02 for n in SEEDS_TRIED
    }
    out["share_of_sets_in_which_a_true_0_gets_the_word"] = {
        f"n={n}": {
            f"spread {ratio} of the bound": {
                "stays_at_or_below": power.stays(0.0, ratio * 0.02, 0.02, n),
                "within": power.within(0.0, ratio * 0.02, 0.02, n),
            }
            for ratio in (0.1, 0.2, 0.3, 0.4, 0.5, 0.75, 1.0)
        }
        for n in SEEDS_TRIED
    }
    # 5. how well three seeds know a spread
    out["a_spread_from_n_seeds_is_known_within"] = {}
    try:
        from scipy.stats import chi2

        for n in (3, 5, 10):
            low, high = chi2.ppf([0.05, 0.95], n - 1)
            out["a_spread_from_n_seeds_is_known_within"][f"n={n}"] = {
                "true_over_measured_least": math.sqrt((n - 1) / high),
                "true_over_measured_most": math.sqrt((n - 1) / low),
                "interval": "90 %, normal form assumed",
            }
    except ImportError:
        out["a_spread_from_n_seeds_is_known_within"] = None
    return out


def seen_by_comparison(rows: dict, power: Power) -> dict:
    """For every comparison that a row's word reads: what the test 'counts' catches nine
    times in ten at the spread measured, with 3, 5, 10 and 20 seeds; what more test eyes
    would give (by the components); and the chance that a true 0 earns the 'no'."""
    out: dict = {}
    for row, content in rows.items():
        out[row] = {}
        for name, entry in content["comparisons"].items():
            margin, bound = entry["margin"], entry["bound"]
            item: dict = {"margin": margin, "bound": bound}
            for steps in (4000, 2000):
                part = entry.get(f"at_{steps}")
                if part is None:
                    continue
                spread = part["sd"]
                seen: dict = {"sd": spread}
                if margin and margin > 0:
                    seen["caught_nine_in_ten"] = {f"n={n}": power.caught(spread, margin, n) for n in SEEDS_TRIED}
                    seen["caught_nine_in_ten_over_margin"] = {
                        k: v / margin for k, v in seen["caught_nine_in_ten"].items()
                    }
                    comps = part.get("components")
                    if comps:
                        floor = comps["seed_sd_predicted_with_eyes"]
                        seen["sd_predicted_with_eyes"] = floor
                        seen["caught_nine_in_ten_with_3_seeds_and_eyes"] = {
                            k: power.caught(v, margin, 3) for k, v in floor.items()
                        }
                        seen["caught_nine_in_ten_with_5_seeds_and_eyes"] = {
                            k: power.caught(v, margin, 5) for k, v in floor.items()
                        }
                if bound is not None:
                    seen["share_in_which_a_true_0_stays_at_or_below_the_bound"] = {
                        f"n={n}": power.stays(0.0, spread, bound, n) for n in SEEDS_TRIED
                    }
                    seen["share_in_which_a_true_0_is_within_the_bound"] = {
                        f"n={n}": power.within(0.0, spread, bound, n) for n in SEEDS_TRIED
                    }
                item[f"at_{steps}"] = seen
            out[row][name] = item
    return out


def read_by_a_word(name: str) -> bool:
    """A comparison that the word of a row reads (not one that only stands beside)."""
    return not any(part in name for part in ("2D-P", "own_family", "eye6006", "area_under"))


def moves_of_differences_counted(rows: dict) -> dict:
    """Each comparison that a word reads, once (some stand in two rows)."""
    seen: dict = {}
    for content in rows.values():
        for name, entry in content["comparisons"].items():
            if read_by_a_word(name) and "from_2000_to_4000" in entry:
                seen[name] = entry["from_2000_to_4000"]
    k2 = {k: v for k, v in seen.items() if ".K2" in k}
    rest = {k: v for k, v in seen.items() if ".K2" not in k}

    def counted(group: dict) -> dict:
        return {
            "comparisons": len(group),
            "moved_by_more_than_the_pooled_sd": sorted(k for k, v in group.items() if v["moved_by_more_than_the_pooled_sd"]),
            "moved_by_more_than_twice_the_pooled_sd": sorted(
                k for k, v in group.items() if v["moved_by_more_than_twice_the_pooled_sd"]
            ),
            "a_test_came_out_otherwise": sorted(k for k, v in group.items() if v["tests_differ"]),
            "size_of_the_mean_move_least_and_most": [
                min(v["size_of_the_mean_move"] for v in group.values()),
                max(v["size_of_the_mean_move"] for v in group.values()),
            ],
        }

    return {"all": counted(seen), "in_K2": counted(k2), "in_L_U_P_and_e": counted(rest)}


def test_eyes_by_comparison(rows: dict) -> dict:
    """How far the mean difference of a comparison would move had other eyes and scans been
    drawn (by the components; the eye part rests on two eyes, one degree of freedom), and the
    number of eyes with six scans each at which that is a quarter of the margin."""
    out: dict = {}
    for row, content in rows.items():
        for name, entry in content["comparisons"].items():
            if not read_by_a_word(name) or name in out:
                continue
            item: dict = {"margin": entry["margin"]}
            for steps in (4000, 2000):
                part = entry.get(f"at_{steps}")
                comps = part and part.get("components")
                if not comps:
                    continue
                eye, scan = comps["sd_eye_main"], comps["sd_scan_within_eye"]
                draw = math.sqrt(eye**2 / 2 + scan**2 / 12)
                per_eye = math.sqrt(eye**2 + scan**2 / 6)
                item[f"at_{steps}"] = {
                    "sd_between_seeds": part["sd"],
                    "sd_eye_main": eye,
                    "sd_scan_within_eye": scan,
                    "sd_of_the_mean_over_draws_of_two_eyes_six_scans": draw,
                    "eyes_for_that_sd_to_be_a_quarter_of_the_margin": (
                        math.ceil((per_eye / (entry["margin"] / 4.0)) ** 2) if entry["margin"] else None
                    ),
                }
            out[name] = item
    return out


# ------------------------------------------------------- from 2,000 to 4,000 steps, per arm


def moves_of_scores(records: Records) -> dict:
    out: dict = {}
    for score in ROW_SCORES + BESIDE_SCORES:
        out[score] = {}
        for arm in ARMS:
            if not (records.has(arm, 2000) and records.has(arm, 4000)):
                continue
            at_2000 = np.array([records.main(arm, seed, 2000, score) for seed in SEEDS])
            at_4000 = np.array([records.main(arm, seed, 4000, score) for seed in SEEDS])
            if not (np.isfinite(at_2000).all() and np.isfinite(at_4000).all()):
                continue
            move = at_4000 - at_2000
            sd_2000, sd_4000 = float(at_2000.std(ddof=1)), float(at_4000.std(ddof=1))
            both = math.sqrt((sd_2000**2 + sd_4000**2) / 2.0)
            out[score][arm] = {
                "mean_at_2000": float(at_2000.mean()),
                "mean_at_4000": float(at_4000.mean()),
                "move_by_seed": [float(v) for v in move],
                "mean_move": float(move.mean()),
                "sd_of_the_move": float(move.std(ddof=1)),
                "sd_between_seeds_at_2000": sd_2000,
                "sd_between_seeds_at_4000": sd_4000,
                "sd_between_seeds_pooled": both,
                "mean_move_over_pooled_sd": float(move.mean()) / both if both else None,
                "every_seed_moved_the_same_way": bool((move > 0).all() or (move < 0).all()),
                "size_of_mean_move_above_twice_the_sd_of_the_move": bool(abs(move.mean()) > 2.0 * move.std(ddof=1)),
            }
    return out


# ----------------------------------------------------------------- the limits besides the guard


def limits(records: Records) -> dict:
    out: dict = {}

    # the runs of vessel that K reads, by the scores' own counts
    runs_by_eye: dict = {}
    for eye in EYES:
        seen = set()
        shares = set()
        for run, sets in records.runs.items():
            for part in sets.values():
                for volume, entry in part["per_volume"].items():
                    if f"field{eye}" not in volume:
                        continue
                    if is_number(entry.get("runs.artery")) and is_number(entry.get("runs.vein")):
                        seen.add((int(entry["runs.artery"]), int(entry["runs.vein"])))
                        shares.add(
                            (round(entry["largest_run_share.artery"], 4), round(entry["largest_run_share.vein"], 4))
                        )
        runs_by_eye[eye] = {
            "artery_and_vein_runs_seen_in_the_volumes": sorted(seen),
            "share_of_the_largest_run_artery_and_vein": sorted(shares),
        }
    out["runs_of_vessel_that_K_reads"] = runs_by_eye
    out["runs_in_both_test_eyes"] = sum(
        sum(v["artery_and_vein_runs_seen_in_the_volumes"][0]) for v in runs_by_eye.values()
    )

    # scores that were no number in some volume
    counts: dict = {}
    volumes_read = 0
    for run, sets in records.runs.items():
        arm = run.split("_s")[0]
        for set_name, part in sets.items():
            for volume, entry in part["per_volume"].items():
                volumes_read += 1
                for score, value in entry.items():
                    if not is_number(value):
                        key = score
                        counts.setdefault(key, {"volumes": 0, "runs": set(), "eyes": set(), "families": set()})
                        counts[key]["volumes"] += 1
                        counts[key]["runs"].add(run)
                        counts[key]["eyes"].add(volume.split("field")[1][:4])
                        counts[key]["families"].add(volume.split("_field")[0])
    out["scores_without_a_number"] = {
        "volume_entries_read": volumes_read,
        "by_score": {
            k: {
                "volume_entries": v["volumes"],
                "runs": len(v["runs"]),
                "eyes": sorted(v["eyes"]),
                "families": sorted(v["families"]),
            }
            for k, v in sorted(counts.items())
        },
        "in_a_score_that_a_row_reads": {k: counts[k]["volumes"] for k in ROW_SCORES if k in counts},
    }
    absent: dict = {}
    for run, sets in records.runs.items():
        arm = run.split("_s")[0]
        for part in sets.values():
            for score in ROW_SCORES:
                missing = sum(1 for entry in part["per_volume"].values() if score not in entry)
                if missing:
                    absent.setdefault(score, {}).setdefault(arm, 0)
                    absent[score][arm] += missing
    out["scores_without_a_number"]["absent_keys_by_score_and_arm"] = absent
    out["scores_without_a_number"]["parts_read"] = sum(len(sets) for sets in records.runs.values())
    out["scores_without_a_number"]["main_scores_without_a_number"] = sorted(
        f"{run}, {set_name}, {score}"
        for run, sets in records.runs.items()
        for set_name, part in sets.items()
        for score, value in part["main"].items()
        if not is_number(value)
    )
    rule_counts: dict = {}
    for key, per_volume in records.scores["rules"]["per_volume"].items():
        for volume, entry in per_volume.items():
            for score, value in entry.items():
                if not is_number(value):
                    rule_counts.setdefault(key, {}).setdefault(score, 0)
                    rule_counts[key][score] += 1
    out["scores_without_a_number"]["rules"] = rule_counts

    # thresholds: set on one field, on a grid of 0.05
    thresholds: dict = {}
    for run in sorted(records.runs):
        record_path = os.path.join(RUNS, run, "record.json")
        if not os.path.exists(record_path):
            continue
        record = load(record_path)
        for set_name, part in record.get("threshold", {}).items():
            if isinstance(part, dict) and "thresholds" in part:
                thresholds[f"{run}, {set_name}"] = {
                    "field": part["field"],
                    "family": part["family"],
                    "thresholds": part["thresholds"],
                    "best_mean_score_in_the_search": part["best_mean_score_in_the_search"],
                }
    out["thresholds"] = thresholds
    spread_of_thresholds: dict = {}
    for arm in ARMS:
        for steps in (2000, 4000):
            names = [f"{run_name(arm, seed, steps)}, own" for seed in SEEDS]
            if not all(name in thresholds for name in names):
                continue
            for key in thresholds[names[0]]["thresholds"]:
                values = [thresholds[name]["thresholds"][key] for name in names]
                spread_of_thresholds.setdefault(key, {})[f"{arm} at {steps}"] = values
    out["thresholds_of_the_three_seeds"] = spread_of_thresholds
    at_the_end = {
        key: sum(1 for values in by_arm.values() for v in values if v >= 0.95 - 1e-9 or v <= 0.05 + 1e-9)
        for key, by_arm in spread_of_thresholds.items()
    }
    out["thresholds_at_an_end_of_the_grid"] = at_the_end
    out["thresholds_at_0.90_or_above"] = {
        key: [sum(1 for values in by_arm.values() for v in values if v >= 0.9 - 1e-9), sum(len(v) for v in by_arm.values())]
        for key, by_arm in spread_of_thresholds.items()
    }

    # arm N has two sets of thresholds: what another threshold field does to a test score
    two_sets: dict = {}
    for score in ROW_SCORES:
        gaps = []
        for steps in (2000, 4000):
            for seed in SEEDS:
                own = records.main("N", seed, steps, score, "own")
                other = records.main("N", seed, steps, score, "eye6006")
                if math.isfinite(own) and math.isfinite(other):
                    gaps.append(own - other)
        if gaps:
            two_sets[score] = {
                "runs": len(gaps),
                "mean_gap_own_less_eye6006": float(np.mean(gaps)),
                "largest_size_of_a_gap": float(np.max(np.abs(gaps))),
                "root_mean_square_gap": float(np.sqrt(np.mean(np.square(gaps)))),
            }
    out["arm_N_scored_with_two_sets_of_thresholds"] = two_sets

    # a third eye in the held family: arm H and the best rule on the threshold eye 6006
    third: dict = {"H": {}, "best_rule": {}}
    for steps in (2000, 4000):
        for seed in SEEDS:
            run = run_name("H", seed, steps)
            record = load(os.path.join(RUNS, run, "record.json"))
            scores_6006 = record["threshold"]["own"]["scores"]
            per_eye = records.part("H", seed, steps)["per_eye"]
            third["H"][run] = {
                score: {
                    "eye_6006": scores_6006.get(score),
                    "eye_6007": per_eye["6007"].get(score),
                    "eye_6008": per_eye["6008"].get(score),
                }
                for score in ROW_SCORES
            }
    for number in ("L.all", "L.capillary", "U.all", "U.capillary"):
        rule = records.rules["best_rule"][number]
        table = records.rule_volume_table(number)
        third["best_rule"][number] = {
            "rule": rule,
            "eye_6006_in_the_search": records.rules["rules"][rule][number]["mean_score_in_the_search"],
            "eye_6007": float(np.nanmean(table[0])),
            "eye_6008": float(np.nanmean(table[1])),
            "sd_between_scans_of_an_eye": rms([float(np.nanstd(table[j], ddof=1)) for j in range(2)]),
        }
    for score in ROW_SCORES:
        values = []
        for run, by_score in third["H"].items():
            trio = [by_score[score][k] for k in ("eye_6006", "eye_6007", "eye_6008")]
            if all(is_number(v) for v in trio):
                values.append(float(np.std(trio, ddof=1)))
        if values:
            third.setdefault("H_sd_between_three_eyes", {})[score] = rms(values)
    out["a_third_eye_in_the_held_family"] = third

    out["trained_out"] = {
        at: {arm: {"ratio": entry["ratio"], "word": entry["word"]} for arm, entry in records.trained_out[at].items()}
        for at in ("at_2000", "at_4000")
    }
    return out


def sha256_of(path: str) -> str:
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def main() -> None:
    records = Records()
    power = Power()
    per_score = spread_of_scores(records)
    rows = rows_of_the_reading(records)
    result = {
        "what_this_is": (
            "Spreads and movements of the frozen scores of experiment 3D-1, read as a pilot. 3D-1 decided "
            "nothing; every number here of a test eye is pilot information from an experiment that decided nothing."
        ),
        "script": "three_d/exp2_options/pilot/spread.py",
        "read": {
            name: sha256_of(os.path.join(RUNS, name))
            for name in ("scores.json", "rules/rules.json", "makings/making_1.json", "trained_out.json")
        },
        "helper": {
            "original": sha256_of(HELPER_ORIGINAL),
            "copy_that_ran": sha256_of(os.path.join(HERE, "power_of_the_rule_copy.py")),
        },
        "1_spread_of_each_score": {"by_score_and_arm": per_score, "pooled_over_the_arms": pooled_by_score(per_score)},
        "2_the_deciding_differences": rows,
        "2_what_the_test_can_see": what_the_test_can_see(power),
        "2_seen_by_comparison": seen_by_comparison(rows, power),
        "2_test_eyes_by_comparison": test_eyes_by_comparison(rows),
        "3_from_2000_to_4000_steps": moves_of_scores(records),
        "3_moves_of_the_differences_counted": moves_of_differences_counted(rows),
        "4_limits": limits(records),
    }
    result["helper"]["the_same_bytes"] = result["helper"]["original"] == result["helper"]["copy_that_ran"]
    text = json.dumps(rounded(result, 6), indent=1)
    out_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "spread.json")
    with open(out_path, "w") as handle:
        handle.write(text + "\n")
    print(f"written {out_path} ({len(text)} characters)")


if __name__ == "__main__":
    main()
