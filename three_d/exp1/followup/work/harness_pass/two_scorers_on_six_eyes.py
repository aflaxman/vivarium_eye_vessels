"""Scratch of the second pass of the harness: the two scorers on one made scan of each of
the eyes 6001 to 6006 (cache of a few volumes, addendum 1's forms), with marks made from
the bytes at fixed percentiles. Prints how many numbers were compared and the largest
difference, and no score. No test eye is read.

    python two_scorers_on_six_eyes.py OUT_JSON
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HARNESS = Path(__file__).resolve().parents[3] / "harness"
sys.path.insert(0, str(HARNESS))
import data  # noqa: E402
import places  # noqa: E402
import scores  # noqa: E402
import scores_second  # noqa: E402

SCANS = (
    (6001, "random", 0),
    (6002, "random", 0),
    (6003, "random_notail", 3),
    (6004, "held", 0),
    (6005, "fixed", 0),
    (6006, "held", 0),
    (6006, "as_built", 0),
)


def marks_of(volume: np.ndarray, field: int) -> dict[str, np.ndarray]:
    """Made-up answers of the form of a 3D run's, from the bytes alone."""
    rng = np.random.default_rng([20261205, field])
    flat = volume.max(axis=0)
    return {
        "lumen_l": volume >= np.percentile(volume, 90),
        "lumen_u": volume >= np.percentile(volume, 80),
        "artery": rng.random(volume.shape) < 0.5,
        "tail": volume >= np.percentile(volume, 85),
        "p_lumen": flat >= np.percentile(flat, 30),
        "p_large": flat >= np.percentile(flat, 90),
        "p_capillary": flat >= np.percentile(flat, 50),
        "artery_2d": rng.random(flat.shape) < 0.5,
    }


def main(out: str) -> int:
    places.guard("train")
    rows, largest, compared = [], 0.0, 0
    for field, family, q in SCANS:
        scan = data.volume(field, family, q, "threshold")
        truth = data.truth(field, "threshold")
        answer = marks_of(scan["volume"], field)
        first = scores.score_volume(answer, truth, scan["tail"])
        second_truth = scores_second.read_truth(places.truth_path(field))
        second = scores_second.score(answer, second_truth, scan["tail"])
        worst, numbers, missing = 0.0, 0, []
        for name in scores.READ_BY_A_TEST:
            if name not in first or name not in second:
                missing.append(name)
                continue
            a, b = float(first[name]), float(second[name])
            numbers += 1
            if math.isnan(a) and math.isnan(b):
                continue
            worst = max(
                worst, abs(a - b) if not (math.isnan(a) or math.isnan(b)) else math.inf
            )
        rows.append(
            {
                "eye": field,
                "family": family,
                "q": q,
                "instrument_seed": scan["physics"]["instrument_seed"],
                "numbers_compared": numbers,
                "numbers_that_one_scorer_lacks": missing,
                "largest_difference": worst,
                "second_scorers_masks_are_the_truth_files": all(
                    second_truth["agrees_with_the_file"].values()
                ),
            }
        )
        largest, compared = max(largest, worst), compared + numbers
        print(
            f"eye {field} {family} q{q}: {numbers} numbers by both scorers, largest "
            f"difference {worst:.3g}, masks agree: {rows[-1]['second_scorers_masks_are_the_truth_files']}",
            flush=True,
        )
    found = {
        "script": "followup/work/harness_pass/two_scorers_on_six_eyes.py",
        "cache": str(places.cache_root()),
        "scans": rows,
        "numbers_compared": compared,
        "largest_difference": largest,
        "agree_to_1e-6": largest <= 1e-6
        and not any(r["numbers_that_one_scorer_lacks"] for r in rows),
        "written": places.utc(),
    }
    Path(out).write_text(json.dumps(found, indent=1))
    print(
        f"{compared} numbers, largest difference {largest:.3g}, agree: {found['agree_to_1e-6']}"
    )
    return 0 if found["agree_to_1e-6"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
