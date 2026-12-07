"""Write the result of round 2 of the comparison in full (``reading/compare/round2.json``)
from what the runs of this folder left: ``baseline.json``, ``faults.json``,
``outside.json``, ``as_the_harness.json``, ``check_form.json``.

    write_result.py WRITTEN     # WRITTEN: the time by the clock, read in the same step
"""

from __future__ import annotations

import json
import sys
from typing import Any

import faults
import tools

sys.dont_write_bytecode = True
READING = tools.EXPERIMENT / "reading"
RESULT = READING / "compare" / "round2.json"
HELD_BEFORE = 93
BOTH = "A and B: as the text"


def held(name: str) -> Any:
    return json.loads((tools.HERE / name).read_text())


def of_the_faults(
    making: str, listed: list[faults.Fault], first: list[str]
) -> dict[str, Any]:
    found = held("faults.json")[making]
    noticed = {name: one for name, one in found.items() if one.get("noticed")}
    by_a_new_case_alone = {}
    for name, one in noticed.items():
        cases = (
            one["cases_where_a_word_changes"] + one["cases_where_only_something_else_changes"]
        )
        if not [case for case in cases if case in first]:
            by_a_new_case_alone[name] = {"kind": one["kind"], "noticed_by": cases}
    return {
        "planted": sum(one["planted"] for one in found.values()),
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
            name: one["kind"] for name, one in found.items() if not one.get("noticed")
        },
        "noticed_by_no_case_that_stood_before_this_round": by_a_new_case_alone,
        "every_fault": {
            name: {
                "kind": kind,
                "noticed": found[name].get("noticed"),
                "cases_where_a_word_changes": len(found[name]["cases_where_a_word_changes"]),
                "cases_where_only_something_else_changes": len(
                    found[name]["cases_where_only_something_else_changes"]
                ),
                "first_case_that_notices": (
                    found[name]["cases_where_a_word_changes"]
                    + found[name]["cases_where_only_something_else_changes"]
                    + [None]
                )[0],
            }
            for name, kind, _, _ in listed
        },
    }


def main() -> int:
    written = sys.argv[1]
    baseline = held("baseline.json")
    cases = baseline["cases"]
    names = list(cases)
    first = names[:HELD_BEFORE]
    harness = held("as_the_harness.json")
    without = harness.pop("without the helper, on all_pass")
    outside = held("outside.json")
    form = held("check_form.json")
    differ = {c: f["the_two_differ_in"] for c, f in cases.items() if f["the_two_differ_in"]}
    a_wrong = {
        c: f["a_differs_from_the_answer_in"]
        for c, f in cases.items()
        if f["a_differs_from_the_answer_in"]
    }
    b_wrong = {
        c: f["b_differs_from_the_answer_in"]
        for c, f in cases.items()
        if f["b_differs_from_the_answer_in"]
    }
    seconds = [one[m]["seconds"] for one in harness.values() for m in ("a", "b")]
    clean = [
        case
        for case, one in harness.items()
        if all(
            one[m]["exit_code"] == 0
            and not one[m]["differs_from_what_it_gives_in_memory"]
            and one[m]["left_every_file_as_it_was"]
            for m in ("a", "b")
        )
    ]
    new_cases = {
        "step_11_two_rows_at_different_steps": "A26 (17): two rows call that read R at different steps; R has runs of step 11 at both; S1 finds five seeds at 4,000 steps and S4 at 2,000",
        "best_rule_without_an_entry": "A26 (19 (a)): no entry of the best rule of L.all in the scores: S1 and S2 cannot be read",
        "best_rule_without_a_number": "A26 (19 (a)): the score of the best rule of L.capillary is no number: S1 cannot be read, S2 is given",
        "best_rule_is_an_empty_text": "A26 (12, 19 (a)): an empty text as the best rule of L.all: S1 and S2 cannot be read (the two makings differ here)",
        "five_seeds_asked_three_d_i": "A26 (19 (b)): three d_i of five seeds asked: no test",
        "cut_written_as_3.0": "A26 (19 (c)): a cut written 3.0 is no number of cuts",
        "cut_written_as_true": "A26 (19 (c)): a truth value is no number of cuts",
        "2D-P_not_trained_out_without_runs_of_4000": "A26 (20 (a)): the differences against 2D-P have no seeds; its runs of 2,000 steps are not read in their place",
        "no_rules_json_and_H_without_twin": "A26 (20 (b)): a row that cannot be read holds no word of the guard",
        "S4K_wiring_stays_in_one_form": "for a planted fault that no case noticed: 'either' for 'both' in the fail of the wiring half",
        "S2x_within_in_one_score": "for a planted fault that no case noticed: 'either' for 'both' in the sentence of S2x on random physics",
        "S1_fail_in_U": "for a sentence of FORMAT 2.9 that no case said and a planted fault that no case noticed (the fail of S1 read in L alone): S1 fails in U",
        "S1_nothing_to_learn_in_U": "for a sentence of FORMAT 2.9 that no case said and a planted fault that no case noticed: the held family leaves nothing to learn in U",
    }
    assert sorted(names[HELD_BEFORE:]) == sorted(new_cases), names[HELD_BEFORE:]
    new_cases = {name: new_cases[name] for name in names[HELD_BEFORE:]}
    point_1 = {
        "what": "a best rule that is named and has no score is read as 'not decided'; the row cannot be read",
        "sentence": "A26, point 19 (a): 'Where rules/rules.json names a best rule for a number that a row reads and scores.json has no entry for that rule, or no number, under rules -> main, the row is read as where rules.json names no best rule for that number (FORMAT 2.11; point 18): S1 and S2 cannot be read, with word: null and the third sentence of point 12. A not decided of S1 says that S1 has not failed, and no score bears that out.' A26, point 20 (d): each making brings it to point 19 (a) in the next round.",
        "the_text_asks": "the row is exactly {word: null, not_read_because: 'a record has a form that the harness does not write'}; S2 stays readable where the number without a score is one that S1 alone reads (FORMAT 2.11: S2 reads L.all and U.all)",
    }
    result: dict[str, Any] = {
        "what": "round 2 of the comparison of the two makings of the reading of experiment 3D-1",
        "written": written,
        "result_file": str(RESULT),
        "in_three_sentences": (
            "On the 93 made-up cases that the records held, the two makings agree in every "
            "name and both give every answer by construction, and both already follow points "
            "17, 19 (b), 19 (c) and 20 (a) to (c) of amendment A26. This round brought points "
            "17, 19 and 20 into the records (FORMAT.md, SILENCES.md, thirteen new cases with "
            "their answers, the records' test, CHANGED_BY_A26.md, part 6): on the new cases "
            "both makings read a best rule that is named and has no score as 'not decided' "
            "where point 19 (a) asks a row that cannot be read, making A also takes an empty "
            "text for the name of a rule (the one case in which the two differ), and making B "
            "goes on without the helper and ends with exit code 0 where point 19 (d) asks an "
            "error. So the two are not done: A has two points to change and B three, none on "
            "a record that the queue can write; 71 of the 72 faults planted in each making "
            "are noticed by a case, and the one that is left cannot change any output."
        ),
        "the_two_agree_on_every_record": not differ,
        "both_agree_with_the_answers_by_construction": not a_wrong and not b_wrong,
        "what_the_cut_attempt_left_and_what_was_done_with_it": {
            "found": "compare/round2 held copies of the two makings, 93 bundles (the texts of every made-up runs directory), tools.py, make_bundles.py, run_all.py, the kept numbers of the helper from round 1, and an empty work folder. No result of a run stood, and no process of the attempt ran.",
            "kept": [
                "the copies a/read.py and b/read.py: their SHA-256 are those of reading/a/read.py and reading/b/read.py",
                "the 93 bundles: each was made with the digest that the records hold for its case; on 5 of them a making run in a process of its own on the runs directory made anew gives what it gives from the bundle",
                "make_bundles.py and run_all.py, read whole, as they were",
                "tools.py, read whole, with two faults of its function against_the_answer mended: it took every row for a row that cannot be read where an answer names each row under not_read_because with null (the case no_rules_json), and it looked by name for lines of arithmetic that name no comparison of the format (three cases of 2D-P); with the two mended every one of the 93 cases agrees with its answer for both makings",
                "caught_nine_in_ten_of_round1.json: the numbers that the frozen helper gave in round 1 for the same (spread, margin, n); 75 more were called in this round, 16 of them for the cases and the others for planted faults that change a spread",
            ],
            "begun_anew": [
                "every run: both makings on every case, the planted faults, the records outside the cases, the makings as the harness runs them, the form",
                "the two lists, the list of silences, this result",
            ],
        },
        "the_makings": {
            **baseline["summary"]["sha256"],
            "protocol/power_of_the_rule.py": tools.sha256_of(tools.HELPER),
            "protocol/protocol.md": tools.sha256_of(
                tools.EXPERIMENT / "protocol" / "protocol.md"
            ),
            "protocol/addendum_1.md": tools.sha256_of(
                tools.EXPERIMENT / "protocol" / "addendum_1.md"
            ),
            "protocol/addendum_2.md": tools.sha256_of(
                tools.EXPERIMENT / "protocol" / "addendum_2.md"
            ),
        },
        "cases": {
            "held_before_this_round": HELD_BEFORE,
            "now": len(names),
            "made_anew_with_the_digest_of_the_records": len(held("bundles_made.json")),
            "the_two_agree_in_every_name": baseline["summary"]["the_two_agree"],
            "a_gives_the_answer": baseline["summary"]["a_gives_the_answer"],
            "b_gives_the_answer": baseline["summary"]["b_gives_the_answer"],
            "on_the_93_that_stood": {
                "the_two_agree_in_every_name": sum(
                    not cases[c]["the_two_differ_in"] for c in first
                ),
                "a_gives_the_answer": sum(
                    not cases[c]["a_differs_from_the_answer_in"] for c in first
                ),
                "b_gives_the_answer": sum(
                    not cases[c]["b_differs_from_the_answer_in"] for c in first
                ),
            },
            "where_the_two_differ": differ,
            "where_a_differs_from_the_answer": a_wrong,
            "where_b_differs_from_the_answer": b_wrong,
            "which_is_right": {
                "best_rule_without_an_entry": "The two agree against the answer (S1 and S2 'not decided', with d_i that are no numbers and the sentence S1.not_decided.has_not_failed). The answer is right: A26, point 19 (a), 'the row is read as where rules.json names no best rule for that number ... S1 and S2 cannot be read'; 'A not decided of S1 says that S1 has not failed, and no score bears that out.'",
                "best_rule_without_a_number": "The two agree against the answer (S1 'not decided'). The answer is right: point 19 (a) has 'no entry for that rule, or no number'. S2 is 'pass' in both and in the answer: FORMAT 2.11 has S2 read the best rules of L.all and U.all alone.",
                "best_rule_is_an_empty_text": "A differs from B and from the answer (A: S1 and S2 'not decided', second '_L.all'); B gives the answer (S1 and S2 cannot be read). The answer is right by either sentence: an empty text names no rule (FORMAT 1.3: 'a word such as rule7'; 2.11: 'names no best rule'), and scores.json has no entry '_L.all' (A26, point 19 (a)).",
            },
            "words_of_making_a_by_case": {c: f["words_a"] for c, f in cases.items()},
            "another_order_of_keys_between_the_two": {
                c: f["another_order_of_keys"]
                for c, f in cases.items()
                if f["another_order_of_keys"]
            },
            "sentences_differ_between_the_two": {
                c: f["sentences_differ"] for c, f in cases.items() if f["sentences_differ"]
            },
        },
        "run_as_the_harness_runs_a_making": {
            "how": "the copies, each in a process of its own started in the folder of its file, nice 15, two threads, /opt/vev/bin/python -B, --runs and --out, on a runs directory made anew by make_records.py; the frozen helper is called for real",
            "cases": len(harness),
            "exit_code_0_the_same_as_in_memory_and_every_file_left_as_it_was": len(clean),
            "others": sorted(set(harness) - set(clean)),
            "which": sorted(harness),
            "seconds_of_a_run": [min(seconds), max(seconds)],
        },
        "without_the_helper": {
            "how": "A26, point 19 (d): each making copied to a place from which ../../protocol/power_of_the_rule.py is not found, run on the case all_pass as above",
            **without,
        },
        "read_against_the_texts": [
            {
                "sentence": "protocol 5: d_i is the score of seed i of the first less that of the second; against a rule, less the rule's score",
                "found": BOTH,
            },
            {
                "sentence": "protocol 5: mean and standard deviation (n - 1) of the d_i",
                "found": BOTH + "; faults a05 and b05 (n for n - 1) are noticed",
            },
            {
                "sentence": "protocol 5: counts at +m: every d_i above 0, the mean above m, the mean above twice the standard deviation; counts at -m with the signs turned",
                "found": BOTH + ": strict throughout, on exact fractions, no tolerance",
            },
            {
                "sentence": "protocol 5: stays at or below b: every d_i at or below b, the mean plus twice the standard deviation at or below b",
                "found": BOTH + ": loose ('at or below')",
            },
            {
                "sentence": "protocol 5: within b of 0: every d_i between -b and +b, the size of the mean plus twice the standard deviation at or below b",
                "found": "A and B: the ends are not within and the size is |mean| + 2 sd (the harder way); the other readings are given under two_readings (A26, point 1)",
            },
            {
                "sentence": "protocol 5: not decided: anything else",
                "found": BOTH
                + ": none of counts at +m, counts at -m and the 'no' of the difference",
            },
            {
                "sentence": "protocol 5 with addendum 1, A.15, point 3: seeds 3 and 4 where a reading is 'not decided' and, in a score that its row names, the test is not decided and the standard deviation is above half the margin",
                "found": BOTH
                + ": 4 variance > m squared, on the differences of FORMAT 2.4 that are marked 'calls'",
            },
            {
                "sentence": "addendum 2, 4, point 4: the arms of a reading; S2x and the rate e call none",
                "found": BOTH,
            },
            {
                "sentence": "protocol 5: 'once, and the same tests are applied to the five d_i'; 'No third round'; addendum 1, A.15: 'A reading that was decided on three seeds stands'",
                "found": BOTH
                + ": the call is made from three seeds alone; five-seed numbers stand beside and change no word of a row that did not call",
            },
            {
                "sentence": "A26, points 1, 2, 3, 13: no call where the row fails by the other reading of a place; S4-K half by half; a score of S2 that is not read does not call; no call after a cut of seeds 1 and 2",
                "found": BOTH,
            },
            {
                "sentence": "A26, points 5 and 17: a row takes seeds 3 and 4 at the steps it is read at and no others",
                "found": BOTH,
            },
            {
                "sentence": "protocol 5: what a 'no' is worth: caught_nine_in_ten(spread, margin, n) beside every stays, within and not decided",
                "found": BOTH
                + ": wherever the difference does not count at +m and has three d_i on three seeds or five on five; called as it stands, once for each (spread, margin, n)",
            },
            {
                "sentence": "protocol 5, guard 1, with 4.2 and section 6: trained out; 'not decided: not trained out'; 'trained out: not checked' and no word",
                "found": BOTH + "; A26, point 14: no key holds a word of the reading",
            },
            {
                "sentence": "protocol 5, guard 2: a difference in K counts only when it also counts without the largest vessel",
                "found": BOTH
                + ": the wiring and depth halves of S4-K and K2 in S5, pass and fail, in both forms",
            },
            {
                "sentence": "protocol 5, guard 3: the rows 'wide' and 'capillary' with their recall beside every reading of L and U; where a test names the capillary row it has to pass too",
                "found": BOTH
                + ": S1 reads the capillary rows; rows_disagree_in_sign by the means",
            },
            {
                "sentence": "row S1: pass 'all four count at +0.05'; fail 'in the row all of L, or of U, the difference stays at or below +0.02, and in that score H less the best rule counts at +0.05'",
                "found": BOTH,
            },
            {
                "sentence": "row S2: pass 'both stay at or below 0.05, and in both H less the best rule counts'; fail 'either counts at +0.05'; 'not read: H is no ceiling'",
                "found": BOTH
                + "; a fail without a ceiling is the other reading (two_readings)",
            },
            {
                "sentence": "row S2x: no pass or fail; 'counts at +0.05 in either'; 'both within 0.02 of 0'",
                "found": BOTH,
            },
            {
                "sentence": "addendum 1, A.9, row S3: pass 'in L or in U, R less Z counts at +0.05 and X less Z counts at +0.05, both in that one score'; fail 'R less Z stays at or below +0.02 in L and in U'; X cut",
                "found": BOTH,
            },
            {
                "sentence": "addendum 2, 6.3: the word 'shortcut' needs the tests on e on the L marks in every case, and on the U marks as well where the pass was earned in U (counts at +0)",
                "found": BOTH,
            },
            {
                "sentence": "row S4: pass 'either counts at +0.02'; fail 'both within 0.02 of 0'; 'if N counts above R ... tubes teach more'; beside it N with thresholds from eye 6006 and the score without a threshold",
                "found": BOTH + "; A26, point 8: said beside a pass too",
            },
            {
                "sentence": "row S4-K: wiring pass 'counts at +0.05 in both forms', fail 'stays at or below +0.02 in both forms'; addendum 1, A.10: depth pass 'counts at +0.02 in both forms', fail 'counts at -0.02 in both forms', against 2D-V",
                "found": BOTH,
            },
            {
                "sentence": "addendum 1, A.10, row S5: pass 'counts at +0.02 on at least one of the four (K2: in both forms)'; fail 'on every one of the four the difference stays at or below +0.02'; 2D-P beside, read by no rule",
                "found": BOTH
                + "; the fail asks K2 in both forms, the other reading is given",
            },
            {
                "sentence": "protocol 6: 'seeds 1 and 2 of Z (S3 is then not decided); seeds 1 and 2 of N (S4 likewise)'; addendum 1, A.9: 'If arm X is cut, S3 cannot pass ... not decided: X was cut. A fail stands without X.'",
                "found": BOTH + "; A26, point 13: whatever runs stand",
            },
            {
                "sentence": "A26, point 12 and FORMAT 2.11: a row that cannot be read has two keys and one of three sentences",
                "found": "A and B: as the text for the three sentences; neither does point 19 (a) (finding 1 of each list)",
            },
            {
                "sentence": "A26, point 19 (d): a making that cannot load the helper ends with an error and writes no reading",
                "found": "A: as the text. B: exit code 0 and a reading (finding 2 of its list)",
            },
            {
                "sentence": "FORMAT 2.3, 2.4, 2.9, 2.10: the keys of a row and of a difference in their order, the differences of a row with the margin and bound of the table, the words, the sentences by name and in order",
                "found": f"A and B on all {form['cases']} cases: {'kept everywhere' if not form['where_the_form_is_not_kept'] else 'NOT kept: see the_form'}",
            },
            {
                "sentence": "a place where a making does something that no sentence asks",
                "found": "A: none found. B: none beyond the helper (an error of loading it is taken for an error of a row)",
            },
        ],
        "findings_for_a": [
            {
                "point": 1,
                **point_1,
                "cases": [
                    "best_rule_without_an_entry",
                    "best_rule_without_a_number",
                    "best_rule_is_an_empty_text",
                ],
                "a_gives": "S1 and S2 'not decided' (S1 alone in the second case) with d [null, null, null] in the differences from that rule and the sentence S1.not_decided.has_not_failed; for an empty text as the best rule, the same with second '_L.all', where the other making gives rows that cannot be read",
            },
            {
                "point": 2,
                "what": "its SILENCES.md and its tests follow point 1: A7 took the reading that A26 turned; part 2 lists 33 places of the records where there are 41; part 1 says that FORMAT 1.6 and A26 (17) differ, which is no longer so",
                "sentence": "A26, point 19 (a); records/SILENCES.md, places 34 to 41",
            },
        ],
        "findings_for_b": [
            {
                "point": 1,
                **point_1,
                "cases": ["best_rule_without_an_entry", "best_rule_without_a_number"],
                "b_gives": "S1 and S2 'not decided' (S1 alone in the second case) with d [null, null, null] in the differences from that rule and the sentence S1.not_decided.has_not_failed",
            },
            {
                "point": 2,
                "what": "without the helper the making goes on, ends with exit code 0 and writes a reading",
                "sentence": "A26, point 19 (d): 'A HELPER THAT CANNOT BE LOADED (protocol/power_of_the_rule.py): the making ends with an error (an exit code that is not 0) and writes no reading. Under the harness this cannot arise (point 15).'",
                "case": "no made-up record shows it: the making run from a place without the helper, on all_pass",
                "b_gives": without["b"],
                "the_text_asks": "an exit code that is not 0 and no file of --out; the other making ends with exit code 1 and writes none",
            },
            {
                "point": 3,
                "what": "its SILENCES.md and its tests follow points 1 and 2: part B, place 10, took the reading that A26 turned; no place speaks of a helper that cannot be loaded; part C, place 2, says that FORMAT 1.6 and A26 (17) differ and that no case has runs of both steps, which is no longer so",
                "sentence": "A26, points 19 (a) and 19 (d); records/SILENCES.md, places 34 to 41",
            },
        ],
        "findings_on_the_records": [
            "Points 17, 19 and 20 of A26 were not in the records, and FORMAT.md, 1.6, said the contrary of point 17 ('or with _4000 where the arm's three seeds were scored at 4,000 steps'). Brought in: FORMAT.md (the head, 1.6, 2.1, 2.2, 2.4, 2.7, 2.11), SILENCES.md (places 34 to 41), CHANGED_BY_A26.md (part 6).",
            "No case had runs of step 11 of one arm at both steps, a best rule without a score, three d_i of five seeds asked, a cut that is not written as a whole number, 2D-P not trained out without runs of 4,000 steps, or a row that cannot be read under the guard. Eight cases added, each with its answer and its working.",
            "Four planted faults were noticed by no case: 'either' for 'both' in the fail of the wiring half of S4-K and in the sentence of S2x on random physics, and the fail of S1 and 'nothing to learn' read in L alone; and two sentences of FORMAT 2.9 were said in no case (S1 fails in U; the held family leaves nothing to learn in U). A case added for each (S4K_wiring_stays_in_one_form, S2x_within_in_one_score, S1_fail_in_U, S1_nothing_to_learn_in_U).",
            "No case had a best rule that is written as an empty text, where the two makings differ. Added: best_rule_is_an_empty_text.",
            "The records' test rested on run_queue.steps_of_the_three_seeds in two places (A26, point 18, names one). Both now hold what a making reads from the made-up record: which runs stand in scores.json and in scores_step_11.json.",
            "The answers by construction hold no sentences, no caught_nine_in_ten, and rows_disagree_in_sign for R-N.L.all alone. Five of the 71 planted faults that are noticed in each making (what a 'no' would have caught beside a difference that counts; both sentences of S2x; a row whose mean is exactly 0; the sentences of a word under the guard) change nothing that an answer holds: they are noticed because the output of the making changes, that is by the two makings held against each other. A fault that both makings shared in such a place would be noticed by no answer. Not mended in this round: it asks for the sentences of every row in all 106 answers. Held instead by reading both makings against FORMAT 2.9 line by line and by check_form.py (names and order).",
        ],
        "list_for_a": str(tools.HERE / "for_a.md"),
        "list_for_b": str(tools.HERE / "for_b.md"),
        "planted_faults": {
            "kinds": "comparisons turned loose or strict; 'either' for 'both' and the reverse; each guard left out; margins and bounds of the neighbouring row; n for n - 1; once for twice the standard deviation; a fail read off the mean without its spread; the wrong scorer; the rate e not read; seeds called on a wrong condition; a cut arm given a word; the capillary row not read; the ties turned to 'fail'; and one or more for points 1, 2, 3, 4, 8, 9, 12, 13, 14, 17, 19 (b), 19 (c), 20 (a) and 20 (b) of A26",
            "in_a": of_the_faults("a", faults.FAULTS_A, first),
            "in_b": of_the_faults("b", faults.FAULTS_B, first),
            "why_the_one_that_is_left_is_no_fault": "a02 and b02, 'a d_i of exactly 0 counts': with n d_i of which one is 0 and none below 0 the standard deviation (n - 1) is at least the mean times root n over (n - 1), so twice the standard deviation is at least 1.73 times the mean for three d_i and 1.12 times for five: the test 'counts' fails by its third condition whatever the first says. It changes no output on any record.",
        },
        "records_added_or_changed": {
            "added_cases": new_cases,
            "changed_files": {
                "records/FORMAT.md": "the head, 1.6, 2.1, 2.2, 2.4, 2.7 and three places of 2.11, for points 17, 19 and 20 of A26",
                "records/SILENCES.md": "places 34 to 41 and one sentence of the head",
                "records/CHANGED_BY_A26.md": "a part 6 of its own",
                "records/make_records.py": "a case can plant not_scored, rules_without, rules_no_number, best_rule_written, and in step_11 a list of steps with scores_4000; the 93 cases that stood have the digests they had",
                "records/write_cases.py, cases.json, digests_of_the_cases.json": "thirteen cases after the 93",
                "records/answers/work.py, WORKED.md, <case>.json": "thirteen answers with their working; arithmetic at 4,000 steps on five seeds and on the seeds that stand; every answer that stood has the bytes it had",
                "records/test_records.py": "26 tests (24 before), all pass; no test rests on run_queue.steps_of_the_three_seeds",
            },
            "kept": "the records as they stood before this round: compare/round2/records_as_they_stood, with compare/round2/records_as_they_stood.sha256",
            "the_records_tests": (tools.HERE / "records_tests.log")
            .read_text()
            .strip()
            .splitlines()[-1],
        },
        "silences_where_the_two_differ": [
            "A helper that cannot be loaded: A ends with an error and writes no reading; B goes on, gives a row that needs the helper as a row that cannot be read and ends with exit code 0. The tie rule does not choose (no hoped-for word is earned either way). A26, point 19 (d), decided: A's.",
            "A best rule that is written as an empty text: A takes it for a name (S1 and S2 'not decided'); B takes it for no name (S1 and S2 cannot be read). Harder: B's; a 'not decided' of S1 says that S1 has not failed, by which a signal volume may still be written, and no score bears that out. A26, points 12 and 19 (a), give B's end by either sentence.",
            "The same reading in both, and not the harder one: a best rule that is named and has no score is 'not decided' in both (A, place A7; B, part B, place 10); the harder reading is a row that cannot be read. A26, point 19 (a), decided so; point 20 (d) has both bring it to that.",
        ],
        "silences_where_both_read_alike": "compare/round2/SILENCES.md, part 3: both take the 41 places of the records as A26 decided them, but for place 35 (both) and place 38 (B); every place where a word depends on the reading is read the harder way, or 'not decided' before 'fail' with the other word given. One place is in both lists and not in A26: which seeds the word 'shortcut' reads where S3 was decided on three seeds and five stand beside (the seeds of the word; the two readings part only where step 11 was started for S3 without a call; the tie rule does not choose).",
        "silences_for_the_report": str(tools.HERE / "SILENCES.md"),
        "outside_the_records": outside,
        "the_form": form,
        "for_the_coordinator": [
            "NOT DONE. A third round is needed. A: point 19 (a) (a best rule that is named and has no score, an empty text among them: the row cannot be read). B: point 19 (a) and point 19 (d) (without the helper it ends with exit code 0 and writes a reading). Neither can arise on a record that the queue writes or under the harness; on every record of the 93 that stood the two agree in every name and give every answer.",
            "THE RECORDS CHANGED IN THIS ROUND, as point 18 lets the comparison: 106 cases (93 and thirteen), FORMAT.md, SILENCES.md (41 places), make_records.py, the answers, the test (26 pass), CHANGED_BY_A26.md (part 6). The digests of the records for harness/reading.sha256 are to be taken after the last change. The records as they stood are kept in compare/round2/records_as_they_stood.",
            "A CHOICE OF MINE TO CONFIRM OR TURN: in the case best_rule_without_a_number the number without a score is one that S1 alone reads, and the answer has S1 as a row that cannot be read and S2 as 'pass'. Point 19 (a) says 'S1 and S2 cannot be read'; I read it with FORMAT 2.11 ('the rows that read it'; S2 reads L.all and U.all). Both makings give 'pass' for S2 there.",
            "A CHOICE OF MINE TO CONFIRM OR TURN: an empty text as a best rule names no rule, so the rows that read that number cannot be read (the case best_rule_is_an_empty_text; B gives that, A does not). By point 19 (a) the end is the same, since no entry of the scores is its.",
            "A CHOICE OF MINE TO CONFIRM OR TURN: FORMAT.md, 2.1, now says that a making that cannot load the helper ends with an error 'whatever the records hold', so also where no difference would need a number of the helper or no row can be read. Point 19 (d) does not say when the helper is loaded; without these words one making could end with an error and the other with a reading on the same record. A loads it before it reads a row.",
            "THE ANSWERS HOLD NO SENTENCES (finding 6 on the records). Whether a sentence applies is held by the two makings agreeing and by my reading of both against FORMAT 2.9, not by an answer. If the coordinator wants it held by the records, the keeper adds the sentences of every row to the answers; I did not, for the time of the round.",
            "POINT 19 (d) has no made-up case: no record shows a helper that cannot be loaded. It is tried by compare/round2/as_the_harness.py --no-helper; the comparison of the next round has to run that too.",
            "FOR THE REPORT: the word 'shortcut' reads the seeds that give the word of S3 in both makings (FORMAT 2.7). Addendum 2, section 4, point 4, has 'where seeds 3 and 4 were trained for S3, the tests on e read five d_i too'; the two part only where step 11 was started for S3 without a call, and the tests on e on five seeds stand under comparisons_on_five_seeds in every case.",
            "WHAT THE CUT ATTEMPT OF 15:40 LEFT: kept, after reading them whole, were the copies of the makings (the same digests), the 93 bundles (each with the digest of the records), tools.py, make_bundles.py and run_all.py; two faults of tools.py were mended (it took every row of no_rules_json for a row that cannot be read, and it looked by name for three lines of arithmetic that name no comparison). Every run, both lists, the silences and this result were begun anew.",
            "The comparison of round 3 can keep compare/round2/tools.py, faults.py (72 faults a making, as texts to replace: a fault whose text a maker changed has to be written anew), outside.py, as_the_harness.py and check_form.py.",
        ],
        "not_checked": [
            f"As the harness runs a making, the copies were run on {len(harness)} of the 106 cases (all thirteen new ones among them) and once without the helper; on all 106 they were run in memory, from the same copies, on the texts of the files of each made-up runs directory.",
            "The frozen helper was called anew for 16 (spread, margin, n); for the others the numbers that it gave in round 1 for the same arguments were used. In the runs as the harness the helper was called for real, and the outputs are the same.",
            "Whether a sentence applies is in no answer: held by reading both makings against FORMAT 2.9, by the two agreeing on every case, and by check_form.py for names and order.",
            "The makers' own tests (a/test_read.py, b/test_read.py) were not run by this round; each holds the reading of point 19 (a) that A26 turned.",
            "print_scores.py, places.reading_refusal and the queue were not run or touched: their code was read. harness/reading.sha256 was not written.",
            "Outside the records the two makings were held against each other only, with one cheap number in the place of the helper; no answer by construction stands for those records.",
            "How long a making runs on real spreads: on the made-up cases a run takes 0.1 to 7 seconds; the helper is slow at a large spread, and a making has an hour under the harness.",
            "mypy was not run; the type hints of what this round wrote were not checked by a tool. black -l 94 was run on every Python file that this round wrote or changed.",
            "The three fixed texts were read for the sections that the task names (protocol 3.6 and 4.2 in part, 5 and 6 whole; addendum 1, A.9, A.10, A.13, A.15, C; addendum 2, head, 1.5, 2, 3, 4, 6.3), not whole; COORDINATOR.md for A26 whole, the amendments before it not again.",
        ],
        "refused_by_a_safeguard": "Nothing was refused by a tool or a safeguard. Said here because the rules of the run name it: once, for about a minute, I waited in the foreground for the records' tests to end with a loop of five-second pauses, where the rules ask for a monitor; nothing else was done in that time.",
        "stopped_by_this_round": [
            "the chain of the first fault runs, after its first run of making B, so that it would not start anew with the script as it was changed meanwhile; what it had found was kept and the rest was run after",
            "a run of twelve more cases as the harness runs a making, after four of them, for the time of the round; the four are in as_the_harness.json",
        ],
        "files_of_this_round": {
            "for_a": "three_d/exp1/reading/compare/round2/for_a.md",
            "for_b": "three_d/exp1/reading/compare/round2/for_b.md",
            "silences": "three_d/exp1/reading/compare/round2/SILENCES.md",
            "the_runs": [
                "three_d/exp1/reading/compare/round2/baseline.json",
                "three_d/exp1/reading/compare/round2/outputs.json.xz",
                "three_d/exp1/reading/compare/round2/faults.json",
                "three_d/exp1/reading/compare/round2/outside.json",
                "three_d/exp1/reading/compare/round2/as_the_harness.json",
                "three_d/exp1/reading/compare/round2/check_form.json",
                "three_d/exp1/reading/compare/round2/records_tests.log",
            ],
            "the_tools": [
                "tools.py",
                "make_bundles.py",
                "run_all.py",
                "faults.py",
                "outside.py",
                "as_the_harness.py",
                "check_form.py",
                "run_rest.sh",
                "write_result.py",
            ],
            "the_records_as_they_stood": "three_d/exp1/reading/compare/round2/records_as_they_stood",
        },
    }
    RESULT.write_text(json.dumps(result, indent=1) + "\n")
    print(RESULT, len(json.dumps(result)))
    print(
        result["the_two_agree_on_every_record"],
        result["both_agree_with_the_answers_by_construction"],
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
