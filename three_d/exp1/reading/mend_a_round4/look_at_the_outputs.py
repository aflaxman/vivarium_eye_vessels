"""Hold the outputs of the mended reading (``reading/a/out``) against what the list of the
fourth comparison and ``records/CHANGED_BY_A26.md``, part 8.4, say that each new case gives
by construction, and say which of the outputs that stood have other bytes now.

    look_at_the_outputs.py

It reads ``reading/a/out``, the names of ``records/cases.json`` and the digests that the
outputs had before this round (``outputs_before.sha256`` beside this file). The answers of
the cases (``records/answers``) are not opened. It writes ``outputs_held.json`` beside.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "a" / "out"
CASES = HERE.parent / "records" / "cases.json"
NO_SUCH_FORM = "a record has a form that the harness does not write"
NOT_READ = {"word": None, "not_read_because": NO_SUCH_FORM}
BASE = {
    "S1": "pass",
    "S2": "pass",
    "S2x": "no pass and no fail",
    "S3": "pass",
    "S4": "pass",
    "S4-K": "wiring: pass; depth: pass",
    "S5": "pass",
}
# the rows that each new case leaves without a word; every other row is that of the base
NEW = {
    "best_rule_with_a_leading_zero": ("S1", "S2"),
    "best_rule_with_a_line_end": ("S1",),
}


def given(case: str) -> dict[str, Any]:
    return json.loads((OUT / f"{case}.json").read_text())


def words(found: dict[str, Any]) -> dict[str, Any]:
    return {row: entry["word"] for row, entry in found.items()}


def held() -> dict[str, str]:
    """Each new case with what was held of it; an AssertionError where one does not hold."""
    base = given("all_pass")
    assert words(base) == BASE
    said = {}
    for case, not_read in NEW.items():
        found = given(case)
        assert list(found) == list(BASE)
        for row in BASE:
            if row in not_read:
                assert found[row] == NOT_READ, (case, row)
            else:
                # to the last key: the rows that are read are those of the base case
                assert found[row] == base[row], (case, row)
        keys = "two keys each" if len(not_read) > 1 else "two keys"
        said[case] = (
            f"{' and '.join(not_read)} cannot be read (the third sentence, {keys}); "
            f"the {len(BASE) - len(not_read)} other rows are those of the case all_pass, to "
            "the last key"
        )
    return said


def rules_named(found: dict[str, Any]) -> set[str]:
    """Every word of a best rule that a reading names: under ``extra.best_rule`` of S1 and
    as the second of a difference from a rule (``rule7_L.all``: the word before the line)."""
    named: set[str] = set()
    for entry in found.values():
        if entry.get("word") is None and "not_read_because" in entry:
            continue
        named.update(entry["extra"].get("best_rule", {}).values())
        for part in ("comparisons", "comparisons_on_five_seeds", "comparisons_at_2000_steps"):
            for name, one in (entry.get(part) or {}).items():
                if "-rule." in name:
                    named.add(one["second"].split("_")[0])
    return named


def main() -> int:
    cases = list(json.loads(CASES.read_text())["cases"])
    outputs = sorted(path.stem for path in OUT.glob("*.json"))
    assert outputs == sorted(cases), "the outputs are not those of the cases"
    before = {}
    for line in (HERE / "outputs_before.sha256").read_text().splitlines():
        digest, name = line.split("  ")
        before[name.removesuffix(".json")] = digest
    now = {
        case: hashlib.sha256((OUT / f"{case}.json").read_bytes()).hexdigest()
        for case in cases
    }
    listed = "".join(f"{now[case]}  {case}.json\n" for case in sorted(cases))
    found = {
        "cases": len(cases),
        "outputs": len(outputs),
        "outputs_that_stood": len(before),
        "outputs_that_stood_and_have_other_bytes_now": sorted(
            case for case in before if now.get(case) != before[case]
        ),
        "new_cases": [case for case in cases if case not in before],
        "held_of_the_new_cases": held(),
        "sha256_of_the_list_of_the_digests_of_the_outputs": hashlib.sha256(
            listed.encode()
        ).hexdigest(),
        # for place 45 of the records: which rules the readings of all cases name at all
        "words_of_a_best_rule_that_an_output_names": sorted(
            set().union(*(rules_named(given(case)) for case in cases))
        ),
        "words": {case: words(given(case)) for case in cases},
        "not_read_because": {
            case: {
                row: entry["not_read_because"]
                for row, entry in given(case).items()
                if "not_read_because" in entry
            }
            for case in cases
            if any("not_read_because" in entry for entry in given(case).values())
        },
    }
    assert found["new_cases"] == list(NEW), found["new_cases"]
    (HERE / "outputs_held.json").write_text(json.dumps(found, indent=1) + "\n")
    print(json.dumps({key: found[key] for key in list(found)[:8]}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
