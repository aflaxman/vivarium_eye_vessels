"""Read every made-up case with ``reading/b/read.py``, as a making is called.

    run_cases.py            # the cases of records/cases.json that this making has not read
    run_cases.py CASE ...   # the cases named

One call starts no new case after 200 seconds and says which cases are left; it is called
again until none is left.

Each case is made anew with ``records/make_records.py`` into ``work/<case>`` beside this
file, read in a process of its own that is started in ``reading/b`` (two threads, the
instrument's Python with ``-B``, ``--runs`` and ``--out``), and removed. What the making
wrote is kept as ``reading/b/out/<case>.json``. ``run_cases.json`` says for every case
how the run ended, whether the made-up record and the files of the making were left as
they were, and whether the output is the one that stood in ``out`` before this run.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
READING = HERE.parent
RECORDS = READING / "records"
MAKING = READING / "b" / "read.py"
OUT = READING / "b" / "out"
WORK = HERE / "work"
PYTHON = "/opt/vev/bin/python"
SECONDS = 900.0
SECONDS_OF_A_CALL = 200.0


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest_of(folder: Path) -> str:
    """One SHA-256 over every file below a folder: names and bytes."""
    digest = hashlib.sha256()
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        digest.update(path.relative_to(folder).as_posix().encode() + b"\0")
        digest.update(sha256_of(path).encode() + b"\n")
    return digest.hexdigest()


def digest_of_the_making() -> dict[str, str]:
    folder = MAKING.parent
    return {p.name: sha256_of(p) for p in sorted(folder.iterdir()) if p.is_file()}


def read_one(case: str, expected: str | None, stood: dict[str, str]) -> dict[str, Any]:
    runs = WORK / case
    shutil.rmtree(runs, ignore_errors=True)
    made = subprocess.run(
        [PYTHON, "-B", str(RECORDS / "make_records.py"), case, str(runs)],
        capture_output=True,
        text=True,
    )
    found: dict[str, Any] = {"made": made.returncode == 0}
    if made.returncode != 0:
        found["error_of_the_generator"] = made.stderr[-2000:]
        return found
    found["digest_of_the_made_up_record"] = made.stdout.strip().split("\n")[-1]
    found["as_the_records_have_it"] = found["digest_of_the_made_up_record"] == expected
    before, mine = digest_of(runs), digest_of_the_making()
    names_before = sorted(p.name for p in MAKING.parent.iterdir())
    out = OUT / f"{case}.json"
    out.unlink(missing_ok=True)
    env = dict(os.environ, OMP_NUM_THREADS="2", MKL_NUM_THREADS="2")
    begun = time.time()
    try:
        done = subprocess.run(
            [PYTHON, "-B", str(MAKING), "--runs", str(runs), "--out", str(out)],
            cwd=MAKING.parent,
            env=env,
            capture_output=True,
            text=True,
            timeout=SECONDS,
        )
        found["exit_code"] = done.returncode
        found["printed"] = (done.stdout + done.stderr)[-2000:]
    except subprocess.TimeoutExpired:
        found["exit_code"] = None
        found["printed"] = f"did not end within {SECONDS:.0f} s"
    found["seconds"] = round(time.time() - begun, 1)
    found["made_up_record_left_as_it_was"] = digest_of(runs) == before
    found["making_left_as_it_was"] = (
        digest_of_the_making() == mine
        and sorted(p.name for p in MAKING.parent.iterdir()) == names_before
    )
    if out.exists():
        text = out.read_text()
        rows = json.loads(text)
        found["sha256_of_the_output"] = sha256_of(out)
        found["rows"] = list(rows)
        found["words"] = {row: entry.get("word") for row, entry in rows.items()}
        found["not_read_because"] = {
            row: entry["not_read_because"]
            for row, entry in rows.items()
            if "not_read_because" in entry
        }
        found["holds_NaN_or_Infinity"] = "NaN" in text or "Infinity" in text
        if case in stood:
            found["the_output_that_stood_before"] = (
                found["sha256_of_the_output"] == stood[case]
            )
    shutil.rmtree(runs)
    return found


def main() -> int:
    cases = json.loads((RECORDS / "cases.json").read_text())["cases"]
    expected = json.loads((RECORDS / "digests_of_the_cases.json").read_text())["cases"]
    names = sys.argv[1:]
    unknown = [name for name in names if name not in cases]
    if unknown:
        print(f"no case of cases.json: {unknown}", file=sys.stderr)
        return 2
    stood_file = HERE / "outputs_that_stood_before.json"
    if not stood_file.exists():
        stood_now = {p.stem: sha256_of(p) for p in sorted(OUT.glob("*.json"))}
        stood_file.write_text(json.dumps(stood_now, indent=1) + "\n")
    stood = json.loads(stood_file.read_text())
    OUT.mkdir(exist_ok=True)
    result_file = HERE / "run_cases.json"
    result: dict[str, Any] = {
        "making": str(MAKING),
        "sha256_of_the_making": sha256_of(MAKING),
    }
    result["cases"] = {}
    if result_file.exists():
        earlier = json.loads(result_file.read_text())
        # what an earlier run found holds only for the same bytes of the making
        if earlier.get("sha256_of_the_making") == result["sha256_of_the_making"]:
            result["cases"] = earlier["cases"]
    names = names or [name for name in cases if name not in result["cases"]]
    begun = time.time()
    left = list(names)
    for name in names:
        if time.time() - begun > SECONDS_OF_A_CALL:
            break
        result["cases"][name] = read_one(name, expected.get(name), stood)
        result_file.write_text(json.dumps(result, indent=1) + "\n")
        entry = result["cases"][name]
        print(name, entry.get("exit_code"), entry.get("seconds"), flush=True)
        left.remove(name)
    shutil.rmtree(WORK, ignore_errors=True)
    print(f"read by this making: {len(result['cases'])} of {len(cases)}; left: {len(left)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
