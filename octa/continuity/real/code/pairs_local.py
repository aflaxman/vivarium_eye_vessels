"""Whole stretches that one acquisition shows and the other does not, with the error of registration
taken out.

pairs.compare matches the lines of A with those of B as B lies after registration; a stretch that
B shows 20 um beside its place counts as missing there. Here every stretch of S_A(cut_a) between
two forks or ends that is at least LEAST_UM long is matched again with B moved by up to REACH_PX
pixels in every direction (the best of 25 places, chosen for each stretch by itself):

  missing_whole              share of the length of those stretches in stretches of which less than
                             0.34 is matched as B lies (the number of pairs.compare)
  missing_whole_after_move   the same when each stretch may take its best place: missing in B
                             wherever B is put within 19 um
  displaced                  missing as B lies, found (more than 0.34 matched) after a move
  present_whole(_after_move) more than 0.8 matched
  unmatched(_after_move)     share of the length of those stretches that is not matched
each also for B moved by 150 um (another piece of tissue: `_chance`; only the stretches of A that
the moved B covers are counted there), by the mean brightness of the stretch in A and by its length.

The best of 25 places also finds a stretch that is not there, by chance, in a bed this dense: of
stretches that B does not hold, only the share missing_whole_after_move_chance stays missing. So

  absent = missing_whole_after_move / missing_whole_after_move_chance

estimates the share of the length of the long stretches of A that B does not hold at all (test:
a quarter of the segments taken out of B and B displaced by 22 um).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cont_measures as cm
import pairs

REACH_PX = 2
LEAST_UM = 60.0
BRIGHTNESS_BANDS = ((0.4, 0.5), (0.5, 0.65), (0.65, 9.0))
LENGTH_BANDS_UM = ((60.0, 100.0), (100.0, 200.0), (200.0, 1e9))


def local(a: np.ndarray, b2: np.ndarray, um: float, ring: np.ndarray, cut_a: float = 0.4, cut_b: float = 0.25, reach_px: int = REACH_PX, least_um: float = LEAST_UM) -> dict:
    a, b2 = np.asarray(a, dtype=float), np.asarray(b2, dtype=float)
    wa, wb = cm.white(a), cm.white(b2)
    ca, cb = cm.crests(a, um, ring, wa), cm.crests(b2, um, ring, wb)
    control = int(round(pairs.CONTROL_SHIFT_UM / um))
    inner = ndi.binary_erosion(ring, structure=cm.EIGHT, iterations=2 + reach_px, border_value=0)
    sa = pairs._lines(ca, wa, ring, cut_a) & inner
    sb = pairs._lines(cb, wb, ring, cut_b)
    out: dict = {"cut_a": cut_a, "cut_b": cut_b}
    rows, cols, table = cm.neighbour_table(sa)
    if len(rows) == 0:
        return out
    degree = (table >= 0).sum(axis=1)
    label = cm.stretches_of(table, degree)
    count = int(label.max()) if len(label) else 0
    if count == 0:
        return out
    size = np.bincount(label, minlength=count + 1)[1:].astype(float)
    bright = np.bincount(label, weights=ca["brightness"][rows, cols] / wa, minlength=count + 1)[1:] / np.maximum(size, 1.0)
    long_enough = size * um >= least_um
    if not long_enough.any():
        return out
    tol = pairs.MATCH_UM / um

    def shares(base: tuple[int, int]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Matched share of every stretch as B lies (moved by `base`) and at its best place, and
        whether the moved B covers the stretch (B has lines in its own ring only)."""
        plain, best = None, np.zeros(count)
        cover = ndi.binary_erosion(np.roll(ring, base, axis=(0, 1)), structure=cm.EIGHT, iterations=reach_px + 2, border_value=0)
        covered = np.bincount(label[cover[rows, cols]], minlength=count + 1)[1:] / np.maximum(size, 1.0) >= 0.9
        for dr in range(-reach_px, reach_px + 1):
            for dc in range(-reach_px, reach_px + 1):
                miss = pairs._unmatched(sa, sb, ca["angle"], cb["angle"], tol, shift=(base[0] + dr, base[1] + dc))
                gone = np.bincount(label[miss[rows, cols]], minlength=count + 1)[1:].astype(float)
                share = 1.0 - gone / np.maximum(size, 1.0)
                best = np.maximum(best, share)
                if dr == 0 and dc == 0:
                    plain = share
        return plain, best, covered

    out["stretches"] = int(long_enough.sum())
    out["stretch_length_share_of_set"] = float(size[long_enough].sum() / max(size.sum() + (label == 0).sum(), 1.0))
    bright_all = bright
    for name, base in (("", (0, 0)), ("_chance", (control, control))):
        plain, best, covered = shares(base)
        use = long_enough & covered
        if not use.any():
            continue
        weights, bright = size[use], bright_all[use]
        p, b = plain[use], best[use]
        out[f"missing_whole{name}"] = float(weights[p < 0.34].sum() / weights.sum())
        out[f"missing_whole_after_move{name}"] = float(weights[b < 0.34].sum() / weights.sum())
        out[f"displaced{name}"] = float(weights[(p < 0.34) & (b >= 0.34)].sum() / weights.sum())
        out[f"present_whole{name}"] = float(weights[p > 0.8].sum() / weights.sum())
        out[f"present_whole_after_move{name}"] = float(weights[b > 0.8].sum() / weights.sum())
        out[f"unmatched{name}"] = float((weights * (1.0 - p)).sum() / weights.sum())
        out[f"unmatched_after_move{name}"] = float((weights * (1.0 - b)).sum() / weights.sum())
        for lo, hi in BRIGHTNESS_BANDS:
            pick = (bright >= lo) & (bright < hi)
            if weights[pick].sum() * um >= 300.0:
                out[f"missing_whole_after_move_brightness_{lo:g}_{hi:g}{name}"] = float(weights[pick & (b < 0.34)].sum() / weights[pick].sum())
                out[f"missing_whole_brightness_{lo:g}_{hi:g}{name}"] = float(weights[pick & (p < 0.34)].sum() / weights[pick].sum())
        for lo, hi in LENGTH_BANDS_UM:
            pick = (weights * um >= lo) & (weights * um < hi)
            if weights[pick].sum() * um >= 300.0:
                out[f"missing_whole_after_move_length_{lo:g}_{hi:g}{name}"] = float(weights[pick & (b < 0.34)].sum() / weights[pick].sum())
    weights, bright = size[long_enough], bright_all[long_enough]
    for lo, hi in BRIGHTNESS_BANDS:
        pick = (bright >= lo) & (bright < hi)
        out[f"stretch_length_share_brightness_{lo:g}_{hi:g}"] = float(weights[pick].sum() / weights.sum())
    if out.get("missing_whole_after_move_chance", 0.0) > 0.05:
        out["absent"] = float(out["missing_whole_after_move"] / out["missing_whole_after_move_chance"])
        for lo, hi in BRIGHTNESS_BANDS:
            k, kc = f"missing_whole_after_move_brightness_{lo:g}_{hi:g}", f"missing_whole_after_move_brightness_{lo:g}_{hi:g}_chance"
            if k in out and out.get(kc, 0.0) > 0.05:
                out[f"absent_brightness_{lo:g}_{hi:g}"] = float(out[k] / out[kc])
    return out
