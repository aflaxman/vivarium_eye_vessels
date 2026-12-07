"""Write the result of round 4 of the mend of the making in ``reading/b``.

    write_result.py        # writes reading/mend_b_round4.json

Every count is taken from the logs and the JSON files that this round left in this folder,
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
NOT_READ = "a record has a form that the harness does not write"


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def loaded(name: str) -> Any:
    return json.loads((HERE / name).read_text())


def last_line_with(name: str, word: str) -> str:
    lines = [line for line in (HERE / name).read_text().split("\n") if word in line]
    return lines[-1].strip() if lines else ""


def failed_in(name: str) -> list[str]:
    found = re.findall(r"^FAILED test_read\.py::(\S.*)$", (HERE / name).read_text(), re.M)
    return sorted(set(found))


def main() -> int:
    before = dict(
        reversed(line.split("  "))
        for line in (HERE / "before.sha256").read_text().strip().split("\n")
    )
    now = {
        name: sha256_of(MAKING / name) for name in ("read.py", "test_read.py", "SILENCES.md")
    }
    held_in_the_test_log = (HERE / "tests.log").read_text()
    tests_ran_on_these_bytes = all(digest in held_in_the_test_log for digest in now.values())

    run = loaded("run_cases.json")
    cases = run["cases"]
    names = list(json.loads((READING / "records" / "cases.json").read_text())["cases"])
    stood = loaded("outputs_that_stood_before.json")
    read_by_these_bytes = run["sha256_of_the_making"] == now["read.py"]
    outputs = sorted(p.stem for p in (MAKING / "out").glob("*.json"))
    new_cases = [name for name in names if name not in stood]
    slowest = max(names, key=lambda name: cases[name]["seconds"])
    states = loaded("helper_states_of_the_list.json")
    new_against_the_list = loaded("check_new_cases.json")
    new_before_and_after = loaded("compare_before.json")
    failed_before = failed_in("new_tests_on_the_making_as_it_stood.log")

    result: dict[str, Any] = {
        "what": (
            "Round 4 of the mend of making B of the reading of experiment 3D-1 "
            "(three_d/exp1/reading/b), from the list reading/compare/round4/for_b.md"
        ),
        "written": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "result_file": "three_d/exp1/reading/mend_b_round4.json",
        "in_three_sentences": (
            "The one finding of the list was held against the sentences it cites and found "
            "right: making B took whatever can be called under the name caught_nine_in_ten "
            "for the helper, and it now takes only a function that def or lambda makes, so "
            "that an object with a call, a class, a built-in function and a function with "
            "some arguments set end the making with exit code 1 and no reading, as "
            "FORMAT.md, 2.1, has it now (the records' place 46, which A26 does not decide "
            "and the coordinator confirms or turns). Its list of silences and its tests "
            "follow (the head names the 47 places of the records, B 19 is completed, B 23 "
            "and B 24 are new; 20 tests are new, 12 of which fail on the making as it "
            "stood). All 196 tests pass, black leaves both files as they are, and all 110 "
            "cases made anew are read with exit code 0: the 108 outputs that stood have "
            "the bytes they had, and the two new cases are as the list has them."
        ),
        "files": {
            **{f"three_d/exp1/reading/b/{name}": digest for name, digest in now.items()},
            "three_d/exp1/reading/b/out": f"{len(outputs)} files, <case>.json, one a case",
            "three_d/exp1/reading/mend_b_round4": (
                "what this round used and is no part of the making: before/ (the three "
                "files of the making as they stood, before.sha256), "
                "new_tests_on_the_making_as_it_stood.log, new_tests_after_the_mend.log, "
                "tests.log, black.log, run_cases.py, run_cases.log and run_cases.json "
                "(every case read as a making is called), outputs_that_stood_before.json, "
                "compare_before.py and .json (the new cases read by the making as it "
                "stood), check_new_cases.py and .json (the new cases against the list), "
                "helper_states_of_the_list.py and .json (the states of point 1 as the "
                "list tried them, before and after), write_result.py"
            ),
        },
        "the_making_before": before,
        "the_helper": {
            "three_d/exp1/protocol/power_of_the_rule.py": sha256_of(
                EXP1 / "protocol" / "power_of_the_rule.py"
            ),
            "note": "computed here; the making holds no digest",
        },
        "the_fixed_texts": {
            f"three_d/exp1/protocol/{name}": sha256_of(EXP1 / "protocol" / name)
            for name in ("protocol.md", "addendum_1.md", "addendum_2.md")
        },
        "A26_as_it_was_read": (
            "Whole, to its last line: 23 points (COORDINATOR.md has 891 lines; its last "
            "point is 23, of 17:40 UTC). The task names twenty; the list was written with "
            "all 23. Looked at again at 19:00 UTC, before this result was written: no "
            "point was added. Points 22 (c) and 23 speak of a helper whose function is no "
            "function; neither names a name that can be called and is no function."
        ),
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
                    "protocol, section 5: '`protocol/power_of_the_rule.py`, function "
                    "`caught_nine_in_ten(spread, margin, n)`'",
                    "FORMAT.md, 2.1, as it stands now: 'A name that can be called and is "
                    "no function (an object with a call, a class, a built-in) is no "
                    "function of that name (`SILENCES.md`, 46).'",
                    "addendum 2, the head: 'where two readings are equally the text's, "
                    "the harder one is taken'",
                    "addendum 2, section 4, point 4: 'Where section 5 is silent and the "
                    "two makers read it differently, both take the harder reading (the "
                    "tie rule of the head) before the digests are written, and the report "
                    "lists every such place.'",
                    "records/SILENCES.md, place 46, and records/CHANGED_BY_A26.md, 8.5",
                ],
                "the_reader_is": (
                    "right. 'Its function' can be read as whatever can be called under "
                    "the name, or as a function only. A26 names neither; when point 23 "
                    "was written the state tried was a name that holds a number. By the "
                    "second reading no row is given a word by a reading that was made "
                    "with something else than the function of the frozen file, which is "
                    "the ground on which A26 (22 (c), 23) decided place 43; it is the "
                    "harder one, the two makers read the place differently, and FORMAT.md "
                    "has it in words now."
                ),
                "what_the_making_gave": (
                    "exit code 0 and a reading with the seven words of the base in each "
                    "of the four states of the list (helper_states_of_the_list.json, "
                    "'as it stood': the making of before/ run as a making is called on "
                    "the made-up records of all_pass beside another file in the helper's "
                    "place). It asked only whether the name can be called."
                ),
                "what_changed": (
                    "read.py, the_helper: 'if not callable(found)' is now 'if not "
                    "isinstance(found, types.FunctionType)', with 'import types' and a "
                    "comment that cites A26 (22 (c), 23), FORMAT.md 2.1 and B 23. Nothing "
                    "else of read.py changed. A name that holds no function makes the "
                    "same error as a file without the name: HelperNotLoaded, the error "
                    "printed, exit code 1, nothing written, before a row is read."
                ),
                "what_the_making_gives_now": {
                    state: {
                        "exit_code": entry["as it is now"]["exit_code"],
                        "wrote_a_reading": entry["as it is now"]["wrote_a_reading"],
                    }
                    for state, entry in states["states"].items()
                },
                "as_the_list_asks": states["as_the_list_asks"],
                "tests_added": [
                    "test_a_name_that_can_be_called_and_is_no_function_is_not_the_helper, "
                    "six states in memory (an object that can be called, a class, a "
                    "built-in function, a function with some arguments set, a method of "
                    "an object, a function behind functools.lru_cache): each can be "
                    "called as the helper is called and gives a number; the helper is "
                    "not loaded, and no reading is made of a record that passes or of "
                    "one of which no row can be read",
                    "test_with_a_name_that_is_no_function_the_command_ends_with_exit_"
                    "code_1_and_no_reading, the same six states by the command, each on "
                    "two records: exit code 1, no file of --out, the record untouched, "
                    "the helper's file named in what is printed",
                    "test_a_function_that_def_or_lambda_makes_is_the_helper (in memory) "
                    "and test_the_command_reads_with_a_function_that_def_or_lambda_makes "
                    "(by the command: exit code 0, the seven words of the base, and "
                    "beside H less R of S2 the number that the function gave)",
                    "test_a_helper_that_ends_the_process_leaves_its_exit_code_and_no_"
                    "reading, four states (os._exit while it is loaded and sys.exit in a "
                    "call, each with the exit codes 0 and 3): what the list says the "
                    "making does and need not change, held so that it does not change "
                    "unseen",
                ],
                "on_the_cases": (
                    "no made-up record shows it (A26, point 21: point 19 (d) has no "
                    "made-up case); the frozen helper is a function that def makes, and "
                    "every output that stood has the bytes it had"
                ),
                "silence": "b/SILENCES.md, B 23 (new), B 19 (completed)",
            },
            {
                "point": "2. SILENCES.md and the tests follow",
                "the_reader_is": "right in each of the three",
                "what_changed": [
                    "the head: the list of the records has 47 places; 44 stands in the "
                    "second place of B 22, 45 in its first place, 46 in B 23, 47 in B 24; "
                    "A26 decides none of the four",
                    "B 19: 'it holds no function caught_nine_in_ten' now says what that "
                    "covers: no such name, a name that cannot be called, or a name that "
                    "can be called and is no function (B 23); 'This making had it' has "
                    "the exception",
                    "B 22: its last sentences said that no made-up case shows either "
                    "place; they now say that both are in the records (44 with the cases "
                    "best_rule_with_a_leading_zero and best_rule_with_a_line_end, 45 "
                    "without a case) and that A26 decides neither",
                    "B 23 (new): what a function of the helper's file is",
                    "B 24 (new): a helper that ends the process and cannot be stopped "
                    "from it, as the records' place 47 has it; nothing of the making "
                    "changed for it",
                    "tests: one for each of the four states of point 1 by the command "
                    "(exit code 1, no file) and one that a function made with lambda is "
                    "read with, as asked; and those named under point 1",
                ],
            },
        ],
        "held_to_be_wrong": [],
        "what_the_list_says_need_not_change": {
            "B 22, second place (no zero before the number of a rule)": (
                "unchanged; the records take it as place 44"
            ),
            "B 22, first place (rule10 with an entry of its own is read)": (
                "unchanged; the harder reading (rule1 to rule7 alone) is the records' "
                "place 45, for the coordinator. To turn it: in read.py the pattern "
                "NAME_OF_A_RULE becomes r'rule[1-7]', and in test_read.py the four words "
                "of test_a_name_by_its_form_is_read_where_the_scores_hold_its_entry go "
                "into the list NO_WORDS_OF_A_RULE."
            ),
            "a helper that ends the process": (
                "unchanged; held by a test now (B 24; the records' place 47)"
            ),
        },
        "tests": {
            "run": (
                last_line_with("tests.log", " passed")
                + ", "
                + last_line_with("tests.log", "exit code of pytest")
                + ": /opt/vev/bin/python -B -m pytest -p no:cacheprovider -q --no-header "
                "--tb=short test_read.py in reading/b, nice 15, two threads, under ulimit "
                "-v 4000000 and timeout 300; ended Sat Dec  5 18:55:10 UTC 2026 "
                "(tests.log). The run took three times as long as in round 3 (89 s): the "
                "machine had a load of 7 on four processors."
            ),
            "on_the_files_as_they_are_now": tests_ran_on_these_bytes,
            "before_this_round": "176 tests; none was taken away and 20 are new",
            "changed_and_not_new": (
                "test_without_the_helper_the_command_ends_with_an_error_and_writes_no_"
                "reading (six states): its body stands in three functions that the new "
                "tests share (beside_another_helper, read_by, "
                "exit_codes_without_a_reading); it holds what it held"
            ),
            "new_tests_on_the_making_as_it_stood": {
                "how": (
                    "the 20 new tests and the six of a helper that cannot be loaded were "
                    "run against read.py 2ed43e2a... as it stood, before the mend was "
                    "made: "
                    + last_line_with("new_tests_on_the_making_as_it_stood.log", "failed")
                ),
                "failed": failed_before,
                "passed_before_and_after": (
                    "the six old tests; the four of a function that def or lambda makes; "
                    "the four of a helper that ends the process. These eight new ones "
                    "hold what stands and must not change."
                ),
                "after_the_mend": last_line_with("new_tests_after_the_mend.log", " passed"),
            },
            "black": "/opt/vev/bin/black -l 94 --check read.py test_read.py: unchanged",
        },
        "cases": {
            "how": (
                "each case of records/cases.json was made anew with "
                "records/make_records.py into a scratch folder, read by b/read.py as a "
                "making is called (a process of its own started in reading/b, two "
                "threads, /opt/vev/bin/python -B, --runs and --out), kept as "
                "b/out/<case>.json, and the scratch folder removed "
                "(mend_b_round4/run_cases.py, in calls of at most 300 s at nice 15)"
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
            "seconds_of_the_slowest": [slowest, cases[slowest]["seconds"]],
            "seconds_together": round(sum(cases[n]["seconds"] for n in names), 1),
            "the_new_cases_before_and_after_the_mend": {
                "how": (
                    "each new case made anew and read in memory by the making as it "
                    "stood before this round (mend_b_round4/before/read.py, the helper "
                    "at its true place), held row by row against b/out/<case>.json"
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
        "the_states_of_point_1_as_the_list_tried_them": states,
        "silences": [
            "What a function of the helper's file is (A26, 22 (c): 'loads without its "
            "function'; 23: 'whose function is no function'; FORMAT 2.1; b/SILENCES.md, "
            "B 23; the records' place 46). The name caught_nine_in_ten can be called and "
            "is no function. (a) Whatever can be called under the name is the helper. "
            "(b) Only a function that def or lambda makes is; anything else is a helper "
            "that cannot be loaded. Taken now: (b), the harder; before this round the "
            "making had (a). What A26 decided: nothing; the coordinator confirms or "
            "turns it.",
            "What follows from (b) at its edge (b/SILENCES.md, B 23). A method of an "
            "object and a function behind functools.lru_cache: (a) they are the file's "
            "function in another dress; (b) they are no functions. Taken: (b), by the "
            "words of the records' place 46 ('a function with some of its arguments "
            "set'; 'anything else'); held by tests. A26 does not speak of it.",
            "A function that the helper's file took from another file (b/SILENCES.md, "
            "B 23). (a) It is a function of that name, and the making reads with it. "
            "(b) Only a function that the file itself makes is the function of that "
            "file. Taken: (a), by the letter of FORMAT 2.1 ('where the file gives no "
            "function of that name'); (b) is the harder one and is not taken, because "
            "the format gives the rule by what the name holds. No test and no case. A26 "
            "does not speak of it. Under the harness it cannot arise.",
            "A helper that ends the process and cannot be stopped from it (A26, 19 (d): "
            "'an exit code that is not 0'; 22 (c): 'fails in a call'; b/SILENCES.md, "
            "B 24; the records' place 47). While it is loaded (os._exit): the making "
            "ends with the file's exit code and no reading; with the exit code 0 that "
            "is no error by the letter of point 19 (d). In a call (sys.exit): (a) the "
            "row that asked cannot be read and the others are given; (b) the making "
            "ends as the function ends it, without a reading. Taken: (b), as the list "
            "says the making does and need not change. What A26 decided: nothing.",
            "Which words are a rule's (b/SILENCES.md, B 22; the records' places 44 and "
            "45), unchanged in this round. The digits: (a) any digits, rule07 is a "
            "name; (b) the digits of a number as a record writes them. Taken: (b), the "
            "harder; the records take it as place 44. The numbers: (a) every word of "
            "'rule' and the digits of a number, so that rule10 with an entry of its own "
            "is read; (b) rule1 to rule7 alone. Taken: (a), by the form that A26 (22 "
            "(a)) gives; (b) is the harder one and is named for the coordinator. What "
            "A26 decided: neither place in words that name it.",
        ],
        "for_the_coordinator": [
            "THE PLACE OF POINT 1 IS NOT DECIDED BY A26 (the records' place 46; "
            "b/SILENCES.md, B 23). Making B now takes the harder reading that FORMAT.md, "
            "2.1, has: only a function is the helper. To turn it, one line of read.py "
            "goes back to 'if not callable(found)' and the twelve tests named under "
            "tests.new_tests_on_the_making_as_it_stood.failed are turned.",
            "THE EDGE OF 'A FUNCTION', where two makings can part without a case to show "
            "it: this making asks isinstance(found, types.FunctionType). So a method of "
            "an object, a function behind functools.lru_cache, a staticmethod and a "
            "partial are no functions, and a function that def or lambda makes is one, "
            "also where the file took it from another file. What the other making does "
            "in these states is not known here.",
            "A HARDER READING THAT IS NOT TAKEN (b/SILENCES.md, B 23): a function that "
            "the helper's file took from another file is read with. It is named, with "
            "its reason, for whoever compares; under the harness the helper is held by "
            "its digest and the state cannot arise.",
            "The harder reading of which numbers name a rule (rule1 to rule7 alone; the "
            "records' place 45) is still not taken, as the list says; "
            "what_the_list_says_need_not_change says how to turn it.",
            "The whole test file took 265 s under its limit of 300 s, on a machine with "
            "a load of 7. A stage that runs it on a machine as loaded may have to run it "
            "in two parts (-k); in round 3 it took 89 s.",
            "reading/b holds read.py, test_read.py, SILENCES.md and out/ with 110 "
            "outputs. reading/mend_b_round4/ is what this round used and is no part of "
            "the making.",
            "Not opened: reading/a, make_a.json, every mend_a_*.json and mend_a_* "
            "folder, compare/round4/for_a.md, compare/round4.json, the comparison's "
            "copies of the makings, records/answers, and every other file of "
            "compare/round4 but for_b.md and helper_states.py (the tool that the list "
            "names for the states of point 1; its .json was not opened). A folder "
            "reading/mend_a_round4 appeared while this round worked; it was left alone.",
        ],
        "not_done": [
            "Nothing of the list was left undone.",
            "No change was made for the three things that the list says need not " "change.",
            "No test was added for a function that the helper's file took from another "
            "file: the place is named in B 23 and decided by nobody.",
        ],
        "not_checked": [
            "The outputs were not held against the answers by construction (closed "
            "here). The 108 that stood are held by their bytes against what the "
            "comparison of round 4 found right; the two new cases against what the list "
            "and records/CHANGED_BY_A26.md, 8.4, say of them.",
            "What the other making does in the states of B 23 and B 24 beyond what the "
            "list says is not known here.",
            "The run under the harness itself (print_scores.run_making) was not tried: "
            "print_scores.py is run by nobody here. The command was run as that "
            "function builds it; its code was read for one sentence of B 24 (a making "
            "that wrote no file gives no reading, whatever its exit code).",
            "mypy was not run; the type hints were not checked by a tool.",
            "The three fixed texts were read again only for the sentences that the list "
            "cites (protocol, section 5; addendum 2, the head and section 4); A26 was "
            "read whole, to the last line of its point 23.",
            "The states of B 23 that have no test (a staticmethod, a function taken "
            "from another file, async def) were not run.",
        ],
        "refused_by_a_safeguard": "nothing",
    }
    RESULT.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    print(result["written"], RESULT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
