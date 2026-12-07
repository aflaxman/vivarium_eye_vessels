"""The hours and the megabytes of the three designs, worked out again.

Reads queue_times.json of this folder (made by queue_times.py from queue.log of 3D-1)
and computes. It trains, scores and evaluates nothing and opens no file of an eye.
Every time is one of 3D-1's queue; a size of an answer file is the size of a file of
3D-1's runs as the file system gives it (no such file was opened).
"""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
Q = json.loads((HERE / "queue_times.json").read_text())["by_kind"]


def three(kind: str) -> tuple[float, float, float]:
    row = Q[kind]
    return float(row["least"]), float(row["median"]), float(row["most"])


T4 = three("train 3D 4000")
T8 = three("train 3D 8000")
T16 = tuple(2 * t for t in T8)  # worked out: no run of 16,000 steps exists
THRESHOLD = three("thresholds 3D")  # six scans of one field, with the search
THRESHOLD_N = three("thresholds 3D N")
# a 3D test job read 12 volumes (arm H: 30 to 33 s) or 16 (R, Z, X, R0: 37 to 47 s)
PER_VOLUME = (37 / 16, 40 / 16, 47 / 16)
PER_VOLUME_N = (74 / 16, 76 / 16, 80 / 16)  # arm N, scored with two sets of thresholds
RULES_PER_VOLUME = Q["rules: the test eyes"]["sum"] / 12
RULES_SEARCH = Q["rules: search on eye 6006"]["sum"]
RULES_AGAINST = Q["the search of the rules against the two scorers"]["sum"]
SECOND = Q["the second scorer"]["sum"]
SECOND_THRESHOLD = Q["the second scorer on the threshold fields"]["sum"]
FREEZE = Q["the freeze"]["sum"]
GATE = 1158.3  # gate/gate.json, key seconds
CHECK_BEFORE_START = 965.0  # COORDINATOR.md: 12:49:14 to 13:05:19 UTC, twice run
MAKINGS = 179.0  # DISCLOSURES.md, item 25: 02:48:06 to 02:51:05 UTC
TUBE_FIELD = 21.0  # harness/README.md, section 6: a tube field with its table
# answer files of the 3D runs of 3D-1, by size alone: 834 files, 170 to 360 KB
ANSWER_MB = (0.170, 0.285, 0.360)
RULES_MB_A_VOLUME = 2.0  # harness/DEPARTURES.md: 2.0 MB for the 28 choices on one volume
RUN_MB = 0.36 + 0.085 + 0.008  # weights.pt, record.json, log.jsonl of a run
OTHER_FOLDERS_MB = (100.0, 140.0)  # 3D-1: 822 MB less cache, cache_few and runs is 142 MB
FREE_MB = 10067.0  # df -m at 05:31 UTC on 6 December 2026 (10,208 at 05:21; 10,450 at 04:15 by the designs)
FLOOR_MB = 8100.0  # the queue stops below 8.1 GB (harness/README.md, section 2)


def hours(seconds: tuple[float, float, float]) -> list[float]:
    return [round(s / 3600, 2) for s in seconds]


def add(*parts: tuple[float, float, float]) -> tuple[float, float, float]:
    return tuple(sum(p[i] for p in parts) for i in range(3))


def times(n: float, part: tuple[float, float, float]) -> tuple[float, float, float]:
    return tuple(n * p for p in part)


def flat(seconds: float) -> tuple[float, float, float]:
    return (seconds, seconds, seconds)


def other_paces(steps: int, rest: tuple[float, float, float]) -> dict:
    """The trainings at the seconds a step that the harness's own timing met at nice 15
    under load (harness/README.md, section 6: 1.67 and 1.94 s), with the other jobs as
    they were."""
    return {
        "steps": steps,
        "hours_if_a_step_takes_1.67_s": round((steps * 1.67 + rest[0]) / 3600, 1),
        "hours_if_a_step_takes_1.94_s": round((steps * 1.94 + rest[2]) / 3600, 1),
    }


def megabytes(parts: dict[str, tuple[float, float]]) -> dict:
    low = sum(v[0] for v in parts.values())
    high = sum(v[1] for v in parts.values())
    out = {k: [round(v[0]), round(v[1])] for k, v in parts.items()}
    out["sum"] = [round(low), round(high)]
    out["room_today_mb"] = round(FREE_MB - FLOOR_MB)
    out["room_left_mb"] = [round(FREE_MB - FLOOR_MB - high), round(FREE_MB - FLOOR_MB - low)]
    return out


def smallest() -> dict:
    train = add(times(10, T4), times(10, T8))
    thresholds = times(20, THRESHOLD)
    development = times(20 * 12, PER_VOLUME)
    rules = flat(48 * RULES_PER_VOLUME)
    test = times(10 * 48, PER_VOLUME)
    second = (
        2 * SECOND_THRESHOLD + SECOND,
        2 * SECOND_THRESHOLD + 1.5 * SECOND,
        2 * SECOND_THRESHOLD + 2 * SECOND,
    )
    making = (
        8 * (25 + 17.9 + 3.9 + 5 * 1.8),
        8 * (27.5 + 23.3 + 3.9 + 5 * 1.8),
        8 * (30 + 23.9 + 3.9 + 5 * 1.8),
    )
    rest = add(thresholds, development, rules, test, second, flat(FREEZE), flat(GATE), making)
    left_out = add(flat(CHECK_BEFORE_START), flat(MAKINGS))
    total = add(train, rest)
    answers = 20 * 6 + 20 * 12 + 10 * 48
    disk = megabytes(
        {
            "eight_networks": (72.0, 76.0),
            "volumes_48_and_truth_8": (48 * 1.1 + 8 * 1.3, 48 * 1.4 + 8 * 1.5),
            f"answers_{answers}_files": (answers * ANSWER_MB[0], answers * ANSWER_MB[2]),
            "answers_of_the_rules_on_48_test_volumes": (48 * RULES_MB_A_VOLUME,) * 2,
            "weights_and_records_of_20_runs": (20 * RUN_MB,) * 2,
            "protocol_gate_reading_and_work_as_in_3D_1": OTHER_FOLDERS_MB,
        }
    )
    return {
        "trainings": {"of_4000_steps": 10, "of_8000_steps": 10, "hours": hours(train)},
        "everything_else_in_the_designers_table_hours": hours(rest),
        "sum_hours_as_the_design_counts": hours(total),
        "the_design_says": [10.5, 12.5],
        "left_out_of_the_table_hours": hours(left_out),
        "sum_hours_with_what_was_left_out": hours(add(total, left_out)),
        "other_paces": other_paces(120000, add(rest, left_out)),
        "a_restart_loses_at_most_minutes": round(T8[2] / 60, 1),
        "megabytes": disk,
        "the_design_says_megabytes": [335, 467],
    }


def package() -> dict:
    train = add(times(20, T4), times(20, T8))
    thresholds = add(times(40 * 2, THRESHOLD), times(40 * 12, PER_VOLUME))
    test = add(times(15 * 48, PER_VOLUME), times(5 * 48, PER_VOLUME_N))
    rules = flat(
        2 * RULES_SEARCH
        + RULES_AGAINST
        + (48 + 12) * RULES_PER_VOLUME
        + 4 * SECOND
        + 2 * SECOND_THRESHOLD
        + FREEZE
    )
    cache = (2601.0, 3514.0, 4427.0)  # the design's own, from its plan.py: checked
    rest = add(thresholds, test, rules, cache)
    total = add(train, rest)
    left_out = add(flat(GATE), flat(32 * TUBE_FIELD), flat(CHECK_BEFORE_START), flat(MAKINGS))
    stage_0 = add(
        T16,
        (
            9 * (20 + 15) + 54 * 1.8 + 16 * 30,
            9 * (25 + 19) + 54 * 2.4 + 16 * 40,
            9 * (30 + 23.3) + 9 * 11.25 + 45 * 3.06 + 16 * 47,
        ),
    )
    longer = add(times(20, T8), times(20, T16))
    ten_more = add(times(10, T4), times(10, T8))
    kept_answers = 15 * 48 + 5 * 2 * 48
    dev_answers = 40 * 24
    disk_kept = megabytes(
        {
            "volumes_193_and_truth_78": (193 * 1.1 + 78 * 1.3, 193 * 1.4 + 78 * 1.5),
            "tube_fields_32_as_3D_1_kept_them_and_their_table": (32 * 6.5 + 5.5,) * 2,
            f"answers_on_the_test_eyes_{kept_answers}_files": (
                kept_answers * ANSWER_MB[0],
                kept_answers * ANSWER_MB[2],
            ),
            f"answers_on_the_development_eyes_{dev_answers}_files": (
                dev_answers * ANSWER_MB[0],
                dev_answers * ANSWER_MB[2],
            ),
            "answers_of_the_rules_on_48_test_volumes": (48 * RULES_MB_A_VOLUME,) * 2,
            "weights_and_records_of_40_runs": (40 * RUN_MB,) * 2,
            "protocol_gate_reading_and_work_as_in_3D_1": OTHER_FOLDERS_MB,
        }
    )
    networks = [round(46 * 7.7), round(46 * 9.0)]
    return {
        "trainings": {"of_4000_steps": 20, "of_8000_steps": 20, "hours": hours(train)},
        "everything_else_in_the_designers_table_hours": hours(rest),
        "sum_hours_as_the_design_counts": hours(total),
        "the_design_says": [21, 26],
        "left_out_of_the_table_hours": hours(left_out),
        "stage_0_hours": hours(stage_0),
        "sum_hours_with_what_was_left_out_and_stage_0": hours(add(total, left_out, stage_0)),
        "if_stage_0_asks_for_8000_and_16000_steps": {
            "trainings_hours": hours(longer),
            "sum_hours": hours(add(longer, rest, left_out, stage_0)),
        },
        "five_more_seeds_of_R_and_H_hours": hours(ten_more),
        "other_paces": other_paces(240000, add(rest, left_out)),
        "a_restart_loses_at_most_minutes": round(T8[2] / 60, 1),
        "megabytes_kept": disk_kept,
        "megabytes_of_46_networks_while_the_cache_is_made": networks,
        "megabytes_at_the_peak": [
            disk_kept["sum"][0] + networks[0],
            disk_kept["sum"][1] + networks[1],
        ],
        "the_design_says_megabytes": [746, 869],
    }


def question() -> dict:
    base_a = times(10, T8)
    twins = times(10, T16)
    base_b = times(6, T8)
    train = add(base_a, twins, base_b)
    thresholds = times(26 * 2, THRESHOLD)
    development = times(20 * 16, PER_VOLUME)
    test = times(16 * 72, PER_VOLUME)
    rules = flat(2 * RULES_SEARCH + 2 * RULES_AGAINST + (72 + 16) * RULES_PER_VOLUME)
    second = flat(360.0)
    volumes = (1718.0, 2386.0, 3055.0)  # the design's own, from its figures.py: checked
    rest = add(thresholds, development, test, rules, second, volumes)
    total = add(train, rest)
    left_out = add(flat(GATE), flat(CHECK_BEFORE_START), flat(MAKINGS))
    first_part = add(
        base_a,
        twins,
        times(20 * 2, THRESHOLD),
        development,
        flat(2 * RULES_SEARCH + 2 * RULES_AGAINST),
        flat(GATE),
        tuple(v * 14 / 38 for v in volumes),
    )
    second_part = add(
        base_b,
        times(6 * 2, THRESHOLD),
        test,
        flat(72 * RULES_PER_VOLUME),
        second,
        tuple(v * 24 / 38 for v in volumes),
        flat(FREEZE),
    )
    more_eyes = add(
        times(16 * 72, PER_VOLUME),
        flat(72 * RULES_PER_VOLUME),
        tuple(v * 24 / 38 for v in volumes),
    )
    cheaper = add(times(16, T4), times(10, T8))
    disk_kept = megabytes(
        {
            "volumes_208_and_truth_38": (208 * 1.1 + 38 * 1.3, 208 * 1.4 + 38 * 1.5),
            "answers_on_the_threshold_eyes_312_files": (
                312 * ANSWER_MB[0],
                312 * ANSWER_MB[2],
            ),
            "answers_on_the_test_eyes_1152_files": (1152 * ANSWER_MB[0], 1152 * ANSWER_MB[2]),
            "answers_of_the_rules_on_72_test_volumes": (72 * RULES_MB_A_VOLUME,) * 2,
            "weights_and_records_of_26_runs": (26 * RUN_MB,) * 2,
            "protocol_gate_reading_and_work_as_in_3D_1": OTHER_FOLDERS_MB,
        }
    )
    with_48 = [
        round(disk_kept["sum"][0] + 72 * 1.1 + 24 * 1.3 + 1152 * ANSWER_MB[0] + 144),
        round(disk_kept["sum"][1] + 72 * 1.4 + 24 * 1.5 + 1152 * ANSWER_MB[2] + 144),
    ]
    return {
        "trainings": {
            "of_8000_steps": 16,
            "of_16000_steps": 10,
            "hours": hours(train),
            "hours_of_the_ten_twins_alone": hours(twins),
            "share_of_the_twins": round(twins[1] / train[1], 2),
        },
        "everything_else_in_the_designers_table_hours": hours(rest),
        "sum_hours_as_the_design_counts": hours(total),
        "the_design_says": [23.7, 27.0, 31.2],
        "left_out_of_the_table_hours": hours(left_out),
        "sum_hours_with_what_was_left_out": hours(add(total, left_out)),
        "hours_before_the_owners_go": hours(first_part),
        "hours_after_the_owners_go": hours(second_part),
        "more_hours_if_part_2_raises_the_test_eyes_to_48": hours(more_eyes),
        "cheaper_variant_4000_with_twins_of_8000_trainings_hours": hours(cheaper),
        "other_paces": other_paces(288000, add(rest, left_out)),
        "a_restart_loses_at_most_minutes": {
            "a_run_of_8000": round(T8[2] / 60, 1),
            "a_twin_of_16000": round(T16[2] / 60, 1),
        },
        "megabytes_kept": disk_kept,
        "megabytes_kept_with_48_test_eyes": with_48,
        "the_design_says_megabytes_kept": [578, 1005],
    }


def main() -> None:
    result = {
        "what": "hours and megabytes of the three designs, worked out again from queue.log "
        "of 3D-1; planning numbers, no findings about any arm",
        "units_seconds": {
            "training_3D_4000_least_median_most": T4,
            "training_3D_8000_least_median_most": T8,
            "training_3D_16000_worked_out_as_twice_8000": T16,
            "thresholds_3D_six_scans": THRESHOLD,
            "a_test_volume_3D": [round(v, 2) for v in PER_VOLUME],
            "a_test_volume_arm_N": [round(v, 2) for v in PER_VOLUME_N],
            "rules_a_test_volume": RULES_PER_VOLUME,
            "gate": GATE,
        },
        "the_queue_of_3D_1": {
            "hours": 13.6,
            "hours_in_trainings": 12.7,
            "steps_3D": 140000,
            "steps_2D": 36000,
        },
        "smallest": smallest(),
        "package": package(),
        "question": question(),
    }
    (HERE / "hours.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
