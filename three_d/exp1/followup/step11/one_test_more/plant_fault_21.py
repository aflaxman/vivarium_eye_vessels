"""Fault 21 of the check of the mend of step 11 (``check/plant_faults.py``: an arm of the
row that is "not checked" counts as not trained out), planted the same way in a copy of
the mended harness, and whether the test that was added to
``test_step_11_at_the_steps_of_the_row.py`` notices it.

    plant_fault_21.py

The planting is the check's own: its table of faults and its function, which copies the
files of the mended copy afresh into ``tree/harness`` beside this script and replaces one
text that must stand there exactly once. Four faults of the same family follow, written
here, one for each other thing that the new test holds. On each copy run the tests of the
file that start no process, the new test among them. At the end the copy holds the mended
files again, without a fault. Every runs folder is made up; nothing is trained or scored.
"""

from __future__ import annotations

import difflib
import hashlib
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
STEP_11 = HERE.parent
MENDED = STEP_11 / "tree" / "harness"
BEFORE = STEP_11 / "tree_as_it_stands" / "harness"
TMP = STEP_11 / "tmp"
# the check's folder gets no file from this script
sys.dont_write_bytecode = True
sys.path.insert(0, str(STEP_11 / "check"))

import plant_faults  # noqa: E402

TESTS = plant_faults.TESTS
NEW_TEST = "test_an_arm_that_is_not_checked_or_has_no_word_leaves_its_row_at_2000_steps"
START_PROCESSES = (*plant_faults.ON_STEPS_1_TO_10, plant_faults.THE_LIST)
NO_FAULT = "00_no_fault"
OF_THE_CHECK = "21_not_checked_read_as_late"
THE_RULE = (
    '    late = {name for name, found in words.items() if found["word"] == "not trained out"}\n'
    "    return TWIN if late & set(places.READINGS[reading]) else STEPS\n"
)
LATE, LAST = THE_RULE.splitlines(keepends=True)
ROW = "set(places.READINGS[reading])"
NOT_CHECKED = "{name for name in words if words[name]['word'] == 'not checked'}"
THE_RUNS = "    return [\n        (arm, seed, steps)\n        for arm in arms\n"
THE_RUNS_OF_AN_ARM_WITHOUT_A_WORD_AT_4000 = (
    '    path = places.runs_root() / "trained_out.json"\n'
    '    words = (json.loads(path.read_text()) if path.exists() else {}).get("at_2000", {})\n'
    "    known = {name for name in words if words[name]['word'] != 'not checked'}\n"
    "    return [\n"
    "        (arm, seed, steps if arm in known or not words else TWIN)\n"
    "        for arm in arms\n"
)
# name: (what it is, the text of run_queue.py that is replaced, what stands there then)
MORE: dict[str, tuple[str, str, str]] = {
    "21a_no_entry_read_as_late": (
        "an arm of the row without an entry, in a file that has entries, counts as not "
        "trained out",
        THE_RULE,
        LATE + f"    late |= {ROW} - set(words) if words else set()\n" + LAST,
    ),
    "21b_not_checked_keeps_2000_steps": (
        "a row with an arm that is 'not checked' is read at 2,000 steps also where another "
        "arm of it is not trained out",
        THE_RULE,
        LATE + f"    if {NOT_CHECKED} & {ROW}:\n        return STEPS\n" + LAST,
    ),
    "21c_no_entry_keeps_2000_steps": (
        "a row with an arm without an entry, in a file that has entries, is read at 2,000 "
        "steps also where another arm of it is not trained out",
        THE_RULE,
        LATE + f"    if words and {ROW} - set(words):\n        return STEPS\n" + LAST,
    ),
    "21d_the_plan_alone": (
        "steps_of_the_row is right, but the plan lists the seeds of an arm that is 'not "
        "checked' or has no entry, in a file that has entries, at 4,000 steps",
        THE_RUNS,
        THE_RUNS_OF_AN_ARM_WITHOUT_A_WORD_AT_4000,
    ),
}


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def planted(tree: Path, name: str) -> tuple[str, str | None]:
    """Copy the mended files afresh and plant one fault, as the check does. Returns what
    the fault is, and why it could not be planted or None."""
    if name in MORE:
        what, old, new = MORE[name]
        plant_faults.FAULTS[name] = (what, True, "run_queue.py", [(old, new)])
    what = "no fault" if name == NO_FAULT else plant_faults.FAULTS[name][0]
    return what, plant_faults.planted(MENDED, tree, name)


def main() -> int:
    tree = HERE / "tree"
    harness = tree / "harness"
    harness.mkdir(parents=True, exist_ok=True)
    for link in ("protocol", "volumes", "truth", "src_octa"):
        if not (tree / link).is_symlink():
            (tree / link).symlink_to((MENDED.parent / link).resolve())
    if not (HERE / "tree_as_it_stands").is_symlink():
        (HERE / "tree_as_it_stands").symlink_to(BEFORE.parent)
    shutil.copy2(STEP_11 / "digests_before.txt", HERE / "digests_before.txt")
    env = dict(os.environ, PYTHONPATH=str(tree / "src_octa" / "src"))
    env.update(OMP_NUM_THREADS="2", MKL_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2")
    env.pop("EXP3D_RUNS", None)
    env.pop("EXP3D_CACHE", None)
    pytest = [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rf"]
    pytest += ["--tb=short", f"--basetemp={TMP / 'pytest_planted'}", TESTS]
    pytest += [f"--deselect={TESTS}::{test}" for test in START_PROCESSES]
    found: dict[str, Any] = {
        "written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "the_new_test": NEW_TEST,
        "tests_run_on_each_copy": "the tests of the file that start no process: all but "
        + ", ".join(START_PROCESSES),
        "sha256_of_the_test_file": sha256_of(MENDED / TESTS),
        "sha256_of_run_queue_py_mended": sha256_of(MENDED / "run_queue.py"),
        "faults": {},
    }
    log = []
    for name in [NO_FAULT, OF_THE_CHECK, *MORE]:
        began = time.time()
        what, why = planted(tree, name)
        if why:
            found["faults"][name] = {"what": what, "not_planted": why}
            print(f"{name}: NOT PLANTED: {why}", flush=True)
            continue
        if name != NO_FAULT:
            change = difflib.unified_diff(
                (MENDED / "run_queue.py").read_text().splitlines(keepends=True),
                (harness / "run_queue.py").read_text().splitlines(keepends=True),
                "tree/harness/run_queue.py",
                f"one_test_more/tree/harness/run_queue.py with fault {name}",
            )
            (HERE / f"fault_{name}.diff").write_text("".join(change))
        code, said = plant_faults.run(pytest, harness, env)
        failed = sorted(set(re.findall(r"^FAILED \S+::(\S+)", said, flags=re.MULTILINE)))
        summary = [
            line.strip("= ")
            for line in said.splitlines()
            if re.search(r"\d+ (passed|failed)", line)
        ]
        found["faults"][name] = {
            "what": what,
            "of_the_check": name == OF_THE_CHECK,
            "sha256_of_run_queue_py_there": sha256_of(harness / "run_queue.py"),
            "pytest_exit_code": code,
            "tests_that_failed": failed,
            "the_new_test_failed": NEW_TEST in failed,
            "no_other_test_failed": failed in ([], [NEW_TEST]),
            "where_it_failed": [line for line in said.splitlines() if line.startswith("E ")][
                :4
            ],
            "summary": summary or [said[-300:]],
            "seconds": round(time.time() - began, 1),
        }
        log.append(f"===== {name}: {what}\n{said}\n")
        print(f"{name}: failed {failed}; {summary}", flush=True)
    # the copy is left as the mended files are, without a fault
    planted(tree, NO_FAULT)
    names = sorted(path.name for path in MENDED.iterdir())
    same = names == sorted(path.name for path in harness.iterdir()) and all(
        sha256_of(MENDED / name) == sha256_of(harness / name) for name in names
    )
    found["the_copy_at_the_end_is_the_mended_files"] = same
    (HERE / "planted_fault_21.log").write_text("".join(log))
    (HERE / "planted_fault_21.json").write_text(json.dumps(found, indent=1))
    shutil.rmtree(TMP / "pytest_planted", ignore_errors=True)
    noticed = [one.get("the_new_test_failed") for one in found["faults"].values()]
    return 0 if noticed == [False] + [True] * len([OF_THE_CHECK, *MORE]) and same else 1


if __name__ == "__main__":
    sys.exit(main())
