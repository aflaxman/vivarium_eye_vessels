"""Made-up records of experiment 3D-1, for trying the two makings of the reading.

    make_records.py CASE OUT          # the runs directory of one case, written into OUT
    make_records.py --all OUT         # every case, each into OUT/<case>
    make_records.py --list            # the names of the cases
    make_records.py --write-cases     # cases.json and digests_of_the_cases.json, beside

A made-up runs directory holds the files that the queue of the harness leaves once it has
ended, in their real layout, with planted numbers: the same bytes every time. No score
of any method on any eye is in it, and every JSON file says ``"made_up": true``.

``scores.json`` and ``scores_step_11.json`` are gathered from the records by the harness's
own ``freeze.gathered``; the arms and seeds that a cut leaves and the arms that are
trained again come from ``run_queue.arms_of``, ``seeds_of`` and ``trained_again``. The
other files are written here, and ``test_records.py`` holds their names against the code
of the harness. Nothing here is random.

A case can also plant a record that the harness does not write (``cases.json``):
``without_runs`` (runs that are not there), ``without_files`` (files taken away at the
end), ``no_json`` (files whose text is no JSON), ``scores_hold_no_runs``, ``cut_written``
(the cut that ``test_eyes_begun.json`` names, where it is not the cut that shaped the
record), ``not_scored`` (runs that were trained and not scored), ``rules_without`` (best
rules whose entry the scores of the rules lack), ``rules_no_number`` (a score of a rule
that is no number), ``best_rule_written`` (what the record of the rules names as the best
rule of a number), ``rules_beside`` (entries that the scores of the rules hold beside
those of the harness, key and numbers) and, in ``step_11``, ``steps`` (the steps of the
runs of seeds 3 and 4 of an arm, where they are not those of its three seeds: one number,
or a list where the arm has runs of step 11 at both steps; ``scores_4000`` then plants
its runs of 4,000 steps).

``best_rule_in_the_search`` is no such record: it names, for a number, another of the
seven rules as the one with the highest score in the search, and the record of the rules
then names it as the best rule, as ``rules.best_rule`` would. The queue can write that.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
HARNESS = HERE.parents[1] / "harness"
sys.path.insert(0, str(HARNESS))

import freeze  # noqa: E402  (the harness's own: gathers scores.json from the records)
import places  # noqa: E402
import run_queue  # noqa: E402

WRITTEN = "2026-12-05T00:00:00Z"
NO_JSON = "made up: this text is no JSON\n"
NAN = float("nan")
SEEDS = (0, 1, 2)
NUMBERS_OF_A_RULE = ("L.all", "L.capillary", "U.all", "U.capillary")
BEST_RULE = {
    "L.all": "rule7",
    "L.capillary": "rule6",
    "U.all": "rule7",
    "U.capillary": "rule3",
}
# The test score of the best rule in the number it was set for.
BEST_RULE_SCORE = {"L.all": 0.5, "L.capillary": 0.4, "U.all": 0.3, "U.capillary": 0.25}

# Planted scores of the runs of 2,000 steps, threshold set "own": arm, score, seeds 0 to 2.
BASE: dict[str, dict[str, list[float]]] = {
    "R": {
        "L.all": [0.62, 0.63, 0.64],
        "L.capillary": [0.51, 0.52, 0.53],
        "U.all": [0.41, 0.42, 0.43],
        "U.capillary": [0.36, 0.37, 0.38],
        "K2": [0.80, 0.81, 0.82],
        "K2.without_largest": [0.70, 0.72, 0.71],
        "P.lumen": [0.90, 0.91, 0.92],
        "P.large": [0.60, 0.62, 0.61],
        "P.capillary": [0.80, 0.81, 0.83],
        "e.L": [0.05, 0.06, 0.04],
        "e.U": [0.03, 0.02, 0.04],
        "area_under_precision_recall.once": [0.71, 0.72, 0.73],
    },
    "H": {"L.all": [0.64, 0.66, 0.66], "U.all": [0.43, 0.45, 0.45]},
    "X": {
        "L.all": [0.55, 0.56, 0.58],
        "U.all": [0.40, 0.41, 0.41],
        "e.L": [0.10, 0.12, 0.11],
        "e.U": [0.09, 0.08, 0.10],
    },
    "Z": {
        "L.all": [0.45, 0.47, 0.46],
        "U.all": [0.385, 0.395, 0.39],
        "e.L": [0.30, 0.31, 0.32],
        "e.U": [0.20, 0.21, 0.22],
    },
    "N": {
        "L.all": [0.57, 0.58, 0.60],
        "U.all": [0.395, 0.40, 0.42],
        "K2": [0.69, 0.70, 0.72],
        "K2.without_largest": [0.60, 0.61, 0.63],
        "area_under_precision_recall.once": [0.66, 0.67, 0.69],
    },
    "R0": {"L.all": [0.59, 0.60, 0.61], "U.all": [0.37, 0.38, 0.39]},
    "2D-V": {
        "K2": [0.75, 0.76, 0.78],
        "K2.without_largest": [0.66, 0.67, 0.68],
        "P.lumen": [0.89, 0.905, 0.91],
        "P.large": [0.55, 0.56, 0.57],
        "P.capillary": [0.795, 0.80, 0.82],
    },
    "2D-P": {
        "K2": [0.77, 0.79, 0.80],
        "K2.without_largest": [0.68, 0.69, 0.70],
        "P.lumen": [0.885, 0.90, 0.905],
        "P.large": [0.57, 0.58, 0.59],
        "P.capillary": [0.79, 0.805, 0.815],
    },
}
# Arm N with the thresholds of eye 6006 (threshold set "eye6006").
BASE_EYE6006: dict[str, list[float]] = {
    "L.all": [0.58, 0.59, 0.61],
    "U.all": [0.40, 0.405, 0.425],
}
R2_NAMES = (
    "R2.i.share_below_the_inner_plexiform_surface",
    "R2.ii.share_more_than_a_sample_below_the_outer_plexiform",
    "R2.ii.share_of_a_scans_read",
    "R2.iii.depth_over_width",
    "R2.iii.places",
)
LABELS = ("lumen", "large", "capillary")
EVERY_PIXEL_MARKED = {"lumen": 0.83, "large": 0.16, "capillary": 0.72}


def r6(value: float) -> float:
    return value if value != value else round(value, 6)


def lumen_names(score: str, all_rows: float, capillary: float | None) -> dict[str, float]:
    """The three rows of L or U with their recall, from the planted row "all"."""
    wide = all_rows + (0.07 if score == "L" else 0.06)
    capillary = (
        all_rows - (0.11 if score == "L" else 0.05) if capillary is None else capillary
    )
    found = {}
    for row, value in (("all", all_rows), ("wide", wide), ("capillary", capillary)):
        found[f"{score}.{row}"] = r6(value)
        found[f"{score}.{row}.recall"] = r6(value + 0.04)
    return found


def rate_names(name: str, e: float, samples: int) -> dict[str, float]:
    """The rate e of the marks ``name`` with what is printed beside it."""
    return {
        f"e.{name}.samples": samples,
        f"e.{name}": r6(e),
        f"e.{name}.tail_part": r6(e + 0.2),
        f"e.{name}.empty_part": 0.2,
        f"e_pooled.{name}": r6(e + 0.03),
        f"e_as_addendum_1.{name}": r6(e + 0.05),
        f"e_as_addendum_1.{name}.tail_part": r6(e + 0.3),
        f"e_as_addendum_1.{name}.empty_part": 0.25,
    }


def band_names(u_all: float) -> dict[str, float]:
    found: dict[str, float] = {}
    for band, shift, positives in (
        ("10_15", -0.02, 5000.0),
        ("15_25", 0.01, 3000.0),
        ("25_up", 0.03, 2000.0),
    ):
        found[f"U.{band}"] = r6(u_all + shift)
        found[f"U.{band}.recall"] = r6(u_all + shift + 0.04)
        found[f"U.{band}.positives"] = positives
    return found


def k_names(k2: float, without: float, voxels: bool) -> dict[str, float]:
    found = {
        "K2": r6(k2),
        "K2.without_largest": r6(without),
        "runs.artery": 17.0,
        "largest_run_share.artery": 0.31,
        "runs.vein": 15.0,
        "largest_run_share.vein": 0.27,
    }
    if voxels:
        found.update(
            {
                "K3": r6(k2 - 0.02),
                "K3.without_largest": r6(without - 0.02),
                "Kv": 0.9,
                "on_top.pixels": 120.0,
                "on_top.right": 0.6,
            }
        )
    return found


def p_names(given: dict[str, float]) -> dict[str, float]:
    found = {f"P.{name}": r6(given[f"P.{name}"]) for name in LABELS}
    found.update(
        {f"P.{name}.every_pixel_marked": EVERY_PIXEL_MARKED[name] for name in LABELS}
    )
    return found


def default(arm: str, seed: int, score: str) -> float:
    """A planted score that a case does not name: told apart by arm and seed."""
    number = places.ARMS[arm]["number"]
    base = {
        "L.capillary": None,
        "U.capillary": None,
        "K2": 0.5,
        "K2.without_largest": 0.42,
        "P.lumen": 0.84,
        "P.large": 0.3,
        "P.capillary": 0.74,
        "e.L": 0.01,
        "e.U": 0.012,
        "area_under_precision_recall.once": 0.6,
    }[score]
    return NAN if base is None else r6(base + 0.011 * number + 0.003 * seed)


def scores_of_a_run(arm: str, seed: int, given: dict[str, float]) -> dict[str, float]:
    """Every score that the harness writes for one volume of a run, from the planted
    ones (``given``: score to value); a score that is not planted gets its default."""

    def of(score: str) -> float:
        return given[score] if score in given else default(arm, seed, score)

    found: dict[str, float] = {}
    if arm in places.ARMS_3D:
        found.update(lumen_names("L", given["L.all"], given.get("L.capillary")))
        found["L.tolerant"] = r6(given["L.all"] + 0.1)
        found["marks_in_tail_without_class"] = 0.05
        found["tail.dice"] = 0.7
        found.update(rate_names("L", of("e.L"), 15))
        found.update(lumen_names("U", given["U.all"], given.get("U.capillary")))
        found.update(band_names(given["U.all"]))
        found.update(rate_names("U", of("e.U"), 12))
        found["marks_in_tail_without_class.U"] = 0.04
    found.update(k_names(of("K2"), of("K2.without_largest"), arm in places.ARMS_3D))
    found.update(p_names({f"P.{name}": of(f"P.{name}") for name in LABELS}))
    if arm in places.ARMS_3D:
        found["area_under_precision_recall.once"] = of("area_under_precision_recall.once")
        found.update({name: 0.1 * (index + 1) for index, name in enumerate(R2_NAMES)})
    for name, value in given.items():
        if name in found:
            found[name] = value
    return found


def shifted(numbers: dict[str, float], by: float) -> dict[str, float]:
    """The scores of one volume: those of the run, moved a little where they are scores
    of the answers (counts and floors stay)."""
    fixed = ("samples", "positives", "runs.", "largest_run_share", "every_pixel", "R2.")
    return {
        name: (
            value if any(part in name for part in fixed) or value != value else r6(value + by)
        )
        for name, value in numbers.items()
    }


def test_part(arm: str, main: dict[str, float], own_family: bool) -> dict[str, Any]:
    """The part of a record's test for one threshold set: ``main`` as planted, and
    volumes that tell apart the scans 0 and 1 (plus 0.012) from the scans 2 to 5 (less
    0.006), so that their mean over six scans is the planted number."""
    first = "picture" if arm == "2D-P" else places.TEST_FAMILY
    per_volume = {}
    for field in places.EYES_TEST:
        for q in places.SCANS:
            by = 0.012 if q in places.OWN_FAMILY_SCANS else -0.006
            per_volume[f"{first}_field{field}_q{q}.npz"] = shifted(main, by)
    own = places.ARMS[arm]["family"]
    of_own: dict[str, float] = {}
    if own_family and arm != "2D-P" and own != places.TEST_FAMILY:
        of_own = shifted(main, -0.03)
        for field in places.EYES_TEST:
            for q in places.OWN_FAMILY_SCANS:
                per_volume[f"{own}_field{field}_q{q}.npz"] = dict(of_own)
    return {
        "main": dict(main),
        "per_eye": {str(field): dict(main) for field in places.EYES_TEST},
        "own_family": of_own,
        "per_volume": per_volume,
    }


def threshold_part(arm: str, tag: str) -> dict[str, Any]:
    names = (["L", "U"] if arm in places.ARMS_3D else []) + [f"P.{name}" for name in LABELS]
    field = places.EYE_THRESHOLD if tag == "eye6006" else places.ARMS[arm]["threshold"]
    return {
        "field": field,
        "family": "random" if tag == "eye6006" else [places.ARMS[arm]["family"]],
        "scans": list(places.SCANS),
        "thresholds": {name: 0.5 for name in names},
        "best_mean_score_in_the_search": {},
        "scores": {},
        "per_volume": {},
    }


def record_of_a_run(
    arm: str,
    seed: int,
    steps: int,
    loss: float,
    sets: dict[str, dict[str, float]] | None,
    own_family: bool,
) -> dict[str, Any]:
    """A record as ``train.py`` and ``evaluate.py`` leave it; without ``sets`` the run
    was trained and not scored (a twin of an arm that is trained out)."""
    record: dict[str, Any] = {
        "made_up": True,
        "run": run_queue.run_dir(arm, seed, steps).name,
        "arm": arm,
        "arm_number": places.ARMS[arm]["number"],
        "seed": seed,
        "steps": steps,
        "family": places.ARMS[arm]["family"],
        "fixed_windows_lumen_loss": loss,
        "started": WRITTEN,
        "finished": WRITTEN,
        "protocol_sha256": places.PROTOCOL_SHA256,
    }
    if sets is not None:
        record["threshold"] = {tag: threshold_part(arm, tag) for tag in sets}
        record["threshold"].update(seconds=1.0, written=WRITTEN)
        record["test"] = {
            "sealed_until_the_queue_has_ended": True,
            "seconds": 1.0,
            "written": WRITTEN,
            "by_threshold_set": {
                tag: test_part(arm, main, own_family) for tag, main in sets.items()
            },
        }
    return record


def record_of_the_rules(
    planted: dict[str, dict[str, float]],
    without: tuple[str, ...] = (),
    no_number: tuple[tuple[str, str], ...] = (),
    beside: dict[str, dict[str, float]] | None = None,
    best_in_the_search: dict[str, str] | None = None,
) -> dict[str, Any]:
    """The record of the rules as ``rules.py`` leaves it after the test eyes. The best
    rule of a number has the highest score in the search; on the test eyes another rule
    may score higher (rule 1 does, in L), and a reading takes the best rule from
    ``best_rule``. ``without`` names entries that the test scores lack, ``no_number``
    (entry, name) a score that is no number, and ``beside`` entries that stand under a
    key which the harness does not write: none of the three is written by the harness.
    ``best_in_the_search`` names, for a number, another of the seven rules as the one with
    the highest score in the search: the harness can write that."""
    best_of = dict(BEST_RULE, **(best_in_the_search or {}))
    found: dict[str, Any] = {}
    main: dict[str, dict[str, float]] = {}
    for rule in range(1, 8):
        key = f"rule{rule}"
        found[key] = {}
        for index, number in enumerate(NUMBERS_OF_A_RULE):
            best = best_of[number] == key
            in_search = r6(
                (0.49, 0.35, 0.28, 0.22)[index] - (0 if best else 0.01 * (8 - rule))
            )
            found[key][number] = {
                "numbers": {"level": rule + index},
                "mean_score_in_the_search": in_search,
            }
            score = BEST_RULE_SCORE[number] if best else r6(0.2 + 0.013 * rule + 0.03 * index)
            if key == "rule1" and number == "L.all":
                score = 0.58
            name = number.split(".")[0]
            of_rows = lumen_names(name, score, None)
            if number.endswith("capillary"):
                of_rows = lumen_names(name, r6(score + 0.08), score)
            numbers = dict(of_rows)
            if name == "L":
                numbers["L.tolerant"] = r6(numbers["L.all"] + 0.1)
                numbers["marks_in_tail_without_class"] = 0.06
                numbers.update(rate_names("L", 0.02, 15))
                if number == "L.all" and rule in (1, 2, 3):
                    numbers["area_under_precision_recall.once"] = r6(0.4 + 0.01 * rule)
                if number == "L.all" and rule in (1, 4):
                    numbers.update({n: 0.1 * (i + 1) for i, n in enumerate(R2_NAMES)})
            else:
                numbers.update(band_names(numbers["U.all"]))
                numbers.update(rate_names("U", 0.02, 12))
                numbers["marks_in_tail_without_class.U"] = 0.05
            numbers.update(planted.get(f"{key}_{number}", {}))
            main[f"{key}_{number}"] = numbers
        found[key]["choices_searched"] = 100 * rule
        found[key]["seconds"] = 1.0
    for key in without:
        del main[key]
    for key, name in no_number:
        main[key][name] = NAN
    for key, numbers in (beside or {}).items():
        main[key] = dict(numbers)
    prior_l = dict(lumen_names("L", 0.15, None), **{"L.tolerant": 0.25})
    prior_u = dict(lumen_names("U", 0.14, None), **band_names(0.14))
    main["prior_L.all"], main["prior_U.all"] = prior_l, prior_u
    per_volume: dict[str, dict[str, dict[str, float]]] = {}
    for key, numbers in main.items():
        if key.startswith("prior_"):
            per_volume[key] = {f"field{field}": dict(numbers) for field in places.EYES_TEST}
        else:
            per_volume[key] = {
                f"{places.TEST_FAMILY}_field{field}_q{q}": dict(numbers)
                for field in places.EYES_TEST
                for q in places.SCANS
            }
    return {
        "made_up": True,
        "field": places.EYE_THRESHOLD,
        "family": places.TEST_FAMILY,
        "scans": list(places.SCANS),
        "rules": found,
        "best_rule": dict(best_of),
        "commoner_kind_of_k": {"K3": 2, "K2": 2},
        "prior_by_sample": {
            name: {
                "shares_by_sample": [0.01 * sample for sample in range(places.SAMPLES)],
                "level": 0.05,
                "samples_marked": list(range(5, places.SAMPLES)),
                "score_in_the_search": 0.16,
            }
            for name in ("L.all", "U.all")
        },
        "written": WRITTEN,
        "protocol_sha256": places.PROTOCOL_SHA256,
        "test": {
            "sealed_until_the_queue_has_ended": True,
            "written": WRITTEN,
            "main": main,
            "per_volume": per_volume,
            "every_voxel_of_the_commoner_kind": k_names(0.37, 0.35, True),
        },
    }


def planted_of(case: dict[str, Any], arm: str, seed: int, table: str) -> dict[str, float]:
    """The planted scores of one run: the base, then what the case plants in ``table``
    (``scores``: 2,000 steps; ``scores_4000``; ``scores_eye6006``: arm N's second set)."""
    base = BASE_EYE6006 if table == "scores_eye6006" else BASE[arm]
    own = dict(BASE["N"], **BASE_EYE6006) if table == "scores_eye6006" else base
    lists = dict(own)
    if table == "scores_eye6006":
        lists.update(case.get("scores", {}).get("N", {}))
        lists.update(BASE_EYE6006)
        lists.update(case.get("scores_eye6006", {}))
    elif table == "scores_4000":
        lists.update(case.get("scores", {}).get(arm, {}))
        lists.update(case.get("scores_4000", {}).get(arm, {}))
    else:
        lists.update(case.get(table, {}).get(arm, {}))
    given = {score: values[seed] for score, values in lists.items() if seed < len(values)}
    for no_number in case.get("no_number", []):
        if no_number[0] == arm and no_number[1] == seed and table != "scores_4000":
            given[no_number[2]] = NAN
    return given


def write_json(path: Path, content: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, indent=1))


def make(name: str, out: Path) -> Path:
    """Write the runs directory of one case into ``out`` (emptied first)."""
    case = CASES[name]
    cut = int(case.get("cut", 0))
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    three, two = run_queue.arms_of(cut)
    words = {arm: "trained out" for arm in run_queue.ORDER_3D + places.ARMS_2D}
    words.update({arm: "not checked" for arm in words if arm not in three + two})
    words.update(case.get("trained_out", {}))
    late = {arm for arm, word in words.items() if word == "not trained out"}
    again = run_queue.trained_again(late, three + two)
    own_family = cut < 1

    def sets_of(arm: str, seed: int, table: str) -> dict[str, dict[str, float]]:
        sets = {"own": scores_of_a_run(arm, seed, planted_of(case, arm, seed, table))}
        if arm == "N":
            sets["eye6006"] = scores_of_a_run(
                arm, seed, planted_of(case, arm, seed, "scores_eye6006")
            )
        return sets

    def write(arm: str, seed: int, steps: int, sets: Any) -> None:
        if run_queue.run_dir(arm, seed, steps).name in case.get("without_runs", []):
            return
        if run_queue.run_dir(arm, seed, steps).name in case.get("not_scored", []):
            sets = None
        loss = 0.2
        if steps >= 4000:
            loss = 0.17 if words[arm] == "not trained out" else 0.196
        if steps == 8000:
            late_too = case.get("trained_out_4000", {}).get(arm) == "not trained out"
            loss = r6(loss * (0.85 if late_too else 0.98))
        record = record_of_a_run(arm, seed, steps, loss, sets, own_family)
        write_json(run_queue.run_dir(arm, seed, steps) / "record.json", record)

    os.environ["EXP3D_RUNS"] = str(out)
    for arm in three + two:
        for seed in SEEDS if arm in two else run_queue.seeds_of(arm, cut):
            write(arm, seed, 2000, sets_of(arm, seed, "scores"))
        if arm not in again and words[arm] != "not checked":
            write(arm, 0, 4000, None)
    for arm in again:
        for seed in SEEDS:
            write(arm, seed, 4000, sets_of(arm, seed, "scores_4000"))
        write(arm, 0, 8000, None)
    of_the_rules = record_of_the_rules(
        case.get("rules", {}),
        tuple(case.get("rules_without", [])),
        tuple((key, name) for key, name in case.get("rules_no_number", [])),
        case.get("rules_beside"),
        case.get("best_rule_in_the_search"),
    )
    of_the_rules["best_rule"].update(case.get("best_rule_written", {}))
    write_json(out / "rules" / "rules.json", of_the_rules)
    # The words are the queue's own, from the losses of the records (run_queue.py:148):
    # an arm without its twin is "not checked".
    everyone = run_queue.ORDER_3D + places.ARMS_2D
    held: dict[str, Any] = {
        "made_up": True,
        "at_2000": run_queue.trained_out_words(2000, 4000, everyone),
    }
    if again:
        held["at_4000"] = run_queue.trained_out_words(4000, 8000, tuple(again))
    held.update(line=run_queue.LINE, written=WRITTEN)
    said = {arm: entry["word"] for arm, entry in held["at_2000"].items()}
    if said != words:
        raise ValueError(f"The losses do not give the words that were planted: {said}.")
    write_json(out / "trained_out.json", held)
    write_json(
        out / freeze.QUEUE_START,
        {
            "made_up": True,
            "budget_stood": cut > 0,
            "budget_hours": 30.0 if cut > 0 else None,
            "budget_sha256": None,
            "queue_started_s": 0.0,
            "written": WRITTEN,
            "process": 1,
            "cache_digests_sha256": None,
        },
    )
    if cut > 0:
        write_json(
            out / "cut.json",
            {
                "made_up": True,
                "cut": cut,
                "queue_started_s": 0.0,
                "budget_hours": 30.0,
                "decided": WRITTEN,
                "hours_left_when_decided": 1.0,
                "seconds_a_step_when_decided": {"3": 1.0, "2": 0.3},
            },
        )
    write_json(
        out / "test_eyes_begun.json",
        {
            "made_up": True,
            "cut": case.get("cut_written", cut),
            "written": WRITTEN,
            "first_job": "rules: the test eyes",
            "reading_sha256": None,
        },
    )
    write_json(out / "scores.json", dict(freeze.gathered(out), made_up=True))
    write_json(
        out / "scores_second.json",
        {"made_up": True, "shown": {}, "masks_agree_with_the_truth_files": {}, "answers": {}},
    )
    write_json(
        out / "freeze.json",
        {
            "made_up": True,
            "what": "freeze of stage S of experiment 3D-1: weights, answers, thresholds, scores",
            "written": WRITTEN,
            "queue_ended": True,
            "protocol_sha256": places.PROTOCOL_SHA256,
            "addenda_in_force": [],
            "reading": {},
            "reading_sha256": None,
            "cache": {},
            "two_scorers": {"agree": True, "agree_to_1e-6": True},
            "files": {},
        },
    )
    (out / "QUEUE_ENDED").write_text(WRITTEN + "\n")
    step_11 = case.get("step_11")
    if step_11:
        runs = []
        for arm in step_11["arms"]:
            asked = step_11.get("steps", {}).get(arm, 4000 if arm in again else 2000)
            # A run of step 11 has the steps of the row that called it, and one arm may
            # have runs of both (COORDINATOR.md, A26, point 17).
            for steps in asked if isinstance(asked, list) else [asked]:
                for seed in run_queue.SEEDS_OF_STEP_11:
                    lists = dict(step_11["scores"].get(arm, {}))
                    if steps == 4000:
                        lists.update(step_11.get("scores_4000", {}).get(arm, {}))
                    sets = {
                        "own": scores_of_a_run(
                            arm, seed, {score: v[seed - 3] for score, v in lists.items()}
                        )
                    }
                    if arm == "N":
                        lists.update(step_11.get("scores_eye6006", {}))
                        sets["eye6006"] = scores_of_a_run(
                            arm, seed, {score: v[seed - 3] for score, v in lists.items()}
                        )
                    write(arm, seed, steps, sets)
                    runs.append(run_queue.run_dir(arm, seed, steps).name)
        write_json(
            out / freeze.STEP_11,
            {
                "made_up": True,
                "starts": [
                    {"written": WRITTEN, "readings": step_11["readings"], "runs": runs}
                ],
                "readings": sorted(step_11["readings"]),
                "runs": sorted(runs),
            },
        )
        # The first freeze gathered before the runs of step 11 were named: gather again,
        # as the first freeze left it, without them.
        write_json(out / "scores.json", dict(freeze.gathered(out), made_up=True))
        later = dict(freeze.gathered(out, step_11=True), made_up=True)
        write_json(out / "scores_step_11.json", later)
        write_json(
            out / "freeze_step_11.json",
            {
                "made_up": True,
                "step_11_ended": True,
                "runs": sorted(runs),
                "written": WRITTEN,
            },
        )
        (out / "STEP_11_ENDED").write_text(WRITTEN + "\n")
    # What the harness does not write, where a case plants it: last, over what stands.
    if case.get("scores_hold_no_runs"):
        held = json.loads((out / "scores.json").read_text())
        write_json(out / "scores.json", dict(held, runs={}))
    for name in case.get("no_json", []):
        (out / name).write_text(NO_JSON)
    for name in case.get("without_files", []):
        (out / name).unlink()
    return out


def digest_of(folder: Path) -> str:
    """One SHA-256 over every file of a made-up runs directory: names and bytes."""
    digest = hashlib.sha256()
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        digest.update(path.relative_to(folder).as_posix().encode() + b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).hexdigest().encode() + b"\n")
    return digest.hexdigest()


def load_cases() -> dict[str, dict[str, Any]]:
    return json.loads((HERE / "cases.json").read_text())["cases"]


CASES: dict[str, dict[str, Any]] = load_cases() if (HERE / "cases.json").exists() else {}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("case", nargs="?")
    parser.add_argument("out", nargs="?")
    parser.add_argument("--all", default=None, metavar="OUT")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--digests", default=None, metavar="SCRATCH")
    args = parser.parse_args()
    if args.list:
        print("\n".join(CASES))
        return 0
    if args.digests:
        found = {}
        for name in CASES:
            found[name] = digest_of(make(name, Path(args.digests) / name))
            shutil.rmtree(Path(args.digests) / name)
        write_json(HERE / "digests_of_the_cases.json", {"made_up": True, "cases": found})
        return 0
    if args.all:
        for name in CASES:
            make(name, Path(args.all) / name)
        return 0
    if not args.case or not args.out or args.case not in CASES:
        parser.error("name a case of cases.json and a folder to write into")
    print(digest_of(make(args.case, Path(args.out))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
