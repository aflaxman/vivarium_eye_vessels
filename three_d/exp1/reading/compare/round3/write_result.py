"""Write the result of round 3 of the comparison in full (``../round3.json``), from what
the runs of this folder left: baseline.json, faults.json, as_the_harness.json,
helper_states.json, by_hand.json, outside.json, check_form.json, the logs.

    write_result.py WRITTEN        # WRITTEN: the time by the clock, read in the same step
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import tools

sys.dont_write_bytecode = True
HERE = tools.HERE
READING = HERE.parents[1]
RESULT = HERE.parent / "round3.json"
NEW_CASES = {
    "best_rule_is_the_prior": (
        "what names a best rule (records/SILENCES.md, place 42; not decided by A26): "
        "rules/rules.json names 'prior' as the best rule of L.all, and scores.json holds "
        "the entry prior_L.all as the harness writes it (L.all 0.15): S1 and S2 cannot be "
        "read; the two makings differ here (A gives the answer, B gives 'pass' for both)"
    ),
    "best_rule_is_an_empty_text_with_an_entry": (
        "A26 (21 (b)), and for a planted fault that no case noticed (an empty text taken "
        "for the name of a best rule): the best rule of L.all is written '' and an entry "
        "_L.all stands under rules -> main with the numbers of rule7_L.all: S1 and S2 "
        "cannot be read; both makings give the answer"
    ),
}


def loaded(name: str) -> Any:
    return json.loads((HERE / name).read_text())


def faults_of(making: str, found: dict[str, Any]) -> dict[str, Any]:
    held = found[making]
    planted = [name for name, one in held.items() if one.get("planted")]
    noticed = [name for name in planted if held[name]["noticed"]]

    def cases_of(name: str) -> set[str]:
        one = held[name]
        return set(
            one["cases_where_a_word_changes"] + one["cases_where_only_something_else_changes"]
        )

    by_the_answer = [
        name
        for name in noticed
        if held[name]["cases_where_the_answer_by_construction_notices"]
    ]
    return {
        "planted": len(planted),
        "not_planted": [name for name in held if not held[name].get("planted")],
        "noticed_by_a_made_up_case": len(noticed),
        "of_them_a_word_of_a_row_changes_in_some_case": sum(
            bool(held[name]["cases_where_a_word_changes"]) for name in noticed
        ),
        "of_them_an_answer_by_construction_notices": len(by_the_answer),
        "noticed_by_the_output_and_by_no_answer": {
            name: held[name]["kind"] for name in noticed if name not in by_the_answer
        },
        "not_noticed": {
            name: held[name]["kind"] for name in planted if not held[name]["noticed"]
        },
        "noticed_by_no_case_that_stood_before_this_round": {
            name: {"kind": held[name]["kind"], "noticed_by": sorted(cases_of(name))}
            for name in noticed
            if cases_of(name) <= set(NEW_CASES)
        },
        "every_fault": {
            name: {
                "kind": one["kind"],
                "noticed": one.get("noticed"),
                "cases_where_a_word_changes": len(one.get("cases_where_a_word_changes", [])),
                "cases_where_only_something_else_changes": len(
                    one.get("cases_where_only_something_else_changes", [])
                ),
                "cases_where_an_answer_notices": len(
                    one.get("cases_where_the_answer_by_construction_notices", [])
                ),
            }
            for name, one in held.items()
        },
    }


def main() -> int:
    written = sys.argv[1]
    baseline = loaded("baseline.json")
    found = loaded("faults.json")
    harness = loaded("as_the_harness.json")
    states = loaded("helper_states.json")
    by_hand = loaded("by_hand.json")
    outside = loaded("outside.json")
    form = loaded("check_form.json")
    again = loaded("helper_again.json")
    tests = (HERE / "records_tests.log").read_text().strip().splitlines()[-1]
    rest = (HERE / "rest.log").read_text().strip().splitlines()
    differ = {
        case: one["the_two_differ_in"][:12]
        for case, one in baseline["cases"].items()
        if one["the_two_differ_in"]
    }
    for_a = [
        {
            "point": 1,
            "what": (
                "a file in the helper's place that does not give the function: the making "
                "goes on, or ends with exit code 0"
            ),
            "sentence": (
                "A26, point 19 (d): 'A HELPER THAT CANNOT BE LOADED "
                "(protocol/power_of_the_rule.py): the making ends with an error (an exit "
                "code that is not 0) and writes no reading.' A26, point 21 (c): 'A MAKING "
                "THAT CANNOT LOAD THE HELPER ends with an error whatever the records hold "
                "(FORMAT 2.1 as the comparison wrote it): the helper is loaded before a row "
                "is read, also where no difference would need a number of it and where no "
                "row can be read.' Protocol, section 5: 'protocol/power_of_the_rule.py, "
                "function caught_nine_in_ten(spread, margin, n)'. Addendum 2, section 4, "
                "point 4: 'Where section 5 is silent and the two makers read it "
                "differently, both take the harder reading'."
            ),
            "case": (
                "no made-up record shows it (A26, point 21): each making run as the "
                "harness runs one, from a place where another file stands for the helper, "
                "on all_pass (helper_states.py, helper_states.json)"
            ),
            "a_gives": {
                "caught_nine_in_ten is no function": states[
                    "caught_nine_in_ten is no function"
                ]["a"],
                "it ends the process with exit code 0 while it is loaded": states[
                    "it ends the process with exit code 0 while it is loaded"
                ]["a"],
            },
            "the_text_asks": (
                "an exit code that is not 0 and no file of --out in both states; the other "
                "making ends with exit code 1 and writes none in both"
            ),
        },
        {
            "point": 2,
            "what": (
                "its SILENCES.md and its tests follow: the head names twenty points of A26 "
                "(there are 21); part 2 names forty-one places of the records (there are "
                "43; place 42 is its B7, place 43 is point 1); B3 and place 38 do not say "
                "what 'cannot be loaded' covers; a test for each state of point 1"
            ),
            "sentence": "A26, point 21; records/SILENCES.md, places 42 and 43",
        },
    ]
    for_b = [
        {
            "point": 1,
            "what": (
                "a word that is no rule's (the prior by sample) is taken for a best rule "
                "where the scores hold an entry under its key; the rows cannot be read"
            ),
            "sentence": (
                "Protocol, 4.4: 'The best rule for each number is the one with the highest "
                "score on eye 6006.' Addendum 1, A.13: 'Beside the rules stands a floor "
                "that reads no volume: the prior by sample.' Addendum 2, section 4, point "
                "4: 'Where section 5 is silent and the two makers read it differently, both "
                "take the harder reading (the tie rule of the head) before the digests are "
                "written, and the report lists every such place.' FORMAT.md, 1.3 and 2.11, "
                "as they stand now; records/SILENCES.md, place 42. Not decided by A26."
            ),
            "case": "best_rule_is_the_prior",
            "b_gives": (
                "S1 'pass' (R-rule.L.all with second 'prior_L.all' and d [0.47, 0.48, "
                "0.49]; the sentence S1.pass.a_signal_volume_may_be_written_if_S2_passes_"
                "and_the_checks_hold) and S2 'pass' (H-rule.L.all with second 'prior_L.all' "
                "and d [0.49, 0.51, 0.51]; S2.pass.a_volume_with_random_physics_may_be_"
                "written)"
            ),
            "the_text_asks": (
                "S1 and S2 are each exactly {word: null, not_read_because: 'a record has a "
                "form that the harness does not write'}; the other making gives that"
            ),
        },
        {
            "point": 2,
            "what": (
                "its SILENCES.md and its tests follow: part B, place 17, lists what names "
                "no best rule without a word that is no rule's; the head names twenty "
                "points of A26 and 41 places of the records (21 and 43); a test for the "
                "case of point 1"
            ),
            "sentence": "A26, point 21; records/SILENCES.md, places 42 and 43",
        },
    ]
    on_the_records = [
        (
            "No case had a best rule that is named by a word which is no rule's and has an "
            "entry in the scores all the same ('prior', whose entries the harness writes "
            "beside the rules). The two makings part there, and no place of the records' "
            "silences spoke of it. Added: the case best_rule_is_the_prior with its answer "
            "(the harder reading: S1 and S2 cannot be read), place 42 of SILENCES.md, and "
            "the sentences of FORMAT.md, 1.3 and 2.11, that say what names a best rule."
        ),
        (
            "Point 21 of A26 (16:38 UTC) was not in the records. Its (b), 'an empty text as "
            "a best rule names no rule', stood in no sentence of FORMAT.md, and the case "
            "best_rule_is_an_empty_text cannot tell it from point 19 (a), because no entry "
            "stands under the key '_L.all' there: a planted fault (an empty text taken for "
            "the name of a best rule) was noticed by no case. Added: the sentence in "
            "FORMAT.md, 1.3 and 2.11; a way for a case to plant an entry beside the rules "
            "(make_records.py, rules_beside); the case "
            "best_rule_is_an_empty_text_with_an_entry with its answer. Points 21 (a), (c) "
            "and (d) change no word of the records."
        ),
    ]
    result = {
        "what": "round 3 of the comparison of the two makings of the reading of 3D-1",
        "written": written,
        "result_file": str(RESULT),
        "in_three_sentences": (
            "On the 106 made-up cases that the records held, each made anew, the two "
            "makings agree in every name and both give every answer by construction, and "
            "both now do what points 19 (a), 19 (d) and 21 of A26 ask where the file of the "
            "helper is missing or a best rule has no score. They are not done: making B "
            "takes the word 'prior' for a best rule where the scores hold its entry and "
            "gives 'pass' for S1 and S2 against a floor that reads no volume (the harder "
            "reading, which making A takes, is a row that cannot be read; a new case shows "
            "it), and making A writes a reading with exit code 0 where the helper's name is "
            "no function and ends with exit code 0 where the helper's file ends the process "
            "(A26, 19 (d) and 21 (c), ask an error and no reading). Neither can arise on a "
            "record that the queue writes or under the harness; 81 of 82 faults planted in "
            "A and 80 of 81 in B are noticed by a case, the one left in each cannot change "
            "any output, and the records now hold 108 cases and 43 silences."
        ),
        "the_two_agree_on_every_record": not differ,
        "both_agree_with_the_answers_by_construction": (
            baseline["summary"]["a_gives_the_answer"] == baseline["summary"]["cases"]
            and baseline["summary"]["b_gives_the_answer"] == baseline["summary"]["cases"]
        ),
        "the_makings": {
            "a/read.py": baseline["summary"]["sha256"]["a/read.py"],
            "b/read.py": baseline["summary"]["sha256"]["b/read.py"],
            "copies": "compare/round3/a/read.py and compare/round3/b/read.py, the same bytes",
            "neither_was_changed": True,
        },
        "cases": {
            "summary": baseline["summary"],
            "made_anew": (
                "every case of cases.json was made anew by records/make_records.py in this "
                "round (bundles_made.json has the digest that it printed for each: all 108 "
                "are the digests of records/digests_of_the_cases.json). The texts of the "
                "106 cases that stood are the same as those that round 2 kept, so they are "
                "read from compare/round2/bundles and not kept twice; the two new ones lie "
                "in compare/round3/bundles"
            ),
            "the_helper": (
                "in the run on all 108 cases in memory the 61 distinct (spread, margin, n) "
                "that the two makings ask for were taken from what the frozen helper gave in "
                "rounds 1 and 2; in this round the helper was called anew for all 61, as it "
                "stands, and gave the same number each time (helper_again.json: "
                + str(again["the_same_number"])
                + " of "
                + str(again["asked_on_the_cases"])
                + " the same, "
                + str(again["seconds"])
                + " s). As the harness runs a making the helper was called for real too"
            ),
            "where_the_two_differ": differ,
            "where_a_differs_from_the_answer": {
                case: one["a_differs_from_the_answer_in"]
                for case, one in baseline["cases"].items()
                if one["a_differs_from_the_answer_in"]
            },
            "where_b_differs_from_the_answer": {
                case: one["b_differs_from_the_answer_in"]
                for case, one in baseline["cases"].items()
                if one["b_differs_from_the_answer_in"]
            },
            "another_order_of_keys": {
                case: one["another_order_of_keys"]
                for case, one in baseline["cases"].items()
                if one["another_order_of_keys"]
            },
            "which_is_right_where_they_differ": (
                "best_rule_is_the_prior: A and the answer agree, B differs. The answer is "
                "the harder reading by the tie rule of addendum 2 (its head; section 4, "
                "point 4): the best rule of a number is one of the seven rules (protocol, "
                "4.4), the prior by sample stands beside the rules (addendum 1, A.13), and "
                "by B's reading a pass of S1 and of S2 is earned against a floor that reads "
                "no volume. A26 does not decide it; the coordinator confirms or turns it."
            ),
            "words_of_making_a": {
                case: one["words_a"] for case, one in baseline["cases"].items()
            },
        },
        "the_form": form,
        "run_as_the_harness_runs_a_making": {
            "how": (
                "as_the_harness.py: a process of its own, started in the folder of the "
                "file, nice 15, two threads, the frozen helper called for real, on a runs "
                "directory made anew"
            ),
            "cases": harness,
        },
        "the_helper_in_other_states": {
            "how": (
                "helper_states.py: each making copied to a place where another file stands "
                "at ../../protocol/power_of_the_rule.py, run on all_pass as the harness "
                "runs a making; the frozen helper was not touched"
            ),
            "found": states,
        },
        "read_against_the_texts": [
            "Both makings were read whole (a/read.py 1,467 lines, b/read.py 1,419 lines) "
            "against section 5 of the protocol (the three words, the margins, seeds 3 and "
            "4, what a 'no' is worth, the three guards, the table and what follows it), "
            "3.6, 4.4, the queue and the cuts of section 6, 12.7 and the sentences on "
            "'trained out' of 4.2; addendum 1, A.9, A.10, A.15, section C, E.4 and E.6; "
            "addendum 2, the head (the tie rule), 1.5, 2, 3, 4 and 6.3 and the rows of its "
            "section 9 that speak of the reading; and A26 whole, its 21 points.",
            "The three words: 'counts' asks every d_i above 0, the mean above m and the "
            "mean above twice the standard deviation, strictly, in both; 'stays' and the "
            "size of 'within' are loose (at or below) in both; 'between -b and +b' is read "
            "without the ends and the size as the size of the mean plus twice the standard "
            "deviation, with the other readings under two_readings. The standard deviation "
            "has n - 1 in both. Every test is decided on exact fractions.",
            "Seeds 3 and 4: called where the row (or a half of S4-K) is 'not decided' on "
            "three seeds and a difference of its own that calls is not decided with 4 * "
            "variance above the square of its margin; for all arms of the row (addendum 2, "
            "section 4, point 4); none for S2x, the rate e, 2D-P beside, a score of S2 "
            "without a ceiling, after a cut of an arm, under the guard, or where the row "
            "fails by the other reading of a place; five seeds only from runs of step 11 "
            "at the steps of the row; no third round; a word decided on three seeds "
            "stands. The same in both.",
            "The table, cell by cell: S1 (all four at +0.05; the fail in the row 'all' of "
            "L or of U with H counting there), S2 (both stay at or below 0.05 with a "
            "ceiling in both; either counts), S2x (either counts; both within), S3 (A.9: "
            "both in that one score; the fail without X; X cut; the rate e on the L marks "
            "in every case and on the U marks where the pass was earned in U, at +0), S4 "
            "(either at +0.02; both within 0.02), S4-K (both forms in every test; depth "
            "against 2D-V), S5 (at least one of the four, K2 in both forms; every one of "
            "the four stays). The same in both, and as the texts have it.",
            "The guards, the cuts and 'trained out': as FORMAT 2.5 and A26 (13), (14), "
            "(18), (20) have them, in both.",
            "The sentences: both name the 55 sentences of FORMAT 2.9 in its order; every "
            "one is said in some case (check_form.json).",
            "What a making does that no sentence asks: for A, point 1 of its list (two "
            "states of the helper). For B, point 1 of its list (a word that is no rule's "
            "as a best rule). Nothing else was found.",
        ],
        "findings_for_a": for_a,
        "findings_for_b": for_b,
        "findings_on_the_records": on_the_records,
        "list_for_a": str(HERE / "for_a.md"),
        "list_for_b": str(HERE / "for_b.md"),
        "planted_faults": {
            "kinds": (
                "the 72 of round 2 (comparisons turned loose or strict; 'either' for 'both' "
                "and the reverse; each guard left out; margins and bounds of the "
                "neighbouring row; n for n - 1; once for twice the standard deviation; a "
                "fail read off the mean without its spread; the wrong scorer; the rate e "
                "not read; seeds called on a wrong condition; a cut arm given a word; the "
                "capillary row not read; the ties turned to 'fail'; the points of A26), one "
                "of them written anew because a maker had changed its text, and ten more in "
                "A and nine in B for what the mends of round 2 wrote (A26, 19 (a), 21 (a), "
                "21 (b)), a word that is no rule's as a best rule, the size of a difference "
                "for the difference, the bound of S2x, the capillary row of U, the first "
                "side read from one seed"
            ),
            "in_a": faults_of("a", found),
            "in_b": faults_of("b", found),
            "the_one_that_is_not_noticed": (
                "a02 and b02, 'a d_i of exactly 0 counts': it cannot change any output "
                "(compare/round3/SILENCES.md, part 4) and is no fault"
            ),
            "a_fault_of_b_that_is_its_present_state": (
                "'a word that is no rule's is taken for a best rule' was planted in A "
                "(a75) and is noticed by the new case best_rule_is_the_prior; in B it "
                "cannot be planted, because B does so as it stands (its point 1)"
            ),
        },
        "records_added_or_changed": {
            "added_cases": NEW_CASES,
            "changed_files": {
                "records/FORMAT.md": (
                    "the head; 1.3 and 2.11 (what names a best rule); 2.1 (what a helper "
                    "that cannot be loaded covers)"
                ),
                "records/SILENCES.md": "places 42 and 43 and one sentence of the head",
                "records/CHANGED_BY_A26.md": "a part 7 of its own",
                "records/make_records.py": (
                    "a case can plant rules_beside; the 106 cases that stood have the "
                    "digests they had (every case was made anew for its digest)"
                ),
                "records/write_cases.py, cases.json, digests_of_the_cases.json": (
                    "two cases after the 106"
                ),
                "records/answers/work.py, WORKED.md, <case>.json": (
                    "two answers with their reasons; every answer that stood has the bytes "
                    "it had"
                ),
                "records/test_records.py": (
                    "26 tests as before; two of them hold the new records, the new "
                    "sentences of FORMAT.md and places 1 to 43"
                ),
            },
            "kept": (
                "the files that changed, as they stood: compare/round3/"
                "records_as_they_stood.tar.xz; the digests of all 117 files as they stood: "
                "compare/round3/records_as_they_stood.sha256"
            ),
            "the_records_tests": tests,
        },
        "silences_where_the_two_differ": [
            (
                "What names a best rule (records' place 42, new; A's B7; B's part B, place "
                "17). A: a word that is no rule's names none, and S1 and S2 cannot be read. "
                "B: a text that is not empty is a name where the scores hold an entry under "
                "its key ('prior'): S1 and S2 are read against the prior by sample and pass "
                "in the case best_rule_is_the_prior. Harder: A's: by B's a pass of S1 and "
                "of S2 is earned against a floor that reads no volume. A26 does not decide "
                "it; by addendum 2, section 4, point 4, both take the harder reading."
            ),
            (
                "What 'a helper that cannot be loaded' covers (records' place 38; A's B3; "
                "B's A 35 and B 19). Both end with exit code 1 and write nothing where the "
                "file is not there, is no Python, ends in an error while it is loaded or "
                "has no name caught_nine_in_ten. Where that name is no function, A goes on "
                "(exit code 0, S1 with its word, six rows 'a record has a form that the "
                "harness does not write') and B ends with exit code 1 and writes none. "
                "Harder: B's: no word of a row comes from a reading made without the "
                "helper. Where the file ends the process with exit code 0 while it is "
                "loaded, A ends with 0 and B with 1, both without a reading: the tie rule "
                "does not choose, and the letter of A26, 19 (d), asks an exit code that is "
                "not 0. A26 decided the rule (19 (d), 21 (c)), not which states it covers."
            ),
        ],
        "silences_where_both_read_alike": (
            "compare/round3/SILENCES.md, parts 2 and 3: no place was found in this round "
            "where both take the same reading and it is not the harder one. Place 35 (a "
            "best rule without a score) is read the harder way by both now. An error of "
            "the helper in a call is an error of the row in both (not decided by A26; the "
            "tie rule does not choose)."
        ),
        "silences_for_the_report": str(HERE / "SILENCES.md"),
        "outside_the_records": {
            "changed_at_random": {
                key: outside[key]
                for key in ("what", "trials", "trials_in_which_the_two_differ", "seconds")
            },
            "changed_by_hand": by_hand,
        },
        "for_the_coordinator": [
            (
                "NOT DONE. A fourth round is needed. B: what names a best rule (the case "
                "best_rule_is_the_prior: 'pass' for S1 and S2 where the harder reading is "
                "a row that cannot be read). A: two states of the helper (its name is no "
                "function: exit code 0 and a reading; its file ends the process with exit "
                "code 0 while it is loaded: exit code 0). Neither can arise on a record "
                "that the queue writes or under the harness. On the 106 cases that stood "
                "the two agree in every name and give every answer."
            ),
            (
                "A CHOICE OF MINE TO CONFIRM OR TURN (records' SILENCES 42; FORMAT 1.3 and "
                "2.11; the case best_rule_is_the_prior): a word that is no rule's names no "
                "best rule, also where scores.json holds an entry under its key, so the "
                "rows that read that number cannot be read. Taken by the tie rule and "
                "addendum 2, section 4, point 4; A26 does not speak of it. If it is "
                "turned, A changes (one line, by its maker's word), the answer of the case "
                "becomes 'pass' for S1 and S2, and the sentences of FORMAT 1.3 and 2.11 "
                "go."
            ),
            (
                "A CHOICE OF MINE TO CONFIRM OR TURN: 'a helper that cannot be loaded' "
                "(A26, 19 (d) and 21 (c)) is read to cover a file whose "
                "caught_nine_in_ten is no function and a file that ends the process while "
                "it is loaded: an exit code that is not 0 and no reading. It stands in the "
                "records as place 43 of SILENCES.md and in FORMAT.md, 2.1, marked as not "
                "decided by A26; no made-up record can show it. If point 19 (d) is "
                "meant for a file that cannot be read alone, A has nothing to change and "
                "the two makings stay apart in these two states, which the harness cannot "
                "reach."
            ),
            (
                "THE RECORDS CHANGED IN THIS ROUND: 108 cases (106 and two), FORMAT.md "
                "(head, 1.3, 2.1, 2.11), SILENCES.md (43 places), make_records.py (rules_beside), "
                "the answers, the test (" + tests + "), CHANGED_BY_A26.md (part 7). The "
                "digests of the records for harness/reading.sha256 are to be taken after "
                "the last change. What stood before is kept in compare/round3."
            ),
            (
                "POINT 21 OF A26 IN THE MAKINGS: (a) both read point 19 (a) row by row "
                "(best_rule_without_a_number: S1 cannot be read, S2 'pass'); (b) both take "
                "an empty text for no name, now held by a case that tells it from 19 (a); "
                "(c) both load the helper before a row is read and end with exit code 1 "
                "where its file is not there, on all_pass, where S1 needs no number of it; "
                "(d) no sentences were added to the answers."
            ),
            (
                "FOR THE REPORT: where the helper fails in a call after it was loaded, "
                "both makings give the row no word with 'a record has a form that the "
                "harness does not write' (the letter of FORMAT 2.11), though the record is "
                "as the harness writes it. No text decides it and the frozen helper cannot "
                "do it but where the machine fails. Where the function ends the process in "
                "a call, both end with the exit code that it gave and write nothing; "
                "print_scores.run_making refuses a making that wrote no file."
            ),
            (
                "THE SIZE OF reading/: about 28.3 MB of the 30 MB that the run allows. The "
                "bundles of the 106 cases that stood are read from compare/round2/bundles "
                "(the same texts as made anew in this round) and not kept twice. A round 4 "
                "has about 1.5 MB."
            ),
            (
                "The comparison of round 4 can keep compare/round3/tools.py, faults.py (82 "
                "and 81 faults, as texts to replace: a fault whose text a maker changes "
                "has to be written anew), helper_states.py, by_hand.py, outside.py, "
                "as_the_harness.py, check_form.py and run_rest.sh. tools.read_by sets "
                "making B's helper by the name _HELPER; if its maker renames that, the "
                "tool follows."
            ),
        ],
        "not_checked": [
            (
                "As the harness runs a making, the copies were run on 28 of the 108 "
                "cases (both new ones among them), once from a place without the helper "
                "and in eleven states of another file in the helper's place; on all 108 "
                "they were run in memory, from the same copies."
            ),
            (
                "Whether a sentence applies is in no answer (A26, 21 (d)): held by reading "
                "both makings against FORMAT 2.9, by the two agreeing on every case but "
                "one, and by check_form.py for names and order."
            ),
            (
                "The makers' own tests (a/test_read.py, b/test_read.py) were not run by "
                "this round."
            ),
            (
                "print_scores.py, places.reading_refusal and the queue were not run or "
                "touched; of print_scores.py the function run_making was read. "
                "harness/reading.sha256 was not written."
            ),
            (
                "Outside the records the two makings were held against each other only, "
                "with one cheap number in the place of the helper; no answer by "
                "construction stands for those records."
            ),
            (
                "Not read again in this round: the amendments A15 to A25 of COORDINATOR.md "
                "and harness/DEPARTURES.md, points 56 to 79 (the rounds before read them; "
                "nothing that this round found rests on them). Read: protocol 3.6, 4.4, "
                "section 5 whole, the queue and the cuts of section 6, 12.7 and the "
                "sentences on 'trained out' of 4.2; addendum 1, A.9, A.10, A.15, section C, "
                "E.4 and E.6; addendum 2, the head, 1.5, 2, 3, 4 and 6.3 and four rows of "
                "its section 9; A26 whole; harness/README.md, section 9, the paragraph for "
                "the makers. Of b/SILENCES.md the heads of all places were read and, in "
                "full, the places that bear on this round (A 34, A 35, B 9 to B 11, B 16 "
                "to B 21, part C); a/SILENCES.md whole."
            ),
            (
                "How long a making runs on real spreads: on the made-up cases a run as the "
                "harness takes 0.2 to about 30 seconds. The helper is slow at a large "
                "spread (b/SILENCES.md, part C, place 3, has 111 seconds for one call at a "
                "spread of 0.44 with five seeds), it is called once for each distinct "
                "(spread, margin, n), and a making has an hour under the harness."
            ),
            (
                "mypy was not run; the type hints of what this round wrote were not "
                "checked by a tool. black -l 94 was run on every Python file that this "
                "round wrote or changed."
            ),
        ],
        "refused_by_a_safeguard": (
            "Nothing was refused by a tool or a safeguard. Said here because the rules of "
            "the run name it: one background command of this round was reported as ended "
            "with exit code 1; that was the last line of my own shell text (a tail of a log "
            "that did not exist yet), not a refusal, and the runs inside it ended with exit "
            "code 0, as their logs show. And once I waited in the foreground with a loop "
            "for a run that had ended two seconds before, where the rules ask for a "
            "monitor; nothing else was done in that time."
        ),
        "stopped_by_this_round": [],
        "the_chain_of_this_round": rest,
        "files_of_this_round": {
            "the lists": ["for_a.md", "for_b.md"],
            "the silences for the report": "SILENCES.md",
            "what was found": [
                "baseline.json",
                "outputs.json.xz",
                "faults.json",
                "as_the_harness.json",
                "helper_states.json",
                "by_hand.json",
                "outside.json",
                "check_form.json",
                "helper_again.json",
                "records_tests.log",
                "rest.log",
            ],
            "the tools": [
                "tools.py",
                "make_bundles.py",
                "run_all.py",
                "faults.py",
                "as_the_harness.py",
                "helper_states.py",
                "by_hand.py",
                "helper_again.py",
                "outside.py",
                "check_form.py",
                "run_rest.sh",
                "write_result.py",
            ],
            "the records as they stood": [
                "records_as_they_stood.tar.xz",
                "records_as_they_stood.sha256",
            ],
        },
    }
    RESULT.write_text(json.dumps(result, indent=1) + "\n")
    print(
        json.dumps(
            {
                key: result[key]
                for key in (
                    "written",
                    "the_two_agree_on_every_record",
                    "both_agree_with_the_answers_by_construction",
                )
            }
        ),
        len(RESULT.read_text()),
        "bytes",
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
