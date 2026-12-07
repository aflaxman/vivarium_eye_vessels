"""How the trainings of experiment 3D-1 ran, from their own records.

    /opt/vev/bin/python -B curves.py [--runs DIR] [--harness DIR] [--out DIR] [--no-figure]

Reads the TRAINING SIDE of the frozen queue and nothing else:

- of every run folder ``{arm}_s{seed}[_{steps}]`` the file ``record.json``, of which ten keys
  are kept (``KEYS``) and every other key is dropped without being looked at, printed or
  stored (the queue added ``threshold`` and ``test`` to a record later: they are not read);
- of every run folder the file ``log.jsonl`` (the losses of the training every 50 steps);
- ``trained_out.json`` (the two losses and the word of the guard for every arm);
- ``queue.log`` (when each job started and ended, and the load of the machine then);
- the text of the harness's ``train.py`` and ``nets.py``, for their constants. The text is
  parsed, never imported and never run.

It opens no score, no threshold, no answer and no file of a test eye, and it trains nothing.

Writes ``curves.json`` (every number of ``how_they_trained.md``) and, where matplotlib is
there, ``curves.png``: the lumen loss of the training against the step for every arm, the
three lengths of run drawn over each other, with the loss of the guard at the end of each run.
"""

from __future__ import annotations

import argparse
import ast
import itertools
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

import numpy as np

EXP1 = Path(
    "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b"
    "/scratchpad/three_d/exp1"
)
KEYS = (
    "curve",
    "loss_first",
    "loss_last",
    "fixed_windows_lumen_loss",
    "steps",
    "rate",
    "seconds",
    "seconds_a_step_median",
    "started",
    "finished",
)
RUN = re.compile(r"(2D-V|2D-P|R0|R|H|N|Z|X)_s(\d+)(?:_(\d+))?")
ARMS = ("R", "H", "N", "Z", "X", "R0", "2D-V", "2D-P")
ARMS_3D = ("R", "H", "N", "Z", "X", "R0")
ARMS_2D = ("2D-V", "2D-P")
SEEDS = (0, 1, 2)
LENGTHS = (2000, 4000, 8000)
LONGER = (16000, 32000)
LINE = 0.95
WHAT_AN_ARM_IS = {
    "R": "the main arm",
    "H": "the ceiling",
    "N": "tubes for eyes",
    "Z": "the stack as built",
    "X": "one fixed physics",
    "R0": "R without tails",
    "2D-V": "2D reference",
    "2D-P": "2D reference",
}


def rounded(value: Any, digits: int = 6) -> Any:
    """Floats rounded for the file; containers walked; NaN written as null."""
    if isinstance(value, dict):
        return {str(key): rounded(item, digits) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [rounded(item, digits) for item in value]
    if isinstance(value, (float, np.floating)):
        return None if not math.isfinite(float(value)) else round(float(value), digits)
    if isinstance(value, np.integer):
        return int(value)
    return value


def normal_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def sd(values: list[float]) -> float:
    """The standard deviation with n - 1 below; NaN for fewer than two values."""
    return float(np.std(values, ddof=1)) if len(values) > 1 else float("nan")


# ---------------------------------------------------------------- what the code fixes


def constants_of(source: Path, names: tuple[str, ...]) -> dict[str, Any]:
    """The literal values of names that a module assigns at its top. The text is parsed."""
    found: dict[str, Any] = {}
    for node in ast.parse(source.read_text()).body:
        if not isinstance(node, ast.Assign) or len(node.targets) != 1:
            continue
        target = node.targets[0]
        try:
            value = ast.literal_eval(node.value)
        except ValueError:
            continue
        if isinstance(target, ast.Name):
            pairs = [(target.id, value)]
        elif isinstance(target, ast.Tuple) and isinstance(value, tuple):
            pairs = [(item.id, part) for item, part in zip(target.elts, value)]
        else:
            continue
        found.update({name: part for name, part in pairs if name in names})
    missing = [name for name in names if name not in found]
    if missing:
        raise SystemExit(f"{source} does not assign {missing} as literals.")
    return found


def rate_factor(step: int, steps: int, warm_up: float, last_rate: float) -> float:
    """The factor on the rate at a step: written again here from train.py, ``rate_factor``
    (5 % linear warm-up, then a cosine down to 1 % of the rate). Not the harness's code."""
    warm = max(1, int(warm_up * steps))
    if step < warm:
        return (step + 1) / warm
    along = (step - warm) / max(1, steps - warm)
    return last_rate + (1.0 - last_rate) * 0.5 * (1.0 + math.cos(math.pi * along))


def schedule_of(steps: int, fixed: dict[str, Any]) -> dict[str, Any]:
    factors = np.array(
        [rate_factor(s, steps, fixed["WARM_UP"], fixed["LAST_RATE"]) for s in range(steps)]
    )
    warm = max(1, int(fixed["WARM_UP"] * steps))
    return {
        "steps": steps,
        "warm_up_steps": warm,
        "sum_of_factors": float(factors.sum()),
        "sum_of_rates": float(factors.sum() * fixed["RATE"]),
        "steps_at_half_the_rate_or_more": int((factors >= 0.5).sum()),
        "steps_below_a_tenth_after_warm_up": int((factors[warm:] < 0.1).sum()),
        "steps_below_a_twentieth_after_warm_up": int((factors[warm:] < 0.05).sum()),
        "factor_at_a_quarter": float(factors[steps // 4 - 1]),
        "factor_at_half": float(factors[steps // 2 - 1]),
        "factor_at_three_quarters": float(factors[3 * steps // 4 - 1]),
        "factor_at_the_last_step": float(factors[-1]),
        "rate_at_the_last_step": float(factors[-1] * fixed["RATE"]),
    }


# ---------------------------------------------------------------- reading the records


def read_runs(runs_dir: Path) -> dict[tuple[str, int, int], dict[str, Any]]:
    """Every run by (arm, seed, steps): the ten keys of its record and its log."""
    found: dict[tuple[str, int, int], dict[str, Any]] = {}
    for folder in sorted(runs_dir.iterdir()):
        match = RUN.fullmatch(folder.name)
        if match is None or not (folder / "record.json").is_file():
            continue
        whole = json.loads((folder / "record.json").read_text())
        kept = {key: whole[key] for key in KEYS}
        del whole
        arm, seed = match.group(1), int(match.group(2))
        steps = int(match.group(3) or 2000)
        if kept["steps"] != steps:
            raise SystemExit(f"{folder.name}: the record says {kept['steps']} steps.")
        log = [json.loads(line) for line in (folder / "log.jsonl").read_text().splitlines()]
        kept["log_is_the_curve"] = log == kept["curve"]
        kept["run"] = folder.name
        found[(arm, seed, steps)] = kept
    return found


def read_queue(path: Path) -> dict[str, Any]:
    """The jobs of the queue: name, start, end, seconds, nice, load at start and at end."""
    start = re.compile(r"(\S+) start  (.+?) \(nice (\d+), load ([\d.]+)\)")
    end = re.compile(r"(\S+) end    (.+?) after (\d+) s \(exit (-?\d+), load ([\d.]+)\)")
    jobs: dict[str, dict[str, Any]] = {}
    lines = path.read_text().splitlines()
    for line in lines:
        if found := start.fullmatch(line):
            jobs[found.group(2)] = {
                "started": found.group(1),
                "nice": int(found.group(3)),
                "load_at_start": float(found.group(4)),
            }
        elif found := end.fullmatch(line):
            jobs[found.group(2)].update(
                ended=found.group(1),
                seconds=int(found.group(3)),
                exit=int(found.group(4)),
                load_at_end=float(found.group(5)),
            )
    return {"jobs": jobs, "first_line": lines[0], "last_line": lines[-1]}


def seconds_between(first: str, second: str) -> float:
    from datetime import datetime

    form = "%Y-%m-%dT%H:%M:%SZ"
    return (datetime.strptime(second, form) - datetime.strptime(first, form)).total_seconds()


# ---------------------------------------------------------------- the guard


def loss(runs: dict, arm: str, seed: int, steps: int) -> float | None:
    run = runs.get((arm, seed, steps))
    return None if run is None else float(run["fixed_windows_lumen_loss"])


def guard_table(runs: dict, trained_out: dict[str, Any]) -> dict[str, Any]:
    """Seed 0 of every arm at the three lengths, the ratios, and the file of the queue."""
    table: dict[str, Any] = {}
    largest = 0.0
    for arm in ARMS:
        losses = {str(steps): loss(runs, arm, 0, steps) for steps in LENGTHS}
        row: dict[str, Any] = {"loss_of_seed_0": losses}
        for first, second in ((2000, 4000), (4000, 8000)):
            a, b = losses[str(first)], losses[str(second)]
            if a is None or b is None:
                continue
            ratio = b / a
            row[f"ratio_{first}_to_{second}"] = ratio
            row[f"fall_in_percent_{first}_to_{second}"] = 100.0 * (1.0 - ratio)
            row[f"word_at_{first}"] = "trained out" if ratio >= LINE else "not trained out"
            entry = trained_out[f"at_{first}"].get(arm)
            if entry is not None:
                largest = max(largest, abs(entry["ratio"] - ratio))
                if entry["word"] != row[f"word_at_{first}"]:
                    raise SystemExit(f"{arm} at {first}: the word differs from the queue's.")
        if "ratio_2000_to_4000" in row and "ratio_4000_to_8000" in row:
            row["second_ratio_less_first"] = (
                row["ratio_4000_to_8000"] - row["ratio_2000_to_4000"]
            )
        table[arm] = row
    table["largest_difference_to_trained_out_json"] = largest
    return table


def spread_table(runs: dict) -> dict[str, Any]:
    """The loss of the guard over the three seeds, by arm and length."""
    table: dict[str, Any] = {}
    for arm in ARMS:
        for steps in LENGTHS:
            values = [loss(runs, arm, seed, steps) for seed in SEEDS]
            have = [v for v in values if v is not None]
            if not have:
                continue
            table.setdefault(arm, {})[str(steps)] = {
                "by_seed": values,
                "mean": float(np.mean(have)),
                "sd": sd(have),
                "cv_percent": 100.0 * sd(have) / float(np.mean(have)),
                "lowest_seed": int(
                    np.argmin([v if v is not None else np.inf for v in values])
                ),
            }
    return table


def ratios_by_seed(runs: dict) -> dict[str, Any]:
    """The ratio of the guard as each seed would have given it at 2,000 steps (a run of
    4,000 steps of seed s is a twin of seed s in every respect), and the loss at 8,000
    steps of seed 0 over the loss at 4,000 of each seed."""
    table: dict[str, Any] = {}
    for arm in ARMS:
        first = []
        for seed in SEEDS:
            a, b = loss(runs, arm, seed, 2000), loss(runs, arm, seed, 4000)
            first.append(None if a is None or b is None else b / a)
        have = [r for r in first if r is not None]
        row: dict[str, Any] = {
            "ratio_2000_to_4000_by_seed": first,
            "words_by_seed": [
                None if r is None else ("trained out" if r >= LINE else "not trained out")
                for r in first
            ],
        }
        if len(have) == 3:
            row["mean"], row["sd"] = float(np.mean(have)), sd(have)
            row["seeds_on_both_sides_of_the_line"] = min(have) < LINE <= max(have)
            row["seed_0_less_the_line_in_sd"] = (have[0] - LINE) / sd(have)
            cvs = []
            for steps in (2000, 4000):
                values = [loss(runs, arm, seed, steps) for seed in SEEDS]
                cvs.append(sd(values) / float(np.mean(values)))
            row["sd_if_the_runs_were_independent"] = float(np.mean(have)) * math.hypot(*cvs)
            devs = [
                [math.log(loss(runs, arm, seed, steps)) for seed in SEEDS]
                for steps in (2000, 4000)
            ]
            row["correlation_of_the_seeds_at_2000_and_4000"] = float(
                np.corrcoef(devs[0], devs[1])[0, 1]
            )
        eight = loss(runs, arm, 0, 8000)
        if eight is not None:
            row["loss_at_8000_of_seed_0_over_4000_by_seed"] = [
                eight / loss(runs, arm, seed, 4000) for seed in SEEDS
            ]
        table[arm] = row
    three_d = [table[arm]["sd"] for arm in ARMS_3D if "sd" in table[arm]]
    table["pooled_sd_of_a_ratio_3d"] = float(np.sqrt(np.mean(np.square(three_d))))
    table["pooled_over"] = [arm for arm in ARMS_3D if "sd" in table[arm]]
    # ratio = arm + seed + rest: what is left when the part that a seed has in every arm
    # (its first weights) is taken out
    grid = np.array(
        [table[arm]["ratio_2000_to_4000_by_seed"] for arm in table["pooled_over"]]
    )
    centred = grid - grid.mean(axis=1, keepdims=True)
    of_seed = centred.mean(axis=0)
    rest = centred - of_seed
    table["seed_part_of_a_ratio"] = [float(v) for v in of_seed]
    table["sd_of_a_ratio_without_the_seed_part"] = float(
        np.sqrt((rest**2).sum() / ((grid.shape[0] - 1) * (grid.shape[1] - 1)))
    )
    return table


def seed_effect(runs: dict, arms: tuple[str, ...], steps: int) -> dict[str, Any]:
    """ln(loss) = arm + seed + rest over the arms that have three seeds at a length. The
    seed sets the first weights, the same for every 3D arm (train.py: ``set_seed`` before
    ``nets.build``). The test shuffles the seeds inside every arm, in every way."""
    have = [arm for arm in arms if all((arm, seed, steps) in runs for seed in SEEDS)]
    y = np.array([[math.log(loss(runs, arm, seed, steps)) for seed in SEEDS] for arm in have])
    centred = y - y.mean(axis=1, keepdims=True)
    effect = centred.mean(axis=0)
    rest = centred - effect
    df_rest = (len(have) - 1) * (len(SEEDS) - 1)
    statistic = float(np.var(effect))
    orders = list(itertools.permutations(range(len(SEEDS))))
    count = total = 0
    for chosen in itertools.product(orders, repeat=len(have) - 1):
        shuffled = np.vstack(
            [centred[0]] + [centred[i + 1][list(order)] for i, order in enumerate(chosen)]
        )
        total += 1
        count += float(np.var(shuffled.mean(axis=0))) >= statistic - 1e-15
    return {
        "arms": have,
        "steps": steps,
        "seed_effect_percent": [100.0 * float(e) for e in effect],
        "sd_of_the_rest_percent": 100.0 * float(np.sqrt((rest**2).sum() / df_rest)),
        "sd_between_seeds_percent_pooled": 100.0
        * float(np.sqrt((centred**2).sum() / (len(have) * (len(SEEDS) - 1)))),
        "arms_in_which_seed_0_is_lowest": [
            arm for arm, row in zip(have, y) if int(np.argmin(row)) == 0
        ],
        "share_of_shuffles_with_as_much_seed_effect": count / total,
        "shuffles": total,
    }


# ---------------------------------------------------------------- a power of the steps


def noise_of_the_guard(runs: dict) -> dict[str, dict[str, float]]:
    """The spread of ln(loss of the guard) of one run about the mean of its three seeds,
    pooled over the arms of a class, at 2,000 and at 4,000 steps. Arm Z has a class of its
    own: its seeds lie three to four times as far apart as those of the other 3D arms."""
    classes = {"3D but Z": ("R", "H", "N", "X", "R0"), "Z": ("Z",), "2D": ARMS_2D}
    found: dict[str, dict[str, float]] = {}
    for name, arms in classes.items():
        row: dict[str, float] = {}
        for steps in (2000, 4000):
            squares, freedom = 0.0, 0
            for arm in arms:
                if all((arm, seed, steps) in runs for seed in SEEDS):
                    y = np.log([loss(runs, arm, seed, steps) for seed in SEEDS])
                    squares += float(((y - y.mean()) ** 2).sum())
                    freedom += len(SEEDS) - 1
            row[str(steps)] = math.sqrt(squares / freedom)
            row[f"degrees_of_freedom_{steps}"] = freedom
        row["8000_and_longer_assumed"] = row["4000"]
        found[name] = row
    return found


def class_of(arm: str) -> str:
    return "2D" if arm in ARMS_2D else ("Z" if arm == "Z" else "3D but Z")


def power_fit(
    runs: dict, arm: str, noises: dict[str, dict[str, float]], drift: float, drift_se: float
) -> dict[str, Any]:
    """ln(loss of the guard) against log2(steps / 2000) over every run of an arm, by least
    squares. The errors come from the noise of one run at each length (``noise_of_the_guard``)
    and take the runs as independent of each other."""
    noise = noises[class_of(arm)]
    points = [
        (math.log2(steps / 2000), math.log(run["fixed_windows_lumen_loss"]), seed, steps)
        for (a, seed, steps), run in sorted(runs.items())
        if a == arm
    ]
    x = np.array([p[0] for p in points])
    y = np.array([p[1] for p in points])
    sigma = np.array(
        [
            noise[str(p[3])] if p[3] < 8000 else noise["8000_and_longer_assumed"]
            for p in points
        ]
    )
    slope, intercept = np.polyfit(x, y, 1)
    residual = y - (intercept + slope * x)
    sxx = float(((x - x.mean()) ** 2).sum())
    found: dict[str, Any] = {
        "runs": len(points),
        "lengths": sorted({p[3] for p in points}),
        "ratio_a_doubling": math.exp(slope),
        "fall_a_doubling_percent": 100.0 * (1.0 - math.exp(slope)),
        "exponent": -slope / math.log(2.0),
        "se_of_the_ratio": math.exp(slope)
        * math.sqrt(float((((x - x.mean()) / sxx) ** 2 * sigma**2).sum())),
        "residual_sd_percent": (
            100.0 * float(np.sqrt((residual**2).sum() / (len(points) - 2)))
            if len(points) > 2
            else None
        ),
    }
    if 8000 not in found["lengths"]:
        found["note"] = (
            "two lengths only: the form cannot be tested, and nothing is projected"
        )
        return found
    means = {
        steps: float(np.mean([p[1] for p in points if p[3] == steps])) for steps in LENGTHS
    }
    at_8000 = loss(runs, arm, 0, 8000)
    off = means[8000] - (2.0 * means[4000] - means[2000])
    found["loss_at_8000_over_the_line_through_2000_and_4000"] = math.exp(off)
    found["in_units_of_its_noise"] = off / math.sqrt(
        noise["8000_and_longer_assumed"] ** 2
        + 4.0 * noise["4000"] ** 2 / 3.0
        + noise["2000"] ** 2 / 3.0
    )
    projected: dict[str, Any] = {}
    for steps in LONGER:
        x0 = math.log2(steps / 2000)
        middle = math.exp(intercept + slope * x0)
        weights = 1.0 / len(points) + (x0 - x.mean()) * (x - x.mean()) / sxx
        se_line = math.sqrt(float((weights**2 * sigma**2).sum()))
        se_run = math.hypot(se_line, noise["8000_and_longer_assumed"])
        doublings = int(round(math.log2(steps / 8000)))
        ratio_0 = found["ratio_a_doubling"]
        slowing, slowing_much = at_8000, at_8000
        for k in range(1, doublings + 1):
            slowing *= min(1.0, ratio_0 + k * drift)
            slowing_much *= min(1.0, ratio_0 + k * (drift + 2.0 * drift_se))
        projected[str(steps)] = {
            "a_power_of_the_steps": middle,
            "range_of_one_new_run_2_sd": [
                middle * math.exp(-2.0 * se_run),
                middle * math.exp(2.0 * se_run),
            ],
            "se_percent_of_the_fitted_line": 100.0 * se_line,
            "se_percent_of_one_new_run": 100.0 * se_run,
            "from_seed_0_at_8000_by_the_same_power": at_8000 * ratio_0**doublings,
            "from_seed_0_at_8000_by_its_own_two_ratios": at_8000
            * math.sqrt(at_8000 / loss(runs, arm, 0, 2000)) ** doublings,
            "the_fall_slows_as_the_pooled_drift": slowing,
            "the_fall_slows_as_the_drift_plus_2_se": slowing_much,
            "no_further_fall": at_8000,
        }
    found["projected"] = projected
    found["ratio_a_doubling_of_seed_0_alone"] = math.sqrt(at_8000 / loss(runs, arm, 0, 2000))
    return found


def chance_of_the_word(ratio: float, noise: float) -> float:
    """The chance that one draw of a ratio lies at the line or above it."""
    return 1.0 - normal_cdf((LINE - ratio) / noise)


def chance_of_neither(ratio: float, noise_1: float, noise_2: float, rho: float) -> float:
    """The chance that two draws of a ratio both lie below the line, where the draws are
    normal and correlated by ``rho``: the integral over the first draw, on a fine grid."""
    a1, a2 = (LINE - ratio) / noise_1, (LINE - ratio) / noise_2
    x = np.linspace(-8.0, a1, 20001)
    density = np.exp(-0.5 * x**2) / math.sqrt(2.0 * math.pi)
    inner = np.array([normal_cdf((a2 - rho * v) / math.sqrt(1.0 - rho**2)) for v in x])
    values = density * inner
    return float(((values[1:] + values[:-1]) * 0.5 * np.diff(x)).sum())


# ---------------------------------------------------------------- along a run


def blocks(run: dict[str, Any], name: str) -> np.ndarray:
    return np.array([row.get(name, np.nan) for row in run["curve"]], dtype=float)


def last_share(run: dict[str, Any], name: str, share: float) -> float:
    """The mean of a part of the loss over the last share of the steps of a run."""
    values = blocks(run, name)
    return float(values[-max(1, int(round(share * len(values)))) :].mean())


def at_steps(run: dict[str, Any], name: str, first: int, last: int) -> float:
    """The mean of a part of the loss over the steps first < step <= last."""
    steps = np.array([row["step"] for row in run["curve"]])
    return float(blocks(run, name)[(steps > first) & (steps <= last)].mean())


def along_the_runs(runs: dict) -> dict[str, Any]:
    table: dict[str, Any] = {}
    for arm in ARMS:
        parts = [name for name in runs[(arm, 0, 2000)]["curve"][0] if name not in ("step",)]
        parts = [name for name in parts if name != "seconds_a_step"]
        row: dict[str, Any] = {"parts_of_the_loss": parts}
        ends: dict[str, dict[int, list[float]]] = {name: {} for name in parts}
        quarters: dict[str, Any] = {}
        for steps in LENGTHS:
            have = [runs[(arm, seed, steps)] for seed in SEEDS if (arm, seed, steps) in runs]
            if not have:
                continue
            for name in parts:
                ends[name][steps] = [last_share(run, name, 0.1) for run in have]
            count = len(have[0]["curve"])
            quarters[str(steps)] = [
                float(
                    np.mean(
                        [
                            blocks(run, "lumen")[q * count // 4 : (q + 1) * count // 4].mean()
                            for run in have
                        ]
                    )
                )
                for q in range(4)
            ]
        row["lumen_by_quarter_of_the_run_mean_of_seeds"] = quarters
        row["last_tenth_by_seed"] = {
            name: {str(steps): values for steps, values in by.items()}
            for name, by in ends.items()
        }
        ratios: dict[str, Any] = {}
        for name in parts:
            for first, second in ((2000, 4000), (4000, 8000)):
                if first in ends[name] and second in ends[name]:
                    ratios.setdefault(name, {})[f"{first}_to_{second}"] = float(
                        np.mean(ends[name][second]) / np.mean(ends[name][first])
                    )
        row["ratio_a_doubling_of_the_last_tenth_mean_of_seeds"] = ratios
        same_step: dict[str, Any] = {}
        for first, second in ((2000, 4000), (4000, 8000)):
            pairs = [
                (runs[(arm, seed, first)], runs[(arm, seed, second)])
                for seed in SEEDS
                if (arm, seed, first) in runs and (arm, seed, second) in runs
            ]
            if pairs:
                same_step[f"{second}_at_step_{first}_over_the_end_of_{first}"] = float(
                    np.mean(
                        [
                            at_steps(longer, "lumen", int(0.9 * first), first)
                            / last_share(shorter, "lumen", 0.1)
                            for shorter, longer in pairs
                        ]
                    )
                )
        row["the_longer_run_at_the_step_where_the_shorter_ended"] = same_step
        if (arm, 0, 8000) in runs:
            long_run = runs[(arm, 0, 8000)]
            inside = [
                at_steps(long_run, "lumen", int(0.9 * t), t) for t in (1000, 2000, 4000, 8000)
            ]
            row["inside_the_run_of_8000_at_1000_2000_4000_8000"] = inside
            row["inside_the_run_of_8000_ratios"] = [
                inside[i + 1] / inside[i] for i in range(3)
            ]
        row["guard_over_the_last_tenth_of_the_training_lumen_loss"] = {
            str(steps): float(
                np.mean(
                    [
                        runs[(arm, seed, steps)]["fixed_windows_lumen_loss"]
                        / last_share(runs[(arm, seed, steps)], "lumen", 0.1)
                        for seed in SEEDS
                        if (arm, seed, steps) in runs
                    ]
                )
            )
            for steps in LENGTHS
            if (arm, 0, steps) in runs
        }
        table[arm] = row
    return table


def inside_a_run(run: dict[str, Any], first: int = 1000) -> dict[str, Any]:
    """The lumen loss of the training batches against the step inside one run, from step
    ``first`` on: ln(loss) as a straight line in ln(step) (a power of the steps), with a
    square term (a fall that slows or quickens), and as a power above a floor. A point is
    the mean of 50 steps and stands at their middle. The errors take the points as
    independent of each other; the rate falls along a run, which no form here knows."""
    steps = np.array([row["step"] for row in run["curve"]], dtype=float) - 24.5
    values = blocks(run, "lumen")
    keep = steps >= first
    t, level = steps[keep], values[keep]
    last = float(run["steps"])
    u, y = np.log(t / last), np.log(level)
    n = len(u)
    design = np.vstack([np.ones(n), u]).T
    beta, rss, *_ = np.linalg.lstsq(design, y, rcond=None)
    rss_line = float(((y - design @ beta) ** 2).sum())
    s_line = math.sqrt(rss_line / (n - 2))
    se_slope = s_line / math.sqrt(float(((u - u.mean()) ** 2).sum()))
    design2 = np.vstack([np.ones(n), u, u**2]).T
    beta2, *_ = np.linalg.lstsq(design2, y, rcond=None)
    rss_square = float(((y - design2 @ beta2) ** 2).sum())
    s_square = math.sqrt(rss_square / (n - 3))
    se_c = s_square * math.sqrt(float(np.linalg.inv(design2.T @ design2)[2, 2]))
    ln2 = math.log(2.0)
    found: dict[str, Any] = {
        "from_step": first,
        "points": n,
        "exponent": -float(beta[1]),
        "ratio_a_doubling": math.exp(float(beta[1]) * ln2),
        "se_of_the_ratio": math.exp(float(beta[1]) * ln2) * ln2 * se_slope,
        "spread_about_the_line_percent": 100.0 * s_line,
        "square_term": float(beta2[2]),
        "square_term_over_its_se": float(beta2[2]) / se_c,
        "with_the_square_term_ratio_at_the_end": math.exp(float(beta2[1]) * ln2),
        "with_the_square_term_next_doubling": min(
            1.0, math.exp(float(beta2[1]) * ln2 + float(beta2[2]) * ln2**2)
        ),
        "with_the_square_term_doubling_after": min(
            1.0, math.exp(float(beta2[1]) * ln2 + 3.0 * float(beta2[2]) * ln2**2)
        ),
    }
    # a power above a floor: for every floor on a grid the best power, by weighted squares
    best: tuple[float, float, float, float] | None = None
    profile = []
    for floor in np.linspace(0.0, 0.98 * float(level.min()), 99):
        z = np.log(level - floor)
        weight = (level - floor) / level
        fit, *_ = np.linalg.lstsq(design * weight[:, None], z * weight, rcond=None)
        model = floor + np.exp(fit[0] + fit[1] * u)
        rss_floor = float(((y - np.log(model)) ** 2).sum())
        profile.append((float(floor), rss_floor))
        if best is None or rss_floor < best[1]:
            best = (float(floor), rss_floor, float(fit[0]), float(fit[1]))
    assert best is not None
    floor, rss_floor, lnc, slope = best
    allowed = rss_floor * (1.0 + 3.9 / (n - 3))
    inside = [f for f, r in profile if r <= allowed]
    end_level = math.exp(float(beta[0]))

    def at(multiple: float) -> float:
        return floor + math.exp(lnc + slope * math.log(multiple))

    found.update(
        {
            "floor_best_as_share_of_the_loss_at_the_end": floor / end_level,
            "floor_range_as_share_of_the_loss_at_the_end": [
                min(inside) / end_level,
                max(inside) / end_level,
            ],
            "no_floor_is_inside_the_range": profile[0][1] <= allowed,
            "with_the_best_floor_next_doubling": at(2.0) / at(1.0),
            "with_the_best_floor_doubling_after": at(4.0) / at(2.0),
        }
    )
    return found


def inside_the_runs(runs: dict) -> dict[str, Any]:
    table: dict[str, Any] = {}
    for (arm, seed, steps), run in sorted(runs.items()):
        if steps >= 4000:
            row = {"from_1000": inside_a_run(run, 1000)}
            if steps == 8000:
                row["from_2000"] = inside_a_run(run, 2000)
            table[run["run"]] = row
    summary: dict[str, Any] = {}
    for arm in ARMS:
        ratios = [
            table[runs[(arm, seed, 4000)]["run"]]["from_1000"]["ratio_a_doubling"]
            for seed in SEEDS
            if (arm, seed, 4000) in runs
        ]
        summary[arm] = {
            "ratio_a_doubling_inside_runs_of_4000_by_seed": ratios,
            "sd_between_seeds": sd(ratios),
        }
        if (arm, 0, 8000) in runs:
            summary[arm]["inside_the_run_of_8000"] = table[f"{arm}_s0_8000"]["from_1000"][
                "ratio_a_doubling"
            ]
    table["by_arm"] = summary
    return table


def lowest_point(run: dict[str, Any]) -> float:
    """Where in a run the mean over 200 steps of its lumen loss is lowest, as a share."""
    smooth = np.convolve(blocks(run, "lumen"), np.ones(4) / 4.0, mode="valid")
    return float((int(np.argmin(smooth)) + 4) / len(run["curve"]))


def block_noise(runs: dict) -> dict[str, Any]:
    """How much one point of a log (the mean of 50 steps) moves from the next, late in a
    run: the spread of the differences of neighbours over the last quarter, over root 2."""
    found: dict[str, list[float]] = {"3D": [], "2D": []}
    for (arm, _seed, _steps), run in runs.items():
        values = np.log(blocks(run, "lumen"))
        tail = values[-len(values) // 4 :]
        found["2D" if arm in ARMS_2D else "3D"].append(float(np.std(np.diff(tail), ddof=1)))
    return {
        kind: {"median_percent": 100.0 * float(np.median(v)) / math.sqrt(2.0), "runs": len(v)}
        for kind, v in found.items()
    }


# ---------------------------------------------------------------- the cost


def cost_table(runs: dict, queue: dict[str, Any]) -> dict[str, Any]:
    jobs = queue["jobs"]
    per_run: dict[str, Any] = {}
    for (arm, seed, steps), run in sorted(runs.items()):
        seconds = blocks(run, "seconds_a_step")
        sizes = np.diff([0] + [row["step"] for row in run["curve"]])
        in_steps = float((seconds * sizes).sum())
        job = jobs[f"train {run['run']}"]
        per_run[run["run"]] = {
            "arm": arm,
            "seed": seed,
            "steps": steps,
            "started": run["started"],
            "finished": run["finished"],
            "seconds_of_the_record": run["seconds"],
            "seconds_of_the_job": job["seconds"],
            "seconds_in_steps": in_steps,
            "seconds_beside_the_steps": run["seconds"] - in_steps,
            "seconds_a_step_median": run["seconds_a_step_median"],
            "seconds_a_step_mean": in_steps / steps,
            "seconds_a_step_fastest_50": float(seconds.min()),
            "seconds_a_step_slowest_50": float(seconds.max()),
            "load_at_start": job["load_at_start"],
            "load_at_end": job["load_at_end"],
            "nice": job["nice"],
        }
    table: dict[str, Any] = {"runs": per_run}
    for kind, arms in (("3D", ARMS_3D), ("2D", ARMS_2D)):
        rows = [row for row in per_run.values() if row["arm"] in arms]
        medians = np.array([row["seconds_a_step_median"] for row in rows])
        means = np.array([row["seconds_a_step_mean"] for row in rows])
        load = np.array([(row["load_at_start"] + row["load_at_end"]) / 2 for row in rows])
        slope, intercept = np.polyfit(load, means, 1)
        by_arm = {
            arm: {
                "runs": len([r for r in rows if r["arm"] == arm]),
                "median_of_the_medians": float(
                    np.median([r["seconds_a_step_median"] for r in rows if r["arm"] == arm])
                ),
                "lowest": float(
                    min(r["seconds_a_step_median"] for r in rows if r["arm"] == arm)
                ),
                "highest": float(
                    max(r["seconds_a_step_median"] for r in rows if r["arm"] == arm)
                ),
            }
            for arm in arms
        }
        by_length = {}
        for steps in LENGTHS:
            chosen = [r for r in rows if r["steps"] == steps]
            if chosen:
                by_length[str(steps)] = {
                    "runs": len(chosen),
                    "seconds_of_the_job_lowest": min(r["seconds_of_the_job"] for r in chosen),
                    "seconds_of_the_job_highest": max(
                        r["seconds_of_the_job"] for r in chosen
                    ),
                    "seconds_of_the_job_median": float(
                        np.median([r["seconds_of_the_job"] for r in chosen])
                    ),
                    "seconds_a_step_mean_lowest": min(
                        r["seconds_a_step_mean"] for r in chosen
                    ),
                    "seconds_a_step_mean_highest": max(
                        r["seconds_a_step_mean"] for r in chosen
                    ),
                }
        beside = [r["seconds_of_the_job"] - r["seconds_in_steps"] for r in rows]
        quick, usual, slow = float(means.min()), float(np.median(means)), float(means.max())
        hours = {
            str(steps): {
                "at_the_fastest_run": (steps * quick + float(np.median(beside))) / 3600.0,
                "at_the_median_run": (steps * usual + float(np.median(beside))) / 3600.0,
                "at_the_slowest_run": (steps * slow + float(np.median(beside))) / 3600.0,
            }
            for steps in LENGTHS + LONGER
        }
        table[kind] = {
            "runs": len(rows),
            "seconds_a_step_median_lowest": float(medians.min()),
            "seconds_a_step_median_median": float(np.median(medians)),
            "seconds_a_step_median_highest": float(medians.max()),
            "seconds_a_step_mean_lowest": quick,
            "seconds_a_step_mean_median": usual,
            "seconds_a_step_mean_highest": slow,
            "slowest_over_fastest_run": slow / quick,
            "fastest_50_steps_of_any_run": float(
                min(r["seconds_a_step_fastest_50"] for r in rows)
            ),
            "slowest_50_steps_of_any_run": float(
                max(r["seconds_a_step_slowest_50"] for r in rows)
            ),
            "seconds_of_a_job_beside_its_steps_median": float(np.median(beside)),
            "seconds_of_a_job_beside_its_steps_range": [
                float(min(beside)),
                float(max(beside)),
            ],
            "against_the_load": {
                "load_is": "the mean of the load at the start and at the end of the job "
                "(queue.log), which counts the training's own two threads",
                "seconds_a_step_at_load_0": float(intercept),
                "seconds_a_step_more_for_each_1_of_load": float(slope),
                "correlation": float(np.corrcoef(load, means)[0, 1]),
                "load_lowest": float(load.min()),
                "load_highest": float(load.max()),
            },
            "by_arm": by_arm,
            "by_length": by_length,
            "hours_of_one_training": hours,
        }
    other: dict[str, list[int]] = {}
    for name, job in jobs.items():
        if name.startswith("train "):
            continue
        if name.startswith(("thresholds ", "test eyes ")):
            what, run_name = name.rsplit(" ", 1)
            arm = RUN.fullmatch(run_name).group(1)
            group = "2D" if arm in ARMS_2D else ("3D, arm N" if arm == "N" else "3D, not N")
            other.setdefault(f"{what}: {group}", []).append(job["seconds"])
        else:
            other.setdefault(name, []).append(job["seconds"])
    table["jobs_that_are_no_training"] = {
        name: {
            "jobs": len(v),
            "seconds_lowest": min(v),
            "seconds_highest": max(v),
            "seconds_in_all": sum(v),
        }
        for name, v in other.items()
    }
    training = [job["seconds"] for name, job in jobs.items() if name.startswith("train ")]
    first = min(job["started"] for job in jobs.values())
    last = max(job["ended"] for job in jobs.values())
    table["the_queue"] = {
        "from": first,
        "to": last,
        "hours": seconds_between(first, last) / 3600.0,
        "trainings": len(training),
        "hours_in_trainings": sum(training) / 3600.0,
        "hours_in_3d_trainings": sum(
            job["seconds"]
            for name, job in jobs.items()
            if name.startswith("train ") and not name.startswith("train 2D")
        )
        / 3600.0,
        "hours_in_2d_trainings": sum(
            job["seconds"] for name, job in jobs.items() if name.startswith("train 2D")
        )
        / 3600.0,
        "hours_in_everything_else": (seconds_between(first, last) - sum(training)) / 3600.0,
        "steps_trained_3d": sum(s for (a, _, s) in runs if a in ARMS_3D),
        "steps_trained_2d": sum(s for (a, _, s) in runs if a in ARMS_2D),
    }
    return table


# ---------------------------------------------------------------- the figure


def figure(runs: dict, guard: dict[str, Any], out: Path) -> str | None:
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.lines import Line2D
    except ImportError:
        return None
    # one hue, light to dark, for the three lengths of run (an ordered scale); checked with
    # the validator of the chart guide (--ordinal): monotone, steps apart, light end 2.06:1
    colour = {2000: "#84b9f3", 4000: "#257de0", 8000: "#0e3d7e"}
    ink, quiet, grid, surface = "#191919", "#666666", "#e6e6e6", "#ffffff"
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.edgecolor": grid,
            "axes.labelcolor": quiet,
            "xtick.color": quiet,
            "ytick.color": quiet,
            "text.color": ink,
        }
    )
    fig, axes = plt.subplots(2, 4, figsize=(13.6, 7.7), sharex=True, sharey=True)
    fig.patch.set_facecolor(surface)
    for ax, arm in zip(axes.ravel(), ARMS):
        ax.set_facecolor(surface)
        for steps in LENGTHS:
            for seed in (2, 1, 0):
                run = runs.get((arm, seed, steps))
                if run is None:
                    continue
                x = np.array([row["step"] for row in run["curve"]], dtype=float)
                y = blocks(run, "lumen")
                smooth = np.convolve(y, np.ones(4) / 4.0, mode="valid")
                ax.plot(
                    x[3:],
                    smooth,
                    color=colour[steps],
                    linewidth=2.0 if seed == 0 else 0.8,
                    alpha=1.0 if seed == 0 else 0.55,
                    solid_capstyle="round",
                    solid_joinstyle="round",
                    zorder=3 if seed == 0 else 2,
                )
                ax.plot(
                    [steps],
                    [run["fixed_windows_lumen_loss"]],
                    marker="o",
                    markersize=7.5 if seed == 0 else 4.5,
                    markerfacecolor=colour[steps],
                    markeredgecolor=surface,
                    markeredgewidth=1.6 if seed == 0 else 0.8,
                    linestyle="none",
                    zorder=5 if seed == 0 else 4,
                    clip_on=False,
                )
        row = guard[arm]
        for first, second in ((2000, 4000), (4000, 8000)):
            key = f"ratio_{first}_to_{second}"
            if key in row:
                low = row["loss_of_seed_0"][str(second)]
                ax.annotate(
                    f"\u00d7{row[key]:.3f}",
                    xy=(math.sqrt(first * second), low * (0.915 if first == 2000 else 0.885)),
                    ha="center",
                    va="top",
                    fontsize=8,
                    color=ink,
                )
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlim(180, 9500)
        ax.set_ylim(0.235, 0.80)
        ax.set_xticks([250, 500, 1000, 2000, 4000, 8000])
        ax.set_xticklabels(["250", "500", "1,000", "2,000", "4,000", "8,000"])
        ax.set_yticks([0.25, 0.3, 0.4, 0.5, 0.6, 0.8])
        ax.set_yticklabels(["0.25", "0.3", "0.4", "0.5", "0.6", "0.8"])
        ax.minorticks_off()
        ax.grid(True, color=grid, linewidth=0.8, linestyle="-")
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.tick_params(length=0, labelsize=8)
        ax.set_title(arm, loc="left", fontsize=11, fontweight="bold", color=ink, pad=6)
        ax.set_title(WHAT_AN_ARM_IS[arm], loc="right", fontsize=9, color=quiet, pad=6)
    for ax in axes[1]:
        ax.set_xlabel("step of the training")
    for ax in axes[:, 0]:
        ax.set_ylabel("lumen loss")
    keys = [
        Line2D([], [], color=colour[steps], linewidth=2.0, label=f"run of {steps:,} steps")
        for steps in LENGTHS
    ] + [
        Line2D([], [], color=quiet, linewidth=2.0, label="seed 0 (the guard's seed)"),
        Line2D([], [], color=quiet, linewidth=0.8, alpha=0.6, label="seeds 1 and 2"),
        Line2D(
            [],
            [],
            marker="o",
            markersize=7.5,
            markerfacecolor=quiet,
            markeredgecolor=surface,
            linestyle="none",
            label="loss of the guard at the end of the run (64 fixed windows)",
        ),
    ]
    fig.legend(
        handles=keys,
        loc="upper left",
        bbox_to_anchor=(0.045, 0.905),
        ncol=6,
        frameon=False,
        fontsize=8.5,
        handlelength=2.2,
        columnspacing=1.6,
    )
    fig.suptitle(
        "With each doubling of the steps the loss of the guard fell by 3 to 6 % (3D arms) "
        "and 2 to 3 % (2D)",
        x=0.05,
        y=0.985,
        ha="left",
        fontsize=13,
        fontweight="bold",
        color=ink,
    )
    fig.text(
        0.05,
        0.945,
        "Experiment 3D-1, training side only. Lines: lumen loss of the training batches "
        "(with the changes of the values), mean over 200 steps. Both axes are logarithmic: "
        "a power of the steps is a straight line.\n"
        "Numbers: the loss of the guard after twice the steps over the loss before, seed 0. "
        "The line of the guard was 0.950: an arm at or above it was 'trained out'.",
        fontsize=9,
        color=quiet,
        ha="left",
        va="top",
        linespacing=1.5,
    )
    fig.subplots_adjust(
        left=0.05, right=0.985, top=0.81, bottom=0.075, wspace=0.07, hspace=0.2
    )
    path = out / "curves.png"
    fig.savefig(path, dpi=140, facecolor=surface)
    plt.close(fig)
    return str(path)


# ---------------------------------------------------------------- everything together


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--runs", default=str(EXP1 / "harness" / "runs"))
    parser.add_argument("--harness", default=str(EXP1 / "harness"))
    parser.add_argument("--out", default=str(Path(__file__).resolve().parent))
    parser.add_argument("--no-figure", action="store_true")
    args = parser.parse_args()
    runs_dir, harness, out = Path(args.runs), Path(args.harness), Path(args.out)

    fixed = constants_of(
        harness / "train.py",
        (
            "STEPS",
            "WINDOW",
            "BATCH",
            "RATE",
            "WEIGHT_DECAY",
            "WARM_UP",
            "LAST_RATE",
            "WEIGHT_KIND",
            "WEIGHT_TAIL",
            "WEIGHT_PROJECTED",
            "LOG_EVERY",
            "FIXED_WINDOWS",
            "FIXED_SEED",
        ),
    )
    fixed.update(constants_of(harness / "nets.py", ("THREADS", "PARAMETERS_3D")))
    runs = read_runs(runs_dir)
    trained_out = json.loads((runs_dir / "trained_out.json").read_text())
    queue = read_queue(runs_dir / "queue.log")

    guard = guard_table(runs, trained_out)
    spread = spread_table(runs)
    by_seed = ratios_by_seed(runs)
    effects = {
        "3d_at_2000": seed_effect(runs, ARMS_3D, 2000),
        "3d_at_4000": seed_effect(runs, ARMS_3D, 4000),
    }
    noises = noise_of_the_guard(runs)
    three_d = [arm for arm in ARMS_3D if "second_ratio_less_first" in guard[arm]]
    effects["the_five_3d_arms_with_three_lengths_at_2000"] = seed_effect(
        runs, tuple(three_d), 2000
    )
    changes = [guard[arm]["second_ratio_less_first"] for arm in three_d]
    drift = {
        "arms": three_d,
        "second_ratio_less_first_by_arm": changes,
        "mean": float(np.mean(changes)),
        "sd": sd(changes),
        "se_of_the_mean": sd(changes) / math.sqrt(len(changes)),
        "mean_ratio_2000_to_4000_seed_0": float(
            np.mean([guard[arm]["ratio_2000_to_4000"] for arm in three_d])
        ),
        "mean_ratio_4000_to_8000_seed_0": float(
            np.mean([guard[arm]["ratio_4000_to_8000"] for arm in three_d])
        ),
        "mean_ratio_2000_to_4000_three_seeds": float(
            np.mean([by_seed[arm]["mean"] for arm in three_d])
        ),
    }
    power = {
        arm: power_fit(runs, arm, noises, drift["mean"], drift["se_of_the_mean"])
        for arm in ARMS
    }

    # The noise of one ratio. From 2,000 to 4,000 steps it is measured: three seeds an arm.
    # From 4,000 to 8,000 it is not (one run of 8,000 an arm): "low" lets it shrink as the
    # spread between the seeds shrank from 2,000 to 4,000 steps, "high" leaves it as measured.
    sd_ratio = by_seed["pooled_sd_of_a_ratio_3d"]
    shrink = (
        effects["3d_at_4000"]["sd_between_seeds_percent_pooled"]
        / effects["the_five_3d_arms_with_three_lengths_at_2000"][
            "sd_between_seeds_percent_pooled"
        ]
    )
    sd_low = sd_ratio * shrink
    line: dict[str, Any] = {
        "line": LINE,
        "sd_of_one_ratio_2000_to_4000_measured": sd_ratio,
        "sd_of_one_ratio_4000_to_8000_not_measured": {
            "low": sd_low,
            "high": sd_ratio,
            "the_spread_between_seeds_at_4000_over_that_at_2000": shrink,
        },
        "lowest_ratio_of_seed_0_at_2000": min(
            (guard[arm]["ratio_2000_to_4000"], arm) for arm in ARMS
        ),
        "lowest_ratio_of_seed_0_at_4000": min(
            (guard[arm]["ratio_4000_to_8000"], arm)
            for arm in ARMS
            if "ratio_4000_to_8000" in guard[arm]
        ),
        "lowest_ratio_of_any_seed_at_2000": min(
            (ratio, arm, seed)
            for arm in ARMS
            for seed, ratio in enumerate(by_seed[arm]["ratio_2000_to_4000_by_seed"])
            if ratio is not None
        ),
        "lowest_ratio_of_any_seed_at_2000_by_arm": {
            arm: min(r for r in by_seed[arm]["ratio_2000_to_4000_by_seed"] if r is not None)
            for arm in ARMS
        },
        "lowest_mean_ratio_of_three_seeds_at_2000": min(
            (by_seed[arm]["mean"], arm) for arm in ARMS if "mean" in by_seed[arm]
        ),
        "seed_0_less_the_line": {
            arm: {
                key: guard[arm][key] - LINE
                for key in ("ratio_2000_to_4000", "ratio_4000_to_8000")
                if key in guard[arm]
            }
            for arm in ARMS
        },
        "chance_of_the_word_trained_out_by_true_ratio": {
            f"{ratio:.3f}": {
                "one_twin_sd_measured": chance_of_the_word(ratio, sd_ratio),
                "one_twin_sd_low": chance_of_the_word(ratio, sd_low),
                "mean_of_three_twins_sd_measured": chance_of_the_word(
                    ratio, sd_ratio / math.sqrt(3.0)
                ),
            }
            for ratio in (0.930, 0.940, 0.945, 0.950, 0.955, 0.960, 0.965, 0.970, 0.980)
        },
        "true_ratio_for_the_word_nine_times_in_ten": {
            "one_twin_sd_measured": LINE + 1.2816 * sd_ratio,
            "one_twin_sd_low": LINE + 1.2816 * sd_low,
            "mean_of_three_twins_sd_measured": LINE + 1.2816 * sd_ratio / math.sqrt(3.0),
        },
        "words_at_2000_by_seed": {arm: by_seed[arm]["words_by_seed"] for arm in ARMS},
    }
    illustration: dict[str, Any] = {
        "assumed": "one true ratio for a 3D arm at both doublings; the draws of the guard "
        "independent of each other; a 2D reference always passes; the rule of 4.2: a row is "
        "read at 2,000 steps if its arms pass there, else at 4,000 if they pass there. The "
        "two ratios of an arm share its run of 4,000 steps, which makes them lean against "
        "each other: with three runs of equal noise the correlation is -0.5, and one key "
        "gives the chance for that",
    }
    for ratio in (0.940, 0.945, 0.950, 0.955, 0.960):
        p2 = chance_of_the_word(ratio, sd_ratio)
        row = {"an_arm_passes_at_2000": p2}
        for name, noise in (("sd_low", sd_low), ("sd_high", sd_ratio)):
            p4 = chance_of_the_word(ratio, noise)
            row[f"at_4000_{name}"] = {
                "an_arm_passes_at_4000": p4,
                "r_passes_at_neither_so_no_row_has_a_word": (1.0 - p2) * (1.0 - p4),
                "the_same_if_the_two_draws_lean_against_each_other_by_half": chance_of_neither(
                    ratio, sd_ratio, noise, -0.5
                ),
                "a_row_of_r_and_a_2d_reference_or_a_rule_has_a_word": p2 + (1.0 - p2) * p4,
                "a_row_of_r_and_another_3d_arm_has_a_word": p2 * p2
                + (1.0 - p2 * p2) * p4 * p4,
            }
        illustration[f"{ratio:.3f}"] = row
    line["if_the_true_ratio_of_a_3d_arm_were"] = illustration
    # where the guard could be met: the ratio by the doubling, if it rises from here on
    reach: dict[str, Any] = {}
    for arm in ("R", "H"):
        bases = {
            "fitted over all runs": power[arm]["ratio_a_doubling"],
            "seed 0 alone": power[arm]["ratio_a_doubling_of_seed_0_alone"],
        }
        rows = []
        for k, (first, second) in enumerate(
            ((8000, 16000), (16000, 32000), (32000, 64000), (64000, 128000)), start=1
        ):
            for name, step in (
                ("the ratio stays", 0.0),
                ("it rises by the pooled drift", drift["mean"]),
                (
                    "it rises by the drift plus 2 se",
                    drift["mean"] + 2 * drift["se_of_the_mean"],
                ),
            ):
                for base_name, base in bases.items():
                    ratio = min(1.0, base + k * step)
                    rows.append(
                        {
                            "doubling": f"{first}_to_{second}",
                            "if": name,
                            "base": base_name,
                            "ratio": ratio,
                            "chance_of_the_word_one_twin_sd_measured": chance_of_the_word(
                                ratio, sd_ratio
                            ),
                            "chance_of_the_word_one_twin_sd_low": chance_of_the_word(
                                ratio, sd_low
                            ),
                            "chance_of_the_word_three_twins_sd_low": chance_of_the_word(
                                ratio, sd_low / math.sqrt(3.0)
                            ),
                        }
                    )
        reach[arm] = {"ratio_a_doubling_by_base": bases, "by_doubling": rows}

    result: dict[str, Any] = {
        "what_this_is": "How the trainings of experiment 3D-1 ran, from their own records. "
        "Training side only. Made by curves.py; every number of how_they_trained.md.",
        "read": {
            "runs_directory": str(runs_dir),
            "runs": len(runs),
            "keys_of_a_record_that_were_kept": list(KEYS),
            "keys_of_a_record_never_looked_at": "every other key; among them threshold and "
            "test, which the queue added to a record after its training",
            "other_files": [
                "log.jsonl of every run",
                "trained_out.json",
                "queue.log",
                "harness/train.py and harness/nets.py (as text, for constants)",
            ],
            "every_log_is_the_curve_of_its_record": all(
                run["log_is_the_curve"] for run in runs.values()
            ),
            "rates_of_the_records": sorted({run["rate"] for run in runs.values()}),
        },
        "fixed_by_the_code": {
            "constants": fixed,
            "a_scans_a_step_3d": fixed["BATCH"][3] * fixed["WINDOW"][3] ** 2,
            "a_scans_a_step_2d": fixed["BATCH"][2] * fixed["WINDOW"][2] ** 2,
            "passes_over_30_volumes_of_304_x_304": {
                f"{kind}_{steps}": steps
                * fixed["BATCH"][dims]
                * fixed["WINDOW"][dims] ** 2
                / (30 * 304 * 304)
                for kind, dims in (("3d", 3), ("2d", 2))
                for steps in LENGTHS + LONGER
            },
            "schedule": {str(steps): schedule_of(steps, fixed) for steps in LENGTHS + LONGER},
        },
        "guard": guard,
        "spread_between_seeds": spread,
        "ratios_by_seed": by_seed,
        "seed_effect": effects,
        "drift_of_the_ratio": drift,
        "noise_of_the_guard": noises,
        "power_of_the_steps": power,
        "the_line": line,
        "reach_of_the_line": reach,
        "along_the_runs": along_the_runs(runs),
        "inside_the_runs": inside_the_runs(runs),
        "share_of_the_run_at_its_lowest_mean_of_200_steps": {
            run["run"]: lowest_point(run) for run in runs.values()
        },
        "noise_of_one_point_of_a_log": block_noise(runs),
        "cost": cost_table(runs, queue),
        "curves": {
            run["run"]: {
                "arm": arm,
                "seed": seed,
                "steps": steps,
                "loss_first": run["loss_first"],
                "loss_last": run["loss_last"],
                "fixed_windows_lumen_loss": run["fixed_windows_lumen_loss"],
                "step": [row["step"] for row in run["curve"]],
                **{
                    name: [row[name] for row in run["curve"]]
                    for name in run["curve"][0]
                    if name != "step"
                },
            }
            for (arm, seed, steps), run in sorted(runs.items())
        },
    }
    result["figure"] = None if args.no_figure else figure(runs, guard, out)
    (out / "curves.json").write_text(json.dumps(rounded(result), indent=1) + "\n")
    print(f"{len(runs)} runs read; {out / 'curves.json'} written; figure: {result['figure']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
