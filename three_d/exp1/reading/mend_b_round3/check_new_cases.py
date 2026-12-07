"""Hold the two cases that are new in this round against what the list says of them.

    check_new_cases.py

``reading/compare/round3/for_b.md`` says what the text asks in the two new cases: S1 and
S2 are each exactly ``{"word": null, "not_read_because": "a record has a form that the
harness does not write"}``, and the other five rows are given as they are. "All else is
the base", so the other five rows are held against those of the case ``all_pass``. The
outputs are those of ``reading/b/out``; the answers by construction are not opened.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "b" / "out"
NEW = ("best_rule_is_the_prior", "best_rule_is_an_empty_text_with_an_entry")
NOT_READ = {
    "word": None,
    "not_read_because": "a record has a form that the harness does not write",
}
OTHER_ROWS = ("S2x", "S3", "S4", "S4-K", "S5")


def main() -> int:
    base = json.loads((OUT / "all_pass.json").read_text())
    found: dict[str, Any] = {}
    for case in NEW:
        rows = json.loads((OUT / f"{case}.json").read_text())
        found[case] = {
            "rows": list(rows),
            "S1_and_S2_cannot_be_read_with_the_third_sentence": rows["S1"] == NOT_READ
            and rows["S2"] == NOT_READ,
            "the_other_five_rows_are_those_of_the_base": all(
                rows[row] == base[row] for row in OTHER_ROWS
            ),
            "words": {row: rows[row]["word"] for row in rows},
        }
    as_the_list_has_it = all(
        entry["S1_and_S2_cannot_be_read_with_the_third_sentence"]
        and entry["the_other_five_rows_are_those_of_the_base"]
        and entry["rows"] == ["S1", "S2", "S2x", "S3", "S4", "S4-K", "S5"]
        for entry in found.values()
    )
    result = {"as_the_list_has_it": as_the_list_has_it, "cases": found}
    (HERE / "check_new_cases.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
    return 0 if as_the_list_has_it else 1


if __name__ == "__main__":
    sys.exit(main())
