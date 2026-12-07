"""Made-up examples in numbers for the read of FORMAT.md, part 2: the tests of the
protocol's section 5 on planted d_i, in exact fractions as FORMAT.md 2.2 words them.
No score of any method is read; every number below is planted by hand."""

from __future__ import annotations

import json
import math
import sys
from fractions import Fraction
from typing import Any


def exact(values: list[str]) -> list[Fraction]:
    return [Fraction(value) for value in values]


def tests(d: list[Fraction], m: str, b: str | None) -> dict[str, Any]:
    n = len(d)
    margin = Fraction(m)
    mean = sum(d) / n
    variance = sum((x - mean) ** 2 for x in d) / (n - 1)
    found: dict[str, Any] = {
        "n": n,
        "mean": float(mean),
        "sd": math.sqrt(float(variance)),
        "counts_plus": all(x > 0 for x in d)
        and mean > margin
        and mean > 0
        and mean * mean > 4 * variance,
        "counts_minus": all(x < 0 for x in d)
        and mean < -margin
        and mean < 0
        and mean * mean > 4 * variance,
        "sd_above_half_margin": 4 * variance > margin * margin,
    }
    if b is not None:
        bound = Fraction(b)
        fits = bound - abs(mean) >= 0 and 4 * variance <= (bound - abs(mean)) ** 2
        other = (bound - mean >= 0 and 4 * variance <= (bound - mean) ** 2) and (
            mean + bound >= 0 or 4 * variance >= (mean + bound) ** 2
        )
        found["stays"] = all(x <= bound for x in d) and (
            bound - mean >= 0 and 4 * variance <= (bound - mean) ** 2
        )
        found["within_as_taken"] = all(-bound < x < bound for x in d) and fits
        found["within_with_ends"] = all(-bound <= x <= bound for x in d) and fits
        found["within_other_size"] = all(-bound < x < bound for x in d) and other
    return found


CASES: dict[str, dict[str, Any]] = {
    "U1 two seeds, S4 R-N.L.all": {"d": ["0.05", "0.06"], "m": "0.02", "b": "0.02"},
    "U2 wiring three seeds": {"d": ["0.03", "0.035", "0.04"], "m": "0.05", "b": "0.02"},
    "U2 wiring five seeds": {
        "d": ["0.03", "0.035", "0.04", "0.08", "0.08"],
        "m": "0.05",
        "b": "0.02",
    },
    "U2 depth three seeds": {"d": ["0.00", "0.02", "0.04"], "m": "0.02", "b": None},
    "U3 H-rule.L.all three": {"d": ["0.03", "0.04", "0.05"], "m": "0.05", "b": None},
    "U3 H-rule.L.all five": {
        "d": ["0.03", "0.04", "0.05", "0.09", "0.09"],
        "m": "0.05",
        "b": None,
    },
    "U3 H-R.L.all three": {"d": ["-0.012", "0.008", "0.040"], "m": "0.05", "b": "0.05"},
    "U3 H-R.L.all five": {
        "d": ["-0.012", "0.008", "0.040", "0.010", "0.010"],
        "m": "0.05",
        "b": "0.05",
    },
    "U3 H-R.U.all three": {"d": ["0.01", "0.02", "0.03"], "m": "0.05", "b": "0.05"},
    "U3 H-R.U.all five": {
        "d": ["0.01", "0.02", "0.03", "0.02", "0.02"],
        "m": "0.05",
        "b": "0.05",
    },
    "U4 S4 R-N.L.all three": {"d": ["-0.019", "-0.019", "0.002"], "m": "0.02", "b": "0.02"},
    "U4 S4 R-N.U.all three": {"d": ["0.015", "0.016", "0.017"], "m": "0.02", "b": "0.02"},
    "U4 S4 R-N.U.all five": {
        "d": ["0.015", "0.016", "0.017", "0.03", "0.03"],
        "m": "0.02",
        "b": "0.02",
    },
    "U4 S5 P.lumen three": {"d": ["0.019", "0.019", "0.019"], "m": "0.02", "b": "0.02"},
    "U4 S5 P.lumen five": {
        "d": ["0.019", "0.019", "0.019", "0.03", "0.03"],
        "m": "0.02",
        "b": "0.02",
    },
    "U4 S5 K2 three": {"d": ["0.00", "0.005", "0.01"], "m": "0.02", "b": "0.02"},
    "U4 S5 K2.without_largest three": {
        "d": ["-0.02", "0.01", "0.04"],
        "m": "0.02",
        "b": "0.02",
    },
    "U5 X-Z.L.all three": {"d": ["-0.07", "-0.04", "-0.013"], "m": "0.05", "b": "0.02"},
    "S4 ends": {"d": ["0.02", "0.02", "0.02"], "m": "0.02", "b": "0.02"},
    "S5 size": {"d": ["-0.019", "-0.01", "-0.001"], "m": "0.02", "b": "0.02"},
    "S9 H-R.L.all counts": {"d": ["0.06", "0.07", "0.08"], "m": "0.05", "b": "0.05"},
    "S10 K2.without_largest": {"d": ["-0.01", "0.01", "0.03"], "m": "0.02", "b": "0.02"},
    "S11b R-rule.U.capillary": {"d": ["0.03", "0.05", "0.07"], "m": "0.05", "b": "0.02"},
    "S11c R-N.L.all counts at minus": {
        "d": ["-0.05", "-0.08", "-0.11"],
        "m": "0.02",
        "b": "0.02",
    },
    "S3 two seeds left of three": {"d": ["0.03", "0.04"], "m": "0.02", "b": "0.02"},
}


def floats_at_the_margin() -> dict[str, Any]:
    """Silence 2: 0.63 and 0.61 in three seeds, by binary floats and by decimals."""
    by_float = [0.63 - 0.61 for _ in range(3)]
    mean_float = sum(by_float) / 3
    by_decimal = [Fraction("0.63") - Fraction("0.61") for _ in range(3)]
    mean_decimal = sum(by_decimal) / 3
    return {
        "d_by_float": by_float[0],
        "mean_by_float_above_0.02": mean_float > 0.02,
        "mean_by_decimal_above_0.02": mean_decimal > Fraction("0.02"),
        "a_float_difference_below": 0.82 - 0.8,
    }


if __name__ == "__main__":
    out = {
        name: tests(exact(case["d"]), case["m"], case["b"]) for name, case in CASES.items()
    }
    out["silence 2"] = floats_at_the_margin()
    json.dump(out, sys.stdout, indent=1)
