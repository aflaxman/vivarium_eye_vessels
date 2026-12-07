"""Hold the making as it stood before this round against what it gives now.

    compare_before.py

Every case of ``records/cases.json`` that had no output before this round is made anew,
read in memory by the copy of the making in ``before/`` (with the helper at its true
place), and held row by row against ``reading/b/out/<case>.json``. The result goes into
``compare_before.json``: the rows that differ, with their words before and now. The
cases that had an output are held by its bytes in ``run_cases.py``.
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
READING = HERE.parent
RECORDS = READING / "records"
OUT = READING / "b" / "out"
WORK = HERE / "work_before"
PYTHON = "/opt/vev/bin/python"


def loaded(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main() -> int:
    before = loaded("read_before", HERE / "before" / "read.py")
    before.POWER_OF_THE_RULE = READING.parent / "protocol" / "power_of_the_rule.py"
    stood = json.loads((HERE / "outputs_that_stood_before.json").read_text())
    cases = json.loads((RECORDS / "cases.json").read_text())["cases"]
    found: dict[str, Any] = {}
    for name in [case for case in cases if case not in stood]:
        runs = WORK / name
        shutil.rmtree(runs, ignore_errors=True)
        subprocess.run(
            [PYTHON, "-B", str(RECORDS / "make_records.py"), name, str(runs)],
            check=True,
            capture_output=True,
        )
        old = json.loads(
            json.dumps(before.reading_of(before.Records.of(runs)), allow_nan=False)
        )
        now = json.loads((OUT / f"{name}.json").read_text())
        rows = [row for row in now if old.get(row) != now[row]]
        found[name] = {
            "rows_that_differ": rows,
            "words_before": {row: old[row].get("word") for row in rows},
            "sentences_before": {row: old[row].get("sentences") for row in rows},
            "words_now": {row: now[row].get("word") for row in rows},
            "keys_now": {row: list(now[row]) for row in rows},
        }
        shutil.rmtree(runs)
        print(name, rows, flush=True)
    shutil.rmtree(WORK, ignore_errors=True)
    (HERE / "compare_before.json").write_text(json.dumps(found, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
