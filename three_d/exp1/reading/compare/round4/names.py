"""What names a best rule, word by word: both makings on the base case with the best rule
of L.all written as another word and an entry under the key that the word makes (the
numbers of rule7_L.all). Nothing is a record of the queue; the texts live in memory.

    names.py        # writes names.json
"""

from __future__ import annotations

import json
import sys
from typing import Any

import tools

sys.dont_write_bytecode = True
WORDS: list[Any] = [
    "rule7",
    "rule10",
    "rule8",
    "rule0",
    "rule07",
    "rule00",
    "rule007",
    "rule7x",
    "rule7 ",
    " rule7",
    "rule7\n",
    "Rule7",
    "RULE7",
    "rule",
    "rule-7",
    "rule+7",
    "rule7.0",
    "rule 7",
    "rule٧",
    "rule７",
    "rule²",
    "rule7_L.all",
    "prior",
    "",
    7,
    None,
    ["rule7"],
    True,
]


def main() -> int:
    kept = tools.Kept()
    a = tools.loaded_making(tools.HERE / "a" / "read.py", "making_a")
    b = tools.loaded_making(tools.HERE / "b" / "read.py", "making_b")
    base = tools.bundle("all_pass")
    found = []
    for word in WORDS:
        texts = dict(base)
        rules = json.loads(texts["rules/rules.json"])
        scores = json.loads(texts["scores.json"])
        rules["best_rule"]["L.all"] = word
        if isinstance(word, str):
            entry = dict(scores["rules"]["main"]["rule7_L.all"])
            scores["rules"]["main"].setdefault(f"{word}_L.all", entry)
        texts["rules/rules.json"] = json.dumps(rules, indent=1)
        texts["scores.json"] = json.dumps(scores, indent=1)
        given_a = tools.read_by(a, texts, kept)
        given_b = tools.read_by(b, texts, kept)

        def said(given: dict[str, Any]) -> dict[str, Any]:
            return {
                row: given[row].get("not_read_because", given[row].get("word"))
                for row in ("S1", "S2")
            }

        one = {
            "best_rule_of_L.all": word,
            "a": said(given_a),
            "b": said(given_b),
            "the_two_differ_in": tools.differences(given_a, given_b)[:6],
        }
        found.append(one)
        print(json.dumps(one), flush=True)
    (tools.HERE / "names.json").write_text(json.dumps(found, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
