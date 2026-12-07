"""The two faults that read the words at 4,000 steps, planted one at a time in a copy of
the mended files, and whether the test with an ``at_4000`` part notices each.

    plant_m2_and_m2x.py --mended COPY --faults DIR --work DIR --out FILE

``DIR`` of ``--faults`` holds the table of the faults (``my_faults.py``), the function that
plants one (``plant_faults.py``) and the diff of each as it was planted there. Both are
read and nothing is written there. For each fault the mended files are copied afresh into
``WORK/tree/harness``, one text is replaced (it must stand there exactly once), the diff
of what was planted is held against the diff that stands in ``DIR``, and the tests of
``test_step_11_at_the_steps_of_the_row.py`` that start no process are run. At the end the
copy holds the mended files again. Every runs folder is made up; nothing is trained or
scored.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path
from typing import Any

NEW_TEST = "test_the_words_at_4000_steps_change_no_step_of_a_row"
NAMES = (
    "00_no_fault",
    "m2_not_checked_read_from_at_4000",
    "m2x_an_entry_at_4000_read_as_late",
)


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--mended", type=Path, required=True)
    parser.add_argument("--faults", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--basetemp", type=Path, required=True)
    args = parser.parse_args()
    mended, faults, work = args.mended.resolve(), args.faults.resolve(), args.work.resolve()
    sys.path.insert(0, str(faults))
    import my_faults
    import plant_faults

    plant_faults.FAULTS.update(my_faults.MINE)
    tree = work / "tree"
    (tree / "harness").mkdir(parents=True, exist_ok=True)
    for link in ("protocol", "volumes", "truth", "src_octa"):
        if not (tree / link).is_symlink():
            (tree / link).symlink_to((mended.parent / link).resolve())
    if not (work / "tree_as_it_stands").is_symlink():
        (work / "tree_as_it_stands").symlink_to(mended.parent.parent / "tree_as_it_stands")
    shutil.copy2(mended.parent.parent / "digests_before.txt", work / "digests_before.txt")
    env = dict(os.environ, PYTHONPATH=str(tree / "src_octa" / "src"))
    env.update(OMP_NUM_THREADS="2", MKL_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2")
    env.update(PYTHONDONTWRITEBYTECODE="1")
    for name in ("EXP3D_RUNS", "EXP3D_CACHE"):
        env.pop(name, None)
    apart = [
        f"--deselect={plant_faults.TESTS}::{test}"
        for test in (*plant_faults.ON_STEPS_1_TO_10, plant_faults.THE_LIST)
    ]
    found: dict[str, Any] = {"began": time.strftime("%H:%M:%S UTC", time.gmtime()), "on": {}}
    log = args.out.with_suffix(".log")
    log.write_text("")
    for name in NAMES:
        why = plant_faults.planted(mended, tree, name)
        assert why is None, why
        same_diff = None
        if name != "00_no_fault":
            planted_here = my_faults.the_diff(mended, name)
            (work.parent / f"planted_{name}.diff").write_text(planted_here)
            same_diff = planted_here == (faults / f"my_fault_{name}.diff").read_text()
        differ = sorted(
            path.name
            for path in mended.iterdir()
            if path.is_file() and sha256_of(path) != sha256_of(tree / "harness" / path.name)
        )
        pytest = [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rf"]
        pytest += [f"--basetemp={args.basetemp}", plant_faults.TESTS] + apart
        code, said = plant_faults.run(pytest, tree / "harness", env)
        with open(log, "a") as handle:
            handle.write(f"===== {name}\n{said}\n(exit {code})\n\n")
        failed = sorted(set(re.findall(r"^FAILED \S+::(\S+)", said, flags=re.MULTILINE)))
        found["on"][name] = {
            "what": (
                plant_faults.FAULTS[name][0] if name in plant_faults.FAULTS else "no fault"
            ),
            "files_that_differ_from_the_mended_copy": differ,
            "planted_as_the_diff_of_the_second_check_has_it": same_diff,
            "tests_run": "the tests of the file that start no process (3 deselected)",
            "pytest_exit_code": code,
            "summary": [
                line.strip("= ")
                for line in said.splitlines()
                if re.search(r"\d+ (passed|failed)", line)
            ],
            "tests_that_failed": failed,
            "the_new_test_failed": any(test.startswith(NEW_TEST) for test in failed),
            "no_other_test_failed": all(test.startswith(NEW_TEST) for test in failed),
            "where": [line for line in said.splitlines() if line.startswith("E  ")][:6],
        }
        print(name, found["on"][name]["summary"], failed, flush=True)
    # the mended files again: no fault stands in the copy at the end
    assert plant_faults.planted(mended, tree, "00_no_fault") is None
    found["the_copy_holds_the_mended_files_again"] = all(
        sha256_of(path) == sha256_of(tree / "harness" / path.name)
        for path in mended.iterdir()
        if path.is_file()
    )
    found["ended"] = time.strftime("%H:%M:%S UTC", time.gmtime())
    shutil.rmtree(args.basetemp, ignore_errors=True)
    args.out.write_text(json.dumps(found, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
