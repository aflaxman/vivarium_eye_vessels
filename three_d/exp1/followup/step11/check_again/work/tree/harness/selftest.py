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

The rate e of addendum 2 (6.3) is counted sample by sample over the samples with 500
voxels or more of each part. The planted tail has 200 voxels a sample, so on this field e
says nothing (nan), and the counts above stay the numbers of the rate as addendum 1 worded
it (``e_as_addendum_1``). A second field is planted for e (``field_for_the_rate``; its
counts stand in its text). K2 without the largest vessel (addendum 2, 1.5) counts the
pixels of the first form less those under A1 or V1: the 10 of A2 and the 10 of V2. The 4
pixels of V3, which hold both kinds in the first form, are not counted.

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


def field_for_the_rate() -> dict[str, np.ndarray]:
    """A field planted for the rate e of addendum 2, 6.3 (16 x 40 x 40 voxels, 1,600 a
    sample; everything is shown).

        A   artery, 30 um, sample 2, rows 4-33, columns 4-33     900 voxels
        C   capillary, 6 um, sample 9, row 37, column 37           1

    "Under another vessel" are the 900 A-scans of A from sample 3 down. The tail label:

        T1  samples 3-10, rows 4-33, columns 4-33     900 a sample (under A)
        T2  samples 6-10, rows 36-39, every column    160 a sample (outside the mask)
        T3  samples 11-12, rows 4-33, columns 4-23    600 a sample
        T4  sample 13, rows 4-28, columns 4-23        500
        T5  sample 14, the same less one voxel        499

    Away from every vessel (no class voxel within 2 voxels). Samples 3 and 4 of T1 lie 1
    and 2 voxels below A: no voxel of them is away. From sample 5 down A is 3 or more
    away. Within 2 voxels of C lie 33 voxels, C among them: 1 in sample 7, 9 in sample 8,
    13 in sample 9 (the 3 x 3 block and the four voxels 2 away in the plane), 9 in sample
    10, 1 in sample 11. All of them lie in T2 but (9, 35, 37) and (11, 37, 37).

    So the voxels of the first part (tail, away) and of the second (no tail, away), a
    sample:

        sample   5     6     7     8     9     10    11   12    13    14
        first    900   1060  1059  1051  1048  1051  600  600   500   499
        second   700   540   540   540   539   540   999  1000  1100  1101

    Samples 5 to 13 hold 500 or more of each part, sample 14 does not. Inside the mask
    the first part is T1, T3, T4 and T5 alone: 900 in each of the samples 5 to 10. Above
    sample 5 the first part is empty; the second part holds 700, 576, 456, 576 and 700
    voxels in the samples 0 to 4 (beside A lie 244 voxels within 2 in sample 2 and 124
    in each of the samples 1 and 3) and 1,600 in sample 15: 12,207 in all. The first
    part holds 8,368 voxels in all, 7,599 of them inside the mask."""
    klass = np.zeros(SHAPE, dtype=np.uint8)
    calibre = np.zeros(SHAPE, dtype=np.float32)
    klass[2, 4:34, 4:34], calibre[2, 4:34, 4:34] = 1, 30.0
    klass[9, 37, 37], calibre[9, 37, 37] = 3, 6.0
    under = np.zeros(SHAPE, dtype=bool)
    under[3:, 4:34, 4:34] = True
    tail = np.zeros(SHAPE, dtype=bool)
    tail[3:11, 4:34, 4:34] = True
    tail[6:11, 36:40, :] = True
    tail[11:13, 4:34, 4:24] = True
    tail[13:15, 4:29, 4:24] = True
    tail[14, 4, 4] = False
    large = np.zeros(SHAPE[1:], dtype=bool)
    large[4:34, 4:34] = True
    capillary = np.zeros(SHAPE[1:], dtype=bool)
    capillary[37, 37] = True
    return {
        "tail": tail,
        "klass": klass,
        "calibre_um": calibre,
        "both": np.zeros(SHAPE, dtype=bool),
        "shown": np.ones(SHAPE, dtype=bool),
        "under": under,
        "k": np.where(klass == 1, 1, 0).astype(np.uint8),
        "k2": large.astype(np.uint8),
        "label_lumen": large | capillary,
        "label_large": large,
        "label_capillary": capillary,
    }


def marks_for_the_rate(truth: dict[str, np.ndarray]) -> np.ndarray:
    """Marks on the field for the rate e: every class voxel; the 32 voxels within 2
    voxels of C, which belong to neither part (30 of them carry the tail label); 90
    voxels of T1 in sample 5 and 50 of T4 in sample 13 (inside the mask); 40 of T2 in
    sample 6 (outside it); all 499 of T5 in sample 14, a sample that is not read; and 54
    and 100 voxels of the second part in the samples 9 and 12."""
    klass = truth["klass"]
    marks = klass > 0
    for dz in range(-2, 3):
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dz * dz + dy * dy + dx * dx <= 4:
                    marks[9 + dz, 37 + dy, 37 + dx] = True
    marks[5, 4:13, 4:14] = True
    marks[6, 36:40, 0:10] = True
    marks[13, 4:9, 4:14] = True
    marks[14] |= truth["tail"][14]
    marks[9, 0:3, 0:18] = True
    marks[12, 0:4, 0:25] = True
    return marks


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
    # no sample of this field holds 500 voxels with a tail: e says nothing. A perfect
    # answer marks nothing outside the class: both parts of the two older forms are 0
    nothing_outside = dict.fromkeys(
        [f"{form}.{s}" for form in ("e_as_addendum_1", "e_pooled") for s in ("L", "U")], 0.0
    )
    one.update({"e.L": NAN, "e.U": NAN, "U.25_up": 1.0, "U.15_25": NAN, **nothing_outside})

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
        # Without the pixels under A1 and V1: artery pixels 10 (A2), vein 10 (V2); the 4
        # pixels of V3 hold both kinds in the first form and are not counted. Rows 4 to 8
        # hold A2 alone of them: 10 called artery, all right; 10 called vein, all right.
        "K2.without_largest": 0.5 * (2 * 10 / (10 + 10) + 2 * 10 / (10 + 10)),
        # A1 is called artery at exactly half of its voxels: a tie goes to the artery.
        "Kv": 1.0,
        # Labels moved by one column: 190 + 190 + 8 + 8 + 19 pixels still covered.
        "P.lumen": 2 * 415 / (441 + 441),
        "P.large": 2 * 396 / (420 + 420),
        "P.capillary": 2 * 19 / (21 + 21),
        # Of the 469 marks outside the class 224 lie in the tail (200 below A1, 20 below
        # C1, 4 below V3) and 245 in voxels with neither.
        "e_as_addendum_1.L": 224 / 2356 - 245 / 22355,
        # Inside the mask: the same 224, and 220 marks with neither (below V1, A2, V2).
        "e_as_addendum_1.U": 224 / 2356 - 220 / 2540,
        "e.L": NAN,
        "e.U": NAN,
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
            # 10 artery pixels (A2) and 10 vein pixels (V2), all 20 called vein
            "K2.without_largest": 0.5 * (0.0 + 2 * 10 / (20 + 10)),
            "Kv": 0.5,
            "e.L": NAN,
            "e.U": NAN,
            **nothing_outside,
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
        "e_as_addendum_1.L": 1 / 2356 - 3 / 22355,
        "e_as_addendum_1.U": 1 / 2356,
        "e.L": NAN,
        "e.U": NAN,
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
        "e_as_addendum_1.L": NAN,
        "e_as_addendum_1.U": NAN,
        "e_pooled.L": NAN,
        "e_pooled.U": NAN,
        "U.25_up": NAN,
        "U.15_25": NAN,
        "U.10_15": NAN,
    }
    for_e = field_for_the_rate()
    marked = marks_for_the_rate(for_e)
    rate = {
        "lumen_l": marked,
        "lumen_u": marked,
        "artery": for_e["klass"] == 1,
        "artery_2d": for_e["k2"] == 1,
        "p_lumen": for_e["label_lumen"],
        "p_large": for_e["label_large"],
        "p_capillary": for_e["label_capillary"],
    }
    # Samples 5 to 13 are read. The marked share of the first part less that of the
    # second, times the voxels of the first part: sample 5, 900 (90/900 - 0); sample 6,
    # 1,060 (40/1,060 - 0); sample 9, 1,048 (0 - 54/539); sample 12, 600 (0 - 100/1,000);
    # sample 13, 500 (50/500 - 0); 0 in the samples 7, 8, 10 and 11. The voxels of the
    # first part of the nine samples: 7,869.
    rate_scores = {
        "e.L": (90 + 40 - 1048 * 54 / 539 - 60 + 50) / 7869,
        # For U the first part is counted inside the mask: 900 in each of the samples 5 to
        # 10, 600, 600 and 500 below, 7,100 in all; the 40 marks of T2 lie outside it.
        "e.U": (90 - 900 * 54 / 539 - 60 + 50) / 7100,
        # Pooled over the volume: 90 + 40 + 50 + 499 marks in the 8,368 voxels of the first
        # part (inside the mask 90 + 50 + 499 in 7,599), 54 + 100 in the 12,207 of the second.
        "e_pooled.L": 679 / 8368 - 154 / 12207,
        "e_pooled.U": 639 / 7599 - 154 / 12207,
        # As addendum 1 worded it. With tail and no class voxel: 7,200 + 799 + 1,200 + 500
        # + 499 = 10,198, with 679 marks and the 30 beside C. With neither: 25,600 less 901
        # class voxels less 10,198 = 14,501, with 154 marks and the 2 beside C.
        "e_as_addendum_1.L": 709 / 10198 - 156 / 14501,
        # Inside the mask (11,700 voxels, no class voxel): 9,399 with tail, 639 of them
        # marked; 2,301 with neither, none marked.
        "e_as_addendum_1.U": 639 / 9399,
        "K2": 1.0,
        "K3": 1.0,
        "P.lumen": 1.0,
    }
    rate_by_the_harness_alone = {
        "e.L.samples": 9,
        "e.U.samples": 9,
        "e.L.tail_part": (90 + 40 + 50) / 7869,
        "e.L.empty_part": (1048 * 54 / 539 + 60) / 7869,
        "e.U.tail_part": (90 + 50) / 7100,
        "e.U.empty_part": (900 * 54 / 539 + 60) / 7100,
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
        {
            "name": "the rate e, sample by sample",
            "truth": for_e,
            "answer": rate,
            "expected": rate_scores,
            "by_the_harness_alone": rate_by_the_harness_alone,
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
        for name in scores.READ_BY_A_TEST + scores.BESIDE_E:
            if (name in first) != (name in second):
                failures.append(f"{case['name']}: one scorer alone gives {name}")
            elif name in first and not same(float(first[name]), float(second[name])):
                failures.append(f"{case['name']}: the two scorers differ in {name}")
        for name, expected in case.get("by_the_harness_alone", {}).items():
            if name not in first or not same(float(first[name]), float(expected)):
                failures.append(
                    f"{case['name']}: {name} is {first.get(name)!r} by scores.py, "
                    f"{expected!r} by hand"
                )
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
