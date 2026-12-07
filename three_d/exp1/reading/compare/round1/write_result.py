"""Write the result of round 1 in full: ``reading/compare/round1.json``.

Every number in it is counted here from the files that the round wrote (``baseline.json``,
``faults.json``, ``outside.json``, ``as_the_harness.json``); the findings are written out
by hand below, as they stand in ``for_a.md``, ``for_b.md`` and ``SILENCES.md``.
"""

from __future__ import annotations

import json
import subprocess
import sys
from typing import Any

import tools

NEW_CASES = {
    "guard_not_checked_N": "the guard 'trained out' on S4 and S4-K: no key of the row holds a word of the reading (the two makings differ here)",
    "guard_not_checked_Z_sentences": "a word of the guard carries no sentence of a word",
    "S3_e_not_decided_no_seeds": "the rate e calls no seeds",
    "S3_counts_in_different_scores": "R less Z counts in L only and X less Z in U only: no pass",
    "S3_stays_in_one_score": "R less Z stays in U only: no fail",
    "S3_five_seeds_e_on_five": "S3 called and decided on five seeds; the tests on e read five d_i too",
    "S4K_depth_hurts_in_one_form": "depth hurts in one form of K2 only; a difference that is decided calls no seeds",
    "S4K_depth_calls_seeds": "a half of S4-K calls seeds for the three arms of the row",
    "S5_K2_first_form_counts_alone": "K2 counts in its first form only and no label counts: no pass of S5",
    "S1_calls_seeds": "S1 calls seeds 3 and 4",
    "S2_calls_seeds": "S2 calls seeds 3 and 4",
    "S5_calls_seeds": "S5 calls seeds 3 and 4",
    "cut_6_N_trained_again_no_seeds": "cut 6 with N trained again at 4,000 steps: no seeds are called (the two makings differ here)",
}


OPEN_POINT = {
    "what": "open, for the coordinator (both makers): after a cut of seeds a row can earn a pass from three seeds of 4,000 steps",
    "case": "none yet: cut_6_N_trained_again_no_seeds with R less N made to count at 4,000 steps in memory (outside.json)",
    "sentence": "protocol, section 6: 'seeds 1 and 2 of Z (S3 is then \"not decided\"); seeds 1 and 2 of N (S4 likewise)'; protocol, 4.2: 'both of its arms are trained with 4,000 steps on three seeds, once, the rule of section 5 is applied to those'; run_queue.plan, step 7b, trains seeds 1 and 2 of a cut arm again",
    "both_give": "S4 'pass' and 'wiring: pass' in S4-K, with the sentence seeds_1_and_2_of_N_were_cut beside the pass",
    "asked": "nothing is built until the coordinator has decided; the harder of the two readings is that section 6 is a rule: after cut 6 the word of S4 is 'not decided' (after cut 5 that of S3), and where the other reading gives 'fail' both words are given",
    "on_a_record_the_queue_can_write": True,
    "decided_by_A26": False,
}
REFUSED = (
    "One removal was refused by a built-in safety check of the tool, and it was not worked "
    "around: 'rm -rf work/*' in compare/round1, meant to clear what runs left that a time "
    "limit ended. So compare/round1/work still holds three made-up runs directories "
    "(edge_three_equal_d, five_seeds_beside and S4_five_seeds_pass, about 8 MB together; "
    "made-up records, no score of any method), and compare/round1 holds two empty logs "
    "(as_the_harness_1.log, as_the_harness_2.log). A person may remove them; nothing reads "
    "them."
)


def loaded(name: str) -> Any:
    return json.loads((tools.HERE / name).read_text())


def faults_of(held: dict[str, Any], old: set[str]) -> dict[str, Any]:
    planted = {name: one for name, one in held.items() if one["planted"]}
    noticed = {name: one for name, one in planted.items() if one["noticed"]}
    by_new_only = sorted(
        name
        for name, one in noticed.items()
        if not (
            set(one["cases_where_a_word_changes"])
            | set(one["cases_where_only_something_else_changes"])
        )
        & old
    )
    by_the_answer = sorted(
        name
        for name, one in noticed.items()
        if one["cases_where_the_answer_by_construction_notices"]
    )
    return {
        "planted": len(planted),
        "not_planted": sorted(set(held) - set(planted)),
        "noticed": len(noticed),
        "not_noticed": {
            name: one["kind"] for name, one in planted.items() if not one["noticed"]
        },
        "noticed_by_no_case_of_the_52_and_by_a_new_one": {
            name: planted[name]["kind"] for name in by_new_only
        },
        "noticed_by_an_answer_by_construction": len(by_the_answer),
        "noticed_by_the_making_as_it_stands_and_the_other_making_only": {
            name: planted[name]["kind"] for name in sorted(set(noticed) - set(by_the_answer))
        },
    }


def main() -> int:
    global RECORDS_TESTS
    said = tools.HERE / "records_tests.txt"
    RECORDS_TESTS = (
        "The records' own tests (reading/records/test_records.py) after the 13 cases were "
        "added: " + (said.read_text().strip() if said.exists() else "not run in this round.")
    )
    clock = subprocess.run(
        ["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], capture_output=True, text=True
    )
    baseline, faults = loaded("baseline.json"), loaded("faults.json")
    outside, harness = loaded("outside.json"), loaded("as_the_harness.json")
    cases = list(tools.cases())
    old = set(cases) - set(NEW_CASES)
    differ = {
        case: one["a_against_b"] for case, one in baseline.items() if one["a_against_b"]
    }
    a_answer = {
        case: one["a_against_the_answer"]
        for case, one in baseline.items()
        if one["a_against_the_answer"]
    }
    b_answer = {
        case: one["b_against_the_answer"]
        for case, one in baseline.items()
        if one["b_against_the_answer"]
    }
    of_a, of_b = faults_of(faults["a"], old), faults_of(faults["b"], old)
    as_they_should = [
        name
        for name, one in harness.items()
        if one["exit_code"] == 0
        and one["same_as_in_memory"]
        and one["left_the_records_and_its_folder_as_they_were"]
    ]
    exp = "three_d/exp1/"
    here = exp + "reading/compare/round1/"
    result = {
        "what": "round 1 of the comparison of the two makings of the reading of experiment 3D-1",
        "written": clock.stdout.strip(),
        "result_file": str(tools.HERE.parent / "round1.json"),
        "in_three_sentences": (
            f"On the {len(old)} made-up cases that the records held, the two makings agree in "
            "every name and both give every answer by construction; they also read every "
            "sentence of section 5 that was held against them as the texts have it. "
            f"{len(NEW_CASES)} cases were added, for planted faults that no case noticed and for "
            "two places where the makers had read a silence differently: on them A calls "
            "seeds 3 and 4 for a row whose arm lost seeds to a cut and was trained again "
            "(a record the queue can write, and the queue refuses those seeds), and B shows "
            "'pass' in three keys of a row that the guard 'trained out' gives no word. "
            f"Of {of_a['planted']} faults planted in A and {of_b['planted']} in B every one "
            "that can change an output is noticed by a case now; the makings are not done: "
            "A has four points to change and B three, one more point is open for both (after "
            "a cut of seeds both let a row pass from three seeds of 4,000 steps, where "
            "section 6 has 'not decided'), and amendment A26 of the coordinator, written "
            "while this round ran, has still to be brought into the format, the cases and "
            "both makings."
        ),
        "the_two_agree_on_every_record": not differ,
        "both_agree_with_the_answers_by_construction": not a_answer and not b_answer,
        "cases": {
            "held_before_this_round": len(old),
            "now": len(cases),
            "made_anew_with_the_digest_of_the_records": sum(
                1
                for one in baseline.values()
                if one["digest_is_that_of_the_records"] is not False
            ),
            "the_two_agree_in_every_name": len(cases) - len(differ),
            "a_gives_the_answer": len(cases) - len(a_answer),
            "b_gives_the_answer": len(cases) - len(b_answer),
            "where_the_two_differ": differ,
            "where_a_differs_from_the_answer": a_answer,
            "where_b_differs_from_the_answer": b_answer,
        },
        "run_as_the_harness_runs_a_making": {
            "runs": len(harness),
            "exit_code_0_the_same_as_in_memory_and_every_file_left_as_it_was": len(
                as_they_should
            ),
            "others": sorted(set(harness) - set(as_they_should)),
            "seconds_of_a_run": [
                min(one["seconds"] for one in harness.values()),
                max(one["seconds"] for one in harness.values()),
            ],
        },
        "findings_for_a": [
            {
                "point": 1,
                "what": "seeds 3 and 4 are called for a row whose arm lost seeds 1 and 2 to a cut and was trained again with 4,000 steps",
                "case": "cut_6_N_trained_again_no_seeds",
                "sentence": "addendum 1, A.15, point 3; protocol, section 6 (the cuts); FORMAT.md 2.7 'no arm of the row was cut and every arm has seeds 0, 1 and 2'; records/SILENCES.md 11 (e); run_queue.arms_of_step_11 refuses such a reading",
                "a_gives": "S4.seeds_3_and_4 = {called: true, arms: [R, N], trained: false} and the sentence seeds_3_and_4_are_called",
                "asked": "called false, arms [], no such sentence: the harder of two readings, and what the queue does",
                "on_a_record_the_queue_can_write": True,
                "decided_by_A26": False,
            },
            {
                "point": 2,
                "what": "a record without scores.json, or without a cut from 0 to 6, is given words",
                "case": "none: all_pass with a file taken away in memory (outside.json)",
                "sentence": "COORDINATOR.md, A26, point 12; protocol, section 5: 'A pass and a fail are both words that have to be earned'",
                "a_gives": "'not decided' in five rows from no scores, with the sentences of that word; the words of no cut where the cut is not known; X taken as cut at cut 7",
                "asked": "every row {word: null, not_read_because: <the sentence of A26, point 12>}",
                "on_a_record_the_queue_can_write": False,
                "decided_by_A26": True,
            },
            {
                "point": 3,
                "what": "the form of a row whose reading ends in an error (both makers)",
                "case": "none",
                "sentence": "COORDINATOR.md, A26, point 12",
                "a_gives": "{word: null, not_read_because: <the type and text of the error>}",
                "asked": "not_read_because 'a record has a form that the harness does not write', to the letter; the error is printed, not written into the row",
                "on_a_record_the_queue_can_write": False,
                "decided_by_A26": True,
            },
            {
                "point": 4,
                "what": "the making holds the SHA-256 of the helper and gives null for every caught_nine_in_ten where it is another file: no sentence asks it",
                "case": "none: nobody changes the helper",
                "sentence": "addendum 2, section 4, point 1; FORMAT.md 2.1; protocol, section 5 (what a 'no' is worth)",
                "a_gives": "null in every caught_nine_in_ten, exit code 0, a line in a log that nobody is shown",
                "asked": "the helper is called as it stands; its digest is the harness's to hold (harness/reading.sha256)",
                "on_a_record_the_queue_can_write": False,
                "decided_by_A26": False,
            },
            OPEN_POINT | {"point": 5},
        ],
        "findings_for_b": [
            {
                "point": 1,
                "what": "under the guard 'trained out' three keys of extra still hold a word of the reading",
                "case": "guard_not_checked_N",
                "sentence": "protocol, section 5, guard 1: 'no word from arms that were not'; section 6: 'is given no word'; FORMAT.md 2.6 calls wiring and depth 'the two words'",
                "b_gives": "S4.extra.word_with_thresholds_from_eye_6006 = 'pass', S4-K.extra.wiring = 'pass', S4-K.extra.depth = 'pass'",
                "asked": "the guard's word in the three keys: the harder of two readings",
                "on_a_record_the_queue_can_write": True,
                "decided_by_A26": False,
            },
            {
                "point": 2,
                "what": "the form of a row that cannot be read (both makers)",
                "case": "none: all_pass with a file taken away in memory (outside.json)",
                "sentence": "COORDINATOR.md, A26, point 12",
                "b_gives": "{word: null, sentences: ['no word: <reason>']}, with reasons of its own and the text of an error",
                "asked": "exactly the keys word and not_read_because, with the three sentences of A26, point 12, to the letter",
                "on_a_record_the_queue_can_write": False,
                "decided_by_A26": True,
            },
            {
                "point": 3,
                "what": "the recall of a rule beside a difference that has no seeds is null",
                "case": "none: all_pass with the runs of H taken out of scores.json in memory (outside.json)",
                "sentence": "FORMAT.md 2.3: 'a recall is the mean over the seeds of the comparison ... (a rule: its one number)'",
                "b_gives": "rows.<row>.recall_second null in H-rule.L.all and H-rule.U.all of S1 and S2",
                "asked": "the rule's one number, as the letter of 2.3 and the other making have it",
                "on_a_record_the_queue_can_write": False,
                "decided_by_A26": False,
            },
            OPEN_POINT | {"point": 4},
        ],
        "findings_on_the_records": [
            "Thirteen faults of the kinds a tired maker makes were noticed by no case of the 52 (the list is under planted_faults): a case was missing for each. Eleven cases were added for them.",
            "The guard 'trained out' stood in S3 alone, so no case showed what the word-keys of extra hold under the guard, where the two makings differ. Added: guard_not_checked_N, guard_not_checked_Z_sentences.",
            "No case held an arm that lost seeds 1 and 2 to a cut and was trained again with 4,000 steps, a record the queue can write and on which the two makings differ. Added: cut_6_N_trained_again_no_seeds.",
            "Seeds 3 and 4 were called from S4 only; no case had S1, S2, S3, S5 or a half of S4-K call them, and none had S3 decided on five seeds with the tests on e on five d_i. Added: S1_calls_seeds, S2_calls_seeds, S5_calls_seeds, S4K_depth_calls_seeds, S3_five_seeds_e_on_five. Still missing: S4-K decided on five seeds after a call.",
            "edge_d_exactly_0 cannot show what it is for, and no case can: with up to five seeds 'the mean is above twice the standard deviation' already puts every d_i above 0, so the first condition of 'counts' never decides.",
            "The answers by construction list no sentences: a fault that changes a sentence alone is noticed by the other making only, never by an answer.",
            "No made-up case is a record that the harness does not write (a missing file, a cut outside 0 to 6): make_records.py writes every file. A26, point 12, now gives such a row its form; the keeper of the records needs a way to leave a file out.",
        ],
        "list_for_a": str(tools.HERE / "for_a.md"),
        "list_for_b": str(tools.HERE / "for_b.md"),
        "planted_faults": {
            "in_a": of_a,
            "in_b": of_b,
            "that_cannot_change_any_output": {
                "a02, b02": "a d_i of exactly 0 counts: for up to five seeds no d_i lies further from the mean than (n - 1) / sqrt(n) standard deviations (1.155 for three, 1.789 for five), so 'the mean is above twice the standard deviation' already puts every d_i above 0",
                "a33, b33": "a half of S4-K that was decided calls with the other: every difference of a half that passed or failed is itself decided and calls nothing",
                "a34, b34": "S2x calls seeds: its word is never 'not decided', so one change does not make it call",
            },
            "how": "each fault is one change of the text of a making, tried in memory on every case; noticed means that the changed making gives another word, truth value, list or number than the making as it stands, by the rule of the harness (faults.py, faults.json)",
        },
        "records_added_or_changed": {
            "added_cases": NEW_CASES,
            "files_changed": [
                exp + "reading/records/write_cases.py",
                exp + "reading/records/cases.json",
                exp + "reading/records/digests_of_the_cases.json",
                exp + "reading/records/answers/work.py",
                exp + "reading/records/answers/WORKED.md",
                exp + "reading/records/answers/<case>.json for the 13 new cases",
            ],
            "files_not_changed": [
                exp + "reading/records/make_records.py",
                exp + "reading/records/FORMAT.md",
                exp + "reading/records/SILENCES.md",
                exp + "reading/records/test_records.py",
                exp + "reading/records/conftest.py",
            ],
            "old_cases": "no old case was changed; every old case has the digest it had, and the answers of the old cases have the bytes they had",
            "as_they_stood": here
            + "records_as_they_stood (the five changed files with their SHA-256)",
        },
        "silences_where_the_two_differ": [
            "A word of the reading under the guard 'trained out' (extra.wiring, extra.depth, extra.word_with_thresholds_from_eye_6006): A the guard's word, B the word of the differences. Harder: A's; a row that is given no word holds no 'pass'. Not in A26.",
            "Seeds 3 and 4 where a cut took seeds 1 and 2 of an arm and the queue trained the arm again: A reads the runs that stand and may call, B reads the number of the cut and calls none. Harder: B's, fewer second tries; the queue refuses such seeds. Not in A26.",
            "A record that the harness does not write: A reads each missing file as holding nothing and gives words, B gives no word. Harder: B's. Decided by A26, point 12, with a form that neither making has yet.",
            "The form of a row that cannot be read: A the key not_read_because with the text of the error, B the key sentences with 'no word: ...'. The tie rule does not choose. Decided by A26, point 12.",
            "The digest of the helper: A holds it and gives null for every caught_nine_in_ten where it is another file, B calls what stands there. The tie rule does not choose; no sentence asks A's check. Not in A26.",
            "The recall of a rule beside a difference without seeds: A the rule's number, B null. The tie rule does not choose; the letter of FORMAT.md 2.3 is A's. Not in A26.",
        ],
        "silences_where_both_read_alike": "SILENCES.md of this round, part 2: every place where a word depends on the reading is read the harder way by both, or 'not decided' before 'fail' with the other word given; A26 has since decided the places 8 and 14 of the records' list and S4-K on five seeds otherwise, which is for the next round",
        "outside_the_records": outside,
        "for_the_coordinator": [
            "OPEN, and both makings read it the easier way: protocol, section 6, has 'seeds 1 and 2 of Z (S3 is then \"not decided\"); seeds 1 and 2 of N (S4 likewise)', but with cut 6 and N not trained out the queue trains three seeds of N with 4,000 steps (run_queue.plan, step 7b), and both makings then read S4 and the wiring half of S4-K from them: with R less N made to count there (in memory, outside.json) both give S4 'pass' and 'wiring: pass', with the sentence seeds_1_and_2_of_N_were_cut beside the pass. The harder reading is that section 6 is a rule and the word is 'not decided'. Neither FORMAT.md nor A26 speaks of it; nothing was built or asked to be built. It needs a decision, a place of two_readings if the tie is kept, and a case.",
            "The two makings differ on a record that the queue can write: cut 6 with N not trained out at 2,000 steps. A calls seeds 3 and 4 for S4 (three seeds of N stand at 4,000 steps), B calls none, and run_queue.arms_of_step_11 would refuse them. The harder reading (no call) is the answer of the new case and is asked of A. A26 does not speak of this place: confirm it or overrule it.",
            "Under the guard 'trained out' B shows 'pass' in extra.wiring, extra.depth and extra.word_with_thresholds_from_eye_6006 of a row that is given no word; A puts the guard's word there. The harder reading (the guard's word) is the answer of the new case guard_not_checked_N and is asked of B. A26 does not speak of this place: confirm it or overrule it.",
            "protocol/power_of_the_rule.py is a helper of both makings and lies below three_d/exp1: name it in harness/reading.sha256, so that places.reading_refusal() computes its SHA-256 again before a making is run. A's own check of that digest is asked out of the making (no sentence asks it, and it would lose every 'what a no is worth' with exit code 0).",
            "A26 was written at 13:55 UTC while this round ran. The 13 new cases and their answers were made against FORMAT.md as it stood at 12:45 UTC (fabc172d...948edf). The keeper of the records has to hold them against A26 with the old ones: point 8 (tubes teach more beside a pass), point 9 (2D-P read at the steps of the row: cut_6_N_trained_again_no_seeds is read at 4,000 steps), point 2 (S4-K half by half on five seeds), points 1, 3 and 4 (who calls; tests on three or five d_i only), point 11 (new sentences). The records as they stood before this round are in compare/round1/records_as_they_stood.",
            "A26, point 12, has no made-up case yet and cannot get one from make_records.py as it stands, which writes every file. On all_pass with a file taken away in memory A gives words and B gives no word (outside.json).",
            "With three or five seeds the first condition of 'counts' (every d_i above 0) never decides: it follows from 'the mean is above twice the standard deviation'. That is arithmetic on the rule as fixed, no fault of a making; the report may say it.",
            "The answers by construction list no sentences. Of the planted faults, the one that says the sentences of a word beside the guard's word is noticed only because the two makings differ.",
            "The folder reading/compare/round1 holds copies of both makings (a/read.py, b/read.py), the texts of the faults planted in both (faults.py) and what both gave (outputs.json.gz). A maker opens there only its own list, SILENCES.md, faults.json and outside.json; both lists say so. The two makers still share no code.",
            "Round 1 leaves five points for A and four for B (one of each is the open point above), so the two truth values of this result are false. Both lists say which points A26 decides.",
        ],
        "not_checked": [
            f"As the harness runs a making (a process of its own, nice 15, two threads), the copies were run on {len(harness) // 2} of the 65 cases, {sum(1 for case in NEW_CASES if case + '.b' in harness)} of the 13 new ones among them; a run took {min(one['seconds'] for one in harness.values())} to {max(one['seconds'] for one in harness.values())} seconds (the helper is slow at a large spread) and the time of the round did not hold all 65. On all 65 the makings were run in memory, from the same copies, on the texts of the files of each made-up runs directory.",
            RECORDS_TESTS,
            "The makings against amendment A26: it was written while this round ran and is not in FORMAT.md, the cases or the answers yet. Only its point 12 was taken into the two lists.",
            "The makers' own tests (a/test_read.py, b/test_read.py) were not run in this round.",
            "No record of the queue was opened and no score of any method on any eye was made, printed or read. Of the harness, print_scores.py (differences, run_making) and run_queue.py (seeds_of, trained_again, plan, arms_of_step_11) were read; nothing of it was run but the modules that make_records.py imports.",
            "S4-K decided on five seeds after a call: no case holds it (A26, point 2, changes the rule there).",
            "A row read at 4,000 steps that calls seeds and gets them (runs <arm>_s3_4000): no case holds it.",
            "The helper at a large spread: the made-up records keep their spreads below 0.13.",
            "reading/read_of_the_format was opened only for for_the_coordinator.md (its headings and its point c10), to see whether A26 decides a place of this round.",
            "The texts were read where the task names them (protocol 3.6, 4.2, 5, 6, 12.7; addendum 1 A.9, A.10, A.13, A.15, C, E.4, E.6; addendum 2 head, 1.5, 2, 3, 4, 6.3, 9). COORDINATOR.md, A15 to A25, and harness/README.md and DEPARTURES.md were not read line by line: the harness's side was taken from the task's own account and from the code named above.",
        ],
        "refused_by_a_safeguard": REFUSED,
        "files_of_this_round": {
            "for_a": here + "for_a.md",
            "for_b": here + "for_b.md",
            "silences": here + "SILENCES.md",
            "the_runs": [
                here + "baseline.json",
                here + "faults.json",
                here + "outside.json",
                here + "as_the_harness.json",
            ],
            "the_tools": [
                here + "tools.py",
                here + "run_all.py",
                here + "faults.py",
                here + "outside.py",
                here + "as_the_harness.py",
                here + "summary.py",
                here + "write_result.py",
            ],
            "copies_of_the_makings": {
                here + "a/read.py": tools.sha256_of(tools.HERE / "a" / "read.py"),
                here + "b/read.py": tools.sha256_of(tools.HERE / "b" / "read.py"),
            },
            "the_makings_as_they_stand": {
                exp
                + "reading/a/read.py": tools.sha256_of(
                    tools.EXPERIMENT / "reading" / "a" / "read.py"
                ),
                exp
                + "reading/b/read.py": tools.sha256_of(
                    tools.EXPERIMENT / "reading" / "b" / "read.py"
                ),
            },
            "a_link_not_a_copy": exp
            + "reading/compare/protocol -> ../../protocol (so that a copy of a making finds the frozen helper at its place)",
        },
    }
    path = tools.HERE.parent / "round1.json"
    path.write_text(json.dumps(result, indent=1) + "\n")
    print(path, "written;", "agree:", result["the_two_agree_on_every_record"])
    print("faults a:", of_a["planted"], of_a["noticed"], list(of_a["not_noticed"]))
    print("faults b:", of_b["planted"], of_b["noticed"], list(of_b["not_noticed"]))
    print("new only a:", list(of_a["noticed_by_no_case_of_the_52_and_by_a_new_one"]))
    print("new only b:", list(of_b["noticed_by_no_case_of_the_52_and_by_a_new_one"]))
    print(
        "other-making only a:",
        list(of_a["noticed_by_the_making_as_it_stands_and_the_other_making_only"]),
    )
    print(
        "other-making only b:",
        list(of_b["noticed_by_the_making_as_it_stands_and_the_other_making_only"]),
    )
    print("harness-form runs:", len(harness), len(as_they_should))
    return 0


if __name__ == "__main__":
    sys.exit(main())
