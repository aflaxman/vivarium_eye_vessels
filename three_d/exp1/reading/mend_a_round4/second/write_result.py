"""Write the result of the mend of making A in round 4, with point 24 of A26.

    write_result.py

Every number in it is counted here from the files that the mend left: the digests of the
making, the output of the tests, what the cases gave. The sentences are written here.
"""

from __future__ import annotations

import hashlib
import json
import lzma
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
FIRST = HERE.parent
READING = FIRST.parent
EXP1 = READING.parent
A = READING / "a"
RECORDS = READING / "records"
RESULT = READING / "mend_a_round4.json"
ROWS = ("S1", "S2", "S2x", "S3", "S4", "S4-K", "S5")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digests_of(file: Path) -> dict[str, str]:
    """The lines of a file as sha256sum writes it: name to digest."""
    found = {}
    for line in file.read_text().splitlines():
        digest, name = line.split("  ", 1)
        found[Path(name).name] = digest
    return found


def now() -> str:
    return subprocess.run(
        ["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], capture_output=True, text=True, check=True
    ).stdout.strip()


def main() -> int:
    cases = list(json.loads((RECORDS / "cases.json").read_text())["cases"])
    outputs = {path.stem: sha256(path) for path in sorted((A / "out").glob("*.json"))}
    taken_over = {
        Path(name).stem: digest
        for name, digest in digests_of(HERE / "outputs_taken_over.sha256").items()
    }
    before_round_4 = {
        Path(name).stem: digest
        for name, digest in digests_of(FIRST / "outputs_before.sha256").items()
    }
    began = float((HERE / "chain_began.txt").read_text())
    made_anew = [
        case for case in cases if (A / "out" / f"{case}.json").stat().st_mtime > began
    ]
    words, why = {}, {}
    for case in cases:
        held = json.loads((A / "out" / f"{case}.json").read_text())
        assert list(held) == list(ROWS), case
        words[case] = {row: held[row]["word"] for row in ROWS}
        not_read = {
            row: held[row]["not_read_because"] for row in ROWS if held[row]["word"] is None
        }
        if not_read:
            why[case] = not_read
            assert all(sorted(held[row]) == ["not_read_because", "word"] for row in not_read)
    base = json.loads((A / "out" / "all_pass.json").read_text())
    the_two_cases_of_round_4 = {}
    for case in ("best_rule_with_a_leading_zero", "best_rule_with_a_line_end"):
        held = json.loads((A / "out" / f"{case}.json").read_text())
        the_two_cases_of_round_4[case] = {
            "rows_that_cannot_be_read": {row: held[row] for row in ROWS if row in why[case]},
            "rows_that_are_those_of_the_case_all_pass": [
                row for row in ROWS if held[row] == base[row]
            ],
        }
    tried = (HERE / "cases_tried.txt").read_text().splitlines()
    log = (HERE / "cases_tried.err").read_text().splitlines()
    tests = (HERE / "tests_of_the_mended_reading.txt").read_text().splitlines()
    before = (HERE / "new_tests_on_the_reading_as_it_was_taken_over.txt").read_text()
    failed_before = sorted(
        line.split("::", 1)[1].split(" - ")[0]
        for line in before.splitlines()
        if line.startswith("FAILED ")
    )
    making_now = {name: sha256(A / name) for name in sorted(p.name for p in A.glob("*.*"))}
    when_tried = digests_of(HERE / "making_when_the_cases_were_tried.sha256")
    kept = HERE / "mend_a_round4.json.as_the_first_mend_left_it.xz"
    first_result = json.loads(lzma.decompress(kept.read_bytes()))
    result = {
        "what": (
            "making A of the reading of experiment 3D-1 (reading/a), mended in round 4 from"
            " the list of the fourth comparison (compare/round4/for_a.md) and from point 24"
            " of A26, by the second at this mend"
        ),
        "written": now(),
        "result_file": str(RESULT),
        "in_three_sentences": IN_THREE_SENTENCES,
        "taken_over": {
            "from": (
                "the first mend of this round, stopped by the coordinator at 19:08 UTC:"
                " reading/a as it stood at 18:49 UTC, the work folder reading/mend_a_round4"
                " and the result file reading/mend_a_round4.json of 19:08:20 UTC"
            ),
            "the_making_as_it_was_taken_over": digests_of(HERE / "making_taken_over.sha256"),
            "the_first_result_file": {
                "written": first_result["written"],
                "sha256": hashlib.sha256(lzma.decompress(kept.read_bytes())).hexdigest(),
                "kept_as": str(kept),
                "replaced_by": str(RESULT),
            },
            "kept_as_it_was": TAKEN_OVER_AND_KEPT,
            "changed_because_point_24_asks_otherwise": TAKEN_OVER_AND_CHANGED,
            "the_work_folder_of_the_first_mend": (
                f"{FIRST}: left as it was found (19 files, none changed since 19:08 UTC); this mend's own work lies in"
                f" {HERE}"
            ),
        },
        "the_making": {
            "folder": str(A),
            "files": making_now,
            "as_it_was_taken_over": digests_of(HERE / "making_taken_over.sha256"),
            "as_it_stood_before_round_4": digests_of(FIRST / "making_before.sha256"),
            "changed_by_this_mend": sorted(
                name
                for name, digest in making_now.items()
                if digests_of(HERE / "making_taken_over.sha256").get(name) != digest
            ),
            "files_that_are_run_had_these_digests_when_the_cases_were_tried": when_tried,
            "and_have_them_now": all(making_now[name] == d for name, d in when_tried.items()),
            "what_changed": str(HERE / "changes.diff"),
            "every_file_under_the_folder": sorted(
                path.relative_to(A).as_posix() for path in A.rglob("*") if path.is_file()
            ),
        },
        "by_point_of_the_list": BY_POINT_OF_THE_LIST,
        "by_point_24_of_A26": BY_POINT_24,
        "the_other_points_of_A26": (
            "points 1 to 23: no line changed by this mend but the one of point 22 (a), whose"
            " form 'the word rule and digits' point 24 (a) replaces; the 91 tests that stood"
            " pass, two of them with one part turned (see tests.changed), and the 110"
            " outputs have the bytes they had"
        ),
        "tests": {
            "last_line_of_pytest": tests[-1],
            "run": (
                "/opt/vev/bin/python -B -m pytest -q -p no:cacheprovider test_read.py in"
                " reading/a, at nice 15 under ulimit -v 4000000 and timeout 300, begun"
                " 19:20:48 UTC and ended 19:21:14 UTC, on read.py and test_read.py with the"
                " digests of the_making.files"
            ),
            "count": "106 now; 91 when the making was taken over (89 before round 4)",
            "the_new_and_changed_tests_on_the_reading_as_it_was_taken_over": (
                before.splitlines()[-1]
            ),
            "failed_on_the_reading_as_it_was_taken_over_and_pass_now": failed_before,
            "how_that_was_run": (
                "read.py as it was taken over (SHA-256 c667a7fe...6b7232049b) with the new"
                " test_read.py and conftest.py in a folder of its own under the work folder,"
                " the 30 tests that are new or changed selected with -k; the folder was"
                " removed afterwards; the last 60 lines of the output are kept"
            ),
            "new": NEW_TESTS,
            "changed": CHANGED_TESTS,
            "kept_from_the_first_mend_of_this_round": KEPT_TESTS,
            "black": "/opt/vev/bin/black -l 94 --check on the four Python files of reading/a:"
            " 4 files would be left unchanged; no line is longer than 94 columns",
        },
        "cases": {
            "tried": len(tried),
            "of_the_records": len(cases),
            "how": (
                "reading/a/try_the_cases.py through mend_a_round4/second/chain.sh: every"
                " case of records/cases.json made anew by records/make_records.py, read by"
                " a process of its own started in reading/a at nice 15, four cases to a"
                " batch, each batch under ulimit -v 4000000 and timeout 300, one process at"
                " a time; it holds for every case that the reading left every file of the"
                " made-up folder, of the records and of reading/a with the bytes it had,"
                " but for the file of --out"
            ),
            "began": log[0],
            "ended": log[-2],
            "batches": sum(1 for line in log if line.startswith("batch ended with ")),
            "batches_that_ended_with_0": sum(
                1 for line in log if line.startswith("batch ended with 0 ")
            ),
            "cases_read_again_by_themselves": sum(
                1 for line in log if line.startswith("read again by itself")
            ),
            "outputs": len(outputs),
            "outputs_made_anew_in_this_run": len(made_anew),
            "outputs_with_other_bytes_than_when_the_making_was_taken_over": sorted(
                case for case in cases if outputs[case] != taken_over.get(case)
            ),
            "outputs_with_other_bytes_than_before_round_4": sorted(
                case for case in before_round_4 if outputs.get(case) != before_round_4[case]
            ),
            "cases_that_had_no_output_before_round_4": sorted(
                case for case in cases if case not in before_round_4
            ),
            "new_cases_since_the_list_was_written": [],
            "the_two_cases_that_the_fourth_comparison_added": the_two_cases_of_round_4,
            "records": {
                "cases.json": sha256(RECORDS / "cases.json"),
                "make_records.py": sha256(RECORDS / "make_records.py"),
                "FORMAT.md": sha256(RECORDS / "FORMAT.md"),
                "SILENCES.md": sha256(RECORDS / "SILENCES.md"),
            },
            "best_rules_that_the_cases_name": CASES_AND_RULES,
            "not_read_because": why,
            "words": words,
            "digests_of_the_outputs": outputs,
        },
        "silences": SILENCES,
        "tests_run": TESTS_RUN,
        "for_the_coordinator": FOR_THE_COORDINATOR,
        "not_done": NOT_DONE,
        "not_checked": NOT_CHECKED,
        "refused_by_a_safeguard": "Nothing was refused.",
        "files": [str(path) for path in FILES],
    }
    assert len(tried) == len(cases) == len(outputs) == len(made_anew) == 110
    assert result["the_making"]["and_have_them_now"]
    RESULT.write_text(json.dumps(result, indent=1, allow_nan=False) + "\n")
    print(result["written"], RESULT.stat().st_size)
    for key in ("outputs_with_other_bytes_than_when_the_making_was_taken_over",):
        print(key, result["cases"][key])
    print("changed by this mend:", result["the_making"]["changed_by_this_mend"])
    print("failed before:", len(failed_before), "| tests:", tests[-1])
    return 0


IN_THREE_SENTENCES = (
    "Making A does what point 24 of A26 decides: the name of a best rule is one of the seven"
    " words rule1 to rule7 and nothing else (rule0, rule8 and rule10 with an entry of their"
    " own were read before), the helper is taken only if a def of that name in the helper's"
    " own file made it (a lambda and a function of another file were taken before), and a"
    " helper that ends the process ends the making with the helper's exit code and without"
    " a reading, which it did as it stood and which tests of its own now hold. The first"
    " mend of this round was taken over and stands where point 24 leaves it (a zero before"
    " the number of a rule names no best rule, with its test and its lines of SILENCES.md);"
    " what point 24 asks beyond the list was changed with tests that fail on the reading as"
    " it was taken over (7 of the 30 selected failed there) and pass now (106 passed, black"
    " clean). All 110 cases of the records were read anew and every output has the bytes it"
    " had, because no case names a word that point 24 turns; two places that point 24"
    " leaves open were decided the harder way and written down (a def of another name under"
    " the helper's name is no helper; sys.exit while the helper's file is loaded stays an"
    " error with exit code 1), and three sentences of records/FORMAT.md now differ from A26."
)

TAKEN_OVER_AND_KEPT = [
    "read.py as the first mend left it, but for the lines named below: nothing of the rows,"
    " the three words, the guards, seeds 3 and 4 or the arithmetic was touched",
    "the list's point 1 as the first mend did it: rule07, rule00 and rule007 name no best"
    " rule (now as a part of point 24 (a): they are none of the seven words)",
    "the test test_a_zero_before_the_number_of_a_rule_names_no_best_rule of the first mend,"
    " but for its last part (see changed), and its test"
    " test_a_rules_word_with_anything_before_or_after_it_names_no_best_rule whole",
    "SILENCES.md of the first mend: its part 7 and B11 stand, each with a sentence added"
    " that says what point 24 decided since",
    "conftest.py and try_the_cases.py: not changed in round 4 by anybody",
    "the work folder of the first mend with every file in it",
]

TAKEN_OVER_AND_CHANGED = [
    "THE_WORD_OF_A_RULE of read.py (the form 'rule' and a number without a zero before it,"
    " which read rule0, rule8 and rule10): replaced by the seven words"
    " (THE_WORDS_OF_THE_RULES), as point 24 (a) asks; the list had asked less ('Not asked of"
    " you here')",
    "the last part of test_a_zero_before_the_number_of_a_rule_names_no_best_rule, which held"
    " that rule0, rule10, rule70, rule100 and rule8 are read: taken out; the new test"
    " test_the_name_of_a_best_rule_is_one_of_seven_words holds the opposite",
    "the last part of test_what_names_no_rule_is_no_best_rule, which read rule10 as another"
    " rule: it reads rule2 now",
    "B8 of SILENCES.md and the check of the helper (isinstance of a function of Python,"
    " which took a lambda and a function of another file): narrowed to a def of that name"
    " in the helper's file, as point 24 (b) asks; the list had said 'What you do not have"
    " to change'",
    "the end of test_what_is_no_function_of_the_file_is_no_helper, which held that a"
    " function of one line is the helper: it holds a def of the file now, and the lambda"
    " stands among the states that are no helper",
    "test_a_helper_that_ends_the_process_in_a_call_leaves_no_reading, which did not hold the"
    " exit code: replaced by a test over seven states that holds it (point 24 (c))",
    "the outputs of the 110 cases: all made anew with the reading as it stands now",
    "the result file reading/mend_a_round4.json: written anew; the first one is kept",
]

BY_POINT_OF_THE_LIST = {
    "1": {
        "the_point": "a rule's word with a zero before its number is taken for the name of"
        " a best rule",
        "the_sentences_read": [
            "A26 (22 (a)), COORDINATOR.md: 'THE NAME OF A BEST RULE is the word 'rule' and"
            " digits, as the harness names its rules (rules.py: rule1 to rule7). Any other"
            " word under best_rule names no best rule'",
            "A26 (24 (a)): 'THE NAME OF A BEST RULE IS ONE OF SEVEN WORDS: rule1, rule2,"
            " rule3, rule4, rule5, rule6, rule7 (protocol, 4.4; rules.py, RULES), spelled"
            " exactly so. Nothing else under best_rule names a best rule: not rule07, rule0,"
            " rule8 or rule10, not the prior, not a word with anything before or after it."
            " ... the choice of round 4 on a zero before the number is a part of it.'",
            "protocol, 4.4 (its heading, 'Seven rules without learning'; 'The best rule for"
            " each number is the one with the highest score on eye 6006'); addendum 2, 1.4"
            " ('Of equal rules the one with the lower number is the best rule')",
            "harness/rules.py, line 40 (RULES = (1, 2, 3, 4, 5, 6, 7)) and line 337"
            ' (found[f"rule{rule}"])',
            "addendum 2, the head (the tie rule) and section 4, point 4",
        ],
        "is_the_reader_right": "yes, and point 24 (a) has since decided it in words: rule07"
        " is none of the seven words",
        "what_was_done": "the first mend of this round changed the form of a rule's word so"
        " that a zero before the number makes no name; this mend replaced the form by the"
        " seven words, which holds the same for rule07, rule00 and rule007 and more for"
        " rule0, rule8 and rule10",
        "the_case": "best_rule_with_a_leading_zero: S1 and S2 are each exactly"
        " {word: null, not_read_because: 'a record has a form that the harness does not"
        " write'}; the five other rows have their words of the base (held from"
        " reading/a/out; the answers of the cases were not opened)",
        "beside_the_case": "rule00 and rule007 name no best rule either; rule7 is read."
        " rule10, rule8 and rule0, which the list left as they were, name no best rule now"
        " (point 24 (a))",
        "tests": [
            "test_a_zero_before_the_number_of_a_rule_names_no_best_rule (of the first mend;"
            " failed on the reading as it stood before round 4, passes now)",
            "test_the_name_of_a_best_rule_is_one_of_seven_words (new; failed on the reading"
            " as it was taken over, passes now)",
        ],
        "a_silence": "yes: a/SILENCES.md, part 2 (42, 44, 45), B7, B11, part 7 and part 8",
    },
    "2": {
        "the_point": "SILENCES.md and the tests follow",
        "what_was_done": [
            "part 2 has the forty-seven places (done by the first mend); places 42 and 44"
            " to 47 now say what point 24 decided",
            "B7 says that a zero before the number is not how rules.py writes it (done by"
            " the first mend) and now that point 24 (a) names the seven words",
            "the test for point 1 holds rule07, rule00 and rule007; its second half as the"
            " list asked it ('rule10 and rule0 are read as before') is not kept: point 24"
            " (a) decides the opposite, and the new test holds that",
        ],
    },
    "what_you_do_not_have_to_change": {
        "B8": "changed all the same, because point 24 (b) asks more than the list: only a"
        " def of the file is the helper; a function of one line (lambda) is none",
        "B9 and B10": "no line changed: point 24 (c) decides them as the making stood; the"
        " exit code is held by a test now",
        "place 45": "changed, because point 24 (a) turns it: rule10, rule8 and rule0 name"
        " no best rule",
    },
}

BY_POINT_24 = {
    "24 (a)": {
        "decides": "the name of a best rule is one of rule1 to rule7, spelled exactly so;"
        " nothing else names one, and the rows that read that number cannot be read",
        "the_making_before": "'rule' and a number without a zero before it: rule0, rule8,"
        " rule10, rule70 and rule100 with an entry of their own under rules -> main were"
        " read, and S1 and S2 gave their words against that entry",
        "the_making_now": "read.py, THE_WORDS_OF_THE_RULES (seven words) and"
        " Records.best_rule_of: a text that is one of the seven; anything else is no best"
        " rule, and Records.not_read_because gives the third sentence of point 12 for the"
        " rows that read the number (S1: four numbers; S2: L.all and U.all)",
        "tests": ["test_the_name_of_a_best_rule_is_one_of_seven_words"],
        "changed_code": True,
    },
    "24 (b)": {
        "decides": "the helper is taken only if what stands under the name"
        " caught_nine_in_ten is a function of Python defined in that file (a def)",
        "the_making_before": "every function of Python was taken (types.FunctionType): also"
        " a lambda, a def that another file defines and the helper's file imports, and a"
        " def of another name that the file puts under the name",
        "the_making_now": "read.py, a_def_of_the_file, called by frozen_helper: a function"
        " of Python whose code has the name caught_nine_in_ten (so a def of that name; a"
        " lambda has none) and was made from the helper's file as it was loaded"
        " (co_filename equals the origin of the file's spec); anything else raises"
        " ImportError, and the making ends with exit code 1 and writes no reading, before"
        " a row is read",
        "tests": [
            "test_what_stands_in_the_helpers_place_and_is_no_helper_ends_the_making_with_"
            "an_error (17 states now, 11 before: six are new, of which four failed on the"
            " reading as it was taken over: a function of one line, a function of another"
            " file, a def of that name under the name of another file, a def of another"
            " name)",
            "test_what_is_no_function_of_the_file_is_no_helper (the same states in the"
            " process of whoever calls; a def of the file is taken, also a def within a"
            " def)",
            "test_only_a_def_of_the_helpers_name_in_the_helpers_file_is_taken (the check"
            " itself, and the frozen helper from its place)",
        ],
        "changed_code": True,
    },
    "24 (c)": {
        "decides": "a helper that ends the process, while it is loaded or in a call, ends"
        " the making with the exit code that the helper gave, 0 among them, and without a"
        " reading",
        "the_making_before_and_now": "no line changed. In a call: SystemExit is no Exception"
        " and is not held back by the reading of a row, so the making ends with the code"
        " that the function named and has written nothing. Past Python (os._exit), while"
        " the file is loaded or in a call: the process ends there. A comment in"
        " read.reading and the text of frozen_helper say so now",
        "tests": [
            "test_a_helper_that_ends_the_process_ends_the_making_with_its_exit_code_and_no_"
            "reading (seven states: sys.exit(0), sys.exit(3) and raise SystemExit in a"
            " call; os._exit(0) and os._exit(5) in a call and while the file is loaded;"
            " passed on the reading as it was taken over and passes now)",
            "test_a_helper_that_asks_for_the_end_while_it_is_loaded_is_an_error_of_the_"
            "making (sys.exit(0), raise SystemExit and sys.exit(3) while the file is"
            " loaded: exit code 1 and no reading, by points 22 (c) and 23; SILENCES.md,"
            " B13)",
        ],
        "changed_code": False,
    },
    "24 (d)": "says when the makings are done and asks no change of a making; what this"
    " mend found for it is under for_the_coordinator",
}

NEW_TESTS = [
    "test_the_name_of_a_best_rule_is_one_of_seven_words",
    "test_only_a_def_of_the_helpers_name_in_the_helpers_file_is_taken",
    "test_a_helper_that_ends_the_process_ends_the_making_with_its_exit_code_and_no_reading"
    " (7 states; in the place of"
    " test_a_helper_that_ends_the_process_in_a_call_leaves_no_reading)",
    "test_a_helper_that_asks_for_the_end_while_it_is_loaded_is_an_error_of_the_making",
    "six states more in NO_HELPER, each a test of"
    " test_what_stands_in_the_helpers_place_and_is_no_helper_ends_the_making_with_an_error:"
    " an object with a call, a method of an object, a function of one line, a function of"
    " another file, a def of that name under the name of another file, a def of another"
    " name",
]

CHANGED_TESTS = [
    "test_what_names_no_rule_is_no_best_rule: its last part read rule10 as another rule;"
    " it reads rule2 now",
    "test_a_zero_before_the_number_of_a_rule_names_no_best_rule: its last part held that"
    " rule0, rule10, rule70, rule100 and rule8 are read; taken out (the new test holds"
    " that they name no best rule)",
    "test_what_is_no_function_of_the_file_is_no_helper: its end held that a lambda is the"
    " helper; it holds a def of the file now, at the top of the file and within a def",
    "the comments of three tests name point 24 where they named point 22 (a) or SILENCES"
    " B9",
]

KEPT_TESTS = [
    "test_a_zero_before_the_number_of_a_rule_names_no_best_rule (but for its last part)",
    "test_a_rules_word_with_anything_before_or_after_it_names_no_best_rule",
]

CASES_AND_RULES = (
    "as best rules: rule7 (L.all, U.all), rule6 (L.capillary), rule3 (U.capillary), in"
    " every case; as words that name none: prior, an empty text (two cases), rule07,"
    " rule6 with a line end. No case names rule1, rule2, rule4 or rule5 as a best rule,"
    " and none names rule0, rule8 or rule10 (read from records/cases.json and"
    " records/make_records.py; the answers of the cases were not opened)"
)

SILENCES = [
    "THE NAME OF A BEST RULE (the list, point 1; places 42, 44 and 45 of the records;"
    " a/SILENCES.md, part 2, B7, B11, parts 7 and 8). The place: protocol 4.4 and A26"
    " (22 (a)), 'the word 'rule' and digits, as the harness names its rules (rules.py:"
    " rule1 to rule7)', where rules/rules.json names rule07, rule0, rule8 or rule10 and"
    " scores.json holds an entry under the key that the word makes. Reading (a): the form"
    " decides; such a word is a name and the rows are read against its entry. Reading (b):"
    " the rules are seven, and only rule1 to rule7 name a best rule; the rows that read"
    " that number cannot be read. Taken: (b), the harder one (by (a) a pass of S1 and of S2"
    " is read against an entry that is none of the seven rules'). A26 (24 (a)) decided (b)."
    " Before this mend making A took (a) for rule0, rule8 and rule10.",
    "WHAT A FUNCTION OF THE HELPER'S FILE IS (place 46 of the records; a/SILENCES.md, B8"
    " and part 8). The place: protocol, section 5, 'function caught_nine_in_ten(spread,"
    " margin, n)'; A26 (22 (c)). Reading (a): whatever can be called under the name, or"
    " every function that def or lambda makes. Reading (b): only a function of Python that"
    " a def of the helper's file made. Taken: (b). A26 (24 (b)) decided (b). Before this"
    " mend making A took a lambda and a function that another file defines.",
    "WHICH DEF OF THE FILE IS THE HELPER (a/SILENCES.md, B12; found in this mend; NOT"
    " DECIDED BY A26). The place: A26 (24 (b)), 'taken only if it is a function of Python"
    " defined in that file (a def)', where the file defines a function under another name"
    " and puts it under the name caught_nine_in_ten. Reading (a): it is a def of the file"
    " and stands under the name: taken. Reading (b): the helper is the def that has the"
    " name itself: a def of another name is none. Taken: (b), the harder one: no reading"
    " is made with a function that the file does not define as its helper. With it: a def"
    " of that name which the file makes from a text under another file's name is none; a"
    " def within a def is a def of the file and is taken. No record of the queue and no"
    " run under the harness can reach it.",
    "A FILE THAT ASKS PYTHON FOR THE END OF THE PROCESS WHILE IT IS LOADED (a/SILENCES.md,"
    " B13; found in this mend). The place: A26 (22 (c)) and (23), 'ends the process while"
    " it is loaded ... an error and no reading', against A26 (24 (c)), 'while it is loaded"
    " or in a call, ends the making with the exit code that the helper gave, 0 among them"
    " ... No making can do otherwise'. Reading (a): point 24 (c) holds for every end while"
    " the file is loaded, sys.exit among them: the making ends with the code that the file"
    " named, 0 where it named 0. Reading (b): point 24 (c) speaks of what no making can do"
    " otherwise (os._exit); where Python hands the end to the making (sys.exit, raise"
    " SystemExit) points 22 (c) and 23 hold: an error with an exit code that is not 0."
    " Taken: (b); making A ends with exit code 1 there, as the third comparison asked and"
    " the fourth found done. The tie rule does not choose: no reading is written by either."
    " No run under the harness can reach it.",
    "A HELPER THAT ENDS THE PROCESS AND CANNOT BE STOPPED FROM IT, OR ENDS IT IN A CALL"
    " (place 47 of the records; a/SILENCES.md, B9 and B10). Reading (a): to end the process"
    " in a call is to fail in a call; the row that asked cannot be read and the others are"
    " given. Reading (b): the making ends as it is ended, with the helper's exit code, and"
    " writes no reading. Taken: (b), as making A stood since round 3. A26 (24 (c)) decided"
    " (b), with the exit code that the helper gave, 0 among them.",
    "THE NUMBER 0 IN A RULE'S WORD (a/SILENCES.md, B11; found by the first mend of this"
    " round). Reading (a): rule0 has no zero before its number and is a name by the form."
    " Reading (b): no name. The first mend took (a), as the list had it. A26 (24 (a))"
    " decided (b): rule0 is none of the seven words; making A follows.",
]

TESTS_RUN = (
    "/opt/vev/bin/python -B -m pytest -q -p no:cacheprovider test_read.py in reading/a, at"
    " nice 15 under ulimit -v 4000000 and timeout 300: 106 passed in 25.28s (91 tests when"
    " the making was taken over; 15 more now). The 30 new and changed tests on the reading"
    " as it was taken over: 7 failed, 23 passed. black -l 94 --check: 4 files would be left"
    " unchanged. Every one of the 110 cases of records/cases.json was made anew and read by"
    " a process of its own as the harness runs a making (reading/a/try_the_cases.py, 28"
    " batches of four, one process at a time): every batch ended with 0, the reading left"
    " every other file as it was, and the 110 outputs in reading/a/out have the bytes that"
    " they had when the making was taken over."
)

FOR_THE_COORDINATOR = [
    "POINT 24 IS DONE IN MAKING A. (a) One of seven words: read.py, THE_WORDS_OF_THE_RULES;"
    " rule0, rule8 and rule10 no longer name a best rule. (b) A def of the helper's file:"
    " read.py, a_def_of_the_file; a lambda and a function of another file are no helper."
    " (c) No line changed: the making ends with the helper's exit code and without a"
    " reading, as it stood; tests hold it now. The 110 outputs have the bytes they had.",
    "THREE SENTENCES OF records/FORMAT.md AS IT STANDS (SHA-256 55575d35...09704f672, 18:33"
    " UTC) DIFFER FROM POINT 24, which was written after it; A26 holds and making A follows"
    " A26. 1.3: 'its word is rule and the digits of the rule's number' and 'any other word"
    " than rule and digits names no best rule' (point 24 (a): one of seven words). 2.1: 'A"
    " name that can be called and is no function (an object with a call, a class, a"
    " built-in) is no function of that name' (point 24 (b): only a def of the file; a"
    " lambda is none). 2.1: 'A making that cannot load the helper ends with an error (an"
    " exit code that is not 0)' (point 24 (c): not where the file ends the process)."
    " records/SILENCES.md still calls its places 44 to 47 'NOT DECIDED BY A26' and takes"
    " reading (a) in place 45. Whoever next changes the records brings point 24 in.",
    "FOR POINT 24 (d), 'every planted fault that can change an output is noticed by a"
    " case': the cases of the records name only rule7, rule6 and rule3 as best rules. A"
    " fault that drops rule1, rule2, rule4 or rule5 from a making's seven words is noticed"
    " by no case, and the queue CAN write such a record: rules.best_rule may choose any of"
    " the seven (addendum 2, 1.4: 'Of equal rules the one with the lower number is the"
    " best rule'). And no case names rule0, rule8 or rule10 with an entry, so no case"
    " notices a making that still reads 'rule and digits' (the case"
    " best_rule_with_a_leading_zero notices a zero before the number only; the queue"
    " cannot write that state). Making A's own test holds all seven words and seven that"
    " are none.",
    "TWO PLACES THAT POINT 24 LEAVES OPEN, each decided the harder way in making A and"
    " written into a/SILENCES.md (B12, B13); no record of the queue and no run under the"
    " harness can reach either, so by point 24 (d) they are for the report if the two"
    " makings part there. B12: a def of another name that the helper's file puts under"
    " the name caught_nine_in_ten is no helper (the def must have the name itself); a def"
    " within a def is taken. B13: where the helper's file calls sys.exit while it is"
    " loaded, making A ends with exit code 1 and not with the code that the file named"
    " (points 22 (c) and 23), because a making can do otherwise there; with os._exit it"
    " ends with the file's code (point 24 (c)).",
    "FOR THE REPORT, by point 24 (c): 'an exit code that is not 0' of point 19 (d) does"
    " not hold where the helper ends the process past Python or in a call; making A then"
    " ends with the code that the helper gave (held by a test for 0, 3 and 5).",
    "THIS MEND WAS THE SECOND OF ROUND 4 FOR MAKING A. The first result file"
    " (19:08:20 UTC) is replaced by this one and kept as"
    " reading/mend_a_round4/second/mend_a_round4.json.as_the_first_mend_left_it.xz. What"
    " the first mend said for the coordinator about places 44 and 45 is overtaken by point"
    " 24. No process but this mend's own was started or stopped; the queue, the harness"
    " and every other run were left alone.",
    "THE ROOM UNDER reading/: 26 MB when this was written, of the 30 MB that it may hold;"
    " 29 MB at 19:31 UTC, while the cases were tried (try_the_cases.py keeps one made-up"
    " folder of about 2.7 MB at a time under reading/a/tried and removes it; the other"
    " mend's work lay beside). This mend added about 0.3 MB (mend_a_round4/second). A"
    " fifth round that tries both makings at once may touch the bound.",
]

NOT_DONE = [
    "The records were not changed (FORMAT.md, records/SILENCES.md, the cases): they are"
    " not this stage's. They do not hold point 24 yet.",
    "No case was added for point 24: making A's own tests hold it; the cases are the"
    " comparison's.",
    "harness/reading.sha256 is not written: that is the last stage's.",
    "The whole test file was not run against the reading as it was taken over: the 30 new"
    " and changed tests were (7 failed, 23 passed). The others are unchanged and passed on"
    " that reading at 19:08 UTC (91 passed, the first mend's record).",
    "A def within a def under the helper's name is not refused, and nothing else of the"
    " function is held when the file is loaded (how it takes its numbers, whether it gives"
    " a number): a function that cannot be called as the protocol names it fails in its"
    " call (point 22 (c)).",
    "sys.exit while the helper's file is loaded was left an error with exit code 1"
    " (SILENCES.md, B13); it was not turned to the code that the file named.",
    "The 84 faults that the fourth comparison planted in the making were not planted again.",
]

NOT_CHECKED = [
    "What the other making does: reading/b, make_b.json, compare/round4/for_b.md,"
    " compare/round4.json, the comparison's copies of the makings and records/answers were"
    " not opened. Of compare/round4 only for_a.md was read; the names of its files were"
    " listed.",
    "The making was not run by the harness: print_scores.py is run by nobody in this run."
    " try_the_cases.py and the tests run it as the harness does (a process of its own,"
    " started in its folder, -B, nice 15) but for the two threads.",
    "The fixed texts were not read whole again for this mend. Read: A26 from its head to"
    " the last line of point 24 (with A27, which stands between); the list; protocol 4.4"
    " (heading and the sentence on the best rule) and the sentence of section 5 that names"
    " the helper; addendum 2, the head, 1.4 and section 4; FORMAT.md, its head, 1.3, 2.1"
    " and the row of 2.11; records/SILENCES.md, places 34 to 47; harness/rules.py where it"
    " names a rule (lines 40 and 337) and print_scores.run_making where it refuses a"
    " making (by search); read.py whole; the tests of the rules and of the helper.",
    "Whether a state of the helper beyond those tried behaves as B12 and B13 say: tried"
    " are the 17 states of NO_HELPER, the 7 of ENDS_THE_PROCESS, a def at the top of the"
    " file and a def within a def.",
    "No record of the queue, no score and no file of a test eye was opened; the queue and"
    " the harness were not touched; nothing was written outside reading/.",
]

FILES = [
    A / "read.py",
    A / "test_read.py",
    A / "SILENCES.md",
    A / "conftest.py",
    A / "try_the_cases.py",
    A / "out",
    RESULT,
    HERE / "changes.diff",
    HERE / "chain.sh",
    HERE / "cases_tried.txt",
    HERE / "cases_tried.err",
    HERE / "tests_of_the_mended_reading.txt",
    HERE / "new_tests_on_the_reading_as_it_was_taken_over.txt",
    HERE / "making_taken_over.sha256",
    HERE / "making_when_the_cases_were_tried.sha256",
    HERE / "outputs_taken_over.sha256",
    HERE / "read.py.taken_over.xz",
    HERE / "test_read.py.taken_over.xz",
    HERE / "SILENCES.md.taken_over.xz",
    HERE / "silences_by_point_24.py",
    HERE / "write_result.py",
    HERE / "mend_a_round4.json.as_the_first_mend_left_it.xz",
    READING / "compare" / "round4" / "for_a.md",
    EXP1 / "COORDINATOR.md",
]

if __name__ == "__main__":
    sys.exit(main())
