"""The deciding numbers of stage S of experiment 3D-1, computed again by a third hand.

    /opt/vev/bin/python -B again.py

Reads, and only reads, below ``harness/runs``: ``scores.json`` (and ``scores_step_11.json``
where step 11 ended), ``rules/rules.json`` (the best rule of each number),
``trained_out.json``, ``test_eyes_begun.json`` and ``{run}/record.json`` (the lumen loss on
the fixed set of 64 windows). Writes ``again.json`` beside itself.

The rule is the one written down in ``rule_written_before_any_score.txt`` from the protocol
(version 2, section 5 and 4.2), addendum 1 (A.9, A.10, A.15) and addendum 2 (1.5, 1.6, 4,
6.3), before a file of scores was opened. Neither making of the reading was seen when this
file was written, and their code is never opened.
"""

from __future__ import annotations

import hashlib
import json
import math
import subprocess
from pathlib import Path
from typing import Any

EXPERIMENT = Path(__file__).resolve().parents[2]
RUNS = EXPERIMENT / "harness" / "runs"
OUT = Path(__file__).resolve().parent / "again.json"

SEEDS = (0, 1, 2)
STEPS = (2000, 4000)
LINE = 0.95
NEAR = 1e-9

# Which arms a row reads (protocol, section 5; addendum 1, A.9 and A.10; addendum 2, 4.4).
ARMS_OF_ROW = {
    "S1": ("R", "H"),
    "S2": ("H", "R"),
    "S2x": ("R", "X"),
    "S3": ("R", "Z", "X"),
    "S4": ("R", "N"),
    "S4-K": ("R", "N", "2D-V"),
    "S5": ("R", "2D-V"),
}
ARMS_ASKED = ("R", "H", "N", "Z", "X", "2D-V", "2D-P", "R0")
# Protocol, 12.6, and addendum 1, E.4.
ARM_NUMBER = {"R": 0, "N": 1, "X": 2, "Z": 3, "H": 4, "2D-V": 5, "2D-P": 6, "R0": 7}


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def run_name(arm: str, seed: int, steps: int) -> str:
    return f"{arm}_s{seed}" + ("" if steps == 2000 else f"_{steps}")


def mean_of(values: list[float]) -> float:
    return math.fsum(values) / len(values)


def sd_of(values: list[float]) -> float:
    """Standard deviation with n - 1 below the line."""
    centre = mean_of(values)
    return math.sqrt(math.fsum((v - centre) ** 2 for v in values) / (len(values) - 1))


def counts_at(d: list[float], margin: float) -> bool:
    """Counts at +margin: every d_i above 0, the mean above the margin and above twice
    the standard deviation."""
    mean, sd = mean_of(d), sd_of(d)
    return all(v > 0.0 for v in d) and mean > margin and mean > 2.0 * sd


def counts_at_minus(d: list[float], margin: float) -> bool:
    """The same with the signs turned."""
    return counts_at([-v for v in d], margin)


def stays_at_or_below(d: list[float], bound: float) -> bool:
    mean, sd = mean_of(d), sd_of(d)
    return all(v <= bound for v in d) and mean + 2.0 * sd <= bound


def within(d: list[float], bound: float) -> bool:
    mean, sd = mean_of(d), sd_of(d)
    return all(-bound <= v <= bound for v in d) and abs(mean) + 2.0 * sd <= bound


def near_a_line(d: list[float], lines: list[float]) -> list[str]:
    """Where a number that a test compares lies within 1e-9 of what it is compared with."""
    mean, sd = mean_of(d), sd_of(d)
    found = []
    for line in lines:
        if abs(mean - line) <= NEAR:
            found.append(f"mean within 1e-9 of {line}")
        if abs(mean + 2.0 * sd - line) <= NEAR:
            found.append(f"mean + 2 sd within 1e-9 of {line}")
        if abs(abs(mean) + 2.0 * sd - abs(line)) <= NEAR:
            found.append(f"|mean| + 2 sd within 1e-9 of {abs(line)}")
        for i, v in enumerate(d):
            if abs(v - line) <= NEAR:
                found.append(f"d_{i} within 1e-9 of {line}")
    if abs(abs(mean) - 2.0 * sd) <= NEAR:
        found.append("|mean| within 1e-9 of 2 sd")
    for i, v in enumerate(d):
        if abs(v) <= NEAR:
            found.append(f"d_{i} within 1e-9 of 0")
    return sorted(set(found))


def least_distance(d: list[float], tests: dict[str, float]) -> float:
    """The least distance between a number that a test of this difference compares and
    what it is compared with: a d_i and 0 or the bound, the mean and the margin or twice
    the spread, the mean plus twice the spread and the bound."""
    mean, sd = mean_of(d), sd_of(d)
    distances = []
    for name, value in tests.items():
        kind = name.split(" ")[0]
        if kind in ("counts_at_plus", "counts_at_minus"):
            sign = 1.0 if kind == "counts_at_plus" else -1.0
            distances += [abs(v) for v in d]
            distances += [abs(sign * mean - value), abs(sign * mean - 2.0 * sd)]
        elif kind == "stays_at_or_below":
            distances += [abs(v - value) for v in d]
            distances.append(abs(mean + 2.0 * sd - value))
        elif kind == "within":
            distances += [abs(abs(v) - value) for v in d]
            distances.append(abs(abs(mean) + 2.0 * sd - value))
    return min(distances)


class Scores:
    def __init__(self) -> None:
        self.scores = json.loads((RUNS / "scores.json").read_text())
        self.rules = json.loads((RUNS / "rules" / "rules.json").read_text())
        self.best_rule = self.rules["best_rule"]
        step_11 = RUNS / "scores_step_11.json"
        self.step_11 = (
            json.loads(step_11.read_text())
            if step_11.exists() and (RUNS / "STEP_11_ENDED").exists()
            else None
        )

    def of_run(self, arm: str, seed: int, steps: int, name: str) -> float:
        run = run_name(arm, seed, steps)
        return float(self.scores["runs"][run]["own"]["main"][name])

    def of_arm(self, arm: str, steps: int, name: str) -> list[float]:
        return [self.of_run(arm, seed, steps, name) for seed in SEEDS]

    def of_rule(self, number: str) -> float:
        best = self.best_rule[number]
        return float(self.scores["rules"]["main"][f"{best}_{number}"][number])


def comparison(
    first: list[float], second: list[float] | float, tests: dict[str, float]
) -> dict[str, Any]:
    """The d_i of one deciding difference with its mean, its spread and its tests.
    ``tests`` maps a test's name to its margin or bound."""
    if isinstance(second, float):
        second = [second] * len(first)
    d = [a - b for a, b in zip(first, second)]
    found: dict[str, Any] = {"first": first, "second": second, "d": d}
    if any(math.isnan(v) for v in d):
        found.update({"mean": None, "sd": None, "tests": {}, "no_number": True})
        return found
    mean, sd = mean_of(d), sd_of(d)
    found.update({"mean": mean, "sd": sd, "mean_plus_2_sd": mean + 2.0 * sd})
    outcome: dict[str, bool] = {}
    lines: list[float] = []
    for name, value in tests.items():
        kind = name.split(" ")[0]
        if kind == "counts_at_plus":
            outcome[name] = counts_at(d, value)
            lines.append(value)
        elif kind == "counts_at_minus":
            outcome[name] = counts_at_minus(d, value)
            lines.append(-value)
        elif kind == "stays_at_or_below":
            outcome[name] = stays_at_or_below(d, value)
            lines.append(value)
        elif kind == "within":
            outcome[name] = within(d, value)
            lines.extend([value, -value])
        else:
            raise ValueError(name)
    found["tests"] = outcome
    found["near_a_line"] = near_a_line(d, sorted(set(lines)))
    found["least_distance_from_an_edge"] = least_distance(d, tests)
    return found


def comparisons_of(scores: Scores, steps: int) -> dict[str, dict[str, dict[str, Any]]]:
    """Every deciding difference of every row at one number of steps."""

    def arm(name: str, score: str) -> list[float]:
        return scores.of_arm(name, steps, score)

    rows: dict[str, dict[str, dict[str, Any]]] = {}

    s1 = {}
    for number in ("L.all", "L.capillary", "U.all", "U.capillary"):
        tests = {"counts_at_plus 0.05": 0.05}
        if number.endswith(".all"):
            tests["stays_at_or_below 0.02"] = 0.02
        s1[f"R less best rule, {number}"] = comparison(
            arm("R", number), scores.of_rule(number), tests
        )
    for number in ("L.all", "U.all"):
        s1[f"H less best rule, {number}"] = comparison(
            arm("H", number), scores.of_rule(number), {"counts_at_plus 0.05": 0.05}
        )
    rows["S1"] = s1

    s2 = {}
    for number in ("L.all", "U.all"):
        s2[f"H less R, {number}"] = comparison(
            arm("H", number),
            arm("R", number),
            {"stays_at_or_below 0.05": 0.05, "counts_at_plus 0.05": 0.05},
        )
        s2[f"H less best rule, {number}"] = comparison(
            arm("H", number), scores.of_rule(number), {"counts_at_plus 0.05": 0.05}
        )
    rows["S2"] = s2

    rows["S2x"] = {
        f"R less X, {number}": comparison(
            arm("R", number),
            arm("X", number),
            {"counts_at_plus 0.05": 0.05, "within 0.02": 0.02},
        )
        for number in ("L.all", "U.all")
    }

    s3 = {}
    for number in ("L.all", "U.all"):
        s3[f"R less Z, {number}"] = comparison(
            arm("R", number),
            arm("Z", number),
            {"counts_at_plus 0.05": 0.05, "stays_at_or_below 0.02": 0.02},
        )
        s3[f"X less Z, {number}"] = comparison(
            arm("X", number), arm("Z", number), {"counts_at_plus 0.05": 0.05}
        )
    for rate in ("e.L", "e.U"):
        for other in ("X", "R"):
            s3[f"Z less {other}, {rate}"] = comparison(
                arm("Z", rate), arm(other, rate), {"counts_at_plus 0": 0.0}
            )
    rows["S3"] = s3

    rows["S4"] = {
        f"R less N, {number}": comparison(
            arm("R", number),
            arm("N", number),
            {"counts_at_plus 0.02": 0.02, "within 0.02": 0.02, "counts_at_minus 0.02": 0.02},
        )
        for number in ("L.all", "U.all")
    }

    s4k = {}
    for form in ("K2", "K2.without_largest"):
        s4k[f"wiring: R less N, {form}"] = comparison(
            arm("R", form),
            arm("N", form),
            {"counts_at_plus 0.05": 0.05, "stays_at_or_below 0.02": 0.02},
        )
    for form in ("K2", "K2.without_largest"):
        s4k[f"depth: R less 2D-V, {form}"] = comparison(
            arm("R", form),
            arm("2D-V", form),
            {"counts_at_plus 0.02": 0.02, "counts_at_minus 0.02": 0.02},
        )
    rows["S4-K"] = s4k

    rows["S5"] = {
        f"R less 2D-V, {score}": comparison(
            arm("R", score),
            arm("2D-V", score),
            {"counts_at_plus 0.02": 0.02, "stays_at_or_below 0.02": 0.02},
        )
        for score in ("P.lumen", "P.large", "P.capillary", "K2", "K2.without_largest")
    }
    return rows


def losses_from_the_records() -> dict[str, dict[str, Any]]:
    """The lumen loss on the fixed set of 64 windows of every run of seed 0, from the
    record that its training wrote, and the ratios that the line reads."""
    found: dict[str, dict[str, Any]] = {}
    for arm in ARMS_ASKED:
        entry: dict[str, Any] = {"runs": {}}
        loss: dict[int, float] = {}
        for steps in (2000, 4000, 8000):
            path = RUNS / run_name(arm, 0, steps) / "record.json"
            if not path.exists():
                continue
            record = json.loads(path.read_text())
            loss[steps] = float(record["fixed_windows_lumen_loss"])
            entry["runs"][run_name(arm, 0, steps)] = {
                "fixed_windows_lumen_loss": loss[steps],
                "arm": record["arm"],
                "seed": record["seed"],
                "steps": record["steps"],
                "generator_seed": record["generator_seed"],
                "family": record["family"],
                "fields": record["fields"],
                "volumes": record["volumes"],
                "files_sha256": hashlib.sha256(
                    json.dumps(record["files"], sort_keys=True).encode()
                ).hexdigest(),
                "window": record["window"],
                "batch": record["batch"],
                "rate": record["rate"],
                "weight_decay": record["weight_decay"],
                "loss_weights": record["loss_weights"],
                "trial_on_a_few_volumes": record["trial_on_a_few_volumes"],
                "started": record["started"],
                "finished": record["finished"],
                "curve_rows": len(record["curve"]),
                "last_step_of_the_curve": record["curve"][-1]["step"],
                "record_sha256": sha256_of(path),
            }
        for label, (short, long) in {"at_2000": (2000, 4000), "at_4000": (4000, 8000)}.items():
            if short in loss and long in loss:
                ratio = loss[long] / loss[short]
                # The line of 4.2: trained out when the twin's loss is NOT BELOW 0.95 times
                # the loss of the shorter run.
                trained_out = not (loss[long] < LINE * loss[short])
                # How far a loss would have to move for the word to turn.
                turn_long = LINE * loss[short]
                turn_short = loss[long] / LINE
                entry[label] = {
                    f"loss_at_{short}": loss[short],
                    f"loss_at_{long}": loss[long],
                    "ratio": ratio,
                    "word": "trained out" if trained_out else "not trained out",
                    "ratio_less_line": ratio - LINE,
                    "twin_loss_less_line_times_loss": loss[long] - LINE * loss[short],
                    "loss_fell_by_share": 1.0 - ratio,
                    "longer_loss_at_which_the_word_turns": turn_long,
                    "longer_loss_would_have_to_move_by": turn_long - loss[long],
                    "longer_loss_would_have_to_move_by_share": (turn_long - loss[long])
                    / loss[long],
                    "shorter_loss_at_which_the_word_turns": turn_short,
                    "shorter_loss_would_have_to_move_by": turn_short - loss[short],
                    "ratio_within_1e-9_of_the_line": abs(ratio - LINE) <= NEAR,
                    "ratio_within_1e-6_of_the_line": abs(ratio - LINE) <= 1e-6,
                    "ratio_within_1e-3_of_the_line": abs(ratio - LINE) <= 1e-3,
                }
        entry["the_twin_is_the_run_named"] = the_twin_is_the_run_named(entry, arm)
        found[arm] = entry
    return found


def the_twin_is_the_run_named(entry: dict[str, Any], arm: str) -> dict[str, Any]:
    """Protocol, 4.2 and 12.6: the twin is seed 0 again, the same data and the same
    schedule stretched; its generator of windows is [arm, 0, steps]."""
    runs = entry["runs"]
    base = runs.get(run_name(arm, 0, 2000))
    found: dict[str, Any] = {}
    for steps in (4000, 8000):
        twin = runs.get(run_name(arm, 0, steps))
        if base is None or twin is None:
            continue
        checks = {
            "seed_0": twin["seed"] == 0 and base["seed"] == 0,
            "steps": twin["steps"] == steps and base["steps"] == 2000,
            "generator_as_12.6_names_it": twin["generator_seed"] == [ARM_NUMBER[arm], 0, steps]
            and base["generator_seed"] == [ARM_NUMBER[arm], 0],
            "the_same_files_with_the_same_digests": twin["files_sha256"] == base["files_sha256"],
            "the_same_family_fields_and_number_of_volumes": all(
                twin[k] == base[k] for k in ("family", "fields", "volumes")
            ),
            "the_same_window_batch_rate_decay_and_weights": all(
                twin[k] == base[k] for k in ("window", "batch", "rate", "weight_decay", "loss_weights")
            ),
            "curve_has_a_row_every_50_steps": twin["curve_rows"] == steps // 50
            and twin["last_step_of_the_curve"] == steps,
            "no_trial_on_a_few_volumes": not twin["trial_on_a_few_volumes"]
            and not base["trial_on_a_few_volumes"],
        }
        found[run_name(arm, 0, steps)] = {**checks, "all": all(checks.values())}
    return found


def ratios_of_the_other_seeds() -> dict[str, Any]:
    """NOT ASKED BY THE TEXT. The line reads seed 0 only (4.2). For the arms that were
    trained again, seeds 1 and 2 have runs of 2,000 and of 4,000 steps too, and each wrote
    the same loss on the same fixed 64 windows. Their ratios are given so that a reader can
    see how far the ratio moves from seed to seed; no word reads them."""
    found: dict[str, Any] = {}
    for arm in ARMS_ASKED:
        entry = {}
        for seed in (1, 2):
            short = RUNS / run_name(arm, seed, 2000) / "record.json"
            long = RUNS / run_name(arm, seed, 4000) / "record.json"
            if not (short.exists() and long.exists()):
                continue
            a = float(json.loads(short.read_text())["fixed_windows_lumen_loss"])
            b = float(json.loads(long.read_text())["fixed_windows_lumen_loss"])
            entry[f"seed_{seed}"] = {
                "loss_at_2000": a,
                "loss_at_4000": b,
                "ratio": b / a,
                "ratio_less_line": b / a - LINE,
            }
        if entry:
            found[arm] = entry
    return found


def held_against_trained_out_json(
    mine: dict[str, dict[str, Any]], theirs: dict[str, Any]
) -> dict[str, Any]:
    """My losses, ratios and words beside those of ``trained_out.json``."""
    rows = []
    numbers = 0
    largest = 0.0
    same = True
    for label, (short, long) in {"at_2000": (2000, 4000), "at_4000": (4000, 8000)}.items():
        for arm, entry in theirs.get(label, {}).items():
            own = mine.get(arm, {}).get(label)
            row: dict[str, Any] = {"arm": arm, "at": label, "theirs": entry, "mine": own}
            if own is None:
                row["same"] = entry.get("word") == "not checked"
                same = same and row["same"]
                rows.append(row)
                continue
            differences = {}
            for key in (f"loss_at_{short}", f"loss_at_{long}", "ratio"):
                differences[key] = abs(float(entry[key]) - float(own[key]))
                largest = max(largest, differences[key])
                numbers += 1
            row["differences"] = differences
            row["word_same"] = entry["word"] == own["word"]
            row["same"] = row["word_same"] and all(v <= NEAR for v in differences.values())
            same = same and row["same"]
            rows.append(row)
        # an arm that I have and the file has not
        for arm, entry in mine.items():
            if label in entry and arm not in theirs.get(label, {}):
                rows.append({"arm": arm, "at": label, "theirs": None, "mine": entry[label]})
                same = False
    return {
        "line_of_the_file": theirs.get("line"),
        "rows": rows,
        "numbers_held": numbers,
        "largest_difference": largest,
        "same": same and theirs.get("line") == LINE,
    }


def guard_of_rows(words: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Guard (1) row by row, by my reading of 4.2: a row is read at 2,000 steps when every
    arm that it reads is trained out there; else all its arms are read at 4,000 steps, and
    the row has the word 'not decided: not trained out' when the 8,000 twin of one of its
    arms says that 4,000 was not enough."""
    found = {}
    for row, arms in ARMS_OF_ROW.items():
        at_2000 = {arm: words[arm].get("at_2000", {}).get("word", "not checked") for arm in arms}
        at_4000 = {arm: words[arm].get("at_4000", {}).get("word", "not checked") for arm in arms}
        entry: dict[str, Any] = {"arms": list(arms), "at_2000": at_2000}
        if all(word == "trained out" for word in at_2000.values()):
            entry["read_at"] = 2000
            entry["guard_gives_the_word"] = False
        else:
            entry["at_4000"] = at_4000
            entry["arms_not_trained_out_at_2000"] = [
                arm for arm in arms if at_2000[arm] != "trained out"
            ]
            entry["arms_not_trained_out_at_4000"] = [
                arm for arm in arms if at_4000[arm] != "trained out"
            ]
            entry["read_at"] = 4000
            # Both readings of "whether 4,000 was enough": asked of every arm of the row
            # that was trained again, or only of the arms that were not trained out at
            # 2,000 steps. Where they differ it is said.
            every_arm = any(at_4000[arm] != "trained out" for arm in arms)
            only_those = any(
                at_4000[arm] != "trained out" for arm in entry["arms_not_trained_out_at_2000"]
            )
            entry["guard_gives_the_word"] = every_arm
            entry["guard_gives_the_word_if_only_the_arms_not_trained_out_at_2000_are_asked"] = (
                only_those
            )
        found[row] = entry
    return found


def main() -> None:
    scores = Scores()
    cut = json.loads((RUNS / "test_eyes_begun.json").read_text())
    trained_out_json = json.loads((RUNS / "trained_out.json").read_text())
    from_records = losses_from_the_records()
    guard = guard_of_rows(from_records)

    by_steps = {str(steps): comparisons_of(scores, steps) for steps in STEPS}
    rows: dict[str, Any] = {}
    numbers = 0
    near = []
    nearest: tuple[float, str] = (math.inf, "")
    for row in ARMS_OF_ROW:
        entry: dict[str, Any] = {"guard": guard[row], "comparisons": {}}
        for steps in STEPS:
            c = by_steps[str(steps)][row]
            entry["comparisons"][str(steps)] = c
            for name, found in c.items():
                numbers += len(found["d"]) + 2
                for where in found.get("near_a_line", []):
                    near.append(f"{row}, {steps} steps, {name}: {where}")
                if found["least_distance_from_an_edge"] < nearest[0]:
                    nearest = (found["least_distance_from_an_edge"], f"{row}, {steps} steps, {name}")
        if guard[row]["guard_gives_the_word"]:
            entry["word"] = "not decided: not trained out"
            entry["seeds_3_and_4_called"] = False
        else:
            entry["word"] = None  # the tests of the row would give it; not the case here
            entry["seeds_3_and_4_called"] = None
        rows[row] = entry

    clock = subprocess.run(
        ["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], capture_output=True, text=True, check=True
    ).stdout.strip()
    result = {
        "written": clock,
        "what": "The deciding numbers of stage S of experiment 3D-1, by a third hand",
        "inputs": {
            "scores.json": sha256_of(RUNS / "scores.json"),
            "rules/rules.json": sha256_of(RUNS / "rules" / "rules.json"),
            "trained_out.json": sha256_of(RUNS / "trained_out.json"),
            "test_eyes_begun.json": sha256_of(RUNS / "test_eyes_begun.json"),
        },
        "step_11": {
            "step_11.json": (RUNS / "step_11.json").exists(),
            "STEP_11_ENDED": (RUNS / "STEP_11_ENDED").exists(),
            "scores_step_11.json": (RUNS / "scores_step_11.json").exists(),
        },
        "cut": cut,
        "best_rule": scores.best_rule,
        "score_of_the_best_rule": {
            number: scores.of_rule(number)
            for number in ("L.all", "L.capillary", "U.all", "U.capillary")
        },
        "trained_out": {
            "line": LINE,
            "from_the_records": from_records,
            "against_trained_out_json": held_against_trained_out_json(
                from_records, trained_out_json
            ),
            "trained_out_json": trained_out_json,
            "ratios_of_seeds_1_and_2_not_asked_by_the_text": ratios_of_the_other_seeds(),
        },
        "rows": rows,
        "numbers_computed": numbers,
        "within_1e-9_of_a_margin_or_bound": near,
        "least_distance_from_an_edge": {"distance": nearest[0], "where": nearest[1]},
    }
    OUT.write_text(json.dumps(result, indent=1))
    print(f"{OUT.name}: {numbers} numbers in {sum(len(v) for v in by_steps.values())} rows x steps")
    print("near a line:", near or "none", "| nearest:", nearest)
    for arm, entry in from_records.items():
        for label in ("at_2000", "at_4000"):
            if label in entry:
                e = entry[label]
                print(f"{arm:5s} {label}: ratio {e['ratio']:.9f}  {e['word']}")
    print("against trained_out.json: same =", result["trained_out"]["against_trained_out_json"]["same"])
    for row, entry in rows.items():
        print(row, "read at", entry["guard"]["read_at"], "->", entry["word"])


if __name__ == "__main__":
    main()
