"""The made-up examples of the two reads, worked again from FORMAT.md 2.2, 2.3, 2.6 and 2.7.

Every number here is planted by hand. No record is read and no score is made.
Arithmetic is exact (fractions of the decimals as written), as FORMAT.md 2.2 has it.
"""

from __future__ import annotations

import json
import math
from fractions import Fraction
from pathlib import Path
from typing import Any

F = Fraction


def fr(values: list[str]) -> list[Fraction]:
    return [F(value) for value in values]


def test(d: list[Fraction], m: str, b: str | None, least: int = 2) -> dict[str, Any]:
    """The tests of one comparison. `least` is the least number of d_i that a test takes:
    2 as FORMAT.md 2.2 is written, 3 as protocol 12.7 has it for three seeds."""
    n = len(d)
    margin = F(m)
    out: dict[str, Any] = {"n": n, "d": [float(x) for x in d]}
    mean = sum(d) / n if n else None
    var = sum((x - mean) ** 2 for x in d) / (n - 1) if n >= 2 else None
    out["mean"] = None if mean is None else float(mean)
    out["sd"] = None if var is None else math.sqrt(float(var))
    runs = var is not None and n >= least
    out["counts_plus"] = bool(
        runs
        and all(x > 0 for x in d)
        and mean > margin
        and mean > 0
        and mean * mean > 4 * var
    )
    out["counts_minus"] = bool(
        runs
        and all(x < 0 for x in d)
        and mean < -margin
        and mean < 0
        and mean * mean > 4 * var
    )
    if b is None:
        out["stays"] = out["within"] = out["within_ends"] = out["within_size"] = None
        out["within_ends_and_size"] = None
    else:
        bound = F(b)
        size_taken = runs and bound - abs(mean) >= 0 and 4 * var <= (bound - abs(mean)) ** 2
        size_other = (
            runs
            and (bound - mean >= 0 and 4 * var <= (bound - mean) ** 2)
            and (mean + bound >= 0 or 4 * var >= (mean + bound) ** 2)
        )
        open_ends = all(-bound < x < bound for x in d)
        closed_ends = all(-bound <= x <= bound for x in d)
        out["stays"] = bool(
            runs
            and all(x <= bound for x in d)
            and bound - mean >= 0
            and 4 * var <= (bound - mean) ** 2
        )
        out["within"] = bool(open_ends and size_taken)
        out["within_ends"] = bool(closed_ends and size_taken)
        out["within_size"] = bool(open_ends and size_other)
        out["within_ends_and_size"] = bool(closed_ends and size_other)
    out["spread_above_half_margin"] = bool(var is not None and 4 * var > margin * margin)
    return out


def not_decided(t: dict[str, Any], no: str | None) -> bool:
    held = t["counts_plus"] or t["counts_minus"] or (bool(t[no]) if no else False)
    return not held


def calls(t: dict[str, Any], no: str | None) -> bool:
    return not_decided(t, no) and t["spread_above_half_margin"]


def s4(l: dict[str, Any], u: dict[str, Any], within: str = "within") -> str:
    if l["counts_plus"] or u["counts_plus"]:
        return "pass"
    if l[within] and u[within]:
        return "fail"
    return "not decided"


def half_wiring(k: dict[str, Any], kw: dict[str, Any]) -> str:
    if k["counts_plus"] and kw["counts_plus"]:
        return "pass"
    if k["stays"] and kw["stays"]:
        return "fail"
    return "not decided"


def half_depth(k: dict[str, Any], kw: dict[str, Any]) -> str:
    if k["counts_plus"] and kw["counts_plus"]:
        return "pass"
    if k["counts_minus"] and kw["counts_minus"]:
        return "fail"
    return "not decided"


def s5(p: list[dict[str, Any]], k: dict[str, Any], kw: dict[str, Any], forms: int = 2) -> str:
    if any(x["counts_plus"] for x in p) or (k["counts_plus"] and kw["counts_plus"]):
        return "pass"
    k_stays = k["stays"] and (kw["stays"] if forms == 2 else True)
    if all(x["stays"] for x in p) and k_stays:
        return "fail"
    return "not decided"


def s2(hr: dict[str, dict[str, Any]], ceiling: dict[str, dict[str, Any]]) -> str:
    is_ceiling = {s: ceiling[s]["counts_plus"] for s in ("L", "U")}
    if all(hr[s]["stays"] and is_ceiling[s] for s in ("L", "U")):
        return "pass"
    if any(hr[s]["counts_plus"] and is_ceiling[s] for s in ("L", "U")):
        return "fail"
    return "not decided"


def brief(t: dict[str, Any]) -> dict[str, Any]:
    keep = ("n", "mean", "sd", "counts_plus", "counts_minus", "stays", "within")
    keep += ("within_ends", "within_size", "within_ends_and_size", "spread_above_half_margin")
    return {k: (round(t[k], 6) if isinstance(t[k], float) else t[k]) for k in keep}


def main() -> None:
    out: dict[str, Any] = {}

    # Silences, finding 1: S4, the place within_size, and what follows on five seeds.
    l3 = test(fr(["-0.019", "-0.019", "0.002"]), "0.02", "0.02")
    u3 = test(fr(["0.015", "0.016", "0.017"]), "0.02", "0.02")
    u5 = test(fr(["0.015", "0.016", "0.017", "0.03", "0.03"]), "0.02", "0.02")
    l5 = test(fr(["-0.019", "-0.019", "0.002", "0", "0"]), "0.02", "0.02")
    out["silences 1, S4"] = {
        "R-N.L.all on three": brief(l3),
        "R-N.U.all on three": brief(u3),
        "word on three, as written": s4(l3, u3),
        "word on three, |mean + 2 sd|": s4(l3, u3, "within_size"),
        "called as written": calls(l3, "within") or calls(u3, "within"),
        "R-N.U.all on five": brief(u5),
        "word on five, as written": s4(l5, u5),
        "word on five, |mean + 2 sd| (two_readings on five)": s4(l5, u5, "within_size"),
    }

    # Silences, finding 1: S5, the place S5_fail_K2_first_form.
    p3 = [test(fr(["0.019"] * 3), "0.02", "0.02") for _ in range(3)]
    k3 = test(fr(["0.00", "0.005", "0.01"]), "0.02", "0.02")
    kw3 = test(fr(["-0.02", "0.01", "0.04"]), "0.02", "0.02")
    p5 = [test(fr(["0.019"] * 3 + ["0.03", "0.03"]), "0.02", "0.02")] + [
        test(fr(["0.019"] * 5), "0.02", "0.02") for _ in range(2)
    ]
    k5 = test(fr(["0.00", "0.005", "0.01", "0.005", "0.005"]), "0.02", "0.02")
    kw5 = test(fr(["-0.02", "0.01", "0.04", "0.01", "0.01"]), "0.02", "0.02")
    out["silences 1, S5"] = {
        "P.lumen on three": brief(p3[0]),
        "K2 on three": brief(k3),
        "K2.without_largest on three": brief(kw3),
        "word on three, as written": s5(p3, k3, kw3),
        "word on three, K2 in its first form": s5(p3, k3, kw3, forms=1),
        "called as written": any(calls(x, "stays") for x in p3 + [k3, kw3]),
        "P.lumen on five": brief(p5[0]),
        "word on five, as written": s5(p5, k5, kw5),
    }

    # Silences, finding 2: S4-K, the half that did not call takes its word from five seeds.
    w3 = test(fr(["0.03", "0.035", "0.04"]), "0.05", "0.02")
    d3 = test(fr(["0.00", "0.02", "0.04"]), "0.02", None)
    w5 = test(fr(["0.03", "0.035", "0.04", "0.08", "0.08"]), "0.05", "0.02")
    out["silences 2, S4-K"] = {
        "wiring, both forms, on three": brief(w3),
        "wiring on three": half_wiring(w3, w3),
        "the wiring half calls": calls(w3, "stays"),
        "depth K2 on three": brief(d3),
        "depth on three": half_depth(d3, d3),
        "the depth half calls": calls(d3, None),
        "wiring, both forms, on five": brief(w5),
        "wiring on five, as written": half_wiring(w5, w5),
        "wiring, half by half": half_wiring(w3, w3),
    }

    # Letter, finding 1: the same place, both directions.
    wk3 = test(fr(["0.11", "0.11", "0.10"]), "0.05", "0.02")
    wkw3 = test(fr(["0.10", "0.02", "0.15"]), "0.05", "0.02")
    dk3 = test(fr(["0.021", "0.019", "0.020"]), "0.02", None)
    dkw3 = test(fr(["0.03", "0.03", "0.03"]), "0.02", None)
    dk5 = test(fr(["0.021", "0.019", "0.020", "0.030", "0.030"]), "0.02", None)
    dkw5 = test(fr(["0.03"] * 5), "0.02", None)
    mk3 = test(fr(["0.05", "0.05", "0.04"]), "0.02", None)
    mkw3 = test(fr(["0.04", "0.05", "0.03"]), "0.02", None)
    mk5 = test(fr(["0.05", "0.05", "0.04", "-0.12", "-0.12"]), "0.02", None)
    mkw5 = test(fr(["0.04", "0.05", "0.03", "-0.12", "-0.12"]), "0.02", None)
    out["letter 1, S4-K"] = {
        "wiring K2 on three": brief(wk3),
        "wiring K2.without_largest on three": brief(wkw3),
        "wiring on three": half_wiring(wk3, wkw3),
        "the wiring half calls": calls(wk3, "stays") or calls(wkw3, "stays"),
        "depth K2 on three": brief(dk3),
        "depth on three": half_depth(dk3, dkw3),
        "the depth half calls": calls(dk3, None) or calls(dkw3, None),
        "depth K2 on five": brief(dk5),
        "depth on five, as written": half_depth(dk5, dkw5),
        "the other way round: depth on three": half_depth(mk3, mkw3),
        "the other way round: depth on five, as written": half_depth(mk5, mkw5),
    }

    # Silences, finding 3: S2, a score that is "not read" calls.
    ceil3 = {
        "L": test(fr(["0.03", "0.04", "0.05"]), "0.05", None),
        "U": test(fr(["0.10", "0.11", "0.12"]), "0.05", None),
    }
    hr3 = {
        "L": test(fr(["-0.012", "0.008", "0.040"]), "0.05", "0.05"),
        "U": test(fr(["0.01", "0.02", "0.03"]), "0.05", "0.05"),
    }
    ceil5 = {
        "L": test(fr(["0.03", "0.04", "0.05", "0.09", "0.09"]), "0.05", None),
        "U": test(fr(["0.10", "0.11", "0.12", "0.11", "0.11"]), "0.05", None),
    }
    hr5 = {
        "L": test(fr(["-0.012", "0.008", "0.040", "0.010", "0.010"]), "0.05", "0.05"),
        "U": test(fr(["0.01", "0.02", "0.03", "0.02", "0.02"]), "0.05", "0.05"),
    }
    out["silences 3, S2"] = {
        "H-rule.L.all on three": brief(ceil3["L"]),
        "H-R.L.all on three": brief(hr3["L"]),
        "H-R.U.all on three": brief(hr3["U"]),
        "word on three": s2(hr3, ceil3),
        "H-R.L.all calls as written": calls(hr3["L"], "stays"),
        "H-R.U.all calls": calls(hr3["U"], "stays"),
        "H-rule.L.all on five": brief(ceil5["L"]),
        "H-R.L.all on five": brief(hr5["L"]),
        "H-R.U.all on five": brief(hr5["U"]),
        "word on five, as written": s2(hr5, ceil5),
    }

    # Silences, finding 4, and letter, finding 6: two d_i.
    two_a = fr(["0.05", "0.06"])
    two_b = fr(["0.03", "0.03"])
    out["two seeds, S4 R-N.L.all"] = {
        "0.05, 0.06 as written": brief(test(two_a, "0.02", "0.02")),
        "0.05, 0.06 with three or five only": brief(test(two_a, "0.02", "0.02", least=3)),
        "0.03, 0.03 as written": brief(test(two_b, "0.02", "0.02")),
    }

    # Silences, finding 5, and letter, finding 2: the row that calls and cannot be read on five.
    a3 = test(fr(["0.00", "0.03", "0.06"]), "0.02", "0.02")
    b3 = test(fr(["0.02", "0.01", "0.04"]), "0.02", "0.02")
    b5 = test(fr(["0.02", "0.01", "0.04", "0.04", "0.04"]), "0.02", "0.02")
    out["a row at 2,000 steps that calls"] = {
        "0.00, 0.03, 0.06": brief(a3),
        "calls": calls(a3, "within"),
        "0.02, 0.01, 0.04": brief(b3),
        "calls too": calls(b3, "within"),
        "with 0.04, 0.04 on seeds 3 and 4": brief(b5),
    }

    # Silences, finding 6, and letter, finding 8: X less Z with a test "stays".
    xz_s = test(fr(["-0.07", "-0.04", "-0.013"]), "0.05", "0.02")
    xz_l = test(fr(["-0.10", "-0.06", "-0.04"]), "0.05", "0.02")
    out["X-Z.L.all with a bound"] = {
        "-0.07, -0.04, -0.013": brief(xz_s),
        "not decided with 'stays'": not_decided(xz_s, "stays"),
        "not decided without 'stays'": not_decided(xz_s, None),
        "-0.10, -0.06, -0.04 (the letter's)": brief(xz_l),
        "the letter's: not decided with 'stays'": not_decided(xz_l, "stays"),
        "the letter's: not decided without 'stays' (it counts at -0.05)": not_decided(
            xz_l, None
        ),
    }

    # Silences, findings 7 and 8; letter, finding 10: the two places of "within".
    e_l = test(fr(["0.02", "0.02", "0.02"]), "0.02", "0.02")
    e_u = test(fr(["-0.019", "-0.010", "-0.001"]), "0.02", "0.02")
    pair = test(fr(["-0.02", "-0.02", "0.005"]), "0.02", "0.02")
    small = test(fr(["0.001", "0.002", "0.003"]), "0.02", "0.02")
    out["two places together, S4"] = {
        "R-N.L.all 0.02 three times": brief(e_l),
        "R-N.U.all -0.019, -0.010, -0.001": brief(e_u),
        "as written": s4(e_l, e_u),
        "within_ends alone": s4(e_l, e_u, "within_ends"),
        "within_size alone": s4(e_l, e_u, "within_size"),
        "both": s4(e_l, e_u, "within_ends_and_size"),
        "one comparison that needs both, and calls: -0.02, -0.02, 0.005": brief(pair),
        "it calls": calls(pair, "within"),
        "S4 with it and U within, as written": s4(pair, small),
        "the same, either place alone": [
            s4(pair, small, "within_ends"),
            s4(pair, small, "within_size"),
        ],
        "the same, both places": s4(pair, small, "within_ends_and_size"),
    }

    # Silences, finding 11, and letter, finding 7: the two scorers at an edge.
    out["the scorers at an edge"] = {
        "0.0200004 three times": brief(test(fr(["0.0200004"] * 3), "0.02", "0.02")),
        "0.0199996 three times": brief(test(fr(["0.0199996"] * 3), "0.02", "0.02")),
    }

    # Silences, finding 12: three arithmetics at an exact tie.
    as_floats = 0.63 - 0.61
    as_binary = F(0.63) - F(0.61)
    out["0.63 less 0.61"] = {
        "floats": repr(as_floats),
        "floats above 0.02": as_floats > 0.02,
        "exact decimals above 0.02": F("0.63") - F("0.61") > F("0.02"),
        "binary values above the decimal 0.02": as_binary > F("0.02"),
        "binary values above the binary value of 0.02": as_binary > F(0.02),
    }

    # Letter, finding 4: a pass of S4 with N above R in the other score.
    out["letter 4, S4"] = {
        "R-N.L.all 0.03 three times": brief(test(fr(["0.03"] * 3), "0.02", "0.02")),
        "R-N.U.all -0.03 three times": brief(test(fr(["-0.03"] * 3), "0.02", "0.02")),
        "word": s4(
            test(fr(["0.03"] * 3), "0.02", "0.02"), test(fr(["-0.03"] * 3), "0.02", "0.02")
        ),
    }

    # Letter, finding 14: X less Z counts and the row is not decided.
    out["letter 14, S3 in L"] = {
        "R-Z.L.all 0.04, 0.05, 0.03": brief(
            test(fr(["0.04", "0.05", "0.03"]), "0.05", "0.02")
        ),
        "X-Z.L.all 0.10, 0.09, 0.12": brief(
            test(fr(["0.10", "0.09", "0.12"]), "0.05", "0.02")
        ),
    }

    # Letter, finding 8, the rest of its example.
    out["letter 8, S3"] = {
        "R-Z.L.all 0.17, 0.16, 0.18": brief(
            test(fr(["0.17", "0.16", "0.18"]), "0.05", "0.02")
        ),
        "R-Z.U.all 0.051, 0.049, 0.050": brief(
            test(fr(["0.051", "0.049", "0.050"]), "0.05", "0.02")
        ),
        "R-Z.U.all on five, with 0.06, 0.06": brief(
            test(fr(["0.051", "0.049", "0.050", "0.06", "0.06"]), "0.05", "0.02")
        ),
    }

    Path(__file__).with_name("worked.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
