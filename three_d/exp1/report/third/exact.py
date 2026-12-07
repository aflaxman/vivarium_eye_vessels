"""The tests of the deciding differences once more, in exact arithmetic on the decimal
numbers that ``scores.json`` holds (the arithmetic that the reading taken asks: place 2 of
``reading/SILENCES.md``), held against the outcomes that the makings give.

    /opt/vev/bin/python -B exact.py

No square root is taken: "the mean is above twice the standard deviation" is asked as
"the mean is above 0 and its square is above four times the variance", and likewise for
the other tests. Writes ``exact.json`` beside itself.
"""

from __future__ import annotations

import json
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Any

import again
from hold import DECIDING

HERE = Path(__file__).resolve().parent
RUNS = again.RUNS


def exact(value: Any) -> Fraction:
    return Fraction(value) if isinstance(value, (Decimal, int)) else Fraction(Decimal(str(value)))


def mean_and_variance(d: list[Fraction]) -> tuple[Fraction, Fraction]:
    mean = sum(d, Fraction(0)) / len(d)
    return mean, sum(((v - mean) ** 2 for v in d), Fraction(0)) / (len(d) - 1)


def twice_sd_below(variance: Fraction, limit: Fraction) -> bool:
    """2 sd < limit, without a root."""
    return limit > 0 and 4 * variance < limit * limit


def twice_sd_at_or_below(variance: Fraction, limit: Fraction) -> bool:
    """2 sd <= limit, without a root."""
    return limit >= 0 and 4 * variance <= limit * limit


def counts_at(d: list[Fraction], margin: Fraction) -> bool:
    mean, variance = mean_and_variance(d)
    return all(v > 0 for v in d) and mean > margin and twice_sd_below(variance, mean)


def stays_at_or_below(d: list[Fraction], bound: Fraction) -> bool:
    mean, variance = mean_and_variance(d)
    return all(v <= bound for v in d) and twice_sd_at_or_below(variance, bound - mean)


def within(d: list[Fraction], bound: Fraction, with_the_ends: bool) -> bool:
    mean, variance = mean_and_variance(d)
    inside = (
        all(-bound <= v <= bound for v in d) if with_the_ends else all(-bound < v < bound for v in d)
    )
    return inside and twice_sd_at_or_below(variance, bound - abs(mean))


def main() -> None:
    scores = json.loads((RUNS / "scores.json").read_text(), parse_float=Decimal)
    best = json.loads((RUNS / "rules" / "rules.json").read_text())["best_rule"]
    makings = {
        name: json.loads((RUNS / "makings" / f"{name}.json").read_text(), parse_float=Decimal)
        for name in ("making_1", "making_2")
    }

    def of(who: str, score: str, steps: int) -> list[Fraction]:
        if who.startswith("rule"):
            return [exact(scores["rules"]["main"][who][score])] * 3
        return [
            exact(scores["runs"][again.run_name(who, seed, steps)]["own"]["main"][score])
            for seed in again.SEEDS
        ]

    result: dict[str, Any] = {"differences": 0, "numbers": 0, "tests": 0, "not_the_same": [],
                              "largest_difference_of_a_number": 0.0,
                              "within_with_the_ends_differs_from_without": []}
    for name, making in makings.items():
        for row, entry in making.items():
            for part, steps in (("comparisons", entry["read_at_steps"]), ("comparisons_at_2000_steps", 2000)):
                for key, theirs in entry[part].items():
                    if key not in DECIDING[row]:
                        continue
                    second = theirs["second"]
                    if second.startswith("rule"):
                        # the best rule by my own reading of rules.json, not by the making's word
                        assert second == f"{best[theirs['score']]}_{theirs['score']}"
                    d = [a - b for a, b in zip(of(theirs["first"], theirs["score"], steps),
                                               of(second, theirs["score"], steps))]
                    mean, variance = mean_and_variance(d)
                    margin = exact(theirs["margin"])
                    bound = None if theirs["bound"] is None else exact(theirs["bound"])
                    result["differences"] += 1
                    where = f"{name} {row} {part} {key}"
                    for i, v in enumerate(d):
                        size = abs(float(v - exact(theirs["d"][i])))
                        result["numbers"] += 1
                        result["largest_difference_of_a_number"] = max(result["largest_difference_of_a_number"], size)
                        if size > 1e-9:
                            result["not_the_same"].append(f"{where} d_{i}")
                    size = abs(float(mean - exact(theirs["mean"])))
                    result["numbers"] += 1
                    result["largest_difference_of_a_number"] = max(result["largest_difference_of_a_number"], size)
                    if size > 1e-9:
                        result["not_the_same"].append(f"{where} mean")
                    size = abs(float(variance) ** 0.5 - float(theirs["sd"]))
                    result["numbers"] += 1
                    result["largest_difference_of_a_number"] = max(result["largest_difference_of_a_number"], size)
                    if size > 1e-9:
                        result["not_the_same"].append(f"{where} sd")
                    tests = {
                        "counts_at_plus_margin": counts_at(d, margin),
                        "counts_at_minus_margin": counts_at([-v for v in d], margin),
                        "stays_at_or_below_bound": None if bound is None else stays_at_or_below(d, bound),
                        # the reading taken: without the ends (place 4)
                        "within_bound_of_0": None if bound is None else within(d, bound, False),
                    }
                    for test, value in tests.items():
                        result["tests"] += 1
                        if value != theirs[test]:
                            result["not_the_same"].append(f"{where} {test}")
                    if bound is not None and within(d, bound, True) != within(d, bound, False):
                        result["within_with_the_ends_differs_from_without"].append(where)
    result["same"] = not result["not_the_same"]
    (HERE / "exact.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
