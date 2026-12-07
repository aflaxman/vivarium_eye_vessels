"""Hold the two cases that are new in this round against what the list says of them.

    check_new_cases.py

``reading/compare/round4/for_b.md`` says what the two new cases hold: in
``best_rule_with_a_leading_zero`` S1 and S2 cannot be read; in ``best_rule_with_a_line_end``
S1 cannot be read and S2 is read. ``records/CHANGED_BY_A26.md``, 8.4, says that the other
rows are those of the base, so they are held against the rows of the case ``all_pass``.
The outputs are those of ``reading/b/out``; the answers by construction are not opened.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "b" / "out"
NOT_READ = {
    "word": None,
    "not_read_because": "a record has a form that the harness does not write",
}
ROWS = ("S1", "S2", "S2x", "S3", "S4", "S4-K", "S5")
# For each new case the rows that cannot be read; every other row is that of the base.
NEW = {
    "best_rule_with_a_leading_zero": ("S1", "S2"),
    "best_rule_with_a_line_end": ("S1",),
}


def main() -> int:
    base = json.loads((OUT / "all_pass.json").read_text())
    found: dict[str, Any] = {}
    for case, not_read in NEW.items():
        rows = json.loads((OUT / f"{case}.json").read_text())
        found[case] = {
            "rows": list(rows),
            "rows_that_cannot_be_read": [row for row in rows if rows[row] == NOT_READ],
            "the_other_rows_are_those_of_the_base": all(
                rows[row] == base[row] for row in ROWS if row not in not_read
            ),
            "words": {row: rows[row]["word"] for row in rows},
        }
    as_the_list_has_it = all(
        entry["rows"] == list(ROWS)
        and entry["rows_that_cannot_be_read"] == list(NEW[case])
        and entry["the_other_rows_are_those_of_the_base"]
        for case, entry in found.items()
    )
    result = {"as_the_list_has_it": as_the_list_has_it, "cases": found}
    (HERE / "check_new_cases.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
    return 0 if as_the_list_has_it else 1


if __name__ == "__main__":
    sys.exit(main())
