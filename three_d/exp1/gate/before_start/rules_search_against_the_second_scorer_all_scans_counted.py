"""The search of the seven rules held against the second scorer on the whole cache, before
the queue starts (the coordinator's amendment A24, point 2).

    rules_search_against_the_second_scorer_all_scans.py OUT_JSON

This is the second gate's check (gate/second/rules_search_against_the_second_scorer.py) with
two things changed and nothing else: it reads the whole cache (harness/cache) where the
gate read the cache of a few volumes, and it holds all six held scans of eye 6006 where the
gate held scan 0, with twice the drawn choices.

The numbers of a rule are set by ``rules.search``, which counts marks by category and
makes L and U from the counts (``rules.four_numbers``): code that neither scorer runs. For
every rule and every held scan of eye 6006 (simulated prototype eye; instrument seeds
600600 to 600605), two choices of every variant of the rule (in rule 7: of every variant
with and of every variant without a high level; amendment A25, point 3) are drawn by
numpy.random.default_rng([20261205, 78, rule, scan]); the first and the last choice and
the choice with the largest number of each of the four are added. For each the marks are
made by ``rules.marks`` and scored by ``scores_second.py``; the four numbers of the search
are held against it. Only this is printed and written: how many numbers were compared and
the largest difference. No value of a score. No file of a test eye is asked for.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

EXP = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(EXP / "harness"))
import data  # noqa: E402
import places  # noqa: E402
import rules  # noqa: E402
import scores  # noqa: E402
import scores_second  # noqa: E402

A_VARIANT = 2
SAME = 1e-9


def by_variant(chosen: list[dict]) -> dict[tuple, list[int]]:
    """The choices of a rule's grid by variant: the numbers of a choice but its levels, and
    in rule 7 whether it has a high level."""
    groups: dict[tuple, list[int]] = {}
    for index, choice in enumerate(chosen):
        key = tuple(sorted((k, v) for k, v in choice.items() if k not in ("level", "low", "high")))
        if "high" in choice:
            key += (("with a high level", choice["high"] is not None),)
        groups.setdefault(key, []).append(index)
    return groups


def main(out: str) -> int:
    assert places.cache_root() == EXP / "harness" / "cache", places.cache_root()
    truth = data.truth(places.EYE_THRESHOLD, "threshold")
    category = rules.categories(truth, scores.false_rows(truth["klass"]))
    totals = np.bincount(category.ravel(), minlength=rules.CATEGORIES)
    derived = scores_second.derive(
        truth["klass"], truth["calibre_um"], truth["both"], truth["shown"]
    )
    report = {
        "cache": str(places.cache_root()),
        "eye": places.EYE_THRESHOLD,
        "family": places.TEST_FAMILY,
        "scans": {},
        "numbers_compared": 0,
        "largest_difference": 0.0,
        "apart": [],
        "pairs_of_two_numbers": 0,
        "pairs_of_two_nan": 0,
        "pairs_of_two_numbers_above_0": 0,
        "planted_shift_tried": 0,
        "planted_shift_noticed": 0,
    }
    for scan in places.SCANS:
        volume = data.volume(places.EYE_THRESHOLD, places.TEST_FAMILY, scan, "threshold")["volume"]
        held = {}
        for rule in rules.RULES:
            chosen, counts = rules.candidates(rule, volume, category)
            by_search = rules.four_numbers(counts, totals)
            rng = np.random.default_rng([20261205, 78, rule, scan])
            groups = by_variant(chosen)
            picks = {0, len(chosen) - 1}
            for members in groups.values():
                picks |= {int(i) for i in rng.choice(members, min(A_VARIANT, len(members)), False)}
            for name in rules.NUMBERS:
                picks |= {int(np.argmax(np.nan_to_num(by_search[name])))}
            for pick in sorted(picks):
                made = rules.marks(rule, chosen[pick], volume)
                again = scores_second.score({"lumen_l": made, "lumen_u": made}, derived)
                for name in rules.NUMBERS:
                    a, b = float(by_search[name][pick]), float(again[name])
                    report["numbers_compared"] += 1
                    if math.isnan(a) and math.isnan(b):
                        report["pairs_of_two_nan"] += 1
                        continue
                    if not (math.isnan(a) or math.isnan(b)):
                        report["pairs_of_two_numbers"] += 1
                        report["pairs_of_two_numbers_above_0"] += int(a > 0 and b > 0)
                    if math.isnan(a) or math.isnan(b) or abs(a - b) > SAME:
                        report["apart"].append(f"scan {scan}, rule {rule}, choice {pick}, {name}")
                    else:
                        report["largest_difference"] = max(report["largest_difference"], abs(a - b))
            if scan == places.SCANS[0]:
                # one planted fault a rule: the marks of the search's best choice for the first
                # number, moved by one voxel along the first axis, must not score as the search says
                pick = int(np.argmax(np.nan_to_num(by_search[rules.NUMBERS[0]])))
                moved = np.roll(rules.marks(rule, chosen[pick], volume), 1, axis=0)
                again = scores_second.score({"lumen_l": moved, "lumen_u": moved}, derived)
                differs = any(
                    not (math.isnan(float(by_search[n][pick])) and math.isnan(float(again[n])))
                    and not abs(float(by_search[n][pick]) - float(again[n])) <= SAME
                    for n in rules.NUMBERS
                )
                report["planted_shift_tried"] += 1
                report["planted_shift_noticed"] += int(differs)
            held[f"rule{rule}"] = {
                "choices_of_the_grid": len(chosen),
                "variants": len(groups),
                "choices_held_against_the_second_scorer": len(picks),
            }
            print("scan", scan, "rule", rule, len(chosen), "choices,", len(picks), "held", flush=True)
        report["scans"][f"scan{scan}"] = held
    report["what"] = " ".join(__doc__.split("\n\n")[3:5]).replace("\n", " ")
    Path(out).write_text(json.dumps(report, indent=1))
    print(
        "numbers compared:", report["numbers_compared"],
        "| largest difference:", report["largest_difference"],
        "| apart:", len(report["apart"]),
        "| pairs of two numbers:", report["pairs_of_two_numbers"],
        "| of them both above 0:", report["pairs_of_two_numbers_above_0"],
        "| pairs of two NaN:", report["pairs_of_two_nan"],
        "| planted shifts noticed:", report["planted_shift_noticed"], "of", report["planted_shift_tried"],
    )
    return 0 if not report["apart"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
