"""The two scorers of the harness against each other on every cached scan of the eyes
6001 to 6006 (the cache of a few volumes), with three kinds of made-up answers: marks from
the bytes at percentiles of the reader's choosing, every voxel marked, and no voxel
marked. Prints how many numbers were compared and the largest difference. No score is
printed or written, and no test eye is read (the loader's guard refuses one).

    EXP3D_CACHE=.../harness/cache_few python two_scorers_by_the_reader.py OUT_JSON
"""

from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

HARNESS = Path(__file__).resolve().parents[2] / "harness"
sys.path.insert(0, str(HARNESS))
import data  # noqa: E402
import places  # noqa: E402
import scores  # noqa: E402
import scores_second  # noqa: E402

TRIAL_EYES = (6001, 6002, 6003, 6004, 6005, 6006)


def answers_of(volume: np.ndarray, field: int, q: int) -> dict[str, dict[str, np.ndarray]]:
    rng = np.random.default_rng([20261205, 77, field, q])
    flat = volume.max(axis=0)
    by_bytes = {
        "lumen_l": volume >= np.percentile(volume, 94),
        "lumen_u": volume >= np.percentile(volume, 72),
        "artery": rng.random(volume.shape) < 0.37,
        "tail": volume >= np.percentile(volume, 61),
        "p_lumen": flat >= np.percentile(flat, 22),
        "p_large": flat >= np.percentile(flat, 88),
        "p_capillary": flat >= np.percentile(flat, 41),
        "artery_2d": rng.random(flat.shape) < 0.63,
    }
    everything = {name: np.ones_like(value, dtype=bool) for name, value in by_bytes.items()}
    nothing = {name: np.zeros_like(value, dtype=bool) for name, value in by_bytes.items()}
    return {"marks from the bytes": by_bytes, "every voxel marked": everything, "no voxel marked": nothing}


def main(out: str) -> int:
    places.guard("train")
    with open(places.cache_root() / "index.csv") as handle:
        listed = [row for row in csv.DictReader(handle) if int(row["field"]) in TRIAL_EYES]
    rows, largest, compared = [], 0.0, 0
    for row in listed:
        field, family, q = int(row["field"]), row["family"], int(row["q"])
        scan = data.volume(field, family, q, "threshold")
        truth = data.truth(field, "threshold")
        second_truth = scores_second.read_truth(places.truth_path(field))
        for kind, answer in answers_of(scan["volume"], field, q).items():
            first = scores.score_volume(answer, truth, scan["tail"])
            second = scores_second.score(answer, second_truth, scan["tail"])
            worst, numbers, lacking, one_sided = 0.0, 0, [], []
            for name in scores.READ_BY_A_TEST:
                if name not in first or name not in second:
                    lacking.append(name)
                    continue
                a, b = float(first[name]), float(second[name])
                numbers += 1
                if math.isnan(a) and math.isnan(b):
                    continue
                if math.isnan(a) or math.isnan(b):
                    one_sided.append(name)
                    worst = math.inf
                    continue
                worst = max(worst, abs(a - b))
            both = sorted(set(first) & set(second) - set(scores.READ_BY_A_TEST))
            beside = 0.0
            for name in both:
                a, b = first[name], second[name]
                if isinstance(a, (int, float)) and isinstance(b, (int, float)):
                    if not (math.isnan(float(a)) or math.isnan(float(b))):
                        beside = max(beside, abs(float(a) - float(b)))
            rows.append(
                {
                    "eye": field,
                    "family": family,
                    "q": q,
                    "instrument_seed": scan["physics"]["instrument_seed"],
                    "answers": kind,
                    "numbers_compared": numbers,
                    "numbers_that_one_scorer_lacks": lacking,
                    "numbers_where_one_scorer_has_no_number": one_sided,
                    "largest_difference": worst,
                    "names_of_the_harness_alone": sorted(set(first) - set(second)),
                    "names_of_the_second_scorer_alone": sorted(set(second) - set(first)),
                    "other_names_of_both": len(both),
                    "largest_difference_in_the_other_names": beside,
                    "second_scorers_masks_are_the_truth_files": all(
                        second_truth["agrees_with_the_file"].values()
                    ),
                }
            )
            largest, compared = max(largest, worst), compared + numbers
            print(
                f"eye {field} {family} q{q}, {kind}: {numbers} numbers by both scorers, "
                f"largest difference {worst:.3g}",
                flush=True,
            )
    found = {
        "script": "followup/reader/two_scorers_by_the_reader.py",
        "cache": str(places.cache_root()),
        "scans": rows,
        "numbers_compared": compared,
        "largest_difference": largest,
        "agree_to_1e-6": largest <= 1e-6
        and not any(r["numbers_that_one_scorer_lacks"] for r in rows),
        "written": places.utc(),
    }
    Path(out).write_text(json.dumps(found, indent=1))
    print(f"{compared} numbers, largest difference {largest:.3g}, agree: {found['agree_to_1e-6']}")
    return 0 if found["agree_to_1e-6"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
