"""Write the result of the fourth mend of making A: ``reading/mend_a_round4.json``.

    write_result.py

The digests, the counts and the words of the cases are taken from the files as they stand
when this runs. Where a file does not bear out a sentence below, it ends with an error and
writes nothing.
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
A = READING / "a"
RESULT = READING / "mend_a_round4.json"
MAKING = ("read.py", "test_read.py", "SILENCES.md", "conftest.py", "try_the_cases.py")
NEW_CASES = ["best_rule_with_a_leading_zero", "best_rule_with_a_line_end"]
NO_SUCH_FORM = "a record has a form that the harness does not write"
READ_AS_IT_STOOD = "46f0c30f4a95a7bde4ae9dd468ed28f1315cb30ea4fd1785696849cb1144b64c"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digests_of(name: str) -> dict[str, str]:
    """A list of digests as ``sha256sum`` prints it, by the name of each file."""
    found = {}
    for line in (HERE / name).read_text().splitlines():
        digest, path = line.split("  ")
        found[path.removeprefix("a/")] = digest
    return found


def lines_of(name: str) -> list[str]:
    return (HERE / name).read_text().splitlines()


def facts() -> dict[str, Any]:
    """What the files of this round say, held against each other."""
    before = digests_of("making_before.sha256")
    tried_with = digests_of("making_when_the_cases_were_tried.sha256")
    now = {name: sha256(A / name) for name in MAKING}
    assert before["read.py"] == READ_AS_IT_STOOD
    assert now == tried_with, "the making is another than the one that read the cases"
    changed = sorted(name for name in MAKING if now[name] != before[name])
    assert changed == ["SILENCES.md", "read.py", "test_read.py"], changed
    held = json.loads((HERE / "outputs_held.json").read_text())
    assert held["cases"] == held["outputs"] == 110 and held["outputs_that_stood"] == 108
    assert held["outputs_that_stood_and_have_other_bytes_now"] == []
    assert held["new_cases"] == NEW_CASES
    # for place 45: no reading of a case names another rule than one of the seven
    rules = held["words_of_a_best_rule_that_an_output_names"]
    assert rules and all(re.fullmatch("rule[1-7]", rule) for rule in rules), rules
    # the first run: four batches of sixteen, then stopped by its maker in the fifth
    ends = lines_of("cases_tried.err")
    assert ends[1:] == ["batch ended with 0"] * 4 + ["Terminated"], ends
    # the second run: the cases that were left, four to a batch
    again = lines_of("cases_tried_again.err")
    assert again[1].startswith("42 cases were left: "), again[1]
    batches = again[2:-1]
    assert len(batches) == 11, again
    assert all(line.startswith("batch ended with 0 (") for line in batches), again
    tried = [line.split(": ")[0] for line in lines_of("cases_tried.txt")]
    assert len(tried) == 110 and sorted(tried) == sorted(held["words"]), tried
    stood = lines_of("new_tests_on_the_reading_as_it_stood.txt")
    assert stood[-1].startswith("1 failed, 1 passed, 89 deselected"), stood[-1]
    assert any(
        line.startswith("FAILED test_read.py::test_a_zero_before_the_number_of_a_rule")
        for line in stood
    )
    tests = lines_of("tests_of_the_mended_reading.txt")
    assert tests[-1].startswith("91 passed"), tests[-1]
    black = lines_of("black.txt")
    assert black[-1].endswith("files would be left unchanged."), black
    leading_zero = json.loads((A / "out" / f"{NEW_CASES[0]}.json").read_text())
    not_read = {"word": None, "not_read_because": NO_SUCH_FORM}
    assert leading_zero["S1"] == leading_zero["S2"] == not_read
    return {
        "before": before,
        "now": now,
        "held": held,
        "began": ends[0],
        "began_again": again[0],
        "ended": again[-1],
        "tests_last_line": tests[-1],
        "stood_last_line": stood[-1],
        "black_last_line": black[-1],
        "files_under_reading_a": sorted(
            path.relative_to(A).as_posix() for path in A.rglob("*") if path.is_file()
        ),
    }


def result() -> dict[str, Any]:
    f = facts()
    held = f["held"]
    folder = str(A)
    place = str(READING)
    work = str(HERE)
    return {
        "what": (
            "making A of the reading of experiment 3D-1 (reading/a), mended from the list "
            "of the fourth comparison (compare/round4/for_a.md)"
        ),
        "written": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "result_file": str(RESULT),
        "in_three_sentences": (
            "The reader is right in point 1: A26 (22 (a)) names a best rule by 'the word "
            "rule and digits, as the harness names its rules', rules.py writes a rule as "
            'f"rule{rule}" and never a zero before the number, and of the two readings '
            "the tie rule takes the harder one, so the mended making (one line of code, "
            "read.THE_WORD_OF_A_RULE) takes rule07, rule00 and rule007 for no best rule "
            "and gives S1 and S2 no word in the new case best_rule_with_a_leading_zero, "
            "where it gave both 'pass' before; rule10, rule8 and rule0 are read as before, "
            "as the list asks. Two tests are new ("
            + f["tests_last_line"]
            + "; the test of point 1 fails on the reading as it stood), black passes, "
            "SILENCES.md has the forty-seven places of the records and says in B7 that a "
            "zero before the number is not how rules.py writes it, and the reading ran on "
            "all 110 cases made anew: the 108 outputs that stood have the bytes they had "
            "and the two new cases give what the list says by construction. Left for the "
            "coordinator: places 44 to 47 of the records are not decided by A26, and at "
            "place 45 (rule10, rule8 and rule0 name a best rule) the harder reading, rule1 "
            "to rule7 alone, is not taken by the records, by the list or by making A; "
            "turning it changes one line here and no output of the 110 cases."
        ),
        "the_making": {
            "folder": folder,
            "files": {f"{folder}/{name}": digest for name, digest in f["now"].items()},
            "outputs": {
                "folder": f"{folder}/out",
                "files": held["outputs"],
                "sha256_of_the_list_of_their_digests": held[
                    "sha256_of_the_list_of_the_digests_of_the_outputs"
                ],
            },
            "as_it_stood_before": f["before"],
            "changed_in_this_round": ["read.py", "test_read.py", "SILENCES.md"],
            "not_changed_in_this_round": ["conftest.py", "try_the_cases.py"],
            "every_file_under_the_folder": f["files_under_reading_a"],
            "what_changed": f"{work}/changes.diff",
        },
        "by_point_of_the_list": {
            "1": {
                "point": (
                    "a rule's word with a zero before its number is taken for the name of "
                    "a best rule"
                ),
                "the_text": (
                    "A26, point 22 (a) (COORDINATOR.md, 17:08 UTC): 'THE NAME OF A BEST "
                    "RULE is the word 'rule' and digits, as the harness names its rules "
                    "(rules.py: rule1 to rule7). Any other word under best_rule names no "
                    "best rule, the prior among them (FORMAT 1.3: the prior is the best "
                    "rule of no number): the rows that read that number cannot be read. A "
                    "pass of S1 is not to be earned against a floor that reads no "
                    "volume.' harness/rules.py: 'RULES = (1, 2, 3, 4, 5, 6, 7)' (line 40), "
                    "'found[f\"rule{rule}\"] = {' (line 337), and best_rule (line 349) "
                    "chooses among the keys that begin with 'rule'. Protocol, 4.4: 'Seven "
                    "rules without learning ... The best rule for each number is the one "
                    "with the highest score on eye 6006. No test eye chooses anything.' "
                    "Addendum 2, the head: 'The tie rule: where two readings are equally "
                    "the text's, the harder one is taken. Harder means that a word the "
                    "project hopes for is harder to earn: a pass of S1, S2, S3, S4, S4-K "
                    "and S5 ...'; section 4, point 4: 'Where section 5 is silent and the "
                    "two makers read it differently, both take the harder reading (the "
                    "tie rule of the head) before the digests are written, and the report "
                    "lists every such place.' FORMAT.md, 1.3, as it stands since the "
                    "fourth comparison (the comparison's words, not A26's): 'The digits "
                    "are those of the rule's number as the harness writes it, without a "
                    "zero before it: rule07 names no rule (SILENCES.md, 44), and neither "
                    "does a rule's word with something after it.'"
                ),
                "the_reader_is_right": True,
                "why": (
                    "Point 22 (a) can be read two ways. By 'digits' alone rule07 is a "
                    "name. With 'as the harness names its rules' it is none: the harness "
                    'names a rule by f"rule{rule}" with the whole numbers 1 to 7, and '
                    "Python writes a whole number without a zero before it. A careful "
                    "reader can take either. By the first a pass of S1 and of S2 is read "
                    "from an entry that the harness cannot write, so the second is the "
                    "harder one, and the tie rule takes it. Making A's own SILENCES.md "
                    "(B7) had 'the digits of its number, as rules.py writes it', and its "
                    "code held the word against 'rule' and digits alone: the code was "
                    "wider than its sentence."
                ),
                "changed": (
                    "read.py, one line of code: THE_WORD_OF_A_RULE is "
                    're.compile("rule(0|[1-9][0-9]*)") where it was '
                    're.compile("rule[0-9]+"); the word is held whole against it as '
                    "before (fullmatch, in Records.best_rule_of). The comment above that "
                    "line and the first lines of Records.best_rule_of say so. Nothing "
                    "else of read.py changed (mend_a_round4/changes.diff)."
                ),
                "the_case_best_rule_with_a_leading_zero": {
                    "before": (
                        "S1 'pass' and S2 'pass', read against the entry rule07_L.all "
                        "(the list, 'What your making gives')"
                    ),
                    "now": held["held_of_the_new_cases"][NEW_CASES[0]],
                },
                "beside_the_case": (
                    "rule00 and rule007 are read as rule07 is: no best rule (the new "
                    "test). rule7, rule10, rule8 and rule0 are read as before."
                ),
                "test": (
                    "test_a_zero_before_the_number_of_a_rule_names_no_best_rule (new): "
                    "rule07, rule00 and rule007 as the best rule of L.all, each with an "
                    "entry and the number 0.5 under its key: S1 and S2 are exactly the "
                    "two keys of a row that cannot be read, and the five other rows are "
                    "those of the base to the last key; rule03 as the best rule of "
                    "U.capillary, which S1 alone reads: S1 cannot be read, S2 and the "
                    "five others are those of the base (A26 (21 (a))); rule0, rule10, "
                    "rule70, rule100 and rule8 are read: every row has the word of the "
                    "base and the differences from the rule name the entry under that "
                    "word. It fails on the reading as it stood (AssertionError at rule07) "
                    "and passes now."
                ),
                "a_silence": (
                    "yes: place 44 of the records, NOT DECIDED BY A26. a/SILENCES.md has "
                    "it in part 2 (44), in B7 and in part 7."
                ),
            },
            "2": {
                "point": "SILENCES.md and the tests follow",
                "the_reader_is_right": True,
                "changed": [
                    "part 2 is headed 'The forty-seven places of the records' and says "
                    "that places 44 to 47 are NOT DECIDED BY A26",
                    "place 42 names the case best_rule_with_a_line_end and points to "
                    "places 44 and 45",
                    "places 44 (the digits of a rule's word; point 1), 45 (which numbers "
                    "a rule's word may hold; B7), 46 (what a function of the helper's "
                    "file is; B8, and the records take this making's reading) and 47 (a "
                    "helper that ends the process and cannot be stopped from it; B9 and "
                    "B10) are new, one entry each",
                    'B7 says that rules.py writes a rule as f"rule{rule}", that a zero '
                    "before the number is not how rules.py writes it and that rule07 "
                    "names no best rule; and it gives both readings of place 45 and says "
                    "which is the harder one",
                    "B8, B9 and B10 name their places of the records (46, 47 (b), 47 (a))",
                    "part 1 has the SHA-256 of FORMAT.md as it stands (55575d35...04f672) "
                    "and no longer says that the records lag behind points 22 and 23; it "
                    "names the two sentences of FORMAT.md that are not A26's (1.3, a zero "
                    "before the number; 2.1, a name that can be called and is no function)",
                    "part 7 is new: what the fourth comparison changed here, what was "
                    "not changed, and B11 (the number 0 in a rule's word)",
                    "the test for point 1 is the first new test; a second new test "
                    "holds words of the kinds that the list says both makings read "
                    "alike as no rule (a line end after the word, a blank before it, a "
                    "sign, a point, a digit of another script, capital letters, and "
                    "what is no text: a number, null, a truth value, a list, an "
                    "object) and two of its own (a blank within the word; the key "
                    "rule7_L.all in the place of the word)",
                ],
            },
            "what_you_do_not_have_to_change": {
                "B8": "not changed: only a function that def or lambda makes is the "
                "helper (place 46 of the records, which take this reading)",
                "B9 and B10": "not changed: a helper that ends the process in a call, or "
                "past Python while it is loaded, ends the making without a reading "
                "(place 47)",
                "place 45": "not changed: rule10, rule8 and rule0 with an entry of their "
                "own are read ('Not asked of you here')",
            },
        },
        "by_point_of_A26": {
            "22 (a)": (
                "changed in this round, point 1 of the list: 'as the harness names its "
                "rules' is read with 'digits', so a zero before the number makes no "
                "name. 'Any other word under best_rule names no best rule' was done "
                "before and is held by test_what_names_no_rule_is_no_best_rule, by the "
                "second new test and by the cases best_rule_is_the_prior and "
                "best_rule_with_a_line_end (new): "
                + held["held_of_the_new_cases"][NEW_CASES[1]]
            ),
            "1 to 21, 22 (b), 22 (c) and 23": (
                "no line changed in this round; the 89 tests that stood pass unchanged "
                "and the 108 outputs that stood have the bytes they had"
            ),
            "points_of_A26_when_this_was_written": (
                "twenty-three; COORDINATOR.md was last written at 17:40:29 UTC and ends "
                "with point 23 (held again before this file was written)"
            ),
        },
        "tests": {
            "last_line_of_pytest": f["tests_last_line"],
            "the_new_tests_on_the_reading_as_it_stood": f["stood_last_line"],
            "failed_on_the_reading_as_it_stood_and_pass_now": [
                "test_a_zero_before_the_number_of_a_rule_names_no_best_rule"
            ],
            "new": [
                "test_a_zero_before_the_number_of_a_rule_names_no_best_rule",
                "test_a_rules_word_with_anything_before_or_after_it_names_no_best_rule "
                "(passes on the reading as it stood as well: it holds what was right)",
            ],
            "changed": [],
            "black": f["black_last_line"],
        },
        "cases": {
            "tried": held["cases"],
            "how": (
                "reading/a/try_the_cases.py: every case of records/cases.json made anew "
                "by records/make_records.py, read by a process of its own started in "
                "reading/a at nice 15, kept as reading/a/out/<case>.json; it holds that "
                "the reading left every file of the made-up folder, of the records and "
                "of reading/a as it was, but for the file of --out. In two runs. The "
                "first (mend_a_round4/chain.sh, sixteen cases to a batch) read 64 cases "
                "in four batches, each with exit code 0, and four cases of a fifth; its "
                "maker stopped it there at 19:00:44 UTC, while the next case was being "
                "read, because the machine was busy (a load of 7 on four processors; "
                "one five-seed case took more than a minute) and a batch of sixteen "
                "with the five-seed cases would not have ended within its 300 seconds. "
                "The second (chain_again.sh) "
                "read the 42 cases that were left, four to a batch, in eleven batches, "
                "each with exit code 0; the case that was being read when the first run "
                "was stopped (S4_within_both_places_five_seeds) is among them and was "
                "made and read anew. read.py had the same bytes in both runs."
            ),
            "began": f["began"],
            "began_again": f["began_again"],
            "ended": f["ended"],
            "new": held["new_cases"],
            "held_of_the_new_cases": held["held_of_the_new_cases"],
            "outputs_that_stood": held["outputs_that_stood"],
            "outputs_that_stood_and_have_other_bytes_now": held[
                "outputs_that_stood_and_have_other_bytes_now"
            ],
            "words_of_a_best_rule_that_an_output_names": held[
                "words_of_a_best_rule_that_an_output_names"
            ],
            "not_read_because": held["not_read_because"],
            "words": held["words"],
        },
        "silences": [
            "The digits of a rule's word (the list, point 1; place 44 of the records; "
            "a/SILENCES.md, part 2 (44), B7 and part 7). The place: A26 (22 (a)), 'the "
            "word 'rule' and digits, as the harness names its rules (rules.py: rule1 to "
            "rule7)', where rules/rules.json names rule07 for a number and scores.json "
            "holds an entry under the key that the word makes. Reading (a): any digits "
            "make a name, and the rows are read against that entry. Reading (b): the "
            "digits are those of the rule's number as the harness writes it "
            '(f"rule{rule}"), without a zero before it: the word names no best rule, and '
            "the rows that read that number cannot be read. Taken: (b), the harder one: "
            "by (a) a pass of S1 and of S2 is read from an entry that the harness cannot "
            "write. Making A read (a) before this round and is mended. What A26 decided: "
            "nothing; NOT DECIDED BY A26, the coordinator confirms or turns it.",
            "Which numbers a rule's word may hold (place 45 of the records; "
            "a/SILENCES.md, part 2 (45) and B7). The place: the same sentence of A26 (22 "
            "(a)) and protocol 4.4 ('Seven rules without learning'), where "
            "rules/rules.json names rule10, rule8 or rule0 and scores.json holds an entry "
            "under its key. Reading (a): the word has the form that A26 (22 (a)) gives "
            "and is a name; which rules there are is the harness's. Reading (b): the "
            "rules are seven, and only rule1 to rule7 name a best rule. Taken: (a), as "
            "the records and the list have it ('Not asked of you here'). (b) IS THE "
            "HARDER ONE AND IS NOT TAKEN: by (a) a pass of S1 and of S2 can be read "
            "against an entry that is none of the seven rules'. Not changed in this "
            "round. What A26 decided: nothing in words that name the place; the "
            "coordinator confirms or turns it.",
            "The number 0 in a rule's word (a/SILENCES.md, B11; found on the way). The "
            "place: FORMAT 1.3, 'without a zero before it', for the word rule0. Reading "
            '(a): its one digit is the number 0 as f"rule{rule}" writes it, and no zero '
            "stands before it: a name by the form. Reading (b): a zero stands where a "
            "number begins: no name. Taken: (a), as the list has it ('rule10 and rule0 "
            "are read as before'); rule00 has a zero before its number and names none. "
            "(b) is the harder one; it falls under place 45, by whose harder reading no "
            "word but rule1 to rule7 names a best rule. The harness has no rule 0.",
            "What a function of the helper's file is (place 46 of the records; "
            "a/SILENCES.md, B8; NOT DECIDED BY A26). Reading (a): whatever can be called "
            "under the name caught_nine_in_ten is the helper. Reading (b): only a "
            "function that def or lambda makes. Taken: (b), the harder one, since round "
            "3; the records take it now (FORMAT 2.1). Not changed in this round.",
            "A helper that ends the process and cannot be stopped from it (place 47 of "
            "the records; a/SILENCES.md, B9 and B10; NOT DECIDED BY A26). Reading (a): "
            "to end the process in a call is to fail in a call, the row that asked "
            "cannot be read and the others are given. Reading (b): the making ends as "
            "it is ended and writes no reading. Taken: (b); for a file that ends the "
            "process past Python nothing else can be done in the process. The tie rule "
            "does not choose between two exit codes where no reading is written. Not "
            "changed in this round.",
        ],
        "tests_run": (
            "/opt/vev/bin/python -B -m pytest -p no:cacheprovider -q test_read.py in "
            "reading/a, at nice 15 under ulimit -v 4000000 and timeout 300: "
            + f["tests_last_line"]
            + " (89 tests before and 91 now: two are new, no test that stood was "
            "changed); run again after the cases, with the making as it is fixed here. "
            "The two new tests against the reading as it stood (read.py with SHA-256 "
            + READ_AS_IT_STOOD
            + ", before the mend, 18:46 UTC): "
            + f["stood_last_line"]
            + " (mend_a_round4/new_tests_on_the_reading_as_it_stood.txt); the one that "
            "failed is the test of point 1, and the other holds what was right before. "
            "/opt/vev/bin/black -l 94 --check on read.py, test_read.py, conftest.py, "
            "try_the_cases.py and the two tools of mend_a_round4: "
            + f["black_last_line"]
            + " try_the_cases.py ran the reading on all 110 cases, each made anew by "
            "records/make_records.py, as the harness runs a making (a process of its "
            "own, started in reading/a, nice 15, the frozen helper called for real), "
            "every batch under ulimit -v 4000000 and timeout 300, and no other file of "
            "the made-up folder, of the records or of reading/a was changed by it. That "
            "took two runs: 68 cases in the first (four batches of sixteen with exit "
            "code 0 and four cases of a fifth), which its maker stopped at 19:00:44 UTC "
            "because the machine was busy and a batch of sixteen with the five-seed "
            "cases would have run out of its 300 seconds, and the 42 others in a second "
            "run, four to a batch, eleven batches with exit code 0 "
            "(mend_a_round4/cases_tried.txt, cases_tried.err, cases_tried_again.err; "
            + f["began"]
            + " to "
            + f["ended"]
            + "). The five files of the making had the bytes they have now while the "
            "cases ran. look_at_the_outputs.py: 110 outputs for 110 cases; the 108 that "
            "stood have the bytes they had; best_rule_with_a_leading_zero: "
            + held["held_of_the_new_cases"][NEW_CASES[0]]
            + "; best_rule_with_a_line_end: "
            + held["held_of_the_new_cases"][NEW_CASES[1]]
            + "."
        ),
        "for_the_coordinator": [
            "PLACE 44 (THE DIGITS OF A RULE'S WORD) IS NOT DECIDED BY A26. Making A now "
            "takes the harder reading, as the records do (FORMAT 1.3; SILENCES 44; the "
            "case best_rule_with_a_leading_zero): rule07, rule00 and rule007 name no "
            "best rule, and the rows that read that number cannot be read. If the "
            "coordinator turns it, one line of reading/a/read.py turns back "
            "(THE_WORD_OF_A_RULE), with one test and the answer of the case. The queue "
            'cannot write the state: rules.py writes f"rule{rule}".',
            "PLACE 45 (WHICH NUMBERS A RULE'S WORD MAY HOLD): THE HARDER READING IS NOT "
            "TAKEN. rule10, rule8 and rule0 with an entry of their own are read against "
            "it, by the records and by making A; the list says that both makings read "
            "such a word so. By the harder reading only rule1 to rule7 name a best rule "
            "(protocol, 4.4: 'Seven rules without learning'; rules.py: RULES is 1 to 7; "
            "the bracket of A26 (22 (a)) has 'rule1 to rule7'), and the tie rule takes "
            "the harder one where two readings are equally the text's (addendum 2, the "
            "head). The list says 'Not asked of you here', so making A "
            "did not change it; its SILENCES.md (B7, B11) says which reading is the "
            "harder one. If the coordinator turns it: the form in read.py becomes "
            "rule[1-7] (one line), two tests of making A turn (rule10 in "
            "test_what_names_no_rule_is_no_best_rule; rule0, rule10, rule70, rule100 and "
            "rule8 in the new test), place 44 and B11 fall under it, and no output of "
            "the 110 cases changes: the readings of all cases name no other rules than "
            + ", ".join(held["words_of_a_best_rule_that_an_output_names"])
            + ".",
            "TWO SENTENCES OF records/FORMAT.md ARE THE FOURTH COMPARISON'S AND NOT "
            "A26's: 1.3, 'without a zero before it: rule07 names no rule', and 2.1, 'A "
            "name that can be called and is no function (an object with a call, a "
            "class, a built-in) is no function of that name'. Making A follows both. "
            "Places 46 and 47 are as making A has them since round 3 (B8, B9, B10); "
            "nothing changed there in this round.",
            "A26 HAS TWENTY-THREE POINTS when this is written; the list of round 4 was "
            "written with all of them. No place was found where FORMAT.md as it stands "
            "(SHA-256 55575d359967879c107aa0c6b1778acfb29094d14da93f86b82b56d09704f672) "
            "and A26 differ in a rule.",
            "None of the states of places 44 to 47 can arise under the harness: "
            "rules.best_rule chooses among the keys that rules.py wrote as rule1 to "
            "rule7, and the helper is named in harness/reading.sha256 (A26 (15)).",
            "THE ONLY PROCESSES THAT THIS STAGE STOPPED WERE ITS OWN: the first run of "
            "the cases (mend_a_round4/chain.sh and the batch it had started), at "
            "19:00:44 UTC, so that the cases that were left could run in smaller "
            "batches. The queue, the harness and every other run on the machine were "
            "left alone.",
        ],
        "not_done": [
            "No change for place 45 (rule10, rule8 and rule0 are read): the list asks "
            "none and the coordinator confirms or turns it.",
            "No change for places 46 and 47 (B8, B9, B10): the list asks none.",
            "The whole test file was not run against the reading as it stood: the two "
            "new tests were. The 89 others are unchanged; they passed on that reading "
            "when it was made (mend_a_round3.json: '89 passed').",
            "The records were not changed: they are not this stage's.",
            "harness/reading.sha256 is not written: that is the last stage's.",
        ],
        "not_checked": [
            "What the other making does: reading/b, make_b.json, compare/round4/for_b.md, "
            "compare/round4.json, the comparison's copies of the makings "
            "(compare/round4/a, compare/round4/b) and records/answers were not opened. "
            "Of compare/round4 only for_a.md was read and the names of its files were "
            "listed; names.json, helper_states.json, faults.json, baseline.json, "
            "by_hand.json, as_the_harness.json, outputs.json.xz and the logs were not "
            "opened, because they may hold what the other making gives.",
            "The making was not run by the harness: print_scores.py is run by nobody in "
            "this run. try_the_cases.py and the tests run it as the harness does but for "
            "the two variables of the threads.",
            "The 84 faults that the comparison planted in the making as it stood were "
            "not planted again in the mended one.",
            "Read for this round: the list; A26 to its last line (points 1 to 23) and "
            "A27; addendum 2, the head (the tie rule) and section 4; the protocol, 4.4; "
            "addendum 1, A.13 (the prior by sample); harness/rules.py where it names a "
            "rule and chooses the best one (line 40, lines 325 to 364, and by a search "
            "every line with a rule's key); the harness's README, section 9, the "
            "paragraph for the two makers; FORMAT.md whole; the 47 places of the "
            "records' SILENCES.md; "
            "CHANGED_BY_A26.md, parts 7 and 8; the entries of three cases in cases.json; "
            "read.py whole, this making's SILENCES.md whole and the beginning of each "
            "entry of its result of round 3 (mend_a_round3.json). Not read again in this "
            "round, because the one point of the list does not rest on them: the "
            "protocol, section 5, 3.6, 4.2, section 6 and 12.7; addendum 1, A.9, A.10, "
            "A.15, section C, E.4 and E.6; addendum 2, 1.5, 2, 3, 6.3 and section 9; "
            "A15 to A25 of the coordinator; harness/DEPARTURES.md; the other code of "
            "the harness.",
            "No record of the queue, no score and no file of a test eye was opened; the "
            "queue and the harness were not touched.",
        ],
        "refused_by_a_safeguard": "Nothing was refused.",
        "files": [
            f"{folder}/read.py",
            f"{folder}/test_read.py",
            f"{folder}/SILENCES.md",
            f"{folder}/conftest.py",
            f"{folder}/try_the_cases.py",
            f"{folder}/out",
            f"{work}/changes.diff",
            f"{work}/making_before.sha256",
            f"{work}/making_when_the_cases_were_tried.sha256",
            f"{work}/outputs_before.sha256",
            f"{work}/read.py.as_it_stood.xz",
            f"{work}/test_read.py.as_it_stood.xz",
            f"{work}/SILENCES.md.as_it_stood.xz",
            f"{work}/new_tests_on_the_reading_as_it_stood.txt",
            f"{work}/tests_of_the_mended_reading.txt",
            f"{work}/black.txt",
            f"{work}/batches.txt",
            f"{work}/chain.sh",
            f"{work}/chain_again.sh",
            f"{work}/cases_tried.txt",
            f"{work}/cases_tried.err",
            f"{work}/cases_tried_again.err",
            f"{work}/look_at_the_outputs.py",
            f"{work}/outputs_held.json",
            f"{work}/write_result.py",
            f"{place}/mend_a_round4.json",
        ],
    }


def main() -> int:
    found = result()
    for path in found["files"]:
        assert Path(path).exists() or path == str(RESULT), path
    RESULT.write_text(json.dumps(found, indent=1) + "\n")
    print(found["written"], RESULT, RESULT.stat().st_size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
