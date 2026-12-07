"""The numbers that the unchanged maker of 3D-1 draws for a scan, worked out again here.

It reads the maker's table (families.json, read only) and nothing else: no network of an
eye, no volume, no truth, no score. It does not import or run the maker. The rule is the
one of volumes.scan_numbers: eleven uniform numbers from
numpy.random.default_rng([field, q, family number, 0]), in the order of draws.order, each
made into a number by the law and the range of the table.

First it holds itself against numbers that the fixed texts of 3D-1 give for scans of its
own fields (addendum 1, B.6; addendum 2, 6.1, 8.2 and 8.4). Then it prints the drawn
numbers of the scans that the draft of step 0 asks its checks of. No field from 444001
to 444999 is drawn.
"""

from __future__ import annotations

import json
import math
import sys
from typing import Any

import numpy as np

TABLE = (
    "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/"
    "scratchpad/three_d/exp1/volumes/families.json"
)
CLOSED = range(444001, 445000)


def scan_numbers(table: dict[str, Any], field: int, q: int, family: str) -> dict[str, Any]:
    if field in CLOSED:
        raise ValueError("A field of the range kept for test eyes is not drawn here.")
    row = table["families"][family]
    seed = [int(field), int(q), int(row["number"]), int(table["scan"]["streams"]["scan"])]
    generator = np.random.default_rng(seed)
    found: dict[str, Any] = {}
    for name in table["draws"]["order"]:
        rule, uniform = table["draws"][name], float(generator.random())
        span = rule.get("range")
        if isinstance(span, dict):
            span = span.get(family)
        if rule["law"] == "chance":
            found[name] = bool(uniform < rule["chance"])
        elif rule["law"] == "choice":
            found[name] = rule["below"] if uniform < rule["chance_of_below"] else rule["from"]
        elif span is None:
            found[name] = None
        elif rule["law"] == "uniform":
            found[name] = span[0] + (span[1] - span[0]) * uniform
        else:
            low, high = span
            found[name] = math.exp(math.log(low) + (math.log(high) - math.log(low)) * uniform)
    if found["no_fade"] or row.get("no_fade") is True:
        found["D_um"] = None
    if found["noise_anew"]:
        found["noise_r"] = 0.0
    return found


def line(field: int, q: int, family: str, n: dict[str, Any]) -> str:
    fade = "none" if n["D_um"] is None else f"{n['D_um']:7.1f}"
    return (
        f"{family:6s} field {field} q{q}: W {n['W_um']:5.1f}  G {n['G_um']:5.1f}  "
        f"m {n['m']:4.2f}  D {fade:>7s}  f {n['f']:4.2f}  r {n['noise_r']:5.3f}  "
        f"p {n['noise_p']:4.2f}"
    )


def main() -> int:
    with open(TABLE) as handle:
        table = json.load(handle)

    print("HELD AGAINST THE FIXED TEXTS OF 3D-1")
    said = {
        "random": [15.7, 7.7, 31.0, 6.2, 12.7, 5.2],
        "held": [22.1, 7.2, 11.8, 14.1, 7.3, 16.8],
    }
    ok = True
    rs = []
    for family, values in said.items():
        mine = [scan_numbers(table, 6006, q, family) for q in range(6)]
        got = [round(n["G_um"], 1) for n in mine]
        rs += [n["noise_r"] for n in mine]
        same = got == values
        ok = ok and same
        print(f"  G of eye 6006, {family}: {got}  addendum 1, B.6: {values}  same: {same}")
    print(f"  r of those twelve scans: {min(rs):.2f} to {max(rs):.2f}  (addendum 2, 8.4: 0.25 to 0.82)")
    ok = ok and round(min(rs), 2) == 0.25 and round(max(rs), 2) == 0.82
    first = {}
    for family in ("random", "held"):
        for field in range(6001, 6006):
            for q in range(6):
                if family not in first and scan_numbers(table, field, q, family)["noise_r"] == 0.0:
                    first[family] = (field, q)
    print(f"  first scan with r = 0 among 6001 to 6005: {first}  (8.4: random 6002 q1, held 6001 q1)")
    ok = ok and first == {"random": (6002, 1), "held": (6001, 1)}
    n = scan_numbers(table, 6005, 4, "random")
    print(f"  eye 6005 q4 random: G {n['G_um']:.1f}, D {n['D_um']:.1f}  (6.1: 35.7 and 16.2)")
    ok = ok and round(n["G_um"], 1) == 35.7 and round(n["D_um"], 1) == 16.2
    for field, q, r, p in ((7001, 1, 0.877, 1.325), (7006, 2, 0.882, 1.497)):
        n = scan_numbers(table, field, q, "random")
        print(f"  tube field {field} q{q} random: r {n['noise_r']:.3f}, p {n['noise_p']:.3f}  (8.2: {r}, {p})")
        ok = ok and round(n["noise_r"], 3) == r and round(n["noise_p"], 3) == p
    print(f"  ALL OF THESE AGREE: {ok}")
    if not ok:
        return 1

    print()
    print("THE 24 SCANS OF WHICH THE DRAFT ASKS C1 TO C4 (4.3): eyes 385001, 385002")
    asked = []
    for family in ("random", "held"):
        for field in (385001, 385002):
            for q in range(6):
                n = scan_numbers(table, field, q, family)
                asked.append((family, field, q, n))
                print("  " + line(field, q, family, n))
    for family in ("random", "held"):
        of = [a for a in asked if a[0] == family]
        g = [a[3]["G_um"] for a in of]
        r = [a[3]["noise_r"] for a in of]
        print(
            f"  {family}: G {min(g):.1f} to {max(g):.1f} um; above 37 um: "
            f"{sum(v > 37 for v in g)}; above 30 um: {sum(v > 30 for v in g)}; "
            f"r = 0 in {sum(v == 0 for v in r)} scans; largest r {max(r):.3f}; "
            f"r above 0.85: {sum(v > 0.85 for v in r)}"
        )

    print()
    print("THE SCANS THAT 4.3 WOULD ADD IF A FAMILY HAD NO ASKED SCAN WITH r = 0")
    for family, fields, scans in (
        ("random", range(558001, 558017), range(6)),
        ("held", range(385003, 385007), range(4)),
    ):
        found = None
        for field in fields:
            for q in scans:
                n = scan_numbers(table, field, q, family)
                if found is None and n["noise_r"] == 0.0:
                    found = (field, q, n)
        if found is None:
            print(f"  {family}: no scan with r = 0 among these fields")
        else:
            print("  first with r = 0: " + line(found[0], found[1], family, found[2]))

    print()
    print("PRINTED AND NOT ASKED (4.3): the long end of G and the top of r among them")
    for family, fields, scans in (
        ("random", range(558001, 558017), range(6)),
        ("held", range(385003, 385007), range(4)),
    ):
        rows = [(f, q, scan_numbers(table, f, q, family)) for f in fields for q in scans]
        g = [n["G_um"] for _, _, n in rows]
        r = [n["noise_r"] for _, _, n in rows]
        print(
            f"  {family}, {len(rows)} scans: G above 37 um in {sum(v > 37 for v in g)}, "
            f"largest G {max(g):.1f}; r above 0.85 in {sum(v > 0.85 for v in r)}, "
            f"largest r {max(r):.3f}; r = 0 in {sum(v == 0 for v in r)}"
        )
        for f, q, n in rows:
            if n["G_um"] > 37 or n["noise_r"] > 0.85:
                print("    " + line(f, q, family, n))
    return 0


if __name__ == "__main__":
    sys.exit(main())
