"""Hours and megabytes of the design that the judge would run, from the queue log of 3D-1.

It reads one file, exp1/harness/runs/queue.log (start and end of every job of 3D-1's queue), and
computes. It trains nothing, scores nothing and opens no file of a test eye. Planning numbers:
nothing here says anything about an arm.

Run: nice -n 15 /opt/vev/bin/python -B cost.py   (writes cost.json beside itself)
"""

import json
import re
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG = HERE.parents[1] / "exp1" / "harness" / "runs" / "queue.log"

END = re.compile(r"^(\S+) end\s+(.*) after (\d+) s \(exit (\d+), load ([0-9.]+)\)$")


def jobs_of_the_log() -> dict[str, list[int]]:
    kinds: dict[str, list[int]] = {}
    for line in LOG.read_text().splitlines():
        match = END.match(line)
        if not match:
            continue
        name, seconds = match.group(2), int(match.group(3))
        if name.startswith("train "):
            run = name.split()[1]
            steps = "8000" if run.endswith("_8000") else "4000" if run.endswith("_4000") else "2000"
            kind = f"train {'2D' if run.startswith('2D') else '3D'} {steps}"
        elif name.startswith("thresholds "):
            run = name.split()[1]
            kind = "thresholds " + ("2D" if run.startswith("2D") else "N" if run.startswith("N_") else "3D")
        elif name.startswith("test eyes "):
            run = name.split()[2]
            kind = "test " + ("2D" if run.startswith("2D") else "N" if run.startswith("N_") else "3D")
        else:
            kind = name
        kinds.setdefault(kind, []).append(seconds)
    return kinds


def span(values: list[int]) -> list[float]:
    return [float(min(values)), float(statistics.median(values)), float(max(values))]


def hours(seconds: list[float]) -> list[float]:
    return [round(value / 3600.0, 2) for value in seconds]


def main() -> None:
    kinds = jobs_of_the_log()
    lines = LOG.read_text().splitlines()
    first, last = lines[0].split()[0], lines[-1].split()[0]

    run_4000 = span(kinds["train 3D 4000"])
    run_8000 = span(kinds["train 3D 8000"])
    run_16000 = [2 * value for value in run_8000]  # worked out; no job of 3D-1 was that long
    thresholds_six_scans = span(kinds["thresholds 3D"])
    test_twelve_volumes = span(kinds["test 3D"])
    a_volume = [test_twelve_volumes[0] / 12, test_twelve_volumes[2] / 12]  # least, most
    rules_a_test_volume = kinds["rules: the test eyes"][0] / 12
    rules_search_six_scans = kinds["rules: search on eye 6006"][0]
    rules_against_scorers = kinds["the search of the rules against the two scorers"][0]
    second_scorer_test = kinds["the second scorer"][0]
    second_scorer_thresholds = kinds["the second scorer on the threshold fields"][0]

    # sources outside the log, each named in numbers.md
    field_seconds = [20 + 14.7, 30 + 23.3]  # growth of a field; the truth of a field
    first_scan = [3.9, 11.3]
    further_scan = [1.8, 3.1]
    gate_seconds = 1158.3
    check_before_the_start = 16 * 60

    def making(fields: int, firsts: int, volumes: int) -> list[float]:
        return [
            fields * field_seconds[i] + firsts * first_scan[i] + (volumes - firsts) * further_scan[i]
            for i in (0, 1)
        ]

    # ---- the first step: counts and one long run, on development eyes only
    eyes_first = {"train": 16, "threshold": 2, "development": 4}
    volumes_first = 16 * 6 + 2 * 6 * 2 + 4 * 4  # random of the training eyes; both families; held
    firsts_first = 16 + 2 * 2 + 4
    make_first = making(sum(eyes_first.values()), firsts_first, volumes_first)
    looks = 16  # the long run is scored every 1,000 steps on the 16 development volumes
    scoring_first = [looks * 16 * a_volume[0], looks * 16 * a_volume[1]]
    first_step = [
        make_first[0] + run_16000[0] + scoring_first[0],
        make_first[1] + run_16000[2] + scoring_first[1],
    ]

    # ---- the queue
    seeds, arms = 8, 2
    runs_each_length = seeds * arms
    trainings = [runs_each_length * (run_4000[i] + run_8000[i]) for i in (0, 1, 2)]
    trainings_longer = [runs_each_length * (run_8000[i] + run_16000[i]) for i in (0, 1, 2)]
    trainings_six_seeds = [6 * arms * (run_4000[i] + run_8000[i]) for i in (0, 1, 2)]

    fields_all = 16 + 2 + 4 + 24
    volumes_all = 16 * 6 * 2 + 2 * 6 * 2 + 4 * 4 + 24 * 3
    firsts_all = 16 * 2 + 2 * 2 + 4 + 24
    make_all = making(fields_all, firsts_all, volumes_all)
    gate = [gate_seconds, gate_seconds * volumes_all / 222]  # 222 volumes in 3D-1
    thresholds = [2 * runs_each_length * 2 * thresholds_six_scans[i] for i in (0, 2)]  # 12 scans
    development = [2 * runs_each_length * 16 * a_volume[i] for i in (0, 1)]
    test = [runs_each_length * 72 * a_volume[i] for i in (0, 1)]
    rules = 2 * rules_search_six_scans + 2 * rules_against_scorers + (72 + 16) * rules_a_test_volume
    run_volumes_3d1_test = len(kinds["test 3D"] + kinds["test N"] + kinds["test 2D"]) * 12
    run_volumes_3d1_thr = len(kinds["thresholds 3D"] + kinds["thresholds N"] + kinds["thresholds 2D"]) * 6
    second = (
        second_scorer_test * (runs_each_length * 72 + 2 * runs_each_length * 16) / run_volumes_3d1_test
        + second_scorer_thresholds * (2 * runs_each_length * 12) / run_volumes_3d1_thr
    )
    second_scorer = [second, 2 * second]
    other = [
        make_all[i] + gate[i] + check_before_the_start + thresholds[i] + development[i] + test[i]
        + rules + second_scorer[i] + 180 + 2
        for i in (0, 1)
    ]
    queue = [trainings[0] + other[0], trainings[2] + other[1]]
    queue_longer = [trainings_longer[0] + other[0], trainings_longer[2] + other[1]]
    queue_six = [trainings_six_seeds[0] + other[0] * 0.8, trainings_six_seeds[2] + other[1] * 0.8]

    # ---- megabytes kept (sizes: the harness's README, section 3; the feasibility review, 2.3)
    megabytes = {
        "volumes": [volumes_all * 1.1, volumes_all * 1.4],
        "truth_of_the_fields": [fields_all * 1.3, fields_all * 1.5],
        "answers_on_the_threshold_eyes": [2 * runs_each_length * 12 * 0.17, 2 * runs_each_length * 12 * 0.36],
        "answers_on_the_test_eyes": [runs_each_length * 72 * 0.17, runs_each_length * 72 * 0.36],
        "answers_of_the_rules_on_the_test_volumes": [72 * 2.0, 72 * 2.0],
        "weights_and_records": [2 * runs_each_length * 0.45, 2 * runs_each_length * 0.45],
        "protocol_gate_reading_as_in_3D_1": [100.0, 140.0],
    }
    megabytes_sum = [sum(value[i] for value in megabytes.values()) for i in (0, 1)]

    result = {
        "what": "hours and megabytes of the design that the judge would run; planning numbers from the "
        "seconds of 3D-1's queue, where trainings ran at nice 5 with two threads, one at a time",
        "queue_log": {"first_line": first, "last_line": last, "jobs_ended": sum(len(v) for v in kinds.values())},
        "seconds_from_the_log": {
            "training_3D_4000_least_median_most": run_4000,
            "training_3D_8000_least_median_most": run_8000,
            "training_3D_16000_worked_out_as_twice_8000": run_16000,
            "thresholds_3D_six_scans_least_median_most": thresholds_six_scans,
            "test_3D_twelve_volumes_least_median_most": test_twelve_volumes,
            "a_volume_scored_least_most": [round(value, 2) for value in a_volume],
            "rules_a_test_volume": rules_a_test_volume,
        },
        "the_first_step": {
            "eyes": eyes_first,
            "volumes": volumes_first,
            "hours_making": hours(make_first),
            "hours_one_run_of_16000_steps": hours([run_16000[0], run_16000[2]]),
            "hours_scoring_it_16_times_on_16_volumes": hours(scoring_first),
            "hours": hours(first_step),
        },
        "the_queue": {
            "trainings": {"of_4000_steps": runs_each_length, "of_8000_steps": runs_each_length},
            "steps": runs_each_length * 12000,
            "hours_trainings_least_median_most": hours(trainings),
            "fields": fields_all,
            "volumes": volumes_all,
            "hours_making": hours(make_all),
            "hours_gate": hours(gate),
            "hours_check_before_the_start": round(check_before_the_start / 3600, 2),
            "hours_thresholds": hours(thresholds),
            "hours_development_eyes": hours(development),
            "hours_test_eyes": hours(test),
            "hours_rules": round(rules / 3600, 2),
            "hours_second_scorer": hours(second_scorer),
            "hours_everything_but_trainings": hours(other),
            "hours": hours(queue),
            "longest_job_minutes": round(run_8000[2] / 60, 1),
        },
        "the_longer_form_8000_and_16000_steps": {
            "hours_trainings_least_median_most": hours(trainings_longer),
            "hours": hours(queue_longer),
            "longest_job_minutes": round(run_16000[2] / 60, 1),
        },
        "with_six_seeds": {"hours_trainings_least_median_most": hours(trainings_six_seeds), "hours": hours(queue_six)},
        "megabytes_kept": {key: [round(v) for v in value] for key, value in megabytes.items()},
        "megabytes_kept_sum": [round(value) for value in megabytes_sum],
        "if_trainings_lose_their_priority": {
            "seconds_a_step_measured_at_nice_15_under_load": [1.67, 1.94],
            "hours_of_the_trainings": [round(runs_each_length * 12000 * pace / 3600) for pace in (1.67, 1.94)],
        },
    }
    (HERE / "cost.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
