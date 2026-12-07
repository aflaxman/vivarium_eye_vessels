"""Writes how_they_trained.md and ../dynamics.json from curves.json.

    /opt/vev/bin/python -B write_up.py

Every number of the two files is taken from ``curves.json`` (made by ``curves.py`` from the
training records of experiment 3D-1) or worked out here from numbers of that file. The
sentences are written here. Nothing is trained, scored or opened beside ``curves.json``.
"""

from __future__ import annotations

import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
RUNS = "three_d/exp1/harness/runs"
ARMS = ("R", "H", "N", "Z", "X", "R0", "2D-V", "2D-P")
ARMS_3D = ("R", "H", "N", "Z", "X", "R0")
THREE = ("R", "H", "N", "Z", "X", "2D-V")


def n3(value: float | None) -> str:
    return "-" if value is None else f"{value:.3f}"


def n4(value: float | None) -> str:
    return "-" if value is None else f"{value:.4f}"


def p1(value: float | None) -> str:
    return "-" if value is None else f"{value:.1f}"


def table(head: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join(lines)


def main() -> int:
    c = json.loads((HERE / "curves.json").read_text())
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    g, by_seed, spread = c["guard"], c["ratios_by_seed"], c["spread_between_seeds"]
    power, line, along = c["power_of_the_steps"], c["the_line"], c["along_the_runs"]
    inside, cost, drift = c["inside_the_runs"], c["cost"], c["drift_of_the_ratio"]
    schedule = c["fixed_by_the_code"]["schedule"]
    passes = c["fixed_by_the_code"]["passes_over_30_volumes_of_304_x_304"]
    effect, noises, reach = c["seed_effect"], c["noise_of_the_guard"], c["reach_of_the_line"]
    sd_ratio = line["sd_of_one_ratio_2000_to_4000_measured"]
    sd_low = line["sd_of_one_ratio_4000_to_8000_not_measured"]["low"]
    c3, c2 = cost["3D"], cost["2D"]

    def hours(kind: str, steps: int, which: str = "at_the_median_run") -> float:
        table_of = cost[kind]["hours_of_one_training"]
        if str(steps) in table_of:
            return table_of[str(steps)][which]
        return 2.0 * hours(kind, steps // 2, which)

    # ---------------------------------------------------------------- numbers worked out
    same_step = [
        value
        for arm in ARMS
        for value in along[arm]["the_longer_run_at_the_step_where_the_shorter_ended"].values()
    ]
    off_line = [
        abs(value) for arm in ARMS_3D for value in line["seed_0_less_the_line"][arm].values()
    ]
    lowest = c["share_of_the_run_at_its_lowest_mean_of_200_steps"]
    kind_falls = [
        100.0 * (1.0 - value)
        for arm in ("R", "H", "Z", "X", "R0")
        for value in along[arm]["ratio_a_doubling_of_the_last_tenth_mean_of_seeds"][
            "kind"
        ].values()
    ]
    tail_falls = [
        100.0 * (1.0 - value)
        for arm in ("R", "H", "N", "Z", "X")
        for value in along[arm]["ratio_a_doubling_of_the_last_tenth_mean_of_seeds"][
            "tail"
        ].values()
    ]
    lumen_falls_batch = [
        100.0 * (1.0 - value)
        for arm in ARMS_3D
        for value in along[arm]["ratio_a_doubling_of_the_last_tenth_mean_of_seeds"][
            "lumen"
        ].values()
    ]
    falls_3d = [
        g[arm][key]
        for arm in ARMS_3D
        for key in ("fall_in_percent_2000_to_4000", "fall_in_percent_4000_to_8000")
        if key in g[arm]
    ]
    falls_2d = [
        g[arm][key]
        for arm in ("2D-V", "2D-P")
        for key in ("fall_in_percent_2000_to_4000", "fall_in_percent_4000_to_8000")
        if key in g[arm]
    ]
    square_terms = [
        inside[f"{arm}_s0_8000"]["from_1000"]["square_term_over_its_se"] for arm in THREE
    ]
    inside_ratios_3d = [
        inside[f"{arm}_s0_8000"]["from_1000"]["ratio_a_doubling"] for arm in THREE[:5]
    ]
    reach_of = {
        arm: {
            (row["doubling"], row["if"], row["base"]): row
            for row in reach[arm]["by_doubling"]
        }
        for arm in ("R", "H")
    }
    fitted_base, alone_base = "fitted over all runs", "seed 0 alone"
    stays, rises = "the ratio stays", "it rises by the pooled drift"
    one_twin = "chance_of_the_word_one_twin_sd_measured"

    def span(arm: str, doubling: str, case: str, key: str, digits: int = 2) -> str:
        """A number of the reach for both readings of where an arm stands, the lower first."""
        pair = sorted(
            reach_of[arm][(doubling, case, base)][key] for base in (fitted_base, alone_base)
        )
        return f"{pair[0]:.{digits}f} to {pair[1]:.{digits}f}"

    h64 = hours("3D", 64000)
    kind_over_lumen = sorted(
        (1.0 - along[arm]["ratio_a_doubling_of_the_last_tenth_mean_of_seeds"]["kind"][key])
        / (1.0 - along[arm]["ratio_a_doubling_of_the_last_tenth_mean_of_seeds"]["lumen"][key])
        for arm in ("R", "H", "Z", "X", "R0")
        for key in along[arm]["ratio_a_doubling_of_the_last_tenth_mean_of_seeds"]["kind"]
    )
    kind_times = (
        f"about {kind_over_lumen[len(kind_over_lumen) // 2]:.0f} times as fast "
        f"({kind_over_lumen[0]:.0f} to {kind_over_lumen[-1]:.0f} times by arm and doubling)"
    )
    batch_change = {
        arm: along[arm]["ratio_a_doubling_of_the_last_tenth_mean_of_seeds"]["lumen"][
            "4000_to_8000"
        ]
        - along[arm]["ratio_a_doubling_of_the_last_tenth_mean_of_seeds"]["lumen"][
            "2000_to_4000"
        ]
        for arm in THREE[:5]
    }
    guard_over_batch = {
        arm: along[arm]["guard_over_the_last_tenth_of_the_training_lumen_loss"]
        for arm in ARMS
    }
    same_mean = sum(same_step) / len(same_step)
    same_sd = math.sqrt(sum((v - same_mean) ** 2 for v in same_step) / (len(same_step) - 1))
    fitted = {arm: power[arm] for arm in THREE[:5]}
    apart = max(
        abs(fitted[a]["ratio_a_doubling"] - fitted[b]["ratio_a_doubling"])
        / math.hypot(fitted[a]["se_of_the_ratio"], fitted[b]["se_of_the_ratio"])
        for a in fitted
        for b in fitted
        if a < b
    )
    early = [
        run["seconds_a_step_mean"]
        for run in cost["runs"].values()
        if run["arm"] in ARMS_3D and run["started"] < "2026-12-05T16:45:00Z"
    ]
    late = [
        run["seconds_a_step_mean"]
        for run in cost["runs"].values()
        if run["arm"] in ARMS_3D and run["started"] >= "2026-12-05T16:45:00Z"
    ]
    near_at_4000 = [
        arm
        for arm in ARMS_3D
        if abs(line["seed_0_less_the_line"][arm].get("ratio_4000_to_8000", 1.0)) <= 0.006
    ]
    design = {
        str(steps): {
            "five_3d_arms_three_seeds": 15 * hours("3D", steps),
            "a_twin_of_twice_the_steps_for_five_3d_arms": 5 * hours("3D", 2 * steps),
            "three_seeds_at_this_and_at_twice_the_steps_five_3d_arms": 15
            * (hours("3D", steps) + hours("3D", 2 * steps)),
            "one_2d_reference_three_seeds": 3 * hours("2D", steps),
            "the_set_of_3d_1_at_this_base": 18 * hours("3D", steps)
            + 6 * hours("3D", 2 * steps)
            + 6 * hours("2D", steps)
            + 2 * hours("2D", 2 * steps),
        }
        for steps in (2000, 4000, 8000, 16000)
    }
    jobs = cost["jobs_that_are_no_training"]

    # ---------------------------------------------------------------- tables
    guard_rows = []
    for arm in ARMS:
        row = g[arm]
        losses = row["loss_of_seed_0"]
        guard_rows.append(
            [
                arm,
                n4(losses["2000"]),
                n4(losses["4000"]),
                n4(losses["8000"]),
                n4(row.get("ratio_2000_to_4000")),
                row.get("word_at_2000", "-"),
                n4(row.get("ratio_4000_to_8000")),
                row.get("word_at_4000", "-"),
            ]
        )
    guard_table = table(
        [
            "arm",
            "loss at 2,000",
            "at 4,000",
            "at 8,000",
            "ratio 2,000 to 4,000",
            "word at 2,000",
            "ratio 4,000 to 8,000",
            "word at 4,000",
        ],
        guard_rows,
    )
    seeds_rows = []
    for arm in ARMS:
        ratios = by_seed[arm]["ratio_2000_to_4000_by_seed"]
        at_2000 = spread[arm]["2000"]
        at_4000 = spread[arm].get("4000", {})
        seeds_rows.append(
            [
                arm,
                ", ".join(n4(v) for v in at_2000["by_seed"]),
                p1(at_2000["cv_percent"]),
                ", ".join(n4(v) for v in at_4000.get("by_seed", [None] * 3)),
                p1(at_4000.get("cv_percent")),
                ", ".join(n3(v) for v in ratios),
                n3(by_seed[arm].get("mean")),
                n3(by_seed[arm].get("sd")),
            ]
        )
    seeds_table = table(
        [
            "arm",
            "loss at 2,000, seeds 0, 1, 2",
            "spread %",
            "loss at 4,000, seeds 0, 1, 2",
            "spread %",
            "ratio by seed",
            "mean",
            "sd",
        ],
        seeds_rows,
    )
    along_rows = []
    for arm in ARMS:
        row = along[arm]
        ends = row["last_tenth_by_seed"]["lumen"]
        ratio = row["ratio_a_doubling_of_the_last_tenth_mean_of_seeds"]["lumen"]
        same = row["the_longer_run_at_the_step_where_the_shorter_ended"]
        along_rows.append(
            [
                arm,
                n3(sum(ends["2000"]) / len(ends["2000"])),
                n3(sum(ends["4000"]) / len(ends["4000"])),
                n3(ends["8000"][0]) if "8000" in ends else "-",
                n3(ratio.get("2000_to_4000")),
                n3(ratio.get("4000_to_8000")),
                n3(same.get("4000_at_step_2000_over_the_end_of_2000")),
                n3(same.get("8000_at_step_4000_over_the_end_of_4000")),
            ]
        )
    along_table = table(
        [
            "arm",
            "batch loss, end of 2,000",
            "end of 4,000",
            "end of 8,000",
            "ratio 2,000 to 4,000",
            "ratio 4,000 to 8,000",
            "run of 4,000 at step 2,000 over end of 2,000",
            "run of 8,000 at step 4,000 over end of 4,000",
        ],
        along_rows,
    )
    parts_rows = []
    for arm in ARMS:
        ratio = along[arm]["ratio_a_doubling_of_the_last_tenth_mean_of_seeds"]
        other = "tail" if "tail" in ratio else "large"
        parts_rows.append(
            [arm]
            + [
                p1(100.0 * (1.0 - ratio[name][key])) if key in ratio[name] else "-"
                for name in ("lumen", "kind", other, "total")
                for key in ("2000_to_4000", "4000_to_8000")
            ]
        )
    parts_table = table(
        [
            "arm",
            "lumen: 2,000 to 4,000",
            "4,000 to 8,000",
            "kind: 2,000 to 4,000",
            "4,000 to 8,000",
            "tail (2D: large): 2,000 to 4,000",
            "4,000 to 8,000",
            "whole loss: 2,000 to 4,000",
            "4,000 to 8,000",
        ],
        parts_rows,
    )
    power_rows = []
    for arm in ARMS:
        row = power[arm]
        power_rows.append(
            [
                arm,
                str(row["runs"]),
                p1(row["fall_a_doubling_percent"]),
                f"{row['ratio_a_doubling']:.3f} (se {row['se_of_the_ratio']:.3f})",
                n3(row["exponent"]),
                n3(row.get("loss_at_8000_over_the_line_through_2000_and_4000")),
                p1(row.get("in_units_of_its_noise")),
            ]
        )
    power_table = table(
        [
            "arm",
            "runs",
            "fall a doubling, %",
            "ratio a doubling",
            "exponent",
            "loss at 8,000 over the power through 2,000 and 4,000",
            "that, in sd of its noise",
        ],
        power_rows,
    )
    projected_rows = []
    for arm in THREE:
        row = power[arm]["projected"]
        cells = [arm, n3(g[arm]["loss_of_seed_0"]["8000"])]
        for steps in ("16000", "32000"):
            p = row[steps]
            low, high = p["range_of_one_new_run_2_sd"]
            cells += [
                f"{p['a_power_of_the_steps']:.3f} ({low:.3f} to {high:.3f})",
                n3(p["the_fall_slows_as_the_pooled_drift"]),
                n3(p["the_fall_slows_as_the_drift_plus_2_se"]),
            ]
        projected_rows.append(cells)
    projected_table = table(
        [
            "arm",
            "at 8,000 (measured, seed 0)",
            "16,000: a power of the steps (one new run)",
            "16,000: slowing",
            "16,000: slowing much",
            "32,000: a power of the steps (one new run)",
            "32,000: slowing",
            "32,000: slowing much",
        ],
        projected_rows,
    )
    inside_rows = []
    for arm in THREE:
        row = inside[f"{arm}_s0_8000"]["from_1000"]
        later = inside[f"{arm}_s0_8000"]["from_2000"]
        low, high = row["floor_range_as_share_of_the_loss_at_the_end"]
        inside_rows.append(
            [
                arm,
                f"{row['ratio_a_doubling']:.3f} (se {row['se_of_the_ratio']:.3f})",
                p1(row["spread_about_the_line_percent"]),
                p1(row["square_term_over_its_se"]),
                p1(later["square_term_over_its_se"]),
                n3(row["with_the_square_term_next_doubling"]),
                n3(row["with_the_best_floor_next_doubling"]),
                f"{low:.2f} to {high:.2f}",
            ]
        )
    inside_table = table(
        [
            "arm",
            "ratio a doubling, steps 1,000 to 8,000",
            "spread about the line, %",
            "square term over its se",
            "the same from step 2,000",
            "next doubling, with the square term",
            "next doubling, with the best floor",
            "floor that fits, as a share of the loss at the end",
        ],
        inside_rows,
    )
    schedule_rows = [
        [
            f"{int(steps):,}",
            f"{row['warm_up_steps']:,}",
            f"{row['steps_at_half_the_rate_or_more']:,}",
            f"{row['steps_below_a_tenth_after_warm_up']:,}",
            f"{row['sum_of_factors']:,.0f}",
            f"{row['factor_at_half']:.2f}",
            f"{row['rate_at_the_last_step']:.6f}",
            p1(passes[f"3d_{steps}"]),
            p1(passes[f"2d_{steps}"]),
        ]
        for steps, row in schedule.items()
    ]
    schedule_table = table(
        [
            "steps",
            "warm-up steps",
            "steps at half the top rate or more",
            "steps below a tenth of it, after warm-up",
            "sum of the rate over the run, in steps " "at the top rate",
            "rate at half the run, share of the top",
            "rate at the last step",
            "passes over the 30 volumes, 3D",
            "2D",
        ],
        schedule_rows,
    )
    chance_rows = [
        [
            ratio,
            f"{row['one_twin_sd_measured']:.2f}",
            f"{row['one_twin_sd_low']:.2f}",
            f"{row['mean_of_three_twins_sd_measured']:.2f}",
        ]
        for ratio, row in line["chance_of_the_word_trained_out_by_true_ratio"].items()
    ]
    chance_table = table(
        [
            "true ratio of the arm",
            f"one twin, sd {sd_ratio:.4f} (measured)",
            f"one twin, sd {sd_low:.4f}",
            "mean of three twins, sd measured",
        ],
        chance_rows,
    )
    reach_rows = []
    for doubling in ("8000_to_16000", "16000_to_32000", "32000_to_64000", "64000_to_128000"):
        first, second = (int(part) for part in doubling.split("_to_"))
        for which in ("R", "H"):
            reach_rows.append(
                [
                    which,
                    f"{first:,} to {second:,}",
                    f"{hours('3D', second):.1f}",
                    span(which, doubling, stays, "ratio", 3),
                    span(which, doubling, stays, one_twin),
                    span(which, doubling, rises, "ratio", 3),
                    span(which, doubling, rises, one_twin),
                    span(which, doubling, rises, "chance_of_the_word_three_twins_sd_low"),
                ]
            )
    reach_table = table(
        [
            "arm",
            "doubling",
            "hours of the twin",
            "ratio if the fall does not slow",
            "chance of 'trained out', one twin",
            "ratio if it slows as the five arms' mean",
            "chance, one twin",
            "chance, mean of three twins (sd low)",
        ],
        reach_rows,
    )
    cost_rows = []
    for kind in ("3D", "2D"):
        for steps, row in cost[kind]["by_length"].items():
            cost_rows.append(
                [
                    kind,
                    f"{int(steps):,}",
                    str(row["runs"]),
                    (
                        f"{row['seconds_of_the_job_lowest']:,} to {row['seconds_of_the_job_highest']:,}"
                        if row["runs"] > 1
                        else f"{row['seconds_of_the_job_lowest']:,}"
                    ),
                    f"{row['seconds_of_the_job_median']:,.0f}",
                    (
                        f"{row['seconds_a_step_mean_lowest']:.3f} to "
                        f"{row['seconds_a_step_mean_highest']:.3f}"
                        if row["runs"] > 1
                        else f"{row['seconds_a_step_mean_lowest']:.3f}"
                    ),
                ]
            )
    cost_table = table(
        [
            "network",
            "steps",
            "trainings",
            "seconds of the job",
            "median",
            "seconds a step, mean of a run",
        ],
        cost_rows,
    )
    hours_rows = [
        [
            kind,
            f"{steps:,}",
            f"{hours(kind, steps, 'at_the_fastest_run'):.2f}",
            f"{hours(kind, steps):.2f}",
            f"{hours(kind, steps, 'at_the_slowest_run'):.2f}",
            "measured" if steps <= 8000 else "worked out",
        ]
        for kind in ("3D", "2D")
        for steps in (2000, 4000, 8000, 16000, 32000, 64000)
    ]
    hours_table = table(
        [
            "network",
            "steps",
            "hours at the fastest run's pace",
            "at the median run's",
            "at the slowest run's",
            "",
        ],
        hours_rows,
    )
    design_rows = [
        [
            f"{int(steps):,}",
            p1(row["five_3d_arms_three_seeds"]),
            p1(row["a_twin_of_twice_the_steps_for_five_3d_arms"]),
            p1(row["three_seeds_at_this_and_at_twice_the_steps_five_3d_arms"]),
            p1(row["the_set_of_3d_1_at_this_base"]),
        ]
        for steps, row in design.items()
    ]
    design_table = table(
        [
            "base steps",
            "five 3D arms, three seeds",
            "a twin of twice the steps for each of five",
            "five 3D arms, three seeds, at the base and at twice",
            "the set of 3D-1's first pass "
            "at this base (18 3D runs, 6 3D twins, 6 2D runs, 2 2D twins)",
        ],
        design_rows,
    )
    job_rows = [
        [
            name,
            str(row["jobs"]),
            (
                f"{row['seconds_lowest']} to {row['seconds_highest']}"
                if row["jobs"] > 1
                else str(row["seconds_lowest"])
            ),
            f"{row['seconds_in_all']:,}",
        ]
        for name, row in jobs.items()
        if row["seconds_in_all"] > 0
    ]
    job_table = table(["job", "jobs", "seconds each", "seconds in all"], job_rows)

    # ---------------------------------------------------------------- the sentences
    r, h = power["R"], power["H"]
    seed0 = effect["3d_at_2000"]
    in_short = [
        f"With each doubling of the steps the loss of the guard fell by {min(falls_3d):.1f} to "
        f"{max(falls_3d):.1f} % in the 3D arms and by {min(falls_2d):.1f} to "
        f"{max(falls_2d):.1f} % in the 2D references (seed 0, both doublings). Fitted over all "
        f"runs of an arm the fall is {r['fall_a_doubling_percent']:.1f} % for R and "
        f"{h['fall_a_doubling_percent']:.1f} % for H; by seed 0 alone, as the mean of its two "
        f"doublings, {100 * (1 - r['ratio_a_doubling_of_seed_0_alone']):.1f} and "
        f"{100 * (1 - h['ratio_a_doubling_of_seed_0_alone']):.1f} %. The line of the guard "
        f"allows 5 %.",
        f"A power of the steps describes the three lengths of every arm within the noise "
        f"(exponent {power['X']['exponent']:.2f} to {power['Z']['exponent']:.2f} for the 3D "
        f"arms, {power['2D-V']['exponent']:.2f} for 2D-V). A slowing of the fall is not shown: "
        f"the second ratio less the first is {drift['mean']:+.3f} with a standard error of "
        f"{drift['se_of_the_mean']:.3f} (mean of five 3D arms).",
        f"By that power the loss of the guard of R would be about "
        f"{r['projected']['16000']['a_power_of_the_steps']:.3f} after 16,000 steps and "
        f"{r['projected']['32000']['a_power_of_the_steps']:.3f} after 32,000 (it was "
        f"{g['R']['loss_of_seed_0']['8000']:.3f} after 8,000; by seed 0's own two ratios "
        f"{r['projected']['16000']['from_seed_0_at_8000_by_its_own_two_ratios']:.3f} and "
        f"{r['projected']['32000']['from_seed_0_at_8000_by_its_own_two_ratios']:.3f}). "
        f"Everything between these numbers and no further fall is open: one run of 8,000 steps "
        f"an arm, and no run longer.",
        f"One ratio of the guard moves by {sd_ratio:.3f} (sd) from seed to seed. "
        f"{sum(1 for v in off_line if v <= 0.012)} of the {len(off_line)} ratios of the 3D arms "
        f"lay within 0.012 of the line. At 2,000 steps the twins that seeds 1 and 2 also have "
        f"give the other word for H (two seeds of three 'not trained out') and for X (two of "
        f"three 'trained out'); R, N and Z lie below the line on all three seeds. At 4,000 "
        f"steps there is one twin an arm, and {', '.join(near_at_4000)} lie within 0.006 of "
        f"the line: there the word of an arm is close to a coin.",
        f"Doubling the steps stretches the whole schedule by two. The twin starts from the same "
        f"first weights and draws other windows. At the step where a shorter run ended, the "
        f"batch loss of a run twice as long was within "
        f"{100 * max(abs(v - 1) for v in same_step):.1f} % of the shorter run's end, though its "
        f"rate stood at {100 * schedule['4000']['factor_at_half']:.0f} % of the top and not at "
        f"1 %. The batch loss followed the steps done; the end of the schedule bought nothing that "
        f"these logs show.",
        f"The line cannot be met with any assurance at a length that this machine can run. If "
        f"the fall does not slow, the true ratio of R stays at "
        f"{span('R', '8000_to_16000', stays, 'ratio', 3)} and that of H at "
        f"{span('H', '8000_to_16000', stays, 'ratio', 3)}: a twin then gives the word 'trained "
        f"out' with a chance of {span('R', '8000_to_16000', stays, one_twin)} for R and "
        f"{span('H', '8000_to_16000', stays, one_twin)} for H, at every length. If the fall "
        f"slows as the mean of five arms says, the chance for R is "
        f"{span('R', '8000_to_16000', rises, one_twin)} at 8,000 steps, "
        f"{span('R', '16000_to_32000', rises, one_twin)} at 16,000 and "
        f"{span('R', '32000_to_64000', rises, one_twin)} at 32,000, whose twin of 64,000 steps "
        f"takes {h64:.1f} hours. A row needs the word for each of its arms.",
        f"The guard read the lumen loss only. In the batches of the arms trained on eyes the "
        f"kind loss fell by {min(kind_falls):.0f} to {max(kind_falls):.0f} % with each doubling "
        f"and the tail loss by {min(tail_falls):.0f} to {max(tail_falls):.0f} % (R0: "
        f"{100 * (1 - along['R0']['ratio_a_doubling_of_the_last_tenth_mean_of_seeds']['tail']['2000_to_4000']):.0f} %), "
        f"against {min(lumen_falls_batch):.0f} to {max(lumen_falls_batch):.0f} % for the lumen "
        f"loss. The output for the vessel kind was further from its end than the number of the "
        f"guard says.",
        f"A seed is the first weights, the same for every 3D arm. Seed 0 ended lowest in "
        f"{len(seed0['arms_in_which_seed_0_is_lowest'])} of {len(seed0['arms'])} 3D arms at "
        f"2,000 steps ({-seed0['seed_effect_percent'][0]:.1f} % below the mean of the seeds). "
        f"The guard read seed 0 alone.",
        f"A 3D step took {c3['seconds_a_step_mean_lowest']:.2f} to "
        f"{c3['seconds_a_step_mean_highest']:.2f} s by run (median "
        f"{c3['seconds_a_step_mean_median']:.2f}), a 2D step about "
        f"{c2['seconds_a_step_mean_lowest']:.2f} to {c2['seconds_a_step_mean_median']:.2f} s. "
        f"One 3D training: {hours('3D', 8000):.2f} hours for 8,000 steps (measured: "
        f"{c3['by_length']['8000']['seconds_of_the_job_lowest'] / 3600:.2f} to "
        f"{c3['by_length']['8000']['seconds_of_the_job_highest'] / 3600:.2f}), about "
        f"{hours('3D', 16000):.1f} for 16,000 and {hours('3D', 32000):.1f} for 32,000. "
        f"Thresholds, test eyes and rules took {cost['the_queue']['hours_in_everything_else']:.1f} "
        f"of the queue's {cost['the_queue']['hours']:.1f} hours and do not grow with the steps.",
    ]

    ways = [
        {
            "way": "A much longer training with a rate that ends near nothing",
            "named_in_the_task": True,
            "what": "Every arm is trained much longer, and the rate falls to nothing at the "
            "end, so that the last weights no longer move. A row is read at that length, with "
            "no twin or with the guard as it is.",
            "cost": f"One 3D training: {hours('3D', 16000):.1f} hours at 16,000 steps, "
            f"{hours('3D', 32000):.1f} at 32,000 (median pace; "
            f"{hours('3D', 32000, 'at_the_fastest_run'):.1f} to "
            f"{hours('3D', 32000, 'at_the_slowest_run'):.1f}). Five 3D arms on three seeds: "
            f"{15 * hours('3D', 16000):.0f} and {15 * hours('3D', 32000):.0f} hours. If the "
            f"guard stays, a twin of twice the length for each of five arms: "
            f"{5 * hours('3D', 32000):.0f} and {5 * h64:.0f} hours more.",
            "what_the_records_of_3d_1_say": f"The rate of 3D-1 already ended at 1 % of its "
            f"top (0.00002), and {schedule['2000']['steps_below_a_tenth_after_warm_up']} of "
            f"2,000 steps ran below a tenth of the top. The batch loss at the end of a run was "
            f"within {100 * max(abs(v - 1) for v in same_step):.1f} % of the batch loss of a run "
            f"twice as long at the same step. So a rate that ends near nothing was there, and "
            f"it bought nothing these logs show. What is left of this way is the length. By the "
            f"power of the steps the loss of the guard of R still falls by "
            f"{100 * (1 - r['ratio_a_doubling_of_seed_0_alone']):.1f} to "
            f"{r['fall_a_doubling_percent']:.1f} % from 16,000 to 32,000 steps.",
            "how_it_can_mislead": [
                "Nothing shows that the length is enough. The fall did not slow between 2,000 "
                "and 8,000 steps, so a longer run is a better run and not a finished one. "
                "Without a guard 'long enough' is a claim; with the same guard the likely end "
                "is the same word.",
                f"A 3D arm passes over its 30 training volumes {passes['3d_8000']:.0f} times in "
                f"8,000 steps and {passes['3d_32000']:.0f} times in 32,000. It can come to fit "
                f"its five eyes and not eyes. The training side cannot see that: no loss on a "
                f"field outside the training was taken along a run.",
                "If one arm begins to fit its own volumes sooner than another, a long equal "
                "length has the same fault turned round: a difference in how far each has "
                "over-fitted.",
            ],
        },
        {
            "way": "A line on the loss of the threshold eye and not of the training side",
            "named_in_the_task": True,
            "what": "The twin stays. The number held against the line is the lumen loss, or "
            "the score itself, on the field that sets the thresholds (eye 6006 in the arm's "
            "own family; tube field 7006 for arm N). No training reads that field. A reader of "
            "the protocol proposed the score L on the threshold field; the protocol kept the "
            "training side, as amendment A10 asks (addendum 1, A.11).",
            "cost": "No training more. One pass over the six scans of the field for each run "
            f"and length. A threshold job of 3D-1, which also searched the thresholds, took "
            f"{jobs['thresholds: 3D, not N']['seconds_lowest']} to "
            f"{jobs['thresholds: 3D, not N']['seconds_highest']} s for a 3D run "
            f"({jobs['thresholds: 3D, arm N']['seconds_lowest']} to "
            f"{jobs['thresholds: 3D, arm N']['seconds_highest']} s for arm N) and "
            f"{jobs['thresholds: 2D']['seconds_lowest']} to "
            f"{jobs['thresholds: 2D']['seconds_highest']} s for a 2D reference (queue.log).",
            "what_the_records_of_3d_1_say": "Nothing. A training reads no threshold field "
            "(train.py: 'no threshold field, no test eye'). The frozen answers of the runs of "
            "2,000 and 4,000 steps on the threshold fields exist; whoever may open them can "
            "say how such a loss moved. This reading did not open them.",
            "how_it_can_mislead": [
                "The line can be met because the network has stopped getting better on a new "
                "eye while it still fits its own volumes. The word then means 'more steps do "
                "not help', which is what a row needs. But two arms can stop at different "
                "places for different reasons, and the word hides that.",
                f"One field of six scans. How far such a ratio moves from run to run is not "
                f"known here. If it moves as the training side's did (sd {sd_ratio:.3f}), a "
                f"line near the arms' own fall is a coin again.",
                "If the loss on a new eye falls by a power of the steps, as the training loss "
                "did, a line of 5 % is missed in the same way.",
                "The field is used twice: for the thresholds and for the guard.",
                "Arm N would be held to a tube field. Its word would say that N has arrived on "
                "tubes, not on eyes.",
            ],
        },
        {
            "way": "Holding the difference between two arms still when the steps are doubled, "
            "on the threshold eye",
            "named_in_the_task": True,
            "what": "For a row of arms A and B the number is the difference of their scores "
            "on one field outside the training, after T steps and after 2T, on three seeds "
            "each. The row is read only where the difference after 2T lies within a tolerance "
            "of the difference after T. The tolerance is fixed before. 'Still' has to be "
            "shown (the range of the change lies inside the tolerance); a test that found no "
            "change does not show it. This asks the protocol's own question: a difference in "
            "how far each has come is a difference that moves when both get more steps. A fall "
            "that both arms share drops out.",
            "cost": f"Every arm of the row at two lengths on three seeds. Five 3D arms: "
            f"{design['2000']['three_seeds_at_this_and_at_twice_the_steps_five_3d_arms']:.1f} "
            f"hours for 2,000 and 4,000 steps, "
            f"{design['4000']['three_seeds_at_this_and_at_twice_the_steps_five_3d_arms']:.0f} "
            f"for 4,000 and 8,000, "
            f"{design['8000']['three_seeds_at_this_and_at_twice_the_steps_five_3d_arms']:.0f} "
            f"for 8,000 and 16,000. The passes over the field take seconds.",
            "what_the_records_of_3d_1_say": "The training side cannot say how still the "
            "differences were. It says that trainings of the kind this way needs were run in 3D-1 for "
            "R, H, N, Z, X and 2D-V at 2,000 and 4,000 steps, three seeds each; R0 and 2D-P "
            "have one run of 4,000 steps. (They are no test for a successor: the test eyes are "
            "spent.) It also says that the fitted falls of the five 3D "
            f"arms with three lengths ({power['X']['fall_a_doubling_percent']:.1f} to "
            f"{power['Z']['fall_a_doubling_percent']:.1f} % a doubling, standard errors "
            f"{100 * r['se_of_the_ratio']:.1f} to {100 * power['Z']['se_of_the_ratio']:.1f} "
            f"points) lie within {apart:.1f} standard errors of each other: on the training "
            f"side no 3D arm is shown to be further along than another. That is pilot "
            f"information and says nothing of the scores.",
            "how_it_can_mislead": [
                "Still over one doubling is not still for ever. A difference that shrinks a "
                "little with every doubling passes each time. The tolerance has to be small "
                "against the margin of the row, and the direction of the change belongs "
                "beside the word.",
                "The change of a difference carries the noise of four means of three runs. "
                "Whether three seeds can show 'still' within a useful tolerance depends on "
                "how far the scores of the seeds lie apart. That is in the scores, which this "
                "reading did not open. With too few seeds the word is 'not shown to hold "
                "still', and the row is undecided again, for a better reason.",
                "The two arms need one field. In 3D-1 the threshold field of an arm is in its "
                "own family, and N's is a tube field. A field in the family of the test lets "
                "the check see that family. A designer has to name the field; a spent test eye "
                "of 3D-1 (6007, 6008) may serve as such a development eye, never as a test.",
                "A fault that does not change over the doubling tried is not seen.",
            ],
        },
        {
            "way": "Early stopping by the threshold eye",
            "named_in_the_task": True,
            "what": "A run is scored on the threshold field every so many steps, and the "
            "weights with the best score are kept. Each arm is read at its own best.",
            "cost": f"The passes. At {jobs['thresholds: 3D, not N']['seconds_lowest']} to "
            f"{jobs['thresholds: 3D, not N']['seconds_highest']} s each, 16 of them add 7 to 8 "
            f"minutes to a run: about "
            f"{100 * 16 * 27.5 / (3600 * hours('3D', 8000)):.0f} % of a 3D run of 8,000 steps, "
            f"{100 * 16 * 27.5 / (3600 * hours('3D', 2000)):.0f} % of one of 2,000. The harness "
            f"has to keep weights along a run; train.py keeps the last weights only.",
            "what_the_records_of_3d_1_say": f"In no run did the batch loss turn up before the "
            f"end: its lowest mean over 200 steps lay at {min(lowest.values()):.2f} of the run "
            f"or later in all {len(lowest)} runs. If the loss on a new eye runs the same way, "
            f"the best weights are the last, and early stopping changes nothing but adds a "
            f"choice. Whether it runs the same way is not known.",
            "how_it_can_mislead": [
                "Where the curve still falls, the best is the last weights or a lucky point "
                "near the end. The stop then picks noise.",
                "The pick is made on the field that also sets the thresholds. Its score there "
                "is too good, by another amount for each arm: the field of H is in the family "
                "of the test, the field of N is a tube field.",
                "It does not say how far each arm has come unless the curve on the new eye "
                "peaks inside the length.",
                "The protocol of 3D-1 used the last weights so that nothing is chosen (4.2). "
                "This brings a choice into every run.",
            ],
        },
        {
            "way": "Reading every row at two lengths and giving a word only where both agree",
            "named_in_the_task": True,
            "what": "The rule of reading is applied to the runs of T steps and again to the "
            "runs of 2T. A row has a word where both give the same word. Otherwise the word "
            "is 'it depends on the length', with both numbers, as amendment A10 has it for "
            "two rates.",
            "cost": f"As the way before: T and 2T on three seeds for every arm. "
            f"{design['2000']['three_seeds_at_this_and_at_twice_the_steps_five_3d_arms']:.1f} "
            f"hours for five 3D arms at 2,000 and 4,000 steps, "
            f"{design['4000']['three_seeds_at_this_and_at_twice_the_steps_five_3d_arms']:.0f} "
            f"at 4,000 and 8,000.",
            "what_the_records_of_3d_1_say": "The trainings of 3D-1 at 2,000 and 4,000 steps "
            "are this set for six arms. They cannot be read again as a test: the test eyes "
            "are spent.",
            "how_it_can_mislead": [
                "Two readings can agree while the difference moves. An arm that is ahead only "
                "because it learns faster is ahead after T and after 2T, by less. Agreement "
                "does not see the shrinking; it needs the way before beside it.",
                "Both readings have to pass, so a word is harder to get: with a chance of 0.8 "
                "each and nothing shared, 0.64. Seeds and margins have to be planned for both.",
                "There is a third ending, 'it depends on the length'. It is true and useful, "
                "and it is no decision.",
                "Two lengths are two points. Agreement at 2,000 and 4,000 steps says nothing "
                "of 32,000.",
            ],
        },
        {
            "way": "The guard as it is, taken on all three seeds",
            "named_in_the_task": False,
            "what": "A twin for each of the three seeds, and the mean of the three ratios "
            "held against the line.",
            "cost": "Two more twins an arm. 3D-1 trained them at 2,000 steps for six arms: "
            "its runs of 4,000 steps of seeds 1 and 2.",
            "what_the_records_of_3d_1_say": "The mean ratios at 2,000 steps are "
            + ", ".join(f"{arm} {by_seed[arm]['mean']:.3f}" for arm in THREE)
            + f". No 3D arm lies above the line. The mean of three moves by "
            f"{sd_ratio / math.sqrt(3):.4f} (sd). So noise is not what kept the 3D arms from "
            f"the line: their fall was a little more than 5 %.",
            "how_it_can_mislead": [
                "It makes the word steadier and leaves the question as it was: a line on each "
                "arm's own fall, not on what a row reads.",
            ],
        },
        {
            "way": "One long run read along its way, in the place of twins",
            "named_in_the_task": False,
            "what": "The loss of the guard is taken every 500 steps inside one run of the "
            "longest length. The ratio from T to 2T is read off that one curve.",
            "cost": f"No training beside the longest run: 8,000 steps in the place of 14,000 "
            f"for the three lengths of 3D-1. The 64 windows take seconds (all that a job did "
            f"beside its steps took {c3['seconds_of_a_job_beside_its_steps_range'][0]:.0f} to "
            f"{c3['seconds_of_a_job_beside_its_steps_range'][1]:.0f} s).",
            "what_the_records_of_3d_1_say": f"The batch loss of a longer run, at the step "
            f"where a shorter run ended, matched the shorter run's end within "
            f"{100 * max(abs(v - 1) for v in same_step):.1f} % ({len(same_step)} pairs, mean "
            f"{sum(same_step) / len(same_step):.3f}). If the loss of the guard does the same, "
            f"one curve tells what the twins told.",
            "how_it_can_mislead": [
                "It was shown for the batch loss, not for the loss of the guard, which was "
                "taken at the end of a run only. One pilot run can check it.",
                f"The loss of the guard stood lower against the batch loss the longer the run "
                f"(R: {guard_over_batch['R']['2000']:.3f}, {guard_over_batch['R']['4000']:.3f}, "
                f"{guard_over_batch['R']['8000']:.3f} of it). It may be the end of the "
                f"schedule that the fixed windows gain from. Then a point inside a run would "
                f"not stand for the end of a shorter run.",
                "It is still a line on an arm's own fall.",
            ],
        },
        {
            "way": "No gate: the length stands in every word, with how the difference moved",
            "named_in_the_task": False,
            "what": "Every word says 'after N steps of this training'. Beside it stands the "
            "difference after half and after twice the steps. No row is held back.",
            "cost": "As for two lengths.",
            "what_the_records_of_3d_1_say": "Nothing more than for the two ways before.",
            "how_it_can_mislead": [
                "The reader has to judge whether the difference holds. A hasty reader takes "
                "the word at one length for the answer. It never ends undecided for this "
                "reason: that is its strength and its risk.",
            ],
        },
    ]

    not_known = [
        "The loss of the guard inside a run. It was taken once, after the last step. So it is "
        "not known whether the loss of the guard of a longer run, at the step where a shorter "
        "run ended, equals the shorter run's end, as the batch loss did.",
        "How far a ratio from 4,000 to 8,000 steps moves between seeds: one run of 8,000 steps "
        f"an arm. Taken here as between {sd_low:.4f} and {sd_ratio:.4f}.",
        "Whether the fall slows beyond 8,000 steps. No run is longer. The three views (the "
        "guard's two ratios, the ends of the batch loss, the curve inside a run of 8,000 "
        "steps) allow a fall that does not slow and one that slows a little.",
        "Any loss on a field outside the training along a run. A training reads no such field. "
        "So the training side cannot say whether a network came to fit its own volumes more "
        "than eyes, nor whether the loss on a new eye flattens before the training loss.",
        "What a fall of 5 % of the lumen loss is in the scores of the rows. The scores of the "
        "same arms at 2,000 and 4,000 steps hold that; this reading did not open them.",
        "Why seed 0 trained lower in most 3D arms. The first weights are shared; three seeds "
        "cannot tell a lucky start from chance in the windows.",
        "Why the seeds of arm Z lie three to four times as far apart as those of the other 3D "
        "arms.",
        "The pace of a step on a machine that is free. In the queue the load was never below "
        f"{min(run['load_at_start'] for run in cost['runs'].values()):.1f}; the fastest 50 "
        f"steps of any 3D run took {c3['fastest_50_steps_of_any_run']:.3f} s a step.",
        "Whether two trainings side by side would finish sooner than one after the other. Not "
        "tried.",
        "How the fall depends on the rate, the batch, the window or the size of the network. "
        "One setting was run.",
        "The memory of a training. It is not among the keys that were read.",
        "Whether a doubling of the steps had been measured before the line of 5 % was fixed. "
        "The trial runs of before the rule are closed to this reading.",
    ]

    for_the_coordinator = [
        "The runs of 4,000 steps of seeds 1 and 2 are twins of those seeds in every respect "
        "(same first weights as their seed, generator [arm, seed, 4000]). They give two more "
        "ratios of the guard at 2,000 steps for R, H, N, Z, X and 2D-V. By them the word of H "
        "would be 'not trained out' for two seeds of three and the word of X 'trained out' "
        "for two of three. This changes no word of 3D-1 (the rule reads seed 0) and says "
        "nothing about an arm: it measures the noise of the guard.",
        "The words 'trained out' of R0 and of 2D-P rest on one twin each. R0's ratio lies "
        f"{line['seed_0_less_the_line']['R0']['ratio_2000_to_4000']:.4f} above the line, "
        f"where one ratio moves by {sd_ratio:.3f} between seeds.",
        "The guard read the lumen loss. A successor that reads rows on the vessel kind should "
        f"know that the kind loss of the batches fell {kind_times} with each doubling as the "
        "lumen loss, in the arms trained on eyes.",
        "A seed sets the first weights, and every 3D arm of a seed starts from the same "
        "weights (train.py: set_seed before nets.build). Differences between arms at the same "
        "seed are paired by that; the spread between seeds holds a part that all arms share. "
        "With three seeds there are three starts in the whole experiment.",
        "train.py keeps no weights inside a run. A restart of the machine loses the run that "
        f"is in flight: up to {hours('3D', 8000) * 60:.0f} minutes at 8,000 steps, "
        f"{hours('3D', 32000):.1f} hours at 32,000. No score along a run can be taken from "
        "the weights of 3D-1 either: only the last weights exist.",
        "The first training of the queue (2D-V, seed 0) took 342 s where its two siblings "
        "took 199 and 190 s; its slowest 50 steps ran at 0.69 s a step. A queue's first job "
        "is no measure of pace.",
        "The trainings ran at nice 5 with two threads (queue.log; DISCLOSURES, item 6). The "
        "paces here are for that setting, on a machine shared with three other runs.",
        "A cheap pilot would settle three of the unknowns before a protocol is written "
        "(judgement): one training of 16,000 steps of the main arm, with the loss of the "
        "guard and a loss on a development eye taken every 500 steps. It says whether the "
        "fall slows beyond 8,000 steps, whether one curve can stand for the twins, and "
        f"whether a new eye stops gaining before the training side. About "
        f"{hours('3D', 16000):.1f} hours. It needs a harness that takes these losses along "
        "a run; train.py does not.",
        "This reading used no number of a test eye and none of a threshold field. It opened "
        "record.json for ten keys and dropped every other key unread.",
    ]

    files = {
        "how_they_trained.md": "the reading in full, with its tables",
        "curves.py": "reads the records and writes curves.json and curves.png; runs in two "
        "seconds",
        "curves.json": "every number: the guard, the seeds, the fits, the schedule, the cost, "
        "and the curve of every run",
        "curves.png": "the lumen loss of the batches against the step for the eight arms, the "
        "three lengths over each other, with the loss of the guard at the end of each run",
        "write_up.py": "writes how_they_trained.md and ../dynamics.json from curves.json",
        "../dynamics.json": "the result in full for the next stage",
    }

    # ---------------------------------------------------------------- the text
    md: list[str] = []
    add = md.append
    add("# How the trainings of 3D-1 ran, from their own records")
    add("")
    add(
        f"Written {now}. Made by `write_up.py` from `curves.json`, which `curves.py` makes "
        f"from the frozen records of the queue. Both can be run again."
    )
    add("")
    add(
        "**Read.** Of each of the 50 trainings under `" + RUNS + "`: `record.json`, of which "
        "ten keys were kept (`curve`, `loss_first`, `loss_last`, `fixed_windows_lumen_loss`, "
        "`steps`, `rate`, `seconds`, `seconds_a_step_median`, `started`, `finished`), and "
        "`log.jsonl`. Beside them `trained_out.json`, `queue.log`, the harness's `train.py`, "
        "`nets.py` and `data.py`, and what the protocol (4.2, 6, 8), its addenda and "
        "`COORDINATOR.md` say on the guard."
    )
    add("")
    add(
        "**Not read.** `scores.json`, a making, any answers, the keys `threshold` and `test` "
        "that the queue added to a record, any file of a test eye."
    )
    add("")
    add(
        "**What the numbers are.** Every number here is of the training side: a loss on the "
        "volumes that an arm was trained on, or a time. None is a score. None comes from a "
        "test eye or from a threshold field. The loss of an arm is taken on its own training "
        "volumes, so the level of one arm's loss cannot be held against another's: nothing "
        "here says which arm does better. 3D-1 decided nothing. Where a number is used below "
        "to plan a successor, it is pilot information from an experiment that decided "
        "nothing."
    )
    add("")
    add("**Words.**")
    add(
        "- *Rate*: the learning rate, the size of the change of the weights in one step. "
        "*Schedule*: how the rate runs over the steps of a training."
    )
    add(
        "- *Twin*: the same arm and seed trained again from its first weights, with twice "
        "the steps (protocol, 4.2)."
    )
    add(
        "- *A-scan*: one column of a volume along depth. *Lumen, kind, tail*: the three "
        "things a 3D network answers for a voxel (inside a vessel or not; artery, vein or "
        "capillary; the copy that a vessel leaves below itself in depth)."
    )
    add("- *sd*: standard deviation. *se*: standard error.")
    add(
        "- *The loss of the guard*: `fixed_windows_lumen_loss` of a record. The lumen loss "
        "(cross-entropy plus soft Dice) on 64 fixed windows of the arm's own training "
        "volumes, without changes of the values, after the last step. One number a run."
    )
    add(
        "- *The batch loss*: the lumen loss of the batches that the network was trained on, "
        "with the changes of the values (turns, gamma, blur, noise, gain). `log.jsonl` has "
        "its mean over every 50 steps."
    )
    add(
        "- *Ratio*: a loss after twice the steps over the loss before. The line of the guard "
        "is 0.95: at or above it an arm is 'trained out' (protocol, 4.2)."
    )
    add("")
    add(
        "Measured, assumed and judged are kept apart: a sentence that is not marked is "
        "measured or is arithmetic on what was measured; *assumed* and *judgement* are "
        "written where they apply."
    )
    add("")
    add("## In short")
    add("")
    for i, sentence in enumerate(in_short, start=1):
        add(f"{i}. {sentence}")
    add("")
    add("![The lumen loss against the step, every arm](curves.png)")
    add("")
    add("## 1. What was trained, and how")
    add("")
    fixed = c["fixed_by_the_code"]["constants"]
    add(
        f"From `train.py` and `nets.py`. The 3D network is a U-Net of {fixed['PARAMETERS_3D']:,} "
        f"parameters (widths 8, 16, 32). A step takes {fixed['BATCH']['3']} windows of 16 x "
        f"{fixed['WINDOW']['3']} x {fixed['WINDOW']['3']}: "
        f"{c['fixed_by_the_code']['a_scans_a_step_3d']:,} A-scans. A 2D reference takes "
        f"{fixed['BATCH']['2']} windows of {fixed['WINDOW']['2']} x {fixed['WINDOW']['2']}: "
        f"{c['fixed_by_the_code']['a_scans_a_step_2d']:,} A-scans, 4.5 times as many. The "
        f"optimiser is AdamW (weight decay {fixed['WEIGHT_DECAY']}), the top rate "
        f"{fixed['RATE']}, with two threads. The loss that is minimised is lumen + "
        f"{fixed['WEIGHT_KIND']} kind + {fixed['WEIGHT_TAIL']} tail (2D: lumen + 0.5 kind + "
        f"0.5 large + 0.5 capillary). The last weights are kept and no others."
    )
    add("")
    add(
        "50 trainings: three seeds of 2,000 steps for each of eight arms (24); a twin of "
        "4,000 steps of seed 0 for each arm (8); seeds 1 and 2 at 4,000 steps for R, H, N, Z, "
        "X and 2D-V (12); a twin of 8,000 steps of seed 0 for those six (6). R0 and 2D-P have "
        "nothing beyond their twin of 4,000 steps. Every log is the curve of its record "
        f"(checked: {str(c['read']['every_log_is_the_curve_of_its_record']).lower()})."
    )
    add("")
    add("## 2. The loss of the guard at 2,000, 4,000 and 8,000 steps")
    add("")
    add(
        "Seed 0, as the guard read it. Source: `record.json`, key "
        "`fixed_windows_lumen_loss`, of the runs `{arm}_s0`, `{arm}_s0_4000`, "
        "`{arm}_s0_8000`; the ratios and words are those of `trained_out.json` to the last "
        f"digit (largest difference {g['largest_difference_to_trained_out_json']}). In "
        "`curves.json`: `guard`."
    )
    add("")
    add(guard_table)
    add("")
    add(
        "H was 'trained out' at 2,000 steps by its own ratio and was trained again all the "
        "same, because a row that holds it against R needs both arms at the same length "
        "(4.2). At 4,000 steps H was the one 3D arm besides R that was not."
    )
    add("")
    add(
        "The same loss for all three seeds, with the ratio that each seed would have given. "
        "A run of 4,000 steps of seed 1 or 2 is a twin of that seed in every respect. "
        "Spread is the standard deviation over the mean. In `curves.json`: "
        "`spread_between_seeds`, `ratios_by_seed`."
    )
    add("")
    add(seeds_table)
    add("")
    add("## 3. The lumen loss along each run")
    add("")
    add(
        "The batch loss, from `log.jsonl` (key `lumen`). 'End' is the mean over the last "
        "tenth of the steps of a run, and over the seeds that have the length. One point of "
        f"a log (the mean of 50 steps) moves by about "
        f"{c['noise_of_one_point_of_a_log']['3D']['median_percent']:.1f} % from the next, "
        "late in a run. In `curves.json`: `along_the_runs`, and under `curves` every point."
    )
    add("")
    add(along_table)
    add("")
    add("Three things show.")
    add("")
    add(
        f"- **The loss falls to the last step.** In no run does it turn up: the lowest mean "
        f"over 200 steps lies at {min(lowest.values()):.2f} of the run or later in all "
        f"{len(lowest)} runs."
    )
    add(
        f"- **The batch loss follows the steps done, not the place in the schedule.** The "
        f"last two columns hold a longer run, at the step where the shorter run ended, "
        f"against the end of the shorter run. There the rate of the longer run stands at "
        f"{100 * schedule['4000']['factor_at_half']:.0f} % of the top, the rate of the "
        f"shorter at 1 %. The {len(same_step)} numbers lie between {min(same_step):.3f} and "
        f"{max(same_step):.3f}; their mean is {same_mean:.3f} and their standard deviation "
        f"{same_sd:.3f}. So the end of a schedule, where the rate is near nothing, left the "
        f"batch loss no lower than a run that was still at more than half its top rate."
    )
    lumen_2_to_4 = [
        along[arm]["ratio_a_doubling_of_the_last_tenth_mean_of_seeds"]["lumen"][
            "2000_to_4000"
        ]
        for arm in THREE[:5]
    ]
    add(
        f"- **The loss of the guard falls faster than the batch loss.** For R the loss of "
        f"the guard was {guard_over_batch['R']['2000']:.3f} of the batch loss at the end of "
        f"2,000 steps, {guard_over_batch['R']['4000']:.3f} at 4,000 and "
        f"{guard_over_batch['R']['8000']:.3f} at 8,000; the share falls with the length in "
        f"every arm but 2D-P. By the batch loss the five 3D arms with three lengths lie on "
        f"the other side of the line from 2,000 to 4,000 steps (ratios "
        f"{min(lumen_2_to_4):.3f} to {max(lumen_2_to_4):.3f}, where the loss of the guard "
        f"has {min(by_seed[arm]['mean'] for arm in THREE[:5]):.3f} to "
        f"{max(by_seed[arm]['mean'] for arm in THREE[:5]):.3f} as the mean of three seeds). "
        f"The fixed windows have no changes of the values; the network came to fit such "
        f"windows faster than changed ones. Which loss a guard reads decided its word here."
    )
    add("")
    add(
        "The parts of the loss, as the fall in % with each doubling (batch loss, end of the "
        "runs, mean of the seeds). The guard reads the first part only."
    )
    add("")
    add(parts_table)
    add("")
    add(
        f"In the arms that were trained on eyes (R, H, Z, X, R0) the kind loss fell by "
        f"{min(kind_falls):.0f} to {max(kind_falls):.0f} % with each doubling. For R it went "
        f"from {sum(along['R']['last_tenth_by_seed']['kind']['2000']) / 3:.3f} to "
        f"{sum(along['R']['last_tenth_by_seed']['kind']['4000']) / 3:.3f} to "
        f"{along['R']['last_tenth_by_seed']['kind']['8000'][0]:.3f}. The kind loss fell "
        f"{kind_times} as the lumen loss of the same batches. *Judgement:* the output for "
        f"the vessel kind was much further from its end than the lumen output, and a guard on "
        f"the lumen loss does not see that."
    )
    add("")
    add("## 4. Is a power of the steps a fair description?")
    add("")
    add(
        "**The loss of the guard at three lengths.** A straight line of ln(loss) against "
        "ln(steps), by least squares over every run of an arm (seven runs; four for R0 and "
        "2D-P). The standard error takes the noise of one run from the spread between seeds "
        f"(3D arms but Z: {100 * noises['3D but Z']['2000']:.1f} % at 2,000 steps and "
        f"{100 * noises['3D but Z']['4000']:.2f} % at 4,000; Z: "
        f"{100 * noises['Z']['2000']:.1f} and {100 * noises['Z']['4000']:.1f} %; 2D: "
        f"{100 * noises['2D']['2000']:.2f} and {100 * noises['2D']['4000']:.2f} %), and "
        "*assumes* the noise at 8,000 steps to be that at 4,000. In `curves.json`: "
        "`power_of_the_steps`, `noise_of_the_guard`."
    )
    add("")
    add(power_table)
    add("")
    add(
        "The last two columns are the test of the form: the loss at 8,000 steps against the "
        "power drawn through the means at 2,000 and 4,000. Every arm lies within one "
        "standard deviation of its noise. So a power of the steps is a fair description of "
        "what was measured. It is a weak test: three lengths, and one run at the longest."
    )
    add("")
    add(
        "One fault of these fits has to be known. The longest length has seed 0 alone, and "
        f"seed 0 ran low (section 5.2: {-effect['3d_at_4000']['seed_effect_percent'][0]:.1f} "
        "% below the mean of the seeds at 4,000 steps). Held against three seeds at the "
        "shorter lengths that makes a fitted fall a little too steep. By seed 0 alone the "
        "ratio a doubling, as the mean of its two doublings, is "
        + ", ".join(
            f"{arm} {power[arm]['ratio_a_doubling_of_seed_0_alone']:.3f}" for arm in THREE
        )
        + ". The truth of an arm lies between its two numbers or near them."
    )
    add("")
    add(
        f"**Does the fall slow?** Three views, none of them sharp. (a) The guard's own two "
        f"ratios, seed 0: the second less the first is "
        + ", ".join(
            f"{arm} {v:+.3f}"
            for arm, v in zip(drift["arms"], drift["second_ratio_less_first_by_arm"])
        )
        + f"; mean {drift['mean']:+.4f}, standard error {drift['se_of_the_mean']:.4f}. "
        f"(b) The ends of the batch loss (table of section 3), the same difference: "
        + ", ".join(f"{arm} {v:+.3f}" for arm, v in batch_change.items())
        + f"; mean {sum(batch_change.values()) / len(batch_change):+.4f}. (c) The curve "
        f"inside the run of 8,000 steps, 140 points from step 1,000 on:"
    )
    add("")
    add(inside_table)
    add("")
    add(
        f"Inside a run of 8,000 steps the batch loss of a 3D arm fell by a ratio of "
        f"{min(inside_ratios_3d):.3f} to {max(inside_ratios_3d):.3f} a doubling. The square "
        f"term, which says whether the fall slows, is above zero in all six runs "
        f"({', '.join(f'{v:.1f}' for v in square_terms)} standard errors). That speaks for a "
        f"slight slowing. But inside one run the rate falls towards the end, which by itself "
        f"slows the last steps; these fits cannot part the two. A floor under the loss fits "
        f"anywhere from none to nine tenths of the last loss (Z from step 1,000: 0.70 to "
        f"0.94). In `curves.json`: `inside_the_runs`."
    )
    add("")
    add(
        "**At 16,000 and 32,000 steps.** The loss of the guard, for a fresh training of that "
        "length with the same schedule stretched. 'A power of the steps' is the fitted line; "
        "its range is two standard deviations for one new run, by the noise alone. 'Slowing' "
        f"lets the ratio rise by the five arms' mean ({drift['mean']:+.4f}) with every "
        f"further doubling, 'slowing much' by that mean plus two standard errors "
        f"({drift['mean'] + 2 * drift['se_of_the_mean']:+.4f}); both start from seed 0 at "
        "8,000 steps and are *judgement*, not fits."
    )
    add("")
    add(projected_table)
    add("")
    add(
        "How uncertain this is. The range in brackets is the small part: it knows the noise "
        "of a run and nothing else. The large part is the form. Between 'a power of the "
        "steps' and 'no further fall' (the number at 8,000 steps) nothing is ruled out by "
        "what was measured: each arm has one run at 8,000 steps and none beyond, and the "
        "schedule is stretched with the steps, so no run shows what a longer one does after "
        "its own last step. For R that is "
        f"{r['projected']['32000']['a_power_of_the_steps']:.3f} to "
        f"{g['R']['loss_of_seed_0']['8000']:.3f} at 32,000 steps. By seed 0's own two ratios "
        f"carried on, R would stand at "
        f"{r['projected']['16000']['from_seed_0_at_8000_by_its_own_two_ratios']:.3f} and "
        f"{r['projected']['32000']['from_seed_0_at_8000_by_its_own_two_ratios']:.3f}, H at "
        f"{h['projected']['16000']['from_seed_0_at_8000_by_its_own_two_ratios']:.3f} and "
        f"{h['projected']['32000']['from_seed_0_at_8000_by_its_own_two_ratios']:.3f}. "
        "*Judgement:* the likeliest is the power or a little above it."
    )
    add("")
    add("## 5. The guard itself")
    add("")
    add("### 5.1 What the schedule does when the steps are doubled")
    add("")
    add(
        "`train.py`, `rate_factor(step, steps)`: for the first 5 % of the steps the rate "
        "rises in a line from nearly nothing to the top rate; after that it falls as half a "
        "cosine to 1 % of the top at the last step. Both parts are given as shares of the "
        "whole. So with twice the steps every part lasts twice as long, and nothing else "
        "changes: the top rate, the last rate and the shape are the same. In `curves.json`: "
        "`fixed_by_the_code.schedule`."
    )
    add("")
    add(schedule_table)
    add("")
    add(
        "The twin is another training, not the same one carried on. It has the first "
        "weights of its seed (`set_seed(seed)` before the network is built) and a generator "
        "of windows of its own (`[arm, seed, steps]`). So a ratio of the guard holds two "
        "things at once: twice the steps at every rate, and another draw of windows and "
        "changes. The second is noise."
    )
    add("")
    add(
        "With such a schedule a longer run is a better-trained network at every length that "
        "was tried. 'Falls by less than 5 % when the steps are doubled' then asks that the "
        "curve of loss against steps has flattened to an exponent below 0.074 (2 to the "
        f"power -0.074 is 0.95). The fitted exponents of the 3D arms are "
        f"{power['X']['exponent']:.3f} to {power['Z']['exponent']:.3f}."
    )
    add("")
    add("### 5.2 How much of a ratio is noise")
    add("")
    add(
        f"The guard has one run at each length. The other seeds say how far such a ratio "
        f"moves: the three ratios of an arm from 2,000 to 4,000 steps (table of section 2) "
        f"have a standard deviation of "
        + ", ".join(f"{arm} {by_seed[arm]['sd']:.3f}" for arm in THREE)
        + f". Pooled over the five 3D arms: **{sd_ratio:.4f}**. From 4,000 to 8,000 steps "
        f"it is not measured; the spread between seeds was "
        f"{line['sd_of_one_ratio_4000_to_8000_not_measured']['the_spread_between_seeds_at_4000_over_that_at_2000']:.2f} "
        f"times as large at 4,000 steps as at 2,000, so it is *assumed* to lie between "
        f"{sd_low:.4f} and {sd_ratio:.4f}. A part of the spread is shared by the arms of a "
        f"seed (the ratios of seeds 0, 1 and 2 lie at "
        + ", ".join(f"{v:+.3f}" for v in by_seed["seed_part_of_a_ratio"])
        + f" about the mean of their arm); with that part taken out a ratio still moves by "
        f"{by_seed['sd_of_a_ratio_without_the_seed_part']:.4f}."
    )
    add("")
    add(
        "Against that noise, seed 0 lay this far from the line (ratio less 0.95): "
        + "; ".join(
            f"{arm} "
            + ", ".join(f"{v:+.3f}" for v in line["seed_0_less_the_line"][arm].values())
            for arm in ARMS
        )
        + f". {sum(1 for v in off_line if v <= 0.012)} of the {len(off_line)} ratios of the "
        f"3D arms lie within 0.012 of the line, about one standard deviation. The two 2D "
        f"references lie 0.020 to 0.027 above it, with a noise of "
        f"{by_seed['2D-V']['sd']:.3f}: for them the line was not close."
    )
    add("")
    add(
        "What the other seeds would have said at 2,000 steps: "
        + "; ".join(
            f"{arm}: " + ", ".join("-" if w is None else w for w in words)
            for arm, words in line["words_at_2000_by_seed"].items()
            if arm in THREE
        )
        + "."
    )
    add("")
    add(
        "The chance of the word 'trained out', by the true ratio of an arm and the noise of "
        "its measurement (*arithmetic on a normal spread*). In `curves.json`: `the_line`."
    )
    add("")
    add(chance_table)
    add("")
    ill = line["if_the_true_ratio_of_a_3d_arm_were"]["0.945"]
    lean = "the_same_if_the_two_draws_lean_against_each_other_by_half"
    add(
        f"An arm whose true ratio is 0.945, as R's and H's fitted ratios nearly are, is "
        f"called 'trained out' about one time in three. R stands in every row. *Assuming* "
        f"the same true ratio at both doublings and draws that do not depend on each other, "
        f"the chance that R passes at neither 2,000 nor 4,000 steps, so that no row has a "
        f"word, is {ill['at_4000_sd_high']['r_passes_at_neither_so_no_row_has_a_word']:.2f} "
        f"to {ill['at_4000_sd_low']['r_passes_at_neither_so_no_row_has_a_word']:.2f}. The "
        f"two ratios share the run of 4,000 steps, so they lean against each other; with "
        f"that the chance is {ill['at_4000_sd_high'][lean]:.2f} to "
        f"{ill['at_4000_sd_low'][lean]:.2f}. The chance of a word for a row of R and another "
        f"3D arm is {ill['at_4000_sd_low']['a_row_of_r_and_another_3d_arm_has_a_word']:.2f} "
        f"to {ill['at_4000_sd_high']['a_row_of_r_and_another_3d_arm_has_a_word']:.2f}. "
        f"*Judgement:* for arms that fall by 5 to 6 % a doubling, a line at 5 % made "
        f"'every row not decided' about as likely as not, whatever the arms would have "
        f"shown."
    )
    add("")
    add(
        f"A seed is also a start. Every 3D arm of a seed has the same first weights. At "
        f"2,000 steps seed 0 ended lowest in "
        f"{', '.join(seed0['arms_in_which_seed_0_is_lowest'])} "
        f"({len(seed0['arms_in_which_seed_0_is_lowest'])} of {len(seed0['arms'])}); the "
        f"seeds lie at "
        + ", ".join(f"{v:+.1f} %" for v in seed0["seed_effect_percent"])
        + f" about the mean of their arm. Shuffling the seeds inside every arm gives as "
        f"much in {100 * seed0['share_of_shuffles_with_as_much_seed_effect']:.1f} % of the "
        f"{seed0['shuffles']:,} ways. At 4,000 steps: "
        + ", ".join(f"{v:+.1f} %" for v in effect["3d_at_4000"]["seed_effect_percent"])
        + f" ({100 * effect['3d_at_4000']['share_of_shuffles_with_as_much_seed_effect']:.1f} "
        f"% of the ways). The twin shares its start with its base, so this does not bias a "
        f"ratio; it says that three seeds are three starts for the whole experiment. In "
        f"`curves.json`: `seed_effect`."
    )
    add("")
    add("### 5.3 What the line would have had to be")
    add("")
    low_2000 = line["lowest_ratio_of_seed_0_at_2000"]
    low_4000 = line["lowest_ratio_of_seed_0_at_4000"]
    low_any = line["lowest_ratio_of_any_seed_at_2000"]
    by_arm = line["lowest_ratio_of_any_seed_at_2000_by_arm"]
    add(
        f"For the arms as they trained. By seed 0, as the guard reads: every arm passes at "
        f"2,000 steps with a line at {low_2000[0]:.3f} or below ({low_2000[1]} is the "
        f"lowest), and at 4,000 steps with a line at {low_4000[0]:.3f} or below "
        f"({low_4000[1]}): a fall of {100 * (1 - low_2000[0]):.1f} % and "
        f"{100 * (1 - low_4000[0]):.1f} % allowed in the place of 5 %. R alone needs "
        f"{g['R']['ratio_2000_to_4000']:.3f} at both lengths. For every seed at 2,000 steps: "
        f"{low_any[0]:.3f} ({low_any[1]}, seed {low_any[2]}); without Z "
        f"{min(by_arm[arm] for arm in ('R', 'H', 'N', 'X')):.3f}. For an arm with a true "
        f"ratio of 0.945 to pass nine times in ten, the line would have to lie at "
        f"{0.945 - 1.2816 * sd_ratio:.3f}: a fall of about 7 % allowed."
    )
    add("")
    add(
        "*Judgement:* this is no advice to move the line. A line of 7 % would have passed "
        "arms that still fall by 5 to 6 % with every doubling. It would say that their fall is "
        "below 7 %, not that a difference between two of them holds. A line drawn after the "
        "ratios are known is fitted to them."
    )
    add("")
    add("### 5.4 Can the line be met at a length that this machine can run?")
    add("")
    add(
        "For R and H. Each number is given twice, for the two readings of where the arm "
        f"stands: the ratio fitted over all its runs (R {r['ratio_a_doubling']:.3f}, H "
        f"{h['ratio_a_doubling']:.3f}) and the ratio of seed 0 alone (R "
        f"{r['ratio_a_doubling_of_seed_0_alone']:.3f}, H "
        f"{h['ratio_a_doubling_of_seed_0_alone']:.3f}). 'Does not slow' keeps the ratio; "
        "'slows' lets it rise by the five arms' mean with every doubling after 8,000 steps "
        f"(*judgement*). One twin has the measured noise ({sd_ratio:.4f}). In `curves.json`: "
        "`reach_of_the_line`."
    )
    add("")
    add(reach_table)
    add("")
    add(
        f"The line can be hit at any length, as H hit it at 2,000 steps: the arms stand "
        f"at it or just below it. It cannot be met with assurance. The word nine times in "
        f"ten needs a true ratio of "
        f"{line['true_ratio_for_the_word_nine_times_in_ten']['one_twin_sd_low']:.3f} to "
        f"{line['true_ratio_for_the_word_nine_times_in_ten']['one_twin_sd_measured']:.3f} "
        f"with one twin, so the fall has to slow by 0.01 to 0.02 from where it is. If it "
        f"does not slow, that never comes. If it slows as the mean of five arms says (and "
        f"that mean is itself not told from zero), it comes at 32,000 to 64,000 steps. A "
        f"row needs the arm on three seeds at that length and the twin at twice the length: "
        f"for R alone at 32,000 steps that is {3 * hours('3D', 32000):.0f} hours and "
        f"{h64:.1f} hours, and R is one arm of five. *Judgement:* not on this machine in the "
        f"time that 3D-1 had; and nothing measured says that the line is met with assurance "
        f"at any length."
    )
    add("")
    add("## 6. What the guard is for, and other ways to serve that purpose")
    add("")
    add(
        "Protocol, 4.2: 'A difference between two arms after the same number of steps can "
        "be a difference in how far each has come.' The guard answers with a line on each "
        "arm by itself: an arm has arrived when its own training loss falls by less than 5 % "
        "for twice the steps."
    )
    add("")
    add(
        "What the records say about that answer. The 3D arms had not arrived by that line, "
        "and nothing measured shows them on the way to it: their loss fell by 5 to 6 % "
        "with every doubling, at both doublings. The line asks of each arm something that "
        "these trainings do not give at any length tried. And it does not ask what a row "
        "needs: whether the difference that the row reads would move if both arms were "
        "trained on. Two arms that fall at the same rate can hold a steady difference while "
        "neither has 'arrived'; two arms that pass the line can still drift apart in a score "
        f"that the line never saw (the guard read the lumen loss, and the kind loss fell "
        f"{kind_times})."
    )
    add("")
    add(
        "Eight ways follow: the five that the task names, and three more. Costs are for "
        "this machine at the median pace of 3D-1 (section 7)."
    )
    add("")
    for i, way in enumerate(ways, start=1):
        add(f"### 6.{i} {way['way']}")
        add("")
        add(f"**What.** {way['what']}")
        add("")
        add(f"**Cost.** {way['cost']}")
        add("")
        add(f"**What the records of 3D-1 say.** {way['what_the_records_of_3d_1_say']}")
        add("")
        add("**How it can mislead.**")
        for item in way["how_it_can_mislead"]:
            add(f"- {item}")
        add("")
    judgement = (
        "The purpose is a statement about a difference, so the check belongs on the "
        "difference: the third way, with the fifth as its plain form, on a field that is no "
        "test, with a tolerance fixed from the margin of the row before any training. It "
        "needs trainings of the kind that 3D-1 ran, every arm at two lengths on three seeds, "
        "with eyes of its own for the test. The guard on an arm's own loss measures "
        "something else, and at 5 % it sat on the rate at which every 3D arm was still "
        "falling. If a guard on the arm's own loss is kept beside it, it should be taken on "
        "all three seeds and its line should come from a pilot that has measured a doubling."
    )
    add(f"*Judgement, for a designer.* {judgement}")
    add("")
    add("## 7. The cost")
    add("")
    add(
        "From `queue.log` (start and end of every job, with the load of the machine) and "
        "from the logs (seconds a step, as the mean of every 50 steps). Trainings ran one "
        "at a time at nice 5 with two threads, on four processors that three other runs "
        "shared. In `curves.json`: `cost`."
    )
    add("")
    add(cost_table)
    add("")
    add(
        f"**Seconds a step.** 3D: the mean of a run lies between "
        f"{c3['seconds_a_step_mean_lowest']:.3f} and {c3['seconds_a_step_mean_highest']:.3f} "
        f"s (median {c3['seconds_a_step_mean_median']:.3f}); the median that a record keeps "
        f"(`seconds_a_step_median`) between {c3['seconds_a_step_median_lowest']:.3f} and "
        f"{c3['seconds_a_step_median_highest']:.3f}. By arm the median of those medians is "
        + ", ".join(
            f"{arm} {row['median_of_the_medians']:.3f}" for arm, row in c3["by_arm"].items()
        )
        + f": the arms do not differ in pace beyond what the hour of the day did. 2D: "
        f"{c2['seconds_a_step_mean_lowest']:.3f} to {c2['seconds_a_step_mean_median']:.3f} s "
        f"(one run at {c2['seconds_a_step_mean_highest']:.3f}: the first training of the "
        f"queue). A job spent {c3['seconds_of_a_job_beside_its_steps_range'][0]:.0f} to "
        f"{c3['seconds_of_a_job_beside_its_steps_range'][1]:.0f} s beside its steps "
        f"(3D; 2D {c2['seconds_of_a_job_beside_its_steps_range'][0]:.0f} to "
        f"{c2['seconds_of_a_job_beside_its_steps_range'][1]:.0f})."
    )
    add("")
    add(
        f"**The load.** The slowest 3D run took {c3['slowest_over_fastest_run']:.2f} times "
        f"as long a step as the fastest. Inside the runs, 50 steps took between "
        f"{c3['fastest_50_steps_of_any_run']:.3f} and "
        f"{c3['slowest_50_steps_of_any_run']:.3f} s a step. The load that `queue.log` notes "
        f"at the start and the end of a job (it counts the training's own two threads) ran "
        f"from {c3['against_the_load']['load_lowest']:.1f} to "
        f"{c3['against_the_load']['load_highest']:.1f} as the mean of the two; a step took "
        f"{1000 * c3['against_the_load']['seconds_a_step_more_for_each_1_of_load']:.0f} ms "
        f"more for each 1 of load (correlation "
        f"{c3['against_the_load']['correlation']:.2f}: two looks at the load say little "
        f"about a run of 10 to 40 minutes). The {len(early)} 3D runs that started before "
        f"16:45 UTC on 5 December took {sum(early) / len(early):.3f} s a step on average, the "
        f"{len(late)} later ones {sum(late) / len(late):.3f}. *Judgement:* plan with the "
        f"median and allow 15 % either way."
    )
    add("")
    add(
        "**Hours of one training** (steps times the pace of a run, plus what a job spends "
        "beside its steps):"
    )
    add("")
    add(hours_table)
    add("")
    add("**Hours of a set of trainings** (median pace; arithmetic):")
    add("")
    add(design_table)
    add("")
    queue = cost["the_queue"]
    add(
        f"The queue of 3D-1 ran {queue['hours']:.1f} hours: {queue['hours_in_3d_trainings']:.1f} "
        f"in 39 3D trainings ({queue['steps_trained_3d']:,} steps), "
        f"{queue['hours_in_2d_trainings']:.1f} in 11 2D trainings "
        f"({queue['steps_trained_2d']:,} steps), "
        f"{queue['hours_in_everything_else']:.1f} in everything else."
    )
    add("")
    add(
        "**The jobs that are no training** do not grow with the steps; they grow with the "
        "number of runs and of volumes:"
    )
    add("")
    add(job_table)
    add("")
    add(
        "A threshold job reads the six scans of the threshold field and searches the "
        "thresholds; a test job read the twelve scans of the two test eyes. Arm N takes "
        "about twice as long in both."
    )
    add("")
    add("## 8. Not known")
    add("")
    for item in not_known:
        add(f"- {item}")
    add("")
    add("## 9. For the coordinator")
    add("")
    for item in for_the_coordinator:
        add(f"- {item}")
    add("")
    add("## 10. Files")
    add("")
    for name, what in files.items():
        add(f"- `{name}`: {what}")
    add("")
    (HERE / "how_they_trained.md").write_text("\n".join(md))

    # ---------------------------------------------------------------- the result in full
    result: dict[str, Any] = {
        "what_this_is": "How the trainings of experiment 3D-1 ran, from their own records: "
        "the result in full. Training side only. 3D-1 decided nothing; where a number here "
        "is used to plan a successor it is pilot information.",
        "written": now,
        "folder": str(HERE),
        "read": c["read"],
        "not_read": "scores.json, any making, any answers, the keys threshold and test of a "
        "record, any file of a test eye",
        "words": {
            "the loss of the guard": "record key fixed_windows_lumen_loss: lumen loss on 64 "
            "fixed windows of the arm's own training volumes, no changes of the values, "
            "after the last step",
            "the batch loss": "lumen loss of the training batches, with the changes of the "
            "values; log.jsonl, mean over every 50 steps",
            "ratio": "loss after twice the steps over the loss before; the line is 0.95",
        },
        "in_short": in_short,
        "1_the_loss_against_the_steps": {
            "guard_seed_0": {arm: g[arm] for arm in ARMS},
            "three_seeds": {arm: by_seed[arm] for arm in ARMS},
            "spread_between_seeds": spread,
            "batch_loss_along_the_runs": {
                arm: {
                    "end_of_run_mean_of_seeds": {
                        steps: sum(values) / len(values)
                        for steps, values in along[arm]["last_tenth_by_seed"]["lumen"].items()
                    },
                    "ratio_a_doubling": along[arm][
                        "ratio_a_doubling_of_the_last_tenth_mean_of_seeds"
                    ],
                    "the_longer_run_at_the_step_where_the_shorter_ended": along[arm][
                        "the_longer_run_at_the_step_where_the_shorter_ended"
                    ],
                }
                for arm in ARMS
            },
            "a_power_of_the_steps": power,
            "is_it_fair": "Yes, within the noise, for every arm with three lengths: the "
            "loss at 8,000 steps lies within one standard deviation of the power through "
            "2,000 and 4,000. A weak test: three lengths, one run at the longest.",
            "does_the_fall_slow": {
                "the_guards_two_ratios": drift,
                "inside_the_run_of_8000_steps": {
                    arm: inside[f"{arm}_s0_8000"] for arm in THREE
                },
                "answer": "Not shown. The guard's ratios: second less first "
                f"{drift['mean']:+.4f} (se {drift['se_of_the_mean']:.4f}). Inside a run of "
                "8,000 steps the square term is above zero in all six runs, which speaks for "
                "a slight slowing, but the falling rate inside a run does the same.",
            },
            "at_16000_and_32000": {arm: power[arm]["projected"] for arm in THREE},
            "how_uncertain": "The range by the noise is the small part. The form is the "
            "large part: between a power of the steps and no further fall nothing is ruled "
            "out. One run of 8,000 steps an arm, none longer, and a schedule that is "
            "stretched with the steps, so no run shows what a longer one does after its own "
            "last step.",
        },
        "2_the_guard_itself": {
            "what_the_schedule_does": {
                "from": "train.py, rate_factor(step, steps)",
                "in_words": "5 % of the steps a linear warm-up to the top rate 0.002, then "
                "half a cosine down to 1 % of it at the last step. With twice the steps "
                "every part lasts twice as long and nothing else changes. The twin has the "
                "first weights of its seed and a generator of windows of its own ([arm, "
                "seed, steps]): it is another training, not the same one carried on.",
                "by_length": schedule,
            },
            "exponent_that_the_line_asks_for": -math.log2(0.95),
            "noise_of_a_ratio": {
                "sd_measured_2000_to_4000_pooled_3d": sd_ratio,
                "sd_by_arm": {arm: by_seed[arm]["sd"] for arm in THREE},
                "sd_4000_to_8000_not_measured_assumed_between": [sd_low, sd_ratio],
                "seed_0_less_the_line": line["seed_0_less_the_line"],
                "words_at_2000_by_seed": line["words_at_2000_by_seed"],
                "chance_of_the_word_by_true_ratio": line[
                    "chance_of_the_word_trained_out_by_true_ratio"
                ],
                "if_the_true_ratio_of_a_3d_arm_were": line[
                    "if_the_true_ratio_of_a_3d_arm_were"
                ],
                "the_seed_is_a_start": effect,
            },
            "what_the_line_would_have_had_to_be": {
                "every_arm_by_seed_0_at_2000": low_2000,
                "every_arm_by_seed_0_at_4000": low_4000,
                "r_alone_by_seed_0": [
                    g["R"]["ratio_2000_to_4000"],
                    g["R"]["ratio_4000_to_8000"],
                ],
                "every_seed_at_2000": low_any,
                "every_seed_at_2000_by_arm": by_arm,
                "for_a_true_ratio_of_0.945_to_pass_nine_times_in_ten": 0.945
                - 1.2816 * sd_ratio,
                "judgement": "No advice to move the line: a line drawn after the ratios are "
                "known is fitted to them, and it would say nothing about a difference "
                "between two arms.",
            },
            "can_the_line_be_met_on_this_machine": {
                "by_doubling": reach,
                "hours_of_a_3d_training": {
                    str(steps): hours("3D", steps) for steps in (8000, 16000, 32000, 64000)
                },
                "answer": "The line can be hit at any length (the arms stand at it or just "
                "below it), but not met with assurance. If the fall does not slow, a twin gives "
                f"the word with a chance of {span('R', '8000_to_16000', stays, one_twin)} for "
                f"R and {span('H', '8000_to_16000', stays, one_twin)} for H at every length. "
                "The word nine times in ten needs the fall to slow by 0.01 to 0.02 in the "
                "ratio; if it slows as the five arms' mean says, that comes at 32,000 to "
                f"64,000 steps, where a twin takes {h64:.1f} to {2 * h64:.1f} hours. Not on "
                "this machine in the time that 3D-1 had.",
            },
        },
        "3_what_the_guard_is_for_and_other_ways": {
            "purpose": "Protocol 4.2: a difference between two arms after the same number "
            "of steps can be a difference in how far each has come.",
            "what_the_records_say_about_the_guard": "The line asks of each arm something "
            "that these trainings do not give at any length tried (a fall below 5 % a "
            "doubling), and it does not ask what a row needs: whether the difference that "
            "the row reads would move if both arms were trained on.",
            "ways": ways,
            "judgement": judgement,
        },
        "4_the_cost": {
            "seconds_a_step": {
                kind: {
                    key: cost[kind][key]
                    for key in (
                        "runs",
                        "seconds_a_step_mean_lowest",
                        "seconds_a_step_mean_median",
                        "seconds_a_step_mean_highest",
                        "seconds_a_step_median_lowest",
                        "seconds_a_step_median_median",
                        "seconds_a_step_median_highest",
                        "slowest_over_fastest_run",
                        "fastest_50_steps_of_any_run",
                        "slowest_50_steps_of_any_run",
                        "seconds_of_a_job_beside_its_steps_range",
                        "against_the_load",
                        "by_arm",
                        "by_length",
                    )
                }
                for kind in ("3D", "2D")
            },
            "hours_of_one_training": {
                kind: {
                    str(steps): {
                        "fastest_run": hours(kind, steps, "at_the_fastest_run"),
                        "median_run": hours(kind, steps),
                        "slowest_run": hours(kind, steps, "at_the_slowest_run"),
                    }
                    for steps in (2000, 4000, 8000, 16000, 32000, 64000)
                }
                for kind in ("3D", "2D")
            },
            "hours_of_a_set_of_trainings_median_pace": design,
            "jobs_that_are_no_training": jobs,
            "the_queue": cost["the_queue"],
            "note": "Thresholds, test eyes and rules do not grow with the steps. Trainings "
            "ran at nice 5 with two threads, one at a time, on four processors shared with "
            "three other runs. Plan with the median and allow 15 % either way (judgement).",
        },
        "not_known": not_known,
        "for_the_coordinator": for_the_coordinator,
        "files": {str((HERE / name).resolve()): what for name, what in files.items()},
    }
    (HERE.parent / "dynamics.json").write_text(json.dumps(result, indent=1) + "\n")
    print(f"written: {HERE / 'how_they_trained.md'} and {HERE.parent / 'dynamics.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
