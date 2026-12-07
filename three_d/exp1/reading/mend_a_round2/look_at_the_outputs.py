"""Hold the outputs of the mended reading (``reading/a/out``) against what the list of the
second comparison and ``records/CHANGED_BY_A26.md``, part 6.4, say that each new case gives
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
NOT_OUT = "2D-P_is_not_trained_out"


def given(case: str) -> dict[str, Any]:
    return json.loads((OUT / f"{case}.json").read_text())


def words(found: dict[str, Any]) -> dict[str, Any]:
    return {row: entry["word"] for row, entry in found.items()}


def not_read(because: str) -> dict[str, Any]:
    return {"word": None, "not_read_because": because}


def held() -> dict[str, str]:
    """Each new case with what was held of it; an AssertionError where one does not hold."""
    said = {}

    found = given("step_11_two_rows_at_different_steps")
    s1, s2, s4 = found["S1"], found["S2"], found["S4"]
    assert (s1["read_at_steps"], s2["read_at_steps"], s4["read_at_steps"]) == (
        4000,
        4000,
        2000,
    )
    for row in (s1, s4):
        assert row["word_on_three_seeds"] == "not decided" and row["word"] == "pass"
        assert row["seeds_3_and_4"]["called"] and row["seeds_3_and_4"]["trained"]
        assert row["word_on_five_seeds"] == "pass"
        assert all(c["n"] == 5 for c in row["comparisons_on_five_seeds"].values())
    assert s2["word"] == s2["word_on_three_seeds"] == s2["word_on_five_seeds"] == "pass"
    assert s2["seeds_3_and_4"] == {"called": False, "arms": [], "trained": False}
    said["step_11_two_rows_at_different_steps"] = (
        "S1 pass on five seeds at 4,000 steps, S4 pass on five seeds at 2,000; S2 has five "
        "seeds beside and did not call"
    )

    found = given("best_rule_without_an_entry")
    assert found["S1"] == found["S2"] == not_read(NO_SUCH_FORM)
    assert words(found) == dict(BASE, S1=None, S2=None)
    said["best_rule_without_an_entry"] = (
        "S1 and S2 cannot be read; the other rows as the base"
    )

    found = given("best_rule_without_a_number")
    assert found["S1"] == not_read(NO_SUCH_FORM)
    assert words(found) == dict(BASE, S1=None)
    said["best_rule_without_a_number"] = "S1 cannot be read; S2 pass; the others as the base"

    found = given("best_rule_is_an_empty_text")
    assert found["S1"] == found["S2"] == not_read(NO_SUCH_FORM)
    assert words(found) == dict(BASE, S1=None, S2=None)
    said["best_rule_is_an_empty_text"] = (
        "S1 and S2 cannot be read; the other rows as the base"
    )

    found = given("five_seeds_asked_three_d_i")
    s4 = found["S4"]
    assert (
        s4["word"] == s4["word_on_three_seeds"] == s4["word_on_five_seeds"] == "not decided"
    )
    assert s4["seeds_3_and_4"]["called"] is False
    on_five = s4["comparisons_on_five_seeds"]["R-N.L.all"]
    assert on_five["n"] == 3 and on_five["counts_at_plus_margin"] is False
    assert on_five["not_decided"] is True and on_five["caught_nine_in_ten"] is None
    assert found["S4-K"]["word"] == "wiring: not decided; depth: pass"
    said["five_seeds_asked_three_d_i"] = (
        "S4 not decided on three seeds and on five (three d_i of five seeds: no test, no "
        "number of what a 'no' would have caught), no call; S4-K wiring: not decided; depth: pass"
    )

    for case in ("cut_written_as_3.0", "cut_written_as_true"):
        assert given(case) == {row: not_read(NO_CUT) for row in BASE}
        said[case] = "no row is read (second sentence)"

    found = given("2D-P_not_trained_out_without_runs_of_4000")
    assert words(found) == BASE
    for row in ("S4-K", "S5"):
        against = {k: c for k, c in found[row]["comparisons"].items() if "2D-P" in k}
        assert against and all(c["n"] == 0 and c["d"] == [] for c in against.values())
        assert found[row]["extra"]["sign_against_2D-P_differs"] == []
        assert NOT_OUT in found[row]["sentences"]
    said["2D-P_not_trained_out_without_runs_of_4000"] = (
        "every word as the base; the differences against 2D-P have no seeds; no sign "
        "against 2D-P is said; S4-K and S5 say that 2D-P is not trained out"
    )

    found = given("no_rules_json_and_H_without_twin")
    assert found["S1"] == found["S2"] == not_read(NO_SUCH_FORM)
    assert words(found) == dict(BASE, S1=None, S2=None)
    said["no_rules_json_and_H_without_twin"] = (
        "S1 and S2 cannot be read and hold no word of the guard; the other rows as the base"
    )

    found = given("S4K_wiring_stays_in_one_form")
    assert found["S4-K"]["word"] == "wiring: not decided; depth: pass"
    assert found["S4-K"]["seeds_3_and_4"]["called"] is False
    said["S4K_wiring_stays_in_one_form"] = "wiring: not decided; depth: pass; no call"

    found = given("S2x_within_in_one_score")
    extra = found["S2x"]["extra"]
    assert extra["within_in"] == ["L"] and extra["counts_in"] == []
    assert not [name for name in found["S2x"]["sentences"] if name.startswith("S2x.")]
    said["S2x_within_in_one_score"] = (
        "within_in [L], counts_in []; no sentence of S2x is said"
    )

    found = given("S1_fail_in_U")
    assert found["S1"]["word"] == "fail" and found["S1"]["extra"]["fails_in"] == ["U"]
    assert found["S2"]["word"] == "fail"
    assert "S1.fail.no_more_than_a_rule_can_read_in_U" in found["S1"]["sentences"]
    said["S1_fail_in_U"] = "S1 fail with fails_in [U]; S2 fail"

    found = given("S1_nothing_to_learn_in_U")
    assert found["S1"]["word"] == "not decided"
    assert found["S1"]["extra"]["nothing_to_learn_in"] == ["U"]
    assert found["S2"]["word"] == "not decided"
    assert found["S2"]["extra"]["word_of_the_score"]["U"] == "not read: H is no ceiling"
    assert "S1.the_held_family_leaves_nothing_to_learn_in_U" in found["S1"]["sentences"]
    said["S1_nothing_to_learn_in_U"] = (
        "S1 not decided with nothing_to_learn_in [U]; S2 not decided, U not read: H is no "
        "ceiling"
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
    print(json.dumps({key: found[key] for key in list(found)[:5]}, indent=1))
    print(json.dumps(found["held_of_the_new_cases"], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
