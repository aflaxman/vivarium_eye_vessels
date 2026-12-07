"""The candidate test on the words at 4,000 steps, tried on a copy of the mended files
without a fault and with each of two faults of mine that read ``at_4000``.

    try_the_candidate.py --mended COPY --work DIR --out FILE

The faults are planted by the first check's own function, from the table of
``my_faults.py``. Every runs folder is made up; nothing is trained or scored.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

import my_faults
import plant_faults

HERE = Path(__file__).resolve().parent
CANDIDATE = "test_the_words_at_4000_steps.py"
NAMES = (
    "00_no_fault",
    "m2_not_checked_read_from_at_4000",
    "m2x_an_entry_at_4000_read_as_late",
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--mended", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    mended, work = args.mended.resolve(), args.work.resolve()
    tree = work / "tree"
    plant_faults.FAULTS.update(my_faults.MINE)
    env = dict(os.environ, PYTHONPATH=str(tree / "src_octa" / "src"))
    env.update(OMP_NUM_THREADS="2", MKL_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2")
    env.pop("EXP3D_RUNS", None)
    found = {}
    for name in NAMES:
        why = plant_faults.planted(mended, tree, name)
        assert why is None, why
        shutil.copy2(HERE / "candidate" / CANDIDATE, tree / "harness" / CANDIDATE)
        pytest = [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rf"]
        pytest += [f"--basetemp={work / 'pytest'}", CANDIDATE]
        code, said = plant_faults.run(pytest, tree / "harness", env)
        (tree / "harness" / CANDIDATE).unlink()
        found[name] = {
            "pytest_exit_code": code,
            "summary": [
                line.strip("= ")
                for line in said.splitlines()
                if re.search(r"\d+ (passed|failed)", line)
            ],
            "where": [line for line in said.splitlines() if line.startswith("E  ")][:4],
        }
        print(name, found[name]["summary"], flush=True)
    shutil.rmtree(work / "pytest", ignore_errors=True)
    args.out.write_text(json.dumps(found, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
