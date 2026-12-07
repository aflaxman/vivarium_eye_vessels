"""Write the result of the third mend of the reading in ``reading/a`` in full, as JSON.

    write_result.py "<the last line of pytest>" "<kilobytes of reading>" "<megabytes free>"

It reads what the tools of this folder left (``outputs_held.json``,
``helper_states_of_a.json``, ``new_tests_on_the_reading_as_it_stood.txt``,
``making_before.sha256``, ``scratch_sizes.txt``). The digests are computed and the clock
is read when the file is written.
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
RESULT = READING / "mend_a_round3.json"
FILES_OF_THE_MAKING = (
    "read.py",
    "test_read.py",
    "conftest.py",
    "try_the_cases.py",
    "SILENCES.md",
)
NEW_TESTS = [
    "test_what_stands_in_the_helpers_place_and_is_no_helper_ends_the_making_with_an_error "
    "(eleven states, each a test)",
    "test_the_helper_is_loaded_before_a_row_is_read_whatever_the_records_hold (three states)",
    "test_what_is_no_function_of_the_file_is_no_helper",
    "test_a_helper_that_fails_in_a_call_makes_the_row_that_asked_a_row_that_cannot_be_read",
    "test_a_helper_that_fails_in_a_call_leaves_the_making_its_exit_code_and_its_reading",
    "test_a_helper_that_ends_the_process_in_a_call_leaves_no_reading",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    last_line_of_pytest, kilobytes, free = sys.argv[1], sys.argv[2], sys.argv[3]
    held = json.loads((HERE / "outputs_held.json").read_text())
    states = json.loads((HERE / "helper_states_of_a.json").read_text())
    failed_before = [
        line.split("::")[1].split(" - ")[0]
        for line in (HERE / "new_tests_on_the_reading_as_it_stood.txt")
        .read_text()
        .splitlines()
        if line.startswith("FAILED")
    ]
    before = {}
    for line in (HERE / "making_before.sha256").read_text().splitlines():
        digest, name = line.split("  ")
        before[name] = digest
    now = {name: sha256(MAKING / name) for name in FILES_OF_THE_MAKING}
    sizes = [
        int(line.split("\t")[0])
        for line in (HERE / "scratch_sizes.txt").read_text().splitlines()
    ]
    assert held["of_those_with_other_bytes_now"] == [], "an output that stood has changed"
    assert len(failed_before) == 9, failed_before

    def of_state(state: str) -> str:
        found = states[state]
        first = found["on the records of all_pass"]
        second = found["on the same records without scores.json"]

        def said(one: dict) -> str:
            wrote = "a reading" if one["wrote_a_reading"] else "no reading"
            return f"exit code {one['exit_code']}, {wrote}"

        return (
            f"on the records of all_pass: {said(first)}; on the same records without "
            f"scores.json: {said(second)}"
        )

    in_three_sentences = (
        "Both points of the list were read against the texts and the reader is right, and "
        "points 22 (c) and 23 of A26 (17:08 and 17:40 UTC; the list, which knows 21 points, "
        "still calls the place not decided) decide the same: a file in the helper's place whose "
        "name caught_nine_in_ten is no function, and one that ends the process while it is "
        "loaded, are a helper that cannot be loaded, and the mended making (read.frozen_helper, "
        "one function and one import) now ends with exit code 1 and writes no reading in "
        "each, whatever the records hold, where before it went on and gave S1 'pass' in the "
        "first state and ended with exit code 0 in the second. Eighteen tests are new ("
        + last_line_of_pytest
        + "; nine of them fail on the reading as it stood), black passes, SILENCES.md has the "
        "twenty-three points of A26 and the forty-three places of the records, and the reading "
        "ran on all "
        + str(held["cases"])
        + " cases made anew: the "
        + str(held["stood_before"])
        + " outputs that stood have the bytes they had and the two new cases give what the "
        "list says by construction. Left for the coordinator, none of it a state that can "
        "arise under the harness: a helper that was loaded and ends the process in a call "
        "still ends the making with exit code 0 and no reading (not on the list, both makings "
        "alike by the comparison, not changed); only a function written in Python counts as "
        "the function; and the words 'not decided by A26' in the records lag behind points 22 "
        "and 23."
    )
    silences = [
        "What 'a helper that cannot be loaded' covers (the list, point 1; place 43 of the "
        "records). Reading (a): only a file that is not there or cannot be read as Python. "
        "Reading (b): also a file that ends in an error or ends the process while it is "
        "loaded, and one that gives no function caught_nine_in_ten (no such name, or a name "
        "that is no function). Taken: (b), the harder one: by (a) a making goes on without "
        "the helper and a row in which every difference counts is given its word. A26, point "
        "22 (c), decided it so at 17:08 UTC: 'A helper that loads without its function, or "
        "that ends the process while it is loaded, is a helper that cannot be loaded: an "
        "error and no reading.' Point 23 (17:40 UTC): 'Nothing is turned.' Making A read (a) "
        "in two states before this round and is mended.",
        "What a function of the file is (a/SILENCES.md, B8; found on the way; A26 does not "
        "say). Reading (a): whatever can be called under the name caught_nine_in_ten is the "
        "helper. Reading (b): only a function written in Python (def, or lambda in one "
        "line); a class, a built-in or another object that can be called is none. Taken: "
        "(b), the harder one: by (a) a reading is made with what is no function of the file "
        "and rows are given their words. Tests of making A hold a class, an object of "
        "functools.partial and the built-in max. Under the harness it cannot arise.",
        "A helper that was loaded and ends the process in a call (a/SILENCES.md, B9; found on "
        "the way; NOT DECIDED BY A26, whose point 22 (c) speaks of 'ends the process while "
        "it is loaded' and of 'fails in a call ... the error printed'). Reading (a): to end "
        "the process is to fail in a call: the row that asked cannot be read and the other "
        "rows are given. Reading (b): it is no error that can be printed: the making ends "
        "there and writes no reading. Taken: (b), the harder one: no row is given a word by "
        "a reading that the helper tried to end. The making ends as the function ends it, "
        "with exit code 0 where the function names 0; the tie rule does not choose between "
        "that and an exit code that is not 0 (no word hangs on it), and it was left as it "
        "stood because the list does not ask it and the comparison found both makings to "
        "end alike there. Under the harness it cannot arise.",
        "A file in the helper's place that ends the process past Python, with os._exit "
        "(a/SILENCES.md, B10; found on the way; no text speaks). Nothing in the process can "
        "hold it: the making ends as the file ends it and writes no reading, with exit code "
        "0 if the file names 0 (tried: "
        + of_state(
            "the file ends the process past Python with exit code 0 while it is loaded"
        )
        + "). The other reading, a first load in a process of its own that could tell it, is "
        "not built. No word hangs on it. Under the harness it cannot arise.",
        "What the function gives (a/SILENCES.md, B4; A26, point 22 (c), for a call that "
        "fails). It is taken as Python's float takes it: what is not finite is null (place "
        "6 of the records), what float refuses is an error of the call (the row that asked "
        "cannot be read, the other rows are read), and a text that reads as a number would "
        "be taken for that number (tried: "
        + of_state("the function gives a text that reads as a number")
        + "). The other reading, that only a number is a number and such a call has failed, "
        "is not built, though it is the harder one in that the row that asked would have no "
        "word: no point of a list asks it, no word of a row reads the number, the frozen "
        "helper gives a float, and it is one line (Power.caught) if the coordinator asks it of "
        "both makings.",
        "What names a best rule (place 42 of the records; a/SILENCES.md, B7; no line changed "
        "in this round). Reading (a): an entry of the scores under the key that the word "
        "makes decides, so S1 and S2 are read against the prior by sample. Reading (b): what "
        "is no rule is no best rule, and the rows that read that number cannot be read. "
        "Taken: (b), the harder one, since round 2. A26, point 22 (a), decided it so at "
        "17:08 UTC; the new case best_rule_is_the_prior shows it and making A gives its "
        "answer.",
        "The full list of making A is reading/a/SILENCES.md: the forty-three places of the "
        "records as A26 decided them (part 2), fifteen places found while the making was "
        "written (A1 to A15) and ten found on the way of the three mends (B1 to B10).",
    ]
    tests_run = (
        "/opt/vev/bin/python -B -m pytest -p no:cacheprovider -q test_read.py in reading/a, at "
        "nice 15 under ulimit -v 4000000 and timeout 300: "
        + last_line_of_pytest
        + " (71 tests before and 89 now: eighteen are new, in six functions; no test that "
        "stood was changed). The same test file against the reading as it stood (read.py "
        "with SHA-256 "
        + before["read.py"]
        + ", put with the tests into a folder at the depth of the making and removed again): "
        "9 failed, 80 passed (mend_a_round3/new_tests_on_the_reading_as_it_stood.txt); the "
        "nine are the six states of the first new test in which the name is no function or "
        "the file ends the process with exit code 0 or without one, the two such states of "
        "the test on 'whatever the records hold', and the test in the caller's own process. "
        "/opt/vev/bin/black -l 94 --check passes on read.py, test_read.py, conftest.py, "
        "try_the_cases.py and the tools of mend_a_round3. try_the_cases.py ran the reading on "
        "all "
        + str(held["cases"])
        + " cases, each made anew by records/make_records.py, as the harness runs a making "
        "(a process of its own, started in reading/a, nice 15, the frozen helper called for "
        "real), with exit code 0 each time and no other file of the made-up folder, of the "
        "records or of reading/a changed by it. That took two runs: 89 cases in the first "
        "and the 19 others in a second, because the tool's own check stopped two batches of "
        "the first: the maker edited reading/a/SILENCES.md while they ran, and the tool holds "
        "every file of reading/a against its digest around each case. The two cases at which "
        "it stopped (S4K_depth_did_not_call, edge_run_missing_two_seeds) and the 17 after "
        "them ran when no file of reading/a changed any more; read.py had the bytes it has "
        "now in both runs (mend_a_round3/cases_tried.txt, cases_tried.err). The records had "
        "the same digests before and after (FORMAT.md 4cb3a3b1..., SILENCES.md ae5e7640..., "
        "cases.json 755bc522..., make_records.py 27310173..., at 17:34 and at 17:59 UTC). "
        "mend_a_round3/look_at_the_outputs.py then held the "
        "two new cases against what the list and CHANGED_BY_A26.md, part 7.4, say by "
        "construction: both hold. Of the "
        + str(held["stood_before"])
        + " outputs that stood, "
        + str(len(held["of_those_with_other_bytes_now"]))
        + " have other bytes now. mend_a_round3/helper_states_of_a.py ran a copy of the "
        "mended read.py as the harness runs a making (nice 15, two threads) from a place "
        "where another file stands for the helper, in "
        + str(len(states))
        + " states, each on the records of all_pass and on the same records without "
        "scores.json (mend_a_round3/helper_states_of_a.json)."
    )
    for_the_coordinator = [
        "A26 HAS TWENTY-THREE POINTS, AND POINTS 22 AND 23 DECIDE WHAT THE LIST LEAVES OPEN. "
        "The list of round 3 (17:28 UTC) speaks of 21 points and says of places 42 and 43 "
        "that 'the coordinator confirms or turns' them. Point 22 (17:08 UTC) decides both: (a) "
        "the name of a best rule is 'rule' and digits, which is what making A took (B7) and "
        "the answer of the case best_rule_is_the_prior; (c) a helper that loads without its "
        "function or ends the process while it is loaded cannot be loaded, which is point 1 "
        "of the list. Point 23 (17:40 UTC) says that both choices stand and that 'making A "
        "has these two to change'. They are changed.",
        "WHERE THE RECORDS LAG BEHIND A26 (in words, in no rule): the head of "
        "records/FORMAT.md ('two places that it does not decide') and places 42 and 43 of "
        "records/SILENCES.md ('NOT DECIDED BY A26') were written between 17:04 and 17:21 UTC "
        "and do not know points 22 and 23. No rule of FORMAT.md (SHA-256 4cb3a3b1...5cd0f9) "
        "was found to differ from A26. Whoever next changes the records may bring these words "
        "to point 22; making A's SILENCES.md says it in part 1.",
        "NOT DECIDED BY A26, AND NOT CHANGED (a/SILENCES.md, B9): a helper that was loaded "
        "and ends the process in a call (the function calls sys.exit(0)). Making A ends as "
        "the function ends it: "
        + of_state("the function ends the process with exit code 0 in a call")
        + " (there no row asks for a number, and seven rows that cannot be read are written). "
        "The list does not name the state though the comparison tried it, and "
        "compare/round3/helper_states.json marks the two makings as ending alike there. "
        "Point 22 (c) can be read two ways for it: 'fails in a call' (the row that asked "
        "cannot be read, the others are given) or, as for a helper that ends the process "
        "while it is loaded, 'an error and no reading'. What stands gives no word to any row "
        "and so is not the easier reading, but 'exit code 0 and no reading' is a pair that no "
        "sentence asks. If the coordinator wants an error there, it is three lines in making "
        "A (Power.caught and the row's except); if the row is to be unreadable and the others "
        "given, two lines. Either way both makings would change.",
        "TWO MORE STATES ON WHICH TWO MAKINGS COULD PART, none under the harness (B8, B10): "
        "(1) making A takes only a function written in Python (def or lambda) for the "
        "function; a class, a built-in (caught_nine_in_ten = max) or an object of "
        "functools.partial under that name ends the making with an error and no reading. The "
        "comparison tried a number under that name only. (2) A file that ends the process "
        "with os._exit(0) ends making A with exit code 0 and no reading; nothing in the "
        "process can hold that.",
        "a/read.py is another file than the one the third comparison copied: SHA-256 "
        + now["read.py"]
        + " (before: "
        + before["read.py"]
        + "). The change is read.frozen_helper and the line 'import types', nothing else; "
        "mend_a_round3/changes.diff has it. No output of any case changed by it.",
        "a/conftest.py changed too, and no point of the list asks it: the folder of a test "
        "now goes when that test has ended. Before, one run of the tests left every planted "
        "folder below reading/a until its end: "
        + str(round(sum(sizes) / 1024, 1))
        + " MB in all by the sizes measured in this round (mend_a_round3/scratch_sizes.txt; "
        "76 KB a planted folder), which the bound of 30 MB for reading does not bear at 28.5 "
        "MB. Now at most "
        + str(max(sizes))
        + " KB lie there at a time. The file's SHA-256 is "
        + now["conftest.py"]
        + " (before: "
        + before["conftest.py"]
        + ").",
        "FOR THE STAGE THAT WRITES harness/reading.sha256: the making is reading/a/read.py; "
        "its folder holds read.py, test_read.py, conftest.py, try_the_cases.py, SILENCES.md "
        "and out/ with one file a case ("
        + str(held["outputs"])
        + "). protocol/power_of_the_rule.py has to be named (A26, point 15); its SHA-256 was "
        "f1b6694c...dc485e when this was written, the one of the protocol, 12.8. "
        "reading/mend_a_round1/, mend_a_round2/ and mend_a_round3/ are work folders of the "
        "three mends and no part of the making.",
        "THE BOUND OF 30 MB: reading stood at 28.5 MB when this round began (du, about 17:37 "
        "UTC) and at 22.6 MB a few minutes later (compare/round1 went from 11.9 MB to 3.4 "
        "MB: the coordinator moved its made-up folders out at 17:40 UTC, A26, point 23). When "
        "this was written it held "
        + kilobytes
        + " KB; reading/a 3.9 MB, mend_a_round3 under 0.2 MB. Free on the disk: "
        + free
        + " MB.",
        "The planted fault that the list says no case can notice (a d_i of exactly 0 counts) "
        "was worked again: with one d_i at 0 and none below, twice the standard deviation is "
        "least where the others are equal, and is then 1.73 times the mean for three d_i and "
        "1.12 times for five, so the third condition of 'counts' fails whatever the first "
        "says. No output can change by it, and nothing was changed for it.",
    ]
    result = {
        "what": (
            "making A of the reading of experiment 3D-1 (reading/a), mended from the list of "
            "the third comparison (compare/round3/for_a.md) and held against points 21 to 23 "
            "of amendment A26 of the coordinator"
        ),
        "written": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "result_file": str(RESULT),
        "in_three_sentences": in_three_sentences,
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
                **before,
                "kept": (
                    "read.py as mend_a_round3/read.py.as_it_stood.xz; the three files of code "
                    "are made again and held against these digests by "
                    "mend_a_round3/what_changed.py, which writes mend_a_round3/changes.diff; "
                    "the comparison's copy of read.py as it stood is compare/round3/a/read.py"
                ),
            },
            "files_changed": sorted(name for name in now if now[name] != before[name]),
        },
        "by_point_of_the_list": {
            "1": {
                "point": (
                    "a file in the helper's place that does not give the function: the making "
                    "ends with an error and writes no reading (two states)"
                ),
                "the_text": (
                    "A26, point 19 (d): 'A HELPER THAT CANNOT BE LOADED "
                    "(protocol/power_of_the_rule.py): the making ends with an error (an exit "
                    "code that is not 0) and writes no reading.' Point 21 (c): 'the helper is "
                    "loaded before a row is read, also where no difference would need a number "
                    "of it and where no row can be read.' Point 22 (c), 17:08 UTC: 'A helper "
                    "that loads without its function, or that ends the process while it is "
                    "loaded, is a helper that cannot be loaded: an error and no reading "
                    "(points 19 (d) and 21 (c)). A helper that was loaded and then fails in a "
                    "call makes the row that asked for it a row that cannot be read (point 12: "
                    "the fixed sentence, the error printed); the making reads the other rows.' "
                    "Protocol, section 5, what a 'no' is worth: 'It is found by simulating the "
                    "test: protocol/power_of_the_rule.py, function caught_nine_in_ten(spread, "
                    "margin, n)'. FORMAT 2.1: 'The helper is the function caught_nine_in_ten "
                    "of that file: it is not loaded either where the file gives no function of "
                    "that name, or ends in an error or ends the process while it is loaded'. "
                    "Addendum 2, the head (the tie rule) and section 4, point 4."
                ),
                "the_reader_is_right": True,
                "changed": (
                    "read.frozen_helper: an end of the process while the file is loaded "
                    "(SystemExit, with whatever exit code or none) is caught and raised as an "
                    "ImportError that names the file; and what the file gives under the name "
                    "caught_nine_in_ten has to be a function written in Python "
                    "(types.FunctionType), else an ImportError that names the file, also where "
                    "the file has no such name. The error is raised by Power() before a row is "
                    "read, whatever the records hold, so the making ends with exit code 1 and "
                    "writes nothing. One import (types). Nothing else of read.py changed."
                ),
                "the_two_states": {
                    "the name is no function (caught_nine_in_ten = 0.1)": {
                        "before": (
                            "exit code 0 and a reading: S1 'pass', the six other rows 'a "
                            "record has a form that the harness does not write'"
                        ),
                        "now": of_state("caught_nine_in_ten is no function (a number)"),
                    },
                    "the file ends the process with exit code 0 while it is loaded": {
                        "before": "exit code 0, no reading",
                        "now": of_state(
                            "the file ends the process with exit code 0 while it is loaded"
                        ),
                    },
                },
                "tests": [
                    "test_what_stands_in_the_helpers_place_and_is_no_helper_ends_the_making_"
                    "with_an_error: eleven states as the harness runs a making; six fail "
                    "before (the name is a number, a class, an object that can be called, a "
                    "built-in; the file ends the process with exit code 0, or names none), "
                    "five pass before and after",
                    "test_the_helper_is_loaded_before_a_row_is_read_whatever_the_records_hold: "
                    "the records without scores.json; two states fail before, one passes "
                    "before and after",
                    "test_what_is_no_function_of_the_file_is_no_helper: in the caller's own "
                    "process an error that names the file, never an end of the process (fails "
                    "before)",
                ],
                "silence": (
                    "a/SILENCES.md: place 43 in part 2, place 38, B3, the first line of part "
                    "6, and B8 for what a function is"
                ),
            },
            "2": {
                "point": "SILENCES.md and the tests follow point 1",
                "the_reader_is_right": True,
                "changed": (
                    "a/SILENCES.md: the head names the nine times of A26 and its twenty-three "
                    "points (the list says 21; points 22 and 23 were added at 17:08 and 17:40 "
                    "UTC); part 1 has the digest of FORMAT.md as it stands and says where the "
                    "records lag behind point 22; part 2 has the forty-three places (42: what "
                    "names a best "
                    "rule, B7; 43: what a helper that cannot be loaded covers); place 35 names "
                    "points 21 (a) and 22 (b); place 38, B3 and B4 say what 'cannot be loaded' "
                    "covers and what an error in a call is; B7 has what point 22 (a) decided "
                    "and its case; part 6 is new, with B8 to B10. test_read.py: six new test "
                    "functions at its end (eighteen tests), a test for each of the two states "
                    "of point 1 among them."
                ),
            },
        },
        "by_point_of_A26": {
            "21 (a)": "no line changed: point 19 (a) is read row by row "
            "(Records.not_read_because asks the numbers that the row reads). Held by "
            "test_a_best_rule_without_a_score_is_read_as_no_best_rule (a number that S1 alone "
            "reads leaves S2 'pass') and by the case best_rule_without_a_number",
            "21 (b)": "no line changed: an empty text names no rule. Held by "
            "test_what_names_no_rule_is_no_best_rule (with an entry under '_L.all') and by the "
            "cases best_rule_is_an_empty_text and best_rule_is_an_empty_text_with_an_entry "
            "(new): "
            + held["held_of_the_new_cases"]["best_rule_is_an_empty_text_with_an_entry"],
            "21 (c)": "no line changed for a file that is not there (Power() stood before the "
            "rows already); the two states of point 1 are now errors before a row is read as "
            "well. Held by "
            "test_the_helper_is_loaded_before_a_row_is_read_whatever_the_records_hold",
            "21 (d)": "nothing to do: making A opens no answer of a case",
            "22 (a)": "no line changed: the name of a best rule is 'rule' and digits "
            "(read.THE_WORD_OF_A_RULE, since round 2). Held by "
            "test_what_names_no_rule_is_no_best_rule (prior, best, rule, Rule7, 'rule7 ', "
            "rule7a name none; rule10 is read) and by the case best_rule_is_the_prior (new): "
            + held["held_of_the_new_cases"]["best_rule_is_the_prior"],
            "22 (b)": "no line changed: no number is also an infinite value, NaN, a truth "
            "value, a text and an entry that is no object. Held by "
            "test_a_best_rule_without_a_score_is_read_as_no_best_rule (absent, NaN, infinite, "
            "'0.4', true; the entries null, [0.3], 'rule7', 0.3)",
            "22 (c)": "first sentence: changed in this round, point 1 of the list. Second "
            "sentence: no line changed; new tests hold it: "
            "test_a_helper_that_fails_in_a_call_makes_the_row_that_asked_a_row_that_cannot_be"
            "_read (every row that asked has the fixed sentence and the error is printed; "
            "every other row is the one that a working helper gives, to the last key) and "
            "test_a_helper_that_fails_in_a_call_leaves_the_making_its_exit_code_and_its_reading",
            "23": "done: 'making A has these two to change' (the two states of point 1 of "
            "the list). Its sentence for the report, that a helper which fails in a call leaves "
            "the row without a word and with the third sentence though the record is as the "
            "harness writes it, is what making A does (B4)",
        },
        "helper_states": {
            "how": (
                "mend_a_round3/helper_states_of_a.py: a copy of the mended read.py run as the "
                "harness runs a making, from a place where the file named stands for "
                "protocol/power_of_the_rule.py; the frozen helper is not touched"
            ),
            "states": states,
        },
        "tests": {
            "last_line_of_pytest": last_line_of_pytest,
            "failed_on_the_reading_as_it_stood_and_pass_now": failed_before,
            "new": NEW_TESTS,
            "changed": [],
            "largest_folder_of_a_test_in_kilobytes": max(sizes),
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
            "No change for a helper that was loaded and ends the process in a call (B9): the "
            "list does not ask it, no text decides it, and the comparison found the two "
            "makings to end alike there. It is said to the coordinator.",
            "No first load of the helper in a process of its own, which alone could tell a "
            "file that ends the process with os._exit (B10).",
            "The records were not changed: they are not this stage's. Their words 'not "
            "decided by A26' at places 42 and 43 and in the head of FORMAT.md lag behind "
            "points 22 and 23.",
            "SILENCES.md as it stood before this round was not kept as a copy; its SHA-256 "
            "was (" + before["SILENCES.md"] + "), and the places that changed are named "
            "under by_point_of_the_list, 2. The three files of code as they stood are made "
            "again and held against their digests by mend_a_round3/what_changed.py.",
            "harness/reading.sha256 is not written: that is the last stage's.",
        ],
        "not_checked": [
            "What the other making does in the states of B8 to B10 and with a text that reads "
            "as a number: reading/b, make_b.json, compare/round3/for_b.md, "
            "compare/round3.json, the comparison's copies of the makings and records/answers "
            "were not opened. Of compare/round3/helper_states.json only the entries of making "
            "A and the mark 'the_two_end_alike' of each state were printed, by a line of "
            "Python; nothing else of that file was looked at.",
            "The making was not run by the harness: print_scores.py is run by nobody in this "
            "run. try_the_cases.py and the tests run it as the harness does but for the two "
            "variables of the threads; helper_states_of_a.py sets them.",
            "Read again for this round: A26 to its last line (points 1 to 23) and A27; "
            "addendum 2, the head, 1.5, 2, 3, 4, 6.3 and the table of section 9; the "
            "protocol, sections 5 and 6, 12.7 and 12.8; addendum 1, A.9, A.10 and A.15; "
            "A22 and A23 of the coordinator; the harness's README, section 9, the paragraph "
            "for the two makers; print_scores.run_making; FORMAT.md whole; places 1 and 31 to "
            "43 of the records' SILENCES.md; CHANGED_BY_A26.md, part 7; the frozen helper. "
            "Not read again in this round, because no point of the list rests on them: the "
            "protocol, 3.6 and 4.2; addendum 1, A.13, section C, E.4 and E.6; A15, A16, A18, "
            "A19, A21, A24 and A25 of the coordinator; harness/DEPARTURES.md; the code of the "
            "harness that writes the records.",
            "The eighty-two faults that the comparison planted in the making as it stood were "
            "not planted again in the mended one.",
        ],
        "refused_by_a_safeguard": "Nothing was refused.",
        "files": [
            str(MAKING / "read.py"),
            str(MAKING / "test_read.py"),
            str(MAKING / "conftest.py"),
            str(MAKING / "SILENCES.md"),
            str(MAKING / "try_the_cases.py"),
            str(MAKING / "out"),
            str(HERE / "changes.diff"),
            str(HERE / "what_changed.py"),
            str(HERE / "read.py.as_it_stood.xz"),
            str(HERE / "making_before.sha256"),
            str(HERE / "new_tests_on_the_reading_as_it_stood.txt"),
            str(HERE / "helper_states_of_a.py"),
            str(HERE / "helper_states_of_a.json"),
            str(HERE / "cases_tried.txt"),
            str(HERE / "cases_tried.err"),
            str(HERE / "look_at_the_outputs.py"),
            str(HERE / "outputs_before.sha256"),
            str(HERE / "outputs_held.json"),
            str(HERE / "measure_scratch.py"),
            str(HERE / "scratch_sizes.txt"),
            str(HERE / "write_result.py"),
            str(RESULT),
        ],
    }
    RESULT.write_text(json.dumps(result, indent=1) + "\n")
    print(result["written"], RESULT, RESULT.stat().st_size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
