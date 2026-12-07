"""The self-test of the scorers of experiment 3D-1: planted volumes whose scores are
known by construction, scored by ``scores.py`` and by ``scores_second.py``.

    selftest.py            # prints one line a case and "self-test passed"; exit 1 if not

The planted field (16 x 40 x 40 voxels; everything is shown unless said):

    A1  artery, calibre 30 um, samples 2-3, rows 4-13,  columns 2-21    400 voxels
    V1  vein,   calibre 30 um, samples 2-3, rows 20-29, columns 2-21    400
    A2  artery, calibre 20 um, sample 8,    rows 4-5,   columns 30-34    10
    V2  vein,   calibre 20 um, sample 8,    rows 20-21, columns 30-34    10
    V3  vein,   calibre 20 um, sample 10,   rows 4-5,   columns 2-3       4  (under A1)
    C1  capillary, 6 um, samples 6-7, row 8,  columns 2-21               40  (under A1)
    C2  capillary, 6 um, sample 12,   row 35, columns 2-21               20
    C3  capillary, 6 um, sample 14,   row 35, columns 30-33               4  NOT shown
    C4  capillary, 6 um, sample 8,    row 9,  column 32                   1

So P has 885 voxels (824 wide, 61 capillary) and I has 4. "Under another vessel" are the
A-scans of A1 and V1 from sample 4 down and those of A2 and V2 from sample 9 down: 4,940
voxels, with 44 voxels of P (C1 and V3). K has 410 artery voxels in two runs (400, 10)
and 414 vein voxels in three (400, 10, 4); 206 pixels hold artery only, 210 vein only,
4 both. The 2D labels: lumen 441 pixels, large 420, capillary 21.

The planted tail label is the 2,400 voxels under A1 (its A-scans from sample 4 down). 2,356
of them are no class voxels; 22,355 voxels have neither tail nor class (25,600 voxels less
889 class voxels less 2,356); inside the mask 2,540 have neither. The widest thick voxel
above is A1 or V1 (30 um) in 4,800 voxels of the mask, with all 44 voxels of P there, and
A2 or V2 (20 um) in 140.

Every expected number below is a fraction of counts that the comment beside it derives.
"""

from __future__ import annotations

import math
import sys
from typing import Any

import numpy as np

import scores
import scores_second

SHAPE = (16, 40, 40)
TOLERANCE = 1e-6
NAN = float("nan")


def planted() -> dict[str, np.ndarray]:
    """The truth of the planted field, with every mask written out by hand."""
    klass = np.zeros(SHAPE, dtype=np.uint8)
    calibre = np.zeros(SHAPE, dtype=np.float32)
    shown = np.ones(SHAPE, dtype=bool)

    def put(kind: int, um: float, samples: slice, rows: slice, columns: slice) -> None:
        klass[samples, rows, columns] = kind
        calibre[samples, rows, columns] = um

    put(1, 30.0, slice(2, 4), slice(4, 14), slice(2, 22))
    put(2, 30.0, slice(2, 4), slice(20, 30), slice(2, 22))
    put(1, 20.0, slice(8, 9), slice(4, 6), slice(30, 35))
    put(2, 20.0, slice(8, 9), slice(20, 22), slice(30, 35))
    put(2, 20.0, slice(10, 11), slice(4, 6), slice(2, 4))
    put(3, 6.0, slice(6, 8), slice(8, 9), slice(2, 22))
    put(3, 6.0, slice(12, 13), slice(35, 36), slice(2, 22))
    put(3, 6.0, slice(14, 15), slice(35, 36), slice(30, 34))
    put(3, 6.0, slice(8, 9), slice(9, 10), slice(32, 33))
    shown[14, 35, 30:34] = False

    under = np.zeros(SHAPE, dtype=bool)
    under[4:, 4:14, 2:22] = True
    under[4:, 20:30, 2:22] = True
    under[9:, 4:6, 30:35] = True
    under[9:, 20:22, 30:35] = True

    k = np.where((klass < 3) & (calibre >= 15.0), klass, 0).astype(np.uint8)
    large = np.zeros(SHAPE[1:], dtype=bool)
    large[4:14, 2:22] = large[20:30, 2:22] = True
    large[4:6, 30:35] = large[20:22, 30:35] = True
    capillary = np.zeros(SHAPE[1:], dtype=bool)
    capillary[35, 2:22] = True
    capillary[9, 32] = True
    k2 = np.zeros(SHAPE[1:], dtype=np.uint8)
    k2[4:14, 2:22] = 1
    k2[4:6, 30:35] = 1
    k2[20:30, 2:22] = 2
    k2[20:22, 30:35] = 2
    k2[4:6, 2:4] = 3
    tail = np.zeros(SHAPE, dtype=bool)
    tail[4:, 4:14, 2:22] = True
    return {
        "tail": tail,
        "klass": klass,
        "calibre_um": calibre,
        "both": np.zeros(SHAPE, dtype=bool),
        "shown": shown,
        "under": under,
        "k": k,
        "k2": k2,
        "label_lumen": large | capillary,
        "label_large": large,
        "label_capillary": capillary,
    }


def capillaries_only() -> dict[str, np.ndarray]:
    """A field with one capillary and nothing else: every wide class is absent."""
    klass = np.zeros(SHAPE, dtype=np.uint8)
    klass[5, 10, 5:15] = 3
    calibre = np.where(klass > 0, 6.0, 0.0).astype(np.float32)
    line = np.zeros(SHAPE[1:], dtype=bool)
    line[10, 5:15] = True
    nothing = np.zeros(SHAPE[1:], dtype=bool)
    return {
        "tail": np.zeros(SHAPE, dtype=bool),
        "klass": klass,
        "calibre_um": calibre,
        "both": np.zeros(SHAPE, dtype=bool),
        "shown": np.ones(SHAPE, dtype=bool),
        "under": np.zeros(SHAPE, dtype=bool),
        "k": np.zeros(SHAPE, dtype=np.uint8),
        "k2": np.zeros(SHAPE[1:], dtype=np.uint8),
        "label_lumen": line,
        "label_large": nothing,
        "label_capillary": line,
    }


def down(array: np.ndarray, axis: int = 0) -> np.ndarray:
    """The array moved by one place along an axis, nothing moving in."""
    moved = np.zeros_like(array)
    source = [slice(None)] * array.ndim
    target = [slice(None)] * array.ndim
    source[axis], target[axis] = slice(0, -1), slice(1, None)
    moved[tuple(target)] = array[tuple(source)]
    return moved


def cases() -> list[dict[str, Any]]:
    """Every planted case: its truth, its answer and the scores known by construction."""
    truth = planted()
    of_class = truth["klass"] > 0
    perfect = {
        "lumen_l": of_class,
        "lumen_u": of_class,
        "artery": truth["klass"] == 1,
        "artery_2d": truth["k2"] == 1,
        "p_lumen": truth["label_lumen"],
        "p_large": truth["label_large"],
        "p_capillary": truth["label_capillary"],
    }
    one = dict.fromkeys(
        [f"{s}.{r}" for s in ("L", "U") for r in ("all", "wide", "capillary")]
        + [f"{s}.{r}.recall" for s in ("L", "U") for r in ("all", "wide", "capillary")]
        + ["K3", "K3.without_largest", "K2", "K2.without_largest", "Kv"]
        + ["P.lumen", "P.large", "P.capillary"],
        1.0,
    )
    runs = {
        "runs.artery": 1,
        "runs.vein": 1,
        "largest_run_share.artery": 400 / 410,
        "largest_run_share.vein": 400 / 414,
        "U.25_up.positives": 44,
        "U.15_25.positives": 0,
        "U.10_15.positives": 0,
        "U.10_15": NAN,
    }
    # a perfect answer marks nothing outside the class: both parts of e are 0
    one.update({"e.L": 0.0, "e.U": 0.0, "U.25_up": 1.0, "U.15_25": NAN})

    rows_4_to_8 = np.zeros(SHAPE[1:], dtype=bool)
    rows_4_to_8[4:9] = True
    shifted = {
        "lumen_l": down(of_class),
        "lumen_u": down(of_class),
        "artery": down(truth["klass"] == 1),
        "artery_2d": rows_4_to_8,
        "p_lumen": down(truth["label_lumen"], 1),
        "p_large": down(truth["label_large"], 1),
        "p_capillary": down(truth["label_capillary"], 1),
    }
    shifted_scores = {
        # 889 marks, none in I. Hits: 200 of A1, 200 of V1 (sample 3), 20 of C1 (sample 7).
        "L.all": 2 * 420 / (889 + 885),
        "L.all.recall": 420 / 885,
        # False marks below a wide vessel touch it: 200 + 200 + 10 + 10 + 4 = 424.
        "L.wide": 2 * 400 / (2 * 400 + 424 + 424),
        "L.wide.recall": 400 / 824,
        # False marks one sample below a capillary: 20 (C1) + 20 (C2) + 4 (C3) + 1 (C4).
        "L.capillary": 2 * 20 / (2 * 20 + 45 + 41),
        "L.capillary.recall": 20 / 61,
        # Inside the mask: 464 marks, 44 voxels of P, 20 hits (C1 in sample 7).
        "U.all": 2 * 20 / (464 + 44),
        "U.all.recall": 20 / 44,
        "U.wide": 0.0,
        "U.wide.recall": 0.0,
        "U.capillary": 2 * 20 / (2 * 20 + 20 + 20),
        "U.capillary.recall": 0.5,
        # Called artery at 200 K voxels (A1, sample 3), all right; 410 artery voxels.
        # Called vein at 624, 414 of them vein.
        "K3": 0.5 * (2 * 200 / (200 + 410) + 2 * 414 / (624 + 414)),
        # Without A1 and V1: 10 artery voxels, none called artery; 14 vein, 24 called vein.
        "K3.without_largest": 0.5 * (0.0 + 2 * 14 / (24 + 14)),
        # Rows 4 to 8 are called artery: 96 + 10 of the 206 artery pixels, no vein pixel.
        "K2": 0.5 * (2 * 106 / (106 + 206) + 2 * 210 / (310 + 210)),
        # Without A1 and V1: artery pixels 10 (A2), vein 14 (V2, V3); rows 4 to 8 hold A2
        # and V3: 14 called artery, 10 right; 10 called vein, all right.
        "K2.without_largest": 0.5 * (2 * 10 / (14 + 10) + 2 * 10 / (10 + 14)),
        # A1 is called artery at exactly half of its voxels: a tie goes to the artery.
        "Kv": 1.0,
        # Labels moved by one column: 190 + 190 + 8 + 8 + 19 pixels still covered.
        "P.lumen": 2 * 415 / (441 + 441),
        "P.large": 2 * 396 / (420 + 420),
        "P.capillary": 2 * 19 / (21 + 21),
        # Of the 469 marks outside the class 224 lie in the tail (200 below A1, 20 below
        # C1, 4 below V3) and 245 in voxels with neither.
        "e.L": 224 / 2356 - 245 / 22355,
        # Inside the mask: the same 224, and 220 marks with neither (below V1, A2, V2).
        "e.U": 224 / 2356 - 220 / 2540,
        # Under a vessel of 30 um: 444 marks, 44 voxels of P, 20 hits. Under one of 20 um:
        # 20 marks and nothing to find.
        "U.25_up": 2 * 20 / (444 + 44),
        "U.15_25": 0.0,
    }

    nothing3, nothing2 = np.zeros(SHAPE, dtype=bool), np.zeros(SHAPE[1:], dtype=bool)
    empty = {
        "lumen_l": nothing3,
        "lumen_u": nothing3,
        "artery": nothing3,
        "artery_2d": nothing2,
        "p_lumen": nothing2,
        "p_large": nothing2,
        "p_capillary": nothing2,
    }
    empty_scores = dict.fromkeys(
        [f"{s}.{r}" for s in ("L", "U") for r in ("all", "wide", "capillary")]
        + [f"{s}.{r}.recall" for s in ("L", "U") for r in ("all", "wide", "capillary")]
        + ["P.lumen", "P.large", "P.capillary"],
        0.0,
    )
    empty_scores.update(
        {
            # Everything is called vein: 824 called, 414 right; no artery found.
            "K3": 0.5 * (0.0 + 2 * 414 / (824 + 414)),
            "K3.without_largest": 0.5 * (0.0 + 2 * 14 / (24 + 14)),
            "K2": 0.5 * (0.0 + 2 * 210 / (416 + 210)),
            "K2.without_largest": 0.5 * (0.0 + 2 * 14 / (24 + 14)),
            "Kv": 0.5,
            "e.L": 0.0,
            "e.U": 0.0,
            "U.25_up": 0.0,
            "U.15_25": NAN,
        }
    )

    extra = of_class.copy()
    extra[12, 37, 10] = True  # 2 voxels from C2, far from wide: the capillary row
    extra[15, 38, 38] = True  # far from everything: both rows
    extra[8, 7, 32] = True  # 2 voxels from A2 and 2 from C4: both rows
    extra[5, 8, 10] = True  # 2 voxels from A1, 1 from C1: the capillary row; inside the mask
    false_marks = {"lumen_l": extra, "lumen_u": extra}
    false_scores = {
        "L.all": 2 * 885 / (889 + 885),
        "L.all.recall": 1.0,
        "L.wide": 2 * 824 / (2 * 824 + 2),
        "L.wide.recall": 1.0,
        "L.capillary": 2 * 61 / (2 * 61 + 4),
        "L.capillary.recall": 1.0,
        "U.all": 2 * 44 / (45 + 44),
        "U.all.recall": 1.0,
        "U.wide": 1.0,
        "U.wide.recall": 1.0,
        "U.capillary": 2 * 40 / (2 * 40 + 1),
        "U.capillary.recall": 1.0,
        # one of the four false marks lies in the tail (and in the mask), three in neither
        "e.L": 1 / 2356 - 3 / 22355,
        "e.U": 1 / 2356,
        "U.25_up": 2 * 44 / (45 + 44),
        "U.15_25": NAN,
        "U.10_15": NAN,
    }

    thin = capillaries_only()
    line = thin["klass"] > 0
    with_one_more = line.copy()
    with_one_more[5, 30, 30] = True
    absent = {
        "lumen_l": with_one_more,
        "lumen_u": with_one_more,
        "artery": nothing3,
        "artery_2d": nothing2,
        "p_lumen": thin["label_lumen"],
        "p_large": nothing2,
        "p_capillary": thin["label_capillary"],
    }
    absent_scores = {
        # 10 voxels of P, all hit, and one false mark far away, which both rows get.
        "L.all": 2 * 10 / (11 + 10),
        "L.all.recall": 1.0,
        "L.wide": 0.0,
        "L.wide.recall": NAN,
        "L.capillary": 2 * 10 / (2 * 10 + 1),
        "L.capillary.recall": 1.0,
        # Nothing is thick, so the mask is empty and U says nothing.
        "U.all": NAN,
        "U.all.recall": NAN,
        "U.wide": NAN,
        "U.wide.recall": NAN,
        "U.capillary": NAN,
        "U.capillary.recall": NAN,
        "K3": NAN,
        "K3.without_largest": NAN,
        "K2": NAN,
        "K2.without_largest": NAN,
        "Kv": NAN,
        "runs.artery": 0,
        "runs.vein": 0,
        "largest_run_share.artery": NAN,
        "largest_run_share.vein": NAN,
        "P.lumen": 1.0,
        "P.large": NAN,
        "P.capillary": 1.0,
        # no voxel has a tail, and nothing is thick: e and the bands say nothing
        "e.L": NAN,
        "e.U": NAN,
        "U.25_up": NAN,
        "U.15_25": NAN,
        "U.10_15": NAN,
    }
    return [
        {
            "name": "a perfect answer",
            "truth": truth,
            "answer": perfect,
            "expected": {**one, **runs},
        },
        {
            "name": "an answer shifted by one sample",
            "truth": truth,
            "answer": shifted,
            "expected": {**shifted_scores, **runs},
            "tolerant_l": 2 * 885 / (885 + 889),
        },
        {
            "name": "an empty answer",
            "truth": truth,
            "answer": empty,
            "expected": {**empty_scores, **runs},
        },
        {
            "name": "four false marks",
            "truth": truth,
            "answer": false_marks,
            "expected": false_scores,
        },
        {
            "name": "classes that are absent",
            "truth": thin,
            "answer": absent,
            "expected": absent_scores,
        },
    ]


def same(a: float, b: float) -> bool:
    if math.isnan(a) or math.isnan(b):
        return math.isnan(a) and math.isnan(b)
    return abs(a - b) <= TOLERANCE


def run(verbose: bool = True) -> list[str]:
    """Score every planted case twice and hold both against the numbers known by
    construction. Returns what failed; an empty list is a pass."""
    failures: list[str] = []
    for case in cases():
        truth = case["truth"]
        first = scores.score_volume(case["answer"], truth, truth["tail"])
        again = scores_second.derive(
            truth["klass"], truth["calibre_um"], truth["both"], truth["shown"]
        )
        for name in ("under", "k", "label_lumen", "label_large", "label_capillary"):
            if not np.array_equal(again[name], truth[name]):
                failures.append(
                    f"{case['name']}: the second scorer's {name} is not the planted one"
                )
        if not np.array_equal(
            scores.one_kind(scores.k2_of(truth["k"])),
            np.where(truth["k2"] == 3, 0, truth["k2"]),
        ):
            failures.append(f"{case['name']}: k2 from k is not the planted one")
        if not np.array_equal(
            again["widest"], scores.widest_above(truth["klass"], truth["calibre_um"])
        ):
            failures.append(
                f"{case['name']}: the two scorers differ in the widest vessel above"
            )
        second = scores_second.score(case["answer"], again, truth["tail"])
        for name, expected in case["expected"].items():
            for scorer, found in (("scores.py", first), ("scores_second.py", second)):
                if name not in found:
                    failures.append(f"{case['name']}: {scorer} gives no {name}")
                elif not same(float(found[name]), float(expected)):
                    failures.append(
                        f"{case['name']}: {name} is {found[name]!r} by {scorer}, {expected!r} by hand"
                    )
        for name in scores.READ_BY_A_TEST:
            if (
                name in first
                and name in second
                and not same(float(first[name]), float(second[name]))
            ):
                failures.append(f"{case['name']}: the two scorers differ in {name}")
        if "tolerant_l" in case and not same(first["L.tolerant"], case["tolerant_l"]):
            failures.append(f"{case['name']}: L with a tolerance is {first['L.tolerant']!r}")
        if verbose:
            print(f"{case['name']}: {len(case['expected'])} numbers held against two scorers")
    return failures


def main() -> int:
    failures = run()
    for failure in failures:
        print("FAILED", failure)
    print(
        "self-test passed" if not failures else f"self-test FAILED in {len(failures)} places"
    )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
