"""The arithmetic of the three cases worked by hand in by_the_letter.md, checked with
exact fractions. It reads no record and no answer: the planted numbers are typed in from
cases.json and from the table BASE of make_records.py."""

from __future__ import annotations

from fractions import Fraction as F
from math import sqrt


def d_of(first: list[str], second: list[str]) -> list[F]:
    return [F(a) - F(b) for a, b in zip(first, second)]


def mean_var(d: list[F]) -> tuple[F, F]:
    mean = sum(d) / len(d)
    return mean, sum((x - mean) ** 2 for x in d) / (len(d) - 1)


def counts(d: list[F], m: str) -> bool:
    mean, var = mean_var(d)
    return all(x > 0 for x in d) and mean > F(m) and mean > 0 and mean * mean > 4 * var


def stays(d: list[F], b: str) -> bool:
    mean, var = mean_var(d)
    return all(x <= F(b) for x in d) and F(b) - mean >= 0 and 4 * var <= (F(b) - mean) ** 2


def within(d: list[F], b: str) -> bool:
    mean, var = mean_var(d)
    room = F(b) - abs(mean)
    return all(-F(b) < x < F(b) for x in d) and room >= 0 and 4 * var <= room**2


def show(name: str, d: list[F], m: str, b: str | None) -> None:
    mean, var = mean_var(d)
    line = (
        f"{name}: d = {[float(x) for x in d]}, mean = {float(mean):.6f}, sd = {sqrt(var):.7f}"
    )
    line += f", counts at +{m}: {counts(d, m)}"
    if b is not None:
        line += f", stays at or below {b}: {stays(d, b)}, within {b} of 0: {within(d, b)}"
    line += f", sd above half of {m}: {4 * var > F(m) ** 2}"
    print(line)


print("Case 1, S4K_largest_vessel_decides")
show("R-N.K2", d_of(["0.80", "0.81", "0.82"], ["0.69", "0.70", "0.72"]), "0.05", "0.02")
show(
    "R-N.K2.without_largest",
    d_of(["0.70", "0.72", "0.71"], ["0.695", "0.70", "0.725"]),
    "0.05",
    "0.02",
)
show("R-2D-V.K2", d_of(["0.80", "0.81", "0.82"], ["0.75", "0.76", "0.78"]), "0.02", None)
show(
    "R-2D-V.K2.without_largest",
    d_of(["0.70", "0.72", "0.71"], ["0.66", "0.67", "0.68"]),
    "0.02",
    None,
)
print("Case 2, S4_five_seeds_pass")
r_l, r_u = ["0.62", "0.63", "0.64", "0.65", "0.66"], ["0.41", "0.42", "0.43", "0.44", "0.45"]
n_l, n_u = ["0.60", "0.62", "0.60", "0.61", "0.62"], [
    "0.395",
    "0.405",
    "0.42",
    "0.425",
    "0.44",
]
show("three seeds, R-N.L.all", d_of(r_l[:3], n_l[:3]), "0.02", "0.02")
show("three seeds, R-N.U.all", d_of(r_u[:3], n_u[:3]), "0.02", "0.02")
show("five seeds, R-N.L.all", d_of(r_l, n_l), "0.02", "0.02")
show("five seeds, R-N.U.all", d_of(r_u, n_u), "0.02", "0.02")
show(
    "five seeds, eye 6006, L",
    d_of(r_l, ["0.60", "0.62", "0.605", "0.615", "0.625"]),
    "0.02",
    "0.02",
)
show(
    "five seeds, eye 6006, U",
    d_of(r_u, ["0.40", "0.41", "0.425", "0.43", "0.445"]),
    "0.02",
    "0.02",
)
print("Case 3, S3_pass_in_U_e_U_fails")
show("R-Z.L.all", d_of(["0.62", "0.63", "0.64"], ["0.45", "0.47", "0.46"]), "0.05", "0.02")
show("X-Z.L.all", d_of(["0.55", "0.56", "0.58"], ["0.45", "0.47", "0.46"]), "0.05", None)
show("R-Z.U.all", d_of(["0.41", "0.42", "0.43"], ["0.30", "0.32", "0.31"]), "0.05", "0.02")
show("X-Z.U.all", d_of(["0.40", "0.41", "0.41"], ["0.30", "0.32", "0.31"]), "0.05", None)
show("Z-X.e.L", d_of(["0.30", "0.31", "0.32"], ["0.10", "0.12", "0.11"]), "0", None)
show("Z-R.e.L", d_of(["0.30", "0.31", "0.32"], ["0.05", "0.06", "0.04"]), "0", None)
show("Z-X.e.U", d_of(["0.20", "0.21", "0.22"], ["0.09", "0.08", "0.10"]), "0", None)
show("Z-R.e.U", d_of(["0.20", "0.21", "0.22"], ["0.03", "0.22", "0.04"]), "0", None)
