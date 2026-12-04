"""The screen for 'a good scan', the same code for real and rendered pictures (native grid, 8 bit).

line_excess(image): for every row (and column) the level of the background of the line (its 30th
percentile) minus the median of the same level of its eight nearest lines (four on each side). A motion
line lifts the background of a whole line and a blink drops it, by tens of grey levels; a vessel that runs
along a line fills only part of it and hardly moves the 30th percentile. The two outermost lines on every
side are left out (exports darken or brighten them).
"""
from __future__ import annotations

import numpy as np

STRONG_LINE = 50.0  # grey levels: a line whose background stands out by more than this is a strong line (real OCTAGON: visible white lines 65 to 177, pictures without one 12 to 49)


def _excess(level: np.ndarray) -> np.ndarray:
    n = len(level)
    out = np.zeros(n)
    for i in range(n):
        near = [j for j in range(i - 4, i + 5) if j != i and 0 <= j < n]
        out[i] = level[i] - np.median(level[near])
    return out


def line_excess(image: np.ndarray) -> dict:
    a = np.asarray(image, dtype=np.float64)[2:-2, 2:-2]
    rows, cols = _excess(np.percentile(a, 30, axis=1)), _excess(np.percentile(a, 30, axis=0))
    return {
        "row_bright": float(rows.max()), "row_dark": float(rows.min()), "row_at": int(np.argmax(np.abs(rows))) + 2,
        "col_bright": float(cols.max()), "col_dark": float(cols.min()), "col_at": int(np.argmax(np.abs(cols))) + 2,
        "largest": float(max(np.abs(rows).max(), np.abs(cols).max())),
    }


def good_scan(image: np.ndarray) -> bool:
    return line_excess(image)["largest"] <= STRONG_LINE
