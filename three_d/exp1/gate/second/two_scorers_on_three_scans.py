"""The two scorers of experiment 3D-1 held against each other on three made scans, by the
second gate: eye 6001 (random, scan 0, instrument seed 600100), eye 6004 (held, scan 0,
seed 600400) and eye 6006 (the scan without tails, scan 1, seed 600601), as the cache of a
few volumes holds them (simulated prototype eyes; flow not solved).

    two_scorers_on_three_scans.py OUT_DIRECTORY

The answers are no method's: they are the truth of the field moved by one place, with marks
by chance from numpy.random.default_rng([20261205, 77, field]). So no score of a method on
an eye is made. The harness's scorer runs here; the second scorer runs as the queue runs
it, by its command line on the saved answers, and makes "the scan could show" itself from
the instrument's cells. Only this is printed and written: how many numbers were compared,
the largest difference, and the names of what differs. No value of a score.
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

EXP = Path(__file__).resolve().parents[2]
HARNESS = EXP / "harness"
sys.path.insert(0, str(HARNESS))
os.environ["EXP3D_CACHE"] = str(HARNESS / "cache_few")
import data  # noqa: E402
import freeze  # noqa: E402
import places  # noqa: E402
import scores  # noqa: E402

SCANS = ((6001, "random", 0), (6004, "held", 0), (6006, "random_notail", 1))


def moved(array: np.ndarray, axis: int) -> np.ndarray:
    out = np.zeros_like(array)
    index = [slice(None)] * array.ndim
    source = [slice(None)] * array.ndim
    index[axis], source[axis] = slice(1, None), slice(None, -1)
    out[tuple(index)] = array[tuple(source)]
    return out


def answers_of(field: int, truth: dict[str, np.ndarray], tail: np.ndarray) -> dict[str, np.ndarray]:
    rng = np.random.default_rng([20261205, 77, field])
    shape = truth["klass"].shape
    of_class = truth["klass"] > 0
    return {
        "lumen_l": moved(of_class, 2) | (rng.random(shape) < 0.02),
        "lumen_u": moved(of_class, 0) | (rng.random(shape) < 0.05),
        "artery": moved(truth["k"] == 1, 1) ^ (rng.random(shape) < 0.3),
        "tail": moved(tail, 1),
        "p_lumen": moved(truth["label_lumen"], 0) | (rng.random(shape[1:]) < 0.1),
        "p_large": moved(truth["label_large"], 1),
        "p_capillary": moved(truth["label_capillary"], 0),
        "artery_2d": moved(truth["k2"] == 1, 1) ^ (rng.random(shape[1:]) < 0.3),
    }


def main(out: Path) -> int:
    answers = out / "answers_made_up"
    answers.mkdir(parents=True, exist_ok=True)
    first: dict[str, dict[str, float]] = {}
    for field, family, q in SCANS:
        truth = data.truth(field, "threshold")
        scan = data.volume(field, family, q, "threshold")
        made = answers_of(field, truth, scan["tail"])
        name = f"{family}_field{field}_q{q}"
        data.save_answers(answers / f"{name}.npz", made)
        first[name] = scores.score_volume(made, truth, scan["tail"])
    second_path = out / "second_scorer_sealed_not_read.json"
    env = dict(os.environ, PYTHONPATH=str(places.INSTRUMENT_SRC), OMP_NUM_THREADS="2")
    cache = places.cache_root()
    done = subprocess.run(
        ["nice", "-n", "15", places.PYTHON_INSTRUMENT, "-B", "scores_second.py"]
        + ["--truth", str(cache / "truth"), "--out", str(second_path)]
        + ["--cells", str(places.NETWORKS), "--volumes", str(cache / "volumes")]
        + ["--tubes", str(cache / "tubes"), "--answers", str(answers)],
        cwd=HARNESS, env=env, capture_output=True, text=True, timeout=900,
    )
    if done.returncode:
        print("the second scorer failed:", done.stderr[-500:])
        return 1
    second = json.loads(second_path.read_text())
    by_harness = freeze.compared({str(answers): first}, second)
    mine = {"compared": 0, "both_no_number": 0, "largest": 0.0, "differ": [], "one_alone": []}
    for name, numbers in first.items():
        other = second["answers"][str(answers)][name]
        for score in scores.READ_BY_A_TEST + scores.BESIDE_E:
            if (score in numbers) != (score in other):
                mine["one_alone"].append(f"{name}: {score}")
                continue
            if score not in numbers:
                continue
            a, b = float(numbers[score]), float(other[score])
            mine["compared"] += 1
            if math.isnan(a) and math.isnan(b):
                mine["both_no_number"] += 1
            elif math.isnan(a) or math.isnan(b) or abs(a - b) > 1e-6:
                mine["differ"].append(f"{name}: {score}")
            else:
                mine["largest"] = max(mine["largest"], abs(a - b))
    found = {
        "scans": [f"eye {f}, {fam}, scan {q}, instrument seed {100 * f + q}" for f, fam, q in SCANS],
        "answers": "the truth moved by one place with marks by chance, generator [20261205, 77, field]; no method's",
        "by_the_harness_own_comparison": {
            key: by_harness[key]
            for key in ("numbers_compared", "largest_difference", "agree_to_1e-6", "disagreements",
                        "directories_without_a_second_score", "beside_e_read_by_no_rule")
        },
        "names_apart_by_the_harness_own_comparison": [
            f"{one['volume']}: {one['score']}" for one in by_harness["numbers_apart"]
        ],
        "by_the_gates_own_comparison": mine,
        "shown_in_the_second_scorer": second["shown"],
        "masks_of_the_second_scorer_agree_with_the_truth_files": second["masks_agree_with_the_truth_files"],
        "scores_given_by_the_harness_a_volume": {name: len(numbers) for name, numbers in first.items()},
    }
    (out / "two_scorers_on_three_scans.json").write_text(json.dumps(found, indent=1))
    print(json.dumps(found, indent=1))
    return 0 if by_harness["agree_to_1e-6"] and not mine["differ"] and not mine["one_alone"] else 1


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
