"""Hold the outputs of the mended reading (``reading/a/out``) against what the list of the
third comparison and ``records/CHANGED_BY_A26.md``, part 7.4, say that each new case gives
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
BASE = {
    "S1": "pass",
    "S2": "pass",
    "S2x": "no pass and no fail",
    "S3": "pass",
    "S4": "pass",
    "S4-K": "wiring: pass; depth: pass",
    "S5": "pass",
}
NEW = ("best_rule_is_the_prior", "best_rule_is_an_empty_text_with_an_entry")


def given(case: str) -> dict[str, Any]:
    return json.loads((OUT / f"{case}.json").read_text())


def words(found: dict[str, Any]) -> dict[str, Any]:
    return {row: entry["word"] for row, entry in found.items()}


def held() -> dict[str, str]:
    """Each new case with what was held of it; an AssertionError where one does not hold."""
    base = given("all_pass")
    assert words(base) == BASE
    said = {}
    for case in NEW:
        found = given(case)
        assert list(found) == list(BASE)
        for row in ("S1", "S2"):
            assert found[row] == {"word": None, "not_read_because": NO_SUCH_FORM}, (case, row)
        assert words(found) == dict(BASE, S1=None, S2=None), case
        # the rows that read no best rule are those of the base case, to the last key
        assert all(found[row] == base[row] for row in BASE if row not in ("S1", "S2")), case
        said[case] = (
            "S1 and S2 cannot be read (the third sentence, two keys each); the five other "
            "rows are those of the case all_pass, to the last key"
        )
    return said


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
        "stood_before": len(before),
        "of_those_with_other_bytes_now": sorted(c for c in before if now[c] != before[c]),
        "new": [case for case in cases if case not in before],
        "held_of_the_new_cases": held(),
        "words": {case: words(given(case)) for case in cases},
        "sha256_of_the_list_of_their_digests": hashlib.sha256(listed.encode()).hexdigest(),
    }
    (HERE / "outputs_held.json").write_text(json.dumps(found, indent=1) + "\n")
    print(json.dumps({key: found[key] for key in list(found)[:6]}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
