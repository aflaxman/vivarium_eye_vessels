"""Measures of the verifier, written without the colleague's code (continuity/real/code) and without the
judge's (measure_code). They follow the definitions that the colleague's report states in words, and one of
them (lines by threshold and thinning) is a different definition on purpose.

A picture is a 2-D array of grey levels; `um` its pixel size. White W is the 99th percentile of the picture.

closed_share(img, um, cut)        the rater's quantity on the native grid: dark ground = pixels below cut x W;
                                  closed = the share of it in dark pieces (4-neighbours) of 265 to 66,000 um2
                                  that do not touch the frame
rater_share(img, um)              the same on the picture enlarged twice (cubic), cut 0.4 of the enlarged
                                  picture's own 99th percentile
ridges(img, um)                   centre lines without a cut: maxima across the line of the picture smoothed
                                  with 10 um, the direction across from the Hessian of the same picture by
                                  finite differences; thinned with skimage's `thin`
line_set(ridge, bright, level)    ridge pixels at or above a level, spurs of one or two pixels taken off
ends_and_length(mask, inner)      free ends (crossing number 1; a lone pixel is two ends) and length (1 per
                                  step to a 4-neighbour, sqrt 2 per diagonal step that no 4-step replaces, one
                                  pixel per piece)
threshold_lines(img, um, level)   another definition: the picture smoothed with half a pixel, cut at a level,
                                  thinned, spurs of up to three pixels taken off
my_region(img, um)                the ring of 0.5 to 1.4 mm about the centre of the largest dark hole near the
                                  middle, without what a grey opening calls wide and 30 um about it
bead_cv(img, ridge, um)           SD over mean of the brightness along ridge runs, less its running mean over
                                  9 pixels (runs of 15 pixels and more, mean at least 0.3 W)
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import thin

FOUR = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)
EIGHT = np.ones((3, 3), bool)
LEAST_UM2, MOST_UM2 = 265.0, 66000.0


def white(img: np.ndarray) -> float:
    return float(np.percentile(img, 99.0))


def closed_of(bright: np.ndarray, um: float, conn=FOUR) -> float:
    ground = ~bright
    total = int(ground.sum())
    if total == 0:
        return 0.0
    lab, n = ndi.label(ground, structure=conn)
    if n == 0:
        return 0.0
    area = ndi.sum(ground, lab, index=np.arange(1, n + 1)) * um * um
    touching = np.zeros(n + 1, bool)
    for edge in (lab[0], lab[-1], lab[:, 0], lab[:, -1]):
        touching[np.unique(edge)] = True
    ok = (area >= LEAST_UM2) & (area <= MOST_UM2) & ~touching[1:]
    return float(area[ok].sum() / (total * um * um))


def closed_share(img: np.ndarray, um: float, cut: float = 0.4, w: float | None = None, conn=FOUR) -> float:
    img = np.asarray(img, float)
    w = white(img) if w is None else w
    return closed_of(img >= cut * w, um, conn)


def enlarge2(img: np.ndarray, how: str = "pillow") -> np.ndarray:
    img = np.asarray(img, np.float32)
    if how == "pillow":
        from PIL import Image

        big = np.asarray(Image.fromarray(img, mode="F").resize((2 * img.shape[1], 2 * img.shape[0]), Image.BICUBIC), np.float32)
    elif how == "spline":
        big = ndi.zoom(img, 2, order=3, mode="nearest", grid_mode=True)
    elif how == "nearest":
        big = np.repeat(np.repeat(img, 2, axis=0), 2, axis=1)
    else:
        raise ValueError(how)
    return np.clip(big, 0.0, 255.0)


def rater_share(img: np.ndarray, um: float, how: str = "pillow", cut: float = 0.4, conn=FOUR) -> float:
    big = enlarge2(img, how)
    return closed_of(big >= cut * white(big), um / 2.0, conn)


# ----------------------------------------------------------------------------- centre lines


def _hess(s: np.ndarray):
    gr, gc = np.gradient(s)
    grr, grc = np.gradient(gr)
    gcr, gcc = np.gradient(gc)
    return grr, 0.5 * (grc + gcr), gcc


def _low_direction(hrr, hrc, hcc):
    """Lowest curvature and its unit direction (row, col): across a bright line."""
    root = np.sqrt((0.5 * (hrr - hcc)) ** 2 + hrc**2)
    low, high = 0.5 * (hrr + hcc) - root, 0.5 * (hrr + hcc) + root
    v_r, v_c = hrc, low - hrr
    alt = np.abs(v_r) + np.abs(v_c) < 1e-12
    v_r = np.where(alt, low - hcc, v_r)
    v_c = np.where(alt, hrc, v_c)
    norm = np.hypot(v_r, v_c)
    v_r = np.where(norm > 0, v_r / np.maximum(norm, 1e-12), 1.0)
    v_c = np.where(norm > 0, v_c / np.maximum(norm, 1e-12), 0.0)
    return low, high, v_r, v_c


def ridges(img: np.ndarray, um: float, sigma_um: float = 10.0, least_curv: float = 0.002, w: float | None = None, join: bool = True, two_scales: bool = True) -> tuple[np.ndarray, np.ndarray]:
    """(ridge mask one pixel wide, brightness = picture smoothed with half a pixel).

    The direction across a line is that of the lowest curvature of the picture smoothed with 2 x sigma where
    that picture shows a line (curvature along under half the curvature across), else that of the picture
    smoothed with sigma: the end of a line and a bead on it then make no ridge across the line. Derivatives
    are finite differences of the smoothed picture."""
    img = np.asarray(img, float)
    w = white(img) if w is None else w
    s = ndi.gaussian_filter(img, sigma_um / um)
    hrr, hrc, hcc = _hess(s)
    low, high, v_r, v_c = _low_direction(hrr, hrc, hcc)
    if two_scales:
        low2, high2, w_r, w_c = _low_direction(*_hess(ndi.gaussian_filter(img, 2.0 * sigma_um / um)))
        sure = (low2 < 0) & (np.abs(high2) < 0.5 * np.abs(low2))
        v_r, v_c = np.where(sure, w_r, v_r), np.where(sure, w_c, v_c)
    bend = hrr * v_r * v_r + 2.0 * hrc * v_r * v_c + hcc * v_c * v_c
    rr, cc = np.indices(img.shape, dtype=float)
    plus = ndi.map_coordinates(s, [rr + v_r, cc + v_c], order=1, mode="nearest")
    minus = ndi.map_coordinates(s, [rr - v_r, cc - v_c], order=1, mode="nearest")
    ridge = thin((bend < -least_curv * w) & (s >= plus) & (s >= minus))
    bright = ndi.gaussian_filter(img, 0.5)
    if join:
        ridge = join_ends(ridge, bright)
    return ridge, bright


def _bilinear(a: np.ndarray, r: float, c: float) -> float:
    h, w = a.shape
    r = min(max(r, 0.0), h - 1.0)
    c = min(max(c, 0.0), w - 1.0)
    r0, c0 = int(np.floor(r)), int(np.floor(c))
    r1, c1 = min(r0 + 1, h - 1), min(c0 + 1, w - 1)
    fr, fc = r - r0, c - c0
    return float(a[r0, c0] * (1 - fr) * (1 - fc) + a[r0, c1] * (1 - fr) * fc + a[r1, c0] * fr * (1 - fc) + a[r1, c1] * fr * fc)


def join_ends(ridge: np.ndarray, bright: np.ndarray, reach: float = 3.2, keep: float = 0.8, least_ratio: float = 0.5) -> np.ndarray:
    """A ridge stops two or three pixels short of a junction (two lines merge into one blob there). An end is
    joined by a straight line to the nearest ridge pixel within `reach` that is not behind it, if the
    picture does not dip on the way below `keep` of the dimmer of the two and the end is at least
    `least_ratio` as bright as the pixel it is joined to. (The rule as the colleague's report states it;
    written here from the words.)"""
    out = ridge.copy()
    h, w = ridge.shape
    cn = crossing_number(ridge)
    n = _neigh(ridge)
    lone = ridge & (sum(n) == 0)
    rows, cols = np.nonzero(ridge)
    if len(rows) == 0:
        return out
    from scipy.spatial import cKDTree

    tree = cKDTree(np.stack([rows, cols], axis=1))
    ends = np.argwhere((ridge & (cn == 1)) | lone)
    for r, c in ends:
        # the pixels of its own line up to three steps back
        own = [(r, c)]
        cur = (r, c)
        for _ in range(3):
            nb = [(cur[0] + dr, cur[1] + dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr or dc) and 0 <= cur[0] + dr < h and 0 <= cur[1] + dc < w and ridge[cur[0] + dr, cur[1] + dc] and (cur[0] + dr, cur[1] + dc) not in own]
            if len(nb) != 1:
                break
            cur = nb[0]
            own.append(cur)
        heading = np.array([r - own[-1][0], c - own[-1][1]], float)
        hn = np.hypot(*heading)
        best, best_d = None, 1e9
        for k in tree.query_ball_point([r, c], reach + 1e-6):
            q = (int(rows[k]), int(cols[k]))
            if q in own:
                continue
            delta = np.array([q[0] - r, q[1] - c], float)
            d = np.hypot(*delta)
            if d < 1.5 or d >= best_d:
                continue
            if hn > 0 and (delta @ heading) / (d * hn) < -0.2:
                continue
            b_end, b_other = bright[r, c], bright[q]
            if b_end < least_ratio * b_other:
                continue
            on_way = [_bilinear(bright, r + t * delta[0], c + t * delta[1]) for t in (0.25, 0.5, 0.75)]
            if min(on_way) < keep * min(b_end, b_other):
                continue
            best, best_d = delta, d
        if best is not None:
            for t in np.linspace(0.0, 1.0, 9):
                out[int(round(r + t * best[0])), int(round(c + t * best[1]))] = True
    return thin(out)


def _neigh(mask: np.ndarray):
    """The eight neighbours of every pixel in the order of a walk round it (padded)."""
    p = np.pad(mask.astype(np.uint8), 1)
    order = ((-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1))
    h, w = mask.shape
    return [p[1 + dr : 1 + dr + h, 1 + dc : 1 + dc + w] for dr, dc in order]


def crossing_number(mask: np.ndarray) -> np.ndarray:
    """Number of separate arms that leave a pixel: 0 to 1 changes on a walk round its eight neighbours, with
    a diagonal neighbour that sits beside a set 4-neighbour counted with that neighbour."""
    n = _neigh(mask)
    count = np.zeros(mask.shape, np.int16)
    for k in range(8):
        count += ((n[k] == 0) & (n[(k + 1) % 8] == 1)).astype(np.int16)
    return np.where(mask, count, 0)


def prune(mask: np.ndarray, steps: int = 2) -> np.ndarray:
    """Spurs of up to `steps` pixels that hang on a junction are taken off."""
    out = mask.copy()
    cn = crossing_number(out)
    ends = np.argwhere((cn == 1) & out)
    h, w = out.shape
    for r, c in ends:
        path = [(r, c)]
        prev = None
        cur = (r, c)
        reached = False
        for _ in range(steps):
            nb = [(cur[0] + dr, cur[1] + dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr or dc) and 0 <= cur[0] + dr < h and 0 <= cur[1] + dc < w and out[cur[0] + dr, cur[1] + dc] and (cur[0] + dr, cur[1] + dc) != prev and (cur[0] + dr, cur[1] + dc) not in path]
            if len(nb) == 0:
                break
            if len(nb) > 1:  # the pixel itself is a junction of some kind: stop
                reached = cn[cur] >= 3
                break
            prev, cur = cur, nb[0]
            if cn[cur] >= 3:
                reached = True
                break
            path.append(cur)
        if reached:
            for q in path:
                out[q] = False
    return out


def line_set(ridge: np.ndarray, bright: np.ndarray, level: float, region: np.ndarray | None = None, pruned: bool = True) -> np.ndarray:
    s = ridge & (bright >= level)
    if region is not None:
        s &= region
    return prune(s) if pruned else s


def ends_and_length(mask: np.ndarray, um: float, inner: np.ndarray | None = None) -> dict:
    """Free ends, length (mm), pieces of a one-pixel-wide set, counted where `inner` is set."""
    mask = np.asarray(mask, bool)
    inner = np.ones(mask.shape, bool) if inner is None else inner
    n = _neigh(mask)
    up, ur, right, dr_, down, dl, left, ul = n
    m = mask.astype(np.uint8)
    straight = (up + right + down + left).astype(float)
    # a diagonal step counts only if no 4-neighbour joins the two pixels round the corner
    diag = ((ur == 1) & (up == 0) & (right == 0)).astype(float) + ((dr_ == 1) & (down == 0) & (right == 0)) + ((dl == 1) & (down == 0) & (left == 0)) + ((ul == 1) & (up == 0) & (left == 0))
    per_pixel = np.where(mask, 0.5 * straight + 0.5 * np.sqrt(2.0) * diag, 0.0)
    joins = np.where(mask, straight + diag, 0)
    lab, count = ndi.label(mask, structure=EIGHT)
    pieces_inside = 0
    if count:
        pieces_inside = int((ndi.maximum(inner & mask, lab, index=np.arange(1, count + 1)) > 0).sum())
    length_px = float(per_pixel[inner].sum() + pieces_inside)
    cn = crossing_number(mask)
    lone = (joins == 0) & mask
    ends = int(((cn == 1) & mask & ~lone & inner).sum() + 2 * (lone & inner).sum())
    ends_by_joins = int(((joins == 1) & mask & inner).sum() + 2 * (lone & inner).sum())
    area_mm2 = float(inner.sum() * um * um * 1e-6)
    length_mm = length_px * um * 1e-3
    return {"ends": ends, "ends_by_joins": ends_by_joins, "length_mm": length_mm, "area_mm2": area_mm2, "ends_per_mm": ends / length_mm if length_mm > 0 else float("nan"),
            "length_mm_per_mm2": length_mm / area_mm2 if area_mm2 > 0 else float("nan"), "pieces": pieces_inside}


def threshold_lines(img: np.ndarray, um: float, level: float, region: np.ndarray | None = None, spur: int = 3) -> np.ndarray:
    """Another definition of a traced line: cut the picture (smoothed with half a pixel) at a level, thin it."""
    b = ndi.gaussian_filter(np.asarray(img, float), 0.5) >= level
    sk = thin(b)
    if region is not None:
        sk &= region
    return prune(sk, spur)


def cut_for_length(ridge: np.ndarray, bright: np.ndarray, w: float, um: float, region: np.ndarray, inner: np.ndarray, target: float = 15.0, cuts=(0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.7)) -> tuple[float, list]:
    """The largest cut (of W) at which the line set still holds `target` mm/mm2, interpolated between the cuts."""
    lengths = [ends_and_length(line_set(ridge, bright, c * w, region), um, inner)["length_mm_per_mm2"] for c in cuts]
    y = np.array(lengths)
    above = np.nonzero(y >= target)[0]
    if above.size == 0:
        return float("nan"), lengths
    i = int(above[-1])
    if i == len(cuts) - 1:
        return float(cuts[i]), lengths
    f = (y[i] - target) / max(y[i] - y[i + 1], 1e-12)
    return float(cuts[i] + f * (cuts[i + 1] - cuts[i])), lengths


# ----------------------------------------------------------------------------- where


def my_region(img: np.ndarray, um: float, ring_um=(500.0, 1400.0), valid: np.ndarray | None = None) -> dict:
    """Ring about the avascular zone, without wide vessels. My own rules (not the judge's):
    zone centre: the centre of mass of the largest piece, within 0.6 mm of the middle of the picture, of
    the ground that is further than 45 um from every pixel above 0.3 W of the picture smoothed with 10 um;
    wide: where the grey opening with a disc of 20 um radius stays above 0.5 W, grown by 30 um."""
    img = np.asarray(img, float)
    w = white(img)
    h, wd = img.shape
    valid = np.ones(img.shape, bool) if valid is None else valid
    s = ndi.gaussian_filter(img, 10.0 / um)
    far = ndi.distance_transform_edt(~(s >= 0.3 * w)) * um > 45.0
    rr, cc = np.indices(img.shape)
    middle = np.hypot(rr - h / 2, cc - wd / 2) * um < 600.0
    lab, n = ndi.label(far & middle)
    if n:
        size = ndi.sum(far & middle, lab, index=np.arange(1, n + 1))
        k = int(np.argmax(size)) + 1
        row, col = ndi.center_of_mass(lab == k)
        zone = ndi.binary_fill_holes(lab == k)
        ok = True
    else:
        row, col, zone, ok = h / 2, wd / 2, np.zeros(img.shape, bool), False
    r = int(round(20.0 / um))
    yy, xx = np.ogrid[-r : r + 1, -r : r + 1]
    disc = (yy * yy + xx * xx) <= r * r
    opened = ndi.grey_opening(ndi.gaussian_filter(img, 0.7), footprint=disc)
    wide = opened >= 0.5 * w
    near_wide = ndi.distance_transform_edt(~wide) * um < 30.0 if wide.any() else np.zeros(img.shape, bool)
    radius = np.hypot(rr - row, cc - col) * um
    frame = np.zeros(img.shape, bool)
    frame[:4] = frame[-4:] = True
    frame[:, :4] = frame[:, -4:] = True
    ring = valid & ~frame & ~near_wide & (radius >= ring_um[0]) & (radius <= ring_um[1])
    return {"ring": ring, "row": float(row), "col": float(col), "zone_ok": ok, "wide_share": float(wide.mean()), "zone": zone}


def erode(region: np.ndarray, px: int = 2) -> np.ndarray:
    return ndi.binary_erosion(region, structure=EIGHT, iterations=px, border_value=0)


# ----------------------------------------------------------------------------- beading


def runs_of(mask: np.ndarray) -> list[np.ndarray]:
    """Ordered pixel paths of the plain stretches of a one-pixel-wide set (junction pixels cut it)."""
    cn = crossing_number(mask)
    n = _neigh(mask)
    joins = sum(n).astype(int) * mask
    plain = mask & (cn <= 2) & (joins <= 2)
    lab, count = ndi.label(plain, structure=EIGHT)
    out = []
    if count == 0:
        return out
    objects = ndi.find_objects(lab)
    for k, sl in enumerate(objects, start=1):
        sub = lab[sl] == k
        pts = np.argwhere(sub)
        if len(pts) < 3:
            continue
        # order the pixels by walking from an end
        pad = np.pad(sub, 1)
        deg = sum(pad[1 + dr : 1 + dr + sub.shape[0], 1 + dc : 1 + dc + sub.shape[1]] for dr in (-1, 0, 1) for dc in (-1, 0, 1) if dr or dc) * sub
        starts = np.argwhere((deg == 1) & sub)
        cur = tuple(starts[0]) if len(starts) else tuple(pts[0])
        seen = {cur}
        path = [cur]
        while True:
            nxt = None
            for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                q = (cur[0] + dr, cur[1] + dc)
                if 0 <= q[0] < sub.shape[0] and 0 <= q[1] < sub.shape[1] and sub[q] and q not in seen:
                    nxt = q
                    break
            if nxt is None:
                break
            seen.add(nxt)
            path.append(nxt)
            cur = nxt
        out.append(np.array(path) + np.array([sl[0].start, sl[1].start]))
    return out


def bead_cv(bright: np.ndarray, ridge: np.ndarray, w: float, least_px: int = 15, least_mean: float = 0.3, window: int = 9) -> dict:
    kernel = np.ones(window) / window
    half = window // 2
    ss, total, npx, used = 0.0, 0.0, 0, 0
    for path in runs_of(ridge):
        if len(path) < least_px:
            continue
        b = bright[path[:, 0], path[:, 1]]
        if b.mean() < least_mean * w:
            continue
        rest = (b - np.convolve(b, kernel, mode="same"))[half:-half]
        ss += float((rest**2).sum())
        total += float(b[half:-half].sum())
        npx += len(rest)
        used += 1
    if npx == 0:
        return {"bead_cv": float("nan"), "runs": 0}
    return {"bead_cv": float(np.sqrt(ss / npx) / (total / npx)), "runs": used, "pixels": npx}
