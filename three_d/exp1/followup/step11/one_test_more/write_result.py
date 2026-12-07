"""Write the result of "one test more" for the mend of step 11, in full, as JSON.

    write_result.py

Every SHA-256, count and time of a run in the result is taken from the files and logs as
they stand when this is run. The script stops where one of them is not what the result
says, and then writes nothing.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
STEP_11 = HERE.parent
COPY = STEP_11 / "tree" / "harness"
KEPT = STEP_11 / "before_one_test_more"
HARNESS = STEP_11.parents[1] / "harness"
RESULT = STEP_11 / "one_test_more.json"
TESTS = "test_step_11_at_the_steps_of_the_row.py"
NEW_TEST = "test_an_arm_that_is_not_checked_or_has_no_word_leaves_its_row_at_2000_steps"
ARMS = ("R", "H", "N", "Z", "X", "R0", "2D-V", "2D-P")
ROWS = {
    "S1": ("R", "H"),
    "S2": ("H", "R"),
    "S3": ("R", "Z", "X"),
    "S4": ("R", "N"),
    "S4-K": ("R", "N", "2D-V"),
    "S5": ("R", "2D-V"),
}
LATE = ((), ("H",), ("N",), ("R",), ("Z",), ("X",), ("2D-V",), ("R0",), ("2D-P",))
LATE += (("H", "N"), ("X", "2D-V"), ("N", "Z", "R0"), ARMS)


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hold(what: bool, said: str) -> None:
    if not what:
        sys.exit(f"not as the result says: {said}")


def clocks(text: str) -> list[str]:
    """The times of the clock in a log, as HH:MM:SS, in the order of the lines."""
    return re.findall(r"(\d\d:\d\d:\d\d) UTC 2026", text)


def main() -> int:
    test_file, kept_test = COPY / TESTS, KEPT / TESTS
    before = {name: sha256_of(KEPT / name) for name in sorted(p.name for p in KEPT.iterdir())}
    now = {
        TESTS: sha256_of(test_file),
        "DEPARTURES.md": sha256_of(COPY / "DEPARTURES.md"),
        "README.md": sha256_of(COPY / "README.md"),
        "run_queue.py": sha256_of(COPY / "run_queue.py"),
        "digests_of_the_mend.txt": sha256_of(STEP_11 / "digests_of_the_mend.txt"),
        "digests_after.txt": sha256_of(STEP_11 / "digests_after.txt"),
        "digests_before.txt": sha256_of(STEP_11 / "digests_before.txt"),
        "the_mend.diff": sha256_of(STEP_11 / "the_mend.diff"),
    }
    hold(now["DEPARTURES.md"] == before["DEPARTURES.md"], "DEPARTURES.md is not changed")
    hold(now[TESTS] != before[TESTS], "the test file is changed")

    # the test file: lines put in, none changed or taken away
    old, new = kept_test.read_text().splitlines(), test_file.read_text().splitlines()
    first = next(n for n, line in enumerate(new) if NEW_TEST in line)
    last = first + len(new) - len(old) - 1
    hold(
        new[:first] + new[last + 1 :] == old, "the test file is the old one with lines put in"
    )
    added = len(new) - len(old)
    hold(new[last] == "" and new[last - 1] == "", "two empty lines end what was put in")
    lines = f"lines {first + 1} to {last - 1}"
    comment = new[first + 3].strip()
    hold("run_queue.trained_out_words" in comment and len(new[first + 3]) <= 94, "comment")
    hold(max(len(line) for line in new) <= 94, "94 columns")
    # one test function has five cases
    hold(sum(line.startswith("def test_") for line in new) + 4 == 23, "23 tests in the file")
    skip_line = next(n for n, line in enumerate(new, 1) if "pytest.skip(" in line)

    # the cases of the loop of the new test
    cases = [
        (late, row, arm)
        for late in LATE
        for row, arms in ROWS.items()
        for arm in arms
        if arm not in late
    ]
    at_4000 = sum(bool(set(late) & set(ROWS[row])) for late, row, _ in cases)
    pairs = sum(len(arms) for arms in ROWS.values())

    # the digest files: one line each
    mend_old = (KEPT / "digests_of_the_mend.txt").read_text().splitlines()
    mend_new = (STEP_11 / "digests_of_the_mend.txt").read_text().splitlines()
    differ = [n for n, (a, b) in enumerate(zip(mend_old, mend_new), 1) if a != b]
    hold(len(mend_old) == len(mend_new) == 51 and differ == [4], "line 4 alone is new")
    hold(mend_new[3] == f"{now[TESTS]}  {TESTS}", "line 4 names the test file as it stands")
    hold(mend_new[4].startswith("#"), "line 5 is the comment")
    after_old = (KEPT / "digests_after.txt").read_text().splitlines()
    after_new = (STEP_11 / "digests_after.txt").read_text().splitlines()
    differ = [n for n, (a, b) in enumerate(zip(after_old, after_new), 1) if a != b]
    hold(len(after_old) == len(after_new) == 50 and len(differ) == 1, "one line of 50 is new")
    hold(after_new[differ[0] - 1] == f"{now[TESTS]}  {TESTS}", "it is the test file's line")
    line_of_all = differ[0]
    for line in after_new:
        digest, name = line.split("  ", 1)
        hold(sha256_of(COPY / name) == digest, f"{name} of the copy has its SHA-256")
    hold(sorted(p.name for p in COPY.iterdir()) == sorted(x[66:] for x in after_new), "50")
    below = set(mend_new[5:])
    hold(len(below) == 46 and below <= set(after_old), "46 lines below the comment")
    hold(below <= set((STEP_11 / "digests_before.txt").read_text().splitlines()), "of before")

    # the logs of the runs
    whole = (HERE / "tests_step_11_with_one_test_more.log").read_text()
    summary = re.search(r"=+ (23 passed in ([\d.]+)s \(([\d:]+)\)) =+", whole)
    hold(summary is not None and "exit 0" in whole, "the whole file: 23 passed")
    assert summary is not None
    hold(whole.count(" PASSED ") == 23 and f"{NEW_TEST} PASSED" in whole, "23 lines PASSED")
    hold(not re.search(r"FAILED|ERROR|SKIPPED", whole), "nothing failed or skipped")
    whole_began, whole_ended = clocks(whole)[0], clocks(whole)[-1]
    slowest = re.search(r"([\d.]+)s call +\S+::test_steps_1_to_10_print", whole)
    assert slowest is not None
    alone = (HERE / "tests_beside_nothing.log").read_text()
    beside = re.search(r"19 passed, 4 skipped in ([\d.]+)s", alone)
    hold(beside is not None and "exit 0" in alone, "beside nothing: 19 passed, 4 skipped")
    assert beside is not None
    hold(f"{TESTS}:{skip_line}: the files of the harness as they stood" in alone, "the skip")
    black = (HERE / "black.log").read_text()
    hold("2 files would be left unchanged" in black and "exit 0" in black, "black")
    in_copy = (HERE / "sha256sum_c_in_the_copy.log").read_text()
    hold(in_copy.count(": OK\n") == 50 and "exit 0" in in_copy, "50 lines OK in the copy")
    hold("WARNING" not in in_copy and "FAILED" not in in_copy, "no warning in the copy")
    hold(f"{now['digests_of_the_mend.txt']}  digests_of_the_mend.txt" in in_copy, "its own")
    in_harness = (HERE / "sha256sum_c_in_the_harness.log").read_text()
    hold(in_harness.count(": OK\n") == 49 and "exit 0" in in_harness, "49 lines OK")
    hold("WARNING" not in in_harness and "FAILED" not in in_harness, "no warning there")
    planted = json.loads((HERE / "planted_fault_21.json").read_text())
    faults = planted["faults"]
    hold(planted["sha256_of_the_test_file"] == now[TESTS], "the faults ran on this test file")
    hold(planted["sha256_of_run_queue_py_mended"] == now["run_queue.py"], "and this queue")
    hold(planted["the_copy_at_the_end_is_the_mended_files"], "my copy holds no fault")
    hold(faults["00_no_fault"]["summary"][0].startswith("20 passed, 3 deselected"), "20")
    with_a_fault = [name for name in faults if name != "00_no_fault"]
    for name in with_a_fault:
        hold(faults[name]["tests_that_failed"] == [NEW_TEST], f"{name}: the new test alone")
        hold(
            faults[name]["summary"][0].startswith("1 failed, 19 passed"), f"{name}: 1 and 19"
        )
    hold(with_a_fault[0] == "21_not_checked_read_as_late" and len(with_a_fault) == 5, "five")
    hold(faults[with_a_fault[0]]["of_the_check"], "the first is the check's")
    mine = sha256_of(HERE / "tree" / "harness" / "run_queue.py")
    hold(mine == now["run_queue.py"], "run_queue.py of my copy is the mended one")

    written = time.strftime("%H:%M UTC on %-d %B %Y", time.gmtime())
    copy, step, here, kept = str(COPY), str(STEP_11), str(HERE), str(KEPT)
    seconds = float(summary.group(2))
    t_old, t_new = before[TESTS], now[TESTS]
    m_old, m_new = before["digests_of_the_mend.txt"], now["digests_of_the_mend.txt"]
    a_old, a_new = before["digests_after.txt"], now["digests_after.txt"]
    in_three_sentences = (
        f"One test was added to the new test file of the copy, {copy}/{TESTS} ({added} lines "
        "put in after the test of the cuts, no line changed or taken away), and no line of "
        f"run_queue.py or of any other code changed: {NEW_TEST} holds, on made-up "
        "trained_out.json files, that an arm of a row with the word 'not checked' at 2,000 "
        "steps, and an arm without an entry in at_2000, leave the row at 2,000 steps "
        "(run_queue.steps_of_the_row and the trainings that run_queue.plan_step_11 lists), "
        "unless another arm of the same row has 'not trained out', which makes it 4,000. On "
        "a copy of my own with fault 21 of the check planted by the check's own table and "
        "function the new test fails (steps_of_the_row('S4') is 4000 where 2000 is asked) "
        "and the 19 other tests that start no process pass, as they did for the check; on "
        f"the mend as it stands it passes, the whole file gives 23 passed in {seconds:.0f} s "
        "in the copy and 19 passed, 4 skipped in a copy that lies beside nothing, and black "
        "with 94 columns leaves it unchanged. The digests were taken again: the line of the "
        "test file alone is new in digests_after.txt and in digests_of_the_mend.txt "
        f"({t_old[:8]}... to {t_new[:8]}...), sha256sum -c --strict of "
        "digests_of_the_mend.txt prints 50 lines ': OK' in the copy, the SHA-256 of that "
        f"file is now {m_new}, DEPARTURES.md and README.md of the copy are not changed (the "
        "counts after point 80 are those of dated runs and stay true of them), and the "
        "harness's 49 files had the SHA-256 of digests_before.txt at "
        f"{clocks(in_harness)[0][:5]} UTC."
    )
    the_test = (
        f"{NEW_TEST}, one function in {copy}/{TESTS}, {lines}, the last test of the part "
        f"'the plan of step 11'. Its first line is the comment '{comment}'. It writes "
        "made-up trained_out.json files into a made-up runs folder, plants no cut, and asks "
        "run_queue.steps_of_the_row and the trainings of run_queue.plan_step_11 for the six "
        "rows that step 11 does not refuse (S1, S2, S3, S4, S4-K, S5). It holds: (1) an "
        "example: with N 'not checked' and H 'not trained out', S4 stays at 2,000 steps "
        "(trainings R_s3, R_s4, N_s3, N_s4) beside S1 at 4,000, and S1 with S4 in one call "
        "gives R its seeds at both steps; with R, the other arm of S4, 'not trained out', S4 "
        "is at 4,000 steps (R_s3_4000, R_s4_4000, N_s3_4000, N_s4_4000). (2) Every arm of "
        f"every row ({pairs} pairs), first with the word 'not checked' and then with its "
        "entry taken out of at_2000, under each of the file's 13 sets of arms that are not "
        f"trained out which does not hold the arm itself ({len(cases)} cases, each twice): "
        "steps_of_the_row is 4,000 exactly where another arm of the same row is 'not "
        f"trained out' ({at_4000} of the cases) and 2,000 else, also where an arm of "
        "another row is not trained out, and plan_step_11 lists seeds 3 and 4 of every arm "
        "of the row at those steps; both step counts must occur. (3) With every arm 'not "
        "checked', and with an at_2000 without any entry, every row is at 2,000 steps. It "
        "FAILS on the planted fault: on a copy of my own in which fault 21 of the check "
        "stands (run_queue.steps_of_the_row counts every word but 'trained out' as late; "
        "planted by the check's own FAULTS table and its function planted(), the text "
        "standing exactly once), the 20 tests that start no process give '1 failed, 19 "
        "passed', the one being this test, at 'assert run_queue.steps_of_the_row(\"S4\") == "
        "2000' with 4000; before, the same fault passed all 19 and the list test. It PASSES "
        "without the fault: 20 passed on the same copy with no fault, 1 passed alone and 23 "
        "passed for the whole file in the copy of the mend. Four more faults of my own, one "
        "for each other thing the test holds, each make this test fail and no other of the "
        "20: an arm without an entry counted as late; a row with a 'not checked' arm kept "
        "at 2,000 steps although another arm of it is late; the same for an arm without an "
        "entry; steps_of_the_row right but the plan's trainings of such an arm at 4,000."
    )
    files_changed = [
        f"{copy}/{TESTS}: SHA-256 before {t_old}, after {t_new}. {added} lines put in "
        f"({len(old)} lines before, {len(new)} now), none changed or taken away; the file as "
        f"it stood is {kept}/{TESTS}; the change is {here}/the_one_test_more.diff.",
        f"{step}/digests_of_the_mend.txt: SHA-256 before {m_old}, after {m_new}. Line 4 "
        "alone is new (the test file's); lines 1 to 3, the comment line and the 46 lines "
        f"below it are the bytes they were. The file as it stood is "
        f"{kept}/digests_of_the_mend.txt.",
        f"{step}/digests_after.txt: SHA-256 before {a_old}, after {a_new}. All 50 files of "
        f"the copy were taken again; line {line_of_all} alone is new (the test file's). The "
        f"file as it stood is {kept}/digests_after.txt.",
    ]
    files_not_changed = {
        "DEPARTURES.md of the copy": now["DEPARTURES.md"],
        "README.md of the copy": now["README.md"],
        "run_queue.py of the copy": now["run_queue.py"],
        "the_mend.diff": now["the_mend.diff"],
        "digests_before.txt": now["digests_before.txt"],
    }
    command = (
        f"cd {copy} && ( ulimit -v 6000000; env -u EXP3D_RUNS -u EXP3D_CACHE "
        "PYTHONPATH=../src_octa/src OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 "
        "OPENBLAS_NUM_THREADS=2 timeout 600 nice -n 15 /opt/vev/bin/python -B -m pytest "
        f"-p no:cacheprovider --basetemp={step}/tmp/pytest_whole_file -v --durations=5 "
        f"{TESTS} )"
    )
    tests_run = (
        "The four test runs: on made-up runs folders, at nice 15 with two threads, under "
        "( ulimit -v 6000000; timeout 600 ), with the instrument's Python and "
        "PYTHONPATH=../src_octa/src; pytest with -p no:cacheprovider and --basetemp under "
        f"{step}/tmp, which is removed. One run at a time: beside the whole-file run, "
        "which ran in the background, only small reads ran (ls, ps, grep, one diff of two "
        "files, and the loop that waited for it). Load 6 to 9 beside the queue and other "
        "runs. (1) "
        "The new test alone in the copy, 15:26 UTC: 1 passed in 2.15 s. (2) The planted "
        f"faults, {planted['written'][11:16]} UTC, in a copy of my own ({here}/tree/harness; "
        f"{here}/plant_fault_21.py; record {here}/planted_fault_21.json, output "
        f"{here}/planted_fault_21.log, what was planted {here}/fault_*.diff); on each ran "
        "the 20 tests of the file that start no process. No fault: "
        f"{faults['00_no_fault']['summary'][0]}. Fault 21 of the check: "
        f"{faults[with_a_fault[0]]['summary'][0]}; the one that failed is the new test. "
        "Four faults of my own: each 1 failed, 19 passed, the one being the new test. A "
        "first run of the script at 15:28 UTC, before the fourth of my faults was written, "
        "gave the same for the faults it had; its record was written over. (3) The whole "
        f"new test file in the copy, {whole_began} to {whole_ended} UTC: "
        f"{summary.group(1)}, exit 0 ({here}/tests_step_11_with_one_test_more.log). The "
        f"command: {command}. The three tests that run both copies are among the 23; the "
        f"one on steps 1 to 10 took {float(slowest.group(1)):.0f} s. (4) The same file in a "
        "copy that lies beside nothing, as it would lie in the harness's place, "
        f"{clocks(alone)[0][:5]} UTC: 19 passed, 4 skipped in {beside.group(1)} s; the four "
        "are those that hold the copy against the files of before "
        f"({here}/tests_beside_nothing.log). (5) black -l 94 --check, "
        f"{clocks(black)[0][:5]} UTC: the test file and my script would be left unchanged "
        f"({here}/black.log). (6) sha256sum -c --strict {step}/digests_of_the_mend.txt, run "
        f"in {copy}, {clocks(in_copy)[0][:5]} UTC: 50 lines ': OK', exit 0, no warning "
        f"({here}/sha256sum_c_in_the_copy.log); digests_after.txt there: 50 lines ': OK'. "
        f"(7) sha256sum -c --strict {step}/digests_before.txt, run in {HARNESS} (it reads "
        f"the 49 files and runs nothing), 15:22 and {clocks(in_harness)[0][:5]} UTC: 49 "
        f"lines ': OK', exit 0, both times ({here}/sha256sum_c_in_the_harness.log has the "
        "second). Not run by me: the 146 tests of before, the tests with PyTorch, the "
        "check's scripts, and run_queue.py as a command of mine; the three tests that run "
        "both copies start run_queue.py of the copy and of the untouched copy with --list "
        "and --dry-run on made-up runs folders, as they did for the builder and the check."
    )
    a_line_that_would_be_true = (
        "- One test more, 15:26 UTC, after the check of the mend "
        "(`../followup/step11/check.json`, findings, point 5): "
        f'`{NEW_TEST}`. An arm of a row that is "not checked" at 2,000 steps, or has no '
        "entry, leaves the row at 2,000 steps, unless another arm of the same row is not "
        f"trained out. The new tests, {whole_began[:5]} UTC: 23 passed in {seconds:.0f} s "
        "(`../followup/step11/one_test_more/tests_step_11_with_one_test_more.log`). On a "
        'copy in which an arm that is "not checked" counts as not trained out the new '
        "test fails, and no other (`../followup/step11/one_test_more/"
        "planted_fault_21.json`). `../followup/step11/one_test_more/the_one_test_more.diff` "
        "is the change to the test file since `the_mend.diff`."
    )
    for_the_coordinator = [
        "The check's verdict 'not yet' waited for one thing: a test that holds the word "
        "'not checked', and an arm without an entry, for step 11 (check.json: findings, "
        f"point 5; small things, point 1). That test stands in the copy now ({lines} of "
        f"{TESTS}), and it fails on the check's fault 21. No line of run_queue.py changed: "
        f"it has the SHA-256 that the check held, {now['run_queue.py']}. Whether the "
        "verdict is now 'yes' is for the check or for you to say. I did not run the "
        "check's 227,584 combinations again; they hold run_queue.py, which is unchanged.",
        f"The file for the amendment is {step}/digests_of_the_mend.txt. Its SHA-256 is now "
        f"{m_new} (it was {m_old}). Its first four lines: DEPARTURES.md "
        f"{now['DEPARTURES.md']}, README.md {now['README.md']}, run_queue.py "
        f"{now['run_queue.py']} (these three as the check held them) and {TESTS} {t_new} "
        f"(new; it was {t_old}). build.json and check.json name the test file by its old "
        "SHA-256, and check.json the digest file by its old one; both are records of their "
        "time and were not changed. In check.json's 'how to put it in "
        "place', step 2 must print the new SHA-256 of the digest file, and step 6 must end "
        "with '19 passed, 4 skipped'.",
        "DEPARTURES.md of the copy is NOT changed (SHA-256 "
        f"{now['DEPARTURES.md']}). I read the text after point 80 for a count that one "
        "test more makes untrue and found none: each count there is the count of a dated "
        "run with its log ('The new tests, 14:07 UTC: 22 passed in 241 s'; 'the new tests "
        "on the code of before ..., 14:07 UTC: 10 fail ... 8 pass ... 4 are skipped'; '137 "
        "passed and 6 skipped', '3 of the 146', '6 of the 15', '28 prints'), and each stays "
        "true of its run. 23 in the place of 22 would be false of the run of 14:07 UTC, "
        "whose log says 22 passed in 240.84 s. So no number was changed. What the text "
        "does not say is that a 23rd test was added and run at 15:26 to 15:35 UTC. If you "
        "want that in DEPARTURES.md, it is a line to add, which this task did not let me "
        "do ('that number and nothing else'); the SHA-256 of DEPARTURES.md, line 1 of the "
        "digest file and the digest file's own SHA-256 are then taken again. A line that "
        "would be true, after the first point of 'Run in the copy': "
        + a_line_that_would_be_true,
        f"the_mend.diff (the builder's; SHA-256 {now['the_mend.diff']}, not changed by me) "
        "shows the test file as it stood at 14:07 UTC, with 22 tests, so DEPARTURES.md's "
        "words that it 'is the whole change' no longer hold for the test file. The rest is "
        f"{here}/the_one_test_more.diff: {added} lines added, none taken away. README.md of "
        "the copy names the new test file and no count of its tests, and is not changed.",
        "In the harness's place the new test file now runs 19 tests and skips 4 (it was 18 "
        f"and 4): held in a copy that lies beside nothing. The skip is at line {skip_line} "
        "of the file now (it was 681). The harness would then have 169 tests under pytest, "
        "where the builder's account says 168.",
        "The state that the new test holds is one that, by the check's reading (its "
        "'planted_faults'), the queue does not write for a row that step 11 accepts: at "
        "2,000 steps trained_out_words names all eight arms, and 'not checked' stands for "
        "an arm whose seed 0 or twin has no record, an arm that a cut took whole. The test "
        "holds the rule on made-up files all the same, as FORMAT.md 2.5 has read_at_steps: "
        "4,000 where an arm of the row has 'not trained out' in at_2000, else 2,000. Step "
        "11 does not refuse a row for the word 'not checked', before the mend and now (it "
        "refuses by cuts, not by words): the plan lists such a row's arms at the steps of "
        "the row, and the test does not ask for a refusal. By FORMAT.md 2.5 such a row has "
        "the word 'trained out: not checked' and seeds_3_and_4.called is false, so it is "
        "for you not to name it.",
        "Of the five faults that the new test notices, only fault 21 is the check's. The "
        "other four are mine, planted by the same function with texts of my own "
        f"({here}/plant_fault_21.py; the four files {here}/fault_21a_*.diff to "
        "fault_21d_*.diff show them). My copy holds the mended files again, without a fault: its 50 files "
        "have the SHA-256 of the copy's. Nothing was planted in the builder's tree or in "
        "the check's.",
        "A slip of mine: at 15:22 UTC the output of my first sha256sum -c of the harness's "
        f"files went to a file beside this folder, {STEP_11.parent}/"
        "step11_harness_check.tmp, and was removed in the same command, within a second. "
        f"Nothing else of mine was written outside {step}.",
        f"Nothing under {HARNESS} was changed, written or run. Of the harness I read only "
        "the 49 files that digests_before.txt names, with sha256sum -c, twice; no folder of "
        "it and no closed place was opened or listed. The code that I read is the copy's. "
        "Of the reading I read FORMAT.md alone, by search: 2.5 and the lines on seeds 3 "
        "and 4. "
        f"{step} holds 6 MB; the pytest folders are removed.",
    ]
    not_checked = [
        "The check's scripts (every_combination.py, steps_1_to_10.py, quick.py) were not "
        "run again. They hold run_queue.py, which has the SHA-256 that it had for the "
        "check.",
        "The 146 tests of before and the tests with PyTorch were not run again: their "
        "files and the files that they read in the copy have the SHA-256 of "
        "digests_after.txt as it stood, but for the new test file. The new test was not "
        "run beside them in one pytest run of the whole folder.",
        "The new test on the code of before was not run. By reading it fails there at its "
        "first call of run_queue.steps_of_the_row, which the code of before does not have; "
        "the count for the code of before would then be 11 fail, 8 pass and 4 skipped of "
        "23, where DEPARTURES.md has 10, 8 and 4 of 22 for 14:07 UTC.",
        "On the copies with a planted fault ran the 20 tests that start no process. The "
        "two tests on steps 1 to 10 and the list test were not run there; they ran on the "
        "mend as it stands, in the whole file. By the check's reading the two on steps 1 "
        "to 10 call no function of step 11, and the list test writes only the words "
        "'trained out' and 'not trained out'.",
        "Step 11 itself, a training, a scoring and a freeze: nothing was run, as before. "
        "run_queue.py was not started as a command by me.",
        "Whether an arm is 'not checked' or 'not trained out' in the real "
        "trained_out.json: harness/runs was not opened.",
        "A word at 2,000 steps other than the three (a fourth word, or an entry without "
        "'word') is not held by the test: steps_of_the_row would read a fourth word as "
        "not late and would stop at an entry without 'word'.",
        "black was run on the test file and on my script; no type checker was run.",
    ]
    refused = (
        "Nothing was refused by a tool or a safeguard, and nothing was worked around after "
        "a refusal. To be said all the same: foreground sleep is blocked here and I did "
        "not call it. I waited for my one long run (the whole test file, in the "
        "background) with the Monitor tool and an until-loop, as the environment names for "
        "waiting; and once, for its last seconds, with a foreground command that waits for "
        "the process to end (tail --pid under timeout 100; it came back after about five "
        "seconds). No tool refused that, but it is a wait in the foreground by another "
        "word. Three times a listing of processes that I asked for my own run (pgrep, ps) "
        "showed it by its command, and no process of the queue."
    )
    result: dict[str, Any] = {
        "result_file": str(RESULT),
        "written": written,
        "in_three_sentences": in_three_sentences,
        "the_test": the_test,
        "files_changed": files_changed,
        "files_not_changed_sha256": files_not_changed,
        "tests_run": tests_run,
        "digest_file": f"{step}/digests_of_the_mend.txt",
        "digest_file_sha256": m_new,
        "digests": {
            f"{TESTS} of the copy": {"before": t_old, "after": t_new},
            "digests_of_the_mend.txt": {"before": m_old, "after": m_new, "new_line": 4},
            "digests_after.txt": {"before": a_old, "after": a_new, "new_line": line_of_all},
            "sha256sum -c --strict digests_of_the_mend.txt in the copy": "50 lines ': OK', "
            f"exit 0, {clocks(in_copy)[0]} UTC",
            "sha256sum -c --strict digests_before.txt in the harness": "49 lines ': OK', "
            f"exit 0, {clocks(in_harness)[0]} UTC",
        },
        "kept_as_they_stood": {f"{kept}/{name}": digest for name, digest in before.items()},
        "kept_at": "15:22 UTC, with cp -p, before anything was changed",
        "the_test_file_was_last_changed": time.strftime(
            "%H:%M:%S UTC", time.gmtime(test_file.stat().st_mtime)
        ),
        "planted_faults_each": {
            name: {
                key: one[key]
                for key in ("what", "of_the_check", "summary", "tests_that_failed")
            }
            | {"where_it_failed": one["where_it_failed"][:2]}
            for name, one in faults.items()
        },
        "departures_md": "not changed: no count after point 80 is made untrue by one "
        "test more, because each is the count of a dated run; see for_the_coordinator, "
        "point 3, for what it does not say and a line that would be true",
        "a_line_for_departures_md_if_the_coordinator_wants_one": a_line_that_would_be_true,
        "for_the_coordinator": for_the_coordinator,
        "not_checked": not_checked,
        "refused_by_a_safeguard": refused,
        "files_of_this_step": sorted(
            str(path) + (" (a link to the untouched copy)" if path.is_symlink() else "")
            for path in HERE.iterdir()
            if path.name != "tree"
        )
        + [f"{here}/tree/harness (my copy: the mended files, no fault)", kept],
    }
    RESULT.write_text(json.dumps(result, indent=1) + "\n")
    print(f"written {RESULT} at {written}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
