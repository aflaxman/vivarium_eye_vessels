"""Time one real training step and one evaluation of a test volume (the protocol's
blank 7), and write the plan of the queue from them.

    time_step.py [--steps 30]       # writes timing.json and queue_plan.json

A real step: the loader of ``train.py`` (windows of cached volumes with their changes),
the network, the three losses and AdamW, for arm R (3D) and arm 2D-V (2D), seed 0, with
the generator ``[arm, 0]``. An evaluation: one volume through the 3D network (forward),
its marks, every score, the answers written as packed bits, and the search of the two
lumen thresholds. The volume is the held scan 0 of the threshold eye 6006: it has the
size and the form of a test volume, and no test eye is read before the queue's own test
step. Each time is
given by the clock and as processor seconds of this process, with the load of the machine
beside it: three other runs share the four processors, so the clock alone says little.

The plan multiplies these by the numbers of steps and volumes of the protocol. The rules
are timed here too, on the same held scan of eye 6006: the search of all seven on one
scan, and the marks and scores of the 28 choices on one volume. The times of the cache
are read from the log of the cache of a few volumes where it exists. Nothing is trained to an end here
and no score is printed.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import statistics
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

import numpy as np

import data
import evaluate
import nets
import places
import scores
import train

import torch  # noqa: E402

EYE, Q = places.EYE_THRESHOLD, 0


def timed_steps(
    arm: str, steps: int, fields: tuple[int, ...], scans: tuple[int, ...]
) -> dict[str, Any]:
    held = train.load_set(arm, fields, scans)
    train.set_seed(0)
    rng = np.random.default_rng(train.generator_seed(arm, 0))
    net = nets.build(arm)
    net.train()
    optimiser = torch.optim.AdamW(
        net.parameters(), lr=train.RATE, weight_decay=train.WEIGHT_DECAY
    )
    clock, cpu, loader = [], [], []
    for step in range(steps + 3):
        t0, c0 = time.perf_counter(), time.process_time()
        given = train.batch(rng, held)
        t1 = time.perf_counter()
        optimiser.zero_grad(set_to_none=True)
        train.losses(train.forward(net, given["x"]), given)["total"].backward()
        optimiser.step()
        if step >= 3:
            clock.append(time.perf_counter() - t0)
            cpu.append(time.process_time() - c0)
            loader.append(t1 - t0)
    return {
        "arm": arm,
        "seed": 0,
        "fields": list(fields),
        "scans": list(scans),
        "window": [places.SAMPLES] * (held.dims - 2) + [train.WINDOW[held.dims]] * 2,
        "batch": train.BATCH[held.dims],
        "parameters": nets.parameters(net),
        "steps_timed": steps,
        "step_s_median": round(statistics.median(clock), 4),
        "step_s_least_greatest": [round(min(clock), 4), round(max(clock), 4)],
        "step_processor_s_median": round(statistics.median(cpu), 4),
        "loader_s_median": round(statistics.median(loader), 4),
    }


def timed_evaluation() -> dict[str, Any]:
    """One held volume of the threshold eye through an untrained 3D network: forward,
    marks, scores and the writing of the answers. The scores are thrown away."""
    train.set_seed(0)
    net = nets.build("R").eval()
    truth = data.truth(EYE, "threshold")
    began = time.perf_counter()
    rows, runs = scores.false_rows(truth["klass"]), scores.runs_of(truth["k"])
    once_a_field = time.perf_counter() - began
    scan = data.volume(EYE, places.TEST_FAMILY, Q, "threshold")
    cuts = {"L": 0.5, "U": 0.5, "P.lumen": 0.5, "P.large": 0.5, "P.capillary": 0.5}
    helper = evaluate.depth_over_width_function()
    t0, c0 = time.perf_counter(), time.process_time()
    found = evaluate.predict(net, scan["volume"])
    t1 = time.perf_counter()
    answer = evaluate.marks_of(found, evaluate.projected(found), cuts)
    with tempfile.TemporaryDirectory(dir=places.HARNESS) as scratch:
        data.save_answers(Path(scratch) / "answer.npz", answer)
        weight = (Path(scratch) / "answer.npz").stat().st_size
    t2 = time.perf_counter()
    scores.score_volume(answer, truth, scan["tail"], rows, runs)
    scores.area_under_precision_recall(found["lumen"], truth)
    evaluate.r2_numbers(answer["lumen_l"], truth, helper)
    t3, c3 = time.perf_counter(), time.process_time()
    began = time.perf_counter()
    for cut in places.THRESHOLDS:
        marks = found["lumen"] >= cut
        scores.lumen_rows(marks, truth, rows)
        scores.lumen_rows(marks, truth, rows, truth["under"])
    search = time.perf_counter() - began
    return {
        "eye": EYE,
        "family": places.TEST_FAMILY,
        "q": Q,
        "network": "arm R, seed 0, not trained",
        "forward_s": round(t1 - t0, 3),
        "marks_and_answers_file_s": round(t2 - t1, 3),
        "scores_s": round(t3 - t2, 3),
        "one_volume_s": round(t3 - t0, 3),
        "one_volume_processor_s": round(c3 - c0, 3),
        "rows_and_runs_once_a_field_s": round(once_a_field, 3),
        "search_of_two_thresholds_on_one_volume_s": round(search, 3),
        "bytes_of_the_answers_file": weight,
    }


def timed_rules() -> dict[str, Any]:
    """The seven rules on the held scan 0 of eye 6006: the search of every number, then
    the marks and the scores of the 28 choices on that volume. The numbers and the scores
    are thrown away."""
    import rules

    began = time.perf_counter()
    found = rules.search(EYE, places.TEST_FAMILY, (Q,))
    search = time.perf_counter() - began
    truth = data.truth(EYE, "threshold")
    rows = scores.false_rows(truth["klass"])
    volume = data.volume(EYE, places.TEST_FAMILY, Q, "threshold")["volume"]
    began = time.perf_counter()
    for rule in rules.RULES:
        for number in rules.NUMBERS:
            marks = rules.marks(rule, found[f"rule{rule}"][number]["numbers"], volume)
            scores.score_volume(
                {"lumen_l" if number.startswith("L") else "lumen_u": marks}, truth, None, rows
            )
    return {
        "eye": EYE,
        "family": places.TEST_FAMILY,
        "q": Q,
        "search_one_scan_s": round(search, 1),
        "marks_and_scores_of_28_choices_on_one_volume_s": round(
            time.perf_counter() - began, 1
        ),
        "choices_searched": sum(
            found[f"rule{rule}"]["choices_searched"] for rule in rules.RULES
        ),
    }


def plan(timing: dict[str, Any]) -> dict[str, Any]:
    """The jobs of the queue in order with the minutes of each, from the times measured:
    by the clock under the load that was there, and from processor seconds over two
    threads, which is nearer to what a job takes on a machine of its own (under load the
    processor seconds are inflated too, so it is no lower bound)."""
    step3, step2 = timing["step_3d"], timing["step_2d"]
    one, rules = timing["evaluation"], timing.get("rules") or {}

    def minutes(seconds: float) -> float:
        return round(seconds / 60.0, 1)

    def both(clock: float, processor: float) -> dict[str, float]:
        return {
            "clock_under_this_load": minutes(clock),
            "from_processor_time": minutes(processor / 2),
        }

    def times(pair: dict[str, float], factor: float) -> dict[str, float]:
        return {name: round(factor * value, 1) for name, value in pair.items()}

    train3 = both(2000 * step3["step_s_median"], 2000 * step3["step_processor_s_median"])
    train2 = both(2000 * step2["step_s_median"], 2000 * step2["step_processor_s_median"])
    threshold = 6 * (
        2 * one["forward_s"]
        + 2.5 * one["search_of_two_thresholds_on_one_volume_s"]
        + one["scores_s"]
    )
    test = both(16 * one["one_volume_s"], 16 * one["one_volume_processor_s"])
    search = minutes(6 * rules.get("search_one_scan_s", float("nan")))
    apply = minutes(
        12 * rules.get("marks_and_scores_of_28_choices_on_one_volume_s", float("nan"))
    )
    jobs = [
        {
            "job": "before the queue: the cache (222 volumes, 14 truth files)",
            "count": 1,
            "minutes_each": timing.get("cache_minutes_estimate"),
        },
        {
            "job": "before the queue: the gate, with C1 to C5 on eye 6006",
            "count": 1,
            "minutes_each": "not timed (its trial trainings on a few volumes: gate/gate_few.json)",
        },
        {
            "job": "rules: search on the six held scans of eye 6006",
            "count": 1,
            "minutes_each": search,
        },
        {
            "job": "2D-V and 2D-P, seeds 0 to 2 (2,000 steps)",
            "count": 6,
            "minutes_each": train2,
        },
        {
            "job": "seed 0 of R, H, N, Z, X, R0 (2,000 steps)",
            "count": 6,
            "minutes_each": train3,
        },
        {
            "job": "twins with 4,000 steps of seed 0: R, H, N, Z, X, R0",
            "count": 6,
            "minutes_each": times(train3, 2),
        },
        {
            "job": "twins with 4,000 steps of seed 0: 2D-V, 2D-P",
            "count": 2,
            "minutes_each": times(train2, 2),
        },
        {"job": "seed 1 of R, H, N, Z, X, R0", "count": 6, "minutes_each": train3},
        {"job": "seed 2 of R, H, N, Z, X, R0", "count": 6, "minutes_each": train3},
        {
            "job": "thresholds of a 3D run (6 volumes; arm N twice)",
            "count": 21,
            "minutes_each": minutes(threshold),
        },
        {
            "job": "rules: 28 choices on the 12 main test volumes",
            "count": 1,
            "minutes_each": apply,
        },
        {
            "job": "test eyes of a 3D run (12 main volumes and 4 of its own family; arm N twice)",
            "count": 21,
            "minutes_each": test,
        },
        {
            "job": "thresholds and test eyes of a 2D run",
            "count": 6,
            "minutes_each": "under 1 (not timed)",
        },
        {
            "job": "the second scorer (with the instrument's cells for two eyes) and the freeze",
            "count": 1,
            "minutes_each": "not timed",
        },
    ]
    totals = {}
    for name in train3:
        totals[name] = round(
            6 * train2[name]
            + 18 * train3[name]
            + 12 * train3[name]
            + 4 * train2[name]
            + 21 * minutes(threshold)
            + 21 * test[name]
            + (search if search == search else 0.0)
            + (apply if apply == apply else 0.0),
        )
    return {
        "jobs_in_order": jobs,
        "total_minutes": totals,
        "not_in_the_total": (
            "the cache, the gate, the second scorer, the freeze, the 2D runs' thresholds and test, and what follows "
            "if an arm is not trained out: three seeds with 4,000 steps of every arm of its readings and a twin "
            "with 8,000 steps"
        ),
        "cut_first_if_time_runs_out": [
            "1 the own-family test volumes (4 of the 16 volumes of a test job)",
            "2 2D-P (3 trainings and its twin; it changes no word of stage S)",
            "3 arm X (3 trainings and its twin; S3 can then not pass, a fail stands)",
            "4 arm R0 (3 trainings and its twin; it enters no reading of stage S)",
            "5 seeds 1 and 2 of Z (S3 is then not decided)",
            "6 seeds 1 and 2 of N (S4 is then not decided)",
        ],
        "never_cut": "three seeds of R and of H, their twins, the rules, 2D-V; never fewer steps or a smaller window for some arms only",
        "when": "nothing is cut unless harness/budget.txt holds a number of hours before the queue starts; a cut is decided before the first job on the test eyes, never after",
        "load_average_when_timed": timing["load_average"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--steps", type=int, default=30)
    args = parser.parse_args()
    places.guard("train")
    started = places.utc()
    cached = sorted(
        int(path.stem.split("_q")[1])
        for path in (places.cache_root() / "volumes" / "random").glob("field6001_q*.npz")
    )
    timing: dict[str, Any] = {
        "script": "harness/time_step.py",
        "started": started,
        "threads": torch.get_num_threads(),
        "torch": torch.__version__,
        "cache": str(places.cache_root()),
        "load_average_before": list(os.getloadavg()),
        "step_3d": timed_steps("R", args.steps, (6001,), tuple(cached)),
        "step_2d": timed_steps("2D-V", args.steps, (6001,), tuple(cached)),
        "evaluation": timed_evaluation(),
    }
    timing["load_average"] = list(os.getloadavg())
    timing["rules"] = timed_rules()
    cache_log = places.HARNESS / "make_cache_few_addendum_1.log"
    if not cache_log.exists():
        cache_log = places.HARNESS / "make_cache_few.log"
    if cache_log.exists():
        text = cache_log.read_text()
        truths = [float(v) for v in re.findall(r"truth in ([\d.]+) s", text)]
        scans = [float(v) for v in re.findall(r"q\d: ([\d.]+) s", text)]
        if truths and scans:
            timing["cache_trial_s"] = {
                "truth_of_a_field_median": statistics.median(truths),
                "a_scan_median": statistics.median(scans),
            }
            timing["cache_minutes_estimate"] = round(
                (14 * statistics.median(truths) + 222 * statistics.median(scans) + 14 * 5)
                / 60.0,
                1,
            )
    timing["finished"] = places.utc()
    before = places.HARNESS / "timing.json"
    if before.exists():
        held = json.loads(before.read_text())
        timing["earlier_measurements"] = held.pop("earlier_measurements", []) + [
            {
                "started": held.get("started"),
                "load_average": held.get("load_average"),
                "step_3d_s_median": held.get("step_3d", {}).get("step_s_median"),
                "step_3d_processor_s_median": held.get("step_3d", {}).get(
                    "step_processor_s_median"
                ),
                "step_2d_s_median": held.get("step_2d", {}).get("step_s_median"),
                "one_volume_s": held.get("evaluation", {}).get("one_volume_s"),
                "forward_s": held.get("evaluation", {}).get("forward_s"),
                "bytes_of_the_answers_file": held.get("evaluation", {}).get(
                    "bytes_of_the_answers_file"
                ),
            }
        ]
    (places.HARNESS / "timing.json").write_text(json.dumps(timing, indent=1))
    (places.HARNESS / "queue_plan.json").write_text(json.dumps(plan(timing), indent=1))
    print(
        json.dumps(
            {
                k: timing[k]
                for k in ("step_3d", "step_2d", "evaluation", "rules", "load_average")
            },
            indent=1,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
