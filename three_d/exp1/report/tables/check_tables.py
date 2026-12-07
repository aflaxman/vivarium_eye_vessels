"""Checks of the tables of stage S of experiment 3D-1. It reads; it changes no file but its own.

    nice -n 15 /opt/vev/bin/python -B check_tables.py

It shares no code with ``make_tables.py`` and reads the files with the ordinary JSON reader.

A. Every entry of ``numbers.json`` that names a file and a key path is looked up again in that
   file and held against it: a number by its value and by its digits, anything else as it is.
B. Every difference of making 1 (both sets of runs) is worked out again from ``scores.json``:
   the d_i in exact fractions of the digits that the file holds, their mean and their standard
   deviation (n - 1), the means of the rows beside and the recalls, as ``reading/records/FORMAT.md`` (2.2 to 2.4) says. This holds the making
   against the scores; it makes no test and gives no word.
C. The guard: the ratio that ``trained_out.json`` holds is the second loss over the first, and
   its word is 'trained out' exactly where the ratio is not below the line; the words of the
   guard that making 1 holds for the arms of its rows are those of that file (null where the
   file has no entry).
D. The scores that the printing command printed at 02:48 UTC (``report_printed_0248.txt``) are
   those of ``scores.json`` at four decimals, and table 3.1 of ``tables.md`` shows the same.
E. The log of the freeze names the SHA-256 that ``freeze.json`` has.

It writes ``checks.json`` beside itself: counts and, where something does not hold, its name.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
EXP = HERE.parents[1]
RUNS = EXP / "harness" / "runs"
SHOWN = (
    "L.all",
    "L.capillary",
    "U.all",
    "U.capillary",
    "K3",
    "K2",
    "P.lumen",
    "P.large",
    "P.capillary",
)


def look(tree: Any, key: list[str]) -> Any:
    node = tree
    for part in key:
        node = node[int(part[1:-1])] if isinstance(node, list) else node[part]
    return node


def tokens_of(path: Path) -> Any:
    """The file with every number as its text."""
    return json.loads(path.read_text(), parse_float=str, parse_int=str, parse_constant=str)


def numbers_against_the_files() -> dict[str, Any]:
    text = (HERE / "numbers.json").read_text()
    book = json.loads(text)
    digits = json.loads(text, parse_float=str, parse_int=str)
    files: dict[str, tuple[Any, Any]] = {}
    held = numbers = apart = 0
    names: list[str] = []
    for entry, as_text in zip(book["entries"], digits["entries"]):
        if "file" not in entry or "words" in entry:
            continue
        name = entry["file"]
        if name not in files:
            files[name] = (json.loads((EXP / name).read_text()), tokens_of(EXP / name))
        value = look(files[name][0], entry["key"])
        token = look(files[name][1], entry["key"])
        held += 1
        mine = entry["value"]
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            numbers += 1
            same = (
                isinstance(mine, (int, float))
                and not isinstance(mine, bool)
                and float(mine) == float(value)
                and as_text["value"] == token
            )
        else:
            same = mine == value and type(mine) is type(value)
        if not same:
            apart += 1
            names.append(entry["id"])
    return {
        "entries_held_against_their_file": held,
        "of_them_numbers": numbers,
        "apart": apart,
        "names_apart": names[:20],
        "files": sorted(files),
    }


def fraction(value: Any) -> Fraction:
    return Fraction(repr(value))


def differences_against_the_scores() -> dict[str, Any]:
    making = json.loads((RUNS / "makings" / "making_1.json").read_text())
    scores = json.loads((RUNS / "scores.json").read_text())
    trained = json.loads((RUNS / "trained_out.json").read_text())
    runs, rules = scores["runs"], scores["rules"]["main"]
    steps_of_2dp = 2000 if trained["at_2000"]["2D-P"]["word"] == "trained out" else 4000

    def run(arm: str, seed: int, steps: int) -> str:
        return f"{arm}_s{seed}" + ("" if steps == 2000 else f"_{steps}")

    def number(side: str, seed: int, steps: int, score: str, name: str) -> Fraction | None:
        if side in rules:
            return fraction(rules[side][score])
        if side == "2D-P.four_pictures":
            volumes = runs[run("2D-P", seed, steps_of_2dp)]["own"]["per_volume"]
            four = [
                fraction(volumes[f"picture_field{eye}_q{q}.npz"][score])
                for eye in (6007, 6008)
                for q in (0, 1)
            ]
            return sum(four, Fraction(0)) / len(four)
        if side == "R.own_family":
            return fraction(runs[run("R", seed, steps)]["own"]["own_family"][score])
        tset = "eye6006" if name.endswith(".eye6006") and side == "N" else "own"
        steps = steps_of_2dp if side == "2D-P" else steps
        name_of_run = run(side, seed, steps)
        if name_of_run not in runs:
            return None
        return fraction(runs[name_of_run][tset]["main"][score])

    counted = {
        "differences": 0,
        "d_i": 0,
        "means": 0,
        "sds": 0,
        "rows_means": 0,
        "recalls": 0,
    }
    largest = {"d_i": 0.0, "mean": 0.0, "sd": 0.0, "rows_mean": 0.0, "recall": 0.0}
    apart: list[str] = []
    for row, entry in making.items():
        for part, steps in (
            ("comparisons", entry["read_at_steps"]),
            ("comparisons_at_2000_steps", 2000),
        ):
            if not entry.get(part):
                continue
            for name, comparison in entry[part].items():
                counted["differences"] += 1
                first, second, score = (
                    comparison["first"],
                    comparison["second"],
                    comparison["score"],
                )
                d = []
                for seed in (0, 1, 2):
                    a = number(first, seed, steps, score, name)
                    b = number(second, seed, steps, score, name)
                    if a is not None and b is not None:
                        d.append(a - b)
                if len(d) != len(comparison["d"]) or len(d) != comparison["n"]:
                    apart.append(f"{row} {part} {name}: the number of d_i")
                    continue
                for mine, theirs in zip(d, comparison["d"]):
                    counted["d_i"] += 1
                    gap = abs(float(mine) - theirs)
                    largest["d_i"] = max(largest["d_i"], gap)
                    if float(mine) != theirs:
                        apart.append(f"{row} {part} {name}: a d_i")
                mean = sum(d, Fraction(0)) / len(d)
                variance = sum(((x - mean) ** 2 for x in d), Fraction(0)) / (len(d) - 1)
                counted["means"] += 1
                counted["sds"] += 1
                largest["mean"] = max(largest["mean"], abs(float(mean) - comparison["mean"]))
                largest["sd"] = max(
                    largest["sd"], abs(math.sqrt(float(variance)) - comparison["sd"])
                )
                if float(mean) != comparison["mean"]:
                    apart.append(f"{row} {part} {name}: the mean")
                if math.sqrt(float(variance)) != comparison["sd"]:
                    apart.append(f"{row} {part} {name}: the standard deviation")
                for which in ("wide", "capillary"):
                    if "rows" not in comparison:
                        continue
                    other = score.rsplit(".", 1)[0] + "." + which
                    ds = [
                        number(first, seed, steps, other, name)
                        - number(second, seed, steps, other, name)
                        for seed in (0, 1, 2)
                    ]
                    mine = float(sum(ds, Fraction(0)) / len(ds))
                    counted["rows_means"] += 1
                    largest["rows_mean"] = max(
                        largest["rows_mean"], abs(mine - comparison["rows"][which]["mean"])
                    )
                    if mine != comparison["rows"][which]["mean"]:
                        apart.append(f"{row} {part} {name}: the mean of the row {which}")
                for which in ("all", "wide", "capillary"):
                    if "rows" not in comparison:
                        continue
                    recall = score.rsplit(".", 1)[0] + "." + which + ".recall"
                    for side, key in ((first, "recall_first"), (second, "recall_second")):
                        seeds = (0,) if side in rules else (0, 1, 2)
                        found = [number(side, seed, steps, recall, name) for seed in seeds]
                        mine = float(sum(found, Fraction(0)) / len(found))
                        counted["recalls"] += 1
                        gap = abs(mine - comparison["rows"][which][key])
                        largest["recall"] = max(largest["recall"], gap)
                        if gap > 1e-15:
                            apart.append(f"{row} {part} {name}: {key} of the row {which}")
    return {
        "counted": counted,
        "largest_difference": largest,
        "apart": len(apart),
        "names_apart": apart[:20],
    }


def the_guard() -> dict[str, Any]:
    trained = json.loads((RUNS / "trained_out.json").read_text())
    line = trained["line"]
    entries = ratios_apart = words_apart = 0
    largest = 0.0
    for at, first, second in (
        ("at_2000", "loss_at_2000", "loss_at_4000"),
        ("at_4000", "loss_at_4000", "loss_at_8000"),
    ):
        for arm, entry in trained.get(at, {}).items():
            entries += 1
            ratio = entry[second] / entry[first]
            largest = max(largest, abs(ratio - entry["ratio"]))
            ratios_apart += abs(ratio - entry["ratio"]) > 1e-15
            word = "trained out" if not entry["ratio"] < line else "not trained out"
            words_apart += word != entry["word"]
    making = json.loads((RUNS / "makings" / "making_1.json").read_text())
    words = words_other = 0
    for entry in making.values():
        for arm, by_steps in entry["trained_out"].items():
            for at, word in by_steps.items():
                words += 1
                words_other += word != trained.get(at, {}).get(arm, {}).get("word")
    return {
        "words_of_the_guard_in_making_1": words,
        "of_them_other_than_in_trained_out_json": int(words_other),
        "entries": entries,
        "largest_difference_of_a_ratio_from_the_second_loss_over_the_first": largest,
        "ratios_apart_by_more_than_1e-15": int(ratios_apart),
        "words_that_are_not_the_side_of_the_line_of_their_ratio": int(words_apart),
    }


def the_printed_file() -> dict[str, Any]:
    printed = (EXP / "report_printed_0248.txt").read_text().splitlines()
    scores = json.loads((RUNS / "scores.json").read_text())
    start = printed.index("run, threshold set: " + ", ".join(SHOWN))
    end = printed.index("the words of the reading:")
    lines = printed[start + 1 : end]
    expected = []
    for run, by_set in scores["runs"].items():
        for tag, part in by_set.items():
            expected.append(
                f"{run}, {tag}: "
                + ", ".join(f"{part['main'].get(name, float('nan')):.4f}" for name in SHOWN)
            )
    for key, numbers in scores["rules"]["main"].items():
        expected.append(
            f"{key}: " + ", ".join(f"{numbers.get(name, float('nan')):.4f}" for name in SHOWN)
        )
    apart = [line for line, other in zip(lines, expected) if line != other]
    by_name = {line.split(": ")[0]: line.split(": ")[1].split(", ") for line in lines}
    table = (
        (HERE / "tables.md")
        .read_text()
        .split("### 3.1 ")[1]
        .split("### 3.2 ")[0]
        .splitlines()
    )
    rows = cells = cells_apart = 0
    for line in table:
        parts = [part.strip() for part in line.strip().strip("|").split("|")]
        if len(parts) != 4 + len(SHOWN) or parts[0] in ("arm", "---"):
            continue
        arm, seed, steps, tset = parts[:4]
        name = f"{arm}_s{seed}" + ("" if steps == "2,000" else "_" + steps.replace(",", ""))
        name += ", " + {"own": "own", "of eye 6006": "eye6006"}[tset]
        rows += 1
        for mine, theirs in zip(parts[4:], by_name[name]):
            cells += 1
            cells_apart += mine != (theirs if theirs != "nan" else "-")
    return {
        "lines_of_scores_in_the_printed_file": len(lines),
        "lines_that_scores_json_gives_at_four_decimals": len(expected),
        "lines_apart": len(apart) + abs(len(lines) - len(expected)),
        "rows_of_table_3.1": rows,
        "cells_of_table_3.1_held_against_the_printed_file": cells,
        "cells_apart": cells_apart,
        "words_printed": printed[end + 1 :],
        "makings_printed_as": printed[1:start],
    }


def the_log_of_the_freeze() -> dict[str, Any]:
    digest = hashlib.sha256((RUNS / "freeze.json").read_bytes()).hexdigest()
    log = (RUNS / "logs" / "the_freeze.log").read_text()
    found = re.findall(r"SHA-256 ([0-9a-f]{64})", log)
    return {
        "sha256_of_freeze_json": digest,
        "named_by_the_log_of_the_freeze": found,
        "the_same": found == [digest],
    }


def main() -> int:
    found = {
        "A_numbers_json_against_the_files": numbers_against_the_files(),
        "B_differences_of_making_1_against_scores_json": differences_against_the_scores(),
        "C_the_guard": the_guard(),
        "D_the_printed_file": the_printed_file(),
        "E_the_log_of_the_freeze": the_log_of_the_freeze(),
    }
    (HERE / "checks.json").write_text(json.dumps(found, indent=1) + "\n")
    print(json.dumps(found, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
