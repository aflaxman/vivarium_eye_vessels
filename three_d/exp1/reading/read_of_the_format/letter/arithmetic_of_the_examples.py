"""The arithmetic of the made-up examples of the findings, checked with exact fractions.
It reads no record and no answer: every number is typed in here."""

from __future__ import annotations

from fractions import Fraction as F
from math import sqrt


def stats(values: list[str]) -> tuple[list[F], F, F]:
    d = [F(v) for v in values]
    mean = sum(d) / len(d)
    var = sum((x - mean) ** 2 for x in d) / (len(d) - 1)
    return d, mean, var


def counts(values: list[str], m: str) -> bool:
    d, mean, var = stats(values)
    return all(x > 0 for x in d) and mean > F(m) and mean > 0 and mean * mean > 4 * var


def counts_minus(values: list[str], m: str) -> bool:
    return counts([str(-F(v)) for v in values], m)


def stays(values: list[str], b: str) -> bool:
    d, mean, var = stats(values)
    return all(x <= F(b) for x in d) and F(b) - mean >= 0 and 4 * var <= (F(b) - mean) ** 2


def within(values: list[str], b: str, ends: bool = False, other_size: bool = False) -> bool:
    d, mean, var = stats(values)
    inside = all(-F(b) <= x <= F(b) if ends else -F(b) < x < F(b) for x in d)
    if other_size:
        upper = F(b) - mean >= 0 and 4 * var <= (F(b) - mean) ** 2
        lower = mean + F(b) >= 0 or 4 * var >= (mean + F(b)) ** 2
        return inside and upper and lower
    room = F(b) - abs(mean)
    return inside and room >= 0 and 4 * var <= room**2


def spread_above_half(values: list[str], m: str) -> bool:
    _, _, var = stats(values)
    return 4 * var > F(m) ** 2


def line(name: str, values: list[str]) -> str:
    d, mean, var = stats(values)
    return f"{name}: mean {float(mean):.6f}, sd {sqrt(var):.6f}, mean + 2 sd {float(mean) + 2 * sqrt(var):.6f}"


print("Finding 1")
w2 = ["0.10", "0.02", "0.15"]
print(
    line("wiring, without the largest, three seeds", w2),
    counts(w2, "0.05"),
    stays(w2, "0.02"),
    spread_above_half(w2, "0.05"),
)
d3, d5 = ["0.021", "0.019", "0.020"], ["0.021", "0.019", "0.020", "0.030", "0.030"]
print(
    line("depth, K2, three seeds", d3),
    counts(d3, "0.02"),
    counts_minus(d3, "0.02"),
    spread_above_half(d3, "0.02"),
)
print(line("depth, K2, five seeds", d5), counts(d5, "0.02"))
print("Finding 2")
s3, s5 = ["0.02", "0.01", "0.04"], ["0.02", "0.01", "0.04", "0.04", "0.04"]
print(
    line("S4, L, three seeds", s3),
    counts(s3, "0.02"),
    within(s3, "0.02"),
    spread_above_half(s3, "0.02"),
)
print(line("S4, L, five seeds", s5), counts(s5, "0.02"))
print("Finding 4")
print(counts(["0.03"] * 3, "0.02"), counts_minus(["-0.03"] * 3, "0.02"))
print("Finding 6")
print(line("two seeds", ["0.03", "0.03"]), counts(["0.03", "0.03"], "0.02"))
print("Finding 7")
print(
    counts(["0.0200004"] * 3, "0.02"),
    counts(["0.0199996"] * 3, "0.02"),
    within(["0.0199996"] * 3, "0.02"),
)
print("Finding 8")
xl = ["-0.10", "-0.06", "-0.04"]
print(
    line("X-Z in L", xl), counts(xl, "0.05"), stays(xl, "0.02"), spread_above_half(xl, "0.05")
)
ru3, ru5 = ["0.051", "0.049", "0.050"], ["0.051", "0.049", "0.050", "0.06", "0.06"]
print(
    line("R-Z in U, three", ru3),
    counts(ru3, "0.05"),
    stays(ru3, "0.02"),
    spread_above_half(ru3, "0.05"),
)
print(line("R-Z in U, five", ru5), counts(ru5, "0.05"))
print(
    counts(["0.10", "0.09", "0.10", "0.10", "0.10"], "0.05"),
    counts(["0.17", "0.16", "0.18"], "0.05"),
)
cap = ["-0.10", "-0.06", "-0.04"]
print(line("S1, R-rule.L.capillary", cap), stays(cap, "0.02"), spread_above_half(cap, "0.05"))
print("Finding 10")
a, b = ["0.02"] * 3, ["0.01"] * 3
print(within(a, "0.02"), within(a, "0.02", ends=True), within(b, "0.02"))
c = ["-0.019", "-0.015", "-0.011"]
print(
    line("size", c),
    within(c, "0.02"),
    within(c, "0.02", other_size=True),
    within(["0", "0", "0"], "0.02"),
)
print("Finding 13")
print(
    line("R-2D-V P.large", ["0.05", "0.06", "0.04"]),
    line("main", ["0.03", "0.04", "0.02"]),
    line("own family", ["-0.02", "-0.01", "-0.03"]),
)
print("Finding 14")
r, x = ["0.04", "0.05", "0.03"], ["0.10", "0.09", "0.12"]
print(counts(r, "0.05"), stays(r, "0.02"), counts(x, "0.05"), spread_above_half(r, "0.05"))
print("Finding 5")
print(
    counts(["0.05", "0.05", "0.04"], "0.02"),
    counts(["0.04", "0.05", "0.03"], "0.02"),
    counts(["0.01"] * 3, "0.02"),
)
