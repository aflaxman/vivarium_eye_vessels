"""Arithmetic for the attack on the draft of step 0: how often its rules speak by chance.

Nothing of the step is built or run here. The script reads no file. Every input is a
number of an open text, named where it is used, or an assumption, named as one.

1. The rule of section 8: m = u(16) - u(8) above 0.03 calls for the longer form; d = the
   highest of u(8) ... u(16) less u(16) above 0.03 gives the words "not monotone".
2. The rule of 7.2 by what is known of one eye of the package.
3. Check C1 for the one asked scan that draws a long grain.
"""

from __future__ import annotations

import json
import math
import sys
from typing import Any

import numpy as np
from scipy.stats import norm

LINE = 0.03
SETS = 400_000


def looks(
    rng: np.random.Generator, sd: float, shared: float, rise: float, sets: int = SETS
) -> np.ndarray:
    """Nine looks, after 8,000 to 16,000 steps: a straight rise of ``rise`` in all, and
    noise of standard deviation ``sd`` at every look, of which the share ``shared`` of
    the variance is one number for the whole run (it drops out of every difference of
    two looks) and the rest is drawn anew at every look. ASSUMED: normal noise, the same
    at every look."""
    own = rng.standard_normal((sets, 9)) * sd * math.sqrt(1.0 - shared)
    return own + np.linspace(0.0, rise, 9)[None, :]


def rows(u: np.ndarray) -> dict[str, float]:
    m = u[:, 8] - u[:, 0]
    d = u.max(axis=1) - u[:, 8]
    return {
        "calls_for_the_longer_form (m above 0.03)": float((m > LINE).mean()),
        "words_not_monotone (d above 0.03)": float((d > LINE).mean()),
        "row_1": float(((m > LINE) & (d <= LINE)).mean()),
        "row_2": float(((np.abs(m) <= LINE) & (d <= LINE)).mean()),
        "row_3": float(((d > LINE) & (m <= LINE)).mean()),
        "row_4": float(((d > LINE) & (m > LINE)).mean()),
    }


def main() -> int:
    rng = np.random.default_rng([20261206, 80])
    found: dict[str, Any] = {}

    # ---- 1. the rule of section 8 -------------------------------------------------
    # Spreads of U, row "all", between trainings that differ in their seed alone (the
    # pilot note, section 1 and appendix A): pooled 0.0114; arm R 0.0051 at 4,000 steps
    # and 0.0187 at 2,000; least and most of an arm 0.0029 and 0.0196.
    spreads = {
        "arm R at 4,000 steps (0.0051)": 0.0051,
        "pooled over the arms (0.0114), the draft's number": 0.0114,
        "arm R at 2,000 steps (0.0187)": 0.0187,
        "the largest of an arm (0.0196)": 0.0196,
    }
    # The draft's own assumption of 7.2: the spread grows as one over the square root of
    # the base of U. The one eye of the package counted has 5,382 voxels; the prototype
    # fields had 8,900 to 12,823 (which of them the pilot's two eyes had is not open).
    least, most = math.sqrt(8900 / 5382), math.sqrt(12823 / 5382)
    spreads["pooled, grown as 7.2 assumes for a base of 5,382 (least)"] = 0.0114 * least
    spreads["pooled, grown as 7.2 assumes for a base of 5,382 (most)"] = 0.0114 * most
    spreads["pooled, at the stop of 7.2 (doubled)"] = 0.0228
    section_8 = {}
    for name, sd in spreads.items():
        row: dict[str, Any] = {"sd_of_a_look": round(sd, 5)}
        for shared in (0.0, 0.5):
            sd_m = sd * math.sqrt(2.0 * (1.0 - shared))
            key = "two looks as far apart as two trainings" if shared == 0 else (
                "half of the variance shared by the looks of one run"
            )
            row[key] = {
                "sd_of_m": round(sd_m, 5),
                "0.03_in_sd_of_m": round(LINE / sd_m, 2),
                "chance_of_a_call_when_nothing_moves": round(float(norm.sf(LINE / sd_m)), 4),
                "chance_of_a_call_at_a_true_rise_of": {
                    str(rise): round(float(norm.sf((LINE - rise) / sd_m)), 3)
                    for rise in (0.012, 0.02, 0.03, 0.04, 0.05)
                },
                "true_rise_that_is_called_nine_times_in_ten": round(
                    LINE + float(norm.isf(0.1)) * sd_m, 4
                ),
                "true_rise_that_is_missed_nine_times_in_ten": round(
                    LINE - float(norm.isf(0.1)) * sd_m, 4
                ),
                "the_four_rows_when_nothing_moves": {
                    k: round(v, 4) for k, v in rows(looks(rng, sd, shared, 0.0)).items()
                },
                "the_four_rows_at_a_true_rise_of_0.012": {
                    k: round(v, 4) for k, v in rows(looks(rng, sd, shared, 0.012)).items()
                },
            }
        section_8[name] = row
    found["section_8"] = section_8

    # ---- 2. the rule of 7.2 --------------------------------------------------------
    # ASSUMED: the base of an eye is log-normal; eye 2001 (5,382) is one draw of it; the
    # centre is not known better than that one draw says. Spread between eyes: 0.127 is
    # what the range of the eight prototype fields gives (range over 2.847 for eight
    # draws); 0.25 and 0.40 are larger spreads, for package eyes that differ more.
    section_7_2 = {}
    for cv in (0.127, 0.25, 0.40, 0.60):
        s = math.sqrt(math.log(1.0 + cv * cv))
        sd_of_the_median = s * math.sqrt(1.0 + (math.pi / 2.0) / 22.0)
        centre = rng.normal(math.log(5382.0), s, 200_000)
        eyes = np.exp(centre[:, None] + rng.standard_normal((200_000, 22)) * s)
        median = np.median(eyes, axis=1)
        ends = (median < 2225.0) | ((eyes < 500.0).sum(axis=1) > 2)
        section_7_2[f"eyes differ by {cv} (coefficient of variation)"] = {
            "chance_that_the_median_lies_below_2225_normal_form": float(
                norm.cdf(math.log(2225.0 / 5382.0) / sd_of_the_median)
            ),
            "chance_that_7.2_ends_the_plan_by_draws": float(ends.mean()),
            "chance_that_the_median_lies_below_8900_by_draws": float((median < 8900).mean()),
        }
    found["section_7_2"] = section_7_2
    found["reach_of_the_judged_design_as_7.2_grows_it"] = {
        "at 8,900 or more (as planned)": [0.018, 0.028],
        "at 5,382, the one eye counted": [
            [round(0.018 * least, 3), round(0.028 * least, 3)],
            [round(0.018 * most, 3), round(0.028 * most, 3)],
        ],
        "at 2,225, the stop": [
            [round(0.018 * 2.0, 3), round(0.028 * 2.0, 3)],
            [round(0.018 * math.sqrt(12823 / 2225), 3), round(0.028 * math.sqrt(12823 / 2225), 3)],
        ],
        "factors_at_5382": [round(least, 3), round(most, 3)],
        "a_quarter_of_8900_and_of_12823": [8900 / 4, 12823 / 4],
    }

    # ---- 3. C1 for the asked scan with the long grain -------------------------------
    # By the form of 3D-1's protocol, 2.4, the normal numbers of two neighbouring samples
    # correlate with exp(-(12.5 / G)^2). A made volume reads higher. What C1 read, as
    # the share that is left of 1 - that correlation:
    def left(g: float, read: float) -> float:
        return (1.0 - read) / (1.0 - math.exp(-((12.5 / g) ** 2)))

    seen = {
        "corners at G = 40 um, least read 0.9190 (addendum 2, 6.1)": left(40.0, 0.9190),
        "corners at G = 40 um, most read 0.9374": left(40.0, 0.9374),
        "inside the ranges at G = 40 um, most read 0.9482": left(40.0, 0.9482),
        "eye 6005 q4, G = 35.7 um, read 0.9317": left(35.7, 0.9317),
        "eye 6006, G = 35 um, read 0.914 (addendum 1, B.6)": left(35.0, 0.914),
        "package eye 2001 q0, G = 26.74 um, read 0.8481 (contact_b.json)": left(26.741, 0.8481),
    }
    g = 39.4
    theory = math.exp(-((12.5 / g) ** 2))
    found["c1_of_the_asked_scan_385001_random_q5"] = {
        "G_um": g,
        "correlation_of_the_normal_numbers": round(theory, 4),
        "share_left_of_one_minus_it_where_C1_was_read": {k: round(v, 3) for k, v in seen.items()},
        "C1_if_the_share_is_the_least_and_the_most_seen": [
            round(1.0 - (1.0 - theory) * max(seen.values()), 4),
            round(1.0 - (1.0 - theory) * min(seen.values()), 4),
        ],
        "C1_with_the_share_of_the_one_package_scan": round(
            1.0 - (1.0 - theory) * seen["package eye 2001 q0, G = 26.74 um, read 0.8481 (contact_b.json)"], 4
        ),
        "bound": 0.95,
    }
    found["chances_of_the_draft_that_are_facts"] = {
        "at_least_one_of_24_draws_G_above_37 (draft: 0.60)": round(1 - (1 - math.log(40 / 37) / math.log(8)) ** 24, 3),
        "none_of_12_draws_r_0 (draft: 0.07)": round(0.8**12, 4),
        "an asked random scan with r above 0.83 (chance for one scan)": round(0.8 * (0.9 - 0.83) / 0.9, 4),
    }
    json.dump(found, sys.stdout, indent=1)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
