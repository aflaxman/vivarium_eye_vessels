"""The hours of the memo, worked out again from my own reading of 3D-1's queue log.

Reads queue_read.json of this folder (made by queue_read.py from exp1/harness/runs/queue.log) and
computes. It trains nothing, scores nothing and opens no file of an eye. Seconds that are not in
the queue log are named with their file where they are set.

Run: nice -n 15 /opt/vev/bin/python -B hours_again.py   (writes hours_again.json beside itself)
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
KINDS = json.loads((HERE / "queue_read.json").read_text())["kinds"]


def least_most(kind: str) -> tuple[float, float]:
    return float(KINDS[kind]["least"]), float(KINDS[kind]["most"])


T4 = least_most("train 3D 4000")
T8 = least_most("train 3D 8000")
T16 = (2 * T8[0], 2 * T8[1])  # no job of 3D-1 was that long: worked out
THRESHOLDS_SIX_SCANS = least_most("thresholds 3D")
TEST_JOB = least_most("test 3D")  # a job on the test eyes: 12 or 16 volumes
VOLUME_SCORED = (TEST_JOB[0] / 12, TEST_JOB[1] / 12)  # the memo's cost.py divides by 12
RULES_TEST = float(KINDS["rules: the test eyes"]["sum"])  # 12 volumes
RULES_SEARCH = float(KINDS["rules: search on eye 6006"]["sum"])
RULES_AGAINST = float(KINDS["the search of the rules against the two scorers"]["sum"])
SECOND = float(KINDS["the second scorer"]["sum"])
SECOND_THRESHOLDS = float(KINDS["the second scorer on the threshold fields"]["sum"])
FREEZE = float(KINDS["the freeze"]["sum"])

# not in the queue log
GATE = 1158.3  # exp1/gate/gate.json, key seconds (222 volumes)
CHECK_BEFORE_START = 16 * 60  # exp1/COORDINATOR.md, record of 13:06 UTC: 12:49:14 to 13:05:19
GROWTH = (20.0, 30.0)  # package/what_it_can_supply.md, 1.2
TRUTH = (14.72, 23.3)  # package/contact_b.json, seconds_truth; make_cache.log as 3.3 quotes it
FIRST_SCAN = (3.9, 11.25)  # make_cache.log, last line; contact_b.json, seconds_first_scan
FURTHER_SCAN = (1.8, 3.06)  # make_cache.log, last line; contact_b.json, seconds_a_further_scan


def h(seconds: float) -> float:
    return round(seconds / 3600.0, 2)


def making(fields: int, firsts: int, volumes: int) -> tuple[float, float]:
    return tuple(
        fields * (GROWTH[i] + TRUTH[i]) + firsts * FIRST_SCAN[i] + (volumes - firsts) * FURTHER_SCAN[i]
        for i in (0, 1)
    )


def option_1() -> dict:
    """The smallest change, by the rows of its own table (design_smallest/design.md, section 6)."""
    networks = tuple(8 * (a + b + 3.9 + 5 * 1.8) for a, b in ((25, 18), (30, 24)))
    trainings = tuple(10 * T4[i] + 10 * T8[i] for i in (0, 1))
    thresholds_and_development = tuple(
        20 * THRESHOLDS_SIX_SCANS[i] + 20 * TEST_JOB[i] for i in (0, 1)
    )
    rules_and_test = tuple(4 * RULES_TEST + 10 * 4 * TEST_JOB[i] for i in (0, 1))
    second_and_freeze = (2 * SECOND_THRESHOLDS + SECOND + FREEZE, 2 * SECOND_THRESHOLDS + 2 * SECOND + FREEZE)
    table = tuple(
        networks[i] + GATE + trainings[i] + thresholds_and_development[i] + rules_and_test[i] + second_and_freeze[i]
        for i in (0, 1)
    )
    left_out = CHECK_BEFORE_START + 179.0  # the check before the start; the two makings of the reading
    return {
        "hours_trainings": [h(v) for v in trainings],
        "hours_by_the_rows_of_its_table": [h(v) for v in table],
        "hours_with_the_check_before_the_start_and_the_makings": [h(v + left_out) for v in table],
        "the_memo_says": "11 to 13 machine hours",
    }


def option_2() -> dict:
    # the first step: 16 training eyes of 6 scans, 2 threshold eyes of 6 scans in two families,
    # 4 development eyes of 4 scans; one run of 16,000 steps scored every 1,000 steps on 16 volumes
    fields = 16 + 2 + 4
    volumes = 16 * 6 + 2 * 6 * 2 + 4 * 4
    firsts = 16 + 2 * 2 + 4
    make_first = making(fields, firsts, volumes)
    scoring = tuple(16 * 16 * VOLUME_SCORED[i] for i in (0, 1))
    first_step = tuple(make_first[i] + T16[i] + scoring[i] for i in (0, 1))
    # what the memo's cost.py does not count in the first step (my additions, each named)
    thresholds_every_look = tuple(16 * 2 * THRESHOLDS_SIX_SCANS[i] for i in (0, 1))  # a Dice needs a threshold
    checks_as_the_gate = (0.0, GATE * volumes / 222)  # 'the maker's checks are run in both families'
    first_step_with_more = tuple(
        first_step[i] + thresholds_every_look[i] + checks_as_the_gate[i] for i in (0, 1)
    )

    # the queue: 8 seeds x 2 arms, each at 4,000 and at 8,000 steps
    runs = 16
    trainings = tuple(runs * (T4[i] + T8[i]) for i in (0, 1))
    trainings_longer = tuple(runs * (T8[i] + T16[i]) for i in (0, 1))
    fields_all = 16 + 2 + 4 + 24
    volumes_all = 16 * 6 * 2 + 2 * 6 * 2 + 4 * 4 + 24 * 3
    firsts_all = 16 * 2 + 2 * 2 + 4 + 24
    make_all = making(fields_all, firsts_all, volumes_all)
    gate = (GATE, GATE * volumes_all / 222)
    thresholds = tuple(2 * runs * 2 * THRESHOLDS_SIX_SCANS[i] for i in (0, 1))
    development = tuple(2 * runs * 16 * VOLUME_SCORED[i] for i in (0, 1))
    test = tuple(runs * 72 * VOLUME_SCORED[i] for i in (0, 1))
    rules = 2 * RULES_SEARCH + 2 * RULES_AGAINST + (72 + 16) * RULES_TEST / 12
    volumes_scored_3d1_test = 42 * 12
    volumes_scored_3d1_thresholds = 42 * 6
    second_low = (
        SECOND * (runs * 72 + 2 * runs * 16) / volumes_scored_3d1_test
        + SECOND_THRESHOLDS * (2 * runs * 12) / volumes_scored_3d1_thresholds
    )
    second = (second_low, 2 * second_low)
    other = tuple(
        make_all[i] + gate[i] + CHECK_BEFORE_START + thresholds[i] + development[i] + test[i] + rules
        + second[i] + 180 + FREEZE
        for i in (0, 1)
    )
    queue = tuple(trainings[i] + other[i] for i in (0, 1))
    longer = tuple(trainings_longer[i] + other[i] for i in (0, 1))
    steps = runs * (4000 + 8000)
    return {
        "the_first_step": {
            "fields": fields,
            "volumes": volumes,
            "hours_making": [h(v) for v in make_first],
            "hours_one_run_of_16000_steps_worked_out": [h(v) for v in T16],
            "hours_scoring_16_looks_on_16_volumes": [h(v) for v in scoring],
            "hours": [h(v) for v in first_step],
            "the_memo_says": "about 2 machine hours; two hours",
            "not_counted_by_the_memo_hours_thresholds_at_every_look": [h(v) for v in thresholds_every_look],
            "not_counted_by_the_memo_hours_the_makers_checks_if_they_cost_as_the_gate": [h(v) for v in checks_as_the_gate],
            "hours_with_both": [h(v) for v in first_step_with_more],
            "hours_of_the_run_without_priority_1.67_and_1.94_s_a_step": [h(16000 * 1.67), h(16000 * 1.94)],
        },
        "the_queue": {
            "trainings": 2 * runs,
            "steps": steps,
            "fields": fields_all,
            "volumes": volumes_all,
            "hours_trainings": [h(v) for v in trainings],
            "hours_everything_else": [h(v) for v in other],
            "hours": [h(v) for v in queue],
            "the_memo_says": "then 18 to 22",
            "hours_of_the_trainings_without_priority_1.67_and_1.94_s_a_step": [
                round(steps * 1.67 / 3600), round(steps * 1.94 / 3600)],
        },
        "the_longer_form": {
            "hours_trainings": [h(v) for v in trainings_longer],
            "hours": [h(v) for v in longer],
            "the_memo_says": "32 to 38 hours",
        },
    }


def main() -> None:
    result = {
        "what": "the hours of the memo worked out again from queue.log of 3D-1; planning numbers, no finding about an arm",
        "seconds": {
            "train_3D_4000_least_most": T4,
            "train_3D_8000_least_most": T8,
            "train_3D_16000_worked_out": T16,
            "thresholds_3D_six_scans_least_most": THRESHOLDS_SIX_SCANS,
            "a_job_on_the_test_eyes_least_most": TEST_JOB,
        },
        "option_1": option_1(),
        "option_2": option_2(),
        "the_fall_of_the_main_arm": {
            "ratio_2000_to_4000": 0.9473983504001829,
            "ratio_4000_to_8000": 0.9474119908786526,
            "fall_percent": [round(100 * (1 - 0.9473983504001829), 2), round(100 * (1 - 0.9474119908786526), 2)],
            "where": "exp1/harness/runs/trained_out.json, at_2000.R.ratio and at_4000.R.ratio",
        },
    }
    (HERE / "hours_again.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
