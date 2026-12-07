"""A making of the reading leaves everything as it was (COORDINATOR.md, A25, point 2).

    cd three_d/exp1/reading/fix
    /opt/vev/bin/python -B -m pytest -q -p no:cacheprovider \
        test_a_making_leaves_everything_as_it_was.py

One test a made-up case of ``reading/records/cases.json``. The runs directory of the case
is made anew by ``reading/records/make_records.py`` into ``work/as_the_harness/<case>``
beside this file, and it must be the one whose digest the records list. Then each making
is run on it where it stands (``reading/a/read.py`` as making 1, ``reading/b/read.py`` as
making 2, one after the other on the same runs directory), as the harness runs a making
(``print_scores.run_making``): the instrument's Python with ``-B``, a process of its own
that is started in the folder of the making's file, at nice 15 with two threads, with
``--out`` as ``makings/making_<n>.json`` of the runs directory and what it prints in the
log beside.

Held for each making and every case:

- its exit code is 0;
- every file of the made-up runs directory, of both makings' folders (``reading/a`` and
  ``reading/b``, the folders ``out`` among them) and of the records (``reading/records``)
  has the SHA-256 that it had before the making ran, and so has every file that lies
  directly in the folder of the frozen helper (``protocol``);
- no file was made anywhere in these places but the file of ``--out`` and the log that
  the harness opens beside it, and none went;
- what it wrote is one JSON object with the seven rows of the reading and no other entry,
  each an object with the key ``word``.

The made-up runs directory goes when its case has been held. For every case one line is
added to ``as_the_harness.jsonl`` beside this file: for each making its exit code, its
time and the SHA-256 of what it wrote. No record of the queue is opened.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import sys
import time
from pathlib import Path
from typing import Any

import pytest

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import tools  # noqa: E402

RECORDS = tools.READING / "records"
MAKINGS = {"a": tools.READING / "a" / "read.py", "b": tools.READING / "b" / "read.py"}
PLACES = {
    "reading/a": tools.READING / "a",
    "reading/b": tools.READING / "b",
    "reading/records": RECORDS,
}
PROTOCOL = tools.EXPERIMENT / "protocol"
RUNS = "the made-up runs directory"
KEPT = HERE / "as_the_harness.jsonl"
LISTED = json.loads((RECORDS / "digests_of_the_cases.json").read_text())["cases"]


def everything(runs: Path) -> dict[str, dict[str, str]]:
    """The SHA-256 of every file of the runs directory, of both makings' folders and of
    the records, and of the files that lie directly in the helper's folder."""
    found = {place: tools.digests(folder) for place, folder in PLACES.items()}
    found[RUNS] = tools.digests(runs)
    found["protocol"] = {
        path.name: tools.sha256_of(path) if path.is_file() else "a folder"
        for path in sorted(PROTOCOL.iterdir())
    }
    return found


@pytest.mark.parametrize("case", tools.cases(RECORDS))
def test_a_making_leaves_everything_as_it_was(case: str) -> None:
    runs = tools.WORK / "as_the_harness" / case
    kept: dict[str, Any] = {"case": case}
    try:
        kept["digest_of_the_runs_directory"] = tools.make_case(RECORDS, case, runs)
        assert kept["digest_of_the_runs_directory"] == LISTED[case]
        for making, file in MAKINGS.items():
            number = tools.NUMBER_OF[making]
            # the harness makes this folder before it runs a making
            (runs / "makings").mkdir(exist_ok=True)
            before = everything(runs)
            started = time.monotonic()
            code, out, log = tools.run_as_the_harness(file, runs, number)
            seconds = round(time.monotonic() - started, 1)
            after = everything(runs)
            assert code == 0, f"making {making} ended with {code}: {log.read_text()[-2000:]}"
            for place, held in before.items():
                made = sorted(set(after[place]) - set(held))
                gone = sorted(set(held) - set(after[place]))
                other = sorted(
                    below
                    for below, digest in held.items()
                    if below in after[place] and after[place][below] != digest
                )
                allowed = sorted(f"makings/{path.name}" for path in (out, log))
                allowed = allowed if place == RUNS else []
                assert made == allowed, f"making {making} made {made} in {place}"
                assert not gone, f"making {making}: {gone} went from {place}"
                assert not other, f"making {making} changed {other} in {place}"
            text = out.read_bytes()
            assert not tools.form_of_the_harness(json.loads(text))
            kept[making] = {
                "making": number,
                "exit_code": code,
                "seconds": seconds,
                "sha256": hashlib.sha256(text).hexdigest(),
                "bytes": len(text),
                "printed": log.read_text()[-500:],
                "files_held_before_and_after": sum(len(held) for held in before.values()),
            }
        with open(KEPT, "a") as handle:
            handle.write(json.dumps(kept) + "\n")
    finally:
        shutil.rmtree(runs, ignore_errors=True)
