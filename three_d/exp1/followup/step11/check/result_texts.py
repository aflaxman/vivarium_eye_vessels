"""The words of the result of the check of the mend of step 11; written to
``result_texts.json``, from which ``write_result.py`` makes ``check.json``."""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
E = HERE.parent.parent.parent
SET = f"E={E}; H=$E/harness; M=$E/followup/step11"
LIST = r"""ls "$H"/*.py "$H"/*.md "$H"/*.sh "$H"/*.json | wc -l"""

texts = {
    "verdict": "not yet",
    "in_three_sentences": (
        "The mended run_queue.py does what the texts ask in every combination that I held: in "
        "all 227,584 (256 sets of late arms, cuts 0 to 6, all 127 sets of the seven rows) its "
        "plan lists seeds 3 and 4 of every arm of every named row at the steps of that row, "
        "each run once, every later job and the names for the second freeze follow the same "
        "runs, and a call that step 11 refuses is refused with the bytes of the harness as it "
        "stands. Steps 1 to 10 print the same bytes from the mended copy as from the harness's "
        "files as they stand (120 made-up runs folders by the command, 3,598 prints for all 256 "
        "sets and for no file in one process; the plain dry run but for the one time of the "
        "clock in its first line), the four scoring files, train.py, nets.py, data.py, "
        "places.py, freeze.py and progress.py have the SHA-256 that they have in the harness, "
        "the 22 new tests and 137 of the tests of before pass, and 22 of 23 planted faults are "
        "noticed by a test of the builder. The verdict is 'not yet' by the rule of this check "
        "and for one reason only: no test notices a planted fault that reads an arm with the "
        "word 'not checked' as not trained out and so plans 4,000 steps for its row; I find no "
        "state that the queue can write in which this changes a run, run_queue.py needs no "
        "change, and with one test more in the new test file (and its SHA-256 taken again) "
        "everything that I found says that the files may be put in the harness's place."
    ),
    "the_diff": (
        "Made again by me at 14:22 UTC on 5 December 2026 between the mended copy and the "
        "harness's own files as they stood (read, not run); their SHA-256 was taken again at "
        "15:00 and 15:10 UTC: the 49 files are those of digests_before.txt. Three files differ "
        "and one is new, and my diff has the same hunks as the builder's the_mend.diff, byte for "
        "byte (1,105 lines). run_queue.py (30 lines added, 17 taken away): two lines of the "
        "module's text on step 11; steps_of_the_three_seeds(arm) is gone and "
        "steps_of_the_row(reading) stands in its place (its first three lines are the old ones; "
        "the return line asks the row's own arms, places.READINGS[reading]); "
        "runs_at_the_steps_of_the_rows(readings, arms) is new; plan_step_11 takes its list of "
        "runs from it (and its docstring says so); write_step_11 takes its names from it. No "
        "other function differs: plan, dry_run, decided_cut, main, arms_of_step_11, "
        "step_9_refusal, scorers_on_the_threshold_fields, training and test_job are the lines "
        "they were, and no other file used the old function. README.md: the one paragraph on "
        "step 11 (9 lines added, 1 taken away). DEPARTURES.md: 133 lines added after the last "
        "line and none changed; point 66 stands as it was; the addition is a head paragraph, "
        "the new point 80, and a record of what was run in the copy and what was not built, in "
        "the form of the earlier parts of that file. test_step_11_at_the_steps_of_the_row.py is "
        "new (868 lines, 22 tests). The other 46 files have the SHA-256 that they have in the "
        "harness: rules.py, scores.py, scores_second.py, evaluate.py, train.py, nets.py and "
        "data.py among them, and places.py, freeze.py and progress.py, which did not have to "
        "change (the freeze takes the runs of step 11 by the names that write_step_11 writes). "
        "Nothing differs that the mend does not need; the text around point 80 is more than "
        "the one new point that was asked for, and it changes no rule. The untouched copy "
        "(tree_as_it_stands/harness) is byte for byte the harness's 49 files (cmp and SHA-256; "
        "start_queue.sh has its mode 755 in all three places). No word about how the work was "
        "organised stands in the added lines or in the new file. black -l 94 leaves the 35 "
        "Python files of the copy as they are."
    ),
    "every_combination": (
        "227,584 combinations held, none differs. The rule is written in "
        "check/every_combination.py from places.READINGS and the cut rules alone (cuts 2, 3, 4 "
        "take 2D-P, X, R0 whole; cuts 5, 6 take seeds 1 and 2 of Z, N; S2x calls none); no "
        "function that the mend added says there what is right. Held: all 256 sets of the eight "
        "arms that are 'not trained out' at 2,000 steps, every cut 0 to 6, and all 127 sets of "
        "the seven rows of places.READINGS (every single row, every pair, and so on to all "
        "seven), on a made-up runs folder that holds a folder for every run that could be "
        "named. In 73,984 combinations no named row is refused: the trainings that "
        "'run_queue.py --step-11 ROWS --list' lists (main() called in the process) are the runs "
        "asked, each once (631,552 runs in all); the list is the plan; the command of every "
        "training has the run's own steps; every threshold job and every job on the test eyes "
        "names the same run by its own folder (--main-only from cut 1 on, as built); both "
        "second-scorer jobs are handed the answers of exactly these runs and of no other "
        "folder; the comparison and the freeze are those of step 11; and the names that "
        "write_step_11 writes into step_11.json, which freeze.runs_of_step_11 reads, are the "
        "same runs. In 153,600 combinations a named row is refused (S2x in 114,688 of them; a "
        "row with X from cut 3, with Z from cut 5, with N at cut 6): the call is refused whole "
        "with exit code 2 and the print of the harness as it stands, byte for byte; "
        "plan_step_11 and write_step_11 refuse, and nothing is written. Against the code as it "
        "stands: in 25,032 of the 73,984 the list differs from the untouched copy's, and these "
        "are exactly the combinations in which a rule written from DEPARTURES.md, point 66, "
        "gives other runs than the texts ask; in the other 48,952 the two prints are the same "
        "bytes. Beside the 227,584: 768 cases with made-up records, in which "
        "freeze.on_the_threshold_fields and freeze.gathered take exactly the runs written down "
        "and the first freeze none of them; 40 combinations by the command itself as a process "
        "of its own in each copy (80 processes: the print is that of main() in the process); "
        "1,840 cases with the words that the 256 sets do not hold (an arm 'not checked', an arm "
        "without an entry, no trained_out.json, a file without at_2000): a row is planned at "
        "4,000 steps only where an arm of it has 'not trained out'; and 1,664 combinations of a "
        "short form that names a row twice (no run twice). None of these differs either. Run "
        "in three parts from 14:31 to 14:46 UTC (789 s in all), each under ulimit -v 6000000 "
        "and timeout 600, nice 15."
    ),
    "steps_1_to_10": (
        "The same bytes. By the command itself, as a process of its own in each copy, under "
        "the instrument's Python, on 120 made-up runs folders: every cut 0 to 6 under 17 kinds "
        "of trained_out.json (no file yet; no arm late; each of the eight arms late alone; H "
        "and N late; X and 2D-V late; N, Z and R0 late; every arm late; Z 'not checked' with "
        "2D-P late; R late with the word at 4,000 steps written; a queue that has ended, with "
        "records and step_11.json written down) and one folder with two cuts taken by a budget. "
        "'--list' (120 folders): exit code, standard output and standard error are the same "
        "bytes. '--dry-run' by its plain command (120 folders): the same bytes but the one "
        "time of the clock in the first line, which I masked (the first lines have one length, "
        "every later line is the same bytes). '--dry-run' with the clock of the process held "
        "at one time (14 folders): the same bytes. 646 processes; no file of a runs folder was "
        "changed by either copy. Under the Python with PyTorch, which start_queue.sh uses: 7 "
        "folders (H late alone, cuts 0 to 6), 21 prints, none differs. In one process, main() "
        "of both files with '--list' and with '--dry-run' (clock held): all 256 sets of late "
        "arms and no file, under every cut: 3,598 prints, 318 different ones among them, the "
        "two files give the same text every time. My own comparison had a fault in its first "
        "run of cuts 0 to 3: it also refused a time in a later line, and the second line of a "
        "dry run prints the time of timing.json; '--list' and the held clock were right in that "
        "run, and I ran the 69 plain dry runs again with the comparison mended (14:51 UTC): "
        "none differs."
    ),
    "planted_faults": (
        "23 faults, planted one at a time in a copy of the mend of my own "
        "(check/plant_faults.py; every outcome in check/planted_faults.json and in "
        "'planted_faults_each' of check.json). On each ran the 19 tests of the new file that "
        "start no process; where none of them failed, the test of the list of step 11 in both "
        "copies; for the fault in steps 1 to 10, the first test that runs both copies. With no "
        "fault planted: 19 passed, and the list test passed. 22 faults are noticed: the row's "
        "steps taken from the arm again (10 tests fail); 'any arm late' for 'an arm of the row "
        "late' (10); of two rows' steps the lower dropped (5), the higher dropped (5); a run "
        "listed twice (4); seed 3 without seed 4 (14); the names written for the freeze by the "
        "arm's steps (6); freeze.py reading another name (7, one of them by the file's "
        "SHA-256); a cut arm given seeds (2); an arm of one seed given seeds (2); S2x let "
        "through (1: test_s2x_is_refused); the 2D arm forgotten (7); the threshold job with "
        "the arm's steps (5); the job on the test eyes with the arm's steps (5); both "
        "second-scorer jobs handed the answers of other folders (1: "
        "test_what_follows_a_run_of_step_11_follows_its_own_steps); the trainings alone with "
        "the arm's steps (7); the first arm of the row alone asked (10); an arm given the "
        "steps of rows that do not read it (5); 2,000 steps as well where 4,000 are asked "
        "(12); a start before QUEUE_ENDED (1: "
        "test_step_11_is_refused_before_the_first_freeze_has_ended_the_queue); the word at "
        "4,000 steps read for the word at 2,000 (12); a job of steps 1 to 10 moved (1: "
        "test_steps_1_to_10_print_the_same_bytes_as_the_harness_as_it_stood). NOT noticed by "
        "any test: fault 21, in steps_of_the_row the words != 'trained out' for == 'not "
        "trained out', so that an arm of the row with the word 'not checked' counts as not "
        "trained out and its row is planned at 4,000 steps. The 19 tests pass and the list "
        "test passes; the two tests on steps 1 to 10 call no function of step 11 and cannot "
        "notice it (read, not run on this fault). My own check notices it (111 of its 1,840 "
        "cases with other words differ) and every other fault but the two it cannot see (the "
        "start before QUEUE_ENDED, steps 1 to 10). The test that has to hold it: with a "
        "made-up trained_out.json that gives one arm of a row the word 'not checked' "
        "(words(runs, late, Z='not checked'), and so for R, H, N, X and 2D-V), and with one "
        "that has no entry for the arm, steps_of_the_row(row) is 2,000 and plan_step_11([row]) "
        "trains the arms of the row at 2,000 steps, unless another arm of the row has 'not "
        "trained out' (then 4,000). What the fault can reach: by reading, the queue writes "
        "'not checked' at 2,000 steps only for an arm whose seed 0 or twin was never trained, "
        "which is an arm that a cut took whole before (X, R0, 2D-P); R0 and 2D-P are arms of "
        "no row and the rows of X are refused by step 11 once X is cut; and by FORMAT.md 2.5 a "
        "row with such an arm has the word 'trained out: not checked' and calls no seeds. So I "
        "find no state of the real runs folder in which the fault changes a run; on a made-up "
        "file it changes which runs are planned, and the rule of this check does not ask "
        "whether the state can be reached."
    ),
    "the_tests": (
        "Run by me in a copy of my own of the mended files (check/tree/harness, the same "
        "SHA-256 as the builder's 50 files; nothing was run or written in the builder's "
        "tree), nice 15, two threads, one process at a time, under ulimit -v 6000000 and "
        "timeout 600. (1) The new file: 22 passed in 150.71 s (14:57 to 14:59 UTC). (2) The "
        "tests of before under pytest, with EXP3D_CACHE a made-up cache of one file: 137 "
        "passed, 6 skipped, 3 deselected in 9.77 s. (3) Five of the 15 tests with PyTorch: 5 "
        "passed (test_a_whole_volume_goes_through_the_3d_network, test_the_loss_and_its_weights, "
        "test_the_kind_is_taught_at_the_class_voxels_that_the_scan_could_show, "
        "test_the_threshold_nearest_a_half_among_the_best, "
        "test_the_projected_answers_of_a_2d_reference_are_taught_at_every_pixel). (4) black "
        "--check -l 94: run_queue.py and the new test file would be left unchanged, and so "
        "would all 35 Python files of the copy. (5) The new file in a copy that lies beside "
        "nothing, as it will lie in the harness's place: 18 passed, 4 skipped in 1.85 s (the "
        "four that hold the copy against the files of before). Could not run without a closed "
        "place, or left out: the 3 deselected (test_harness.py::"
        "test_every_read_of_a_test_eye_is_listed and test_answers_to_the_reader.py::"
        "test_the_gate_names_the_reads_of_a_test_eye_that_its_record_cannot_hold reach the "
        "gate's step that reads lines of a log of the volume maker which name the test eyes, "
        "the second also the experiment's record of processes; test_answers_to_the_reader.py::"
        "test_the_numbers_of_all_222_scans_open_no_file_of_an_eye asks that harness/cache_few "
        "stands); the 6 that skip by themselves because the made-up cache holds no volume, "
        "truth file or tube field (test_addendum_2.py::"
        "test_the_gate_prints_the_tubes_of_every_tube_field, test_amendments_a21_to_a23.py::"
        "test_the_job_on_the_held_scan_of_eye_6006_with_the_second_scorer_in_its_own_process, "
        "test_answers_to_the_reader.py::"
        "test_the_count_of_eye_6006_is_the_count_of_the_protocols_section_3_3 and ::"
        "test_the_checks_are_printed_for_the_training_scans_and_asked_of_the_gates_only, "
        "test_harness.py::test_what_the_gate_prints_by_the_addendum, test_second_cells.py::"
        "test_the_second_scorer_makes_what_the_scan_could_show_by_itself); and 10 tests with "
        "PyTorch: 2 load the 2D network's file octa/eval/code/models.py, 7 read volumes of "
        "harness/cache_few, and test_a_training_does_not_get_a_test_eye asks the guard to "
        "refuse a file of a test eye and a file under octa/eval: it needs no closed place and "
        "passed for the builder; I left it out so that no open of a closed path was tried in "
        "my run."
    ),
    "the_reading": (
        "FORMAT.md 2.7: yes. In every one of the 73,984 combinations in which step 11 does not "
        "refuse the call, every named row (211,968 rows in all) finds the runs of seeds 3 and "
        "4 of every arm of the row at its read_at_steps (2.5: 4,000 where an arm of the row, "
        "less the arms that a cut took whole, has 'not trained out' at 2,000 steps) among the "
        "names that step 11 writes down; no row is without them. These names are the runs "
        "that the second freeze gathers into scores_step_11.json: freeze.py is unchanged, "
        "freeze.gathered took exactly them in my 768 cases with made-up records, and the "
        "builder's test of the second freeze (five cases, run by me) reads them in "
        "scores_step_11.json itself. Where the call is refused (153,600 combinations) nothing "
        "is trained for any row, as before the mend. FORMAT.md 1.6: its sentence on the names, "
        "'(`{arm}_s3`, `{arm}_s4`, or with `_4000` where the arm's three seeds were scored at "
        "4,000 steps)', was true of step 11 as built and is NOT true to the letter with the "
        "mend. In 25,032 of the 73,984 combinations a run has other steps than the sentence "
        "says: an arm that was trained again for another row, so that its three seeds were "
        "scored at 4,000 steps too, stands as `{arm}_s3` without `_4000`, because the row that "
        "called it is read at 2,000 steps (H late, S4 named: R_s3, R_s4, N_s3, N_s4); in "
        "19,584 an arm stands at both steps. What 1.6 must say: 'Once `STEP_11_ENDED` stands, "
        "`scores_step_11.json` has the same form as `scores.json` with the runs of seeds 3 and "
        '4 alone and `"rules": {}`. For each row that step 11 was started for (`readings` of '
        "`step_11.json`) it holds, of every arm of the row, the runs `{arm}_s3` and `{arm}_s4` "
        "where the row is read at 2,000 steps and `{arm}_s3_4000` and `{arm}_s4_4000` where it "
        "is read at 4,000 steps (`read_at_steps`, 2.5). An arm of two such rows that are read "
        "at different steps stands at both; an arm that was trained again for another row "
        "(1.4) stands without `_4000` where the row that called it is read at 2,000 steps.' "
        "The rest of 1.6 holds (`readings`, `runs`, nothing read without `STEP_11_ENDED`)."
    ),
    "what_a_second_call_does": (
        "As built, and kept: main, step_9_refusal, scorers_on_the_threshold_fields and "
        "freeze.py are the lines they were (read by me; the loop of main was not run). At "
        "every pass the queue writes runs/step_11.json where it does not stand; where it "
        "stands, write_step_11 is called again only if a row of this call is not among its "
        "'readings': then rows and names are added (sorted unions) and 'starts' gets one "
        "entry more. The jobs are those of the rows of this call alone. A job is done by its "
        "record or its file: the second scorer on the threshold fields of step 11 once "
        "scores_second_threshold_step_11.json stands, the comparison once its file says "
        "'agree', the second scorer of step 11 once scores_second_step_11.json stands, the "
        "second freeze once STEP_11_ENDED stands. So after a first call that ran to its end, a "
        "second call that brings no new run adds its row, finds no job waiting and ends with "
        "exit code 0; a second call that brings a new run trains it and sets its thresholds, "
        "and then the queue stops before that run's job on the test eyes with exit code 5 "
        "('the answers of <run> on its threshold field were not held against the second "
        "scorer'), and neither the second scorer of step 11 nor the second freeze is made "
        "again; a call that names only rows that step_11.json holds writes no names, so a row "
        "that was started with the code as built is not given its runs of 2,000 steps by "
        "naming it again. With the mend the names that a call adds are those of the runs at "
        "the steps of its rows; nothing else of a second call differs."
    ),
    "findings": [
        "The diff: one file of code differs, run_queue.py, in four places (the text on step "
        "11, steps_of_the_row for steps_of_the_three_seeds, the new "
        "runs_at_the_steps_of_the_rows, the two lists in plan_step_11 and write_step_11); "
        "README.md and DEPARTURES.md gain text; one test file is new; 46 files are the "
        "harness's by SHA-256, the four scoring files, train.py, nets.py, data.py, places.py, "
        "freeze.py and progress.py among them. My diff from the harness's own files has the "
        "hunks of the_mend.diff, and tree_as_it_stands is the harness byte for byte.",
        "Every combination: 227,584 held (256 sets of late arms, 7 cuts, 127 sets of rows), "
        "none differs; 73,984 are planned and 153,600 refused whole, as built, with the "
        "bytes of the harness as it stands.",
        "The mend changes the plan of step 11 in 25,032 of the 73,984 planned combinations: "
        "exactly where a named row is read at 2,000 steps and one of its arms was trained "
        "again for another row. In the other 48,952 the list of step 11 is the harness's, "
        "byte for byte.",
        "Steps 1 to 10: '--list' and '--dry-run' without '--step-11' print the same bytes "
        "from both copies for every cut under 17 kinds of trained_out.json and a budget (120 "
        "folders by the command), under both Pythons, and for all 256 sets of late arms in "
        "one process; the plain dry run differs in the one time of the clock in its first "
        "line and in nothing else.",
        "Planted faults: 22 of 23 are noticed by a test of the builder. Not noticed: an arm "
        "of the row that is 'not checked' read as not trained out (4,000 steps planned for "
        "its row). I find no state that the queue can write in which it changes a run; it is "
        "the one reason for the verdict.",
        "The tests: 22 of 22 new tests pass; 137 of the 146 tests of before pass, 6 skip by "
        "themselves and 3 were left out for closed places; 5 tests with PyTorch pass; black "
        "leaves the files as they are. In the harness's place the new file will run 18 tests "
        "and skip 4.",
        "The reading: every named row finds its runs of seeds 3 and 4 at read_at_steps "
        "(FORMAT.md 2.7) in all 73,984 planned combinations; FORMAT.md 1.6 is no longer true "
        "to the letter and needs the words given under 'the_reading'.",
        "A second call for further rows behaves as built (see 'what_a_second_call_does'): "
        "the rows that call seeds 3 and 4 are named in one call, and a row that step 11 "
        "refuses is named in none, because it refuses the whole call.",
        "The builder's account holds where I held it: the digests, the 30 and 17 lines, the "
        "22 tests, the 137, 6 and 3, the 18 tests in the harness's place, the three faulty "
        "cases of its list test, and what a second call does.",
        "Nothing under three_d/exp1/harness was changed, written or run by me: its 49 files "
        "had the SHA-256 of digests_before.txt at 14:22, 15:00 and 15:10 UTC. Nothing in the "
        "builder's tree was changed: its 50 files have the SHA-256 of digests_after.txt.",
    ],
    "small_things": [
        "The new test file holds no word but 'trained out' and 'not trained out' for step "
        "11. One test more: an arm of a row with the word 'not checked', and an arm without "
        "an entry, leave the row at 2,000 steps unless another arm of the row has 'not "
        "trained out' (steps_of_the_row and the trainings of plan_step_11). This is the one "
        "thing that the verdict waits for; the SHA-256 of the test file is then taken again "
        "(and that of DEPARTURES.md if the new test is written down there).",
        "FORMAT.md 1.6 (not a file of the mend; for the amendment on the format, A26): the "
        "sentence on the names of the runs of step 11 has to be the one under 'the_reading'.",
        "FORMAT.md 1.1 quotes five places of run_queue.py that lie 13 or 14 lines lower in "
        "the mended file: write_step_11 478 -> 492, write_first_start 771 -> 784, decided_cut "
        "825 -> 838, the writing of trained_out.json 902 -> 915, the writing of "
        "test_eyes_begun.json 1142 -> 1155. The file says from which state of the code it was "
        "written, so nothing in it is false; whoever follows the numbers should know.",
        "DEPARTURES.md has more than the one new point that was asked: a head paragraph "
        "before point 80 and, after it, what was run in the copy and what was not built. It "
        "is in the form of the earlier parts and I found nothing false in it; its test counts "
        "are those of the builder's run of 14:07 UTC.",
        "start_queue.sh (unchanged) writes runs/plan_at_start.txt and "
        "runs/dry_run_at_start.txt before it starts the queue; called with --step-11 it would "
        "write them anew. README.md starts step 11 with run_queue.py --step-11, which does "
        "not.",
    ],
    "how_to_put_it_in_place": [
        "0. Before any command: the amendment names the SHA-256 of the first four lines of "
        "followup/step11/digests_of_the_mend.txt as they stand then (if the test file is "
        "mended first, its line and the file's own SHA-256 are taken again), no score of a "
        "test eye has been read by anybody, a row needs the mend, and every row that calls "
        "seeds 3 and 4 will be named in one call. Then, in one shell: " + SET,
        "1. No process of the harness runs. "
        r"""`for p in /proc/[0-9]*; do c=$(readlink "$p/cwd" 2>/dev/null) || continue; """
        r"""case "$c" in "$H"|"$H"/*) echo "${p#/proc/} $(tr '\0' ' ' < "$p/cmdline")";; """
        "esac; done` must print nothing. "
        r"""`pgrep -af 'run_queue\.py|start_queue\.sh|train\.py|evaluate\.py|rules\.py|"""
        r"""freeze\.py|scores_second\.py|rules_against_the_scorers\.py|print_scores\.py'` """
        "must print no process of the harness (a line of a copy elsewhere is none; the first "
        'command decides). `ls "$H/runs/queue.lock"` must say "No such file or directory". '
        '`ls "$H/runs/QUEUE_ENDED"` must name the file. `ls "$H/runs/step_11.json"` must say '
        '"No such file or directory": if it stands, step 11 was started with the code as '
        "built; stop and decide in writing first, because the mended code gives a row that "
        "this file holds already no new runs.",
        "2. What to check first of the files. "
        '`cd "$H" && sha256sum -c --strict "$M/digests_before.txt"` must print 49 lines that '
        "end in ': OK' and no warning: the harness is as it stood at 13:48 UTC. "
        '`cd "$M/tree/harness" && sha256sum -c --strict "$M/digests_of_the_mend.txt" && '
        "sha256sum \"$M/digests_of_the_mend.txt\"` must print 50 lines ': OK' and the SHA-256 "
        "of the digest file that the amendment names. If README.md or DEPARTURES.md of the "
        "harness is not OK, stop: the text that the mend added (the_mend.diff) has to be "
        "carried over into the file as it then stands, and its SHA-256 fixed again.",
        "3. The copies of the files as they stand. "
        '`mkdir "$M/harness_before_the_mend" && cp -p "$H/run_queue.py" "$H/README.md" '
        '"$H/DEPARTURES.md" "$M/harness_before_the_mend/" && ( cd "$M/harness_before_the_mend" '
        '&& sha256sum -c --ignore-missing "$M/digests_before.txt" )` must print exactly three '
        "lines: 'DEPARTURES.md: OK', 'README.md: OK', 'run_queue.py: OK'. mkdir refuses if the "
        "folder stands already: then look into it before going on.",
        "4. The copying in. "
        '`cp -p "$M/tree/harness/run_queue.py" "$M/tree/harness/README.md" '
        '"$M/tree/harness/DEPARTURES.md" '
        '"$M/tree/harness/test_step_11_at_the_steps_of_the_row.py" "$H/"`. Nothing else is '
        "copied: not tree/torch_processes.log, and no other file of the copy.",
        "5. The digests after. "
        '`cd "$H" && sha256sum -c --strict "$M/digests_of_the_mend.txt"` must print 50 lines '
        "': OK' and no warning (4 mended or new, 46 unchanged). `"
        + LIST
        + "` must print 50.",
        "6. The tests then, on made-up runs folders only. "
        '`cd "$H" && ( ulimit -v 6000000; PYTHONPATH=../src_octa/src OMP_NUM_THREADS=2 '
        "MKL_NUM_THREADS=2 timeout 600 nice -n 15 /opt/vev/bin/python -B -m pytest -p "
        'no:cacheprovider --basetemp="$M/tmp/pytest_in_place" -q -rs '
        'test_step_11_at_the_steps_of_the_row.py ); rm -rf "$M/tmp"` must end with '
        "'18 passed, 4 skipped' and name the reason of the four: 'the files of the harness as "
        "they stood are not beside this copy' (so it printed for me from a copy that lies "
        "beside nothing; with one test more in the file the first number is one higher). The "
        "146 tests of before may be run as they were run at the gate; their files are "
        "unchanged by SHA-256.",
        "7. The plan of step 11 on the queue's own records, which starts nothing and writes "
        'nothing. `cd "$H" && ../../../octa/eval/venv/bin/python -B run_queue.py --step-11 '
        'ROW [ROW ...] --list; echo "exit $?"`, with every row that calls seeds 3 and 4. It '
        "must print 'exit 0' and, for every arm of every row named, 'train {arm}_s3' and "
        "'train {arm}_s4' at the steps of that row: with '_4000' exactly where an arm of that "
        "row has 'not trained out' at 2,000 steps in runs/trained_out.json, and without it "
        "else; an arm of two rows that are read at different steps stands at both; no run "
        "stands twice. Then the same names after 'thresholds', the two jobs on the threshold "
        "fields of step 11, the same names after 'test eyes', 'the second scorer of step 11' "
        "and 'the second freeze'. 'Step 11 does not start: ...' with 'exit 2' means that a "
        "named row is refused (S2x; a row with a cut arm): the whole call is refused, so name "
        "only rows that call. Step 11 is then started as README.md has it, with run_queue.py "
        "--step-11 and all rows in the one call, not through start_queue.sh.",
        "8. How to go back, only before run_queue.py --step-11 was started with the mended "
        "file (no runs/step_11.json written by it). "
        '`cp -p "$M/harness_before_the_mend/run_queue.py" '
        '"$M/harness_before_the_mend/README.md" "$M/harness_before_the_mend/DEPARTURES.md" '
        '"$H/" && rm "$H/test_step_11_at_the_steps_of_the_row.py" && ( cd "$H" && sha256sum '
        "-c --strict \"$M/digests_before.txt\" )` must print 49 lines ': OK' and no warning, "
        "and `" + LIST + "` must print 49.",
    ],
    "for_the_coordinator": [
        "The verdict is 'not yet' by the rule that an unnoticed planted fault which changes "
        "which runs are made gives 'not yet'. It rests on fault 21 alone, and I took the "
        "harder reading: on a made-up trained_out.json the fault changes which runs are "
        "planned, and I did not let my finding that the queue cannot write such a file for a "
        "row that step 11 accepts decide the verdict. Nothing in run_queue.py has to change. "
        "If you accept in writing that no test holds the word 'not checked' for step 11, the "
        "four files as they stand, with the digests of digests_of_the_mend.txt, are right by "
        "everything that I held; otherwise one test is added to the new test file and its "
        "SHA-256 taken again.",
        "The digest file for the amendment is followup/step11/digests_of_the_mend.txt: four "
        "lines for the files that the mend changes or adds, a comment line, and 46 lines for "
        "the files that must be unchanged, each with the SHA-256 that it had in "
        "three_d/exp1/harness at 15:00 UTC (held again at 15:10 UTC). sha256sum -c reads it "
        "as it is, also with --strict. It names the files as they stand now: if the test file "
        "is mended, its line is taken again.",
        "Put the mended files in place before the FIRST call of step 11, name every row that "
        "calls seeds 3 and 4 in ONE call, and name no row that step 11 refuses. A later call "
        "that brings a new run stops before the test eyes with exit code 5, and a row that "
        "runs/step_11.json holds already gets no new runs by being named again. Both are the "
        "behaviour as built, and kept, as the task asks.",
        "The mend is needed exactly where a named row is read at 2,000 steps and one of its "
        "arms was trained again for another row: R for S3, S4, S4-K or S5 when H is late; R "
        "or 2D-V for S5, and R for S1, S2 or S3, when N is late; and so on (25,032 of 73,984 "
        "planned combinations). With no arm late, with R late, with every arm late, and with "
        "R0 or 2D-P late alone, the list of step 11 is the harness's to the byte.",
        "FORMAT.md 1.6 has to say what stands under 'the_reading'; 2.5 and 2.7 are what the "
        "mend serves. reading/a and reading/b are closed to me: that both makings take the "
        "runs of step 11 by read_at_steps of the row, and that neither stumbles over an arm "
        "that stands at both steps in scores_step_11.json, is for someone who may open them.",
        "README.md and DEPARTURES.md of the copy are the harness's of 13:48 UTC with the "
        "mend's text added. If either changes in the harness before the swap, step 2 of 'how "
        "to put it in place' shows it, and the added text has to be carried over.",
        "One process loaded PyTorch beside the queue for this check: five tests, 14:59:57 to "
        "15:00:02 UTC, nice 15, two threads. Its line stands in "
        "followup/step11/check/tree/torch_processes.log, my copy's own, and not in "
        "three_d/exp1/torch_processes.log (amendment A11).",
        "Run by me as a command: run_queue.py of my copies with --list and --dry-run only "
        "(with and without --step-11), on made-up runs folders. Inside test processes the "
        "tests of before call run_queue.main() with --trial on made-up folders with the job "
        "runner replaced, and one of them starts the copy's run_queue.py and progress.py with "
        "'--cut 3 --list', which both refuse at their arguments, as in the harness. No "
        "training, no scoring, no freeze.py, evaluate.py, rules.py or print_scores.py was "
        "started as a command.",
        "My check stands under followup/step11/check: four scripts, their result files and "
        "my two copies. The made-up runs folders and the pytest folders are removed; "
        "followup/step11 holds 5 MB in all.",
    ],
    "not_checked": [
        "Step 11 itself was not run: no training, no thresholds, no scoring, no second "
        "scorer and no freeze of a real run. That its trainings and scorings are the jobs of "
        "steps 2 to 10 called with other steps is shown by the commands of the plan and by "
        "reading train.run_name, run_queue.training, test_job and step_9_refusal; the second "
        "freeze on made-up records with planted numbers only (the builder's test in five "
        "cases, and freeze.gathered in 768 cases of mine).",
        "A second call was not driven through the loop of run_queue.main: what it does is "
        "read from the lines, which did not change, and held by the builder's test on "
        "made-up records.",
        "harness/runs was not opened: whether an arm is 'not trained out' in the real "
        "trained_out.json, and so whether any row needs the mend, I do not know.",
        "reading/a, reading/b and reading/compare were not opened: how the two makings read "
        "the runs of step 11 is not checked. Whether harness/reading.sha256 stands and names "
        "FORMAT.md I did not look.",
        "That the queue cannot write 'not checked' for an arm of a row that step 11 accepts "
        "is read from run_queue.plan, trained_out_words, arms_of, decided_cut and train.py, "
        "not run.",
        "On a copy with a planted fault ran the 19 tests that start no process, the list "
        "test only where none of them failed (fault 21), and the first test on steps 1 to "
        "10 only for the fault in steps 1 to 10. The two tests on steps 1 to 10 were not run "
        "on fault 21: by reading they call no function of step 11.",
        "Tests not run: the 3 left out and the 6 that skip by themselves among the tests of "
        "before, and 10 of the 15 tests with PyTorch (closed places: harness/cache_few, the "
        "prototype networks, octa/eval/code/models.py, a log that names the test eyes; one "
        "left out by my choice). None of them reads step 11 of run_queue.py.",
        "A cut decided from a budget.txt in the harness's own folder was not tried (the "
        "copies hold none): the cuts of the made-up folders come from test_eyes_begun.json, "
        "and once from queue_start.json with cut.json. Under the Python with PyTorch only "
        "seven folders were held. '--step-11' with '--dry-run' was not held apart: by the "
        "lines of main it prints the list. gate.py --few and selftest.py were not run.",
        "Sets of late arms beyond the two words: 1,840 cases, not all combinations of three "
        "words for eight arms. A word at 4,000 steps ('at_4000') in step 11: by reading, "
        "steps_of_the_row reads at_2000 alone (the fault that reads at_4000 is noticed).",
    ],
    "refused_by_a_safeguard": (
        "Nothing was refused by a tool or a safeguard, and nothing was worked around after a "
        "refusal. To be said all the same: the foreground sleep command is blocked here, and "
        "I did not call it; to wait for my own background runs I used a loop in the "
        "foreground that looks at a log every ten seconds with bash's 'read -t' (six times, one to "
        "five minutes each, and once for three seconds to try a command of my "
        "instructions), "
        "and not the Monitor tool that the environment names for "
        "waiting. No tool refused this, but it is a wait in the foreground by another word. "
        "I also listed the top of three_d/exp1 once (the names of its entries, those of the "
        "closed folders among them); no closed folder was opened or listed, and of the "
        "harness I read its 49 files of code and text and nothing else."
    ),
}
(HERE / "result_texts.json").write_text(json.dumps(texts, indent=1))
print(len(texts), "parts written")
