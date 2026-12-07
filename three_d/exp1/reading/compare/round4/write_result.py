"""Write the result of round 4 of the comparison in full (``../round4.json``) from what
the tools of this folder found. Nothing is computed here but counts of what they wrote.

    write_result.py WRITTEN        # WRITTEN: the time by the clock, read in the same step
"""

from __future__ import annotations

import hashlib
import json
import lzma
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
READING = HERE.parents[1]
RESULT = HERE.parent / "round4.json"
NEW_CASES = ("best_rule_with_a_leading_zero", "best_rule_with_a_line_end")


def held(name: str) -> Any:
    return json.loads((HERE / name).read_text())


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def of_the_faults(found: dict[str, Any]) -> dict[str, Any]:
    planted = {name: one for name, one in found.items() if one["planted"]}
    noticed = {name: one for name, one in planted.items() if one["noticed"]}

    def cases(one: dict[str, Any]) -> list[str]:
        return (
            one["cases_where_a_word_changes"] + one["cases_where_only_something_else_changes"]
        )

    return {
        "planted": len(planted),
        "not_planted": [name for name, one in found.items() if not one["planted"]],
        "noticed_by_a_made_up_case": len(noticed),
        "of_them_a_word_of_a_row_changes_in_some_case": sum(
            bool(one["cases_where_a_word_changes"]) for one in noticed.values()
        ),
        "of_them_an_answer_by_construction_notices": sum(
            bool(one["cases_where_the_answer_by_construction_notices"])
            for one in noticed.values()
        ),
        "noticed_by_the_output_and_by_no_answer": {
            name: one["kind"]
            for name, one in noticed.items()
            if not one["cases_where_the_answer_by_construction_notices"]
        },
        "not_noticed": {
            name: one["kind"] for name, one in planted.items() if not one["noticed"]
        },
        "noticed_by_no_case_that_stood_before_this_round": {
            name: {"kind": one["kind"], "cases": cases(one)}
            for name, one in noticed.items()
            if set(cases(one)) <= set(NEW_CASES)
        },
        "every_fault": {
            name: {
                "kind": one["kind"],
                "noticed": one.get("noticed"),
                "cases_where_a_word_changes": len(one.get("cases_where_a_word_changes", [])),
                "cases_where_only_something_else_changes": len(
                    one.get("cases_where_only_something_else_changes", [])
                ),
                "cases_where_the_answer_by_construction_notices": len(
                    one.get("cases_where_the_answer_by_construction_notices", [])
                ),
            }
            for name, one in found.items()
        },
    }


def main() -> int:
    written = sys.argv[1]
    baseline = held("baseline.json")
    faults = held("faults.json")
    states = held("helper_states.json")
    names = held("names.json")
    outside = held("outside.json")
    by_hand = held("by_hand.json")
    again = held("helper_again.json")
    helper_faults = held("helper_faults.json")
    as_the_harness = held("as_the_harness.json")
    form = held("check_form.json")
    text = json.loads((HERE / "texts_of_the_result.json").read_text())
    cases = baseline["cases"]
    with lzma.open(HERE / "outputs.json.xz", "rt") as handle:
        outputs = json.load(handle)
    # making B gives every answer by construction: its words are the answers' words
    words_of_b = {
        case: {
            row: (
                one["b"][row]["word"]
                if "not_read_because" not in one["b"][row]
                else "no word: " + one["b"][row]["not_read_because"]
            )
            for row in one["b"]
        }
        for case, one in outputs.items()
    }
    differ = {c: f["the_two_differ_in"] for c, f in cases.items() if f["the_two_differ_in"]}
    a_differs = {
        c: f["a_differs_from_the_answer_in"]
        for c, f in cases.items()
        if f["a_differs_from_the_answer_in"]
    }
    b_differs = {
        c: f["b_differs_from_the_answer_in"]
        for c, f in cases.items()
        if f["b_differs_from_the_answer_in"]
    }
    stood = [c for c in cases if c not in NEW_CASES]
    on_the_cases_that_stood = {
        "cases": len(stood),
        "the_two_agree": sum(c not in differ for c in stood),
        "a_gives_the_answer": sum(c not in a_differs for c in stood),
        "b_gives_the_answer": sum(c not in b_differs for c in stood),
    }
    parted_states = [state for state, one in states.items() if not one["the_two_end_alike"]]
    parted_names = [one["best_rule_of_L.all"] for one in names if one["the_two_differ_in"]]
    parted_by_hand = [what for what, one in by_hand.items() if one["the_two_differ_in"]]
    harness_cases = {c: one for c, one in as_the_harness.items() if "a" in one and c in cases}
    not_as_in_memory = {
        c: one
        for c, one in harness_cases.items()
        if any(
            one[m]["exit_code"] != 0
            or one[m]["differs_from_what_it_gives_in_memory"]
            or not one[m]["left_every_file_as_it_was"]
            or one[m]["files_it_made"]
            != ["making_a.json", "making_b.json"][: "ab".index(m) + 1]
            for m in ("a", "b")
        )
    }
    result = {
        "what": "round 4 of the comparison of the two makings of the reading of 3D-1",
        "written": written,
        "result_file": str(RESULT),
        "in_three_sentences": text["in_three_sentences"],
        "the_two_agree_on_every_record": not differ,
        "both_agree_with_the_answers_by_construction": not a_differs and not b_differs,
        "the_makings": {
            "a/read.py": sha256_of(READING / "a" / "read.py"),
            "b/read.py": sha256_of(READING / "b" / "read.py"),
            "copies": {
                "compare/round4/a/read.py": sha256_of(HERE / "a" / "read.py"),
                "compare/round4/b/read.py": sha256_of(HERE / "b" / "read.py"),
            },
            "neither_was_changed": sha256_of(READING / "a" / "read.py")
            == sha256_of(HERE / "a" / "read.py")
            == baseline["summary"]["sha256"]["a/read.py"]
            and sha256_of(READING / "b" / "read.py")
            == sha256_of(HERE / "b" / "read.py")
            == baseline["summary"]["sha256"]["b/read.py"],
        },
        "cases": {
            "summary": baseline["summary"],
            "on_the_108_cases_that_stood": on_the_cases_that_stood,
            "made_anew": text["made_anew"],
            "bundles_made": {
                "cases": len(held("bundles_made.json")),
                "texts_that_no_earlier_round_kept": [
                    c
                    for c, one in held("bundles_made.json").items()
                    if one["texts"] == "kept anew"
                ],
            },
            "the_helper": {
                "how": text["the_helper"],
                "called_anew": again,
            },
            "where_the_two_differ": differ,
            "where_a_differs_from_the_answer": a_differs,
            "where_b_differs_from_the_answer": b_differs,
            "another_order_of_keys": {
                c: f["another_order_of_keys"]
                for c, f in cases.items()
                if f["another_order_of_keys"]
            },
            "sentences_differ": {
                c: f["sentences_differ"] for c, f in cases.items() if f["sentences_differ"]
            },
            "which_is_right_where_they_differ": text["which_is_right_where_they_differ"],
            "words_of_making_b": words_of_b,
        },
        "the_form": form,
        "run_as_the_harness_runs_a_making": {
            "how": text["as_the_harness"],
            "cases_run": len(harness_cases),
            "cases_where_a_making_did_not_end_with_0_or_wrote_otherwise_than_in_memory": (
                not_as_in_memory
            ),
            "without_the_helper": as_the_harness.get("without the helper, on all_pass"),
            "cases": harness_cases,
        },
        "the_helper_in_other_states": {
            "how": text["helper_states"],
            "states": len(states),
            "states_in_which_the_two_do_not_end_alike": parted_states,
            "found": states,
        },
        "faults_planted_where_the_helper_is_loaded": {
            "how": text["helper_faults"],
            "planted": sum(one["planted"] for one in helper_faults.values()),
            "noticed": sum(bool(one.get("noticed")) for one in helper_faults.values()),
            "found": helper_faults,
        },
        "what_names_a_best_rule_word_by_word": {
            "how": text["names"],
            "words_tried": len(names),
            "words_on_which_the_two_differ": parted_names,
            "found": names,
        },
        "read_against_the_texts": text["read_against_the_texts"],
        "findings_for_a": text["findings_for_a"],
        "findings_for_b": text["findings_for_b"],
        "findings_on_the_records": text["findings_on_the_records"],
        "list_for_a": str(HERE / "for_a.md"),
        "list_for_b": str(HERE / "for_b.md"),
        "planted_faults": {
            "kinds": text["kinds_of_faults"],
            "in_a": of_the_faults(faults["a"]),
            "in_b": of_the_faults(faults["b"]),
            "the_one_that_is_not_noticed": text["the_one_that_is_not_noticed"],
            "a_fault_of_a_that_is_its_present_state": text["present_state_of_a"],
        },
        "records_added_or_changed": text["records_added_or_changed"],
        "the_records_tests": (HERE / "records_tests.log")
        .read_text()
        .strip()
        .splitlines()[-1],
        "silences_where_the_two_differ": text["silences_where_the_two_differ"],
        "silences_where_both_read_alike": text["silences_where_both_read_alike"],
        "silences_for_the_report": str(HERE / "SILENCES.md"),
        "outside_the_records": {
            "changed_at_random": {
                key: value for key, value in outside.items() if key != "where_the_two_differ"
            }
            | {"where_the_two_differ": outside["where_the_two_differ"][:10]},
            "changed_by_hand": {
                "records": len(by_hand),
                "records_on_which_the_two_differ": parted_by_hand,
            },
        },
        "for_the_coordinator": text["for_the_coordinator"],
        "not_checked": text["not_checked"],
        "refused_by_a_safeguard": text["refused_by_a_safeguard"],
        "what_the_first_attempt_of_round_2_left": text["round_2"],
        "the_chain_of_this_round": (HERE / "chain.log").read_text().strip().splitlines(),
        "files_of_this_round": text["files_of_this_round"],
    }
    RESULT.write_text(json.dumps(result, indent=1) + "\n")
    print(
        json.dumps(
            {
                "the_two_agree_on_every_record": result["the_two_agree_on_every_record"],
                "both_agree_with_the_answers_by_construction": result[
                    "both_agree_with_the_answers_by_construction"
                ],
                "on_the_108_cases_that_stood": on_the_cases_that_stood,
                "where_the_two_differ": list(differ),
                "a_differs": list(a_differs),
                "b_differs": list(b_differs),
                "neither_was_changed": result["the_makings"]["neither_was_changed"],
                "parted_states": parted_states,
                "parted_names": parted_names,
                "parted_by_hand": parted_by_hand,
                "not_as_in_memory": list(not_as_in_memory),
                "helper_faults": [
                    result["faults_planted_where_the_helper_is_loaded"]["planted"],
                    result["faults_planted_where_the_helper_is_loaded"]["noticed"],
                ],
                "outside": {k: v for k, v in outside.items() if k.startswith("trials")},
                "helper_again": {k: v for k, v in again.items() if k != "what"},
                "records_tests": result["the_records_tests"],
                "bytes": RESULT.stat().st_size,
            },
            indent=1,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
