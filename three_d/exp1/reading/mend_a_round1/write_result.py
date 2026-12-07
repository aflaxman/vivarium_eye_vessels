"""Write the result of the mend of making A (round 1) in full, as JSON.

    write_result.py WRITTEN     # WRITTEN: the time by the clock, read in the same step

The facts that are computed here: the SHA-256 of every file of ``reading/a``, the words of
every case as the mended reading gave them, the tests that failed on the reading as it
stood, and what differs between the old outputs and the new ones.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
READING = HERE.parent
A = READING / "a"
RESULT = READING / "mend_a_round1.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    written = sys.argv[1]
    cases = list(json.loads((READING / "records" / "cases.json").read_text())["cases"])
    words = {}
    for case in cases:
        found = json.loads((A / "out" / f"{case}.json").read_text())
        words[case] = {row: entry["word"] for row, entry in found.items()}
    failed_before = [
        line.split("::")[1].split(" - ")[0].strip()
        for line in (HERE / "new_tests_on_the_reading_as_it_stood.txt")
        .read_text()
        .splitlines()
        if line.startswith("FAILED")
    ]
    tests = (HERE / "tests_of_the_mended_reading.txt").read_text().strip().splitlines()[-1]
    old_against_new = json.loads((HERE / "old_against_new_in_short.json").read_text())
    files = {
        str(path): sha(path)
        for path in sorted(A.rglob("*"))
        if path.is_file() and path.parent.name != "out"
    }
    outputs = sorted(p.name for p in (A / "out").glob("*.json"))
    digest_of_the_outputs = hashlib.sha256(
        "".join(f"{sha(A / 'out' / name)}  {name}\n" for name in outputs).encode()
    ).hexdigest()
    result = {
        "what": "making A of the reading of experiment 3D-1 (reading/a), mended from the "
        "list of the first comparison (compare/round1/for_a.md) and brought to amendment "
        "A26 of the coordinator",
        "written": written,
        "result_file": str(RESULT),
        "in_three_sentences": IN_THREE_SENTENCES,
        "the_making": {
            "folder": str(A),
            "files": files,
            "outputs": {
                "folder": str(A / "out"),
                "files": len(outputs),
                "sha256_of_the_list_of_their_digests": digest_of_the_outputs,
            },
            "as_it_stood_before": {
                "folder": str(HERE / "before"),
                "read.py": "38dd1d7a9ee5b03de81f8f367c19dcd2124bd44a3636c078b7e748f0035799bf",
                "test_read.py": "cb9df104e32cf824f26275ce831d60f2a1d26f881dc594068f29c38fb888a708",
                "SILENCES.md": "b1e13126054f1bf1e59295ba6709e0f6decd2114fb59cd47b45b3b1e1bee2a56",
            },
        },
        "by_point_of_the_list": BY_POINT_OF_THE_LIST,
        "by_point_of_A26": BY_POINT_OF_A26,
        "tests": {
            "run": TESTS_RUN.format(tests=tests, failed=len(failed_before)),
            "last_line_of_pytest": tests,
            "failed_on_the_reading_as_it_stood_and_pass_now": failed_before,
            "pass_before_and_after": PASS_BEFORE_AND_AFTER,
        },
        "cases": {
            "tried": len(cases),
            "how": "reading/a/try_the_cases.py: every case of records/cases.json made anew by "
            "records/make_records.py, read by a process of its own started in reading/a at "
            "nice 15, kept as reading/a/out/<case>.json; it holds that the reading left "
            "every file of the made-up folder, of the records and of reading/a as it was, "
            "but for the file of --out",
            "words": words,
            "held_against": CASES_HELD_AGAINST,
        },
        "old_against_new": {
            "how": "mend_a_round1/old_against_new.py: every case made anew and read in one "
            "process by the reading as it stood and by the mended one, with one fixed "
            "number in the place of the helper for both; what differs is listed by name "
            "(in full: mend_a_round1/old_against_new.json)",
            "kinds_of_difference_by_row": {
                kind: {
                    row: where if len(where) <= 8 else f"{len(where)} cases"
                    for row, where in by_row.items()
                }
                for kind, by_row in old_against_new.items()
            },
            "what_they_are": OLD_AGAINST_NEW,
        },
        "silences": SILENCES,
        "tests_run": TESTS_RUN.format(tests=tests, failed=len(failed_before)),
        "for_the_coordinator": FOR_THE_COORDINATOR,
        "not_done": NOT_DONE,
        "not_checked": NOT_CHECKED,
        "refused_by_a_safeguard": REFUSED,
    }
    RESULT.write_text(json.dumps(result, indent=1) + "\n")
    print(RESULT, sha(RESULT))
    return 0


IN_THREE_SENTENCES = (
    "All five points of the list were read against the texts and the reader is right in "
    "each: the reading now calls no seeds and gives 'not decided' by the number of the cut "
    "where a cut took seeds 1 and 2 of an arm (S3 from cut 5; S4, its word with the "
    "thresholds of eye 6006 and the wiring half of S4-K from cut 6), gives a row that "
    "cannot be read exactly the keys word (null) and not_read_because with one of the "
    "three sentences of A26, point 12, and holds no digest of the helper. It was brought to "
    "amendment A26 point by point (no call after a fail by another reading of a two-way "
    "place and the pair within_ends+within_size; S4-K half by half on five seeds; a score "
    "of S2 that is not read does not call; no test on two or four d_i; 'tubes teach more' "
    "beside a pass; 2D-P held against R as the row reads it, its entry in trained_out and "
    "its sentence; five more names of sentences and runs and largest_run_share in S5), "
    "each change with a test of its own that fails on the reading as it stood and passes "
    "now. The 65 tests pass, black passes, and the reading ran on all 93 made-up cases and "
    "left every other file as it was; one place where FORMAT.md as amended and A26 differ "
    "was found (FORMAT 1.6 does not carry A26, point 17; the making follows A26), and four "
    "readings that neither A26 nor the format decides are listed for the coordinator."
)

BY_POINT_OF_THE_LIST = {
    "1": {
        "point": "seeds 3 and 4 are called for a row whose arm lost seeds 1 and 2 to a cut",
        "the_text": 'protocol, section 6: \'seeds 1 and 2 of Z (S3 is then "not decided"); '
        "seeds 1 and 2 of N (S4 likewise)'; addendum 1, A.15, point 3; A26, point 13: 'Such "
        "a row calls no seeds 3 and 4 (the queue refuses them as well)'",
        "the_reader_is_right": True,
        "changed": "read.calling gives no call where the number of the cut took seeds 1 and "
        "2 of an arm of the row (About.seeds_cut: S3 from cut 5; S4 and S4-K from cut 6), "
        "before any run is asked for",
        "test": "test_after_a_cut_of_seeds_the_rows_of_that_arm_are_not_decided_whatever_"
        "runs_stand (cut 6, N trained again, R less N 0.02, 0.01, 0.04 at 4,000 steps: no "
        "call; before: called for R and N)",
        "case": "cut_6_N_trained_again_no_seeds: S4.seeds_3_and_4 is {called: false, arms: "
        "[], trained: false} and the sentence seeds_3_and_4_are_called is gone",
        "silence": "a/SILENCES.md, A11 (which seeds a cut left is read from the runs for the "
        "differences alone) and part 4",
    },
    "2": {
        "point": "a record that the harness does not write is given words",
        "the_text": "A26, point 12; protocol, section 5: 'A pass and a fail are both words "
        "that have to be earned'; row S1, what follows: 'Not decided: S1 has not failed, so "
        "... a signal volume may still be written'",
        "the_reader_is_right": True,
        "changed": "Records.not_read_because and read.reading: without scores.json (or one "
        "that is no JSON object or holds nothing under runs) every row is {word: null, "
        "not_read_because: 'scores.json does not stand or holds no runs'}; else without "
        "test_eyes_begun.json or with a cut that is not one of the whole numbers 0 to 6 "
        "every row has 'test_eyes_begun.json does not stand or its cut is no number from 0 "
        "to 6'; else S1 and S2 have 'a record has a form that the harness does not write' "
        "where rules/rules.json does not stand or names no best rule for a number that the "
        "row reads. Without trained_out.json every row is 'trained out: not checked', as "
        "before",
        "tests": [
            "test_without_scores_no_row_is_read_and_none_is_given_a_word",
            "test_without_the_number_of_the_cuts_no_row_is_read",
            "test_without_the_best_rules_the_rows_that_read_them_are_not_read",
            "test_a_file_that_is_missing_where_a_rule_says_what_follows_follows_that_rule",
        ],
        "cases": "no_scores_json, scores_json_holds_no_runs, scores_json_is_no_json, "
        "no_test_eyes_begun_json, cut_7, no_rules_json, no_trained_out_json",
        "silence": "a/SILENCES.md, A5 and place 27",
    },
    "3": {
        "point": "the form of a row whose reading ends in an error",
        "the_text": "A26, point 12: exactly two keys, the sentence 'a record has a form that "
        "the harness does not write', to the letter",
        "the_reader_is_right": True,
        "changed": "read.reading writes that sentence and prints the type and the text of "
        "the error (the harness keeps what a making prints in its log)",
        "test": "test_a_row_whose_reading_ends_in_an_error_says_so_in_the_fixed_words",
        "silence": "a/SILENCES.md, A6",
    },
    "4": {
        "point": "the digest of the helper is held by the making",
        "the_text": "addendum 2, section 4, point 1: 'Both may call "
        "protocol/power_of_the_rule.py, which is frozen (12.8)'; A26, point 15: 'A making "
        "calls the helper as it stands and holds no digest of its own'",
        "the_reader_is_right": True,
        "changed": "POWER_OF_THE_RULE_SHA256, hashlib and the check are gone; "
        "read.frozen_helper loads the file from its place and gives its function; a helper "
        "that cannot be loaded ends the making with an error and no null is written for it",
        "test": "test_the_helper_is_called_as_it_stands_and_the_reading_holds_no_digest_of_it",
        "silence": "a/SILENCES.md, A4, place 31 and B3",
    },
    "5": {
        "point": "after a cut of seeds a row can earn a pass from three seeds of 4,000 steps "
        "(open in the list; decided by A26, point 13)",
        "the_text": "protocol, section 6, as in point 1; protocol, 4.2: 'both of its arms are "
        "trained with 4,000 steps on three seeds'; A26, point 13: 'those runs are given "
        "beside and earn no pass and no fail'",
        "the_reader_is_right": True,
        "changed": "word_of_s3 gives 'not decided' from cut 5; word_of_s4 gives 'not "
        "decided' from cut 6, with the thresholds of eye 6006 too; halves_of_s4k gives the "
        "wiring half 'not decided' from cut 6 and reads the depth half as it is; on three "
        "seeds and on five; two_readings of such a row is []; a word of the guard stays",
        "tests": [
            "test_after_a_cut_of_seeds_the_rows_of_that_arm_are_not_decided_whatever_runs_stand",
            "test_after_a_cut_of_the_seeds_of_z_s3_is_not_decided_whatever_runs_stand",
        ],
        "cases": "cut_6_N_trained_again_no_seeds (S4-K: wiring: not decided; depth: pass; the "
        "word with the thresholds of eye 6006: not decided), cut_6_N_trained_again_would_"
        "pass, cut_5_Z_trained_again_would_fail, cut_5_Z_trained_again_would_count",
        "silence": "a/SILENCES.md, places 16, 17 and 28, and part 4",
    },
}

BY_POINT_OF_A26 = {
    "1": {
        "asked": "a row does not call seeds 3 and 4 where 'fail' is its word on seeds 0, 1 "
        "and 2 by another reading of a place of FORMAT 2.8, by one place or by within_ends "
        "and within_size together; the pair is listed in two_readings where only both "
        "together change the word",
        "done": "read.other_readings lists the places and, where no place alone changes the "
        "word, the pair 'within_ends+within_size' (Compared.within_by_both; Row.together); "
        "read.calling gives no call where one of them gives 'fail' on three seeds",
        "tests": [
            "test_a_row_that_fails_by_the_other_reading_of_a_place_calls_no_seeds (S4 by "
            "the size, S5 by the first form of K2, S2 by the score without a ceiling)",
            "test_the_two_places_of_within_are_also_read_the_other_way_together",
        ],
    },
    "2": {
        "asked": "S4-K on five seeds: the harder word, half by half",
        "done": "read.calling says which half called; read.half_by_half: the half that "
        "called takes the word of five seeds, a half that did not call keeps its word of "
        "three seeds where five give the same and is 'not decided' where they differ; "
        "word_on_three_seeds and word_on_five_seeds show the words of 2.6 on those seeds; "
        "extra.wiring and extra.depth are the words that word joins; new sentence "
        "S4-K.a_half_that_did_not_call_reads_otherwise_on_five_seeds",
        "tests": ["test_s4k_on_five_seeds_takes_the_harder_word_half_by_half"],
    },
    "3": {
        "asked": "S2: H less R of a score that is 'not read: H is no ceiling' does not call",
        "done": "read.calling passes over H-R.s.all where H is no ceiling in s on seeds 0, "
        "1 and 2",
        "tests": ["test_a_score_of_s2_that_is_not_read_calls_no_seeds"],
    },
    "4": {
        "asked": "no test on two or four d_i",
        "done": "read.compared makes a test, and asks the helper, only where every seed "
        "asked (three, or five) has a d_i that is a number; mean from one d_i on, sd from "
        "two on",
        "tests": ["test_no_test_is_made_on_two_or_four_d"],
    },
    "5": {
        "asked": "a row has five seeds only where every arm has seeds 3 and 4 at the steps "
        "the row is read at; nothing new in a making",
        "done": "no line changed: the runs of seeds 3 and 4 are taken by their names at "
        "read_at_steps. A test of its own holds it now",
        "tests": [
            "test_each_row_takes_seeds_3_and_4_at_the_steps_it_is_read_at (passes before "
            "and after)"
        ],
    },
    "6": {"asked": "words of SILENCES.md; no rule changes", "done": "a/SILENCES.md, part 2"},
    "7": {
        "asked": "scores.json stays the file that is read; the comparisons at an edge are "
        "the report's",
        "done": "no key of a making; a/SILENCES.md, place 1",
    },
    "8": {
        "asked": "'tubes teach more' wherever N counts above R, beside a pass too",
        "done": "extra_of_s4: tubes_teach_more is read from R-N.L.all and R-N.U.all whatever "
        "the word; its sentence is not carried under a word of the guard",
        "tests": ["test_tubes_teach_more_is_said_wherever_n_counts_above_r"],
    },
    "9": {
        "asked": "a comparison with 2D-P reads R as the row reads it and 2D-P at 4,000 steps "
        "where it was not trained out at 2,000; S4-K and S5 carry the entry of 2D-P in "
        "trained_out and the sentence 2D-P_is_not_trained_out",
        "done": "Records.steps_of_2d_p, Records.word_of_2d_p, Records.side (2D-P has steps "
        "of its own), read.differences (R at the steps asked; in comparisons_at_2000_steps R "
        "at 2,000 steps and 2D-P as in comparisons); Row.with_2d_p_beside; the sentence is "
        "said where 2D-P has another word than 'trained out', or none, at the steps its "
        "runs are read at, under a word of the guard too",
        "tests": [
            "test_a_difference_against_2d_p_reads_r_as_the_row_does",
            "test_2d_p_that_was_trained_again_is_read_at_4000_steps",
        ],
    },
    "10": {
        "asked": "S2x and 'within' are not built into the makings",
        "done": "two_readings stays [] for S2x (held in test_s2x_has_no_pass_and_no_fail)",
    },
    "11": {
        "asked": "names of sentences: S4-K.wiring.words_by_the_gate, "
        "S5.on_about_32_vessels_of_two_eyes, U.what_it_is_made_of_and_the_share_of_each_band, "
        "S2.rules_were_set_in_the_held_family, S3.X_less_Z_counts.X_was_taught_a_hard_physics; "
        "extra of S5 gains runs and largest_run_share",
        "done": "read.sentences_of, in the order of FORMAT 2.9 (55 names); read.runs_of_k "
        "for S4-K and S5",
        "tests": [
            "test_the_sentences_are_those_of_the_format_in_its_order",
            "test_x_less_z_counts_is_said_with_its_sentence_where_s3_does_not_pass",
            "test_what_is_written_holds_no_nan_and_every_name_of_the_format (extra of S5, "
            "the entry of 2D-P)",
        ],
    },
    "12": {"asked": "a row that cannot be read at all", "done": "points 2 and 3 of the list"},
    "13": {
        "asked": "after a cut of seeds 1 and 2 the rows of that arm are 'not decided'",
        "done": "points 1 and 5 of the list",
    },
    "14": {
        "asked": "under a word of the guard no key of the row holds a word of the reading",
        "done": "it was so (a/SILENCES.md, A1); word_on_five_seeds is null where the row has "
        "no five seeds",
        "tests": [
            "test_no_word_of_a_row_is_given_from_arms_that_are_not_trained_out (stood)",
            "test_a_file_that_is_missing_where_a_rule_says_what_follows_follows_that_rule",
        ],
    },
    "15": {"asked": "no digest of the helper in a making", "done": "point 4 of the list"},
    "16": {
        "asked": "the recall of a rule beside a difference without seeds is the rule's one "
        "number; not_decided true, stays and within null without a bound and false with one",
        "done": "it was so (a/SILENCES.md, A8 to A10). A test of its own holds it now",
        "tests": [
            "test_a_difference_without_seeds_keeps_the_recall_of_its_rule (passes before "
            "and after)"
        ],
    },
    "17": {
        "asked": "an arm can stand in scores_step_11.json at both steps; a row takes the runs "
        "of seeds 3 and 4 at the steps it is read at, and no others",
        "done": "it was so; held by test_each_row_takes_seeds_3_and_4_at_the_steps_it_is_"
        "read_at (H late: S1 at 4,000 steps and S4 at 2,000, R_s3 and R_s3_4000 both stand, "
        "each row finds its own five seeds). FORMAT.md, 1.6, does not carry this point yet",
    },
    "18": {
        "asked": "the ten choices of the keeper of the records stand as the records have "
        "them (added at 15:05 UTC, while this mend was under way)",
        "done": "each is what the making does: without rules/rules.json S1 and S2 have no "
        "word; after cut 6 the word with the thresholds of eye 6006 is 'not decided'; a "
        "word of the guard stays over a cut of seeds; word_on_five_seeds holds the guard's "
        "word where the row has five seeds and is null where it has none; passes_on, "
        "stays_on and tubes_teach_more are read from the differences under the guard and "
        "their sentences are not carried; 2D-P_is_not_trained_out is said where 2D-P has no "
        "entry and under the guard; S3.X_less_Z_counts.X_was_taught_a_hard_physics is not "
        "carried under the guard; in comparisons_at_2000_steps R is read at 2,000 steps and "
        "2D-P as in comparisons; the order of the names is that of FORMAT 2.9",
        "tests": [
            "test_without_the_best_rules_the_rows_that_read_them_are_not_read",
            "test_after_a_cut_of_seeds_the_rows_of_that_arm_are_not_decided_whatever_runs_stand",
            "test_no_word_of_a_row_is_given_from_arms_that_are_not_trained_out (stood)",
            "test_tubes_teach_more_is_said_wherever_n_counts_above_r",
            "test_2d_p_that_was_trained_again_is_read_at_4000_steps",
            "test_x_less_z_counts_is_said_with_its_sentence_where_s3_does_not_pass",
            "test_a_difference_against_2d_p_reads_r_as_the_row_does",
            "test_the_sentences_are_those_of_the_format_in_its_order",
        ],
    },
}

PASS_BEFORE_AND_AFTER = [
    "test_each_row_takes_seeds_3_and_4_at_the_steps_it_is_read_at: A26, points 5 and 17, "
    "asked no change of this making",
    "test_a_difference_without_seeds_keeps_the_recall_of_its_rule: A26, point 16, decided "
    "what this making did already",
]

TESTS_RUN = (
    "/opt/vev/bin/python -B -m pytest -p no:cacheprovider -q test_read.py in reading/a, at "
    "nice 15 under ulimit -v 4000000 and timeout 300: {tests} (47 tests before and 65 now: "
    "two went, the one of the digest of the helper and the one of words from records that "
    "lack a file; twenty are new; eight of the old ones were changed where A26 changed "
    "what they hold). The same test file against the reading as it stood "
    "(mend_a_round1/before/read.py, at the depth of the making): {failed} fail, the "
    "others pass (mend_a_round1/new_tests_on_the_reading_as_it_stood.txt). "
    "/opt/vev/bin/black -l 94 --check passes on read.py, test_read.py, try_the_cases.py "
    "and conftest.py. try_the_cases.py ran the reading on all 93 cases, each made anew, "
    "with exit code 0 and no other file changed."
)

CASES_HELD_AGAINST = (
    "the table of records/CHANGED_BY_A26.md, part 3.2 and 3.4 (the words, the words on "
    "five seeds, the calls, the two readings and the keys of extra that it names), by "
    "mend_a_round1/look_at_the_outputs.py and by eye: no difference was found. The answers "
    "by construction (records/answers) were not opened."
)

SILENCES = [
    "After a cut of seeds 1 and 2 of an arm, where the queue then trained three seeds of it "
    "with 4,000 steps (protocol, section 6, against 4.2): the row is read from those runs, "
    "or it is 'not decided' whatever runs stand. Taken: 'not decided' (harder), on three "
    "seeds and on five, for S3 from cut 5 and for S4, its word with the thresholds of eye "
    "6006 and the wiring half of S4-K from cut 6; no call; a word of the guard stays. A26, "
    "point 13. Before, this making read the runs.",
    "A record that the harness does not write: words that follow from nothing, or no word. "
    "Taken: no word, with the two keys and the three sentences of A26, point 12. Before, "
    "this making gave words.",
    "Without rules/rules.json, or where it names no best rule for a number that the row "
    "reads: S1 and S2 are 'not decided', or cannot be read. Taken: cannot be read (the "
    "keeper's choice in FORMAT 2.11, which A26, point 18, lets stand).",
    "A best rule that the record names and scores.json does not score: the rows that read "
    "it cannot be read, or the difference has d_i that are no numbers and no test holds. "
    "Taken: the second, by the letter of FORMAT 2.2 and 2.11. The first would be the harder "
    "one for the 'not decided' of S1; no text decides. For the coordinator.",
    "A cut that is written with a point (2.0) or as a truth value: the whole number that it "
    "equals, or no number of cuts. Taken: no number; no row is read.",
    "The digest of the helper: held by the making, or by the harness. Taken: by the "
    "harness (A26, point 15). Before, this making held it.",
    "A helper that cannot be loaded: every caught_nine_in_ten null, or the making ends with "
    "an error. Taken: an error. No text speaks; it cannot arise under the harness.",
    "A row that is 'not decided' by the reading taken and 'fail' by the other reading of a "
    "two-way place on three seeds: it calls like any other, or it does not. Taken: no call "
    "(harder); within_ends and within_size together count as such a reading. A26, point 1.",
    "A half of S4-K on five seeds: both halves from five seeds, or only the half that "
    "called. Taken: the harder word half by half (A26, point 2).",
    "A score of S2 in which H is no ceiling: its difference calls, or it does not. Taken: "
    "it does not (harder). A26, point 3.",
    "'Three d_i that are numbers on three seeds, or five on five': a difference asked on "
    "five seeds that has three d_i (seeds 1 and 2 of an arm do not stand, 3 and 4 do): the "
    "tests are made on three, or not at all. Taken: not at all (harder). A26, point 4, "
    "does not name this state; it arises on no record of the queue. For the coordinator.",
    "'N counts above R': said where S4 is not decided, or wherever it holds. Taken: "
    "wherever it holds, beside a pass too (A26, point 8).",
    "What a comparison with 2D-P reads: 2,000 steps on both sides, or R as the row reads "
    "it and 2D-P at 4,000 steps where it was late. Taken: the second (A26, point 9).",
    "The sentence that 2D-P is not trained out: only where trained_out.json has a word for "
    "it, or also where it has none; under a word of the guard or not. Taken: also where it "
    "has none, and under the guard too (the keeper's choice in FORMAT 2.9; A26, point 18).",
    "The form of a row whose reading ends in an error: the text of the error in the row, "
    "or the fixed sentence. Taken: the fixed sentence; the error is printed (A26, point "
    "12).",
    "passes_on and stays_on of S5 and tubes_teach_more of S4 under a word of the guard: read "
    "from the "
    "differences, or empty and false. Taken: read from the differences; their sentences "
    "are not carried (the keeper's choice, records' SILENCES 30; A26, point 18).",
    "The whole list of this making is reading/a/SILENCES.md: the thirty-three places of "
    "the records as A26 decided them, fifteen places found when the making was written "
    "(A1 to A15) and six found in this mend (B1 to B6).",
]

FOR_THE_COORDINATOR = [
    "WHERE FORMAT.md AS AMENDED AND A26 DIFFER (A26 asks to be told): one place, and A26, "
    "point 18 (15:05 UTC), names it already: FORMAT.md, 1.6, still says of a run of step 11 "
    "'or with _4000 where the arm's three seeds were scored at 4,000 steps', where point 17 "
    "has the steps of the row that called it and one arm with runs of both; and no made-up "
    "case has two rows that call at different steps. Making A follows point 17 and holds it "
    "by a test of its own (H late, S1 at 4,000 steps and S4 at 2,000, R_s3 and R_s3_4000 "
    "both stand, each row finds its own five seeds; with the runs of one step alone the "
    "other row has no five seeds). The ten choices of the keeper that point 18 lets stand "
    "are what making A does, each one.",
    "DECIDE OR CONFIRM (no text decides; a/SILENCES.md, A7): a best rule that "
    "rules/rules.json names and that has no entry, or no number, under rules -> main of "
    "scores.json. Making A reads the row: every d_i against the rule is null, no test "
    "holds, S1 is 'not decided' with S1.not_decided.has_not_failed. By the reason the "
    "keeper gave for a missing rules.json ('a not decided of S1 says that S1 has not "
    "failed, and no score bears that out') the harder reading is that S1 and S2 cannot be "
    "read. FORMAT 2.11 lists only the record of the rules that is not there or names no "
    "best rule. No case holds this state; the queue cannot write it.",
    "DECIDE OR CONFIRM (a/SILENCES.md, B1): a difference asked on five seeds that has "
    "three d_i (seeds 0, 3 and 4) gets no test in making A: 'three on three seeds, or five "
    "on five'. The other reading makes the tests on those three. No case holds it; the "
    "queue cannot write it.",
    "DECIDE OR CONFIRM (a/SILENCES.md, B2): a cut written as 2.0 or as a truth value is no "
    "number of cuts in making A, and no row is read. The case cut_7 holds 7 only.",
    "DECIDE OR CONFIRM (a/SILENCES.md, B3): making A ends with an error (exit code not 0) "
    "where protocol/power_of_the_rule.py cannot be loaded. With the helper named in "
    "harness/reading.sha256 this cannot arise under the harness.",
    "FOR THE STAGE THAT WRITES harness/reading.sha256: the making is reading/a/read.py; "
    "its folder holds read.py, test_read.py, conftest.py, try_the_cases.py, SILENCES.md "
    "and out/ with one file a case (93). protocol/power_of_the_rule.py has to be named "
    "(A26, point 15). reading/mend_a_round1/ is a work folder of this mend and no part of "
    "the making: the making as it stood (before/), the list of the tests that failed on "
    "it, the words of the cases, and what differs between the old outputs and the new.",
    "The tests of making A plant their own records (test_read.plant) and share nothing "
    "with records/make_records.py; the names and the order of the 55 sentences are typed "
    "into test_read.py from the end of part 1 of CHANGED_BY_A26.md, because the answers by "
    "construction list no sentences.",
    "WHERE THE TWO MAKINGS MAY STILL PART, for whoever compares them: on a difference with "
    "fewer d_i than were asked (edge_run_missing_two_seeds) making A gives every test "
    "false and no caught_nine_in_ten, and still gives what is no test of section 5 from "
    "the means: mean and sd, the means and recalls under rows, rows_disagree_in_sign "
    "(FORMAT 2.3: null only where the mean of the row 'all' is null) and the signs against "
    "2D-P. Under a cut of seeds (A26, point 13) depends_on_where_the_threshold_was_set is "
    "false and tubes_teach_more is read from the differences.",
    "Where the outputs of making A on the old cases differ from what it gave before this "
    "mend, every difference is one that A26 or the list asks (the key old_against_new of "
    "this file names each kind with the cases it touches).",
]

NOT_DONE = [
    "Nothing of reading/b, make_b.json, compare/round1/for_b.md, compare/round1.json, the "
    "copies of the makings in compare/round1 or records/answers was opened; the other "
    "making was not asked what it gives.",
    "No file of the harness, of the volumes or of the protocol was changed; "
    "harness/reading.sha256 was not written. records/make_records.py was run for each case, "
    "as try_the_cases.py did before; it imports freeze, places and run_queue of the "
    "harness with no bytecode written and runs none of their commands.",
    "No case was added to the records: the states of a/SILENCES.md, A7 and B1 to B3, are "
    "held by tests of this making only.",
    "No reading was built for the report's own duties (the comparisons at an edge, the "
    "other reading of 'within' for S2x, the share of each band of U): A26 gives them to "
    "the report.",
]

OLD_AGAINST_NEW = (
    "In 71 of the 93 cases eleven names differ and nothing else: the list of sentences of "
    "every row (the new names), the entry of 2D-P in trained_out of S4-K and of S5, and "
    "runs and largest_run_share in extra of S5; no word, no call and no number. These are "
    "64 of the 65 cases that the first comparison held and seven new ones "
    "(S4K_depth_did_not_call, the three of S4_calls_and_R_was_trained_again, "
    "no_trained_out_json, guard_not_checked_N_five_seeds, "
    "guard_not_trained_out_N_at_4000). In the other 22, one old case "
    "(cut_6_N_trained_again_no_seeds) and 21 new ones, every further difference is one "
    "that A26 or the list asks: rows without a word in the six cases of A26, point 12; no "
    "call and the word of three seeds in the cases of points 1 and 3, with the pair "
    "within_ends+within_size; 'not decided' after a cut of seeds in the four cases of "
    "point 13; the wiring half 'not decided' in S4K_wiring_did_not_call (point 2); every "
    "test false on two d_i in edge_run_missing_two_seeds (point 4); tubes_teach_more "
    "beside a pass (point 8); the d_i, tests and signs against 2D-P in the three cases of "
    "point 9. No difference was found that neither asks."
)

REFUSED = (
    "One command was refused by the permission check of the session, at 15:28 UTC: a line "
    "that looked at the progress of the cases and, by a slip of mine, also asked for the "
    "first lines of followup/step11/NOTE_FROM_THE_COORDINATOR_1342.md, a file under "
    "followup, which this run keeps closed. The whole command was refused; the file was not "
    "opened, nothing was tried to get around the refusal, and the mend had no need of it. "
    "Nothing else was refused."
)

NOT_CHECKED = [
    "Whether the other making gives the same names and numbers on the 93 cases: that is "
    "the comparison's. The outputs of making A were held against the table of "
    "CHANGED_BY_A26.md, part 3, and not against records/answers.",
    "The sentences of a row are held against FORMAT 2.9 by this making's own tests alone.",
    "caught_nine_in_ten was called with the frozen helper on every case, with the spreads "
    "that the records plant; its numbers were held against three numbers of the "
    "protocol's table in a test, and not against a second computation.",
    "That the reading leaves the files of the other making as they were: "
    "try_the_cases.py holds the digests of the made-up folder, of the records (but for "
    "the answers) and of reading/a before and after every case; reading/b is closed to "
    "this mend and was not hashed. The reading opens one file for writing, that of "
    "--out.",
    "The fixed texts were read again for this mend in the places that the list and A26 "
    "name (protocol, section 5 whole, 4.2, 6, 12.7 and 12.8; addendum 1, A.9, A.10, A.13, "
    "A.15 and C; addendum 2, head, 1.5, 4 and 6.3), not line by line elsewhere.",
]


if __name__ == "__main__":
    sys.exit(main())
