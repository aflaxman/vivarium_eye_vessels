"""A trial of the two jobs of the queue that hold the two scorers against each other on the
threshold fields before any test eye is read (addendum 2, section 2), run as the queue
runs them, on made-up answers.

    PYTHONPATH=../../src_octa/src /opt/vev/bin/python -B trial_threshold_fields.py OUT_DIRECTORY

The fields are eye 6006 (the scans of ``harness/cache_few``: random q 0, the scan q 1
without tails) and tube field 7006 (random q 0); instrument seeds 100 e + q. The answers
are no method's: they are the truth of the field moved by one sample, one row or one
column. The harness's scorer scores them into made-up records, the second scorer scores
the saved answers by itself, with "the scan could show" made from the instrument's cells,
and the comparison says whether the two agree. Nothing is printed but counts, names and
the largest difference of the two scorers. No test eye is opened.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np

EXP = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(EXP / "harness"))
out = Path(sys.argv[1]).resolve()
runs = out / "runs"
os.environ["EXP3D_CACHE"] = str(EXP / "harness" / "cache_few")
os.environ["EXP3D_RUNS"] = str(runs)

import data  # noqa: E402
import freeze  # noqa: E402
import places  # noqa: E402
import run_queue  # noqa: E402
import scores  # noqa: E402

places.guard("train")
if runs.exists():
    raise SystemExit(f"{runs} exists already: a trial writes into a place of its own.")

# arm, tag of the threshold set, and the scans (field, family, q) that it "answered"
SETS = (
    ("R", "own", ((6006, "random", 0),)),
    ("R0", "own", ((6006, "random", 0), (6006, "random_notail", 1))),
    ("N", "own", ((7006, "random", 0),)),
    ("N", "eye6006", ((6006, "random", 0),)),
    ("2D-V", "own", ((6006, "random", 0),)),
    ("2D-P", "own", ((6006, "picture", 0),)),
)


def made_up_answer(truth: dict[str, np.ndarray], three: bool) -> dict[str, np.ndarray]:
    """The truth moved by one place: marks that hit, miss and lie beside the vessels."""
    answer = {
        "p_lumen": np.roll(truth["label_lumen"], 1, axis=1),
        "p_large": np.roll(truth["label_large"], 1, axis=1),
        "p_capillary": np.roll(truth["label_capillary"], 1, axis=1),
        "artery_2d": np.roll(truth["k2"] == 1, 1, axis=0),
    }
    if three:
        lumen = np.roll(truth["klass"] > 0, 1, axis=0)
        answer.update(
            lumen_l=lumen,
            lumen_u=np.roll(lumen, 1, axis=2),
            artery=np.roll(truth["klass"] == 1, 1, axis=0),
            tail=np.zeros(lumen.shape, dtype=bool),
        )
    return answer


records: dict[str, dict] = {}
for arm, tag, scans in SETS:
    run = runs / f"{arm}_s0"
    per_volume = {}
    for field, family, q in scans:
        truth = data.truth(field, "threshold")
        three = arm in places.ARMS_3D
        tail = data.volume(field, family, q, "threshold")["tail"] if three else None
        answer = made_up_answer(truth, three)
        name = f"{family}_field{field}_q{q}.npz"
        data.save_answers(run / f"answers_{tag}" / name, answer)
        per_volume[name] = scores.score_volume(answer, truth, tail)
    record = records.setdefault(arm, {"arm": arm, "threshold": {}})
    record["threshold"][tag] = {"per_volume": per_volume}
    (run / "record.json").write_text(json.dumps(record))

of_runs = [runs / f"{arm}_s0" for arm in records]
jobs = run_queue.scorers_on_the_threshold_fields(of_runs, step_11=False)
found: dict = {
    "what": "trial of the two scorers on the threshold fields, on made-up answers: eye 6006 "
    "(random q 0, without tails q 1; seeds 600600, 600601) and tube field 7006 (random q 0; "
    "seed 700600), harness/cache_few; script followup/hold2/trial_threshold_fields.py",
    "began": places.utc(),
    "directories_of_answers": 0,
    "jobs": [],
}
for one in jobs:
    code = run_queue.run_job(one, trial=True)
    found["jobs"].append({"name": one["name"], "kind": one["kind"], "exit": code})
second_path = runs / freeze.THRESHOLD_SECOND
if second_path.exists():
    second = json.loads(second_path.read_text())
    found["shown_in_the_second_scorer"] = second.get("shown")
    found["masks_agree_with_the_truth_files"] = second.get("masks_agree_with_the_truth_files")
verdict = freeze.threshold_verdict(runs)
if verdict is not None:
    two = verdict["two_scorers"]
    found.update(
        agree=verdict["agree"],
        directories_of_answers=len(verdict["directories"]),
        numbers_compared=two.get("numbers_compared"),
        largest_difference=two.get("largest_difference"),
        disagreements=[
            {key: one[key] for key in ("run", "volume", "score", "difference")}
            for one in two.get("numbers_apart", [])
        ],
        directories_without_a_second_score=two.get("directories_without_a_second_score"),
        beside_e_read_by_no_rule=two.get("beside_e_read_by_no_rule"),
    )
found["a_job_on_the_test_eyes_would_be_refused_because"] = run_queue.step_9_refusal(
    {"name": "test eyes R_s0", "kind": "test", "arm": "R", "seed": 0, "steps": 2000}
)
found["ended"] = places.utc()
(out / "trial_threshold_fields.json").write_text(json.dumps(found, indent=1))
print(json.dumps(found, indent=1))
