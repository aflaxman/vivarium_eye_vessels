"""Planning arithmetic of the review 'would its answer be true'.

Reads two files of the designers (their pilot parts, which are pilot information from an
experiment that decided nothing) and simulates the tests that the designs propose.  Nothing is
trained, scored or evaluated; no file of a test eye is opened.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OPTIONS = HERE.parent
FIGURES = json.loads((OPTIONS / "design_question" / "figures.json").read_text())
PARTS = FIGURES["ranges_by_the_parts_of_the_pilot"]
DRAWS = json.loads((OPTIONS / "design_question" / "check_by_draws.json").read_text())
SETS = 40000


def counts(d: np.ndarray, margin: float) -> np.ndarray:
    """The test 'counts at +m' of 3D-1 (protocol, 5) on sets of d_i, one set a row."""
    mean = d.mean(axis=1)
    sd = d.std(axis=1, ddof=1)
    return (d > 0).all(axis=1) & (mean > margin) & (mean > 2 * sd)


def smallest_design(name: str, steps: str, margin: float, truths: list[float]) -> dict:
    """Chance of 'counts at +m' with five seeds on 48 fixed test volumes (8 eyes, 6 scans),
    when the difference over all eyes and scans is `truth`: the draw of the test volumes
    moves every d_i together, and the test does not read it."""
    part = PARTS[name][steps]
    sd_seed = part["sd_between_seeds"]
    sd_set = math.hypot(part["sd_eye_main"] / math.sqrt(8), part["sd_scan_within_eye"] / math.sqrt(48))
    rng = np.random.default_rng([20261206, 1])
    out = {"sd_between_seeds": sd_seed, "sd_of_the_draw_of_48_test_volumes": round(sd_set, 4)}
    for truth in truths:
        shift = rng.normal(0.0, sd_set, size=(SETS, 1))
        d = truth + shift + rng.normal(0.0, sd_seed, size=(SETS, 5))
        out[f"truth_{truth:.3f}"] = round(float(counts(d, margin).mean()), 3)
    return out


def question_design(name: str, steps: str, sd_eye: float | None, truths: list[float]) -> dict:
    """The range of the question-first design (8 seeds, 24 eyes, 3 scans) by draws."""
    parts = DRAWS[name][steps]["parts"]
    eye = parts["eye"] if sd_eye is None else sd_eye
    rng = np.random.default_rng([20261206, 2])
    seeds, eyes, scans = 8, 24, 3
    sets = 6000
    out = {"sd_eye": eye, "parts": parts}
    for truth in truths:
        a = rng.normal(0.0, parts["seed_same_on_every_volume"], size=(sets, seeds, 1, 1))
        b = rng.normal(0.0, eye, size=(sets, 1, eyes, 1))
        c = rng.normal(0.0, parts["scan"], size=(sets, 1, eyes, scans))
        e = rng.normal(0.0, parts["seed_by_volume"], size=(sets, seeds, eyes, scans))
        y = truth + a + b + c + e
        d = y.mean(axis=(2, 3))
        by_eye = y.mean(axis=(1, 3))
        mean = y.mean(axis=(1, 2, 3))
        half = np.sqrt(
            (1.895 * d.std(axis=1, ddof=1) / math.sqrt(seeds)) ** 2
            + (1.714 * by_eye.std(axis=1, ddof=1) / math.sqrt(eyes)) ** 2
        )
        low, high = mean - half, mean + half
        out[f"truth_{truth:.3f}"] = {
            "half_width_median": round(float(np.median(half)), 4),
            "word_pass_range_above_0.05": round(float((low > 0.05).mean()), 3),
            "word_fail_range_below_0.05": round(float((high < 0.05).mean()), 3),
            "fail_while_the_range_lies_wholly_above_0": round(float(((high < 0.05) & (low > 0)).mean()), 3),
            "no_word": round(float(((low <= 0.05) & (high >= 0.05)).mean()), 3),
        }
    return out


def unseen_drift(se: float, drift: float) -> float:
    """Chance that a true move of `drift` a doubling is not told from 0 by five paired moves
    (90 % range, t with 4 degrees of freedom), normal form for the mean."""
    half = 2.132 * se
    z = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))
    return round(z((half - drift) / se) - z((-half - drift) / se), 3)


result = {
    "what": "planning arithmetic of a review; pilot parts of 3D-1, which decided nothing; no findings",
    "smallest_design": {
        "small_gain_line_0.02, R less rule, U all": {
            steps: smallest_design("R-rule.U.all", steps, 0.02, [0.010, 0.015, 0.018, 0.020, 0.025, 0.030])
            for steps in ("at_4000", "at_2000")
        },
        "S2 fail line 0.05, H less R, U all": {
            steps: smallest_design("H-R.U.all", steps, 0.05, [0.020, 0.030, 0.040, 0.050, 0.060])
            for steps in ("at_4000", "at_2000")
        },
        "S2 fail line 0.05, H less R, L all": {
            steps: smallest_design("H-R.L.all", steps, 0.05, [0.020, 0.030, 0.040, 0.050, 0.060])
            for steps in ("at_4000", "at_2000")
        },
        "S1 pass line 0.05, R less rule, L all": {
            steps: smallest_design("R-rule.L.all", steps, 0.05, [0.040, 0.045, 0.050, 0.055])
            for steps in ("at_4000", "at_2000")
        },
    },
    "question_design": {
        f"Q1 R less rule, U all, {steps}, eyes differ by {label}": question_design(
            "R-rule.U.all", steps, sd_eye, [0.025, 0.035, 0.045, 0.065]
        )
        for steps in ("at_4000", "at_2000")
        for label, sd_eye in (("the pilot's 0", None), ("0.02", 0.02), ("0.04", 0.04))
    },
    "a_move_of_this_size_a_doubling_is_not_told_from_0_by_five_paired_moves": {
        f"se_{se}": {f"drift_{drift}": unseen_drift(se, drift) for drift in (0.005, 0.010, 0.015, 0.020)}
        for se in (0.006, 0.007, 0.0093, 0.0108)
    },
}
(HERE / "check.json").write_text(json.dumps(result, indent=1))
print(json.dumps(result, indent=1))
