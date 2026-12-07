"""The search of the seven rules held against the second scorer, by the second gate.

    rules_search_against_the_second_scorer.py OUT_JSON

The numbers of a rule are set by ``rules.search``, which counts marks by category and
makes L and U from the counts (``rules.four_numbers``): code that neither scorer runs. For
every rule, on the held scan 0 of eye 6006 (simulated prototype eye; instrument seed
600600; the cache of a few volumes), choices of its grid are drawn by
numpy.random.default_rng([20261205, 78, rule]) and the first and the last choice are
added. For each the marks are made by ``rules.marks`` and scored by ``scores_second.py``;
the four numbers of the search are held against it. Only this is printed and written:
how many numbers were compared and the largest difference. No value of a score.
"""

from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

import numpy as np

EXP = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(EXP / "harness"))
os.environ["EXP3D_CACHE"] = str(EXP / "harness" / "cache_few")
import data  # noqa: E402
import rules  # noqa: E402
import scores  # noqa: E402
import scores_second  # noqa: E402

DRAWN = 6


def main(out: str) -> int:
    truth = data.truth(6006, "threshold")
    volume = data.volume(6006, "held", 0, "threshold")["volume"]
    category = rules.categories(truth, scores.false_rows(truth["klass"]))
    totals = np.bincount(category.ravel(), minlength=rules.CATEGORIES)
    derived = scores_second.derive(
        truth["klass"], truth["calibre_um"], truth["both"], truth["shown"]
    )
    report = {"rules": {}, "numbers_compared": 0, "largest_difference": 0.0, "apart": []}
    for rule in rules.RULES:
        chosen, counts = rules.candidates(rule, volume, category)
        by_search = rules.four_numbers(counts, totals)
        rng = np.random.default_rng([20261205, 78, rule])
        picks = sorted({0, len(chosen) - 1} | {int(i) for i in rng.integers(0, len(chosen), DRAWN)})
        for name in rules.NUMBERS:
            picks = sorted(set(picks) | {int(np.argmax(np.nan_to_num(by_search[name])))})
        for pick in picks:
            made = rules.marks(rule, chosen[pick], volume)
            again = scores_second.score({"lumen_l": made, "lumen_u": made}, derived)
            for name in rules.NUMBERS:
                a, b = float(by_search[name][pick]), float(again[name])
                report["numbers_compared"] += 1
                if math.isnan(a) and math.isnan(b):
                    continue
                if math.isnan(a) or math.isnan(b) or abs(a - b) > 1e-9:
                    report["apart"].append(f"rule {rule}, choice {pick}, {name}")
                else:
                    report["largest_difference"] = max(report["largest_difference"], abs(a - b))
        report["rules"][f"rule{rule}"] = {"choices_of_the_grid": len(chosen), "choices_held_against_the_second_scorer": len(picks)}
        print("rule", rule, len(chosen), "choices,", len(picks), "held against the second scorer", flush=True)
    report["what"] = __doc__.split("\n\n")[2].replace("\n", " ")
    Path(out).write_text(json.dumps(report, indent=1))
    print("numbers compared:", report["numbers_compared"], "| largest difference:", report["largest_difference"], "| apart:", report["apart"])
    return 0 if not report["apart"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
