"""Which kept vessels of a node table end sooner: a trial of the rule.

trimmed(x, y, parent, radius, vtype, kept, ...) gives the rows that stay kept.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.spatial import cKDTree


def _dense(x, y, parent, rows, step=0.010):
    """Points along the segments of rows, and the row of each."""
    up = parent[rows]
    ok = up >= 0
    rows, up = rows[ok], up[ok]
    long = np.hypot(x[rows] - x[up], y[rows] - y[up])
    n = np.maximum(1, np.ceil(long / step)).astype(int)
    of = np.repeat(rows, n)
    first = np.cumsum(n) - n
    t = (np.arange(len(of)) - np.repeat(first, n)) / np.repeat(n, n)
    return np.column_stack([x[of] + t * (x[parent[of]] - x[of]), y[of] + t * (y[parent[of]] - y[of])]), of


def _heading(points, s, at, half):
    """The direction of a course at a distance from its tip, over so much to either side; the
    course goes from the tip upward and the direction is the one towards the tip."""
    a = np.array([np.interp(at - half, s, points[:, k]) for k in (0, 1)])
    b = np.array([np.interp(at + half, s, points[:, k]) for k in (0, 1)])
    return math.atan2(*(a - b)[::-1])


def trimmed(x, y, parent, radius, vtype, kept, apart=0.12, turn=65.0, twin=0.13, most=0.55, within=3.2, stump=0.25, counts=None):
    kept = kept.copy()
    counts = {} if counts is None else counts
    here = np.hypot(x, y) < within
    for turn_number in range(8):
        rows = np.flatnonzero(kept & (parent >= 0) & here)
        children = np.bincount(parent[np.flatnonzero(kept & (parent >= 0))], minlength=len(x))
        points, of = _dense(x, y, parent, rows)
        kind = vtype[of]
        trees = {v: cKDTree(points[kind == v]) for v in (1, 2)}
        owner = {v: of[kind == v] for v in (1, 2)}
        tips = rows[children[rows] == 0]
        goes = []
        for t in tips[np.argsort(radius[tips], kind="stable")].tolist():
            # the way up from the tip: to the fork, and on beyond it for the direction
            way, s, forked = [t], [0.0], None
            i = t
            while s[-1] < 1.6 and parent[i] >= 0:
                j = int(parent[i])
                s.append(s[-1] + math.hypot(x[i] - x[j], y[i] - y[j]))
                way.append(j)
                if children[j] > 1 and forked is None:
                    forked = len(way) - 1  # the place in the way of the fork at which this end begins
                i = j
            way, s = np.array(way), np.array(s)
            end = forked if forked is not None else len(way) - 1
            long = s[end]
            course = np.column_stack([x[way], y[way]])
            v = int(vtype[t])
            cut, why = 0, ""
            # A: an end that runs into a vessel of the other kind
            if apart > 0:
                d, j = trees[3 - v].query(course[:end])
                k = 0
                while k < end and d[k] < apart:
                    k += 1
                if 0 < k and s[min(k, end)] < min(most, long + 1e-9):
                    other = owner[3 - v][j[0]]
                    if radius[t] < radius[other] or (radius[t] == radius[other] and v == 1):
                        cut, why = k, "met"
            # B: an end that turns round
            if turn > 0 and long > 0.12 and s[-1] > 0.45:
                at = np.arange(0.03, min(most, long, s[-1] - 0.42), 0.02)
                off = [abs(math.remainder(_heading(course, s, a, 0.03) - _heading(course, s, a + 0.32, 0.08), 2 * math.pi)) for a in at]
                bad = np.flatnonzero(np.array(off) > math.radians(turn)) if len(at) else np.zeros(0, int)
                if len(bad):
                    k = int(bad[-1])
                    while k + 1 < len(at) and off[k + 1] > math.radians(0.5 * turn):
                        k += 1
                    n = int(np.searchsorted(s, at[k]))
                    if min(n, end) > cut:
                        cut, why = min(n, end), "turned"
            # C: an end that runs beside another vessel of its kind
            if twin > 0 and long > 0.5:
                near = trees[v].query_ball_point(course[:end], twin)
                mine = set(way[: end].tolist())
                # what lies near the fork at which it begins does not count
                fork = course[end]
                beside = np.array([
                    any(o not in mine for o in owner[v][np.array(n, dtype=int)]) if len(n) else False for n in near
                ])
                beside &= np.hypot(*(course[:end] - fork).T) > 0.22
                step = np.diff(s)[:end]
                if (step * beside).sum() > 0.45 * max(long - 0.22, 0.1) and (step * beside).sum() > 0.25:
                    cut, why = end, "beside"
            if cut and long - s[cut] < stump and forked is not None:
                cut = end  # no stump
            if cut:
                goes.append((way[:cut], why))
        if not goes:
            break
        for rows_, why in goes:
            kept[rows_] = False
            counts[why] = counts.get(why, 0) + 1
    return kept
