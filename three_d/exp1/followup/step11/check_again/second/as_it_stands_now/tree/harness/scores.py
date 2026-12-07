"""The scores of experiment 3D-1 (protocol, 3.6 and 12.7): the harness's own scorer.

A truth is the dict of arrays of the protocol's table 12.4 (``klass``, ``shown``,
``under``, ``k``, ``k2``, ``calibre_um``, the three 2D labels, ``layer``). Marks are
arrays of truth values, (samples, rows, columns), or (rows, columns) for a projected
answer. Addendum 1 added: U in three bands (A.13), the rate e of the reading S3 (A.9)
and the Dice of "every A-scan marked" beside every P (A.10). Addendum 2 rules three
scores otherwise than they were first built: the rate e is counted sample by sample over
the voxels away from every vessel (6.3), with the two earlier forms printed beside; K2
without the largest vessel takes pixels away from the first form and adds none (1.5);
and in the score without a threshold equal answers are one step (1.5).

    rows = false_rows(truth["klass"])          # once a field
    runs = runs_of(truth["k"])                 # once a field
    found = score_volume(answer, truth, tail_label, rows, runs)

A score whose counts are all 0 (a class that is absent and that nothing was marked as) is
``nan``: it says nothing, and a mean over volumes leaves it out. ``scores_second.py``
computes every score that a test of the protocol reads a second time, by other code.
"""

from __future__ import annotations

from typing import Any

import numpy as np
from scipy import ndimage

ALL_26 = np.ones((3, 3, 3), dtype=bool)
LEAST_RUN_OF_KV = 200
THICK_UM = 10.0
# Addendum 1, A.13: the bands of U, by the calibre of the widest thick voxel above.
BANDS_UM = (("10_15", 10.0, 15.0), ("15_25", 15.0, 25.0), ("25_up", 25.0, float("inf")))
# A 26-neighbour lies at most sqrt(3) voxels away, every other voxel 2 or more.
_AMONG_26 = 1.9
NEAR = 2.0
# Addendum 2, 6.3: a sample enters the rate e with this many voxels of each part or more.
LEAST_OF_A_PART = 500


def ratio(over: float, under: float) -> float:
    """``over / under``, or nan where ``under`` is 0."""
    return float(over) / float(under) if under else float("nan")


def false_rows(klass: np.ndarray) -> np.ndarray:
    """The row that a false mark is given to, for every voxel that is no class voxel:
    1 the wide row, 2 the capillary row, 3 both; 0 on class voxels (protocol, 3.6).

    A wide class voxel among the 26 neighbours: the wide row. Else a class voxel within
    2 voxels: the row of the nearer one, both at equal distance. Else both. Distances are
    Euclidean with every side of a voxel counted as 1, to class voxels shown or not."""
    wide, capillary = (klass == 1) | (klass == 2), klass == 3

    def distance(to: np.ndarray) -> np.ndarray:
        if not to.any():
            return np.full(klass.shape, np.inf)
        return ndimage.distance_transform_edt(~to)

    to_wide, to_capillary = distance(wide), distance(capillary)
    rows = np.full(klass.shape, 3, dtype=np.uint8)
    near = np.minimum(to_wide, to_capillary) <= NEAR
    rows[near & (to_wide < to_capillary)] = 1
    rows[near & (to_capillary < to_wide)] = 2
    rows[to_wide < _AMONG_26] = 1
    rows[klass > 0] = 0
    return rows


def _row(hit: int, missed: int, false: int) -> dict[str, float]:
    return {
        "dice": ratio(2 * hit, 2 * hit + false + missed),
        "recall": ratio(hit, hit + missed),
        "hit": int(hit),
        "missed": int(missed),
        "false": int(false),
    }


def lumen_rows(
    marks: np.ndarray,
    truth: dict[str, np.ndarray],
    rows: np.ndarray | None = None,
    inside: np.ndarray | None = None,
) -> dict[str, dict[str, float]]:
    """L of a volume in its three rows (all, wide, capillary), each with its recall and
    its counts; with ``inside`` (the mask of 3.4) every count is taken inside it: U.

    P are the class voxels that the scan could show, I those it could not; the marks in
    I are left out of every count."""
    klass = truth["klass"]
    of_class = klass > 0
    shown = np.asarray(truth["shown"], dtype=bool)
    rows = false_rows(klass) if rows is None else rows
    answer = np.asarray(marks, dtype=bool) & ~(of_class & ~shown)
    positive = of_class & shown
    if inside is not None:
        answer, positive = answer & inside, positive & inside
    hit = answer & positive
    false = answer & ~of_class
    found = {"all": _row(int(hit.sum()), int(positive.sum() - hit.sum()), int(false.sum()))}
    for name, of_row, code in (("wide", klass < 3, 1), ("capillary", klass == 3, 2)):
        hits = int((hit & of_row).sum())
        found[name] = _row(
            hits,
            int((positive & of_row).sum()) - hits,
            int((false & ((rows == code) | (rows == 3))).sum()),
        )
    return found


def widest_above(klass: np.ndarray, calibre: np.ndarray) -> np.ndarray:
    """For every voxel the calibre of the widest thick voxel above it in its A-scan that
    is not of its own run, um; 0 where there is none. It is above 0 exactly inside the
    mask "under another vessel" of the protocol's 3.4."""
    thick = (klass > 0) & (calibre >= THICK_UM)
    of_thick = np.where(thick, calibre, 0.0).astype(np.float32)
    above = np.zeros(klass.shape[1:], dtype=np.float32)
    base = np.zeros(klass.shape[1:], dtype=np.float32)
    widest = np.zeros(klass.shape, dtype=np.float32)
    for sample in range(klass.shape[0]):
        if sample:
            same_run = (
                thick[sample] & thick[sample - 1] & (klass[sample] == klass[sample - 1])
            )
            base = np.where(same_run, base, above)
        widest[sample] = base
        above = np.maximum(above, of_thick[sample])
    return widest


def u_bands(
    marks: np.ndarray, truth: dict[str, np.ndarray], rows: np.ndarray, widest: np.ndarray
) -> dict[str, float]:
    """U a second time in three bands of the calibre of the widest thick voxel above:
    the row "all" of each band, its recall and its number of voxels of P."""
    found: dict[str, float] = {}
    for name, low, high in BANDS_UM:
        row = lumen_rows(marks, truth, rows, (widest >= low) & (widest < high))["all"]
        found[f"U.{name}"] = row["dice"]
        found[f"U.{name}.recall"] = row["recall"]
        found[f"U.{name}.positives"] = row["hit"] + row["missed"]
    return found


def away_from_every_vessel(klass: np.ndarray) -> np.ndarray:
    """The voxels with no class voxel, shown or not, within 2 voxels (addendum 2, 6.3):
    Euclidean, every side of a voxel counted as 1, a distance of 2 or less is near. It
    is the distance of the rule of the rows (protocol, 3.6)."""
    of_class = klass > 0
    if not of_class.any():
        return np.ones(klass.shape, dtype=bool)
    return ndimage.distance_transform_edt(~of_class) > NEAR


def rate_as_addendum_1_worded_it(
    marks: np.ndarray,
    tail_label: np.ndarray,
    truth: dict[str, np.ndarray],
    name: str,
    inside: np.ndarray | None = None,
) -> dict[str, float]:
    """The rate e as addendum 1 worded it (A.9), printed beside and read by no rule: the
    part that is marked of the voxels with tail and no class voxel, less the part that
    is marked of the voxels with neither; with ``inside`` both parts are counted inside
    the mask of 3.4. Its second part holds the rims of the vessels (addendum 2, 6.3)."""
    free = truth["klass"] == 0
    if inside is not None:
        free = free & inside
    marks = np.asarray(marks, dtype=bool)
    with_tail, without = free & tail_label, free & ~tail_label
    tail_part = ratio((marks & with_tail).sum(), with_tail.sum())
    empty_part = ratio((marks & without).sum(), without.sum())
    return {
        f"e_as_addendum_1.{name}": tail_part - empty_part,
        f"e_as_addendum_1.{name}.tail_part": tail_part,
        f"e_as_addendum_1.{name}.empty_part": empty_part,
    }


def tail_rates(
    marks: np.ndarray,
    tail_label: np.ndarray,
    truth: dict[str, np.ndarray],
    name: str,
    inside: np.ndarray | None = None,
    away: np.ndarray | None = None,
) -> dict[str, float]:
    """The rate e of the reading S3 (addendum 2, 6.3, which replaces addendum 1, A.9).

    The first part of a volume is its voxels with the tail label that are away from
    every vessel, the second part its voxels without the tail label that are away from
    every vessel. With ``inside`` (the mask of 3.4, for the U marks) the first part is
    counted inside the mask and the second in the whole volume. Both parts are counted
    sample by sample: e is the mean, over the samples that hold 500 voxels or more of
    each part, weighted by the voxels of the first part in the sample, of the marked
    share of the first part less the marked share of the second part in that sample. A
    volume without such a sample has no e (nan).

    Beside it, read by no rule: the two weighted shares whose difference e is, the
    number of samples read, e with both parts pooled over the volume (``e_pooled``) and
    e as addendum 1 worded it (``e_as_addendum_1``)."""
    marks = np.asarray(marks, dtype=bool)
    tail_label = np.asarray(tail_label, dtype=bool)
    away = away_from_every_vessel(truth["klass"]) if away is None else away
    first, second = away & tail_label, away & ~tail_label
    if inside is not None:
        first = first & inside
    by_sample = (1, 2)
    of_first = first.sum(axis=by_sample).astype(np.float64)
    of_second = second.sum(axis=by_sample).astype(np.float64)
    marked_first = (marks & first).sum(axis=by_sample).astype(np.float64)
    marked_second = (marks & second).sum(axis=by_sample).astype(np.float64)
    read = (of_first >= LEAST_OF_A_PART) & (of_second >= LEAST_OF_A_PART)
    found = {f"e.{name}.samples": int(read.sum())}
    if read.any():
        weight = of_first[read] / of_first[read].sum()
        tail_part = float((weight * marked_first[read] / of_first[read]).sum())
        empty_part = float((weight * marked_second[read] / of_second[read]).sum())
    else:
        tail_part = empty_part = float("nan")
    found.update(
        {
            f"e.{name}": tail_part - empty_part,
            f"e.{name}.tail_part": tail_part,
            f"e.{name}.empty_part": empty_part,
            f"e_pooled.{name}": ratio(marked_first.sum(), of_first.sum())
            - ratio(marked_second.sum(), of_second.sum()),
        }
    )
    found.update(rate_as_addendum_1_worded_it(marks, tail_label, truth, name, inside))
    return found


def tolerant_l(marks: np.ndarray, truth: dict[str, np.ndarray]) -> float:
    """L with a tolerance of one voxel: a mark counts when a voxel of P lies in it or
    among its 26 neighbours, a voxel of P as found likewise."""
    of_class = truth["klass"] > 0
    shown = np.asarray(truth["shown"], dtype=bool)
    answer = np.asarray(marks, dtype=bool) & ~(of_class & ~shown)
    positive = of_class & shown
    precision = ratio(
        (answer & ndimage.binary_dilation(positive, structure=ALL_26)).sum(), answer.sum()
    )
    recall = ratio(
        (positive & ndimage.binary_dilation(answer, structure=ALL_26)).sum(), positive.sum()
    )
    if np.isnan(precision) or np.isnan(recall):
        return 0.0 if positive.any() or answer.any() else float("nan")
    return ratio(2 * precision * recall, precision + recall) if precision + recall else 0.0


# ----------------------------------------------------------------------------
# K: artery against vein
# ----------------------------------------------------------------------------
def runs_of(k: np.ndarray) -> dict[int, tuple[np.ndarray, np.ndarray]]:
    """The runs of K of a field (protocol, 3.5): for the artery voxels (1) and the vein
    voxels (2) the number of the run of every voxel (0 where there is none; voxels touch
    by 26 neighbours) and the sizes of the runs 1, 2, ..."""
    found = {}
    for kind in (1, 2):
        labels, count = ndimage.label(k == kind, structure=ALL_26)
        found[kind] = (labels, np.bincount(labels.ravel(), minlength=count + 1)[1:])
    return found


def without_largest(
    k: np.ndarray, runs: dict[int, tuple[np.ndarray, np.ndarray]]
) -> np.ndarray:
    """``k`` with the largest run of artery voxels and the largest run of vein voxels
    left out; of runs of one size the one that comes first in the order of the array."""
    kept = k.copy()
    for labels, sizes in runs.values():
        if len(sizes):
            kept[labels == int(np.argmax(sizes)) + 1] = 0
    return kept


def two_dice(called_artery: np.ndarray, kind: np.ndarray) -> float:
    """The mean of the Dice of the artery places and the Dice of the vein places, for a
    forced choice at the places where ``kind`` is 1 or 2."""
    asked = kind > 0
    called = np.asarray(called_artery, dtype=bool)[asked]
    artery = kind[asked] == 1
    of_artery = ratio(2 * (called & artery).sum(), called.sum() + artery.sum())
    of_vein = ratio(2 * (~called & ~artery).sum(), (~called).sum() + (~artery).sum())
    both = [value for value in (of_artery, of_vein) if not np.isnan(value)]
    return float(np.mean(both)) if both else float("nan")


def k2_of(k: np.ndarray) -> np.ndarray:
    """1 where an A-scan holds artery voxels of K only, 2 vein voxels only, 3 both."""
    return ((k == 1).any(axis=0) + 2 * (k == 2).any(axis=0)).astype(np.uint8)


def one_kind(k2: np.ndarray) -> np.ndarray:
    """The pixels that K2 counts: 1 artery, 2 vein, 0 for none or both."""
    return np.where(k2 == 3, 0, k2).astype(np.uint8)


def one_kind_without_largest(
    k: np.ndarray, runs: dict[int, tuple[np.ndarray, np.ndarray]]
) -> np.ndarray:
    """The pixels that K2 counts without the largest vessel (addendum 2, 1.5): those of
    the first form, less every pixel whose A-scan holds a voxel of the largest artery
    run or of the largest vein run of the field. The second form takes pixels away and
    adds none: a pixel that the first form leaves out because it holds both kinds stays
    out, and a pixel under the largest run goes although another vessel of its kind
    lies in its A-scan."""
    of_the_largest = (without_largest(k, runs) != k).any(axis=0)
    return np.where(of_the_largest, 0, one_kind(k2_of(k))).astype(np.uint8)


def run_counts(runs: dict[int, tuple[np.ndarray, np.ndarray]]) -> dict[str, float]:
    """The number of runs of K that Kv reads, and the share of the K voxels of a kind
    that its largest run holds; given beside a 3D and beside a 2D answer."""
    found: dict[str, float] = {}
    for kind, name in ((1, "artery"), (2, "vein")):
        _, sizes = runs[kind]
        found[f"runs.{name}"] = int((sizes >= LEAST_RUN_OF_KV).sum())
        found[f"largest_run_share.{name}"] = ratio(
            sizes.max() if len(sizes) else 0, sizes.sum()
        )
    return found


def k_scores(
    artery: np.ndarray | None,
    artery_2d: np.ndarray,
    truth: dict[str, np.ndarray],
    runs: dict[int, tuple[np.ndarray, np.ndarray]] | None = None,
) -> dict[str, float]:
    """K3 and K2, each with all vessels and without the largest run of each kind, Kv, the
    numbers of runs and the share of the K voxels that the largest run of a kind holds.
    ``artery`` is the forced choice at every voxel, ``artery_2d`` at every pixel. A 2D
    answer has no choice at a voxel (``artery`` is None): it gets K2 in both forms and
    the runs of K beside it, as the second scorer gives them (addendum 2, section 2)."""
    k = truth["k"]
    runs = runs_of(k) if runs is None else runs
    found: dict[str, float] = {
        "K2": two_dice(artery_2d, one_kind(k2_of(k))),
        "K2.without_largest": two_dice(artery_2d, one_kind_without_largest(k, runs)),
    }
    found.update(run_counts(runs))
    if artery is None:
        return found
    found["K3"] = two_dice(artery, k)
    found["K3.without_largest"] = two_dice(artery, without_largest(k, runs))
    right = []
    for kind, name in ((1, "artery"), (2, "vein")):
        labels, sizes = runs[kind]
        of_kind = labels > 0
        votes = np.bincount(
            labels[of_kind],
            weights=np.asarray(artery, dtype=bool)[of_kind],
            minlength=len(sizes) + 1,
        )[1:]
        long = sizes >= LEAST_RUN_OF_KV
        called_artery = 2 * votes >= sizes
        said = called_artery if kind == 1 else ~called_artery
        right.append(ratio(said[long].sum(), long.sum()))
    votes_given = [value for value in right if not np.isnan(value)]
    found["Kv"] = float(np.mean(votes_given)) if votes_given else float("nan")
    return found


def on_top(artery: np.ndarray, truth: dict[str, np.ndarray]) -> dict[str, float]:
    """At the pixels whose A-scan holds K voxels of both kinds: the share at which the
    choice at the uppermost K voxel is that voxel's kind (which vessel is on top)."""
    k = truth["k"]
    both = k2_of(k) == 3
    first = np.argmax(k > 0, axis=0)
    kind = np.take_along_axis(k, first[None], axis=0)[0]
    called = np.take_along_axis(np.asarray(artery, dtype=bool), first[None], axis=0)[0]
    return {
        "on_top.pixels": int(both.sum()),
        "on_top.right": ratio((called == (kind == 1))[both].sum(), both.sum()),
    }


# ----------------------------------------------------------------------------
# P, the tail, and the score without a threshold
# ----------------------------------------------------------------------------
def dice_of(marks: np.ndarray, label: np.ndarray) -> float:
    marks, label = np.asarray(marks, dtype=bool), np.asarray(label, dtype=bool)
    return ratio(2 * (marks & label).sum(), marks.sum() + label.sum())


def p_scores(
    projected: dict[str, np.ndarray], truth: dict[str, np.ndarray]
) -> dict[str, float]:
    """The 2D Dice of the projected answers ``lumen``, ``large`` and ``capillary`` against
    the three 2D labels, and beside every P the Dice of marking every pixel."""
    found = {
        f"P.{name}": dice_of(projected[name], truth[f"label_{name}"])
        for name in ("lumen", "large", "capillary")
    }
    for name in ("lumen", "large", "capillary"):
        label = truth[f"label_{name}"]
        found[f"P.{name}.every_pixel_marked"] = ratio(
            2 * label.sum(), label.size + label.sum()
        )
    return found


def tail_scores(
    tail_marks: np.ndarray | None,
    lumen_marks: np.ndarray,
    tail_label: np.ndarray,
    truth: dict[str, np.ndarray],
    inside: np.ndarray | None = None,
) -> dict[str, float]:
    """The Dice of the tail label, and the share of all lumen marks that lie in voxels
    with tail and no class voxel (the "old share" beside the rate e of S3: addendum 1,
    A.9). With ``inside`` (the mask of 3.4) the share is that of the marks inside it,
    under the name ``marks_in_tail_without_class.U``."""
    of_class = truth["klass"] > 0
    answer = np.asarray(lumen_marks, dtype=bool) & ~(of_class & ~truth["shown"])
    if inside is not None:
        answer = answer & inside
        return {
            "marks_in_tail_without_class.U": ratio(
                (answer & tail_label & ~of_class).sum(), answer.sum()
            )
        }
    found = {
        "marks_in_tail_without_class": ratio(
            (answer & tail_label & ~of_class).sum(), answer.sum()
        )
    }
    if tail_marks is not None:
        found["tail.dice"] = dice_of(tail_marks, tail_label)
    return found


def area_under_precision_recall(answer: np.ndarray, truth: dict[str, np.ndarray]) -> float:
    """The score without a threshold: the mean of the precision at every voxel of P, in
    the order of the answers, over the voxels outside I. Equal answers are one step
    (addendum 2, 1.5): every voxel of P among them has the precision that is reached
    after all of them, so the number does not rest on the order of an array. Computed
    once, by this scorer only."""
    of_class = truth["klass"] > 0
    shown = np.asarray(truth["shown"], dtype=bool)
    outside = ~(of_class & ~shown)
    positive = (of_class & shown)[outside]
    values = np.asarray(answer, dtype=np.float64)[outside]
    order = np.argsort(-values, kind="stable")
    positive, values = positive[order], values[order]
    if not positive.any():
        return float("nan")
    ends_a_step = np.append(values[1:] != values[:-1], True)
    after_the_step = (np.cumsum(positive) / np.arange(1, len(positive) + 1))[ends_a_step]
    step_of = np.concatenate(([0], np.cumsum(ends_a_step)[:-1]))
    return float(after_the_step[step_of][positive].mean())


def flat(rows: dict[str, dict[str, float]], name: str) -> dict[str, float]:
    """The rows of L or U as plain numbers: ``L.all``, ``L.all.recall``, ..."""
    found = {}
    for row, numbers in rows.items():
        found[f"{name}.{row}"] = numbers["dice"]
        found[f"{name}.{row}.recall"] = numbers["recall"]
    return found


def score_volume(
    answer: dict[str, np.ndarray],
    truth: dict[str, np.ndarray],
    tail_label: np.ndarray | None = None,
    rows: np.ndarray | None = None,
    runs: dict[int, tuple[np.ndarray, np.ndarray]] | None = None,
    widest: np.ndarray | None = None,
    away: np.ndarray | None = None,
) -> dict[str, float]:
    """Every score of one volume for one answer. ``answer`` holds what a method gave:
    ``lumen_l`` and ``lumen_u`` (marks at the two thresholds); for K ``artery`` (3D) and
    ``artery_2d``; for P ``p_lumen``, ``p_large``, ``p_capillary``; ``tail``. What is
    missing is not scored (a rule marks lumen only; a 2D network has no voxels).
    ``rows``, ``runs``, ``widest`` and ``away`` (``away_from_every_vessel``) are of the
    field and may be made once for all its volumes."""
    rows = false_rows(truth["klass"]) if rows is None else rows
    found: dict[str, float] = {}
    if (
        tail_label is not None
        and away is None
        and ("lumen_l" in answer or "lumen_u" in answer)
    ):
        away = away_from_every_vessel(truth["klass"])
    if "lumen_l" in answer:
        found.update(flat(lumen_rows(answer["lumen_l"], truth, rows), "L"))
        found["L.tolerant"] = tolerant_l(answer["lumen_l"], truth)
        if tail_label is not None:
            found.update(
                tail_scores(answer.get("tail"), answer["lumen_l"], tail_label, truth)
            )
            found.update(tail_rates(answer["lumen_l"], tail_label, truth, "L", None, away))
    if "lumen_u" in answer:
        found.update(flat(lumen_rows(answer["lumen_u"], truth, rows, truth["under"]), "U"))
        if widest is None:
            widest = widest_above(truth["klass"], truth["calibre_um"])
        found.update(u_bands(answer["lumen_u"], truth, rows, widest))
        if tail_label is not None:
            found.update(
                tail_rates(answer["lumen_u"], tail_label, truth, "U", truth["under"], away)
            )
            found.update(
                tail_scores(None, answer["lumen_u"], tail_label, truth, truth["under"])
            )
    if "artery_2d" in answer:
        runs = runs_of(truth["k"]) if runs is None else runs
        found.update(k_scores(answer.get("artery"), answer["artery_2d"], truth, runs))
        if "artery" in answer:
            found.update(on_top(answer["artery"], truth))
    if "p_lumen" in answer:
        projected = {name: answer[f"p_{name}"] for name in ("lumen", "large", "capillary")}
        found.update(p_scores(projected, truth))
    return found


def mean_of(volumes: list[dict[str, Any]]) -> dict[str, float]:
    """The score of a run: the mean over its volumes of the score of each, name by
    name; a volume in which a score is nan is left out of that score."""
    names = sorted({name for volume in volumes for name in volume})
    found = {}
    for name in names:
        values = [volume[name] for volume in volumes if name in volume]
        values = [value for value in values if not np.isnan(value)]
        found[name] = float(np.mean(values)) if values else float("nan")
    return found


# The scores that a test of the protocol's section 5 reads, and those that addendum 1 asks
# of both scorers (the rate e of S3, U in bands): the second scorer gives each. The rate e
# is the one of addendum 2, 6.3.
READ_BY_A_TEST = (
    tuple(f"{score}.{row}" for score in ("L", "U") for row in ("all", "wide", "capillary"))
    + tuple(
        f"{score}.{row}.recall"
        for score in ("L", "U")
        for row in ("all", "wide", "capillary")
    )
    + ("K3", "K3.without_largest", "K2", "K2.without_largest", "Kv")
    + ("runs.artery", "runs.vein", "largest_run_share.artery", "largest_run_share.vein")
    + ("P.lumen", "P.large", "P.capillary")
    + ("e.L", "e.U")
    + tuple(f"U.{name}" for name, _, _ in BANDS_UM)
    + tuple(f"U.{name}.positives" for name, _, _ in BANDS_UM)
)

# The two earlier forms of the rate e, printed beside it and read by no rule (addendum 2,
# 6.3). Both scorers give them; the freeze counts how far the two lie apart in them and
# calls no difference there a disagreement.
BESIDE_E = tuple(
    f"{form}.{name}" for form in ("e_as_addendum_1", "e_pooled") for name in ("L", "U")
)
