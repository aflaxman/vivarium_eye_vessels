"""Write the result of round 4 of the mend of the making in ``reading/b``.

    write_the_result.py        # writes reading/mend_b_round4.json

Round 4 was mended twice: a first mend was stopped after about twenty-five minutes, so
that point 24 of amendment A26 could reach it, and this second mend took its work over.
Every count is taken from the logs and the JSON files that the two left in this folder,
and every digest is computed here. The clock is read when the file is written.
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
MAKING = READING / "b"
RESULT = READING / "mend_b_round4.json"
THREE_FILES = ("read.py", "test_read.py", "SILENCES.md")
PARTS_OF_THE_TESTS = ("tests_part_0_of_2.log", "tests_part_1_of_2.log")
ON_THE_FIRST_MEND = "tests_of_point_24_on_the_making_as_the_first_mender_left_it.log"
AFTER_THE_MEND = "tests_of_point_24_after_the_mend.log"


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def loaded(name: str) -> Any:
    return json.loads((HERE / name).read_text())


def text_of(name: str) -> str:
    return (HERE / name).read_text()


def last_line_with(name: str, word: str) -> str:
    lines = [line for line in text_of(name).split("\n") if word in line]
    return lines[-1].strip() if lines else ""


def failed_in(name: str) -> list[str]:
    found = re.findall(r"^FAILED test_read\.py::(\S.*)$", text_of(name), re.M)
    return sorted(set(found))


def number_before(word: str, line: str) -> int:
    """The whole number that stands before a word in a line of pytest, or 0."""
    found = re.search(rf"(\d+) {word}", line)
    return int(found.group(1)) if found else 0


def collected_in(name: str) -> int:
    """The number of tests that a log of ``pytest --collect-only -q`` names."""
    return number_before("tests collected", last_line_with(name, "tests collected"))


def digests_in(name: str) -> dict[str, str]:
    lines = text_of(name).strip().split("\n")
    return {line.split("  ")[1]: line.split("  ")[0] for line in lines}


def megabytes_below(folder: Path) -> float:
    size = sum(p.stat().st_size for p in folder.rglob("*") if p.is_file())
    return round(size / 1e6, 1)


def main() -> int:
    before = digests_in("before.sha256")
    first_mend = digests_in("as_the_first_mender_left_it.sha256")
    now = {name: sha256_of(MAKING / name) for name in THREE_FILES}
    code_now = (now["read.py"], now["test_read.py"])
    tests_ran_on_these_bytes = all(
        digest in text_of(log) for log in PARTS_OF_THE_TESTS for digest in code_now
    )
    passed = [last_line_with(log, " passed") for log in PARTS_OF_THE_TESTS]
    tests_passed = sum(number_before("passed", line) for line in passed)
    tests_failed = sum(number_before("failed", line) for line in passed)
    exit_codes = [last_line_with(log, "exit code of pytest") for log in PARTS_OF_THE_TESTS]
    collected = {
        "before round 4": collected_in("collected_before_round_4.log"),
        "after the first mend": collected_in("collected_after_the_first_mend.log"),
        "now": collected_in("collected_now.log"),
    }
    line_on_the_first_mend = last_line_with(ON_THE_FIRST_MEND, "failed")
    line_after_the_mend = last_line_with(AFTER_THE_MEND, " passed")

    run = loaded("run_cases.json")
    cases = run["cases"]
    names = list(json.loads((READING / "records" / "cases.json").read_text())["cases"])
    stood = loaded("outputs_that_stood_before.json")
    read_by_these_bytes = run["sha256_of_the_making"] == now["read.py"]
    outputs = sorted(p.stem for p in (MAKING / "out").glob("*.json"))
    new_cases = [name for name in names if name not in stood]
    slowest = max(names, key=lambda name: cases[name]["seconds"])
    states = loaded("helper_states_of_point_24.json")
    new_against_the_list = loaded("check_new_cases.json")
    new_before_and_after = loaded("compare_before.json")
    read_again: dict[str, dict[str, str]] = loaded("cases_read_again.json")
    failed_on_the_first_mend = failed_in(ON_THE_FIRST_MEND)
    failed_before_round_4 = failed_in("new_tests_on_the_making_as_it_stood.log")

    silences = [
        "WHICH WORDS ARE A RULE'S (b/SILENCES.md, B 22; the records' places 44 and 45). "
        "rules/rules.json names, for a number, a word of the form 'rule and digits' that "
        "is none of the seven, with an entry of its own in the scores: rule0, rule8, "
        "rule10, or rule07 with a zero before its number. (a) By the form that A26 (22 "
        "(a)) gave, the word is a name and the rows are read against its entry (for a "
        "zero before the number: any digits make a name). (b) Only rule1 to rule7 name a "
        "best rule. Until this round the making had (a) for the numbers and (b) for the "
        "zero. WHAT A26 DECIDED: point 24 (a): (b) in both: 'THE NAME OF A BEST RULE IS "
        "ONE OF SEVEN WORDS ... spelled exactly so. Nothing else under best_rule names a "
        "best rule'; it takes the place of 'the word rule and digits' of point 22 (a). "
        "The making now holds the seven words and asks for one of them, letter for "
        "letter.",
        "WHAT A FUNCTION OF THE HELPER'S FILE IS (b/SILENCES.md, B 23; the records' place "
        "46). The name caught_nine_in_ten of the helper's file can be called and is no "
        "function. (a) Whatever can be called under the name is the helper. (b) Only a "
        "function is. WHAT A26 DECIDED: point 24 (b): (b), and which function: 'a "
        "function of Python defined in that file (a def); a class, an object that can be "
        "called, a built-in or anything else under the name is a helper that cannot be "
        "loaded: an error and no reading'. The making takes what a def "
        "caught_nine_in_ten in the helper's file makes and nothing else.",
        "POINT 24 (b), '(a def)', AND A FUNCTION THAT lambda MAKES (b/SILENCES.md, B 23, "
        "first place). (a) 'A def' says in a word what a function of Python is, and "
        "lambda makes one too: the making reads with it. (b) Only what a def makes is "
        "taken: a lambda under the name is a helper that cannot be loaded. TAKEN: (b), "
        "the harder. The list of the fourth comparison, written before point 24, has (a) "
        "('A function that lambda makes is a function: both makings read with it, and "
        "that stands'), and the first mend of this round held (a) by a test; that test "
        "is turned. WHAT A26 DECIDED: point 24 (b) has the words '(a def)' and does not "
        "name lambda. Under the harness it cannot arise.",
        "POINT 24 (b) AND A def OF ANOTHER NAME THAT THE FILE PUTS UNDER THE NAME "
        "(caught_nine_in_ten = caught; also where the function was given the name "
        "afterwards) (b/SILENCES.md, B 23, second place). (a) It is a def of the file "
        "and stands under the name: it is taken. (b) The function caught_nine_in_ten of "
        "protocol 5 is the def of that name: it is not taken. TAKEN: (b), the harder; "
        "the making asks the name that the def gave to its code. WHAT A26 DECIDED: "
        "nothing in words that name the place. Under the harness it cannot arise.",
        "POINT 24 (b), 'defined in that file', AND A def THAT THE FILE MAKES FROM A TEXT "
        "(exec) (b/SILENCES.md, B 23, third place). (a) The text of the def stands in "
        "the file: it is taken. (b) The file has no such def: it is not taken. TAKEN: "
        "(b), the harder; the making asks whether the code was read from the helper's "
        "file. A def that the file took from another file is not defined in that file by "
        "the letter, and is not taken; a def of that name inside another def of the file "
        "is a def of that file by the letter, and is taken. WHAT A26 DECIDED: nothing in "
        "words that name the place. Under the harness it cannot arise.",
        "A HELPER THAT ENDS THE PROCESS AND CANNOT BE STOPPED FROM IT (b/SILENCES.md, "
        "B 24; the records' place 47). The file ends the process at once while it is "
        "loaded, or the function ends it in a call. (a) To end the process in a call is "
        "to fail in a call: the row that asked cannot be read and the others are given. "
        "(b) The making ends as the helper ends it, with its exit code and without a "
        "reading. The making had (b). WHAT A26 DECIDED: point 24 (c): (b): 'ends the "
        "making with the exit code that the helper gave, 0 among them, and without a "
        "reading'; 'an exit code that is not 0' of point 19 (d) does not hold in that "
        "one state, and the report says so.",
        "POINT 24 (c) AND A FILE THAT ASKS FOR THE END WHILE IT IS LOADED (sys.exit at "
        "the top of the file), which a making can stop (b/SILENCES.md, B 24, last "
        "paragraph). (a) By the letter of point 24 (c) it ends the process while it is "
        "loaded: the making ends with the exit code that the file gave, 0 among them. "
        "(b) Point 24 (c) speaks of what no making can do otherwise; here a making can, "
        "and points 22 (c) and 23 hold: a helper that cannot be loaded, 'an error and no "
        "reading'. TAKEN: (b), as before: exit code 1, also where the file asked for 0 "
        "or 3; by (a) a making would end without an error. No reading is written by "
        "either. The fourth comparison found both makings alike here. WHAT A26 DECIDED: "
        "points 22 (c) and 23 decided the state; point 24 (c) does not say that it turns "
        "them.",
    ]

    result: dict[str, Any] = {
        "what": (
            "Round 4 of the mend of making B of the reading of experiment 3D-1 "
            "(three_d/exp1/reading/b), from the list reading/compare/round4/for_b.md and "
            "from point 24 of amendment A26; the second mend of this round, which took "
            "over what the first left"
        ),
        "written": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "result_file": "three_d/exp1/reading/mend_b_round4.json",
        "in_three_sentences": (
            "Making B now does what point 24 of A26 decides: the name of a best rule is "
            "one of the seven words rule1 to rule7 and nothing else (rule0, rule8, rule10 "
            "and rule07 name none, also with an entry of their own), and the helper is "
            "taken only if what stands under the name caught_nine_in_ten is a def of that "
            "name in the helper's file, so that a class, an object with a call, a "
            "built-in, a function with arguments set, a lambda, a def of another name and "
            "a def from another file each end the making with exit code 1 and no reading. "
            "The first mend of this round (the one finding of the list: only a function "
            "is the helper) was held against the list and against point 24 and taken "
            "over, but for its reading that a lambda is the helper and that rule10 with "
            "an entry is read, which point 24 turns; a helper that ends the process "
            "leaves its exit code and no reading, as point 24 (c) says and the making "
            f"did. All {tests_passed} tests pass, black leaves both files as they are, "
            f"and all {len(names)} cases made anew are read with exit code 0: the "
            f"{len(stood)} outputs that stood have the bytes they had and the two new "
            "cases are as the list has them."
        ),
        "files": {
            **{f"three_d/exp1/reading/b/{name}": digest for name, digest in now.items()},
            "three_d/exp1/reading/b/out": f"{len(outputs)} files, <case>.json, one a case",
            "three_d/exp1/reading/mend_b_round4": (
                "what the two mends of this round used and is no part of the making. Of "
                "the first mend: before/ and before.sha256 (the making as it stood "
                "before round 4), new_tests_on_the_making_as_it_stood.log, "
                "new_tests_after_the_mend.log, tests.log, black.log, run_cases.py, "
                "run_cases_of_the_first_mender.log and .json (67 of 110 cases read when "
                "it was stopped), outputs_that_stood_before.json, compare_before.py, "
                "check_new_cases.py, helper_states_of_the_list.py and "
                "write_result_of_the_first_mend_never_run.py. Of this mend: "
                "as_the_first_mender_left_it/ and its .sha256, the two logs "
                "tests_of_point_24_*.log, part_of_the_tests.py and tests_part_0_of_2.log, "
                "tests_part_1_of_2.log, the three collected_*.log, "
                "black_after_point_24.log, run_cases.log and run_cases.json (every case "
                "read as a making is called), compare_before.json and .log, "
                "check_new_cases.json and .log, helper_states_of_point_24.py, .json and "
                ".log, write_the_result.py"
            ),
        },
        "megabytes_below_reading": megabytes_below(READING),
        "the_making_before_round_4": before,
        "the_making_as_the_first_mend_left_it": first_mend,
        "the_helper": {
            "three_d/exp1/protocol/power_of_the_rule.py": sha256_of(
                EXP1 / "protocol" / "power_of_the_rule.py"
            ),
            "note": (
                "computed here; the making holds no digest. It is the digest that the "
                "protocol names. The frozen helper has 'def caught_nine_in_ten(spread: "
                "float, margin: float, n: int) -> float' at the top of its file: a def "
                "of that name in that file."
            ),
        },
        "the_fixed_texts": {
            f"three_d/exp1/protocol/{name}": sha256_of(EXP1 / "protocol" / name)
            for name in ("protocol.md", "addendum_1.md", "addendum_2.md")
        },
        "A26_as_it_was_read": (
            "Whole, to its last line: 24 points; point 24 was added at 19:09 UTC, as this "
            "mend began. The list of round 4 was written with 23. Points 22 and 23 stand "
            "after amendment A27 in COORDINATOR.md, point 24 after them."
        ),
        "taken_over_from_the_first_mend": {
            "what_it_left": (
                "read.py bc2b23ad... (one line of the_helper changed: 'if not "
                "callable(found)' had become 'if not isinstance(found, "
                "types.FunctionType)'), test_read.py 26be932d... (196 tests, 20 of them "
                "new, all passing at 18:55 UTC), SILENCES.md aa68bc2e... (the head with "
                "47 places, B 19 completed, B 23 and B 24 new), 67 of 110 cases read, and "
                "no result file."
            ),
            "kept": [
                "the mend of point 1 of the list as far as it goes: an object with a "
                "call, a class, a built-in function, a function with some arguments set, "
                "a method of an object and a function behind functools.lru_cache are not "
                "the helper; its twelve tests of these six states stand (they run under "
                "new names with five states more)",
                "its tests of a helper that ends the process (os._exit while it is "
                "loaded and sys.exit in a call, each with the exit codes 0 and 3), with "
                "one state more (os._exit in a call)",
                "the shape of its tests: beside_another_helper, read_by, all_pass_beside, "
                "exit_codes_without_a_reading, helper_of_a_text",
                "its SILENCES.md, but for what point 24 decides: the head, B 19, B 22, "
                "B 23, B 24 and C 4 were written again, and C 5 is new",
                "its tools run_cases.py, compare_before.py and check_new_cases.py, each "
                "run as it stands; its copy of the making as it stood before round 4",
            ],
            "changed_because_point_24_asks_otherwise": [
                "a function that lambda makes was the helper, held by two tests "
                "(test_a_function_that_def_or_lambda_makes_is_the_helper, "
                "test_the_command_reads_with_a_function_that_def_or_lambda_makes): by "
                "point 24 (b) only a def is taken; the tests now hold the def alone, and "
                "the lambda stands among the states that are refused",
                "a function that the helper's file took from another file was read with "
                "(its B 23, 'not taken: the format gives the rule by what the name "
                "holds'): by point 24 (b) the function is 'defined in that file'; it is "
                "refused now",
                "rule0, rule8, rule10 and rule123 with an entry of their own were read "
                "(test_a_name_by_its_form_is_read_where_the_scores_hold_its_entry, a "
                "test of round 3 that the first mend kept): by point 24 (a) they name no "
                "best rule; the test is taken away and the four words stand in "
                "NO_WORDS_OF_A_RULE",
            ],
            "not_run_and_set_aside": (
                "write_result.py of the first mend, which was never run (no result file "
                "stood): it is kept as write_result_of_the_first_mend_never_run.py, and "
                "this file takes its place. helper_states_of_the_list.py was not run: "
                "helper_states_of_point_24.py tries its six states and ten more, on "
                "three makings."
            ),
        },
        "by_point_of_the_list": [
            {
                "point": (
                    "1. A name that can be called and is no function is taken for the helper"
                ),
                "sentences_read": [
                    "A26, point 22 (c): 'THE HELPER. A helper that loads without its "
                    "function, or that ends the process while it is loaded, is a helper "
                    "that cannot be loaded: an error and no reading (points 19 (d) and 21 "
                    "(c)).'",
                    "A26, point 23: 'a helper whose function is no function, and a helper "
                    "whose file ends the process while it is loaded, are helpers that "
                    "cannot be loaded'",
                    "A26, point 19 (d): 'the making ends with an error (an exit code that "
                    "is not 0) and writes no reading.'",
                    "protocol, section 5 (line 731): '`protocol/power_of_the_rule.py`, "
                    "function `caught_nine_in_ten(spread, margin, n)`'",
                    "FORMAT.md, 2.1: 'A name that can be called and is no function (an "
                    "object with a call, a class, a built-in) is no function of that name "
                    "(`SILENCES.md`, 46).'",
                    "addendum 2, the head (line 40): 'where two readings are equally the "
                    "text's, the harder one is taken'; section 4, point 4 (line 287): "
                    "'Where section 5 is silent and the two makers read it differently, "
                    "both take the harder reading (the tie rule of the head) before the "
                    "digests are written, and the report lists every such place.'",
                    "A26, point 24 (b), written after the list: 'THE HELPER IS A "
                    "FUNCTION: what stands under the name caught_nine_in_ten in "
                    "protocol/power_of_the_rule.py is taken only if it is a function of "
                    "Python defined in that file (a def); a class, an object that can be "
                    "called, a built-in or anything else under the name is a helper that "
                    "cannot be loaded: an error and no reading (points 19 (d), 21 (c), 22 "
                    "(c)).'",
                ],
                "the_reader_is": (
                    "right, and point 24 (b) now decides the place in the same sense and "
                    "further: in the four states of the list the making gave exit code 0 "
                    "and a reading, and the text asks an error and no reading. In one "
                    "sentence the list asks less than point 24 does ('A function that "
                    "lambda makes is a function: both makings read with it, and that "
                    "stands'): point 24 (b) has '(a def)', and the lambda is refused now."
                ),
                "what_changed": (
                    "read.py, the_helper and the new is_the_def_of: what stands under the "
                    "name (vars of the loaded file, not getattr) is taken only if it is a "
                    "function of Python (types.FunctionType) whose code was read from the "
                    "helper's file (co_filename is the file that was loaded) and whose "
                    "def has the name caught_nine_in_ten (co_name). Anything else: "
                    "HelperNotLoaded, the error printed, exit code 1, nothing written, "
                    "before a row is read. The first mend had the first of the three "
                    "conditions; this mend added the other two."
                ),
                "tests_added_or_changed": [
                    "test_a_name_that_can_be_called_and_is_no_def_of_the_file_is_not_the_"
                    "helper, eleven states in memory: the six of the first mend and a "
                    "function that lambda makes, a def of another name, a def of another "
                    "name that was given the name, a def of that name in another file, a "
                    "def of that name made from a text. Each can be called as the helper "
                    "is called and gives a number; the helper is not loaded, and no "
                    "reading is made of a record that passes or of one of which no row "
                    "can be read",
                    "test_with_a_name_that_is_no_def_of_the_file_the_command_ends_with_"
                    "exit_code_1, the same eleven states by the command, each on two "
                    "records: exit code 1, no file of --out, the record untouched, the "
                    "helper's file named in what is printed",
                    "test_what_a_def_of_that_name_in_the_file_makes_is_the_helper, three "
                    "states in memory (a def; a def as the frozen helper has it; a def of "
                    "that name inside another def), and "
                    "test_the_command_reads_with_a_def_of_that_name_in_the_file (exit "
                    "code 0, the seven words of the base, and beside H less R of S2 the "
                    "number that the function gave)",
                    "test_the_helper_is_loaded_once_and_called_as_it_stands: the frozen "
                    "helper is a function of Python, its code is of its file and its def "
                    "has the name",
                    "test_a_def_that_is_loaded_from_a_cache_beside_the_file_is_the_def_"
                    "of_the_file: a __pycache__ that was written while the helper's "
                    "folder stood at another place does not make the def a stranger to "
                    "its file (a state that a run under the harness could reach if such "
                    "a folder stood beside the frozen helper; none stands there now)",
                ],
                "silence": "b/SILENCES.md, B 23 (written again), B 19 (completed)",
            },
            {
                "point": "2. SILENCES.md and the tests follow",
                "the_reader_is": "right in each of the three; point 24 changes two of them",
                "what_changed": [
                    "the head: the list of the records has 47 places (the first mend); "
                    "44 to 47 are decided by point 24 of A26, and the head says by which "
                    "part (this mend)",
                    "B 19: 'it holds no function caught_nine_in_ten' says what that "
                    "covers: no such name, a name that cannot be called, or a name that "
                    "can be called and is no def of that name in the helper's file",
                    "a test for each of the four states of point 1 by the command (exit "
                    "code 1, no file): they stand, with seven states more",
                    "'one that a function made with lambda is still read with': not "
                    "done; by point 24 (b) the lambda is refused, and a test holds that",
                ],
            },
        ],
        "by_part_of_point_24": [
            {
                "part": "(a) the name of a best rule is one of seven words",
                "sentence": (
                    "'THE NAME OF A BEST RULE IS ONE OF SEVEN WORDS: rule1, rule2, rule3, "
                    "rule4, rule5, rule6, rule7 (protocol, 4.4; rules.py, RULES), spelled "
                    "exactly so. Nothing else under best_rule names a best rule: not "
                    "rule07, rule0, rule8 or rule10, not the prior, not a word with "
                    "anything before or after it. The rows that read that number then "
                    "cannot be read. This takes the place of the form 'the word rule and "
                    "digits' of point 22 (a)'. Read beside it: protocol 4.4 lists the "
                    "rules 1 to 7; harness/rules.py has RULES = (1, 2, 3, 4, 5, 6, 7) and "
                    "writes each as f'rule{rule}'."
                ),
                "what_the_making_gave": (
                    "the pattern rule(0|[1-9][0-9]*): rule0, rule8, rule10 and rule123 "
                    "with an entry of their own were read (S1 and S2 'pass' in the test "
                    "that held it); rule07 and a word with something before or after it "
                    "named no rule already"
                ),
                "what_changed": (
                    "read.py: NAME_OF_A_RULE and 'import re' are gone; "
                    "NAMES_OF_THE_RULES holds the seven words, and Records.rule_key asks "
                    "whether the text under best_rule is one of them. Nothing else "
                    "changed: a word that is none of the seven leaves the rows that read "
                    "that number with 'word: null' and the third sentence, as an empty "
                    "text and the prior did."
                ),
                "tests_added_or_changed": [
                    "test_the_names_of_the_rules_are_seven_words_spelled_exactly_so: the "
                    "list is the seven words; every rule{n} for n from 0 to 199 but 1 to "
                    "7, every two-digit form with zeros, and each of the seven words with "
                    "one of eleven things before or after it, in capitals, cut short or "
                    "with a blank inside, names no rule",
                    "test_none_of_the_seven_words_is_read_though_the_scores_hold_its_"
                    "entry (rule0, rule8, rule10, rule07): for each of the four numbers "
                    "S1 cannot be read, S2 cannot be read where it reads the number and "
                    "is read where it does not, the other rows are those of the base, and "
                    "the same entry under rule4 gives S1 'pass'",
                    "test_a_word_that_is_no_rules_names_no_best_rule: eleven words more "
                    "(prior, a line end before the word, rule0, rule8, rule9, rule10, "
                    "rule17, rule70, rule77, rule123, rule1rule2), 29 now",
                    "test_a_rules_word_without_its_entry_leaves_the_rows_that_read_it_"
                    "unread (the seven words): what was the second half of the test that "
                    "is taken away",
                    "taken away: test_a_name_by_its_form_is_read_where_the_scores_hold_"
                    "its_entry (four words), which held the reading that point 24 (a) "
                    "turns",
                ],
                "on_the_cases": (
                    "no case of the records names rule0, rule8 or rule10 (the records' "
                    "place 45 'has no case, so that no answer has to be turned'); "
                    "best_rule_with_a_leading_zero and best_rule_with_a_line_end are read "
                    "as before. Every output that stood has the bytes it had."
                ),
                "silence": "b/SILENCES.md, B 22 (written again), C 4",
            },
            {
                "part": "(b) the helper is a def of its file",
                "see": "point 1 of the list, above; b/SILENCES.md, B 23",
                "what_the_making_gives_now": {
                    state: {
                        "exit_code": entry["as it is now"]["exit_code"],
                        "wrote_a_reading": entry["as it is now"]["wrote_a_reading"],
                        "as_asked": entry["as_asked_now"],
                    }
                    for state, entry in states["states"].items()
                },
                "as_point_24_asks_in_every_state_tried": states["as_point_24_asks"],
                "states_in_which_this_mend_changed_what_the_making_gives": states[
                    "states_in_which_this_mend_changed_what_the_making_gives"
                ],
            },
            {
                "part": "(c) a helper that ends the process",
                "sentence": (
                    "'A HELPER THAT ENDS THE PROCESS, while it is loaded or in a call, "
                    "ends the making with the exit code that the helper gave, 0 among "
                    "them, and without a reading. No making can do otherwise, and "
                    "print_scores.run_making refuses a making that wrote no file whatever "
                    "its exit code. 'An exit code that is not 0' of point 19 (d) does not "
                    "hold in that one state; the report says so.'"
                ),
                "what_changed": (
                    "nothing of read.py: the making did this. Held by "
                    "test_a_helper_that_ends_the_process_leaves_its_exit_code_and_no_"
                    "reading in three states, each with the exit codes 0 and 3 (the file "
                    "ends the process at once while it is loaded; the function asks for "
                    "the end in a call; the function ends it at once in a call, new). A "
                    "file that asks for the end while it is loaded (sys.exit) is stopped "
                    "by the making and stays a helper that cannot be loaded, exit code 1 "
                    "(A26, 22 (c) and 23); "
                    "test_a_helper_that_asks_for_the_end_while_it_is_loaded_cannot_be_"
                    "loaded holds it for 0 and 3."
                ),
                "silence": "b/SILENCES.md, B 24 (its last two paragraphs are new)",
            },
            {
                "part": "(d) when the makings are done",
                "what_changed": (
                    "nothing of the making: it speaks of the comparison. The places of "
                    "this round where another making may part and that no record of the "
                    "queue and no run under the harness can reach are named under "
                    "silences and for_the_coordinator."
                ),
            },
        ],
        "held_to_be_wrong": [],
        "where_this_mend_does_not_do_what_the_list_says": [
            "The list: 'A function that `lambda` makes is a function: both makings read "
            "with it, and that stands', and under point 2 a test 'that a function made "
            "with `lambda` is still read with'. Not done: point 24 (b), written after "
            "the list, takes the helper 'only if it is a function of Python defined in "
            "that file (a def)'. A lambda under the name ends the making with exit code "
            "1 and no reading. The task says for this mend that the list asks less than "
            "point 24 (a) and (b) do, and to follow point 24.",
            "The list: 'B 22, first place (`rule10` with an entry of its own is read): "
            "both makings read it so ... If the coordinator turns it, both makings "
            "change their pattern.' Point 24 (a) turns it, and the pattern is gone.",
        ],
        "where_FORMAT_md_and_point_24_differ": [
            "FORMAT.md was last changed at 18:33 UTC, before point 24; A26 holds, and "
            "the making follows A26 (b/SILENCES.md, C 5).",
            "1.3: 'A best rule is one of the rules: its word is `rule` and the digits of "
            "the rule's number ... without a zero before it'. Point 24 (a): one of seven "
            "words; rule0, rule8 and rule10 name no best rule.",
            "2.1: 'A name that can be called and is no function (an object with a call, "
            "a class, a built-in) is no function of that name'. Point 24 (b): only a def "
            "of the helper's file is taken.",
            "2.1: 'A making that cannot load the helper ends with an error (an exit code "
            "that is not 0)'. Point 24 (c): a helper that ends the process ends the "
            "making with the exit code that the helper gave, 0 among them.",
            "records/SILENCES.md, places 44 to 47, each still say 'NOT DECIDED BY A26'; "
            "place 45 says that (a), the form, is taken.",
        ],
        "tests": {
            "run": (
                f"{tests_passed} passed in two calls ({'; '.join(passed)}; "
                f"{'; '.join(exit_codes)}): /opt/vev/bin/python -B -m pytest -p "
                "part_of_the_tests --part 0|1 --parts 2 test_read.py -q -p "
                "no:cacheprovider in reading/b, each at nice 15 under ulimit -v 4000000 "
                "and timeout 300 (tests_part_0_of_2.log, tests_part_1_of_2.log). "
                "part_of_the_tests.py gives test i of the collection to part i modulo 2, "
                "so every test is in exactly one call."
            ),
            "on_the_files_as_they_are_now": tests_ran_on_these_bytes,
            "failed": tests_failed,
            "tests_collected": collected,
            "counts": (
                "The numbers of tests_collected are those that pytest collects from "
                "before/test_read.py, as_the_first_mender_left_it/test_read.py and "
                "b/test_read.py. This mend took one test away (four words: the reading "
                "that point 24 (a) turns), and the two tests of 'def or lambda' became "
                "one of the def in memory (three states) and one by the command."
            ),
            "tests_of_point_24_on_the_making_as_the_first_mend_left_it": {
                "how": (
                    "the tests that this mend wrote or changed, and those of the first "
                    "mend that they share code with (chosen by -k), were run against "
                    "read.py bc2b23ad... before read.py was changed: "
                    + line_on_the_first_mend
                ),
                "failed": failed_on_the_first_mend,
                "after_the_mend": line_after_the_mend,
                "note": (
                    "Both logs name the digest of the test file as it then was "
                    "(2db26a69...). One test was written afterwards, "
                    "test_a_def_that_is_loaded_from_a_cache_beside_the_file_is_the_def_"
                    "of_the_file: it holds what must not break and would pass on the "
                    "making as the first mend left it too. The tests that pass before "
                    "and after are those of the first mend, the seven words that are a "
                    "rule's, the def that is the helper, and a helper that ends the "
                    "process."
                ),
            },
            "tests_of_the_first_mend_on_the_making_as_it_stood_before_round_4": {
                "how": (
                    "by the first mend, at 18:48 UTC, against read.py 2ed43e2a...: "
                    + last_line_with("new_tests_on_the_making_as_it_stood.log", "failed")
                ),
                "failed": failed_before_round_4,
            },
            "black": last_line_with("black_after_point_24.log", "unchanged")
            + " (/opt/vev/bin/black -l 94 --check on read.py and test_read.py of "
            "reading/b and on the four scripts of this mend; black_after_point_24.log)",
        },
        "cases": {
            "how": (
                "each case of records/cases.json was made anew with "
                "records/make_records.py into a scratch folder, read by b/read.py as a "
                "making is called (a process of its own started in reading/b, two "
                "threads, /opt/vev/bin/python -B, --runs and --out), kept as "
                "b/out/<case>.json, and the scratch folder removed "
                "(mend_b_round4/run_cases.py of the first mend, as it stands, in calls "
                "of at most 300 s at nice 15)"
            ),
            "cases": len(names),
            "read_by_the_making_as_it_is_now": read_by_these_bytes,
            "outputs_in_b_out": len(outputs),
            "outputs_without_a_case": [name for name in outputs if name not in names],
            "cases_without_an_output": [name for name in names if name not in outputs],
            "new_since_round_3": new_cases,
            "exit_codes_not_0": [n for n in names if cases[n].get("exit_code") != 0],
            "made_up_record_not_as_the_records_digests_have_it": [
                n for n in names if not cases[n].get("as_the_records_have_it")
            ],
            "made_up_record_changed_by_the_making": [
                n for n in names if not cases[n].get("made_up_record_left_as_it_was")
            ],
            "files_of_the_making_changed_while_it_ran": [
                n for n in names if not cases[n].get("making_left_as_it_was")
            ],
            "read_a_second_time": {
                "cases": read_again,
                "why": (
                    "while the cases were read for the first time, this mend wrote "
                    "SILENCES.md and one test into reading/b; run_cases.py holds the "
                    "files of that folder before and after each case, and for these "
                    "cases the two differed by the mend's own doing (read.py was not "
                    "touched: its digest is held for the whole run). Each was read again "
                    "after the last edit; the entries above are those of the second "
                    "reading (cases_read_again.json has the digests of both outputs)."
                ),
                "outputs_the_same_both_times": all(
                    entry["first"] == entry["second"] for entry in read_again.values()
                ),
            },
            "outputs_that_hold_NaN_or_Infinity": [
                n for n in names if cases[n].get("holds_NaN_or_Infinity")
            ],
            "printed_something": [n for n in names if cases[n].get("printed")],
            "outputs_that_stood_and_changed": [
                n for n in names if cases[n].get("the_output_that_stood_before") is False
            ],
            "outputs_that_stood_and_have_the_bytes_they_had": sum(
                1 for n in names if cases[n].get("the_output_that_stood_before") is True
            ),
            "the_outputs_that_stood_are": (
                "those of the making of round 3, as b/out held them at 18:55 UTC before "
                "the first mend of this round read a case "
                "(outputs_that_stood_before.json); the fourth comparison found them "
                "right"
            ),
            "seconds_of_the_slowest": [slowest, cases[slowest]["seconds"]],
            "seconds_together": round(sum(cases[n]["seconds"] for n in names), 1),
            "the_new_cases_before_and_after_the_mend": {
                "how": (
                    "each new case made anew and read in memory by the making as it "
                    "stood before round 4 (mend_b_round4/before/read.py, the helper at "
                    "its true place), held row by row against b/out/<case>.json "
                    "(compare_before.py of the first mend)"
                ),
                "rows_that_differ": {
                    name: entry["rows_that_differ"]
                    for name, entry in new_before_and_after.items()
                },
            },
            "the_new_cases_against_the_list": new_against_the_list,
            "words": {n: cases[n].get("words") for n in names},
            "not_read_because": {
                n: cases[n]["not_read_because"]
                for n in names
                if cases[n].get("not_read_because")
            },
            "sha256_of_the_outputs": {n: cases[n].get("sha256_of_the_output") for n in names},
        },
        "the_states_of_the_helper_as_a_making_is_called": states,
        "silences": silences,
        "for_the_coordinator": [
            "POINT 24 (a) AND (b) ARE IN MAKING B, each with tests that fail on the "
            f"making as the first mend left it and pass now ({line_on_the_first_mend} "
            f"there; {line_after_the_mend} now). Point 24 (c) asked no change.",
            "ONE SENTENCE OF THE LIST IS NOT FOLLOWED, BECAUSE POINT 24 (b) SAYS "
            "OTHERWISE: a function that lambda makes is no longer the helper ('(a def)'). "
            "If '(a def)' was meant to take a lambda too, the condition of is_the_def_of "
            "in read.py on the name of the def also takes the name that Python gives a "
            "lambda, and one state of two tests moves.",
            "THREE EDGES OF POINT 24 (b) AND ONE OF POINT 24 (c) ARE TAKEN THE HARDER "
            "WAY AND MAY PART THE TWO MAKINGS, none in reach of a record of the queue or "
            "of a run under the harness (the helper is held by its digest, A26 (15)): a "
            "lambda; a def of another name put under the name; a def made from a text; a "
            "file that asks for the end with sys.exit while it is loaded (exit code 1 "
            "here, by points 22 (c) and 23, not the file's own code). By point 24 (d) "
            "these are places for the report's list of silences, not findings.",
            "THE RECORDS DO NOT HOLD POINT 24 YET: FORMAT.md 1.3 and 2.1 and the "
            "records' SILENCES 44 to 47 say what stood before it "
            "(where_FORMAT_md_and_point_24_differ). No case names rule0, rule8 or rule10 "
            "with an entry of its own; a planted fault that lets such a word through is "
            "noticed by the tests of this making and by no case.",
            f"The tests were run in two calls, each within 300 s ({'; '.join(passed)}); "
            "the whole file in one call took 265 s for the first mend on a loaded "
            "machine (tests.log).",
            "reading/b holds read.py, test_read.py, SILENCES.md and out/ with "
            f"{len(outputs)} outputs. reading/mend_b_round4/ is what the two mends used "
            "and is no part of the making.",
            "Not opened: reading/a, make_a.json, every mend_a_*.json and mend_a_* "
            "folder, compare/round4/for_a.md, compare/round4.json, the comparison's "
            "copies of the makings, records/answers, and every other file of "
            "compare/round4 but for_b.md; the names in reading/ and in compare/round4 "
            "were listed and the sizes below reading/ were summed, and nothing of them "
            "was opened. No file of the harness, of the volumes or of the protocol was "
            "changed, and nothing of the queue was touched or run.",
        ],
        "not_done": [
            "Nothing of point 24 and nothing of the list was left undone, but for the "
            "one test that the list asks and point 24 (b) turns (a lambda that is still "
            "read with).",
            "No case was added to the records and no file of the records was changed: "
            "that is the comparison's.",
        ],
        "not_checked": [
            "The outputs were not held against the answers by construction (closed "
            f"here). The {len(stood)} that stood are held by their bytes against what "
            "the comparison of round 4 found right; the two new cases against what the "
            "list and records/CHANGED_BY_A26.md say of them.",
            "What the other making does in the states of B 23 and B 24 is not known " "here.",
            "The run under the harness itself (print_scores.run_making) was not tried: "
            "print_scores.py is run by nobody here. The command was run as that function "
            "builds it.",
            "mypy was not run; the type hints were not checked by a tool.",
            "The three fixed texts were read again only for the sentences that the list "
            "and point 24 cite (protocol 4.4 and section 5; addendum 2, the head and "
            "section 4); A26 was read whole, to the last line of its point 24.",
            "States of the helper that have no test: a staticmethod, an async def, a def "
            "of that name behind functools.wraps (its code has another name: refused by "
            "the same condition as a def of another name).",
        ],
        "refused_by_a_safeguard": "nothing",
    }
    RESULT.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    print(result["written"], RESULT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
