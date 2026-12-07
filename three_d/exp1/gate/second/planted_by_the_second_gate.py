"""Four planted cases of the second gate of experiment 3D-1, made up by a reader who built
neither scorer. No eye, no seed, no draw: every array is written out below, and every
expected number is a fraction of counts that the text beside it derives by hand.

    planted_by_the_second_gate.py OUT_JSON

Each case is scored by ``harness/scores.py`` and by ``harness/scores_second.py`` and, where
the text says so, a third time here by plain loops. The cases:

1. Rows of false marks where the rules of the protocol's 3.6 pull apart: a capillary and a
   wide voxel equally near with the wide one among the 26 neighbours; both at exactly 2
   voxels; a class voxel that no scan shows as the nearest one; marks at the border of the
   volume; and a mask of U that holds no class voxel at all.
2. One A-scan with runs along depth: thick and not thick by a hundredth of a micrometre,
   a run broken by a thinner voxel of its own kind, a vein under an artery, a thick
   capillary that no scan shows inside a run; U with its rows and its three bands; K where
   the only pixel holds both kinds; P where a capillary lies under a large vessel.
3. K2 without the largest vessel as addendum 2 rules it (1.5), where two artery runs have
   one size and small runs lie under the largest ones; K3 in both forms; the same choice
   at pixels alone, as a 2D reference gives it.
4. The rate e of addendum 2 (6.3) with a sample of exactly 500 voxels of a part, a sample
   of 499, a class voxel that no scan shows and that takes voxels out of "away from every
   vessel", and the first part of the U marks inside the mask; and the score without a
   threshold with equal answers and a class voxel that no scan shows at the top.
"""

from __future__ import annotations

import json
import math
import sys
from fractions import Fraction as F
from pathlib import Path
from typing import Any

import numpy as np

HARNESS = Path(__file__).resolve().parents[2] / "harness"
sys.path.insert(0, str(HARNESS))
import scores  # noqa: E402
import scores_second  # noqa: E402

NAN = float("nan")
SAME = 1e-12


def same(a: float, b: float) -> bool:
    if a is None or b is None:
        return False
    if math.isnan(a) or math.isnan(b):
        return math.isnan(a) and math.isnan(b)
    return abs(a - b) <= SAME


def field(shape: tuple[int, int, int]) -> dict[str, np.ndarray]:
    return {
        "klass": np.zeros(shape, dtype=np.uint8),
        "calibre_um": np.zeros(shape, dtype=np.float32),
        "shown": np.ones(shape, dtype=bool),
        "both": np.zeros(shape, dtype=bool),
        "under": np.zeros(shape, dtype=bool),
        "k": np.zeros(shape, dtype=np.uint8),
        "label_lumen": np.zeros(shape[1:], dtype=bool),
        "label_large": np.zeros(shape[1:], dtype=bool),
        "label_capillary": np.zeros(shape[1:], dtype=bool),
    }


def marks_at(shape: tuple[int, ...], places: list[tuple[int, ...]]) -> np.ndarray:
    marks = np.zeros(shape, dtype=bool)
    for place in places:
        marks[place] = True
    return marks


# ----------------------------------------------------------------------------
# the third computation: plain loops over voxels
# ----------------------------------------------------------------------------
def by_loops(
    truth: dict[str, np.ndarray], marks: np.ndarray, inside: np.ndarray | None
) -> dict[str, float]:
    """L (or, with ``inside``, U) in its three rows by plain loops: the distance of every
    false mark to every class voxel, one by one."""
    klass, shown = truth["klass"], truth["shown"]
    wide = [tuple(p) for p in np.argwhere((klass == 1) | (klass == 2))]
    capillary = [tuple(p) for p in np.argwhere(klass == 3)]

    def nearest(place: tuple[int, ...], to: list[tuple[int, ...]]) -> float:
        return min(
            (math.sqrt(sum((a - b) ** 2 for a, b in zip(place, other))) for other in to),
            default=math.inf,
        )

    hit = {"wide": 0, "capillary": 0}
    missed = {"wide": 0, "capillary": 0}
    false = {"all": 0, "wide": 0, "capillary": 0}
    for place in np.ndindex(klass.shape):
        if inside is not None and not inside[place]:
            continue
        kind = int(klass[place])
        if kind and not shown[place]:
            continue
        if kind:
            row = "capillary" if kind == 3 else "wide"
            if marks[place]:
                hit[row] += 1
            else:
                missed[row] += 1
        elif marks[place]:
            false["all"] += 1
            to_wide, to_capillary = nearest(place, wide), nearest(place, capillary)
            if to_wide <= math.sqrt(3) + 1e-9:
                false["wide"] += 1
            elif min(to_wide, to_capillary) <= 2 + 1e-9:
                if abs(to_wide - to_capillary) < 1e-9:
                    false["wide"] += 1
                    false["capillary"] += 1
                elif to_wide < to_capillary:
                    false["wide"] += 1
                else:
                    false["capillary"] += 1
            else:
                false["wide"] += 1
                false["capillary"] += 1

    def dice(h: int, m: int, f: int) -> float:
        return 2 * h / (2 * h + f + m) if 2 * h + f + m else NAN

    def recall(h: int, m: int) -> float:
        return h / (h + m) if h + m else NAN

    h, m = hit["wide"] + hit["capillary"], missed["wide"] + missed["capillary"]
    return {
        "all": dice(h, m, false["all"]),
        "all.recall": recall(h, m),
        "wide": dice(hit["wide"], missed["wide"], false["wide"]),
        "wide.recall": recall(hit["wide"], missed["wide"]),
        "capillary": dice(hit["capillary"], missed["capillary"], false["capillary"]),
        "capillary.recall": recall(hit["capillary"], missed["capillary"]),
    }


def rate_by_loops(
    truth: dict[str, np.ndarray], marks: np.ndarray, tail: np.ndarray, in_mask: bool
) -> tuple[float, int]:
    """The rate e of addendum 2, 6.3, by its words: away from every vessel is no class
    voxel, shown or not, within 2 voxels; sample by sample over the samples with 500
    voxels or more of each part; weighted by the voxels of the first part. With
    ``in_mask`` the first part is counted inside the mask of 3.4."""
    klass = truth["klass"]
    of_class = np.argwhere(klass > 0)
    weighted, weights, read = 0.0, 0, 0
    for sample in range(klass.shape[0]):
        first = second = marked_first = marked_second = 0
        for row in range(klass.shape[1]):
            for column in range(klass.shape[2]):
                squared = ((of_class - np.array([sample, row, column])) ** 2).sum(axis=1)
                if squared.min() <= 4:
                    continue
                place = (sample, row, column)
                if tail[place]:
                    if in_mask and not truth["under"][place]:
                        continue
                    first += 1
                    marked_first += int(marks[place])
                else:
                    second += 1
                    marked_second += int(marks[place])
        if first >= 500 and second >= 500:
            read += 1
            weighted += first * (marked_first / first - marked_second / second)
            weights += first
    return (weighted / weights if weights else NAN), read


# ----------------------------------------------------------------------------
# the four cases
# ----------------------------------------------------------------------------
def case_1() -> dict[str, Any]:
    truth = field((6, 9, 9))
    wide, cap_a, cap_b, cap_unseen = (2, 4, 4), (2, 4, 6), (0, 4, 2), (5, 0, 0)
    truth["klass"][wide] = 1
    truth["calibre_um"][wide] = 20.0
    for place in (cap_a, cap_b, cap_unseen):
        truth["klass"][place] = 3
        truth["calibre_um"][place] = 6.0
    truth["shown"][cap_unseen] = False
    truth["under"][3:, 4, 4] = True  # below the one thick voxel
    truth["k"][wide] = 1
    truth["label_lumen"][4, 4] = truth["label_lumen"][4, 6] = truth["label_lumen"][4, 2] = True
    truth["label_large"][4, 4] = True
    truth["label_capillary"][4, 6] = truth["label_capillary"][4, 2] = True
    false_marks = [
        (2, 4, 5),  # 1 from the wide voxel and 1 from a capillary: wide (rule 1)
        (3, 5, 5),  # sqrt 3 from both: wide (rule 1)
        (2, 4, 7),  # 1 from a capillary, 3 from the wide voxel: capillary
        (2, 4, 2),  # exactly 2 from the wide voxel and exactly 2 from a capillary: both
        (2, 2, 4),  # exactly 2 from the wide voxel, sqrt 8 from a capillary: wide
        (2, 6, 5),  # sqrt 5 from the wide voxel and from a capillary: both (rule 3)
        (4, 4, 5),  # sqrt 5 from both: both (rule 3)
        (0, 4, 4),  # at the top: 2 from the wide voxel and 2 from a capillary: both
        (5, 0, 1),  # 1 from the capillary that no scan shows: capillary
        (5, 8, 8),  # a corner far from everything: both
        (0, 4, 3),  # at the top: 1 from a capillary, sqrt 5 from the wide voxel: capillary
        (3, 4, 4),  # under the wide voxel, 1 from it: wide; the one mark inside the mask
    ]
    marks = marks_at((6, 9, 9), [wide, cap_a, cap_unseen] + false_marks)
    answer = {
        "lumen_l": marks,
        "lumen_u": marks,
        "artery": np.ones((6, 9, 9), dtype=bool),
        "artery_2d": np.ones((9, 9), dtype=bool),
        "p_lumen": marks_at((9, 9), [(4, 4), (4, 6), (0, 0)]),
        "p_large": marks_at((9, 9), [(4, 4), (4, 6)]),
        "p_capillary": marks_at((9, 9), [(4, 6)]),
    }
    # false marks: 12; wide row 4 alone and 5 of both = 9; capillary row 3 alone and 5 = 8
    # hits: the wide voxel and one capillary; missed: one capillary
    expected = {
        "L.all": F(4, 17),
        "L.all.recall": F(2, 3),
        "L.wide": F(2, 11),
        "L.wide.recall": F(1),
        "L.capillary": F(2, 11),
        "L.capillary.recall": F(1, 2),
        # the mask holds three voxels, no class voxel and one false mark of the wide row
        "U.all": F(0),
        "U.all.recall": NAN,
        "U.wide": F(0),
        "U.wide.recall": NAN,
        "U.capillary": NAN,
        "U.capillary.recall": NAN,
        "U.10_15": NAN,
        "U.10_15.positives": 0,
        "U.15_25": F(0),
        "U.15_25.positives": 0,
        "U.25_up": NAN,
        "U.25_up.positives": 0,
        # K: one artery voxel, one artery pixel, every choice "artery"
        "K3": F(1),
        "K3.without_largest": NAN,
        "K2": F(1),
        "K2.without_largest": NAN,
        "Kv": NAN,
        "runs.artery": 0,
        "runs.vein": 0,
        "largest_run_share.artery": F(1),
        "largest_run_share.vein": NAN,
        "P.lumen": F(2, 3),
        "P.large": F(2, 3),
        "P.capillary": F(2, 3),
    }
    return {"name": "1 rows of false marks", "truth": truth, "answer": answer, "tail": None,
            "expected": expected, "loops": True}


def case_2() -> dict[str, Any]:
    shape = (16, 3, 3)
    truth = field(shape)
    column = [
        (1, 1, 12.0),
        (2, 1, 12.0),
        (3, 1, 9.99),
        (4, 1, 12.0),
        (5, 1, 15.0),
        (6, 2, 30.0),
        (8, 3, 10.0),
        (9, 3, 10.0),
        (10, 3, 6.0),
    ]
    for sample, kind, um in column:
        truth["klass"][sample, 1, 1] = kind
        truth["calibre_um"][sample, 1, 1] = um
    truth["shown"][9, 1, 1] = False
    truth["under"][3:, 1, 1] = True
    truth["k"][5, 1, 1] = 1
    truth["k"][6, 1, 1] = 2
    truth["label_lumen"][1, 1] = True
    truth["label_large"][1, 1] = True
    in_column = [2, 3, 5, 6, 7, 9, 10, 12, 15]
    marks = marks_at(shape, [(sample, 1, 1) for sample in in_column] + [(7, 0, 0)])
    answer = {
        "lumen_l": marks,
        "lumen_u": marks,
        "artery": np.ones(shape, dtype=bool),
        "artery_2d": np.ones(shape[1:], dtype=bool),
        "p_lumen": marks_at(shape[1:], [(1, 1), (0, 0)]),
        "p_large": np.zeros(shape[1:], dtype=bool),
        "p_capillary": np.zeros(shape[1:], dtype=bool),
    }
    # P: wide at samples 1 to 6, capillary at 8 and 10; sample 9 is not shown.
    # false marks: sample 7 (wide), sample 12 (2 from the capillary of sample 10: capillary),
    # sample 15 (both), and (7, 0, 0) beside the vein of sample 6 (sqrt 3: wide)
    expected = {
        "L.all": F(10, 17),
        "L.all.recall": F(5, 8),
        "L.wide": F(8, 13),
        "L.wide.recall": F(2, 3),
        "L.capillary": F(2, 5),
        "L.capillary.recall": F(1, 2),
        # the mask is the column from sample 3 down
        "U.all": F(8, 13),
        "U.all.recall": F(2, 3),
        "U.wide": F(2, 3),
        "U.wide.recall": F(3, 4),
        "U.capillary": F(2, 5),
        "U.capillary.recall": F(1, 2),
        # widest thick voxel above: 12 um at samples 3 to 5, 15 um at 6, 30 um from 7 down
        "U.10_15": F(4, 5),
        "U.10_15.positives": 3,
        "U.15_25": F(1),
        "U.15_25.positives": 1,
        "U.25_up": F(1, 3),
        "U.25_up.positives": 2,
        # K: one artery voxel (15 um) and one vein voxel in one A-scan; every choice "artery"
        "K3": F(1, 3),
        "K3.without_largest": NAN,
        "K2": NAN,
        "K2.without_largest": NAN,
        "Kv": NAN,
        "runs.artery": 0,
        "runs.vein": 0,
        "largest_run_share.artery": F(1),
        "largest_run_share.vein": F(1),
        "P.lumen": F(2, 3),
        "P.large": F(0),
        "P.capillary": NAN,
    }
    return {"name": "2 runs along depth", "truth": truth, "answer": answer, "tail": None,
            "expected": expected, "loops": True}


def case_3(with_voxels: bool) -> dict[str, Any]:
    shape = (16, 6, 6)
    truth = field(shape)
    arteries = [(z, 0, 0) for z in range(4)] + [(0, 0, x) for x in range(2, 6)] + [(5, 0, 0)]
    veins = [(8, 3, x) for x in range(5)] + [(10, 0, 3), (12, 5, 5), (12, 3, 2)]
    for place in arteries:
        truth["klass"][place] = truth["k"][place] = 1
    for place in veins:
        truth["klass"][place] = truth["k"][place] = 2
    truth["calibre_um"][truth["klass"] > 0] = 20.0
    # under another vessel: below the run of four (the single artery voxel of sample 5 too),
    # below the four voxels of the second artery run, below the vein run, below a single vein
    truth["under"][4:, 0, 0] = True
    truth["under"][1:, 0, 2:6] = True
    truth["under"][9:, 3, 0:5] = True
    truth["under"][13:, 5, 5] = True
    for label in ("label_lumen", "label_large"):
        truth[label][0, 0] = True
        truth[label][0, 2:6] = True
        truth[label][3, 0:5] = True
        truth[label][5, 5] = True
    answer: dict[str, np.ndarray] = {
        "artery_2d": marks_at(shape[1:], [(0, 0), (0, 2), (3, 0), (3, 1), (5, 5)])
    }
    # first form: artery pixels (0,0) (0,2) (0,4) (0,5), vein pixels (3,0..4) (5,5); (0,3)
    # holds both. Without the largest (the run of four in A-scan (0,0), first of two runs
    # of one size; the vein run of five): artery (0,2) (0,4) (0,5), vein (5,5).
    expected: dict[str, Any] = {
        "K2": F(49, 99),
        "K2.without_largest": F(1, 5),
        "runs.artery": 0,
        "runs.vein": 0,
        "largest_run_share.artery": F(4, 9),
        "largest_run_share.vein": F(5, 8),
    }
    if with_voxels:
        called = [(z, 0, 0) for z in range(4)] + [(0, 0, 2), (0, 0, 3)]
        called += [(8, 3, 0), (8, 3, 1), (10, 0, 3)]
        answer["artery"] = marks_at(shape, called)
        expected.update({"K3": F(31, 48), "K3.without_largest": F(1, 2), "Kv": NAN})
    name = "3 K without the largest vessel" + ("" if with_voxels else ", pixels alone")
    return {"name": name, "truth": truth, "answer": answer, "tail": None,
            "expected": expected, "loops": False}


def case_4() -> dict[str, Any]:
    shape = (6, 40, 40)
    truth = field(shape)
    truth["klass"][0, :, :20] = 1
    truth["calibre_um"][0, :, :20] = 20.0
    truth["klass"][5, 39, 39] = 3
    truth["calibre_um"][5, 39, 39] = 6.0
    truth["shown"][5, 39, 39] = False
    truth["under"][1:, :, :20] = True
    truth["k"][0, :, :20] = 1
    truth["label_lumen"][:, :20] = True
    truth["label_large"][:, :20] = True
    tail = np.zeros(shape, dtype=bool)
    tail[3, :25, :] = True  # 1,000 voxels, 500 of them inside the mask
    tail[4, :12, :] = True
    tail[4, 12, :19] = True  # 499 voxels in sample 4: not read
    tail[5, :27, :] = True  # 1,080 voxels, 540 inside the mask
    marks = np.zeros(shape, dtype=bool)
    marks[3, :5, :] = True  # 200 of the first part, 100 inside the mask
    marks[3, 30:32, :] = True  # 80 of the second part (599 voxels: 1,599 away, 1,000 tail)
    marks[4, :2, :] = True  # sample 4 is not read
    marks[5, :2, :20] = True  # 40 of the first part, inside the mask
    marks[5, 2, 20:] = True  # 20 of the first part, outside the mask
    marks[5, 28, :] = True  # 40 of the second part (514 voxels: 1,594 away, 1,080 tail)
    expected = {
        "e.L": (260 - F(80000, 599) - F(21600, 257)) / 2080,
        "e.U": (140 - F(40000, 599) - F(10800, 257)) / 1040,
    }
    return {"name": "4 the rate e", "truth": truth,
            "answer": {"lumen_l": marks, "lumen_u": marks}, "tail": tail,
            "expected": expected, "loops": False, "rate_by_loops": True,
            "expected_samples": {"e.L.samples": 2, "e.U.samples": 2}}


def no_threshold() -> dict[str, Any]:
    """Ten voxels in a row. P: voxels 0, 2, 4, 6; voxel 9 is a class voxel that no scan
    shows and has the highest answer. Steps: 0.9 (two of P among three), 0.7 (none), 0.5
    (two of P among four), 0.2. Precision after the steps: 2/3 and 4/8."""
    klass = np.array([1, 0, 3, 0, 3, 0, 1, 0, 0, 3], dtype=np.uint8).reshape(1, 1, 10)
    shown = np.ones((1, 1, 10), dtype=bool)
    shown[0, 0, 9] = False
    values = np.array([0.9, 0.9, 0.9, 0.7, 0.5, 0.5, 0.5, 0.5, 0.2, 0.95]).reshape(1, 1, 10)
    found = scores.area_under_precision_recall(values, {"klass": klass, "shown": shown})
    turned = scores.area_under_precision_recall(
        values[..., ::-1].copy(), {"klass": klass[..., ::-1].copy(), "shown": shown[..., ::-1].copy()}
    )
    expected = float(F(7, 12))
    return {"expected": expected, "found": found, "found_with_the_array_turned": turned,
            "passes": same(found, expected) and same(turned, expected)}


def run() -> dict[str, Any]:
    report: dict[str, Any] = {"cases": [], "failures": []}
    compared = by_hand = 0
    largest = 0.0
    for case in (case_1(), case_2(), case_3(True), case_3(False), case_4()):
        truth, answer, tail = case["truth"], case["answer"], case["tail"]
        first = scores.score_volume(answer, truth, tail)
        derived = scores_second.derive(
            truth["klass"], truth["calibre_um"], truth["both"], truth["shown"]
        )
        second = scores_second.score(answer, derived, tail)
        masks = {
            name: bool(np.array_equal(derived[name], truth[name]))
            for name in ("under", "k", "label_lumen", "label_large", "label_capillary")
        }
        for name, agrees in masks.items():
            if not agrees:
                report["failures"].append(f"{case['name']}: the second scorer's {name} is not the mask made by hand")
        lines = []
        for name, value in case["expected"].items():
            want = float(value)
            for who, got in (("scores.py", first), ("scores_second.py", second)):
                by_hand += 1
                if name not in got or not same(float(got[name]), want):
                    report["failures"].append(f"{case['name']}: {name} by {who} is not the number worked by hand")
            lines.append(name)
        for name, want in case.get("expected_samples", {}).items():
            if first.get(name) != want:
                report["failures"].append(f"{case['name']}: {name} by scores.py is not {want}")
        names = [n for n in scores.READ_BY_A_TEST + scores.BESIDE_E if n in first or n in second]
        for name in names:
            if name not in first or name not in second:
                report["failures"].append(f"{case['name']}: {name} is given by one scorer alone")
                continue
            compared += 1
            a, b = float(first[name]), float(second[name])
            if not same(a, b):
                report["failures"].append(f"{case['name']}: {name} differs between the two scorers")
            elif not math.isnan(a):
                largest = max(largest, abs(a - b))
        third = 0
        if case.get("loops"):
            for letter, key, inside in (("L", "lumen_l", None), ("U", "lumen_u", truth["under"])):
                for row, want in by_loops(truth, answer[key], inside).items():
                    third += 1
                    for who, got in (("scores.py", first), ("scores_second.py", second)):
                        if not same(float(got[f"{letter}.{row}"]), want):
                            report["failures"].append(f"{case['name']}: {letter}.{row} by {who} is not the number of the plain loops")
        if case.get("rate_by_loops"):
            for letter, in_mask in (("L", False), ("U", True)):
                want, read = rate_by_loops(truth, answer[f"lumen_{letter.lower()}"], tail, in_mask)
                third += 1
                if read != case["expected_samples"][f"e.{letter}.samples"]:
                    report["failures"].append(f"{case['name']}: the plain loops read {read} samples for e.{letter}")
                for who, got in (("scores.py", first), ("scores_second.py", second), ("hand", {f"e.{letter}": float(case["expected"][f"e.{letter}"])})):
                    if not same(float(got[f"e.{letter}"]), want):
                        report["failures"].append(f"{case['name']}: e.{letter} by {who} is not the number of the plain loops")
        report["cases"].append({
            "case": case["name"],
            "numbers_worked_by_hand": len(lines),
            "names_worked_by_hand": lines,
            "numbers_of_both_scorers_compared": len(names),
            "numbers_by_plain_loops": third,
            "masks_of_the_second_scorer_as_made_by_hand": masks,
        })
    report["score_without_a_threshold"] = no_threshold()
    if not report["score_without_a_threshold"]["passes"]:
        report["failures"].append("the score without a threshold is not 7/12 on the planted row")
    report["numbers_held_against_hand"] = by_hand
    report["numbers_compared_between_the_scorers"] = compared
    report["largest_difference_between_the_scorers"] = largest
    report["passes"] = not report["failures"]
    return report


if __name__ == "__main__":
    found = run()
    Path(sys.argv[1]).write_text(json.dumps(found, indent=1))
    for case in found["cases"]:
        print(case["case"], "| by hand:", case["numbers_worked_by_hand"], "| both scorers:",
              case["numbers_of_both_scorers_compared"], "| by loops:", case["numbers_by_plain_loops"],
              "| masks:", all(case["masks_of_the_second_scorer_as_made_by_hand"].values()))
    print("score without a threshold, 7/12:", found["score_without_a_threshold"]["passes"])
    print("failures:", len(found["failures"]))
    for line in found["failures"]:
        print("  ", line)
    print("the second gate's planted cases", "pass" if found["passes"] else "DO NOT PASS")
    sys.exit(0 if found["passes"] else 1)
