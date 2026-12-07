"""Records outside the cases, changed by hand at the places that the mends of round 2
touched: what names a best rule, and what is a number of a best rule. Both makings read
the same texts; the helper is stood in for by one cheap number (as in outside.py).

    by_hand.py        # writes by_hand.json
"""

from __future__ import annotations

import copy
import json
import sys
from typing import Any, Callable

import outside
import tools

sys.dont_write_bytecode = True
Change = Callable[[dict[str, Any]], None]


def best(number: str, value: Any) -> Change:
    def change(held: dict[str, Any]) -> None:
        held["rules/rules.json"]["best_rule"][number] = value

    return change


def score(key: str, number: str, value: Any) -> Change:
    def change(held: dict[str, Any]) -> None:
        held["scores.json"]["rules"]["main"][key][number] = value

    return change


def entry(key: str, value: Any) -> Change:
    def change(held: dict[str, Any]) -> None:
        held["scores.json"]["rules"]["main"][key] = value

    return change


def no_main(held: dict[str, Any]) -> None:
    del held["scores.json"]["rules"]["main"]


def prior_for_both(held: dict[str, Any]) -> None:
    held["rules/rules.json"]["best_rule"]["L.all"] = "prior"
    held["rules/rules.json"]["best_rule"]["U.all"] = "prior"


def a_rule_of_another_number(held: dict[str, Any]) -> None:
    # an entry that stands under a key which a word that is no rule's makes
    main = held["scores.json"]["rules"]["main"]
    main["floor_L.all"] = dict(main["rule7_L.all"], **{"L.all": 0.1})
    held["rules/rules.json"]["best_rule"]["L.all"] = "floor"


TRIALS: dict[str, Change] = {
    "the best rule of L.all is written 'prior'": best("L.all", "prior"),
    "the best rule of U.all is written 'prior'": best("U.all", "prior"),
    "the best rules of L.all and U.all are written 'prior'": prior_for_both,
    "the best rule of L.capillary is written 'prior' (no entry prior_L.capillary)": best(
        "L.capillary", "prior"
    ),
    "the best rule of L.all is a word that is no rule's, with an entry of its own": (
        a_rule_of_another_number
    ),
    "the best rule of L.all is written 'rule7 ' (a space after it)": best("L.all", "rule7 "),
    "the best rule of L.all is written 'Rule7'": best("L.all", "Rule7"),
    "the best rule of L.all is the number 7": best("L.all", 7),
    "the best rule of L.all is null": best("L.all", None),
    "the best rule of L.all is a list": best("L.all", ["rule7"]),
    "the score of the best rule of L.all is Infinity": score(
        "rule7_L.all", "L.all", float("inf")
    ),
    "the score of the best rule of L.all is true": score("rule7_L.all", "L.all", True),
    "the score of the best rule of L.all is the text '0.5'": score(
        "rule7_L.all", "L.all", "0.5"
    ),
    "the score of the best rule of L.all is a list": score("rule7_L.all", "L.all", [0.5]),
    "the score of the best rule of L.all is null": score("rule7_L.all", "L.all", None),
    "the score of the best rule of U.all is the whole number 0": score(
        "rule7_U.all", "U.all", 0
    ),
    "the entry of the best rule of L.all is a list": entry("rule7_L.all", [0.5]),
    "the entry of the best rule of L.all is a number": entry("rule7_L.all", 0.5),
    "scores.json has no main under rules": no_main,
    "the recall of the best rule of L.all is a text": score(
        "rule7_L.all", "L.all.recall", "high"
    ),
}


def main() -> int:
    a = tools.loaded_making(tools.HERE / "a" / "read.py", "making_a")
    b = tools.loaded_making(tools.HERE / "b" / "read.py", "making_b")
    stand_in: Any = outside.Stand_in()
    base = {
        name: (json.loads(text) if name.endswith(".json") else text)
        for name, text in tools.bundle("all_pass").items()
    }
    found: dict[str, Any] = {}
    for name, change in TRIALS.items():
        held = copy.deepcopy(base)
        change(held)
        texts = {
            key: (value if isinstance(value, str) else json.dumps(value))
            for key, value in held.items()
        }
        given = {
            "a": tools.read_by(a, texts, stand_in),
            "b": tools.read_by(b, texts, stand_in),
        }
        differ = tools.differences(given["a"], given["b"])
        found[name] = {
            "the_two_differ_in": differ[:10],
            "how_many_names_differ": len(differ),
            **{
                f"rows_of_{making}": {
                    row: one[row].get("not_read_because", one[row].get("word"))
                    for row in ("S1", "S2")
                }
                for making, one in given.items()
            },
        }
        print(("DIFFER  " if differ else "the same") + " | " + name, flush=True)
        if differ:
            print(
                "          a:",
                found[name]["rows_of_a"],
                "\n          b:",
                found[name]["rows_of_b"],
            )
    (tools.HERE / "by_hand.json").write_text(json.dumps(found, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
