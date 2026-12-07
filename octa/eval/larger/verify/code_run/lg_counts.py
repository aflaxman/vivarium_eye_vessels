"""E35: the pixels marked, labelled and both AT EVERY THRESHOLD, as numbers. NumPy only: no PyTorch, no harness module.

New in this experiment (design, section 4.10; items 13 and 16 of FOR_THE_FINAL_COMPARISON.md). A record keeps, for each
of the ten validation eyes and of the five trained images, three counts per threshold: the pixels the network marks
(output >= threshold), the pixels the label marks, and the pixels both mark; no picture and no array of outputs.

The thresholds are the union of three grids (103 numbers):
    the harness's grid          0.05, 0.10, ..., 0.95                                  (19; train.THRESHOLDS)
    the wider grid adds         0.002, 0.005, 0.01, 0.02, 0.03, 0.04, 0.96, ..., 0.998  (12; fd_core.EXTRA_THRESHOLDS)
    the fine grid               0.01, 0.02, ..., 0.99                                  (99)

From the counts every reading of a run can be made again without the network:
    dice(marked, labelled, both)        the harness's Dice, 2 |P & L| / (|P| + |L|), 1 where both are empty
    choose(images, grid)                the harness's choice of a threshold on a list of images (train.choose_threshold
                                        for mask labels): the best mean Dice; of those within 0.002 of the best the one
                                        nearest 0.5, the higher on a draw
    best(images, grid)                  the threshold with the best mean Dice ON THESE IMAGES THEMSELVES (for the mark
                                        'other word at each run's best threshold': it takes the threshold rule out)
The cell (fd_core) holds the counts against the harness's own numbers before a record is written; the planted tests
hold choose() and dice() against the harness's functions on made-up outputs.
"""
from __future__ import annotations

import numpy as np

HARNESS_GRID = tuple(round(0.05 * i, 2) for i in range(1, 20))  # must be train.THRESHOLDS; fd_core checks it
EXTRA_THRESHOLDS = (0.002, 0.005, 0.01, 0.02, 0.03, 0.04, 0.96, 0.97, 0.98, 0.99, 0.995, 0.998)  # must be fd_core.EXTRA_THRESHOLDS
FINE_GRID = tuple(round(0.01 * i, 2) for i in range(1, 100))
WIDER_GRID = tuple(sorted(set(HARNESS_GRID) | set(EXTRA_THRESHOLDS)))
ALL_THRESHOLDS = tuple(sorted(set(HARNESS_GRID) | set(EXTRA_THRESHOLDS) | set(FINE_GRID)))
THRESHOLD_TIE = 0.002  # must be train.THRESHOLD_TIE
assert len(HARNESS_GRID) == 19 and len(WIDER_GRID) == 31 and len(FINE_GRID) == 99 and len(ALL_THRESHOLDS) == 103


def count_image(prob: np.ndarray, target: np.ndarray, valid: np.ndarray | None, thresholds: tuple[float, ...] = ALL_THRESHOLDS) -> dict:
    """The counts of one picture: pixels that count, pixels labelled, and per threshold the pixels marked and the pixels both mark."""
    v = np.ones(prob.shape, bool) if valid is None else valid.astype(bool)
    t = target.astype(bool) & v
    marked, both = [], []
    for thr in thresholds:
        pred = (prob >= thr) & v  # as the harness: p >= thr, pixels outside `valid` removed
        marked.append(int(np.count_nonzero(pred)))
        both.append(int(np.count_nonzero(pred & t)))
    return {"pixels": int(np.count_nonzero(v)), "labelled": int(np.count_nonzero(t)), "marked": marked, "both": both}


def count(probs: list, samples: list, thresholds: tuple[float, ...] = ALL_THRESHOLDS) -> dict:
    """The counts of a list of pictures, in their order: {"thresholds": [...], "images": [{"sid", "pixels", "labelled", "marked", "both"}, ...]}."""
    return {"thresholds": [float(t) for t in thresholds],
            "images": [{"sid": s.sid, **count_image(p, s.target, s.valid, thresholds)} for p, s in zip(probs, samples)]}


def dice(marked: int, labelled: int, both: int) -> float:
    """The harness's metrics.dice from three counts (the same arithmetic: a float over an integer)."""
    den = marked + labelled
    return float(2.0 * both / den) if den > 0 else 1.0


def index_of(counts: dict, thr: float) -> int:
    return counts["thresholds"].index(float(thr))


def dice_at(counts: dict, thr: float) -> list[float]:
    """Dice of every picture at one threshold of the kept thresholds."""
    i = index_of(counts, thr)
    return [dice(im["marked"][i], im["labelled"], im["both"][i]) for im in counts["images"]]


def mean_dice_at(counts: dict, thr: float, leave_out: str | None = None) -> float:
    i = index_of(counts, thr)
    vals = [dice(im["marked"][i], im["labelled"], im["both"][i]) for im in counts["images"] if im["sid"] != leave_out]
    return float(np.mean(vals))


def choose(counts: dict, grid: tuple[float, ...] | list[float], tie: float = THRESHOLD_TIE) -> tuple[float, float]:
    """The harness's rule (train.choose_threshold, mask labels) on kept counts: (threshold, mean Dice on these pictures)."""
    scores = [mean_dice_at(counts, thr) for thr in grid]
    top = max(scores)
    near = [(abs(t - 0.5), -t, t, s) for t, s in zip(grid, scores) if s >= top - tie]
    _, _, thr, score = min(near)
    return float(thr), float(score)


def best(counts: dict, grid: tuple[float, ...] | list[float] = ALL_THRESHOLDS) -> tuple[float, float]:
    """The threshold of `grid` with the best mean Dice on these pictures themselves (the lowest such threshold on a draw)."""
    scores = [mean_dice_at(counts, thr) for thr in grid]
    i = int(np.argmax(scores))
    return float(grid[i]), float(scores[i])
