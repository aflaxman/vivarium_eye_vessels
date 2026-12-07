"""Write the result of round 2 of the mend of ``reading/b`` to ``reading/mend_b_round2.json``.

Every number is taken from the files beside this one (the logs of the tests and of the
cases) and from the files of the making as they stand; the clock is read here.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
READING = HERE.parent
EXP1 = READING.parent
B = READING / "b"
RESULT = READING / "mend_b_round2.json"
NO_SUCH_FORM = "a record has a form that the harness does not write"
NOT_READ = {"word": None, "not_read_because": NO_SUCH_FORM}


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def below_exp1(path: Path) -> str:
    return "three_d/exp1/" + path.relative_to(EXP1).as_posix()


def main() -> int:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    tests_log = (HERE / "tests.log").read_text()
    passed = re.search(r"(\d+) passed in ([\d.]+)s", tests_log)
    assert passed is not None and "failed" not in tests_log and "exit 0" in tests_log
    tests_ended = tests_log.strip().split("\n")[-1]
    run = json.loads((HERE / "run_cases.json").read_text())
    assert run["sha256_of_the_making"] == sha256_of(B / "read.py")
    cases = run["cases"]
    listed = list(json.loads((READING / "records" / "cases.json").read_text())["cases"])
    stood = json.loads((HERE / "outputs_that_stood_before.json").read_text())
    before_and_after = json.loads((HERE / "compare_before.json").read_text())
    without_helper = json.loads((HERE / "without_helper.json").read_text())
    outputs = {name: json.loads((B / "out" / f"{name}.json").read_text()) for name in listed}
    assert sorted(p.stem for p in (B / "out").glob("*.json")) == sorted(listed)
    for name in listed:
        assert sha256_of(B / "out" / f"{name}.json") == cases[name]["sha256_of_the_output"]
    new = [name for name in listed if name not in stood]
    changed_old = [n for n in stood if not cases[n].get("the_output_that_stood_before")]
    seconds = [cases[name]["seconds"] for name in listed]
    slowest = max(listed, key=lambda name: cases[name]["seconds"])
    of_point_1 = ("best_rule_without_an_entry", "best_rule_without_a_number")
    assert (
        outputs[of_point_1[0]]["S1"] == NOT_READ and outputs[of_point_1[0]]["S2"] == NOT_READ
    )
    assert outputs[of_point_1[1]]["S1"] == NOT_READ
    assert outputs[of_point_1[1]]["S2"]["word"] == "pass"
    # what the sentences below say is held here before it is written
    assert len(cases) == len(listed) and not changed_old
    for name in listed:
        entry = cases[name]
        assert entry["made"] and entry["as_the_records_have_it"], name
        assert entry["exit_code"] == 0, name
        assert entry["made_up_record_left_as_it_was"] and entry["making_left_as_it_was"], name
        assert not entry["holds_NaN_or_Infinity"], name
        assert entry["rows"] == ["S1", "S2", "S2x", "S3", "S4", "S4-K", "S5"], name
    assert sorted(before_and_after) == sorted(new)
    differ = {n: e["rows_that_differ"] for n, e in before_and_after.items()}
    assert {n: rows for n, rows in differ.items() if rows} == {
        of_point_1[0]: ["S1", "S2"],
        of_point_1[1]: ["S1"],
    }
    assert without_helper["exit_code"] == 1 and not without_helper["a_file_of_out_stands"]
    assert without_helper["sha256_of_the_making"] == sha256_of(B / "read.py")
    against_the_table = json.loads((HERE / "check_new_cases.json").read_text())
    assert sorted(against_the_table) == sorted(new)
    assert all(all(entry["held"].values()) for entry in against_the_table.values())
    assert passed.group(1) == "139"
    before_digests = dict(
        reversed(line.split("  "))
        for line in (HERE / "before.sha256").read_text().strip().split("\n")
    )
    result: dict[str, Any] = {
        "what": (
            "Round 2 of the mend of making B of the reading of experiment 3D-1 "
            "(three_d/exp1/reading/b), from the list reading/compare/round2/for_b.md"
        ),
        "written": now,
        "result_file": below_exp1(RESULT),
        "in_three_sentences": (
            "Both points of the list were held against the sentences they cite and found "
            "right, and making B is mended for both: a row that reads a best rule which "
            "scores.json holds no entry or no number for cannot be read (word null and the "
            "third sentence; A26, 19 (a)), and a helper that cannot be loaded ends the making "
            "with exit code 1 before a record is read and with no file written (A26, 19 (d)). "
            f"{passed.group(1)} tests pass (17 of the 19 new ones fail on the making as it "
            f"stood), black passes, and the making read all {len(listed)} made-up cases as a "
            "making is called: exit code 0 on each, every made-up record and every file of "
            f"the making left as it was, the {len(stood)} outputs that stood have the bytes "
            f"they had, and of the {len(new)} new cases only S1 and S2 of the two cases of "
            "point 1 differ from what the making gave before the mend. SILENCES.md of the "
            "making follows the list (B 10 turned, A 35 new, C 2 closed, the records' places "
            "34 to 41 mapped), and three places that no made-up record shows are named for "
            "whoever compares next (B 19 to B 21)."
        ),
        "files": {
            below_exp1(B / "read.py"): sha256_of(B / "read.py"),
            below_exp1(B / "test_read.py"): sha256_of(B / "test_read.py"),
            below_exp1(B / "SILENCES.md"): sha256_of(B / "SILENCES.md"),
            below_exp1(B / "out"): f"{len(listed)} files, <case>.json, one a case",
            below_exp1(HERE): (
                "what this round used and is no part of the making: before/ (the three "
                "files of the making as they stood, before.sha256), run_cases.py and "
                "run_cases.json (every case read as a making is called), compare_before.py "
                "and compare_before.json (the new cases before and after the mend), "
                "check_new_cases.py and check_new_cases.json (the new cases against the "
                "table of what their answers have), without_helper.py and "
                "without_helper.json (a copy of the making run from a place without the "
                "helper), tests_first.log and tests.log, the other logs, write_result.py"
            ),
        },
        "the_making_before": before_digests,
        "the_helper": {
            "three_d/exp1/protocol/power_of_the_rule.py": sha256_of(
                EXP1 / "protocol" / "power_of_the_rule.py"
            ),
            "note": "as protocol 12.8 has it; computed here; the making holds no digest",
        },
        "the_fixed_texts": {
            below_exp1(EXP1 / "protocol" / name): sha256_of(EXP1 / "protocol" / name)
            for name in ("protocol.md", "addendum_1.md", "addendum_2.md")
        },
        "by_point_of_the_list": [
            {
                "point": "1. A best rule that is named and has no score: the row cannot be read",
                "sentences_read": [
                    "COORDINATOR.md, A26, point 19 (a): 'Where rules/rules.json names a best "
                    "rule for a number that a row reads and scores.json has no entry for that "
                    "rule, or no number, under rules -> main, the row is read as where "
                    "rules.json names no best rule for that number (FORMAT 2.11; point 18): "
                    "S1 and S2 cannot be read, with word: null and the third sentence of "
                    "point 12.'",
                    "COORDINATOR.md, A26, point 20 (d): both makings read point 19 (a) the "
                    "other way and each brings it to point 19 (a) in the next round",
                    "records/FORMAT.md, 2.11, the third sentence of its table, as it stands "
                    "now; 1.3 (the score of the best rule is scores.json -> rules -> main -> "
                    "{best}_{number} -> {number}); 2.3 (what is missing beside is null)",
                    "protocol, section 5, row S1, what follows: 'Not decided: S1 has not "
                    "failed, so by step 9 of the plan a signal volume may still be written if "
                    "S2 passes and the checks hold'",
                ],
                "the_reader_is": "right",
                "what_the_making_gave": (
                    "d_i null and 'not decided' for S1 and S2, with the sentence "
                    "S1.not_decided.has_not_failed (its SILENCES B 10 had taken reading (b))"
                ),
                "what_changed": (
                    "read.py: has_its_best_rules stands in the place of names_its_best_rules. "
                    "For every number that the row reads (S1: L.all, L.capillary, U.all, "
                    "U.capillary; S2: L.all, U.all) rules/rules.json must name a best rule (a "
                    "text that is not empty) and scores.json -> rules -> main -> "
                    "{best}_{number} -> {number} must be a number. Else the row is exactly "
                    "{'word': null, 'not_read_because': 'a record has a form that the harness "
                    "does not write'}. It is asked after the scores and the cut and before "
                    "the guard, so such a row holds no word of the guard. What stands beside "
                    "the number in the entry (the rows wide and capillary, the recalls) does "
                    "not decide it."
                ),
                "tests_added": [
                    "test_a_best_rule_without_an_entry_in_the_scores_leaves_s1_and_s2_unread",
                    "test_a_best_rule_without_a_number_leaves_the_rows_that_read_it_unread "
                    "(seven ways of being no number)",
                    "test_a_best_rule_without_a_score_comes_after_the_cut_and_before_the_guard",
                    "test_what_stands_beside_the_number_of_a_best_rule_does_not_decide "
                    "(passes before and after: it holds the mend to the number itself)",
                ],
                "test_taken_away": (
                    "test_a_rule_whose_score_the_record_does_not_hold_gives_no_d_and_no_test: "
                    "it held the reading that A26 turned"
                ),
                "on_the_cases": {
                    name: {
                        row: (
                            outputs[name][row]
                            if outputs[name][row]["word"] is None
                            else {"word": outputs[name][row]["word"]}
                        )
                        for row in outputs[name]
                    }
                    for name in of_point_1
                },
                "silence": "b/SILENCES.md, B 10 (turned), B 21 (what is no number)",
            },
            {
                "point": (
                    "2. A helper that cannot be loaded: the making ends with an error and "
                    "writes no reading"
                ),
                "sentences_read": [
                    "COORDINATOR.md, A26, point 19 (d): 'A HELPER THAT CANNOT BE LOADED "
                    "(protocol/power_of_the_rule.py): the making ends with an error (an exit "
                    "code that is not 0) and writes no reading. Under the harness this cannot "
                    "arise (point 15).'",
                    "records/FORMAT.md, 2.1: 'A making that cannot load the helper ends with "
                    "an error (an exit code that is not 0) and writes no reading, whatever "
                    "the records hold'",
                    "protocol, section 5, what a 'no' is worth: 'Beside every \"stays at or "
                    'below", every "within" and every "not decided" the report prints the '
                    'smallest true difference that the test "counts" would have caught nine '
                    "times in ten at the spread that was measured'",
                    "addendum 2, section 4, point 1: 'Both may call "
                    "protocol/power_of_the_rule.py, which is frozen (12.8). Each gives for "
                    'every row of the table ... what a "no" would have caught.\'',
                ],
                "the_reader_is": "right",
                "what_the_making_gave": (
                    "exit code 0 and a file with seven rows: a row whose differences all "
                    "count had its word, the others had word null with the third sentence, "
                    "because the helper was first asked for inside the reading of a row. A "
                    "helper that ended the process while it was loaded ended the making with "
                    "exit code 0 and no file."
                ),
                "what_changed": (
                    "read.py: the_helper() loads the helper once and gives its function; "
                    "main() asks for it before it reads a record, and where it cannot be "
                    "loaded prints the error, writes nothing and ends with exit code 1; "
                    "reading_of() asks for it before the first row, so an error of loading "
                    "is never taken for an error of a row (HelperNotLoaded). Taken as 'cannot "
                    "be loaded': the file is not there or cannot be read, it is no Python, it "
                    "ends in an error or ends the process while it is loaded, or it holds no "
                    "function caught_nine_in_ten. The helper is still called as it stands, "
                    "once for each distinct (spread, margin, n)."
                ),
                "tests_added": [
                    "test_without_the_helper_the_command_ends_with_an_error_and_writes_no_"
                    "reading (six ways, each on a record of which every row passes and on a "
                    "record of which no row can be read; a copy of the making as deep below "
                    "its folder as the making is)",
                    "test_a_helper_that_cannot_be_loaded_is_no_error_of_a_row",
                    "test_the_helper_is_loaded_once_and_called_as_it_stands",
                    "test_an_error_of_the_helper_in_a_call_is_an_error_of_the_row (what "
                    "the making did and does where the helper fails after it was loaded: "
                    "SILENCES B 20)",
                ],
                "tried_on_the_case_all_pass": without_helper,
                "silence": "b/SILENCES.md, A 35 (new), B 19 and B 20 (new)",
            },
            {
                "point": "3. SILENCES.md and the tests follow points 1 and 2",
                "the_reader_is": "right",
                "what_changed": [
                    "the head: A26 has twenty points; the records' places 34 to 41 and where "
                    "each stands in this list",
                    "A 25: A26 (19 (b)) added; A 26, A 28, A 33, B 4: 'not decided by A26' "
                    "gives way to A26 (18), by which the keeper's choices stand",
                    "A 32 and C 2: FORMAT 1.6 and A26 (17) do not differ any more; the case "
                    "step_11_two_rows_at_different_steps is named",
                    "A 35 (new): a helper that cannot be loaded, A26 (19 (d))",
                    "B 5: A26 (18), (20 (c)); B 9: A26 (19 (c)); B 11: A26 (19 (b)); B 13: "
                    "A26 (20 (a)); B 18: A26 (20 (b))",
                    "B 10: turned to reading (a), A26 (19 (a)), with the rule",
                    "B 17: the empty text names no best rule (the case "
                    "best_rule_is_an_empty_text)",
                    "B 19, B 20, B 21 (new): what 'cannot be loaded' covers; an error of the "
                    "helper in a call; what is 'no number' for the score of a best rule",
                    "test_read.py: the test that held 'not decided' for a best rule without "
                    "a score is taken away and the tests of points 1 and 2 stand in its place",
                ],
            },
        ],
        "held_to_be_wrong": [],
        "points_17_to_20_of_A26_in_the_making": {
            "17": "had it: a row has five seeds only from runs of seeds 3 and 4 at the steps "
            "it is read at; the case step_11_two_rows_at_different_steps is read (S1 pass on "
            "five seeds at 4,000 steps, S4 pass on five seeds at 2,000)",
            "18": "had it: the outputs of the 93 cases that stood are unchanged",
            "19 (a)": "mended in this round (point 1 of the list)",
            "19 (b)": "had it: a test only on three d_i of three seeds or five of five",
            "19 (c)": "had it: the cut is a whole number written as one, 0 to 6",
            "19 (d)": "mended in this round (point 2 of the list)",
            "20 (a)": "had it: 2D-P not trained out at 2,000 steps and without runs of "
            "4,000 steps has differences without seeds, and the sentence is said",
            "20 (b)": "had it: a row that cannot be read holds no word of the guard",
            "20 (c)": "had it: word_on_five_seeds under the guard is the guard's word where "
            "the row has five seeds and null where it has none",
            "20 (d)": "done: point 19 (a)",
        },
        "tests": {
            "run": (
                f"{passed.group(1)} passed in {passed.group(2)} s: /opt/vev/bin/python -B -m "
                "pytest -p no:cacheprovider -q test_read.py in reading/b, nice 15, two "
                f"threads, under ulimit -v 4000000; ended {tests_ended}; on the three "
                "files of the making with the digests given above. An earlier run on the "
                "same read.py, before one test was added and one line of another taken "
                "away, gave 138 passed (tests_first.log). The cases were read between the "
                "two runs, by the same read.py"
            ),
            "before_this_round": "121 tests; one was taken away and 19 are new",
            "fail_on_the_making_as_it_stood_before": {
                "how": "18 of the 19 new tests were written before the mend and run against "
                "read.py a75fdb58...432d9189: 17 failed, 1 passed. The nineteenth "
                "(test_an_error_of_the_helper_in_a_call_is_an_error_of_the_row) was written "
                "after the mend; it holds what the mend did not change and was not run "
                "against the making as it stood",
                "failed": [
                    "test_a_best_rule_without_an_entry_in_the_scores_leaves_s1_and_s2_unread",
                    "test_a_best_rule_without_a_number_leaves_the_rows_that_read_it_unread "
                    "[nan], [inf], [None], [0.45], [True], [a list], [the entry lacks the "
                    "number]",
                    "test_a_best_rule_without_a_score_comes_after_the_cut_and_before_the_guard",
                    "test_without_the_helper_the_command_ends_with_an_error_and_writes_no_"
                    "reading [it is not there], [it is no Python], [it ends in an error], "
                    "[it ends the process without an error], [it has no such function], [its "
                    "name is no function]",
                    "test_a_helper_that_cannot_be_loaded_is_no_error_of_a_row",
                    "test_the_helper_is_loaded_once_and_called_as_it_stands",
                ],
                "passed": [
                    "test_what_stands_beside_the_number_of_a_best_rule_does_not_decide"
                ],
            },
            "black": "/opt/vev/bin/black -l 94 --check passes on read.py and test_read.py; "
            "no line of read.py, test_read.py or SILENCES.md is longer than 94 columns",
        },
        "cases": {
            "how": (
                "each case of records/cases.json was made anew with records/make_records.py "
                "into a scratch folder, read by b/read.py as a making is called (a process "
                "of its own started in reading/b, nice 15, two threads, /opt/vev/bin/python "
                "-B, --runs and --out), kept as b/out/<case>.json, and the scratch folder "
                "removed; one at a time (mend_b_round2/run_cases.py)"
            ),
            "cases": len(listed),
            "new_since_round_1": new,
            "exit_codes_not_0": [n for n in listed if cases[n]["exit_code"] != 0],
            "cases_not_made": [n for n in listed if not cases[n]["made"]],
            "made_up_record_not_as_the_records_digests_have_it": [
                n for n in listed if not cases[n]["as_the_records_have_it"]
            ],
            "made_up_record_changed_by_the_making": [
                n for n in listed if not cases[n]["made_up_record_left_as_it_was"]
            ],
            "files_of_the_making_changed_while_it_ran": [
                n for n in listed if not cases[n]["making_left_as_it_was"]
            ],
            "outputs_that_hold_NaN_or_Infinity": [
                n for n in listed if cases[n]["holds_NaN_or_Infinity"]
            ],
            "printed_something": [n for n in listed if cases[n]["printed"]],
            "outputs_that_stood_and_changed": changed_old,
            "outputs_that_stood_and_have_the_bytes_they_had": len(stood) - len(changed_old),
            "seconds_of_the_slowest": [slowest, cases[slowest]["seconds"]],
            "seconds_together": round(sum(seconds), 1),
            "the_new_cases_before_and_after_the_mend": {
                "how": (
                    "each new case made anew and read in memory by the making as it stood "
                    "before this round (mend_b_round2/before/read.py, the helper at its "
                    "true place), held row by row against b/out/<case>.json "
                    "(mend_b_round2/compare_before.py)"
                ),
                "found": before_and_after,
            },
            "the_new_cases_against_the_table_of_what_their_answers_have": {
                "how": (
                    "every thing that records/CHANGED_BY_A26.md, part 6.4, says of the "
                    "answer of a new case, as a test on b/out/<case>.json "
                    "(mend_b_round2/check_new_cases.py); the answers themselves were not "
                    "opened"
                ),
                "every_line_holds": True,
                "found": against_the_table,
            },
            "words_of_the_new_cases": {name: cases[name]["words"] for name in new},
            "rows_that_cannot_be_read": {
                name: cases[name]["not_read_because"]
                for name in listed
                if cases[name]["not_read_because"]
            },
            "sha256_of_each_output": {n: cases[n]["sha256_of_the_output"] for n in listed},
            "digest_of_each_made_up_record": {
                n: cases[n]["digest_of_the_made_up_record"] for n in listed
            },
        },
        "silences": [
            "A best rule that is named and has no score in scores.json (FORMAT 1.3, 2.2, "
            "2.11; b/SILENCES.md B 10; the records' place 35). (a) The row cannot be read: "
            "word null with the third sentence. (b) The d_i are null and S1 and S2 are 'not "
            "decided'. Taken now: (a), as A26 (19 (a)) decided; before this round the making "
            "had (b).",
            "A helper that cannot be loaded (addendum 2, section 4, point 1; protocol 5, "
            "what a 'no' is worth; b/SILENCES.md A 35; the records' place 38). (a) The rows "
            "are given without what a 'no' would have caught, or as rows that cannot be "
            "read. (b) The making ends with an error and writes no reading. Taken: (b), as "
            "A26 (19 (d)) decided; before this round the making gave (a).",
            "What 'cannot be loaded' covers (FORMAT 2.1; A26 (19 (d)); b/SILENCES.md B 19; "
            "not decided by A26). (a) Only a file that is not there. (b) Also a file that is "
            "no Python, that ends in an error or ends the process while it is loaded, or "
            "that holds no function caught_nine_in_ten. Taken: (b), the harder: no reading "
            "is written in any of these.",
            "An error of the helper in a call, after it was loaded (FORMAT 2.1 and 2.11; "
            "b/SILENCES.md B 20; not decided by A26). (a) It is an error of the row: that "
            "row has no word with the third sentence and the others are given. (b) It is an "
            "error of the helper as one of loading: no reading. Taken: (a), by the letter of "
            "FORMAT 2.11 ('or the reading of the row ends in an error'); neither gives that "
            "row a word, so the tie rule does not choose. The making did (a) before.",
            "A score of a best rule that is 'no number' (FORMAT 2.2, 2.11; b/SILENCES.md B "
            "21). (a) Only NaN and an absent name. (b) Also an infinite number and whatever "
            "is not written as a number (null, a truth value, a text, a list). Taken: (b), "
            "the harder: the row cannot be read. FORMAT 2.2 names NaN and infinite; the rest "
            "is how this making has read every score since its first round.",
            "Every other place stands as b/SILENCES.md has it (A 1 to A 35, B 1 to B 21, C 1 "
            "to C 3), each with what A26 decided; the records' places 34 to 41 are mapped in "
            "its head.",
        ],
        "for_the_coordinator": [
            "Both points of the list are mended as A26 (19 (a)) and (19 (d)) decide; nothing "
            "of the list was held to be wrong, and no rule of the making changed beyond the "
            "two points.",
            "Three places that no made-up record shows are named for whoever compares next "
            "(b/SILENCES.md, B 19 to B 21), because two makings can part on them and the "
            "queue cannot write them: a helper that loads without its function or ends the "
            "process while it is loaded (this making: no reading, exit code 1); a helper "
            "that fails in a call after it was loaded (this making: the row has no word with "
            "the third sentence, by the letter of FORMAT 2.11; the other reading is no "
            "reading at all); a score of a best rule written as Infinity, a truth value or a "
            "text (this making: no number, so the row cannot be read).",
            "On a helper that cannot be loaded the making does not take away a file that "
            "stands at --out already; print_scores.run_making removes that file before it "
            "runs a making, by its code.",
            "The folder reading/b now holds read.py, test_read.py, SILENCES.md and out/ "
            f"with {len(listed)} outputs. Whether out/ is named in harness/reading.sha256 "
            "is for the stage that writes that file; read.py reads nothing of it.",
            "reading/mend_b_round2/ is what this round used (the making as it stood, the "
            "runner of the cases, logs). It is no part of the making and need not be named.",
            "The test file writes its made-up folders into reading/b/tried and removes them; "
            "nothing is written outside three_d/exp1/reading.",
            "Each case was made anew with records/make_records.py, which loads freeze, "
            "places and run_queue of the harness to gather scores.json as the freeze does "
            "(124 runs of it in all: four cases tried first, the 106, the 13 new ones once "
            "more, and all_pass for the run without the helper). No command of the harness "
            "was run. By names and times nothing directly below three_d/exp1/harness "
            "changed while this round ran but its folder runs, which the queue writes and "
            "which was not opened; nothing below protocol or reading/records changed.",
            "While the cases were read the list of processes showed a run of "
            "reading/a/read.py that is not of this round. Its command line was seen there; "
            "no file of reading/a and no result of it was opened.",
        ],
        "not_done": [
            "Nothing of the list was left undone.",
            "No change was made for the planted fault that no case can notice (a d_i of "
            "exactly 0 in the test 'counts'): the list says it changes no output and is no "
            "fault.",
        ],
        "not_checked": [
            "The outputs were not held against the answers by construction (closed here). "
            "The 93 that stood are held by their bytes against what the comparison of round "
            "2 found right; the two cases of point 1 against the words that the list says "
            "the text asks; the eleven other new ones by being the same, row for row, as "
            "what the making gave before the mend, which the list says gives the answer; "
            "and all thirteen against the words of records/CHANGED_BY_A26.md, part 6.4.",
            "The run under the harness itself (print_scores.run_making) was not tried: "
            "print_scores.py is run by nobody here. The command was run as that function "
            "builds it.",
            "A helper that fails in a call is held by one test in memory (B 20), not as a "
            "process.",
            "mypy was not run; the type hints were not checked by a tool.",
            "The three fixed texts were read again only for the sentences that the list "
            "cites (protocol 5: row S1 and what a 'no' is worth; addendum 2, section 4, "
            "points 1 to 4), and A26 whole, to its last line.",
        ],
        "refused_by_a_safeguard": "nothing",
    }
    RESULT.write_text(json.dumps(result, indent=1) + "\n")
    print(RESULT, len(RESULT.read_text()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
