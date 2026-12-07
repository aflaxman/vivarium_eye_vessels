"""Faults in ``run_queue.py`` of the mended copy of the harness of experiment 3D-1, planted
one at a time in a copy of my own, and which test of the mend notices each.

    plant_by_the_diffs.py --mended COPY --work DIR --tmp DIR --out FILE [NAME ...]

The faults of the earlier stages are planted with ``patch`` from the diff files that those
stages kept (fault 21 and 21a to 21d; m1, m1x, m2, m2x, m3, m3x), and the diff of what
stands there then is held against the file, line for line. Faults of my own, around the
words at 4,000 steps, replace one text that must stand exactly once; what was planted is
kept as a diff beside this script. For each fault the mended files are copied afresh into
``DIR/tree/harness`` (the first check's own function), and the tests of
``test_step_11_at_the_steps_of_the_row.py`` that start no process are run there; where
none of them fails, the test of the list of step 11 in both copies is run as well. At the
end the copy holds the mended files again. Every runs folder is made up; nothing is
trained or scored.
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import plant_faults

HERE = Path(__file__).resolve().parent
STEP_11 = HERE.parent
TESTS = plant_faults.TESTS
START_PROCESSES = (*plant_faults.ON_STEPS_1_TO_10, plant_faults.THE_LIST)
NEW_TEST = "test_the_words_at_4000_steps_change_no_step_of_a_row"
ONE_MORE = STEP_11 / "one_test_more"
SECOND = STEP_11 / "check_again" / "second"
EARLIER: dict[str, Path] = {
    "21_not_checked_read_as_late": ONE_MORE / "fault_21_not_checked_read_as_late.diff",
    "21a_no_entry_read_as_late": ONE_MORE / "fault_21a_no_entry_read_as_late.diff",
    "21b_not_checked_keeps_2000_steps": ONE_MORE
    / "fault_21b_not_checked_keeps_2000_steps.diff",
    "21c_no_entry_keeps_2000_steps": ONE_MORE / "fault_21c_no_entry_keeps_2000_steps.diff",
    "21d_the_plan_alone": ONE_MORE / "fault_21d_the_plan_alone.diff",
    "m1_no_entry_read_as_late": SECOND / "my_fault_m1_no_entry_read_as_late.diff",
    "m1x_no_entry_read_as_late_also_without_a_file": SECOND
    / "my_fault_m1x_no_entry_read_as_late_also_without_a_file.diff",
    "m2_not_checked_read_from_at_4000": SECOND
    / "my_fault_m2_not_checked_read_from_at_4000.diff",
    "m2x_an_entry_at_4000_read_as_late": SECOND
    / "my_fault_m2x_an_entry_at_4000_read_as_late.diff",
    "m3_the_word_by_its_first_letters": SECOND
    / "my_fault_m3_the_word_by_its_first_letters.diff",
    "m3x_the_word_in_any_case": SECOND / "my_fault_m3x_the_word_in_any_case.diff",
}
READ = (
    '    words = (json.loads(path.read_text()) if path.exists() else {}).get("at_2000", {})\n'
)
LATE = '    late = {name for name, found in words.items() if found["word"] == "not trained out"}\n'
BACK = "    return TWIN if late & set(places.READINGS[reading]) else STEPS\n"
HELD = "    held = json.loads(path.read_text()) if path.exists() else {}\n"
AT_2000 = '    words = held.get("at_2000", {})\n'
ROW = "set(places.READINGS[reading])"
THE_RUNS = "    return [\n        (arm, seed, steps)\n        for arm in arms\n"
# name: (what it is, the text of run_queue.py that is replaced, what stands there then)
MINE: dict[str, tuple[str, str, str]] = {
    "t1_a_loss_at_8000_under_at_4000_read_as_late": (
        "an arm whose entry under at_4000 holds a loss at 8,000 steps, which the queue "
        "writes there for an arm that was trained again, counts as not trained out: m2x "
        "read from the losses and not from the entry",
        READ + LATE + BACK,
        HELD
        + AT_2000
        + LATE
        + "    late |= {\n"
        + "        name\n"
        + '        for name, found in held.get("at_4000", {}).items()\n'
        + '        if "loss_at_8000" in found\n'
        + "    }\n"
        + BACK,
    ),
    "t2_no_entry_at_2000_read_from_at_4000": (
        "the word of an arm that has no entry at 2,000 steps is read from at_4000",
        READ + LATE + BACK,
        HELD
        + '    words = {**held.get("at_4000", {}), **held.get("at_2000", {})}\n'
        + LATE
        + BACK,
    ),
    "t3_a_row_all_of_whose_arms_were_trained_again": (
        "a row every arm of which has an entry under at_4000 (all its arms were trained "
        "again) is read at 4,000 steps, also where no arm of it is not trained out",
        READ + LATE + BACK,
        HELD
        + AT_2000
        + LATE
        + f'    if {ROW} <= set(held.get("at_4000", {{}})):\n'
        + "        return TWIN\n"
        + BACK,
    ),
    "t4_not_trained_out_at_4000_read_at_8000": (
        "a row one of whose own arms is not trained out at 2,000 steps and not at 4,000 "
        "steps either is read at 8,000 steps",
        READ + LATE + BACK,
        HELD
        + AT_2000
        + LATE
        + "    still = {\n"
        + "        name\n"
        + '        for name, found in held.get("at_4000", {}).items()\n'
        + '        if found["word"] == "not trained out"\n'
        + "    }\n"
        + f"    if late & still & {ROW}:\n"
        + "        return LONG_TWIN\n"
        + BACK,
    ),
    "t5_the_lower_steps_of_two_rows_dropped_where_at_4000_stands": (
        "steps_of_the_row is right, but where the file has a part at_4000, of two rows "
        "named that read an arm at different steps only the higher steps are kept",
        THE_RUNS + plant_faults.THE_STEPS,
        '    path = places.runs_root() / "trained_out.json"\n'
        + HELD
        + THE_RUNS
        + plant_faults.THE_STEPS.rstrip("\n")
        + '[-int("at_4000" in held) :]\n',
    ),
}


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def the_diff(mended: Path, harness: Path, label: str) -> list[str]:
    """What stands in the copy against the mended file, as the lines of a diff."""
    return list(
        difflib.unified_diff(
            (mended / "run_queue.py").read_text().splitlines(keepends=True),
            (harness / "run_queue.py").read_text().splitlines(keepends=True),
            "tree/harness/run_queue.py",
            label,
        )
    )


def planted(mended: Path, tree: Path, name: str) -> tuple[str, str | None, bool | None]:
    """Copy the mended files afresh and plant one fault. Returns what the fault is, why
    it could not be planted or None, and, for a fault of an earlier stage, whether what
    stands there is line for line what its diff file has."""
    harness = tree / "harness"
    plant_faults.planted(mended, tree, "00_no_fault")
    if name == "00_no_fault":
        return "no fault", None, None
    if name in MINE:
        what, old, new = MINE[name]
        text = (harness / "run_queue.py").read_text()
        if text.count(old) != 1:
            return what, f"{old[:50]!r} stands {text.count(old)} times", None
        (harness / "run_queue.py").write_text(text.replace(old, new))
        lines = the_diff(mended, harness, f"run_queue.py with fault {name}")
        (HERE / f"my_fault_{name}.diff").write_text("".join(lines))
        return what, None, None
    file = EARLIER[name]
    kept = file.read_text().splitlines(keepends=True)
    command = ["patch", "--quiet", "--fuzz=0", "--no-backup-if-mismatch"]
    done = subprocess.run(
        command + [str(harness / "run_queue.py"), str(file)], capture_output=True, text=True
    )
    if done.returncode != 0:
        return str(file), f"patch: exit {done.returncode}: {done.stdout}{done.stderr}", None
    lines = the_diff(mended, harness, "the same fault planted again")
    return kept[1].removeprefix("+++ ").strip(), None, lines[2:] == kept[2:]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--mended", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--tmp", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("names", nargs="*")
    args = parser.parse_args()
    mended, work, tmp = args.mended.resolve(), args.work.resolve(), args.tmp.resolve()
    tree = work / "tree"
    harness = tree / "harness"
    harness.mkdir(parents=True, exist_ok=True)
    for link in ("protocol", "volumes", "truth", "src_octa"):
        if not (tree / link).is_symlink():
            (tree / link).symlink_to((mended.parent / link).resolve())
    if not (work / "tree_as_it_stands").is_symlink():
        (work / "tree_as_it_stands").symlink_to(STEP_11 / "tree_as_it_stands")
    shutil.copy2(HERE / "digests_before.txt", work / "digests_before.txt")
    env = dict(os.environ, PYTHONPATH=str(tree / "src_octa" / "src"))
    env.update(OMP_NUM_THREADS="2", MKL_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2")
    env.pop("EXP3D_RUNS", None)
    env.pop("EXP3D_CACHE", None)
    pytest = [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rf"]
    pytest += ["--tb=short", f"--basetemp={tmp / 'pytest_planted'}"]
    apart = [f"--deselect={TESTS}::{test}" for test in START_PROCESSES]
    found: dict[str, Any] = (
        json.loads(args.out.read_text()) if args.out.exists() else {"faults": {}}
    )
    found["sha256_of_the_test_file"] = sha256_of(mended / TESTS)
    found["sha256_of_run_queue_py_mended"] = sha256_of(mended / "run_queue.py")
    log = args.out.with_suffix(".log")
    for name in args.names or ["00_no_fault", *EARLIER, *MINE]:
        began = time.time()
        what, why, as_kept = planted(mended, tree, name)
        if why:
            found["faults"][name] = {"what": what, "not_planted": why}
            print(f"{name}: NOT PLANTED: {why}", flush=True)
            continue
        differ = sorted(
            path.name
            for path in mended.iterdir()
            if path.is_file() and sha256_of(path) != sha256_of(harness / path.name)
        )
        code, said = plant_faults.run(pytest + [TESTS] + apart, harness, env)
        stages = ["the tests of the file that start no process (3 deselected)"]
        failed = sorted(set(re.findall(r"^FAILED \S+::(\S+)", said, flags=re.MULTILINE)))
        if not failed:
            code, more = plant_faults.run(
                pytest + [f"{TESTS}::{plant_faults.THE_LIST}"], harness, env
            )
            stages.append("the test of the list of step 11 in both copies")
            failed = sorted(set(re.findall(r"^FAILED \S+::(\S+)", more, flags=re.MULTILINE)))
            said += more
        summary = [
            line.strip("= ")
            for line in said.splitlines()
            if re.search(r"\d+ (passed|failed)", line)
        ]
        found["faults"][name] = {
            "what": what,
            "planted_from": str(EARLIER[name]) if name in EARLIER else "this script",
            "line_for_line_what_its_diff_file_has": as_kept,
            "files_that_differ_from_the_mended_copy": differ,
            "sha256_of_run_queue_py_there": sha256_of(harness / "run_queue.py"),
            "tests_run": stages,
            "pytest_exit_code": code,
            "tests_that_failed": failed,
            "noticed_by_a_test_of_the_mend": bool(failed),
            "the_new_test_failed": NEW_TEST in failed,
            "where": [line for line in said.splitlines() if line.startswith("E ")][:6],
            "summary": summary or [said[-300:]],
            "seconds": round(time.time() - began, 1),
        }
        with open(log, "a") as handle:
            handle.write(f"===== {name}: {what}\n{said}\n")
        args.out.write_text(json.dumps(found, indent=1))
        print(f"{name}: failed {failed}; {summary}", flush=True)
    planted(mended, tree, "00_no_fault")
    names = sorted(path.name for path in mended.iterdir() if path.is_file())
    same = names == sorted(path.name for path in harness.iterdir()) and all(
        sha256_of(mended / name) == sha256_of(harness / name) for name in names
    )
    found["the_copy_at_the_end_is_the_mended_files"] = same
    args.out.write_text(json.dumps(found, indent=1))
    shutil.rmtree(tmp / "pytest_planted", ignore_errors=True)
    print(f"the copy holds the mended files again: {same}", flush=True)
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
