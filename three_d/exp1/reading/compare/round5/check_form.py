"""Hold what both makings gave on every case (``outputs.json.xz``) against the form that
``FORMAT.md`` asks, beyond what an answer by construction holds: the rows and their keys in
the order of 2.3, the differences of each row by name and in the order of 2.4 with the
margin and the bound of that table, the words of 2.10, and the sentences by name and in
the order of 2.9.

    check_form.py        # writes check_form.json
"""

from __future__ import annotations

import json
import lzma
import re
import sys
from typing import Any

import tools

sys.dont_write_bytecode = True
ROW_KEYS = [
    "word",
    "word_on_three_seeds",
    "word_on_five_seeds",
    "two_readings",
    "sentences",
    "cut",
    "read_at_steps",
    "trained_out",
    "seeds_3_and_4",
    "extra",
    "comparisons",
    "comparisons_on_five_seeds",
    "comparisons_at_2000_steps",
]
DIFFERENCE_KEYS = [
    "first",
    "second",
    "score",
    "margin",
    "bound",
    "n",
    "d",
    "mean",
    "sd",
    "counts_at_plus_margin",
    "counts_at_minus_margin",
    "stays_at_or_below_bound",
    "within_bound_of_0",
    "not_decided",
    "caught_nine_in_ten",
]
LUMEN = ("L.all", "U.all")
S5_SCORES = ("P.lumen", "P.large", "P.capillary", "K2", "K2.without_largest")
K2 = ("K2", "K2.without_largest")
# name -> (margin, bound), in the order of FORMAT.md, 2.4
TABLE: dict[str, dict[str, tuple[float, float | None]]] = {
    "S1": {
        **{
            f"R-rule.{n}": (0.05, 0.02)
            for n in ("L.all", "L.capillary", "U.all", "U.capillary")
        },
        **{f"H-rule.{n}": (0.05, None) for n in LUMEN},
    },
    "S2": {
        **{f"H-R.{n}": (0.05, 0.05) for n in LUMEN},
        **{f"H-rule.{n}": (0.05, None) for n in LUMEN},
    },
    "S2x": {f"R-X.{n}": (0.05, 0.02) for n in LUMEN},
    "S3": {
        **{f"{arm}-Z.{n}": (0.05, 0.02) for arm in ("R", "X") for n in LUMEN},
        **{f"Z-{arm}.e.{s}": (0.0, None) for s in ("L", "U") for arm in ("X", "R")},
    },
    "S4": {
        **{f"R-N.{n}": (0.02, 0.02) for n in LUMEN},
        **{f"R-N.{n}.eye6006": (0.02, 0.02) for n in LUMEN},
        "R-N.area_under_precision_recall.once": (0.02, 0.02),
    },
    "S4-K": {
        **{f"R-N.{k}": (0.05, 0.02) for k in K2},
        **{f"R-2D-V.{k}": (0.02, None) for k in K2},
        **{f"R-2D-P.{k}": (0.02, None) for k in K2},
    },
    "S5": {
        **{f"R-2D-V.{s}": (0.02, 0.02) for s in S5_SCORES},
        **{f"R-2D-P.{s}": (0.02, 0.02) for s in S5_SCORES},
        **{f"R.own_family-2D-P.{s}": (0.02, 0.02) for s in S5_SCORES},
    },
}
HALVES = ("pass", "fail", "not decided")
GUARD = ("not decided: not trained out", "trained out: not checked")
WORDS = {
    **{row: ("pass", "fail", "not decided") + GUARD for row in ("S1", "S2", "S4", "S5")},
    "S2x": ("no pass and no fail",) + GUARD,
    "S3": ("pass", "fail", "not decided", "not decided: X was cut") + GUARD,
    "S4-K": tuple(f"wiring: {a}; depth: {b}" for a in HALVES for b in HALVES) + GUARD,
}
NOT_READ = (
    "scores.json does not stand or holds no runs",
    "test_eyes_begun.json does not stand or its cut is no number from 0 to 6",
    "a record has a form that the harness does not write",
)


def sentences_of_the_format() -> list[str]:
    text = (tools.RECORDS / "FORMAT.md").read_text()
    part = text.split("### 2.9 The sentences")[1].split("### 2.10")[0]
    return re.findall(r"^\| `([^`]+)` \|", part, flags=re.M)


def faults_of(given: dict[str, Any], order: list[str]) -> list[str]:
    found = []
    if list(given) != list(tools.ROWS):
        found.append("the rows or their order")
    for row in tools.ROWS:
        of_row = given.get(row, {})
        if "not_read_because" in of_row:
            if list(of_row) != ["word", "not_read_because"] or of_row["word"] is not None:
                found.append(f"{row}: the two keys of a row that cannot be read")
            if of_row["not_read_because"] not in NOT_READ:
                found.append(f"{row}: the sentence of a row that cannot be read")
            continue
        if list(of_row) != ROW_KEYS:
            found.append(f"{row}: the keys of a row or their order")
            continue
        for key in ("word", "word_on_three_seeds", "word_on_five_seeds"):
            if of_row[key] not in WORDS[row] and not (
                key == "word_on_five_seeds" and of_row[key] is None
            ):
                found.append(f"{row}.{key}: no word of 2.10")
        said = of_row["sentences"]
        if [name for name in said if name not in order]:
            found.append(f"{row}: a sentence that 2.9 does not have")
        elif [order.index(name) for name in said] != sorted(order.index(n) for n in said):
            found.append(f"{row}: the sentences are not in the order of 2.9")
        if len(set(said)) != len(said):
            found.append(f"{row}: a sentence twice")
        for where in (
            "comparisons",
            "comparisons_on_five_seeds",
            "comparisons_at_2000_steps",
        ):
            held = of_row[where]
            if held is None:
                continue
            if list(held) != list(TABLE[row]):
                found.append(f"{row}.{where}: the differences or their order")
                continue
            for name, one in held.items():
                margin, bound = TABLE[row][name]
                lumen = one["score"] in LUMEN
                keys = DIFFERENCE_KEYS + (["rows", "rows_disagree_in_sign"] if lumen else [])
                if list(one) != keys:
                    found.append(f"{row}.{where}.{name}: the keys or their order")
                if one["margin"] != margin or one["bound"] != bound:
                    found.append(f"{row}.{where}.{name}: the margin or the bound of 2.4")
                if one["n"] != len(one["d"]):
                    found.append(f"{row}.{where}.{name}: n is not the number of d_i")
                if (one["bound"] is None) != (one["stays_at_or_below_bound"] is None) or (
                    one["bound"] is None
                ) != (one["within_bound_of_0"] is None):
                    found.append(f"{row}.{where}.{name}: stays or within where no bound is")
    return found


def main() -> int:
    order = sentences_of_the_format()
    with lzma.open(tools.HERE / "outputs.json.xz", "rt") as handle:
        outputs = json.load(handle)
    found: dict[str, Any] = {}
    said: set[str] = set()
    for case, both in outputs.items():
        for making, given in both.items():
            for row in tools.ROWS:
                said |= set(given[row].get("sentences", []))
            wrong = faults_of(given, order)
            if wrong:
                found[f"{case} / {making}"] = wrong
    result = {
        "what": "both makings on every case, held against the form of FORMAT.md",
        "cases": len(outputs),
        "sentences_of_the_format": len(order),
        "sentences_said_in_some_case": len(said),
        "sentences_that_no_case_says": [name for name in order if name not in said],
        "where_the_form_is_not_kept": found,
    }
    (tools.HERE / "check_form.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1)[:3000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
