"""THE READING RULE of the experiment (addendum, section 4). It is here and nowhere else; no PyTorch, no file is read.

For a test and a pair of kinds of trees (S minus U, B* minus U) the three per-seed differences d (the changed trees'
training of seed i minus U's training of seed i; a higher score is the better one) read 'better' or 'worse' only if
    (i)   the three d have one sign,
    (ii)  the absolute value of their mean is above their spread (the standard deviation, n - 1), and
    (iii) the absolute value of their mean is not under the floor of the test,
in BOTH readings of the networks (threshold as the harness chooses it; threshold from the real training part on the
wider grid), and in the same direction; else 'nothing'. A pair with fewer than three seeds has no reading.
Nothing is formed across tests.
"""
from __future__ import annotations

import math


def mean(v: list[float]) -> float:
    return sum(v) / len(v)


def sd(v: list[float]) -> float:
    m = mean(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1)) if len(v) > 1 else float("nan")


def cell(d: list[float], floor: float) -> dict:
    """One reading of one pair: the three per-seed differences by the rule."""
    if len(d) < 3:
        return {"n": len(d), "d": d, "reads": None, "why": f"{len(d)} of 3 seeds"}
    m, s = mean(d), sd(d)
    one_sign = all(x > 0 for x in d) or all(x < 0 for x in d)
    above_spread = abs(m) > s
    at_floor = abs(m) >= floor
    passes = one_sign and above_spread and at_floor
    return {"n": 3, "d": d, "mean": m, "sd": s, "floor": floor, "one_sign": one_sign, "mean_above_spread": above_spread, "not_under_floor": at_floor,
            "reads": ("better" if m > 0 else "worse") if passes else "nothing"}


def read_pair(c1: dict, c2: dict) -> str | None:
    """The reading of a pair: both readings of the networks must pass, in the same direction."""
    if c1["reads"] is None or c2["reads"] is None:
        return None
    return c1["reads"] if c1["reads"] == c2["reads"] and c1["reads"] != "nothing" else "nothing"


def row_reads(by_pair: dict) -> str | None:
    """One word for a test from its two pairs: S better, S worse, B* better, B* worse, both better, both worse, mixed, nothing."""
    s, b = by_pair.get("S"), by_pair.get("Bs")
    if s is None or b is None:
        return None
    if s == "nothing" and b == "nothing":
        return "nothing"
    if s == b:
        return f"both {s}"
    if b == "nothing":
        return f"S {s}"
    if s == "nothing":
        return f"B* {b}"
    return "mixed"
