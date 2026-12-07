"""Write the result of round 3 of the mend of ``reading/b`` to ``reading/mend_b_round3.json``.

Every number is taken from the files beside this one (the logs of the tests and of the
cases) and from the files of the making as they stand; the clock is read here. What a
sentence of the result says is held by an assertion before it is written.
"""

from __future__ import annotations

import difflib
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
RESULT = READING / "mend_b_round3.json"
NO_SUCH_FORM = "a record has a form that the harness does not write"
NOT_READ = {"word": None, "not_read_because": NO_SUCH_FORM}
ROWS = ["S1", "S2", "S2x", "S3", "S4", "S4-K", "S5"]
THE_PRIOR = "best_rule_is_the_prior"
THE_EMPTY_TEXT = "best_rule_is_an_empty_text_with_an_entry"
POINT_22_A = (
    "COORDINATOR.md, A26, point 22 (a), 17:08 UTC: 'THE NAME OF A BEST RULE is the word "
    "'rule' and digits, as the harness names its rules (rules.py: rule1 to rule7). Any "
    "other word under best_rule names no best rule, the prior among them (FORMAT 1.3: the "
    "prior is the best rule of no number): the rows that read that number cannot be read. "
    "A pass of S1 is not to be earned against a floor that reads no volume.'"
)
POINT_23 = (
    "COORDINATOR.md, A26, point 23, 17:40 UTC: 'BOTH CHOICES ARE THOSE OF POINT 22 AND "
    "STAND: a word that is no rule's names no best rule, also where scores.json holds an "
    "entry under its key (point 22 (a); making B has this to change) ... Nothing is "
    "turned.'"
)
THE_FORM = 'NAME_OF_A_RULE = re.compile(r"rule(0|[1-9][0-9]*)")'


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def below_exp1(path: Path) -> str:
    return "three_d/exp1/" + path.relative_to(EXP1).as_posix()


def shown(row: dict[str, Any]) -> dict[str, Any]:
    """A row that cannot be read whole; of a row that is read its word and sentences."""
    if row["word"] is None:
        return row
    return {"word": row["word"], "sentences": row["sentences"]}


def main() -> int:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    tests_log = (HERE / "tests.log").read_text()
    passed = re.search(r"(\d+) passed in ([\d.]+)s", tests_log)
    assert passed is not None and "failed" not in tests_log
    assert "exit code of pytest 0" in tests_log
    for name in ("read.py", "test_read.py", "SILENCES.md"):
        # the run of the tests was on the three files as they stand
        assert f"{sha256_of(B / name)}  {name}" in tests_log, name
    tests_ended = tests_log.strip().split("\n")[-1]
    stood_log = (HERE / "new_tests_on_the_making_as_it_stood.log").read_text()
    on_the_making_as_it_stood = re.search(r"(\d+) failed, (\d+) passed", stood_log)
    assert on_the_making_as_it_stood is not None
    failed_before = sorted(
        line.split("::")[1].split(" - ")[0].strip()
        for line in stood_log.split("\n")
        if line.startswith("FAILED ")
    )
    assert len(failed_before) == int(on_the_making_as_it_stood.group(1))
    new_tests = int(on_the_making_as_it_stood.group(1)) + int(
        on_the_making_as_it_stood.group(2)
    )
    assert int(passed.group(1)) == 139 + new_tests
    before_digests = dict(
        reversed(line.split("  "))
        for line in (HERE / "before.sha256").read_text().strip().split("\n")
    )
    # the new tests were run against the making as it stood, in the form they have now
    assert f"{before_digests['read.py']}  read.py" in stood_log
    assert f"{sha256_of(B / 'test_read.py')}  test_read.py" in stood_log
    black_log = (HERE / "black.log").read_text()
    assert "2 files would be left unchanged" in black_log and "exit 0" in black_log
    for name in ("read.py", "test_read.py"):
        assert f"{sha256_of(B / name)}  {name}" in black_log, name

    run = json.loads((HERE / "run_cases.json").read_text())
    assert run["sha256_of_the_making"] == sha256_of(B / "read.py")
    cases = run["cases"]
    listed = list(json.loads((READING / "records" / "cases.json").read_text())["cases"])
    stood = json.loads((HERE / "outputs_that_stood_before.json").read_text())
    before_and_after = json.loads((HERE / "compare_before.json").read_text())
    against_the_list = json.loads((HERE / "check_new_cases.json").read_text())
    outputs = {name: json.loads((B / "out" / f"{name}.json").read_text()) for name in listed}
    assert sorted(p.stem for p in (B / "out").glob("*.json")) == sorted(listed)
    assert sorted(p.name for p in B.iterdir()) == [
        "SILENCES.md",
        "out",
        "read.py",
        "test_read.py",
    ]
    for name in listed:
        assert sha256_of(B / "out" / f"{name}.json") == cases[name]["sha256_of_the_output"]
    new = [name for name in listed if name not in stood]
    assert new == [THE_PRIOR, THE_EMPTY_TEXT]
    changed_old = [n for n in stood if not cases[n].get("the_output_that_stood_before")]
    assert len(cases) == len(listed) and not changed_old
    for name in listed:
        entry = cases[name]
        assert entry["made"] and entry["as_the_records_have_it"], name
        assert entry["exit_code"] == 0, name
        assert entry["made_up_record_left_as_it_was"] and entry["making_left_as_it_was"], name
        assert not entry["holds_NaN_or_Infinity"], name
        assert entry["rows"] == ROWS, name
    printed = [name for name in listed if cases[name]["printed"].strip()]
    assert not printed
    seconds = [cases[name]["seconds"] for name in listed]
    slowest = max(listed, key=lambda name: cases[name]["seconds"])
    # the two new cases: what the list says the text asks, and what the mend changed
    assert against_the_list["as_the_list_has_it"] is True
    for name in new:
        assert outputs[name]["S1"] == NOT_READ and outputs[name]["S2"] == NOT_READ
        assert all(outputs[name][r] == outputs["all_pass"][r] for r in ROWS[2:])
    assert sorted(before_and_after) == sorted(new)
    differ = {n: e["rows_that_differ"] for n, e in before_and_after.items()}
    assert differ == {THE_PRIOR: ["S1", "S2"], THE_EMPTY_TEXT: []}
    assert before_and_after[THE_PRIOR]["words_before"] == {"S1": "pass", "S2": "pass"}
    # the first form of this round's mend gave the same bytes on every case
    first_form = json.loads(
        (HERE / "run_cases_on_the_first_form_of_the_mend.json").read_text()
    )
    assert first_form["sha256_of_the_making"] != run["sha256_of_the_making"]
    assert all(
        first_form["cases"][name]["sha256_of_the_output"]
        == cases[name]["sha256_of_the_output"]
        for name in listed
    )
    assert before_digests["read.py"] != sha256_of(B / "read.py")
    source = (B / "read.py").read_text()
    assert THE_FORM in source and "WORDS_OF_THE_RULES" not in source
    changed = [
        line
        for line in difflib.unified_diff(
            (HERE / "before" / "read.py").read_text().split("\n"),
            source.split("\n"),
            lineterm="",
            n=0,
        )
        if line[:1] in "+-" and line[:3] not in ("+++", "---")
    ]
    taken_away = sum(line.startswith("-") for line in changed)
    written = sum(line.startswith("+") for line in changed)
    old_tests = (HERE / "before" / "test_read.py").read_text()
    # no line of the tests that stood was changed or taken away
    assert all(line in (B / "test_read.py").read_text() for line in old_tests.split("\n"))
    silences_of_the_making = (B / "SILENCES.md").read_text()
    assert "its 23 points" in silences_of_the_making
    assert "22. **Which words are a rule's**" in silences_of_the_making
    assert "Taken: (a), by the letter of A26 (22 (a))" in silences_of_the_making

    which_numbers = (
        "Which words are a rule's, first place: which numbers (b/SILENCES.md, B 22). A26, "
        "point 22 (a): 'THE NAME OF A BEST RULE is the word 'rule' and digits, as the "
        "harness names its rules (rules.py: rule1 to rule7). Any other word under best_rule "
        "names no best rule'; FORMAT 1.3: 'A best rule is one of the rules: its word is rule "
        "and the digits of the rule's number'; protocol 4.4 is headed 'Seven rules without "
        "learning' and numbers them 1 to 7. (a) By the form: every word made of 'rule' and "
        "the digits of a number is a name; a making holds no list of the rules, and rule10 "
        "with an entry rule10_L.all of its own is read (without its entry the rows that "
        "read it cannot be read, point 19 (a)). (b) By the rules that there are: the names "
        "are rule1 to rule7 and no other. Taken: (a). What A26 decided: point 22 (a) gives "
        "the name by its form, the list (point 1) and records/CHANGED_BY_A26.md, 7.5, say "
        "in words that rule10 with an entry of its own would be read, and point 23 says of "
        "the comparison's choices that nothing is turned. HERE THE HARDER READING IS NOT "
        "TAKEN: (b) is the harder one, and point 22 (a) can be read for it too ('rules.py: "
        "rule1 to rule7'). No made-up case and no record that the queue can write parts the "
        "two readings."
    )
    which_digits = (
        "Which words are a rule's, second place: which digits (b/SILENCES.md, B 22). (a) "
        "Any digits: rule07 is a name. (b) The digits of a number as a record writes them: "
        "no leading zero, no sign, no blank, no digit of another script. Taken: (b), the "
        "harder, by 'as the harness names its rules' (A26, 22 (a)) and 'the digits of the "
        "rule's number' (FORMAT 1.3): rule07, rule00, rule+7, 'rule 7', Rule7, rule7 with a "
        "blank or a line end, and a seven of another script name no rule; rule0 is a name "
        "by its form. What A26 decided: nothing beyond the sentence of point 22 (a). No "
        "made-up case shows it."
    )
    result: dict[str, Any] = {
        "what": (
            "Round 3 of the mend of making B of the reading of experiment 3D-1 "
            "(three_d/exp1/reading/b), from the list reading/compare/round3/for_b.md"
        ),
        "written": now,
        "result_file": below_exp1(RESULT),
        "in_three_sentences": (
            "Both points of the list were held against the sentences they cite and found "
            "right, and points 22 (a) and 23 of A26 (17:08 and 17:40 UTC, written after the "
            "list) decide the same: making B is mended so that only the word 'rule' and the "
            "digits of a number name a best rule, any other word (the prior by sample among "
            "them) names none whatever entry stands under its key, and S1 and S2 of the case "
            "best_rule_is_the_prior are now rows that cannot be read, with the third "
            "sentence, where the making gave two passes; its SILENCES.md and tests follow. "
            "One place is taken the easier way and named for the coordinator: by the form "
            "that point 22 (a) gives and the list asks in words, rule10 with an entry of its "
            "own is read, where the harder reading (the names are the seven rules of "
            "protocol 4.4, rule1 to rule7, and no other) would not read it; no made-up case "
            "and no record that the queue can write parts the two, and one line of read.py "
            "turns it. "
            f"{passed.group(1)} tests pass ({len(failed_before)} of the {new_tests} new ones "
            f"fail on the making as it stood), black passes, and all {len(listed)} made-up "
            "cases were read as a making is called: exit code 0 on each, every made-up "
            "record and every file of the making left as it was, the "
            f"{len(stood)} outputs that stood have the bytes they had, and of the two new "
            "cases only S1 and S2 of best_rule_is_the_prior differ from what the making gave "
            "before."
        ),
        "files": {
            below_exp1(B / "read.py"): sha256_of(B / "read.py"),
            below_exp1(B / "test_read.py"): sha256_of(B / "test_read.py"),
            below_exp1(B / "SILENCES.md"): sha256_of(B / "SILENCES.md"),
            below_exp1(B / "out"): f"{len(listed)} files, <case>.json, one a case",
            below_exp1(HERE): (
                "what this round used and is no part of the making: before/ (the three "
                "files of the making as they stood, before.sha256), "
                "outputs_that_stood_before.sha256 and .json, "
                "new_tests_on_the_making_as_it_stood.log, run_cases.py and run_cases.json "
                "(every case read as a making is called), compare_before.py and "
                "compare_before.json (the two new cases before and after the mend), "
                "check_new_cases.py and check_new_cases.json (the two new cases against "
                "what the list says the text asks), black.log, tests.log, write_result.py; "
                "and the logs of the first form of this round's mend, each with "
                "'first_form' in its name"
            ),
        },
        "the_making_before": before_digests,
        "the_helper": {
            "three_d/exp1/protocol/power_of_the_rule.py": sha256_of(
                EXP1 / "protocol" / "power_of_the_rule.py"
            ),
            "note": "computed here; the making holds no digest",
        },
        "the_fixed_texts": {
            below_exp1(EXP1 / "protocol" / name): sha256_of(EXP1 / "protocol" / name)
            for name in ("protocol.md", "addendum_1.md", "addendum_2.md")
        },
        "A26_as_it_was_read": (
            "Whole, to its last line: 23 points. The list says 21. Points 22 (17:08 UTC) "
            "and 23 (17:40 UTC) stand at the end of COORDINATOR.md, after amendment A27; "
            "point 23 was written while this round worked. Both were read at 17:48 UTC, "
            "after the mend had been made in a first form."
        ),
        "how_this_round_went": (
            "The mend was first made with the names rule1 to rule7 alone, the harder "
            "reading of the list's bracket on rule10, and was tested and run on all cases "
            "in that form (the logs with 'first_form' in their names: 174 tests, 108 cases). "
            "Then points 22 and 23 of A26 were read. Point 22 (a) gives the name by its "
            "form, as the list does, and point 23 says of the comparison's choices that "
            "nothing is turned; so the mend was brought to the form, the tests were "
            "changed with it, and the tests and all cases were run again. Every output of "
            "the second run has the bytes of the first: no case parts the two forms."
        ),
        "by_point_of_the_list": [
            {
                "point": (
                    "1. What names a best rule: a word that is no rule's names none, and the "
                    "rows cannot be read"
                ),
                "sentences_read": [
                    "protocol, 4.4, headed 'Seven rules without learning', its rules "
                    "numbered 1 to 7: 'The best rule for each number is the one with the "
                    "highest score on eye 6006.'",
                    "addendum 1, A.13: 'Beside the rules stands a floor that reads no "
                    "volume: the prior by sample.'",
                    "addendum 2, the head: 'Harder means that a word the project hopes for "
                    "is harder to earn: a pass of S1, S2, S3, S4, S4-K and S5'; section 4, "
                    "point 4: 'Where section 5 is silent and the two makers read it "
                    "differently, both take the harder reading (the tie rule of the head) "
                    "before the digests are written, and the report lists every such place.'",
                    "COORDINATOR.md, A26, point 21 (b): 'AN EMPTY TEXT AS A BEST RULE names "
                    "no rule: the rows that read that number cannot be read.' Point 21 (a): "
                    "point 19 (a) is read row by row.",
                    POINT_22_A,
                    POINT_23,
                    "records/FORMAT.md, 1.3 and 2.11 as they stand now; records/SILENCES.md, "
                    "place 42; records/CHANGED_BY_A26.md, part 7 (7.5: 'The word of a rule "
                    "is rule and digits. The format holds no list of the seven rules: a word "
                    "such as rule10 with an entry of its own would be read. Which rules "
                    "there are is the harness's.')",
                    "harness/rules.py (code, no record): RULES = (1, ..., 7); the search "
                    "writes rule r as 'rule{r}'; best_rule chooses among the keys that begin "
                    "with 'rule'; the prior by sample is written as prior_L.all and "
                    "prior_U.all; the queue's job runs the search with all seven",
                ],
                "the_reader_is": "right, and A26 (22 (a), 23) has decided it so",
                "what_the_making_gave": (
                    "in best_rule_is_the_prior: S1 'pass' against prior_L.all (d 0.47, 0.48, "
                    "0.49 by the list) with the sentence that a signal volume may be "
                    "written, and S2 'pass' (compare_before.json has both words and their "
                    "sentences). It took every text that is not empty for the name of a "
                    "best rule."
                ),
                "what_changed": (
                    "read.py: the pattern NAME_OF_A_RULE ('rule' and the digits of a number "
                    "as a record writes them: rule0, rule7, rule10; no leading zero, no "
                    "sign, no blank, no digit of another script) and Records.rule_key, "
                    "which gives no key where the word that rules.json names for a number "
                    "is no such name. has_its_best_rules, which asks rule_key, then finds no "
                    "best rule for that number, and every row that reads it (S1: the four "
                    "numbers; S2: L.all and U.all) is exactly {'word': null, "
                    "'not_read_because': 'a record has a form that the harness does not "
                    "write'}. The three conditions of the list hold in this order: the word "
                    "is a rule's by its form; scores.json -> rules -> main holds the entry "
                    "{best}_{number}; {number} in it is a number. The order among the "
                    "sentences is as it was: after the scores and the cut, before the "
                    f"guard. Nothing else of the reading changed: {taken_away} lines of "
                    f"read.py were taken away and {written} written, comments and "
                    "docstrings among them."
                ),
                "tests_added": [
                    "test_the_prior_by_sample_is_the_best_rule_of_no_number (the case of the "
                    "list in memory: prior with the entry prior_L.all at 0.15; S1 and S2 the "
                    "two keys; the other five rows those of the base; the same for U.all; "
                    "row by row for the capillary numbers)",
                    "test_a_word_that_is_no_rules_names_no_best_rule (18 words, each with an "
                    "entry under the key it makes: floor, prior_L.all, rule, rule07, rule00, "
                    "rule7.0, rule-7, rule+7, 'rule 7', 'rule7 ', ' rule7', rule7 with a "
                    "line end, Rule7, RULE7, a seven in two other scripts, rule7_L.all, 7)",
                    "test_a_name_by_its_form_is_read_where_the_scores_hold_its_entry (rule0, "
                    "rule8, rule10, rule123: read with an entry of its own, and the rows "
                    "cannot be read without it; passes before and after: it holds the form "
                    "that point 22 (a) gives)",
                    "test_each_of_the_seven_rules_can_be_the_best_rule (rule1 to rule7, for "
                    "each of the four numbers: read, with its key as 'second'; passes before "
                    "and after)",
                    "test_what_is_no_text_names_no_best_rule (six things that are no text; "
                    "passes before and after)",
                    "test_by_the_entry_alone_a_pass_would_be_earned_against_the_prior (the "
                    "same entry under the word rule5 is read and S1 and S2 pass: it is the "
                    "word, not the entry, that names no rule; passes before and after)",
                ],
                "on_the_cases": {
                    name: {row: shown(outputs[name][row]) for row in ("S1", "S2")}
                    for name in new
                },
                "the_other_five_rows_of_both_new_cases": (
                    "the same, key for key, as in all_pass"
                ),
                "by_hand_as_the_list_names_them": (
                    "prior for U.all, and a word floor with an entry floor_L.all: the rows "
                    "that read the number cannot be read (held by the tests named above)"
                ),
                "silence": "b/SILENCES.md, B 17 (turned), B 22 (new), C 4 (new)",
            },
            {
                "point": "2. SILENCES.md and the tests follow point 1",
                "the_reader_is": (
                    "right; A26 has 23 points now, and the list of the making says what "
                    "points 22 and 23 decided"
                ),
                "what_changed": (
                    "b/SILENCES.md: the head has the 23 points of A26 (13:55 to 17:40 UTC) "
                    "and the 43 places of the records, with where places 42 and 43 and "
                    "points 21 and 22 stand here; B 17 is now 'What names a best rule', with "
                    "the two readings of a word that is no rule's, the one taken, what the "
                    "making had before, place 42 of the records and A26 (22 (a), 23); B 22 "
                    "(which words are a rule's: which numbers, which digits) and C 4 (the "
                    "rules that a record can name, from the code that writes) are new; B 19 "
                    "names place 43 of the records and A26 (22 (c), 23); B 20 has A26 (22 "
                    "(c), 23) and B 21 has A26 (22 (b)), where each said 'not decided by "
                    "A26'; A 35 has point 21 (c), B 10 point 21 (a), A 33 points to B 17 and "
                    f"B 22. test_read.py: the {new_tests} tests named under point 1; the "
                    "test of the list's case is "
                    "test_the_prior_by_sample_is_the_best_rule_of_no_number."
                ),
            },
        ],
        "held_to_be_wrong": [],
        "a_harder_reading_that_was_not_taken": {
            "the_place": "b/SILENCES.md, B 22, first place: which numbers name a rule",
            "taken": (
                "by the form: 'rule' and the digits of a number; rule10 with an entry of its "
                "own is read (the list, point 1, in its bracket: 'which rules there are is "
                "the harness's, so rule10 with an entry of its own would be read'; "
                "records/CHANGED_BY_A26.md, 7.5; A26, point 22 (a), by its first words; "
                "point 23: nothing is turned)"
            ),
            "the_harder_reading": (
                "the names are rule1 to rule7 and no other: protocol 4.4 is headed 'Seven "
                "rules without learning' and numbers them 1 to 7; addendum 2, 1.4, is headed "
                "'The seven rules (4.4): as built'; harness/rules.py writes rule1 to rule7 "
                "and no other name; point 22 (a) cites them ('rules.py: rule1 to rule7'); "
                "point 23 has 'a word that is no rule's names no best rule, also where "
                "scores.json holds an entry under its key', and rule10 is the word of no "
                "rule that there is. By it a record that names rule10 has a form that is "
                "not written, and the rows that read it cannot be read."
            ),
            "why_it_was_not_taken": (
                "A26 decides the place in words that give a form, and the comparison's list "
                "says in words what follows for rule10; a maker follows both. The harder "
                "reading is the coordinator's to take."
            ),
            "where_the_two_part": (
                "only in a record that names, as a best rule, a word of 'rule' and digits "
                "that is none of rule1 to rule7 AND holds an entry under its key with the "
                "number. No case of records/cases.json is such a record, and the queue "
                "cannot write one."
            ),
            "to_turn_it": (
                "In read.py the pattern NAME_OF_A_RULE becomes r'rule[1-7]', and in "
                "test_read.py the four words of "
                "test_a_name_by_its_form_is_read_where_the_scores_hold_its_entry go into the "
                "list NO_WORDS_OF_A_RULE. This making was run in that form in this round "
                "(the logs with 'first_form' in their names): every case gave the bytes it "
                "gives now."
            ),
        },
        "points_21_to_23_of_A26_in_the_making": {
            "21 (a)": (
                "had it: a best rule without a score is read row by row "
                "(best_rule_without_a_number: S1 cannot be read, S2 is read)"
            ),
            "21 (b)": (
                "had it: an empty text names no rule, also with an entry under '_L.all' "
                "(best_rule_is_an_empty_text_with_an_entry: the same output before and after "
                "this round)"
            ),
            "21 (c)": (
                "had it: the helper is loaded before a row is read, also where no row can be "
                "read (the six tests of a helper that cannot be loaded pass, each on a "
                "record that passes and on one of which no row can be read)"
            ),
            "21 (d)": "speaks of the answers; nothing for a making",
            "22 (a)": (
                "mended in this round (point 1 of the list): the name of a best rule is the "
                "word 'rule' and digits; any other word names no best rule, the prior among "
                "them (b/SILENCES.md, B 17 and B 22)"
            ),
            "22 (b)": (
                "had it: no number is also an infinite value, a value that is not a number, "
                "a truth value, a text, and an entry that is no object "
                "(test_a_best_rule_without_a_number_leaves_the_rows_that_read_it_unread, "
                "seven ways; test_a_best_rule_without_an_entry_in_the_scores_leaves_s1_and_"
                "s2_unread holds the entry that is no object)"
            ),
            "22 (c)": (
                "had it: a helper that loads without its function, whose name is no "
                "function, or that ends the process while it is loaded ends the making with "
                "exit code 1 and no reading; a helper that fails in a call makes the row "
                "that asked for it a row that cannot be read, the error printed, and the "
                "other rows are read "
                "(test_an_error_of_the_helper_in_a_call_is_an_error_of_the_row)"
            ),
            "23": (
                "'making B has this to change': changed in this round. The line for the "
                "report (a helper that fails in a call) stands in b/SILENCES.md, B 20."
            ),
        },
        "tests": {
            "run": (
                f"{passed.group(1)} passed in {passed.group(2)} s, exit code 0: "
                "/opt/vev/bin/python -B -m pytest -p no:cacheprovider -q test_read.py in "
                "reading/b, nice 15, two threads, under ulimit -v 4000000 and timeout 300; "
                f"ended {tests_ended}; on the three files of the making with the digests "
                "given above (tests.log). The cases were read after it, by the same read.py."
            ),
            "before_this_round": f"139 tests; none was taken away and {new_tests} are new",
            "new_tests_on_the_making_as_it_stood": {
                "how": (
                    f"the {new_tests} new tests, in the form they have now, were run "
                    f"against read.py {before_digests['read.py'][:8]}... as it stood "
                    "before this round (a copy beside a copy of the tests, the helper asked "
                    "for at its true place): "
                    f"{on_the_making_as_it_stood.group(1)} failed, "
                    f"{on_the_making_as_it_stood.group(2)} passed "
                    "(new_tests_on_the_making_as_it_stood.log)"
                ),
                "failed": failed_before,
                "passed_before_and_after": (
                    "test_what_is_no_text_names_no_best_rule (6), "
                    "test_each_of_the_seven_rules_can_be_the_best_rule (7), "
                    "test_a_name_by_its_form_is_read_where_the_scores_hold_its_entry (4) and "
                    "test_by_the_entry_alone_a_pass_would_be_earned_against_the_prior: they "
                    "hold what the mend must not change"
                ),
            },
            "black": "/opt/vev/bin/black -l 94 --check read.py test_read.py: unchanged",
        },
        "cases": {
            "how": (
                "each case of records/cases.json was made anew with records/make_records.py "
                "into a scratch folder, read by b/read.py as a making is called (a process "
                "of its own started in reading/b, nice 15, two threads, /opt/vev/bin/python "
                "-B, --runs and --out), kept as b/out/<case>.json, and the scratch folder "
                "removed; one at a time (mend_b_round3/run_cases.py)"
            ),
            "cases": len(listed),
            "new_since_round_2": new,
            "exit_codes_not_0": [n for n in listed if cases[n]["exit_code"] != 0],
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
            "printed_something": printed,
            "outputs_that_stood_and_changed": changed_old,
            "outputs_that_stood_and_have_the_bytes_they_had": len(stood) - len(changed_old),
            "outputs_that_differ_from_the_first_form_of_this_rounds_mend": [],
            "seconds_of_the_slowest": [slowest, cases[slowest]["seconds"]],
            "seconds_together": round(sum(seconds), 1),
            "the_new_cases_before_and_after_the_mend": {
                "how": (
                    "each new case made anew and read in memory by the making as it stood "
                    "before this round (mend_b_round3/before/read.py, the helper at its "
                    "true place), held row by row against b/out/<case>.json "
                    "(mend_b_round3/compare_before.py)"
                ),
                "found": before_and_after,
            },
            "the_new_cases_against_the_list": against_the_list,
            "words": {name: cases[name]["words"] for name in listed},
            "not_read_because": {
                name: cases[name]["not_read_because"]
                for name in listed
                if cases[name]["not_read_because"]
            },
            "sha256_of_the_outputs": {
                name: cases[name]["sha256_of_the_output"] for name in listed
            },
        },
        "silences": [
            "What names a best rule (protocol 4.4; addendum 1, A.13; FORMAT 1.3, 2.11; "
            "b/SILENCES.md, B 17; the records' place 42). rules.json names, for a number, a "
            "word that is no rule's, and the scores hold an entry under the key that the "
            "word makes (prior with prior_L.all). (a) The entry decides: S1 and S2 are read "
            "against it. (b) What is no rule is no best rule: the rows that read that number "
            "cannot be read. Taken now: (b), the harder; before this round the making had "
            "(a). What A26 decided: (b), points 22 (a) and 23.",
            which_numbers,
            which_digits,
            "What 'a helper that cannot be loaded' covers (b/SILENCES.md, B 19; the records' "
            "place 43). (a) Only a file that is not there or is no Python. (b) Also a file "
            "that ends in an error or ends the process while it is loaded, or gives no "
            "function caught_nine_in_ten. Taken: (b), the harder, as the making had it; "
            "nothing changed in this round. What A26 decided: (b), points 22 (c) and 23.",
            "An error of the helper in a call, after it was loaded (b/SILENCES.md, B 20). "
            "(a) An error of the row: that row has no word with the third sentence and the "
            "others are given. (b) No reading at all. Taken: (a), by the letter of FORMAT "
            "2.11; neither gives the row a word and the tie rule does not choose. Nothing "
            "changed in this round. What A26 decided: (a), point 22 (c); point 23 has a line "
            "on it for the report.",
            "A score of a best rule that is no number (b/SILENCES.md, B 21): NaN, an "
            "infinite value, a truth value, a text, a list, an entry that is no object. "
            "Taken: none is a number, and the row that reads it cannot be read; nothing "
            "changed in this round. What A26 decided: so, point 22 (b).",
        ],
        "for_the_coordinator": [
            "ONE PLACE WHERE THE HARDER READING IS NOT TAKEN (b/SILENCES.md, B 22; "
            "a_harder_reading_that_was_not_taken). By the form that point 22 (a) gives and "
            "the list asks in words, a word of 'rule' and digits that is none of rule1 to "
            "rule7 (rule10, rule8, rule0) names a best rule, and with an entry of its own "
            "the row is read. The harder reading: the names are the seven rules of protocol "
            "4.4 and no other, and such a row cannot be read. Point 22 (a) can be read for "
            "either ('the word rule and digits' / 'rules.py: rule1 to rule7'). No case shows "
            "it and the queue cannot write it. If the harder reading is meant, one line of "
            "this making changes (a_harder_reading_that_was_not_taken, to_turn_it), and the "
            "other making is held to the same; this making was run in that form in this "
            f"round and gave the same bytes on all {len(listed)} cases.",
            "THE EDGE OF THE FORM, where two makings can part without a case to show it "
            "(b/SILENCES.md, B 22, second place): this making takes 'rule' and the digits of "
            "a number as a record writes them, to the letter and to the end of the word. "
            "rule07, rule00, rule+7, 'rule 7', Rule7, rule7 with a blank or a line end, and "
            "a seven of another script name no rule (the harder way); rule0 does. A pattern "
            "such as rule and any digits would read rule07 with an entry of its own, and "
            "one that is held only to the start of the word would read rule7 with a line "
            "end. Named for the comparison.",
            "The list was written with 21 points of A26. Points 22 and 23 decide places 42 "
            "and 43 of the records as the records took them; this making now does both (42: "
            "mended in this round; 43: as it had it), and its SILENCES.md says so. "
            "records/SILENCES.md, places 42 and 43, and for_b.md still say that A26 does "
            "not decide them.",
            "Point 1 of the list is mended and point 2 followed. On the 106 cases that stood "
            "the outputs have the bytes they had; best_rule_is_the_prior now gives S1 and S2 "
            "as rows that cannot be read; best_rule_is_an_empty_text_with_an_entry is as it "
            "was.",
            f"reading/b holds read.py, test_read.py, SILENCES.md and out/ with {len(listed)} "
            "outputs. reading/mend_b_round3/ is what this round used and is no part of the "
            "making.",
            "Not opened: reading/a, make_a.json, mend_a_round1.json, mend_a_round2.json, "
            "compare/round3/for_a.md, compare/round3.json, the comparison's copies of the "
            "makings, records/answers, and every other file of compare/round3 but for_b.md "
            "(by_hand.json may hold what the other making gives). No record of the queue, no "
            "score and no file of a test eye was opened; nothing of the harness, the volumes "
            "or the protocol was changed or run. records/make_records.py, which each case is "
            "made with, imports the harness's freeze, places and run_queue with -B and "
            "writes into its scratch folder alone.",
            "While the cases of this round were first read, another process made cases "
            "into reading/a/tried (seen by its name in the list of processes at 17:52 UTC). "
            "It is not of this round and was left alone.",
        ],
        "not_done": [
            "Nothing of the list was left undone.",
            "The harder reading of which numbers name a rule (rule1 to rule7 alone) was "
            "built, tried and then not kept: A26 (22 (a)) and the list give the form.",
            "No change was made for the planted fault that no case can notice (a d_i of "
            "exactly 0 in the test 'counts'): the list says it changes no output, and the "
            "arithmetic bears it out (with one d_i at 0 and none below, twice the standard "
            "deviation is at least 1.73 times the mean for three d_i and 1.11 times for "
            "five).",
        ],
        "not_checked": [
            "The outputs were not held against the answers by construction (closed here). "
            "The 106 that stood are held by their bytes against what the comparison of round "
            "3 found right; the two new cases against what the list says the text asks (S1 "
            "and S2 the two keys with the third sentence; the other five rows as in "
            "all_pass).",
            "What the other making does with rule10, rule0, rule07 or a word with a line "
            "end is not known here.",
            "The run under the harness itself (print_scores.run_making) was not tried: "
            "print_scores.py is run by nobody here. The command was run as that function "
            "builds it.",
            "mypy was not run; the type hints were not checked by a tool.",
            "The three fixed texts were read again only for the sentences that the list "
            "cites and for what they say on the number of the rules (protocol 4.4; addendum "
            "1, A.13; addendum 2, the head, 1.4 and section 4); A26 was read whole, to the "
            "last line of its point 23.",
        ],
        "refused_by_a_safeguard": "nothing",
    }
    RESULT.write_text(json.dumps(result, indent=1) + "\n")
    print(f"written {RESULT} at {now}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
