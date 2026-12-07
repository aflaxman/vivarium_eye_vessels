"""Run both makings, from the copies of this folder, on every made-up case; hold the two
against each other by the rule of the harness and each against the answer by construction.

    run_all.py           # writes baseline.json and outputs.json.xz
"""

from __future__ import annotations

import json
import lzma
import sys
import time
from typing import Any

import tools

sys.dont_write_bytecode = True


def main() -> int:
    started = time.time()
    kept = tools.Kept()
    a = tools.loaded_making(tools.HERE / "a" / "read.py", "making_a")
    b = tools.loaded_making(tools.HERE / "b" / "read.py", "making_b")
    outputs: dict[str, dict[str, Any]] = {}
    found: dict[str, Any] = {}
    for case in tools.cases():
        texts = tools.bundle(case)
        given_a = tools.read_by(a, texts, kept)
        given_b = tools.read_by(b, texts, kept)
        kept.save()
        answer = tools.answer_of(case)
        outputs[case] = {"a": given_a, "b": given_b}
        found[case] = {
            "the_two_differ_in": tools.differences(given_a, given_b),
            "a_differs_from_the_answer_in": tools.against_the_answer(given_a, answer),
            "b_differs_from_the_answer_in": tools.against_the_answer(given_b, answer),
            "another_order_of_keys": tools.order_of_keys(given_a, given_b),
            "words_a": {row: given_a[row]["word"] for row in tools.ROWS},
            "sentences_differ": [
                row
                for row in tools.ROWS
                if given_a[row].get("sentences") != given_b[row].get("sentences")
            ],
        }
    summary = {
        "cases": len(found),
        "the_two_agree": sum(not f["the_two_differ_in"] for f in found.values()),
        "a_gives_the_answer": sum(
            not f["a_differs_from_the_answer_in"] for f in found.values()
        ),
        "b_gives_the_answer": sum(
            not f["b_differs_from_the_answer_in"] for f in found.values()
        ),
        "seconds": round(time.time() - started, 1),
        "helper_called_anew_for": kept.called_anew,
        "distinct_spread_margin_n": len(kept.asked),
        "sha256": {
            "a/read.py": tools.sha256_of(tools.HERE / "a" / "read.py"),
            "b/read.py": tools.sha256_of(tools.HERE / "b" / "read.py"),
        },
    }
    (tools.HERE / "baseline.json").write_text(
        json.dumps({"summary": summary, "cases": found}, indent=1) + "\n"
    )
    with lzma.open(tools.HERE / "outputs.json.xz", "wt") as handle:
        json.dump(outputs, handle)
    print(json.dumps(summary, indent=1))
    for case, of_case in found.items():
        for key in (
            "the_two_differ_in",
            "a_differs_from_the_answer_in",
            "b_differs_from_the_answer_in",
            "another_order_of_keys",
        ):
            if of_case[key]:
                print(case, key, of_case[key][:8])
    return 0


if __name__ == "__main__":
    sys.exit(main())
