"""The sentences of the result of round 4 (``texts_of_the_result.json``), written by hand;
the counts in them are taken from the files that the tools of this folder wrote.

    texts.py
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
READING = HERE.parents[1]


def held(name: str) -> dict:
    return json.loads((HERE / name).read_text())


def megabytes(folder: Path) -> str:
    return subprocess.run(
        ["du", "-sm", str(folder)], capture_output=True, text=True, check=True
    ).stdout.split()[0]


def main() -> int:
    faults = held("faults.json")
    outside = held("outside.json")
    by_hand = held("by_hand.json")
    again = held("helper_again.json")
    states = held("helper_states.json")
    helper_faults = held("helper_faults.json")
    harness = held("as_the_harness.json")
    tests = (HERE / "records_tests.log").read_text().strip().splitlines()[-1]
    planted = {m: sum(one["planted"] for one in faults[m].values()) for m in "ab"}
    noticed = {m: sum(bool(one.get("noticed")) for one in faults[m].values()) for m in "ab"}
    parted = [state for state, one in states.items() if not one["the_two_end_alike"]]
    by_hand_parted = [what for what, one in by_hand.items() if one["the_two_differ_in"]]
    as_cases = {c: one for c, one in harness.items() if "files_it_made" in one["a"]}
    run_as_the_harness = len(as_cases)
    seconds = [one[m]["seconds"] for one in as_cases.values() for m in "ab"]
    of_the_helper_faults = (
        f"{sum(bool(one.get('noticed')) for one in helper_faults.values())} of "
        f"{sum(one['planted'] for one in helper_faults.values())}"
    )
    lines = {m: len((HERE / m / "read.py").read_text().splitlines()) for m in "ab"}
    size = megabytes(READING)
    texts = {
        "in_three_sentences": (
            "On the 108 made-up cases that the records held, each made anew, the two makings "
            "agree in every name and both give every answer by construction, and both now do "
            "what the lists of round 3 and points 22 and 23 of A26 ask. They are not done: "
            "they part in two places that A26 does not decide and that no record of the queue "
            "and no run under the harness can reach: making A takes a rule's word with a zero "
            "before its number (rule07) for the name of a best rule and gives 'pass' for S1 "
            "and S2 on the new case best_rule_with_a_leading_zero, where the harder reading, "
            "which making B takes, is a row that cannot be read; and making B takes whatever "
            "can be called under the name caught_nine_in_ten for the helper and writes a "
            "reading in four states of another file in the helper's place, where making A, by "
            "the harder reading, ends with an error and writes none. "
            f"{noticed['a']} of {planted['a']} faults planted in A and {noticed['b']} of "
            f"{planted['b']} in B are noticed by a made-up case, the one left in each cannot "
            "change any output, and the records now hold 110 cases and 47 silences, with "
            "points 22 and 23 of A26 in their words."
        ),
        "made_anew": (
            "Every case of cases.json was made anew by records/make_records.py in this round, "
            "twice. Once case by case, each in a process of its own, with its texts held file "
            "by file against the texts that rounds 2 and 3 keep (bundles_made.json): all 108 "
            "cases that stood have the digest of records/digests_of_the_cases.json and the "
            "same texts, so they are read from compare/round2/bundles and compare/round3/"
            "bundles and not kept twice; the two new cases are kept in compare/round4/bundles. "
            "And once in one run for the digests (make_records.py --digests): the 108 digests "
            "that stood are the ones they were."
        ),
        "the_helper": (
            "In the runs on all 110 cases in memory the distinct (spread, margin, n) that the "
            "two makings ask for were taken from what the frozen helper gave in rounds 1 to 3 "
            "(caught_nine_in_ten_of_rounds_1_to_3.json); the planted faults of this round "
            "asked for no number beyond those that the rounds before had kept (no file "
            "caught_nine_in_ten.json was written). In this round the helper was called anew "
            "for what the "
            f"makings as they stand ask on the cases: {again['called_anew']} of "
            f"{again['asked_on_the_cases']} called, {again['the_same_number']} gave the same "
            f"number, not reached in the time: {len(again['not_reached_in_the_time'])} "
            "(helper_again.json). As the harness runs a making, both makings called the "
            f"frozen helper themselves, on {run_as_the_harness} cases."
        ),
        "which_is_right_where_they_differ": (
            "best_rule_with_a_leading_zero (new in this round): B and the answer agree, A "
            "differs. The answer is the harder reading by the tie rule of addendum 2 (its "
            "head; section 4, point 4). A26, point 22 (a), has 'THE NAME OF A BEST RULE is the "
            "word rule and digits, as the harness names its rules (rules.py: rule1 to rule7). "
            "Any other word under best_rule names no best rule'. The harness writes a rule as "
            "rule and its number, never with a zero before it; FORMAT 1.3 has 'the digits of "
            "the rule's number'; and by A's reading a pass of S1 and of S2 is read from an "
            "entry that the harness cannot write. A26 does not decide the place (its sentence "
            "can be read by 'digits' alone), so the answer is a choice of this round for the "
            "coordinator to confirm or turn. On no case do all three differ, and on no case "
            "do the two makings agree against the answer."
        ),
        "as_the_harness": (
            "as_the_harness.py: a process of its own, started in the folder of the file, nice "
            "15, two threads, /opt/vev/bin/python -B, the frozen helper called for real, on a "
            "runs directory made anew; held: exit code 0, that what it wrote is what it gives "
            "in memory by the rule of the harness, that it made one file and left every file "
            "of the made-up runs directory as it was; and once from a place without the helper"
        ),
        "helper_states": (
            "helper_states.py: each making copied to a place where another file stands at "
            "../../protocol/power_of_the_rule.py, run on all_pass as the harness runs a "
            "making; the frozen helper was not touched. 27 states: the 11 of round 3 and 16 "
            "more (what a function of the file is; what ends the process; what a function "
            "gives)"
        ),
        "helper_faults": (
            "helper_faults.py: a fault where a making loads the helper cannot be noticed by a "
            "made-up record, so each of seven (four in A, three in B) was tried as the states "
            "of the helper are tried: the copy with the fault and the making as it stands, "
            "run as the harness runs a making with another file in the helper's place"
        ),
        "names": (
            "names.py: both makings, in memory, on the base case with the best rule of L.all "
            "written as another word and an entry under the key that the word makes (the "
            "numbers of rule7_L.all)"
        ),
        "read_against_the_texts": [
            f"Both makings were read whole in this round (a/read.py {lines['a']:,} lines, "
            f"b/read.py {lines['b']:,} lines), by a reader who wrote neither and had read "
            "neither before, against section 5 of the protocol (the three words, where the "
            "margins come from, seeds 3 and 4, what a 'no' is worth, the three guards, the "
            "table and what follows it), 3.6, 4.2 (thresholds, arm N, trained out), 4.4, "
            "section 6 (the queue and the cuts), 12.7 and 12.8; addendum 1, A.9, A.10, A.13, "
            "A.15, section C, E.4 and E.6; addendum 2, the head (the tie rule), 1.5, 2, 3, 4 "
            "and 6.3 and the rows of its section 9 on the reading, the rate e, step 11 and the "
            "two scorers; A26 whole (its 23 points) and A27; FORMAT.md whole.",
            "The three words: 'counts' asks every d_i above 0, the mean above m and the mean "
            "above twice the standard deviation, each strictly, in both; 'counts at -m' turns "
            "the signs; 'stays' is loose (every d_i at or below b, the mean plus twice the "
            "standard deviation at or below b); 'within' reads 'between -b and +b' without the "
            "ends and the size as the size of the mean plus twice the standard deviation, at "
            "or below b, with the other readings under two_readings for S4 alone. The "
            "standard deviation has n - 1 in both. Every test is decided on exact fractions "
            "of the decimal numbers that the record holds; no square root enters a test.",
            "Seeds 3 and 4: called where the row (or a half of S4-K) is 'not decided' on three "
            "seeds and a difference of its own that calls is not decided with 4 * variance "
            "above the square of its margin (addendum 1, A.15, point 3); for all arms of the "
            "row (addendum 2, section 4, point 4); none for S2x, the rate e, the differences "
            "against 2D-P and against a best rule by H, a score of S2 without a ceiling, after "
            "a cut of an arm (whole, or its seeds 1 and 2), under the guard, or where the row "
            "fails by the other reading of a place; five seeds only from runs of step 11 at "
            "the steps of the row; the call is asked of three seeds alone, so there is no "
            "third round; a word decided on three seeds stands. The same in both.",
            "The table, cell by cell: S1 (all four at +0.05, the capillary rows among them; "
            "the fail in the row 'all' of L or of U at +0.02 with H counting there at +0.05; "
            "'nothing to learn' where the row stays and H does not count), S2 (both stay at or "
            "below 0.05 with H a ceiling in both; either counts where H is a ceiling; 'not "
            "read: H is no ceiling' by score), S2x (no word; either counts at +0.05; both "
            "within 0.02), S3 (addendum 1, A.9: R less Z and X less Z count at +0.05 in that "
            "one score; the fail on R less Z in L and in U without X; X cut; the rate e at +0 "
            "on the L marks in every case and on the U marks where the pass was earned in U), "
            "S4 (either counts at +0.02; both within 0.02; N with its own thresholds, those of "
            "eye 6006 beside), S4-K (wiring at +0.05 and at or below +0.02, depth against 2D-V "
            "at +0.02 and -0.02, every test in both forms of K2), S5 (at least one of the four "
            "counts at +0.02, K2 in both forms; every one of the four stays at or below "
            "+0.02). The same in both, and as the texts have it. A pass and a fail of one row "
            "cannot hold together in any of them.",
            "The guards, the cuts and 'trained out': as FORMAT 2.5 and A26, points 13, 14, 18 "
            "and 20, have them, in both: 'trained out: not checked' first, then 'not decided: "
            "not trained out' at 4,000 steps; an arm that a cut took whole is no arm of the "
            "row; from cut 5 S3 and from cut 6 S4 and the wiring half are 'not decided' "
            "whatever runs stand; under a word of the guard no key holds a word of the "
            "reading.",
            "The sentences: both name the 55 sentences of FORMAT 2.9 in its order, and every "
            "one is said in some case (check_form.json). Whether a sentence applies is in no "
            "answer (A26, point 21 (d)); it was held by reading both against FORMAT 2.9 and by "
            "the two agreeing in every name on 109 of 110 cases.",
            "What changed since round 3 (each making held against its copy of round 3): in A "
            "the loading of the helper alone (an end of the process while the file is loaded "
            "is caught and made an error; the name has to be a function); in B the name of a "
            "best rule alone (a pattern, and its use where the key of the best rule is made). "
            "No other line of either changed.",
            "What a making does that no sentence asks: for A, point 1 of its list (a zero "
            "before the number of a rule). For B, point 1 of its list (what can be called and "
            "is no function). Nothing else was found.",
        ],
        "findings_for_a": [
            {
                "point": 1,
                "what": "a rule's word with a zero before its number (rule07) is taken for "
                "the name of a best rule; the rows cannot be read",
                "sentence": "A26, point 22 (a): 'THE NAME OF A BEST RULE is the word 'rule' "
                "and digits, as the harness names its rules (rules.py: rule1 to rule7). Any "
                "other word under best_rule names no best rule'. FORMAT.md, 1.3, as it stands "
                "now: 'its word is rule and the digits of the rule's number ... without a "
                'zero before it\'. harness/rules.py writes f"rule{rule}" for the rules 1 to '
                "7. Addendum 2, section 4, point 4: 'Where section 5 is silent and the two "
                "makers read it differently, both take the harder reading (the tie rule of "
                "the head) before the digests are written'. Not decided by A26.",
                "case": "best_rule_with_a_leading_zero (new)",
                "a_gives": "S1 'pass' (R-rule.L.all with second 'rule07_L.all' and d [0.12, "
                "0.13, 0.14]; the sentence S1.pass.a_signal_volume_may_be_written_if_S2_"
                "passes_and_the_checks_hold) and S2 'pass' (H-rule.L.all with second "
                "'rule07_L.all' and d [0.14, 0.16, 0.16]; S2.pass.a_volume_with_random_"
                "physics_may_be_written)",
                "the_text_asks": "S1 and S2 are each exactly {word: null, not_read_because: "
                "'a record has a form that the harness does not write'}; the other making "
                "gives that",
            },
            {
                "point": 2,
                "what": "its SILENCES.md and its tests follow: part 2 names forty-three "
                "places of the records (there are 47); B7 does not say that a zero before "
                "the number is not how rules.py writes a rule; a test for point 1",
                "sentence": "records/SILENCES.md, places 44 to 47; FORMAT.md, 1.3",
            },
        ],
        "findings_for_b": [
            {
                "point": 1,
                "what": "a name caught_nine_in_ten that can be called and is no function (an "
                "object with a call, a class, a built-in function, a function with some "
                "arguments set) is taken for the helper: a reading is written",
                "sentence": "A26, point 22 (c): 'A helper that loads without its function, or "
                "that ends the process while it is loaded, is a helper that cannot be "
                "loaded: an error and no reading'. A26, point 23: 'a helper whose function is "
                "no function ... are helpers that cannot be loaded'. Protocol, section 5: "
                "'protocol/power_of_the_rule.py, function caught_nine_in_ten(spread, margin, "
                "n)'. Addendum 2, section 4, point 4 (both take the harder reading). Not "
                "decided by A26 for these states.",
                "case": "no made-up record shows it (A26, point 21): each making run as the "
                "harness runs one, from a place where another file stands for the helper, on "
                "all_pass (helper_states.py, helper_states.json)",
                "b_gives": {
                    state: {
                        "exit_code": states[state]["b"]["exit_code"],
                        "wrote_a_reading": states[state]["b"]["wrote_a_reading"],
                    }
                    for state in parted
                },
                "the_text_asks": "an exit code that is not 0 and no file of --out in all "
                "four states; the other making ends with exit code 1 and writes none",
            },
            {
                "point": 2,
                "what": "its SILENCES.md and its tests follow: the head names 43 places of "
                "the records (there are 47); B 19 does not name what can be called and is no "
                "function; a test for each of the four states",
                "sentence": "records/SILENCES.md, places 44 to 47; FORMAT.md, 2.1",
            },
        ],
        "findings_on_the_records": [
            "The words of the records lagged behind A26: the head of FORMAT.md and places 42 "
            "and 43 of SILENCES.md said 'not decided by A26' of what points 22 and 23 (17:08 "
            "and 17:40 UTC) decided, and point 22 (b) (what is no number) and the second "
            "sentence of 22 (c) (a helper that fails in a call) stood in no sentence. Brought "
            "in: FORMAT.md (head, 1.3, 2.1, 2.11), SILENCES.md (head, places 35, 42, 43). No "
            "rule of the format changes for a record that the queue can write.",
            "No case had a rule's word with a zero before its number. The two makings part "
            "there, and no place of the records' silences spoke of it. Added: the case "
            "best_rule_with_a_leading_zero with its answer (the harder reading: S1 and S2 "
            "cannot be read), place 44 of SILENCES.md, and a sentence in FORMAT.md, 1.3.",
            "No case told a making that reads the start of a rule's word (or lets a line end "
            "after it through) from one that reads the whole word: two planted faults in each "
            "making were noticed by none of the 108 cases. Added: the case "
            "best_rule_with_a_line_end with its answer (S1 cannot be read; S2, which does not "
            "read L.capillary, is read: A26, points 22 (a) and 21 (a)).",
        ],
        "kinds_of_faults": (
            "The 82 and 81 of round 3 (comparisons turned loose or strict; 'either' for 'both' "
            "and the reverse; each guard left out; margins and bounds of the neighbouring row; "
            "n for n - 1; once for twice the standard deviation; a fail read off the mean "
            "without its spread; the wrong scorer; the rate e not read; seeds called on a "
            "wrong condition; a cut arm given a word; the capillary row not read; the ties "
            "turned to 'fail'; the points of A26; a best rule without a score or without a "
            "name), every one tried anew on the makings as they stand, one of B written anew "
            "because its maker had changed the text (b75), and two more in A and four in B for "
            "what the mends of round 3 wrote: the word of a rule matched at its start only, a "
            "line end after it let through, and in B a word that is no rule's and a zero "
            "before the number taken for a name. Beside them, where no made-up record can "
            f"notice a fault: seven faults where a making loads the helper, {of_the_helper_faults}"
            " noticed by a run with another file in the helper's place (helper_faults.json)."
        ),
        "the_one_that_is_not_noticed": (
            "a02 and b02, 'a d_i of exactly 0 counts': it cannot change any output "
            "(compare/round4/SILENCES.md, part 4) and is no fault"
        ),
        "present_state_of_a": (
            "'A zero before the number of a rule is taken for its name' was planted in B "
            "(b83) and is noticed by the new case best_rule_with_a_leading_zero; in A it "
            "cannot be planted, because A does so as it stands (its point 1). 'Whatever can "
            "be called is taken for the helper' was planted in A (ha4, helper_faults.json) "
            "and is noticed there; in B it cannot be planted, because B does so as it stands "
            "(its point 1)."
        ),
        "records_added_or_changed": {
            "added_cases": {
                "best_rule_with_a_leading_zero": "rules/rules.json names rule07 as the best "
                "rule of L.all, with an entry rule07_L.all (the numbers of rule7_L.all): S1 "
                "and S2 cannot be read; for the place where the two makings part (SILENCES "
                "44, not decided by A26); noticed fault: b83",
                "best_rule_with_a_line_end": "the best rule of L.capillary is written rule6 "
                "with a line end after it, with an entry under the key that it makes (the "
                "numbers of rule6_L.capillary): S1 cannot be read, S2 is read; for A26, point "
                "22 (a), and for the planted faults a83, a84, b84 and b85, which no case "
                "that stood noticed",
            },
            "changed_files": {
                "records/write_cases.py, cases.json, digests_of_the_cases.json": "two cases "
                "after the 108; the 108 that stood have the digests they had",
                "records/answers/work.py, WORKED.md, <case>.json": "two answers with their "
                "reasons, four lines more in the head of WORKED.md; every answer that stood "
                "has the bytes it had",
                "records/FORMAT.md": "the head, 1.3, 2.1, 2.11: points 22 and 23 of A26, and "
                "the two places that A26 does not decide (SILENCES 44 and 46)",
                "records/SILENCES.md": "the head; places 35, 42 and 43 say what points 21 "
                "(a), 22 and 23 decided; places 44 to 47 are new (47 places)",
                "records/test_records.py": "26 tests as before; they hold the two new "
                "records, the new sentences of the format and places 1 to 47",
                "records/CHANGED_BY_A26.md": "part 8",
                "records/make_records.py, conftest.py": "not changed",
            },
            "kept": "the files that changed, as they stood: compare/round4/"
            "records_as_they_stood.tar.xz; the digests of all 119 files as they stood: "
            "compare/round4/records_as_they_stood.sha256",
            "the_records_tests": tests,
        },
        "silences_where_the_two_differ": [
            "The digits of a rule's word (records' place 44, new; A's B7; B's part B, place "
            "22, second place). A: any digits make a name: rule07, rule00 and rule007 with an "
            "entry under their key are read, and S1 and S2 pass in the case "
            "best_rule_with_a_leading_zero. B: the digits are those of a number as a record "
            "writes it, without a zero before it: S1 and S2 cannot be read. Harder: B's: the "
            "harness never writes a zero before the number of a rule, and by A's reading a "
            "pass of S1 and of S2 is read from an entry that the harness cannot write. A26, "
            "point 22 (a), can be read both ways and does not decide it; by addendum 2, "
            "section 4, point 4, both take the harder reading.",
            "What a function of the helper's file is (records' place 46, new; A's B8; B's "
            "part B, place 19). Where the name caught_nine_in_ten can be called and is no "
            "function (an object with a call, a class, a built-in function, a function with "
            "some arguments set), A ends with exit code 1 and writes no reading, and B ends "
            "with exit code 0 and writes a reading with the words of the base. Harder: A's: "
            "no word of a row comes from a reading made with something else than the "
            "function of the frozen file, and A26, point 23, has 'whose function is no "
            "function'. A26 does not name these states. Under the harness none can arise.",
        ],
        "silences_where_both_read_alike": (
            "compare/round4/SILENCES.md, parts 2 and 3. One place where both take the same "
            "reading and it is not the harder one: which numbers a rule's word may hold "
            "(records' place 45, new): both read rule10, rule8 or rule0 with an entry of its "
            "own, by the form that A26, point 22 (a), gives; the harder reading, rule1 to "
            "rule7 alone, is not taken (B's maker built it and put it back) and is the "
            "coordinator's to take. Everywhere else both take the harder reading or what A26 "
            "decided; places 42 and 43 are decided by points 22 and 23 as both now read them. "
            "A helper that ends the process at once while it is loaded (os._exit) or in a "
            "call (sys.exit): both end with the exit code that the helper gave and write no "
            "reading (place 47, new; not decided by A26; the tie rule does not choose)."
        ),
        "for_the_coordinator": [
            "NOT DONE. A fifth round is needed, and it is the last that the run allows. A: a "
            "zero before the number of a rule (the case best_rule_with_a_leading_zero: 'pass' "
            "for S1 and S2 where the harder reading is a row that cannot be read); one "
            "pattern. B: what can be called and is no function is taken for the helper (four "
            "states of another file in the helper's place: exit code 0 and a reading); one "
            "test of the name. Neither can arise on a record that the queue writes or under "
            "the harness. On the 108 cases that stood the two agree in every name and give "
            "every answer.",
            "A CHOICE OF MINE TO CONFIRM OR TURN (records' SILENCES 44; FORMAT 1.3; the case "
            "best_rule_with_a_leading_zero): 'the word rule and digits, as the harness names "
            "its rules' (A26, point 22 (a)) is read so that a zero before the number names no "
            "rule. Taken by the tie rule and addendum 2, section 4, point 4, because the two "
            "makings read the sentence differently. If it is turned, B changes (one pattern), "
            "the answer of the case becomes 'pass' for S1 and S2, and the sentence of FORMAT "
            "1.3 goes.",
            "A CHOICE OF MINE TO CONFIRM OR TURN (records' SILENCES 46; FORMAT 2.1): 'a helper "
            "whose function is no function' (A26, points 22 (c) and 23) is read to cover a "
            "name that can be called and is no function: an exit code that is not 0 and no "
            "reading. No made-up record can show it. If it is turned, A changes (one line) "
            "and B stays.",
            "THE HARDER READING THAT NEITHER MAKING TAKES (records' SILENCES 45): rule10, "
            "rule8 or rule0 with an entry of its own is read by both, by the form of A26, "
            "point 22 (a). Only rule1 to rule7 are rules (protocol, 4.4; rules.py). B's maker "
            "asked this in mend_b_round3.json. If the coordinator takes the harder reading, "
            "both makings change one pattern, the choice on a zero before the number falls "
            "with it (rule07 is none of the seven), and no answer of a case changes. I did "
            "not make it a finding, because point 22 (a) gives the name by its form and point "
            "23 let the choices of round 3 stand; it is not mine to turn.",
            "FOR THE REPORT OR FOR A WORD (records' SILENCES 47): a helper that ends the "
            "process at once while it is loaded (os._exit), or whose function ends it in a "
            "call (sys.exit), ends both makings with the exit code that it gave, 0 among "
            "them, and without a reading. That is not 'an exit code that is not 0' (A26, "
            "point 19 (d)), and no making can do otherwise for the first short of loading the "
            "helper in a process of its own. print_scores.run_making refuses a making that "
            "wrote no file whatever its exit code, and the frozen helper does neither.",
            f"THE RECORDS CHANGED IN THIS ROUND: 110 cases (108 and two), FORMAT.md (head, "
            f"1.3, 2.1, 2.11), SILENCES.md (47 places), the answers, the test ({tests}), "
            "CHANGED_BY_A26.md (part 8). make_records.py did not change. The digests of the "
            "records for harness/reading.sha256 are to be taken after the last change. What "
            "stood before is kept in compare/round4.",
            "POINTS 22 AND 23 OF A26 IN THE MAKINGS: (22 (a)) both take only the word rule "
            "and digits for a name; the prior, the empty text, a rule's word with something "
            "after or before it, a capital letter, a sign and a digit of another script name "
            "none in both (names.json); they part on a zero before the number alone. (22 "
            "(b)) both read an infinite value, a value that is not a number, a truth value, "
            "a text and an entry that is no object as no number (by_hand.json; NaN in the case "
            "best_rule_without_a_number). (22 (c), 23) "
            "both end with exit code 1 and write nothing where the file is not there, is no "
            "Python, ends in an error or ends the process with sys.exit while it is loaded, "
            "has no such name, or the name is a number, a text or nothing; where the "
            "function fails in a call both give the rows that asked for it no word, with the "
            "fixed sentence, and read the others.",
            f"THE SIZE OF reading/: {size} MB of the 30 MB that the run allows. The bundles "
            "of the 108 cases that stood are read from compare/round2/bundles and compare/"
            "round3/bundles and not kept again.",
            "The comparison of round 5 can keep compare/round4/tools.py, make_bundles.py, "
            "run_all.py, faults.py (84 and 85 faults, as texts to replace: a fault whose text "
            "a maker changes has to be written anew; a83, a84, b83, b84 and b85 name the "
            "patterns that the makers will change), helper_states.py (27 states), "
            "helper_faults.py, names.py, by_hand.py, outside.py, as_the_harness.py, "
            "check_form.py and helper_again.py. tools.read_by sets making B's helper by the "
            "name _HELPER; if its maker renames that, the tool follows.",
        ],
        "not_checked": [
            f"As the harness runs a making, the copies were run on {run_as_the_harness} of "
            "the 110 cases (both new ones among them), once from a place without the helper "
            "and in 27 states of another file in the helper's place; on all 110 they were "
            "run in memory, from the same copies.",
            "Whether a sentence applies is in no answer (A26, point 21 (d)): held by reading "
            "both makings against FORMAT 2.9, by the two agreeing on every case but one, and "
            "by check_form.py for names and order.",
            "The makers' own tests (a/test_read.py, b/test_read.py) were not run by this "
            "round, and their SILENCES.md were read for the places that changed since round "
            "3 (A: B7 to B10 and part 6; B: the head, B 17 to B 22, part C, place 4) and by "
            "their heads elsewhere; for the 43 places that stood, this round rests on the "
            "comparison of round 3, whose groups it carries.",
            "print_scores.py, places.reading_refusal and the queue were not run or touched, "
            "and harness/reading.sha256 was not written. Of the files under harness/ this "
            "round read rules.py (how a rule is named and chosen), print_scores.py "
            "(run_making) and the lines of README.md on reading.sha256, and took the digests "
            "of print_scores.py and places.py; no record, no runs directory and no cache was "
            "listed or opened. make_records.py and the records' tests load modules of the "
            "harness to write and hold the layout of a made-up record, as in every round.",
            "Outside the records the two makings were held against each other only, with one "
            "cheap number in the place of the helper (outside.py, by_hand.py, names.py); no "
            "answer by construction stands for those records.",
            "Not read again in this round: amendments A15 to A25 of COORDINATOR.md, "
            "harness/DEPARTURES.md, points 56 to 79, and section 9 of the harness's README "
            "beyond its lines on reading.sha256 (the rounds before read them; nothing that "
            "this round found rests on them).",
            "How long a making runs on real spreads: on the made-up cases a run as the "
            f"harness took {min(seconds)} to {max(seconds)} seconds. The helper is slow at a "
            "large spread, it "
            "is called once for each distinct (spread, margin, n), and a making has an hour "
            "under the harness.",
            "mypy was not run; the type hints of what this round wrote were not checked by a "
            "tool. black -l 94 was run on every Python file that this round wrote or "
            "changed.",
        ],
        "refused_by_a_safeguard": "Nothing was refused by a tool or a safeguard.",
        "round_2": (
            "The paragraph of the task on what the first attempt of round 2 left is for the "
            "comparison of round 2 only. This is round 4: of compare/round2 and compare/"
            "round3 the kept bundles were read, and the tools of round 3 were read, copied "
            "into compare/round4 and used after that; nothing in the folders of earlier "
            "rounds was changed."
        ),
        "files_of_this_round": {
            "the lists": ["for_a.md", "for_b.md"],
            "the silences for the report": "SILENCES.md",
            "what was found": [
                "baseline.json",
                "outputs.json.xz",
                "caught_nine_in_ten_of_rounds_1_to_3.json",
                "records_after_this_round.sha256",
                "bundles_made.json",
                "faults.json",
                "check_form.json",
                "as_the_harness.json",
                "helper_states.json",
                "helper_faults.json",
                "names.json",
                "outside.json",
                "by_hand.json",
                "helper_again.json",
                "records_tests.log",
                "chain.log",
            ],
            "the tools": [
                "tools.py",
                "make_bundles.py",
                "run_all.py",
                "faults.py",
                "check_form.py",
                "as_the_harness.py",
                "helper_states.py",
                "helper_faults.py",
                "names.py",
                "outside.py",
                "by_hand.py",
                "helper_again.py",
                "chain_1.sh",
                "chain_2.sh",
                "texts.py",
                "write_result.py",
            ],
            "the records as they stood": [
                "records_as_they_stood.tar.xz",
                "records_as_they_stood.sha256",
            ],
            "outside this folder": [
                "reading/records (FORMAT.md, SILENCES.md, CHANGED_BY_A26.md, write_cases.py, "
                "cases.json, digests_of_the_cases.json, test_records.py, answers/work.py, "
                "answers/WORKED.md, two new answers)",
                "reading/compare/round4.json",
            ],
        },
        "by_hand_parted": by_hand_parted,
        "outside_trials": outside.get("trials"),
    }
    (HERE / "texts_of_the_result.json").write_text(json.dumps(texts, indent=1) + "\n")
    print("written;", size, "MB;", tests)
    return 0


if __name__ == "__main__":
    sys.exit(main())
