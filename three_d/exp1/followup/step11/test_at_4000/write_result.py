"""Write the result of this step in full, as JSON.

    write_result.py --out FILE

The SHA-256 of the files are read from the files when the result is written, and so is
the clock. Nothing else is read or changed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEP = HERE.parent
COPY = STEP / "tree" / "harness"
KEPT = STEP / "before_test_at_4000"
TEST_FILE = "test_step_11_at_the_steps_of_the_row.py"
NEW_TEST = "test_the_words_at_4000_steps_change_no_step_of_a_row"


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    digest_file = STEP / "digests_of_the_mend.txt"
    first_four = digest_file.read_text().splitlines()[:4]
    planted = json.loads((HERE / "planted_m2_and_m2x.json").read_text())
    now = {
        "DEPARTURES.md": sha256_of(COPY / "DEPARTURES.md"),
        TEST_FILE: sha256_of(COPY / TEST_FILE),
        "run_queue.py": sha256_of(COPY / "run_queue.py"),
        "README.md": sha256_of(COPY / "README.md"),
        "digests_of_the_mend.txt": sha256_of(digest_file),
        "digests_after.txt": sha256_of(STEP / "digests_after.txt"),
    }
    before = {
        name: sha256_of(KEPT / name)
        for name in (
            "DEPARTURES.md",
            TEST_FILE,
            "digests_of_the_mend.txt",
            "digests_after.txt",
        )
    }
    assert first_four[0] == f"{now['DEPARTURES.md']}  DEPARTURES.md"
    assert first_four[1] == f"{now['README.md']}  README.md"
    assert first_four[2] == f"{now['run_queue.py']}  run_queue.py"
    assert first_four[3] == f"{now[TEST_FILE]}  {TEST_FILE}"
    paragraph = (COPY / "DEPARTURES.md").read_text().split("\n\n")[-1]
    assert paragraph.startswith("**Two tests more in the new test file")
    step = str(STEP)
    result = {
        "result_file": str(args.out),
        "written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "in_three_sentences": (
            f"The test with an at_4000 part is in the test file of the copy: {NEW_TEST}, 36 "
            "lines put in at 16:22 UTC after the test that was added at 15:26 UTC, as the "
            "last test of the part 'the plan of step 11'; DEPARTURES.md of the copy got one "
            "dated paragraph at its end at 16:27 UTC (29 lines); both files changed by added "
            "lines alone, and no line of run_queue.py or of any other code changed "
            "(run_queue.py, README.md and the 46 other files have the SHA-256 that they "
            "had). The test holds what was missing: with m2 and with m2x planted, each "
            "alone, in a copy of my own by the second check's own table and function (the "
            "diff of what I planted is byte for byte its diff file, both times) the new test "
            "fails and the 20 other tests that start no process pass, as they did for the "
            "second check; on the mend as it stands those 21 pass, the whole file gives 24 "
            "passed in 188.13 s in the copy (16:24:05 to 16:27:14 UTC) and 20 passed, 4 "
            "skipped in a copy that lies beside nothing, and black with 94 columns leaves "
            "the file as it is. The digests were taken again at 16:27:58 UTC: lines 1 and 4 "
            "of digests_of_the_mend.txt alone are new, sha256sum -c --strict of it prints 50 "
            f"lines ': OK' in the copy, its own SHA-256 is now {now['digests_of_the_mend.txt']}"
            ", the harness's 49 files have the SHA-256 of digests_before.txt, and the "
            "candidate holds nothing that the texts do not ask and misses none of the four "
            "things, so I changed its words in three places and not what it holds."
        ),
        "the_test": {
            "name": NEW_TEST,
            "where": f"{COPY / TEST_FILE}, lines 459 to 492, after "
            "test_an_arm_that_is_not_checked_or_has_no_word_leaves_its_row_at_2000_steps (the "
            "test added at 15:26 UTC) and before the part 'what step 11 refuses stays'",
            "added": "16:22:31 UTC on 5 December 2026 (the time of the file)",
            "what_it_holds": [
                "Made-up trained_out.json files that HAVE an at_4000 part: for each of the "
                "thirteen sets of arms that are not trained out at 2,000 steps (LATE of the "
                "test file) the part holds the arms that were trained again "
                "(run_queue.trained_again with the queue's own eight arms), with each of the "
                "three words that run_queue.trained_out_words can give ('trained out', 'not "
                "trained out', 'not checked'), one word for all those arms at a time: 39 "
                "files, each asked of every one of the six rows (234 cases).",
                "In every case run_queue.steps_of_the_row gives the steps that the format of "
                "the reading gives (4,000 where an arm of the row itself has 'not trained "
                "out' at 2,000 steps, else 2,000), and the trainings that "
                "run_queue.plan_step_11 lists for the row are seeds 3 and 4 of every arm of "
                "the row at those steps. So: the row of an arm that was trained again for "
                "ANOTHER row is still read at 2,000 steps and gets its seeds 3 and 4 at 2,000 "
                "steps; a word under at_4000 never changes the steps of a row; and the row "
                "whose own arm is 'not trained out' at 2,000 is at 4,000 whatever at_4000 "
                "says.",
                "The cases are of three kinds and the test asks that all three were seen: a "
                "row none of whose arms was trained again, at 2,000 steps; a row one of whose "
                "arms was trained again for another row, at 2,000 steps; a row with a late "
                "arm of its own, at 4,000.",
                "An arm that is 'not checked' at 2,000 steps and has 'not trained out' under "
                "at_4000 (N, Z, X and 2D-V, each alone, no arm late): every row is read at "
                "2,000 steps and its plan is that of 2,000 steps (4 files, 24 cases).",
            ],
            "it_fails_on_the_planted_faults_and_passes_without_them": {
                "on the mend as it stands": "passes: 1 passed in 1.72 s alone in the copy "
                "(16:23:10 UTC); among the 21 that start no process in my copy without a "
                "fault (21 passed, 3 deselected in 6.62s); among the 24 of the whole file",
                "m2 (the word of an arm that is 'not checked' at 2,000 steps read from "
                "at_4000)": "FAILS: 1 failed, 20 passed, 3 deselected in 9.96s; the one is "
                "the new test, at its last part: AssertionError ('N', 'S4'), assert 4000 == "
                "2000 (run_queue.steps_of_the_row('S4'))",
                "m2x (an arm with an entry under at_4000 counted as not trained out)": "FAILS: "
                "1 failed, 20 passed, 3 deselected in 8.41s; the one is the new test, at its "
                "first part: AssertionError (('H',), 'trained out', 'S3'), assert 4000 == 2000 "
                "(run_queue.steps_of_the_row('S3') against read_at_steps('S3', ('H',)))",
            },
            "against_the_candidate": {
                "verdict": "The candidate holds nothing that the texts do not ask and misses "
                "none of the four things named in the task. It is in the file with what it "
                "holds unchanged: the same made-up files, the same assertions.",
                "words_changed_in_three_places": [
                    "The first comment. The candidate had 'the file as the queue leaves it: "
                    "at_4000 names the arms that were trained again'. That is not so where no "
                    "arm is late: the queue then writes no at_4000 part (run_queue.plan plans "
                    "the job of the word at 4,000 steps only where an arm was trained again; "
                    "FORMAT.md, 1.4: 'at_4000 only where an arm was trained again'), and the "
                    "test writes an empty one. The comment now says what "
                    "run_queue.run_job adds and that the part is empty here where no arm was "
                    "trained again.",
                    "run_queue.trained_again is called with run_queue.ORDER_3D + "
                    "places.ARMS_2D where the candidate had ARMS of the test file: the same "
                    "eight arms in the same order, the tuple that the queue itself hands over "
                    "at no cut, and the form of the two calls that stand in the file.",
                    "The last assertion is two lines ('listed = ...' and 'assert listed == "
                    "...') where the candidate had one assertion over three lines: the form "
                    "of the test before it. No import was added: the file has them all.",
                ],
                "the_diff_of_the_two": f"{HERE / 'the_test_against_the_candidate.diff'}",
            },
            "read_against_the_code": {
                "run_queue.steps_of_the_row": "reads the words under at_2000 alone: 4,000 "
                "where an arm of the row (places.READINGS) has 'not trained out' there, else "
                "2,000. It does not read at_4000 (lines 396 to 404 of the copy).",
                "run_queue.runs_at_the_steps_of_the_rows": "seeds 3 and 4 of every arm at "
                "the steps of each row named that reads the arm, each run once (lines 407 to "
                "420). The plan and the names written into step_11.json take their runs from "
                "it.",
                "what_the_queue_writes": "run_queue.run_job, for a job of the kind 'word': "
                "held['at_2000'] = trained_out_words(2000, 4000, the eight arms), and where "
                "an arm was trained again held['at_4000'] = trained_out_words(4000, 8000, "
                "the arms of run_queue.trained_again(late, the arms that are kept)), beside "
                "'line' and 'written'. An entry holds 'word' and, where both runs have their "
                "loss, 'loss_at_...' twice and 'ratio'. The job of the word at 4,000 steps "
                "is planned only where an arm was trained again (run_queue.plan: 'if "
                "again:').",
                "the made-up files of the test": "at_2000 by the helper 'words' of the file "
                "(the eight arms, the word alone), 'line', and at_4000 with the arms that "
                "run_queue.trained_again gives for the late arms, the word alone. No "
                "function of step 11 reads the losses, 'line' or 'written'.",
                "two kinds of its files that the queue cannot write": "(1) where no arm is "
                "late the test writes an empty at_4000 part, and the queue writes none. (2) "
                "The last part: an arm 'not checked' at 2,000 steps with 'not trained out' "
                "under at_4000 while no arm is late. I kept both, because the texts read "
                "the words at 2,000 steps alone and give the answer that the test asks, "
                "because the test file has such files already (no entry at all), and "
                "because (2) is the only part that notices m2.",
                "m2 acts on no file that the queue can write": "read, as the second check "
                "read it, and one thing more that it had not read: train.py writes "
                "'fixed_windows_lumen_loss' and 'finished' into one record (lines 383 and "
                "391), a training counts as done by 'finished', and the queue takes the "
                "first job that waits, in its order; so when the word at 2,000 steps is "
                "written every arm that is kept has both losses, and only an arm that was "
                "cut (X, R0, 2D-P) can be 'not checked' there. R0 and 2D-P are arms of no "
                "row; X comes under at_4000 only where R, Z or X is late, and then S3 is "
                "read at 4,000 steps anyway, and S2x is refused. m2x acts on the real file "
                "as soon as an arm was trained again.",
            },
        },
        "files_changed": {
            f"{COPY / TEST_FILE}": {
                "sha256_before": before[TEST_FILE],
                "sha256_after": now[TEST_FILE],
                "change": "36 lines added in one place (new lines 459 to 494: the test and "
                "the two empty lines after it), no line changed or taken away; 921 lines "
                "before, 957 now; 24 tests are collected",
            },
            f"{COPY / 'DEPARTURES.md'}": {
                "sha256_before": before["DEPARTURES.md"],
                "sha256_after": now["DEPARTURES.md"],
                "change": "29 lines added at the end (new lines 1331 to 1359: one empty line "
                "and the paragraph of 28 lines), no line changed or taken away; point 80 and "
                "the text after it stand as they were; written at 16:27:28 UTC",
            },
            f"{digest_file}": {
                "sha256_before": before["digests_of_the_mend.txt"],
                "sha256_after": now["digests_of_the_mend.txt"],
                "change": "line 1 (DEPARTURES.md) and line 4 (the test file) have their new "
                "SHA-256; lines 2 and 3, the comment line and the 46 lines below it are not "
                "touched (the 49 other lines have one SHA-256 before and after: "
                "c9d1217ea092c7a40a41a34c08d8002d41e4903aa9e3d5360e1cb3c83be81156)",
            },
            f"{STEP / 'digests_after.txt'}": {
                "sha256_before": before["digests_after.txt"],
                "sha256_after": now["digests_after.txt"],
                "change": "all 50 files of the copy taken again, in the order that the file "
                "had; lines 1 (DEPARTURES.md) and 43 (the test file) are new, the 48 others "
                "are what they were",
            },
            "not changed": f"run_queue.py of the copy ({now['run_queue.py']}), README.md of "
            f"the copy ({now['README.md']}) and the 46 other files: the SHA-256 that they "
            "had. Nothing under three_d/exp1/harness, nothing in followup/step11/check, "
            "check_again, one_test_more or before_one_test_more, nothing in the repository.",
            "made": f"{KEPT} (the four files as they stood, kept with cp -p at 16:17:00 UTC "
            f"before anything was changed); {HERE} (my work folder); {args.out}",
        },
        "the_paragraph_in_departures_md": paragraph,
        "tests_run": {
            "how": "Every run on made-up runs folders, at nice 15 with two threads, under ( "
            "ulimit -v 6000000; timeout 600 ), with the instrument's Python "
            "(/opt/vev/bin/python -B) and PYTHONPATH=../src_octa/src; pytest with -p "
            f"no:cacheprovider and --basetemp under {step}/tmp, which is removed. One "
            "process at a time: beside the whole-file run, which ran in the background, only "
            "small reads and writes ran (date, tail, grep, ps, diff, sha256sum, a copy of "
            "the 49 files as they stood into my own folder with patch on it, one black "
            "--check of my two scripts). Load 5 to 6 beside the queue and other runs. "
            "Nothing was trained, nothing was scored, nothing of the harness was run.",
            "1_the_new_test_alone_in_the_copy": "16:23:10 UTC: 1 passed in 1.72s "
            f"({HERE / 'the_new_test_alone_in_the_copy.log'})",
            "2_the_planted_faults": {
                "when": f"{planted['began']} to {planted['ended']}",
                "where": f"a copy of my own, {HERE / 'work' / 'tree' / 'harness'}, beside a "
                "link to tree_as_it_stands and digests_before.txt; the mended files copied "
                "afresh for each fault by the second check's own function "
                "(plant_faults.planted) from its own table (my_faults.MINE); both were "
                "imported and read, nothing was written in its folder",
                "script": f"{HERE / 'plant_m2_and_m2x.py'}",
                "record": f"{HERE / 'planted_m2_and_m2x.json'}",
                "what_pytest_said": f"{HERE / 'planted_m2_and_m2x.log'}",
                "what_was_planted": [
                    f"{HERE / 'planted_m2_not_checked_read_from_at_4000.diff'}",
                    f"{HERE / 'planted_m2x_an_entry_at_4000_read_as_late.diff'}",
                ],
                "tests": "the 21 tests of the file that start no process (3 deselected: the "
                "two on steps 1 to 10 and the list of step 11 in both copies)",
                "each": planted["on"],
                "the_copy_holds_the_mended_files_again": planted[
                    "the_copy_holds_the_mended_files_again"
                ],
            },
            "3_the_whole_file_in_the_copy": {
                "result": "24 passed in 188.13s (0:03:08), exit 0",
                "when": "16:24:05 to 16:27:14 UTC",
                "log": f"{HERE / 'tests_whole_file.log'}",
                "command": f"cd {COPY} && ( ulimit -v 6000000; env -u EXP3D_RUNS -u "
                "EXP3D_CACHE PYTHONPATH=../src_octa/src OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 "
                "OPENBLAS_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1 timeout 600 nice -n 15 "
                "/opt/vev/bin/python -B -m pytest -p no:cacheprovider "
                f"--basetemp={step}/tmp/pytest_whole_file -v --durations=5 {TEST_FILE} )",
                "note": "The three tests that run both copies are among the 24: they start "
                "run_queue.py of the copy and of the untouched copy of the files as they "
                "stood with --list and --dry-run on made-up runs folders; the one on steps 1 "
                "to 10 took 149 s. The run was on the test file and run_queue.py as they are "
                "now and on DEPARTURES.md before its paragraph, which names this run.",
            },
            "4_black": "16:22:36 UTC: /opt/vev/bin/black -l 94 --check on the test file: 1 "
            f"file would be left unchanged, exit 0 ({HERE / 'black.log'}). My two scripts of "
            "16:22 and 16:26 UTC were made black at 16:27 UTC.",
            "5_after_the_paragraph_the_tests_that_start_no_process": "16:28:31 UTC, in the "
            "copy, on the 50 files as they are now: 21 passed, 3 deselected in 6.04s, exit 0 "
            f"({HERE / 'tests_that_start_no_process_on_the_files_as_they_are_now.log'}). "
            "Among them is the one test that reads DEPARTURES.md, by its SHA-256.",
            "6_beside_nothing": "16:28:39 UTC, the whole file in a copy of the 50 files as "
            "they are now that lies beside nothing, as it would lie in the harness's place "
            f"({HERE / 'beside_nothing' / 'tree' / 'harness'}): 20 passed, 4 skipped in "
            "5.63s; 'SKIPPED [4] test_step_11_at_the_steps_of_the_row.py:770: the files of "
            "the harness as they stood are not beside this copy' "
            f"({HERE / 'tests_beside_nothing.log'})",
        },
        "digest_file": str(digest_file),
        "digest_file_sha256": now["digests_of_the_mend.txt"],
        "first_four_lines": first_four,
        "digests": {
            "taken": "16:27:58 UTC on 5 December 2026",
            "sha256sum -c --strict digests_of_the_mend.txt in the copy": "50 lines ': OK', "
            f"exit 0, 16:28:07 UTC ({HERE / 'sha256sum_c_in_the_copy.log'})",
            "sha256sum -c --strict digests_before.txt in the harness": "49 lines ': OK', "
            f"exit 0, 16:28:07 UTC ({HERE / 'sha256sum_c_in_the_harness.log'}); it read the "
            "49 files and ran nothing",
            "what_changed_in_the_two_digest_files": [
                f"{HERE / 'digests_of_the_mend.diff'}",
                f"{HERE / 'digests_after.diff'}",
            ],
        },
        "the_diff_of_this_change": {
            "file": f"{HERE / 'the_test_at_4000.diff'}",
            "holds": "both changes of this step against the files as they were kept: the "
            "paragraph of DEPARTURES.md (29 lines) and the test (36 lines); 65 lines added, "
            "none changed or taken away",
            "the_three_diffs_give_the_copy": "In a folder of my own "
            f"({HERE / 'by_the_diffs' / 'harness'}) the 49 files as they stood (each with "
            "the SHA-256 of digests_before.txt) were patched with the_mend.diff, then with "
            "one_test_more/the_one_test_more.diff, then with the_test_at_4000.diff: all 50 "
            "files are byte for byte those of the copy, and sha256sum -c --strict of the "
            "digest file prints 50 lines ': OK' there. After the first two diffs the test "
            "file and DEPARTURES.md were byte for byte the files kept in "
            "before_test_at_4000.",
        },
        "what_a_second_call_does": "Not held again by me: run_queue.py and freeze.py have "
        "the SHA-256 that they had for the first check, whose account stands (check.json, "
        "'what_a_second_call_does'), and test_a_second_call_for_further_rows_does_what_it_did "
        "passes in my run of the whole file. A second call adds its rows and the names of "
        "their runs to runs/step_11.json and plans the rows of the call; a run that an "
        "earlier call did not have is trained and given its thresholds, and the queue then "
        "stops before its job on the test eyes with exit code 5; so the rows that call seeds "
        "3 and 4 are named in one call.",
        "how_to_put_it_in_place_changes": [
            "Step 0 names the first four lines of digests_of_the_mend.txt as they stand now "
            f"({' | '.join(first_four)}) and the SHA-256 of that file itself, "
            f"{now['digests_of_the_mend.txt']}.",
            "Step 2: sha256sum -c --strict of the digest file in the copy must print 50 "
            f"lines ': OK', and sha256sum of the digest file {now['digests_of_the_mend.txt']}"
            f". An amendment that names {before['digests_of_the_mend.txt']} names the files "
            "without the test with an at_4000 part and without the paragraph.",
            "Step 6: the file run in the harness's place must end with '20 passed, 4 skipped' "
            "(it was '19 passed, 4 skipped'), and the reason of the four now reads 'SKIPPED "
            "[4] test_step_11_at_the_steps_of_the_row.py:770: the files of the harness as "
            "they stood are not beside this copy' (line 770 for 734).",
        ],
        "for_the_coordinator": [
            f"The file for the amendment is {digest_file}; its SHA-256 is "
            f"{now['digests_of_the_mend.txt']}. Its first four lines: "
            f"{' | '.join(first_four)}. Lines 2 and 3 (README.md, run_queue.py), the comment "
            "line and the 46 lines below it are as they were.",
            "Three steps of 'how to put it in place' read otherwise again: step 0 (the four "
            "lines and the file's SHA-256), step 2 (the SHA-256 that it must print) and step "
            "6 ('20 passed, 4 skipped', and line 770 in the reason). The words are under "
            "'how_to_put_it_in_place_changes'.",
            "the_test_at_4000.diff holds BOTH changes of this step, the test and the "
            "paragraph of DEPARTURES.md, because the paragraph says of it '36 lines added, "
            "and this paragraph'. So 'the_mend.diff is the whole change' is true again with "
            "the two diffs beside it, of all 50 files and not of the test file alone: the "
            "files as they stood with the three diffs applied are byte for byte the copy "
            "(tried in test_at_4000/by_the_diffs).",
            "The candidate went in with what it holds unchanged; I changed its words in "
            "three places (see 'the_test', 'against_the_candidate'). What I found reading "
            "it against the code, none of which made me change what it holds: (1) where no "
            "arm is late it writes an EMPTY at_4000 part, and the queue writes none then; "
            "its first comment said 'the file as the queue leaves it', which I put right. "
            "(2) Its last part, the only one that notices m2, is a file that the queue "
            "cannot write (an arm 'not checked' at 2,000 steps with 'not trained out' under "
            "at_4000 while no arm is late). The rule of the texts reads the words at 2,000 "
            "steps alone and gives the answer that the test asks, so it holds nothing that "
            "the texts do not ask. (3) Under at_4000 it puts one word for all arms at a "
            "time, never two different words, and it is at no cut.",
            "By my reading too, m2 acts on no file that the queue can write, and I read the "
            "one thing that the second check had left unread: train.py writes the loss of "
            "the fixed windows into the same record as 'finished', so an arm that is kept "
            "is never 'not checked' at 2,000 steps. m2x acts on the real file as soon as an "
            "arm was trained again. The mend as it stands has neither.",
            "The whole-file run (24 passed, 16:24 to 16:27 UTC) was on DEPARTURES.md before "
            "its paragraph, which names the run and so was written after it. On the 50 "
            "files as they are now ran the 21 tests that start no process (21 passed, 16:28 "
            "UTC) and the file beside nothing (20 passed, 4 skipped). The three tests that "
            "start run_queue.py were not run again after the paragraph: no code reads "
            "DEPARTURES.md (rules.py names it in its docstring), and one test reads its "
            "SHA-256, which is among the 21.",
            "The paragraph of DEPARTURES.md names the two records after which the tests "
            "were added as 'the check of the mend' (check.json) and 'the second check' "
            "(check_again.json), in the words of the line that one_test_more.json had "
            "drafted. If these are to go, line 1 of the digest file and its own SHA-256 "
            "change again.",
            "build.json, check.json, one_test_more.json and check_again.json name the test "
            "file, DEPARTURES.md and the digest file by the SHA-256 of their time; they are "
            "records of their time.",
            "Slips of mine, both in my own folder: my two scripts were written without "
            "black's layout and made black at 16:27 UTC, after plant_m2_and_m2x.py had run "
            "at 16:23 UTC; the file on disk has the statements that ran in another layout. "
            "And add_the_paragraph.py writes the paragraph once: run again it writes "
            "nothing, because the paragraph stands.",
            "My copies hold no fault: test_at_4000/work/tree/harness, "
            "beside_nothing/tree/harness and by_the_diffs/harness each have the 50 files "
            "with the digests of the digest file. The pytest folders and followup/step11/tmp "
            "are removed; followup/step11 holds 13 MB. The copy's tree holds "
            "torch_processes.log, a file of 14:05 UTC of the copy's own and no link; I left "
            "it.",
        ],
        "not_checked": [
            "The whole file was not run again after the paragraph was added to "
            "DEPARTURES.md; see for_the_coordinator. The 24 passed are of the test file and "
            "run_queue.py as they are now.",
            "On a copy with a planted fault ran the 21 tests that start no process. The "
            "list of step 11 in both copies and the two tests on steps 1 to 10 were not run "
            "on m2 or m2x (the second check ran the list test on both, where it passed).",
            "The first check's 23 faults and the second check's m1, m1x, m3 and m3x were "
            "not planted again: no line of code changed and no test that stood changed.",
            "The first check's every_combination.py (227,584 combinations) and its scripts "
            "on steps 1 to 10 were not run again: run_queue.py has the SHA-256 that it had. "
            "The 146 tests of before and the tests with PyTorch were not run: their files "
            "have the SHA-256 of the digest file.",
            "The new test under a cut, and with two different words under at_4000 at once: "
            "it has neither. The second check's with_a_word_at_4000.py (1,410 made-up "
            "files) was not run again.",
            "Whether a cut can be taken back I did not read to the end "
            "(run_queue.decided_cut). That m2 acts on no file that the queue can write "
            "holds either way, by the second check's argument, which I followed in "
            "run_queue.plan, run_job, trained_out_words, trained_again and arms_of.",
            "harness/runs was not opened: whether the real trained_out.json has an at_4000 "
            "part, which arms are 'not trained out', and whether any row needs the mend, I "
            "do not know.",
            "Step 11 itself: nothing was trained, nothing was scored, no freeze of a real "
            "run was made. run_queue.py was started as a command only by the tests of the "
            "file, with --list and --dry-run on made-up runs folders, in the copy and in the "
            "untouched copy of the files as they stood. Of the harness, sha256sum read the "
            "49 files of digests_before.txt, and nothing was run.",
            "README.md of the copy was not read again; it has the SHA-256 that it had. No "
            "type checker was run.",
        ],
        "refused_by_a_safeguard": "Nothing was refused.",
        "kept_as_they_stood": {
            "at": f"{KEPT}, 16:17:00 UTC, with cp -p, before anything was changed",
            "sha256": before,
        },
        "files_of_this_step": sorted(
            str(path) for path in HERE.iterdir() if path.is_file() or path.is_dir()
        ),
    }
    args.out.write_text(json.dumps(result, indent=1))
    print(result["written"], now["digests_of_the_mend.txt"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
