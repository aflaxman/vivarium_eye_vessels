"""Run the copies of the two makings as the harness runs a making (print_scores.run_making):
a process of its own, started in the folder of its file, at nice 15 with two threads, with
the instrument's Python, on a made-up runs directory that is made anew.

    as_the_harness.py CASE [CASE ...]     # adds to as_the_harness.json
    as_the_harness.py --no-helper         # both makings from a place without the helper

It holds: the exit code; that what a making wrote is what it gives in memory
(``outputs.json.xz`` of ``run_all.py``), by the rule of the harness; and that the making
left every file of the made-up runs directory as it was.
"""

from __future__ import annotations

import hashlib
import json
import lzma
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import tools

sys.dont_write_bytecode = True
FOUND = tools.HERE / "as_the_harness.json"
WORK = tools.HERE / "work"


def digest_of(folder: Path, but: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(p for p in folder.rglob("*") if p.is_file() and but not in p.parents):
        digest.update(path.relative_to(folder).as_posix().encode() + b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).hexdigest().encode() + b"\n")
    return digest.hexdigest()


def made(case: str) -> Path:
    out = WORK / f"runs_{case}"
    command = ["nice", "-n", "15", tools.PYTHON, "-B", str(tools.RECORDS / "make_records.py")]
    subprocess.run(command + [case, str(out)], check=True, capture_output=True, timeout=300)
    return out


def run(file: Path, runs: Path, out: Path) -> tuple[int, float, str]:
    env = dict(os.environ)
    env.update(OMP_NUM_THREADS="2", MKL_NUM_THREADS="2")
    command = ["nice", "-n", "15", tools.PYTHON, "-B", str(file)]
    command += ["--runs", str(runs), "--out", str(out)]
    started = time.time()
    done = subprocess.run(
        command, cwd=file.parent, env=env, capture_output=True, text=True, timeout=280
    )
    return (
        done.returncode,
        round(time.time() - started, 1),
        (done.stdout + done.stderr)[-400:],
    )


def cases_as_the_harness(names: list[str]) -> None:
    held = json.loads(FOUND.read_text()) if FOUND.exists() else {}
    with lzma.open(tools.HERE / "outputs.json.xz", "rt") as handle:
        in_memory = json.load(handle)
    for case in names:
        runs = made(case)
        folder = runs / "makings"
        folder.mkdir()
        before = digest_of(runs, folder)
        of_case: dict[str, Any] = {}
        for making in ("a", "b"):
            out = folder / f"making_{making}.json"
            code, seconds, said = run(tools.HERE / making / "read.py", runs, out)
            wrote = json.loads(out.read_text()) if out.exists() else None
            of_case[making] = {
                "exit_code": code,
                "seconds": seconds,
                "differs_from_what_it_gives_in_memory": (
                    ["no file"]
                    if wrote is None
                    else tools.differences(wrote, in_memory[case][making])
                ),
                "left_every_file_as_it_was": digest_of(runs, folder) == before,
                "files_it_made": sorted(p.name for p in folder.iterdir()),
            }
        held[case] = of_case
        FOUND.write_text(json.dumps(held, indent=1) + "\n")
        shutil.rmtree(runs)
        print(case, json.dumps(of_case), flush=True)


def without_the_helper() -> None:
    """A26, point 19 (d): a making that cannot load the helper ends with an error and
    writes no reading. Each making is copied to a place from which the helper is not
    found, and run on the base case."""
    held = json.loads(FOUND.read_text()) if FOUND.exists() else {}
    runs = made("all_pass")
    found: dict[str, Any] = {}
    for making in ("a", "b"):
        place = WORK / "no_helper" / making
        place.mkdir(parents=True, exist_ok=True)
        shutil.copy(tools.HERE / making / "read.py", place / "read.py")
        out = WORK / "no_helper" / f"making_{making}.json"
        out.unlink(missing_ok=True)
        code, seconds, said = run(place / "read.py", runs, out)
        wrote = json.loads(out.read_text()) if out.exists() else None
        found[making] = {
            "exit_code": code,
            "seconds": seconds,
            "wrote_a_reading": wrote is not None,
            "rows_it_wrote": (
                None
                if wrote is None
                else {
                    row: wrote[row].get("not_read_because", wrote[row].get("word"))
                    for row in tools.ROWS
                }
            ),
            "last_of_what_it_printed": said.strip().splitlines()[-1:] if said.strip() else [],
        }
    held["without the helper, on all_pass"] = found
    FOUND.write_text(json.dumps(held, indent=1) + "\n")
    shutil.rmtree(runs)
    shutil.rmtree(WORK / "no_helper")
    print(json.dumps(found, indent=1), flush=True)


def main() -> int:
    WORK.mkdir(exist_ok=True)
    if "--no-helper" in sys.argv:
        without_the_helper()
    else:
        cases_as_the_harness(sys.argv[1:])
    return 0


if __name__ == "__main__":
    sys.exit(main())
