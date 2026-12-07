"""Run both makings on every made-up case; hold them against each other and against the
answers by construction.

    run_all.py [--make]     # --make: make every bundle anew first

Writes ``baseline.json`` beside this file: for every case what differs between the two
makings (names), and where each differs from the answer by construction.
"""

from __future__ import annotations

import json
import sys

import tools

MAKE = "--make" in sys.argv


def main() -> int:
    cases = tools.cases()
    known = tools.digests_of_the_cases()
    made = {}
    if MAKE:
        for case in cases:
            made[case] = tools.make_bundle(case)
    kept = tools.Kept()
    a = tools.loaded_making(tools.HERE / "a" / "read.py", "making_a")
    b = tools.loaded_making(tools.HERE / "b" / "read.py", "making_b")
    found = {}
    outputs = {"a": {}, "b": {}}
    for case in cases:
        texts = tools.bundle(case)
        by_a, by_b = tools.read_by(a, texts, kept), tools.read_by(b, texts, kept)
        kept.save()
        outputs["a"][case], outputs["b"][case] = by_a, by_b
        answer = json.loads((tools.RECORDS / "answers" / f"{case}.json").read_text())
        found[case] = {
            "digest_as_made": made.get(case),
            "digest_is_that_of_the_records": (
                (made[case] == known.get(case)) if MAKE else None
            ),
            "a_against_b": tools.differences(by_a, by_b),
            "a_against_the_answer": tools.against_the_answer(by_a, answer),
            "b_against_the_answer": tools.against_the_answer(by_b, answer),
            "words_a": {row: by_a[row].get("word") for row in tools.ROWS},
            "words_b": {row: by_b[row].get("word") for row in tools.ROWS},
        }
        line = found[case]
        print(
            case,
            "| a-b:",
            len(line["a_against_b"]),
            "| a-answer:",
            line["a_against_the_answer"],
            "| b-answer:",
            line["b_against_the_answer"],
            "" if not MAKE or line["digest_is_that_of_the_records"] else "| DIGEST DIFFERS",
            flush=True,
        )
        for name in line["a_against_b"][:12]:
            print("     differs:", name)
    (tools.HERE / "baseline.json").write_text(json.dumps(found, indent=1) + "\n")
    with tools.gzip.open(tools.HERE / "outputs.json.gz", "wt") as handle:
        json.dump(outputs, handle)
    return 0


if __name__ == "__main__":
    sys.exit(main())
