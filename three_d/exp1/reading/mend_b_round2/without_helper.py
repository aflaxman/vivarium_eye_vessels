"""Run a copy of ``reading/b/read.py`` from a place from which the helper is not found.

    without_helper.py

The case ``all_pass`` is made anew, and a copy of the making is put as deep below a
scratch folder as the making lies below ``three_d/exp1``, so that it looks for the helper
where none is. It is run as a making is called. ``without_helper.json`` says how it ended
and whether a file of ``--out`` stands. The scratch folder is removed.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
READING = HERE.parent
WORK = HERE / "work_without"
PYTHON = "/opt/vev/bin/python"
CASE = "all_pass"


def main() -> int:
    shutil.rmtree(WORK, ignore_errors=True)
    runs, out = WORK / "runs", WORK / "out.json"
    subprocess.run(
        [PYTHON, "-B", str(READING / "records" / "make_records.py"), CASE, str(runs)],
        check=True,
        capture_output=True,
    )
    making = WORK / "reading" / "b" / "read.py"
    making.parent.mkdir(parents=True)
    shutil.copy(READING / "b" / "read.py", making)
    env = dict(os.environ, OMP_NUM_THREADS="2", MKL_NUM_THREADS="2")
    done = subprocess.run(
        [PYTHON, "-B", str(making), "--runs", str(runs), "--out", str(out)],
        cwd=making.parent,
        env=env,
        capture_output=True,
        text=True,
        timeout=600,
    )
    found: dict[str, Any] = {
        "case": CASE,
        "sha256_of_the_making": hashlib.sha256(making.read_bytes()).hexdigest(),
        "exit_code": done.returncode,
        "a_file_of_out_stands": out.exists(),
        "first_line_printed": (done.stderr.strip().split("\n") or [""])[0],
        "last_line_printed": (done.stderr.strip().split("\n") or [""])[-1].replace(
            str(WORK), "<the scratch folder>"
        ),
        "files_beside_the_runs_and_the_copy": sorted(
            p.name for p in WORK.iterdir() if p.name not in ("runs", "reading")
        ),
    }
    shutil.rmtree(WORK)
    (HERE / "without_helper.json").write_text(json.dumps(found, indent=1) + "\n")
    print(json.dumps(found, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
