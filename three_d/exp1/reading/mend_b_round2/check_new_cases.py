"""Hold the outputs of the thirteen new cases against the table of what their answers have.

    check_new_cases.py

The table is ``records/CHANGED_BY_A26.md``, part 6.4 (the answers themselves are not
opened). Each line below is one thing that the table says of a case, as a test on
``reading/b/out/<case>.json``. The result goes into ``check_new_cases.json``.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Callable

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "b" / "out"
NO_CUT = "test_eyes_begun.json does not stand or its cut is no number from 0 to 6"
NO_SUCH_FORM = "a record has a form that the harness does not write"
BASE = {
    "S1": "pass",
    "S2": "pass",
    "S2x": "no pass and no fail",
    "S3": "pass",
    "S4": "pass",
    "S4-K": "wiring: pass; depth: pass",
    "S5": "pass",
}
P_SAYS = "2D-P_is_not_trained_out"
Rows = dict[str, Any]


def words(rows: Rows, *names: str) -> dict[str, Any]:
    return {name: rows[name]["word"] for name in (names or tuple(rows))}


def base_but(rows: Rows, *left_out: str) -> bool:
    return all(rows[r]["word"] == w for r, w in BASE.items() if r not in left_out)


def not_read(rows: Rows, why: str, *names: str) -> bool:
    return all(rows[r] == {"word": None, "not_read_because": why} for r in names)


def against_2d_p(rows: Rows) -> list[dict[str, Any]]:
    return [
        held
        for row in ("S4-K", "S5")
        for name, held in rows[row]["comparisons"].items()
        if "2D-P" in name
    ]


CHECKS: dict[str, list[tuple[str, Callable[[Rows], bool]]]] = {
    "step_11_two_rows_at_different_steps": [
        (
            "S1 and S2 are read at 4,000 steps, S4 at 2,000",
            lambda r: [r[x]["read_at_steps"] for x in ("S1", "S2", "S4")]
            == [4000, 4000, 2000],
        ),
        (
            "S1 and S4 are not decided on three seeds and call",
            lambda r: all(
                r[x]["word_on_three_seeds"] == "not decided"
                and r[x]["seeds_3_and_4"]["called"]
                for x in ("S1", "S4")
            ),
        ),
        (
            "S1 pass on five seeds, S4 pass on five seeds, both trained",
            lambda r: all(
                r[x]["word"] == "pass"
                and r[x]["word_on_five_seeds"] == "pass"
                and r[x]["seeds_3_and_4"]["trained"]
                for x in ("S1", "S4")
            ),
        ),
        (
            "S2 has five seeds beside (pass) and did not call",
            lambda r: r["S2"]["word_on_five_seeds"] == "pass"
            and not r["S2"]["seeds_3_and_4"]["called"],
        ),
    ],
    "best_rule_without_an_entry": [
        ("S1 and S2 cannot be read", lambda r: not_read(r, NO_SUCH_FORM, "S1", "S2")),
        ("the other rows as the base", lambda r: base_but(r, "S1", "S2")),
    ],
    "best_rule_without_a_number": [
        ("S1 cannot be read", lambda r: not_read(r, NO_SUCH_FORM, "S1")),
        ("S2 passes; the other rows as the base", lambda r: base_but(r, "S1")),
    ],
    "best_rule_is_an_empty_text": [
        ("S1 and S2 cannot be read", lambda r: not_read(r, NO_SUCH_FORM, "S1", "S2")),
        ("the other rows as the base", lambda r: base_but(r, "S1", "S2")),
    ],
    "five_seeds_asked_three_d_i": [
        (
            "S4 is not decided on three seeds and on five, and does not call",
            lambda r: r["S4"]["word_on_three_seeds"] == "not decided"
            and r["S4"]["word_on_five_seeds"] == "not decided"
            and not r["S4"]["seeds_3_and_4"]["called"],
        ),
        (
            "three d_i of five seeds: no test",
            lambda r: all(
                h["n"] == 3
                and h["counts_at_plus_margin"] is False
                and h["not_decided"] is True
                and h["caught_nine_in_ten"] is None
                for name, h in r["S4"]["comparisons_on_five_seeds"].items()
            ),
        ),
        (
            "S4-K: wiring not decided, depth pass",
            lambda r: r["S4-K"]["word"] == "wiring: not decided; depth: pass",
        ),
    ],
    "cut_written_as_3.0": [("no row is read", lambda r: not_read(r, NO_CUT, *r))],
    "cut_written_as_true": [("no row is read", lambda r: not_read(r, NO_CUT, *r))],
    "2D-P_not_trained_out_without_runs_of_4000": [
        ("every word as the base", lambda r: base_but(r)),
        (
            "the differences against 2D-P have no seeds",
            lambda r: all(h["n"] == 0 and h["d"] == [] for h in against_2d_p(r)),
        ),
        (
            "no sign against 2D-P is said",
            lambda r: all(
                r[x]["extra"]["sign_against_2D-P_differs"] == [] for x in ("S4-K", "S5")
            ),
        ),
        (
            "S4-K and S5 say that 2D-P is not trained out",
            lambda r: all(P_SAYS in r[x]["sentences"] for x in ("S4-K", "S5")),
        ),
    ],
    "no_rules_json_and_H_without_twin": [
        (
            "S1 and S2 cannot be read and hold no word of the guard",
            lambda r: not_read(r, NO_SUCH_FORM, "S1", "S2"),
        ),
        ("the other rows as the base", lambda r: base_but(r, "S1", "S2")),
    ],
    "S4K_wiring_stays_in_one_form": [
        (
            "wiring not decided, depth pass, no call",
            lambda r: r["S4-K"]["word"] == "wiring: not decided; depth: pass"
            and not r["S4-K"]["seeds_3_and_4"]["called"],
        ),
    ],
    "S2x_within_in_one_score": [
        (
            "within_in is L alone, counts_in is empty",
            lambda r: r["S2x"]["extra"]["within_in"] == ["L"]
            and r["S2x"]["extra"]["counts_in"] == [],
        ),
        (
            "neither sentence of S2x is said",
            lambda r: not [s for s in r["S2x"]["sentences"] if s.startswith("S2x.")],
        ),
    ],
    "S1_fail_in_U": [
        (
            "S1 fail with fails_in U; S2 fail",
            lambda r: r["S1"]["word"] == "fail"
            and r["S1"]["extra"]["fails_in"] == ["U"]
            and r["S2"]["word"] == "fail",
        ),
        (
            "the sentence of the fail in U is said, that in L is not",
            lambda r: "S1.fail.no_more_than_a_rule_can_read_in_U" in r["S1"]["sentences"]
            and "S1.fail.no_more_than_a_rule_can_read_in_L" not in r["S1"]["sentences"],
        ),
    ],
    "S1_nothing_to_learn_in_U": [
        (
            "S1 not decided with nothing_to_learn_in U",
            lambda r: r["S1"]["word"] == "not decided"
            and r["S1"]["extra"]["nothing_to_learn_in"] == ["U"],
        ),
        (
            "S2 not decided, and U is not read: H is no ceiling",
            lambda r: r["S2"]["word"] == "not decided"
            and r["S2"]["extra"]["word_of_the_score"]["U"] == "not read: H is no ceiling",
        ),
    ],
}


def main() -> int:
    found: dict[str, Any] = {}
    for case, checks in CHECKS.items():
        rows = json.loads((OUT / f"{case}.json").read_text())
        found[case] = {"words": words(rows)}
        found[case]["held"] = {said: bool(holds(rows)) for said, holds in checks}
    (HERE / "check_new_cases.json").write_text(json.dumps(found, indent=1) + "\n")
    wrong = {c: [s for s, ok in e["held"].items() if not ok] for c, e in found.items()}
    print(json.dumps({c: w for c, w in wrong.items() if w} or "every line holds", indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
