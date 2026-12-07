"""Cases that the gate of experiment 3D-1 plants itself for the three scores that addendum
2 rules otherwise than they were first built (its 1.5, 6.3 and 8.8): K2 without the
largest vessel, the rate e of S3, and the score without a threshold. They are other
fields than those of ``selftest.py``. Every expected number is a fraction of counts that
the text beside it derives; each scorer that gives the number is held against it.

    planted_by_the_gate.py      # one line a case, "the gate's planted cases pass"; exit 1 if not
"""

from __future__ import annotations

import math
import sys
from typing import Any

import numpy as np

import scores
import scores_second

TOLERANCE = 1e-9


def k2_case() -> dict[str, Any]:
    """K2 without the largest vessel, with both kinds of pixel that part the rule from
    "the pixels made again from the voxels that are left" (8 x 6 x 10 voxels; every
    vessel is wide, 20 um, shown).

        artery  A_big    sample 1, rows 0-1, columns 0-5    12 voxels, the largest artery run
                A_small  sample 5, row 0,    columns 0-1     2, under A_big
                A_far    sample 3, rows 4-5, columns 8-9     4
        vein    V_big    sample 1, rows 3-4, columns 0-5    12, the largest vein run
                V_under  sample 6, row 1,    columns 4-5     2, under A_big
                V_far    sample 3, rows 0-1, columns 8-9     4

    The first form: 14 artery pixels (the 12 of A_big less the 2 that also hold V_under,
    and the 4 of A_far), 16 vein pixels (V_big, V_far), 2 pixels with both kinds. The
    second form takes away every pixel under A_big or V_big: the 4 pixels of A_far and the
    4 of V_far are left. The 2 pixels with both kinds stay out, and the 2 pixels of
    A_small go although an artery is left in their A-scans.

    The answer calls artery at (0, 0), (0, 1), (4, 8), (5, 8), (1, 4) and (0, 8), vein
    elsewhere. First form: of the 30 pixels 5 are called artery ((1, 4) is not asked),
    4 of them rightly; 25 are called vein, 15 rightly. Second form: of the 8 pixels 3 are
    called artery, 2 rightly; 5 are called vein, 3 rightly."""
    shape = (8, 6, 10)
    klass = np.zeros(shape, dtype=np.uint8)
    klass[1, 0:2, 0:6] = klass[5, 0, 0:2] = klass[3, 4:6, 8:10] = 1
    klass[1, 3:5, 0:6] = klass[6, 1, 4:6] = klass[3, 0:2, 8:10] = 2
    calibre = np.where(klass > 0, 20.0, 0.0).astype(np.float32)
    called = np.zeros(shape[1:], dtype=bool)
    for row, column in ((0, 0), (0, 1), (4, 8), (5, 8), (1, 4), (0, 8)):
        called[row, column] = True
    return {
        "name": "K2 without the largest vessel",
        "klass": klass,
        "calibre_um": calibre,
        "tail": None,
        "answer": {"artery_2d": called},
        "expected": {
            "K2": 0.5 * (2 * 4 / (5 + 14) + 2 * 15 / (25 + 16)),
            "K2.without_largest": 0.5 * (2 * 2 / (3 + 4) + 2 * 3 / (5 + 4)),
            # beside a 2D answer too: no run has 200 voxels; the largest holds 12 of 18
            "runs.artery": 0,
            "runs.vein": 0,
            "largest_run_share.artery": 12 / 18,
            "largest_run_share.vein": 12 / 18,
        },
    }


def rate_case() -> dict[str, Any]:
    """The rate e of S3 (4 x 40 x 50 voxels, 2,000 a sample; everything is shown).

        V   vein, 20 um, sample 0, rows 0-19, columns 0-29    600 voxels

    "Under another vessel" are the 600 A-scans of V in the samples 1 to 3. The tail
    label: in sample 2 the columns 0-24 of every row (1,000 voxels); in sample 3 the 600
    voxels under V and rows 20-39, columns 0-9 (200).

    Away from every vessel. Sample 2 lies 2 voxels below V: the 600 voxels under V are
    not away, every other voxel of it is. Sample 3 is away throughout. In sample 1 the
    600 voxels under V and the 51 beside them (row 20, column 30 and the corner) are not
    away; in sample 0 the 101 voxels within 2 of V in the plane are not.

        sample   0      1      2     3
        first    0      0      500   800     (in the mask: 0 in sample 2, 600 in sample 3)
        second   1299   1349   900   1200    (4,748 in all)

    The marks: every class voxel; in sample 2, 100 voxels of the first part, 250 of the
    second and 200 voxels with a tail under V, which belong to neither part; in sample 3,
    300 voxels of the first part under V and 200 of the second.

    L reads the samples 2 and 3: (100/500 - 250/900) with the weight 500 and (300/800 -
    200/1,200) with the weight 800. U reads sample 3 alone: 300/600 - 200/1,200."""
    shape = (4, 40, 50)
    klass = np.zeros(shape, dtype=np.uint8)
    klass[0, 0:20, 0:30] = 2
    calibre = np.where(klass > 0, 20.0, 0.0).astype(np.float32)
    tail = np.zeros(shape, dtype=bool)
    tail[2, :, 0:25] = True
    tail[3, 0:20, 0:30] = True
    tail[3, 20:40, 0:10] = True
    marks = klass > 0
    marks[2, 20:40, 0:5] = True
    marks[2, 30:40, 25:50] = True
    marks[2, 0:20, 0:10] = True
    marks[3, 0:10, 0:30] = True
    marks[3, 20:40, 40:50] = True
    return {
        "name": "the rate e of S3",
        "klass": klass,
        "calibre_um": calibre,
        "tail": tail,
        "answer": {"lumen_l": marks, "lumen_u": marks},
        "expected": {
            "e.L": (100 - 500 * 250 / 900 + 300 - 800 * 200 / 1200) / 1300,
            "e.U": 300 / 600 - 200 / 1200,
            # pooled: 400 marks in the 1,300 voxels of the first part (300 in the 600 of
            # the mask), 450 in the 4,748 of the second
            "e_pooled.L": 400 / 1300 - 450 / 4748,
            "e_pooled.U": 300 / 600 - 450 / 4748,
            # as addendum 1 worded it: 1,800 voxels with tail and no class voxel, 600 of
            # them marked; 8,000 - 600 - 1,800 with neither, 450 marked. Inside the mask
            # (1,800 voxels): 1,100 with tail, 500 marked; 700 with neither, none marked
            "e_as_addendum_1.L": 600 / 1800 - 450 / 5600,
            "e_as_addendum_1.U": 500 / 1100,
        },
    }


def no_threshold_cases() -> list[dict[str, Any]]:
    """The score without a threshold, where answers are equal: every voxel of P among
    equal answers has the precision that is reached after all of them.

    Seven voxels in a row, the last in I (a class voxel that the scan could not show).
    Answers 0.9, 0.9 | 0.5, 0.5, 0.5 | 0.1: after the first step 1 of 2 voxels is of P,
    after the second 3 of 5. The three voxels of P have 1/2, 3/5 and 3/5.

    Four voxels with one answer, the two of P first in the array: one step, 2 of 4."""
    return [
        {
            "name": "the score without a threshold, equal answers in two steps",
            "klass": np.array([[[3, 0, 3, 0, 3, 0, 3]]], dtype=np.uint8),
            "shown": np.array([[[1, 1, 1, 1, 1, 1, 0]]], dtype=bool),
            "answer": np.array([[[0.9, 0.9, 0.5, 0.5, 0.5, 0.1, 1.0]]]),
            "expected": (1 / 2 + 3 / 5 + 3 / 5) / 3,
        },
        {
            "name": "the score without a threshold, one answer for every voxel",
            "klass": np.array([[[3, 3, 0, 0]]], dtype=np.uint8),
            "shown": np.ones((1, 1, 4), dtype=bool),
            "answer": np.full((1, 1, 4), 0.5),
            "expected": 2 / 4,
        },
    ]


def same(a: float, b: float) -> bool:
    if math.isnan(a) or math.isnan(b):
        return math.isnan(a) and math.isnan(b)
    return abs(a - b) <= TOLERANCE


def truth_for_the_harness(case: dict[str, Any]) -> dict[str, np.ndarray]:
    """The truth of a planted field in the form that ``scores.py`` reads, written out
    from the planted vessels alone: every vessel is shown, none holds both kinds."""
    klass, calibre = case["klass"], case["calibre_um"]
    wide = (klass > 0) & (klass < 3)
    k = np.where(wide & (calibre >= 15.0), klass, 0).astype(np.uint8)
    under = np.zeros(klass.shape, dtype=bool)
    thick_above = np.zeros(klass.shape[1:], dtype=bool)
    for sample in range(klass.shape[0]):
        # no planted vessel of 10 um or more lies under another of its own kind in the
        # sample before it, so "above and thick" is "under another vessel"
        under[sample] = thick_above
        thick_above = thick_above | ((klass[sample] > 0) & (calibre[sample] >= 10.0))
    return {
        "klass": klass,
        "calibre_um": calibre,
        "shown": np.ones(klass.shape, dtype=bool),
        "under": under,
        "k": k,
    }


def run(verbose: bool = False) -> list[str]:
    """Hold each scorer that gives a number against the number worked by hand. Returns
    what failed; an empty list is a pass."""
    failures: list[str] = []
    for case in (k2_case(), rate_case()):
        truth = truth_for_the_harness(case)
        first = scores.score_volume(case["answer"], truth, case["tail"])
        derived = scores_second.derive(
            case["klass"],
            case["calibre_um"],
            np.zeros(case["klass"].shape, bool),
            truth["shown"],
        )
        for name in ("under", "k"):
            if not np.array_equal(derived[name], truth[name]):
                failures.append(
                    f"{case['name']}: the second scorer's {name} is not the planted"
                )
        second = scores_second.score(case["answer"], derived, case["tail"])
        for name, expected in case["expected"].items():
            for scorer, found in (("scores.py", first), ("scores_second.py", second)):
                if name not in found:
                    failures.append(f"{case['name']}: {scorer} gives no {name}")
                elif not same(float(found[name]), float(expected)):
                    failures.append(
                        f"{case['name']}: {name} is {found[name]!r} by {scorer}, "
                        f"{expected!r} by hand"
                    )
        if verbose:
            print(f"{case['name']}: {len(case['expected'])} numbers held against two scorers")
    for case in no_threshold_cases():
        truth = {"klass": case["klass"], "shown": case["shown"]}
        found = scores.area_under_precision_recall(case["answer"], truth)
        if not same(found, case["expected"]):
            failures.append(
                f"{case['name']}: {found!r} by scores.py, {case['expected']!r} by hand"
            )
        if verbose:
            print(f"{case['name']}: 1 number held against the one scorer that gives it")
    return failures


def main() -> int:
    failures = run(verbose=True)
    for failure in failures:
        print("FAILED", failure)
    print(
        "the gate's planted cases pass"
        if not failures
        else f"the gate's planted cases FAILED in {len(failures)} places"
    )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
