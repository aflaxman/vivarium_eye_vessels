"""Run the two makings from their own places (reading/a/read.py, reading/b/read.py) as the
harness runs a making, on made-up runs directories made anew, and hold that no file of
either making, no file of the made-up records (reading/records) and nothing beside the
frozen helper changed (COORDINATOR.md, A25, point 2).

    at_their_place.py CASE [CASE ...]        # writes at_their_place.json

The copies of this folder reach the helper through ``compare/protocol``; the makings in
their places reach it as the harness will. Nothing of a making is written: ``--out`` lies in
the work folder of this script.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path
from typing import Any

import as_the_harness
import tools

sys.dont_write_bytecode = True
READING = tools.HERE.parents[1]
PROTOCOL = READING.parent / "protocol"


def digest_of_a_making(making: str) -> str:
    digest = hashlib.sha256()
    for path in sorted(p for p in (READING / making).rglob("*") if p.is_file()):
        digest.update(path.relative_to(READING).as_posix().encode() + b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).hexdigest().encode() + b"\n")
    return digest.hexdigest()


def beside_the_helper() -> list[str]:
    return sorted(path.name for path in PROTOCOL.iterdir())


def main() -> int:
    as_the_harness.WORK.mkdir(exist_ok=True)
    before = {m: digest_of_a_making(m) for m in ("a", "b", "records")}
    names_before, helper_before = beside_the_helper(), tools.sha256_of(tools.HELPER)
    found: dict[str, Any] = {}
    for case in sys.argv[1:]:
        runs = as_the_harness.made(case)
        folder = runs / "makings"
        folder.mkdir()
        wrote: dict[str, Any] = {}
        of_case: dict[str, Any] = {}
        for making in ("a", "b"):
            out = folder / f"making_{making}.json"
            code, seconds, _ = as_the_harness.run(READING / making / "read.py", runs, out)
            wrote[making] = json.loads(out.read_text()) if out.exists() else None
            of_case[making] = {
                "exit_code": code,
                "seconds": seconds,
                "wrote_a_reading": wrote[making] is not None,
                "differs_from_the_answer_in": (
                    None
                    if wrote[making] is None
                    else tools.against_the_answer(wrote[making], tools.answer_of(case))
                ),
            }
        both = wrote["a"] is not None and wrote["b"] is not None
        of_case["the_two_differ_in"] = (
            tools.differences(wrote["a"], wrote["b"]) if both else None
        )
        found[case] = of_case
        shutil.rmtree(runs)
        print(case, json.dumps(of_case), flush=True)
    after = {m: digest_of_a_making(m) for m in ("a", "b", "records")}
    found["every file of both makings has the bytes it had"] = all(
        before[m] == after[m] for m in ("a", "b")
    )
    found["every file of the records folder has the bytes it had"] = (
        before["records"] == after["records"]
    )
    found["nothing was written beside the frozen helper, and it has the bytes it had"] = (
        names_before == beside_the_helper() and helper_before == tools.sha256_of(tools.HELPER)
    )
    found["sha256"] = {
        "reading/a/read.py": tools.sha256_of(READING / "a" / "read.py"),
        "reading/b/read.py": tools.sha256_of(READING / "b" / "read.py"),
        "protocol/power_of_the_rule.py": helper_before,
    }
    (tools.HERE / "at_their_place.json").write_text(json.dumps(found, indent=1) + "\n")
    print(json.dumps({k: v for k, v in found.items() if k not in sys.argv[1:]}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
