"""Write the result of the third check of the mend of step 11 (experiment 3D-1) in full to
``followup/step11/check_third.json``, from the records of the runs in this folder and from
the files as they stand when it is called.

    write_result.py

It reads the copy and the harness's 49 files to take their SHA-256, and runs nothing.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
STEP_11 = HERE.parent
EXP = STEP_11.parent.parent
RESULT = STEP_11 / "check_third.json"
COPY = STEP_11 / "tree" / "harness"
DIGESTS = STEP_11 / "digests_of_the_mend.txt"
NEW = "test_the_words_at_4000_steps_change_no_step_of_a_row"
FIRST = "test_an_arm_that_is_not_checked_or_has_no_word_leaves_its_row_at_2000_steps"
POSITIVE = "the mended files may be put in the harness's place when a row needs them"
T1 = "t1_a_loss_at_8000_under_at_4000_read_as_late"
T2 = "t2_no_entry_at_2000_read_from_at_4000"
T3 = "t3_a_row_all_of_whose_arms_were_trained_again"
T4 = "t4_not_trained_out_at_4000_read_at_8000"
T5 = "t5_the_lower_steps_of_two_rows_dropped_where_at_4000_stands"
# what the command of step 6 said where the folder above its --basetemp did not stand
NO_TMP = (
    "'24 errors in 1.26s', exit 1: FileNotFoundError at the setup of every test, 17:02 "
    "UTC; check_third/step_6_where_the_folder_above_does_not_stand.log"
)


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name: str) -> str:
    return (HERE / name).read_text()


def loaded(name: str) -> dict[str, Any]:
    return json.loads(read(name))


def line_with(name: str, pattern: str) -> str:
    """The last line of a log that holds the pattern, without the signs about it."""
    lines = [line for line in read(name).splitlines() if re.search(pattern, line)]
    return lines[-1].strip("= ") if lines else "NOT FOUND"


def clock(name: str, which: int) -> str:
    """The time of the first (0) or last (-1) line of a log that names a time, HH:MM:SS."""
    return re.findall(r"\d\d:\d\d:\d\d(?= UTC)", read(name))[which]


def checked(directory: Path, digests: Path) -> tuple[int, int, int]:
    """sha256sum -c --strict in a directory: its exit code and its lines OK and not OK."""
    done = subprocess.run(
        ["sha256sum", "-c", "--strict", str(digests)],
        cwd=directory,
        capture_output=True,
        text=True,
    )
    lines = done.stdout.splitlines()
    fine = sum(line.endswith(": OK") for line in lines)
    return done.returncode, fine, len(lines) - fine + len(done.stderr.splitlines())


def noticed_by(tests: list[str]) -> str:
    names = {FIRST: "the test added at 15:26 UTC", NEW: "the new test"}
    if not tests:
        return "no test"
    known = [names[test] for test in tests if test in names]
    others = [test for test in tests if test not in names]
    return ", ".join(known + others)


def main() -> int:
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    first = loaded("planted_faults_third.json")["faults"]
    later = loaded("planted_by_the_diffs.json")
    faults = later["faults"]
    queue = loaded("as_the_queue_writes_it.json")
    counts = queue["counts"]
    faulty = {
        name: loaded(f"as_the_queue_writes_it_with_fault_{name.split('_')[0]}.json")["counts"]
        for name in ("m2", "m2x", T1, T2, T5)
    }
    four = DIGESTS.read_text().splitlines()[:4]
    own = sha256_of(DIGESTS)
    in_copy = checked(COPY, DIGESTS)
    in_harness = checked(EXP / "harness", STEP_11 / "digests_before.txt")
    whole = line_with("tests_whole_file.log", r"\d+ passed")
    beside = line_with("tests_beside_nothing.log", r"\d+ passed")
    skipped = line_with("tests_beside_nothing.log", r"^SKIPPED")
    black = line_with("black.log", r"unchanged|reformatted")
    seconds = re.search(r"in ([\d.]+)s", whole)
    unnoticed = sorted(
        name
        for name, one in first.items()
        if name != "00_no_fault" and not one["tests_that_failed"]
    )
    with_the_new_test = sorted(
        name.split("_")[0] for name, one in first.items() if NEW in one["tests_that_failed"]
    )
    tests = sorted({test for one in first.values() for test in one["tests_that_failed"]})
    letter = {test: "abcdefghijklmnopqrstuvwxyz"[number] for number, test in enumerate(tests)}
    by_letter = "; ".join(
        f"{name.split('_')[0]}: {' '.join(letter[test] for test in one['tests_that_failed'])}"
        for name, one in sorted(first.items())
        if name != "00_no_fault"
    )
    letters = "; ".join(
        f"{sign} = {test.removeprefix('test_')}" for test, sign in letter.items()
    )
    of_23 = {
        name: {
            "what": one["what"],
            "tests_that_failed": one["tests_that_failed"],
            "summary": one["summary"],
            "quick": one["quick"],
        }
        for name, one in sorted(first.items())
    }
    each = {
        name: {
            "what": one["what"],
            "planted_from": one["planted_from"],
            "line_for_line_what_its_diff_file_has": one[
                "line_for_line_what_its_diff_file_has"
            ],
            "files_that_differ_from_the_mended_copy": one[
                "files_that_differ_from_the_mended_copy"
            ],
            "tests_run": one["tests_run"],
            "summary": one["summary"],
            "tests_that_failed": one["tests_that_failed"],
            "noticed_by": noticed_by(one["tests_that_failed"]),
            "where": one["where"],
        }
        for name, one in faults.items()
    }
    positive = (
        NEW in faults["m2_not_checked_read_from_at_4000"]["tests_that_failed"]
        and NEW in faults["m2x_an_entry_at_4000_read_as_late"]["tests_that_failed"]
        and in_copy == (0, 50, 0)
        and not unnoticed
        and counts["differ"] == 0
    )
    lumen = "c12a3edc30f8f0ab25f58c94da68479bc340f8ff5a94e057d0b132e382967062"
    assert own == lumen, own
    assert not unnoticed, unnoticed
    assert in_harness == (0, 49, 0), in_harness
    assert whole.startswith("24 passed") and beside.startswith("20 passed, 4 skipped")
    assert faulty["m2"]["differ"] == 0 and faulty[T2]["differ"] == 0
    assert all(faulty[name]["differ"] > 0 for name in ("m2x", T1, T5))
    mend_case = "a row at 2,000 steps with an arm that was trained again for another row"
    home = (
        "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b"
    )
    exp = f"{home}/scratchpad/three_d/exp1"
    result: dict[str, Any] = {
        "result_file": str(RESULT),
        "written": now,
        "verdict": POSITIVE if positive else "not yet",
        "in_three_sentences": (
            "What changed since the second check is what was asked and nothing else: the "
            f"test file of the copy gained one test of 36 lines ({NEW}, new lines 459 to "
            "494) and DEPARTURES.md of the copy 29 lines at its end, after the text of "
            "point 80, both by added lines alone, and run_queue.py, README.md and the 46 "
            "other files have the SHA-256 that the second check's digest file had for "
            "them; the 49 files as they stood with the three diffs applied are the copy "
            "byte for byte. m2 and m2x are noticed now, each by the new test and by no "
            "other (planted again from the second check's own diff files, line for line), "
            "as are all 23 faults of the first check, the five of the one test more and "
            "m1, m1x and m3, while m3x is the equivalent that its maker meant; on the mend "
            f"as it stands the whole file gives {whole.split(' (')[0]} in a copy of mine "
            "of the same 50 files and 20 passed, 4 skipped in a copy that lies beside "
            "nothing, black with 94 columns leaves the test file and run_queue.py as they "
            "are, and every sentence of the new paragraph of DEPARTURES.md is true. The "
            "digest file verifies (50 lines ': OK' in the copy; its own SHA-256 "
            f"{own}; the harness's 49 files have the SHA-256 of digests_before.txt); of "
            "five faults of my own around the words at 4,000 steps the new test notices "
            "two and no test notices three, two of which act on files that the queue can "
            "write, but the mend itself has none of them and gives the plan that the texts "
            f"ask on {counts['files_the_queue_wrote']:,} files that the queue's own function "
            f"wrote from made-up losses ({counts['plans']:,} plans, none differs), so by the "
            "rule of this stage the verdict is the positive one and the three are listed "
            "for the amendment."
        ),
        "the_diff_since_the_first_check": (
            "This holds the diff since the SECOND check (16:13 UTC; the files as they then "
            "stood are kept in followup/step11/before_test_at_4000). Two files of the copy "
            "changed, both by added lines alone. test_step_11_at_the_steps_of_the_row.py: "
            "one hunk, @@ -456,6 +456,42 @@, 36 lines added and none changed or taken "
            f"away (921 lines then, 957 now): the one test {NEW} (new lines 459 to 492) "
            "and the two empty lines after it, put in after the test that was added at "
            "15:26 UTC and before the part 'what step 11 refuses stays'; it brought no "
            "import and no helper with it; without its lines 459 to 494 the file is byte "
            "for byte the file kept before (cmp). DEPARTURES.md: one hunk, @@ -1328,3 "
            "+1328,32 @@, 29 lines added at the end and none changed or taken away (1,330 "
            "lines then, 1,359 now): an empty line and one paragraph of 28 lines after the "
            "last line of the text that follows point 80 ('when no process of the harness "
            "runs.'); its first 1,330 lines are byte for byte the file kept before, so "
            "points 66 and 80 stand as they were. The 48 other files, run_queue.py "
            "(42575a98c1e125842a59455c1d8889eccba3d2b0cba9013a123cf536e87ed953) and "
            "README.md (091f49d3aecc3f0cc1ba91d84605331ef8bdc9c6b4c0ca71949bd98d96611ad2) "
            "among them, have the SHA-256 that the second check's digest file has for them "
            "(sha256sum -c --strict of before_test_at_4000/digests_of_the_mend.txt in the "
            "copy: 48 lines ': OK', FAILED for these two files alone). The copy holds the "
            "same 50 names as then, all regular files, and nothing else. The digest file "
            "itself changed in its lines 1 and 4 alone; its 46 lines below the comment are "
            "lines of digests_before.txt. And the three diffs are the whole change: the 49 "
            "files as they stood (each with the SHA-256 of digests_before.txt), patched in "
            "a folder of my own with the_mend.diff, then one_test_more/the_one_test_more."
            "diff, then test_at_4000/the_test_at_4000.diff, are byte for byte the 50 files "
            "of the copy (after the first two: the two files kept in before_test_at_4000). "
            "My diffs: check_third/my_diff_of_the_test_file.diff and my_diff_of_DEPARTURES"
            ".diff."
        ),
        "the_new_test": {
            "name": NEW,
            "where": "lines 459 to 492 of the test file of the copy",
            "holds_a_file_with_an_at_4000_part": (
                "Yes: 39 files in its first part (13 sets of arms that are not trained out "
                "at 2,000 steps, each with every one of the three words under at_4000) "
                "and 4 in its last part. Under at_4000 stand the arms that "
                "run_queue.trained_again gives for the late arms with the queue's own "
                "eight arms, as run_queue.plan hands them to the job of the word at 4,000 "
                "steps and run_job writes them."
            ),
            "holds_the_row_of_an_arm_that_was_trained_again_for_another_row": (
                "Yes, at 2,000 steps: the steps of every row are held against "
                "read_at_steps, which is written in the test file from the format of the "
                "reading (4,000 where an arm of the row itself is not trained out at 2,000 "
                "steps, else 2,000), and the trainings that run_queue.plan_step_11 lists "
                "for the row against the runs that the reading reads; and the test asks "
                "that such a row was among its cases (the set 'seen' must hold (True, "
                "2000))."
            ),
            "holds_every_word_that_can_stand_under_at_4000": (
                "Yes: 'trained out', 'not trained out' and 'not checked', the three words "
                "that run_queue.trained_out_words can give; one word for all arms of the "
                "part at a time, never two different words in one file."
            ),
            "holds_the_row_whose_own_arm_is_late": (
                "Yes, at 4,000 steps, whatever the word at 4,000 steps; the test asks that "
                "such a row was among its cases ((True, 4000))."
            ),
            "read_against_the_mend": (
                "run_queue.steps_of_the_row (lines 396 to 404 of the copy) reads the part "
                "at_2000 alone and of an entry the key 'word' alone: 4,000 where an arm of "
                "the row (places.READINGS) has 'not trained out' there, else 2,000. "
                "run_queue.runs_at_the_steps_of_the_rows (lines 407 to 420) reads no file "
                "itself: seeds 3 and 4 of every arm at the sorted set of the steps of the "
                "rows named that read the arm. Of the copy's code, tests aside, "
                "run_queue.py alone names trained_out.json (a search of its files): plan "
                "(steps 1 to 10: the late arms from at_2000, and whether the part at_4000 "
                "stands), steps_of_the_row, and run_job, which writes it. So what the new "
                "test asks "
                "is what the mend does, and a change that makes a row's steps or plan "
                "depend on the part at_4000 fails it in at least one of its 258 cases, as "
                "m2, m2x, t3 and t4 show."
            ),
            "read_against_what_the_queue_writes": (
                "run_queue.run_job, for a job of the kind 'word': held['at_2000'] = "
                "trained_out_words(2000, 4000, the eight arms) and, by the job that "
                "run_queue.plan lists only where an arm was trained again, held['at_4000'] "
                "= trained_out_words(4000, 8000, the arms trained again that are kept), "
                "with 'line' and 'written'. An entry holds 'word' and, where both runs "
                "have their loss, 'loss_at_...' twice and 'ratio'. The files of the test "
                "differ from that in five ways, none of which makes it ask what the texts "
                "do not ask: (1) an entry holds the word alone, without the losses and the "
                "ratio; (2) one word for all arms under at_4000 at a time; (3) no cut; (4) "
                "where no arm is late it writes an empty part at_4000 and the queue writes "
                "none (its comment says so); (5) the four files of its last part (an arm "
                "'not checked' at 2,000 steps with 'not trained out' under at_4000, no arm "
                "late) cannot be written by the queue: train.py writes the loss on the "
                "fixed windows and 'finished' into one record, so a kept arm has a word at "
                "2,000 steps. The plan is asked for one row at a time."
            ),
            "against_the_candidate": (
                "Read against check_again/second/candidate/test_the_words_at_4000_steps.py"
                ": the same made-up files and the same assertions; three places of words "
                "differ (the first comment, the tuple of the eight arms handed to "
                "trained_again, which is the same eight arms in the same order, and the "
                "last assertion in two lines)."
            ),
        },
        "planted_faults": (
            "All on the copy as it stands, each fault alone in a copy of my own "
            "(check_third/work/tree/harness), the mended files copied afresh every time; "
            "at the end my copy held the 50 mended files again. (1) THE FIRST CHECK'S 23, "
            "by its own script as it is meant to be run (copies of plant_faults.py, "
            "quick.py, every_combination.py and digests_before.txt in my folder, the same "
            "bytes; --mended tree/harness, --before tree_as_it_stands/harness, --work and "
            "--out in my folder; two parts of twelve names, 16:36:32 to 16:43:31 and "
            "16:43:48 to 16:50:36 UTC): with no fault 21 passed, 3 deselected, the list "
            "test passed and quick.py found nothing; all 23 are noticed. Fault 21 "
            "fails two tests now, the test added at "
            "15:26 UTC and the new test; fault 22 (the row's steps read from the word at "
            "4,000 steps) fails 14; fault 23 fails the first test on steps 1 to 10; the "
            f"new test fails on {len(with_the_new_test)} of the 23 "
            f"({', '.join(with_the_new_test)}). Which tests fail for each is in "
            "'the_first_checks_23_each' of the result file. (2) THE FIVE OF THE ONE TEST "
            "MORE, planted with patch from its own diff files (one_test_more/fault_21*."
            "diff): 21: the test added at 15:26 UTC and the new test; 21a, 21b and 21c: "
            "the test added at 15:26 UTC alone; 21d: both. (3) THE SECOND CHECK'S SIX, "
            "from its own diff files (check_again/second/my_fault_*.diff): m1: the test "
            "added at 15:26 UTC; m1x: that test and "
            "test_every_arm_late_and_no_arm_late_are_planned_as_they_were; m2: THE NEW "
            "TEST and no other, at its last part (AssertionError ('N', 'S4'): "
            "steps_of_the_row('S4') is 4000 where 2000 is asked); m2x: THE NEW TEST and no "
            "other, at its first part (AssertionError (('H',), 'trained out', 'S3'): 4000 "
            "where read_at_steps gives 2000); m3: the test added at 15:26 UTC and the new "
            "test; m3x: no test, as its maker meant (it gives the same answer for the "
            "three words that can stand, so no file tells it from the mend). For each of "
            "these eleven, what stood in my copy was line for line what the diff file has, "
            "and run_queue.py alone differed from the mended copy; on each ran the 21 "
            "tests that start no process, and the list test where none of them failed. (4) "
            "FIVE OF MY OWN around the words at 4,000 steps (check_third/my_fault_t*.diff)"
            ": t3 (a row all of whose arms have an entry under at_4000 is read at 4,000 "
            "steps): the new test alone, at (('N',), 'trained out', 'S5'); t4 (a row whose "
            "own arm is not trained out at 4,000 steps either is read at 8,000): the new "
            "test alone, at (('H',), 'not trained out', 'S1'); t1 (an arm whose entry "
            "under at_4000 holds 'loss_at_8000' counts as not trained out: m2x read from "
            "the losses), t2 (the word of an arm without an entry at 2,000 steps read from "
            "at_4000) and t5 (where the part at_4000 stands, of two rows named that read "
            "an arm at different steps only the higher steps are kept): NO TEST. See "
            "for_the_coordinator, points 2 to 5. THE TESTS THAT FAIL FOR EACH OF THE 23, "
            f"by letter: {by_letter}. The letters: {letters}."
        ),
        "the_first_checks_23_each": of_23,
        "planted_from_their_diffs_and_my_own_each": each,
        "the_mend_on_files_that_the_queue_wrote": {
            "what": (
                "check_third/as_the_queue_writes_it.py: made-up records of seed 0 with "
                "made-up losses (the loss of nothing); the two jobs of the kind 'word' "
                "taken from run_queue.plan of my copy and handed to run_queue.run_job, "
                "which starts no process for them: it reads the losses and writes "
                "trained_out.json. At no cut every set of arms that are not trained out at "
                "2,000 steps (256), under each cut 1 to 6 every set of up to two; under "
                "at_4000 no arm, every arm, each arm alone and three random sets not "
                "trained out. Held against the rule written a second time from the texts: "
                "the steps of each of the six rows, and the trainings, thresholds and jobs "
                "on the test eyes of plan_step_11 for each row alone and for four sets of "
                "rows; a row that step 11 refuses under a cut is refused."
            ),
            "counts": counts,
            "by_cut": queue["by_cut"],
            "examples_that_differ": queue["examples_that_differ"],
            "one_file_as_the_queue_wrote_it": queue["one_file_as_the_queue_wrote_it"],
            "the_same_on_a_copy_with_a_fault": {
                "what": (
                    "The same script at no cut with up to two arms not trained out at "
                    "2,000 steps, on my copy with one fault planted: whether the fault "
                    "acts on a file that the queue's own function writes."
                ),
                "m2": faulty["m2"],
                "m2x": faulty["m2x"],
                "t1": faulty[T1],
                "t2": faulty[T2],
                "t5": faulty[T5],
            },
        },
        "the_tests": {
            "how": (
                "Every run on made-up runs folders, at nice 15 with two threads, under ( "
                "ulimit -v 6000000; timeout 600 ), with the instrument's Python "
                "(/opt/vev/bin/python -B) and PYTHONPATH=../src_octa/src; pytest with -p "
                "no:cacheprovider. One run of tests at a time; beside a run in the "
                "background only small reads and writes (date, grep, diff, cmp, patch, "
                "sha256sum, cp of the 50 files, black on my own scripts). Nothing was "
                "trained, nothing was scored, nothing of the harness was run."
            ),
            "the_whole_file": (
                f"{whole}, exit 0, {clock('tests_whole_file.log', 0)} to "
                f"{clock('tests_whole_file.log', -1)} UTC, in a copy of my own of the 50 "
                "files (check_third/as_it_stands_now/tree/harness, each with the SHA-256 "
                "of the digest file, beside a link to tree_as_it_stands and "
                "digests_before.txt), not in followup/step11/tree: "
                "check_third/tests_whole_file.log. The three tests that run both copies "
                "are among the 24; they start run_queue.py of my copy and of the untouched "
                "copy of the files as they stood with --list and --dry-run on made-up runs "
                "folders."
            ),
            "beside_nothing": (
                f"{beside}; '{skipped}'; {clock('tests_beside_nothing.log', 0)} UTC, by "
                "the command of step 6 in a copy of the 50 files that lies beside nothing "
                "(check_third/beside_nothing/tree/harness): "
                "check_third/tests_beside_nothing.log"
            ),
            "black": (
                f"/opt/vev/bin/black -l 94 --check on the test file and on run_queue.py "
                f"(my copy of the same bytes): '{black}', exit 0, "
                f"{clock('black.log', 0)} UTC (check_third/black.log)"
            ),
            "on_each_planted_copy": (
                "the 21 tests of the file that start no process (3 deselected: the two on "
                "steps 1 to 10 and the list of step 11 in both copies); the list test "
                "where none of them failed; for fault 23 the first test on steps 1 to 10 "
                "alone, as plant_faults.py has it"
            ),
        },
        "the_paragraph_of_departures_md": {
            "verdict": "Every sentence of it is true, and nothing in it says how the work "
            "was organised.",
            "each": [
                "'written at 16:27 UTC on 5 December 2026, in the copy': DEPARTURES.md of "
                "the copy has the time 16:27:28 UTC. True.",
                "'Two tests were added ... after the_mend.diff was taken': the_mend.diff "
                "(14:19 UTC) holds the test file of 14:07 UTC (743a6599..., kept in "
                "before_one_test_more), which has neither test. True.",
                "'Each is lines put in at one place: no line that stood there was changed "
                "or taken away, and no line of run_queue.py or of any other code changed': "
                "the two diffs have one hunk each, 53 and 36 added lines and none taken "
                "away; the three digest files kept (14:19, 15:36, 16:27 UTC) differ in the "
                "line of the test file, and the last also in that of DEPARTURES.md. True.",
                f"'The first, added at 15:26 UTC after the check of the mend (check.json): "
                f"{FIRST}': the file kept in before_test_at_4000 has the time 15:26:03 "
                "UTC, check.json 15:15:14 UTC; the name is that of the test in "
                "the_one_test_more.diff. True.",
                '\'An arm of a row that is "not checked" at 2,000 steps, or has no entry '
                "there, leaves the row at 2,000 steps, unless another arm of the same row "
                "is not trained out': that is what the test asks (lines 406 to 456). True.",
                f"'The second, added at 16:22 UTC after the second check "
                f"(check_again.json): {NEW}': the test file has the time 16:22:31 UTC, "
                "check_again.json 16:13:14 UTC. True.",
                "'On made-up files ... that have the part at_4000, which the queue writes "
                "once an arm was trained again, a row is read at the steps that follow "
                "from the words of its own arms at 2,000 steps, whatever word stands at "
                "4,000: a row one of whose arms was trained again for another row stays at "
                "2,000 steps and gets its seeds 3 and 4 there, and a row one of whose own "
                "arms is not trained out at 2,000 steps is at 4,000': that is what the "
                "test asks; 'whatever word' is each of the three words that the queue's "
                "function can give, one for all arms at a time; run_queue.plan lists the "
                "job of the word at 4,000 steps only where an arm was trained again. True.",
                "'The two changes lie in one_test_more/the_one_test_more.diff (53 lines "
                "added) and in test_at_4000/the_test_at_4000.diff (36 lines added, and "
                "this paragraph)': 53 added lines in the first; 65 in the second, 36 of "
                "the test and 29 of the paragraph with the empty line before it. True.",
                "'With these two beside it, the_mend.diff is the whole change': the 49 "
                "files as they stood, patched with the three, are the 50 files of the copy "
                "byte for byte (check_third/by_the_diffs). True.",
                "'23 passed in 234 s (15:31 to 15:35 UTC ...); 23 passed in 202 s (16:06 "
                "to 16:10 UTC, in a second copy of the same 50 files ...); ... 24 passed "
                "in 188 s (16:24 to 16:27 UTC ...)': the three logs have 23 passed in "
                "233.89s (15:31:31 to 15:35:26), 23 passed in 201.95s (16:06:43 to "
                "16:10:06) and 24 passed in 188.13s (16:24:05 to 16:27:14). True.",
                f"'black with 94 columns leaves the file as it is': '{black}'. True.",
                "'The counts above this paragraph are those of their dated runs and stand "
                "as they are': the 22 tests of 14:07 UTC and the other counts above are "
                "given with their times. True.",
                "'digests_after.txt was taken again after each of the two tests': the file "
                "kept at 14:19 UTC, the one of 15:36:06 UTC and the one of 16:27:58 UTC "
                "differ as the two tests ask; the last has the 50 digests of the copy. "
                "True.",
                "The nine paths that it names stand under followup/step11; they are "
                "written from the harness's place (../followup/step11/...), as in the rest "
                "of the part. It has no 'agent', no 'workflow' and no name of a product; "
                "'the check of the mend' and 'the second check' name the two records "
                "after which the tests were added.",
            ],
        },
        "digest_file": str(DIGESTS),
        "digest_file_sha256": own,
        "first_four_lines": four,
        "digests": {
            "taken": now,
            "sha256sum -c --strict digests_of_the_mend.txt in the copy": (
                f"exit {in_copy[0]}, {in_copy[1]} lines ': OK', {in_copy[2]} other lines"
            ),
            "sha256sum -c --strict digests_before.txt in the harness": (
                f"exit {in_harness[0]}, {in_harness[1]} lines ': OK', {in_harness[2]} "
                "other lines; it read the 49 files and ran nothing"
            ),
            "sha256_of_the_four_files_of_the_copy": {
                name: sha256_of(COPY / name)
                for name in (
                    "DEPARTURES.md",
                    "README.md",
                    "run_queue.py",
                    "test_step_11_at_the_steps_of_the_row.py",
                )
            },
        },
        "harness_unchanged": (
            "Yes. sha256sum -c --strict of followup/step11/digests_before.txt in "
            "three_d/exp1/harness printed 49 lines ': OK' and no warning at 16:44 UTC and "
            f"again at {now[11:16]} UTC (exit 0 both times): it read the 49 files and ran "
            "nothing. The harness holds the 49 files that end in .py, .md, .sh or .json "
            "that digests_before.txt names and no other (a listing of those four endings "
            "at its top; its folders were not listed). I wrote, changed and ran nothing "
            "there, and opened none of its closed places."
        ),
        "how_to_put_it_in_place_changes": [
            "Step 0 reads now, whole: '0. Before any command: the amendment names the "
            "SHA-256 of the first four lines of followup/step11/digests_of_the_mend.txt as "
            f"they stand now, after the two tests more ({'; '.join(four)}), and the SHA-256 of that "
            f"file itself, {own}; no score of a test eye has been read by anybody, a row "
            "needs the mend, and every row that calls seeds 3 and 4 will be named in one "
            f"call. Then, in one shell: E={exp}; H=$E/harness; M=$E/followup/step11'. What "
            "changed: lines 1 and 4 (DEPARTURES.md was 8a582967...a32b, the test file "
            "f4ad70c8...f859) and the file's own SHA-256 (it was dab94715...2ecd).",
            'Step 2 reads now, whole: \'2. What to check first of the files. `cd "$H" && '
            'sha256sum -c --strict "$M/digests_before.txt"` must print 49 lines that end '
            "in ': OK' and no warning: the harness is as it stood at 13:48 UTC. `cd "
            '"$M/tree/harness" && sha256sum -c --strict "$M/digests_of_the_mend.txt" '
            "&& sha256sum \"$M/digests_of_the_mend.txt\"` must print 50 lines ': OK' and "
            f"{own}, the SHA-256 of the digest file that the amendment names. If README.md "
            "or DEPARTURES.md of the harness is not OK, stop: the text that the mend added "
            "(the_mend.diff, and for DEPARTURES.md also the paragraph at its end, which is "
            "in test_at_4000/the_test_at_4000.diff) has to be carried over into the file "
            "as it then stands, and its SHA-256 fixed again.' What changed: the SHA-256 "
            "that it must print, and the words in brackets of its last sentence, which "
            "named the_mend.diff alone: since 16:27 UTC DEPARTURES.md of the copy holds a "
            "paragraph that the_mend.diff does not have. An amendment that names "
            "dab94715...2ecd names the files without the test with an at_4000 part and "
            "without the paragraph.",
            "Step 6 reads now, whole: '6. The tests then, on made-up runs folders only. "
            '`mkdir -p "$M/tmp" && cd "$H" && ( ulimit -v 6000000; '
            "PYTHONPATH=../src_octa/src "
            "OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 timeout 600 nice -n 15 "
            "/opt/vev/bin/python -B -m pytest -p no:cacheprovider "
            '--basetemp="$M/tmp/pytest_in_place" -q -rs '
            'test_step_11_at_the_steps_of_the_row.py ); rm -rf "$M/tmp"` must end with '
            "'20 passed, 4 skipped' and name the reason of the four: 'the files of the "
            "harness as they stood are not beside this copy' (so it printed for the third "
            f"check at {clock('tests_beside_nothing.log', 0)[:5]} UTC from a copy that "
            f"lies beside nothing: {skipped.split(': ')[0]}). The 146 tests of before may be run as they "
            "were run at the gate; their files are unchanged by SHA-256.' What changed: 20 "
            'for 19, line 770 for 734 in the reason, and `mkdir -p "$M/tmp" &&` at the '
            "head of the command. The last is no change of this stage: pytest makes the "
            "folder of its --basetemp and not the folder above it, followup/step11/tmp "
            "is removed by every stage at its end, and without it the command as the "
            f"first check wrote it ends with an error before any test ({NO_TMP}).",
        ],
        "steps_that_stand_as_they_are": (
            "Steps 1, 3, 4, 5, 7 and 8 read as they did. Step 5 still asks for 50 lines "
            "': OK' of the digest file, which is now the one of 16:27 UTC, and for 50 "
            "files; step 8 still goes back to the 49 files of digests_before.txt."
        ),
        "for_the_coordinator": [],
        "not_checked": [],
        "refused_by_a_safeguard": "Nothing was refused.",
    }
    mend = counts[mend_case]
    result["for_the_coordinator"] = [
        "The verdict rests on the three things that the rule names. m2 and m2x are "
        "noticed now, each by the new test and by no other of the 21 tests that start no "
        "process (planted from the second check's own diff files; what stood in my copy "
        "was line for line those diffs). Nothing changed since the second check but the "
        "test file (36 added lines, one test) and DEPARTURES.md (29 added lines at its "
        "end); 48 files have the SHA-256 that they had. The digest file verifies in the "
        f"copy with 50 lines ': OK'. The file for the amendment is {DIGESTS}; its SHA-256 "
        f"is {own}; its first four lines: {' | '.join(four)}.",
        "FAULTS OF MY OWN THAT NO TEST NOTICES, for the amendment to accept in writing "
        "(three; none is in the mend). t1: an arm whose entry under at_4000 holds "
        "'loss_at_8000' counts as not trained out. CAN THE QUEUE WRITE THE STATE: YES. It "
        "is the real file as soon as an arm was trained again: run_job writes the two "
        "losses and the ratio beside the word. With H late it reads S4 at 4,000 steps, "
        "the mistake that the mend is for. No test notices it because every entry of "
        "every made-up trained_out.json of the test file holds the word alone, under "
        "at_2000 and under at_4000: so m2x is noticed as the second check wrote it (any "
        "entry under at_4000) and not where it asks for what the queue writes into the "
        f"entry. On files that the queue's own function wrote, t1 changes "
        f"{faulty[T1]['differ']:,} of {faulty[T1]['rows'] + faulty[T1]['plans']:,} steps and "
        f"plans held (m2x: {faulty['m2x']['differ']:,}).",
        "t5: steps_of_the_row is right, but where the file has a part at_4000, of two "
        "rows named that read an arm at different steps only the higher steps are kept "
        "(with H late and S1 and S4 named, R gets R_s3_4000 and R_s4_4000 alone, and S4 "
        "has no R at 2,000 steps). CAN THE QUEUE WRITE THE STATE: YES, a real file with a "
        "part at_4000 and a call that names two such rows. No test notices it because the "
        "new test asks the plan of one row at a time, and the tests that name two rows "
        "write no part at_4000. On files that the queue's own function wrote it changes "
        f"{faulty[T5]['differ']:,} of {faulty[T5]['plans']:,} plans.",
        "t2: the word of an arm that has no entry at 2,000 steps is read from at_4000. "
        "CAN THE QUEUE WRITE THE STATE: NO. run_job writes at_2000 for all eight arms "
        "(the job of the word at 2,000 steps names no arm, so trained_out_words is called "
        "with the eight), and an arm without its records gets 'not checked', not no "
        f"entry. On files that the queue's own function wrote it changes "
        f"{faulty[T2]['differ']} plans, as m2 does ({faulty['m2']['differ']}). And m3x of "
        "the second check stays unnoticed, as its maker meant: it gives the same answer "
        "for the three words that the queue can write, so it is no fault on any file.",
        "WHAT THE TEST FILE THEREFORE DOES NOT HOLD, in one line each, for the same "
        "writing: (a) a made-up trained_out.json in the form that the queue writes, with "
        "the losses and the ratio beside each word and with the key 'written' (its "
        "entries hold the word alone); (b) a plan for two or more rows on "
        "a file with a part at_4000; (c) two different words under at_4000 in one file; "
        "(d) a part at_4000 under a cut (no cut is in force in this run: no budget file "
        "stood when the queue started, COORDINATOR.md). THE MEND ITSELF IS RIGHT IN ALL "
        "FOUR, by reading (steps_of_the_row reads at_2000 alone and of an entry the key "
        "'word' alone; runs_at_the_steps_of_the_rows reads no file) and held: on "
        f"{counts['files_the_queue_wrote']:,} files that run_queue.run_job of my copy "
        f"wrote from made-up records ({counts['files_with_at_4000']:,} with a part "
        f"at_4000, {counts['files_with_two_different_words_at_4000']:,} of them with two "
        "different words there; every set of late arms at no cut, sets of up to two under "
        f"each cut 1 to 6), {counts['rows']:,} steps of a row and "
        f"{counts['plans']:,} plans of one row or of several, none differs from what the "
        f"texts ask; {mend:,} of the rows held are the case that the mend is for (read at "
        "2,000 steps, with an arm that was trained again for another row). So none of "
        "the three shows that the mend does something that the texts do not ask, and by "
        "the rule of this stage the verdict stays the positive one.",
        "Three steps of 'how to put it in place' read otherwise again: step 0 (the four "
        "lines and the file's SHA-256), step 2 (the SHA-256 that it must print) and step "
        "6 ('20 passed, 4 skipped', line 770). TWO THINGS THAT THE ACCOUNT OF THE STAGE "
        "BEFORE DID NOT LIST: (1) the last sentence of step 2 names the_mend.diff as the "
        "text that the mend added to README.md and DEPARTURES.md; since 16:27 UTC "
        "DEPARTURES.md of the copy also has the paragraph, which is in "
        "test_at_4000/the_test_at_4000.diff and not in the_mend.diff. (2) The command of "
        "step 6 fails where followup/step11/tmp does not stand, and every stage removes "
        "that folder at its end: pytest makes the folder of its --basetemp, not the one "
        "above it (read in its code, and seen: the command as the first check wrote it, "
        "in my copy that lies beside nothing, with no folder above the --basetemp, ended "
        f'with {NO_TMP}). Its new words begin with mkdir -p "$M/tmp". The words of all '
        "three steps are under 'how_to_put_it_in_place_changes'.",
        "The new paragraph of DEPARTURES.md: every sentence is true (held one by one "
        "under 'the_paragraph_of_departures_md'), and nothing in it says how the work was "
        "organised. Two readings that I leave to you: 'whatever word stands at 4,000' is "
        "held with one word for all arms at a time; and 'the check of the mend' and 'the "
        "second check' name the two records after which the tests were added. If either "
        "is to read otherwise, line 1 of the digest file and its own SHA-256 change again.",
        "The new test itself, read against the code: it holds the four things asked (a "
        "file with a part at_4000; the row of an arm that was trained again for another "
        "row, at 2,000 steps; each of the three words under at_4000; the row whose own "
        "arm is late, at 4,000), and nothing that the texts do not ask. Its last part, "
        "the only one that notices m2, is a file that the queue cannot write, as the "
        "stage before said; I read the same in train.py (the loss on the fixed windows "
        "and 'finished' go into one record) and held it: on the files that the queue's "
        "own function wrote, m2 changes no plan.",
        "How I ran things, where it is not the letter of the task: (1) plant_faults.py "
        "puts its pytest folders under its --work, which was my folder "
        "(check_third/work/pytest), not under followup/step11/tmp; that is how the script "
        "is meant to be run, and it removed them at its end. My own runs had their "
        "--basetemp under followup/step11/tmp. (2) The whole file ran in a copy of my own "
        "of the same 50 files, not in followup/step11/tree, which I did not touch. (3) "
        "For the files 'as the queue writes them' I called run_queue.run_job of my copy "
        "on its two jobs of the kind 'word', in made-up runs folders: such a job starts "
        "no process, reads made-up losses and writes trained_out.json. run_queue.py as a "
        "command was started only by the tests, with --list and --dry-run. (4) Beside a "
        "run in the background I made small reads and writes, and ran black on my own "
        "scripts; black keeps a cache of its own under /root/.cache/black, which is "
        "outside followup/step11.",
        "followup/step11/tree holds torch_processes.log, a file of 14:05 UTC of the "
        "copy's own and no link; step 4 says that it is not copied. build.json, "
        "check.json, one_test_more.json and check_again.json name the test file, "
        "DEPARTURES.md and the digest file by the SHA-256 of their time.",
        "Outside the mend, read in passing and not held: step 11 refuses S3 from cut 3 on "
        "('arm X was cut'; as built, and 'what step 11 refuses stays'), while FORMAT.md, "
        "2.5 to 2.7, as I read it lets S3 be 'not decided' and call at cuts 3 and 4 with "
        "the arms R and Z (its brackets have 'S3 from cut 5'). No cut is in force in this "
        "run, so the state cannot arise now.",
        "My copies hold no fault: check_third/work/tree/harness, "
        "as_it_stands_now/tree/harness, beside_nothing/tree/harness and "
        "by_the_diffs/harness each have the 50 files with the digests of the digest "
        "file. The made-up runs folders, the pytest folders and followup/step11/tmp are "
        "removed.",
    ]
    result["not_checked"] = [
        "The first check's every_combination.py (227,584 combinations) and its scripts on "
        "steps 1 to 10 were not run again: run_queue.py has the SHA-256 that it had "
        "(42575a98...d953). quick.py, their short form, ran on each of the 23 planted "
        "copies as part of plant_faults.py. The second check's with_a_word_at_4000.py was "
        "not run again; my own script took its place.",
        "The 146 tests of before and the tests with PyTorch were not run: their files "
        "have the SHA-256 of the digest file. The new test file was not run beside them "
        "in one pytest run of the whole folder.",
        "On a copy with a planted fault ran the 21 tests that start no process, and the "
        "list test only where none of them failed. The two tests on steps 1 to 10 ran on "
        "no fault but number 23 (its first alone).",
        "The whole file was not run in followup/step11/tree itself, and not in the "
        "harness's place: the count of step 6 ('20 passed, 4 skipped') is from a copy "
        "that lies beside nothing, which has no cache_few and no runs beside it.",
        "harness/runs was not opened: whether the real trained_out.json has a part "
        "at_4000, which arms are 'not trained out', and whether any row needs the mend, I "
        "do not know. That no cut is in force I have from COORDINATOR.md, not from a "
        "record.",
        "Step 11 itself: nothing was trained, nothing was scored, no freeze of a real "
        "run was made. Its trainings and scorings are the jobs of steps 2 to 10 called "
        "with other steps: shown by the plan and by reading. What a second call does was "
        "not held again: run_queue.py and freeze.py have the SHA-256 that they had for "
        "the first check, whose account stands, and "
        "test_a_second_call_for_further_rows_does_what_it_did passes in my run of the "
        "whole file.",
        "My script on the files that the queue wrote holds every set of late arms at no "
        "cut, and only sets of up to two under a cut; a word 'not checked' under at_4000 "
        "is not among its files (the queue cannot write one for a kept arm); and it "
        "calls the plan with the cut handed over, not through test_eyes_begun.json.",
        "README.md of the copy was not read again; it has the SHA-256 that it had. No "
        "type checker was run. Of FORMAT.md I read the head and 1.4 to 1.7, 2.5 and 2.7, "
        "of the protocol 4.2, 5 and 6, of COORDINATOR.md the lines on the budget; the two "
        "addenda I did not open.",
    ]
    result["files_of_this_check"] = sorted(str(path) for path in HERE.iterdir())
    RESULT.write_text(json.dumps(result, indent=1))
    print(json.dumps({"verdict": result["verdict"], "written": now, "in_copy": in_copy}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
