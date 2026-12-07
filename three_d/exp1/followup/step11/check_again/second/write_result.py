"""Write the result of the second check of the one test more to ``check_again.json``.

    write_result.py WRITTEN_AT WHOLE_FILE_SUMMARY BESIDE_NOTHING_SUMMARY LAST_SHA_TIME MEGABYTES

The numbers of the planted faults are read from the result files of the runs; the words
are those of the check.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = HERE.parents[1]
E = M.parents[1]
OUT = M / "check_again.json"
NEW = "test_an_arm_that_is_not_checked_or_has_no_word_leaves_its_row_at_2000_steps"
POSITIVE = "the mended files may be put in the harness's place when a row needs them"
TEST_FILE = "test_step_11_at_the_steps_of_the_row.py"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    written, whole, beside, last_sha, megabytes = sys.argv[1:6]
    digest_file = M / "digests_of_the_mend.txt"
    own = sha256(digest_file)
    lines = digest_file.read_text().splitlines()
    first_four = lines[:4]
    then = json.loads((M / "check" / "planted_faults.json").read_text())["faults"]
    now = json.loads((HERE / "planted_faults_again.json").read_text())["faults"]
    mine = json.loads((HERE / "my_faults.json").read_text())["faults"]
    words = json.loads((HERE / "with_a_word_at_4000.json").read_text())
    candidate = json.loads((HERE / "the_candidate.json").read_text())
    faults = [name for name in now if name != "00_no_fault"]
    noticed = [name for name in faults if now[name]["noticed_by_a_test_of_the_mend"]]
    with_the_new = [name for name in faults if NEW in now[name]["tests_that_failed"]]
    as_then = all(
        sorted(set(now[name]["tests_that_failed"]) - {NEW})
        == sorted(then[name]["tests_that_failed"])
        for name in now
    )
    assert len(faults) == 23 and sorted(now) == sorted(then)
    assert now["21_not_checked_read_as_late"]["tests_that_failed"] == [NEW]
    assert own == "dab947152a1af74ded7bbf6ba46ba4a59d4207a2f9463d3d0a9af28fc4dd2ecd"
    assert words["differ"] == 0 and len(noticed) == 23 and as_then
    digests = {name: digest for digest, name in (line.split("  ") for line in first_four)}
    test_digest = sha256(M / "tree" / "harness" / TEST_FILE)
    assert digests[TEST_FILE] == test_digest
    seconds = round(sum(one["seconds"] for one in now.values()))
    at_4000_files = sum(
        part["files"] for name, part in words["parts"].items() if name != "no at_4000"
    )

    result = {
        "result_file": str(OUT),
        "written": f"{written} UTC on 5 December 2026",
        "verdict": POSITIVE,
        "second_at_this_stage": (
            "I was the second at this stage. The first attempt was cut at 15:46 UTC, three "
            "and a half minutes after it began (the coordinator's note, added 15:51 UTC). "
            "I kept nothing of it as a finding. Its two lists of names and its diff of "
            "the test file I made again; mine are the same bytes as its lists and the "
            "same hunk as its diff. Its log holds one line (the time it began). Its "
            "folder check_again/work I did not use; I moved and deleted nothing in it. "
            "Read only, at 16:03 UTC: the 50 files of check_again/work/tree/harness have "
            "the digests of the digest file, so no planted fault stands there; I vouch "
            "for nothing else in it. All of my work is in check_again/second."
        ),
        "in_three_sentences": (
            "Since the first check one thing changed in the copy: the test file gained one "
            "test, 53 lines in one place, and lost or changed no line; DEPARTURES.md is "
            "byte for byte what it was, and run_queue.py, README.md and the 46 other files "
            "have the SHA-256 that the first check's digest file had for them. The fault "
            "that was not noticed is noticed now: with fault 21 planted by the first "
            "check's own script the new test fails and no other, all 23 of its faults are "
            f"noticed, the whole file gives {whole} in my copy and {beside} in a copy that "
            "lies beside nothing, black leaves it as it is, sha256sum -c --strict of the "
            "digest file prints 50 lines ': OK' in the copy (its own SHA-256 is "
            f"{own}) and the harness's 49 files have the SHA-256 of digests_before.txt; "
            "so the verdict is the positive one, and I was the second at this stage (the "
            "first attempt was cut; I kept nothing of it). One thing the rule of this "
            "stage does not ask is for the coordinator to decide before the digests are "
            "fixed: of the faults of my own, the two that read the words at 4,000 steps "
            "(at_4000), the one the task named among them, are noticed by no test, "
            "because no made-up trained_out.json of the test file has an at_4000 part, "
            "which the real file has as soon as an arm was trained again; the mend as it "
            f"stands does not read at_4000 (read, and held by me on {words['files']:,} "
            f"made-up files, {words['plans']:,} plans, none differs), and a test that "
            "notices both faults is tried and ready if one is wanted."
        ),
        "the_diff_since_the_first_check": (
            "Held between followup/step11/before_one_test_more and the copy as it stands "
            "(followup/step11/tree/harness), 15:52 UTC. (1) What was kept is what the "
            "first check held: the kept test file has the SHA-256 743a6599...37c4 and the "
            "kept digest file f2569a6e...6de7, which are the two that check.json names; "
            "the kept digests_after.txt has the lines of the first check's own list "
            "(check/mended_now.sha256). (2) The test file: 868 lines before, 921 now; "
            "diff -u gives one hunk (@@ -403,6 +403,59 @@), 53 lines added (51 of text, "
            "2 empty), none taken away, none changed. The 53 lines are one function, "
            f"{NEW} (lines 406 to 456), and the two empty lines after it. It needs "
            "nothing new: no import, no helper and no constant was added; it uses "
            "words, trainings, read_at_steps, runs_the_reading_reads, LATE, ROWS and "
            "ARMS, which stood. The file has 19 test functions where it had 18 (23 "
            "tests with the five cases of the second freeze, where it had 22). My diff "
            "has the same hunk as one_test_more/the_one_test_more.diff. (3) "
            "DEPARTURES.md is not changed at all: cmp finds the copy's file and the "
            "kept one the same bytes (SHA-256 8a582967...a32b). (4) Every other file: "
            "sha256sum -c --strict of the first check's digest file without the line "
            "of the test file, run in the copy, prints 49 lines ': OK' (run_queue.py "
            "42575a98...d953, README.md 091f49d3...1ad2, DEPARTURES.md and the 46 files "
            "that must be unchanged). (5) The two digest lists: digests_of_the_mend.txt "
            "differs from the first check's in line 4 alone and digests_after.txt in "
            "line 43 alone, both the line of the test file (743a6599... to "
            "f4ad70c8...). (6) The digest file names 50 files; they are the 50 regular "
            "files at the top of the copy, and the copy holds no folder and no link."
        ),
        "the_new_test": (
            "Read against run_queue.trained_out_words, steps_of_the_row and "
            "runs_at_the_steps_of_the_rows of the copy (run_queue.py, lines 148 to 165, "
            "396 to 404, 407 to 420) and against run_job, which writes the file (lines "
            "913 to 923). WHICH WORDS CAN STAND: trained_out_words writes three words "
            "and no other: 'trained out', 'not trained out', and 'not checked' where "
            "the record of seed 0 or of its twin has no loss; the entry is then "
            "{'word': 'not checked'} alone, as the test writes it. At 2,000 steps the "
            "queue asks the word of all eight arms, so a file that the queue wrote has "
            "an entry for every arm under at_2000; under at_4000 it has entries for the "
            "arms that were trained again, and no other. An arm without an entry at "
            "2,000 steps stands only in a made-up file. WHAT THE CODE DOES: "
            "steps_of_the_row reads at_2000 alone; late are the arms whose word is "
            "exactly 'not trained out'; the row is at 4,000 steps where a late arm is "
            "an arm of the row (places.READINGS), else at 2,000. 'not checked', no "
            "entry, no at_2000 and no file all leave the row at 2,000. "
            "runs_at_the_steps_of_the_rows gives every arm its seeds 3 and 4 at the "
            "steps of each row named that reads it. WHAT THE TEST HOLDS, on made-up "
            "files and with no cut: (a) an example: N 'not checked' and H late leave "
            "S4 at 2,000 steps (R_s3, R_s4, N_s3, N_s4) beside S1 at 4,000, and S1 with "
            "S4 in one call gives R its seeds at both steps; with R late, the other arm "
            "of S4, S4 is at 4,000. (b) Every arm of every row (14 pairs) under each of "
            "the file's 13 sets of late arms that does not hold the arm itself: 144 "
            "cases, each with the word 'not checked' and then with its entry taken out "
            "of at_2000. By the file's own lists 14 of the cases have no late arm, 95 "
            "have a late arm in another row only (2,000 steps) and 35 have a late arm "
            "in the same row (4,000 steps). In each, steps_of_the_row and the trainings "
            "of plan_step_11 are held against read_at_steps and runs_the_reading_reads, "
            "which are the rule written a second time from FORMAT.md 2.5 and 2.7 and "
            "not the mend's own functions; both step counts must occur. (c) Every arm "
            "'not checked', and an at_2000 without any entry: every row at 2,000. SO: "
            "all three words stand in its files (every other arm has 'trained out', the "
            "late arms 'not trained out', the arm itself 'not checked'), the missing "
            "entry too, each alone and beside a late arm of the same row, and beside a "
            "late arm of another row. Yes to the question of the task. WHAT IT DOES "
            "NOT HOLD: a file that also has an at_4000 part (no test of the file "
            "writes one; see the planted faults); a row with one arm 'not checked' and "
            "another without an entry at once, but for all arms together; a cut "
            "together with these words; a fourth word, which the queue cannot write."
        ),
        "planted_faults": (
            "RUN AS IT IS MEANT TO BE RUN: plant_faults.py takes digests_before.txt and "
            "quick.py from beside itself, and quick.py imports every_combination.py, so "
            "I ran copies of the four files in check_again/second (the same bytes: "
            "cmp; plant_faults.py 0648e557...eb1e) with --mended followup/step11/"
            "tree/harness, --before followup/step11/tree_as_it_stands/harness, --work "
            "and --out in my folder; it reads the copy and writes nothing into it. Two "
            "parts of twelve names, each under ulimit -v 6000000 and timeout 600, nice "
            "15, two threads: 15:54:48 to 15:57:41 and 15:58:03 to 16:02:01 UTC, "
            f"{seconds} s of runs. For each fault the mended files are copied afresh, "
            "one text is replaced (it stood exactly once every time: all 23 were "
            "planted), the tests of the new file that start no process are run (20 "
            "now; the script's label still says 19), the list test where none of them "
            "failed, and quick.py. NO FAULT: 20 passed, the list test passed, quick 0 "
            "and 0. FAULT 21 (an arm of the row that is 'not checked' counts as not "
            "trained out): '1 failed, 19 passed, 3 deselected'; the one is "
            f"{NEW}. For the first check the same fault passed all 19 and the list "
            "test. By my own run of it with pytest's words kept: 'assert 4000 == 2000' "
            "at run_queue.steps_of_the_row('S4'), the example of the test. ALL 23 "
            f"FAULTS ARE NOTICED ({len(noticed)} of 23; the first check had 22). Every "
            "test that failed for the first check fails again on the same fault, and "
            "the one test that fails besides is the new one, on "
            f"{len(with_the_new)} of the 23 (faults 01, 02, 03, 04, 06, 12, 16, 17, 18, "
            "19, 21 and 22). quick.py gives for every fault the two numbers that it "
            "gave the first check. THREE OF MY OWN MAKING around the same place, and "
            "three variants, planted by the first check's own function and run by its "
            "own loop (my_faults.py adds them to its table; what was planted: "
            "my_fault_*.diff; pytest's words: my_faults.log), 16:02 to 16:04 UTC. "
            "(m1) An arm of the row without an entry, in a file that has entries, read "
            "as late: NOTICED, by the new test and no other ('1 failed, 19 passed'; "
            "case ((), 'S1', 'R', False): 4000 where 2000 is asked). (m1x) The same "
            "also where no arm has an entry or no file stands: noticed by two tests, "
            "the new one and "
            "test_every_arm_late_and_no_arm_late_are_planned_as_they_were. (m2) The "
            "word of an arm that is 'not checked' at 2,000 steps read from at_4000: "
            "NOT NOTICED by any test: 20 passed and the list test passed; quick 0 and "
            "0. (m2x) An arm that has an entry under at_4000, which is an arm that was "
            "trained again, counted as late, so that a row is read at 4,000 steps where "
            "one of its arms was trained again for another row; it is the mistake "
            "that the mend is for, made in another place: NOT NOTICED by any test, the "
            "same prints. (m3) The word "
            "compared by its first letters, so that every word that starts with 'not' "
            "counts as late: NOTICED, by the new test and no other ('assert 4000 == "
            "2000' at the example). (m3x) The word compared loosely but with the same "
            "answer for the three words that can stand ('not trained out' anywhere in "
            "it, in any case): not noticed, and there is nothing to notice: the queue "
            "writes three words in one spelling, and for them the code is the same. "
            "WHY m2 AND m2x PASS: no made-up trained_out.json of the test file has an "
            "at_4000 part; the helper words() writes at_2000 and the line, and the new "
            "test does the same. The two tests on steps 1 to 10 were not run on these "
            "faults: they start run_queue.py without --step-11, which calls plan() and "
            "never steps_of_the_row (read). WHAT THE TWO FAULTS CAN REACH: m2 needs an "
            "arm that is 'not checked' at 2,000 steps and has an entry at 4,000. The "
            "queue writes 'not checked' at 2,000 for an arm whose seed 0 or twin has "
            "no record with its loss: by the first check's reading, which I did not "
            "make again, an arm that a cut took whole (X, R0, 2D-P). R0 and 2D-P are "
            "arms of no row, and X gets an entry at 4,000 only where R or Z is late, "
            "which puts its row S3 at 4,000 steps by the rule itself. So I find no "
            "state that the queue can write in which m2 changes a run. m2x is "
            "different: with H late the real file has R and H under at_4000, and m2x "
            "would read S4 at 4,000 steps and plan R_s3_4000, R_s4_4000, N_s3_4000 and "
            "N_s4_4000 for it, so that S4 again has no seeds 3 and 4 at the 2,000 steps "
            "at which it is read. THE MEND AS "
            "IT STANDS HAS NEITHER FAULT: steps_of_the_row reads at_2000 and nothing "
            "else (read), and I held it on made-up files in the form the queue writes "
            f"(with_a_word_at_4000.py, 16:05 UTC): {words['files']:,} files, "
            f"{at_4000_files:,} of them with an at_4000 part (all 256 sets of late "
            "arms with the arms trained again under at_4000 in each of the three "
            "words; every arm 'not checked' or without an entry at 2,000 with each "
            "word at 4,000, alone and beside each other arm late; at_4000 alone), ten "
            f"plans each: {words['plans']:,} plans, {words['differ']} differ from what "
            "the texts ask (steps_of_the_row, the trainings, the names of the "
            "threshold jobs and of the jobs on the test eyes). A TEST THAT WOULD HOLD "
            "IT is tried and ready (candidate/test_the_words_at_4000_steps.py, one "
            "test): on the mended files it passes, on m2 and on m2x it fails "
            "(the_candidate.json). It is not in the copy: I added nothing."
        ),
        "the_tests": (
            f"(1) The whole new file in a copy of my own of the mended files "
            "(check_again/second/as_it_stands_now/tree/harness; its 50 files have the "
            "digests of the digest file; beside it a link to tree_as_it_stands and "
            f"digests_before.txt): {whole} (tests_whole_file.log). The command: "
            "( ulimit -v 6000000; env -u EXP3D_RUNS -u EXP3D_CACHE PYTHONPATH=../"
            "src_octa/src OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 "
            "timeout 600 nice -n 15 /opt/vev/bin/python -B -m pytest -p "
            "no:cacheprovider --basetemp=followup/step11/tmp/pytest_whole_file -v "
            "--durations=5 test_step_11_at_the_steps_of_the_row.py ). The three tests "
            "that run both copies are among the 23: they start run_queue.py of my copy "
            "and of the untouched copy of the files as they stood with --list and "
            "--dry-run on made-up runs folders. No test and no script was run in the "
            "builder's tree and nothing was written there: I read it with sha256sum, "
            "cmp, diff and find. (2) The same file in a copy that lies beside nothing, as "
            f"it will lie in the harness's place, 16:06 UTC: {beside}; 'SKIPPED [4] "
            "test_step_11_at_the_steps_of_the_row.py:734: the files of the harness as "
            "they stood are not beside this copy' (tests_beside_nothing.log). (3) "
            "black -l 94 --check, 16:05 UTC: the test file and run_queue.py would be "
            "left unchanged; so would my own scripts (black.log). (4) On the copies "
            "with a planted fault: see the planted faults."
        ),
        "what_a_second_call_does": (
            "Not held again by me. run_queue.py and freeze.py have the SHA-256 that they "
            "had for the first check, whose account stands (check.json, "
            "'what_a_second_call_does': a second call adds its rows and the names of "
            "their runs to runs/step_11.json and plans the rows of the call; a run that "
            "an earlier call did not have is trained and given its thresholds, and the "
            "queue then stops before its job on the test eyes with exit code 5; so the "
            "rows that call seeds 3 and 4 are named in one call). The builder's test "
            "test_a_second_call_for_further_rows_does_what_it_did passes in my run of "
            "the whole file."
        ),
        "digest_file": str(digest_file),
        "digest_file_sha256": own,
        "first_four_lines": first_four,
        "digests": {
            "sha256sum -c --strict digests_of_the_mend.txt, run in followup/step11/tree/harness": (
                f"50 lines ': OK', exit 0, no warning, at 15:52:21 and at {last_sha} UTC "
                "(sha256sum_c_in_the_copy.log has the last)"
            ),
            "the digest file": (
                "51 lines: four for the files that the mend changes or adds, a comment "
                "line, 46 for the files that must be unchanged"
            ),
            "its SHA-256 before the one test more": (
                "f2569a6edfc20b69b704fc3855719be08a433e760ddc25f767a228b59a876de7"
            ),
            f"{TEST_FILE} before the one test more": (
                "743a65996d0aef1e321276e6366a2020e73f3568059b07dc2c8f74aad15f37c4"
            ),
            f"{TEST_FILE} now": test_digest,
            "digests_before.txt": sha256(M / "digests_before.txt"),
            "digests_after.txt": sha256(M / "digests_after.txt"),
            "the_mend.diff": sha256(M / "the_mend.diff"),
        },
        "harness_unchanged": (
            "sha256sum -c --strict followup/step11/digests_before.txt, run in "
            "three_d/exp1/harness (it reads the 49 files and runs nothing): 49 lines "
            f"': OK', exit 0, no warning, at 15:52:36 and at {last_sha} UTC on 5 December "
            "2026 (sha256sum_c_in_the_harness.log has the last). The files at the top "
            "of the harness that end in .py, .md, .sh or .json are those 49 names and "
            "no other (their names by a pattern, 16:00 UTC; no folder was opened or "
            "listed). Nothing under three_d/exp1/harness was changed, written or run "
            "by me, and no closed place was opened or listed."
        ),
        "how_to_put_it_in_place_changes": [
            "Step 0 reads now: '0. Before any command: the amendment names the SHA-256 of "
            "the first four lines of followup/step11/digests_of_the_mend.txt as they stand "
            f"now, after the one test more ({'; '.join(first_four)}), and the SHA-256 of "
            f"that file itself, {own}; no score of a test eye has been read by anybody, a "
            "row needs the mend, and every row that calls seeds 3 and 4 will be named in "
            f"one call. Then, in one shell: E={E}; H=$E/harness; M=$E/followup/step11'. "
            "What changed: the words in brackets 'if the test file is mended first, its "
            "line and the file's own SHA-256 are taken again' have happened; the line of "
            "the test file was 743a6599...37c4 and the file's own SHA-256 f2569a6e...6de7.",
            'Step 2 reads now, in its second sentence: \'`cd "$M/tree/harness" && '
            'sha256sum -c --strict "$M/digests_of_the_mend.txt" && sha256sum '
            "\"$M/digests_of_the_mend.txt\"` must print 50 lines ': OK' and "
            f"{own}, the SHA-256 of the digest file that the amendment names.' The first "
            "and the last sentence of step 2 stand as they are. An amendment that names "
            "f2569a6e...6de7 names the test file without the one test more.",
            "Step 6 reads now: '... must end with '19 passed, 4 skipped' and name the "
            "reason of the four: 'the files of the harness as they stood are not beside "
            "this copy' (so it printed for the second check at 16:06 UTC from a copy "
            "that lies beside nothing: SKIPPED [4] "
            "test_step_11_at_the_steps_of_the_row.py:734). The 146 tests of before may "
            "be run as they were run at the gate; their files are unchanged by "
            "SHA-256.' What changed: 19 for 18, and the words 'with one test more in "
            "the file the first number is one higher' are no longer needed.",
        ],
        "steps_that_stand_as_they_are": (
            "Steps 1, 3, 4, 5, 7 and 8 read as they did. Step 5 still asks for 50 lines "
            "': OK' of the digest file, which is now the new one, and for 50 files; "
            "step 8 still goes back to the 49 files of digests_before.txt."
        ),
        "for_the_coordinator": [
            "BEFORE YOU FIX THE DIGESTS, one thing to decide that the rule of this stage "
            "does not ask: no made-up trained_out.json of the test file has an at_4000 "
            "part. The real file has one as soon as an arm was trained again, and that is "
            "the only case in which the mend changes a run. Two faults of my making that "
            "read at_4000 pass every test: m2, which the task named (the word of an arm "
            "that is 'not checked' at 2,000 steps read from at_4000), and m2x (an arm "
            "with an entry under at_4000, an arm that was trained again, counted as "
            "late: with H late it reads S4 at 4,000 steps and plans R_s3_4000 and "
            "N_s3_4000 for it, so that S4 again has no runs at the 2,000 steps at "
            "which it is read; the mistake that the mend is for, made in another "
            "place). For m2 I find no state that "
            "the queue can write; m2x would act on the real file. The mend as it stands "
            "has neither: steps_of_the_row reads at_2000 alone (read), and on "
            f"{at_4000_files:,} made-up files with an at_4000 part its plans are what the "
            f"texts ask ({words['plans']:,} plans on {words['files']:,} files, none "
            "differs). By the first check's rule (an unnoticed planted fault that changes "
            "which runs are made gives 'not yet') this would be 'not yet' again; the rule "
            "of this stage names three conditions and all three hold, so the verdict is "
            "the positive one and this is yours to decide. Either you accept in writing "
            "that no test of the harness holds a file with an at_4000 part, and the four "
            "files stand with the digests of the digest file; or the test of "
            "check_again/second/candidate/test_the_words_at_4000_steps.py (one test, "
            "tried: it passes on the mend and fails on m2 and on m2x) is put into the "
            "test file, line 4 of the digest file and its own SHA-256 are taken again, "
            "and that one change is checked as this one was.",
            "The verdict rests on this: fault 21 is noticed now, by the new test and by "
            "no other; nothing changed since the first check but the test file, by 53 "
            "added lines; the digest file verifies in the copy with 50 lines ': OK'. "
            "run_queue.py has the SHA-256 that the first check held "
            "(42575a98c1e125842a59455c1d8889eccba3d2b0cba9013a123cf536e87ed953), so its "
            "227,584 combinations and its steps 1 to 10 are of the file as it stands; I "
            "did not run them again.",
            f"The file for the amendment is {digest_file}; its SHA-256 is {own}. Its "
            f"first four lines: {' | '.join(first_four)}. build.json and check.json name "
            "the test file and the digest file by the SHA-256 that they had before the "
            "one test more; they are records of their time.",
            "In the first check's 'how to put it in place' three steps read otherwise "
            "now: step 0 (the four lines and the file's SHA-256 as they stand), step 2 "
            f"(it must print {own}) and step 6 ('19 passed, 4 skipped'). The words are "
            "under 'how_to_put_it_in_place_changes'.",
            "DEPARTURES.md of the copy is not changed at all, which the task allows. It "
            "does not say that a 23rd test was added at 15:26 UTC, and its words "
            "'the_mend.diff is the whole change' are no longer true of the test file: "
            "the rest is followup/step11/one_test_more/the_one_test_more.diff (53 lines "
            "added). Its counts are those of dated runs and stay true of them. If this "
            "is to be said, the amendment can say it without a new digest; a line in "
            "DEPARTURES.md changes line 1 of the digest file and its own SHA-256.",
            "I was the second at this stage; see 'second_at_this_stage' for what I kept "
            "of the first attempt (nothing) and for check_again/work: no fault stands "
            "in it, and I moved and deleted nothing there.",
            "Two slips of mine, both in my own folder: one log of 15:52 UTC was written "
            "to check_again and moved into check_again/second within seconds; and a "
            "first run of two small steps at 16:05 UTC failed by faults of my own "
            "script and command (a name used twice; the folder followup/step11/tmp did "
            "not stand) and was run again at 16:05:53 UTC. small_runs.log has the "
            "first run, small_runs_2.log the second.",
            "My copies hold no fault: check_again/second/work/tree/harness, "
            "as_it_stands_now/tree/harness and beside_nothing/tree/harness each have "
            "the 50 files with the digests of the digest file. The pytest folders and "
            f"followup/step11/tmp are removed; followup/step11 holds {megabytes} MB.",
        ],
        "not_checked": [
            "The first check's every_combination.py (227,584 combinations) and "
            "steps_1_to_10.py were not run again: they hold run_queue.py, which has the "
            "SHA-256 that it had then. quick.py, their short form, ran on every planted "
            "copy as part of plant_faults.py.",
            "The 146 tests of before and the tests with PyTorch were not run: their "
            "files have the SHA-256 of the first check's digest file. The new test file "
            "was not run beside them in one pytest run of the whole folder.",
            "On a copy with a planted fault ran the 20 tests that start no process, the "
            "list test only where none of them failed, and for fault 23 the first test "
            "on steps 1 to 10 alone, as the script has it. The two tests on steps 1 to "
            "10 were not run on the faults in steps_of_the_row: by reading they call "
            "no function of step 11.",
            "Step 11 itself: nothing was trained, nothing was scored, no freeze of a "
            "real run was made. run_queue.py was started as a command only by the tests "
            "of the file, with --list and --dry-run on made-up runs folders, in my "
            "copies and in the untouched copy of the files as they stood; quick.py, my "
            "script and the candidate test call its functions in their own process on "
            "made-up runs folders. Nothing of the harness was run.",
            "harness/runs was not opened: whether an arm is 'not trained out' or 'not "
            "checked' in the real trained_out.json, whether it has an at_4000 part, and "
            "whether any row needs the mend, I do not know.",
            "That the queue cannot write 'not checked' at 2,000 steps with an entry at "
            "4,000 for an arm of a row that step 11 accepts (fault m2) is read from "
            "run_queue.plan, run_job, trained_out_words, trained_again and arms_of, not "
            "run. I did not read whether a cut can be taken back; the reading holds "
            "either way, because X enters at_4000 only where R or Z is late. That a "
            "run that was trained always has its loss in its record (train.py) I did "
            "not read.",
            "My run of the mend on files with an at_4000 part was at no cut, with the "
            "ten choices of rows of the script (each single row and four sets), and "
            "with one word for all arms under at_4000 at a time.",
            "The nine steps of 'how to put it in place' were not run: they are for the "
            "time after the queue. Of them I ran the two sha256sum commands of step 2, "
            "the tests of step 6 in a copy that lies beside nothing, and the count of "
            "step 5 in the harness, which gives 49 today.",
            "check_again/work, the first attempt's folder: only the SHA-256 of the 50 "
            "files of its tree were read. Its pytest folder was not opened.",
            "black was run on the test file, run_queue.py and my four files; no type "
            "checker was run. The candidate test was tried on three copies and is not "
            "part of the mend.",
        ],
        "refused_by_a_safeguard": (
            "Nothing was refused by a tool or a safeguard, and nothing was worked around "
            "after a refusal. Foreground sleep is blocked here and I did not call it: I "
            "waited for my five background runs by the notice of their end and looked at "
            "their logs between small reads, without a loop that waits."
        ),
        "planted_faults_each": {
            name: {
                "what": one["what"],
                "tests_run": one["tests_run"],
                "summary": one["summary"],
                "tests_that_failed": one["tests_that_failed"],
                "failed_for_the_first_check": then[name]["tests_that_failed"],
                "noticed_now": one["noticed_by_a_test_of_the_mend"],
                "noticed_by_the_first_check": then[name]["noticed_by_a_test_of_the_mend"],
                "quick": one["quick"],
            }
            for name, one in sorted(now.items())
        },
        "my_faults_each": {
            name: {
                "what": one["what"],
                "tests_run": one["tests_run"],
                "summary": one["summary"],
                "tests_that_failed": one["tests_that_failed"],
                "noticed": one["noticed_by_a_test_of_the_mend"],
                "quick": one["quick"],
                "planted": str(HERE / f"my_fault_{name}.diff"),
                **(
                    {
                        "what_said_more_exactly": "the row is read at 4,000 steps where "
                        "one of its arms has an entry under at_4000; step 11 as it was "
                        "built gave each arm its own steps, so the two are not the same "
                        "plan, but both leave a row that is read at 2,000 steps without "
                        "its runs"
                    }
                    if name.startswith("m2x")
                    else {}
                ),
            }
            for name, one in mine.items()
        },
        "the_mend_on_files_with_the_words_at_4000_steps": words,
        "the_candidate_test": candidate,
        "files_of_this_check": sorted(
            str(path) for path in HERE.iterdir() if path.name not in ("work", "work_at_4000")
        )
        + [
            str(HERE / "work" / "tree" / "harness") + " (my work copy: the mended files, "
            "no fault)"
        ],
    }
    OUT.write_text(json.dumps(result, indent=1))
    (HERE / "summary.json").write_text(
        json.dumps(
            {
                name: result[name]
                for name in (
                    "result_file",
                    "verdict",
                    "in_three_sentences",
                    "the_diff_since_the_first_check",
                    "planted_faults",
                    "digest_file",
                    "digest_file_sha256",
                    "first_four_lines",
                    "harness_unchanged",
                    "how_to_put_it_in_place_changes",
                    "for_the_coordinator",
                    "not_checked",
                    "refused_by_a_safeguard",
                )
            },
            indent=1,
        )
    )
    print(f"written: {OUT} ({OUT.stat().st_size} bytes), SHA-256 {sha256(OUT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
