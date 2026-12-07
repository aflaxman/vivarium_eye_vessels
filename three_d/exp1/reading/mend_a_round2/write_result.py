"""Write the result of the second mend of the reading in ``reading/a`` in full, as JSON.

    write_result.py "<the last line of pytest>" "<what was refused, or 'Nothing was refused.'>"

The digests are computed and the clock is read when the file is written.
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
READING = HERE.parent
MAKING = READING / "a"
RESULT = READING / "mend_a_round2.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    last_line_of_pytest, refused = sys.argv[1], sys.argv[2]
    held = json.loads((HERE / "outputs_held.json").read_text())
    failed_before = [
        line.split("::")[1].split(" ")[0]
        for line in (HERE / "new_tests_on_the_reading_as_it_stood.txt")
        .read_text()
        .splitlines()
        if line.startswith("FAILED")
    ]
    files_of_the_making = ["read.py", "test_read.py", "conftest.py", "try_the_cases.py"]
    files_of_the_making.append("SILENCES.md")
    before = {name: sha256(HERE / "before" / name) for name in files_of_the_making}
    now = {name: sha256(MAKING / name) for name in files_of_the_making}
    tests_run = (
        "/opt/vev/bin/python -B -m pytest -p no:cacheprovider -q test_read.py in reading/a, at "
        "nice 15 under ulimit -v 4000000 and timeout 300: "
        + last_line_of_pytest
        + " (65 tests before and 71 now: six are new, and the one that held 'not decided' for a "
        "best rule without a score lost that part). The same test file against the reading as "
        "it stood (a copy of mend_a_round2/before/read.py at the depth of the making, removed "
        "again): 3 failed, 68 passed (mend_a_round2/new_tests_on_the_reading_as_it_stood.txt). "
        "/opt/vev/bin/black -l 94 --check passes on read.py, test_read.py, try_the_cases.py and "
        "conftest.py. try_the_cases.py ran the reading on all "
        + str(held["cases"])
        + " cases, each made anew by records/make_records.py, as the harness runs a making (a "
        "process of its own, started in reading/a, nice 15), with exit code 0 each time and no "
        "other file of the made-up folder, of the records or of reading/a changed; "
        "mend_a_round2/look_at_the_outputs.py then held the thirteen new cases against what "
        "the list and CHANGED_BY_A26.md, part 6.4, say by construction: all hold. Of the "
        + str(held["stood_before"])
        + " outputs that stood, "
        + str(len(held["of_those_with_other_bytes_now"]))
        + " have other bytes now."
    )
    silences = [
        "A best rule that rules/rules.json names and scores.json does not score (no entry "
        "{best}_{number} under rules -> main, or no number {number} in it). Reading (a): the "
        "rows that read it cannot be read. Reading (b): the difference has d_i that are no "
        "numbers, no test holds, and the row has the word that follows ('not decided' for S1). "
        "Taken: (a), the harder one, as A26, point 19 (a), decided: S1 (four numbers) and S2 "
        "(L.all, U.all) have word null and 'a record has a form that the harness does not "
        "write', before the guard. Until this round making A took (b). Place 35 of the "
        "records; a/SILENCES.md, A7.",
        "What names a best rule, where rules.json names a text that is no word of a rule and "
        "the scores hold an entry and a number under the key that it makes (in the harness's "
        "layout only 'prior' for L.all or U.all: prior_L.all stands beside the rules). Reading "
        "(a): the entry decides (the letter of A26, point 19 (a); the list asks 'a text that is "
        "not empty'), and S1 and S2 are read against the prior. Reading (b): what is no rule is "
        "no best rule (protocol 4.4: seven rules, the best rule is one of them; addendum 1, "
        "A.13: the prior by sample stands beside the rules; FORMAT 1.3: 'a word such as "
        "rule7'), and the rows cannot be read. Taken: (b), the harder one: by (a) a pass of S1 "
        "could be earned against a floor that reads no volume. The word of a rule is 'rule' "
        "and the digits of its number. NOT DECIDED BY A26; no case holds it; the queue cannot "
        "write it. a/SILENCES.md, B7.",
        "An empty text as the best rule of a number: it names a rule whose key is '_L.all', or "
        "it names none. Taken: it names none, and S1 and S2 cannot be read (the list, point 1; "
        "FORMAT 1.3 and 2.11; A26, points 12 and 19 (a)). Before, making A read the key "
        "'_L.all'. Part of place 35.",
        "A number of a best rule's entry that is a text, a truth value or infinite: a number, "
        "or no number. Taken: no number (FORMAT 2.2: 'A number that is no number (NaN, "
        "infinite)'; a truth value is no number of cuts by A26, point 19 (c), and no score "
        "here): the row cannot be read. The list names 'not absent, not NaN'. The queue writes "
        "numbers and NaN only. Part of place 35.",
        "A number that S1 alone reads (the best rule of L.capillary or U.capillary) and that "
        "has no score: S1 and S2 cannot be read (the words 'S1 and S2 cannot be read' of A26, "
        "point 19 (a)), or S1 alone. Taken: S1 alone; S2 is given. Held to be no silence: "
        "point 19 (a) reads the row 'as where rules.json names no best rule for that number', "
        "and FORMAT 2.11 has that for 'the rows that read it'; S2 reads no number of that "
        "entry. The comparison built the case best_rule_without_a_number so "
        "(CHANGED_BY_A26.md, 6.5).",
        "The steps of the runs of step 11: one number of steps for an arm, or the steps of the "
        "row that called, with one arm at both. Taken: the second (A26, point 17; place 34). "
        "Making A did so before; no line changed.",
        "Fewer d_i than were asked (three d_i of five seeds): the tests of three seeds, or no "
        "test. Taken: no test (A26, point 19 (b); place 36). No line changed.",
        "How the cut is written: 2.0 and true are cuts 2 and 1, or no number of cuts. Taken: no "
        "number of cuts, no row is read (A26, point 19 (c); place 37). No line changed.",
        "A helper that cannot be loaded: rows without what a 'no' would have caught, or an "
        "error. Taken: the making ends with an error and writes no reading (A26, point 19 (d); "
        "place 38). No line changed; a test of its own runs a copy of the making from a place "
        "without the helper.",
        "2D-P not trained out at 2,000 steps and without runs of 4,000 steps: its runs of 2,000 "
        "steps are read, or its differences have no seeds. Taken: no seeds, and "
        "2D-P_is_not_trained_out is said (A26, point 20 (a); place 39). No line changed.",
        "A row that cannot be read and stands under a word of the guard as well: the guard's "
        "word, or no word. Taken: it cannot be read; two keys and no word of the guard (A26, "
        "point 20 (b); place 40). No line changed; a test of its own holds it now.",
        "word_on_five_seeds under the guard for a row without five seeds: the guard's word, or "
        "null. Taken: null; the guard's word where the row has five seeds (A26, points 18 and "
        "20 (c); place 41). No line changed.",
        "The full list of making A is reading/a/SILENCES.md: the forty-one places of the "
        "records as A26 decided them (part 2), fifteen places found while the making was "
        "written (A1 to A15) and seven found on the way of the two mends (B1 to B7).",
    ]
    for_the_coordinator = [
        "DECIDE OR CONFIRM (a/SILENCES.md, B7; no text decides, no case holds it, the queue "
        "cannot write it): a best rule named by a word that is no rule's. In a record of the "
        "harness's layout that is 'prior' for L.all or U.all, because prior_L.all and "
        "prior_U.all stand under rules -> main beside the rules. The list of the second "
        "comparison asks that best_rule is 'a text that is not empty'; by that letter S1 and S2 "
        "would be read against the prior by sample, and a pass of S1 could be earned against a "
        "floor that reads no volume. Making A takes the harder reading: such a word names no "
        "best rule, and the rows that read it cannot be read (read.THE_WORD_OF_A_RULE: 'rule' "
        "and digits; Records.best_rule_of). On all 106 cases both readings give the same. If "
        "the other making reads the letter, the two part on this state only; returning making A "
        "to the letter is one line.",
        "A26, point 19 (a), says 'S1 and S2 cannot be read'; FORMAT 2.11 says 'the rows that "
        "read it', and the comparison built the case best_rule_without_a_number so that S2 is "
        "given where the number without a score is one that S1 alone reads "
        "(CHANGED_BY_A26.md, 6.5). Making A follows the format and the case. No other place "
        "was found where FORMAT.md as it stands (SHA-256 2769df8f...0aa6e9) and A26 differ: "
        "FORMAT 1.6 has point 17 now.",
        "a/read.py is another file than the one the second comparison copied: SHA-256 "
        + now["read.py"]
        + " (before: "
        + before["read.py"]
        + "). The change is in Records.not_read_because, Records.best_rule_of and the new "
        "Records.score_of_the_best_rule, one constant and one import; nothing else.",
        "FOR THE STAGE THAT WRITES harness/reading.sha256: the making is reading/a/read.py; "
        "its folder holds read.py, test_read.py, conftest.py, try_the_cases.py, SILENCES.md "
        "and out/ with one file a case ("
        + str(held["outputs"])
        + "). protocol/power_of_the_rule.py has to be named (A26, point 15). "
        "reading/mend_a_round1/ and reading/mend_a_round2/ are work folders of the two mends "
        "and no part of the making.",
        "The planted fault that the list says no case can notice (a d_i of exactly 0 counts) "
        "was read: the reader is right, the third condition fails whenever one of three or "
        "five d_i is 0 and none is below 0, so no output can change; nothing was changed for "
        "it.",
        "Three states that the list does not name and that making A reads as 'no number' of a "
        "best rule's entry: an infinite value, a text, a truth value (and an entry that is no "
        "object). Tests of making A hold them; no case does.",
        "THE BOUND OF 30 MB: while both mends ran, the folder reading stood at 32 MB (du, 16:46 "
        "UTC). Of that, reading/a held 6.0 MB, 2.5 MB of it the made-up runs directory of the "
        "case in work, which goes after every case. At 16:53 UTC, with the cases of making A "
        "ended, the folder is 27 MB: a 3.9 MB (106 outputs), mend_a_round2 0.3 MB, "
        "mend_a_round1 0.4 MB, compare 15.3 MB, records 0.9 MB; the rest is not making A's. "
        "Free on the disk: 10,600 MB.",
    ]
    result = {
        "what": (
            "making A of the reading of experiment 3D-1 (reading/a), mended from the list of "
            "the second comparison (compare/round2/for_a.md) and held against points 17 to 20 "
            "of amendment A26 of the coordinator"
        ),
        "written": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "result_file": str(RESULT),
        "in_three_sentences": (
            "Both points of the list were read against A26 (points 19 (a) and 20 (d)), FORMAT "
            "1.3 and 2.11 and the protocol (4.4; section 5, row S1), and the reader is right in "
            "both: where rules/rules.json names a best rule for a number that a row reads and "
            "scores.json has no entry for it, or no number, under rules -> main, the row now "
            "cannot be read (S1 for its four numbers, S2 for L.all and U.all: word null and "
            "the third sentence of A26, point 12, before the guard), and an empty text names no "
            "rule. Six tests are new and one was changed ("
            + last_line_of_pytest
            + "; three of the new ones fail on the reading as it stood), black passes, "
            "SILENCES.md follows, and the reading ran on all "
            + str(held["cases"])
            + " cases made anew: the "
            + str(held["stood_before"])
            + " outputs that stood have the bytes they had, and the thirteen new cases give "
            "what the list and CHANGED_BY_A26.md, part 6.4, say by construction, the three of "
            "point 1 among them. One place was found on the way and taken the harder way, for "
            "the coordinator to confirm or turn: a best rule named by a word that is no rule's "
            "(in the harness's layout only 'prior', whose entry stands beside the rules) names "
            "no best rule, so S1 and S2 cannot be read there, where the list asks only that "
            "the text is not empty; no case holds that state and the queue cannot write it."
        ),
        "the_making": {
            "folder": str(MAKING),
            "files": {str(MAKING / name): digest for name, digest in now.items()},
            "outputs": {
                "folder": str(MAKING / "out"),
                "files": held["outputs"],
                "sha256_of_the_list_of_their_digests": held[
                    "sha256_of_the_list_of_their_digests"
                ],
            },
            "as_it_stood_before": {
                "folder": str(HERE / "before"),
                **before,
            },
            "files_changed": sorted(name for name in now if now[name] != before[name]),
        },
        "by_point_of_the_list": {
            "1": {
                "point": "a best rule that is named and has no score: the row cannot be read",
                "the_text": (
                    "A26, point 19 (a): 'Where rules/rules.json names a best rule for a number "
                    "that a row reads and scores.json has no entry for that rule, or no number, "
                    "under rules -> main, the row is read as where rules.json names no best "
                    "rule for that number (FORMAT 2.11; point 18): S1 and S2 cannot be read, "
                    "with word: null and the third sentence of point 12. A not decided of S1 "
                    "says that S1 has not failed, and no score bears that out.' A26, point 20 "
                    "(d): each making brings it to point 19 (a) in the next round. FORMAT 2.11, "
                    "third sentence of its table. Protocol, section 5, row S1, what follows: "
                    "'Not decided: S1 has not failed, so by step 9 of the plan a signal volume "
                    "may still be written if S2 passes and the checks hold'. FORMAT 1.3: the "
                    "best rule is 'a word such as rule7'."
                ),
                "the_reader_is_right": True,
                "changed": (
                    "Records.not_read_because asks, for every number that the row reads (S1: "
                    "L.all, L.capillary, U.all, U.capillary; S2: L.all, U.all), "
                    "Records.score_of_the_best_rule: rules/rules.json -> best_rule names a rule "
                    "(Records.best_rule_of: a text of the form rule and digits; an empty text "
                    "names none), scores.json -> rules -> main holds the entry {best}_{number}, "
                    "and {number} in that entry is a number (not absent, not NaN, not "
                    "infinite, no text, no truth value). Where one fails the row is exactly "
                    "{word: null, not_read_because: 'a record has a form that the harness does "
                    "not write'}. The numbers beside in the entry do not decide it. The check "
                    "stands where the two others on the records stand, before the guard."
                ),
                "tests": [
                    "test_a_best_rule_without_a_score_is_read_as_no_best_rule (fails before)",
                    "test_what_names_no_rule_is_no_best_rule (fails before)",
                    "test_a_row_that_cannot_be_read_holds_no_word_of_the_guard (fails before)",
                    "test_the_numbers_beside_the_score_of_a_best_rule_do_not_decide_whether_it"
                    "_is_read (passes before and after)",
                    "test_the_first_sentence_that_applies_says_why_a_row_cannot_be_read (passes "
                    "before and after)",
                ],
                "cases": {
                    case: held["held_of_the_new_cases"][case]
                    for case in (
                        "best_rule_without_an_entry",
                        "best_rule_without_a_number",
                        "best_rule_is_an_empty_text",
                    )
                },
                "silence": "a/SILENCES.md: place 35, A7, part 5, and B7 for what goes beyond",
            },
            "2": {
                "point": "SILENCES.md and the tests follow point 1",
                "the_reader_is_right": True,
                "changed": (
                    "a/SILENCES.md: the head names the six times of A26 and its twenty points; "
                    "part 1 has the digest of FORMAT.md as it stands and no longer names a "
                    "place where FORMAT.md and A26 differ (1.6 has point 17); part 2 has the "
                    "forty-one places (34 to 41 new); A7 has reading (a), as A26 (19 (a)) "
                    "decided; B1, B2, B3 and B5 say which point decided them; part 5 is new, "
                    "with B7. test_read.py: the part of "
                    "test_without_the_best_rules_the_rows_that_read_them_are_not_read that "
                    "held 'not decided' and d [null, null, null] for a best rule without a "
                    "score is gone, and the new tests hold the reading that A26 decided."
                ),
            },
        },
        "by_point_of_A26": {
            "17": "no line changed: a row takes the runs of seeds 3 and 4 at the steps it is "
            "read at and no others (Records.part by the name of the run). Held by "
            "test_each_row_takes_seeds_3_and_4_at_the_steps_it_is_read_at and by the case "
            "step_11_two_rows_at_different_steps: "
            + held["held_of_the_new_cases"]["step_11_two_rows_at_different_steps"],
            "18": "the ten choices of the keeper are what making A does (round 1); its tests "
            "plant their own records and rest on no function of the harness",
            "19 (a)": "changed in this round: point 1 of the list",
            "19 (b)": "no line changed; test_no_test_is_made_on_two_or_four_d and the case "
            "five_seeds_asked_three_d_i: "
            + held["held_of_the_new_cases"]["five_seeds_asked_three_d_i"],
            "19 (c)": "no line changed; test_without_the_number_of_the_cuts_no_row_is_read and "
            "the cases cut_written_as_3.0 and cut_written_as_true: no row is read",
            "19 (d)": "no line changed; new test "
            "test_a_making_that_cannot_load_its_helper_ends_with_an_error_and_writes_nothing "
            "runs a copy of read.py from a place without the helper: an exit code that is not "
            "0, no file of --out",
            "20 (a)": "no line changed; test_2d_p_that_was_trained_again_is_read_at_4000_steps "
            "and the case 2D-P_not_trained_out_without_runs_of_4000: "
            + held["held_of_the_new_cases"]["2D-P_not_trained_out_without_runs_of_4000"],
            "20 (b)": "no line changed for a missing rules.json (the check came before the "
            "guard already); the new check of point 19 (a) stands in the same place. Held by "
            "test_a_row_that_cannot_be_read_holds_no_word_of_the_guard and the case "
            "no_rules_json_and_H_without_twin",
            "20 (c)": "no line changed; held by "
            "test_no_word_of_a_row_is_given_from_arms_that_are_not_trained_out (the guard's "
            "word on five seeds) and the cases guard_not_checked_N and "
            "guard_not_checked_N_five_seeds",
            "20 (d)": "done: point 19 (a) is brought in",
        },
        "tests": {
            "last_line_of_pytest": last_line_of_pytest,
            "failed_on_the_reading_as_it_stood_and_pass_now": failed_before,
            "new": [
                "test_a_best_rule_without_a_score_is_read_as_no_best_rule",
                "test_the_numbers_beside_the_score_of_a_best_rule_do_not_decide_whether_it_is_read",
                "test_what_names_no_rule_is_no_best_rule",
                "test_a_row_that_cannot_be_read_holds_no_word_of_the_guard",
                "test_the_first_sentence_that_applies_says_why_a_row_cannot_be_read",
                "test_a_making_that_cannot_load_its_helper_ends_with_an_error_and_writes_nothing",
            ],
            "changed": ["test_without_the_best_rules_the_rows_that_read_them_are_not_read"],
        },
        "cases": {
            "tried": held["cases"],
            "how": (
                "reading/a/try_the_cases.py: every case of records/cases.json made anew by "
                "records/make_records.py, read by a process of its own started in reading/a at "
                "nice 15, kept as reading/a/out/<case>.json; it holds that the reading left "
                "every file of the made-up folder, of the records and of reading/a as it was, "
                "but for the file of --out"
            ),
            "new": held["new"],
            "held_of_the_new_cases": held["held_of_the_new_cases"],
            "outputs_that_stood_and_have_other_bytes_now": held[
                "of_those_with_other_bytes_now"
            ],
            "words": held["words"],
        },
        "silences": silences,
        "tests_run": tests_run,
        "for_the_coordinator": for_the_coordinator,
        "not_done": [
            "Nothing of reading/b, make_b.json, mend_b_round1.json, reading/mend_b_round2, "
            "compare/round2/for_b.md, compare/round2.json, the copies of the makings in "
            "compare/round2 or records/answers was opened; of compare/round2 the names were "
            "listed and for_a.md was read. The other making was not asked what it gives.",
            "No file of the harness, of the volumes or of the protocol was changed; "
            "harness/reading.sha256 was not written. records/make_records.py was run for each "
            "case, as try_the_cases.py did before; it imports freeze, places and run_queue of "
            "the harness with no bytecode written and runs none of their commands. Of the "
            "harness's code, parts of rules.py (best_rule, search, run_search, run_test, main) "
            "and freeze.gathered were read for the names of the rules, and the single lines "
            "of run_queue.py, made_up.py and rules_against_the_scorers.py that a search for "
            "'best_rule' and 'rules.json' printed.",
            "No case was added to the records and no file of the records was changed: the "
            "state of a/SILENCES.md, B7, is held by a test of this making only.",
            "The reading holds no list of the seven rules: the word of a rule is 'rule' and "
            "digits, so 'rule10' with an entry of its own would be read. Which rules the search "
            "holds is the harness's.",
        ],
        "not_checked": [
            "Whether the other making gives the same names and numbers on the 106 cases: that "
            "is the comparison's. The outputs of making A were held against the list and the "
            "table of CHANGED_BY_A26.md, part 6.4, not against records/answers, which is "
            "closed to a maker.",
            "The fixed texts were read again for this mend in the places that the list names "
            "and that bear on it (protocol, 4.4 and section 5 with its table; addendum 1, "
            "A.13; addendum 2, head, 1.4 and section 4), and A26 whole; not line by line "
            "elsewhere.",
            "caught_nine_in_ten was called with the frozen helper on every case; its numbers "
            "were not held against a second computation in this round.",
            "That the reading leaves the files of the other making as they were: "
            "try_the_cases.py holds the digests of the made-up folder, of the records (but for "
            "the answers) and of reading/a before and after every case; reading/b is closed to "
            "this mend and was not hashed. The reading opens one file for writing, that of "
            "--out.",
            "As the harness runs a making with two threads (OMP_NUM_THREADS=2): the cases were "
            "run at nice 15 in a process of their own without that variable set by hand; the "
            "reading starts no threads of its own.",
        ],
        "refused_by_a_safeguard": refused,
        "files": [
            str(MAKING / "read.py"),
            str(MAKING / "test_read.py"),
            str(MAKING / "SILENCES.md"),
            str(MAKING / "try_the_cases.py"),
            str(MAKING / "conftest.py"),
            str(MAKING / "out"),
            str(RESULT),
            str(HERE / "before"),
            str(HERE / "new_tests_on_the_reading_as_it_stood.txt"),
            str(HERE / "cases_tried.txt"),
            str(HERE / "look_at_the_outputs.py"),
            str(HERE / "outputs_held.json"),
            str(HERE / "outputs_before.sha256"),
            str(HERE / "write_result.py"),
        ],
    }
    RESULT.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    print(RESULT, result["written"], len(RESULT.read_bytes()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
