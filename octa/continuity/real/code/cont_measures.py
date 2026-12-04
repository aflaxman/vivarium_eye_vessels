"""How broken and how open the capillary bed of an en face OCTA picture is: measures that do not
hang on one threshold. The same functions are applied to real exports, to renderings and (the mask
measures) to hand tracings. Nothing here knows whether a picture is real. Every function is tested
on synthetic pictures with a known answer in test_cont_measures.py.

A picture is a 2-D array of grey levels (0 to 255); `um` is its pixel size in micrometres; `region`
is the mask of pixels in which the bed is measured. Lengths are in um unless a name ends in _px.

Definitions

white W          the 99th percentile of the grey of the picture (the reference of the rater whose
                 closed-cell number started this work). A "cut c" is the grey level c W.
closed share     of the dark ground (pixels below a cut), the share that lies in closed cells:
                 4-connected dark components that do not touch the frame and whose area is within
                 a window (265 to 66,000 um2: the rater's 12 to 3000 pixels of a tile of 4.69 um).
                 Given as a curve over the cut, with and without a closing of the bright phase by
                 one pixel, on the native grid; and once by the rater's own rule (picture enlarged
                 twice, cut 0.4 W).
crest            centre line of anything line- or dot-like: a pixel of the picture smoothed with a
                 Gaussian of CREST_SIGMA_UM that is a maximum across the line, thinned to one pixel;
                 an end is joined to the nearest crest within 3 pixels if the picture does not dip
                 by more than a fifth on the way (lines merge before they meet). No cut on
                 brightness: noise has crests too.
crest brightness the grey of the picture smoothed with 0.5 pixel, on the crest pixel.
line set S(c)    the crest pixels whose brightness is at least c W: what a tracer that cuts at c
                 would draw. Its length counts 1 per step to a 4-neighbour, sqrt 2 per diagonal
                 step and 1 pixel per connected piece (a lone pixel is one pixel long).
free end         a pixel of S(c) with one neighbour in S(c) (a lone pixel has two free ends).
strand           a crest followed along its course, straight on through junctions and crossings (at a
                 fork the branch that turns it least, and none if that turn is over 55 degrees); a
                 strand runs through dim stretches of a line.
run, gap         along a strand: a stretch whose brightness stays at or above the cut, and a stretch
                 below the cut between two runs of the same strand.
ahead of an end  the nearest pixel of S(c) in a cone of 30 degrees about the direction in which the
                 line arrives at its free end, at least 1.5 pixels and at most 30, 60 or 80 um away;
                 the same search sideways (90 degrees to either side, the end's own piece left out
                 within 5 pixels) is the control that says how often a line lies there by chance.
alignment        in blocks of 300 um (and 150 um): the length of the mean of exp(2 i angle) over the
                 pixels of S(c), every strand with the direction of its long axis in the block;
                 1 = all parallel. "Between" leaves out the pairs of pixels of one strand: how
                 parallel different lines of a block are (about zero without order).
links, spurs,    the stretches of S(c) between its forks, by how they hang in the net: a link has a
islands          fork at both ends, a spur at one, an island at none. Shares of the length of S(c);
                 short links are links under 60 um (cross-links between neighbouring capillaries).
spacing          from a pixel of S(c) along the normal to the line, the distance to the next pixel
                 of S(c), on each side, within 120 um.
beading          along strands of 15 pixels and more that are at least 0.3 W bright on average: the
                 brightness less its running mean over 9 pixels; its SD over the mean (bead CV) and
                 its autocorrelation at lags of 1 to 6 pixels; bead length = the lag at which
                 that falls below 0.2.
floor            the 20th percentile of the lightly smoothed picture in a window of 5 x 5 pixels
                 (the level of the gaps next to each place), its median over the region, over W;
                 grain of the floor: robust SD of (picture - its 3 x 3 median) over the darker half
                 of the region, over W; specks: 8-connected pieces of the bright phase of fewer
                 than 4 pixels, per mm2.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from skimage.morphology import skeletonize

OCTA = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(OCTA / "design" / "judging_instrument" / "measure_code"))
import measures as ms  # noqa: E402  (the measuring judge's tested code: hessian, skeleton length, wide vessels, zone)

CUTS = (0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.7)
MAIN_CUTS = (0.3, 0.4, 0.5)
FRACTIONS = (0.2, 0.3, 0.4, 0.5)
CELL_LEAST_UM2 = 265.0
CELL_MOST_UM2 = 66000.0
CREST_SIGMA_UM = 10.0
CREST_CURVATURE = 0.002  # of W per pixel^2
WELD_REACH_PX = 3.2
WELD_KEEP = 0.8
WELD_LEAST_RATIO = 0.5
TURN_LIMIT_DEG = 55.0
AHEAD_CONE_DEG = 30.0
AHEAD_REACH_UM = (30.0, 60.0, 80.0)
FOUR = ndi.generate_binary_structure(2, 1)
EIGHT = np.ones((3, 3), dtype=bool)


def white(img: np.ndarray, valid: np.ndarray | None = None) -> float:
    return float(np.percentile(img if valid is None else img[valid], 99.0))


# ----------------------------------------------------------------------------- closed cells


def closed_cells(bright: np.ndarray, um: float, least_um2: float = CELL_LEAST_UM2, most_um2: float = CELL_MOST_UM2, detail: bool = False) -> dict:
    """Closed cells of the ground (not bright): share of the ground inside them, their number per mm2,
    median equivalent diameter and (with `detail`) areas and elongations."""
    ground = ~np.asarray(bright, dtype=bool)
    total = int(ground.sum())
    area_mm2 = ground.size * um * um * 1e-6
    out = {"share": 0.0, "per_mm2": 0.0, "median_diameter_um": float("nan"), "ground_share": float(total / ground.size)}
    if total == 0:
        return out
    labels, count = ndi.label(ground, structure=FOUR)
    if count == 0:
        return out
    size = np.bincount(labels.ravel(), minlength=count + 1).astype(float)
    frame = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
    closed = (size * um * um >= least_um2) & (size * um * um <= most_um2)
    closed[frame] = False
    closed[0] = False
    areas = size[closed] * um * um
    out["share"] = float(size[closed].sum() / total)
    out["per_mm2"] = float(closed.sum() / area_mm2)
    if areas.size:
        out["median_diameter_um"] = float(np.median(2.0 * np.sqrt(areas / np.pi)))
        out["median_area_um2"] = float(np.median(areas))
    if detail and areas.size:
        index = np.nonzero(closed)[0]
        longs = []
        objects = ndi.find_objects(labels)
        for k in index[:4000]:
            sl = objects[k - 1]
            rows, cols = np.nonzero(labels[sl] == k)
            if len(rows) < 3:
                continue
            y, x = rows - rows.mean(), cols - cols.mean()
            sxx, syy, sxy = (x * x).mean() + 1 / 12, (y * y).mean() + 1 / 12, (x * y).mean()
            common = np.hypot((sxx - syy) / 2, sxy)
            longs.append(np.sqrt(((sxx + syy) / 2 + common) / max((sxx + syy) / 2 - common, 1e-9)))
        out["areas_um2"] = areas
        if longs:
            out["median_elongation"] = float(np.median(longs))
            out["share_elongation_over_2"] = float(np.mean(np.array(longs) > 2.0))
    return out


def upsample2(img: np.ndarray) -> np.ndarray:
    """The picture enlarged twice as a viewer enlarges it (bicubic, Pillow), clipped to 0..255."""
    from PIL import Image

    h, w = img.shape
    big = Image.fromarray(img.astype(np.float32), mode="F").resize((2 * w, 2 * h), Image.BICUBIC)
    return np.clip(np.asarray(big, dtype=np.float32), 0.0, 255.0)


def closed_share_curves(img: np.ndarray, um: float, w: float | None = None, region: np.ndarray | None = None) -> dict:
    """The closed share against the cut (native grid; no closing, closing of the bright phase by one and
    by two pixels; picture smoothed with one pixel first), by the rater's rule, and at fixed shares
    of bright pixels (the cut that makes a share f of `region`, or of the picture, bright)."""
    img = np.asarray(img, dtype=float)
    w = white(img) if w is None else w
    out: dict = {"W": w, "cuts": list(CUTS)}
    smooth = ndi.gaussian_filter(img, 1.0)
    plain, close1, close2, smoothed, bright_share, cells_per_mm2, diameter = [], [], [], [], [], [], []
    disc2 = ndi.iterate_structure(FOUR, 2)
    for c in CUTS:
        bright = img >= c * w
        m = closed_cells(bright, um)
        plain.append(m["share"])
        cells_per_mm2.append(m["per_mm2"])
        diameter.append(m["median_diameter_um"])
        bright_share.append(float(bright.mean() if region is None else bright[region].mean()))
        close1.append(closed_cells(ndi.binary_closing(bright, structure=EIGHT), um)["share"])
        close2.append(closed_cells(ndi.binary_closing(bright, structure=disc2), um)["share"])
        smoothed.append(closed_cells(smooth >= c * w, um)["share"])
    out.update({"closed": plain, "closed_close1": close1, "closed_close2": close2, "closed_smooth1": smoothed, "bright_share": bright_share, "cells_per_mm2": cells_per_mm2, "cell_diameter_um": diameter})
    # the rater's own rule: enlarged twice, cut 0.4 of the 99th percentile of the enlarged tile
    big = upsample2(img)
    wb = white(big)
    rater = closed_cells(big >= 0.4 * wb, um / 2.0)
    out["rater_rule"] = rater["share"]
    out["rater_rule_cells_per_mm2"] = rater["per_mm2"]
    out["rater_rule_diameter_um"] = rater["median_diameter_um"]
    out["rater_rule_close1"] = closed_cells(ndi.binary_closing(big >= 0.4 * wb, structure=EIGHT), um / 2.0)["share"]
    # fixed share of bright pixels
    pool = img if region is None else img[region]
    at_fraction, at_fraction_close1 = [], []
    for f in FRACTIONS:
        level = float(np.quantile(pool, 1.0 - f))
        bright = img > level
        at_fraction.append(closed_cells(bright, um)["share"])
        at_fraction_close1.append(closed_cells(ndi.binary_closing(bright, structure=EIGHT), um)["share"])
    out.update({"fractions": list(FRACTIONS), "closed_at_fraction": at_fraction, "closed_at_fraction_close1": at_fraction_close1})
    # summaries of the curve
    out["closed_max"] = float(np.max(plain))
    out["closed_mean_over_cuts"] = float(np.mean([p for c, p in zip(CUTS, plain) if 0.25 <= c <= 0.6]))
    out["cut_of_half_closed"] = crossing_down(np.array(CUTS), np.array(plain), 0.5)
    return out


def crossing_down(x: np.ndarray, y: np.ndarray, level: float) -> float:
    """The largest x at which y (given on rising x) is still at or above `level`, interpolated;
    NaN if y never reaches the level."""
    above = np.nonzero(y >= level)[0]
    if above.size == 0:
        return float("nan")
    i = int(above[-1])
    if i == len(x) - 1:
        return float(x[i])
    f = (y[i] - level) / max(y[i] - y[i + 1], 1e-12)
    return float(x[i] + f * (x[i + 1] - x[i]))


# ----------------------------------------------------------------------------- crests


def neighbour_table(mask: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Pixels of a one-pixel-wide set and, for each, its up to eight joined pixels (-1 for none):
    neighbours along rows and columns, and diagonal neighbours that no pixel joins round the corner
    (the rule of the judge's trace_paths). Returns rows, cols, table (n, 8); columns 0-3 are steps of
    length 1, columns 4-7 of length sqrt 2."""
    s = np.pad(np.asarray(mask, dtype=bool), 1)
    rows, cols = np.nonzero(s)
    n = len(rows)
    index = np.full(s.shape, -1, dtype=np.int64)
    index[rows, cols] = np.arange(n)
    table = np.full((n, 8), -1, dtype=np.int64)
    for k, (dr, dc) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):
        table[:, k] = index[rows + dr, cols + dc]
    for k, (dr, dc) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        round_the_corner = s[rows + dr, cols] | s[rows, cols + dc]
        table[:, 4 + k] = np.where(round_the_corner, -1, index[rows + dr, cols + dc])
    return rows - 1, cols - 1, table


def stretches_of(table: np.ndarray, degree: np.ndarray) -> np.ndarray:
    """Number (from 1) of the stretch of every pixel of a set: the pixels between forks that hang
    together by the joins of the neighbour table; 0 for fork pixels (three or more joins)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    n = len(table)
    plain = degree <= 2
    src = np.repeat(np.arange(n), 8)
    dst = table.ravel()
    ok = dst >= 0
    ok[ok] &= plain[src[ok]] & plain[dst[ok]]
    graph = coo_matrix((np.ones(int(ok.sum()), dtype=np.int8), (src[ok], dst[ok])), shape=(n, n))
    _, labels = connected_components(graph, directed=False)
    labels = labels + 1
    labels[~plain] = 0
    return labels


def set_length_px(table: np.ndarray, keep: np.ndarray | None = None) -> float:
    """Length of a pixel set from its neighbour table: every joined pair once (1 or sqrt 2). `keep`
    restricts the set to some of its pixels."""
    t = table if keep is None else np.where((table >= 0) & keep[np.clip(table, 0, None)], table, -1)[keep]
    straight = (t[:, :4] >= 0).sum()
    diagonal = (t[:, 4:] >= 0).sum()
    return float(0.5 * straight + 0.5 * np.sqrt(2.0) * diagonal)


def _hessian(img: np.ndarray, sigma: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    return ndi.gaussian_filter(img, sigma, order=(2, 0)), ndi.gaussian_filter(img, sigma, order=(1, 1)), ndi.gaussian_filter(img, sigma, order=(0, 2))


def _across(hrr: np.ndarray, hrc: np.ndarray, hcc: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Eigenvalues (low, high) of a Hessian field and the unit vector (row, col) of the low one: the
    direction across a bright line."""
    half = 0.5 * (hcc + hrr)
    root = np.sqrt((0.5 * (hcc - hrr)) ** 2 + hrc**2)
    theta = 0.5 * np.arctan2(2.0 * hrc, hcc - hrr)
    return half - root, half + root, np.cos(theta), -np.sin(theta)


def crests(img: np.ndarray, um: float, region: np.ndarray | None = None, w: float | None = None, welded: bool = True) -> dict:
    """Crest pixels (see top), their brightness and the angle of the line through them (radians,
    0 = along a row, measured from +column towards +row).

    A crest pixel is a maximum of the picture smoothed with CREST_SIGMA_UM across the line, with a
    curvature across of at least CREST_CURVATURE W per pixel^2 (far below the curvature of any line
    that a cut of 0.2 W keeps; it only keeps flat ground from counting). The direction across is
    that of the lowest curvature of the picture smoothed with twice that scale where it shows a line
    there (curvature across at least twice the curvature along), else that of the picture smoothed
    with CREST_SIGMA_UM: a bright bead on a line then gives no crest across the line. Ends that are
    no ends are joined (`weld`)."""
    img = np.asarray(img, dtype=float)
    w = white(img) if w is None else w
    sigma = CREST_SIGMA_UM / um
    hrr, hrc, hcc = _hessian(img, sigma)
    low1, high1, ar1, ac1 = _across(hrr, hrc, hcc)
    low2, high2, ar2, ac2 = _across(*_hessian(img, 2.0 * sigma))
    sure = (low2 < 0.0) & (np.abs(high2) < 0.5 * np.abs(low2))
    ar, ac = np.where(sure, ar2, ar1), np.where(sure, ac2, ac1)
    bend = hrr * ar * ar + 2.0 * hrc * ar * ac + hcc * ac * ac  # second derivative across
    smooth = ndi.gaussian_filter(img, sigma)
    rr, cc = np.indices(img.shape, dtype=float)
    ahead = ndi.map_coordinates(smooth, [rr + ar, cc + ac], order=1, mode="nearest")
    behind = ndi.map_coordinates(smooth, [rr - ar, cc - ac], order=1, mode="nearest")
    crest = (bend < -CREST_CURVATURE * w) & (smooth >= ahead) & (smooth >= behind)
    if region is not None:
        crest &= region
    crest = skeletonize(crest)
    bright = ndi.gaussian_filter(img, 0.5)
    angle = np.arctan2(ac, -ar)  # along the line: the normal turned by 90 degrees
    if welded:
        crest = weld(crest, bright, angle)
        if region is not None:
            crest &= region
    return {"crest": crest, "brightness": bright, "angle": angle, "across_r": ar, "across_c": ac, "curvature": -bend}


def weld(mask: np.ndarray, bright: np.ndarray, angle: np.ndarray, reach_px: float = WELD_REACH_PX, keep: float = WELD_KEEP) -> np.ndarray:
    """Joins of a crest set where a line only seems to end: a free end is joined by a straight line to
    the nearest other crest pixel within `reach_px` (not behind the end) if the picture does not dip
    on the way: its brightness along the join stays at or above `keep` times the dimmer of the two
    pixels, and the end is at least half as bright as the pixel it is joined to (a crest of the floor
    that ends beside a line is no branch of it). Crests stop two or three pixels short of a junction or of a crossing at a sharp angle,
    where two lines merge into one blob; without the joins every such place would count as two ends."""
    rows, cols, table = neighbour_table(mask)
    n = len(rows)
    if n == 0:
        return mask
    degree = (table >= 0).sum(axis=1)
    ends = np.nonzero(degree <= 1)[0]
    if len(ends) == 0:
        return mask
    pos = np.stack([rows, cols], axis=1).astype(float)
    # outward direction of each end (zero for a lone pixel: any direction is allowed)
    has = degree[ends] == 1
    back = np.where(has, table[ends].max(axis=1), ends)
    prev, cur = ends.copy(), back.copy()
    for _ in range(2):
        t = table[cur]
        onward = (t >= 0) & (t != prev[:, None]) & (t != cur[:, None])
        single = (onward.sum(axis=1) == 1) & has
        nxt = np.where(onward, t, -1).max(axis=1)
        prev = np.where(single, cur, prev)
        cur = np.where(single, nxt, cur)
    d = pos[ends] - pos[cur]
    norm = np.hypot(d[:, 0], d[:, 1])
    d = d / np.maximum(norm, 1e-9)[:, None]
    pairs = cKDTree(pos[ends]).sparse_distance_matrix(cKDTree(pos), reach_px + 1e-6, output_type="coo_matrix")
    i, j, dist = pairs.row, pairs.col, pairs.data
    ok = dist >= 1.5
    i, j, dist = i[ok], j[ok], dist[ok]
    delta = pos[j] - pos[ends[i]]
    forward = (delta * d[i]).sum(axis=1) / dist
    ok = (forward >= -0.2) | (norm[i] == 0)
    i, j, dist, delta = i[ok], j[ok], dist[ok], delta[ok]
    if len(i) == 0:
        return mask
    b_end, b_other = bright[rows[ends[i]], cols[ends[i]]], bright[rows[j], cols[j]]
    lowest = np.full(len(i), np.inf)
    for t in (0.25, 0.5, 0.75):
        along = ndi.map_coordinates(bright, [rows[ends[i]] + t * delta[:, 0], cols[ends[i]] + t * delta[:, 1]], order=1, mode="nearest")
        lowest = np.minimum(lowest, along)
    ok = (lowest >= keep * np.minimum(b_end, b_other)) & (b_end >= WELD_LEAST_RATIO * b_other)
    i, j, dist, delta = i[ok], j[ok], dist[ok], delta[ok]
    if len(i) == 0:
        return mask
    order = np.lexsort((dist, i))  # for every end its nearest join
    first = np.r_[True, i[order][1:] != i[order][:-1]]
    pick = order[first]
    out = mask.copy()
    for t in np.linspace(0.0, 1.0, 9):
        r = np.rint(rows[ends[i[pick]]] + t * delta[pick, 0]).astype(int)
        q = np.rint(cols[ends[i[pick]]] + t * delta[pick, 1]).astype(int)
        out[r, q] = True
    return skeletonize(out)


def strands(mask: np.ndarray, brightness: np.ndarray | None = None, turn_limit_deg: float = TURN_LIMIT_DEG) -> list[np.ndarray]:
    """The pixels of a one-pixel-wide set as strands: ordered (n, 2) arrays of (row, col). A strand
    starts at the brightest pixel that is in no strand yet and is followed both ways. Along a plain
    stretch it follows the crest wherever that goes. Near a fork it looks three steps ahead along
    every way open to it and takes the way that turns it least, the turn being the angle between its
    course over the last four pixels and the straight line to the pixel three steps on; if that is
    more than the limit the strand ends there (a T). A pixel within two steps of a fork may be
    passed by every strand that arrives, so a line that crosses or joins another is not cut by it;
    every other pixel is in one strand."""
    rows, cols, table = neighbour_table(mask)
    n = len(rows)
    if n == 0:
        return []
    joined = [row[row >= 0].tolist() for row in table]
    degree = np.array([len(j) for j in joined])
    fork = degree >= 3
    zone = fork.copy()
    for _ in range(2):  # pixels within two steps of a fork
        grown = zone.copy()
        for q in np.nonzero(zone)[0].tolist():
            grown[joined[q]] = True
        zone = grown
    visited = np.zeros(n, dtype=bool)  # plain pixels that a strand holds
    used = np.zeros(n, dtype=bool)  # any pixel that a strand has passed
    limit = np.cos(np.radians(turn_limit_deg))
    pos = np.stack([rows, cols], axis=1).astype(float)
    order = np.arange(n) if brightness is None else np.argsort(-brightness[rows, cols], kind="stable")

    def open_ways(cur: int, own: set, seen: tuple) -> list[int]:
        return [q for q in joined[cur] if q not in own and q not in seen and (zone[q] or not visited[q])]

    def best_way(here: int, own: set, ref: np.ndarray) -> tuple[int, float]:
        """First step of the way (up to three steps long) that turns the strand least, and the cosine
        of that turn; ways that go on for three steps are preferred to ways that end before."""
        best_first, best_cos, best_depth = -1, -2.0, 0
        ref_norm = max(float(np.hypot(*ref)), 1e-9)
        stack = [(q, q, 1, (here, q)) for q in open_ways(here, own, (here,))]
        while stack:
            cur, first, depth, seen = stack.pop()
            nexts = open_ways(cur, own, seen) if depth < 3 else []
            if nexts:
                stack.extend((q, first, depth + 1, seen + (q,)) for q in nexts)
                continue
            v = pos[cur] - pos[here]
            cosine = float(v @ ref) / (max(float(np.hypot(*v)), 1e-9) * ref_norm)
            if depth > best_depth or (depth == best_depth and cosine > best_cos):
                best_first, best_cos, best_depth = first, cosine, depth
        return best_first, best_cos

    def walk(start: int, heading: np.ndarray | None, own: set) -> list[int]:
        path = [start]
        here = start
        while True:
            options = open_ways(here, own, ())
            if not options:
                break
            ref = pos[here] - pos[path[max(0, len(path) - 5)]] if len(path) >= 2 else heading
            if ref is None or (len(options) == 1 and not zone[here] and not zone[options[0]]):
                pick = options[0]
            else:
                pick, cosine = best_way(here, own, ref)
                if pick < 0 or cosine < limit:
                    break
            if not zone[pick]:
                visited[pick] = True
            used[pick] = True
            own.add(pick)
            path.append(pick)
            here = pick
        return path

    out = []
    for second_pass in (False, True):  # first the plain pixels, then what is left near forks (short pieces between two forks)
        for start in order.tolist():
            if used[start] or fork[start] or (zone[start] and not second_pass):
                continue
            visited[start] = True
            used[start] = True
            own = {start}
            forward = walk(start, None, own)
            if len(forward) >= 2:
                heading = pos[forward[0]] - pos[forward[min(4, len(forward) - 1)]]
                backward = walk(start, heading, own)
                path = backward[:0:-1] + forward
            else:
                path = forward
            idx = np.asarray(path, dtype=np.int64)
            out.append(np.stack([rows[idx], cols[idx]], axis=1))
    return out


def strand_image(strand_list: list[np.ndarray], shape: tuple[int, int]) -> np.ndarray:
    """Number of the strand of every pixel (0 where none; a shared pixel has the number of its first strand)."""
    out = np.zeros(shape, dtype=np.int64)
    for k in range(len(strand_list) - 1, -1, -1):
        path = strand_list[k]
        out[path[:, 0], path[:, 1]] = k + 1
    return out


def runs_and_gaps(strand_list: list[np.ndarray], brightness: np.ndarray, level: float, um: float) -> dict:
    """Runs at or above `level` and gaps below it between two runs of the same strand (lengths in um;
    a stretch of n pixels is as long as its steps plus one pixel). Also the mean brightness of each gap
    over that of the two runs beside it."""
    run_lengths, gap_lengths, gap_depths = [], [], []
    for path in strand_list:
        b = brightness[path[:, 0], path[:, 1]]
        on = b >= level
        if not on.any():
            continue
        step = np.hypot(*np.diff(path, axis=0).T) if len(path) > 1 else np.zeros(0)
        edges = np.flatnonzero(np.diff(np.r_[False, on, False].astype(np.int8)))
        starts, ends = edges[::2], edges[1::2]  # run k covers pixels starts[k] .. ends[k] - 1
        for s, e in zip(starts, ends):
            run_lengths.append((step[s : e - 1].sum() + 1.0) * um)
        for k in range(len(starts) - 1):
            s, e = ends[k], starts[k + 1]  # gap pixels s .. e - 1
            gap_lengths.append((step[s : e - 1].sum() + 1.0) * um)
            beside = np.r_[b[starts[k] : ends[k]], b[starts[k + 1] : ends[k + 1]]]
            gap_depths.append(float(b[s:e].mean() / max(beside.mean(), 1e-9)))
    return {"runs": np.asarray(run_lengths), "gaps": np.asarray(gap_lengths), "gap_depths": np.asarray(gap_depths)}


def summarise_runs(r: dict, area_mm2: float, um: float) -> dict:
    runs, gaps = r["runs"], r["gaps"]
    out = {"runs_per_mm2": float(len(runs) / area_mm2) if area_mm2 > 0 else float("nan")}
    if len(runs):
        total = runs.sum()
        out.update({
            "run_mean_um": float(runs.mean()), "run_median_um": float(np.median(runs)),
            "run_weighted_um": float((runs * runs).sum() / total),  # the run that holds a random point of the visible line
            "run_share_under_30um": float(runs[runs < 30.0].sum() / total), "run_share_under_60um": float(runs[runs < 60.0].sum() / total),
            "run_share_over_150um": float(runs[runs > 150.0].sum() / total),
        })  # fmt: skip
    out["gaps_per_run"] = float(len(gaps) / max(len(runs), 1))
    if len(gaps):
        out.update({
            "gap_mean_um": float(gaps.mean()), "gap_median_um": float(np.median(gaps)),
            "gap_share_one_pixel": float(np.mean(gaps < 1.5 * um)), "gap_share_under_30um": float(np.mean(gaps < 30.0)),
            "gap_depth_median": float(np.median(r["gap_depths"])),
        })  # fmt: skip
    return out


def beading(strand_list: list[np.ndarray], brightness: np.ndarray, w: float, least_px: int = 15, least_mean: float = 0.3, window_px: int = 9, lags: int = 6) -> dict:
    """How the brightness varies along the lines and over what length: for the strands of at least
    `least_px` pixels whose mean brightness is at least `least_mean` W, the brightness less its
    running mean over `window_px` pixels; its SD over the mean brightness (bead_cv) and its
    autocorrelation at lags of 1 to `lags` pixels (pooled over the strands). White speckle gives
    an autocorrelation near zero from lag 2 on; beads as long as the beam or longer do not.
    bead_length_px: the lag at which the autocorrelation falls below 0.2 (interpolated)."""
    kernel = np.ones(window_px) / window_px
    half = window_px // 2
    cov = np.zeros(lags + 1)
    count = np.zeros(lags + 1)
    total_mean, used, pixels = 0.0, 0, 0
    for path in strand_list:
        if len(path) < least_px:
            continue
        b = brightness[path[:, 0], path[:, 1]]
        if b.mean() < least_mean * w:
            continue
        rest = (b - np.convolve(b, kernel, mode="same"))[half:-half]
        if len(rest) <= lags + 2:
            continue
        for lag in range(lags + 1):
            cov[lag] += float((rest[: len(rest) - lag] * rest[lag:]).sum())
            count[lag] += len(rest) - lag
        total_mean += float(b[half:-half].sum())
        pixels += len(rest)
        used += 1
    out = {"bead_strands": used, "bead_pixels": int(pixels)}
    if used == 0 or cov[0] <= 0:
        return out
    var = cov[0] / count[0]
    r = (cov / np.maximum(count, 1)) / var
    out["bead_cv"] = float(np.sqrt(var) / (total_mean / pixels))
    for lag in range(1, lags + 1):
        out[f"bead_r{lag}"] = float(r[lag])
    below = np.nonzero(r < 0.2)[0]
    if below.size:
        k = int(below[0])
        out["bead_length_px"] = float(k - 1 + (r[k - 1] - 0.2) / max(r[k - 1] - r[k], 1e-12))
    return out


# ----------------------------------------------------------------------------- the line set at a cut


def prune_twigs(mask: np.ndarray) -> np.ndarray:
    """A one-pixel-wide set without its twigs: a free end that lies one or two steps from a junction
    is taken off (with the pixel between). Such twigs are what a bright bead leaves beside a line."""
    rows, cols, table = neighbour_table(mask)
    if len(rows) == 0:
        return mask
    degree = (table >= 0).sum(axis=1)
    ends = np.nonzero(degree == 1)[0]
    if len(ends) == 0:
        return mask
    n1 = table[ends].max(axis=1)
    drop = np.zeros(len(rows), dtype=bool)
    at_junction = degree[n1] >= 3
    drop[ends[at_junction]] = True
    via = np.nonzero(degree[n1] == 2)[0]
    t = table[n1[via]]
    n2 = np.where((t >= 0) & (t != ends[via][:, None]), t, -1).max(axis=1)
    two = degree[n2] >= 3
    drop[ends[via][two]] = True
    drop[n1[via][two]] = True
    out = mask.copy()
    out[rows[drop], cols[drop]] = False
    return out


def line_set(c: dict, level: float, region: np.ndarray | None, um: float, margin_px: int = 2, units: np.ndarray | None = None) -> dict:
    """Measures of S(c) (twigs taken off) inside `region` shrunk by `margin_px` (so that cuts by the
    edge of the region are not counted as ends)."""
    s_all = c["crest"] & (c["brightness"] >= level)
    if region is not None:
        s_all &= region
    return set_measures(prune_twigs(s_all), region, um, margin_px, units)


def set_measures(s_all: np.ndarray, region: np.ndarray | None, um: float, margin_px: int = 2, units: np.ndarray | None = None) -> dict:
    """Measures of any one-pixel-wide set of lines (a line set S(c), the skeleton of a tracing):
    length per area, free ends, pieces, and how the stretches between forks hang in the net."""
    inner = np.ones(s_all.shape, dtype=bool) if region is None else region
    inner = ndi.binary_erosion(inner, structure=EIGHT, iterations=margin_px, border_value=0) if margin_px > 0 else inner
    rows, cols, table = neighbour_table(s_all)
    n = len(rows)
    area_mm2 = float(inner.sum() * um * um * 1e-6)
    out: dict = {"area_mm2": area_mm2, "pixels": int(n)}
    if n == 0 or area_mm2 <= 0:
        out.update({"length_mm_per_mm2": 0.0, "ends_per_mm": float("nan"), "ends_per_mm2": 0.0})
        return out
    inside = inner[rows, cols]
    degree = (table >= 0).sum(axis=1)
    labels, count = ndi.label(s_all, structure=EIGHT)
    piece = labels[rows, cols]
    # length of each piece: its joined pairs plus one pixel
    straight = (table[:, :4] >= 0).sum(axis=1) * 0.5
    diagonal = (table[:, 4:] >= 0).sum(axis=1) * 0.5 * np.sqrt(2.0)
    per_pixel = straight + diagonal
    piece_length = np.bincount(piece, weights=per_pixel, minlength=count + 1)[1:] + 1.0
    piece_inside = np.bincount(piece, weights=inside.astype(float), minlength=count + 1)[1:] > 0
    # length inside the inner region: the pixel's share of its joined pairs, plus one pixel per piece that lies inside
    length_px = float(per_pixel[inside].sum() + piece_inside.sum())
    ends = int(((degree == 1) & inside).sum() + 2 * ((degree == 0) & inside).sum())
    length_mm = length_px * um * 1e-3
    out["length_mm_per_mm2"] = float(length_mm / area_mm2)
    out["ends_per_mm"] = float(ends / length_mm) if length_mm > 0 else float("nan")
    out["ends_per_mm2"] = float(ends / area_mm2)
    out["junction_pixels_per_mm"] = float(((degree >= 3) & inside).sum() / length_mm) if length_mm > 0 else float("nan")
    lengths_um = piece_length[piece_inside] * um
    total = lengths_um.sum()
    if total > 0:
        out["pieces_per_mm2"] = float(len(lengths_um) / area_mm2)
        out["largest_piece_share"] = float(lengths_um.max() / total)
        out["piece_share_under_60um"] = float(lengths_um[lengths_um < 60.0].sum() / total)
        out["piece_share_over_300um"] = float(lengths_um[lengths_um > 300.0].sum() / total)
        out["piece_weighted_um"] = float((lengths_um**2).sum() / total)
    # what share of the length is closed into the net: stretches between two forks (links), stretches with
    # one free end (spurs) and stretches with two (islands)
    stretch = stretches_of(table, degree)
    if (degree >= 3).any():
        fork_mask = np.zeros_like(s_all)
        fork_mask[rows[degree >= 3], cols[degree >= 3]] = True
        cluster_labels, _ = ndi.label(fork_mask, structure=EIGHT)
        cluster = cluster_labels[rows, cols]
        src = np.repeat(np.arange(n), 8)
        dst = table.ravel()
        pair = (dst >= 0) & (stretch[src] > 0)
        pair[pair] &= cluster[dst[pair]] > 0
        touching = np.unique(np.stack([stretch[src[pair]], cluster[dst[pair]]], axis=1), axis=0)
        attached = np.bincount(touching[:, 0], minlength=int(stretch.max()) + 1)
    else:
        attached = np.zeros(int(stretch.max()) + 1, dtype=np.int64)
    in_stretch = inside & (stretch > 0)
    weight = np.bincount(stretch[in_stretch], weights=per_pixel[in_stretch] + 1e-9, minlength=len(attached))
    weight[0] = 0.0
    weight[np.bincount(stretch[~inside], minlength=len(attached)) > 0] = 0.0  # stretches that the edge of the region cuts are left out
    if weight.sum() > 0:
        px = np.bincount(stretch[stretch > 0], minlength=len(attached)).astype(float)
        link = attached >= 2
        out["share_in_links"] = float(weight[link].sum() / weight.sum())
        out["share_in_spurs"] = float(weight[attached == 1].sum() / weight.sum())
        out["share_in_islands"] = float(weight[attached == 0].sum() / weight.sum())
        out["share_in_short_links"] = float(weight[link & (px * um < 60.0)].sum() / weight.sum())
        if link.any() and weight[link].sum() > 0:
            out["link_median_um"] = float(np.median(px[link & (weight > 0)]) * um)
    unit = stretch if units is None else units[rows, cols]
    out["_set"] = {"rows": rows, "cols": cols, "table": table, "degree": degree, "inside": inside, "mask": s_all, "piece": piece, "stretch": unit}
    return out


def ahead_of_ends(c: dict, ls: dict, um: float, cone_deg: float = AHEAD_CONE_DEG, reaches_um: tuple = AHEAD_REACH_UM, target: np.ndarray | None = None) -> dict:
    """For the free ends of a line set: is there line ahead (in the cone about the direction in which
    the line arrives), and how often is there line sideways (the control)? Shares of ends per reach,
    and the gaps (um) to what lies ahead within the widest reach. With `target` (a line set of another
    slab of the same scan) the search is made among its pixels: does the line go on in the other slab?"""
    s = ls.get("_set")
    if s is None:
        return {}
    rows, cols, table, degree, inside, piece = s["rows"], s["cols"], s["table"], s["degree"], s["inside"], s["piece"]
    pos = np.stack([rows, cols], axis=1).astype(float)
    ends = np.nonzero((degree == 1) & inside)[0]
    lone = np.nonzero((degree == 0) & inside)[0]
    # the direction in which a line arrives at its end: from the pixel up to three steps back
    prev, cur = ends.copy(), table[ends].max(axis=1)
    for _ in range(2):
        t = table[cur]
        onward = (t >= 0) & (t != prev[:, None])
        single = onward.sum(axis=1) == 1
        nxt = np.where(onward, t, -1).max(axis=1)
        prev = np.where(single, cur, prev)
        cur = np.where(single, nxt, cur)
    d_end = pos[ends] - pos[cur]
    a_anchor = c["angle"][rows[cur], cols[cur]]  # the angle of the line two to three pixels back, pointed at the end
    v_anchor = np.stack([np.sin(a_anchor), np.cos(a_anchor)], axis=1)
    v_anchor *= np.where((v_anchor * d_end).sum(axis=1) >= 0, 1.0, -1.0)[:, None]
    far = np.hypot(d_end[:, 0], d_end[:, 1]) >= 1.9
    d_end = np.where(far[:, None], v_anchor, d_end)
    a = c["angle"][rows[lone], cols[lone]]
    v = np.stack([np.sin(a), np.cos(a)], axis=1)
    who = np.concatenate([ends, lone, lone])
    d = np.concatenate([d_end, v, -v], axis=0)
    out = {"ends_tested": int(len(who))}
    if len(who) == 0:
        return out
    d = d / np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9)[:, None]
    reach = max(reaches_um) / um
    if target is None:
        other, other_piece, least = pos, piece, 1.5
    else:  # the lines of another picture of the same place (another slab): what lies ahead of the ends there
        other = np.stack(np.nonzero(target), axis=1).astype(float)
        other_piece, least = np.full(len(other), -1), 0.0
        if len(other) == 0:
            return out
    pairs = cKDTree(pos[who]).sparse_distance_matrix(cKDTree(other), reach + 1e-6, output_type="coo_matrix")
    i, j, dist = pairs.row, pairs.col, pairs.data
    keep = dist >= least
    i, j, dist = i[keep], j[keep], np.maximum(dist[keep], 1e-9)
    delta = other[j] - pos[who[i]]
    cos_cone = np.cos(np.radians(cone_deg))
    forward = (delta * d[i]).sum(axis=1) / dist
    normal = np.stack([-d[:, 1], d[:, 0]], axis=1)
    lateral = (delta * normal[i]).sum(axis=1) / dist
    own = (other_piece[j] == piece[who[i]]) & (dist <= 5.0)
    ahead_d = np.full(len(who), np.inf)
    np.minimum.at(ahead_d, i[forward >= cos_cone], dist[forward >= cos_cone])
    side_a, side_b = np.full(len(who), np.inf), np.full(len(who), np.inf)
    pick = (lateral >= cos_cone) & ~own
    np.minimum.at(side_a, i[pick], dist[pick])
    pick = (lateral <= -cos_cone) & ~own
    np.minimum.at(side_b, i[pick], dist[pick])
    side_d = np.concatenate([side_a, side_b])
    for r in reaches_um:
        out[f"ahead_within_{r:g}um"] = float(np.mean(ahead_d <= max(r / um, 1.5)))
        out[f"side_within_{r:g}um"] = float(np.mean(side_d <= max(r / um, 1.5)))
    finite = ahead_d[np.isfinite(ahead_d)]
    if finite.size:
        out["gap_ahead_median_um"] = float(np.median(finite - 1.0) * um)
        out["gap_ahead_share_under_20um"] = float(np.mean((finite - 1.0) * um < 20.0))
    return out


def alignment(c: dict, ls: dict, um: float, block_um: float = 300.0, least_pixels: int = 15) -> dict:
    """In blocks: `alignment` is the plain length of the mean of exp(2 i angle) over the pixels of the
    line set (it is not zero for a bed without order: a block holds few stretches of line);
    `alignment_between` leaves out the terms of a stretch with itself, so it measures how parallel
    different stretches of a block are and is zero without order (the square root of the mean of
    cos 2(angle difference) over pairs of pixels of different stretches; negative values are given
    as minus the root). A stretch is a strand (a line followed straight
    on through junctions) where `line_set` was given the strands, else the line between two
    junctions; its direction is that of its long axis inside the block."""
    s = ls.get("_set")
    if s is None or len(s["rows"]) == 0:
        return {}
    keep = s["inside"] & (s["stretch"] > 0)
    rows, cols, stretch = s["rows"][keep], s["cols"][keep], s["stretch"][keep]
    if len(rows) == 0:
        return {}
    theta_px = c["angle"][rows, cols]
    block = max(4, int(round(block_um / um)))
    key = (rows // block).astype(np.int64) * 100000 + (cols // block)
    blocks, b_index = np.unique(key, return_inverse=True)
    groups, g_index = np.unique(b_index.astype(np.int64) * (int(stretch.max()) + 1) + stretch, return_inverse=True)
    ng = np.bincount(g_index).astype(float)
    # direction of each stretch inside its block: its long axis (second moments); the mean pixel direction for fewer than 3 pixels
    mr, mc = np.bincount(g_index, weights=rows) / ng, np.bincount(g_index, weights=cols) / ng
    dr, dc = rows - mr[g_index], cols - mc[g_index]
    srr, scc, src = np.bincount(g_index, weights=dr * dr) / ng, np.bincount(g_index, weights=dc * dc) / ng, np.bincount(g_index, weights=dr * dc) / ng
    axis = 0.5 * np.arctan2(2.0 * src, scc - srr)
    zp = np.exp(2j * theta_px)
    mean_px = 0.5 * np.angle(np.bincount(g_index, weights=zp.real) + 1j * np.bincount(g_index, weights=zp.imag))
    theta_g = np.where(ng >= 3, axis, mean_px)
    zg = ng * np.exp(2j * theta_g)
    block_of_group = np.zeros(len(groups), dtype=np.int64)
    block_of_group[g_index] = b_index
    zb = np.bincount(block_of_group, weights=zg.real, minlength=len(blocks)) + 1j * np.bincount(block_of_group, weights=zg.imag, minlength=len(blocks))
    nb = np.bincount(block_of_group, weights=ng, minlength=len(blocks))
    good = nb >= least_pixels
    if not good.any():
        return {}
    plain = float(np.abs(zb[good]).sum() / nb[good].sum())
    self_pairs = np.bincount(block_of_group, weights=ng**2, minlength=len(blocks))
    numerator = float((np.abs(zb[good]) ** 2 - self_pairs[good]).sum())
    denominator = float((nb[good] ** 2 - self_pairs[good]).sum())
    between = numerator / denominator if denominator > 0 else float("nan")
    return {"alignment": plain, "alignment_between": float(np.sign(between) * np.sqrt(abs(between))) if np.isfinite(between) else float("nan"), "blocks": int(good.sum())}


def spacing(c: dict, ls: dict, um: float, reach_um: float = 120.0) -> dict:
    """Distance from the pixels of a line set to the next line across (both sides): the first pixel of
    the set met on the normal, at least 1.5 pixels away, measured along the normal."""
    s = ls.get("_set")
    if s is None or len(s["rows"]) == 0:
        return {}
    rows, cols = s["rows"][s["inside"]], s["cols"][s["inside"]]
    if len(rows) == 0:
        return {}
    mask = np.pad(s["mask"], 1)
    nr, nc = c["across_r"][rows, cols], c["across_c"][rows, cols]
    h, w = s["mask"].shape
    found = []
    for sign in (1.0, -1.0):
        first = np.full(len(rows), np.inf)
        for k in np.arange(1.5, reach_um / um + 0.01, 0.5):
            pr, pc = rows + sign * k * nr, cols + sign * k * nc
            r0, c0 = np.floor(pr).astype(int), np.floor(pc).astype(int)
            best = np.full(len(rows), np.inf)
            for dr in (0, 1):
                for dc in (0, 1):
                    r, q = r0 + dr, c0 + dc
                    ok = (r >= 0) & (r < h) & (q >= 0) & (q < w)
                    hit = np.zeros(len(rows), dtype=bool)
                    hit[ok] = mask[r[ok] + 1, q[ok] + 1]
                    along_normal = sign * ((r - rows) * nr + (q - cols) * nc)
                    best = np.where(hit & (along_normal >= 1.5), np.minimum(best, along_normal), best)
            new = np.isfinite(best) & ~np.isfinite(first)
            first[new] = best[new]
        found.append(first)
    d = np.concatenate(found)
    seen = np.isfinite(d)
    out = {"spacing_none_within_reach": float(1.0 - seen.mean())}
    if seen.any():
        d_um = d[seen] * um
        out.update({"spacing_median_um": float(np.median(d_um)), "spacing_q25_um": float(np.quantile(d_um, 0.25)), "spacing_share_under_30um": float(np.mean(d_um < 30.0))})
    return out


# ----------------------------------------------------------------------------- the floor


def floor(img: np.ndarray, region: np.ndarray | None, w: float, um: float, cuts: tuple = MAIN_CUTS) -> dict:
    img = np.asarray(img, dtype=float)
    region = np.ones(img.shape, dtype=bool) if region is None else region
    s = ndi.gaussian_filter(img, 0.5)
    valley = ndi.percentile_filter(s, 20, size=5, mode="nearest")
    g = img[region]
    out = {
        "floor_level": float(np.median(valley[region]) / w),
        "floor_level_p10": float(np.percentile(valley[region], 10) / w),
        "floor_level_p90": float(np.percentile(valley[region], 90) / w),
        "grey_p05": float(np.percentile(g, 5) / w), "grey_p25": float(np.percentile(g, 25) / w), "grey_p50": float(np.percentile(g, 50) / w), "grey_p75": float(np.percentile(g, 75) / w),
        "black_share": float(np.mean(g <= 1.0)),
    }  # fmt: skip
    rest = img - ndi.median_filter(img, size=3, mode="nearest")
    dark = region & (s <= np.median(s[region]))
    out["floor_grain"] = float(ms.robust_sd(rest[dark]) / w) if dark.any() else float("nan")
    area_mm2 = region.sum() * um * um * 1e-6
    for c in cuts:
        bright = (img >= c * w) & region
        labels, count = ndi.label(bright, structure=EIGHT)
        if count:
            size = np.bincount(labels.ravel(), minlength=count + 1)[1:]
            out[f"specks_per_mm2_{c:g}"] = float(np.sum(size < 4) / area_mm2)
        else:
            out[f"specks_per_mm2_{c:g}"] = 0.0
    return out


# ----------------------------------------------------------------------------- one picture


def measure_bed(img: np.ndarray, um: float, region: np.ndarray | None = None, w: float | None = None, cuts: tuple = CUTS, main_cuts: tuple = MAIN_CUTS) -> dict:
    """All measures of one picture inside `region`. Returns a flat dict; per-cut numbers are lists in the
    order of `cuts`, the fuller sets at `main_cuts` carry the cut in their name."""
    img = np.asarray(img, dtype=float)
    w = white(img) if w is None else w
    out: dict = {"um": um, "W": w, "cuts": list(cuts)}
    region_full = np.ones(img.shape, dtype=bool) if region is None else region
    out["region_mm2"] = float(region_full.sum() * um * um * 1e-6)
    curves = closed_share_curves(img, um, w, region_full)
    out.update({f"cc_{k}": v for k, v in curves.items() if k not in ("W", "cuts")})
    c = crests(img, um, region_full, w)
    strand_list = strands(c["crest"], c["brightness"])
    units = strand_image(strand_list, img.shape)
    out["crest_pixels_mm_per_mm2"] = float((sum(len(p) for p in strand_list)) * um * 1e-3 / max(out["region_mm2"], 1e-12))
    keep_sets: dict = {}
    per_cut: dict = {k: [] for k in ("length_mm_per_mm2", "ends_per_mm", "ends_per_mm2", "largest_piece_share", "piece_share_under_60um", "run_weighted_um", "run_median_um", "run_share_under_60um", "gap_median_um", "gaps_per_run")}
    for cut in cuts:
        ls = line_set(c, cut * w, region_full, um, units=units)
        rg = summarise_runs(runs_and_gaps(strand_list, c["brightness"], cut * w, um), ls["area_mm2"], um)
        for k in per_cut:
            per_cut[k].append(ls.get(k, rg.get(k, float("nan"))))
        if cut in main_cuts:
            tag = f"{cut:g}"
            keep_sets[cut] = ls
            for k, v in rg.items():
                out[f"{k}@{tag}"] = v
            for k, v in ls.items():
                if not k.startswith("_"):
                    out[f"{k}@{tag}"] = v
            for k, v in ahead_of_ends(c, ls, um).items():
                out[f"{k}@{tag}"] = v
            for k, v in alignment(c, ls, um, 300.0).items():
                out[f"{k}_300@{tag}"] = v
            for k, v in alignment(c, ls, um, 150.0).items():
                out[f"{k}_150@{tag}"] = v
            for k, v in spacing(c, ls, um).items():
                out[f"{k}@{tag}"] = v
            cells = closed_cells(img >= cut * w, um, detail=True)
            for k in ("median_area_um2", "median_elongation", "share_elongation_over_2"):
                out[f"cell_{k}@{tag}"] = cells.get(k, float("nan"))
    for k, v in per_cut.items():
        out[f"by_cut_{k}"] = v
    out["_crests"], out["_line_sets"] = c, keep_sets
    out.update(beading(strand_list, c["brightness"], w))
    # the cut at which the visible length is a fixed amount: measures at equal length of line
    length = np.array(per_cut["length_mm_per_mm2"], dtype=float)
    for target in (10.0, 15.0):
        out[f"cut_for_{target:g}mm"] = crossing_down(np.array(cuts), length, target)
    out.update(floor(img, region_full, w, um))
    # brightness of the crest lines that a cut of 0.3 W keeps: median and spread along them
    keep = c["crest"] & (c["brightness"] >= 0.3 * w)
    if keep.any():
        b = c["brightness"][keep] / w
        out["crest_brightness_median@0.3"] = float(np.median(b))
        out["crest_brightness_cv@0.3"] = float(b.std() / b.mean())
    return out


def flat(result: dict) -> dict:
    out = {}
    for k, v in result.items():
        if k.startswith("_"):
            continue
        if isinstance(v, np.ndarray):
            v = v.tolist()
        elif isinstance(v, (np.floating, np.integer)):
            v = v.item()
        elif isinstance(v, np.bool_):
            v = bool(v)
        out[k] = v
    return out
